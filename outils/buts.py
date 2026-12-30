"""« Le but » des leçons Docker et Git : la phrase, les étapes et la ligne qui fait chaque étape.

Lance : python outils/buts.py   →   écrit lecons/buts.json, après avoir vérifié chaque leçon
(la ligne existe, et l'étape est bien cochée quand on exécute le code de départ).

Une étape : texte (avec `code`), court (pour la petite bande au-dessus du dessin), ligne,
et au besoin une condition vraie à ce moment-là : port, curl, conteneur, image, volume, commits.
"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent


def E(ligne, texte, court, **cond):
    return {"ligne": ligne, "texte": texte, "court": court, **cond}


BUTS = {
    # ---------- Docker ----------
    411: ("Lancer un premier conteneur, puis voir ce qu'il laisse sur ta machine.",
          "Une image est un modèle figé ; un conteneur est une copie lancée de ce modèle. hello-world écrit un message puis s'arrête.",
          [E(1, "`docker run` télécharge l'image hello-world et lance un conteneur", "1er conteneur", image="hello-world"),
           E(2, "un deuxième conteneur, cette fois nommé `salut`", "salut", conteneur="salut"),
           E(3, "lister les images : le modèle n'est là qu'une fois", "images"),
           E(5, "`docker ps -a` montre aussi les conteneurs arrêtés", "arrêtés visibles")]),
    412: ("Garder un serveur web allumé en arrière-plan, l'arrêter puis le relancer.",
          "Avec `-d`, le conteneur tourne sans bloquer ton terminal. stop le met en pause, start le relance : rien n'est perdu.",
          [E(1, "`web` (nginx) démarre en arrière-plan", "web allumé", conteneur="web"),
           E(3, "l'arrêter avec `docker stop`", "arrêté"),
           E(6, "le relancer avec `docker start`", "relancé"),
           E(7, "vérifier qu'il tourne de nouveau", "vérifié")]),
    413: ("Faire le ménage : supprimer conteneurs et image pour laisser la machine propre.",
          "Un conteneur arrêté reste sur la machine tant qu'on ne le supprime pas. Une image ne part que si plus aucun conteneur ne l'utilise.",
          [E(2, "supprimer un conteneur arrêté avec `docker rm`", "rm"),
           E(4, "supprimer un conteneur en marche avec `rm -f`", "rm -f"),
           E(5, "`--rm` : le conteneur se supprime tout seul à la fin", "--rm"),
           E(7, "supprimer l'image avec `docker rmi`", "rmi")]),
    414: ("Lire les messages d'un conteneur pour savoir s'il a réussi ou planté.",
          "Un conteneur qui s'arrête garde ce qu'il a écrit. `docker logs` le relit, et le code de sortie dit si c'est un succès (0) ou un échec.",
          [E(1, "un calcul qui réussit", "calcul ok", conteneur="calcul"),
           E(2, "lire son résultat avec `docker logs`", "logs"),
           E(3, "un calcul qui plante (division par zéro)", "plantage", conteneur="panne"),
           E(5, "lire l'erreur pour comprendre", "erreur lue")]),
    421: ("Écrire la recette (le Dockerfile) d'une image qui lance retards.py.",
          "Chaque ligne du Dockerfile ajoute quelque chose à l'image. À la fin, l'image contient Python et ton script, prête à être lancée.",
          [E(1, "partir d'une image qui a déjà Python", "base Python"),
           E(2, "se placer dans le dossier `/app`", "/app"),
           E(3, "copier le script dans l'image", "script copié"),
           E(4, "dire quoi lancer au démarrage", "CMD")]),
    422: ("Une image qui installe ses bibliothèques, puis copie le code et les données.",
          "pip install tourne pendant la construction : l'image garde pandas & co, et chaque conteneur démarre prêt.",
          [E(3, "copier la liste des bibliothèques", "requirements"),
           E(4, "les installer dans l'image", "pip install"),
           E(6, "copier le code et les données", "code + données"),
           E(7, "dire quoi lancer au démarrage", "CMD")]),
    423: ("Voir que Docker réutilise (met en cache) les couches qui n'ont pas changé.",
          "Docker refait une couche seulement si elle, ou une couche avant elle, a changé. D'où l'ordre : ce qui change souvent va en dernier.",
          [E(1, "première construction : tout est fait", "1re construction"),
           E(2, "modifier le script", "script modifié"),
           E(3, "reconstruire : seules les couches après la copie du script sont refaites", "cache"),
           E(4, "lancer l'image", "lancée")]),
    424: ("Alléger l'image en laissant de côté les fichiers inutiles.",
          "`.dockerignore` liste ce que Docker ne doit pas envoyer dans la construction : environnement, données brutes, notebooks.",
          [E(1, "construire : l'image est lourde", "image lourde"),
           E(2, "écrire `.dockerignore`", ".dockerignore"),
           E(7, "reconstruire sans les fichiers inutiles", "reconstruite"),
           E(8, "comparer la taille", "taille")]),
    431: ("Ouvrir dans ton navigateur deux programmes qui tournent dans des conteneurs.",
          "Le conteneur est derrière le mur de ton ordinateur. `-p 8080:80` perce la porte 8080 dans le mur et la relie à la porte 80 du conteneur.",
          [E(1, "lancer `web` (nginx) et relier ta porte 8080 à sa porte 80", "web + porte 8080", port=8080),
           E(3, "frapper à la porte 8080 : la page du site revient", "page reçue", curl=True),
           E(4, "lancer `notebook` (Jupyter) et relier ta porte 8888 à la sienne", "notebook + porte 8888", port=8888),
           E(6, "frapper à la porte 8888 : Jupyter répond", "Jupyter répond", curl=True)]),
    432: ("Régler un conteneur avec des variables (-e), sans refaire l'image.",
          "La même image peut servir avec des réglages différents : `-e NOM=valeur` donne une variable d'environnement au programme.",
          [E(2, "lancer avec le seuil par défaut", "défaut"),
           E(3, "changer le seuil avec `-e SEUIL=5`", "-e SEUIL=5"),
           E(4, "une base Postgres réglée par ses variables", "Postgres", conteneur="base"),
           E(5, "lui poser une question avec `docker exec`", "exec")]),
    433: ("Garder une table même quand le conteneur de la base est supprimé.",
          "Un volume est un rangement à part, géré par Docker. Le conteneur peut disparaître : les données restent dans le volume.",
          [E(1, "créer le volume `donnees_pg`", "volume", volume="donnees_pg"),
           E(2, "lancer la base branchée sur ce volume", "base + volume", conteneur="base"),
           E(4, "créer et remplir la table", "table remplie"),
           E(5, "supprimer le conteneur", "supprimé"),
           E(7, "un nouveau conteneur sur le même volume retrouve la table", "table retrouvée")]),
    434: ("Faire entrer tes données dans un conteneur et récupérer ses résultats.",
          "`-v ./donnees:/app/donnees` partage un dossier de ton ordinateur avec le conteneur : ce que l'un écrit, l'autre le voit.",
          [E(2, "lancer avec tes dossiers `donnees` et `sorties` branchés", "dossiers branchés"),
           E(3, "lire le résultat sur ton ordinateur", "résultat lu"),
           E(4, "un conteneur `atelier` qui reste allumé", "atelier", conteneur="atelier"),
           E(5, "regarder ce qu'il voit dedans", "vu dedans")]),
    451: ("Décrire une base et un tableau de bord dans un fichier, puis tout lancer d'une commande.",
          "compose.yaml remplace une suite de docker run : chaque service devient un conteneur, sur un réseau commun.",
          [E(2, "le service `base` (Postgres)", "base", conteneur="base"),
           E(9, "le service `tableau` (Metabase) et sa porte 3000", "tableau", conteneur="tableau"),
           E(16, "un volume pour garder les données", "volume"),
           E(1, "tout lancer, puis ouvrir le tableau sur la porte 3000", "tableau ouvert", curl=True)]),
    452: ("Faire parler l'ETL avec la base, en l'appelant par son nom de service.",
          "Dans un projet Compose, les conteneurs partagent un réseau : l'ETL joint la base à l'adresse `db`, le nom de son service.",
          [E(2, "le service `db` (Postgres) et son volume", "db", conteneur="db"),
           E(10, "le service `etl`, construit depuis ton Dockerfile", "etl construit", conteneur="etl"),
           E(12, "lui donner l'adresse de la base : `DB_HOST: db`", "DB_HOST: db"),
           E(1, "lancer : l'ETL charge les données dans la base", "chargé")]),
    453: ("Arrêter, relancer et nettoyer un projet Compose, en sachant ce qui reste.",
          "stop met en pause. down supprime les conteneurs mais garde les volumes. down -v efface aussi les volumes, donc les données.",
          [E(1, "lancer le projet", "lancé"),
           E(3, "`stop` : en pause, rien n'est perdu", "stop"),
           E(5, "`down` : conteneurs supprimés, volume gardé", "down"),
           E(7, "relancer : la table est toujours là", "table gardée"),
           E(8, "`down -v` : tout est effacé, volume compris", "down -v")], 7),
    461: ("Une image légère et qui ne tourne pas en administrateur (root).",
          "Une image slim et sans cache pip pèse moins. Un utilisateur ordinaire limite les dégâts si le programme est attaqué.",
          [E(1, "partir d'une image slim", "slim"),
           E(4, "installer sans garder le cache", "sans cache"),
           E(6, "créer un utilisateur ordinaire", "utilisateur"),
           E(7, "passer à cet utilisateur", "USER"),
           E(8, "dire quoi lancer", "CMD")]),
    # ---------- Git ----------
    471: ("Transformer ton dossier en dépôt Git et voir ce que Git remarque.",
          "`git init` crée le dossier caché `.git` : c'est là que Git rangera toutes les versions.",
          [E(1, "vérifier que Git est installé", "version"),
           E(2, "`git init` : le dossier devient un dépôt", "git init"),
           E(4, "créer un premier fichier", "README"),
           E(5, "`git status` le voit : non suivi", "status")]),
    472: ("Enregistrer deux versions (deux commits) de ton projet.",
          "Un commit est une photo du projet. git add choisit ce qui part dans la photo, git commit la prend.",
          [E(2, "mettre README.md dans la zone d'attente", "add"),
           E(4, "premier commit", "1er commit", commits=1),
           E(6, "préparer le script d'analyse", "add analyse.py"),
           E(7, "deuxième commit", "2e commit", commits=2)]),
    473: ("Mettre une seule modification dans un commit, puis l'autre dans un second.",
          "Un commit = une idée. La zone d'attente permet de trier : on n'y met que ce qui va ensemble.",
          [E(2, "modifier deux fichiers", "2 modifs"),
           E(4, "ne préparer que `analyse.py`", "add analyse.py"),
           E(5, "un commit pour la lecture des données", "commit 1"),
           E(7, "`commit -am` pour le reste", "commit 2")]),
    474: ("Relire l'historique de plusieurs façons.",
          "git log raconte l'histoire du projet, du plus récent au plus ancien. On peut la résumer, la filtrer ou zoomer sur un commit.",
          [E(1, "l'historique complet", "log"),
           E(2, "une ligne par commit", "--oneline"),
           E(4, "le détail d'un commit précis", "show"),
           E(5, "l'historique d'un seul fichier", "un fichier")]),
    481: ("Voir exactement ce qui a changé avant d'enregistrer.",
          "git diff montre ce qui n'est pas encore prêt ; git diff --staged montre ce qui partira dans le prochain commit.",
          [E(1, "modifier le script", "modif"),
           E(2, "`git diff` : la modif pas encore préparée", "diff"),
           E(5, "`git diff --staged` : ce qui partira", "--staged"),
           E(6, "enregistrer", "commit")]),
    482: ("Annuler une modification ratée, et sortir un fichier de la zone d'attente.",
          "git restore remet un fichier comme au dernier commit. Avec --staged, il le retire seulement de la zone d'attente.",
          [E(1, "une mauvaise ligne dans le script", "erreur"),
           E(3, "`git restore` : retour à la dernière version", "restore"),
           E(6, "tout préparer avec `git add .`", "add ."),
           E(7, "retirer `brouillon.txt` de la zone d'attente", "--staged")]),
    483: ("Défaire un commit sans effacer l'histoire, puis corriger un message.",
          "git revert ajoute un commit qui fait l'inverse : l'historique reste vrai. --amend corrige le tout dernier commit.",
          [E(2, "`git revert` : un commit qui défait le dernier", "revert"),
           E(5, "un commit avec une faute dans le message", "faute"),
           E(6, "`--amend` corrige le message", "--amend"),
           E(7, "relire l'historique", "log")]),
    484: ("Empêcher Git de suivre les données, le cache et les secrets.",
          "Chaque ligne de .gitignore est un motif : les fichiers qui y correspondent deviennent invisibles pour Git.",
          [E(4, "des fichiers à ne pas partager (données, cache, `.env`)", "à cacher"),
           E(8, "écrire `.gitignore`", ".gitignore"),
           E(9, "`git status` ne les voit plus", "invisibles"),
           E(11, "enregistrer `.gitignore`", "commit")]),
    491: ("Essayer une idée sur une branche, sans toucher à main.",
          "Une branche est une ligne d'histoire à part. Ce qu'on y enregistre ne change pas main tant qu'on ne fusionne pas.",
          [E(2, "créer la branche `essai-mediane` et y aller", "branche"),
           E(4, "un commit sur la branche", "commit"),
           E(6, "revenir sur main", "main"),
           E(7, "main n'a pas la médiane", "main intact")]),
    492: ("Rapatrier la branche dans main, puis la supprimer.",
          "git merge réunit deux histoires dans un commit de fusion. La branche n'est plus utile ensuite.",
          [E(2, "un commit sur main pendant ce temps", "commit main"),
           E(3, "fusionner `essai-mediane` dans main", "merge"),
           E(4, "voir les deux lignes se rejoindre", "graphe"),
           E(5, "supprimer la branche", "branche supprimée")]),
    493: ("Régler un conflit de fusion à la main.",
          "Quand deux branches changent la même ligne, Git ne choisit pas : il écrit les deux versions et te laisse trancher.",
          [E(1, "fusionner : conflit", "conflit"),
           E(3, "lire les marques <<<<<<< et >>>>>>>", "marques"),
           E(4, "réécrire le fichier avec la bonne version", "réécrit"),
           E(11, "terminer la fusion", "fusion finie")]),
    494: ("Partager le dépôt sur GitHub et récupérer le travail d'une collègue.",
          "GitHub garde une copie du dépôt. push envoie tes commits, clone fait une copie, pull récupère ceux des autres.",
          [E(2, "envoyer le dépôt (`push`)", "push"),
           E(4, "la collègue le copie (`clone`)", "clone"),
           E(8, "elle envoie son commit", "son push"),
           E(10, "tu le récupères (`pull`)", "pull")]),
}


# Les projets : pas de code de départ. Les étapes se cochent quand une mission est réussie (exo = son numéro),
# ou quand le code de l'élève produit le bon état (conteneur, volume, sortie). Le schéma vient de la solution de référence.
PROJETS = {
    441: ("Mettre ton modèle en service : une API dans un conteneur, qui répond depuis ton ordinateur.",
          "Le modèle est entraîné une fois et enregistré. L'API le charge et répond. Docker emballe le tout, et la porte 8000 du mur mène à l'API.",
          [E(None, "entraîner le modèle et l'enregistrer (`modele.joblib`)", "modèle", exo=0),
           E(None, "écrire l'API qui le charge et répond à `/prevoir`", "API", exo=1),
           E(None, "écrire le Dockerfile de l'API", "Dockerfile", exo=2),
           E(None, "construire, lancer avec `-p 8000:8000`, tester avec curl", "en service", exo=3),
           E(None, "réparer la version d'un collègue", "réparé", exo=4)],
          {"partie": "exos", "numero": 3}),
    462: ("Un pipeline qui remplit la base d'une seule commande : docker compose up.",
          "Deux services sur le même réseau : la base `db`, et `etl` qui lit tes données et les charge dans la base en l'appelant par son nom.",
          [E(None, "le service `db` (Postgres) qui tourne", "db", conteneur="db"),
           E(None, "le service `etl`, construit depuis le dossier", "etl", conteneur="etl"),
           E(None, "un volume pour garder les données de la base", "volume", volume="projet_pg"),
           E(None, "la table `retards_par_ville` est remplie", "table remplie", sortie="Tagnon")],
          {"partie": "ecrire", "numero": 0}),
}


def lecon(n):
    for nom in (f"lecon_{n:02d}.json", f"lecon_{n}.json"):
        p = ICI / "lecons" / nom
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    raise SystemExit(f"leçon {n} introuvable")


def main(verifier=True):
    sortie = {}
    for n, b in BUTS.items():
        phrase, expl, etapes = b[:3]
        L = lecon(n)
        lignes = L["code"].split("\n")
        for e in etapes:
            assert 1 <= e["ligne"] <= len(lignes) and lignes[e["ligne"] - 1].strip(), (n, e)
        d = {"phrase": phrase, "explication": expl, "etapes": etapes}
        if len(b) > 3:
            d["schema_ligne"] = b[3]
        sortie[str(n)] = d
    for n, (phrase, expl, etapes, schema) in PROJETS.items():
        L = lecon(n)
        assert L.get("type") == "projet", n
        sortie[str(n)] = {"phrase": phrase, "explication": expl, "etapes": [{k: v for k, v in e.items() if v is not None} for e in etapes], "schema": schema}
    (ICI / "lecons" / "buts.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(sortie), "buts écrits")


if __name__ == "__main__":
    main()
