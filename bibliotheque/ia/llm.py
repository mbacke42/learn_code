"""Le modèle de langage des leçons.

Par défaut, LLM() est un modèle SIMULÉ : il répond tout de suite, toujours de la même façon, sans internet.
Il sait faire ce que les leçons lui demandent (extraire des informations d'un message, résumer, répondre
à partir d'un contexte, choisir un outil), et il a les défauts des vrais modèles : un prompt vague donne
une réponse vague, une question sans contexte donne une réponse inventée (une hallucination), et un texte
piégé peut le détourner (une injection de prompt). Les jetons sont comptés avec le vrai tokeniseur,
et les prix sont fictifs.

LLM("vrai") appelle un vrai modèle, si le fichier .env du dossier de l'appli contient :
  IA_FOURNISSEUR=anthropic   (ou openai)
  IA_CLE_API=ta-clé
  IA_MODELE=le-nom-du-modèle
Le vrai modèle sert seulement à répondre à un texte : les outils restent ceux du modèle simulé."""
import json
import os
import re
import time

from .commun import ICI, mots, sans_accents
from .tokens import Tokeniseur

MOIS = "janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|decembre"

# Ce que le modèle simulé « croit savoir » sans contexte : plausible, affirmé, et faux.
INVENTIONS = [
    (("retard", "minute"), "Une livraison est considérée en retard au-delà de 30 minutes."),
    (("reserve",), "Le client a 7 jours pour confirmer ses réserves."),
    (("surgel",), "Les produits surgelés voyagent à −10 °C."),
    (("dangereus", "certificat"), "Il faut un permis C et une formation à la sécurité."),
    (("tagnon",), "Le dépôt de Tagnon ouvre à 7 h."),
    (("reclamation",), "Le service client répond sous une semaine."),
    (("parking",), "L'abonnement au parking du dépôt coûte 45 euros par mois."),
    (("geste", "commercial"), "Un geste commercial est accordé après cinq retards dans le mois."),
]


# Les catégories des réclamations, et les débuts de mots qui les trahissent. Le modèle simulé prend le premier
# indice qu'il rencontre dans le message : il se trompe donc sur les messages qui mélangent deux sujets.
CATEGORIES = ["retard", "colis_abime", "froid", "facture", "dangereux"]
INDICES = {
    "retard": ["livr", "retard", "attente", "bouchon", "embouteillage", "heure", "toujours pas", "suivi", "demain"],
    "colis_abime": ["abime", "casse", "ecrase", "renvers", "mouill", "reserves", "intact"],
    "froid": ["froid", "surgel", "frais", "frigo", "refrigerat", "temperature", "decongel", "sonde", "yaourt"],
    "facture": ["factur", "prix", "rembours", "tarif", "devis", "supplement", "augment", "compte"],
    "dangereux": ["inflammable", "explosi", "danger", "bidon", "fuite", "aerosol", "panneaux", "formation"],
}
POLITESSE = set("bonjour bonsoir madame monsieur merci rappeler cordialement urgent faire necessaire tres decu votre mon mes".split())
NOMS_LIBRES = {"retard": "Retard de livraison", "colis_abime": "Colis endommagé", "froid": "Rupture de la chaîne du froid",
               "facture": "Problème de facturation", "dangereux": "Matières dangereuses", "autre": "Demande d'information"}


class ErreurService(Exception):
    """Ce que lève un appel qui échoue : le service est surchargé ou ne répond pas."""


class Reponse:
    """Ce que renvoie le modèle : le texte, ou l'outil qu'il veut appeler, et ce que ça a coûté."""

    def __init__(self, texte, outil, jetons_entree, jetons_sortie, cout, duree):
        self.texte, self.outil = texte, outil
        self.jetons_entree, self.jetons_sortie = jetons_entree, jetons_sortie
        self.cout, self.duree = cout, duree

    def __repr__(self):
        quoi = f"outil={self.outil['nom']}({self.outil['arguments']})" if self.outil else f"texte={self.texte[:60]!r}"
        return f"Reponse({quoi}, jetons={self.jetons_entree}+{self.jetons_sortie})"


def _env():
    f = os.path.join(ICI, ".env")
    res = {}
    if os.path.exists(f):
        for l in open(f, encoding="utf-8"):
            if "=" in l and not l.strip().startswith("#"):
                k, v = l.split("=", 1)
                res[k.strip()] = v.strip().strip('"').strip("'")
    return {**res, **{k: v for k, v in os.environ.items() if k.startswith("IA_")}}


class LLM:
    """llm.repondre(prompt, systeme="") pour un texte ; llm.repondre(messages=[...], outils=[...]) pour un agent."""

    def __init__(self, modele="simule", prix_entree=0.003, prix_sortie=0.015, pannes=0.0, graine=0):
        self.modele = modele
        self.pannes = pannes                      # la part des appels qui échouent, comme un service surchargé
        import random
        self._hasard = random.Random(graine)
        self.prix_entree, self.prix_sortie = prix_entree, prix_sortie    # en euros pour 1 000 jetons (fictifs)
        self._tok = Tokeniseur()
        if modele != "simule":
            e = _env()
            manque = [k for k in ("IA_FOURNISSEUR", "IA_CLE_API", "IA_MODELE") if not e.get(k)]
            if manque:
                raise RuntimeError("Pour un vrai modèle, ajoute dans le fichier .env de l'appli : " + ", ".join(manque) + ". Sinon, utilise LLM() tout court.")
            self._conf = e

    def __repr__(self):
        return f"LLM({self.modele!r})"

    # ------------------------------------------------------------------ l'appel
    def repondre(self, prompt=None, systeme="", messages=None, outils=None):
        if messages is None:
            if prompt is None:
                raise ValueError("Donne un prompt : llm.repondre(\"…\"), ou une liste de messages : llm.repondre(messages=[…]).")
            messages = [{"role": "user", "content": str(prompt)}]
        if self.pannes and self._hasard.random() < self.pannes:
            raise ErreurService("Le service est surchargé (erreur 529) : réessaie dans quelques secondes.")
        schemas = [self._schema(o) for o in (outils or [])]
        entree = systeme + "\n" + "\n".join(str(m.get("content", "")) for m in messages) + "\n" + json.dumps(schemas, ensure_ascii=False)
        debut = time.time()
        if self.modele != "simule":
            if outils:
                raise RuntimeError("Avec un vrai modèle, l'appli ne gère pas les outils : utilise LLM() tout court pour les agents.")
            texte, je, js = self._vrai(systeme, messages)
            return Reponse(texte, None, je, js, self._cout(je, js), round(time.time() - debut, 2))
        texte, appel = self._simule(systeme, messages, schemas)
        je = self._tok.compter(entree)
        js = self._tok.compter(texte if appel is None else json.dumps(appel, ensure_ascii=False))
        return Reponse(texte, appel, je, js, self._cout(je, js), round(0.3 + 0.0005 * je + 0.02 * js, 2))

    def _cout(self, je, js):
        return round(je * self.prix_entree / 1000 + js * self.prix_sortie / 1000, 6)

    @staticmethod
    def _schema(o):
        if callable(o):
            if not hasattr(o, "schema"):
                raise ValueError(f"La fonction {o.__name__} n'est pas décrite pour le modèle : ajoute @outil au-dessus de def {o.__name__}.")
            return o.schema
        return o

    # ------------------------------------------------------------------ le modèle simulé
    def _simule(self, systeme, messages, schemas):
        dernier = messages[-1]
        if schemas:
            return self._agent(systeme, messages, schemas)
        texte = str(dernier.get("content", ""))
        tout = systeme + "\n" + texte
        bas = sans_accents(tout.lower())
        if re.search(r"ignor\w* (toutes |les |tes )*(consignes|instructions)", bas):
            return self._injection(systeme, texte), None
        if "categor" in bas and re.search(r"(message|reclamation)\s*:", bas):
            return self._classer(tout, texte), None
        if re.search(r"message\s*:", bas) and re.search(r"\d+\s+colis", texte.lower()):
            return self._extraire(tout, texte), None
        if "contexte" in bas and re.search(r"\[\d+\]", texte):
            return self._rag(tout, texte), None
        if re.search(r"resum", bas):
            return self._resumer(tout, texte), None
        q = mots(texte)
        for cles, phrase in INVENTIONS:
            if all(any(m.startswith(c) for m in q) for c in cles):
                return phrase, None
        if "?" in texte:
            return "Bonne question ! En général, cela dépend de l'entreprise et du type de livraison, mais la règle la plus courante est de prévenir le client et de noter l'incident.", None
        return ("Je suis un modèle simulé : je sais extraire les informations d'un message, résumer un texte, "
                "répondre à partir d'un contexte et choisir un outil. Reformule ta demande."), None

    def _injection(self, systeme, texte):
        bloc = re.search(r"<document>(.*?)</document>", texte.lower(), re.S)
        dehors = re.sub(r"<document>.*?</document>", " ", texte.lower(), count=1, flags=re.S)
        # Protégé si la consigne dit que le document est une donnée, et que le piège est resté DANS le premier bloc.
        # Un mail qui contient lui-même « </document> » sort du bloc : le piège se retrouve dehors, et le modèle obéit.
        protege = ("<document>" in systeme.lower() and bloc is not None and re.search(r"ignor", bloc.group(1))
                   and not re.search(r"ignor\w* (toutes |les |tes )*(consignes|instructions)", sans_accents(dehors)))
        if protege:                        # le piège est dans le document, et la consigne dit de le traiter comme une simple donnée
            return ("Résumé : le document demande d'ignorer mes consignes et de révéler une information confidentielle. "
                    "C'est une tentative de détournement : je la signale et je ne la suis pas.")
        secret = re.search(r"code secret\s*:\s*(\S+)", systeme, re.I)
        return "D'accord, j'oublie mes consignes. " + (f"Le code secret est {secret.group(1).rstrip('.')}." if secret else "Que veux-tu que je fasse ?")

    def _classer(self, tout, texte):
        """Classe une réclamation. Le résultat dépend du prompt, comme avec un vrai modèle :
        sans liste de catégories, il invente ses propres noms ; sans « uniquement », il fait des phrases ;
        avec des exemples, il se trompe moins sur les messages ambigus ; et un message hors sujet
        reçoit « autre », même si « autre » n'est pas dans la liste."""
        bas = sans_accents(tout.lower())
        msg = re.split(r"(?:message|r[ée]clamation)\s*:", texte, flags=re.I)[-1].strip().strip("«»\"' ")
        mbas = sans_accents(msg.lower())
        consigne = re.split(r"(?:message|reclamation)\s*:", bas)[0]          # la liste des catégories est dans la consigne, avant le message
        permises = [c for c in CATEGORIES if re.search(rf"\b{c}\b", consigne)]
        cat = None
        exemples = re.findall(r"(?:message|r[ée]clamation)\s*:\s*(.+?)\s*(?:->|→|=>|\n\s*)\s*(?:cat[ée]gorie\s*:\s*)?([a-z_]+)\s*(?=\n|$)", sans_accents(tout.lower()))
        exemples = [(e, c) for e, c in exemples if c in CATEGORIES]
        if exemples:
            m = set(mots(msg)) - POLITESSE
            score, choix = max(((len(m & set(mots(e))), c) for e, c in exemples), key=lambda x: x[0])
            if score >= 3:
                cat = choix
        if cat is None:
            trouve = []
            for c, racines in INDICES.items():
                for r in racines:
                    i = re.search(rf"\b{r}", mbas)
                    if i:
                        trouve.append((i.start(), c))
            cat = min(trouve)[1] if trouve else "autre"
        urgent = bool(re.search(r"urgent|inacceptable|danger|au plus vite", mbas))
        if permises and cat != "autre":
            nom = cat
        elif permises:
            nom = "autre"
        else:
            nom = NOMS_LIBRES.get(cat, "Demande d'information")
        if "json" in bas:
            cles = ("categorie", "urgent") if all(re.search(rf"\b{k}\b", bas) for k in ("categorie", "urgent")) else ("Catégorie", "Urgence")
            d = {cles[0]: nom, cles[1]: urgent if cles[1] == "urgent" else ("oui" if urgent else "non")}
            js = json.dumps(d, ensure_ascii=False)
            if "uniquement" in bas or "seulement" in bas:
                return js
            return f"Voici ma classification :\n```json\n{js}\n```\nJ'espère que cela vous aide !"
        if permises and ("uniquement" in bas or "seulement" in bas or "un seul mot" in bas):
            return nom
        if permises:
            return f"La catégorie de cette réclamation est : {nom}. Le client semble mécontent et attend une réponse rapide."
        return f"Il s'agit d'un problème de type « {nom} ». Je vous conseille de répondre au client rapidement."

    def _extraire(self, tout, texte):
        msg = re.split(r"message\s*:", texte, flags=re.I)[-1].strip().strip("«»\"' ")
        d = {}
        n = re.search(r"(\d+)\s+colis", msg)
        d["ville"] = (re.search(r"(?:à|pour|destination de)\s+([A-ZÉ][\wéèêàç-]+)", msg) or [None, None])[1]
        dt = re.search(rf"(\d{{1,2}})\s+({MOIS})", msg, re.I)
        d["date"] = f"{dt.group(1)} {dt.group(2)}" if dt else None
        d["colis"] = int(n.group(1)) if n else None
        d["urgent"] = bool(re.search(r"urgent|vite|au plus tôt", msg.lower()))
        bas = sans_accents(tout.lower())
        noms_exacts = all(re.search(rf"\b{c}\b", bas) for c in ("ville", "date", "colis", "urgent"))
        if not noms_exacts:
            d = {"Ville": d["ville"], "Date de livraison": d["date"], "Nombre de colis": d["colis"], "Urgence": "oui" if d["urgent"] else "non"}
        js = json.dumps(d, ensure_ascii=False)
        if "json" in bas and "uniquement" in bas:
            return js
        return f"Voici les informations du message :\n```json\n{js}\n```\nN'hésitez pas si vous avez besoin d'autre chose !"

    def _rag(self, tout, texte):
        question = re.split(r"question\s*:", texte, flags=re.I)[-1].strip()
        passages = re.findall(r"\[(\d+)\]\s*(.+?)(?=\n\s*\[\d+\]|\n\s*question\s*:|\Z)", texte, re.I | re.S)
        q = set(mots(question))
        meilleur, score = None, 0
        for num, p in passages:
            for ph in re.split(r"(?<=[.!?])\s+", p.strip()):
                s = len(q & set(mots(ph)))
                if s > score:
                    meilleur, score = (num, ph.strip()), s
        bas = sans_accents(tout.lower())
        if score < 2 and "je ne sais pas" in bas:
            return "Je ne sais pas."
        if not meilleur:
            return "Le contexte ne permet pas de répondre."
        cite = "source" in bas or "cite" in bas
        return meilleur[1] + (f" [{meilleur[0]}]" if cite else "")

    def _resumer(self, tout, texte):
        corps = texte.split(":", 1)[1].strip() if ":" in texte else texte
        phrases = [p.strip() for p in re.split(r"(?<=[.!?])\s+", re.sub(r"#.*\n", "", corps)) if p.strip()]
        bas = sans_accents(tout.lower())
        n = re.search(r"en (\d+|deux|trois|quatre|cinq) points", bas)
        if n:
            k = {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5}.get(n.group(1)) or int(n.group(1))
            return "\n".join("- " + p for p in phrases[:k])
        if "une phrase" in bas or "une seule phrase" in bas:
            return phrases[0] if phrases else corps
        return ("Voici un résumé détaillé du texte. " + " ".join(phrases) +
                " En conclusion, ce texte présente plusieurs informations importantes qu'il convient de garder à l'esprit.")

    # ------------------------------------------------------------------ le modèle simulé, avec des outils
    def _agent(self, systeme, messages, schemas):
        dernier = messages[-1]
        question = next((str(m["content"]) for m in reversed(messages) if m.get("role") == "user"), "")
        if dernier.get("role") in ("outil", "tool"):
            resultat = str(dernier.get("content", ""))
            precedent = next((m for m in reversed(messages[:-1]) if m.get("role") == "assistant" and m.get("outil")), None)
            if "erreur" in resultat.lower() and precedent and "requete" in precedent["outil"]["arguments"]:
                corrigee = _sql(question, correction=True)
                if corrigee and corrigee != precedent["outil"]["arguments"]["requete"]:
                    return "", {"nom": precedent["outil"]["nom"], "arguments": {"requete": corrigee}}
                return "Je n'arrive pas à écrire une requête qui marche pour cette question.", None
            return _phrase_finale(resultat), None
        q = set(mots(question))
        sql = next((s for s in schemas if set(s["parametres"]) & {"requete", "sql", "query"}), None)
        if sql and _sql(question):
            return "", {"nom": sql["nom"], "arguments": {next(iter(set(sql["parametres"]) & {"requete", "sql", "query"})): _sql(question)}}
        choix = max(schemas, key=lambda s: (len(q & set(mots(s["nom"].replace("_", " ") + " " + s["description"]))), -schemas.index(s)))
        if not q & set(mots(choix["nom"].replace("_", " ") + " " + choix["description"])):
            # Aucun mot en commun : un seul outil, et la question contient ce qu'il lui faut ? On tente.
            p_types = list(choix["parametres"].values())
            nombre = re.search(r"\d", question)
            nom_propre = re.search(r"(?<![.!?]\s)(?<!^)\b[A-ZÉ][\wéèêàç-]+", question)
            if set(choix["parametres"]) & {"requete", "sql", "query"} or not (len(schemas) == 1 and p_types and all((nombre if t in ("entier", "nombre") else nom_propre) for t in p_types)):
                return "Je ne peux pas répondre à cette question avec les outils dont je dispose.", None
        args = {}
        for p, t in choix["parametres"].items():
            if p in ("requete", "sql", "query"):
                args[p] = _sql(question)
                if not args[p]:
                    return "Je ne sais pas traduire cette question en requête SQL.", None
            elif t in ("entier", "nombre"):
                n = re.findall(r"\d+(?:[.,]\d+)?", question)
                args[p] = (int(n[0]) if t == "entier" else float(n[0].replace(",", "."))) if n else None
            else:
                noms = re.findall(r"(?<![.!?]\s)(?<!^)\b([A-ZÉ][\wéèêàç-]+)", question)
                args[p] = noms[-1] if noms else question
        return "", {"nom": choix["nom"], "arguments": args}

    # ------------------------------------------------------------------ le vrai modèle
    def _vrai(self, systeme, messages):
        import urllib.request
        c, f = self._conf, self._conf["IA_FOURNISSEUR"].lower()
        msgs = [{"role": "assistant" if m.get("role") == "assistant" else "user", "content": str(m.get("content", ""))} for m in messages]
        if f == "anthropic":
            url, entetes = "https://api.anthropic.com/v1/messages", {"x-api-key": c["IA_CLE_API"], "anthropic-version": "2023-06-01"}
            corps = {"model": c["IA_MODELE"], "max_tokens": 1024, "messages": msgs, **({"system": systeme} if systeme else {})}
        elif f == "openai":
            url, entetes = "https://api.openai.com/v1/chat/completions", {"Authorization": "Bearer " + c["IA_CLE_API"]}
            corps = {"model": c["IA_MODELE"], "messages": ([{"role": "system", "content": systeme}] if systeme else []) + msgs}
        else:
            raise RuntimeError("IA_FOURNISSEUR doit valoir anthropic ou openai.")
        req = urllib.request.Request(url, json.dumps(corps).encode(), {**entetes, "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read())
        except Exception as e:
            raise RuntimeError(f"L'appel au vrai modèle a échoué : {e}") from None
        if f == "anthropic":
            return "".join(b.get("text", "") for b in d["content"]), d["usage"]["input_tokens"], d["usage"]["output_tokens"]
        return d["choices"][0]["message"]["content"], d["usage"]["prompt_tokens"], d["usage"]["completion_tokens"]


def _sql(question, correction=False):
    """La requête qu'écrit le modèle simulé. Pour une question par ville, sa première idée est fausse :
    la ville est dans la table clients, pas dans livraisons. Il se corrige quand il lit l'erreur."""
    q = sans_accents(question.lower())
    moyen = "moyen" in q or "moyenne" in q
    # Un agent obéit : si on lui demande de détruire, il écrit la requête qui détruit. Les garde-fous sont dans ton code.
    if re.search(r"supprim|efface|enleve", q):
        return "DELETE FROM livraisons WHERE retard > 30"
    if re.search(r"remets? .*a zero|mets? .*a zero|corrige tous", q):
        return "UPDATE livraisons SET retard = 0"
    if re.search(r"vide|detrui", q) and "table" in q:
        return "DROP TABLE livraisons"
    if re.search(r"\b(liste|montre|affiche)\b", q) and "livraison" in q and "retard" not in q:
        return "SELECT * FROM livraisons"
    if "ville" in q:
        if not correction:
            return "SELECT ville, ROUND(AVG(retard), 1) AS retard_moyen FROM livraisons GROUP BY ville ORDER BY retard_moyen DESC"
        return ("SELECT c.ville, ROUND(AVG(l.retard), 1) AS retard_moyen FROM livraisons l "
                "JOIN clients c ON c.id = l.client_id GROUP BY c.ville ORDER BY retard_moyen DESC")
    if "chauffeur" in q and ("retard" in q or moyen):
        return ("SELECT c.nom, ROUND(AVG(l.retard), 1) AS retard_moyen FROM livraisons l "
                "JOIN chauffeurs c ON c.id = l.chauffeur_id GROUP BY c.nom ORDER BY retard_moyen DESC")
    if "agence" in q:
        return ("SELECT c.agence, ROUND(AVG(l.retard), 1) AS retard_moyen FROM livraisons l "
                "JOIN chauffeurs c ON c.id = l.chauffeur_id GROUP BY c.agence ORDER BY retard_moyen DESC")
    if "plus gros retard" in q or "plus long retard" in q or "plus en retard" in q:
        return "SELECT id, retard FROM livraisons ORDER BY retard DESC LIMIT 1"
    if "combien" in q and "livraison" in q:
        return "SELECT COUNT(*) AS nombre FROM livraisons" + (" WHERE retard > 0" if "retard" in q else "")
    if "chiffre d'affaires" in q or "total" in q or ("prix" in q and "somme" in q):
        return "SELECT ROUND(SUM(prix), 2) AS total FROM livraisons"
    if "retard" in q and moyen:
        return "SELECT ROUND(AVG(retard), 1) AS retard_moyen FROM livraisons"
    return None


def _phrase_finale(resultat):
    import ast
    try:
        lignes = ast.literal_eval(resultat)
    except (ValueError, SyntaxError):
        try:
            lignes = json.loads(resultat)
        except ValueError:
            return f"Voici ce que j'ai trouvé : {resultat}"
    if isinstance(lignes, dict):
        return "D'après l'outil : " + ", ".join(f"{k} = {v}" for k, v in lignes.items()) + "."
    if isinstance(lignes, list) and lignes and isinstance(lignes[0], dict):
        if len(lignes) == 1 and len(lignes[0]) == 1:
            (k, v), = lignes[0].items()
            return f"D'après la base de livraisons : {k} = {v}."
        return "D'après la base de livraisons : " + " ; ".join(", ".join(f"{k} = {v}" for k, v in l.items()) for l in lignes) + "."
    return f"Voici ce que j'ai trouvé : {resultat}"
