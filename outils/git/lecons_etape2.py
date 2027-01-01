"""Git, étapes 2 et 3 : voir et défaire (481 à 484), puis les branches et GitHub (491 à 494).
Pour régénérer et vérifier avec le vrai Git : python3 outils/git/lecons_etape2.py"""
import sys

from commun import ecrire, ex, lecon as _lecon, verifier

DEUX_FICHIERS = 'git init\necho "# Retards de livraison" > README.md\necho "import pandas as pd" > analyse.py'
PREMIER_ETAT = DEUX_FICHIERS + '\ngit add .\ngit commit -m "Premier état du projet"'
AVEC_LECTURE = PREMIER_ETAT + '\necho "df = pd.read_csv(\'retards.csv\')" >> analyse.py\ngit commit -am "Lit les données"'
HISTOIRE = (PREMIER_ETAT.replace("Premier état du projet", "Ajouter le README et le script") +
            '\necho "df = pd.read_csv(\'retards.csv\')" >> analyse.py\ngit commit -am "Lit les données"'
            '\necho "df = df[df[\'retard\'] >= 0]" >> analyse.py\ngit commit -am "Enlève les retards négatifs"'
            '\necho "print(df[\'retard\'].mean())" >> analyse.py\ngit commit -am "Calcule le retard moyen"')
AVEC_BRANCHE = HISTOIRE + '\ngit switch -c essai-mediane\necho "print(df[\'retard\'].median())" >> analyse.py\ngit commit -am "Essaie la médiane"\ngit switch main'
AVEC_RAPPORT = HISTOIRE + '\ngit switch -c rapport\necho "## Résultats : 12 minutes de retard en moyenne" >> README.md\ngit commit -am "Ajoute les résultats au README"\ngit switch main'
FICHIER_SEUIL = "import pandas as pd\ndf = pd.read_csv('retards.csv')\ndf = df[df['retard'] {op}]\nprint(df['retard'].mean())\n"
CONFLIT = (HISTOIRE + "\ngit switch -c seuil\ncat > analyse.py <<'EOF'\n" + FICHIER_SEUIL.format(op=">= 5") + "EOF\ngit commit -am \"Seuil de 5 minutes\""
           "\ngit switch main\ncat > analyse.py <<'EOF'\n" + FICHIER_SEUIL.format(op="> 0") + "EOF\ngit commit -am \"Garde seulement les retards positifs\"")
CONFLIT_README = (HISTOIRE + '\ngit switch -c auteur\necho "Auteur : Awa" >> README.md\ngit commit -am "Ajoute Awa comme autrice"'
                  '\ngit switch main\necho "Auteur : Karim" >> README.md\ngit commit -am "Ajoute Karim comme auteur"')

L2, L3, EXOS = [], [], {}


def E(fr, morceaux=(), sans=""):
    return {"fr": fr, "morceaux": [list(m) for m in morceaux], "sans": sans}


def D(avant, ligne, question, choix, bon):
    return {"avant": avant, "ligne": ligne, "question": question, "choix": [list(c) for c in choix], "bon": bon}


def X(titre, consigne, indice, solution, pourquoi, exercice, code=None):
    return {"titre": titre, "consigne": consigne, "indice": indice, "solution": solution, "pourquoi": pourquoi, "exercice": exercice, **({"code": code} if code else {})}


# ================================================================ 481 · git diff
C481 = 'echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\ngit diff\ngit add analyse.py\ngit diff\ngit diff --staged\ngit commit -m "Lit les données"'
L2.append(_lecon(9, id=481, numero=1, titre="Qu'est-ce qui a changé depuis le dernier commit ?", sujet="git diff, git diff --staged",
    git={"preparer": PREMIER_ETAT},
    intro="Avant d'enregistrer, on relit. git diff montre, ligne par ligne, ce qui a changé dans les fichiers depuis le dernier commit : en vert ce qui est ajouté (+), en rouge ce qui est retiré (−). "
          "git diff --staged montre ce qui est déjà dans la zone d'attente, c'est-à-dire exactement ce que contiendra le prochain commit.",
    deja="git add, git commit et git status. Le dépôt a déjà un commit, avec README.md et analyse.py.",
    nouveau="git diff, git diff --staged, et la lecture d'un diff (+ et −).",
    code=C481,
    explications={
        "1": E("Ajouter une ligne à la fin de analyse.py : le script lit maintenant les données.", [["echo \"…\" >> fichier", "ajoute une ligne à la fin"]], "il n'y a aucun changement à regarder."),
        "2": E("git diff montre la différence entre le dossier et le dernier commit. La ligne qui commence par + est celle qu'on vient d'ajouter.", [["git diff", "ce qui a changé, pas encore dans la zone d'attente"], ["+", "une ligne ajoutée"], ["−", "une ligne retirée"], ["@@ -1 +1,2 @@", "où se trouve le changement dans le fichier"]], "on enregistrerait sans relire ce qu'on a changé."),
        "3": E("Met la modification dans la zone d'attente.", [["git add", "prépare le prochain commit"]], "le changement ne partirait pas dans le commit."),
        "4": E("git diff ne montre plus rien : il compare le dossier à la zone d'attente, et ils sont maintenant identiques.", [["rien à l'écran", "aucune différence entre le dossier et la zone d'attente"]], "on ne verrait pas que git diff a changé de sens après git add."),
        "5": E("git diff --staged compare la zone d'attente au dernier commit : c'est exactement ce qui partira dans le prochain commit.", [["--staged", "ce qui est dans la zone d'attente (on écrit aussi --cached)"]], "on ne vérifie pas ce qu'on va enregistrer."),
        "6": E("Enregistrer le changement, maintenant relu.", [["git commit -m", "la photo, avec son message"]], "le changement n'est dans aucun commit."),
    },
    deviner=[
        D("analyse.py a une ligne de plus que dans le dernier commit.", "git diff", "Comment git diff montre-t-il cette ligne ?",
          [("Précédée d'un +", "Oui : + pour une ligne ajoutée, − pour une ligne retirée. Une ligne modifiée apparaît comme une ligne retirée suivie d'une ligne ajoutée."),
           ("En entier, avec tout le fichier", "Non : git diff ne montre que ce qui change, et quelques lignes autour pour se repérer."),
           ("Il ne montre rien : le fichier n'est pas dans la zone d'attente", "Non : c'est justement ce que montre git diff tout court.")], 0),
        D("On vient de faire git add analyse.py.", "git diff", "Que montre git diff maintenant ?",
          [("La même chose qu'avant", "Non : git diff compare le dossier à la zone d'attente, et la modification y est maintenant."),
           ("Rien", "Oui : le dossier et la zone d'attente sont identiques. Pour voir ce qui va partir, c'est git diff --staged."),
           ("Une erreur", "Non : il n'y a simplement aucune différence.")], 1),
        D("On veut vérifier exactement ce que contiendra le prochain commit.", "git diff --staged", "Quelle commande ?",
          [("git diff", "Non : elle montre ce qui n'est pas encore dans la zone d'attente."),
           ("git diff --staged", "Oui : la zone d'attente comparée au dernier commit. C'est le bon réflexe juste avant git commit."),
           ("git log", "Non : git log montre les commits déjà faits.")], 1),
    ],
    completer={"consigne": "Remplir ce qui manque pour relire la modification, avant et après git add.",
               "code": C481.replace("git diff\ngit add", "git ___\ngit add", 1).replace("git diff --staged", "git diff --___"),
               "trous": [{"ok": ["diff"], "indice": "Premier trou : la commande qui montre ce qui a changé."},
                         {"ok": ["staged", "cached"], "indice": "Deuxième trou : l'option qui montre la zone d'attente."}],
               "bravo": "C'est juste : relire avant d'enregistrer, c'est ce qui évite les commits qui cassent tout."},
    reparer=[{"consigne": "Ce code refuse d'enregistrer : « no changes added to commit ». Il manque une étape.",
              "code": 'echo "df = pd.read_csv(\'retards.csv\')" >> analyse.py\ngit diff\ngit commit -m "Lit les données"',
              "exercice": ex(C481, "Réparé : git commit n'enregistre que la zone d'attente. Sans git add, il n'y avait rien à enregistrer.")}],
    ecrire={"consigne": "Ajouter à README.md la ligne Analyse des retards de livraison. Regarder le changement avec git diff, le mettre dans la zone d'attente, vérifie avec git diff --staged, puis l'enregistrer avec le message « Décrit le projet ».",
            "indices": ["echo \"Analyse des retards de livraison\" >> README.md", "git diff, puis git add README.md, puis git diff --staged.", "git commit -m \"Décrit le projet\""],
            "exercice": ex('echo "Analyse des retards de livraison" >> README.md\ngit diff\ngit add README.md\ngit diff --staged\ngit commit -m "Décrit le projet"',
                           "C'est juste : on a relu le changement deux fois avant de l'enregistrer.", sortie=[r"^\+Analyse des retards de livraison"],
                           messages=[None, r"Décrit le projet"], requis=[(r"git diff (--staged|--cached)", "Vérifier la zone d'attente avec git diff --staged avant le commit.")])},
))
EXOS[481] = [
    X("Le résumé des changements", "Ajouter deux lignes à analyse.py : df = df.dropna() puis print(len(df)). Afficher ensuite seulement le résumé des changements (combien de fichiers et de lignes), sans le détail.",
      "git diff --stat", 'echo "df = df.dropna()" >> analyse.py\necho "print(len(df))" >> analyse.py\ngit diff --stat',
      "--stat donne un résumé : pratique pour voir l'ampleur d'un changement avant de le relire en détail.",
      ex('echo "df = df.dropna()" >> analyse.py\necho "print(len(df))" >> analyse.py\ngit diff --stat', "Juste : 1 fichier, 2 lignes ajoutées.",
         sortie=[r"1 file changed, 2 insertions"], sortie_aide="Terminer par git diff --stat.")),
    X("Entre deux commits", "Afficher ce qui a changé entre l'avant-dernier commit et le dernier.", "git diff HEAD~1 HEAD",
      "git diff HEAD~1 HEAD", "git diff accepte deux commits : il montre ce qui a changé de l'un à l'autre.",
      ex("git diff HEAD~1 HEAD", "Juste : le dernier commit a ajouté le calcul de la moyenne.", preparer=HISTOIRE,
         sortie=[r"^\+print\(df\['retard'\]\.mean\(\)\)"], sortie_aide="Comparer HEAD~1 et HEAD.", requis=[(r"HEAD~1|HEAD\^", "Désigne l'avant-dernier commit avec HEAD~1.")])),
]

# ================================================================ 482 · git restore
C482 = 'echo "df = df.drop(columns=\'retard\')" >> analyse.py\ngit status\ngit restore analyse.py\ncat analyse.py\necho "mes notes" > brouillon.txt\ngit add .\ngit restore --staged brouillon.txt\ngit status'
L2.append(_lecon(9, id=482, numero=2, titre="Comment annuler une modification ?", sujet="git restore, git restore --staged",
    git={"preparer": AVEC_LECTURE},
    intro="On a cassé un fichier, ou mis dans la zone d'attente quelque chose qu'on ne voulait pas enregistrer. git restore remet un fichier comme il était au dernier commit. "
          "git restore --staged le retire de la zone d'attente, sans toucher au travail.",
    deja="git diff, git add et git status.",
    nouveau="git restore pour annuler une modification, git restore --staged pour vider la zone d'attente.",
    code=C482,
    explications={
        "1": E("Une erreur : cette ligne supprimerait la colonne retard, celle qu'on veut justement étudier.", [], "il n'y a rien à annuler."),
        "2": E("analyse.py est « modified » : il diffère du dernier commit.", [["modified", "modifié depuis le dernier commit"]], "on ne voit pas ce qui a changé."),
        "3": E("Remet analyse.py exactement comme dans le dernier commit. La ligne fautive disparaît.", [["git restore fichier", "annule les modifications pas encore enregistrées"]], "la ligne fautive resterait dans le script."),
        "4": E("Le script a retrouvé ses deux lignes.", [["cat", "affiche le contenu du fichier"]], "on ne vérifie pas le résultat."),
        "5": E("Un fichier de notes personnelles, qu'on ne veut pas dans le projet.", [], "il n'y aurait rien à retirer de la zone d'attente."),
        "6": E("git add . met tout dans la zone d'attente, y compris le brouillon : c'est l'erreur classique.", [["git add .", "ajoute tout le dossier"]], "on ne verrait pas le piège de git add ."),
        "7": E("Retirer brouillon.txt de la zone d'attente. Le fichier reste dans le dossier, intact.", [["git restore --staged", "sort de la zone d'attente, sans rien effacer"]], "le brouillon partirait dans le prochain commit."),
        "8": E("brouillon.txt est de nouveau non suivi, et la zone d'attente est vide.", [], "on ne vérifie pas que la zone d'attente est propre."),
    },
    deviner=[
        D("analyse.py contient une ligne qu'on n'a jamais enregistrée.", "git restore analyse.py", "Que devient cette ligne ?",
          [("Elle est perdue pour de bon", "Oui : elle n'était dans aucun commit, Git ne peut pas la retrouver. git restore est une des rares commandes qui effacent le travail."),
           ("Elle part dans un commit", "Non : git restore ne crée aucun commit."),
           ("Elle est mise de côté", "Non : pour mettre de côté, c'est git stash.")], 0),
        D("brouillon.txt est dans la zone d'attente.", "git restore --staged brouillon.txt", "Que devient le fichier ?",
          [("Il est supprimé", "Non : --staged ne touche qu'à la zone d'attente."),
           ("Il reste dans le dossier, mais ne partira pas dans le commit", "Oui : le travail est intact, seule la préparation du commit change."),
           ("Il est enregistré", "Non : rien n'est enregistré sans commit.")], 1),
        D("On a écrasé README.md avec echo \"oups\" > README.md.", "git restore README.md", "Peut-on le récupérer ?",
          [("Oui, comme il était au dernier commit", "Oui : la version enregistrée est dans le dépôt. Ce qu'on n'avait pas enregistré, en revanche, est perdu."),
           ("Non, jamais", "Non : le dernier commit en garde une copie."),
           ("Seulement s'il était sur GitHub", "Non : le dépôt local suffit.")], 0),
    ],
    completer={"consigne": "Remplir ce qui manque pour annuler la modification, puis vider la zone d'attente.",
               "code": C482.replace("git restore analyse.py", "git ___ analyse.py").replace("git restore --staged brouillon.txt", "git restore --___ brouillon.txt"),
               "trous": [{"ok": ["restore"], "indice": "Premier trou : la commande qui remet un fichier comme au dernier commit."},
                         {"ok": ["staged"], "indice": "Deuxième trou : l'option qui agit seulement sur la zone d'attente."}],
               "bravo": "C'est juste : on sait revenir en arrière avant d'enregistrer."},
    reparer=[{"consigne": "Ce code ne plante pas, mais la ligne fautive est toujours dans analyse.py à la fin. Regarder la ligne 3.",
              "code": C482.replace("git restore analyse.py", "git restore --staged analyse.py"),
              "exercice": ex(C482, "Réparé : --staged ne s'occupe que de la zone d'attente. Pour annuler la modification du fichier lui-même, c'est git restore tout court.")}],
    ecrire={"consigne": "Écraser README.md par erreur avec echo \"oups\" > README.md, l'afficher avec cat, puis récupérer la dernière version enregistrée et l'afficher de nouveau.",
            "indices": ["echo \"oups\" > README.md, puis cat README.md", "git restore README.md", "Terminer par cat README.md."],
            "exercice": ex('echo "oups" > README.md\ncat README.md\ngit restore README.md\ncat README.md', "C'est juste : la version enregistrée a sauvé.",
                           sortie=[r"^# Retards de livraison"], sortie_aide="Afficher README.md à la fin, avec cat.", requis=[(r"git restore README\.md", "Récupérer le fichier avec git restore README.md.")])},
))
EXOS[482] = [
    X("Trop vite dans la zone d'attente", "analyse.py est modifié et déjà dans la zone d'attente, mais on ne veut pas encore l'enregistrer. Le retirer de la zone d'attente, sans perdre la modification, puis vérifier avec git status.",
      "git restore --staged analyse.py", "git restore --staged analyse.py\ngit status",
      "La modification est toujours dans le dossier : on l'enregistrera plus tard.",
      ex("git restore --staged analyse.py\ngit status", "Juste : la zone d'attente est vide, et le travail est intact.",
         preparer=AVEC_LECTURE + '\necho "df = df.dropna()" >> analyse.py\ngit add analyse.py',
         pieges=[("git restore analyse.py\ngit status", "La modification a disparu : git restore sans --staged a effacé le changement. Pour seulement vider la zone d'attente, ajouter --staged.")])),
    X("Une version plus ancienne", "Remettre analyse.py comme il était au commit « Lit les données » (deux commits avant HEAD), sans créer de commit. L'afficher ensuite.",
      "git restore --source=HEAD~2 analyse.py", "git restore --source=HEAD~2 analyse.py\ncat analyse.py",
      "--source choisit le commit d'où vient la version. Rien n'est enregistré : on peut encore changer d'avis.",
      ex("git restore --source=HEAD~2 analyse.py\ncat analyse.py", "Juste : le script n'a plus que deux lignes, et l'historique n'a pas bougé.", preparer=HISTOIRE,
         requis=[(r"--source[= ]\S+", "Choisir le commit d'origine avec --source=HEAD~2.")])),
]

# ================================================================ 483 · git revert et --amend
C483 = 'git log --oneline\ngit revert --no-edit HEAD\ncat analyse.py\necho "print(len(df))" >> analyse.py\ngit commit -am "Compte les livraison"\ngit commit --amend -m "Compte les livraisons"\ngit log --oneline -n 3'
L2.append(_lecon(9, id=483, numero=3, titre="Comment défaire un commit déjà enregistré ?", sujet="git revert, git commit --amend",
    git={"preparer": HISTOIRE},
    intro="Un commit est enregistré, et il était faux. Deux outils. git revert crée un nouveau commit qui fait exactement l'inverse : l'historique reste intact, c'est sans danger même si le commit est déjà partagé. "
          "git commit --amend corrige le dernier commit (son message, un fichier oublié), mais seulement s'il n'est pas encore partagé.",
    deja="git log, git show et HEAD~1.",
    nouveau="git revert pour annuler un commit proprement, git commit --amend pour corriger le dernier.",
    code=C483,
    explications={
        "1": E("L'historique : 4 commits, le dernier calcule la moyenne.", [["git log --oneline", "un commit par ligne"]], "on ne sait pas quel commit annuler."),
        "2": E("Créer un nouveau commit, « Revert … », qui retire la ligne ajoutée par le dernier commit. Rien n'est effacé de l'historique.", [["git revert HEAD", "annule le dernier commit avec un nouveau commit"], ["--no-edit", "garde le message proposé par Git"]], "le calcul faux resterait dans le script."),
        "3": E("La ligne print(...mean()) a disparu du script.", [], "on ne vérifie pas l'effet du revert."),
        "4": E("On ajoute un nouveau calcul.", [], "il n'y aurait rien à enregistrer."),
        "5": E("Un commit, avec une faute dans le message : « livraison » sans s.", [["-am", "ajoute les fichiers déjà suivis, et donne le message"]], "il n'y aurait pas de faute à corriger."),
        "6": E("Corriger le message du dernier commit. Git remplace ce commit par un nouveau, avec un nouvel identifiant.", [["--amend", "refait le dernier commit"], ["nouvel identifiant", "le commit d'avant n'existe plus dans l'historique"]], "la faute resterait dans l'historique."),
        "7": E("Les 3 derniers commits : le revert, puis le commit au message corrigé. L'ancien message n'apparaît plus.", [["-n 3", "seulement les 3 derniers"]], "on ne vérifie pas le résultat."),
    },
    deviner=[
        D("Le commit « Calcule le retard moyen » est déjà sur GitHub, et les collègues l'ont récupéré.", "git revert --no-edit HEAD", "Pourquoi git revert plutôt que d'effacer le commit ?",
          [("Parce qu'il ajoute un commit au lieu de réécrire l'historique : chez les collègues, rien ne casse", "Oui : tout le monde garde le même historique, avec un commit de plus. C'est la seule façon sûre d'annuler un commit partagé."),
           ("Parce que c'est plus rapide", "Non : la vitesse n'y est pour rien."),
           ("Parce qu'on ne peut pas effacer un commit", "Si, avec git reset, mais ça réécrit l'historique et casse le travail des autres.")], 0),
        D("Après git revert, combien de commits dans l'historique ?", "git log --oneline", "Avant, il y en avait 4.",
          [("3", "Non : revert n'enlève rien."),
           ("5 : les 4 d'avant, plus le commit qui annule", "Oui : l'erreur et sa correction restent visibles, ce qui est utile pour comprendre plus tard."),
           ("4", "Non : revert crée un commit.")], 1),
        D("On a fait un commit il y a cinq minutes, pas encore partagé, avec une faute dans le message.", "git commit --amend -m \"…\"", "Est-ce une bonne idée ?",
          [("Oui : le commit n'est pas encore partagé, le corriger ne gêne personne", "Oui : --amend remplace le dernier commit. Tant qu'il est seulement en local, c'est parfait."),
           ("Non, jamais", "Non : c'est justement l'usage normal de --amend."),
           ("Oui, même s'il est déjà sur GitHub", "Non : il faudrait forcer l'envoi, et les collègues auraient deux versions du même commit.")], 0),
    ],
    completer={"consigne": "Remplir ce qui manque : annuler le dernier commit, puis corriger un message.",
               "code": C483.replace("git revert --no-edit HEAD", "git ___ --no-edit HEAD").replace("git commit --amend -m", "git commit --___ -m"),
               "trous": [{"ok": ["revert"], "indice": "Premier trou : la commande qui annule un commit avec un nouveau commit."},
                         {"ok": ["amend"], "indice": "Deuxième trou : l'option qui refait le dernier commit."}],
               "bravo": "C'est juste : annuler sans danger, et corriger tant que c'est encore en local."},
    reparer=[{"consigne": "Ce code refuse de corriger le message. Lire l'erreur.",
              "code": C483.replace("git commit --amend -m", "git commit --ammend -m"),
              "exercice": ex(C483, "Réparé : --amend, avec un seul m. Git a reconnu que l'option n'existait pas.")}],
    ecrire={"consigne": "Le dernier commit, « Calcule le retard moyen », est faux, et il est déjà partagé. Annule-le proprement, sans réécrire l'historique, puis affiche analyse.py.",
            "indices": ["Un nouveau commit qui fait l'inverse : git revert.", "git revert --no-edit HEAD", "Terminer par cat analyse.py."],
            "exercice": ex("git revert --no-edit HEAD\ncat analyse.py", "C'est juste : le calcul a disparu, et l'historique garde la trace de l'erreur et de sa correction.",
                           interdits=[(r"git reset", "git reset réécrit l'historique : pour un commit déjà partagé, utilise git revert.")])},
))
EXOS[483] = [
    X("Une faute dans le message", "Le dernier commit s'appelle « Afiche la taille ». Corriger son message en « Affiche la taille », sans créer de nouveau commit.",
      "git commit --amend -m \"…\"", 'git commit --amend -m "Affiche la taille"',
      "--amend remplace le dernier commit : l'historique a toujours 5 commits, avec le bon message.",
      ex('git commit --amend -m "Affiche la taille"', "Juste : le message est corrigé.", preparer=HISTOIRE + '\necho "print(df.shape)" >> analyse.py\ngit commit -am "Afiche la taille"',
         messages=[None, None, None, None, r"^Affiche la taille$"])),
    X("Le fichier oublié", "On a fait le commit « Affiche la taille », mais oublié d'y mettre la modification de README.md. L'ajouter à ce même commit, sans changer son message.",
      "git add README.md, puis git commit --amend --no-edit", "git add README.md\ngit commit --amend --no-edit",
      "--no-edit garde le message. Le commit contient maintenant les deux fichiers.",
      ex("git add README.md\ngit commit --amend --no-edit", "Juste : un seul commit, complet.",
         preparer=HISTOIRE + '\necho "print(df.shape)" >> analyse.py\ngit commit -am "Affiche la taille"\necho "## Résultats" >> README.md',
         pieges=[('git add README.md\ngit commit -m "Ajoute README"', "On a créé un nouveau commit : il fallait compléter le dernier, avec --amend.")])),
]

# ================================================================ 484 · .gitignore
C484 = ('echo "id,retard" > donnees.csv\nmkdir __pycache__\necho "cache" > __pycache__/analyse.pyc\necho "CLE_API=abc123" > .env\ngit status\n'
        'echo ".env" > .gitignore\necho "__pycache__/" >> .gitignore\necho "*.csv" >> .gitignore\ngit status\ngit add .gitignore\ngit commit -m "Ignore les données, le cache et les secrets"')
L2.append(_lecon(9, id=484, numero=4, titre="Comment dire à Git d'ignorer des fichiers ?", sujet=".gitignore",
    git={"preparer": PREMIER_ETAT},
    intro="Un projet data contient des fichiers qui n'ont rien à faire dans Git : les données (lourdes, parfois personnelles), le cache de Python, et surtout les secrets, comme une clé d'API. "
          "Le fichier .gitignore liste ce que Git doit ignorer : ces fichiers n'apparaissent plus dans git status, et git add . ne les prend plus.",
    deja="git status, git add et git commit.",
    nouveau="Le fichier .gitignore, ses motifs (*.csv, dossier/), et pourquoi on n'enregistre jamais un secret.",
    code=C484,
    explications={
        "1": E("Un fichier de données.", [], "il n'y aurait pas de données à ignorer."),
        "2": E("Le dossier de cache que Python crée tout seul.", [], "il n'y aurait pas de cache à ignorer."),
        "3": E("Un fichier de cache, à l'intérieur.", [], "le dossier resterait vide, et Git ignore les dossiers vides."),
        "4": E("Un fichier de secrets : une clé d'API. Il ne doit jamais partir sur Git.", [[".env", "le fichier habituel des variables secrètes"]], "il n'y aurait pas de secret à protéger."),
        "5": E("Trois éléments non suivis, que Git propose d'ajouter. Un git add . les prendrait tous, y compris la clé.", [], "on ne verrait pas le danger."),
        "6": E("Créer .gitignore avec une première règle : ignorer .env.", [[".gitignore", "la liste de ce que Git doit ignorer, une règle par ligne"]], "le fichier de secrets resterait visible."),
        "7": E("Ignorer tout le dossier de cache.", [["__pycache__/", "le / final désigne un dossier"]], "le cache resterait visible."),
        "8": E("Ignorer tous les fichiers .csv.", [["*.csv", "* veut dire « n'importe quel nom »"]], "les données resteraient visibles."),
        "9": E("Seul .gitignore reste visible : les données, le cache et la clé ont disparu de la liste.", [], "on ne vérifie pas que les règles marchent."),
        "10": E("On enregistre .gitignore lui-même : toute l'équipe aura les mêmes règles.", [], "les collègues n'auraient pas les règles."),
        "11": E("Le commit qui enregistre les règles.", [], "les règles ne seraient pas partagées."),
    },
    deviner=[
        D("Le dossier contient .env, avec une clé d'API.", "echo \".env\" > .gitignore", "Pourquoi l'ignorer ?",
          [("Parce qu'un dépôt partagé, ou publié sur GitHub, donnerait la clé à tout le monde", "Oui : des robots fouillent GitHub à la recherche de clés. Une clé publiée doit être considérée comme volée et changée."),
           ("Parce qu'il est trop gros", "Non : c'est une question de sécurité, pas de taille."),
           ("Pour aller plus vite", "Non.")], 0),
        D("La règle *.csv est dans .gitignore.", "echo \"*.csv\" >> .gitignore", "Quels fichiers sont ignorés ?",
          [("Seulement un fichier appelé *.csv", "Non : * remplace n'importe quel nom."),
           ("Tous les fichiers qui finissent par .csv, dans tous les dossiers", "Oui : donnees.csv, sortie/resultats.csv… Pour un dossier seulement, on écrit par exemple donnees/*.csv."),
           ("Tous les fichiers", "Non : seulement ceux qui finissent par .csv.")], 1),
        D("donnees.csv a déjà été enregistré dans un commit, avant d'écrire la règle *.csv.", ".gitignore", "Git l'ignore-t-il maintenant ?",
          [("Oui, tout de suite", "Non : .gitignore ne concerne que les fichiers non suivis."),
           ("Non : un fichier déjà suivi le reste ; il faut d'abord git rm --cached donnees.csv", "Oui : --cached arrête le suivi sans supprimer le fichier du dossier."),
           ("Git le supprime", "Non : Git ne supprime jamais un fichier à cause de .gitignore.")], 1),
    ],
    completer={"consigne": "Remplir ce qui manque : la première règle, puis l'ajout de .gitignore.",
               "code": C484.replace('echo ".env" > .gitignore', 'echo "___" > .gitignore').replace("git add .gitignore", "git ___ .gitignore"),
               "trous": [{"ok": [".env"], "indice": "Premier trou : le fichier de secrets."},
                         {"ok": ["add"], "indice": "Deuxième trou : on prépare .gitignore pour le commit."}],
               "bravo": "C'est juste : ce .gitignore va dans presque tous les projets data."},
    reparer=[{"consigne": "Ce code ne plante pas, mais les données, le cache et la clé restent visibles. Regarder le nom du fichier de règles.",
              "code": C484.replace('> .gitignore', '> gitignore').replace('>> .gitignore', '>> gitignore').replace("git add .gitignore", "git add gitignore"),
              "exercice": ex(C484, "Réparé : le fichier doit s'appeler exactement .gitignore, avec le point au début. Sans lui, Git ne le lit pas.")}],
    ecrire={"consigne": "Le projet produit un journal rapport.log et un dossier sortie/ plein de graphiques. Écrire un .gitignore qui ignore tous les fichiers .log et le dossier sortie, puis l'enregistrer avec le message « Ignore les journaux et les sorties ».",
            "indices": ["Deux règles : *.log et sortie/", "echo \"*.log\" > .gitignore, puis echo \"sortie/\" >> .gitignore", "git add .gitignore, puis git commit -m \"…\""],
            "exercice": ex('echo "*.log" > .gitignore\necho "sortie/" >> .gitignore\ngit add .gitignore\ngit commit -m "Ignore les journaux et les sorties"',
                           "C'est juste : les journaux et les sorties ne viendront plus encombrer le dépôt.",
                           preparer=PREMIER_ETAT + '\necho "démarrage" > rapport.log\nmkdir sortie\necho "image" > sortie/graphique.png',
                           requis=[(r"\*\.log", "Ignorer tous les journaux avec la règle *.log."), (r"sortie/?", "Ignorer le dossier sortie.")],
                           contenu_libre=[".gitignore"], photos_libres=True, messages=[None, r"journaux"])},
))
EXOS[484] = [
    X("Un fichier déjà suivi", "donnees.csv a été enregistré par erreur dans un commit. Arrêter de le suivre sans le supprimer du dossier, ajoute la règle *.csv dans .gitignore, et enregistrer le tout avec le message « Ne suit plus les données ».",
      "git rm --cached donnees.csv, puis le .gitignore, puis git add .gitignore et le commit.",
      'git rm --cached donnees.csv\necho "*.csv" > .gitignore\ngit add .gitignore\ngit commit -m "Ne suit plus les données"',
      "Le fichier reste dans le dossier, mais n'est plus dans les prochains commits. Attention : il reste dans les anciens commits, ce qui compte pour un secret.",
      ex('git rm --cached donnees.csv\necho "*.csv" > .gitignore\ngit add .gitignore\ngit commit -m "Ne suit plus les données"', "Juste : donnees.csv n'est plus suivi, et il est toujours là.",
         preparer=PREMIER_ETAT + '\necho "id,retard" > donnees.csv\ngit add donnees.csv\ngit commit -m "Ajoute les données"',
         pieges=[('rm donnees.csv\necho "*.csv" > .gitignore\ngit add .\ngit commit -m "Ne suit plus les données"', "On a supprimé le fichier du dossier : git rm --cached arrête le suivi sans rien effacer.")])),
    X("Tout sauf un exemple", "Ignorer tous les fichiers .csv, sauf exemple.csv, qu'on veut garder dans le projet. Enregistrer .gitignore et exemple.csv avec le message « Garde seulement l'exemple ».",
      "Une règle qui commence par ! fait une exception : !exemple.csv",
      'echo "*.csv" > .gitignore\necho "!exemple.csv" >> .gitignore\ngit add .gitignore exemple.csv\ngit commit -m "Garde seulement l\'exemple"',
      "Le ! crée une exception à la règle d'au-dessus : l'ordre des lignes compte.",
      ex('echo "*.csv" > .gitignore\necho "!exemple.csv" >> .gitignore\ngit add .gitignore exemple.csv\ngit commit -m "Garde seulement l\'exemple"', "Juste : seul l'exemple est enregistré.",
         preparer=PREMIER_ETAT + '\necho "id,retard" > donnees.csv\necho "id,retard" > exemple.csv', requis=[(r"!exemple\.csv", "Ajouter l'exception !exemple.csv.")])),
]

# ================================================================ 491 · les branches
C491 = 'git branch\ngit switch -c essai-mediane\necho "print(df[\'retard\'].median())" >> analyse.py\ngit commit -am "Essaie la médiane"\ngit log --oneline -n 2\ngit switch main\ncat analyse.py\ngit branch'
L3.append(_lecon(10, id=491, numero=1, titre="Comment essayer une idée sans casser main ?", sujet="git branch, git switch -c",
    git={"preparer": HISTOIRE},
    intro="On veut essayer la médiane à la place de la moyenne, sans toucher à la version qui marche. Une branche est une ligne d'histoire à part : on y fait les commits, et main ne bouge pas. "
          "Si l'idée est bonne, on la rapatrie (leçon suivante) ; sinon, on supprime la branche.",
    deja="git commit, git log et git diff.",
    nouveau="git branch, git switch -c pour créer une branche et y aller, git switch pour changer de branche.",
    code=C491,
    explications={
        "1": E("La liste des branches : il n'y a que main, et l'étoile dit qu'on est dessus.", [["git branch", "la liste des branches"], ["*", "la branche où on est"]], "on ne sait pas où on est."),
        "2": E("Créer la branche essai-mediane et aller dessus. Elle part du même commit que main.", [["git switch -c nom", "crée une branche et y va"], ["branche", "une étiquette qui avance avec les commits"]], "les essais iraient directement dans main."),
        "3": E("Un essai : calculer la médiane.", [], "il n'y aurait rien à essayer."),
        "4": E("Le commit va dans essai-mediane. main, elle, n'a pas bougé.", [], "l'essai ne serait pas enregistré."),
        "5": E("Les 2 derniers commits de la branche : l'essai est au-dessus.", [], "on ne voit pas où est le commit."),
        "6": E("Revient sur main. Git remet les fichiers comme dans main.", [["git switch main", "change de branche"]], "on resterait sur l'essai."),
        "7": E("Sur main, la ligne de la médiane n'existe pas : elle n'est que dans la branche.", [], "on ne verrait pas que les branches sont séparées."),
        "8": E("Deux branches, et l'étoile sur main.", [], "on ne vérifie pas où on est."),
    },
    deviner=[
        D("On est sur essai-mediane et on fait un commit.", "git commit -am \"Essaie la médiane\"", "Où va ce commit ?",
          [("Dans main", "Non : il va dans la branche où on est."),
           ("Dans essai-mediane seulement", "Oui : main reste comme avant. C'est tout l'intérêt."),
           ("Dans les deux", "Non : les branches avancent séparément.")], 1),
        D("On revient sur main.", "git switch main\ncat analyse.py", "La ligne de la médiane est-elle dans analyse.py ?",
          [("Oui", "Non : Git a remis le fichier comme dans main."),
           ("Non : Git change les fichiers du dossier quand on change de branche", "Oui : le dossier montre toujours la branche où on est. Le commit de l'essai n'est pas perdu, il est dans sa branche."),
           ("Le fichier a disparu", "Non : il est là, dans sa version de main.")], 1),
        D("On a modifié analyse.py sans faire de commit, et on tape git switch main.", "git switch main", "Que peut-il se passer ?",
          [("Git refuse, pour ne pas écraser la modification, si elle entre en conflit avec main", "Oui : faire un commit (ou git stash) avant de changer de branche."),
           ("La modification est perdue", "Non : Git refuse plutôt de la perdre."),
           ("Rien de spécial, jamais", "Pas toujours : si le fichier diffère entre les deux branches, Git refuse.")], 0),
    ],
    completer={"consigne": "Remplir ce qui manque : créer la branche, puis revenir sur main.",
               "code": C491.replace("git switch -c essai-mediane", "git switch ___ essai-mediane").replace("git switch main", "git ___ main"),
               "trous": [{"ok": ["-c"], "indice": "Premier trou : l'option qui crée la branche (c pour create)."},
                         {"ok": ["switch"], "indice": "Deuxième trou : la commande qui change de branche."}],
               "bravo": "C'est juste : on peut essayer toutes les idées qu'on veut sans risque pour main."},
    reparer=[{"consigne": "Ce code refuse d'aller sur la branche : elle n'existe pas encore.",
              "code": C491.replace("git switch -c essai-mediane", "git switch essai-mediane"),
              "exercice": ex(C491, "Réparé : git switch va sur une branche existante ; git switch -c la crée d'abord.")}],
    ecrire={"consigne": "Créer une branche nettoyage et aller dessus. Ajouter à analyse.py la ligne df = df.dropna() et l'enregistrer avec le message « Enlève les lignes vides ». Puis reviens sur main.",
            "indices": ["git switch -c nettoyage", "echo \"df = df.dropna()\" >> analyse.py, puis git commit -am \"…\"", "git switch main"],
            "exercice": ex('git switch -c nettoyage\necho "df = df.dropna()" >> analyse.py\ngit commit -am "Enlève les lignes vides"\ngit switch main',
                           "C'est juste : le nettoyage attend dans sa branche, et main n'a pas bougé.", requis=[(r"dropna", "Ajouter la ligne df = df.dropna().")],
                           pieges=[('git switch -c nettoyage\necho "df = df.dropna()" >> analyse.py\ngit commit -am "Enlève les lignes vides"', "On est resté sur nettoyage : revenir sur main avec git switch main.")])},
))
EXOS[491] = [
    X("Une branche sans y aller", "Créer la branche graphique, sans quitter main, puis afficher la liste des branches.", "git branch graphique, puis git branch",
      "git branch graphique\ngit branch", "git branch nom crée la branche sans y aller ; git switch -c crée et y va.",
      ex("git branch graphique\ngit branch", "Juste : deux branches, et on est toujours sur main.", sortie=[r"^\* main"], sortie_aide="Terminer par git branch.")),
    X("Une idée abandonnée", "La branche vieille-idee ne sert plus. La supprimer, puis afficher la liste des branches.", "git branch -d vieille-idee",
      "git branch -d vieille-idee\ngit branch", "-d supprime une branche déjà fusionnée (ou vide) : Git protège les commits qui seraient perdus.",
      ex("git branch -d vieille-idee\ngit branch", "Juste : il ne reste que main.", preparer=HISTOIRE + "\ngit branch vieille-idee")),
]

# ================================================================ 492 · git merge
C492 = 'echo "Équipe data, Reims" >> README.md\ngit commit -am "Ajoute l\'équipe au README"\ngit merge --no-edit essai-mediane\ngit log --oneline --graph -n 4\ngit branch -d essai-mediane\ngit branch'
L3.append(_lecon(10, id=492, numero=2, titre="Comment rapatrier une branche dans main ?", sujet="git merge, commit de fusion",
    git={"preparer": AVEC_BRANCHE},
    intro="L'essai de la médiane est concluant : on le rapatrie dans main avec git merge. Si main n'a pas bougé entre-temps, Git avance simplement l'étiquette (une avance rapide). "
          "Si main a aussi avancé, Git crée un commit de fusion, qui a deux parents : un sur chaque branche.",
    deja="Les branches, git switch et git log. La branche essai-mediane existe déjà, avec un commit, et on est sur main.",
    nouveau="git merge, l'avance rapide, le commit de fusion, et git branch -d.",
    code=C492,
    explications={
        "1": E("Pendant ce temps, main avance aussi : on complète le README.", [], "il n'y aurait pas de travail des deux côtés."),
        "2": E("Un commit sur main. Les deux branches ont maintenant chacune un commit que l'autre n'a pas.", [], "la fusion serait une simple avance rapide."),
        "3": E("Rapatrier essai-mediane dans main. Les deux branches ont avancé et touchent des fichiers différents : Git les combine et crée un commit de fusion.", [["git merge branche", "rapatrie la branche dans celle où on est"], ["--no-edit", "garde le message proposé"], ["commit de fusion", "un commit à deux parents"]], "l'essai resterait dans sa branche."),
        "4": E("Le dessin de l'historique : les deux lignes se rejoignent au commit de fusion.", [["--graph", "dessine les branches"]], "on ne voit pas la fusion."),
        "5": E("La branche a servi : on la supprime. Ses commits restent dans main.", [["git branch -d", "supprime une branche déjà fusionnée"]], "les branches finies s'accumuleraient."),
        "6": E("Il ne reste que main, qui contient tout.", [], "on ne vérifie pas le résultat."),
    },
    deviner=[
        D("Les deux branches ont avancé, chacune sur un fichier différent.", "git merge --no-edit essai-mediane", "Que fait Git ?",
          [("Il refuse", "Non : les changements ne se gênent pas."),
           ("Il crée un commit de fusion, avec deux parents", "Oui : il combine automatiquement les deux histoires."),
           ("Il garde seulement la version de main", "Non : il garde les changements des deux.")], 1),
        D("Imaginer que main n'ait pas bougé depuis la création de la branche.", "git merge essai-mediane", "Que fait Git ?",
          [("Une avance rapide : main avance jusqu'au dernier commit de la branche, sans commit de fusion", "Oui : « Fast-forward ». L'historique reste une ligne droite."),
           ("Un commit de fusion", "Non : il n'y a rien à combiner."),
           ("Un conflit", "Non : aucun changement ne s'oppose.")], 0),
        D("On tape git branch -d sur une branche qui n'a pas été fusionnée.", "git branch -d essai", "Que fait Git ?",
          [("Il la supprime", "Non : ses commits seraient perdus."),
           ("Il refuse : la branche a des commits qui ne sont nulle part ailleurs", "Oui : -d protège le travail. -D force la suppression, si on est vraiment sûr."),
           ("Il la fusionne d'abord", "Non : il ne fusionne jamais tout seul.")], 1),
    ],
    completer={"consigne": "Remplir ce qui manque : rapatrier la branche, puis la supprimer.",
               "code": C492.replace("git merge --no-edit", "git ___ --no-edit").replace("git branch -d essai-mediane", "git branch ___ essai-mediane"),
               "trous": [{"ok": ["merge"], "indice": "Premier trou : la commande qui rapatrie une branche."},
                         {"ok": ["-d"], "indice": "Deuxième trou : l'option qui supprime une branche."}],
               "bravo": "C'est juste : brancher, essayer, rapatrier, supprimer. C'est le travail quotidien avec Git."},
    reparer=[{"consigne": "Ce code refuse de supprimer la branche. Lire l'erreur : qu'a-t-on oublié de faire avant ?",
              "code": 'echo "Équipe data, Reims" >> README.md\ngit commit -am "Ajoute l\'équipe au README"\ngit branch -d essai-mediane\ngit merge --no-edit essai-mediane\ngit branch',
              "exercice": ex(C492, "Réparé : on fusionne d'abord, on supprime ensuite. Git refusait de supprimer des commits qui n'étaient nulle part ailleurs.")}],
    ecrire={"consigne": "La branche rapport ajoute les résultats au README. La rapatrier dans main, puis la supprimer.",
            "indices": ["On est déjà sur main.", "git merge rapport", "git branch -d rapport"],
            "exercice": ex("git merge rapport\ngit branch -d rapport", "C'est juste : une avance rapide, puisque main n'avait pas bougé.", preparer=AVEC_RAPPORT)},
))
EXOS[492] = [
    X("Garder la trace de la fusion", "Rapatrier la branche rapport dans main en forçant un commit de fusion, même si une avance rapide serait possible. Garder le message proposé.",
      "git merge --no-ff --no-edit rapport", "git merge --no-ff --no-edit rapport",
      "--no-ff garde dans l'historique la trace qu'il y a eu une branche : certaines équipes l'imposent.",
      ex("git merge --no-ff --no-edit rapport", "Juste : un commit de fusion, avec deux parents.", preparer=AVEC_RAPPORT)),
    X("Fusionner, puis voir le dessin", "Rapatrier essai-mediane dans main (on est sur main), puis affiche l'historique dessiné des 3 derniers commits.",
      "git merge essai-mediane, puis git log --oneline --graph -n 3", "git merge essai-mediane\ngit log --oneline --graph -n 3",
      "Ici, main n'avait pas bougé : avancer rapide, et le dessin reste une ligne droite.",
      ex("git merge essai-mediane\ngit log --oneline --graph -n 3", "Juste : une avance rapide.", preparer=AVEC_BRANCHE, sortie=[r"Essaie la médiane"], sortie_aide="Terminer par git log --oneline --graph -n 3.")),
]

# ================================================================ 493 · les conflits
RESOLU = "cat > analyse.py <<'EOF'\n" + FICHIER_SEUIL.format(op=">= 5") + "EOF"
C493 = "git merge seuil\ngit status\ncat analyse.py\n" + RESOLU + '\ngit add analyse.py\ngit commit -m "Fusionne le seuil de 5 minutes"\ngit log --oneline --graph -n 4'
L3.append(_lecon(10, id=493, numero=3, titre="Que faire en cas de conflit ?", sujet="conflit de fusion, marques <<<<<<<",
    git={"preparer": CONFLIT},
    intro="Sur main, quelqu'un a changé le filtre en « retard > 0 » ; sur la branche seuil, on l'a changé en « retard >= 5 ». Même ligne, deux versions : Git ne peut pas choisir à la place. C'est un conflit. "
          "Il marque les deux versions dans le fichier ; on garde la bonne, on enlève les marques, puis git add et git commit terminent la fusion.",
    deja="git merge et les branches. Les branches main et seuil ont changé la même ligne de analyse.py.",
    nouveau="Lire un conflit, le résoudre, et terminer la fusion. git merge --abort pour tout annuler.",
    code=C493,
    explications={
        "1": E("La fusion s'arrête : CONFLICT dans analyse.py. Git a combiné tout ce qu'il pouvait, sauf cette ligne.", [["CONFLICT", "deux branches ont changé la même ligne"]], "il n'y aurait rien à résoudre."),
        "2": E("analyse.py est « both modified » : en conflit. La fusion attend la décision.", [["Unmerged paths", "les fichiers en conflit"], ["both modified", "changé des deux côtés"]], "on ne sait pas quel fichier régler."),
        "3": E("Le fichier contient les deux versions, entre des marques : celle de main (HEAD) au-dessus de =======, celle de seuil en dessous.", [["<<<<<<< HEAD", "début de la version actuelle (main)"], ["=======", "la séparation"], [">>>>>>> seuil", "fin de la version de la branche"]], "on ne voit pas les deux versions."),
        "4": E("On réécrit le fichier tel qu'il doit être : ici, on garde le seuil de 5 minutes, et les marques disparaissent. Dans un éditeur, on supprimerait simplement les lignes en trop.", [["cat > fichier <<'EOF'", "écrit tout le fichier, jusqu'à la ligne EOF"]], "le fichier garderait les marques, et le script ne tournerait plus."),
        "10": E("git add dit à Git : « ce conflit est réglé ».", [["git add", "marque le fichier comme résolu"]], "Git considérerait que le conflit est toujours là."),
        "11": E("Le commit termine la fusion. Il a deux parents.", [], "la fusion resterait en cours."),
        "12": E("Le dessin : les deux lignes se rejoignent au commit de fusion.", [], "on ne voit pas le résultat."),
    },
    deviner=[
        D("Git affiche CONFLICT (content): Merge conflict in analyse.py.", "git merge seuil", "Que devient le reste de la fusion ?",
          [("Tout est annulé", "Non : Git a déjà combiné tout ce qui ne posait pas de problème."),
           ("Tout est fusionné, sauf les lignes en conflit, que Git laisse choisir", "Oui : la fusion est en pause, en attente de la décision."),
           ("Git choisit la version la plus récente", "Non : Git ne choisit jamais à la place.")], 1),
        D("Le fichier contient <<<<<<< HEAD, =======, >>>>>>> seuil.", "cat analyse.py", "Que faut-il faire de ces marques ?",
          [("Les laisser : Git les enlèvera", "Non : elles resteraient dans le fichier, et le script planterait."),
           ("Les enlever, en gardant la version voulue (ou un mélange des deux)", "Oui : on décide du résultat, puis on supprime les trois marques."),
           ("Supprimer tout le fichier", "Non : seules les marques et la version écartée disparaissent.")], 1),
        D("Le conflit paraît trop compliqué, on veut revenir à avant la fusion.", "git merge --abort", "Est-ce possible ?",
          [("Oui : git merge --abort remet tout comme avant le git merge", "Oui : rien n'est perdu, on peut réessayer plus tard."),
           ("Non, il faut finir", "Non : --abort existe justement pour ça."),
           ("Seulement en supprimant la branche", "Non : la branche n'est pas touchée.")], 0),
    ],
    completer={"consigne": "Remplir ce qui manque pour terminer la fusion après avoir réglé le fichier.",
               "code": C493.replace("git add analyse.py", "git ___ analyse.py").replace('git commit -m "Fusionne', 'git ___ -m "Fusionne'),
               "trous": [{"ok": ["add"], "indice": "Premier trou : la commande qui marque le fichier comme résolu."},
                         {"ok": ["commit"], "indice": "Deuxième trou : la commande qui termine la fusion."}],
               "bravo": "C'est juste : un conflit n'est pas une erreur, c'est Git qui demande de choisir."},
    reparer=[{"consigne": "Ce code refuse de terminer la fusion. Lire l'erreur : il manque une étape entre la réécriture du fichier et le commit.",
              "code": C493.replace("git add analyse.py\n", ""),
              "exercice": ex(C493, "Réparé : après avoir réglé le fichier, git add dit à Git que le conflit est résolu. Sans lui, Git refuse de terminer la fusion.")}],
    ecrire={"consigne": "Même conflit, mais cette fois on garde la version de main : df = df[df['retard'] > 0]. Lancer la fusion, réécrire analyse.py sans marques avec cette version, puis terminer la fusion avec le message « Garde les retards positifs ».",
            "indices": ["git merge seuil", "cat > analyse.py <<'EOF' … EOF, avec les quatre lignes du script et > 0 sur la troisième.", "git add analyse.py, puis git commit -m \"Garde les retards positifs\""],
            "exercice": ex("git merge seuil\ncat > analyse.py <<'EOF'\n" + FICHIER_SEUIL.format(op="> 0") + "EOF\ngit add analyse.py\ngit commit -m \"Garde les retards positifs\"",
                           "C'est juste : le conflit est réglé, et la fusion garde le choix de main.")},
))
EXOS[493] = [
    X("Garder les deux", "Les branches main et auteur ont chacune ajouté une ligne Auteur à la fin du README. Fusionner auteur, et règle le conflit en gardant une seule ligne : Auteurs : Awa et Karim. Terminer la fusion avec le message « Ajoute les deux auteurs ».",
      "Après git merge auteur, réécrire README.md avec ses deux lignes : # Retards de livraison, puis Auteurs : Awa et Karim.",
      "git merge auteur\ncat > README.md <<'EOF'\n# Retards de livraison\nAuteurs : Awa et Karim\nEOF\ngit add README.md\ngit commit -m \"Ajoute les deux auteurs\"",
      "Résoudre un conflit, ce n'est pas toujours choisir un camp : souvent, on combine les deux.",
      ex("git merge auteur\ncat > README.md <<'EOF'\n# Retards de livraison\nAuteurs : Awa et Karim\nEOF\ngit add README.md\ngit commit -m \"Ajoute les deux auteurs\"",
         "Juste : les deux contributions sont gardées.", preparer=CONFLIT_README)),
    X("Revenir en arrière", "Lancer la fusion de seuil, constate le conflit, puis annule toute la fusion pour revenir à l'état d'avant. Terminer par git status.",
      "git merge seuil, puis git merge --abort, puis git status", "git merge seuil\ngit merge --abort\ngit status",
      "--abort remet tout comme avant : utile quand le conflit demande d'en parler d'abord avec l'équipe.",
      ex("git merge seuil\ngit merge --abort\ngit status", "Juste : retour à l'état d'avant la fusion.", preparer=CONFLIT, sortie=[r"nothing to commit"], sortie_aide="Terminer par git status."),
      code="git merge seuil\n"),
]

# ================================================================ 494 · GitHub à plusieurs
C494 = ('git remote add origin https://github.com/awa/retards.git\ngit push -u origin main\ncd ..\ngit clone https://github.com/awa/retards.git collegue\ncd collegue\n'
        'echo "print(len(df))" >> analyse.py\ngit commit -am "Compte les livraisons"\ngit push\ncd ../projet\ngit pull\ngit log --oneline -n 2')
L3.append(_lecon(10, id=494, numero=4, titre="Comment travailler à plusieurs avec GitHub ?", sujet="git remote, push, clone, pull",
    git={"preparer": HISTOIRE},
    intro="GitHub garde une copie du dépôt sur internet. git push y envoie les commits ; git clone copie le dépôt chez un collègue ; git pull récupère ce que les autres ont envoyé. "
          "Ici, le GitHub est faux et tout se passe sur l'ordinateur : on joue aussi le rôle du collègue, dans le dossier ~/collegue.",
    deja="Les commits et les branches.",
    nouveau="git remote add, git push -u, git clone, git pull : le travail à plusieurs.",
    code=C494,
    explications={
        "1": E("Enregistrer l'adresse du dépôt sur GitHub, sous le nom origin.", [["git remote add origin adresse", "enregistre le serveur"], ["origin", "le nom habituel du serveur principal"]], "Git ne saurait pas où envoyer."),
        "2": E("Envoyer la branche main sur GitHub. -u relie la branche à celle de GitHub : la prochaine fois, git push suffira.", [["git push", "envoie les commits"], ["-u", "retient la branche distante, une seule fois"]], "rien ne serait sur GitHub."),
        "3": E("On sort du projet, pour jouer le collègue.", [["cd ..", "remonte d'un dossier"]], "le collègue serait dans le dossier."),
        "4": E("Le collègue copie le dépôt : tous les fichiers et tout l'historique, dans le dossier collegue.", [["git clone adresse dossier", "copie complète d'un dépôt"]], "le collègue n'aurait pas le projet."),
        "5": E("On entre dans la copie du collègue.", [], "on travaillerait au mauvais endroit."),
        "6": E("Le collègue ajoute un calcul.", [], "il n'aurait rien à envoyer."),
        "7": E("Il l'enregistre, dans sa copie.", [], "rien ne serait enregistré."),
        "8": E("Il l'envoie sur GitHub. Sa copie, venue d'un clone, sait déjà où envoyer.", [], "le dépôt ne pourrait pas le récupérer."),
        "9": E("On revient dans le projet.", [["cd ../projet", "remonte, puis entre dans projet"]], "on resterait chez le collègue."),
        "10": E("Récupérer ce qui a été envoyé sur GitHub et le fusionne dans la branche.", [["git pull", "récupère (fetch) puis fusionne (merge)"]], "on n'aurait pas le travail du collègue."),
        "11": E("Le commit du collègue est maintenant en local.", [["origin/main", "où en est main sur GitHub, vu de en local"]], "on ne vérifie pas qu'on l'a reçu."),
    },
    deviner=[
        D("On a fait 3 commits depuis le dernier git push.", "git push", "Où sont ces commits avant le push ?",
          [("Déjà sur GitHub", "Non : un commit est d'abord local."),
           ("Seulement sur l'ordinateur", "Oui : git commit enregistre en local, git push partage. On peut travailler sans internet et envoyer plus tard."),
           ("Nulle part", "Non : ils sont bien enregistrés, en local.")], 1),
        D("Un collègue arrive dans l'équipe.", "git clone https://github.com/awa/retards.git", "Que reçoit-il ?",
          [("Seulement la dernière version des fichiers", "Non : il reçoit aussi tout l'historique."),
           ("Les fichiers et tout l'historique", "Oui : chaque clone est un dépôt complet, qui peut remonter à n'importe quelle version."),
           ("Un lien vers GitHub, rien de plus", "Non : tout est copié chez lui.")], 1),
        D("Deux personnes ont modifié la même ligne, chacune de son côté. Il a poussé en premier.", "git push", "Que se passe-t-il quand on pousse ?",
          [("GitHub refuse : il faut d'abord git pull, et régler le conflit en local", "Oui : GitHub n'accepte que ce qui prolonge son historique. On récupère, on fusionne, puis on pousse."),
           ("La version écrase la sienne", "Non : GitHub protège son travail."),
           ("GitHub fusionne tout seul", "Non : c'est en local que se règlent les conflits.")], 0),
    ],
    completer={"consigne": "Remplir ce qui manque : envoyer sur GitHub, puis récupérer le travail du collègue.",
               "code": C494.replace("git push -u origin main", "git ___ -u origin main").replace("git pull", "git ___"),
               "trous": [{"ok": ["push"], "indice": "Premier trou : la commande qui envoie les commits."},
                         {"ok": ["pull"], "indice": "Deuxième trou : la commande qui récupère ceux des autres."}],
               "bravo": "C'est juste : push pour partager, pull pour récupérer. Faire git pull avant de commencer à travailler."},
    reparer=[{"consigne": "Ce code refuse d'envoyer. Git ne sait pas encore où se trouve le dépôt sur GitHub.",
              "code": C494.replace("git remote add origin https://github.com/awa/retards.git\n", ""),
              "exercice": ex(C494, "Réparé : il faut d'abord enregistrer l'adresse du serveur avec git remote add origin, une seule fois par projet.")}],
    ecrire={"consigne": "Envoyer le projet sur https://github.com/karim/retards.git : enregistrer l'adresse sous le nom origin, envoie la branche main en la reliant, puis afficher les serveurs enregistrés.",
            "indices": ["git remote add origin https://github.com/karim/retards.git", "git push -u origin main", "git remote -v"],
            "exercice": ex("git remote add origin https://github.com/karim/retards.git\ngit push -u origin main\ngit remote -v", "C'est juste : le projet est sur GitHub.",
                           sortie=[r"origin\s+https://github\.com/karim/retards\.git"], sortie_aide="Terminer par git remote -v.")},
))
EXOS[494] = [
    X("Le collègue modifie le README", "Le projet est déjà sur GitHub (origin). Jouer le collègue : cloner le dépôt dans ~/collegue, ajoute au README la ligne Relu par Karim, enregistre avec le message « Relecture », envoie. Puis reviens dans ~/projet et récupère son travail.",
      "cd .., git clone … collegue, cd collegue, echo … >> README.md, git commit -am, git push, cd ../projet, git pull.",
      'cd ..\ngit clone https://github.com/awa/retards.git collegue\ncd collegue\necho "Relu par Karim" >> README.md\ngit commit -am "Relecture"\ngit push\ncd ../projet\ngit pull',
      "Chaque copie est un dépôt complet ; GitHub sert de point de rendez-vous.",
      ex('cd ..\ngit clone https://github.com/awa/retards.git collegue\ncd collegue\necho "Relu par Karim" >> README.md\ngit commit -am "Relecture"\ngit push\ncd ../projet\ngit pull',
         "Juste : le commit « Relecture » est arrivé dans le projet.", preparer=HISTOIRE + "\ngit remote add origin https://github.com/awa/retards.git\ngit push -u origin main")),
    X("Partager une branche", "Le projet est déjà sur GitHub. Créer la branche essai, ajoute à analyse.py la ligne print(df.describe()), enregistre avec le message « Décrit les données », puis envoyer la branche essai sur GitHub en la reliant.",
      "git switch -c essai, echo … >> analyse.py, git commit -am …, git push -u origin essai",
      'git switch -c essai\necho "print(df.describe())" >> analyse.py\ngit commit -am "Décrit les données"\ngit push -u origin essai',
      "Envoyer une branche permet à un collègue de relire l'essai avant de le fusionner (sur GitHub, c'est une pull request).",
      ex('git switch -c essai\necho "print(df.describe())" >> analyse.py\ngit commit -am "Décrit les données"\ngit push -u origin essai',
         "Juste : la branche essai est sur GitHub, prête à être relue.", preparer=HISTOIRE + "\ngit remote add origin https://github.com/awa/retards.git\ngit push -u origin main")),
]

P2 = [{"id": l["id"], "titre": l["titre"], "sujet": l["sujet"]} for l in L2]
P3 = [{"id": l["id"], "titre": l["titre"], "sujet": l["sujet"]} for l in L3]

if __name__ == "__main__":
    pb = verifier(L2 + L3, EXOS)
    for p in pb:
        print("PROBLÈME", p)
    if pb:
        sys.exit(1)
    ecrire(L2, EXOS, P2, 9, "Git : voir et défaire", "Objectif : relire les changements, revenir en arrière sans danger et choisir ce que Git ignore.", apres=474)
    ecrire(L3, EXOS, P3, 10, "Git : les branches et GitHub", "Objectif : essayer une idée dans une branche, la fusionner, régler un conflit et travailler à plusieurs sur GitHub.", apres=484)
