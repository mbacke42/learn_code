"""Leçons 435 à 439 : construire une API avec FastAPI, juste avant le projet « mettre le modèle en Docker »."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonctions"))
from commun_fn import E, D, ex, C, R, X  # noqa: E402

MODULE = "Outils"
ETAPE_TITRE = "Construire une API"


def L(id_, numero, titre, intro, deja, nouveau, code, explications, deviner, completer, reparer, ecrire, **k):
    return {"id": id_, "module": MODULE, "etape": 5, "numero": numero, "titre": titre, "intro": intro, "deja": deja, "nouveau": nouveau,
            "code": code, "explications": explications, "deviner": deviner, "completer": completer, "reparer": reparer, "ecrire": ecrire, **k}


TETE = "from fastapi import FastAPI\nfrom web import demander\n\napp = FastAPI()\n"

# ---------------------------------------------------------------- 435 : qu'est-ce qu'une API ?
C435 = '''from web import demander, api_colis

r = demander(api_colis, "/colis/P12")
print(r.statut, r.contenu)
statut = r.contenu["statut"]
print(statut)
r2 = demander(api_colis, "/colis/P99")
print(r2.statut, r2.contenu)
r3 = demander(api_colis, "/retards?ville=Reims")
moyenne = sum(r3.contenu["retards"]) / len(r3.contenu["retards"])
print(moyenne)'''

S435_R1 = C435.split("\nr2 =")[0].replace("print(statut)", "") .rstrip() + "\n" + '''r3 = demander(api_colis, "/retards?ville=Reims")
moyenne = sum(r3.contenu["retards"]) / len(r3.contenu["retards"])
print(moyenne)'''

S435_E = '''from web import demander, api_colis

statut_p31 = demander(api_colis, "/colis/P31").contenu["statut"]
nb_lille = len(demander(api_colis, "/retards?ville=Lille").contenu["retards"])
print(statut_p31, nb_lille)'''

L435 = L(435, 1, "Qu'est-ce qu'une API, et comment lui poser une question ?",
    "Une API est un programme qui attend des questions et renvoie des réponses. On ne clique pas : on envoie une adresse, comme /colis/P12, "
    "et la réponse revient en JSON, que Python lit comme un dictionnaire. Avant d'en écrire une, on en interroge une toute faite : "
    "l'API de suivi des colis du dépôt. demander fait ce que ferait le navigateur ou curl, sans lancer de serveur.",
    "Les dictionnaires et les listes, et l'étape « Écrire ses fonctions » des Fondements.",
    "Lire une adresse (le chemin et les paramètres), une réponse JSON, et les codes 200, 404 et 422.",
    C435,
    {"1": E("On prend demander, qui pose les questions, et api_colis, une API déjà écrite.", [("api_colis", "l'API de suivi des colis du dépôt : regarder ses guichets dans le dessin")],
            "demander n'existe pas."),
     "3": E("Une question : « où en est le colis P12 ? »", [("\"/colis/P12\"", "le chemin : le guichet /colis/…, avec le numéro dedans"),
                                                         ("r", "la réponse : un statut et un contenu")], "r n'existe pas."),
     "4": E("Afficher le statut et le contenu.", [("200", "« tout va bien »"), ("le contenu", "le JSON renvoyé, déjà transformé en dictionnaire Python")], "rien ne s'affiche."),
     "5": E("On lit une case du dictionnaire, comme n'importe quel dictionnaire.", [("[\"statut\"]", "la clé, écrite exactement comme dans le JSON")], "statut n'existe pas."),
     "6": E("Afficher « en route ».", [("statut", "une simple chaîne de caractères")], "le statut ne s'affiche pas."),
     "7": E("Un colis qui n'existe pas.", [("P99", "inconnu de l'API")], "r2 n'existe pas."),
     "8": E("La réponse 404 : « pas trouvé ». L'API explique pourquoi dans detail.", [("404", "ce qu'on demande n'existe pas"), ("detail", "le message de l'API")],
            "on ne voit pas l'erreur."),
     "9": E("Un autre guichet, avec un paramètre après le point d'interrogation.", [("?ville=Reims", "un paramètre : son nom, =, sa valeur"),
                                                                                   ("plusieurs", "on les sépare par & : ?ville=Reims&mois=12")], "r3 n'existe pas."),
     "10": E("La réponse contient une liste : on calcule dessus comme d'habitude.", [("r3.contenu[\"retards\"]", "[12, 30, 3]")], "moyenne n'existe pas."),
     "11": E("Afficher le retard moyen de Reims.", [("15.0", "(12 + 30 + 3) / 3")], "rien ne s'affiche.")},
    [D("demander(api_colis, \"/retards?ville=Reims\")", "/retards?ville=Reims", "Qu'est-ce qui est le paramètre ?",
       [("/retards", "Non : c'est le chemin, le guichet."), ("ville=Reims", "Oui : après le ?, un nom et sa valeur. Plusieurs paramètres se séparent par &."),
        ("Reims seulement", "Non : le paramètre a un nom, ville.")], 1),
     D("La réponse a le statut 404.", "r2.statut", "Que veut dire 404 ?",
       [("Le serveur a planté", "Non : un plantage, c'est 500."), ("Ce qu'on demande n'existe pas", "Oui : 404, « pas trouvé ». 200 veut dire que tout va bien, 422 que la question est mal formée."),
        ("La réponse est vide", "Non.")], 1),
     D("r.contenu vaut {\"numero\": \"P12\", \"ville\": \"Reims\", \"statut\": \"en route\"}.", "r.contenu[\"ville\"]", "Que vaut-il ?",
       [("\"Reims\"", "Oui : le JSON est devenu un dictionnaire Python, on le lit avec ses clés."), ("Une erreur", "Non : la clé existe."), ("\"ville\"", "Non : c'est la clé, pas la valeur.")], 0)],
    C(C435, [(3, "demander"), (5, "contenu"), (9, "?")],
      "Compléter : une question, la lecture du JSON, puis un paramètre.",
      ["Premier trou : la fonction qui pose la question à l'API.", "Deuxième trou : où se trouve le JSON de la réponse ?", "Troisième trou : le signe qui sépare le chemin des paramètres."],
      "C'est juste : une adresse, une réponse, un dictionnaire."),
    [R("L'API répond 404 au lieu de donner les retards de Reims : l'adresse est mal écrite. La corriger.",
       S435_R1.replace("/retards?ville=Reims", "/retards&ville=Reims"),
       ex(S435_R1, "Réparé : les paramètres viennent après un ?. Le & sert seulement à en séparer plusieurs.", noms=["moyenne"], affiche=["moyenne"]),
       S435_R1),
     R("Le programme plante en lisant le statut. Lire l'erreur : la clé est-elle écrite comme dans le JSON ?",
       C435.split("\nr2 =")[0].replace('["statut"]', '["status"]'),
       ex(C435.split("\nr2 =")[0], "Réparé : une clé s'écrit exactement comme dans le JSON, ici en français.", noms=["statut"], affiche=["statut"]),
       C435.split("\nr2 =")[0])],
    {"consigne": "Avec api_colis, ranger dans statut_p31 le statut du colis P31, et dans nb_lille le nombre de retards connus pour Lille. Afficher les deux.",
     "code": "from web import demander, api_colis\n",
     "indices": ["Le statut : demander(api_colis, \"/colis/P31\").contenu[\"statut\"]", "Les retards de Lille : le guichet /retards, avec ?ville=Lille, puis len de la liste."],
     "solution": S435_E,
     "exercice": ex(S435_E, "C'est juste : on sait interroger une API et lire sa réponse.", noms=["statut_p31", "nb_lille"], affiche=["statut_p31", "nb_lille"])})

BASE435 = "from web import demander, api_colis\n\n"
S435 = [
    X(1, "Facile", "Découper une adresse", "Ranger dans chemin la partie avant le ?, et dans ville la valeur du paramètre ville.",
      "adresse.split(\"?\") coupe en deux. Puis la deuxième partie : \"ville=Lyon\".split(\"=\")[1].", 'adresse = "/retards?ville=Lyon"\n',
      'adresse = "/retards?ville=Lyon"\nchemin, parametres = adresse.split("?")\nville = parametres.split("=")[1]\nprint(chemin, ville)\n',
      "Une adresse, c'est un chemin (le guichet) puis des paramètres. Savoir la lire, c'est savoir ce qu'on demande.",
      ex('adresse = "/retards?ville=Lyon"\nchemin, parametres = adresse.split("?")\nville = parametres.split("=")[1]\n', "Juste.", noms=["chemin", "ville"])),
    X(2, "Facile", "Écrire l'adresse", "Ranger dans adresse l'adresse du suivi du colis P7, la demander à api_colis, puis ranger dans ville la ville du colis.",
      "adresse = \"/colis/P7\". Puis demander(api_colis, adresse).contenu[\"ville\"].", BASE435,
      BASE435 + 'adresse = "/colis/P7"\nville = demander(api_colis, adresse).contenu["ville"]\nprint(ville)\n',
      "Le numéro du colis fait partie du chemin : c'est un paramètre de chemin.",
      ex(BASE435 + 'adresse = "/colis/P7"\nville = demander(api_colis, adresse).contenu["ville"]\n', "Juste.", noms=["adresse", "ville"])),
    X(3, "Moyen", "Est-il livré ?", "Ranger dans livre True si le colis P7 a le statut « livré », False sinon.",
      "livre = demander(...).contenu[\"statut\"] == \"livré\"", BASE435,
      BASE435 + 'livre = demander(api_colis, "/colis/P7").contenu["statut"] == "livré"\nprint(livre)\n',
      "Une réponse d'API se lit puis se teste comme n'importe quelle donnée.",
      ex(BASE435 + 'livre = demander(api_colis, "/colis/P7").contenu["statut"] == "livré"\n', "Juste.", noms=["livre"])),
    X(4, "Moyen", "Les gros retards de Lyon", "Demander les retards de Lyon, puis ranger dans nb_gros le nombre de retards de plus de 10 minutes.",
      "La liste est dans contenu[\"retards\"]. Puis len([r for r in retards if r > 10]).", BASE435,
      BASE435 + 'retards = demander(api_colis, "/retards?ville=Lyon").contenu["retards"]\nnb_gros = len([r for r in retards if r > 10])\nprint(nb_gros)\n',
      "C'est le travail de tous les jours : interroger une API, puis calculer sur sa réponse.",
      ex(BASE435 + 'retards = demander(api_colis, "/retards?ville=Lyon").contenu["retards"]\nnb_gros = len([r for r in retards if r > 10])\n', "Juste.", noms=["nb_gros"])),
    X(5, "Difficile", "Les codes de réponse", "Pour chaque colis de la liste, demander son suivi et range le statut HTTP (200, 404…) dans la liste codes.",
      "codes = [demander(api_colis, \"/colis/\" + n).statut for n in numeros]", BASE435 + 'numeros = ["P12", "P99", "P7"]\n',
      BASE435 + 'numeros = ["P12", "P99", "P7"]\ncodes = [demander(api_colis, "/colis/" + n).statut for n in numeros]\nprint(codes)\n',
      "Un programme qui appelle une API vérifie toujours le statut avant de lire le contenu : un 404 n'a pas de champ « statut ».",
      ex(BASE435 + 'numeros = ["P12", "P99", "P7"]\ncodes = [demander(api_colis, "/colis/" + n).statut for n in numeros]\n', "Juste.", noms=["codes"])),
    X(6, "Difficile", "Un paramètre mal nommé",
      "L'API répond 422 : la question est mal formée. Le paramètre doit s'appeler exactement comme l'API l'attend (regarde le guichet dans le dessin). Corriger, puis ranger la liste des retards dans retards_lyon.",
      "Les noms de paramètres respectent les majuscules : ville, pas Ville.", BASE435 + 'r = demander(api_colis, "/retards?Ville=Lyon")\nprint(r.statut, r.contenu)\n',
      BASE435 + 'r = demander(api_colis, "/retards?ville=Lyon")\nretards_lyon = r.contenu["retards"]\nprint(retards_lyon)\n',
      "422 veut dire que le guichet existe, mais que ce qu'on lui donne ne va pas : un paramètre manque, ou n'a pas le bon type.",
      ex(BASE435 + 'r = demander(api_colis, "/retards?ville=Lyon")\nretards_lyon = r.contenu["retards"]\n', "Juste.", noms=["retards_lyon"])),
]

# ---------------------------------------------------------------- 436 : ta première API
C436 = TETE + '''
@app.get("/sante")
def sante():
    return {"ok": True}

@app.get("/depots")
def depots():
    return ["Reims", "Tagnon"]

print(demander(app, "/sante").contenu)
print(demander(app, "/depots").contenu)
print(demander(app, "/inconnu").statut)'''

S436_E = TETE + '''
@app.get("/vehicules")
def vehicules():
    return {"camions": 12, "utilitaires": 5}

@app.get("/bonjour")
def bonjour():
    return "Bonjour"

print(demander(app, "/vehicules").contenu)'''

L436 = L(436, 2, "Comment écrire sa première API ?",
    "Une API FastAPI, c'est une application (app = FastAPI()) et des fonctions Python ordinaires. Au-dessus de chaque fonction, "
    "@app.get(\"/adresse\") ouvre un guichet : quand une question arrive à cette adresse, FastAPI appelle la fonction, "
    "et ce qu'elle renvoie part en JSON. On sait déjà écrire les fonctions : il reste à les brancher.",
    "Interroger une API (leçon précédente), écrire des fonctions qui renvoient, et le @ des décorateurs (Fondements, étape « Écrire ses fonctions »).",
    "FastAPI(), @app.get, et ce que devient ce que renvoie la fonction.",
    C436,
    {"1": E("On prend FastAPI.", [("FastAPI", "la bibliothèque qui fabrique l'API")], "FastAPI() plante."),
     "2": E("Et demander, pour poser des questions sans lancer de serveur.", [("demander", "comme curl ou le navigateur")], "demander n'existe pas."),
     "4": E("L'application : pour l'instant, elle n'a aucun guichet.", [("app", "c'est elle que uvicorn lancera, sous ce nom")], "les @app.get plantent."),
     "6": E("Ouvrir le guichet /sante. Le @ donne la fonction juste en dessous à app.get, qui l'enregistre.",
            [("@app.get", "répondre aux questions GET, celles d'un navigateur"), ("\"/sante\"", "l'adresse du guichet")], "la fonction existe, mais aucune adresse n'y mène."),
     "7": E("Une fonction Python ordinaire.", [("sante", "son nom n'a pas d'importance pour l'adresse")], "il n'y a rien sous le décorateur : erreur."),
     "8": E("Ce qu'elle renvoie part en JSON.", [("{\"ok\": True}", "un dictionnaire devient un objet JSON : {\"ok\": true}")], "la réponse est null."),
     "10": E("Un deuxième guichet.", [("\"/depots\"", "une autre adresse")], "/depots répondrait 404."),
     "11": E("Sa fonction.", [("depots", "pas de paramètre")], "erreur."),
     "12": E("Une liste devient un tableau JSON.", [("[\"Reims\", \"Tagnon\"]", "les deux dépôts")], "la réponse est null."),
     "14": E("On pose la question à /sante : FastAPI appelle sante() et renvoie ce qu'elle renvoie.", [(".contenu", "{'ok': True}")], "rien ne s'affiche."),
     "15": E("Puis à /depots.", [("[\"Reims\", \"Tagnon\"]", "la liste")], "rien ne s'affiche."),
     "16": E("Une adresse sans guichet : 404.", [("404", "FastAPI répond tout seul, aucune des fonctions n'est appelée")], "on ne voit pas le 404.")},
    [D("On enlève la ligne @app.get(\"/depots\"), mais on garde la fonction depots.", "demander(app, \"/depots\").statut", "Que répond l'API ?",
       [("200", "Non : sans décorateur, aucune adresse ne mène à la fonction."), ("404", "Oui : la fonction existe, mais elle n'est pas un guichet."), ("422", "Non.")], 1),
     D("def sante():\n    print({\"ok\": True})", "demander(app, \"/sante\").contenu", "Que vaut le contenu ?",
       [("{'ok': True}", "Non : print affiche sur l'écran du serveur, il ne renvoie rien."), ("None", "Oui : sans return, la fonction renvoie None, qui devient null en JSON."),
        ("Une erreur", "Non : FastAPI accepte None.")], 1),
     D("@app.get(\"/sante\") au-dessus de def etat_du_serveur():", "Quelle adresse faut-il demander ?", "Laquelle ?",
       [("/etat_du_serveur", "Non : c'est le décorateur qui donne l'adresse, pas le nom de la fonction."), ("/sante", "Oui : l'adresse est écrite dans @app.get.")], 1)],
    C(C436, [(4, "FastAPI"), (6, "@app.get"), (8, "return")],
      "Compléter l'application et son premier guichet.",
      ["Premier trou : ce qui fabrique l'application.", "Deuxième trou : le décorateur qui ouvre un guichet pour les questions GET.", "Troisième trou : le mot qui donne la réponse."],
      "C'est juste : une application, un guichet, une réponse."),
    [R("/depots répond 404. La fonction est pourtant écrite : qu'est-ce qui la relie à l'adresse ?",
       C436.replace('@app.get("/depots")\n', ''),
       ex(C436, "Réparé : c'est le décorateur qui transforme une fonction en guichet.",
          tests=[{"appel": "demander(app, '/depots').contenu", "aide": "Ajouter @app.get(\"/depots\") juste au-dessus de def depots():"}]),
       C436),
     R("/sante répond null au lieu de {\"ok\": true}.",
       C436.replace('    return {"ok": True}', '    print({"ok": True})'),
       ex(C436, "Réparé : FastAPI envoie ce que la fonction renvoie, pas ce qu'elle affiche.",
          tests=[{"appel": "demander(app, '/sante').contenu", "aide": "La fonction affiche au lieu de renvoyer : remplacer print par return."}]),
       C436)],
    {"consigne": "Écrire une API avec deux guichets : /vehicules renvoie {\"camions\": 12, \"utilitaires\": 5}, et /bonjour renvoie le texte \"Bonjour\". "
                 "Afficher le contenu de /vehicules.",
     "code": TETE,
     "indices": ["Pour chaque guichet : @app.get(\"/adresse\"), puis une fonction qui renvoie la réponse.", "print(demander(app, \"/vehicules\").contenu)"],
     "solution": S436_E,
     "exercice": ex(S436_E, "C'est juste : l'API a deux guichets.", tests=["demander(app, '/vehicules').contenu", "demander(app, '/bonjour').contenu"],
                    affiche=["camions"])})

S436 = [
    X(1, "Facile", "Le guichet de santé", "Ajouter un guichet /sante qui renvoie {\"ok\": True}. Toutes les API en ont un : il sert à vérifier qu'elles tournent.",
      "@app.get(\"/sante\"), puis def sante(): return {\"ok\": True}", TETE,
      TETE + '\n@app.get("/sante")\ndef sante():\n    return {"ok": True}\n',
      "Les outils de surveillance appellent /sante toutes les minutes : si la réponse ne vient pas, ils préviennent quelqu'un.",
      ex(TETE + '\n@app.get("/sante")\ndef sante():\n    return {"ok": True}\n', "Juste.", tests=["demander(app, '/sante').contenu", "demander(app, '/sante').statut"])),
    X(2, "Facile", "La liste des dépôts", "Ajouter un guichet /depots qui renvoie la liste [\"Reims\", \"Tagnon\"].",
      "La fonction renvoie directement la liste.", TETE, TETE + '\n@app.get("/depots")\ndef depots():\n    return ["Reims", "Tagnon"]\n',
      "Une liste Python devient un tableau JSON.",
      ex(TETE + '\n@app.get("/depots")\ndef depots():\n    return ["Reims", "Tagnon"]\n', "Juste.", tests=["demander(app, '/depots').contenu"])),
    X(3, "Moyen", "Deux guichets", "Ajouter /version, qui renvoie {\"version\": \"1.0\"}, et /equipe, qui renvoie {\"nom\": \"data\", \"membres\": 3}.",
      "Deux décorateurs, deux fonctions avec des noms différents.", TETE,
      TETE + '\n@app.get("/version")\ndef version():\n    return {"version": "1.0"}\n\n@app.get("/equipe")\ndef equipe():\n    return {"nom": "data", "membres": 3}\n',
      "Chaque adresse a sa fonction. Deux fonctions ne peuvent pas porter le même nom : la deuxième remplacerait la première.",
      ex(TETE + '\n@app.get("/version")\ndef version():\n    return {"version": "1.0"}\n\n@app.get("/equipe")\ndef equipe():\n    return {"nom": "data", "membres": 3}\n', "Juste.",
         tests=["demander(app, '/version').contenu", "demander(app, '/equipe').contenu"])),
    X(4, "Moyen", "Le guichet introuvable", "/horaires répond 404. Trouver pourquoi et réparer.",
      "Comparer l'adresse du décorateur à celle qu'on demande.", TETE + '\n@app.get("/horaire")\ndef horaires():\n    return {"ouverture": "7h", "fermeture": "19h"}\n\nprint(demander(app, "/horaires").statut)\n',
      TETE + '\n@app.get("/horaires")\ndef horaires():\n    return {"ouverture": "7h", "fermeture": "19h"}\n\nprint(demander(app, "/horaires").statut)\n',
      "L'adresse doit être écrite à l'identique, lettre pour lettre. C'est le premier réflexe devant un 404.",
      ex(TETE + '\n@app.get("/horaires")\ndef horaires():\n    return {"ouverture": "7h", "fermeture": "19h"}\n', "Juste.", tests=["demander(app, '/horaires').contenu"])),
    X(5, "Moyen", "Une réponse vide", "/meteo répond null. La réparer pour qu'elle renvoie {\"Reims\": \"pluie\"}.",
      "Une fonction de guichet renvoie, elle n'affiche pas.", TETE + '\n@app.get("/meteo")\ndef meteo():\n    print({"Reims": "pluie"})\n',
      TETE + '\n@app.get("/meteo")\ndef meteo():\n    return {"Reims": "pluie"}\n',
      "null dans une réponse, c'est presque toujours un return oublié.",
      ex(TETE + '\n@app.get("/meteo")\ndef meteo():\n    return {"Reims": "pluie"}\n', "Juste.", tests=["demander(app, '/meteo').contenu"])),
    X(6, "Difficile", "Le nombre de commandes du jour",
      "Au démarrage de l'API, lire donnees/commandes.csv avec pandas. Ajouter un guichet /commandes/nombre qui renvoie {\"nombre\": …}, le nombre de lignes du fichier.",
      "Lire le fichier une fois, sous app = FastAPI(). Dans la fonction : return {\"nombre\": len(commandes)}.", TETE + "import pandas as pd\n",
      TETE + 'import pandas as pd\n\ncommandes = pd.read_csv("donnees/commandes.csv")\n\n@app.get("/commandes/nombre")\ndef nombre():\n    return {"nombre": len(commandes)}\n',
      "Les données sont lues une fois au démarrage, pas à chaque question : c'est plus rapide. On fera pareil avec le modèle.",
      ex(TETE + 'import pandas as pd\n\ncommandes = pd.read_csv("donnees/commandes.csv")\n\n@app.get("/commandes/nombre")\ndef nombre():\n    return {"nombre": len(commandes)}\n', "Juste.",
         tests=["demander(app, '/commandes/nombre').contenu"], fichiers=["donnees/commandes.csv"])),
]

# ---------------------------------------------------------------- 437 : recevoir des paramètres
C437 = '''from fastapi import FastAPI, HTTPException
from web import demander

app = FastAPI()
COLIS = {"P12": "en route", "P7": "livré"}

@app.get("/prix")
def prix(km: float, express: bool = False):
    total = 5 + 0.8 * km
    return {"prix": round(total * 1.5 if express else total, 2)}

@app.get("/colis/{numero}")
def colis(numero: str):
    if numero not in COLIS:
        raise HTTPException(status_code=404, detail="colis inconnu")
    return {"numero": numero, "statut": COLIS[numero]}

print(demander(app, "/prix?km=100").contenu)
print(demander(app, "/prix?km=100&express=true").contenu)
print(demander(app, "/prix?km=abc").statut)
print(demander(app, "/colis/P99").contenu)'''

T437 = "from fastapi import FastAPI, HTTPException\nfrom web import demander\n\napp = FastAPI()\n"
S437_E = T437 + '''RETARDS = {"Reims": [12, 30, 3], "Lille": [0, 8]}

@app.get("/retard_moyen/{ville}")
def retard_moyen(ville: str):
    if ville not in RETARDS:
        raise HTTPException(status_code=404, detail="ville inconnue")
    r = RETARDS[ville]
    return {"ville": ville, "moyenne": sum(r) / len(r)}

print(demander(app, "/retard_moyen/Reims").contenu)'''

L437 = L(437, 3, "Comment une API reçoit-elle des paramètres ?",
    "Un guichet utile reçoit des informations : une distance, un numéro de colis. Il suffit de les mettre en paramètres de la fonction, avec leur type : "
    "FastAPI les lit dans l'adresse, les convertit, et refuse tout seul ce qui ne va pas (une erreur 422). "
    "Un paramètre écrit dans le chemin ({numero}) identifie une chose ; un paramètre après le ? règle la question. Et quand la chose n'existe pas, on répond 404 avec HTTPException.",
    "Écrire un guichet (leçon précédente), les types et les valeurs par défaut (Fondements, étape « Écrire ses fonctions »).",
    "Les paramètres d'adresse et de chemin, leurs types, les paramètres facultatifs, et les erreurs 404 et 422.",
    C437,
    {"1": E("On prend aussi HTTPException, pour répondre par une erreur.", [("HTTPException", "une erreur que FastAPI transforme en réponse 404, 400…")], "raise HTTPException plante."),
     "2": E("Et demander.", [], "demander n'existe pas."),
     "4": E("L'application.", [], "les guichets plantent."),
     "5": E("Les colis connus, pour l'exemple.", [("COLIS", "un dictionnaire : numéro → statut")], "colis() plante."),
     "7": E("Le guichet du prix.", [("\"/prix\"", "pas de {…} dans l'adresse : les paramètres viendront après le ?")], "/prix répond 404."),
     "8": E("Les paramètres de la fonction deviennent les paramètres de l'adresse.", [("km: float", "obligatoire, et doit être un nombre : sinon 422"),
                                                                                     ("express: bool = False", "facultatif : true, false, 1, 0 sont acceptés")],
            "le guichet n'a pas de fonction."),
     "9": E("km est déjà un nombre : FastAPI a converti le texte « 100 ».", [("5 + 0.8 * km", "le tarif")], "total n'existe pas."),
     "10": E("Renvoyer le prix, majoré de 50 % en express.", [("x if condition else y", "un if écrit en une ligne")], "la réponse est null."),
     "12": E("Un paramètre dans le chemin : la partie {numero} de l'adresse.", [("{numero}", "/colis/P12 donne numero = \"P12\"")], "/colis/P12 répond 404."),
     "13": E("Le nom entre accolades et le paramètre doivent être identiques.", [("numero: str", "un texte")], "le guichet n'a pas de fonction."),
     "14": E("Le colis existe-t-il ? Sinon, la ligne suivante répond 404 avec un message clair, et la fonction s'arrête là. S'il existe, la dernière ligne le renvoie.",
             [("not in", "absent du dictionnaire"), ("raise HTTPException", "comme raise dans les Fondements, mais FastAPI en fait une réponse 404"),
              ("detail", "le message que verra celui qui demande")],
             "on lirait un colis qui n'existe pas : plantage, réponse 500."),
     "18": E("100 km : 5 + 80 = 85 €.", [("?km=100", "le texte « 100 », converti en 100.0")], "rien ne s'affiche."),
     "19": E("En express : 85 × 1.5.", [("&express=true", "deux paramètres, séparés par &")], "rien ne s'affiche."),
     "20": E("« abc » n'est pas un nombre : le guichet refuse, la fonction n'est même pas appelée.", [("422", "la question est mal formée")], "on ne voit pas le refus."),
     "21": E("Un colis inconnu : la fonction répond 404 avec son message.", [("detail", "« colis inconnu »")], "on ne voit pas le message.")},
    [D("def prix(km: float, express: bool = False)", "demander(app, \"/prix\")", "Que répond l'API ?",
       [("Le prix pour 0 km", "Non : km n'a pas de valeur par défaut."), ("422", "Oui : km est obligatoire et il manque. FastAPI le dit dans detail."),
        ("404", "Non : le guichet /prix existe.")], 1),
     D("def colis(numero: str) sous @app.get(\"/colis/{numero}\")", "demander(app, \"/colis/P7\")", "Que vaut numero dans la fonction ?",
       [("\"P7\"", "Oui : la partie du chemin à la place de {numero}."), ("\"/colis/P7\"", "Non : seulement la partie entre accolades."), ("Rien, il faut ?numero=P7", "Non : il est dans le chemin.")], 0),
     D("Sans le if et le raise, on demande /colis/P99.", "COLIS[\"P99\"]", "Que répond l'API ?",
       [("404", "Non : personne ne lève l'erreur 404."), ("500", "Oui : KeyError, la fonction plante. Une erreur 500 dit « c'est la faute du serveur » : c'est pour ça qu'on répond 404 nous-mêmes."),
        ("null", "Non.")], 1)],
    C(C437, [(8, "float"), (12, "{numero}"), (15, "404")],
      "Compléter les types, le chemin et l'erreur.",
      ["Premier trou : le type d'une distance qui peut avoir des décimales.", "Deuxième trou : la partie du chemin qui devient le paramètre numero.", "Troisième trou : le code de « pas trouvé »."],
      "C'est juste : FastAPI contrôle tout ce qui entre, et on répond clairement quand ça manque."),
    [R("/prix?km=100 plante (erreur 500) : la fonction reçoit km comme du texte. Corriger son type.",
       C437.split("\n\n@app.get(\"/colis")[0].replace("km: float", "km: str") + '\n\nprint(demander(app, "/prix?km=100").contenu)',
       ex(C437.split("\n\n@app.get(\"/colis")[0] + '\n\nprint(demander(app, "/prix?km=100").contenu)', "Réparé : avec km: float, FastAPI convertit le texte en nombre, et refuse ce qui n'en est pas un.",
          tests=["demander(app, '/prix?km=100').contenu", {"appel": "demander(app, '/prix?km=abc').statut", "aide": "Avec le bon type, « abc » doit être refusé par le guichet (422)."}]),
       C437.split("\n\n@app.get(\"/colis")[0] + '\n\nprint(demander(app, "/prix?km=100").contenu)'),
     R("/colis/P99 répond 500 : la fonction plante sur un colis inconnu. La faire répondre 404 avec le message « colis inconnu ».",
       T437 + 'COLIS = {"P12": "en route", "P7": "livré"}\n\n@app.get("/colis/{numero}")\ndef colis(numero: str):\n    return {"numero": numero, "statut": COLIS[numero]}\n\nprint(demander(app, "/colis/P99").statut)',
       ex(T437 + 'COLIS = {"P12": "en route", "P7": "livré"}\n\n@app.get("/colis/{numero}")\ndef colis(numero: str):\n    if numero not in COLIS:\n        raise HTTPException(status_code=404, detail="colis inconnu")\n    return {"numero": numero, "statut": COLIS[numero]}\n\nprint(demander(app, "/colis/P99").statut)',
          "Réparé : un 404 avec un message dit à l'autre programme ce qui ne va pas. Un 500 laisse croire que le serveur est cassé.",
          tests=[{"appel": "demander(app, '/colis/P99').statut", "aide": "Vérifier que le colis existe, sinon raise HTTPException(status_code=404, detail=\"colis inconnu\")."},
                 "demander(app, '/colis/P99').contenu", "demander(app, '/colis/P12').contenu"]),
       T437 + 'COLIS = {"P12": "en route", "P7": "livré"}\n\n@app.get("/colis/{numero}")\ndef colis(numero: str):\n    if numero not in COLIS:\n        raise HTTPException(status_code=404, detail="colis inconnu")\n    return {"numero": numero, "statut": COLIS[numero]}\n\nprint(demander(app, "/colis/P99").statut)')],
    {"consigne": "RETARDS est déjà écrit. Ajouter un guichet /retard_moyen/{ville} qui renvoie {\"ville\": …, \"moyenne\": …}, ou une erreur 404 « ville inconnue » si la ville n'est pas dans RETARDS. "
                 "Afficher la réponse pour Reims.",
     "code": T437 + 'RETARDS = {"Reims": [12, 30, 3], "Lille": [0, 8]}\n',
     "indices": ["Le décorateur : @app.get(\"/retard_moyen/{ville}\"), et la fonction def retard_moyen(ville: str):", "Si ville not in RETARDS : raise HTTPException(status_code=404, detail=\"ville inconnue\")."],
     "solution": S437_E,
     "exercice": ex(S437_E, "C'est juste : un paramètre de chemin, une réponse, et une erreur claire.",
                    tests=["demander(app, '/retard_moyen/Reims').contenu", "demander(app, '/retard_moyen/Lille').contenu",
                           {"appel": "demander(app, '/retard_moyen/Paris').statut", "aide": "Une ville inconnue doit répondre 404."}])})

PRIX = T437 + '\n@app.get("/prix")\ndef prix(km: float):\n    return {"prix": round(5 + 0.8 * km, 2)}\n'
LIV = T437 + 'LIVRAISONS = [{"ville": "Reims", "retard": 12}, {"ville": "Lille", "retard": 0}, {"ville": "Reims", "retard": 30}]\n'
S437 = [
    X(1, "Facile", "Le prix d'une livraison", "Ajouter un guichet /prix qui reçoit km (un nombre) et renvoie {\"prix\": 5 + 0,8 × km, arrondi à 2 décimales}.",
      "def prix(km: float): return {\"prix\": round(5 + 0.8 * km, 2)}", T437, PRIX,
      "Le type float fait trois choses : il convertit le texte, il refuse ce qui n'est pas un nombre, et il documente le guichet.",
      ex(PRIX, "Juste.", tests=["demander(app, '/prix?km=100').contenu", "demander(app, '/prix?km=12.5').contenu",
                                {"appel": "demander(app, '/prix?km=abc').statut", "aide": "Donner un type à km : km: float."}])),
    X(2, "Facile", "Un paramètre dans le chemin", "Ajouter un guichet /depots/{nom} qui renvoie {\"depot\": nom, \"ouvert\": True}.",
      "@app.get(\"/depots/{nom}\"), puis def depot(nom: str):", T437,
      T437 + '\n@app.get("/depots/{nom}")\ndef depot(nom: str):\n    return {"depot": nom, "ouvert": True}\n',
      "Le nom entre accolades doit être le même que celui du paramètre.",
      ex(T437 + '\n@app.get("/depots/{nom}")\ndef depot(nom: str):\n    return {"depot": nom, "ouvert": True}\n', "Juste.",
         tests=["demander(app, '/depots/Tagnon').contenu", "demander(app, '/depots/Reims').contenu"])),
    X(3, "Moyen", "Un filtre facultatif", "Ajouter /livraisons, qui renvoie la liste des livraisons. Avec ?ville=…, elle ne renvoie que celles de cette ville.",
      "def livraisons(ville: str | None = None): si ville est None, tout renvoyer ; sinon filtrer.", LIV,
      LIV + '\n@app.get("/livraisons")\ndef livraisons(ville: str | None = None):\n    if ville is None:\n        return LIVRAISONS\n    return [l for l in LIVRAISONS if l["ville"] == ville]\n',
      "Un paramètre avec une valeur par défaut devient facultatif. None veut dire « pas de filtre ».",
      ex(LIV + '\n@app.get("/livraisons")\ndef livraisons(ville: str | None = None):\n    if ville is None:\n        return LIVRAISONS\n    return [l for l in LIVRAISONS if l["ville"] == ville]\n', "Juste.",
         tests=["demander(app, '/livraisons').contenu", "demander(app, '/livraisons?ville=Reims').contenu", "demander(app, '/livraisons?ville=Lyon').contenu"])),
    X(4, "Moyen", "Une erreur claire", "Ajouter /colis/{numero} : le statut du colis, ou une erreur 404 « colis inconnu ».",
      "if numero not in COLIS: raise HTTPException(status_code=404, detail=\"colis inconnu\")", T437 + 'COLIS = {"P12": "en route", "P7": "livré"}\n',
      T437 + 'COLIS = {"P12": "en route", "P7": "livré"}\n\n@app.get("/colis/{numero}")\ndef colis(numero: str):\n    if numero not in COLIS:\n        raise HTTPException(status_code=404, detail="colis inconnu")\n    return {"numero": numero, "statut": COLIS[numero]}\n',
      "404 dit « ça n'existe pas », 422 « la question est mal formée », 500 « le serveur a planté ». Bien choisir le code aide celui qui appelle.",
      ex(T437 + 'COLIS = {"P12": "en route", "P7": "livré"}\n\n@app.get("/colis/{numero}")\ndef colis(numero: str):\n    if numero not in COLIS:\n        raise HTTPException(status_code=404, detail="colis inconnu")\n    return {"numero": numero, "statut": COLIS[numero]}\n', "Juste.",
         tests=["demander(app, '/colis/P12').contenu", "demander(app, '/colis/P99').statut", "demander(app, '/colis/P99').contenu"])),
    X(5, "Difficile", "Enregistrer une livraison (POST)",
      "Une question peut aussi envoyer des données, en POST. Décris une livraison avec Pydantic (ville : texte, retard : entier), "
      "puis ajoute un guichet POST /livraisons qui l'ajoute à LIVRAISONS et renvoie {\"nombre\": le nombre de livraisons}.",
      "class Livraison(BaseModel): ville: str ; retard: int. Puis @app.post(\"/livraisons\") et def ajouter(l: Livraison): LIVRAISONS.append(l.model_dump()).",
      T437 + "from pydantic import BaseModel\n\nLIVRAISONS = []\n",
      T437 + 'from pydantic import BaseModel\n\nLIVRAISONS = []\n\nclass Livraison(BaseModel):\n    ville: str\n    retard: int\n\n@app.post("/livraisons")\ndef ajouter(l: Livraison):\n    LIVRAISONS.append(l.model_dump())\n    return {"nombre": len(LIVRAISONS)}\n',
      "Pydantic contrôle le contenu envoyé comme les types contrôlent les paramètres : un retard « abc » est refusé avec 422.",
      ex(T437 + 'from pydantic import BaseModel\n\nLIVRAISONS = []\n\nclass Livraison(BaseModel):\n    ville: str\n    retard: int\n\n@app.post("/livraisons")\ndef ajouter(l: Livraison):\n    LIVRAISONS.append(l.model_dump())\n    return {"nombre": len(LIVRAISONS)}\n', "Juste.",
         tests=[{"appel": "demander(app, '/livraisons', methode='POST', donnees={'ville': 'Lille', 'retard': 0}).contenu", "neuf": True},
                {"avant": "demander(app, '/livraisons', methode='POST', donnees={'ville': 'A', 'retard': 1})", "appel": "demander(app, '/livraisons', methode='POST', donnees={'ville': 'B', 'retard': 2}).contenu"},
                {"appel": "demander(app, '/livraisons', methode='POST', donnees={'ville': 'Reims', 'retard': 'abc'}).statut", "neuf": True}])),
    X(6, "Difficile", "Le mauvais type",
      "/vitesse?km=120&minutes=90 plante avec une erreur 500. Trouver le type qui ne va pas et répare.",
      "Une durée, c'est un nombre : minutes: float, pas str.", T437 + '\n@app.get("/vitesse")\ndef vitesse(km: float, minutes: str):\n    return {"kmh": round(km / (minutes / 60), 1)}\n',
      T437 + '\n@app.get("/vitesse")\ndef vitesse(km: float, minutes: float):\n    return {"kmh": round(km / (minutes / 60), 1)}\n',
      "Sans le bon type, FastAPI passe le texte tel quel, et c'est la fonction qui plante. Avec le bon type, la question mal formée est refusée avant.",
      ex(T437 + '\n@app.get("/vitesse")\ndef vitesse(km: float, minutes: float):\n    return {"kmh": round(km / (minutes / 60), 1)}\n', "Juste.",
         tests=["demander(app, '/vitesse?km=120&minutes=90').contenu", "demander(app, '/vitesse?km=120&minutes=xx').statut"])),
]

# ---------------------------------------------------------------- 438 : servir un modèle
C438 = '''import joblib
from fastapi import FastAPI
from web import demander

app = FastAPI()
modele = joblib.load("modele.joblib")

@app.get("/prevoir")
def prevoir(distance: float, trafic: float):
    proba = modele.predict_proba([[distance, trafic]])[0, 1]
    return {"proba_retard": round(proba, 3)}

r1 = demander(app, "/prevoir?distance=120&trafic=80")
r2 = demander(app, "/prevoir?distance=250&trafic=60")
r3 = demander(app, "/prevoir?distance=abc&trafic=60")
print(r1.contenu, r2.contenu, r3.statut)'''

TM = "import joblib\nfrom fastapi import FastAPI, HTTPException\nfrom web import demander\n\napp = FastAPI()\nmodele = joblib.load(\"modele.joblib\")\n"
PREV = TM + '\n@app.get("/prevoir")\ndef prevoir(distance: float, trafic: float):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {"proba_retard": round(proba, 3)}\n'
S438_E = TM + '''
@app.get("/prevoir")
def prevoir(distance: float, trafic: float):
    proba = modele.predict_proba([[distance, trafic]])[0, 1]
    decision = "retard probable" if proba > 0.5 else "a l'heure"
    return {"proba_retard": round(proba, 3), "decision": decision}

print(demander(app, "/prevoir?distance=120&trafic=80").contenu)'''

L438 = L(438, 4, "Comment servir un modèle avec une API ?",
    "C'est le but de toute l'étape : le modèle de retard répond quand on lui pose une question par une adresse web. "
    "Le modèle est chargé une seule fois, au démarrage de l'API ; ensuite, chaque question passe par le guichet, la fonction lui donne les valeurs, "
    "et la probabilité repart en JSON. modele.joblib est le modèle de retard du projet, déjà entraîné : l'appli le fournit.",
    "Les paramètres et leurs types (leçon précédente), predict_proba (Machine learning, étape 1).",
    "Charger un modèle une fois, prédire à chaque question, et renvoyer un nombre en JSON.",
    C438,
    {"1": E("joblib relit un modèle enregistré.", [("joblib", "le format habituel des modèles scikit-learn")], "joblib.load plante."),
     "2": E("FastAPI.", [], "FastAPI() plante."),
     "3": E("demander.", [], "demander n'existe pas."),
     "5": E("L'application, sans guichet pour l'instant.", [("app", "regarde le dessin : le cadre est vide")], "le décorateur plante."),
     "6": E("Le modèle est relu une seule fois, au démarrage de l'API.", [("joblib.load", "prend du temps : on ne le fait pas à chaque question"),
                                                                        ("modele", "une variable de dehors, que la fonction pourra lire")], "la fonction ne trouve pas modele."),
     "8": E("Le guichet /prevoir.", [("@app.get", "regarde le guichet apparaître dans le dessin")], "/prevoir répond 404."),
     "9": E("Deux nombres obligatoires.", [("distance: float, trafic: float", "le guichet refuse tout ce qui n'est pas un nombre")], "le guichet n'a pas de fonction."),
     "10": E("Le modèle calcule la probabilité de retard.", [("[[distance, trafic]]", "une ligne, deux colonnes : dans l'ordre de l'entraînement"),
                                                            ("[0, 1]", "première ligne, probabilité de la classe 1 (en retard)")],
             "proba n'existe pas."),
     "11": E("Renvoyer un dictionnaire : il part en JSON.", [("round(proba, 3)", "3 décimales suffisent")], "la réponse est null."),
     "13": E("Une première question : la question entre par le guichet, la fonction interroge le modèle, la réponse revient.",
             [("0.789", "79 % de risque de retard")], "r1 n'existe pas."),
     "14": E("Une deuxième : le modèle n'est pas rechargé, il sert encore.", [("chargé : 1 fois", "regarde le compteur du dessin")], "r2 n'existe pas."),
     "15": E("« abc » : le guichet refuse. La fonction n'est pas appelée, le modèle non plus.", [("422", "la question est mal formée")], "r3 n'existe pas."),
     "16": E("Afficher les deux probabilités et le refus.", [], "rien ne s'affiche.")},
    [D("On déplace modele = joblib.load(\"modele.joblib\") dans la fonction prevoir.", "Trois questions de suite.", "Combien de fois le modèle est-il chargé ?",
       [("1 fois", "Non : la fonction est appelée à chaque question."), ("3 fois", "Oui : une fois par question. Avec un vrai modèle de plusieurs centaines de Mo, chaque réponse prendrait des secondes."),
        ("0 fois", "Non.")], 1),
     D("modele.predict_proba([[trafic, distance]])", "Les colonnes sont inversées.", "Que se passe-t-il ?",
       [("Une erreur", "Non : le modèle reçoit bien deux nombres."), ("Une probabilité fausse, sans prévenir", "Oui : le modèle croit lire la distance et lit le trafic. L'ordre doit être celui de l'entraînement."),
        ("La même probabilité", "Non.")], 1),
     D("La fonction renvoie {\"proba_retard\": round(proba, 3)}.", "demander(app, \"/prevoir?distance=120&trafic=80\").contenu", "Que vaut le contenu ?",
       [("0.789", "Non : c'est un dictionnaire."), ("{'proba_retard': 0.789}", "Oui : le dictionnaire est parti en JSON, puis il est redevenu un dictionnaire en local."),
        ("« 0.789 »", "Non.")], 1)],
    C(C438, [(6, "joblib.load"), (10, "predict_proba"), (11, "proba_retard")],
      "Compléter le chargement, la prédiction et la réponse.",
      ["Premier trou : la fonction qui relit le modèle enregistré.", "Deuxième trou : la méthode qui donne des probabilités.", "Troisième trou : le nom de la clé de la réponse."],
      "C'est juste : chargé une fois, interrogé à chaque question."),
    [R("Ça marche, mais c'est lent : regarder le compteur du dessin, le modèle est rechargé à chaque question. Le charger une seule fois, au démarrage.",
       C438.replace('modele = joblib.load("modele.joblib")\n\n', '\n').replace('    proba = modele.predict_proba', '    modele = joblib.load("modele.joblib")\n    proba = modele.predict_proba'),
       ex(C438, "Réparé : un modèle se charge une fois, au démarrage de l'API.", tests=["demander(app, '/prevoir?distance=120&trafic=80').contenu"],
          interdits=[(r"def prevoir[\s\S]*joblib\.load", "joblib.load est encore dans la fonction : il tourne à chaque question. Place-le sous app = FastAPI().")]),
       C438),
     R("Les probabilités sont fausses : une livraison de 120 km avec un trafic de 80 devrait donner 0.789. Le modèle reçoit-il les valeurs dans le bon ordre ?",
       C438.replace("[[distance, trafic]]", "[[trafic, distance]]"),
       ex(C438, "Réparé : les colonnes doivent arriver dans l'ordre de l'entraînement, distance puis trafic.",
          tests=[{"appel": "demander(app, '/prevoir?distance=120&trafic=80').contenu", "aide": "Le modèle a appris avec la distance en premier."},
                 "demander(app, '/prevoir?distance=30&trafic=10').contenu"]),
       C438)],
    {"consigne": "Écrire le guichet /prevoir : il renvoie la probabilité de retard (proba_retard, arrondie à 3 décimales), et une décision : « retard probable » au-dessus de 0,5, « a l'heure » sinon. "
                 "Afficher la réponse pour 120 km et un trafic de 80.",
     "code": TM,
     "indices": ["La probabilité : modele.predict_proba([[distance, trafic]])[0, 1]", "La décision : \"retard probable\" if proba > 0.5 else \"a l'heure\"",
                 "return {\"proba_retard\": round(proba, 3), \"decision\": decision}"],
     "solution": S438_E,
     "exercice": ex(S438_E, "C'est juste : le modèle répond, et il donne une décision lisible par l'équipe.",
                    tests=["demander(app, '/prevoir?distance=120&trafic=80').contenu", "demander(app, '/prevoir?distance=30&trafic=10').contenu"])})

S438 = [
    X(1, "Facile", "Charger le modèle au démarrage", "Charger le modèle dans la variable modele, une seule fois, juste sous app = FastAPI(). Le guichet est déjà écrit.",
      "modele = joblib.load(\"modele.joblib\")",
      "import joblib\nfrom fastapi import FastAPI\nfrom web import demander\n\napp = FastAPI()\n\n@app.get(\"/prevoir\")\ndef prevoir(distance: float, trafic: float):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {\"proba_retard\": round(proba, 3)}\n",
      "import joblib\nfrom fastapi import FastAPI\nfrom web import demander\n\napp = FastAPI()\nmodele = joblib.load(\"modele.joblib\")\n\n@app.get(\"/prevoir\")\ndef prevoir(distance: float, trafic: float):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {\"proba_retard\": round(proba, 3)}\n",
      "La fonction lit modele, une variable de dehors : c'est voulu ici, comme une configuration chargée au démarrage.",
      ex(PREV.replace("from fastapi import FastAPI, HTTPException", "from fastapi import FastAPI"), "Juste.", tests=["demander(app, '/prevoir?distance=120&trafic=80').contenu"])),
    X(2, "Facile", "Le guichet de prévision", "Le modèle est chargé. Écrire le guichet /prevoir qui reçoit distance et trafic (des nombres) et renvoie {\"proba_retard\": …} arrondi à 3 décimales.",
      "modele.predict_proba([[distance, trafic]])[0, 1]", TM, PREV,
      "Toute l'API tient en quatre lignes : le décorateur, la fonction, la prédiction, la réponse.",
      ex(PREV, "Juste.", tests=["demander(app, '/prevoir?distance=120&trafic=80').contenu", "demander(app, '/prevoir?distance=30&trafic=10').contenu",
                               "demander(app, '/prevoir?distance=abc&trafic=10').statut"])),
    X(3, "Moyen", "Une décision pour l'équipe", "Ajouter à la réponse une clé decision : « retard probable » si la probabilité dépasse le seuil, « a l'heure » sinon. Le seuil est un paramètre facultatif, 0.5 par défaut.",
      "def prevoir(distance: float, trafic: float, seuil: float = 0.5):", TM,
      TM + '\n@app.get("/prevoir")\ndef prevoir(distance: float, trafic: float, seuil: float = 0.5):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    decision = "retard probable" if proba > seuil else "a l\'heure"\n    return {"proba_retard": round(proba, 3), "decision": decision}\n',
      "Une probabilité, c'est pour les data scientists. Une décision, c'est pour le dépôt. Le seuil reste réglable : ?seuil=0.8 pour n'alerter que sur les cas sûrs.",
      ex(TM + '\n@app.get("/prevoir")\ndef prevoir(distance: float, trafic: float, seuil: float = 0.5):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    decision = "retard probable" if proba > seuil else "a l\'heure"\n    return {"proba_retard": round(proba, 3), "decision": decision}\n',
         "Juste.", tests=["demander(app, '/prevoir?distance=120&trafic=80').contenu", "demander(app, '/prevoir?distance=120&trafic=80&seuil=0.9').contenu"])),
    X(4, "Moyen", "Trop de chargements", "Le modèle est rechargé à chaque question (regarde le compteur). Répare.",
      "Sors joblib.load de la fonction, et place-le sous app = FastAPI().",
      "import joblib\nfrom fastapi import FastAPI\nfrom web import demander\n\napp = FastAPI()\n\n@app.get(\"/prevoir\")\ndef prevoir(distance: float, trafic: float):\n    modele = joblib.load(\"modele.joblib\")\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {\"proba_retard\": round(proba, 3)}\n\nfor d in [50, 120, 250]:\n    print(demander(app, f\"/prevoir?distance={d}&trafic=60\").contenu)\n",
      "import joblib\nfrom fastapi import FastAPI\nfrom web import demander\n\napp = FastAPI()\nmodele = joblib.load(\"modele.joblib\")\n\n@app.get(\"/prevoir\")\ndef prevoir(distance: float, trafic: float):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {\"proba_retard\": round(proba, 3)}\n\nfor d in [50, 120, 250]:\n    print(demander(app, f\"/prevoir?distance={d}&trafic=60\").contenu)\n",
      "Charger, c'est lire un fichier et reconstruire le modèle : sur un gros modèle, des secondes. On le fait une fois.",
      ex(PREV.replace("from fastapi import FastAPI, HTTPException", "from fastapi import FastAPI"), "Juste.", tests=["demander(app, '/prevoir?distance=120&trafic=80').contenu"],
         interdits=[(r"def prevoir[\s\S]*joblib\.load", "joblib.load est encore dans la fonction : place-le sous app = FastAPI().")])),
    X(5, "Difficile", "Refuser une distance négative", "Une distance négative n'a pas de sens : faire répondre l'API 400 avec le message « distance négative ».",
      "if distance < 0: raise HTTPException(status_code=400, detail=\"distance négative\")", PREV,
      PREV.replace("    proba = modele", "    if distance < 0:\n        raise HTTPException(status_code=400, detail=\"distance négative\")\n    proba = modele"),
      "422 : FastAPI refuse ce qui n'est pas un nombre. 400 : l'API refuse un nombre qui n'a pas de sens. Le modèle n'est jamais interrogé avec n'importe quoi.",
      ex(PREV.replace("    proba = modele", "    if distance < 0:\n        raise HTTPException(status_code=400, detail=\"distance négative\")\n    proba = modele"), "Juste.",
         tests=["demander(app, '/prevoir?distance=-5&trafic=10').statut", "demander(app, '/prevoir?distance=-5&trafic=10').contenu", "demander(app, '/prevoir?distance=120&trafic=80').contenu"])),
    X(6, "Difficile", "Toute la tournée en une question",
      "Le dépôt veut prévoir toute la tournée du matin d'un coup. Ajouter un guichet POST /prevoir_tournee qui reçoit une liste de livraisons (distance, trafic) et renvoie la liste des probabilités.",
      "class Livraison(BaseModel): distance: float ; trafic: float. Puis def tournee(livraisons: list[Livraison]): et une probabilité par livraison.",
      TM + "from pydantic import BaseModel\n",
      TM + 'from pydantic import BaseModel\n\nclass Livraison(BaseModel):\n    distance: float\n    trafic: float\n\n@app.post("/prevoir_tournee")\ndef tournee(livraisons: list[Livraison]):\n    X = [[l.distance, l.trafic] for l in livraisons]\n    return [round(p, 3) for p in modele.predict_proba(X)[:, 1]]\n',
      "Une seule question pour toute la tournée : le modèle calcule toutes les probabilités d'un coup, c'est bien plus rapide que 30 questions.",
      ex(TM + 'from pydantic import BaseModel\n\nclass Livraison(BaseModel):\n    distance: float\n    trafic: float\n\n@app.post("/prevoir_tournee")\ndef tournee(livraisons: list[Livraison]):\n    X = [[l.distance, l.trafic] for l in livraisons]\n    return [round(p, 3) for p in modele.predict_proba(X)[:, 1]]\n',
         "Juste.", tests=["demander(app, '/prevoir_tournee', methode='POST', donnees=[{'distance': 120, 'trafic': 80}, {'distance': 30, 'trafic': 10}]).contenu",
                          "demander(app, '/prevoir_tournee', methode='POST', donnees=[]).contenu"])),
]

# ---------------------------------------------------------------- 439 : tester son API
C439 = '''from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/prix")
def prix(km: float):
    return {"prix": round(5 + 0.8 * km, 2)}

client = TestClient(app)

def test_prix():
    r = client.get("/prix?km=100")
    assert r.status_code == 200
    assert r.json() == {"prix": 85.0}

def test_refuse_le_texte():
    assert client.get("/prix?km=abc").status_code == 422

test_prix()
test_refuse_le_texte()
print("Tests réussis")'''

TT = "from fastapi import FastAPI, HTTPException\nfrom fastapi.testclient import TestClient\n\napp = FastAPI()\n"
COLIS_API = TT + 'COLIS = {"P12": "en route"}\n\n@app.get("/colis/{numero}")\ndef colis(numero: str):\n    if numero not in COLIS:\n        raise HTTPException(status_code=404, detail="colis inconnu")\n    return {"numero": numero, "statut": COLIS[numero]}\n\nclient = TestClient(app)\n'
S439_E = COLIS_API + '''
def test_colis_connu():
    r = client.get("/colis/P12")
    assert r.status_code == 200
    assert r.json()["statut"] == "en route"

def test_colis_inconnu():
    assert client.get("/colis/P99").status_code == 404

test_colis_connu()
test_colis_inconnu()
print("Tests réussis")'''

L439 = L(439, 5, "Comment vérifier son API avant de la livrer ?",
    "Avant de mettre une API en service, on la teste, comme les fonctions. FastAPI fournit TestClient : il pose les questions à l'application, "
    "exactement comme demander, et c'est l'outil qu'on utilise en entreprise. On vérifie le code de réponse, puis le contenu, et les cas qui doivent être refusés. "
    "Les fonctions de test commencent par test_ : l'outil pytest les trouve et les lance toutes seules.",
    "Écrire une API (leçons précédentes), et assert (Fondements, leçon « Comment organiser et vérifier ses fonctions ? »).",
    "TestClient, vérifier status_code et json(), et tester les refus (422, 404).",
    C439,
    {"1": E("FastAPI.", [], "FastAPI() plante."),
     "2": E("TestClient, l'outil de test de FastAPI.", [("TestClient", "pose des questions à l'application, sans serveur")], "TestClient plante."),
     "4": E("L'application.", [], "le décorateur plante."),
     "6": E("Le guichet à tester.", [("/prix", "un seul paramètre, km")], "/prix répondrait 404."),
     "7": E("Sa fonction, qui renvoie 5 € plus 0,80 € par km. TestClient la fait tourner à part : le pas-à-pas ne la montre pas, mais les tests vérifient ce qu'elle renvoie.",
            [("km: float", "un nombre obligatoire")], "pas de fonction."),
     "10": E("Le client de test, branché sur l'application.", [("client.get(…)", "pose une question GET, comme demander")], "client n'existe pas."),
     "12": E("Un test : une fonction qui commence par test_.", [("test_", "pytest lance toutes les fonctions qui commencent ainsi")], "test_prix n'existe pas."),
     "13": E("Poser la question.", [("r", "la réponse : r.status_code et r.json()")], "r n'existe pas."),
     "14": E("D'abord le code : 200.", [("status_code", "le statut, comme r.statut avec demander")], "un 404 ou un 500 passerait inaperçu."),
     "15": E("Puis le contenu exact.", [("r.json()", "le JSON, transformé en dictionnaire")], "un mauvais prix passerait inaperçu."),
     "17": E("Un test du refus : un texte doit être refusé.", [("422", "si quelqu'un enlève le type float, ce test le dira")], "on ne vérifie pas les protections."),
     "18": E("La vérification en une ligne.", [], "rien n'est vérifié."),
     "20": E("Lancer le premier test.", [("en vrai", "on écrit les tests dans un fichier test_api.py, et la commande pytest les lance tous")], "le test ne tourne pas."),
     "21": E("Lancer le deuxième.", [], "le test ne tourne pas."),
     "22": E("Si on arrive ici, tous les assert sont passés.", [], "on ne sait pas que les tests ont tourné.")},
    [D("assert r.json() == {\"prix\": 80.0}", "test_prix()", "Que se passe-t-il ?",
       [("Rien", "Non : 85.0 n'est pas égal à 80.0."), ("AssertionError", "Oui : le test échoue. Soit l'API a un bug, soit le test se trompe : il faut vérifier les deux."),
        ("L'API répond 500", "Non : l'API répond bien, c'est le test qui n'est pas d'accord.")], 1),
     D("Quelqu'un change km: float en km sans type.", "test_refuse_le_texte()", "Que se passe-t-il ?",
       [("Le test passe", "Non : « abc » arrive dans la fonction, qui plante en 500."), ("Le test échoue", "Oui : c'est à ça qu'il sert. Un test protège un comportement contre les modifications futures.")], 1),
     D("On ne vérifie que r.status_code == 200.", "La fonction renvoie un mauvais prix.", "Le test le voit-il ?",
       [("Oui", "Non : 200 veut seulement dire que la réponse est arrivée."), ("Non", "Oui : il faut aussi vérifier le contenu, avec r.json().")], 1)],
    C(C439, [(10, "TestClient"), (14, "status_code"), (15, "json")],
      "Compléter le client et les vérifications.",
      ["Premier trou : l'outil de test de FastAPI.", "Deuxième trou : le code de réponse.", "Troisième trou : la méthode qui lit le contenu de la réponse."],
      "C'est juste : on vérifie le code, puis le contenu."),
    [R("Le test échoue, mais l'API est juste : 5 + 0,8 × 100 = 85. Corriger le test.",
       C439.replace('{"prix": 85.0}', '{"prix": 80.0}'),
       ex(C439, "Réparé : un test se calcule à la main, avec soin.", affiche=["Tests réussis"],
          requis=[(r"\{\"prix\":\s*85(\.0)?\}", "Le bon prix pour 100 km, c'est 85.0.")]),
       C439),
     R("Ici, c'est l'API qui a un bug, et le test le trouve. Lancer le code, lire l'erreur, puis réparer le calcul du prix (pas le test).",
       C439.replace("5 + 0.8 * km", "5 + 0.8 + km"),
       ex(C439, "Réparé : le test a trouvé le bug avant qu'il parte en production.", affiche=["Tests réussis"], tests=["client.get('/prix?km=100').json()"],
          requis=[(r"\"prix\":\s*85\.0", "Ne change pas le test : il est juste. Réparer le calcul dans la fonction prix.")]),
       C439)],
    {"consigne": "L'API de suivi des colis est écrite. Écrire deux tests : test_colis_connu (P12 répond 200, et son statut est « en route ») et test_colis_inconnu (P99 répond 404). "
                 "Les lancer, puis afficher « Tests réussis ».",
     "code": COLIS_API,
     "indices": ["def test_colis_connu(): r = client.get(\"/colis/P12\"), puis deux assert.", "def test_colis_inconnu(): assert client.get(\"/colis/P99\").status_code == 404"],
     "solution": S439_E,
     "exercice": ex(S439_E, "C'est juste : l'API est vérifiée, dans le cas normal et dans le cas d'erreur.", affiche=["Tests réussis"],
                    requis=[(r"def test_colis_connu", "Écrire la fonction test_colis_connu."), (r"def test_colis_inconnu", "Écrire la fonction test_colis_inconnu."),
                            (r"status_code\s*==\s*404", "Le test du colis inconnu vérifie le code 404."), (r"\ntest_colis_connu\(\)", "Lancer test_colis_connu()."),
                            (r"\ntest_colis_inconnu\(\)", "Lancer test_colis_inconnu().")])})

SANTE = TT + '\n@app.get("/sante")\ndef sante():\n    return {"ok": True}\n\nclient = TestClient(app)\n'
PRIX_T = TT + '\n@app.get("/prix")\ndef prix(km: float):\n    return {"prix": round(5 + 0.8 * km, 2)}\n\nclient = TestClient(app)\n'
S439 = [
    X(1, "Facile", "Tester le guichet de santé", "Écrire test_sante, qui vérifie que /sante répond 200, puis le lancer et affiche « Tests réussis ».",
      "def test_sante(): assert client.get(\"/sante\").status_code == 200", SANTE,
      SANTE + '\ndef test_sante():\n    assert client.get("/sante").status_code == 200\n\ntest_sante()\nprint("Tests réussis")\n',
      "Le premier test de toute API : est-ce qu'elle répond ?",
      ex(SANTE + '\ndef test_sante():\n    assert client.get("/sante").status_code == 200\n\ntest_sante()\nprint("Tests réussis")\n', "Juste.", affiche=["Tests réussis"],
         requis=[(r"def test_sante", "Écrire la fonction test_sante."), (r"status_code\s*==\s*200", "Vérifier le code 200."), (r"\ntest_sante\(\)", "Lancer test_sante().")])),
    X(2, "Facile", "Vérifier le contenu", "Écrire test_contenu, qui vérifie que /sante renvoie exactement {\"ok\": True}. Le lancer.",
      "assert client.get(\"/sante\").json() == {\"ok\": True}", SANTE,
      SANTE + '\ndef test_contenu():\n    assert client.get("/sante").json() == {"ok": True}\n\ntest_contenu()\nprint("Tests réussis")\n',
      "Le code dit que la réponse est arrivée ; le contenu dit qu'elle est juste.",
      ex(SANTE + '\ndef test_contenu():\n    assert client.get("/sante").json() == {"ok": True}\n\ntest_contenu()\nprint("Tests réussis")\n', "Juste.", affiche=["Tests réussis"],
         requis=[(r"\.json\(\)\s*==", "Comparer r.json() au contenu attendu."), (r"\ntest_contenu\(\)", "Lancer test_contenu().")])),
    X(3, "Moyen", "Tester le refus", "Écrire test_refus : /prix?km=abc doit répondre 422. Le lancer.",
      "assert client.get(\"/prix?km=abc\").status_code == 422", PRIX_T,
      PRIX_T + '\ndef test_refus():\n    assert client.get("/prix?km=abc").status_code == 422\n\ntest_refus()\nprint("Tests réussis")\n',
      "On teste aussi ce qui doit être refusé : c'est ce qui protège le modèle des données absurdes.",
      ex(PRIX_T + '\ndef test_refus():\n    assert client.get("/prix?km=abc").status_code == 422\n\ntest_refus()\nprint("Tests réussis")\n', "Juste.", affiche=["Tests réussis"],
         requis=[(r"status_code\s*==\s*422", "Vérifier le code 422."), (r"\ntest_refus\(\)", "Lancer test_refus().")])),
    X(4, "Moyen", "Tester le colis inconnu", "Écrire test_inconnu : /colis/P99 répond 404, et son detail vaut « colis inconnu ». Le lancer.",
      "r = client.get(\"/colis/P99\"), puis assert r.status_code == 404 et assert r.json()[\"detail\"] == \"colis inconnu\".", COLIS_API,
      COLIS_API + '\ndef test_inconnu():\n    r = client.get("/colis/P99")\n    assert r.status_code == 404\n    assert r.json()["detail"] == "colis inconnu"\n\ntest_inconnu()\nprint("Tests réussis")\n',
      "Le message d'erreur fait partie de l'API : celui qui l'appelle s'en sert. Il mérite un test.",
      ex(COLIS_API + '\ndef test_inconnu():\n    r = client.get("/colis/P99")\n    assert r.status_code == 404\n    assert r.json()["detail"] == "colis inconnu"\n\ntest_inconnu()\nprint("Tests réussis")\n', "Juste.",
         affiche=["Tests réussis"], requis=[(r"status_code\s*==\s*404", "Vérifier le code 404."), (r"\[\"detail\"\]", "Vérifier aussi le message, dans r.json()[\"detail\"]."), (r"\ntest_inconnu\(\)", "Lancer test_inconnu().")])),
    X(5, "Difficile", "Un test qui trouve le bug", "Les tests sont justes, mais l'un échoue. Trouver le bug dans l'API et le réparer, sans toucher aux tests.",
      "Lire l'erreur : quel assert échoue ? Compare la réponse de l'API à ce que le test attend.",
      TT + '\n@app.get("/vitesse")\ndef vitesse(km: float, minutes: float):\n    return {"kmh": round(km / minutes * 60, 1) if minutes > 60 else round(km / minutes, 1)}\n\nclient = TestClient(app)\n\ndef test_vitesse():\n    assert client.get("/vitesse?km=120&minutes=90").json() == {"kmh": 80.0}\n    assert client.get("/vitesse?km=60&minutes=30").json() == {"kmh": 120.0}\n\ntest_vitesse()\nprint("Tests réussis")\n',
      TT + '\n@app.get("/vitesse")\ndef vitesse(km: float, minutes: float):\n    return {"kmh": round(km / minutes * 60, 1)}\n\nclient = TestClient(app)\n\ndef test_vitesse():\n    assert client.get("/vitesse?km=120&minutes=90").json() == {"kmh": 80.0}\n    assert client.get("/vitesse?km=60&minutes=30").json() == {"kmh": 120.0}\n\ntest_vitesse()\nprint("Tests réussis")\n',
      "Le premier cas passait : sans le deuxième test, le bug serait parti en production. Plusieurs cas, dont des cas différents, c'est la règle.",
      ex(TT + '\n@app.get("/vitesse")\ndef vitesse(km: float, minutes: float):\n    return {"kmh": round(km / minutes * 60, 1)}\n\nclient = TestClient(app)\n\ndef test_vitesse():\n    assert client.get("/vitesse?km=120&minutes=90").json() == {"kmh": 80.0}\n    assert client.get("/vitesse?km=60&minutes=30").json() == {"kmh": 120.0}\n\ntest_vitesse()\nprint("Tests réussis")\n',
         "Juste.", affiche=["Tests réussis"], tests=["client.get('/vitesse?km=60&minutes=30').json()"],
         requis=[(r"\{\"kmh\":\s*120\.0\}", "Ne change pas les tests : ils sont justes.")])),
    X(6, "Difficile", "Les tests de l'API du projet",
      "Voici l'API de prévision du projet. Écrire trois tests : la réponse pour 120 km et un trafic de 80 est 0.789 ; la probabilité est entre 0 et 1 pour 30 km et un trafic de 10 ; et une distance « abc » est refusée (422). Les lancer.",
      "Trois fonctions test_…, chacune avec client.get(…) et un assert. Pour l'encadrement : assert 0 <= p <= 1.",
      "import joblib\n" + TT + 'modele = joblib.load("modele.joblib")\n\n@app.get("/prevoir")\ndef prevoir(distance: float, trafic: float):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {"proba_retard": round(proba, 3)}\n\nclient = TestClient(app)\n',
      "import joblib\n" + TT + 'modele = joblib.load("modele.joblib")\n\n@app.get("/prevoir")\ndef prevoir(distance: float, trafic: float):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {"proba_retard": round(proba, 3)}\n\nclient = TestClient(app)\n\ndef test_valeur():\n    assert client.get("/prevoir?distance=120&trafic=80").json() == {"proba_retard": 0.789}\n\ndef test_encadrement():\n    p = client.get("/prevoir?distance=30&trafic=10").json()["proba_retard"]\n    assert 0 <= p <= 1\n\ndef test_refus():\n    assert client.get("/prevoir?distance=abc&trafic=10").status_code == 422\n\ntest_valeur()\ntest_encadrement()\ntest_refus()\nprint("Tests réussis")\n',
      "Ce sont exactement les vérifications qu'on fera dans le projet, avant de mettre l'API dans Docker.",
      ex("import joblib\n" + TT + 'modele = joblib.load("modele.joblib")\n\n@app.get("/prevoir")\ndef prevoir(distance: float, trafic: float):\n    proba = modele.predict_proba([[distance, trafic]])[0, 1]\n    return {"proba_retard": round(proba, 3)}\n\nclient = TestClient(app)\n\ndef test_valeur():\n    assert client.get("/prevoir?distance=120&trafic=80").json() == {"proba_retard": 0.789}\n\ndef test_encadrement():\n    p = client.get("/prevoir?distance=30&trafic=10").json()["proba_retard"]\n    assert 0 <= p <= 1\n\ndef test_refus():\n    assert client.get("/prevoir?distance=abc&trafic=10").status_code == 422\n\ntest_valeur()\ntest_encadrement()\ntest_refus()\nprint("Tests réussis")\n',
         "Juste : l'API est prête pour le projet.", affiche=["Tests réussis"],
         requis=[(r"(def test_[\s\S]*){3}", "Écrire trois fonctions de test."), (r"0\.789", "Vérifier la valeur exacte pour 120 km et un trafic de 80 : 0.789."),
                 (r"status_code\s*==\s*422", "Vérifier le refus : 422."), (r"<=", "Vérifier que la probabilité est entre 0 et 1.")])),
]

LECONS = [L435, L436, L437, L438, L439]
EXOS = {435: S435, 436: S436, 437: S437, 438: S438, 439: S439}
SUJETS = {435: "Adresse, JSON, codes 200/404/422", 436: "FastAPI(), @app.get", 437: "Paramètres, types, HTTPException", 438: "Charger le modèle, prédire", 439: "TestClient, assert"}
