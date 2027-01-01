"""Docker, étape 1 : image et conteneur (leçons 411 à 414).
Pour régénérer et vérifier : python3 outils/docker/lecons_etape1.py"""
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ICI))
import moteur_docker as md

MODULE, ETAPE, ETAPE_TITRE = "Outils", 4, "Docker : image et conteneur"
BUT = "Objectif : lancer, suivre et supprimer des conteneurs, et lire pourquoi l'un d'eux s'arrête."


def lecon(**k):
    return {"id": k["id"], "module": MODULE, "etape": ETAPE, "langage": "docker", "attente": "Docker répond…", **k}


def ex(solution, bravo, **k):
    return {"docker": True, "solution": solution, "bravo": bravo, **k}


L = []

# ---------------------------------------------------------------- 411
L.append(lecon(
    id=411, numero=1, titre="À quoi sert Docker ?", sujet="image, conteneur, docker run, docker ps",
    intro="Un programme de data a besoin de beaucoup de choses pour tourner : la bonne version de Python, les bonnes bibliothèques, parfois Java ou une base de données. Docker range tout ça dans une image, un modèle figé qui marche pareil sur tous les ordinateurs. Quand on lance une image, on obtient un conteneur : une copie qui tourne, isolée du reste.",
    deja="Rien. On va taper des commandes dans un terminal : chaque ligne est une commande.",
    nouveau="La différence entre une image et un conteneur, docker run, docker images, docker ps et docker ps -a.",
    code="docker run hello-world\ndocker run --name salut hello-world\ndocker images\ndocker ps\ndocker ps -a",
    explications={
        "1": {"fr": "Docker cherche l'image hello-world sur l'ordinateur, ne la trouve pas, la télécharge, crée un conteneur et lance son programme. Le programme affiche un message, puis s'arrête.",
              "morceaux": [["docker run", "crée un conteneur à partir d'une image, et lance son programme"], ["hello-world", "le nom de l'image : un tout petit programme de test"]],
              "sans": "il n'y a aucun conteneur, et l'image n'est pas téléchargée."},
        "2": {"fr": "Une deuxième fois, avec un nom choisi. L'image est déjà là : pas de téléchargement. Mais c'est un nouveau conteneur.",
              "morceaux": [["--name salut", "le nom du conteneur ; sans lui, Docker en invente un"], ["à savoir", "chaque docker run crée un nouveau conteneur"]],
              "sans": "il n'y a qu'un seul conteneur, avec un nom inventé."},
        "3": {"fr": "La liste des images rangées sur l'ordinateur : une seule, hello-world, même si deux conteneurs en sont faits.",
              "morceaux": [["docker images", "les modèles téléchargés"], ["SIZE", "la place prise sur le disque"]],
              "sans": "on ne voit pas quelles images on a."},
        "4": {"fr": "La liste des conteneurs en marche : elle est vide. Le programme de hello-world a fini son travail, donc ses conteneurs se sont arrêtés.",
              "morceaux": [["docker ps", "les conteneurs en marche, seulement"], ["à retenir", "un conteneur vit tant que son programme tourne"]],
              "sans": "on ne vérifie pas ce qui tourne."},
        "5": {"fr": "Avec -a, la liste montre aussi les conteneurs arrêtés : les deux sont là, Exited (0). Le 0 veut dire que tout s'est bien passé.",
              "morceaux": [["-a", "all : tous, même arrêtés"], ["Exited (0)", "arrêté normalement ; un autre nombre veut dire une erreur"]],
              "sans": "on croit qu'il n'y a aucun conteneur, alors que deux attendent, arrêtés."},
    },
    deviner=[
        {"avant": "Une image, c'est un modèle figé. Un conteneur, c'est une copie qui tourne.", "ligne": "image et conteneur",
         "question": "À quoi ça ressemble le plus ?",
         "choix": [["Une recette et un plat", "Oui : avec une recette, on fait autant de plats qu'on veut, et la recette ne change jamais."],
                   ["Deux mots pour la même chose", "Non : une seule image peut donner plusieurs conteneurs."],
                   ["Un plat et sa recette", "Non : c'est l'inverse, l'image vient d'abord."]], "bon": 0},
        {"avant": "On lance deux fois la même commande.", "ligne": "docker run hello-world\ndocker run hello-world",
         "question": "Combien de conteneurs existent ensuite ?",
         "choix": [["1", "Non : docker run ne réutilise jamais un conteneur, il en crée un nouveau."], ["2", "Oui : un par docker run. On les voit avec docker ps -a."], ["0", "Non : ils sont arrêtés, mais toujours là."]], "bon": 1},
        {"avant": "Même chose : deux fois docker run hello-world.", "ligne": "docker run hello-world\ndocker run hello-world",
         "question": "Combien de fois l'image est-elle téléchargée ?",
         "choix": [["Une fois", "Oui : la deuxième fois, elle est déjà sur l'ordinateur."], ["Deux fois", "Non : Docker garde les images téléchargées."], ["Jamais", "Non : la première fois, elle n'est pas là."]], "bon": 0},
        {"avant": "Juste après docker run hello-world.", "ligne": "docker ps",
         "question": "Pourquoi la liste est-elle vide ?",
         "choix": [["Le conteneur a été supprimé", "Non : docker ps -a le montre encore."], ["Son programme est fini, donc il est arrêté", "Oui : docker ps ne montre que ce qui tourne."], ["Docker a planté", "Non : Exited (0) veut dire que tout s'est bien passé."]], "bon": 1},
    ],
    completer={"consigne": "Lancer hello-world dans un conteneur nommé test, puis afficher les images et tous les conteneurs, même arrêtés.",
               "code": "docker ___ --name test hello-world\ndocker ___\ndocker ps ___",
               "trous": [{"ok": ["run"], "indice": "Premier trou : la commande qui crée et lance un conteneur."},
                         {"ok": ["images"], "indice": "Deuxième trou : la liste des modèles téléchargés."},
                         {"ok": ["-a", "--all"], "indice": "Troisième trou : l'option qui montre aussi les conteneurs arrêtés."}],
               "bravo": "C'est juste : test est là, Exited (0)."},
    reparer=[
        {"consigne": "On veut vérifier que le conteneur de hello-world existe toujours. La liste reste vide.",
         "code": "docker run hello-world\ndocker ps",
         "exercice": ex("docker run hello-world\ndocker ps -a", "Réparé : docker ps ne montre que ce qui tourne ; -a montre tout.",
                        sortie=["Exited (0)"], sortie_aide="La liste ne montre pas le conteneur arrêté. Quelle option montre tous les conteneurs ?")},
        {"consigne": "Docker refuse de lancer cette image. Lire l'erreur.",
         "code": "docker run helloworld",
         "exercice": ex("docker run hello-world", "Réparé : un nom d'image s'écrit exactement, tiret compris.")},
        {"consigne": "On veut un conteneur appelé test. Docker refuse.",
         "code": "docker run hello-world --name test",
         "exercice": ex("docker run --name test hello-world", "Réparé : les options de docker run se placent avant le nom de l'image.")},
    ],
    ecrire={"consigne": "Lancer hello-world dans un conteneur appelé premier.\nAfficher ensuite la liste de tous les conteneurs, même arrêtés, pour vérifier qu'il est bien là.",
            "indices": ["docker run --name premier hello-world", "La liste de tous les conteneurs : docker ps avec une option."],
            "exercice": ex("docker run --name premier hello-world\ndocker ps -a", "C'est juste. On vient de lancer le premier conteneur nommé.",
                           sortie=["premier"], sortie_aide="Terminer par la commande qui montre tous les conteneurs, même arrêtés.")},
))
EXOS = {411: [
    {"titre": "Deux conteneurs, une image", "consigne": "Lancer deux conteneurs à partir de hello-world, appelés un et deux.\nAfficher ensuite les images, puis tous les conteneurs.",
     "indice": "Deux docker run avec --name, puis docker images et docker ps -a.",
     "solution": "docker run --name un hello-world\ndocker run --name deux hello-world\ndocker images\ndocker ps -a",
     "pourquoi": "Une seule image dans docker images, mais deux conteneurs dans docker ps -a : un modèle, deux copies.",
     "exercice": ex("docker run --name un hello-world\ndocker run --name deux hello-world\ndocker images\ndocker ps -a", "Juste : une image, deux conteneurs.",
                    sortie=["REPOSITORY", "deux"], sortie_aide="Afficher les images, puis tous les conteneurs.")},
    {"titre": "Télécharger sans lancer", "consigne": "Télécharge l'image python:3.12-slim sans lancer de conteneur, puis affiche les images.",
     "indice": "La commande qui télécharge une image : docker pull.",
     "solution": "docker pull python:3.12-slim\ndocker images",
     "pourquoi": "docker pull prépare l'image à l'avance. docker run le fait aussi tout seul si l'image manque.",
     "exercice": ex("docker pull python:3.12-slim\ndocker images", "Juste : l'image est là, aucun conteneur n'a été créé.", images=True,
                    sortie=["REPOSITORY"], sortie_aide="Terminer en affichant les images.")},
    {"titre": "La version de Python", "consigne": "Avec l'image python:3.12-slim, lance un conteneur appelé version qui affiche la version de Python.\nUn outil en plus : ce qui est écrit après le nom de l'image est la commande lancée dans le conteneur. Ici : python --version.",
     "indice": "docker run --name version python:3.12-slim python --version",
     "solution": "docker run --name version python:3.12-slim python --version",
     "pourquoi": "Le conteneur lance python --version, affiche Python 3.12.8, et s'arrête : son travail est fini.",
     "exercice": ex("docker run --name version python:3.12-slim python --version", "Juste : Python 3.12, sans rien installer sur l'ordinateur.")},
]}

# ---------------------------------------------------------------- 412
L.append(lecon(
    id=412, numero=2, titre="Comment lancer un programme qui tourne en continu ?", sujet="docker run -d, docker stop, docker start",
    intro="hello-world fait son travail et s'arrête. Mais une base de données, un tableau de bord ou une API doivent tourner en continu. On les lance en arrière-plan, puis on les arrête et on les relance à la demande. Ici, on prend nginx, un petit serveur web.",
    deja="Image et conteneur, docker run, docker ps et ps -a (leçon 411).",
    nouveau="Lancer en arrière-plan avec -d, arrêter avec docker stop, relancer avec docker start, et la différence entre arrêté et supprimé.",
    code="docker run -d --name web nginx\ndocker ps\ndocker stop web\ndocker ps\ndocker ps -a\ndocker start web\ndocker ps",
    explications={
        "1": {"fr": "Docker télécharge nginx et lance le conteneur web en arrière-plan. Il n'affiche que son identifiant, et le terminal reste libre.",
              "morceaux": [["-d", "detach : en arrière-plan"], ["--name web", "le nom qu'on utilisera pour stop et start"]],
              "sans": "le terminal resterait accroché au serveur : impossible de taper la commande suivante."},
        "2": {"fr": "web est dans la liste : Up, il tourne.", "morceaux": [["STATUS Up", "en marche depuis tant de secondes"]], "sans": "on ne vérifie pas qu'il tourne."},
        "3": {"fr": "Docker demande au serveur de s'arrêter proprement.", "morceaux": [["docker stop", "arrêter, sans supprimer"], ["web", "le nom du conteneur, pas celui de l'image"]],
              "sans": "le serveur continue de tourner."},
        "4": {"fr": "La liste des conteneurs en marche est vide.", "morceaux": [["docker ps", "seulement ce qui tourne"]], "sans": "on ne voit pas qu'il s'est arrêté."},
        "5": {"fr": "Avec -a, web est toujours là, arrêté : Exited (0). Arrêté ne veut pas dire supprimé.", "morceaux": [["arrêté", "le conteneur garde ses réglages et ses fichiers"]],
              "sans": "on pourrait croire qu'il a disparu."},
        "6": {"fr": "web repart, avec les mêmes réglages. Aucun nouveau conteneur n'est créé.", "morceaux": [["docker start", "relance un conteneur qui existe déjà"]],
              "sans": "web reste arrêté."},
        "7": {"fr": "web tourne de nouveau.", "morceaux": [["Up", "en marche"]], "sans": "on ne vérifie pas qu'il est reparti."},
    },
    deviner=[
        {"avant": "Sans l'option -d.", "ligne": "docker run --name web nginx", "question": "Que se passe-t-il dans le terminal ?",
         "choix": [["Il reste accroché au serveur", "Oui : il affiche les messages de nginx et n'accepte plus de commande. Ctrl+C arrête le serveur."],
                   ["Rien, le serveur ne démarre pas", "Non : il démarre, mais au premier plan."], ["Le serveur s'arrête aussitôt", "Non : nginx tourne tant qu'on ne l'arrête pas."]], "bon": 0},
        {"avant": "web tourne. On l'arrête, puis on veut le relancer.", "ligne": "docker stop web\ndocker run -d --name web nginx", "question": "Que répond Docker ?",
         "choix": [["Il relance web", "Non : docker run crée toujours un nouveau conteneur."], ["Une erreur : le nom web est déjà pris", "Oui : web existe encore, arrêté. Pour le relancer : docker start web."],
                   ["Il crée web2", "Non : Docker ne renomme jamais tout seul."]], "bon": 1},
        {"avant": "Le conteneur s'appelle web, l'image s'appelle nginx.", "ligne": "docker stop nginx", "question": "Que se passe-t-il ?",
         "choix": [["web s'arrête", "Non : docker stop attend le nom d'un conteneur."], ["Une erreur : aucun conteneur ne s'appelle nginx", "Oui : nginx est le nom de l'image. C'est une confusion très fréquente."],
                   ["Tous les conteneurs nginx s'arrêtent", "Non : stop ne fonctionne pas par image."]], "bon": 1},
    ],
    completer={"consigne": "Lancer nginx en arrière-plan dans un conteneur appelé web, l'arrêter, puis le relancer.",
               "code": "docker run ___ --name web nginx\ndocker ___ web\ndocker ___ web",
               "trous": [{"ok": ["-d", "--detach"], "indice": "Premier trou : l'option pour l'arrière-plan."},
                         {"ok": ["stop"], "indice": "Deuxième trou : arrêter."}, {"ok": ["start", "restart"], "indice": "Troisième trou : relancer un conteneur qui existe déjà."}],
               "bravo": "C'est juste : web tourne de nouveau, sans nouveau conteneur."},
    reparer=[
        {"consigne": "On veut relancer le serveur arrêté. Docker refuse.",
         "code": "docker run -d --name web nginx\ndocker stop web\ndocker run -d --name web nginx",
         "exercice": ex("docker run -d --name web nginx\ndocker stop web\ndocker start web", "Réparé : un conteneur arrêté se relance avec docker start.")},
        {"consigne": "Le serveur doit tourner en arrière-plan, pour qu'on puisse continuer à taper des commandes. Ce n'est pas le cas.",
         "code": "docker run --name web nginx",
         "exercice": ex("docker run -d --name web nginx", "Réparé : -d lance en arrière-plan.")},
        {"consigne": "On veut arrêter le serveur. Docker ne trouve pas le conteneur.",
         "code": "docker run -d --name web nginx\ndocker stop nginx",
         "exercice": ex("docker run -d --name web nginx\ndocker stop web", "Réparé : stop, start et rm attendent le nom du conteneur, pas celui de l'image.")},
    ],
    ecrire={"consigne": "Lancer nginx en arrière-plan dans un conteneur appelé site.\nL'arrêter, puis vérifier avec la liste de tous les conteneurs qu'il est bien arrêté.",
            "indices": ["docker run -d --name site nginx", "docker stop site", "docker ps -a"],
            "exercice": ex("docker run -d --name site nginx\ndocker stop site\ndocker ps -a", "C'est juste : site est arrêté, mais toujours là.",
                           sortie=["Exited (0)"], sortie_aide="Terminer par la liste de tous les conteneurs, même arrêtés.")},
))
EXOS[412] = [
    {"titre": "Deux serveurs", "consigne": "Lancer deux serveurs nginx en arrière-plan, appelés a et b.\nArrêter seulement a, puis afficher les conteneurs en marche.",
     "indice": "docker stop a, puis docker ps.",
     "solution": "docker run -d --name a nginx\ndocker run -d --name b nginx\ndocker stop a\ndocker ps",
     "pourquoi": "Deux conteneurs de la même image sont indépendants : arrêter l'un ne touche pas l'autre.",
     "exercice": ex("docker run -d --name a nginx\ndocker run -d --name b nginx\ndocker stop a\ndocker ps", "Juste : b tourne toujours.", sortie=["CONTAINER ID"], sortie_aide="Terminer par la liste des conteneurs en marche.")},
    {"titre": "Redémarrer", "consigne": "Lancer nginx en arrière-plan dans un conteneur appelé web, puis redémarre-le en une seule commande.",
     "indice": "docker restart = stop puis start.",
     "solution": "docker run -d --name web nginx\ndocker restart web",
     "pourquoi": "docker restart sert après un changement de configuration : le programme relit ses réglages en démarrant.",
     "exercice": ex("docker run -d --name web nginx\ndocker restart web", "Juste.", requis=[[r"docker restart web", "Utiliser une seule commande : docker restart."]])},
    {"titre": "Un programme qui attend", "consigne": "Avec python:3.12-slim, lance en arrière-plan un conteneur appelé veille qui exécute sleep infinity (il attend, sans fin).\nAfficher ensuite les conteneurs en marche.",
     "indice": "La commande se place après le nom de l'image : … python:3.12-slim sleep infinity",
     "solution": "docker run -d --name veille python:3.12-slim sleep infinity\ndocker ps",
     "pourquoi": "Un conteneur Python s'arrête dès que son programme est fini. sleep infinity le garde en vie : pratique pour entrer dedans avec docker exec.",
     "exercice": ex("docker run -d --name veille python:3.12-slim sleep infinity\ndocker ps", "Juste : veille tourne tant qu'on ne l'arrête pas.", sortie=["veille"], sortie_aide="Terminer par docker ps.")},
]

# ---------------------------------------------------------------- 413
L.append(lecon(
    id=413, numero=3, titre="Comment faire le ménage ?", sujet="docker rm, docker rm -f, docker rmi, --rm",
    intro="Chaque docker run crée un conteneur, qui reste là même arrêté. Au bout d'une journée d'essais, il y en a des dizaines, et les images prennent des gigaoctets. Il faut savoir supprimer, dans le bon ordre.",
    deja="docker run, -d, stop, start, ps -a (leçons 411 et 412).",
    nouveau="Supprimer un conteneur, forcer sa suppression, supprimer une image, et faire disparaître un conteneur tout seul avec --rm.",
    code="docker run --name essai hello-world\ndocker rm essai\ndocker run -d --name web nginx\ndocker rm -f web\ndocker run --rm hello-world\ndocker ps -a\ndocker rmi hello-world\ndocker images",
    explications={
        "1": {"fr": "Un conteneur de test, qui s'arrête aussitôt.", "morceaux": [["essai", "il reste là, arrêté"]], "sans": "il n'y a rien à supprimer."},
        "2": {"fr": "essai est supprimé. L'image hello-world, elle, reste.", "morceaux": [["docker rm", "supprime un conteneur arrêté"], ["à savoir", "ce qui avait été écrit dans le conteneur disparaît"]],
              "sans": "essai reste dans docker ps -a."},
        "3": {"fr": "Un serveur nginx qui tourne.", "morceaux": [["-d", "en arrière-plan"]], "sans": "il n'y a rien à forcer."},
        "4": {"fr": "-f arrête puis supprime web, en une seule commande.", "morceaux": [["-f", "force : arrêter d'abord le conteneur"]],
              "sans": "web continue de tourner."},
        "5": {"fr": "--rm supprime le conteneur dès qu'il s'arrête : rien ne reste.", "morceaux": [["--rm", "parfait pour un calcul qu'on lance une fois"]],
              "sans": "un conteneur de plus attendrait, arrêté."},
        "6": {"fr": "La liste de tous les conteneurs est vide.", "morceaux": [["docker ps -a", "tous, même arrêtés"]], "sans": "on ne vérifie pas que le ménage est fait."},
        "7": {"fr": "L'image hello-world est supprimée du disque. C'est possible parce qu'aucun conteneur n'en est fait.", "morceaux": [["docker rmi", "remove image"]],
              "sans": "l'image reste sur le disque."},
        "8": {"fr": "Il ne reste que nginx.", "morceaux": [["docker images", "les images restantes"]], "sans": "on ne vérifie pas."},
    },
    deviner=[
        {"avant": "web tourne.", "ligne": "docker rm web", "question": "Que répond Docker ?",
         "choix": [["Il supprime web", "Non : Docker protège un conteneur en marche."], ["Une erreur : il faut l'arrêter d'abord", "Oui : docker stop web puis docker rm web, ou docker rm -f web."],
                   ["Il l'arrête sans le supprimer", "Non : rm ne s'arrête pas à moitié."]], "bon": 1},
        {"avant": "Un conteneur arrêté est fait à partir de nginx.", "ligne": "docker rmi nginx", "question": "Que se passe-t-il ?",
         "choix": [["L'image est supprimée", "Non : même arrêté, le conteneur a besoin de son image."], ["Une erreur : un conteneur utilise l'image", "Oui : on supprime d'abord le conteneur, puis l'image."],
                   ["Le conteneur et l'image sont supprimés", "Non : Docker ne supprime jamais un conteneur sans qu'on le demande."]], "bon": 1},
        {"avant": "On supprime le conteneur web avec docker rm.", "ligne": "docker rm web", "question": "Et l'image nginx ?",
         "choix": [["Elle est supprimée aussi", "Non : l'image est le modèle, elle reste."], ["Elle reste", "Oui : un prochain docker run partira d'elle, sans téléchargement."], ["Elle est abîmée", "Non : une image ne change jamais."]], "bon": 1},
    ],
    completer={"consigne": "Supprimer le serveur web qui tourne en une seule commande, supprime l'image nginx, puis lance hello-world sans laisser de conteneur derrière.",
               "code": "docker run -d --name web nginx\ndocker ___ ___ web\ndocker ___ nginx\ndocker run ___ hello-world",
               "trous": [{"ok": ["rm"], "indice": "Premier trou : supprimer un conteneur."}, {"ok": ["-f", "--force"], "indice": "Deuxième trou : forcer, car web tourne."},
                         {"ok": ["rmi"], "indice": "Troisième trou : supprimer une image."}, {"ok": ["--rm"], "indice": "Quatrième trou : supprimer le conteneur dès qu'il s'arrête."}],
               "bravo": "C'est juste : plus de conteneur, plus de nginx."},
    reparer=[
        {"consigne": "On veut supprimer le serveur web. Docker refuse.",
         "code": "docker run -d --name web nginx\ndocker rm web",
         "exercice": ex("docker run -d --name web nginx\ndocker rm -f web", "Réparé : un conteneur en marche se supprime avec -f, ou après docker stop.")},
        {"consigne": "On veut supprimer l'image hello-world. Docker refuse.",
         "code": "docker run --name essai hello-world\ndocker rmi hello-world",
         "exercice": ex("docker run --name essai hello-world\ndocker rm essai\ndocker rmi hello-world", "Réparé : d'abord le conteneur, ensuite l'image.", images=True)},
        {"consigne": "Ce calcul laisse un conteneur arrêté derrière lui. On veut qu'il disparaisse tout seul.",
         "code": "docker run python:3.12-slim python -c \"print(2 + 2)\"\ndocker ps -a",
         "exercice": ex("docker run --rm python:3.12-slim python -c \"print(2 + 2)\"\ndocker ps -a", "Réparé : --rm supprime le conteneur dès que son calcul est fini.",
                        requis=[[r"--rm", "Il reste un conteneur arrêté. Quelle option le supprime dès qu'il s'arrête ?"]])},
    ],
    ecrire={"consigne": "Lancer nginx en arrière-plan dans un conteneur appelé web.\nLe supprimer en une seule commande, sans l'arrêter avant.\nSupprimer ensuite l'image nginx, et afficher les images pour vérifier.",
            "indices": ["docker run -d --name web nginx", "docker rm -f web", "docker rmi nginx, puis docker images"],
            "exercice": ex("docker run -d --name web nginx\ndocker rm -f web\ndocker rmi nginx\ndocker images", "C'est juste : la machine est propre.", images=True,
                           interdits=[[r"docker stop", "Le supprimer en une seule commande, sans docker stop : une option de docker rm le permet."]],
                           sortie=["REPOSITORY"], sortie_aide="Terminer en affichant les images.")},
))
EXOS[413] = [
    {"titre": "Supprimer plusieurs conteneurs", "consigne": "Lancer trois conteneurs hello-world appelés a, b et c, puis les supprimer en une seule commande.",
     "indice": "docker rm accepte plusieurs noms à la suite.",
     "solution": "docker run --name a hello-world\ndocker run --name b hello-world\ndocker run --name c hello-world\ndocker rm a b c",
     "pourquoi": "docker rm a b c supprime les trois. Dans un vrai terminal, docker container prune supprime tous les conteneurs arrêtés d'un coup.",
     "exercice": ex("docker run --name a hello-world\ndocker run --name b hello-world\ndocker run --name c hello-world\ndocker rm a b c", "Juste.",
                    requis=[[r"docker rm (\S+ ){2}\S+", "Les supprimer en une seule commande : docker rm suivi des trois noms."]])},
    {"titre": "Arrêter puis supprimer", "consigne": "Lancer nginx en arrière-plan dans un conteneur appelé web.\nL'arrêter, puis le supprimer, en deux commandes (sans -f).",
     "indice": "docker stop web, puis docker rm web.",
     "solution": "docker run -d --name web nginx\ndocker stop web\ndocker rm web",
     "pourquoi": "stop laisse au programme le temps de finir proprement (10 secondes). rm -f coupe plus brutalement.",
     "exercice": ex("docker run -d --name web nginx\ndocker stop web\ndocker rm web", "Juste.", interdits=[[r"rm -f|rm --force", "Sans -f : l'arrêter d'abord avec docker stop."]],
                    requis=[[r"docker run -d --name web nginx", "Commencer par lancer web : docker run -d --name web nginx."], [r"docker stop web", "Arrêter web avec docker stop."], [r"docker rm web", "Puis le supprimer avec docker rm."]])},
    {"titre": "Un calcul qui ne laisse rien", "consigne": "Avec python:3.12-slim, calcule 120 / 8 dans un conteneur qui disparaît tout seul.\nAfficher ensuite tous les conteneurs : la liste doit être vide.",
     "indice": "docker run --rm python:3.12-slim python -c \"print(120 / 8)\"",
     "solution": "docker run --rm python:3.12-slim python -c \"print(120 / 8)\"\ndocker ps -a",
     "pourquoi": "Pour un calcul qu'on lance une fois, --rm évite d'accumuler des conteneurs arrêtés.",
     "exercice": ex("docker run --rm python:3.12-slim python -c \"print(120 / 8)\"\ndocker ps -a", "Juste : 15.0, et rien ne reste.", cmd=False,
                    sortie=["15.0", "CONTAINER ID"], sortie_aide="Le calcul doit afficher 15.0, puis termine par docker ps -a.")},
]

# ---------------------------------------------------------------- 414
L.append(lecon(
    id=414, numero=4, titre="Comment savoir pourquoi un conteneur s'arrête ?", sujet="docker logs, code de sortie, commande après l'image",
    intro="Un conteneur lancé avec -d n'affiche rien dans le terminal. S'il s'arrête tout seul, il faut savoir pourquoi : son code de sortie dit si tout s'est bien passé, et docker logs montre tout ce que son programme a écrit.",
    deja="docker run, -d, ps -a et rm (leçons 411 à 413).",
    nouveau="Lancer une commande précise dans un conteneur, lire le code de sortie dans docker ps -a, et lire les messages avec docker logs.",
    code="docker run --name calcul python:3.12-slim python -c \"print(sum([12, 0, 25, 8]) / 4)\"\ndocker logs calcul\ndocker run --name panne python:3.12-slim python -c \"print(45 / 0)\"\ndocker ps -a\ndocker logs panne",
    explications={
        "1": {"fr": "Le conteneur lance la commande écrite après l'image : Python calcule la moyenne des retards, l'affiche, et s'arrête.",
              "morceaux": [["python:3.12-slim", "l'image : Python 3.12, version légère"], ["python -c \"…\"", "la commande lancée dans le conteneur, à la place de celle par défaut"]],
              "sans": "le calcul n'est pas fait."},
        "2": {"fr": "Les messages du programme sont gardés, même après son arrêt : on relit 11.25.", "morceaux": [["docker logs", "tout ce que le programme a affiché"]],
              "sans": "avec -d, on ne verrait jamais le résultat."},
        "3": {"fr": "Ce calcul divise par zéro : Python s'arrête avec une erreur, et le conteneur aussi.", "morceaux": [["45 / 0", "impossible : ZeroDivisionError"]],
              "sans": "il n'y a pas de panne à étudier."},
        "4": {"fr": "calcul est Exited (0) : tout s'est bien passé. panne est Exited (1) : son programme a échoué.", "morceaux": [["Exited (0)", "succès"], ["Exited (1)", "échec ; le nombre vient du programme"]],
              "sans": "on ne sait pas lequel a échoué."},
        "5": {"fr": "Les messages de panne montrent l'erreur de Python : division par zéro. C'est le premier réflexe quand un conteneur s'arrête tout seul.",
              "morceaux": [["docker logs panne", "le message d'erreur"]], "sans": "on ne sait pas pourquoi il s'est arrêté."},
    },
    deviner=[
        {"avant": "Dans docker ps -a, un conteneur affiche :", "ligne": "Exited (1) 5 seconds ago", "question": "Qu'est-ce que ça veut dire ?",
         "choix": [["Il s'est arrêté normalement", "Non : normalement, c'est Exited (0)."], ["Son programme a échoué", "Oui : un code autre que 0 veut dire une erreur. Lire docker logs."], ["Il tourne depuis 1 seconde", "Non : Exited veut dire arrêté."]], "bon": 1},
        {"avant": "Un conteneur lancé avec -d s'est arrêté.", "ligne": "docker run -d --name calcul python:3.12-slim python script.py", "question": "Où lire son message d'erreur ?",
         "choix": [["docker ps -a", "Non : il ne donne que le code de sortie."], ["docker logs calcul", "Oui : tout ce que le programme a écrit, erreur comprise."], ["Nulle part, c'est perdu", "Non : Docker garde les messages tant que le conteneur existe."]], "bon": 1},
        {"avant": "Sans commande après l'image.", "ligne": "docker run python:3.12-slim", "question": "Que fait ce conteneur ?",
         "choix": [["Il ouvre Python et attend", "Non : sans terminal (-it), Python n'a rien à lire."], ["Il s'arrête aussitôt", "Oui : son programme, Python, se termine tout de suite. Code 0."], ["Il plante", "Non : ce n'est pas une erreur."]], "bon": 1},
    ],
    completer={"consigne": "Faire calculer 2 × 21 dans un conteneur appelé calcul, puis relire ses messages.",
               "code": "docker run --name calcul python:3.12-slim ___ -c \"print(2 * 21)\"\ndocker ___ calcul",
               "trous": [{"ok": ["python", "python3"], "indice": "Premier trou : le programme à lancer dans le conteneur."}, {"ok": ["logs"], "indice": "Deuxième trou : les messages du conteneur."}],
               "bravo": "C'est juste : 42."},
    reparer=[
        {"consigne": "On veut lire le message d'erreur du conteneur panne. Docker ne trouve pas le conteneur.",
         "code": "docker run --name panne python:3.12-slim python -c \"print(45 / 0)\"\ndocker logs python",
         "exercice": ex("docker run --name panne python:3.12-slim python -c \"print(45 / 0)\"\ndocker logs panne", "Réparé : docker logs attend le nom du conteneur.",
                        sortie=["ZeroDivisionError"], sortie_aide="Afficher les messages du conteneur panne.")},
        {"consigne": "Le conteneur doit calculer 45 / 4. Docker refuse de le lancer.",
         "code": "docker run --name calcul python:3.12-slim -c \"print(45 / 4)\"",
         "exercice": ex("docker run --name calcul python:3.12-slim python -c \"print(45 / 4)\"", "Réparé : après l'image vient le programme (python), puis ses options (-c).")},
    ],
    ecrire={"consigne": "Avec python:3.12-slim, lance un conteneur appelé moyenne qui calcule et affiche la moyenne de 30, 16 et 5.\nAfficher ensuite ses messages avec la commande prévue pour ça.",
            "indices": ["La moyenne : (30 + 16 + 5) / 3", "docker run --name moyenne python:3.12-slim python -c \"print(…)\"", "docker logs moyenne"],
            "exercice": ex("docker run --name moyenne python:3.12-slim python -c \"print((30 + 16 + 5) / 3)\"\ndocker logs moyenne", "C'est juste : 17.0, relu dans les messages du conteneur.", cmd=False,
                           requis=[[r"docker logs moyenne", "Afficher ensuite les messages du conteneur avec docker logs."]],
                           sortie=["17.0"], sortie_aide="Le calcul doit afficher 17.0 : la moyenne de 30, 16 et 5.")},
))
EXOS[414] = [
    {"titre": "Trouver le coupable", "consigne": "Lancer deux conteneurs avec python:3.12-slim : ok, qui affiche 10 / 4, et ko, qui affiche int(\"douze\").\nAfficher tous les conteneurs, puis les messages de celui qui a échoué.",
     "indice": "ko s'arrête avec Exited (1) : docker logs ko.",
     "solution": "docker run --name ok python:3.12-slim python -c \"print(10 / 4)\"\ndocker run --name ko python:3.12-slim python -c \"print(int('douze'))\"\ndocker ps -a\ndocker logs ko",
     "pourquoi": "Le code de sortie dit qui a échoué ; les messages disent pourquoi : ValueError, le texte n'est pas un nombre.",
     "exercice": ex("docker run --name ok python:3.12-slim python -c \"print(10 / 4)\"\ndocker run --name ko python:3.12-slim python -c \"print(int('douze'))\"\ndocker ps -a\ndocker logs ko", "Juste.", cmd=False,
                    requis=[[r"docker logs ko", "Terminer par les messages du conteneur qui a échoué."]], sortie=["Exited (1)", "ValueError"], sortie_aide="Afficher tous les conteneurs, puis les messages de ko.")},
    {"titre": "Un calcul en arrière-plan", "consigne": "Lancer en arrière-plan un conteneur somme qui affiche la somme des nombres de 1 à 100 avec python:3.12-slim.\nRécupérer ensuite le résultat.",
     "indice": "sum(range(1, 101)) ; avec -d, le résultat se lit dans docker logs somme.",
     "solution": "docker run -d --name somme python:3.12-slim python -c \"print(sum(range(1, 101)))\"\ndocker logs somme",
     "pourquoi": "Avec -d, Docker n'affiche que l'identifiant : le résultat est dans les messages du conteneur.",
     "exercice": ex("docker run -d --name somme python:3.12-slim python -c \"print(sum(range(1, 101)))\"\ndocker logs somme", "Juste : 5050.", cmd=False,
                    sortie=["5050"], sortie_aide="Le résultat doit être 5050, lu avec docker logs.")},
    {"titre": "Le système dans le conteneur", "consigne": "Avec python:3.12-slim, lance un conteneur systeme qui affiche le contenu du fichier /etc/os-release, grâce à la commande cat.",
     "indice": "La commande après l'image : cat /etc/os-release",
     "solution": "docker run --name systeme python:3.12-slim cat /etc/os-release",
     "pourquoi": "L'image python:3.12-slim est construite sur Debian : un conteneur a son propre système, différent de celui de l'ordinateur.",
     "exercice": ex("docker run --name systeme python:3.12-slim cat /etc/os-release", "Juste : un petit Debian tourne dans le conteneur.")},
]

PARCOURS = [
    {"id": 411, "titre": "À quoi sert Docker ?", "sujet": "image, conteneur, docker run, docker ps", "conseil": "l'étape SQL juste avant n'est pas obligatoire"},
    {"id": 412, "titre": "Comment lancer un programme qui tourne en continu ?", "sujet": "docker run -d, docker stop, docker start"},
    {"id": 413, "titre": "Comment faire le ménage ?", "sujet": "docker rm, docker rm -f, docker rmi, --rm"},
    {"id": 414, "titre": "Comment savoir pourquoi un conteneur s'arrête ?", "sujet": "docker logs, code de sortie"},
]


# ---------------------------------------------------------------- vérifier, puis écrire
def verifier():
    pb = []
    for l in L:
        r, _ = md.executer(l["code"])
        if r["erreur"]:
            pb.append((l["id"], "code", r["erreur"]["fr"]))
        lignes = {s["l"] for s in r["steps"]}
        if lignes != {int(k) for k in l["explications"]}:
            pb.append((l["id"], "explications", sorted(lignes), sorted(map(int, l["explications"]))))
        c = l["completer"]
        rempli = c["code"]
        for t in c["trous"]:
            rempli = rempli.replace("___", t["ok"][0], 1)
        r, _ = md.executer(rempli)
        if r["erreur"]:
            pb.append((l["id"], "completer", r["erreur"]["fr"]))
        for i, rp in enumerate(l["reparer"]):
            ok = md.corriger(rp["exercice"]["solution"], rp["exercice"])["verdict"]
            ko = md.corriger(rp["code"], rp["exercice"])["verdict"]
            if not ok["ok"]:
                pb.append((l["id"], f"reparer {i} solution", ok["t"]))
            if ko["ok"]:
                pb.append((l["id"], f"reparer {i} : le code de départ passe déjà"))
            print(f"  {l['id']} réparer {i + 1} : départ → {ko['t'][:110]}")
        e = l["ecrire"]["exercice"]
        v = md.corriger(e["solution"], e)["verdict"]
        if not v["ok"]:
            pb.append((l["id"], "ecrire", v["t"]))
        for j, x in enumerate(EXOS[l["id"]]):
            v = md.corriger(x["solution"], x["exercice"])["verdict"]
            if not v["ok"]:
                pb.append((l["id"], f"exo {j}", v["t"]))
            v2 = md.corriger("docker ps", x["exercice"])["verdict"]
            if v2["ok"]:
                pb.append((l["id"], f"exo {j} : docker ps seul passe"))
        for q in l["deviner"]:
            assert 0 <= q["bon"] < len(q["choix"])
    return pb


if __name__ == "__main__":
    pb = verifier()
    for p in pb:
        print("PROBLÈME", p)
    if pb:
        sys.exit(1)
    for l in L:
        (ICI / "lecons" / f"lecon_{l['id']}.json").write_text(json.dumps(l, ensure_ascii=False, indent=1), encoding="utf-8")
        ex_ = [{**x, "code": x.get("code"), "n": j + 1, "niveau": ["Échauffement", "Entraînement", "Défi"][min(j, 2)]} for j, x in enumerate(EXOS[l["id"]])]
        (ICI / "lecons" / f"exercices_{l['id']}.json").write_text(json.dumps(ex_, ensure_ascii=False, indent=1), encoding="utf-8")
    p = ICI / "lecons" / "parcours.json"
    P = [x for x in json.loads(p.read_text(encoding="utf-8")) if not 411 <= x["id"] <= 414]
    i = max(k for k, x in enumerate(P) if x["id"] == 406) + 1
    neuves = [{"id": x["id"], "module": MODULE, "etape": ETAPE, "etape_titre": ETAPE_TITRE, "but": BUT, "numero": k + 1, "titre": x["titre"], "sujet": x["sujet"],
               **({"conseil": x["conseil"]} if x.get("conseil") else {})} for k, x in enumerate(PARCOURS)]
    P[i:i] = neuves
    p.write_text(json.dumps(P, ensure_ascii=False, indent=2), encoding="utf-8")
    import sys as _s; _s.path.insert(0, str(ICI / "outils" / "modules"))
    from modules import reorganiser; reorganiser(False)   # range les modules et les étapes (Outils, Ingénierie de données)
    print("écrit :", [l["id"] for l in L])
