"""Docker, étape 3 : écrire un Dockerfile (leçons 421 à 424).
Pour régénérer et vérifier : python3 outils/docker/lecons_etape3.py"""
import sys
from commun import ex, verifier, ecrire

ETAPE, TITRE = 3, "Docker : écrire un Dockerfile"
BUT = "Objectif : fabriquer l'image du propre programme, avec ses bibliothèques, rapide à reconstruire et légère."

RETARDS = 'retards = [12, 0, 25, 8]\nprint("retard moyen :", sum(retards) / len(retards), "minutes")\n'
MOYENNE = 'durees = [42, 35, 51]\nprint("durée moyenne :", round(sum(durees) / len(durees), 1), "minutes")\n'
VILLE = 'import os\nprint("Livraisons du jour à", os.environ.get("VILLE", "?"))\n'
CSV = "ville,retard\nReims,12\nTagnon,4\nReims,20\nParis,30\nTagnon,6\n"
RAPPORT = 'import pandas as pd\n\ndf = pd.read_csv("donnees/livraisons.csv")\nprint(df.groupby("ville")["retard"].mean().round(1))\n'
REQ = "pandas==2.2.3\n"
STATS = 'import numpy as np\nprint("écart-type :", round(float(np.std([12, 0, 25, 8])), 2))\n'

DF_RAPPORT = 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD ["python", "rapport.py"]\n'
DF_LOURD = 'FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install --no-cache-dir -r requirements.txt\nCMD ["python", "rapport.py"]\n'

F_421 = {"retards.py": {"texte": RETARDS}, "moyenne.py": {"texte": MOYENNE}, "ville.py": {"texte": VILLE}}
F_422 = {"requirements.txt": {"texte": REQ}, "rapport.py": {"texte": RAPPORT}, "donnees/livraisons.csv": {"texte": CSV}, "stats.py": {"texte": STATS}}
F_423 = {"Dockerfile": {"texte": DF_RAPPORT}, "requirements.txt": {"texte": REQ}, "rapport.py": {"texte": RAPPORT}, "donnees/livraisons.csv": {"texte": CSV}}
F_424 = {"Dockerfile": {"texte": DF_LOURD}, "requirements.txt": {"texte": REQ}, "rapport.py": {"texte": RAPPORT}, "donnees/livraisons.csv": {"texte": CSV},
         ".venv/lib/python3.12/site-packages/pandas/__init__.py": {"texte": "", "taille": 850}, "donnees/brut/gps_2026.csv": {"texte": "", "taille": 320},
         "notes.ipynb": {"texte": "", "taille": 4}}


def lecon(**k):
    return {"module": "Ingénierie de données", "etape": ETAPE, "langage": "docker", "attente": "Docker construit l'image…", **k}


L, EXOS = [], {}

# ---------------------------------------------------------------- 421
L.append(lecon(
    id=421, numero=1, titre="Comment fabriquer sa propre image ?", sujet="Dockerfile : FROM, WORKDIR, COPY, CMD",
    docker={"mode": "dockerfile", "fichiers": F_421, "tag": "retards", "lancer": ["docker run --rm retards"]},
    intro="Jusqu'ici, on lançait des images toutes faites. Pour son propre programme, on écrit un Dockerfile : la recette de l'image, une instruction par ligne. Ici, l'appli construit l'image (docker build -t retards .), puis lance un conteneur (docker run --rm retards). Le bouton « Fichiers du projet » montre le dossier.",
    deja="Image, conteneur, docker run, --rm et la commande après l'image (étape 2).",
    nouveau="Écrire un Dockerfile : partir d'une image avec FROM, choisir un dossier avec WORKDIR, copier son code avec COPY, et dire quoi lancer avec CMD.",
    code='FROM python:3.12-slim\nWORKDIR /app\nCOPY retards.py .\nCMD ["python", "retards.py"]',
    explications={
        "1": {"fr": "On part de l'image officielle de Python 3.12, version légère : elle contient déjà un petit Linux et Python.",
              "morceaux": [["FROM", "l'image de départ ; tout Dockerfile commence par elle"], ["python:3.12-slim", "l'image python, étiquette 3.12-slim"]],
              "sans": "Docker ne sait pas sur quoi construire : il refuse."},
        "2": {"fr": "Le dossier de travail dans l'image : /app. Il est créé, et la suite s'y passe.", "morceaux": [["WORKDIR /app", "comme cd /app, pour la suite et pour le conteneur"]],
              "sans": "les fichiers atterrissent à la racine /, au milieu du système."},
        "3": {"fr": "Copier retards.py, depuis le dossier du projet, dans /app.", "morceaux": [["COPY", "de l'ordinateur vers l'image"], [".", "ici : le dossier de travail, /app"]],
              "sans": "l'image ne contient pas le programme : python ne le trouve pas."},
        "4": {"fr": "La commande lancée au démarrage de chaque conteneur. Elle ne s'exécute pas pendant la construction.",
              "morceaux": [["CMD", "ce que fait le conteneur quand il démarre"], ["[\"python\", \"retards.py\"]", "un mot par case, entre guillemets doubles"]],
              "sans": "le conteneur lance la commande de l'image de départ (python), qui s'arrête aussitôt."},
    },
    deviner=[
        {"avant": "Le Dockerfile contient CMD [\"python\", \"retards.py\"].", "ligne": "CMD [\"python\", \"retards.py\"]", "question": "Quand le calcul s'exécute-t-il ?",
         "choix": [["Pendant docker build", "Non : RUN s'exécute au build ; CMD attend le démarrage."], ["À chaque démarrage d'un conteneur", "Oui : chaque docker run relance le calcul."], ["Une seule fois, pour toujours", "Non : l'image ne garde pas de résultat, seulement la recette."]], "bon": 1},
        {"avant": "Avec WORKDIR /app juste avant.", "ligne": "COPY retards.py .", "question": "Où arrive le fichier dans l'image ?",
         "choix": [["/retards.py", "Non : le point veut dire le dossier de travail."], ["/app/retards.py", "Oui : . = /app, grâce à WORKDIR."], ["Nulle part, il faut RUN", "Non : COPY suffit."]], "bon": 1},
        {"avant": "L'image est construite. Puis on modifie retards.py sur l'ordinateur.", "ligne": "docker run --rm retards", "question": "Le conteneur voit-il la modification ?",
         "choix": [["Oui, tout de suite", "Non : l'image a copié l'ancienne version, et une image ne change jamais."], ["Non, il faut reconstruire l'image", "Oui : docker build -t retards . recopie le fichier."], ["Seulement avec -d", "Non : -d ne change rien aux fichiers."]], "bon": 1},
        {"avant": "Pour construire, on tape :", "ligne": "docker build -t retards .", "question": "À quoi sert le point à la fin ?",
         "choix": [["C'est la fin de la commande", "Non : une commande ne finit pas par un point."], ["C'est le dossier envoyé à Docker", "Oui : le contexte de build ; COPY ne voit que ce dossier."], ["C'est le nom de l'image", "Non : le nom est donné par -t."]], "bon": 1},
    ],
    completer={"consigne": "Compléter le Dockerfile qui lance retards.py.", "code": '___ python:3.12-slim\n___ /app\nCOPY retards.py ___\nCMD ["python", "retards.py"]',
               "trous": [{"ok": ["FROM"], "indice": "Premier trou : l'image de départ."}, {"ok": ["WORKDIR"], "indice": "Deuxième trou : le dossier de travail."},
                         {"ok": [".", "./", "/app", "/app/", "/app/retards.py"], "indice": "Troisième trou : où le copier ; un seul caractère suffit."}],
               "bravo": "C'est juste : retard moyen 11.25 minutes."},
    reparer=[
        {"consigne": "La construction échoue. Lire l'erreur : regarder le nom du fichier dans le dossier du projet.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY retard.py .\nCMD ["python", "retards.py"]',
         "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nCOPY retards.py .\nCMD ["python", "retards.py"]', "Réparé : COPY ne trouve que les fichiers qui existent vraiment dans le dossier.", fichiers_stricts=False)},
        {"consigne": "La construction échoue sur CMD.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY retards.py .\nCMD ["python" "retards.py"]',
         "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nCOPY retards.py .\nCMD ["python", "retards.py"]', "Réparé : dans les crochets, les mots sont séparés par des virgules.", fichiers_stricts=False)},
        {"consigne": "Docker refuse ce Dockerfile dès la première ligne.",
         "code": 'WORKDIR /app\nCOPY retards.py .\nCMD ["python", "retards.py"]',
         "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nCOPY retards.py .\nCMD ["python", "retards.py"]', "Réparé : un Dockerfile commence toujours par FROM.", fichiers_stricts=False)},
    ],
    ecrire={"consigne": "Le dossier contient aussi moyenne.py, qui calcule une durée moyenne.\nÉcrire le Dockerfile d'une image qui le lance : Python 3.12 slim, dossier de travail /app, on copie seulement moyenne.py.",
            "indices": ["FROM python:3.12-slim", "WORKDIR /app puis COPY moyenne.py .", 'CMD ["python", "moyenne.py"]'],
            "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nCOPY moyenne.py .\nCMD ["python", "moyenne.py"]', "C'est juste : la première image, faite maison.",
                           tag="moyenne", lancer=["docker run --rm moyenne"], sortie=["durée moyenne"])},
))
EXOS[421] = [
    {"titre": "Une image qui donne sa version", "consigne": "Écrire une image qui, au démarrage, affiche la version de Python : python:3.12-slim, et CMD [\"python\", \"--version\"].\nPas besoin de WORKDIR ni de COPY.",
     "indice": 'Deux lignes : FROM, puis CMD ["python", "--version"].', "code": None,
     "solution": 'FROM python:3.12-slim\nCMD ["python", "--version"]',
     "pourquoi": "Un Dockerfile peut être très court : sans COPY, l'image est celle de départ, avec une autre commande de démarrage.",
     "exercice": ex('FROM python:3.12-slim\nCMD ["python", "--version"]', "Juste : Python 3.12.8.", tag="version", lancer=["docker run --rm version"], mode="dockerfile")},
    {"titre": "Une variable dans l'image", "consigne": "ville.py affiche la variable VILLE. Écrire l'image qui le lance (dossier /app), en fixant VILLE=Reims avec ENV.",
     "indice": "ENV VILLE=Reims, avant CMD.", "code": None,
     "solution": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY ville.py .\nENV VILLE=Reims\nCMD ["python", "ville.py"]',
     "pourquoi": "ENV fixe une valeur par défaut, présente dans chaque conteneur. Au lancement, docker run -e VILLE=Tagnon la remplace.",
     "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nCOPY ville.py .\nENV VILLE=Reims\nCMD ["python", "ville.py"]', "Juste : Livraisons du jour à Reims.",
                    tag="ville", lancer=["docker run --rm ville"], mode="dockerfile", sortie=["Reims"])},
    {"titre": "Une autre version de Python", "consigne": "Même image que dans la leçon (retards.py, dossier /app), mais avec Python 3.11 slim.",
     "indice": "Seule la ligne FROM change : python:3.11-slim.", "code": None,
     "solution": 'FROM python:3.11-slim\nWORKDIR /app\nCOPY retards.py .\nCMD ["python", "retards.py"]',
     "pourquoi": "L'étiquette fixe la version : tant qu'on ne la change pas, tout le monde a exactement le même Python.",
     "exercice": ex('FROM python:3.11-slim\nWORKDIR /app\nCOPY retards.py .\nCMD ["python", "retards.py"]', "Juste.", tag="retards", lancer=["docker run --rm retards"], mode="dockerfile")},
]

# ---------------------------------------------------------------- 422
L.append(lecon(
    id=422, numero=2, titre="Comment installer des bibliothèques dans l'image ?", sujet="RUN pip install, requirements.txt",
    docker={"mode": "dockerfile", "fichiers": F_422, "tag": "rapport", "lancer": ["docker run --rm rapport"]},
    intro="Un vrai programme de data utilise pandas, scikit-learn ou numpy. L'image python:3.12-slim ne les contient pas : on les installe pendant la construction, avec RUN pip install, à partir d'un requirements.txt où chaque version est figée.",
    deja="FROM, WORKDIR, COPY, CMD (leçon 421).",
    nouveau="RUN, qui s'exécute pendant la construction ; installer les bibliothèques de requirements.txt ; copier un dossier de données.",
    code=DF_RAPPORT.rstrip("\n"),
    explications={
        "1": {"fr": "Python 3.12, version légère.", "morceaux": [["FROM", "l'image de départ"]], "sans": "Docker refuse le Dockerfile."},
        "2": {"fr": "Le dossier de travail : /app.", "morceaux": [["WORKDIR", "le dossier de la suite"]], "sans": "tout est copié à la racine."},
        "3": {"fr": "On copie d'abord la liste des bibliothèques, seule.", "morceaux": [["requirements.txt", "une bibliothèque par ligne, avec sa version : pandas==2.2.3"]],
              "sans": "pip ne trouve pas requirements.txt dans l'image."},
        "4": {"fr": "pip installe pandas et ce dont il a besoin (numpy…). Cela se fait une fois, pendant la construction, et reste dans l'image.",
              "morceaux": [["RUN", "une commande lancée au build"], ["-r requirements.txt", "installe tout ce qui est listé"], ["--no-cache-dir", "pip ne garde pas ses fichiers temporaires : l'image est plus légère"]],
              "sans": "au lancement : ModuleNotFoundError: No module named 'pandas'."},
        "5": {"fr": "Le code du rapport.", "morceaux": [["COPY rapport.py .", "le code, copié après l'installation"]], "sans": "python ne trouve pas rapport.py."},
        "6": {"fr": "Le dossier de données, avec tout ce qu'il contient.", "morceaux": [["COPY donnees/ donnees/", "un dossier entier"]], "sans": "pandas ne trouve pas donnees/livraisons.csv."},
        "7": {"fr": "Au démarrage : le rapport des retards moyens par ville.", "morceaux": [["CMD", "la commande de démarrage"]], "sans": "le conteneur lance python seul, qui s'arrête."},
    },
    deviner=[
        {"avant": "RUN pip install … et CMD [\"python\", …] sont dans le même Dockerfile.", "ligne": "RUN pip install --no-cache-dir -r requirements.txt", "question": "Quand pip s'exécute-t-il ?",
         "choix": [["Pendant la construction de l'image", "Oui : une seule fois ; chaque conteneur trouve pandas déjà installé."], ["À chaque démarrage", "Non : c'est CMD qui s'exécute au démarrage."], ["Quand on tape docker pull", "Non : pull télécharge une image existante."]], "bon": 0},
        {"avant": "On veut installer scikit-learn.", "ligne": "RUN pip install sklearn", "question": "Que se passe-t-il ?",
         "choix": [["Ça marche", "Non : le paquet pip ne s'appelle pas sklearn."], ["Une erreur : le paquet s'appelle scikit-learn", "Oui : on importe sklearn, mais on installe scikit-learn."], ["Ça installe une vieille version", "Non : pip refuse ce nom."]], "bon": 1},
        {"avant": "On oublie la ligne RUN pip install. La construction réussit.", "ligne": "docker run --rm rapport", "question": "Que fait le conteneur ?",
         "choix": [["Il affiche le rapport", "Non : pandas n'est pas dans l'image."], ["Il s'arrête : ModuleNotFoundError", "Oui : l'image ne contient que ce que le Dockerfile y met."], ["Il installe pandas tout seul", "Non : rien ne s'installe tout seul."]], "bon": 1},
        {"avant": "Dans requirements.txt :", "ligne": "pandas==2.2.3", "question": "Pourquoi écrire la version ?",
         "choix": [["Pour que tout le monde ait la même", "Oui : sans version, une construction dans six mois prendra la dernière, qui peut casser le code."], ["C'est obligatoire pour pip", "Non : pandas tout court marche aussi."], ["Pour aller plus vite", "Non : la vitesse est la même."]], "bon": 0},
    ],
    completer={"consigne": "Compléter l'installation des bibliothèques.", "code": 'FROM python:3.12-slim\nWORKDIR /app\n___ requirements.txt .\n___ pip install --no-cache-dir ___ requirements.txt\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD ["python", "rapport.py"]',
               "trous": [{"ok": ["COPY"], "indice": "Premier trou : mettre le fichier dans l'image."}, {"ok": ["RUN"], "indice": "Deuxième trou : lancer une commande pendant la construction."},
                         {"ok": ["-r", "--requirement"], "indice": "Troisième trou : l'option de pip qui lit une liste dans un fichier."}],
               "bravo": "C'est juste : Paris 30, Reims 16, Tagnon 5."},
    reparer=[
        {"consigne": "pip ne trouve pas requirements.txt pendant la construction.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY requirements.txt .\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD ["python", "rapport.py"]',
         "exercice": ex(DF_RAPPORT, "Réparé : on copie requirements.txt avant de demander à pip de le lire.", fichiers_stricts=False)},
        {"consigne": "La construction réussit, mais le conteneur s'arrête aussitôt. Lire le message dans la sortie.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD ["python", "rapport.py"]',
         "exercice": ex(DF_RAPPORT, "Réparé : l'image ne contient que ce que le Dockerfile y installe.", fichiers_stricts=False)},
        {"consigne": "pip refuse d'installer. Lire l'erreur.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirement.txt\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD ["python", "rapport.py"]',
         "exercice": ex(DF_RAPPORT, "Réparé : le nom du fichier doit être exactement le même.", fichiers_stricts=False)},
    ],
    ecrire={"consigne": "Écrire le Dockerfile complet du rapport, de mémoire :\nPython 3.12 slim, dossier /app ;\ncopie requirements.txt puis l'installer avec pip (sans garder le cache) ;\ncopie rapport.py et le dossier donnees/ ;\nau démarrage, lance python rapport.py.",
            "indices": ["COPY requirements.txt . puis RUN pip install --no-cache-dir -r requirements.txt", "COPY rapport.py . et COPY donnees/ donnees/", 'CMD ["python", "rapport.py"]'],
            "exercice": ex(DF_RAPPORT, "C'est juste : une image de data complète.", fichiers_stricts=False, sortie=["Paris"], de_memoire=True)},
))
EXOS[422] = [
    {"titre": "Sans requirements.txt", "consigne": "Écrire l'image du rapport sans utiliser requirements.txt : installer pandas==2.2.3 directement dans la ligne RUN.",
     "indice": "RUN pip install --no-cache-dir pandas==2.2.3", "code": None,
     "solution": 'FROM python:3.12-slim\nWORKDIR /app\nRUN pip install --no-cache-dir pandas==2.2.3\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD ["python", "rapport.py"]',
     "pourquoi": "Ça marche pour une ou deux bibliothèques. Avec requirements.txt, la liste est partagée entre l'ordinateur et l'image.",
     "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nRUN pip install --no-cache-dir pandas==2.2.3\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD ["python", "rapport.py"]', "Juste.", mode="dockerfile",
                    requis=[[r"pandas==2\.2\.3", "Installer pandas==2.2.3, avec sa version."]], interdits=[[r"requirements", "Ici, sans requirements.txt : écrire le paquet directement après pip install."]])},
    {"titre": "L'écart-type", "consigne": "stats.py calcule un écart-type avec numpy. Écrire son image : dossier /app, installe numpy==2.2.1 (sans cache), copie stats.py et le lancer.",
     "indice": "RUN pip install --no-cache-dir numpy==2.2.1", "code": None,
     "solution": 'FROM python:3.12-slim\nWORKDIR /app\nRUN pip install --no-cache-dir numpy==2.2.1\nCOPY stats.py .\nCMD ["python", "stats.py"]',
     "pourquoi": "Chaque image n'installe que ce dont son programme a besoin : celle-ci n'a pas pandas, elle est plus légère.",
     "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nRUN pip install --no-cache-dir numpy==2.2.1\nCOPY stats.py .\nCMD ["python", "stats.py"]', "Juste : écart-type 9.3.", mode="dockerfile",
                    tag="stats", lancer=["docker run --rm stats"], sortie=["écart-type"])},
]

# ---------------------------------------------------------------- 423
L.append(lecon(
    id=423, numero=3, titre="Pourquoi l'ordre des lignes compte ?", sujet="couches, cache de construction, docker build",
    docker={"fichiers": F_423},
    intro="Chaque instruction du Dockerfile crée une couche. Quand on reconstruit, Docker reprend les couches qui n'ont pas changé : c'est le cache. Mais dès qu'une couche change, toutes celles d'après sont refaites. Bien ordonner les lignes, c'est passer de plusieurs minutes à une seconde à chaque modification du code.",
    deja="Le Dockerfile du rapport (leçon 422). Ici, il est dans le dossier du projet, et on tape soi-même les commandes.",
    nouveau="docker build -t, les couches, CACHED, et pourquoi on installe les bibliothèques avant de copier le code.",
    code='docker build -t rapport .\necho "print(\'Rapport terminé\')" >> rapport.py\ndocker build -t rapport .\ndocker run --rm rapport',
    explications={
        "1": {"fr": "Première construction : toutes les couches sont faites, dont l'installation de pandas, la plus longue.",
              "morceaux": [["docker build", "construit l'image à partir du Dockerfile du dossier"], ["-t rapport", "son nom"], [".", "le dossier envoyé à Docker"]],
              "sans": "il n'y a pas d'image rapport."},
        "2": {"fr": "On modifie le code : une ligne de plus à la fin de rapport.py.", "morceaux": [[">>", "ajoute à la fin du fichier"]], "sans": "rien n'a changé : tout viendrait du cache."},
        "3": {"fr": "Deuxième construction : tout ce qui est avant COPY rapport.py vient du cache (CACHED), dont pip. Seules les couches suivantes sont refaites : moins d'une seconde.",
              "morceaux": [["CACHED", "couche reprise telle quelle"], ["à retenir", "dès qu'une couche change, toutes les suivantes sont refaites"]],
              "sans": "l'image garde l'ancienne version du code."},
        "4": {"fr": "Le conteneur lance la nouvelle version : la ligne ajoutée s'affiche.", "morceaux": [["--rm", "supprimé à la fin"]], "sans": "on ne vérifie pas le changement."},
    },
    deviner=[
        {"avant": "Ce Dockerfile copie tout le dossier avant pip :", "ligne": "COPY . .\nRUN pip install --no-cache-dir -r requirements.txt", "question": "On modifie une ligne de rapport.py, puis on reconstruit. Que fait pip ?",
         "choix": [["Rien, il vient du cache", "Non : la couche COPY a changé, donc tout ce qui suit est refait."], ["Il réinstalle tout", "Oui : chaque modification du code coûte toute l'installation. D'où l'ordre : requirements, pip, puis le code."], ["Il installe seulement ce qui manque", "Non : la couche est refaite entièrement."]], "bon": 1},
        {"avant": "Avec le bon ordre (requirements, pip, puis code).", "ligne": "echo \"scikit-learn==1.6.0\" >> requirements.txt", "question": "À la reconstruction, que refait Docker ?",
         "choix": [["Rien", "Non : requirements.txt a changé."], ["La copie de requirements.txt, pip, et tout ce qui suit", "Oui : c'est normal, la liste des bibliothèques a changé."], ["Seulement la copie du code", "Non : la couche de pip dépend de requirements.txt."]], "bon": 1},
        {"avant": "On veut forcer une construction complète, sans rien reprendre.", "ligne": "docker build --no-cache -t rapport .", "question": "Que fait --no-cache ?",
         "choix": [["Il supprime l'image", "Non : l'image est remplacée par la nouvelle."], ["Il refait toutes les couches", "Oui : utile pour récupérer des mises à jour de sécurité."], ["Il construit plus vite", "Non : c'est le plus lent."]], "bon": 1},
    ],
    completer={"consigne": "Construire l'image rapport, puis la lancer dans un conteneur qui disparaît.", "code": "docker ___ -t rapport ___\ndocker run ___ rapport",
               "trous": [{"ok": ["build"], "indice": "Premier trou : construire."}, {"ok": [".", "./"], "indice": "Deuxième trou : le dossier envoyé à Docker, en un caractère."}, {"ok": ["--rm"], "indice": "Troisième trou : le conteneur disparaît à la fin."}],
               "bravo": "C'est juste."},
    reparer=[
        {"consigne": "Avec ce Dockerfile, chaque modification du code réinstalle pandas. Remettre les lignes dans le bon ordre.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCMD ["python", "rapport.py"]',
         "exercice": ex(DF_RAPPORT, "Réparé : ce qui change rarement d'abord (les bibliothèques), ce qui change souvent ensuite (le code).", mode="dockerfile", tag="rapport", lancer=["docker run --rm rapport"],
                        fichiers_stricts=False, ordre_cache=r"COPY (rapport|donnees|\.)")},
        {"consigne": "Docker refuse de construire.",
         "code": "docker build -t rapport\ndocker run --rm rapport",
         "exercice": ex("docker build -t rapport .\ndocker run --rm rapport", "Réparé : le point final est le dossier envoyé à Docker.")},
        {"consigne": "On a modifié le code, mais le conteneur affiche encore l'ancien résultat.",
         "code": 'docker build -t rapport .\necho "print(\'Rapport terminé\')" >> rapport.py\ndocker run --rm rapport',
         "exercice": ex('docker build -t rapport .\necho "print(\'Rapport terminé\')" >> rapport.py\ndocker build -t rapport .\ndocker run --rm rapport',
                        "Réparé : après une modification, on reconstruit l'image.", sortie=["Rapport terminé"],
                        sortie_aide="Le conteneur part de l'ancienne image : la reconstruire après avoir modifié le code.")},
    ],
    ecrire={"consigne": "Construire l'image rapport.\nAjouter à la fin de rapport.py une ligne qui affiche Fin : echo \"print('Fin')\" >> rapport.py\nReconstruire, et lancer un conteneur qui disparaît à la fin.",
            "indices": ["docker build -t rapport .", "echo \"print('Fin')\" >> rapport.py", "docker build -t rapport . puis docker run --rm rapport"],
            "exercice": ex("docker build -t rapport .\necho \"print('Fin')\" >> rapport.py\ndocker build -t rapport .\ndocker run --rm rapport", "C'est juste : la deuxième construction prend moins d'une seconde.",
                           sortie=["Fin", "CACHED"], sortie_aide="Construire, modifie, reconstruire (on doit voir CACHED), puis lance.", dossier=["rapport.py"])},
))
EXOS[423] = [
    {"titre": "Tout refaire", "consigne": "Construire l'image rapport, puis la reconstruire en refaisant toutes les couches.",
     "indice": "docker build --no-cache -t rapport .", "code": None,
     "solution": "docker build -t rapport .\ndocker build --no-cache -t rapport .",
     "pourquoi": "--no-cache ignore le cache : utile quand l'image de départ a reçu des correctifs de sécurité.",
     "exercice": ex("docker build -t rapport .\ndocker build --no-cache -t rapport .", "Juste : la deuxième construction est aussi longue que la première.",
                    requis=[[r"--no-cache", "Reconstruire avec --no-cache."]])},
    {"titre": "Deux versions de l'image", "consigne": "Construire rapport:v1. Ajouter print('v2') à rapport.py, puis construire rapport:v2. Afficher les images.",
     "indice": "L'étiquette se met après deux-points : -t rapport:v1.", "code": None,
     "solution": "docker build -t rapport:v1 .\necho \"print('v2')\" >> rapport.py\ndocker build -t rapport:v2 .\ndocker images",
     "pourquoi": "Les étiquettes gardent plusieurs versions côte à côte : on peut revenir à v1 si v2 pose problème.",
     "exercice": ex("docker build -t rapport:v1 .\necho \"print('v2')\" >> rapport.py\ndocker build -t rapport:v2 .\ndocker images", "Juste : deux versions de la même image.",
                    images=True, sortie=["REPOSITORY"], sortie_aide="Terminer par docker images.")},
    {"titre": "L'histoire de l'image", "consigne": "Construire l'image rapport, puis afficher ses couches avec docker history.",
     "indice": "docker history rapport", "code": None,
     "solution": "docker build -t rapport .\ndocker history rapport",
     "pourquoi": "docker history montre chaque couche et sa taille : la plus lourde est presque toujours celle de pip.",
     "exercice": ex("docker build -t rapport .\ndocker history rapport", "Juste.", sortie=["CREATED BY"], sortie_aide="Terminer par docker history rapport.")},
]

# ---------------------------------------------------------------- 424
L.append(lecon(
    id=424, numero=4, titre="Comment garder l'image légère ?", sujet=".dockerignore, image slim, COPY ciblé",
    docker={"fichiers": F_424},
    intro="docker build envoie tout le dossier du projet à Docker : l'environnement virtuel .venv, les gros fichiers bruts, les notebooks… Avec COPY . ., tout finit dans l'image. Un fichier .dockerignore dit ce qu'il ne faut jamais envoyer, comme .gitignore pour Git.",
    deja="docker build et le cache (leçon 423).",
    nouveau="Le contexte de build, le fichier .dockerignore, et la différence entre python:3.12 et python:3.12-slim.",
    code="docker build -t rapport .\ncat > .dockerignore <<'EOF'\n.venv/\ndonnees/brut/\n*.ipynb\nEOF\ndocker build -t rapport .\ndocker images",
    explications={
        "1": {"fr": "Le Dockerfile fait COPY . . : tout le dossier est envoyé, puis copié, .venv (850 Mo) et les relevés GPS bruts (320 Mo) compris. L'image dépasse 1 Go.",
              "morceaux": [["transferring context", "ce que docker build envoie à Docker"], ["COPY . .", "tout ce qui a été envoyé entre dans l'image"]],
              "sans": "on ne voit pas le problème."},
        "2": {"fr": "On écrit .dockerignore : une règle par ligne, jusqu'à EOF.",
              "morceaux": [["cat > .dockerignore <<'EOF'", "écrit les lignes suivantes dans le fichier"], [".venv/", "l'environnement virtuel : l'image installe ses propres bibliothèques"], ["*.ipynb", "tous les notebooks"]],
              "sans": "tout le dossier reste envoyé."},
        "7": {"fr": "Le dossier envoyé ne pèse plus que quelques ko, et l'image retrouve une taille normale.", "morceaux": [["à retenir", "ce qui est ignoré n'est jamais envoyé, donc jamais copié"]],
              "sans": "l'image reste énorme."},
        "8": {"fr": "Les deux versions de l'image : la nouvelle a remplacé l'ancienne sous le nom rapport.", "morceaux": [["SIZE", "la taille sur le disque"]], "sans": "on ne compare pas."},
    },
    deviner=[
        {"avant": "Deux images de départ possibles.", "ligne": "FROM python:3.12\nFROM python:3.12-slim", "question": "Laquelle choisir pour un programme de data ?",
         "choix": [["python:3.12", "Pas en général : environ 1 Go, avec des outils de compilation dont on n'a pas besoin."], ["python:3.12-slim", "Oui : environ 125 Mo, et pip installe pandas ou scikit-learn sans problème."], ["C'est pareil", "Non : huit fois plus lourd."]], "bon": 1},
        {"avant": "Le dossier contient .venv/ (850 Mo). Le Dockerfile fait COPY . .", "ligne": "docker build -t rapport .", "question": "Sans .dockerignore, que devient .venv ?",
         "choix": [["Il est ignoré automatiquement", "Non : Docker ne devine rien."], ["Il est copié dans l'image", "Oui : 850 Mo de plus, et des bibliothèques compilées pour l'ordinateur, inutiles sous Linux."], ["La construction échoue", "Non : elle réussit, mais l'image est énorme."]], "bon": 1},
        {"avant": "Dans .dockerignore :", "ligne": "donnees/", "question": "Le Dockerfile fait COPY donnees/ donnees/. Que se passe-t-il ?",
         "choix": [["Le dossier est copié quand même", "Non : ce qui est ignoré n'est jamais envoyé."], ["Une erreur : donnees n'est pas trouvé", "Oui : il faut ignorer seulement ce qui est inutile, ici donnees/brut/."], ["Seuls les petits fichiers sont copiés", "Non : la règle ne regarde pas la taille."]], "bon": 1},
    ],
    completer={"consigne": "Exclus l'environnement virtuel, puis reconstruire et affiche les images.", "code": "cat > .dockerignore <<'EOF'\n___\ndonnees/brut/\nEOF\ndocker build -t rapport .\ndocker ___",
               "trous": [{"ok": [".venv/", ".venv", ".venv/*"], "indice": "Premier trou : le dossier de l'environnement virtuel."}, {"ok": ["images"], "indice": "Deuxième trou : la liste des images."}],
               "bravo": "C'est juste : l'image retrouve sa taille normale."},
    reparer=[
        {"consigne": "Ce Dockerfile part de l'image complète de Python. Allège-le sans rien changer d'autre.",
         "code": 'FROM python:3.12\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY rapport.py .\nCOPY donnees/livraisons.csv donnees/\nCMD ["python", "rapport.py"]',
         "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY rapport.py .\nCOPY donnees/livraisons.csv donnees/\nCMD ["python", "rapport.py"]',
                        "Réparé : environ 900 Mo de moins.", mode="dockerfile", tag="rapport", lancer=["docker run --rm rapport"])},
        {"consigne": "Ce .dockerignore va trop loin : la construction échoue. Il faut garder donnees/livraisons.csv, mais pas les fichiers bruts.",
         "code": "cat > .dockerignore <<'EOF'\n.venv/\ndonnees/\nEOF\ncat > Dockerfile <<'EOF'\nFROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD [\"python\", \"rapport.py\"]\nEOF\ndocker build -t rapport .",
         "exercice": ex("cat > .dockerignore <<'EOF'\n.venv/\ndonnees/brut/\nEOF\ncat > Dockerfile <<'EOF'\nFROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY rapport.py .\nCOPY donnees/ donnees/\nCMD [\"python\", \"rapport.py\"]\nEOF\ndocker build -t rapport .",
                        "Réparé : on n'ignore que ce qui est inutile.")},
    ],
    ecrire={"consigne": "Créer un .dockerignore qui exclut .venv/, donnees/brut/ et tous les notebooks (*.ipynb).\nConstruire ensuite l'image sous le nom rapport:leger, et afficher les images.",
            "indices": ["cat > .dockerignore <<'EOF'", "une règle par ligne, puis EOF seul sur sa ligne", "docker build -t rapport:leger . puis docker images"],
            "exercice": ex("cat > .dockerignore <<'EOF'\n.venv/\ndonnees/brut/\n*.ipynb\nEOF\ndocker build -t rapport:leger .\ndocker images", "C'est juste : l'image ne contient que l'utile.",
                           sortie=["REPOSITORY"], sortie_aide="Terminer par docker images.")},
))
EXOS[424] = [
    {"titre": "Copier seulement l'utile", "consigne": "Sans .dockerignore, écrire un Dockerfile qui ne copie que l'utile : requirements.txt, rapport.py et donnees/livraisons.csv (dans donnees/).",
     "indice": "Trois COPY ciblés au lieu de COPY . .", "code": None,
     "solution": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY rapport.py .\nCOPY donnees/livraisons.csv donnees/\nCMD ["python", "rapport.py"]',
     "pourquoi": "Des COPY ciblés protègent aussi de l'oubli : un fichier secret posé dans le dossier ne part jamais dans l'image.",
     "exercice": ex('FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY rapport.py .\nCOPY donnees/livraisons.csv donnees/\nCMD ["python", "rapport.py"]',
                    "Juste.", mode="dockerfile", tag="rapport", lancer=["docker run --rm rapport"])},
    {"titre": "Un .dockerignore de projet data", "consigne": "Écrire un .dockerignore qui exclut .venv/, donnees/brut/, *.ipynb et __pycache__/, puis construire l'image rapport.",
     "indice": "Quatre règles, une par ligne.", "code": None,
     "solution": "cat > .dockerignore <<'EOF'\n.venv/\ndonnees/brut/\n*.ipynb\n__pycache__/\nEOF\ndocker build -t rapport .",
     "pourquoi": "Ce .dockerignore convient à presque tous les projets Python de data. Ajouter aussi .env, s'il contient des mots de passe.",
     "exercice": ex("cat > .dockerignore <<'EOF'\n.venv/\ndonnees/brut/\n*.ipynb\n__pycache__/\nEOF\ndocker build -t rapport .", "Juste.",
                    requis=[[r"__pycache__", "Exclus aussi __pycache__/."], [r"\*\.ipynb", "Exclus aussi les notebooks : *.ipynb."]])},
]

PARCOURS = [
    {"id": 421, "titre": "Comment fabriquer sa propre image ?", "sujet": "Dockerfile : FROM, WORKDIR, COPY, CMD"},
    {"id": 422, "titre": "Comment installer des bibliothèques dans l'image ?", "sujet": "RUN pip install, requirements.txt"},
    {"id": 423, "titre": "Pourquoi l'ordre des lignes compte ?", "sujet": "couches, cache de construction"},
    {"id": 424, "titre": "Comment garder l'image légère ?", "sujet": ".dockerignore, image slim"},
]

if __name__ == "__main__":
    pb = verifier(L, EXOS)
    for p in pb:
        print("PROBLÈME", p)
    if pb:
        sys.exit(1)
    ecrire(L, EXOS, PARCOURS, ETAPE, TITRE, BUT, apres=414)
