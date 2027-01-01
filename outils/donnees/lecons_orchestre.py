"""Étape « Orchestrer un pipeline » (leçons 741 à 743) : l'ordre des tâches, les relances, la planification et le rattrapage."""
from commun_de import E, D, ex, C, R, X, fabrique

ETAPE_TITRE = "Orchestrer un pipeline"
BUT = "Objectif : faire ce que fait un orchestrateur comme Airflow : lancer les tâches dans l'ordre de leurs dépendances, relancer une tâche qui échoue, et rattraper les jours manqués."
L = fabrique(ETAPE_TITRE)

TACHES = '{"extraire_clients": [], "extraire_livraisons": [], "controler": ["extraire_livraisons"], "charger": ["extraire_clients", "controler"], "rapport": ["charger"]}'
ORDRE = '''
def ordre(taches):
    fait = []
    while len(fait) < len(taches):
        prets = [nom for nom, avant in taches.items() if nom not in fait and all(a in fait for a in avant)]
        if not prets:
            raise ValueError("dépendances en boucle")
        fait = fait + prets
    return fait
'''

# ---------------------------------------------------------------- 741 : l'ordre des tâches
C741 = f"TACHES = {TACHES}\n" + ORDRE + '''
plan = ordre(TACHES)
print(plan)'''

S741_R1 = '''
def pretes(taches, fait):
    return [nom for nom, avant in taches.items() if nom not in fait and all(a in fait for a in avant)]
'''
S741_R2 = ORDRE
S741_E = '''
def vagues(taches):
    fait = []
    groupes = []
    while len(fait) < len(taches):
        prets = [nom for nom, avant in taches.items() if nom not in fait and all(a in fait for a in avant)]
        if not prets:
            raise ValueError("dépendances en boucle")
        groupes.append(prets)
        fait = fait + prets
    return groupes
'''

L741 = L(741, 1, "Dans quel ordre lancer les tâches d'un pipeline ?",
    "Le pipeline du matin, ce sont plusieurs tâches : extraire les clients, extraire les livraisons, les contrôler, charger, faire le rapport. "
    "Certaines doivent attendre d'autres : on ne charge pas avant d'avoir contrôlé. On écrit ces dépendances dans un dictionnaire, et un orchestrateur en déduit l'ordre. "
    "Ce dessin de tâches reliées par des flèches, sans boucle, s'appelle un DAG. C'est le mot qu'utilise Airflow, l'orchestrateur le plus répandu.",
    "Les dictionnaires, les boucles while et les listes en compréhension (Fondements), et le pipeline ETL (étape « Les pipelines ETL »).",
    "Décrire les dépendances d'un pipeline, en déduire l'ordre de lancement, et repérer une boucle de dépendances.",
    C741,
    {"1": E("Chaque tâche, avec la liste des tâches qui doivent avoir tourné avant elle.",
            [("[]", "aucune dépendance : elle peut partir tout de suite"), ("\"charger\": [\"extraire_clients\", \"controler\"]", "charger attend ces deux tâches")],
            "l'orchestrateur ne saurait rien du pipeline."),
     "3": E("La fonction qui calcule l'ordre de lancement.", [], "pas d'ordre."),
     "4": E("Les tâches déjà placées dans l'ordre.", [], "on ne saurait pas où on en est."),
     "5": E("Tant que toutes les tâches ne sont pas placées.", [("while", "on ne sait pas d'avance combien de tours il faudra")], "on ne placerait qu'une vague."),
     "6": E("Les tâches prêtes : pas encore placées, et dont toutes les dépendances le sont déjà.", [("all(…)", "True si toutes les dépendances sont dans fait ; True aussi pour une liste vide")],
            "on ne saurait pas quoi lancer."),
     "7": E("Aucune tâche prête, alors qu'il en reste : les dépendances tournent en rond.", [], "le while ne s'arrêterait jamais."),
     "9": E("On place la vague de tâches prêtes.", [("+", "ajoute la liste à la suite")], "le while tournerait sans fin."),
     "10": E("L'ordre complet.", [], "plan vaudrait None."),
     "12": E("On calcule l'ordre du pipeline.", [], "rien n'est calculé."),
     "13": E("Les deux extractions d'abord, puis le contrôle, le chargement, le rapport.",
             [("même vague", "les deux extractions ne dépendent de rien : un orchestrateur les lance en même temps")], "rien ne s'affiche.")},
    [D("TACHES : controler dépend de extraire_livraisons.", "Premier tour du while, avec fait = [].", "Quelles tâches sont prêtes ?",
       [("Toutes", "Non : controler attend son extraction."), ("extraire_clients et extraire_livraisons", "Oui : leurs listes de dépendances sont vides."),
        ("Aucune", "Non : une liste vide de dépendances est toujours satisfaite.")], 1),
     D("On écrit : \"a\": [\"b\"], \"b\": [\"a\"].", "ordre(taches)", "Que se passe-t-il ?",
       [("[\"a\", \"b\"]", "Non : a attend b, qui attend a."), ("ValueError : dépendances en boucle", "Oui : sans cette ligne, le while tournerait pour toujours."),
        ("[]", "Non : la fonction ne s'arrête pas sans placer les tâches.")], 1),
     D("La tâche rapport échoue.", "Faut-il relancer tout le pipeline ?", "Qu'en pense-t-on ?",
       [("Oui, toujours tout", "Non : les extractions ont réussi, les refaire coûte du temps."),
        ("Non, seulement rapport, et ce qui dépend d'elle", "Oui : c'est l'intérêt d'avoir découpé en tâches avec leurs dépendances."), ("Rien du tout", "Non : il manque le rapport.")], 1)],
    C(C741, [(5, "while"), (6, "all"), (7, "not"), (9, "+")],
      "Compléter le calcul de l'ordre.",
      ["Tant qu'il reste des tâches à placer : quel mot ?", "Toutes les dépendances sont déjà placées : quelle fonction ?", "Si la liste des prêtes est vide…",
       "On ajoute la vague à la suite de fait : quel signe ?"],
      "C'est juste : on a écrit le cœur d'un orchestrateur."),
    [R("pretes(taches, fait) renvoie aussi des tâches dont une dépendance n'a pas tourné. Réparer la condition : il faut toutes les dépendances, pas une seule.",
       '''
def pretes(taches, fait):
    return [nom for nom, avant in taches.items() if nom not in fait and any(a in fait for a in avant)]
''',
       ex(S741_R1, "Réparé : any veut dire « au moins une », all veut dire « toutes ».",
          tests=[f"pretes({TACHES}, ['extraire_clients'])", f"pretes({TACHES}, [])", f"pretes({TACHES}, ['extraire_clients', 'extraire_livraisons', 'controler'])"]),
       S741_R1),
     R("Avec des dépendances en boucle, ordre tourne 100 fois pour rien et renvoie une liste incomplète, sans prévenir. Ajouter la vérification qui lève une ValueError quand aucune tâche n'est prête.",
       '''
def ordre(taches):
    fait = []
    tours = 0
    while len(fait) < len(taches) and tours < 100:
        tours = tours + 1
        prets = [nom for nom, avant in taches.items() if nom not in fait and all(a in fait for a in avant)]
        fait = fait + prets
    return fait
''',
       ex(S741_R2, "Réparé : une boucle de dépendances est une erreur de conception, il faut la signaler tout de suite.",
          tests=[f"ordre({TACHES})", {"appel": "ordre({'a': ['b'], 'b': ['a']})", "leve": "ValueError"}, {"appel": "ordre({'a': [], 'b': ['c'], 'c': ['b']})", "leve": "ValueError"}]),
       S741_R2)],
    {"consigne": "Écrire vagues(taches) : comme ordre, mais elle renvoie la liste des vagues (chaque vague est la liste des tâches prêtes ensemble), et lève une ValueError en cas de boucle.",
     "code": "\ndef vagues(taches):\n    pass\n",
     "indices": ["Reprendre ordre, avec une liste groupes en plus.", "À chaque tour : groupes.append(prets), puis fait = fait + prets.", "return groupes"],
     "solution": S741_E,
     "exercice": ex(S741_E, "C'est juste : chaque vague peut tourner en parallèle, c'est ce que fait Airflow.",
                    tests=[f"vagues({TACHES})", "vagues({'a': [], 'b': ['a'], 'c': ['a'], 'd': ['b', 'c']})", {"appel": "vagues({'x': ['x']})", "leve": "ValueError"}])})

S741 = [
    X(1, "Facile", "Les tâches de départ",
      "Écrire depart(taches), qui renvoie la liste des tâches sans aucune dépendance.", "[nom for nom, avant in taches.items() if not avant]", "def depart(taches):\n    pass\n",
      "def depart(taches):\n    return [nom for nom, avant in taches.items() if not avant]\n", "Ce sont elles que l'orchestrateur lance en premier, souvent en même temps.",
      ex("def depart(taches):\n    return [nom for nom, avant in taches.items() if not avant]\n", "Juste.",
         tests=[f"depart({TACHES})", "depart({'a': ['b'], 'b': []})", "depart({})"])),
    X(2, "Facile", "Une tâche est-elle prête ?",
      "Écrire prete(avant, fait) : elle reçoit la liste des dépendances d'une tâche et la liste des tâches faites, et renvoie True si toutes les dépendances sont faites.",
      "return all(a in fait for a in avant)", "def prete(avant, fait):\n    pass\n", "def prete(avant, fait):\n    return all(a in fait for a in avant)\n",
      "all d'une liste vide vaut True : une tâche sans dépendance est toujours prête.",
      ex("def prete(avant, fait):\n    return all(a in fait for a in avant)\n", "Juste.",
         tests=["prete(['a', 'b'], ['a'])", "prete(['a', 'b'], ['b', 'a', 'c'])", "prete([], [])"])),
    X(3, "Moyen", "Qui dépend de moi ?",
      "Écrire suivantes(taches, nom), qui renvoie la liste des tâches qui dépendent directement de nom.", "[t for t, avant in taches.items() if nom in avant]",
      "def suivantes(taches, nom):\n    pass\n", "def suivantes(taches, nom):\n    return [t for t, avant in taches.items() if nom in avant]\n",
      "Si nom échoue, ce sont ces tâches-là que l'orchestrateur ne lancera pas.",
      ex("def suivantes(taches, nom):\n    return [t for t, avant in taches.items() if nom in avant]\n", "Juste.",
         tests=[f"suivantes({TACHES}, 'controler')", f"suivantes({TACHES}, 'extraire_clients')", f"suivantes({TACHES}, 'rapport')"])),
    X(4, "Moyen", "Lancer dans l'ordre",
      "ordre et TACHES sont écrits. Chaque tâche est une fonction qui ajoute son nom au journal (déjà écrites, dans FONCTIONS). Les lancer dans l'ordre calculé, puis journal contient les noms dans l'ordre où elles ont tourné.",
      "for nom in ordre(TACHES): FONCTIONS[nom]()", f"TACHES = {TACHES}\n" + ORDRE + '\njournal = []\nFONCTIONS = {nom: (lambda n=nom: journal.append(n)) for nom in TACHES}\n',
      f"TACHES = {TACHES}\n" + ORDRE + '\njournal = []\nFONCTIONS = {nom: (lambda n=nom: journal.append(n)) for nom in TACHES}\nfor nom in ordre(TACHES):\n    FONCTIONS[nom]()\n',
      "Un dictionnaire nom → fonction : l'orchestrateur ne connaît que des noms, et appelle la bonne fonction au bon moment.",
      ex(f"TACHES = {TACHES}\n" + ORDRE + '\njournal = []\nFONCTIONS = {nom: (lambda n=nom: journal.append(n)) for nom in TACHES}\nfor nom in ordre(TACHES):\n    FONCTIONS[nom]()\n', "Juste.", noms=["journal"],
         requis=[(r"ordre\(TACHES\)", "Lancer les tâches dans l'ordre renvoyé par ordre(TACHES).")])),
    X(5, "Moyen", "Ajouter une tâche",
      "Le directeur veut un courriel après le rapport. Ajouter la tâche envoyer_mail, qui dépend de rapport, au dictionnaire TACHES, puis plan = ordre(TACHES).",
      "TACHES[\"envoyer_mail\"] = [\"rapport\"]", f"TACHES = {TACHES}\n" + ORDRE,
      f"TACHES = {TACHES}\n" + ORDRE + '\nTACHES["envoyer_mail"] = ["rapport"]\nplan = ordre(TACHES)\n',
      "On n'a pas touché à ordre : ajouter une tâche, c'est ajouter une ligne de description.",
      ex(f"TACHES = {TACHES}\n" + ORDRE + '\nTACHES["envoyer_mail"] = ["rapport"]\nplan = ordre(TACHES)\n', "Juste.", noms=["plan"])),
    X(6, "Défi", "Tout ce qui dépend d'une tâche",
      "Écrire en_aval(taches, nom) : la liste triée de toutes les tâches qui dépendent de nom, directement ou par l'intermédiaire d'autres. "
      "C'est la liste des tâches à ne pas lancer si nom échoue.",
      "Une liste a_voir = [nom], et un ensemble trouve. Tant qu'il reste à voir : prendre une tâche, ajoute ses suivantes directes qui ne sont pas déjà trouvées.",
      "def en_aval(taches, nom):\n    pass\n",
      '''def en_aval(taches, nom):
    trouve = set()
    a_voir = [nom]
    while a_voir:
        t = a_voir.pop()
        for suivante, avant in taches.items():
            if t in avant and suivante not in trouve:
                trouve.add(suivante)
                a_voir.append(suivante)
    return sorted(trouve)
''',
      "Quand extraire_livraisons échoue, Airflow marque toutes ces tâches « upstream_failed » : elles ne tournent pas.",
      ex('''def en_aval(taches, nom):
    trouve = set()
    a_voir = [nom]
    while a_voir:
        t = a_voir.pop()
        for suivante, avant in taches.items():
            if t in avant and suivante not in trouve:
                trouve.add(suivante)
                a_voir.append(suivante)
    return sorted(trouve)
''', "Bravo.", tests=[f"en_aval({TACHES}, 'extraire_livraisons')", f"en_aval({TACHES}, 'charger')", f"en_aval({TACHES}, 'rapport')"])),
]

# ---------------------------------------------------------------- 742 : les relances
API = '''essais = {"n": 0}

def extraire_api():
    essais["n"] = essais["n"] + 1
    if essais["n"] < 3:
        raise ConnectionError("le serveur du fournisseur ne répond pas")
    return "fichier reçu"
'''
RELANCES = '''
def avec_relances(tache, tentatives):
    for i in range(1, tentatives + 1):
        try:
            return tache()
        except ConnectionError as e:
            journal.append(f"essai {i} raté : {e}")
    raise RuntimeError(f"{tache.__name__} a échoué {tentatives} fois")
'''
C742 = API + RELANCES + '''
journal = []
resultat = avec_relances(extraire_api, 5)
print(resultat)
print(journal)'''

S742_R1 = API + RELANCES.replace("            journal.append", "            journal.append") + "\njournal = []\nresultat = avec_relances(extraire_api, 5)\nprint(resultat)"
S742_E = '''
def relancer(tache, tentatives):
    for i in range(1, tentatives + 1):
        try:
            return tache(), i
        except ConnectionError:
            pass
    raise RuntimeError("échec")
'''
L742 = L(742, 2, "Que faire quand une tâche échoue ?",
    "Le serveur du fournisseur ne répond pas à 6 h, mais répond à 6 h 01. La plupart des pannes sont passagères : on relance la tâche, quelques fois, avant de déclarer l'échec. "
    "On garde la trace de chaque essai raté dans un journal, pour comprendre le lendemain. Et si tous les essais échouent, la tâche lève une erreur : "
    "l'orchestrateur ne lance pas les tâches qui en dépendent, et prévient quelqu'un.",
    "try et except (Fondements), et la leçon précédente.",
    "Relancer une tâche avec un nombre de tentatives, attraper une erreur précise, tenir un journal, et lever une erreur après le dernier essai.",
    C742,
    {"1": E("Le compteur d'appels du faux serveur.", [], "on ne peut pas simuler la panne."),
     "3": E("La tâche : appeler l'API du fournisseur. Ici, elle échoue les deux premières fois.", [], "pas de tâche à relancer."),
     "4": E("Un appel de plus.", [], "le serveur échouerait pour toujours."),
     "5": E("Les deux premières fois, le serveur ne répond pas : la ligne suivante lève une erreur.", [("raise ConnectionError", "l'erreur de Python pour un problème de réseau")],
            "le serveur répondrait du premier coup."),
     "7": E("La troisième fois, c'est bon.", [], "la tâche ne renverrait rien."),
     "9": E("La fonction qui relance n'importe quelle tâche.", [("tache", "une fonction, passée sans parenthèses"), ("tentatives", "combien d'essais au plus")],
            "il faudrait écrire les relances dans chaque tâche."),
     "10": E("Essai numéro 1, 2, 3… jusqu'à tentatives.", [("range(1, tentatives + 1)", "de 1 à tentatives compris")], "aucun essai."),
     "11": E("On essaie.", [("try", "si une erreur arrive dans ce bloc, on passe à except au lieu de planter")], "la première panne arrêterait tout."),
     "12": E("Si la tâche marche, on renvoie son résultat tout de suite : plus besoin d'essayer.", [("return", "sort de la fonction, et donc de la boucle")], "on continuerait à essayer."),
     "13": E("Si elle lève une ConnectionError, on l'attrape.", [("seulement ConnectionError", "une autre erreur, comme une faute de code, ne sera pas relancée : la relancer ne servirait à rien")],
             "le programme planterait au premier essai."),
     "14": E("On note l'essai raté, et la boucle passe à l'essai suivant.", [], "personne ne saurait que le serveur a eu des ratés."),
     "17": E("Le journal, vide au départ.", [], "journal n'existe pas."),
     "18": E("On lance l'extraction avec 5 essais au plus.", [("extraire_api", "la fonction elle-même, sans () : c'est avec_relances qui l'appelle")], "rien n'est lancé."),
     "19": E("Au troisième essai, le fichier arrive.", [], "rien ne s'affiche."),
     "20": E("Le journal : deux essais ratés.", [], "on ne voit pas les ratés.")},
    [D("extraire_api échoue les deux premières fois.", "avec_relances(extraire_api, 2)", "Que se passe-t-il ?",
       [("\"fichier reçu\"", "Non : il faudrait un troisième essai."), ("RuntimeError : extraire_api a échoué 2 fois", "Oui : après le dernier essai, la boucle finit et on arrive au raise."),
        ("ConnectionError", "Non : elle est attrapée à chaque fois.")], 1),
     D("La tâche contient une faute de frappe : elle lève NameError.", "avec_relances(tache, 5)", "Combien d'essais ?",
       [("5", "Non : except n'attrape que ConnectionError."), ("1, puis le programme s'arrête avec NameError", "Oui : relancer une faute de code ne sert à rien, il vaut mieux la voir tout de suite."),
        ("0", "Non : le premier essai a lieu.")], 1),
     D("On appelle avec_relances(extraire_api(), 5), avec des parenthèses.", "Que reçoit avec_relances ?", "Quoi ?",
       [("La fonction", "Non : les parenthèses l'appellent tout de suite."), ("Le résultat du premier appel, ou une erreur avant même d'entrer", "Oui : la première panne n'est pas attrapée, car elle arrive avant le try."),
        ("Rien", "Non.")], 1)],
    C(C742, [(11, "try"), (12, "return"), (13, "except"), (15, "raise")],
      "Compléter la fonction de relance.",
      ["Le bloc qui essaie, sans planter : quel mot ?", "Si ça marche, on sort avec le résultat : quel mot ?", "Le bloc qui attrape l'erreur : quel mot ?",
       "Après le dernier essai raté : quel mot lève une erreur ?"],
      "C'est juste : la tâche est relancée, le journal se remplit, et l'échec final est signalé."),
    [R("Quand tous les essais échouent, la fonction renvoie None sans rien dire. La faire lever une RuntimeError après la boucle.",
       API + '''
def avec_relances(tache, tentatives):
    for i in range(1, tentatives + 1):
        try:
            return tache()
        except ConnectionError as e:
            journal.append(f"essai {i} raté : {e}")
''' + "\njournal = []\nresultat = avec_relances(extraire_api, 5)\nprint(resultat)",
       ex(S742_R1, "Réparé : un échec silencieux est le pire des échecs, les tâches suivantes tourneraient sur du vide.",
          tests=[{"avant": "essais['n'] = 0", "appel": "avec_relances(extraire_api, 2)", "leve": "RuntimeError"},
                 {"avant": "essais['n'] = 0", "appel": "avec_relances(extraire_api, 3)"}]),
       S742_R1),
     R("La relance s'arrête au premier essai raté. Le return est mal placé : il renvoie None dans except. Répare.",
       API + '''
def avec_relances(tache, tentatives):
    for i in range(1, tentatives + 1):
        try:
            return tache()
        except ConnectionError as e:
            journal.append(f"essai {i} raté : {e}")
            return None
    raise RuntimeError(f"{tache.__name__} a échoué {tentatives} fois")
''' + "\njournal = []\nresultat = avec_relances(extraire_api, 5)\nprint(resultat)",
       ex(API + RELANCES + "\njournal = []\nresultat = avec_relances(extraire_api, 5)\nprint(resultat)", "Réparé : dans except, on note et on laisse la boucle continuer.",
          noms=["resultat"]),
       API + RELANCES + "\njournal = []\nresultat = avec_relances(extraire_api, 5)\nprint(resultat)")],
    {"consigne": "Écrire relancer(tache, tentatives) : elle essaie la tâche jusqu'à tentatives fois, en ignorant les ConnectionError, et renvoie un couple (résultat, numéro de l'essai qui a marché). "
                 "Si tout échoue, elle lève une RuntimeError.",
     "code": API + "\ndef relancer(tache, tentatives):\n    pass\n",
     "indices": ["for i in range(1, tentatives + 1): try: return tache(), i", "except ConnectionError: pass", "Après la boucle : raise RuntimeError(\"échec\")"],
     "solution": API + S742_E,
     "exercice": ex(API + S742_E, "C'est juste : on sait aussi au bout de combien d'essais la tâche a marché.",
                    tests=[{"avant": "essais['n'] = 0", "appel": "relancer(extraire_api, 5)"}, {"avant": "essais['n'] = 0", "appel": "relancer(extraire_api, 2)", "leve": "RuntimeError"},
                           {"avant": "essais['n'] = 5", "appel": "relancer(extraire_api, 1)"}])})

S742 = [
    X(1, "Facile", "Attraper une panne",
      "Écrire essai_unique(tache) : elle appelle tache() et renvoie son résultat ; si une ConnectionError arrive, elle renvoie \"raté\".",
      "try: return tache()  puis  except ConnectionError: return \"raté\"", API + "\ndef essai_unique(tache):\n    pass\n",
      API + '\ndef essai_unique(tache):\n    try:\n        return tache()\n    except ConnectionError:\n        return "raté"\n',
      "try et except transforment une panne en une valeur qu'on peut regarder.",
      ex(API + '\ndef essai_unique(tache):\n    try:\n        return tache()\n    except ConnectionError:\n        return "raté"\n', "Juste.",
         tests=[{"avant": "essais['n'] = 0", "appel": "essai_unique(extraire_api)"}, {"avant": "essais['n'] = 2", "appel": "essai_unique(extraire_api)"}])),
    X(2, "Facile", "Compter les essais",
      "Avec avec_relances (déjà écrite), lancer extraire_api avec 5 essais, puis nb_rates = le nombre de lignes du journal, et appels = essais[\"n\"].",
      "resultat = avec_relances(extraire_api, 5), puis len(journal)", API + RELANCES + "\njournal = []\n",
      API + RELANCES + '\njournal = []\nresultat = avec_relances(extraire_api, 5)\nnb_rates = len(journal)\nappels = essais["n"]\n',
      "2 ratés et 3 appels : le journal dit exactement ce qui s'est passé.",
      ex(API + RELANCES + '\njournal = []\nresultat = avec_relances(extraire_api, 5)\nnb_rates = len(journal)\nappels = essais["n"]\n', "Juste.", noms=["nb_rates", "appels"],
         requis=[(r"avec_relances\(", "Lancer avec avec_relances.")])),
    X(3, "Moyen", "Un journal avec l'heure",
      "Écrire noter(journal, tache, message) : elle ajoute au journal un dictionnaire {\"tache\": …, \"message\": …}, et renvoie le nombre de lignes du journal.",
      "journal.append({\"tache\": tache, \"message\": message}), puis return len(journal)", "def noter(journal, tache, message):\n    pass\n",
      'def noter(journal, tache, message):\n    journal.append({"tache": tache, "message": message})\n    return len(journal)\n',
      "Un journal en dictionnaires se filtre facilement : toutes les lignes d'une tâche, tous les échecs d'une nuit…",
      ex('def noter(journal, tache, message):\n    journal.append({"tache": tache, "message": message})\n    return len(journal)\n', "Juste.",
         tests=["noter([], 'charger', 'ok')", {"avant": "j = []\nnoter(j, 'extraire', 'raté')", "appel": "noter(j, 'extraire', 'ok')", "puis": "j"}])),
    X(4, "Moyen", "Attendre entre deux essais",
      "Écrire attentes(tentatives, base) : la liste des secondes d'attente avant chaque nouvel essai, qui doublent à chaque fois : base, base × 2, base × 4… "
      "Il y a une attente de moins que de tentatives.",
      "[base * 2 ** i for i in range(tentatives - 1)]", "def attentes(tentatives, base):\n    pass\n", "def attentes(tentatives, base):\n    return [base * 2 ** i for i in range(tentatives - 1)]\n",
      "Doubler l'attente laisse au serveur le temps de se remettre, sans le bombarder. Airflow l'appelle retry_exponential_backoff.",
      ex("def attentes(tentatives, base):\n    return [base * 2 ** i for i in range(tentatives - 1)]\n", "Juste.", tests=["attentes(4, 30)", "attentes(1, 30)", "attentes(3, 5)"])),
    X(5, "Moyen", "Ne pas lancer la suite",
      "Écrire lancer_pipeline(etapes) : etapes est une liste de couples (nom, fonction). Elle lance chaque fonction dans l'ordre ; si une fonction lève une erreur (n'importe laquelle), "
      "elle s'arrête et renvoie {\"ok\": [les noms réussis], \"echec\": le nom de celle qui a échoué}. Si tout marche, \"echec\" vaut None.",
      "Une boucle for nom, f in etapes: try: f() ; ok.append(nom)  except Exception: return {…}", "def lancer_pipeline(etapes):\n    pass\n",
      '''def lancer_pipeline(etapes):
    ok = []
    for nom, f in etapes:
        try:
            f()
        except Exception:
            return {"ok": ok, "echec": nom}
        ok.append(nom)
    return {"ok": ok, "echec": None}
''',
      "Les tâches après l'échec ne tournent pas : on ne charge pas un fichier qui n'a pas été extrait.",
      ex('''def lancer_pipeline(etapes):
    ok = []
    for nom, f in etapes:
        try:
            f()
        except Exception:
            return {"ok": ok, "echec": nom}
        ok.append(nom)
    return {"ok": ok, "echec": None}
''', "Juste.", tests=["lancer_pipeline([('a', lambda: 1), ('b', lambda: 1 / 0), ('c', lambda: 1)])", "lancer_pipeline([('a', lambda: 1), ('b', lambda: 2)])",
                     "lancer_pipeline([('x', lambda: int('abc'))])"])),
    X(6, "Défi", "Relances et journal, ensemble",
      "Écrire avec_relances(tache, tentatives, journal) : comme dans la leçon, mais le journal est un paramètre, et on y note aussi la réussite : \"essai i réussi\". "
      "En cas d'échec final, RuntimeError.",
      "Dans try : r = tache(), journal.append(f\"essai {i} réussi\"), return r.", API + "\ndef avec_relances(tache, tentatives, journal):\n    pass\n",
      API + '''
def avec_relances(tache, tentatives, journal):
    for i in range(1, tentatives + 1):
        try:
            r = tache()
            journal.append(f"essai {i} réussi")
            return r
        except ConnectionError as e:
            journal.append(f"essai {i} raté : {e}")
    raise RuntimeError(f"{tache.__name__} a échoué {tentatives} fois")
''',
      "Passer le journal en paramètre, plutôt que de lire une variable globale, rend la fonction testable toute seule.",
      ex(API + '''
def avec_relances(tache, tentatives, journal):
    for i in range(1, tentatives + 1):
        try:
            r = tache()
            journal.append(f"essai {i} réussi")
            return r
        except ConnectionError as e:
            journal.append(f"essai {i} raté : {e}")
    raise RuntimeError(f"{tache.__name__} a échoué {tentatives} fois")
''', "Bravo.", tests=[{"avant": "essais['n'] = 0\nj = []", "appel": "avec_relances(extraire_api, 5, j)", "puis": "j"},
                     {"avant": "essais['n'] = 0\nj = []", "appel": "avec_relances(extraire_api, 1, j)", "leve": "RuntimeError"}])),
]

# ---------------------------------------------------------------- 743 : planifier et rattraper
JOURS = '''
def jours_a_lancer(dernier_succes, aujourd_hui):
    jours = []
    j = dernier_succes + timedelta(days=1)
    while j <= aujourd_hui:
        jours.append(j.isoformat())
        j = j + timedelta(days=1)
    return jours
'''
C743 = "from datetime import date, timedelta\n" + JOURS + '''
etat = {"dernier_succes": date(2026, 12, 1)}
a_faire = jours_a_lancer(etat["dernier_succes"], date(2026, 12, 4))
for jour in a_faire:
    print("pipeline du", jour)
    etat["dernier_succes"] = date.fromisoformat(jour)
print(a_faire)
print(etat["dernier_succes"].isoformat())'''

S743_R1 = "from datetime import date, timedelta\n" + JOURS
S743_E = "from datetime import date, timedelta\n" + JOURS + '''
def orchestrer(etat, aujourd_hui, pipeline):
    faits = []
    for jour in jours_a_lancer(etat["dernier_succes"], aujourd_hui):
        try:
            pipeline(jour)
        except Exception:
            break
        etat["dernier_succes"] = date.fromisoformat(jour)
        faits.append(jour)
    return faits
'''
L743 = L(743, 3, "Comment planifier un pipeline et rattraper les jours manqués ?",
    "Un pipeline tourne tout seul, chaque matin à 6 h : on dit qu'il est planifié. Sur un serveur, la règle s'écrit souvent en cron : « 0 6 * * * » veut dire « à 6 h 00, tous les jours ». "
    "Mais un serveur s'éteint, un week-end se passe mal. Un bon orchestrateur retient le dernier jour réussi, et à son réveil il lance tous les jours manqués, dans l'ordre. "
    "Airflow appelle ça le rattrapage (catchup, ou backfill).",
    "Les dates en Python, les leçons précédentes, et l'incrémental (étape « Les pipelines ETL »).",
    "Calculer les jours à lancer entre le dernier succès et aujourd'hui avec date et timedelta, et avancer l'état seulement après une réussite.",
    C743,
    {"1": E("date pour un jour du calendrier, timedelta pour une durée.", [], "on ne peut pas compter les jours."),
     "3": E("Les jours à lancer : ceux qui suivent le dernier succès, jusqu'à aujourd'hui compris.", [], "on ne saurait pas quoi rattraper."),
     "4": E("La liste à remplir.", [], "jours n'existe pas."),
     "5": E("On part du lendemain du dernier succès.", [("timedelta(days=1)", "un jour ; date + un jour donne le lendemain, même en fin de mois")], "on relancerait un jour déjà réussi."),
     "6": E("Tant qu'on n'a pas dépassé aujourd'hui.", [("<=", "aujourd'hui compris")], "le jour même ne serait jamais lancé."),
     "7": E("On note le jour, en texte AAAA-MM-JJ.", [("isoformat()", "« 2026-12-02 » : le format des noms de fichiers")], "la liste resterait vide."),
     "8": E("Jour suivant.", [], "le while ne finirait jamais."),
     "9": E("La liste des jours à lancer.", [], "on récupère None."),
     "11": E("L'état de l'orchestrateur : le dernier jour réussi. En vrai, il est enregistré dans une base ou un fichier.", [], "on ne saurait pas d'où repartir."),
     "12": E("Le serveur était éteint du 2 au 4 : trois jours à rattraper.", [], "rien à lancer."),
     "13": E("On lance chaque jour, dans l'ordre.", [("dans l'ordre", "le chargement incrémental du 3 suppose que le 2 est chargé")], "rien n'est rattrapé."),
     "14": E("Ici, le pipeline du jour.", [], "rien ne s'affiche."),
     "15": E("Après la réussite seulement, on avance l'état.", [("fromisoformat", "transforme « 2026-12-02 » en date")],
             "si le serveur s'éteint encore, on recommencerait depuis le début, ou pire, on sauterait un jour."),
     "16": E("Les trois jours rattrapés.", [], "rien ne s'affiche."),
     "17": E("L'état est à jour : le prochain réveil n'aura rien à rattraper.", [], "rien ne s'affiche.")},
    [D("dernier_succes vaut le 2026-12-30.", "jours_a_lancer(date(2026, 12, 30), date(2027, 1, 2))", "Que renvoie-t-elle ?",
       [("[\"2026-12-31\", \"2027-01-01\", \"2027-01-02\"]", "Oui : timedelta passe le changement de mois et d'année sans souci."),
        ("[\"2026-12-31\"]", "Non : on va jusqu'à aujourd'hui compris."), ("[]", "Non : trois jours ont été manqués.")], 0),
     D("dernier_succes vaut aujourd'hui.", "jours_a_lancer(aujourd_hui, aujourd_hui)", "Que renvoie-t-elle ?",
       [("[aujourd'hui]", "Non : on part du lendemain du dernier succès."), ("[]", "Oui : rien à faire, le pipeline a déjà tourné aujourd'hui."), ("Une erreur", "Non.")], 1),
     D("Le pipeline du 3 échoue pendant le rattrapage.", "On avance l'état seulement après une réussite.", "Que vaut dernier_succes ?",
       [("Le 4", "Non : le 3 a échoué, on ne peut pas sauter par-dessus."), ("Le 2", "Oui : le prochain réveil repartira du 3."), ("Le 1er", "Non : le 2 a réussi.")], 1)],
    C(C743, [(5, "timedelta"), (6, "<="), (7, "isoformat"), (15, "fromisoformat")],
      "Compléter le rattrapage.",
      ["Une durée d'un jour : quelle classe de datetime ?", "Jusqu'à aujourd'hui compris : quel signe ?", "Quelle méthode écrit une date en AAAA-MM-JJ ?",
       "Quelle méthode fait l'inverse : du texte vers une date ?"],
      "C'est juste : le pipeline rattrape tout seul les jours manqués."),
    [R("Le jour même n'est jamais lancé : la boucle s'arrête la veille. Réparer la condition.",
       "from datetime import date, timedelta\n" + JOURS.replace("while j <= aujourd_hui", "while j < aujourd_hui"),
       ex(S743_R1, "Réparé : <= garde aujourd'hui dans la liste.",
          tests=["jours_a_lancer(date(2026, 12, 1), date(2026, 12, 3))", "jours_a_lancer(date(2026, 12, 3), date(2026, 12, 4))", "jours_a_lancer(date(2026, 12, 4), date(2026, 12, 4))"]),
       S743_R1),
     R("Le rattrapage relance le dernier jour réussi. Il faut partir du lendemain.",
       "from datetime import date, timedelta\n" + JOURS.replace("j = dernier_succes + timedelta(days=1)", "j = dernier_succes"),
       ex(S743_R1, "Réparé : on ne relance que ce qui n'a pas encore réussi.",
          tests=["jours_a_lancer(date(2026, 12, 1), date(2026, 12, 3))", "jours_a_lancer(date(2026, 12, 31), date(2027, 1, 1))"]),
       S743_R1)],
    {"consigne": "Écrire orchestrer(etat, aujourd_hui, pipeline) : elle lance pipeline(jour) pour chaque jour à rattraper ; après chaque réussite, elle avance etat[\"dernier_succes\"]. "
                 "Au premier échec (n'importe quelle erreur), elle s'arrête. Elle renvoie la liste des jours réussis.",
     "code": "from datetime import date, timedelta\n" + JOURS + "\ndef orchestrer(etat, aujourd_hui, pipeline):\n    pass\n",
     "indices": ["for jour in jours_a_lancer(etat[\"dernier_succes\"], aujourd_hui):", "try: pipeline(jour)  except Exception: break",
                 "Après le try : etat[\"dernier_succes\"] = date.fromisoformat(jour), faits.append(jour)"],
     "solution": S743_E,
     "exercice": ex(S743_E, "Bravo : on a écrit un petit Airflow, avec l'ordre, les relances et le rattrapage.",
                    tests=[{"avant": "e = {'dernier_succes': date(2026, 12, 1)}", "appel": "orchestrer(e, date(2026, 12, 4), lambda j: None)", "puis": "e['dernier_succes'].isoformat()"},
                           {"avant": "e = {'dernier_succes': date(2026, 12, 1)}", "appel": "orchestrer(e, date(2026, 12, 5), lambda j: 1 / 0 if j == '2026-12-03' else None)",
                            "puis": "e['dernier_succes'].isoformat()", "aide": "Le 3 échoue : il faut s'arrêter, et l'état reste au 2."},
                           {"avant": "e = {'dernier_succes': date(2026, 12, 4)}", "appel": "orchestrer(e, date(2026, 12, 4), lambda j: None)"}])})

S743 = [
    X(1, "Facile", "Le lendemain",
      "Écrire lendemain(texte) : elle reçoit un jour en AAAA-MM-JJ et renvoie le jour suivant, au même format.", "(date.fromisoformat(texte) + timedelta(days=1)).isoformat()",
      "from datetime import date, timedelta\n\ndef lendemain(texte):\n    pass\n",
      "from datetime import date, timedelta\n\ndef lendemain(texte):\n    return (date.fromisoformat(texte) + timedelta(days=1)).isoformat()\n",
      "Ne calcule jamais une date à la main : le 31 décembre plus un jour, c'est l'année suivante.",
      ex("from datetime import date, timedelta\n\ndef lendemain(texte):\n    return (date.fromisoformat(texte) + timedelta(days=1)).isoformat()\n", "Juste.",
         tests=["lendemain('2026-12-02')", "lendemain('2026-12-31')", "lendemain('2028-02-28')"])),
    X(2, "Facile", "Combien de jours de retard ?",
      "Écrire jours_manques(dernier_succes, aujourd_hui) : le nombre de jours à rattraper (deux dates reçues).", "(aujourd_hui - dernier_succes).days",
      "from datetime import date, timedelta\n\ndef jours_manques(dernier_succes, aujourd_hui):\n    pass\n",
      "from datetime import date, timedelta\n\ndef jours_manques(dernier_succes, aujourd_hui):\n    return (aujourd_hui - dernier_succes).days\n",
      "Une date moins une date donne une durée ; .days la donne en jours.",
      ex("from datetime import date, timedelta\n\ndef jours_manques(dernier_succes, aujourd_hui):\n    return (aujourd_hui - dernier_succes).days\n", "Juste.",
         tests=["jours_manques(date(2026, 12, 1), date(2026, 12, 4))", "jours_manques(date(2026, 12, 4), date(2026, 12, 4))", "jours_manques(date(2026, 12, 30), date(2027, 1, 2))"])),
    X(3, "Moyen", "Seulement les jours ouvrés",
      "Le dépôt est fermé le samedi et le dimanche. Écrire jours_ouvres(debut, fin) : la liste des jours de debut à fin compris (deux dates), en AAAA-MM-JJ, sans les samedis et dimanches.",
      "Une boucle while comme dans la leçon ; garder j seulement si j.weekday() < 5 (lundi vaut 0, samedi 5).",
      "from datetime import date, timedelta\n\ndef jours_ouvres(debut, fin):\n    pass\n",
      "from datetime import date, timedelta\n\ndef jours_ouvres(debut, fin):\n    jours = []\n    j = debut\n    while j <= fin:\n        if j.weekday() < 5:\n            jours.append(j.isoformat())\n        j = j + timedelta(days=1)\n    return jours\n",
      "En cron, c'est « 0 6 * * 1-5 » : à 6 h, du lundi au vendredi.",
      ex("from datetime import date, timedelta\n\ndef jours_ouvres(debut, fin):\n    jours = []\n    j = debut\n    while j <= fin:\n        if j.weekday() < 5:\n            jours.append(j.isoformat())\n        j = j + timedelta(days=1)\n    return jours\n",
         "Juste.", tests=["jours_ouvres(date(2026, 12, 4), date(2026, 12, 8))", "jours_ouvres(date(2026, 12, 5), date(2026, 12, 6))", "jours_ouvres(date(2026, 12, 1), date(2026, 12, 1))"])),
    X(4, "Moyen", "Lire une règle cron simple",
      "Écrire heure_cron(regle), qui lit une règle cron « minute heure * * * » et renvoie l'heure de lancement en texte HH:MM. « 0 6 * * * » donne « 06:00 ».",
      "minute, heure = regle.split()[:2], puis f\"{int(heure):02d}:{int(minute):02d}\"", "def heure_cron(regle):\n    pass\n",
      'def heure_cron(regle):\n    minute, heure = regle.split()[:2]\n    return f"{int(heure):02d}:{int(minute):02d}"\n',
      "Attention à l'ordre : en cron, la minute vient avant l'heure. C'est une erreur classique.",
      ex('def heure_cron(regle):\n    minute, heure = regle.split()[:2]\n    return f"{int(heure):02d}:{int(minute):02d}"\n', "Juste.",
         tests=["heure_cron('0 6 * * *')", "heure_cron('30 22 * * *')", "heure_cron('5 0 * * 1-5')"])),
    X(5, "Moyen", "Avancer l'état seulement si ça marche",
      "Le pipeline du 2026-12-03 échoue (déjà écrit dans pipeline). Faire la boucle de rattrapage de la leçon du 1er au 5 décembre, en arrêtant au premier échec (try, except Exception, break). "
      "Terminer par dernier = etat[\"dernier_succes\"].isoformat().",
      "Dans la boucle : try: pipeline(jour) except Exception: break ; puis seulement après, avance l'état.",
      "from datetime import date, timedelta\n" + JOURS + '\ndef pipeline(jour):\n    if jour == "2026-12-03":\n        raise ConnectionError("serveur éteint")\n\netat = {"dernier_succes": date(2026, 12, 1)}\n',
      "from datetime import date, timedelta\n" + JOURS + '\ndef pipeline(jour):\n    if jour == "2026-12-03":\n        raise ConnectionError("serveur éteint")\n\netat = {"dernier_succes": date(2026, 12, 1)}\n'
      + 'for jour in jours_a_lancer(etat["dernier_succes"], date(2026, 12, 5)):\n    try:\n        pipeline(jour)\n    except Exception:\n        break\n    etat["dernier_succes"] = date.fromisoformat(jour)\ndernier = etat["dernier_succes"].isoformat()\n',
      "L'état reste au 2 : le prochain réveil repartira du 3, sans rien perdre ni sauter.",
      ex("from datetime import date, timedelta\n" + JOURS + '\ndef pipeline(jour):\n    if jour == "2026-12-03":\n        raise ConnectionError("serveur éteint")\n\netat = {"dernier_succes": date(2026, 12, 1)}\n'
         + 'for jour in jours_a_lancer(etat["dernier_succes"], date(2026, 12, 5)):\n    try:\n        pipeline(jour)\n    except Exception:\n        break\n    etat["dernier_succes"] = date.fromisoformat(jour)\ndernier = etat["dernier_succes"].isoformat()\n',
         "Juste.", noms=["dernier"], requis=[(r"break", "Arrêter la boucle au premier échec avec break.")])),
    X(6, "Défi", "Le petit orchestrateur complet",
      "Écrire nuit(etat, aujourd_hui, taches) : taches est un dictionnaire nom → (dépendances, fonction). Pour chaque jour à rattraper, elle lance toutes les tâches dans l'ordre de leurs dépendances, "
      "chaque fonction recevant le jour. Si une tâche lève une erreur, la nuit s'arrête. Elle renvoie le journal : une liste de textes « jour nom ».",
      "Calculer l'ordre une fois (comme ordre, avec les dépendances taches[nom][0]), puis deux boucles : les jours, puis les tâches. Un seul try autour des deux boucles suffit ; avancer l'état après chaque jour complet.",
      "from datetime import date, timedelta\n" + JOURS + "\ndef nuit(etat, aujourd_hui, taches):\n    pass\n",
      "from datetime import date, timedelta\n" + JOURS + '''
def nuit(etat, aujourd_hui, taches):
    fait = []
    while len(fait) < len(taches):
        fait = fait + [n for n, (avant, f) in taches.items() if n not in fait and all(a in fait for a in avant)]
    journal = []
    try:
        for jour in jours_a_lancer(etat["dernier_succes"], aujourd_hui):
            for nom in fait:
                taches[nom][1](jour)
                journal.append(f"{jour} {nom}")
            etat["dernier_succes"] = date.fromisoformat(jour)
    except Exception:
        pass
    return journal
''',
      "Ordre des tâches, rattrapage des jours, arrêt au premier échec, état qui n'avance qu'après une réussite : c'est le travail d'Airflow, en vingt lignes.",
      ex("from datetime import date, timedelta\n" + JOURS + '''
def nuit(etat, aujourd_hui, taches):
    fait = []
    while len(fait) < len(taches):
        fait = fait + [n for n, (avant, f) in taches.items() if n not in fait and all(a in fait for a in avant)]
    journal = []
    try:
        for jour in jours_a_lancer(etat["dernier_succes"], aujourd_hui):
            for nom in fait:
                taches[nom][1](jour)
                journal.append(f"{jour} {nom}")
            etat["dernier_succes"] = date.fromisoformat(jour)
    except Exception:
        pass
    return journal
''', "Bravo : un vrai petit orchestrateur.",
         tests=[{"avant": "e = {'dernier_succes': date(2026, 12, 1)}", "appel": "nuit(e, date(2026, 12, 3), {'charger': (['extraire'], lambda j: None), 'extraire': ([], lambda j: None)})",
                 "puis": "e['dernier_succes'].isoformat()"},
                {"avant": "e = {'dernier_succes': date(2026, 12, 1)}",
                 "appel": "nuit(e, date(2026, 12, 4), {'extraire': ([], lambda j: None), 'charger': (['extraire'], lambda j: 1 / 0 if j == '2026-12-03' else None)})",
                 "puis": "e['dernier_succes'].isoformat()"}])),
]

LECONS = [L741, L742, L743]
EXOS = {741: S741, 742: S742, 743: S743}
SUJETS = {741: "Dépendances, DAG", 742: "Relances, journal", 743: "Planifier, rattraper"}
