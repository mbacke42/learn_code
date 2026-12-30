"""Docker, étapes 6 et 7 : Docker Compose (leçons 451 à 453), bonnes pratiques et mini-projet ETL (461, 462).
Pour régénérer et vérifier : python3 outils/docker/lecons_etape6_7.py"""
import sys
from commun import ex, verifier, ecrire

BASE_TABLEAU = """services:
  base:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: livraisons
    volumes:
      - donnees:/var/lib/postgresql/data
  tableau:
    image: metabase/metabase
    ports:
      - "3000:3000"
    depends_on:
      - base

volumes:
  donnees:
"""
ETL = '''import os
import pandas as pd
import psycopg2

df = pd.read_csv("donnees/livraisons.csv")
resume = df.groupby("ville", as_index=False)["retard"].mean()
connexion = psycopg2.connect(host=os.environ["DB_HOST"], user="postgres",
                             password=os.environ["DB_PASSWORD"], dbname="livraisons")
with connexion:
    with connexion.cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS retards_par_ville (ville TEXT, retard_moyen DOUBLE PRECISION)")
        cur.executemany("INSERT INTO retards_par_ville VALUES (%s, %s)", list(resume.itertuples(index=False, name=None)))
print("chargé :", len(resume), "villes")
'''
DF_ETL = 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY etl.py .\nCMD ["python", "etl.py"]\n'
CSV = "ville,retard\nReims,12\nTagnon,4\nReims,20\nParis,30\n"
F_ETL = {"Dockerfile": {"texte": DF_ETL}, "requirements.txt": {"texte": "pandas==2.2.3\npsycopg2-binary==2.9.10\n"}, "etl.py": {"texte": ETL}, "donnees/livraisons.csv": {"texte": CSV}}
DB_ETL = """services:
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: livraisons
    volumes:
      - pg:/var/lib/postgresql/data
  etl:
    build: .
    environment:
      DB_HOST: db
      DB_PASSWORD: secret
    volumes:
      - ./donnees:/app/donnees
    depends_on:
      - db

volumes:
  pg:
"""
SELECT = 'docker compose exec db psql -U postgres -d livraisons -c "SELECT * FROM retards_par_ville ORDER BY ville"'
LANCER_ETL = ["docker compose up -d --build", "docker compose logs etl", SELECT]
EXPORT = ('import pandas as pd\n\ndf = pd.read_csv("donnees/livraisons.csv")\nresume = df.groupby("ville")["retard"].mean().round(1)\n'
          'resume.to_csv("sorties/resume.csv")\nprint("Résumé écrit :", len(resume), "villes")\n')
F_461 = {"requirements.txt": {"texte": "pandas==2.2.3\n"}, "export.py": {"texte": EXPORT}, "donnees/livraisons.csv": {"texte": CSV}}
DF_PROPRE = 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY export.py .\nRUN useradd --create-home appli\nUSER appli\nCMD ["python", "export.py"]\n'
LANCER_461 = ["docker run --rm -v ./donnees:/app/donnees -v ./sorties:/app/sorties propre", "docker run --rm propre whoami"]


def lecon(**k):
    return {"module": "Ingénierie de données", "langage": "docker", "attente": "Docker répond…", **k}


L6, L7, EXOS = [], [], {}

# ---------------------------------------------------------------- 451
L6.append(lecon(
    id=451, etape=6, numero=1, titre="Comment lancer plusieurs conteneurs d'un coup ?", sujet="compose.yaml, docker compose up",
    docker={"mode": "compose", "lancer": ["docker compose up -d", "docker compose ps", "curl http://localhost:3000"]},
    intro="Un vrai projet de data, c'est souvent plusieurs programmes : une base de données, un outil de tableaux de bord, une API, un traitement. Plutôt que d'enchaîner les docker run avec toutes leurs options, on les décrit une fois dans compose.yaml, et une seule commande lance tout. Ici, l'appli lance pour toi docker compose up -d, puis docker compose ps et un curl.",
    deja="docker run avec -p, -e et -v (étape 4).",
    nouveau="Écrire un compose.yaml : un bloc par service, avec image, environment, ports, volumes et depends_on, et les volumes déclarés tout en bas.",
    code=BASE_TABLEAU.rstrip("\n"),
    explications={
        "16": {"fr": "Le volume déclaré tout en bas est créé en premier. Son vrai nom est préfixé par celui du projet : projet_donnees.",
               "morceaux": [["volumes:", "en bas, sans espace devant : les volumes nommés du projet"], ["donnees:", "déclaré ici, utilisé plus haut"]], "sans": "Compose refuse : le service base utilise un volume non déclaré."},
        "2": {"fr": "Le service base : PostgreSQL, avec son mot de passe, une base livraisons et son volume. C'est l'équivalent d'un docker run -d -e … -v … postgres:16.",
              "morceaux": [["base:", "le nom du service, décalé de deux espaces"], ["environment:", "les -e"], ["volumes:", "les -v, sous forme de liste avec des tirets"]], "sans": "il n'y a pas de base."},
        "9": {"fr": "Le service tableau : Metabase, joignable sur le port 3000 de ton ordinateur, lancé après base.",
              "morceaux": [["ports:", "les -p, entre guillemets"], ["depends_on:", "démarre après ces services"]], "sans": "pas de tableau de bord."},
    },
    deviner=[
        {"avant": "Le dossier du projet s'appelle projet.", "ligne": "services:\n  base:\n    image: postgres:16", "question": "Comment s'appelle le conteneur du service base ?",
         "choix": [["base", "Non : Compose préfixe par le nom du projet."], ["projet-base-1", "Oui : projet, puis le service, puis un numéro. container_name: permet de choisir."], ["postgres", "Non : c'est le nom de l'image."]], "bon": 1},
        {"avant": "tableau contient depends_on: [base].", "ligne": "docker compose up -d", "question": "Que garantit depends_on ?",
         "choix": [["Que base démarre avant tableau", "Oui : mais seulement démarré, pas forcément prêt à répondre."], ["Que base est prête à répondre", "Pas tout à fait : pour ça, il faut un healthcheck et condition: service_healthy."], ["Que tableau s'arrête si base s'arrête", "Non."]], "bon": 0},
        {"avant": "Tout tourne déjà. On relance sans rien changer.", "ligne": "docker compose up -d", "question": "Que se passe-t-il ?",
         "choix": [["Tout est recréé", "Non : Compose compare avec ce qui tourne."], ["Rien : les conteneurs sont déjà là (Running)", "Oui : Compose ne recrée que ce qui a changé."], ["Une erreur : les noms sont pris", "Non : c'est docker run qui fait ça, pas Compose."]], "bon": 1},
        {"avant": "Une ligne de compose.yaml est décalée avec une tabulation.", "ligne": "services:\n\tbase:", "question": "Que fait Compose ?",
         "choix": [["Il corrige tout seul", "Non."], ["Il refuse le fichier", "Oui : YAML n'accepte que des espaces, et l'indentation a un sens."], ["Il ignore la ligne", "Non : il refuse tout le fichier."]], "bon": 1},
    ],
    completer={"consigne": "Complète le projet : une base, et un tableau de bord sur le port 3000 lancé après elle.",
               "code": "services:\n  base:\n    ___: postgres:16\n    environment:\n      POSTGRES_PASSWORD: secret\n  tableau:\n    image: metabase/metabase\n    ___:\n      - \"3000:3000\"\n    ___:\n      - base",
               "trous": [{"ok": ["image"], "indice": "Premier trou : l'image à lancer."}, {"ok": ["ports"], "indice": "Deuxième trou : les ports publiés."}, {"ok": ["depends_on"], "indice": "Troisième trou : démarrer après un autre service."}],
               "bravo": "C'est juste : deux services, une commande."},
    reparer=[
        {"consigne": "Compose refuse ce fichier. Lis l'erreur : un volume utilisé doit être déclaré.",
         "code": BASE_TABLEAU.replace("\nvolumes:\n  donnees:\n", "").rstrip("\n"),
         "exercice": ex(BASE_TABLEAU, "Réparé : les volumes nommés se déclarent tout en bas.", mode="compose", lancer=["docker compose up -d"], volumes_attendus=True, valeurs=False)},
        {"consigne": "Metabase écoute sur le port 3000 dans son conteneur, mais curl ne reçoit rien sur le port 3000 de ton ordinateur.",
         "code": BASE_TABLEAU.replace('"3000:3000"', '"3000:8080"').rstrip("\n"),
         "exercice": ex(BASE_TABLEAU, "Réparé : comme pour -p, l'ordre est ordinateur:conteneur.", mode="compose", lancer=["docker compose up -d", "curl http://localhost:3000"], curl=True, valeurs=False)},
        {"consigne": "Compose refuse ce fichier : l'indentation du service tableau est fausse.",
         "code": BASE_TABLEAU.replace("  tableau:\n    image: metabase/metabase", "  tableau:\n  image: metabase/metabase").rstrip("\n"),
         "exercice": ex(BASE_TABLEAU, "Réparé : en YAML, l'indentation dit ce qui appartient à quoi.", mode="compose", lancer=["docker compose up -d"], valeurs=False)},
    ],
    ecrire={"consigne": "Écris un compose.yaml avec deux services :\ndb : postgres:16, mot de passe secret (POSTGRES_PASSWORD), ses données dans un volume nommé pgdata ;\nnotebook : jupyter/scipy-notebook, joignable sur le port 8888, lancé après db.\nN'oublie pas de déclarer le volume.",
            "indices": ["services:, puis db: et notebook: décalés de deux espaces", "volumes:\n      - pgdata:/var/lib/postgresql/data", "tout en bas : volumes:\n  pgdata:"],
            "exercice": ex("services:\n  db:\n    image: postgres:16\n    environment:\n      POSTGRES_PASSWORD: secret\n    volumes:\n      - pgdata:/var/lib/postgresql/data\n  notebook:\n    image: jupyter/scipy-notebook\n    ports:\n      - \"8888:8888\"\n    depends_on:\n      - db\n\nvolumes:\n  pgdata:\n",
                           "C'est juste : un poste de data complet en une commande.", mode="compose", lancer=["docker compose up -d", "docker compose ps"], volumes_attendus=True, valeurs=False)},
))
EXOS[451] = [
    {"titre": "Un seul service", "consigne": "Écris un compose.yaml avec un seul service, web : nginx, joignable sur le port 8080 de ton ordinateur (nginx écoute sur 80).",
     "indice": 'ports:\n      - "8080:80"', "code": None,
     "solution": 'services:\n  web:\n    image: nginx\n    ports:\n      - "8080:80"\n',
     "pourquoi": "Même pour un seul conteneur, compose.yaml garde la commande complète dans un fichier : plus besoin de se souvenir des options.",
     "exercice": ex('services:\n  web:\n    image: nginx\n    ports:\n      - "8080:80"\n', "Juste.", mode="compose", lancer=["docker compose up -d", "curl http://localhost:8080"], curl=True)},
    {"titre": "Choisir le nom du conteneur", "consigne": "Écris un compose.yaml avec un service base (postgres:16, mot de passe secret), dont le conteneur s'appelle entrepot grâce à container_name.",
     "indice": "container_name: entrepot, au même niveau que image.", "code": None,
     "solution": "services:\n  base:\n    image: postgres:16\n    container_name: entrepot\n    environment:\n      POSTGRES_PASSWORD: secret\n",
     "pourquoi": "container_name évite le nom projet-base-1, mais empêche de lancer deux fois le même projet sur un même ordinateur.",
     "exercice": ex("services:\n  base:\n    image: postgres:16\n    container_name: entrepot\n    environment:\n      POSTGRES_PASSWORD: secret\n", "Juste.", mode="compose", lancer=["docker compose up -d"])},
]

# ---------------------------------------------------------------- 452
L6.append(lecon(
    id=452, etape=6, numero=2, titre="Comment les conteneurs se parlent-ils ?", sujet="le réseau du projet, le nom du service comme adresse",
    docker={"mode": "compose", "fichiers": F_ETL, "lancer": LANCER_ETL},
    intro="Compose branche tous les services d'un projet sur un même réseau privé. Sur ce réseau, chaque service est joignable par son nom : depuis le traitement etl, la base s'appelle db. Ici, etl lit un fichier de livraisons, calcule le retard moyen par ville et l'écrit dans PostgreSQL : un petit pipeline ETL.",
    deja="compose.yaml (leçon 451), Dockerfile et requirements (étape 3).",
    nouveau="Joindre un service par son nom, construire une image avec build:, passer l'adresse de la base par une variable, et vérifier le résultat dans la base.",
    code=DB_ETL.rstrip("\n"),
    explications={
        "19": {"fr": "Le volume de la base : ses données survivent au projet.", "morceaux": [["pg:", "le volume, déclaré"]], "sans": "Compose refuse le fichier."},
        "2": {"fr": "La base db : sur le réseau du projet, son adresse est simplement db.", "morceaux": [["db:", "le nom du service est aussi son adresse sur le réseau"]], "sans": "etl n'a nulle part où écrire."},
        "9": {"fr": "etl est construit à partir du Dockerfile du dossier (build: .). Il reçoit l'adresse de la base par une variable, lit tes données montées, se connecte à db, écrit la table, puis s'arrête : son travail est fini.",
              "morceaux": [["build: .", "construit l'image avec le Dockerfile du dossier"], ["DB_HOST: db", "l'adresse de la base, pour le code Python"], ["depends_on", "etl démarre après db"]], "sans": "les données ne sont pas chargées."},
    },
    deviner=[
        {"avant": "Dans etl.py, on se connecte à la base.", "ligne": "psycopg2.connect(host=…)", "question": "Quelle adresse donner, depuis le conteneur etl ?",
         "choix": [["localhost", "Non : dans un conteneur, localhost, c'est le conteneur lui-même. La base n'y est pas."], ["db", "Oui : le nom du service, sur le réseau du projet."], ["L'adresse de ton ordinateur", "Non : c'est inutile, et ça ne marche pas partout."]], "bon": 1},
        {"avant": "db n'a pas de ports: dans compose.yaml.", "ligne": "db:\n    image: postgres:16", "question": "Peut-on joindre la base depuis ton ordinateur ?",
         "choix": [["Oui, sur localhost:5432", "Non : sans ports:, elle n'est joignable que sur le réseau du projet."], ["Non, seulement depuis les autres services", "Oui : c'est même plus sûr. Ajoute ports: [\"5432:5432\"] pour y brancher un outil depuis ton ordinateur."], ["Oui, sur db:5432", "Non : ton ordinateur ne connaît pas le nom db."]], "bon": 1},
        {"avant": "etl a fini : il a chargé ses lignes.", "ligne": "docker compose ps -a", "question": "Que montre la colonne STATUS pour etl ?",
         "choix": [["Up", "Non : son programme est terminé."], ["Exited (0)", "Oui : un traitement qui finit normalement s'arrête avec le code 0."], ["Restarting", "Non : il n'a pas planté."]], "bon": 1},
    ],
    completer={"consigne": "Complète le service etl : l'adresse de la base, le dossier de données, et l'ordre de démarrage.",
               "code": "services:\n  db:\n    image: postgres:16\n    environment:\n      POSTGRES_PASSWORD: secret\n      POSTGRES_DB: livraisons\n  etl:\n    build: .\n    environment:\n      DB_HOST: ___\n      DB_PASSWORD: secret\n    volumes:\n      - ./donnees:___\n    depends_on:\n      - ___",
               "trous": [{"ok": ["db"], "indice": "Premier trou : le nom du service de la base."}, {"ok": ["/app/donnees"], "indice": "Deuxième trou : où etl.py lit ses données dans le conteneur (WORKDIR /app)."}, {"ok": ["db"], "indice": "Troisième trou : le service à démarrer d'abord."}],
               "bravo": "C'est juste : chargé : 3 villes."},
    reparer=[
        {"consigne": "etl s'arrête avec une erreur de connexion. Lis ses messages : dans un conteneur, localhost, c'est lui-même.",
         "code": DB_ETL.replace("DB_HOST: db", "DB_HOST: localhost").rstrip("\n"),
         "exercice": ex(DB_ETL, "Réparé : entre services, on utilise le nom du service.", mode="compose", lancer=LANCER_ETL, sortie=["chargé : 3 villes"],
                        sortie_aide="etl n'a pas pu se connecter : lis docker compose logs etl.", valeurs=False)},
        {"consigne": "etl démarre avant la base, et échoue. Fais-le démarrer après db.",
         "code": "services:\n  etl:\n    build: .\n    environment:\n      DB_HOST: db\n      DB_PASSWORD: secret\n    volumes:\n      - ./donnees:/app/donnees\n  db:\n    image: postgres:16\n    environment:\n      POSTGRES_PASSWORD: secret\n      POSTGRES_DB: livraisons\n    volumes:\n      - pg:/var/lib/postgresql/data\n\nvolumes:\n  pg:",
         "exercice": ex(DB_ETL, "Réparé : depends_on fixe l'ordre de démarrage.", mode="compose", lancer=LANCER_ETL, sortie=["chargé : 3 villes"],
                        sortie_aide="etl a démarré avant la base : ajoute depends_on: [db] à etl.", valeurs=False, requis=[[r"depends_on", "Ajoute depends_on au service etl."]])},
        {"consigne": "etl est refusé par la base. Compare les deux mots de passe.",
         "code": DB_ETL.replace("DB_PASSWORD: secret", "DB_PASSWORD: Secret").rstrip("\n"),
         "exercice": ex(DB_ETL, "Réparé : le mot de passe doit être exactement le même, majuscules comprises.", mode="compose", lancer=LANCER_ETL, sortie=["chargé : 3 villes"],
                        sortie_aide="La base refuse le mot de passe : lis docker compose logs etl.", valeurs=False)},
    ],
    ecrire={"consigne": "Écris de mémoire le compose.yaml du pipeline :\ndb : postgres:16, mot de passe secret, base livraisons, données dans le volume pg ;\netl : construit depuis le dossier, avec DB_HOST et DB_PASSWORD, le dossier ./donnees monté sur /app/donnees, lancé après db.\nDéclare le volume.",
            "indices": ["build: . pour etl", "DB_HOST: db", "tout en bas : volumes:\n  pg:"],
            "exercice": ex(DB_ETL, "C'est juste : un pipeline ETL complet.", mode="compose", lancer=LANCER_ETL, sortie=["chargé : 3 villes", "Tagnon"], valeurs=False, de_memoire=True)},
))
EXOS[452] = [
    {"titre": "Ouvrir la base à ton ordinateur", "consigne": "Reprends le pipeline et publie le port 5432 de db sur le port 5433 de ton ordinateur (le 5432 est peut-être déjà pris par un PostgreSQL installé).",
     "indice": 'Sous db : ports:\n      - "5433:5432"', "code": DB_ETL,
     "solution": DB_ETL.replace("    image: postgres:16\n", '    image: postgres:16\n    ports:\n      - "5433:5432"\n', 1),
     "pourquoi": "Depuis ton ordinateur, un outil comme DBeaver se branche alors sur localhost:5433. Les autres services, eux, continuent d'utiliser db:5432.",
     "exercice": ex(DB_ETL.replace("    image: postgres:16\n", '    image: postgres:16\n    ports:\n      - "5433:5432"\n', 1), "Juste.", mode="compose", lancer=LANCER_ETL, valeurs=False)},
]

# ---------------------------------------------------------------- 453
L6.append(lecon(
    id=453, etape=6, numero=3, titre="Comment arrêter et nettoyer un projet Compose ?", sujet="docker compose stop, down, down -v",
    docker={"fichiers": {"compose.yaml": {"texte": BASE_TABLEAU}}},
    intro="Compose sait aussi arrêter, relancer et supprimer tout un projet en une commande. Il faut juste bien choisir : stop met en pause, down supprime les conteneurs mais garde les données, down -v supprime aussi les volumes, donc les données.",
    deja="compose.yaml et docker compose up (leçons 451 et 452).",
    nouveau="docker compose stop, start, down et down -v, et ce que chacun garde ou supprime.",
    code='docker compose up -d\ndocker compose exec base psql -U postgres -c "CREATE TABLE t (x INT)"\ndocker compose stop\ndocker compose start\ndocker compose down\ndocker compose up -d\ndocker compose exec base psql -U postgres -c "SELECT * FROM t"\ndocker compose down -v\ndocker volume ls',
    explications={
        "1": {"fr": "Le projet démarre : réseau, volume, base et tableau.", "morceaux": [["up -d", "tout, en arrière-plan"]], "sans": "rien ne tourne."},
        "2": {"fr": "Une table dans la base, par le nom du service.", "morceaux": [["exec base", "le service, pas le nom du conteneur"]], "sans": "il n'y a rien à garder."},
        "3": {"fr": "Tout s'arrête. Les conteneurs restent, avec leurs données.", "morceaux": [["stop", "pause : rien n'est supprimé"]], "sans": "tout continue de tourner."},
        "4": {"fr": "Tout repart, tel quel.", "morceaux": [["start", "relance les conteneurs existants"]], "sans": "tout reste arrêté."},
        "5": {"fr": "Conteneurs et réseau supprimés. Le volume, lui, est gardé.", "morceaux": [["down", "supprime conteneurs et réseau, garde les volumes"]], "sans": "les conteneurs restent."},
        "6": {"fr": "De nouveaux conteneurs, branchés sur le même volume.", "morceaux": [["up", "recrée ce qui manque"]], "sans": "rien ne tourne."},
        "7": {"fr": "La table est toujours là : les données ont survécu à down.", "morceaux": [["(0 rows)", "la table existe, vide"]], "sans": "tu ne vérifies pas."},
        "8": {"fr": "Cette fois, les volumes sont supprimés aussi : les données sont perdues pour de bon.", "morceaux": [["-v", "à manier avec précaution"]], "sans": "le volume reste."},
        "9": {"fr": "Il n'y a plus de volume du projet.", "morceaux": [["docker volume ls", "pour vérifier"]], "sans": "tu ne vérifies pas."},
    },
    deviner=[
        {"avant": "Tu veux libérer la mémoire de ton ordinateur ce soir, et reprendre demain avec les mêmes données.", "ligne": "docker compose ___", "question": "Quelle commande ?",
         "choix": [["stop", "Oui : ou down, qui garde aussi les volumes. Demain : up -d."], ["down -v", "Non : tu perdrais les données."], ["rm -f", "Non : ce n'est pas une commande compose."]], "bon": 0},
        {"avant": "Tu as fait docker compose down.", "ligne": "docker compose up -d", "question": "Les données de la base sont-elles là ?",
         "choix": [["Oui, elles sont dans le volume", "Oui : down ne touche pas aux volumes."], ["Non, down a tout supprimé", "Non : il faut -v pour supprimer les volumes."], ["Seulement si on fait start", "Non : up recrée et rebranche le volume."]], "bon": 0},
        {"avant": "Le service s'appelle base, le conteneur projet-base-1.", "ligne": "docker compose exec … psql", "question": "Que faut-il écrire après exec ?",
         "choix": [["base", "Oui : avec Compose, on parle en noms de services."], ["projet-base-1", "Non : c'est le nom pour docker exec, sans compose."], ["postgres", "Non : c'est l'image."]], "bon": 0},
    ],
    completer={"consigne": "Lance le projet, puis supprime tout, volumes compris.", "code": "docker compose ___ -d\ndocker compose ___ -v",
               "trous": [{"ok": ["up"], "indice": "Premier trou : lancer."}, {"ok": ["down"], "indice": "Deuxième trou : supprimer."}], "bravo": "C'est juste."},
    reparer=[
        {"consigne": "Après la relance, la table a disparu. On voulait garder les données.",
         "code": 'docker compose up -d\ndocker compose exec base psql -U postgres -c "CREATE TABLE t (x INT)"\ndocker compose down -v\ndocker compose up -d\ndocker compose exec base psql -U postgres -c "SELECT * FROM t"',
         "exercice": ex('docker compose up -d\ndocker compose exec base psql -U postgres -c "CREATE TABLE t (x INT)"\ndocker compose down\ndocker compose up -d\ndocker compose exec base psql -U postgres -c "SELECT * FROM t"',
                        "Réparé : down garde les volumes ; -v les supprime.", sortie=["(0 rows)"], sortie_aide="La table t n'existe plus : down -v a supprimé le volume, et les données avec lui.", sans_sortie=["ERROR"], sans_sortie_aide="La table t n'existe plus : down -v a supprimé le volume.", valeurs=False)},
        {"consigne": "Docker Compose ne trouve pas le service.",
         "code": 'docker compose up -d\ndocker compose exec projet-base-1 psql -U postgres -c "SELECT 1 AS un"',
         "exercice": ex('docker compose up -d\ndocker compose exec base psql -U postgres -c "SELECT 1 AS un"', "Réparé : docker compose exec attend le nom du service.", valeurs=False)},
    ],
    ecrire={"consigne": "Lance le projet en arrière-plan, affiche les messages du service base, puis supprime conteneurs et réseau en gardant les données. Vérifie avec la liste des volumes.",
            "indices": ["docker compose logs base", "docker compose down, sans -v", "docker volume ls"],
            "exercice": ex("docker compose up -d\ndocker compose logs base\ndocker compose down\ndocker volume ls", "C'est juste : le volume projet_donnees est toujours là.", volumes_attendus=True, sortie=["projet_donnees"], valeurs=False)},
))

# ---------------------------------------------------------------- 461
L7.append(lecon(
    id=461, etape=7, numero=1, titre="Comment écrire une image propre et sûre ?", sujet="pas de secret dans l'image, utilisateur non root, versions figées",
    docker={"mode": "dockerfile", "fichiers": F_461, "tag": "propre", "lancer": LANCER_461},
    intro="Une image part sur des serveurs, chez des collègues, parfois sur Docker Hub. Trois règles évitent les mauvaises surprises : aucun mot de passe dans l'image, un programme qui ne tourne pas en root, et des versions figées partout (image de départ et bibliothèques).",
    deja="Tout le Dockerfile (étape 3) et les variables -e (étape 4).",
    nouveau="Créer un utilisateur avec RUN useradd et USER, garder les secrets hors de l'image, et figer les versions.",
    code=DF_PROPRE.rstrip("\n"),
    explications={
        "1": {"fr": "Une version précise, jamais latest : la même image de départ dans six mois.", "morceaux": [["3.12-slim", "une étiquette fixe"], ["latest", "change sans prévenir"]], "sans": "Docker refuse le Dockerfile."},
        "2": {"fr": "Le dossier de travail.", "morceaux": [["WORKDIR", "/app"]], "sans": "tout est à la racine."},
        "3": {"fr": "La liste des bibliothèques, avec leurs versions.", "morceaux": [["pandas==2.2.3", "une version exacte"]], "sans": "pip ne sait pas quoi installer."},
        "4": {"fr": "L'installation, sans garder le cache de pip.", "morceaux": [["--no-cache-dir", "quelques dizaines de Mo en moins"]], "sans": "pandas manque."},
        "5": {"fr": "Le code.", "morceaux": [["COPY", "après pip, pour le cache"]], "sans": "rien à lancer."},
        "6": {"fr": "On crée un utilisateur ordinaire, appli, pendant la construction.", "morceaux": [["useradd --create-home", "un compte avec son dossier"]], "sans": "il n'y a que root."},
        "7": {"fr": "La suite, et le conteneur, tournent sous appli, plus sous root : si le programme a une faille, l'attaquant a beaucoup moins de droits.", "morceaux": [["USER", "change l'utilisateur"]], "sans": "le programme tourne en root, avec tous les droits."},
        "8": {"fr": "Le programme. Les mots de passe éventuels arrivent au lancement, avec -e, jamais dans le Dockerfile.", "morceaux": [["CMD", "la commande de démarrage"]], "sans": "le conteneur ne fait rien."},
    },
    deviner=[
        {"avant": "On écrit dans le Dockerfile :", "ligne": "ENV DB_PASSWORD=motdepasse", "question": "Qui peut lire ce mot de passe ?",
         "choix": [["Personne", "Non : il est gravé dans l'image."], ["Toute personne qui a l'image", "Oui : docker history et docker inspect l'affichent. On le passe au lancement : -e DB_PASSWORD=…"], ["Seulement root", "Non : n'importe qui ayant l'image."]], "bon": 1},
        {"avant": "Sans aucune ligne USER.", "ligne": "docker run --rm propre whoami", "question": "Sous quel utilisateur tourne le programme ?",
         "choix": [["root", "Oui : par défaut, un conteneur tourne en root. D'où RUN useradd et USER."], ["ton utilisateur de l'ordinateur", "Non : le conteneur ne connaît pas tes comptes."], ["personne", "Non : il y a toujours un utilisateur."]], "bon": 0},
        {"avant": "Deux façons d'écrire l'image de départ.", "ligne": "FROM python:latest\nFROM python:3.12-slim", "question": "Pourquoi éviter latest ?",
         "choix": [["Elle est plus lente", "Non."], ["Elle peut changer de version du jour au lendemain", "Oui : un jour, latest passe à une nouvelle version de Python, et ton image ne se construit plus pareil."], ["Elle n'existe pas", "Si, elle existe."]], "bon": 1},
    ],
    completer={"consigne": "Fais tourner le programme sous l'utilisateur appli.", "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY export.py .\nRUN ___ --create-home appli\n___ appli\nCMD ["python", "export.py"]',
               "trous": [{"ok": ["useradd", "adduser"], "indice": "Premier trou : la commande qui crée un utilisateur."}, {"ok": ["USER"], "indice": "Deuxième trou : l'instruction qui change d'utilisateur."}],
               "bravo": "C'est juste : whoami répond appli."},
    reparer=[
        {"consigne": "Ce Dockerfile contient un mot de passe. Enlève-le : il sera passé au lancement.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY export.py .\nENV DB_PASSWORD=secret\nRUN useradd --create-home appli\nUSER appli\nCMD ["python", "export.py"]',
         "exercice": ex(DF_PROPRE, "Réparé : l'image ne contient plus aucun secret.", fichiers_stricts=False,
                        interdits=[[r"PASSWORD", "Il reste un mot de passe dans le Dockerfile : supprime la ligne ENV. Il sera passé au lancement avec -e."]])},
        {"consigne": "Le programme tourne en root. Ajoute un utilisateur appli et utilise-le.",
         "code": 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY export.py .\nCMD ["python", "export.py"]',
         "exercice": ex(DF_PROPRE, "Réparé : le conteneur ne tourne plus en root.", user=True, fichiers_stricts=False)},
        {"consigne": "Cette image part de python:latest. Fige la version : python:3.12-slim.",
         "code": DF_PROPRE.replace("python:3.12-slim", "python:latest").rstrip("\n"),
         "exercice": ex(DF_PROPRE, "Réparé : une étiquette fixe.", fichiers_stricts=False)},
    ],
    ecrire={"consigne": "Écris de mémoire le Dockerfile propre de l'export :\npython:3.12-slim, /app, requirements.txt installé sans cache, export.py ;\nun utilisateur appli créé avec useradd --create-home, et utilisé ;\nau démarrage : python export.py.",
            "indices": ["RUN useradd --create-home appli", "USER appli, avant CMD"],
            "exercice": ex(DF_PROPRE, "C'est juste : une image propre, légère et sûre.", user=True, fichiers_stricts=False, de_memoire=True)},
))
EXOS[461] = [
    {"titre": "Le secret au lancement", "consigne": "L'image propre est construite. Lance-la dans un conteneur qui disparaît, avec la variable DB_PASSWORD=secret passée au lancement, et tes dossiers donnees et sorties montés.",
     "indice": "docker run --rm -e DB_PASSWORD=secret -v ./donnees:/app/donnees -v ./sorties:/app/sorties propre", "code": None,
     "solution": "docker build -t propre .\ndocker run --rm -e DB_PASSWORD=secret -v ./donnees:/app/donnees -v ./sorties:/app/sorties propre",
     "pourquoi": "Le secret n'existe que dans ce conteneur-là, le temps de son travail. Sur un serveur, on va plus loin : secrets Docker, ou un coffre-fort comme Vault.",
     "exercice": ex("docker build -t propre .\ndocker run --rm -e DB_PASSWORD=secret -v ./donnees:/app/donnees -v ./sorties:/app/sorties propre", "Juste.",
                    fichiers={**F_461, "Dockerfile": {"texte": DF_PROPRE}}, mode="commandes", requis=[[r"-e DB_PASSWORD=", "Passe le mot de passe au lancement : -e DB_PASSWORD=secret."]], sortie=["Résumé écrit"])},
]

# ---------------------------------------------------------------- 462 : mini-projet
L7.append(lecon(
    id=462, etape=7, numero=2, type="projet", titre="Mini-projet : un pipeline ETL avec Compose", sujet="Mini-projet",
    docker={"mode": "compose", "fichiers": F_ETL, "lancer": LANCER_ETL},
    intro="Le dépôt de Reims veut chaque matin, dans sa base, le retard moyen par ville. Le traitement etl.py, son Dockerfile et les données sont prêts (bouton « Fichiers du projet ») : il te reste à écrire le compose.yaml qui fait tourner le tout, et à vérifier le résultat dans la base.",
    deja="Toutes les étapes Docker, surtout Compose (étape 6).",
    nouveau="Assembler un pipeline complet, de mémoire.",
    ecrire={"consigne": "Écris le compose.yaml du pipeline. L'appli lancera docker compose up -d --build, affichera les messages de etl, puis la table retards_par_ville.\nService db : postgres:16 ; mot de passe secret ; base livraisons ; données dans un volume pg.\nService etl : construit depuis le dossier ; DB_HOST et DB_PASSWORD ; ton dossier ./donnees monté sur /app/donnees ; démarre après db.\nEt le volume, déclaré.",
            "indices": ["Deux blocs sous services:, décalés de deux espaces : db: et etl:", "etl : build: . ; environment: DB_HOST: db ; volumes: - ./donnees:/app/donnees ; depends_on: - db", "Tout en bas : volumes:, puis pg: décalé de deux espaces"],
            "exercice": ex(DB_ETL, "Mini-projet réussi : chaque matin, une seule commande charge la base.", mode="compose", lancer=LANCER_ETL, sortie=["chargé : 3 villes", "Tagnon"],
                           sortie_aide="La table n'est pas remplie : lis les messages de etl dans la sortie.", valeurs=False)},
))

# pour la vérification : un mini-projet n'a pas de Comprendre ni de Compléter
for l in L7:
    if l.get("type") == "projet":
        l.setdefault("code", DB_ETL.rstrip("\n"))
        l.setdefault("explications", {"19": {}, "2": {}, "9": {}})
        l.setdefault("completer", {"code": DB_ETL, "trous": []})

P6 = [{"id": 451, "titre": "Comment lancer plusieurs conteneurs d'un coup ?", "sujet": "compose.yaml, docker compose up"},
      {"id": 452, "titre": "Comment les conteneurs se parlent-ils ?", "sujet": "réseau du projet, nom du service"},
      {"id": 453, "titre": "Comment arrêter et nettoyer un projet Compose ?", "sujet": "stop, down, down -v"}]
P7 = [{"id": 461, "titre": "Comment écrire une image propre et sûre ?", "sujet": "secrets, utilisateur, versions"},
      {"id": 462, "titre": "Mini-projet : un pipeline ETL avec Compose", "sujet": "Mini-projet"}]

if __name__ == "__main__":
    pb = verifier(L6 + L7, EXOS)
    for p in pb:
        print("PROBLÈME", p)
    if pb:
        sys.exit(1)
    for l in L7:
        if l.get("type") == "projet":
            for k in ("code", "explications", "completer"):
                l.pop(k, None)
    ecrire(L6, EXOS, P6, 6, "Docker Compose : plusieurs services ensemble", "Tu sauras décrire et lancer un projet de plusieurs conteneurs, qui se parlent par leur nom.", apres=441)
    ecrire(L7, EXOS, P7, 7, "Docker : bonnes pratiques", "Tu sauras écrire des images propres et sûres, et assembler un pipeline complet.", apres=453)
