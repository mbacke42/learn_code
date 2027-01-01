"""Leçons Terminal 841 à 843 : variables et environnement, scripts bash, programmes Python avec des arguments."""
from commun import E, D, ex, C, R, X, lecon

E5 = "Terminal : scripts et environnement"
F = "projet_livraisons/donnees/livraisons.csv"
S = ["sortie"]

# ---------------------------------------------------------------- 841 : variables
C841 = f"FICHIER={F}\necho $FICHIER\nhead -n 2 $FICHIER\nN=$(tail -n +2 $FICHIER | wc -l)\necho \"Livraisons : $N\"\nexport SEUIL=10\nenv"
L841 = lecon(841, E5, 1, "Comment ranger une valeur dans une variable ?", "NOM=valeur, $NOM, $(…), export, env",
    "Taper dix fois le même long chemin, c'est risqué. On le range une fois dans une variable : FICHIER=… (sans espace autour du =), puis $FICHIER le remplace partout. "
    "$( … ) range le résultat d'une commande. Et export rend une variable visible des programmes qu'on lance : c'est une variable d'environnement, "
    "exactement ce qu'on a passé à Docker avec -e et ce que le programme lit avec os.environ.",
    "Le tuyau et wc -l (étape « Enchaîner les commandes »).",
    "Les variables (NOM=valeur, $NOM), le résultat d'une commande avec $( … ), export et env.",
    C841,
    {"1": E("On range le chemin du fichier dans une variable.", [("FICHIER=…", "pas d'espace autour du = : sinon le terminal croit que FICHIER est une commande")],
            "il faudrait retaper le chemin à chaque fois."),
     "2": E("$FICHIER est remplacé par sa valeur avant que echo ne la voie.", [("$", "« la valeur de »")], "on ne vérifie pas ce que contient la variable."),
     "3": E("La variable marche dans n'importe quelle commande.", [], "il faudrait retaper le chemin."),
     "4": E("On range le résultat d'une commande : le nombre de livraisons.", [("$( … )", "lance la commande et met son résultat à la place")], "le nombre ne serait qu'affiché, pas gardé."),
     "5": E("Une variable dans un texte entre guillemets doubles est remplacée.", [("\"…$N…\"", "entre guillemets doubles, $N est remplacé ; entre apostrophes, non")], "on ne voit pas le résultat."),
     "6": E("Une variable d'environnement : les programmes lancés d'ici la verront.", [("export", "rend la variable visible des programmes lancés (Python, un script…)")],
            "un script Python ne verrait pas SEUIL."),
     "7": E("Les variables d'environnement : HOME, USER, PATH… et SEUIL.", [("PATH", "les dossiers où le terminal cherche les commandes"), ("HOME", "le dossier personnel")],
            "on ne voit pas l'environnement.")},
    [D("On tape VILLE = Reims, avec des espaces.", "Que se passe-t-il ?", "Quoi ?",
       [("La variable est créée", "Non."), ("Erreur : VILLE: command not found", "Oui : avec les espaces, le terminal cherche une commande VILLE."), ("VILLE vaut « = Reims »", "Non.")], 1),
     D("VILLE=Reims", "echo 'Ville : $VILLE'", "Qu'affiche-t-on ?",
       [("Ville : Reims", "Non : entre apostrophes, rien n'est remplacé."), ("Ville : $VILLE", "Oui. Avec des guillemets doubles, on aurait Reims."), ("Rien", "Non.")], 1),
     D("SEUIL=10, sans export.", "Un script Python lit os.environ.get(\"SEUIL\")", "Que reçoit-il ?",
       [("\"10\"", "Non : sans export, la variable reste dans le terminal."), ("None", "Oui : il faut export SEUIL=10."), ("10, le nombre", "Non : même exportée, ce serait du texte.")], 1)],
    C(C841, [(2, "$", "Le symbole qui donne la valeur d'une variable."), (4, "$(", "Ce qui ouvre le résultat d'une commande."), (5, "echo", "La commande qui affiche un texte."),
             (6, "export", "Le mot qui rend la variable visible des programmes.")],
      "Compléter l'utilisation des variables.", "C'est juste : une valeur rangée une fois, utilisée partout."),
    [R("La variable n'est pas créée : le terminal se plaint.", f"VILLE = Reims\ngrep $VILLE projet_livraisons/donnees/export_tms.csv",
       ex("VILLE=Reims\ngrep $VILLE projet_livraisons/donnees/export_tms.csv", "Réparé : NOM=valeur, tout collé.", verifier=S)),
     R("On veut afficher « Fichier : » suivi du chemin, mais le texte s'affiche tel quel.", f"FICHIER={F}\necho 'Fichier : $FICHIER'",
       ex(f"FICHIER={F}\necho \"Fichier : $FICHIER\"", "Réparé : entre guillemets doubles, la variable est remplacée.", verifier=S))],
    {"consigne": "Ranger le nom d'un chauffeur dans la variable CHAUFFEUR (Awa), puis dans N le nombre de ses livraisons dans livraisons.csv (avec grep -c et $( … )). "
                 "Afficher enfin : Awa : 3 livraisons, en utilisant les deux variables.",
     "indices": ["CHAUFFEUR=Awa", f"N=$(grep -c $CHAUFFEUR {F})", "echo \"$CHAUFFEUR : $N livraisons\""],
     "exercice": ex(f"CHAUFFEUR=Awa\nN=$(grep -c $CHAUFFEUR {F})\necho \"$CHAUFFEUR : $N livraisons\"", "C'est juste : deux variables, un message.", verifier=S,
                    requis=[(r"\$\(", "Ranger le nombre avec $( … )."), (r"\$CHAUFFEUR", "Utiliser $CHAUFFEUR dans la commande.")])},
    but={"phrase": "Ranger le chemin et le nombre de livraisons dans des variables, et préparer un réglage pour les programmes.", "explication": "NOM=valeur range, $NOM relit, export partage.",
         "etapes": [{"ligne": 1, "texte": "ranger le chemin", "court": "FICHIER="}, {"ligne": 4, "texte": "ranger le nombre de livraisons", "court": "N=$(…)"},
                    {"ligne": 6, "texte": "exporter SEUIL", "court": "export"}]})

S841 = [
    X("La première variable", "Ranger Tagnon dans la variable VILLE, puis afficher les livraisons de cette ville dans export_tms.csv, avec $VILLE.", "VILLE=Tagnon, puis grep $VILLE …",
      "VILLE=Tagnon\ngrep $VILLE projet_livraisons/donnees/export_tms.csv", "Changer Tagnon en Reims : la deuxième ligne reste la même.",
      ex("VILLE=Tagnon\ngrep $VILLE projet_livraisons/donnees/export_tms.csv", "Juste.", verifier=S, requis=[(r"\$VILLE", "Utiliser $VILLE dans grep.")])),
    X("Un message", "Ranger le prénom (Élève) dans PRENOM, puis afficher « Bonjour Élève ! » avec la variable.", "echo \"Bonjour $PRENOM !\"",
      "PRENOM=Élève\necho \"Bonjour $PRENOM !\"", "Les guillemets doubles gardent l'espace et le point d'exclamation dans un seul texte, et remplacent $PRENOM.",
      ex("PRENOM=Élève\necho \"Bonjour $PRENOM !\"", "Juste.", verifier=S, requis=[(r"\$PRENOM", "Utiliser $PRENOM.")])),
    X("Le résultat d'une commande", "Ranger dans NB le nombre de lignes de clients.csv (avec wc -l < fichier, qui ne donne que le nombre), puis affiche : 4 lignes.",
      "NB=$(wc -l < projet_livraisons/donnees/clients.csv)", "NB=$(wc -l < projet_livraisons/donnees/clients.csv)\necho \"$NB lignes\"",
      "< donne le fichier à lire à wc par son entrée : il n'écrit alors que le nombre, sans le nom.",
      ex("NB=$(wc -l < projet_livraisons/donnees/clients.csv)\necho \"$NB lignes\"", "Juste.", verifier=S, requis=[(r"\$\(", "Utiliser $( … ).")])),
    X("Apostrophes ou guillemets ?", "Afficher deux lignes : d'abord '$HOME' entre apostrophes, puis \"$HOME\" entre guillemets doubles.", "echo '$HOME' puis echo \"$HOME\"",
      "echo '$HOME'\necho \"$HOME\"", "Apostrophes : le texte tel quel. Guillemets doubles : les variables sont remplacées.", ex("echo '$HOME'\necho \"$HOME\"", "Juste.", verifier=S)),
    X("Une variable d'environnement", "Exporte la variable SEUIL=15, puis affiche sa ligne dans l'environnement (env, puis grep SEUIL).", "export SEUIL=15, puis env | grep SEUIL",
      "export SEUIL=15\nenv | grep SEUIL", "C'est cette ligne que Python lira avec os.environ[\"SEUIL\"], ou que Docker reçoit avec -e SEUIL=15.",
      ex("export SEUIL=15\nenv | grep SEUIL", "Juste.", verifier=S, requis=[(r"export", "Utiliser export.")])),
    X("Un rapport réglable", "Avec deux variables, CHAUFFEUR=Marc et FICHIER (le chemin de livraisons.csv), enregistre les livraisons du chauffeur dans ~/rapport_Marc.csv : le nom du fichier doit venir de la variable.",
      "grep $CHAUFFEUR $FICHIER > rapport_$CHAUFFEUR.csv", f"CHAUFFEUR=Marc\nFICHIER={F}\ngrep $CHAUFFEUR $FICHIER > rapport_$CHAUFFEUR.csv",
      "Changer CHAUFFEUR=Marc en Lina : on obtient rapport_Lina.csv sans rien toucher d'autre. C'est l'idée d'un script.",
      ex(f"CHAUFFEUR=Marc\nFICHIER={F}\ngrep $CHAUFFEUR $FICHIER > rapport_$CHAUFFEUR.csv", "Bravo.", requis=[(r"rapport_\$CHAUFFEUR", "Le nom du fichier doit utiliser $CHAUFFEUR.")])),
]

# ---------------------------------------------------------------- 842 : les scripts
SCRIPT = "cat > rapport.sh <<'EOF'\n#!/bin/bash\necho \"Livraisons de $1 :\"\ngrep -c \"$1\" donnees/livraisons.csv\nEOF\n"
C842 = "cd projet_livraisons\n" + SCRIPT + "bash rapport.sh Marc\nchmod +x rapport.sh\n./rapport.sh Lina\nls -l rapport.sh"
L842 = lecon(842, E5, 2, "Comment ranger des commandes dans un script ?", "Scripts bash, $1, chmod +x",
    "Quand on tape les mêmes commandes chaque matin, on les range dans un fichier : un script. bash rapport.sh le lance. "
    "Le script peut recevoir des valeurs au lancement : $1 est la première, $2 la deuxième. Avec chmod +x, le script devient un programme qu'on lance directement, ./rapport.sh. "
    "La première ligne #!/bin/bash dit quel programme doit le lire. cat > fichier <<'EOF' écrit les lignes qui suivent dans le fichier, jusqu'à EOF.",
    "Les variables et les redirections (leçons précédentes).",
    "Écrire un script, le lancer avec bash ou ./ après chmod +x, et lui passer des valeurs avec $1, $2.",
    C842,
    {"1": E("On va dans le projet.", [], "le script ne trouverait pas donnees/."),
     "2": E("On écrit le script : toutes les lignes jusqu'à EOF vont dans rapport.sh.", [("cat > fichier <<'EOF'", "écrit les lignes suivantes dans le fichier"), ("#!/bin/bash", "le programme qui lira le script"),
                                                                                       ("$1", "la première valeur donnée au lancement")], "il n'y aurait pas de script."),
     "7": E("On lance le script avec Marc : $1 vaut Marc.", [("bash script valeur", "lance le script ; la valeur devient $1")], "le script ne tournerait jamais."),
     "8": E("On donne au script le droit d'être lancé comme un programme.", [("chmod +x", "ajoute le droit d'exécution (x)")], "./rapport.sh serait refusé : Permission denied."),
     "9": E("Lancé directement, avec Lina : $1 vaut Lina.", [("./", "« le fichier d'ici » : le terminal ne cherche pas les programmes dans le dossier où on est, sauf si on le dit")],
            "on ne verrait pas la deuxième façon de lancer un script."),
     "10": E("Le x dans -rwxr-xr-x : le droit d'exécution.", [], "on ne voit pas le changement de droits.")},
    [D("rapport.sh contient grep -c \"$1\" donnees/livraisons.csv", "bash rapport.sh Awa", "Que vaut $1 ?",
       [("rapport.sh", "Non : $0 serait le nom du script."), ("Awa", "Oui : la première valeur après le nom du script."), ("Rien", "Non.")], 1),
     D("Le script n'a pas reçu chmod +x.", "./rapport.sh Marc", "Que se passe-t-il ?",
       [("Il tourne", "Non."), ("Permission denied", "Oui : chmod +x rapport.sh, ou bash rapport.sh Marc."), ("Il s'efface", "Non.")], 1),
     D("Le script fait cd donnees.", "Après bash script.sh, on tape pwd.", "Où est-on ?",
       [("Dans donnees", "Non : le script tourne à part."), ("Là où on était avant", "Oui : le cd du script ne change pas le terminal."), ("Dans ~", "Non.")], 1)],
    C(C842, [(7, "bash", "La commande qui lance un script."), (8, "chmod", "La commande qui change les droits."), (8, "+x", "Le droit d'exécution."), (9, "./", "Le préfixe pour lancer un fichier d'ici.")],
      "Compléter la création et le lancement du script.", "C'est juste : les commandes sont rangées, et le script accepte une valeur."),
    [R("Le script est refusé : Permission denied.", "cd projet_livraisons\n" + SCRIPT + "./rapport.sh Marc",
       ex("cd projet_livraisons\n" + SCRIPT + "chmod +x rapport.sh\n./rapport.sh Marc", "Réparé : chmod +x une fois, puis ./ marche.", verifier=["sortie", "exec"])),
     R("Le script compte toujours Marc, quelle que soit la valeur donnée. Utiliser $1 dans le script.",
       "cd projet_livraisons\ncat > compte.sh <<'EOF'\ngrep -c Marc donnees/livraisons.csv\nEOF\nbash compte.sh Lina",
       ex("cd projet_livraisons\ncat > compte.sh <<'EOF'\ngrep -c \"$1\" donnees/livraisons.csv\nEOF\nbash compte.sh Lina", "Réparé : $1 reçoit la valeur donnée au lancement.", verifier=S))],
    {"consigne": "Dans projet_livraisons, écrire le script ville.sh : il reçoit une ville ($1), affiche « Ville : » suivi de la ville, puis le nombre de livraisons de cette ville dans donnees/export_tms.csv (grep -c). "
                 "Le rendre exécutable, puis le lancer pour Reims et pour Tagnon avec ./.",
     "indices": ["cat > ville.sh <<'EOF' … EOF, avec echo \"Ville : $1\" et grep -c \"$1\" donnees/export_tms.csv", "chmod +x ville.sh", "./ville.sh Reims puis ./ville.sh Tagnon"],
     "exercice": ex("cd projet_livraisons\ncat > ville.sh <<'EOF'\n#!/bin/bash\necho \"Ville : $1\"\ngrep -c \"$1\" donnees/export_tms.csv\nEOF\nchmod +x ville.sh\n./ville.sh Reims\n./ville.sh Tagnon",
                    "C'est juste : un script réutilisable, pour n'importe quelle ville.", verifier=["sortie", "exec"])},
    but={"phrase": "Ranger le comptage dans un script, et le lancer pour Marc puis pour Lina.", "explication": "Un script est un fichier de commandes ; $1 reçoit la valeur donnée au lancement.",
         "etapes": [{"ligne": 2, "texte": "écrire rapport.sh", "court": "script"}, {"ligne": 7, "texte": "le lancer avec bash", "court": "bash"},
                    {"ligne": 8, "texte": "le rendre exécutable", "court": "chmod +x"}, {"ligne": 9, "texte": "le lancer avec ./", "court": "./"}]})

S842 = [
    X("Un script d'une ligne", "Dans ~, écrire le script bonjour.sh qui affiche « Bonjour ! », puis le lancer avec bash.", "cat > bonjour.sh <<'EOF' … EOF, puis bash bonjour.sh",
      "cat > bonjour.sh <<'EOF'\necho \"Bonjour !\"\nEOF\nbash bonjour.sh", "Un script, c'est simplement un fichier de commandes.",
      ex("cat > bonjour.sh <<'EOF'\necho \"Bonjour !\"\nEOF\nbash bonjour.sh", "Juste.", verifier=S, requis=[(r"bash bonjour\.sh", "Lancer le script avec bash bonjour.sh.")])),
    X("Une valeur au lancement", "Écrire salut.sh qui affiche « Salut » suivi de la valeur reçue, puis le lancer avec bash et la valeur Awa.", "echo \"Salut $1\" dans le script.",
      "cat > salut.sh <<'EOF'\necho \"Salut $1\"\nEOF\nbash salut.sh Awa", "$1, c'est la première valeur écrite après le nom du script.",
      ex("cat > salut.sh <<'EOF'\necho \"Salut $1\"\nEOF\nbash salut.sh Awa", "Juste.", verifier=S, requis=[(r"\$1", "Le script doit utiliser $1.")])),
    X("Exécutable", "Écrire date.sh qui affiche « Rapport du 31 décembre », le rendre exécutable, puis le lancer avec ./.", "chmod +x date.sh, puis ./date.sh",
      "cat > date.sh <<'EOF'\n#!/bin/bash\necho \"Rapport du 31 décembre\"\nEOF\nchmod +x date.sh\n./date.sh", "chmod +x ne se fait qu'une fois : le droit reste.",
      ex("cat > date.sh <<'EOF'\n#!/bin/bash\necho \"Rapport du 31 décembre\"\nEOF\nchmod +x date.sh\n./date.sh", "Juste.", verifier=["sortie", "exec"])),
    X("Deux valeurs", "Écrire cherche.sh qui reçoit un mot ($1) et un fichier ($2), et affiche les lignes du fichier qui contiennent le mot. Le lancer pour Lina dans projet_livraisons/donnees/livraisons.csv.",
      "grep \"$1\" \"$2\" dans le script.", f"cat > cherche.sh <<'EOF'\ngrep \"$1\" \"$2\"\nEOF\nbash cherche.sh Lina {F}", "$2 est la deuxième valeur, $3 la troisième, etc.",
      ex(f"cat > cherche.sh <<'EOF'\ngrep \"$1\" \"$2\"\nEOF\nbash cherche.sh Lina {F}", "Juste.", verifier=S, requis=[(r"\$2", "Le script doit utiliser $2.")])),
    X("Combien de valeurs ?", "Écrire compte_args.sh qui affiche « Reçu : » suivi du nombre de valeurs reçues ($#), puis le lancer avec trois valeurs : a b c.", "echo \"Reçu : $#\"",
      "cat > compte_args.sh <<'EOF'\necho \"Reçu : $#\"\nEOF\nbash compte_args.sh a b c", "$# sert à vérifier qu'on a bien donné toutes les valeurs attendues.",
      ex("cat > compte_args.sh <<'EOF'\necho \"Reçu : $#\"\nEOF\nbash compte_args.sh a b c", "Juste.", verifier=S, requis=[(r"\$#", "Le script doit utiliser $#.")])),
    X("Le rapport du matin", "Dans projet_livraisons, écrire matin.sh : il crée le dossier resultats (mkdir -p), y enregistre le nombre de livraisons par chauffeur (le tuyau de l'étape précédente) dans par_chauffeur.txt, "
      "puis affiche ce fichier. Le rendre exécutable et le lancer deux fois de suite avec ./ (mkdir -p évite l'erreur la deuxième fois).",
      "Dans le script : mkdir -p resultats ; cut … | tail -n +2 | sort | uniq -c > resultats/par_chauffeur.txt ; cat resultats/par_chauffeur.txt",
      "cd projet_livraisons\ncat > matin.sh <<'EOF'\n#!/bin/bash\nmkdir -p resultats\ncut -d , -f 4 donnees/livraisons.csv | tail -n +2 | sort | uniq -c > resultats/par_chauffeur.txt\ncat resultats/par_chauffeur.txt\nEOF\nchmod +x matin.sh\n./matin.sh\n./matin.sh",
      "Un script qu'on peut relancer sans erreur : c'est la même idée que l'idempotence des pipelines ETL.",
      ex("cd projet_livraisons\ncat > matin.sh <<'EOF'\n#!/bin/bash\nmkdir -p resultats\ncut -d , -f 4 donnees/livraisons.csv | tail -n +2 | sort | uniq -c > resultats/par_chauffeur.txt\ncat resultats/par_chauffeur.txt\nEOF\nchmod +x matin.sh\n./matin.sh\n./matin.sh",
         "Bravo : le premier script de production.", verifier=["sortie", "exec"])),
]

# ---------------------------------------------------------------- 843 : Python avec des arguments
PY = ("cat > retard.py <<'EOF'\nimport csv\nimport os\nimport sys\n\nseuil = int(sys.argv[1])\nville = os.environ.get(\"VILLE\", \"toutes\")\n"
      "with open(\"donnees/export_tms.csv\", encoding=\"utf-8\") as f:\n    lignes = [l for l in csv.DictReader(f) if ville in (\"toutes\", l[\"ville_client\"])]\n"
      "n = sum(1 for l in lignes if int(l[\"retard\"]) > seuil)\nprint(f\"{ville} : {n} livraisons en retard de plus de {seuil} minutes\")\nEOF\n")
C843 = "cd projet_livraisons\n" + PY + "python3 retard.py 10\npython3 retard.py 0\nexport VILLE=Épernay\npython3 retard.py 0\npython3 retard.py 0 > resultats_epernay.txt\ncat resultats_epernay.txt"
L843 = lecon(843, E5, 3, "Comment lancer un programme Python avec des réglages ?", "python3 fichier.py, sys.argv, os.environ",
    "Dans un vrai projet, on ne lance pas un script Python depuis Jupyter : on le lance dans le terminal, avec des réglages. Les valeurs écrites après le nom du fichier "
    "arrivent dans sys.argv (sys.argv[1] est la première). Les variables exportées arrivent dans os.environ. C'est exactement comme ça que Docker, un orchestrateur ou un collègue lanceront le code.",
    "Les scripts, les variables et export (leçons précédentes), et les fonctions Python.",
    "python3 fichier.py valeur, sys.argv pour les valeurs, os.environ pour les variables exportées, et > pour garder le résultat.",
    C843,
    {"1": E("On va dans le projet.", [], "le programme ne trouverait pas donnees/."),
     "2": E("On écrit un programme Python : il lit le seuil dans sys.argv et la ville dans os.environ.",
            [("sys.argv[1]", "la première valeur après le nom du fichier, toujours du texte : d'où int(…)"), ("os.environ.get(\"VILLE\", \"toutes\")", "la variable exportée, ou « toutes » si elle n'existe pas")],
            "il n'y aurait pas de programme."),
     "14": E("On le lance avec le seuil 10.", [("python3 fichier.py 10", "10 arrive dans sys.argv[1]")], "le programme ne tournerait pas."),
     "15": E("Le même programme, un autre seuil, sans toucher au code.", [], "il faudrait modifier le fichier pour changer le seuil."),
     "16": E("On choisit la ville par une variable d'environnement.", [("export VILLE=…", "le programme la lit dans os.environ")], "le programme regarderait toutes les villes."),
     "17": E("Le programme voit maintenant VILLE : seulement Épernay.", [], "on ne verrait pas l'effet de la variable."),
     "18": E("La sortie du programme part dans un fichier, comme pour n'importe quelle commande.", [], "le résultat ne serait qu'à l'écran."),
     "19": E("On relit le fichier.", [], "on ne vérifie pas le résultat.")},
    [D("python3 retard.py 10", "Que vaut sys.argv[1] dans le programme ?", "Quoi ?",
       [("10, le nombre", "Non : tout ce qui vient du terminal est du texte."), ("\"10\", du texte", "Oui : d'où le int(sys.argv[1])."), ("\"retard.py\"", "Non : c'est sys.argv[0].")], 1),
     D("On lance python3 retard.py, sans valeur.", "seuil = int(sys.argv[1])", "Que se passe-t-il ?",
       [("seuil vaut 0", "Non."), ("IndexError : la liste n'a pas de case 1", "Oui : il faudrait vérifier len(sys.argv), ou donner une valeur par défaut."), ("Le programme attend", "Non.")], 1),
     D("VILLE=Reims, sans export, puis python3 retard.py 0", "Que lit os.environ.get(\"VILLE\", \"toutes\") ?", "Quoi ?",
       [("Reims", "Non : sans export, Python ne voit pas la variable."), ("toutes", "Oui : la valeur par défaut."), ("Une erreur", "Non : get ne plante pas.")], 1)],
    C(C843, [(14, "python3", "La commande qui lance un programme Python."), (15, "0", "Le seuil du deuxième lancement."), (16, "export", "Pour que Python voie la variable."), (18, ">", "Pour garder la sortie dans un fichier.")],
      "Compléter les lancements.", "C'est juste : un programme, plusieurs réglages, sans toucher au code."),
    [R("Le programme ne voit pas la ville : il répond « toutes ».", "cd projet_livraisons\n" + PY + "VILLE=Reims\npython3 retard.py 0",
       ex("cd projet_livraisons\n" + PY + "export VILLE=Reims\npython3 retard.py 0", "Réparé : export rend la variable visible du programme Python.", verifier=S)),
     R("Le programme plante : il attend un seuil.", "cd projet_livraisons\n" + PY + "python3 retard.py",
       ex("cd projet_livraisons\n" + PY + "python3 retard.py 5", "Réparé : la valeur écrite après le nom du fichier arrive dans sys.argv[1].", verifier=S))],
    {"consigne": "Dans projet_livraisons, écrire le programme moyenne.py : il reçoit le nom d'un chauffeur (sys.argv[1]) et affiche son retard moyen dans donnees/livraisons.csv, "
                 "sous la forme « Marc : 6.7 minutes » (arrondi à 1 décimale). Le lancer pour Marc puis pour Awa.",
     "indices": ["import csv, sys ; nom = sys.argv[1]", "Avec csv.DictReader, garder les lignes où l[\"chauffeur\"] == nom, puis faire la moyenne de int(l[\"retard\"]).",
                 "print(f\"{nom} : {round(moyenne, 1)} minutes\")"],
     "exercice": ex("cd projet_livraisons\ncat > moyenne.py <<'EOF'\nimport csv\nimport sys\n\nnom = sys.argv[1]\nwith open(\"donnees/livraisons.csv\") as f:\n    retards = [int(l[\"retard\"]) for l in csv.DictReader(f) if l[\"chauffeur\"] == nom]\nprint(f\"{nom} : {round(sum(retards) / len(retards), 1)} minutes\")\nEOF\npython3 moyenne.py Marc\npython3 moyenne.py Awa",
                    "C'est juste : le programme se règle depuis le terminal.", verifier=S, requis=[(r"sys\.argv", "Le programme doit lire le chauffeur dans sys.argv.")])},
    but={"phrase": "Lancer le même programme Python avec plusieurs réglages, et garder son résultat.", "explication": "Les valeurs après le nom du fichier arrivent dans sys.argv, les variables exportées dans os.environ.",
         "etapes": [{"ligne": 14, "texte": "lancer avec un seuil", "court": "python3 retard.py 10"}, {"ligne": 16, "texte": "choisir la ville par l'environnement", "court": "export VILLE"},
                    {"ligne": 18, "texte": "garder le résultat", "court": "> fichier"}]})

T843 = "cd projet_livraisons\n"
S843 = [
    X("Lancer un programme", "Écrire bonjour.py qui affiche « Bonjour depuis Python », puis le lancer avec python3.", "cat > bonjour.py <<'EOF' … EOF, puis python3 bonjour.py",
      "cat > bonjour.py <<'EOF'\nprint(\"Bonjour depuis Python\")\nEOF\npython3 bonjour.py", "python3 fichier.py : la façon de lancer du Python hors de Jupyter.",
      ex("cat > bonjour.py <<'EOF'\nprint(\"Bonjour depuis Python\")\nEOF\npython3 bonjour.py", "Juste.", verifier=S, requis=[(r"python3 bonjour\.py", "Le lancer avec python3 bonjour.py.")])),
    X("Lire une valeur", "Écrire double.py qui reçoit un nombre dans sys.argv[1] et affiche son double. Le lancer avec 21.", "print(int(sys.argv[1]) * 2), sans oublier import sys.",
      "cat > double.py <<'EOF'\nimport sys\nprint(int(sys.argv[1]) * 2)\nEOF\npython3 double.py 21", "sys.argv[1] est du texte : int(…) le transforme en nombre.",
      ex("cat > double.py <<'EOF'\nimport sys\nprint(int(sys.argv[1]) * 2)\nEOF\npython3 double.py 21", "Juste.", verifier=S, requis=[(r"sys\.argv", "Utiliser sys.argv.")])),
    X("Toutes les valeurs", "Écrire args.py qui affiche la liste des valeurs reçues (sys.argv[1:]). Le lancer avec Reims Tagnon.", "print(sys.argv[1:])",
      "cat > args.py <<'EOF'\nimport sys\nprint(sys.argv[1:])\nEOF\npython3 args.py Reims Tagnon", "sys.argv[0] est le nom du fichier ; les valeurs commencent à 1.",
      ex("cat > args.py <<'EOF'\nimport sys\nprint(sys.argv[1:])\nEOF\npython3 args.py Reims Tagnon", "Juste.", verifier=S)),
    X("Une variable d'environnement", "Écrire mode.py qui affiche la variable MODE de l'environnement, ou « dev » si elle n'existe pas. Le lancer une fois sans rien, puis après export MODE=prod.",
      "print(os.environ.get(\"MODE\", \"dev\"))", "cat > mode.py <<'EOF'\nimport os\nprint(os.environ.get(\"MODE\", \"dev\"))\nEOF\npython3 mode.py\nexport MODE=prod\npython3 mode.py",
      "C'est ainsi qu'un même code tourne en test (dev) ou en production (prod), sans être modifié.",
      ex("cat > mode.py <<'EOF'\nimport os\nprint(os.environ.get(\"MODE\", \"dev\"))\nEOF\npython3 mode.py\nexport MODE=prod\npython3 mode.py", "Juste.", verifier=S, requis=[(r"os\.environ", "Utiliser os.environ.")])),
    X("Garder la sortie", "Le programme retard.py est déjà écrit (celui de la leçon). Le lancer avec le seuil 5 et enregistrer sa sortie dans resultats.txt, puis afficher ce fichier.",
      "python3 retard.py 5 > resultats.txt, puis cat resultats.txt", T843 + PY + "python3 retard.py 5 > resultats.txt\ncat resultats.txt",
      "La sortie de Python se redirige comme celle de n'importe quelle commande.", ex(T843 + PY + "python3 retard.py 5 > resultats.txt\ncat resultats.txt", "Juste."), code=T843 + PY),
    X("Un lanceur", "Écrire lance.sh, un script bash qui exporte VILLE=$1, puis lance python3 retard.py avec le seuil $2 (retard.py est déjà écrit). Le lancer avec bash pour Reims et le seuil 0.",
      "Dans le script : export VILLE=\"$1\" puis python3 retard.py \"$2\"", T843 + PY + "cat > lance.sh <<'EOF'\nexport VILLE=\"$1\"\npython3 retard.py \"$2\"\nEOF\nbash lance.sh Reims 0",
      "Un script bash qui prépare l'environnement puis lance Python : c'est exactement ce que fait le CMD d'un Dockerfile, ou une tâche d'orchestrateur.",
      ex(T843 + PY + "cat > lance.sh <<'EOF'\nexport VILLE=\"$1\"\npython3 retard.py \"$2\"\nEOF\nbash lance.sh Reims 0", "Bravo : on sait lancer le code comme en production.", verifier=S), code=T843 + PY),
]

LECONS = [L841, L842, L843]
EXOS = {841: S841, 842: S842, 843: S843}
