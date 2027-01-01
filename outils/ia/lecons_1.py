"""Étapes 3 et 4 du module Ingénierie d'IA, refaites pour que l'élève code lui-même chaque brique :
des gabarits de prompt, la lecture et la validation du JSON, le classement des 200 réclamations
(un modèle classique contre un LLM), le découpage des documents, la recherche TF-IDF, le prompt RAG
et la vérification des citations. Les étapes 1 et 2 sont dans lecons_0.py."""
from commun import MODULE, A, D, E, F, att, autre, calc, exo, valeurs

L, EXOS, PARCOURS = [], {}, []
ETAPES = {
    3: ("Parler à un modèle", "Objectif : écrire un prompt précis, lire une réponse en JSON sans faire piéger, et dire quand un LLM bat un modèle classique."),
    4: ("Le RAG", "On codera soi-même la recherche dans les documents et le prompt qui fait répondre le modèle avec ses sources."),
}

CATS = '["retard", "colis_abime", "froid", "facture", "dangereux"]'


def lecon(id, etape, numero, titre, sujet, conseil, **k):
    L.append({"id": id, "module": MODULE, "etape": etape, "numero": numero, "titre": titre, **k})
    PARCOURS.append({"id": id, "module": MODULE, "etape": etape, "etape_titre": ETAPES[etape][0], "but": ETAPES[etape][1],
                     "numero": numero, "titre": titre, "sujet": sujet, "conseil": conseil})


# ====================================================================== 605 · le prompt
C605 = f'''import ia
import pandas as pd
llm = ia.LLM()
df = pd.read_csv("donnees/ia/reclamations.csv").head(20)
CATEGORIES = {CATS}
def prompt_vague(texte):
    return f"Quelle est la catégorie de cette réclamation ? Réclamation : {{texte}}"
def prompt_precis(texte):
    return f"Tu tries les réclamations d'un transporteur. Catégories : {{', '.join(CATEGORIES)}}.\\nRéponds uniquement par la catégorie, en un seul mot.\\nRéclamation : {{texte}}"
vague = llm.repondre(prompt_vague(df["texte"][0])).texte
precis = llm.repondre(prompt_precis(df["texte"][0])).texte
justes = sum(llm.repondre(prompt_precis(t)).texte == c for t, c in zip(df["texte"], df["categorie"]))
print("vague :", vague)
print("précis :", precis)
print(justes, "bonnes réponses sur", len(df))'''

DEBUT605 = C605.split("vague = llm")[0]
S605_COUT = DEBUT605 + '''r_vague = llm.repondre(prompt_vague(df["texte"][0]))
r_precis = llm.repondre(prompt_precis(df["texte"][0]))
ecart = r_precis.jetons_entree - r_vague.jetons_entree
print(r_vague.jetons_entree, r_precis.jetons_entree, ecart)'''
S605_SANS = DEBUT605 + '''def prompt_bavard(texte):
    return f"Tu tries les réclamations d'un transporteur. Catégories : {', '.join(CATEGORIES)}.\\nRéclamation : {texte}"
reponse = llm.repondre(prompt_bavard(df["texte"][0])).texte
est_categorie = reponse in CATEGORIES
print(reponse, est_categorie)'''
S605_TOUT = DEBUT605.replace('.head(20)', '') + '''predites = [llm.repondre(prompt_precis(t)).texte for t in df["texte"]]
exactitude = sum(p == c for p, c in zip(predites, df["categorie"])) / len(df)
print(exactitude)'''
S605_ERREURS = DEBUT605.replace('.head(20)', '') + '''df["predite"] = [llm.repondre(prompt_precis(t)).texte for t in df["texte"]]
erreurs = df[df["predite"] != df["categorie"]]
nb_erreurs = len(erreurs)
piege = erreurs["predite"].value_counts().idxmax()
print(nb_erreurs, piege)
print(erreurs[["texte", "categorie"]].head())'''
S605_EXEMPLES = DEBUT605.replace('.head(20)', '') + '''def prompt_exemples(texte, exemples):
    lignes = "\\n".join(f"Réclamation : {t} -> {c}" for t, c in exemples)
    return f"Tu tries les réclamations d'un transporteur. Catégories : {', '.join(CATEGORIES)}.\\nRéponds uniquement par la catégorie.\\nExemples :\\n{lignes}\\n\\nRéclamation : {texte}"
df["predite"] = [llm.repondre(prompt_precis(t)).texte for t in df["texte"]]
erreurs = df[df["predite"] != df["categorie"]]
exemples = list(zip(erreurs["texte"][:3], erreurs["categorie"][:3]))
predites = [llm.repondre(prompt_exemples(t, exemples)).texte for t in df["texte"]]
exactitude_exemples = sum(p == c for p, c in zip(predites, df["categorie"])) / len(df)
print(exactitude_exemples)'''
S605_ECRIRE = '''import ia
llm = ia.LLM()
def fabriquer_prompt(texte, categories):
    return f"Tu tries les réclamations d'un transporteur. Catégories : {', '.join(categories)}.\\nRéponds uniquement par la catégorie.\\nRéclamation : {texte}"
def classer(texte, categories):
    return llm.repondre(fabriquer_prompt(texte, categories)).texte
print(classer("Le frigo est en panne", ["froid", "retard"]))'''

lecon(605, 3, 1, "Pourquoi un prompt précis donne-t-il une meilleure réponse ?", "Gabarit de prompt, consignes, exemples (few-shot)", "l'étape 1 du module",
      etapes_max=6000,
      intro="Un LLM fait ce qu'on lui demande, pas ce qu'on veut dire. À la question « quelle est la catégorie ? », il invente ses propres catégories et fait des phrases ; le code ne peut rien en faire. "
            "Un bon prompt dit le rôle, la liste exacte des réponses permises et le format. On va écrire des gabarits de prompt sous forme de fonctions, les comparer sur des réclamations, puis corriger les erreurs avec des exemples.",
      deja="Les fonctions, les f-strings et pandas.",
      nouveau="Le gabarit de prompt, la liste fermée de réponses, la consigne de format, et les exemples dans le prompt (few-shot).",
      code=C605,
      explications={
          "1": E("La bibliothèque d'IA de l'appli, pour son modèle de langage.", [], "ia.LLM n'existe pas."),
          "2": E("pandas, pour les réclamations.", [], "pd.read_csv n'existe pas."),
          "3": E("Le modèle. Il est simulé : il répond tout de suite, toujours pareil, et il a les défauts des vrais modèles.", [["ia.LLM()", "un modèle de langage ; ia.LLM(\"vrai\") pour un vrai, avec une clé dans .env"]], "il n'y a personne à qui parler."),
          "4": E("Les 20 premières réclamations, avec leur vraie catégorie.", [[".head(20)", "les 20 premières lignes"]], "il n'y a rien à classer."),
          "5": E("La liste fermée des réponses permises.", [], "le modèle ne saurait pas quelles réponses sont attendues."),
          "6": E("Un gabarit vague : une fonction qui fabrique le prompt pour n'importe quel texte.", [["def prompt_vague(texte):", "un prompt par réclamation, toujours construit pareil"]], "il faudrait réécrire le prompt à la main pour chaque message."),
          "7": E("Poser seulement la question. Le modèle ne connaît ni les catégories ni le format attendu.", [["f\"… {texte}\"", "insère le texte de la réclamation"]], "la fonction ne renverrait rien."),
          "8": E("Un gabarit précis.", [], "on ne pourrait pas comparer."),
          "9": E("Trois informations : le rôle (« tu tries les réclamations d'un transporteur »), la liste exacte des catégories, et le format (« uniquement la catégorie, en un seul mot »).", [["', '.join(CATEGORIES)", "retard, colis_abime, froid…"], ["\\n", "un retour à la ligne dans le texte"]], "le modèle répondrait à sa façon."),
          "10": E("Réponse au prompt vague, pour la première réclamation.", [[".texte", "le texte de la réponse du modèle"]], "on ne voit pas l'effet d'un prompt vague."),
          "11": E("Réponse au prompt précis, pour la même réclamation.", [], "on ne voit pas l'effet d'un prompt précis."),
          "12": E("Compter les bonnes réponses du prompt précis sur les 20 réclamations : une réponse est juste si elle est exactement la vraie catégorie.", [["sum(… == …)", "compte les True"], ["zip(textes, categories)", "avance dans les deux colonnes ensemble"]], "on ne mesure rien."),
          "13": E("Une phrase, avec une catégorie inventée : impossible à ranger dans un tableau.", [], "on ne voit pas la réponse vague."),
          "14": E("Un seul mot, de la liste : le code peut s'en servir.", [], "on ne voit pas la réponse précise."),
          "15": E("Pas 20 sur 20 : certaines réclamations piègent le modèle. Les exercices montrent lesquelles, et comment les corriger.", [], "on ne voit pas le score."),
      },
      deviner=[
          D("Le prompt vague ne donne pas la liste des catégories.", "llm.repondre(prompt_vague(…))", "Que répond le modèle ?",
            [("Une des 5 catégories, exactement", "Non : il ne les connaît pas ; il ne peut pas les deviner."),
             ("Une phrase, avec une catégorie qu'il invente, comme « Colis endommagé »", "Oui : c'est raisonnable pour un humain, inutilisable pour un programme qui attend colis_abime."),
             ("Rien", "Non : un LLM répond toujours quelque chose.")], 1),
          D("Le prompt précis dit « Réponds uniquement par la catégorie, en un seul mot ».", "llm.repondre(prompt_precis(…)).texte", "Pourquoi cette phrase compte-t-elle autant ?",
            [("Parce que sans elle, le modèle ajoute des phrases autour de la catégorie", "Oui : « La catégorie est : retard. Le client semble… » n'est pas égal à « retard ». Le test == échouerait."),
             ("Parce qu'elle rend le modèle plus intelligent", "Non : elle ne change que la forme de la réponse."),
             ("Elle ne compte pas", "Non : l'exercice 2 montre ce qui se passe sans elle.")], 0),
          D("On remplace le prompt vague par un gabarit précis, plus long.", "prompt_precis(texte)", "Que devient le coût de chaque appel ?",
            [("Il augmente un peu : le prompt a plus de tokens", "Oui : chaque mot de consigne est payé à chaque appel. Sur 10 000 réclamations par mois, une consigne trop longue coûte cher."),
             ("Il baisse", "Non : plus de texte, plus de tokens."),
             ("Il ne change pas", "Non : on paie au token.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque : la liste des catégories dans le prompt, puis la comparaison avec la vraie catégorie.",
                 "code": C605.replace("{', '.join(CATEGORIES)}", "{', '.join(___)}").replace(".texte == c for t, c", ".texte ___ c for t, c"),
                 "trous": [{"ok": ["CATEGORIES"], "indice": "Premier trou : la liste des réponses permises."},
                           {"ok": ["=="], "indice": "Deuxième trou : on compare la réponse et la vraie catégorie."}],
                 "bravo": "C'est juste : un gabarit de prompt, c'est une fonction comme une autre."},
      reparer=[
          {"consigne": "Ce code ne plante pas, mais il ne trouve aucune bonne réponse : 0 sur 20. Lire ce que répond le modèle, puis regarder le gabarit précis.",
           "code": C605.replace("\\nRéponds uniquement par la catégorie, en un seul mot.", ""),
           "exercice": A(C605, ["justes"], "Réparé : sans la consigne de format, le modèle fait des phrases, et une phrase n'est jamais égale à « retard ».", affiche=["justes"])},
          {"consigne": "Ce code ne plante pas, mais il ne trouve aucune bonne réponse. Regarder ce que compare la ligne 12.",
           "code": C605.replace("llm.repondre(prompt_precis(t)).texte == c for", "llm.repondre(prompt_precis(t)) == c for"),
           "exercice": A(C605, ["justes"], "Réparé : llm.repondre renvoie un objet réponse (texte, jetons, coût) ; c'est son .texte qu'il faut comparer.")},
      ],
      ecrire={"consigne": "Écrire une fonction fabriquer_prompt(texte, categories) qui renvoie un prompt précis pour classer texte parmi la liste categories : le modèle doit répondre par un seul mot de la liste. Puis écrire classer(texte, categories), qui renvoie le texte de la réponse du modèle (llm = ia.LLM(), créé en dehors des fonctions) à ce prompt.",
              "indices": ["Reprendre prompt_precis, mais utilise le paramètre categories au lieu de CATEGORIES.", "', '.join(categories) écrit la liste dans le texte.", "N'oublie pas « Réclamation : » devant le texte, et la consigne de format.", "classer : return llm.repondre(fabriquer_prompt(texte, categories)).texte"],
              "solution": S605_ECRIRE,
              "exercice": F(S605_ECRIRE, ['classer("Le frigo est en panne", ["froid", "retard"])',
                                         'classer("Le prix facturé est faux", ["facture", "retard", "froid"])',
                                         'classer("Bidon inflammable sans étiquette", ["dangereux", "colis_abime"])'],
                            "C'est juste : le prompt marche avec n'importe quelle liste de catégories.")},
      )
EXOS[605] = [
    exo("Le prix de la précision", "Pour la première réclamation, ranger dans r_vague et r_precis les réponses complètes (sans .texte) aux deux prompts, puis dans ecart la différence de tokens d'entrée (r_precis.jetons_entree − r_vague.jetons_entree). Les afficher.",
        "Une réponse a .jetons_entree, .jetons_sortie et .cout.", S605_COUT, "Une consigne précise coûte quelques tokens de plus à chaque appel ; une réponse inutilisable coûte bien plus cher.",
        calc(S605_COUT, ["ecart"], {"ecart": "Faire la différence des jetons_entree des deux réponses."}, "C'est juste."), 1, "Facile", code=DEBUT605),
    exo("Sans « uniquement »", "Écrire prompt_bavard(texte) : le prompt précis, mais sans la phrase sur le format. Ranger la réponse (le texte) pour la première réclamation dans reponse, et dans est_categorie le test reponse in CATEGORIES. Afficher les deux.",
        "Recopier prompt_precis et enlever la deuxième ligne de consigne.", S605_SANS,
        "La bonne catégorie est dans la phrase, mais la phrase n'est pas une catégorie. Le code devrait la chercher dedans, ce qui est fragile : mieux vaut exiger le format.",
        A(S605_SANS, ["reponse", "est_categorie"], "C'est juste : est_categorie vaut False.", affiche=["reponse"]), 2, "Facile", code=DEBUT605),
    exo("Sur les 200 réclamations", "Enlever .head(20) pour garder les 200 réclamations. Ranger dans predites la réponse du prompt précis pour chacune, puis dans exactitude la part de bonnes réponses. L'afficher.",
        "sum(p == c for p, c in zip(predites, df[\"categorie\"])) / len(df)", S605_TOUT,
        "Mesurer sur 200 messages, pas sur 3 essais à la main : c'est la seule façon de savoir si un prompt est bon.",
        calc(S605_TOUT, ["exactitude"], {"exactitude": "Diviser le nombre de bonnes réponses par 200."}, "C'est juste."), 3, "Moyen", code=DEBUT605.replace('.head(20)', '')),
    exo("Lire les erreurs", "Sur les 200 réclamations, ajouter une colonne predite (la réponse du prompt précis). Ranger dans erreurs les lignes où predite diffère de categorie, dans nb_erreurs leur nombre, et dans piege la catégorie que le modèle répond le plus souvent à tort. Les afficher, avec quelques textes d'erreurs.",
        "erreurs[\"predite\"].value_counts().idxmax()", S605_ERREURS,
        "Lire les textes : ils contiennent tous « livraison » ou « livré ». Le modèle s'accroche à ce mot et répond « retard ». Lire les erreurs, c'est le travail principal quand on améliore un prompt.",
        A(S605_ERREURS, ["nb_erreurs", "piege"], "C'est juste.", affiche=["piege"]), 4, "Moyen", code=DEBUT605.replace('.head(20)', '')),
    exo("Des exemples ciblés", "Écrire prompt_exemples(texte, exemples) : le prompt précis, suivi d'une ligne « Exemples : », puis une ligne « Réclamation : <texte> -> <catégorie> » par exemple, puis la réclamation à classer. Prendre comme exemples les 3 premières erreurs de l'exercice précédent (avec leur vraie catégorie), et ranger dans exactitude_exemples la part de bonnes réponses sur les 200. L'afficher.",
        "exemples = list(zip(erreurs[\"texte\"][:3], erreurs[\"categorie\"][:3]))", S605_EXEMPLES,
        "De 0,885 à 0,97 avec trois exemples bien choisis, pris parmi les erreurs. C'est le « few-shot prompting ». Attention : ici, on note sur les mêmes 200 messages ; la leçon 619 refait la mesure honnêtement, sur des messages mis de côté.",
        calc(S605_EXEMPLES, ["exactitude_exemples"], {"exactitude_exemples": "Mettre les 3 premières erreurs en exemples, puis mesurer sur les 200."}, "C'est juste : presque tous les pièges sont corrigés."), 5, "Difficile", code=DEBUT605.replace('.head(20)', '')),
    exo("Un message hors sujet", "Classe avec le prompt précis le message « Bonjour, quels sont vos horaires d'ouverture ? ». Ranger la réponse dans reponse, et dans est_permise le test reponse in CATEGORIES. Afficher les deux.",
        "llm.repondre(prompt_precis(\"…\")).texte", DEBUT605 + '''reponse = llm.repondre(prompt_precis("Bonjour, quels sont vos horaires d'ouverture ?")).texte
est_permise = reponse in CATEGORIES
print(reponse, est_permise)''',
        "Le modèle répond « autre », qui n'est pas dans la liste : même avec une liste fermée, un LLM peut en sortir. Le code doit toujours vérifier la réponse, c'est la leçon suivante.",
        A(DEBUT605 + '''reponse = llm.repondre(prompt_precis("Bonjour, quels sont vos horaires d'ouverture ?")).texte
est_permise = reponse in CATEGORIES
print(reponse, est_permise)''', ["reponse", "est_permise"], "C'est juste : est_permise vaut False.", affiche=["reponse"]), 6, "Facile", code=DEBUT605),
]

# ====================================================================== 606 · le JSON
C606 = '''import ia
import json
import re
llm = ia.LLM()
texte = "Bonjour, le colis est arrivé écrasé. C'est urgent."
prompt = f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds en JSON avec les clés categorie et urgent.\\nRéclamation : {texte}"
brut = llm.repondre(prompt).texte
def extraire_json(reponse):
    bloc = re.search(r"\\{.*\\}", reponse, re.S)
    if bloc is None:
        return None
    try:
        return json.loads(bloc.group())
    except json.JSONDecodeError:
        return None
donnees = extraire_json(brut)
print(brut)
print(donnees["categorie"], donnees["urgent"])'''

DEBUT606 = C606.split("donnees = extraire_json(brut)")[0]
S606_ECRIRE = f'''CATEGORIES = {CATS}
def valider(d):
    problemes = []
    if not isinstance(d, dict):
        return ["pas un dictionnaire"]
    for cle in ("categorie", "urgent"):
        if cle not in d:
            problemes.append("il manque " + cle)
    if "categorie" in d and d["categorie"] not in CATEGORIES:
        problemes.append("catégorie inconnue")
    if "urgent" in d and not isinstance(d["urgent"], bool):
        problemes.append("urgent n'est pas vrai ou faux")
    return problemes
print(valider({{"categorie": "froid", "urgent": True}}))'''
S606_UNIQ = '''import ia
import json
llm = ia.LLM()
texte = "Bonjour, le colis est arrivé écrasé. C'est urgent."
prompt = f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement en JSON avec les clés categorie et urgent.\\nRéclamation : {texte}"
brut = llm.repondre(prompt).texte
donnees = json.loads(brut)
categorie = donnees["categorie"]
print(brut, categorie)'''
S606_CLES = DEBUT606.replace("Répondre en JSON avec les clés categorie et urgent.", "Répondre en JSON.") + '''donnees = extraire_json(brut)
cles = list(donnees)
print(cles)'''
S606_TOUT = DEBUT606.replace('texte = "Bonjour, le colis est arrivé écrasé. C\'est urgent."\nprompt = f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds en JSON avec les clés categorie et urgent.\\nRéclamation : {texte}"\nbrut = llm.repondre(prompt).texte\n', '') + '''import pandas as pd
df = pd.read_csv("donnees/ia/reclamations.csv")
def classer(texte):
    prompt = f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds en JSON avec les clés categorie et urgent.\\nRéclamation : {texte}"
    return extraire_json(llm.repondre(prompt).texte)
resultats = [classer(t) for t in df["texte"]]
nb_urgents = sum(r["urgent"] for r in resultats)
print(nb_urgents)'''
D606_SUR = DEBUT606 + S606_ECRIRE.split("print(")[0]
S606_SUR = D606_SUR + '''def classer_sur(texte):
    prompt = f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement en JSON avec les clés categorie et urgent.\\nRéclamation : {texte}"
    d = extraire_json(llm.repondre(prompt).texte)
    if d is None or valider(d):
        return "a_verifier"
    return d["categorie"]
print(classer_sur("Bonjour, quels sont vos horaires ?"))'''
S606_REPART = S606_TOUT.replace('''nb_urgents = sum(r["urgent"] for r in resultats)
print(nb_urgents)''', '''repartition = pd.Series([r["categorie"] for r in resultats]).value_counts().to_dict()
print(repartition)''')
S606_JETONS = '''import ia
llm = ia.LLM()
texte = "Bonjour, le colis est arrivé écrasé. C'est urgent."
mot = llm.repondre(f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement par la catégorie.\\nRéclamation : {texte}")
js = llm.repondre(f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement en JSON avec les clés categorie et urgent.\\nRéclamation : {texte}")
surcout = js.jetons_sortie - mot.jetons_sortie
print(mot.jetons_sortie, js.jetons_sortie, surcout)'''

lecon(606, 3, 2, "Comment obtenir une réponse que le code peut utiliser ?", "JSON, extraction, validation, try/except", "la leçon précédente",
      etapes_max=6000,
      intro="Pour ranger une réclamation dans un tableau, il faut plusieurs champs : la catégorie, l'urgence. On demande du JSON. Mais un modèle ajoute souvent du texte autour, se trompe de nom de clé ou invente une valeur. "
            "On va écrire le code qui extrait le JSON d'une réponse, le lit sans planter, et le valide avant de s'en servir. C'est la partie la plus importante d'une application avec un LLM.",
      deja="Les dictionnaires, try/except et les expressions régulières (re).",
      nouveau="json.loads, l'extraction d'un bloc JSON, JSONDecodeError, et la validation des clés et des valeurs.",
      code=C606,
      explications={
          "1": E("La bibliothèque d'IA de l'appli.", [], "ia.LLM n'existe pas."),
          "2": E("json lit un texte JSON et le transforme en dictionnaire Python.", [["import json", "json.loads(texte) → dictionnaire"]], "json.loads n'existe pas."),
          "3": E("re, pour trouver le bloc JSON au milieu du texte.", [], "re.search n'existe pas."),
          "4": E("Le modèle.", [], "il n'y a personne à qui parler."),
          "5": E("La réclamation à analyser.", [], "il n'y a rien à analyser."),
          "6": E("Le prompt demande du JSON et donne le nom exact des clés.", [["Répondre en JSON avec les clés …", "nommer les clés évite qu'il invente « Catégorie » ou « Urgence »"]], "le modèle ne saurait pas quels champs remplir."),
          "7": E("La réponse brute : du texte, avec le JSON au milieu, entre ```json et ```.", [], "il n'y a rien à lire."),
          "8": E("Une fonction qui sort le JSON d'une réponse, ou None si c'est impossible.", [], "on recopierait ce code à chaque appel."),
          "9": E("Chercher le premier { et le dernier } : c'est le bloc JSON, même s'il y a du texte autour.", [["r\"\\{.*\\}\"", "une accolade, n'importe quoi, une accolade"], ["re.S", "le point accepte aussi les retours à la ligne"]], "json.loads recevrait aussi « Voici ma classification » et planterait."),
          "10": E("Si aucune accolade n'est trouvée, la fonction renverra None (la ligne 11 ne s'exécute pas ici, car le bloc existe).", [["if bloc is None:", "aucune correspondance"]], "on appellerait .group() sur None : plantage."),
          "12": E("Essayer de lire le JSON. S'il est mal formé, Python lèvera une JSONDecodeError, attrapée par except (lignes 14 et 15, pas jouées ici).", [["try:", "essaie, et si ça plante…"]], "un JSON mal formé arrêterait tout le programme."),
          "13": E("Lit le bloc et renvoie le dictionnaire.", [["json.loads(…)", "texte JSON → dictionnaire"], ["bloc.group()", "le texte trouvé"]], "on n'aurait que du texte."),
          "16": E("Le dictionnaire de la réponse.", [], "on n'a rien à utiliser."),
          "17": E("La réponse brute : du texte avant et après le JSON. json.loads(brut) planterait.", [], "on ne voit pas pourquoi il faut extraire."),
          "18": E("Les deux champs, prêts à ranger dans un tableau : colis_abime et True.", [], "on ne voit pas le résultat."),
      },
      deviner=[
          D("La réponse brute commence par « Voici ma classification : ».", "json.loads(brut)", "Que fait json.loads sur la réponse entière ?",
            [("Il plante : ce n'est pas du JSON, à cause du texte autour", "Oui : json.loads exige un texte qui est entièrement du JSON. D'où l'extraction du bloc entre accolades."),
             ("Il ignore le texte en trop", "Non : il est très strict."),
             ("Il renvoie None", "Non : il lève une erreur, json.JSONDecodeError.")], 0),
          D("Le prompt dit seulement « Réponds en JSON », sans nommer les clés.", "donnees[\"categorie\"]", "Que risque-t-il de se passer ?",
            [("Le modèle choisit ses propres noms de clés, et donnees[\"categorie\"] plante avec une KeyError", "Oui : il écrit « Catégorie » ou « category ». L'exercice 2 le montre."),
             ("Rien : il devine toujours les bons noms", "Non : il ne lit pas le code."),
             ("Il refuse de répondre", "Non.")], 0),
          D("Un message hors sujet : le modèle répond {\"categorie\": \"autre\", \"urgent\": false}.", "valider(donnees)", "Le JSON est bien formé. Est-il bon pour autant ?",
            [("Oui : json.loads a marché", "Non : un JSON lisible peut contenir une valeur interdite."),
             ("Non : « autre » n'est pas dans la liste ; il faut le refuser, ou le faire vérifier par une personne", "Oui : on valide le format, puis les valeurs. C'est la règle : ne jamais faire confiance à une sortie de modèle sans la vérifier."),
             ("Ça dépend du modèle", "Non : c'est au code de vérifier, quel que soit le modèle.")], 1),
      ],
      completer={"consigne": "Remplir ce qui manque : la lecture du JSON, puis l'erreur à attraper.",
                 "code": C606.replace("return json.loads(bloc.group())", "return json.___(bloc.group())").replace("except json.JSONDecodeError:", "except json.___:"),
                 "trous": [{"ok": ["loads"], "indice": "Premier trou : la fonction qui lit un texte JSON (load string)."},
                           {"ok": ["JSONDecodeError"], "indice": "Deuxième trou : l'erreur levée quand le JSON est mal formé."}],
                 "bravo": "C'est juste : extraire, lire sans planter, puis valider."},
      reparer=[
          {"consigne": "Ce code plante en lisant la réponse. Lire l'erreur : json.loads reçoit-il du JSON pur ?",
           "code": C606.replace("donnees = extraire_json(brut)", "donnees = json.loads(brut)"),
           "exercice": A(C606, ["donnees"], "Réparé : la réponse contient du texte autour du JSON. extraire_json garde seulement le bloc entre accolades.")},
          {"consigne": "Ce code plante sur la dernière ligne : KeyError. Comparer les clés demandées dans le prompt et celles qu'on lit.",
           "code": C606.replace("Répondre en JSON avec les clés categorie et urgent.", "Répondre en JSON."),
           "exercice": A(C606, ["donnees"], "Réparé : sans les noms exacts dans le prompt, le modèle choisit « Catégorie » et « Urgence ». Nommer toujours les clés.")},
      ],
      ecrire={"consigne": "Écrire une fonction valider(d) qui renvoie la liste des problèmes d'une réponse déjà lue (une liste vide si tout va bien) : [\"pas un dictionnaire\"] si d n'est pas un dictionnaire ; sinon « il manque categorie » ou « il manque urgent » pour chaque clé absente, « catégorie inconnue » si la catégorie n'est pas dans la liste, et « urgent n'est pas vrai ou faux » si urgent n'est pas un booléen.",
              "indices": ["isinstance(d, dict) et isinstance(d[\"urgent\"], bool)", "Vérifier d'abord les clés, puis les valeurs des clés présentes.", "Créer CATEGORIES en haut, avec les 5 catégories."],
              "solution": S606_ECRIRE,
              "exercice": F(S606_ECRIRE, ['valider({"categorie": "froid", "urgent": True})', 'valider({"categorie": "autre", "urgent": False})', 'valider({"Catégorie": "froid", "Urgence": "oui"})',
                                         'valider({"categorie": "retard", "urgent": "oui"})', 'valider(None)'],
                            "C'est juste : avec extraire_json et valider, aucune réponse bizarre ne passe dans le tableau.")},
      )
EXOS[606] = [
    exo("Du JSON pur", "Ajouter « uniquement » dans le prompt (« Réponds uniquement en JSON avec les clés categorie et urgent. »). Lire alors la réponse directement avec json.loads, et ranger la catégorie dans categorie. L'afficher.",
        "Avec « uniquement », la réponse est du JSON pur : json.loads(brut) marche.", S606_UNIQ,
        "Mieux vaut demander un format strict ET garder extraire_json : un vrai modèle respecte la consigne presque toujours, pas toujours.",
        A(S606_UNIQ, ["categorie"], "C'est juste.", affiche=["categorie"]), 1, "Facile"),
    exo("Les clés choisies par le modèle", "Avec le code de départ, mais un prompt qui dit seulement « Réponds en JSON. », range dans cles la liste des clés du JSON extrait. L'afficher.",
        "list(donnees) donne la liste des clés d'un dictionnaire.", S606_CLES, "Le modèle a choisi « Catégorie » et « Urgence », avec une majuscule et un accent, et « oui » au lieu de True. Nommer toujours les clés et leur type dans le prompt.",
        A(S606_CLES, ["cles"], "C'est juste."), 2, "Facile", code=DEBUT606.replace("Répondre en JSON avec les clés categorie et urgent.", "Répondre en JSON.")),
    exo("Les urgences du jour", "Écrire classer(texte), qui renvoie le dictionnaire extrait de la réponse JSON, et l'appliquer aux 200 réclamations (donnees/ia/reclamations.csv). Ranger dans nb_urgents le nombre de réclamations urgentes. L'afficher.",
        "sum(r[\"urgent\"] for r in resultats) : True compte pour 1.", S606_TOUT,
        "Un tri automatique des urgences : c'est une des premières choses qu'une entreprise demande à un LLM.",
        A(S606_TOUT, ["nb_urgents"], "C'est juste.", affiche=["nb_urgents"]), 3, "Moyen", code=DEBUT606.split("texte = ")[0] + "import pandas as pd\n"),
    exo("Classer sans se faire piéger", "Avec extraire_json et valider (dans le code de départ), écrire classer_sur(texte) : elle demande du JSON (clés categorie et urgent), puis renvoie la catégorie si la réponse est lisible et valide, et \"a_verifier\" sinon.",
        "if d is None or valider(d): return \"a_verifier\" ; une liste non vide compte comme vraie.", S606_SUR,
        "« a_verifier » envoie le message à une personne. Un bon système avec un LLM sait dire quand il ne sait pas.",
        F(S606_SUR, ['classer_sur("Bonjour, quels sont vos horaires ?")', 'classer_sur("Le frigo du camion est en panne")', 'classer_sur("La facture compte deux fois la livraison")'], "C'est juste."), 4, "Moyen", code=D606_SUR),
    exo("La répartition des réclamations", "Sur les 200 réclamations, avec classer (comme dans l'exercice 3), range dans repartition un dictionnaire {catégorie: nombre de réclamations}, selon le modèle. L'afficher.",
        "pd.Series([r[\"categorie\"] for r in resultats]).value_counts().to_dict()", S606_REPART,
        "Comparer avec les vraies catégories (40 chacune) : « retard » est trop grand, à cause du piège du mot « livraison » vu à la leçon précédente.",
        A(S606_REPART, ["repartition"], "C'est juste."), 5, "Difficile", code=DEBUT606.split("texte = ")[0] + "import pandas as pd\n"),
    exo("Ce que coûte le JSON", "Pour la même réclamation, demander une fois la catégorie seule (« Réponds uniquement par la catégorie. ») et une fois le JSON pur. Ranger dans surcout la différence de tokens de sortie (JSON − catégorie seule). L'afficher.",
        "Une réponse a .jetons_sortie.", S606_JETONS, "Le JSON coûte quelques tokens de sortie en plus, les plus chers. Ne demande que les champs dont on a vraiment besoin.",
        calc(S606_JETONS, ["surcout"], {"surcout": "js.jetons_sortie - mot.jetons_sortie"}, "C'est juste."), 6, "Facile"),
]

# ====================================================================== 619 · modèle classique ou LLM
C619 = '''import ia
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
df = pd.read_csv("donnees/ia/reclamations.csv")
train, test = train_test_split(df, test_size=50, stratify=df["categorie"], random_state=0)
n_par_categorie = 2
petit = train.groupby("categorie").head(n_par_categorie)
vec = TfidfVectorizer()
modele = LogisticRegression(max_iter=1000).fit(vec.fit_transform(petit["texte"]), petit["categorie"])
exact_ml = (modele.predict(vec.transform(test["texte"])) == test["categorie"]).mean()
llm = ia.LLM()
def classer(texte):
    prompt = f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement par la catégorie.\\nRéclamation : {texte}"
    return llm.repondre(prompt).texte
predites = [classer(t) for t in test["texte"]]
exact_llm = (pd.Series(predites, index=test.index) == test["categorie"]).mean()
print(len(petit), "exemples pour le modèle classique :", exact_ml)
print("LLM, sans aucun exemple :", exact_llm)'''

DEBUT619 = C619.split("print(len(petit)")[0]
SPLIT619 = C619.split("n_par_categorie = 2")[0]
S619_ECRIRE = SPLIT619 + '''vec = TfidfVectorizer()
modele = LogisticRegression(max_iter=1000).fit(vec.fit_transform(train["texte"]), train["categorie"])
exact_ml_complet = (modele.predict(vec.transform(test["texte"])) == test["categorie"]).mean()
print(exact_ml_complet)'''
S619_COUT = DEBUT619 + '''cout_test = sum(llm.repondre(f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement par la catégorie.\\nRéclamation : {t}").cout for t in test["texte"])
cout_mois = cout_test / len(test) * 10000
print(cout_test, cout_mois)'''
S619_COURBE = SPLIT619 + '''courbe = []
for n in [1, 2, 5, 10, 30]:
    petit = train.groupby("categorie").head(n)
    vec = TfidfVectorizer()
    modele = LogisticRegression(max_iter=1000).fit(vec.fit_transform(petit["texte"]), petit["categorie"])
    courbe.append(float((modele.predict(vec.transform(test["texte"])) == test["categorie"]).mean()))
print(courbe)'''
S619_ERR = DEBUT619 + '''resultat = pd.DataFrame({"vraie": test["categorie"], "llm": predites})
erreurs = resultat[resultat["vraie"] != resultat["llm"]]
nb_erreurs_llm = len(erreurs)
confusion = pd.crosstab(resultat["vraie"], resultat["llm"])
print(confusion)
print(nb_erreurs_llm)'''
S619_FEW = DEBUT619 + '''pieges = train[[classer(t) != c for t, c in zip(train["texte"], train["categorie"])]].head(3)
lignes = "\\n".join(f"Réclamation : {t} -> {c}" for t, c in zip(pieges["texte"], pieges["categorie"]))
def classer_exemples(texte):
    prompt = f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement par la catégorie.\\nExemples :\\n{lignes}\\n\\nRéclamation : {texte}"
    return llm.repondre(prompt).texte
exact_few = (pd.Series([classer_exemples(t) for t in test["texte"]], index=test.index) == test["categorie"]).mean()
print(exact_few)'''
S619_HYBRIDE = DEBUT619 + '''grand = train.groupby("categorie").head(10)
vec2 = TfidfVectorizer()
modele2 = LogisticRegression(max_iter=1000).fit(vec2.fit_transform(grand["texte"]), grand["categorie"])
probas = modele2.predict_proba(vec2.transform(test["texte"]))
choix = []
nb_appels = 0
for texte, p in zip(test["texte"], probas):
    if p.max() >= 0.3:
        choix.append(modele2.classes_[p.argmax()])
    else:
        choix.append(classer(texte))
        nb_appels += 1
exact_hybride = (pd.Series(choix, index=test.index) == test["categorie"]).mean()
print(exact_hybride, nb_appels)'''

lecon(619, 3, 3, "Pour classer des réclamations, faut-il un LLM ou un modèle classique ?", "TF-IDF et régression logistique contre LLM, exactitude et coût", "la leçon précédente et le module Machine learning",
      etapes_max=6000,
      curseurs=[{"nom": "n_par_categorie", "min": 1, "max": 30, "pas": 1, "decimales": 0, "ligne": 8, "aide": "Le nombre de réclamations étiquetées par catégorie pour entraîner le modèle classique."}],
      intro="Un LLM n'est pas toujours le bon outil. Un modèle classique (TF-IDF et régression logistique, vus en Machine learning) est gratuit, rapide et prévisible, mais il lui faut des exemples étiquetés. Un LLM classe sans aucun exemple, mais chaque appel coûte. "
            "On va les mettre face à face sur les mêmes 50 réclamations de test, et trouver à partir de combien d'exemples le modèle classique gagne. C'est la question que pose un ingénieur en IA avant chaque projet.",
      deja="train_test_split, la régression logistique, TfidfVectorizer, et le prompt précis.",
      nouveau="Comparer honnêtement un modèle classique et un LLM : même jeu de test, exactitude, coût, et nombre d'exemples nécessaires.",
      code=C619,
      explications={
          "1": E("La bibliothèque d'IA de l'appli.", [], "ia.LLM n'existe pas."),
          "2": E("pandas.", [], "pd.read_csv n'existe pas."),
          "3": E("TF-IDF transforme un texte en nombres : un poids par mot, d'autant plus grand que le mot est rare dans les autres textes.", [["TfidfVectorizer", "texte → vecteur de poids des mots"]], "le modèle classique ne pourrait pas lire du texte."),
          "4": E("La régression logistique, comme dans le module Machine learning, avec 5 classes.", [], "il n'y aurait pas de modèle classique."),
          "5": E("Pour séparer les données d'entraînement et de test.", [], "train_test_split n'existe pas."),
          "6": E("Les 200 réclamations.", [], "il n'y a rien à classer."),
          "7": E("50 réclamations de test, mises de côté, avec la même proportion de chaque catégorie. Les deux modèles seront notés sur elles : la comparaison est honnête.", [["stratify=…", "10 de chaque catégorie"], ["random_state=0", "toujours le même tirage"]], "les deux modèles ne seraient pas notés sur les mêmes messages."),
          "8": E("Combien de réclamations étiquetées on donne au modèle classique, par catégorie. Déplacer le curseur.", [], "on ne pourrait pas faire varier les exemples."),
          "9": E("Les n premières réclamations de chaque catégorie de train.", [[".groupby(…).head(n)", "n lignes par groupe"]], "le modèle classique n'aurait rien pour apprendre."),
          "10": E("Le TF-IDF, encore vide.", [], "les textes resteraient du texte."),
          "11": E("Apprend le vocabulaire sur les exemples, les transforme en nombres, et entraîne la régression logistique.", [["fit_transform", "apprend le vocabulaire et transforme"], [".fit(X, y)", "entraîne"]], "il n'y aurait pas de modèle."),
          "12": E("L'exactitude du modèle classique sur les 50 réclamations de test.", [["vec.transform", "transforme avec le vocabulaire déjà appris, sans rien réapprendre"]], "on ne pourrait pas comparer."),
          "13": E("Le modèle de langage.", [], "il n'y a pas de LLM."),
          "14": E("Le classement par le LLM : le prompt précis de la leçon 605, sans aucun exemple.", [], "le LLM ne pourrait pas classer."),
          "15": E("La consigne, la liste fermée et le format.", [], "le modèle répondrait à sa façon."),
          "16": E("Le texte de la réponse.", [], "la fonction ne renverrait rien."),
          "17": E("Le LLM classe les 50 réclamations de test.", [], "il n'y aurait pas de prédictions."),
          "18": E("Son exactitude, sur les mêmes réclamations.", [["pd.Series(…, index=test.index)", "aligne les prédictions sur les lignes de test"]], "on ne pourrait pas comparer."),
          "19": E("Avec 10 exemples, le modèle classique se trompe beaucoup.", [], "on ne voit pas le score du modèle classique."),
          "20": E("Le LLM fait 9 sur 10 sans aucun exemple. Monter le curseur : entre 10 et 30 exemples par catégorie, le modèle classique le rattrape, puis le dépasse, gratuitement.", [], "on ne voit pas le score du LLM."),
      },
      deviner=[
          D("Le modèle classique n'a que 2 exemples par catégorie.", "exact_ml", "Que peut-on attendre ?",
            [("Un score faible : il n'a vu presque aucun mot de chaque catégorie", "Oui : avec 10 phrases, la plupart des mots des réclamations de test lui sont inconnus."),
             ("Un score parfait", "Non : il n'a pas assez appris."),
             ("Le même score que le LLM", "Non : le LLM a appris le français sur des milliards de textes, le modèle classique seulement sur 10 phrases.")], 0),
          D("On a 150 réclamations étiquetées, et on doit en classer 10 000 par mois.", "LogisticRegression … ou llm.repondre …", "Quel choix est le plus raisonnable ?",
            [("Le modèle classique, s'il atteint la même exactitude : gratuit, rapide, toujours la même réponse", "Oui : quand on a des étiquettes et que le modèle classique suffit, le LLM n'apporte que des coûts."),
             ("Toujours le LLM : c'est plus moderne", "Non : on choisit selon l'exactitude, le coût et la fiabilité, pas la mode."),
             ("Aucun des deux", "Non.")], 0),
          D("Les deux modèles sont notés sur les 50 mêmes réclamations, jamais vues à l'entraînement.", "train_test_split(…, test_size=50, …)", "Pourquoi est-ce indispensable ?",
            [("Pour que la comparaison soit honnête : mêmes questions, et aucune triche par des exemples déjà vus", "Oui : noter le modèle classique sur ses propres exemples d'entraînement le ferait paraître parfait."),
             ("Pour aller plus vite", "Non."),
             ("Ce n'est pas indispensable", "Non : c'est la base de toute évaluation.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque : l'entraînement du modèle classique, puis la transformation des textes de test.",
                 "code": C619.replace("LogisticRegression(max_iter=1000).fit(", "LogisticRegression(max_iter=1000).___(").replace("modele.predict(vec.transform(test", "modele.predict(vec.___(test"),
                 "trous": [{"ok": ["fit"], "indice": "Premier trou : la méthode qui entraîne un modèle."},
                           {"ok": ["transform"], "indice": "Deuxième trou : sur le test, on transforme sans rien réapprendre."}],
                 "bravo": "C'est juste."},
      reparer=[
          {"consigne": "Ce code plante sur le calcul de exact_ml. Lire l'erreur : le modèle reçoit du texte au lieu de nombres.",
           "code": C619.replace("modele.predict(vec.transform(test[\"texte\"]))", "modele.predict(test[\"texte\"])"),
           "exercice": A(C619, ["exact_ml", "exact_llm"], "Réparé : les textes de test doivent passer par le même TF-IDF, avec vec.transform.")},
          {"consigne": "Ce code annonce un modèle classique parfait, ce qui est trop beau. Regarder sur quelles réclamations il est noté.",
           "code": C619.replace("exact_ml = (modele.predict(vec.transform(test[\"texte\"])) == test[\"categorie\"]).mean()", "exact_ml = (modele.predict(vec.transform(petit[\"texte\"])) == petit[\"categorie\"]).mean()"),
           "exercice": A(C619, ["exact_ml", "exact_llm"], "Réparé : noté sur ses propres exemples d'entraînement, n'importe quel modèle paraît parfait. On note toujours sur le test.")},
      ],
      ecrire={"consigne": "Entraîner le modèle classique sur tout train (150 réclamations) au lieu de quelques-unes, et ranger son exactitude sur test dans exact_ml_complet. L'afficher.",
              "indices": ["Garder les lignes 1 à 7 de la leçon.", "fit_transform(train[\"texte\"]) et train[\"categorie\"]", "Note-le sur test, avec vec.transform."],
              "solution": S619_ECRIRE,
              "exercice": calc(S619_ECRIRE, ["exact_ml_complet"], {"exact_ml_complet": "Entraîner sur train en entier, note sur test."},
                               "C'est juste : avec 150 exemples, le modèle classique fait mieux que le LLM, gratuitement. Avec peu d'étiquettes, le LLM gagne ; avec beaucoup, le modèle classique.",
                               contient=[["train[", "Entraîner sur train en entier."]])},
      )
EXOS[619] = [
    exo("La facture du mois", "Ranger dans cout_test le coût total des appels au LLM pour les 50 réclamations de test (la somme des .cout), puis dans cout_mois le coût pour 10 000 réclamations. Afficher les deux.",
        "cout_test / len(test) * 10000", S619_COUT, "Quelques euros par mois ici, avec des prix fictifs. Avec un gros modèle et des prompts longs, cela peut monter à des centaines : le calcul se fait toujours avant de lancer.",
        calc(S619_COUT, ["cout_test", "cout_mois"], {"cout_test": "Additionner le .cout des 50 réponses.", "cout_mois": "Le coût moyen d'un appel, multiplié par 10 000."}, "C'est juste."), 1, "Facile", code=DEBUT619),
    exo("La courbe d'apprentissage", "Pour n = 1, 2, 5, 10 puis 30 exemples par catégorie, entraîne un nouveau TF-IDF et une nouvelle régression logistique, et ajoute à courbe l'exactitude sur test (en float). Afficher courbe.",
        "Une boucle for n in [1, 2, 5, 10, 30] qui reprend les lignes 9 à 12.", S619_COURBE,
        "Le LLM fait 0,9 sans exemple. Le modèle classique est à 0,86 avec 10 exemples par catégorie et à 1 avec 30. Avec peu d'étiquettes, le LLM est le meilleur choix ; avec quelques dizaines par catégorie, le modèle classique.",
        A(S619_COURBE, ["courbe"], "C'est juste."), 2, "Moyen", code=SPLIT619),
    exo("Où se trompe le LLM ?", "Ranger dans resultat un tableau avec les colonnes vraie (la vraie catégorie) et llm (sa prédiction), puis dans nb_erreurs_llm le nombre de lignes où elles diffèrent, et dans confusion la table pd.crosstab(resultat[\"vraie\"], resultat[\"llm\"]). Les afficher.",
        "pd.DataFrame({\"vraie\": test[\"categorie\"], \"llm\": predites})", S619_ERR,
        "Toutes les erreurs tombent dans la colonne « retard » : le piège du mot « livraison » de la leçon 605. La matrice de confusion montre le problème d'un coup d'œil.",
        A(S619_ERR, ["nb_erreurs_llm"], "C'est juste.", affiche=["nb_erreurs_llm"]), 3, "Moyen", code=DEBUT619),
    exo("Trois exemples bien choisis", "Chercher dans train les réclamations mal classées par classer, et garder les 3 premières (pieges). Écrire classer_exemples(texte), qui ajoute ces 3 exemples au prompt (une ligne « Réclamation : <texte> -> <catégorie> » chacun, après « Exemples : »). Ranger dans exact_few son exactitude sur test.",
        "train[[classer(t) != c for t, c in zip(train[\"texte\"], train[\"categorie\"])]].head(3)", S619_FEW,
        "Les exemples viennent de train, jamais de test : sinon la note serait truquée. Trois exemples ciblés corrigent le piège.",
        calc(S619_FEW, ["exact_few"], {"exact_few": "Prendre les 3 premières erreurs de train comme exemples, puis note sur test."}, "C'est juste."), 4, "Difficile", code=DEBUT619),
    exo("Le meilleur des deux", "Entraîner un modèle classique sur 10 exemples par catégorie (modele2, vec2). Pour chaque réclamation de test : si sa plus grande probabilité (predict_proba) est d'au moins 0,3, garde sa réponse ; sinon, demande au LLM (classer) et compte l'appel. Ranger dans exact_hybride l'exactitude et dans nb_appels le nombre d'appels au LLM.",
        "modele2.classes_[p.argmax()] donne la classe la plus probable.", S619_HYBRIDE,
        "Le système hybride fait mieux que chacun des deux seuls (0,86 et 0,9), avec moins de la moitié des appels au LLM : le modèle classique, gratuit, traite les cas sûrs ; le LLM, payant, les cas douteux. C'est très courant en entreprise.",
        calc(S619_HYBRIDE, ["exact_hybride", "nb_appels"], {"exact_hybride": "Comparer les choix aux vraies catégories de test.", "nb_appels": "Compter les appels au LLM."}, "C'est juste."), 5, "Difficile", code=DEBUT619),
    exo("Le temps de réponse", "Une réponse du LLM a aussi .duree, en secondes. Ranger dans duree_totale la somme des durées des 50 appels de test, et dans duree_moyenne la durée moyenne. Afficher les deux.",
        "sum(llm.repondre(…).duree for t in test[\"texte\"])", DEBUT619 + '''durees = [llm.repondre(f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement par la catégorie.\\nRéclamation : {t}").duree for t in test["texte"]]
duree_totale = sum(durees)
duree_moyenne = duree_totale / len(durees)
print(duree_totale, duree_moyenne)''',
        "Le modèle classique classe les 50 en quelques millisecondes ; le LLM met de l'ordre de la seconde par appel. Pour un tri en direct, c'est un critère aussi important que l'exactitude.",
        calc(DEBUT619 + '''durees = [llm.repondre(f"Catégories : retard, colis_abime, froid, facture, dangereux. Réponds uniquement par la catégorie.\\nRéclamation : {t}").duree for t in test["texte"]]
duree_totale = sum(durees)
duree_moyenne = duree_totale / len(durees)
print(duree_totale, duree_moyenne)''', ["duree_totale", "duree_moyenne"], {"duree_totale": "Additionner les .duree.", "duree_moyenne": "Diviser par le nombre d'appels."}, "C'est juste.", marge=1e-6), 6, "Facile", code=DEBUT619),
]

# ====================================================================== 607 · retrouver les bons passages
C607 = '''import ia
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
def decouper(texte, taille=40):
    corps = re.sub(r"^#.*\\n", "", texte.strip())
    phrases = re.split(r"(?<=[.!?])\\s+", corps)
    morceaux, courant = [], []
    for p in phrases:
        if courant and len(" ".join(courant + [p]).split()) > taille:
            morceaux.append(" ".join(courant))
            courant = []
        courant.append(p)
    morceaux.append(" ".join(courant))
    return morceaux
morceaux, sources = [], []
for nom, texte in ia.lire_procedures().items():
    for m in decouper(texte):
        morceaux.append(m)
        sources.append(nom)
vec = TfidfVectorizer()
X = vec.fit_transform(morceaux)
def chercher(question, k=3):
    scores = (X @ vec.transform([question]).T).toarray().ravel()
    ordre = np.argsort(-scores)[:k]
    return [(sources[i], round(float(scores[i]), 3), morceaux[i]) for i in ordre]
resultats = chercher("Combien de jours pour confirmer des réserves ?")
for source, score, passage in resultats:
    print(source, score, passage[:70])'''

DEBUT607 = C607.split('resultats = chercher(')[0]
DEF607 = C607.split("morceaux, sources = [], []\nfor nom")[0]
S607_VINGT = DEF607 + '''morceaux = []
for texte in ia.lire_procedures().values():
    morceaux += decouper(texte, taille=20)
nb_morceaux = len(morceaux)
print(nb_morceaux)'''
S607_TAGNON = DEBUT607 + '''meilleure_source = chercher("À quelle heure ouvre le dépôt de Tagnon ?", k=1)[0][0]
print(meilleure_source)'''
S607_ECRIRE = DEBUT607 + '''import json
jeu = [cas for cas in json.load(open("donnees/ia/jeu_test.json", encoding="utf-8")) if cas["attendu"] != "Je ne sais pas"]
def rappel(k):
    trouves = 0
    for cas in jeu:
        passages = [p for _, _, p in chercher(cas["question"], k)]
        if any(cas["attendu"] in p for p in passages):
            trouves += 1
    return trouves / len(jeu)
print(rappel(1), rappel(3))'''
S607_CHEV = '''import re
def decouper_chevauchant(texte, taille=40):
    phrases = re.split(r"(?<=[.!?])\\s+", texte.strip())
    morceaux, courant = [], []
    for p in phrases:
        if courant and len(" ".join(courant + [p]).split()) > taille:
            morceaux.append(" ".join(courant))
            courant = [courant[-1]]
        courant.append(p)
    morceaux.append(" ".join(courant))
    return morceaux
print(decouper_chevauchant("Un deux. Trois quatre. Cinq six.", 4))'''
S607_LETTRES = DEBUT607 + '''question = "Je transporte des produits inflammables, quel papier faut-il ?"
source_mots = chercher(question, k=1)[0][0]
vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
X = vec.fit_transform(morceaux)
source_lettres = chercher(question, k=1)[0][0]
print(source_mots, source_lettres)'''
S607_TAILLES = DEF607 + '''import json
jeu = [cas for cas in json.load(open("donnees/ia/jeu_test.json", encoding="utf-8")) if cas["attendu"] != "Je ne sais pas"]
rappels, longueurs = [], []
for taille in [15, 40, 100]:
    morceaux = []
    for texte in ia.lire_procedures().values():
        morceaux += decouper(texte, taille)
    vec = TfidfVectorizer()
    X = vec.fit_transform(morceaux)
    trouves = 0
    for cas in jeu:
        scores = (X @ vec.transform([cas["question"]]).T).toarray().ravel()
        trouves += cas["attendu"] in morceaux[scores.argmax()]
    rappels.append(trouves / len(jeu))
    longueurs.append(sum(len(m.split()) for m in morceaux) / len(morceaux))
print(rappels, longueurs)'''
S607_SEUIL = DEBUT607 + '''score_bon = chercher("À quelle heure ouvre le dépôt de Tagnon ?", k=1)[0][1]
score_parking = chercher("Quel est le prix d'un abonnement au parking du dépôt ?", k=1)[0][1]
print(score_bon, score_parking)'''

lecon(607, 4, 1, "Comment retrouver les bons passages dans ses documents ?", "Découpage, TF-IDF, recherche top-k, rappel", "l'étape 1 du module et le TF-IDF de la leçon 619",
      etapes_max=3000,
      intro="Un modèle ne connaît pas les procédures de l'entreprise. Le RAG les lui donne : avant chaque question, on cherche les passages utiles et on les met dans le prompt. "
            "On va coder la recherche soi-même : découper les documents en morceaux de quelques phrases, les transformer en vecteurs TF-IDF, et retrouver les k plus proches d'une question. Puis on mesurera si la bonne réponse est bien dans ce qu'on retrouve.",
      deja="Le TF-IDF (leçon 619), la similarité cosinus (leçon 602) et les expressions régulières.",
      nouveau="Le découpage en morceaux sans couper les phrases, la recherche des k passages les plus proches, et le rappel d'une recherche.",
      code=C607,
      explications={
          "1": E("La bibliothèque d'IA, pour lire les procédures de l'entreprise.", [], "ia.lire_procedures n'existe pas."),
          "2": E("re, pour couper le texte en phrases.", [], "re.split n'existe pas."),
          "3": E("NumPy, pour trier les scores.", [], "np.argsort n'existe pas."),
          "4": E("Le TF-IDF de la leçon 619.", [], "les passages resteraient du texte."),
          "5": E("Découper un document en morceaux d'au plus taille mots, sans jamais couper une phrase.", [["taille=40", "40 mots par défaut"]], "on ne pourrait pas découper."),
          "6": E("Retirer la ligne de titre (« # Colis abîmé ») et les espaces autour.", [["re.sub(r\"^#.*\\n\", \"\", …)", "remplace la première ligne qui commence par # par rien"]], "le titre serait collé à la première phrase."),
          "7": E("Couper le texte après chaque point, point d'exclamation ou d'interrogation suivi d'un espace.", [["(?<=[.!?])", "juste après un signe de fin de phrase"], ["\\s+", "un ou plusieurs espaces ou retours à la ligne"]], "il n'y aurait pas de phrases."),
          "8": E("Les morceaux terminés, et le morceau en cours de remplissage.", [], "on ne saurait pas où ranger les phrases."),
          "9": E("Phrase par phrase.", [], "rien ne serait parcouru."),
          "10": E("Si ajouter cette phrase dépasse la taille, le morceau en cours est fini.", [["len(\" \".join(…).split())", "le nombre de mots"]], "les morceaux grandiraient sans fin."),
          "11": E("On range le morceau terminé…", [], "les morceaux pleins seraient perdus."),
          "12": E("…et on en commence un nouveau.", [], "les phrases s'accumuleraient dans le même morceau."),
          "13": E("La phrase rejoint le morceau en cours.", [], "aucune phrase ne serait gardée."),
          "14": E("Le dernier morceau, à moitié rempli, est rangé aussi.", [], "la fin de chaque document serait perdue."),
          "15": E("La liste des morceaux du document.", [], "la fonction ne renverrait rien."),
          "16": E("Tous les morceaux de toutes les procédures, et le nom du document de chacun : la source, pour citer plus tard.", [], "on ne saurait pas d'où vient un passage."),
          "17": E("Les 6 procédures : {nom: texte}.", [], "il n'y a rien à découper."),
          "18": E("Chaque morceau du document…", [], "on ne découperait rien."),
          "19": E("…rejoint la liste.", [], "les morceaux seraient perdus."),
          "20": E("…avec sa source.", [], "on ne pourrait pas citer."),
          "21": E("Le TF-IDF des morceaux.", [], "pas de vecteurs."),
          "22": E("Une ligne par morceau, une colonne par mot du vocabulaire. Les lignes sont déjà de longueur 1 : le produit scalaire est directement la similarité cosinus.", [["fit_transform", "apprend le vocabulaire et transforme"]], "il n'y aurait rien où chercher."),
          "23": E("Chercher les k morceaux les plus proches d'une question.", [], "on ne pourrait pas chercher."),
          "24": E("La similarité entre la question et chacun des morceaux, en une multiplication.", [["X @ q.T", "tous les produits scalaires d'un coup"], [".toarray().ravel()", "une simple liste de nombres"]], "on n'aurait pas de scores."),
          "25": E("Les positions des k meilleurs scores.", [["np.argsort(-scores)", "les positions, du plus grand score au plus petit"], ["[:k]", "les k premières"]], "les morceaux ne seraient pas classés."),
          "26": E("Pour chacun : sa source, son score, son texte.", [], "la fonction ne renverrait rien."),
          "27": E("Une question de chauffeur.", [], "on ne verrait pas la recherche."),
          "28": E("Pour chaque passage trouvé…", [], "rien ne serait affiché."),
          "29": E("…sa source, son score et son début. Le premier vient de la procédure colis_abime et contient la réponse : 3 jours ouvrables.", [], "on ne voit pas le résultat."),
      },
      deviner=[
          D("On découpe les procédures en morceaux de 40 mots environ.", "decouper(texte, taille=40)", "Pourquoi ne pas mettre chaque procédure entière dans le prompt ?",
            [("Parce qu'une recherche plus fine trouve le bon passage, et qu'un prompt plus court coûte moins cher", "Oui : avec des milliers de pages, on ne peut pas tout envoyer ; et un morceau ciblé aide le modèle à ne pas se perdre."),
             ("Parce que le modèle ne lit pas les longs textes", "Non : il les lit, mais ça coûte et ça dilue l'information."),
             ("Pour rien", "Non.")], 0),
          D("Un morceau ne coupe jamais une phrase.", "if courant and len(…) > taille:", "Pourquoi est-ce important ?",
            [("Parce qu'une phrase coupée en deux perd son sens, et la réponse peut être dans la moitié qu'on ne retrouve pas", "Oui : « le client dispose de » d'un côté, « 3 jours » de l'autre, et la recherche ne retrouve ni l'un ni l'autre correctement."),
             ("Pour faire des morceaux de même taille", "Non : justement, ils n'ont pas tous la même taille."),
             ("Ce n'est pas important", "Non.")], 0),
          D("Le chauffeur demande « mon paquet est cassé » ; la procédure dit « colis abîmé ».", "chercher(question)", "Le TF-IDF sur les mots trouve-t-il la procédure ?",
            [("Pas forcément : aucun mot n'est en commun", "Oui : le TF-IDF compare des mots identiques. Les morceaux de mots (exercice 4) ou les embeddings de l'étape 1 aident pour ça."),
             ("Toujours : il comprend le sens", "Non : il ne compare que des mots écrits pareil."),
             ("Jamais", "Non : d'autres mots de la question peuvent suffire.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque : le tri des scores, du plus grand au plus petit, puis la limite à k passages.",
                 "code": C607.replace("ordre = np.argsort(-scores)[:k]", "ordre = np.argsort(___scores)[:___]"),
                 "trous": [{"ok": ["-"], "indice": "Premier trou : argsort trie du plus petit au plus grand ; pour l'inverse, on trie l'opposé des scores."},
                           {"ok": ["k"], "indice": "Deuxième trou : combien de passages on garde."}],
                 "bravo": "C'est juste : c'est le cœur de toute base vectorielle."},
      reparer=[
          {"consigne": "Ce code ne plante pas, mais il manque la fin de chaque procédure : le dernier morceau disparaît. Regarder la fin de decouper.",
           "code": C607.replace("    morceaux.append(\" \".join(courant))\n    return morceaux", "    return morceaux"),
           "exercice": A(C607, ["resultats"], "Réparé : après la boucle, le morceau en cours n'a pas encore été rangé. Il faut l'ajouter avant de renvoyer la liste.")},
          {"consigne": "Ce code ne plante pas, mais il renvoie les passages les moins proches de la question. Regarder le tri.",
           "code": C607.replace("np.argsort(-scores)", "np.argsort(scores)"),
           "exercice": A(C607, ["resultats"], "Réparé : np.argsort trie par ordre croissant ; -scores donne les plus grands scores en premier.")},
          {"consigne": "Ce code plante dans chercher. Lire l'erreur : la question est transformée avec un vocabulaire réappris.",
           "code": C607.replace("(X @ vec.transform([question]).T)", "(X @ vec.fit_transform([question]).T)"),
           "exercice": A(C607, ["resultats"], "Réparé : fit_transform réapprend un vocabulaire avec la seule question, de taille différente. Pour une question, on transforme avec le vocabulaire des morceaux : vec.transform.")},
      ],
      ecrire={"consigne": "Mesurer la recherche. Charger les questions de donnees/ia/jeu_test.json (clés \"question\" et \"attendu\"), sans celles dont l'attendu est « Je ne sais pas ». Écrire rappel(k) : la part de ces questions pour lesquelles l'un des k passages trouvés contient le texte attendu.",
              "indices": ["json.load(open(\"donnees/ia/jeu_test.json\", encoding=\"utf-8\"))", "any(cas[\"attendu\"] in p for p in passages)", "Diviser le nombre de questions trouvées par le nombre de questions."],
              "solution": S607_ECRIRE,
              "exercice": F(S607_ECRIRE, ["rappel(1)", "rappel(3)", "rappel(5)"], "C'est juste : si la bonne réponse n'est pas dans ce qu'on retrouve, aucun prompt ne la fera apparaître. On mesure donc la recherche à part."),
              },
      )
EXOS[607] = [
    exo("Des morceaux plus petits", "Découper toutes les procédures en morceaux d'au plus 20 mots, dans une liste morceaux, et ranger leur nombre dans nb_morceaux. L'afficher.",
        "morceaux += decouper(texte, taille=20) dans une boucle sur ia.lire_procedures().values()", S607_VINGT,
        "Des morceaux plus petits sont plus précis, mais une idée risque de tenir sur deux morceaux.",
        A(S607_VINGT, ["nb_morceaux"], "C'est juste.", affiche=["nb_morceaux"]), 1, "Facile", code=DEF607),
    exo("La bonne procédure", "Ranger dans meilleure_source la source du passage le plus proche de « À quelle heure ouvre le dépôt de Tagnon ? ». L'afficher.",
        "chercher(question, k=1)[0][0] : le premier passage, puis sa source.", S607_TAGNON, "La source sert à citer : l'utilisateur peut vérifier dans le document.",
        A(S607_TAGNON, ["meilleure_source"], "C'est juste.", affiche=["meilleure_source"]), 2, "Facile", code=DEBUT607),
    exo("Des morceaux qui se chevauchent", "Écrire decouper_chevauchant(texte, taille) : comme decouper (sans retirer de titre), mais chaque nouveau morceau commence par la dernière phrase du morceau précédent.",
        "Au lieu de courant = [], écrire courant = [courant[-1]].", S607_CHEV,
        "Le chevauchement évite qu'une idée sur deux phrases soit coupée entre deux morceaux, au prix de quelques morceaux en plus.",
        F(S607_CHEV, ['decouper_chevauchant("Un deux. Trois quatre. Cinq six.", 4)', 'decouper_chevauchant("A b c. D e. F g h. I.", 5)', 'decouper_chevauchant("Une seule phrase ici.", 40)'], "C'est juste."), 3, "Moyen"),
    exo("Des mots ou des morceaux de mots ?", "Pour « Je transporte des produits inflammables, quel papier faut-il ? », ranger dans source_mots la source du meilleur passage avec le TF-IDF de la leçon. Puis refais vec et X avec TfidfVectorizer(analyzer=\"char_wb\", ngram_range=(3, 5)) (des morceaux de 3 à 5 lettres), et range dans source_lettres la nouvelle source. Afficher les deux.",
        "Refais vec = … et X = vec.fit_transform(morceaux) : chercher utilise les nouvelles variables.", S607_LETTRES,
        "Avec les mots entiers, « inflammables » (au pluriel) ne correspond à rien, et la recherche part vers la procédure froid. Les morceaux de lettres retrouvent « inflammable » dans « inflammables » : la bonne procédure. La base de l'appli (ia.BaseVectorielle) utilise ce réglage.",
        A(S607_LETTRES, ["source_mots", "source_lettres"], "C'est juste."), 4, "Moyen", code=DEBUT607),
    exo("La bonne taille de morceau", "Pour des tailles de 15, 40 puis 100 mots : redécoupe les procédures, refais le TF-IDF, calcule le rappel à 1 (la part des 7 questions dont le meilleur passage contient l'attendu) et l'ajouter à rappels ; ajouter aussi à longueurs le nombre moyen de mots par morceau. Afficher les deux listes.",
        "Une boucle sur les tailles, qui contient la boucle sur les questions.", S607_TAILLES,
        "Le rappel est parfait dans les trois cas : sur ces petits documents, la bonne procédure est toujours trouvée. Mais à 100 mots, chaque passage envoyé au modèle est cinq fois plus long, donc plus cher, pour la même réponse. On choisit la taille en mesurant les deux.",
        A(S607_TAILLES, ["rappels", "longueurs"], "C'est juste."), 5, "Difficile", code=DEF607),
    exo("Une question sans réponse", "Ranger dans score_bon le score du meilleur passage pour « À quelle heure ouvre le dépôt de Tagnon ? », et dans score_parking celui pour « Quel est le prix d'un abonnement au parking du dépôt ? » (cette information n'existe dans aucune procédure). Afficher les deux.",
        "chercher(question, k=1)[0][1] : le score du premier passage.", S607_SEUIL,
        "Surprise : la question sans réponse obtient un score aussi haut, parce que « prix », « dépôt » et « abonnement » ressemblent à des mots des procédures. Un score de recherche ne dit pas si la réponse est là. C'est au prompt de faire dire « Je ne sais pas » au modèle.",
        calc(S607_SEUIL, ["score_bon", "score_parking"], {"score_bon": "Le score du premier passage pour Tagnon.", "score_parking": "Le score du premier passage pour le parking."}, "C'est juste."), 6, "Moyen", code=DEBUT607),
]

# ====================================================================== 608 · répondre avec ses sources
C608 = '''import ia
import re
llm = ia.LLM()
base = ia.BaseVectorielle()
for nom, texte in ia.lire_procedures().items():
    base.ajouter(ia.decouper(texte), nom)
def prompt_rag(question, passages):
    contexte = "\\n".join(f"[{i + 1}] {p['texte']}" for i, p in enumerate(passages))
    return f"Réponds seulement avec le contexte. Si la réponse n'y est pas, réponds « Je ne sais pas ». Cite ta source entre crochets.\\nContexte :\\n{contexte}\\nQuestion : {question}"
question = "Combien de jours le client a-t-il pour confirmer ses réserves ?"
passages = base.chercher(question, k=3)
reponse = llm.repondre(prompt_rag(question, passages)).texte
citations = [int(n) for n in re.findall(r"\\[(\\d+)\\]", reponse)]
source = passages[citations[0] - 1]["source"]
print(reponse)
print("source :", source)'''

DEBUT608 = C608.split('question = "Combien')[0]
S608_SANS = DEBUT608 + '''question = "Combien de jours le client a-t-il pour confirmer ses réserves ?"
sans_rag = llm.repondre(question).texte
avec_rag = llm.repondre(prompt_rag(question, base.chercher(question, k=3))).texte
juste_sans = "3 jours" in sans_rag
juste_avec = "3 jours" in avec_rag
print(sans_rag)
print(avec_rag)'''
S608_PARKING = DEBUT608 + '''question = "Quel est le prix d'un abonnement au parking du dépôt ?"
reponse = llm.repondre(prompt_rag(question, base.chercher(question, k=3))).texte
print(reponse)'''
S608_VERIF = C608.replace('print(reponse)\nprint("source :", source)', '''phrase = re.sub(r"\\s*\\[\\d+\\]", "", reponse)
citation_ok = phrase in passages[citations[0] - 1]["texte"]
print(phrase, citation_ok)''')
S608_K = DEBUT608 + '''question = "Combien de jours le client a-t-il pour confirmer ses réserves ?"
jetons = []
for k in [1, 3, 6]:
    r = llm.repondre(prompt_rag(question, base.chercher(question, k=k)))
    jetons.append(r.jetons_entree)
print(jetons)'''
S608_SEUIL = DEBUT608 + '''import json
jeu = json.load(open("donnees/ia/jeu_test.json", encoding="utf-8"))
seuil = 0.25
def repondre_prudent(question):
    passages = base.chercher(question, k=3)
    if passages[0]["score"] < seuil:
        return "Je ne sais pas.", False
    return llm.repondre(prompt_rag(question, passages)).texte, True
resultats = [repondre_prudent(cas["question"]) for cas in jeu]
nb_appels = sum(appel for _, appel in resultats)
justes = sum(cas["attendu"] in r for cas, (r, _) in zip(jeu, resultats))
print(nb_appels, justes)'''
S608_SANS_JNSP = DEBUT608 + '''def prompt_risque(question, passages):
    contexte = "\\n".join(f"[{i + 1}] {p['texte']}" for i, p in enumerate(passages))
    return f"Réponds avec le contexte. Cite ta source entre crochets.\\nContexte :\\n{contexte}\\nQuestion : {question}"
question = "Quel est le prix d'un abonnement au parking du dépôt ?"
reponse = llm.repondre(prompt_risque(question, base.chercher(question, k=3))).texte
print(reponse)'''
S608_ECRIRE = DEBUT608 + '''def repondre(question):
    passages = base.chercher(question, k=3)
    texte = llm.repondre(prompt_rag(question, passages)).texte
    citations = [int(n) for n in re.findall(r"\\[(\\d+)\\]", texte)]
    source = passages[citations[0] - 1]["source"] if citations else None
    return {"reponse": texte, "source": source}
print(repondre("À quelle heure ouvre le dépôt de Tagnon ?"))'''

lecon(608, 4, 2, "Comment faire répondre le modèle avec ses sources ?", "Prompt RAG, citations, « je ne sais pas »", "la leçon précédente",
      intro="On sait retrouver les bons passages. Il reste à les donner au modèle avec des règles claires : répondre seulement avec le contexte, citer le passage utilisé, et dire « Je ne sais pas » quand la réponse n'y est pas. "
            "On va écrire ce prompt, lire la citation dans la réponse pour retrouver le document d'origine, et vérifier que le modèle n'invente rien. Ici, la recherche est celle de la bibliothèque, qui fait ce qu'on a codé à la leçon précédente.",
      deja="La recherche de la leçon précédente, les f-strings et re.",
      nouveau="Le prompt RAG, les passages numérotés, la lecture des citations, et le refus de répondre hors du contexte.",
      code=C608,
      explications={
          "1": E("La bibliothèque d'IA.", [], "ia.LLM n'existe pas."),
          "2": E("re, pour lire les citations [1], [2]…", [], "re.findall n'existe pas."),
          "3": E("Le modèle.", [], "il n'y a personne à qui parler."),
          "4": E("Une base de passages : la même idée que la recherche de la leçon 607, déjà prête.", [["ia.BaseVectorielle()", "découpage + TF-IDF sur des morceaux de lettres + top-k"]], "il n'y aurait rien où chercher."),
          "5": E("Pour chaque procédure…", [], "la base resterait vide."),
          "6": E("…on découpe et on range, avec le nom du document comme source.", [["base.ajouter(morceaux, source)", "range les morceaux"]], "la base serait vide."),
          "7": E("Le gabarit du prompt RAG.", [], "on recopierait le prompt à chaque question."),
          "8": E("Les passages, numérotés [1], [2], [3], un par ligne. Les numéros permettent au modèle de citer.", [["enumerate(passages)", "chaque passage avec sa position, à partir de 0"], ["i + 1", "on numérote à partir de 1"]], "le modèle ne pourrait pas dire quel passage il a utilisé."),
          "9": E("Trois règles : seulement le contexte, « Je ne sais pas » sinon, et citer la source. Puis le contexte, puis la question.", [], "le modèle répondrait de mémoire, et pourrait inventer."),
          "10": E("La question d'un chauffeur.", [], "il n'y aurait rien à demander."),
          "11": E("Les 3 passages les plus proches.", [["base.chercher(question, k=3)", "une liste de {texte, source, score}"]], "il n'y aurait pas de contexte."),
          "12": E("La réponse, avec le numéro du passage utilisé entre crochets.", [], "on n'a pas de réponse."),
          "13": E("Les numéros cités dans la réponse, en nombres.", [["re.findall(r\"\\[(\\d+)\\]\", …)", "les chiffres entre crochets"], ["int(n)", "texte → nombre"]], "on ne pourrait pas retrouver la source."),
          "14": E("Le document d'origine du premier passage cité. Attention au décalage : [1] est le passage 0 de la liste.", [["citations[0] - 1", "le numéro cité, moins 1"]], "on ne pourrait pas montrer d'où vient la réponse."),
          "15": E("« Le client dispose de 3 jours ouvrables… [1] » : la réponse exacte, avec sa citation.", [], "on ne voit pas la réponse."),
          "16": E("La procédure colis_abime : l'utilisateur peut aller vérifier.", [], "on ne voit pas la source."),
      },
      deviner=[
          D("Sans contexte, on demande au modèle le délai pour confirmer des réserves.", "llm.repondre(question)", "Que répond-il ?",
            [("« Je ne sais pas »", "Non : un modèle seul répond presque toujours quelque chose de plausible."),
             ("Un délai plausible, affirmé avec assurance… et faux", "Oui : 7 jours au lieu de 3. C'est une hallucination : le modèle complète avec ce qui semble probable."),
             ("Le bon délai : 3 jours", "Non : il ne connaît pas les procédures de l'entreprise.")], 1),
          D("La question porte sur le prix du parking, absent des procédures.", "prompt_rag(question, passages)", "Que doit répondre un bon assistant ?",
            [("« Je ne sais pas »", "Oui : c'est la consigne du prompt. Mieux vaut un aveu qu'une invention, surtout pour un prix ou une règle."),
             ("Un prix moyen", "Non : ce serait inventer."),
             ("Le passage le plus proche, même s'il parle d'autre chose", "Non : il ne répond pas à la question.")], 0),
          D("La réponse cite [1].", "passages[citations[0] - 1]", "Pourquoi retirer 1 ?",
            [("Parce que le prompt numérote à partir de 1, et Python à partir de 0", "Oui : [1] désigne passages[0]. Oublier ce décalage donne la mauvaise source, sans aucune erreur."),
             ("Pour prendre le passage précédent", "Non."),
             ("Ce n'est pas nécessaire", "Non : sans le − 1, la source est décalée.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque : la numérotation des passages, puis la position du passage cité dans la liste.",
                 "code": C608.replace("f\"[{i + 1}] {p['texte']}\"", "f\"[{i + ___}] {p['texte']}\"").replace("passages[citations[0] - 1]", "passages[citations[0] - ___]"),
                 "trous": [{"ok": ["1"], "indice": "Premier trou : on numérote à partir de 1 pour le modèle."},
                           {"ok": ["1"], "indice": "Deuxième trou : on revient à la numérotation de Python, qui commence à 0."}],
                 "bravo": "C'est juste : numéroter pour le modèle, décaler pour Python."},
      reparer=[
          {"consigne": "Ce code ne plante pas, mais il annonce la mauvaise source. Regarder la ligne 14.",
           "code": C608.replace("passages[citations[0] - 1]", "passages[citations[0]]"),
           "exercice": A(C608, ["source"], "Réparé : [1] désigne le premier passage, passages[0]. Sans le − 1, la source était celle du passage suivant.")},
          {"consigne": "Ce code plante sur la ligne 14 : la réponse ne contient aucune citation. Comparer le prompt à celui de la leçon.",
           "code": C608.replace(" Citer la source entre crochets.", ""),
           "exercice": A(C608, ["source"], "Réparé : sans la consigne « Cite ta source », le modèle ne met pas de numéro, et citations est vide.")},
      ],
      ecrire={"consigne": "Écrire une fonction repondre(question) qui cherche les 3 passages les plus proches, interroge le modèle avec prompt_rag, et renvoie un dictionnaire {\"reponse\": le texte, \"source\": la source du premier passage cité, ou None s'il n'y a aucune citation}.",
              "indices": ["Reprendre les lignes 11 à 14 de la leçon, dans la fonction.", "… if citations else None", "return {\"reponse\": texte, \"source\": source}"],
              "solution": S608_ECRIRE,
              "exercice": F(S608_ECRIRE, ['repondre("À quelle heure ouvre le dépôt de Tagnon ?")', 'repondre("Quel est le prix d\'un abonnement au parking du dépôt ?")', 'repondre("Quel certificat faut-il pour transporter des matières dangereuses ?")'],
                            "C'est juste : l'assistant répond, cite, et sait se taire.")},
      )
EXOS[608] = [
    exo("Avec et sans le RAG", "Poser la question de la leçon au modèle seul (sans_rag), puis avec prompt_rag et les 3 meilleurs passages (avec_rag). Ranger dans juste_sans et juste_avec le test « \"3 jours\" in … » pour chaque réponse. Afficher les réponses.",
        "llm.repondre(question).texte pour le modèle seul.", S608_SANS,
        "Sans contexte, le modèle invente « 7 jours » avec assurance. Avec le contexte, il répond juste et cite.",
        A(S608_SANS, ["juste_sans", "juste_avec"], "C'est juste : faux sans le RAG, juste avec."), 1, "Facile", code=DEBUT608),
    exo("Savoir dire « je ne sais pas »", "Poser avec prompt_rag la question « Quel est le prix d'un abonnement au parking du dépôt ? ». Ranger la réponse (le texte) dans reponse et l'afficher.",
        "Comme la leçon, avec une autre question.", S608_PARKING, "Le prix n'est dans aucune procédure : le modèle s'abstient, comme le demande le prompt.",
        A(S608_PARKING, ["reponse"], "C'est juste.", affiche=["reponse"]), 2, "Facile", code=DEBUT608),
    exo("Le modèle a-t-il vraiment lu sa source ?", "Reprendre la leçon. Retirer la citation de la réponse (phrase = re.sub(r\"\\s*\\[\\d+\\]\", \"\", reponse)) et ranger dans citation_ok le test : phrase se trouve-t-elle mot pour mot dans le passage cité ?",
        "phrase in passages[citations[0] - 1][\"texte\"]", S608_VERIF,
        "Vérifier automatiquement que la réponse vient bien du passage cité, c'est un garde-fou simple contre les citations inventées.",
        A(S608_VERIF, ["citation_ok"], "C'est juste : la citation est fidèle."), 3, "Moyen", code=C608.replace('print(reponse)\nprint("source :", source)', '')),
    exo("Plus de passages, plus de tokens", "Pour k = 1, 3 puis 6 passages, interroge le modèle avec prompt_rag et ajoute à jetons le nombre de tokens d'entrée (.jetons_entree). Afficher jetons.",
        "Une boucle for k in [1, 3, 6] ; garder la réponse complète, pas seulement .texte.", S608_K,
        "Chaque passage ajouté se paie à chaque question. On choisit k en mesurant : assez pour trouver la réponse, pas plus.",
        A(S608_K, ["jetons"], "C'est juste."), 4, "Moyen", code=DEBUT608),
    exo("Un seuil avant d'appeler le modèle", "Écrire repondre_prudent(question) : si le score du meilleur passage est sous seuil = 0.25, elle renvoie (\"Je ne sais pas.\", False) sans appeler le modèle ; sinon (le texte de la réponse RAG, True). Sur les 8 questions de donnees/ia/jeu_test.json, ranger dans nb_appels le nombre d'appels au modèle et dans justes le nombre de réponses qui contiennent l'attendu.",
        "passages[0][\"score\"] < seuil ; sum(appel for _, appel in resultats)", S608_SEUIL,
        "Le seuil évite l'appel pour la question du parking, sans perdre de bonne réponse. À 0,3, il refuserait aussi la question sur Tagnon (score 0,297) : on le règle en mesurant sur le jeu de test.",
        A(S608_SEUIL, ["nb_appels", "justes"], "C'est juste."), 5, "Difficile", code=DEBUT608),
    exo("Sans la règle « je ne sais pas »", "Écrire prompt_risque(question, passages) : le prompt RAG, mais avec seulement « Réponds avec le contexte. Cite ta source entre crochets. » comme consigne. Poser la question du parking et ranger la réponse dans reponse.",
        "Recopier prompt_rag et retirer la phrase « Si la réponse n'y est pas… ».", S608_SANS_JNSP,
        "Sans la règle, le modèle répond avec le passage le plus proche, qui parle d'autre chose. Chaque règle du prompt RAG a une raison d'être.",
        A(S608_SANS_JNSP, ["reponse"], "C'est juste : il répond à côté.", affiche=["reponse"]), 6, "Moyen", code=DEBUT608),
]
