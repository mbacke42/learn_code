"""Git, étape 1 : premiers pas (leçons 471 à 474).
Pour régénérer et vérifier avec le vrai Git : python3 outils/git/lecons_etape1.py"""
import sys

from commun import ecrire, ex, lecon as _lecon, verifier

ETAPE, TITRE = 8, "Git : premiers pas"
BUT = "Objectif : créer un dépôt, enregistrer des versions du projet et relire leur historique."


def lecon(**k):
    return _lecon(ETAPE, **k)


# Les dépôts déjà commencés, au début de certaines leçons (commandes cachées, jouées avant les tiennes)
DEUX_FICHIERS = 'git init\necho "# Retards de livraison" > README.md\necho "import pandas as pd" > analyse.py'
PREMIER_ETAT = DEUX_FICHIERS + '\ngit add .\ngit commit -m "Premier état du projet"'
HISTOIRE = (PREMIER_ETAT.replace("Premier état du projet", "Ajouter le README et le script") +
            '\necho "df = pd.read_csv(\'retards.csv\')" >> analyse.py\ngit commit -am "Lit les données"'
            '\necho "df = df[df[\'retard\'] >= 0]" >> analyse.py\ngit commit -am "Enlève les retards négatifs"'
            '\necho "print(df[\'retard\'].mean())" >> analyse.py\ngit commit -am "Calcule le retard moyen"')

L, EXOS = [], {}

# ---------------------------------------------------------------- 471
L.append(lecon(
    id=471, numero=1, titre="À quoi sert Git ?", sujet="dépôt, git init, git status",
    intro="Un projet de data change tout le temps : on corrige le nettoyage, on essaie un autre modèle, on casse quelque chose qui marchait hier. "
          "Git garde l'historique du projet sous forme de photos, les commits. On peut revenir à n'importe quelle version, savoir qui a changé quoi et quand, "
          "et travailler à plusieurs sans écraser le travail des autres. Ici, c'est le vrai Git, dans un dossier à part : les vrais fichiers ne sont jamais touchés.",
    deja="Rien. On tape des commandes, une par ligne, comme dans un terminal. echo \"texte\" > fichier écrit un fichier.",
    nouveau="git --version, git init, le dossier caché .git, git status et les fichiers non suivis.",
    code='git --version\ngit init\nls -a\necho "# Retards de livraison" > README.md\ngit status',
    explications={
        "1": {"fr": "Git répond avec son numéro de version : il est bien installé. C'est la première chose à vérifier sur un nouvel ordinateur.",
              "morceaux": [["git --version", "vérifie que Git est installé"]], "sans": "on ne sait pas si Git est là."},
        "2": {"fr": "Le dossier ~/projet devient un dépôt Git. Git y crée un dossier caché, .git, où il rangera tout l'historique. Pour l'instant, il ne garde encore aucun fichier.",
              "morceaux": [["git init", "transforme le dossier en dépôt Git, une seule fois par projet"], ["dépôt", "un dossier dont Git garde l'historique"]],
              "sans": "le dossier reste un dossier ordinaire : Git refuse toutes les autres commandes."},
        "3": {"fr": "ls -a montre aussi les fichiers cachés (ceux dont le nom commence par un point) : le dossier .git est là. On n'y touche jamais à la main : ce sont les commandes git qui s'en occupent.",
              "morceaux": [["ls -a", "liste tous les fichiers, même cachés"], [".git", "l'historique ; le supprimer efface tout l'historique"]],
              "sans": "on ne voit pas où Git range ses affaires."},
        "4": {"fr": "Écrit un premier fichier dans le dossier : README.md, la présentation du projet. Git ne le garde pas encore tout seul.",
              "morceaux": [["echo \"…\" > fichier", "écrit le texte dans le fichier"], ["README.md", "le fichier qui présente un projet"]],
              "sans": "le dossier est vide."},
        "5": {"fr": "git status dit où en sont les fichiers. README.md est « Untracked » : non suivi. Git le voit, mais ne le garde pas encore. Il faudra le lui donner.",
              "morceaux": [["git status", "où en sont les fichiers : la commande à taper tout le temps"], ["Untracked", "non suivi : pas encore dans Git"], ["No commits yet", "aucune photo pour l'instant"]],
              "sans": "on ne sait pas ce que Git voit."},
    },
    deviner=[
        {"avant": "Juste après git init, dans un dossier qui contenait déjà deux fichiers.", "ligne": "git init",
         "question": "Combien de ces fichiers Git garde-t-il ?",
         "choix": [["Aucun", "Oui : git init crée seulement le dépôt. Il faut dire quels fichiers garder."], ["Les deux", "Non : Git ne garde que ce qu'on lui donne."], ["Le plus récent", "Non : il ne choisit jamais tout seul."]], "bon": 0},
        {"avant": "Git a besoin d'un endroit pour ranger toutes les versions.", "ligne": "ls -a",
         "question": "Où les range-t-il ?",
         "choix": [["Sur un serveur, sur internet", "Non : tout est sur l'ordinateur. GitHub, c'est en plus, pour partager."], ["Dans le dossier caché .git", "Oui : tout l'historique est là, dans le projet lui-même."], ["Dans chaque fichier", "Non : les fichiers restent normaux."]], "bon": 1},
        {"avant": "git status affiche README.md sous « Untracked files ».", "ligne": "git status",
         "question": "Qu'est-ce que ça veut dire ?",
         "choix": [["Le fichier est cassé", "Non : il va très bien."], ["Git le voit, mais ne le garde pas encore", "Oui : il n'est dans aucune photo pour l'instant."], ["Git l'a déjà enregistré", "Non : « untracked » veut dire « non suivi »."]], "bon": 1},
        {"avant": "Quelqu'un supprime le dossier .git d'un projet.", "ligne": "rm -r .git",
         "question": "Que devient le projet ?",
         "choix": [["Tout est perdu, même les fichiers", "Non : les fichiers restent dans le dossier."], ["Rien ne change", "Non : quelque chose disparaît."], ["Les fichiers restent, mais tout l'historique est perdu", "Oui : c'est pour ça qu'on ne touche jamais à .git à la main."]], "bon": 2},
    ],
    completer={"consigne": "Transformer le dossier en dépôt, écrire le fichier notes.txt, puis demander à Git où en sont les fichiers.",
               "code": 'git ___\necho "à faire : nettoyer les dates" > notes.txt\ngit ___',
               "trous": [{"ok": ["init"], "indice": "Premier trou : la commande qui crée le dépôt."},
                         {"ok": ["status"], "indice": "Deuxième trou : la commande qui dit où en sont les fichiers."}],
               "bravo": "C'est juste : notes.txt est là, non suivi."},
    reparer=[
        {"consigne": "On veut créer le dépôt. Git ne connaît pas cette commande.",
         "code": "git int",
         "exercice": ex("git init", "Réparé : git init, avec un i. Git propose souvent la bonne commande quand on se trompe.")},
        {"consigne": "On veut savoir où en est README.md. Git répond que ce n'est pas un dépôt.",
         "code": 'echo "# Retards de livraison" > README.md\ngit status',
         "exercice": ex('git init\necho "# Retards de livraison" > README.md\ngit status', "Réparé : avant toute commande git, le dossier doit devenir un dépôt avec git init.",
                        sortie=["Untracked files"])},
        {"consigne": "On veut vérifier que Git a bien créé son dossier caché. ls ne le montre pas.",
         "code": "git init\nls",
         "exercice": ex("git init\nls -a", "Réparé : ls -a montre aussi les fichiers cachés, comme .git.",
                        sortie=[r"\.\.\s+\.git/"], sortie_aide="La liste ne montre pas .git. Quelle option de ls montre les fichiers cachés ?")},
    ],
    ecrire={"consigne": "Créer un dépôt, écrire un fichier analyse.py qui contient print(\"retards\"), puis vérifie avec git status que Git le voit, non suivi.",
            "indices": ["git init, puis echo 'print(\"retards\")' > analyse.py", "Pour finir : la commande qui dit où en sont les fichiers."],
            "exercice": ex('git init\necho \'print("retards")\' > analyse.py\ngit status', "C'est juste : le premier dépôt, et un fichier que Git voit sans encore le garder.",
                           sortie=["Untracked files"], sortie_aide="Terminer par la commande qui montre où en sont les fichiers.")},
))
EXOS[471] = [
    {"titre": "Deux fichiers non suivis", "consigne": "Créer un dépôt, puis deux fichiers : nettoyage.py qui contient import pandas, et README.md qui contient # Nettoyage.\nTerminer par git status.",
     "indice": "git init, deux echo … > …, puis git status.",
     "solution": 'git init\necho "import pandas" > nettoyage.py\necho "# Nettoyage" > README.md\ngit status',
     "pourquoi": "Les deux fichiers sont « Untracked » : Git les voit, mais aucune photo ne les contient encore.",
     "exercice": ex('git init\necho "import pandas" > nettoyage.py\necho "# Nettoyage" > README.md\ngit status', "Juste : deux fichiers, un dépôt, aucune photo pour l'instant.",
                    sortie=["Untracked files"], sortie_aide="Terminer par git status.")},
    {"titre": "Un dépôt dans un sous-dossier", "consigne": "Créer un dossier rapport, va dedans avec cd, et en faire un dépôt Git.\nVérifier avec ls -a que .git est bien dans rapport.",
     "indice": "mkdir rapport, cd rapport, git init, ls -a.",
     "solution": "mkdir rapport\ncd rapport\ngit init\nls -a",
     "pourquoi": "Le dépôt est le dossier où on tape git init : ici ~/projet/rapport. Le dossier .git est rangé dedans.",
     "exercice": ex("mkdir rapport\ncd rapport\ngit init\nls -a", "Juste : le dépôt est dans ~/projet/rapport.", sortie=[r"\.\.\s+\.git/"], sortie_aide="Terminer par ls -a pour voir .git.",
                    pieges=[("mkdir rapport\ngit init\nls -a", "Le dépôt a été créé dans ~/projet, pas dans rapport : il faut d'abord aller dans rapport avec cd.")])},
    {"titre": "Deux lignes, et un regard sur le fichier", "consigne": "Créer un dépôt. Écrire README.md avec la ligne # Retards, puis ajouter une deuxième ligne : Projet de l'équipe data.\nAfficher le fichier avec cat, puis terminer par git status.",
     "indice": "> écrit (et remplace), >> ajoute à la fin.",
     "solution": 'git init\necho "# Retards" > README.md\necho "Projet de l\'équipe data" >> README.md\ncat README.md\ngit status',
     "pourquoi": "> remplace tout le fichier, >> ajoute une ligne à la fin. Pour Git, c'est toujours un seul fichier non suivi.",
     "exercice": ex('git init\necho "# Retards" > README.md\necho "Projet de l\'équipe data" >> README.md\ncat README.md\ngit status', "Juste : un fichier de deux lignes, non suivi.",
                    sortie=["Untracked files"], sortie_aide="Terminer par git status.",
                    pieges=[('git init\necho "# Retards" > README.md\necho "Projet de l\'équipe data" > README.md\ncat README.md\ngit status', "README.md n'a plus qu'une ligne : > remplace tout le fichier. Pour ajouter une ligne, c'est >>.")])},
]

# ---------------------------------------------------------------- 472
L.append(lecon(
    id=472, numero=2, titre="Comment enregistrer une version ?", sujet="git add, git commit, les trois zones",
    git={"preparer": DEUX_FICHIERS},
    intro="Enregistrer une version se fait en deux temps. git add met un fichier dans la zone d'attente : « celui-là, je veux le garder ». "
          "git commit prend une photo de tout ce qui est dans la zone d'attente, avec un message qui dit ce qu'on a fait. "
          "Le dessin montre les trois zones : le dossier, la zone d'attente, et le dépôt, où les photos s'accumulent.",
    deja="git init et git status. Le dépôt est déjà créé, avec README.md et analyse.py, encore non suivis.",
    nouveau="git add, git commit -m, la zone d'attente, et ce que veut dire un commit.",
    code='git status\ngit add README.md\ngit status\ngit commit -m "Ajoute le README"\ngit status\ngit add analyse.py\ngit commit -m "Ajoute le script d\'analyse"',
    explications={
        "1": {"fr": "Le point de départ : deux fichiers non suivis, aucun commit.", "morceaux": [["git status", "où en sont les fichiers"]], "sans": "on part sans savoir où on en est."},
        "2": {"fr": "README.md passe dans la zone d'attente. Il est toujours dans le dossier, mais Git sait maintenant qu'on veut le mettre dans la prochaine photo.",
              "morceaux": [["git add fichier", "met le fichier dans la zone d'attente"], ["zone d'attente", "ce qui partira dans le prochain commit (en anglais : staging area, ou index)"]],
              "sans": "la zone d'attente est vide : git commit n'aurait rien à enregistrer."},
        "3": {"fr": "git status range maintenant README.md sous « Changes to be committed » : prêt pour le commit. analyse.py, lui, est toujours non suivi.",
              "morceaux": [["Changes to be committed", "dans la zone d'attente"], ["new file", "un fichier que Git ne connaissait pas"]], "sans": "on ne vérifie pas ce qui va partir."},
        "4": {"fr": "Le premier commit : une photo de la zone d'attente, avec son message. Il reçoit un identifiant unique (son hash, ici 7 caractères). La branche main naît avec lui.",
              "morceaux": [["git commit", "enregistre une photo dans l'historique"], ["-m \"…\"", "le message : ce qu'on a fait, en quelques mots"], ["root-commit", "le tout premier commit du dépôt"]],
              "sans": "rien n'est enregistré : si on casse README.md, aucune version à retrouver."},
        "5": {"fr": "Après le commit, la zone d'attente est vide. README.md n'apparaît plus : il est identique à sa photo, donc rien à signaler. Seul analyse.py reste non suivi.",
              "morceaux": [["git status", "ne montre que ce qui diffère du dernier commit"]], "sans": "on ne voit pas que analyse.py n'est toujours pas gardé."},
        "6": {"fr": "analyse.py passe à son tour dans la zone d'attente.", "morceaux": [["git add", "met dans la zone d'attente"]], "sans": "analyse.py reste hors de Git."},
        "7": {"fr": "Le deuxième commit. Sa photo contient les deux fichiers : un commit garde tout le projet tel qu'il est, pas seulement ce qui vient de changer.",
              "morceaux": [["commit", "une photo de tout le projet, avec un message, un auteur et une date"]], "sans": "analyse.py n'est dans aucune photo."},
    },
    deviner=[
        {"avant": "README.md est non suivi.", "ligne": "git add README.md",
         "question": "Où est README.md après cette commande ?",
         "choix": [["Seulement dans le dépôt", "Non : rien n'est enregistré tant qu'il n'y a pas de commit."], ["Dans le dossier, et dans la zone d'attente", "Oui : git add ne déplace rien, il prépare le prochain commit."], ["Plus nulle part", "Non : le fichier ne bouge pas."]], "bon": 1},
        {"avant": "On vient de faire un commit.", "ligne": "git status",
         "question": "Que contient la zone d'attente ?",
         "choix": [["Rien : le commit l'a vidée", "Oui : tout ce qui y était est parti dans la photo."], ["Les mêmes fichiers qu'avant", "Non : ils sont partis dans le commit."], ["Tous les fichiers du dossier", "Non : seulement ce qu'on y mettra avec git add."]], "bon": 0},
        {"avant": "analyse.py n'a jamais été ajouté.", "ligne": "git commit -m \"Ajoute le script\"",
         "question": "Que répond Git ?",
         "choix": [["Il enregistre analyse.py quand même", "Non : git commit n'enregistre que la zone d'attente."], ["Il refuse : rien dans la zone d'attente", "Oui : il faut d'abord git add analyse.py."], ["Il supprime analyse.py", "Non : Git ne touche pas aux fichiers."]], "bon": 1},
        {"avant": "Un commit a toujours un message.", "ligne": "git commit -m \"…\"",
         "question": "À quoi sert-il surtout ?",
         "choix": [["À rien, Git l'ignore", "Non : c'est ce qu'on lit dans l'historique."], ["À nommer le fichier", "Non : le fichier garde son nom."], ["À dire, dans six mois, ce qui a changé et pourquoi", "Oui : à soi-même et aux collègues. « Corrige les dates » vaut mieux que « modif »."]], "bon": 2},
    ],
    completer={"consigne": "Mettre analyse.py dans la zone d'attente, puis l'enregistrer avec le message « Ajoute l'analyse ».",
               "code": 'git ___ analyse.py\ngit ___ -m "Ajoute l\'analyse"',
               "trous": [{"ok": ["add"], "indice": "Premier trou : la commande qui met un fichier dans la zone d'attente."},
                         {"ok": ["commit"], "indice": "Deuxième trou : la commande qui prend la photo."}],
               "bravo": "C'est juste : un commit qui contient analyse.py."},
    reparer=[
        {"consigne": "On veut enregistrer le README. Git refuse le commit.",
         "code": 'git commit -m "Ajoute le README"',
         "exercice": ex('git add README.md\ngit commit -m "Ajoute le README"', "Réparé : d'abord git add, pour mettre le fichier dans la zone d'attente, puis git commit.")},
        {"consigne": "Git abandonne le commit. Lire ce qui manque.",
         "code": "git add README.md\ngit commit",
         "exercice": ex('git add README.md\ngit commit -m "Ajoute le README"', "Réparé : sans -m, Git ouvre un éditeur pour le message ; ici, on le donne directement avec -m.")},
        {"consigne": "On voulait deux commits : le README, puis le script. Le deuxième est refusé.",
         "code": 'git add .\ngit commit -m "Ajoute le README"\ngit commit -m "Ajoute le script d\'analyse"',
         "exercice": ex('git add README.md\ngit commit -m "Ajoute le README"\ngit add analyse.py\ngit commit -m "Ajoute le script d\'analyse"',
                        "Réparé : git add . mettait tout dans le premier commit. Pour deux commits, on ajoute un fichier à la fois.")},
    ],
    ecrire={"consigne": "Enregistrer README.md et analyse.py dans un seul commit, avec le message « Premier état du projet ».\nVérifier ensuite avec git status que tout est enregistré.",
            "indices": ["git add . ajoute tout ce qui a changé dans le dossier.", "Puis git commit -m \"…\", et git status."],
            "exercice": ex('git add .\ngit commit -m "Premier état du projet"\ngit status', "C'est juste : une seule photo, avec les deux fichiers. git status dit « nothing to commit, working tree clean ».",
                           messages=[r"premier [ée]tat"], sortie=["working tree clean"], sortie_aide="Terminer par git status, pour vérifier que tout est enregistré.")},
))
EXOS[472] = [
    {"titre": "Seulement le script", "consigne": "Enregistrer seulement analyse.py, avec le message « Ajoute l'analyse ». README.md doit rester non suivi.",
     "indice": "git add avec le nom du fichier, pas le point.",
     "solution": 'git add analyse.py\ngit commit -m "Ajoute l\'analyse"',
     "pourquoi": "git add fichier choisit précisément ce qui part dans la photo ; git add . prendrait tout.",
     "exercice": ex('git add analyse.py\ngit commit -m "Ajoute l\'analyse"', "Juste : un commit avec analyse.py seulement.",
                    pieges=[('git add .\ngit commit -m "Ajoute l\'analyse"', "Le commit contient aussi README.md : git add . ajoute tout. Nommer seulement analyse.py.")])},
    {"titre": "Un nouveau fichier", "consigne": "Écrire un fichier requirements.txt qui contient pandas.\nEnregistrer les trois fichiers dans un seul commit « Premier état du projet », puis vérifier avec git status.",
     "indice": "echo pandas > requirements.txt, git add ., git commit -m …, git status.",
     "solution": 'echo "pandas" > requirements.txt\ngit add .\ngit commit -m "Premier état du projet"\ngit status',
     "pourquoi": "requirements.txt liste les bibliothèques du projet : il fait partie du code, on le garde dans Git.",
     "exercice": ex('echo "pandas" > requirements.txt\ngit add .\ngit commit -m "Premier état du projet"\ngit status', "Juste : trois fichiers dans la première photo.",
                    sortie=["working tree clean"], sortie_aide="Terminer par git status.")},
    {"titre": "Trois commits, un par fichier", "consigne": "Écrire requirements.txt (pandas). Puis faire trois commits, un par fichier, dans cet ordre :\nREADME.md « Ajoute le README », analyse.py « Ajoute l'analyse », requirements.txt « Liste les bibliothèques ».",
     "indice": "Un git add fichier, puis un git commit -m, trois fois.",
     "solution": 'echo "pandas" > requirements.txt\ngit add README.md\ngit commit -m "Ajoute le README"\ngit add analyse.py\ngit commit -m "Ajoute l\'analyse"\ngit add requirements.txt\ngit commit -m "Liste les bibliothèques"',
     "pourquoi": "Un commit par idée : l'historique raconte le projet étape par étape, et chaque étape peut être retrouvée ou annulée seule.",
     "exercice": ex('echo "pandas" > requirements.txt\ngit add README.md\ngit commit -m "Ajoute le README"\ngit add analyse.py\ngit commit -m "Ajoute l\'analyse"\ngit add requirements.txt\ngit commit -m "Liste les bibliothèques"',
                    "Juste : trois photos, chacune avec un fichier de plus.", messages=["readme", "analyse", "biblioth"])},
]

# ---------------------------------------------------------------- 473
L.append(lecon(
    id=473, numero=3, titre="Comment choisir ce qui part dans le commit ?", sujet="fichiers modifiés, git add, git commit -a",
    git={"preparer": PREMIER_ETAT},
    intro="Une fois un fichier suivi, Git remarque chaque modification : git status le dit « modified ». Mais rien ne part dans un commit sans passer par la zone d'attente. "
          "C'est utile : on a changé deux choses sans rapport ? On en met une dans la zone d'attente, on fait un commit, puis l'autre. Chaque commit raconte une seule idée.",
    deja="git add et git commit. Le dépôt a déjà un commit, « Premier état du projet », avec README.md et analyse.py.",
    nouveau="Les fichiers modifiés, choisir ce qu'on ajoute, et git commit -a pour les fichiers déjà suivis.",
    code='echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\necho "Projet de l\'équipe data" >> README.md\ngit status\ngit add analyse.py\ngit commit -m "Lit les données"\ngit status\ngit commit -am "Présente l\'équipe"',
    explications={
        "1": {"fr": "Une ligne de plus à la fin de analyse.py.", "morceaux": [[">>", "ajoute à la fin du fichier"]], "sans": "analyse.py ne change pas."},
        "2": {"fr": "Et une ligne de plus dans README.md : deux changements sans rapport.", "morceaux": [[">>", "ajoute à la fin du fichier"]], "sans": "README.md ne change pas."},
        "3": {"fr": "Les deux fichiers sont « modified » : différents de leur dernière photo. Ils ne sont pas encore dans la zone d'attente (« not staged »).",
              "morceaux": [["modified", "changé depuis le dernier commit"], ["Changes not staged for commit", "modifié, mais pas encore ajouté"]], "sans": "on ne voit pas ce qui a changé."},
        "4": {"fr": "Seul analyse.py passe dans la zone d'attente. README.md reste modifié, en dehors.", "morceaux": [["git add fichier", "choisis ce qui part dans le prochain commit"]], "sans": "les deux changements partiraient ensemble."},
        "5": {"fr": "Le commit enregistre la nouvelle version de analyse.py. README.md, lui, garde dans cette photo son ancienne version.",
              "morceaux": [["un commit, une idée", "ici : lire les données"]], "sans": "rien n'est enregistré."},
        "6": {"fr": "Il reste README.md modifié, pas encore enregistré.", "morceaux": [["git status", "ce qui diffère du dernier commit"]], "sans": "on oublie peut-être un changement."},
        "7": {"fr": "git commit -a ajoute tout seul les fichiers déjà suivis et modifiés, puis fait le commit : un raccourci pour git add + git commit. -am, c'est -a et -m collés.",
              "morceaux": [["-a", "ajoute d'abord les fichiers déjà suivis et modifiés"], ["-am \"…\"", "-a et -m ensemble"], ["à savoir", "-a n'ajoute jamais un fichier nouveau (non suivi)"]],
              "sans": "le changement du README n'est enregistré nulle part."},
    },
    deviner=[
        {"avant": "analyse.py est suivi. On ajoute une ligne, git add, puis une deuxième ligne.", "ligne": 'echo "a" >> analyse.py\ngit add analyse.py\necho "b" >> analyse.py\ngit commit -m "…"',
         "question": "Qu'est-ce qui part dans le commit ?",
         "choix": [["Les deux lignes", "Non : git add a photographié le fichier au moment où on l'a tapé."], ["Seulement la ligne a", "Oui : la zone d'attente garde la version du moment du git add. Pour la ligne b, il faut refaire git add."], ["Rien", "Non : la ligne a était dans la zone d'attente."]], "bon": 1},
        {"avant": "requirements.txt vient d'être créé : Git ne l'a jamais vu.", "ligne": 'git commit -am "Ajoute requirements"',
         "question": "Que se passe-t-il ?",
         "choix": [["Il est ajouté et enregistré", "Non : -a ne prend que les fichiers déjà suivis."], ["Git refuse : rien à enregistrer", "Oui : un fichier nouveau doit passer par git add."], ["Git le supprime", "Non, jamais."]], "bon": 1},
        {"avant": "On a corrigé un bug dans analyse.py et ajouté une phrase au README.", "ligne": "deux changements sans rapport",
         "question": "Combien de commits, idéalement ?",
         "choix": [["Un seul, pour aller vite", "Possible, mais l'historique mélange deux idées."], ["Deux : un par idée", "Oui : si le correctif pose problème, on pourra l'annuler seul."], ["Aucun", "Non : on perdrait le correctif."]], "bon": 1},
    ],
    completer={"consigne": "Ajouter une ligne à analyse.py, le mettre dans la zone d'attente, puis faire le commit avec le message « Lit les données ».",
               "code": 'echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\ngit ___ analyse.py\ngit commit ___ "Lit les données"',
               "trous": [{"ok": ["add"], "indice": "Premier trou : la commande qui met dans la zone d'attente."},
                         {"ok": ["-m"], "indice": "Deuxième trou : l'option qui donne le message."}],
               "bravo": "C'est juste."},
    reparer=[
        {"consigne": "Le commit devait contenir les deux nouvelles lignes de analyse.py. Il n'en a qu'une.",
         "code": 'echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\ngit add analyse.py\necho "print(df.head())" >> analyse.py\ngit commit -m "Lit et affiche les données"',
         "exercice": ex('echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\necho "print(df.head())" >> analyse.py\ngit add analyse.py\ngit commit -m "Lit et affiche les données"',
                        "Réparé : git add photographie le fichier au moment où on le tape. Ajouter après la dernière modification.",
                        photos_libres=False)},
        {"consigne": "On veut enregistrer le nouveau fichier requirements.txt. Git ne trouve rien à enregistrer.",
         "code": 'echo "pandas" > requirements.txt\ngit commit -am "Liste les bibliothèques"',
         "exercice": ex('echo "pandas" > requirements.txt\ngit add requirements.txt\ngit commit -m "Liste les bibliothèques"', "Réparé : -a ne prend que les fichiers déjà suivis ; un nouveau fichier passe par git add.")},
        {"consigne": "On voulait deux commits : d'abord analyse.py (« Lit les données »), puis README.md (« Présente l'équipe »). Tout est parti dans un seul.",
         "code": 'echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\necho "Projet de l\'équipe data" >> README.md\ngit commit -am "Lit les données"',
         "exercice": ex('echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\necho "Projet de l\'équipe data" >> README.md\ngit add analyse.py\ngit commit -m "Lit les données"\ngit commit -am "Présente l\'équipe"',
                        "Réparé : -a prend tous les fichiers suivis. Pour séparer, on ajoute d'abord un seul fichier.")},
    ],
    ecrire={"consigne": "Ajouter à analyse.py la ligne print(df['retard'].mean()) et à README.md la ligne Le script calcule le retard moyen.\nPuis faire deux commits : d'abord analyse.py « Calcule le retard moyen », ensuite README.md « Explique le calcul ».",
            "indices": ["Deux echo … >> …, puis git add analyse.py et un premier commit.", "Le README est déjà suivi : git commit -am suffit pour le deuxième."],
            "exercice": ex('echo "print(df[\'retard\'].mean())" >> analyse.py\necho "Le script calcule le retard moyen." >> README.md\ngit add analyse.py\ngit commit -m "Calcule le retard moyen"\ngit commit -am "Explique le calcul"',
                           "C'est juste : deux changements, deux commits, chacun avec son idée.", messages=["", "moyen", "explique"])},
))
EXOS[473] = [
    {"titre": "Un raccourci", "consigne": "Ajouter à README.md la ligne Données : retards.csv, puis l'enregistrer en une seule commande git, avec le message « Indique les données ».",
     "indice": "README.md est déjà suivi : git commit -am.",
     "solution": 'echo "Données : retards.csv" >> README.md\ngit commit -am "Indique les données"',
     "pourquoi": "-a ajoute les fichiers déjà suivis qui ont changé : pratique quand tout ce qui a changé va dans le même commit.",
     "exercice": ex('echo "Données : retards.csv" >> README.md\ngit commit -am "Indique les données"', "Juste : add et commit en une commande.", requis=[(r"commit\s+-am|commit\s+-a\s+-m|commit\s+-m\s+\S.*\s-a\b", "La consigne demande une seule commande git : git commit avec -a.")])},
    {"titre": "Garder un changement pour plus tard", "consigne": "Ajouter une ligne à analyse.py (df = pd.read_csv('retards.csv')) et une à README.md (Brouillon).\nEnregistrer seulement analyse.py, « Lit les données ». README.md doit rester modifié, pas enregistré.",
     "indice": "git add analyse.py, puis git commit -m … (sans -a).",
     "solution": 'echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\necho "Brouillon" >> README.md\ngit add analyse.py\ngit commit -m "Lit les données"',
     "pourquoi": "Sans -a, le commit ne prend que la zone d'attente : le README modifié attend son tour, dans le dossier.",
     "exercice": ex('echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\necho "Brouillon" >> README.md\ngit add analyse.py\ngit commit -m "Lit les données"', "Juste : le brouillon reste hors du commit.",
                    pieges=[('echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\necho "Brouillon" >> README.md\ngit commit -am "Lit les données"', "Le brouillon du README est parti dans le commit : -a prend tous les fichiers suivis. Ajouter seulement analyse.py.")])},
    {"titre": "La dernière version, pas l'avant-dernière", "consigne": "Ajouter à analyse.py la ligne df = df.dropna(), faire git add, puis ajouter encore print(len(df)).\nLe commit « Nettoie les lignes vides » doit contenir les deux lignes, et le dossier doit être propre à la fin.",
     "indice": "Après la deuxième ligne, il faut refaire git add (ou utiliser -a).",
     "code": 'echo "df = df.dropna()" >> analyse.py\ngit add analyse.py\necho "print(len(df))" >> analyse.py\n',
     "solution": 'echo "df = df.dropna()" >> analyse.py\ngit add analyse.py\necho "print(len(df))" >> analyse.py\ngit add analyse.py\ngit commit -m "Nettoie les lignes vides"',
     "pourquoi": "La zone d'attente garde la version du moment du git add. Après une nouvelle modification, on rajoute.",
     "exercice": ex('echo "df = df.dropna()" >> analyse.py\ngit add analyse.py\necho "print(len(df))" >> analyse.py\ngit add analyse.py\ngit commit -m "Nettoie les lignes vides"', "Juste : les deux lignes sont dans le commit.",
                    pieges=[('echo "df = df.dropna()" >> analyse.py\ngit add analyse.py\necho "print(len(df))" >> analyse.py\ngit commit -m "Nettoie les lignes vides"', "Le commit n'a que la première ligne : la deuxième est arrivée après git add. Refais git add avant git commit.")])},
]

# ---------------------------------------------------------------- 474
L.append(lecon(
    id=474, numero=4, titre="Comment relire l'historique ?", sujet="git log, --oneline, git show, HEAD~1",
    git={"preparer": HISTOIRE},
    intro="L'historique, c'est la liste des commits, du plus récent au plus ancien. Chacun a un identifiant unique (son hash), un auteur, une date et un message. "
          "git log le montre ; git show montre le détail d'un commit, ligne par ligne. HEAD désigne le commit où on est ; HEAD~1 celui d'avant, HEAD~2 encore avant.",
    deja="git add et git commit. Le dépôt a déjà quatre commits : le README et le script, la lecture des données, le nettoyage, le calcul.",
    nouveau="git log, git log --oneline, -n, git show, HEAD et HEAD~1, et l'historique d'un seul fichier.",
    code="git log\ngit log --oneline\ngit log --oneline -n 2\ngit show HEAD~1\ngit log --oneline -- README.md",
    explications={
        "1": {"fr": "L'historique complet, du plus récent au plus ancien : pour chaque commit, son hash (40 caractères), l'auteur, la date et le message. (HEAD -> main) marque où on est.",
              "morceaux": [["git log", "l'historique des commits"], ["commit 4f…", "l'identifiant unique du commit"], ["HEAD -> main", "on est sur la branche main, au dernier commit"]],
              "sans": "on ne voit pas ce qui s'est passé dans le projet."},
        "2": {"fr": "La version courte : une ligne par commit, le hash raccourci à 7 caractères puis le message. C'est celle qu'on tape le plus souvent.",
              "morceaux": [["--oneline", "une ligne par commit"], ["7 caractères", "assez pour désigner un commit sans ambiguïté"]], "sans": "l'historique prend toute la place."},
        "3": {"fr": "Seulement les deux derniers commits.", "morceaux": [["-n 2", "limite le nombre de commits montrés"]], "sans": "sur un vrai projet, des centaines de lignes défilent."},
        "4": {"fr": "Le détail de l'avant-dernier commit : son message, puis la différence qu'il a apportée. La ligne qui commence par + a été ajoutée par ce commit.",
              "morceaux": [["git show", "le détail d'un commit"], ["HEAD~1", "le commit d'avant HEAD ; HEAD~2, deux avant"], ["+ ligne", "ajoutée par ce commit ; - ligne : enlevée"]],
              "sans": "on sait qu'un commit existe, mais pas ce qu'il a changé."},
        "5": {"fr": "L'historique d'un seul fichier : seulement les commits qui ont changé README.md. Ici, un seul : celui qui l'a créé.",
              "morceaux": [["-- fichier", "seulement les commits qui touchent ce fichier"]], "sans": "on cherche à la main qui a modifié un fichier."},
    },
    deviner=[
        {"avant": "Le dépôt a quatre commits.", "ligne": "git log --oneline",
         "question": "Lequel est affiché en premier ?",
         "choix": [["Le plus ancien", "Non : git log commence par le plus récent."], ["Le plus récent", "Oui : le haut de la liste, c'est le présent."], ["Au hasard", "Non : toujours du plus récent au plus ancien."]], "bon": 1},
        {"avant": "HEAD est le commit « Calcule le retard moyen ».", "ligne": "git show HEAD~2",
         "question": "Quel commit montre-t-il ?",
         "choix": [["Calculer le retard moyen", "Non : c'est HEAD lui-même."], ["Enlever les retards négatifs", "Non : c'est HEAD~1."], ["Lit les données", "Oui : deux commits avant HEAD."]], "bon": 2},
        {"avant": "Deux collègues ont un commit chacun, avec le même message « Corrige ».", "ligne": "commit a3f9c1e Corrige\ncommit 77b0e42 Corrige",
         "question": "Comment Git les distingue-t-il ?",
         "choix": [["Il ne peut pas", "Si : chaque commit a son identifiant."], ["Par leur hash, unique", "Oui : il est calculé à partir du contenu, de l'auteur, de la date et du parent."], ["Par l'heure seulement", "Non : deux commits peuvent avoir la même heure."]], "bon": 1},
        {"avant": "Dans six mois, on cherche quand le nettoyage a changé.", "ligne": "fix / modif / test2",
         "question": "Pourquoi ces messages posent-ils problème ?",
         "choix": [["Ils sont trop courts pour Git", "Non : Git accepte tout."], ["Ils ne disent pas ce qui a changé", "Oui : « Enlève les retards négatifs » se retrouve en une seconde."], ["Ils sont en anglais", "Non : la langue n'est pas le problème."]], "bon": 1},
    ],
    completer={"consigne": "Afficher l'historique en une ligne par commit, puis le détail du dernier commit.",
               "code": "git log ___\ngit ___ HEAD",
               "trous": [{"ok": ["--oneline"], "indice": "Premier trou : l'option qui met un commit par ligne."},
                         {"ok": ["show"], "indice": "Deuxième trou : la commande qui montre le détail d'un commit."}],
               "bravo": "C'est juste."},
    reparer=[
        {"consigne": "On veut l'historique en une ligne par commit. Git ne connaît pas l'option.",
         "code": "git log --online",
         "exercice": ex("git log --oneline", "Réparé : --oneline, « une ligne ».", sortie=[r"^[0-9a-f]{7} (\([^)]*\) )?Calcule le retard moyen"])},
        {"consigne": "On veut le détail du commit d'avant. Git ne trouve pas ce qu'on lui donne.",
         "code": "git show HEAD-1",
         "exercice": ex("git show HEAD~1", "Réparé : le commit d'avant s'écrit HEAD~1, avec un tilde.", sortie=[r"Enlève les retards négatifs"])},
    ],
    ecrire={"consigne": "Afficher les 3 derniers commits, une ligne chacun, puis le détail du tout premier commit du dépôt (trois avant HEAD).",
            "indices": ["git log --oneline -n 3", "Trois avant HEAD : HEAD~3."],
            "exercice": ex("git log --oneline -n 3\ngit show HEAD~3", "C'est juste : on sait remonter le temps dans l'historique.",
                           sortie=[r"^[0-9a-f]{7} (\([^)]*\) )?Calcule le retard moyen", r"^\+# Retards de livraison"], sortie_aide="Il manque le détail du premier commit : celui qui crée README.md.",
                           requis=[(r"-n\s*3|-3\b", "Limite l'historique aux 3 derniers commits.")])},
))
EXOS[474] = [
    {"titre": "Le dernier commit", "consigne": "Afficher le détail du dernier commit.", "indice": "git show, avec ou sans HEAD.",
     "solution": "git show", "pourquoi": "Sans rien d'autre, git show montre HEAD : le dernier commit.",
     "exercice": ex("git show", "Juste : son message et sa ligne ajoutée.", sortie=[r"^\+print\(df\['retard'\]\.mean\(\)\)"], sortie_aide="Afficher le détail du dernier commit, avec git show.")},
    {"titre": "Qui a touché au script ?", "consigne": "Afficher, une ligne par commit, l'historique du seul fichier analyse.py.", "indice": "git log --oneline -- analyse.py",
     "solution": "git log --oneline -- analyse.py", "pourquoi": "Les quatre commits l'ont touché ; avec README.md, il n'y en aurait qu'un.",
     "exercice": ex("git log --oneline -- analyse.py", "Juste : quatre commits ont changé le script.", sortie=[r"Lit les données"], requis=[(r"--\s+analyse\.py|log.*analyse\.py", "Limite l'historique au fichier analyse.py.")])},
    {"titre": "Retrouver le nettoyage", "consigne": "Afficher le détail du commit qui enlève les retards négatifs, sans écrire son hash : compter depuis HEAD.",
     "indice": "C'est l'avant-dernier : HEAD~1.",
     "solution": "git show HEAD~1", "pourquoi": "HEAD~1 désigne le parent de HEAD : un nom qui marche dans n'importe quel dépôt.",
     "exercice": ex("git show HEAD~1", "Juste : la ligne df = df[df['retard'] >= 0] est celle qu'il a ajoutée.", sortie=[r"^\+df = df\[df\['retard'\] >= 0\]"],
                    sortie_aide="Ce n'est pas le bon commit : compter depuis HEAD.", requis=[(r"HEAD~1|HEAD\^", "Désigne le commit en comptant depuis HEAD (HEAD~1).")])},
]

PARCOURS = [{"id": 471, "titre": "À quoi sert Git ?", "sujet": "dépôt, git init, git status"},
            {"id": 472, "titre": "Comment enregistrer une version ?", "sujet": "git add, git commit, les trois zones"},
            {"id": 473, "titre": "Comment choisir ce qui part dans le commit ?", "sujet": "fichiers modifiés, git commit -a"},
            {"id": 474, "titre": "Comment relire l'historique ?", "sujet": "git log, git show, HEAD~1"}]

if __name__ == "__main__":
    pb = verifier(L, EXOS)
    for p in pb:
        print("PROBLÈME", p)
    if pb:
        sys.exit(1)
    ecrire(L, EXOS, PARCOURS, ETAPE, TITRE, BUT, apres=462)
