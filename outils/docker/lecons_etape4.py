"""Docker, étape 4 : ports, variables, volumes (leçons 431 à 434).
Pour régénérer et vérifier : python3 outils/docker/lecons_etape4.py"""
import sys
from commun import ex, verifier, ecrire

ETAPE, TITRE = 4, "Docker : ports, variables et volumes"
BUT = "Tu sauras joindre un conteneur, le régler sans refaire l'image, garder ses données et échanger des fichiers avec lui."

ALERTES = ('import os\n\nseuil = int(os.environ.get("SEUIL", "15"))\nretards = [12, 0, 25, 8, 40]\n'
           'print(f"Seuil {seuil} min :", [r for r in retards if r > seuil])\n')
DF_ALERTES = 'FROM python:3.12-slim\nWORKDIR /app\nCOPY alertes.py .\nENV SEUIL=15\nCMD ["python", "alertes.py"]\n'
EXPORT = ('import pandas as pd\n\ndf = pd.read_csv("donnees/livraisons.csv")\nresume = df.groupby("ville")["retard"].mean().round(1)\n'
          'resume.to_csv("sorties/resume.csv")\nprint("Résumé écrit dans sorties/resume.csv :", len(resume), "villes")\n')
DF_EXPORT = 'FROM python:3.12-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY export.py .\nCMD ["python", "export.py"]\n'
CSV = "ville,retard\nReims,12\nTagnon,4\nReims,20\nParis,30\nTagnon,6\n"
F_432 = {"Dockerfile": {"texte": DF_ALERTES}, "alertes.py": {"texte": ALERTES}}
F_434 = {"Dockerfile": {"texte": DF_EXPORT}, "requirements.txt": {"texte": "pandas==2.2.3\n"}, "export.py": {"texte": EXPORT}, "donnees/livraisons.csv": {"texte": CSV}}
PG = "docker run -d --name base -e POSTGRES_PASSWORD=secret -v donnees_pg:/var/lib/postgresql/data postgres:16"


def lecon(**k):
    return {"module": "Ingénierie de données", "etape": ETAPE, "langage": "docker", "attente": "Docker répond…", **k}


L, EXOS = [], {}

# ---------------------------------------------------------------- 431
L.append(lecon(
    id=431, numero=1, titre="Comment joindre un programme qui tourne dans un conteneur ?", sujet="-p port_ordinateur:port_conteneur, curl",
    intro="Un conteneur est isolé : un site, une API ou un notebook qui tourne dedans n'est joignable depuis ton ordinateur que si tu relies un port de ton ordinateur à un port du conteneur. C'est l'option -p.",
    deja="docker run -d, ps et logs (étape 2).",
    nouveau="Publier un port avec -p, le tester avec curl, et lire la colonne PORTS de docker ps.",
    code="docker run -d --name web -p 8080:80 nginx\ndocker ps\ncurl http://localhost:8080\ndocker run -d --name notebook -p 8888:8888 jupyter/scipy-notebook\ndocker logs notebook\ncurl http://localhost:8888",
    explications={
        "1": {"fr": "nginx écoute sur le port 80, dans le conteneur. -p 8080:80 relie le port 8080 de ton ordinateur à ce port 80.",
              "morceaux": [["-p 8080:80", "ton ordinateur : conteneur ; toujours dans cet ordre"], ["8080", "n'importe quel port libre de ton ordinateur"]], "sans": "nginx tourne, mais personne ne peut l'appeler."},
        "2": {"fr": "La colonne PORTS montre le lien : 0.0.0.0:8080->80/tcp.", "morceaux": [["0.0.0.0:8080->80", "le port 8080 de ton ordinateur mène au 80 du conteneur"]], "sans": "tu ne vérifies pas le lien."},
        "3": {"fr": "curl joue le rôle du navigateur : la page d'accueil de nginx répond. Dans un vrai navigateur, l'adresse serait http://localhost:8080.",
              "morceaux": [["curl", "appelle une adresse web depuis le terminal"], ["localhost", "ton propre ordinateur"]], "sans": "tu ne testes pas."},
        "4": {"fr": "Un JupyterLab complet (pandas, scikit-learn, matplotlib…) dans un conteneur, sur le port 8888. L'image pèse environ 4 Go : le premier téléchargement est long.",
              "morceaux": [["jupyter/scipy-notebook", "une image toute prête pour la data"], ["-p 8888:8888", "le même numéro des deux côtés, c'est courant"]], "sans": "pas de notebook."},
        "5": {"fr": "Les messages de Jupyter donnent l'adresse à ouvrir, avec son jeton de connexion.", "morceaux": [["token", "le mot de passe d'un jour, à coller dans le navigateur"]], "sans": "tu ne connais pas le jeton."},
        "6": {"fr": "JupyterLab répond sur le port 8888.", "morceaux": [["curl", "un test rapide, avant d'ouvrir le navigateur"]], "sans": "tu ne testes pas."},
    },
    deviner=[
        {"avant": "Dans cette commande :", "ligne": "docker run -d --name web -p 8080:80 nginx", "question": "Quel nombre est le port du conteneur ?",
         "choix": [["8080", "Non : c'est celui de ton ordinateur."], ["80", "Oui : l'ordre est toujours ordinateur:conteneur."], ["Les deux", "Non : ce sont deux ports différents."]], "bon": 1},
        {"avant": "web utilise déjà le port 8080 de ton ordinateur.", "ligne": "docker run -d --name web2 -p 8080:80 nginx", "question": "Que se passe-t-il ?",
         "choix": [["web2 démarre aussi sur 8080", "Non : un port de ton ordinateur ne mène qu'à un seul conteneur."], ["Une erreur : le port est déjà pris", "Oui : choisis-en un autre, par exemple -p 8081:80."], ["web s'arrête", "Non : Docker ne touche pas à web."]], "bon": 1},
        {"avant": "Le Dockerfile de l'image contient EXPOSE 80. On lance sans -p.", "ligne": "docker run -d --name web nginx", "question": "Peut-on appeler le site depuis ton ordinateur ?",
         "choix": [["Oui, grâce à EXPOSE", "Non : EXPOSE n'est qu'une documentation."], ["Non, il faut -p", "Oui : seul -p relie vraiment un port."], ["Oui, sur le port 80", "Non : sans -p, aucun port n'est relié."]], "bon": 1},
    ],
    completer={"consigne": "Lance nginx, joignable sur le port 8080 de ton ordinateur, puis teste-le.", "code": "docker run -d --name web ___ 8080:___ nginx\ncurl http://localhost:___",
               "trous": [{"ok": ["-p", "--publish"], "indice": "Premier trou : l'option qui publie un port."}, {"ok": ["80"], "indice": "Deuxième trou : le port où nginx écoute, dans le conteneur."},
                         {"ok": ["8080"], "indice": "Troisième trou : le port de ton ordinateur."}],
               "bravo": "C'est juste : Welcome to nginx!"},
    reparer=[
        {"consigne": "curl ne reçoit pas de réponse. Regarde l'ordre des deux ports.",
         "code": "docker run -d --name web -p 80:8080 nginx\ncurl http://localhost:8080",
         "exercice": ex("docker run -d --name web -p 8080:80 nginx\ncurl http://localhost:8080", "Réparé : -p port_de_ton_ordinateur:port_du_conteneur.", curl=True)},
        {"consigne": "On veut deux serveurs nginx en même temps. Le deuxième refuse de démarrer : donne-lui le port 8081.",
         "code": "docker run -d --name a -p 8080:80 nginx\ndocker run -d --name b -p 8080:80 nginx\ncurl http://localhost:8081",
         "exercice": ex("docker run -d --name a -p 8080:80 nginx\ndocker run -d --name b -p 8081:80 nginx\ncurl http://localhost:8081", "Réparé : un port de ton ordinateur par conteneur.", curl=True)},
        {"consigne": "Docker refuse de lancer le serveur.",
         "code": "docker run -d --name web nginx -p 8080:80\ncurl http://localhost:8080",
         "exercice": ex("docker run -d --name web -p 8080:80 nginx\ncurl http://localhost:8080", "Réparé : les options de docker run se placent avant le nom de l'image.", curl=True)},
    ],
    ecrire={"consigne": "Lance un tableau de bord Metabase (image metabase/metabase, il écoute sur le port 3000) en arrière-plan, sous le nom tableau, joignable sur le port 3000 de ton ordinateur.\nTeste-le avec curl.",
            "indices": ["docker run -d --name tableau -p 3000:3000 metabase/metabase", "curl http://localhost:3000"],
            "exercice": ex("docker run -d --name tableau -p 3000:3000 metabase/metabase\ncurl http://localhost:3000", "C'est juste : un outil de tableaux de bord, sans rien installer.", curl=True)},
))
EXOS[431] = [
    {"titre": "Deux serveurs", "consigne": "Lance deux serveurs nginx : a sur le port 8081 de ton ordinateur, b sur le 8082. Teste les deux avec curl.",
     "indice": "-p 8081:80 et -p 8082:80 : le port du conteneur reste 80.", "code": None,
     "solution": "docker run -d --name a -p 8081:80 nginx\ndocker run -d --name b -p 8082:80 nginx\ncurl http://localhost:8081\ncurl http://localhost:8082",
     "pourquoi": "Deux conteneurs peuvent écouter sur le même port à l'intérieur : chacun est isolé. Ce sont les ports de ton ordinateur qui doivent être différents.",
     "exercice": ex("docker run -d --name a -p 8081:80 nginx\ndocker run -d --name b -p 8082:80 nginx\ncurl http://localhost:8081\ncurl http://localhost:8082", "Juste.", curl=True)},
    {"titre": "Jupyter sur un autre port", "consigne": "Le port 8888 de ton ordinateur est déjà pris par un autre programme. Lance jupyter/scipy-notebook sous le nom labo, joignable sur le port 9999 de ton ordinateur, puis teste-le.",
     "indice": "Seul le premier nombre change : -p 9999:8888.", "code": None,
     "solution": "docker run -d --name labo -p 9999:8888 jupyter/scipy-notebook\ncurl http://localhost:9999",
     "pourquoi": "Jupyter écoute toujours sur 8888 dans le conteneur ; c'est le port de ton ordinateur qu'on choisit.",
     "exercice": ex("docker run -d --name labo -p 9999:8888 jupyter/scipy-notebook\ncurl http://localhost:9999", "Juste.", curl=True)},
]

# ---------------------------------------------------------------- 432
L.append(lecon(
    id=432, numero=2, titre="Comment régler un conteneur sans refaire l'image ?", sujet="variables d'environnement : -e, ENV",
    docker={"fichiers": F_432},
    intro="Le même programme doit souvent tourner avec des réglages différents : un seuil d'alerte, le nom d'une base, un mot de passe. On ne refait pas l'image pour ça : on passe des variables d'environnement au lancement, avec -e. Le programme les lit avec os.environ.",
    deja="docker build et ENV (étape 3), docker run et exec (étape 2).",
    nouveau="Passer une variable avec -e, remplacer une valeur par défaut fixée par ENV, et régler une base PostgreSQL.",
    code='docker build -t alertes .\ndocker run --rm alertes\ndocker run --rm -e SEUIL=5 alertes\ndocker run -d --name base -e POSTGRES_PASSWORD=secret -e POSTGRES_DB=livraisons postgres:16\ndocker exec base psql -U postgres -c "SELECT 1 + 1 AS deux"',
    explications={
        "1": {"fr": "L'image alertes : alertes.py lit la variable SEUIL, et le Dockerfile fixe SEUIL=15 par défaut avec ENV.", "morceaux": [["ENV SEUIL=15", "la valeur par défaut, dans l'image"]], "sans": "il n'y a pas d'image alertes."},
        "2": {"fr": "Sans réglage : le seuil vaut 15, la valeur de l'image.", "morceaux": [["os.environ", "le dictionnaire des variables, côté Python"]], "sans": "tu ne vois pas la valeur par défaut."},
        "3": {"fr": "Même image, autre réglage : -e SEUIL=5 remplace la valeur par défaut, pour ce conteneur seulement.",
              "morceaux": [["-e SEUIL=5", "une variable d'environnement donnée au lancement"], ["à retenir", "-e gagne toujours contre ENV"]], "sans": "le seuil reste 15."},
        "4": {"fr": "PostgreSQL lit ses réglages dans des variables : le mot de passe du compte postgres et le nom d'une base à créer.",
              "morceaux": [["POSTGRES_PASSWORD", "obligatoire : sans lui, le conteneur s'arrête"], ["POSTGRES_DB", "crée une base de ce nom au premier démarrage"]], "sans": "pas de base de données."},
        "5": {"fr": "On pose une question à la base, depuis l'intérieur du conteneur, avec psql.", "morceaux": [["docker exec base psql", "le client de PostgreSQL, déjà dans l'image"], ["-c", "la requête à exécuter"]], "sans": "tu ne vérifies pas que la base répond."},
    },
    deviner=[
        {"avant": "Le Dockerfile contient ENV SEUIL=15.", "ligne": "docker run --rm -e SEUIL=5 alertes", "question": "Quel seuil le programme voit-il ?",
         "choix": [["15", "Non : -e remplace la valeur de l'image."], ["5", "Oui : -e gagne, pour ce conteneur seulement."], ["Une erreur", "Non : remplacer une variable est permis."]], "bon": 1},
        {"avant": "On lance PostgreSQL sans aucune variable.", "ligne": "docker run -d --name base postgres:16", "question": "Que devient le conteneur ?",
         "choix": [["Il tourne, sans mot de passe", "Non : l'image refuse de démarrer sans mot de passe."], ["Il s'arrête, code 1", "Oui : docker logs base explique qu'il faut POSTGRES_PASSWORD."], ["Il attend qu'on tape le mot de passe", "Non : un conteneur en arrière-plan ne demande rien."]], "bon": 1},
        {"avant": "On écrit le mot de passe dans le Dockerfile :", "ligne": "ENV POSTGRES_PASSWORD=secret", "question": "Quel est le problème ?",
         "choix": [["Aucun", "Non : il est gravé dans l'image."], ["N'importe qui ayant l'image peut le lire", "Oui : docker history ou docker inspect le montrent. Un secret se passe au lancement, jamais dans l'image."], ["Ça ne marche pas", "Si, ça marche : c'est bien le danger."]], "bon": 1},
    ],
    completer={"consigne": "Lance alertes avec un seuil de 20.", "code": "docker build -t alertes .\ndocker run --rm ___ ___=20 alertes",
               "trous": [{"ok": ["-e", "--env"], "indice": "Premier trou : l'option des variables."}, {"ok": ["SEUIL"], "indice": "Deuxième trou : le nom exact de la variable, en majuscules."}],
               "bravo": "C'est juste : Seuil 20 min : [25, 40]."},
    reparer=[
        {"consigne": "La base s'arrête juste après son lancement. Lis ses messages, puis corrige le lancement.",
         "code": "docker run -d --name base postgres:16\ndocker logs base",
         "exercice": ex("docker run -d --name base -e POSTGRES_PASSWORD=secret postgres:16\ndocker logs base", "Réparé : PostgreSQL a besoin d'un mot de passe.", valeurs=False)},
        {"consigne": "On veut un seuil de 5, mais le programme garde 15. Les noms de variables respectent les majuscules.",
         "code": "docker build -t alertes .\ndocker run --rm -e seuil=5 alertes",
         "exercice": ex("docker build -t alertes .\ndocker run --rm -e SEUIL=5 alertes", "Réparé : SEUIL et seuil sont deux variables différentes.", sortie=["Seuil 5 min"],
                        sortie_aide="Le programme affiche encore Seuil 15 : il lit SEUIL, en majuscules.")},
        {"consigne": "Docker refuse de lancer alertes.",
         "code": "docker build -t alertes .\ndocker run --rm alertes -e SEUIL=5",
         "exercice": ex("docker build -t alertes .\ndocker run --rm -e SEUIL=5 alertes", "Réparé : -e est une option de docker run, avant le nom de l'image.", sortie=["Seuil 5 min"])},
    ],
    ecrire={"consigne": "Construis l'image alertes et lance-la avec un seuil de 10, dans un conteneur qui disparaît.\nLance ensuite une base PostgreSQL 16 en arrière-plan, appelée stock, avec le mot de passe motdepasse et une base nommée livraisons.",
            "indices": ["docker run --rm -e SEUIL=10 alertes", "docker run -d --name stock -e POSTGRES_PASSWORD=motdepasse -e POSTGRES_DB=livraisons postgres:16"],
            "exercice": ex("docker build -t alertes .\ndocker run --rm -e SEUIL=10 alertes\ndocker run -d --name stock -e POSTGRES_PASSWORD=motdepasse -e POSTGRES_DB=livraisons postgres:16",
                           "C'est juste : deux programmes réglés au lancement.", sortie=["Seuil 10 min"])},
))
EXOS[432] = [
    {"titre": "Trois seuils", "consigne": "Construis alertes, puis lance-la trois fois, avec les seuils 0, 10 et 30, dans des conteneurs qui disparaissent.",
     "indice": "Trois docker run --rm -e SEUIL=… alertes", "code": None,
     "solution": "docker build -t alertes .\ndocker run --rm -e SEUIL=0 alertes\ndocker run --rm -e SEUIL=10 alertes\ndocker run --rm -e SEUIL=30 alertes",
     "pourquoi": "Une seule image, trois réglages : c'est tout l'intérêt des variables d'environnement.",
     "exercice": ex("docker build -t alertes .\ndocker run --rm -e SEUIL=0 alertes\ndocker run --rm -e SEUIL=10 alertes\ndocker run --rm -e SEUIL=30 alertes", "Juste.",
                    sortie=["Seuil 0 min", "Seuil 10 min", "Seuil 30 min"], sortie_aide="Il faut les trois résultats : seuils 0, 10 et 30.")},
    {"titre": "Voir les variables d'un conteneur", "consigne": "Lance en arrière-plan une base PostgreSQL 16 appelée base, avec le mot de passe secret.\nAffiche ensuite ses variables d'environnement avec docker exec base env.",
     "indice": "docker exec base env", "code": None,
     "solution": "docker run -d --name base -e POSTGRES_PASSWORD=secret postgres:16\ndocker exec base env",
     "pourquoi": "Toute personne qui peut lancer docker exec voit les variables, mot de passe compris : sur un serveur partagé, on utilise des secrets Docker ou un coffre-fort.",
     "exercice": ex("docker run -d --name base -e POSTGRES_PASSWORD=secret postgres:16\ndocker exec base env", "Juste : le mot de passe est visible en clair.", sortie=["POSTGRES_PASSWORD=secret"])},
]

# ---------------------------------------------------------------- 433
L.append(lecon(
    id=433, numero=3, titre="Comment garder les données quand le conteneur disparaît ?", sujet="volumes nommés : docker volume, -v",
    intro="Tout ce qu'un conteneur écrit disparaît avec lui, au docker rm. Pour une base de données, c'est inacceptable. Un volume est un espace de stockage géré par Docker, branché sur un dossier du conteneur : il survit au conteneur, et un nouveau conteneur peut le reprendre.",
    deja="Les variables de PostgreSQL et docker exec (leçon 432).",
    nouveau="Créer un volume, le brancher avec -v nom:/chemin, et retrouver les données après avoir supprimé le conteneur.",
    code=f'docker volume create donnees_pg\n{PG}\ndocker exec base psql -U postgres -c "CREATE TABLE retards (ville TEXT, minutes INT)"\ndocker exec base psql -U postgres -c "INSERT INTO retards VALUES (\'Reims\', 12), (\'Tagnon\', 4)"\ndocker rm -f base\n{PG.replace("--name base", "--name base2")}\ndocker exec base2 psql -U postgres -c "SELECT * FROM retards"',
    explications={
        "1": {"fr": "Un volume vide, nommé donnees_pg.", "morceaux": [["docker volume create", "crée un volume"]], "sans": "-v le créerait tout seul à la ligne suivante."},
        "2": {"fr": "La base range ses fichiers dans /var/lib/postgresql/data : on y branche le volume.",
              "morceaux": [["-v donnees_pg:/var/lib/postgresql/data", "volume : dossier dans le conteneur"], ["/var/lib/postgresql/data", "là où PostgreSQL écrit ses données"]], "sans": "les données restent dans le conteneur, et disparaîtront avec lui."},
        "3": {"fr": "Une table des retards.", "morceaux": [["CREATE TABLE", "crée une table vide"]], "sans": "il n'y a rien à garder."},
        "4": {"fr": "Deux lignes dans la table.", "morceaux": [["INSERT INTO", "ajoute des lignes"]], "sans": "la table reste vide."},
        "5": {"fr": "Le conteneur est supprimé. Le volume, lui, reste.", "morceaux": [["rm -f", "arrête et supprime"]], "sans": "on ne prouve rien."},
        "6": {"fr": "Un tout nouveau conteneur, branché sur le même volume : PostgreSQL y trouve une base existante et la reprend.", "morceaux": [["même -v", "c'est ce qui relie les deux conteneurs"]], "sans": "on n'a plus de base."},
        "7": {"fr": "Les deux lignes sont toujours là.", "morceaux": [["SELECT *", "toutes les lignes"]], "sans": "tu ne vérifies pas."},
    },
    deviner=[
        {"avant": "Une base tourne sans volume. On écrit des données, puis :", "ligne": "docker rm -f base", "question": "Que deviennent les données ?",
         "choix": [["Elles sont perdues", "Oui : sans volume, elles vivaient dans le conteneur."], ["Elles restent dans l'image", "Non : une image ne change jamais."], ["Docker les sauvegarde", "Non : Docker ne sauvegarde rien tout seul."]], "bon": 0},
        {"avant": "Avec un volume, on supprime le conteneur, puis le volume.", "ligne": "docker volume rm donnees_pg", "question": "Et ensuite ?",
         "choix": [["Les données sont encore dans l'image", "Non : elles n'y ont jamais été."], ["Les données sont perdues, pour de bon", "Oui : supprimer un volume est définitif."], ["Docker refuse toujours", "Non : il refuse seulement si un conteneur l'utilise encore."]], "bon": 1},
        {"avant": "Deux conteneurs démarrent l'un après l'autre avec :", "ligne": "-v donnees_pg:/var/lib/postgresql/data", "question": "Que partagent-ils ?",
         "choix": [["Rien", "Non : c'est le même volume."], ["Les mêmes fichiers de données", "Oui : le second retrouve ce que le premier a écrit."], ["La même image", "Pas forcément : le volume est indépendant de l'image."]], "bon": 1},
    ],
    completer={"consigne": "Lance une base qui garde ses données dans le volume donnees_pg.",
               "code": "docker run -d --name base -e POSTGRES_PASSWORD=secret ___ donnees_pg:___ postgres:16",
               "trous": [{"ok": ["-v", "--volume"], "indice": "Premier trou : l'option des volumes."}, {"ok": ["/var/lib/postgresql/data"], "indice": "Deuxième trou : le dossier où PostgreSQL écrit ses données."}],
               "bravo": "C'est juste."},
    reparer=[
        {"consigne": "Après la suppression du conteneur, la table a disparu. Ajoute un volume aux deux lancements.",
         "code": 'docker run -d --name base -e POSTGRES_PASSWORD=secret postgres:16\ndocker exec base psql -U postgres -c "CREATE TABLE t (x INT)"\ndocker rm -f base\ndocker run -d --name base -e POSTGRES_PASSWORD=secret postgres:16\ndocker exec base psql -U postgres -c "SELECT * FROM t"',
         "exercice": ex(f'{PG}\ndocker exec base psql -U postgres -c "CREATE TABLE t (x INT)"\ndocker rm -f base\n{PG}\ndocker exec base psql -U postgres -c "SELECT * FROM t"',
                        "Réparé : la table survit dans le volume.", sortie=["(0 rows)"], sortie_aide="La dernière requête doit retrouver la table t (0 ligne) : branche le même volume aux deux conteneurs.",
                        sans_sortie=["ERROR"], sans_sortie_aide="La table t n'existe plus dans le second conteneur : il faut le même volume, au même endroit.", valeurs=False)},
        {"consigne": "Docker refuse la suppression du volume.",
         "code": f"{PG}\ndocker volume rm donnees_pg",
         "exercice": ex(f"{PG}\ndocker rm -f base\ndocker volume rm donnees_pg", "Réparé : on supprime d'abord le conteneur qui utilise le volume.", volumes_attendus=True, valeurs=False)},
    ],
    ecrire={"consigne": "Lance une base PostgreSQL 16 appelée entrepot (mot de passe secret), avec ses données dans un volume nommé entrepot_pg.\nCrée une table stock (produit TEXT, quantite INT) et ajoute la ligne ('palettes', 40).\nSupprime le conteneur, relance-le avec le même volume sous le nom entrepot2, et affiche le contenu de stock.",
            "indices": ["-v entrepot_pg:/var/lib/postgresql/data", "docker exec entrepot psql -U postgres -c \"…\"", "docker rm -f entrepot, puis un nouveau docker run avec le même -v"],
            "exercice": ex('docker run -d --name entrepot -e POSTGRES_PASSWORD=secret -v entrepot_pg:/var/lib/postgresql/data postgres:16\ndocker exec entrepot psql -U postgres -c "CREATE TABLE stock (produit TEXT, quantite INT)"\ndocker exec entrepot psql -U postgres -c "INSERT INTO stock VALUES (\'palettes\', 40)"\ndocker rm -f entrepot\ndocker run -d --name entrepot2 -e POSTGRES_PASSWORD=secret -v entrepot_pg:/var/lib/postgresql/data postgres:16\ndocker exec entrepot2 psql -U postgres -c "SELECT * FROM stock"',
                           "C'est juste : les données ont survécu au conteneur.", sortie=["palettes"], sortie_aide="La dernière requête doit retrouver la ligne palettes.", valeurs=False)},
))
EXOS[433] = [
    {"titre": "Lister et nettoyer", "consigne": "Crée deux volumes, essai1 et essai2, affiche la liste des volumes, puis supprime essai1.",
     "indice": "docker volume create, docker volume ls, docker volume rm.", "code": None,
     "solution": "docker volume create essai1\ndocker volume create essai2\ndocker volume ls\ndocker volume rm essai1",
     "pourquoi": "Les volumes ne disparaissent jamais tout seuls : de temps en temps, docker volume ls permet de faire le ménage.",
     "exercice": ex("docker volume create essai1\ndocker volume create essai2\ndocker volume ls\ndocker volume rm essai1", "Juste.", volumes_attendus=True, sortie=["VOLUME NAME"])},
]

# ---------------------------------------------------------------- 434
L.append(lecon(
    id=434, numero=4, titre="Comment échanger des fichiers avec un conteneur ?", sujet="dossier monté : -v ./dossier:/chemin, docker exec",
    docker={"fichiers": F_434},
    intro="Un programme de data lit des fichiers et en écrit. Plutôt que de copier les données dans l'image, on monte un dossier de ton ordinateur dans le conteneur, avec -v ./dossier:/chemin : le conteneur lit tes données, et ce qu'il écrit apparaît chez toi. docker exec permet ensuite d'aller voir à l'intérieur.",
    deja="docker build (étape 3) et les volumes (leçon 433).",
    nouveau="Monter un dossier de ton ordinateur, récupérer un résultat écrit par le conteneur, et inspecter un conteneur qui tourne avec docker exec.",
    code="docker build -t export .\ndocker run --rm -v ./donnees:/app/donnees -v ./sorties:/app/sorties export\ncat sorties/resume.csv\ndocker run -d --name atelier -v ./donnees:/app/donnees export sleep infinity\ndocker exec atelier ls donnees\ndocker exec atelier pip list",
    explications={
        "1": {"fr": "L'image export contient pandas et export.py, mais pas les données : elles restent sur ton ordinateur.", "morceaux": [["sans COPY donnees/", "l'image ne contient aucune donnée"]], "sans": "il n'y a pas d'image export."},
        "2": {"fr": "Deux dossiers de ton ordinateur apparaissent dans le conteneur : donnees, à lire, et sorties, où le programme écrit son résumé.",
              "morceaux": [["-v ./donnees:/app/donnees", "ton dossier : son chemin dans le conteneur"], ["./", "le dossier où tu es ; le chemin doit commencer par ./ ou /"]], "sans": "pandas ne trouve pas donnees/livraisons.csv."},
        "3": {"fr": "Le fichier écrit par le conteneur est sur ton ordinateur : le conteneur a disparu (--rm), le résultat est resté.", "morceaux": [["cat", "affiche le fichier"]], "sans": "tu ne vérifies pas le résultat."},
        "4": {"fr": "Un conteneur qui reste allumé, sans rien faire : sleep infinity remplace la commande de l'image.", "morceaux": [["sleep infinity", "attend sans fin"]], "sans": "il n'y a pas de conteneur où entrer."},
        "5": {"fr": "docker exec lance une commande dans le conteneur qui tourne : ici, la liste des données qu'il voit.", "morceaux": [["docker exec atelier ls donnees", "ls, exécuté dans le conteneur"]], "sans": "tu ne vois pas ce que voit le conteneur."},
        "6": {"fr": "Les bibliothèques installées dans l'image, avec leurs versions exactes.", "morceaux": [["pip list", "très utile quand un programme marche chez toi et pas dans le conteneur"]], "sans": "tu ne vérifies pas les versions."},
    },
    deviner=[
        {"avant": "Le conteneur écrit sorties/resume.csv, dans un dossier monté avec -v ./sorties:/app/sorties.", "ligne": "docker run --rm -v ./sorties:/app/sorties export", "question": "Après la fin du conteneur, où est le fichier ?",
         "choix": [["Perdu avec le conteneur", "Non : il a été écrit dans ton dossier."], ["Dans ton dossier sorties", "Oui : un dossier monté est partagé dans les deux sens."], ["Dans l'image", "Non : une image ne change jamais."]], "bon": 1},
        {"avant": "Quelle différence entre ces deux -v ?", "ligne": "-v donnees_pg:/var/lib/postgresql/data\n-v ./donnees:/app/donnees", "question": "Qu'est-ce que le second ?",
         "choix": [["Un volume nommé", "Non : un chemin qui commence par ./ est un dossier de ton ordinateur."], ["Un dossier de ton ordinateur", "Oui : tu vois et modifies les fichiers directement. Le premier est un volume géré par Docker."], ["Une erreur", "Non : les deux formes sont valables."]], "bon": 1},
        {"avant": "atelier tourne.", "ligne": "docker exec atelier ls", "question": "Où s'exécute ls ?",
         "choix": [["Sur ton ordinateur", "Non : docker exec envoie la commande dans le conteneur."], ["Dans le conteneur atelier", "Oui : tu vois ses fichiers à lui."], ["Dans l'image", "Non : une image ne tourne pas."]], "bon": 1},
    ],
    completer={"consigne": "Lance l'export avec les deux dossiers montés.", "code": "docker build -t export .\ndocker run --rm ___ ./donnees:/app/donnees -v ./sorties:___ export",
               "trous": [{"ok": ["-v", "--volume"], "indice": "Premier trou : l'option qui monte un dossier."}, {"ok": ["/app/sorties"], "indice": "Deuxième trou : où le programme écrit, dans le conteneur (WORKDIR /app)."}],
               "bravo": "C'est juste : Résumé écrit dans sorties/resume.csv."},
    reparer=[
        {"consigne": "Le programme ne trouve pas ses données. Monte le dossier donnees de ton ordinateur.",
         "code": "docker build -t export .\ndocker run --rm -v ./sorties:/app/sorties export",
         "exercice": ex("docker build -t export .\ndocker run --rm -v ./donnees:/app/donnees -v ./sorties:/app/sorties export", "Réparé : l'image ne contient pas les données, il faut les monter.", sortie=["Résumé écrit"],
                        sortie_aide="Le programme s'arrête sur FileNotFoundError : donnees/livraisons.csv n'est pas dans le conteneur. Monte ton dossier donnees sur /app/donnees.")},
        {"consigne": "On veut vérifier les bibliothèques de l'image. Docker refuse d'entrer dans le conteneur.",
         "code": "docker build -t export .\ndocker run --name atelier export\ndocker exec atelier pip list",
         "exercice": ex("docker build -t export .\ndocker run -d --name atelier export sleep infinity\ndocker exec atelier pip list", "Réparé : on n'entre que dans un conteneur qui tourne ; sleep infinity le garde allumé.",
                        cmd=True, sortie=["pandas=="])},
    ],
    ecrire={"consigne": "Construis l'image export.\nLance-la dans un conteneur qui disparaît, avec ton dossier donnees monté sur /app/donnees et ton dossier sorties sur /app/sorties.\nAffiche ensuite le fichier sorties/resume.csv.",
            "indices": ["-v ./donnees:/app/donnees -v ./sorties:/app/sorties", "cat sorties/resume.csv"],
            "exercice": ex("docker build -t export .\ndocker run --rm -v ./donnees:/app/donnees -v ./sorties:/app/sorties export\ncat sorties/resume.csv", "C'est juste : le résultat est sorti du conteneur.",
                           dossier=["sorties/resume.csv"], sortie=["ville,retard"], sortie_aide="Termine par cat sorties/resume.csv.")},
))
EXOS[434] = [
    {"titre": "Voir ses fichiers depuis le conteneur", "consigne": "Construis export, lance-le en arrière-plan sous le nom atelier avec ton dossier donnees monté sur /app/donnees et la commande sleep infinity.\nAffiche ensuite, depuis le conteneur, le fichier donnees/livraisons.csv.",
     "indice": "docker exec atelier cat donnees/livraisons.csv", "code": None,
     "solution": "docker build -t export .\ndocker run -d --name atelier -v ./donnees:/app/donnees export sleep infinity\ndocker exec atelier cat donnees/livraisons.csv",
     "pourquoi": "Le conteneur voit exactement ton fichier : si tu le modifies sur ton ordinateur, le conteneur voit la modification aussitôt.",
     "exercice": ex("docker build -t export .\ndocker run -d --name atelier -v ./donnees:/app/donnees export sleep infinity\ndocker exec atelier cat donnees/livraisons.csv", "Juste.", sortie=["Reims,12"])},
]

PARCOURS = [
    {"id": 431, "titre": "Comment joindre un programme qui tourne dans un conteneur ?", "sujet": "ports : -p, curl"},
    {"id": 432, "titre": "Comment régler un conteneur sans refaire l'image ?", "sujet": "variables : -e, ENV"},
    {"id": 433, "titre": "Comment garder les données quand le conteneur disparaît ?", "sujet": "volumes : -v nom:/chemin"},
    {"id": 434, "titre": "Comment échanger des fichiers avec un conteneur ?", "sujet": "dossier monté, docker exec"},
]

if __name__ == "__main__":
    pb = verifier(L, EXOS)
    for p in pb:
        print("PROBLÈME", p)
    if pb:
        sys.exit(1)
    ecrire(L, EXOS, PARCOURS, ETAPE, TITRE, BUT, apres=424)
