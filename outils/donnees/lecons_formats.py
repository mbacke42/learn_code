"""Étape « Formats et stockage » (leçons 721 à 723) : ce que perd un CSV, Parquet, ranger par partitions."""
from commun_de import E, D, ex, C, R, X, fabrique

ETAPE_TITRE = "Formats et stockage"
BUT = "Objectif : choisir entre CSV et Parquet, garder les bons types, et ranger un historique en partitions pour ne lire que ce dont on a besoin."
L = fabrique(ETAPE_TITRE)

CP = "donnees/entrepot/codes_postaux.csv"
LIV = "donnees/entrepot/livraisons.csv"
HIS = "donnees/entrepot/historique.csv"
TETE = f'import pandas as pd\n\ncodes = pd.read_csv("{CP}")\n'
BONS = f'bons = pd.read_csv("{CP}", dtype={{"code_postal": str, "telephone": str}}, parse_dates=["premiere_commande"])\n'
TETE_B = "import pandas as pd\n\n" + BONS
TETE_P = 'import duckdb\nimport os\nimport pandas as pd\n\nos.makedirs("resultats", exist_ok=True)\n'
ECRIT = TETE_P + BONS + '''duckdb.sql("COPY (SELECT * FROM bons) TO 'resultats/clients.parquet' (FORMAT PARQUET)")\n'''
TETE_L = TETE_P + f'livraisons = pd.read_csv("{LIV}")\n' + '''duckdb.sql("COPY (SELECT * FROM livraisons) TO 'resultats/faits.parquet' (FORMAT PARQUET)")\n'''
TETE_H = 'import duckdb\nimport os\nimport shutil\nimport pandas as pd\n\n' + f'historique = pd.read_csv("{HIS}")\nhistorique["mois"] = historique["jour"].str[:7]\n'


def partition(dossier, col="mois"):
    return (f'shutil.rmtree("resultats/{dossier}", ignore_errors=True)\n'
            f'''duckdb.sql("COPY (SELECT * FROM historique) TO 'resultats/{dossier}' (FORMAT PARQUET, PARTITION_BY ({col}))")\n''')


# ---------------------------------------------------------------- 721 : ce que perd un CSV
C721 = TETE + '''print(codes.dtypes)
print(codes["code_postal"].tolist())
''' + BONS + '''anciennete = (pd.Timestamp("2026-12-31") - bons["premiere_commande"]).dt.days
print(bons["code_postal"].tolist())
print(anciennete.tolist())'''

S721_R1 = TETE_B + 'telephones = bons["telephone"].tolist()\nprint(telephones)'
S721_R2 = TETE_B + 'mois = bons["premiere_commande"].dt.month.tolist()\nprint(mois)'
S721_E = TETE_B + '''prefixes = bons["telephone"].str[:2].tolist()
annees = bons["premiere_commande"].dt.year.tolist()'''

L721 = L(721, 1, "Que perd un fichier CSV en route ?",
    "Un CSV n'est que du texte : il ne dit pas si 08300 est un nombre ou un code. pandas devine, et il devine mal. Le code postal de Tagnon devient 8300, "
    "le téléphone perd son 0, et la date reste un texte avec lequel on ne peut pas calculer. Chaque fois qu'on lit un CSV, on doit redire les types. "
    "C'est le premier piège des fichiers échangés entre logiciels.",
    "pandas : read_csv et les types de colonnes (Fondements, étape « Les tableaux »).",
    "dtype pour lire une colonne en texte, parse_dates pour les dates, et un calcul de durée entre deux dates.",
    C721,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "3": E("On lit le fichier sans rien préciser : pandas devine les types.", [("codes", "regarde la colonne code_postal dans le dessin")], "il n'y a rien à lire."),
     "4": E("Les types devinés.", [("int64", "un nombre entier : le code postal et le téléphone"), ("premiere_commande", "un simple texte, pas une date")],
            "on ne voit pas le problème."),
     "5": E("8300 au lieu de 08300 : le zéro de tête a disparu.", [("pourquoi", "pour un nombre, 08300 et 8300 sont la même valeur")],
            "la jointure avec un fichier de codes postaux échouerait sans erreur."),
     "6": E("On relit en disant les types.", [("dtype=", "les colonnes à garder en texte, telles qu'elles sont écrites"),
                                            ("parse_dates=", "les colonnes à transformer en vraies dates")], "les zéros restent perdus."),
     "7": E("Avec de vraies dates, on peut calculer : l'ancienneté de chaque client, en jours.", [("Timestamp", "une date précise"), (".dt.days", "la durée en jours")],
            "avec du texte, la soustraction plante."),
     "8": E("Les codes postaux sont intacts.", [("08300", "le zéro est revenu")], "rien ne s'affiche."),
     "9": E("Les anciennetés, en jours.", [], "rien ne s'affiche.")},
    [D("Le fichier contient 08300.", "pd.read_csv(…)[\"code_postal\"][2]", "Que lit pandas ?",
       [("\"08300\"", "Non : sans dtype, pandas voit des chiffres et fait un nombre."), ("8300", "Oui : le zéro de tête n'a pas de sens pour un nombre, il disparaît."),
        ("Une erreur", "Non : pandas ne dit rien, c'est bien le problème.")], 1),
     D("premiere_commande est lue sans parse_dates.", "pd.Timestamp(\"2026-12-31\") - codes[\"premiere_commande\"]", "Que se passe-t-il ?",
       [("Une erreur : on ne soustrait pas un texte d'une date", "Oui : il faut d'abord de vraies dates."), ("Le nombre de jours", "Non : la colonne n'est qu'un texte."),
        ("NaN partout", "Non : pandas refuse le calcul.")], 0),
     D("Un numéro de téléphone a 10 chiffres et commence par 0.", "Faut-il le lire comme un nombre ?", "Qu'en pense-t-on ?",
       [("Oui, ce sont des chiffres", "Non : on ne fait jamais de calcul avec un téléphone."), ("Non, c'est un identifiant : du texte", "Oui : comme un code postal ou un numéro de colis."),
        ("Peu importe", "Non : le zéro disparaîtrait.")], 1)],
    C(C721, [(6, "str"), (6, "parse_dates"), (7, "Timestamp"), (7, "days")],
      "Compléter la lecture qui garde les bons types.",
      ["Le code postal doit rester du… ?", "Quel réglage de read_csv transforme une colonne en dates ?", "Une date précise, dans pandas : pd.… ?", "La durée, comptée en… ?"],
      "C'est juste : à chaque lecture de CSV, on redit les types."),
    [R("Les téléphones ont perdu leur 0 de tête. Les relire en texte.",
       "import pandas as pd\n\n" + f'bons = pd.read_csv("{CP}", dtype={{"code_postal": str}}, parse_dates=["premiere_commande"])\n' + 'telephones = bons["telephone"].tolist()\nprint(telephones)',
       ex(S721_R1, "Réparé : un identifiant se lit toujours en texte.", noms=["telephones"]),
       S721_R1),
     R("Le calcul du mois plante : la date est restée un texte. Réparer la lecture.",
       "import pandas as pd\n\n" + f'bons = pd.read_csv("{CP}", dtype={{"code_postal": str, "telephone": str}})\n' + 'mois = bons["premiere_commande"].dt.month.tolist()\nprint(mois)',
       ex(S721_R2, "Réparé : parse_dates transforme le texte en vraies dates, avec lesquelles .dt marche.", noms=["mois"]),
       S721_R2)],
    {"consigne": "Avec bons, lu avec les bons types, calcule prefixes (les 2 premiers chiffres de chaque téléphone, en texte) et annees (l'année de la première commande de chaque client).",
     "code": TETE_B,
     "indices": ["bons[\"telephone\"].str[:2].tolist()", "bons[\"premiere_commande\"].dt.year.tolist()"],
     "solution": S721_E,
     "exercice": ex(S721_E, "C'est juste : avec les bons types, chaque colonne se manipule comme ce qu'elle est.", noms=["prefixes", "annees"])})

S721 = [
    X(1, "Facile", "Garder les codes postaux",
      "Lire le fichier en gardant code_postal en texte, puis cp = la liste des codes postaux.", "pd.read_csv(…, dtype={\"code_postal\": str})", "import pandas as pd\n",
      "import pandas as pd\n\n" + f'codes = pd.read_csv("{CP}", dtype={{"code_postal": str}})\ncp = codes["code_postal"].tolist()\n',
      "Le zéro de 08300 est revenu.",
      ex("import pandas as pd\n\n" + f'codes = pd.read_csv("{CP}", dtype={{"code_postal": str}})\ncp = codes["code_postal"].tolist()\n', "Juste.", noms=["cp"])),
    X(2, "Facile", "Voir le zéro perdu",
      "codes a été lu sans préciser les types. Calculer longueurs : le nombre de caractères de chaque code postal, une fois remis en texte.",
      "codes[\"code_postal\"].astype(str).str.len().tolist()", TETE,
      TETE + 'longueurs = codes["code_postal"].astype(str).str.len().tolist()\n', "4 au lieu de 5 pour Tagnon : un contrôle simple qui trahit un zéro perdu.",
      ex(TETE + 'longueurs = codes["code_postal"].astype(str).str.len().tolist()\n', "Juste.", noms=["longueurs"])),
    X(3, "Moyen", "Des dates, pas du texte",
      "Lire le fichier avec premiere_commande en vraies dates, puis mois = le numéro du mois de chaque première commande.", "parse_dates=[\"premiere_commande\"], puis .dt.month",
      "import pandas as pd\n",
      "import pandas as pd\n\n" + f'codes = pd.read_csv("{CP}", parse_dates=["premiere_commande"])\nmois = codes["premiere_commande"].dt.month.tolist()\n',
      "Avec une vraie date, .dt donne le mois, l'année, le jour de la semaine…",
      ex("import pandas as pd\n\n" + f'codes = pd.read_csv("{CP}", parse_dates=["premiere_commande"])\nmois = codes["premiere_commande"].dt.month.tolist()\n', "Juste.", noms=["mois"])),
    X(4, "Moyen", "Le client le plus ancien",
      "Avec bons, trouver le nom du client dont la première commande est la plus ancienne : plus_ancien.", "bons.loc[bons[\"premiere_commande\"].idxmin(), \"client\"]", TETE_B,
      TETE_B + 'plus_ancien = bons.loc[bons["premiere_commande"].idxmin(), "client"]\n',
      "Avec du texte, ça marcherait ici par chance (l'ordre année-mois-jour) ; avec 15/03/2024, plus du tout.",
      ex(TETE_B + 'plus_ancien = bons.loc[bons["premiere_commande"].idxmin(), "client"]\n', "Juste : Champagne Durand.", noms=["plus_ancien"])),
    X(5, "Moyen", "Réparer après coup",
      "Le fichier a déjà été lu sans préciser les types. Remettre les codes postaux sur 5 caractères, avec des zéros devant : cp.", "astype(str).str.zfill(5)", TETE,
      TETE + 'cp = codes["code_postal"].astype(str).str.zfill(5).tolist()\n',
      "zfill sauve les codes postaux, mais pas un numéro de colis dont on ne connaît pas la longueur : mieux vaut bien lire dès le départ.",
      ex(TETE + 'cp = codes["code_postal"].astype(str).str.zfill(5).tolist()\n', "Juste.", noms=["cp"], requis=[(r"zfill|rjust", "Ajouter les zéros avec zfill.")])),
    X(6, "Défi", "L'aller-retour par un CSV",
      "Écrire bons dans resultats/clients.csv (sans l'index), le relire sans rien préciser, puis calculer est_date (la colonne premiere_commande relue est-elle une date ?) et cp (les codes postaux relus).",
      "bons.to_csv(\"resultats/clients.csv\", index=False), puis relu = pd.read_csv(…). Pour la date : pd.api.types.is_datetime64_any_dtype(relu[\"premiere_commande\"])",
      "import os\n" + TETE_B + 'os.makedirs("resultats", exist_ok=True)\n',
      "import os\n" + TETE_B + 'os.makedirs("resultats", exist_ok=True)\nbons.to_csv("resultats/clients.csv", index=False)\nrelu = pd.read_csv("resultats/clients.csv")\nest_date = pd.api.types.is_datetime64_any_dtype(relu["premiere_commande"])\ncp = relu["code_postal"].tolist()\n',
      "Même un fichier qu'on a écrit soi-même perd ses types : le CSV ne les enregistre pas. C'est ce que règle Parquet, à la leçon suivante.",
      ex("import os\n" + TETE_B + 'os.makedirs("resultats", exist_ok=True)\nbons.to_csv("resultats/clients.csv", index=False)\nrelu = pd.read_csv("resultats/clients.csv")\nest_date = pd.api.types.is_datetime64_any_dtype(relu["premiere_commande"])\ncp = relu["code_postal"].tolist()\n',
         "Bravo : on a vu des yeux ce que perd un CSV.", noms=["est_date", "cp"])),
]

# ---------------------------------------------------------------- 722 : Parquet
C722 = ECRIT + '''relu = duckdb.sql("SELECT * FROM 'resultats/clients.parquet'").df()
print(relu["code_postal"].tolist(), relu["premiere_commande"].dt.year.tolist())
grand = pd.DataFrame({"jour": ["2026-12-01", "2026-12-02"] * 5000, "client_id": [1, 2, 3, 1, 2] * 2000, "poids": range(10000)})
grand.to_csv("resultats/grand.csv", index=False)
duckdb.sql("COPY (SELECT * FROM grand) TO 'resultats/grand.parquet' (FORMAT PARQUET)")
print(os.path.getsize("resultats/grand.csv"), os.path.getsize("resultats/grand.parquet"))
total = duckdb.sql("SELECT SUM(poids) FROM 'resultats/grand.parquet'").fetchall()[0][0]
print(total)'''

S722_R1 = TETE_L + '''total = duckdb.sql("SELECT SUM(poids) FROM 'resultats/faits.parquet'").fetchall()[0][0]
print(total)'''
S722_R2 = ECRIT + '''relu = duckdb.sql("SELECT * FROM 'resultats/clients.parquet'").df()
cp = relu["code_postal"].tolist()
print(cp)'''
S722_E = TETE_L + '''retard_client_2 = duckdb.sql("SELECT AVG(retard) FROM 'resultats/faits.parquet' WHERE client_id = 2").fetchall()[0][0]
colonnes = list(duckdb.sql("SELECT poids, retard FROM 'resultats/faits.parquet'").df().columns)'''

L722 = L(722, 2, "Pourquoi les entrepôts rangent-ils leurs données en Parquet ?",
    "Parquet est le format des entrepôts de données et des data lakes. Il enregistre les types avec les valeurs : un code postal reste un texte, une date reste une date. "
    "Il range les données colonne par colonne et les compresse : une colonne qui répète « 2026-12-01 » ne prend presque pas de place. "
    "Et on peut ne lire qu'une colonne sans ouvrir le reste. On l'écrit et on le lit avec DuckDB, une base SQL qui tient dans une bibliothèque Python.",
    "La leçon précédente, et SELECT, SUM, WHERE (étape « SQL »).",
    "Écrire et relire un fichier Parquet avec DuckDB, comparer sa taille à celle d'un CSV, et ne lire que les colonnes utiles.",
    C722,
    {"1": E("On prend DuckDB : une base SQL qui lit et écrit les fichiers Parquet.", [("duckdb", "pas de serveur à lancer : tout se passe dans Python")], "duckdb n'existe pas."),
     "2": E("os, pour la taille des fichiers.", [], "os n'existe pas."),
     "3": E("On prend pandas.", [], "pd n'existe pas."),
     "5": E("Le dossier où l'on écrit nos résultats.", [("exist_ok=True", "pas d'erreur s'il existe déjà")], "l'écriture planterait si le dossier n'existe pas."),
     "6": E("Les clients, lus avec les bons types (leçon précédente).", [], "les types seraient faux dès le départ."),
     "7": E("On écrit le tableau en Parquet.", [("COPY (…) TO", "« copie le résultat de cette requête dans un fichier »"),
                                            ("FROM bons", "DuckDB lit directement un tableau pandas par son nom"), ("FORMAT PARQUET", "le format du fichier")],
            "aucun fichier n'est écrit."),
     "8": E("On le relit, sans rien préciser.", [("FROM 'resultats/clients.parquet'", "DuckDB lit un fichier comme une table"), (".df()", "le résultat en tableau pandas")],
            "rien à relire."),
     "9": E("Le zéro et la date ont survécu : Parquet a enregistré les types.", [], "rien ne s'affiche."),
     "10": E("Un tableau plus gros : 10 000 livraisons qui répètent beaucoup de valeurs, comme un vrai historique.", [("* 5000", "la liste répétée")], "pas de gros tableau."),
     "11": E("En CSV.", [], "pas de comparaison."),
     "12": E("En Parquet.", [], "pas de comparaison."),
     "13": E("Les tailles, en octets : le Parquet est plusieurs fois plus petit.", [("pourquoi", "colonne par colonne, les répétitions se compressent très bien")],
             "on ne voit pas la différence."),
     "14": E("Une question en SQL, directement sur le fichier.", [("SELECT SUM(poids)", "DuckDB ne lit que la colonne poids"), ("fetchall()[0][0]", "toutes les lignes, en liste ; [0][0] prend la première case de la première")],
             "pas de total."),
     "15": E("Le total des poids.", [], "rien ne s'affiche.")},
    [D("clients.parquet a été écrit depuis bons, où code_postal est un texte.", "duckdb.sql(\"SELECT * FROM 'resultats/clients.parquet'\").df()[\"code_postal\"][2]", "Que vaut-il ?",
       [("\"08300\"", "Oui : le type texte est écrit dans le fichier."), ("8300", "Non : c'était le problème du CSV."), ("Une erreur", "Non : le fichier se relit sans réglage.")], 0),
     D("Le fichier a 50 colonnes ; la question n'en utilise qu'une.", "SELECT SUM(poids) FROM 'grand.parquet'", "Que lit DuckDB ?",
       [("Tout le fichier", "Non : c'est le cas d'un CSV, qu'on lit ligne par ligne."), ("Seulement la colonne poids", "Oui : en Parquet, chaque colonne est rangée à part."),
        ("Seulement la première ligne", "Non : il faut toutes les lignes pour faire la somme.")], 1),
     D("On doit envoyer un fichier à un collègue qui l'ouvrira dans Excel.", "Quel format choisir ?", "Lequel ?",
       [("Parquet", "Non : Excel ne l'ouvre pas tout seul."), ("CSV", "Oui : Parquet est fait pour les programmes et les entrepôts ; pour un humain, le CSV reste roi."),
        ("Peu importe", "Non : le format dépend de qui lit.")], 1)],
    C(C722, [(7, "COPY"), (7, "PARQUET"), (8, "df"), (14, "fetchall")],
      "Compléter l'écriture et la lecture en Parquet.",
      ["Quelle commande DuckDB écrit le résultat d'une requête dans un fichier ?", "Le format du fichier.", "Quelle méthode donne le résultat en tableau pandas ?",
       "Quelle méthode donne toutes les lignes du résultat, en liste ?"],
      "C'est juste : Parquet garde les types, prend moins de place, et se lit colonne par colonne."),
    [R("La requête additionne les retards au lieu des poids. La réparer.",
       TETE_L + '''total = duckdb.sql("SELECT SUM(retard) FROM 'resultats/faits.parquet'").fetchall()[0][0]
print(total)''',
       ex(S722_R1, "Réparé : DuckDB n'a lu que la colonne demandée.", noms=["total"]),
       S722_R1),
     R("On écrit puis relit le fichier, mais les codes postaux ont perdu leur zéro. Le problème n'est pas Parquet : regarder comment bons a été lu.",
       TETE_P + f'bons = pd.read_csv("{CP}", parse_dates=["premiere_commande"])\n' + '''duckdb.sql("COPY (SELECT * FROM bons) TO 'resultats/clients.parquet' (FORMAT PARQUET)")
relu = duckdb.sql("SELECT * FROM 'resultats/clients.parquet'").df()
cp = relu["code_postal"].tolist()
print(cp)''',
       ex(S722_R2, "Réparé : Parquet garde les types qu'on lui donne. Un type faux à la lecture du CSV reste faux.", noms=["cp"]),
       S722_R2)],
    {"consigne": "Les faits sont écrits dans resultats/faits.parquet. Avec DuckDB, calculer retard_client_2 (le retard moyen du client 2, avec WHERE) et colonnes (la liste des colonnes "
                 "quand on ne lit que poids et retard).",
     "code": TETE_L,
     "indices": ["duckdb.sql(\"SELECT AVG(retard) FROM 'resultats/faits.parquet' WHERE client_id = 2\").fetchall()[0][0]",
                 "list(duckdb.sql(\"SELECT poids, retard FROM 'resultats/faits.parquet'\").df().columns)"],
     "solution": S722_E,
     "exercice": ex(S722_E, "C'est juste : on interroge un fichier Parquet comme une table.", noms=["retard_client_2", "colonnes"],
                    requis=[(r"parquet", "Lire le fichier Parquet avec DuckDB.")])})

S722 = [
    X(1, "Facile", "Écrire en Parquet",
      "Écrire livraisons dans resultats/faits_ex1.parquet avec DuckDB, le relire, puis nb = son nombre de lignes.",
      "duckdb.sql(\"COPY (SELECT * FROM livraisons) TO 'resultats/faits_ex1.parquet' (FORMAT PARQUET)\")",
      TETE_P + f'livraisons = pd.read_csv("{LIV}")\n',
      TETE_P + f'livraisons = pd.read_csv("{LIV}")\n' + '''duckdb.sql("COPY (SELECT * FROM livraisons) TO 'resultats/faits_ex1.parquet' (FORMAT PARQUET)")\nnb = len(duckdb.sql("SELECT * FROM 'resultats/faits_ex1.parquet'").df())\n''',
      "Écrire, relire, compter : la vérification la plus simple après chaque écriture.",
      ex(TETE_P + f'livraisons = pd.read_csv("{LIV}")\n' + '''duckdb.sql("COPY (SELECT * FROM livraisons) TO 'resultats/faits_ex1.parquet' (FORMAT PARQUET)")\nnb = len(duckdb.sql("SELECT * FROM 'resultats/faits_ex1.parquet'").df())\n''',
         "Juste.", noms=["nb"], requis=[(r"FORMAT PARQUET", "Écrire le fichier avec FORMAT PARQUET.")])),
    X(2, "Facile", "Les dates survivent",
      "clients.parquet est écrit. Le relire, puis est_date : la colonne premiere_commande relue est-elle une date ?", "pd.api.types.is_datetime64_any_dtype(relu[\"premiere_commande\"])",
      ECRIT, ECRIT + '''relu = duckdb.sql("SELECT * FROM 'resultats/clients.parquet'").df()\nest_date = pd.api.types.is_datetime64_any_dtype(relu["premiere_commande"])\n''',
      "Comparer avec le dernier exercice de la leçon précédente : par le CSV, la réponse était False.",
      ex(ECRIT + '''relu = duckdb.sql("SELECT * FROM 'resultats/clients.parquet'").df()\nest_date = pd.api.types.is_datetime64_any_dtype(relu["premiere_commande"])\n''', "Juste.", noms=["est_date"])),
    X(3, "Moyen", "Ne lire qu'une colonne",
      "Lire seulement la colonne retard de resultats/faits.parquet : colonnes = la liste des colonnes du résultat, et retards = la liste des retards.",
      "SELECT retard FROM 'resultats/faits.parquet'", TETE_L,
      TETE_L + '''seul = duckdb.sql("SELECT retard FROM 'resultats/faits.parquet'").df()\ncolonnes = list(seul.columns)\nretards = seul["retard"].tolist()\n''',
      "Sur un fichier de 50 colonnes et 10 millions de lignes, cette lecture est des dizaines de fois plus rapide qu'en CSV.",
      ex(TETE_L + '''seul = duckdb.sql("SELECT retard FROM 'resultats/faits.parquet'").df()\ncolonnes = list(seul.columns)\nretards = seul["retard"].tolist()\n''', "Juste.", noms=["colonnes", "retards"],
         requis=[(r"parquet", "Lire le fichier Parquet.")])),
    X(4, "Moyen", "Regrouper sur le fichier",
      "Avec DuckDB, calculer le poids total par client directement sur resultats/faits.parquet, rangé par client_id. Terminer par totaux = la liste des poids totaux, en entiers.",
      "SELECT client_id, SUM(poids) AS poids FROM '…' GROUP BY client_id ORDER BY client_id, puis [\"poids\"].astype(int).tolist()", TETE_L,
      TETE_L + '''t = duckdb.sql("SELECT client_id, SUM(poids) AS poids FROM 'resultats/faits.parquet' GROUP BY client_id ORDER BY client_id").df()\ntotaux = t["poids"].astype(int).tolist()\n''',
      "Le calcul se fait dans DuckDB, sur le fichier : pandas ne reçoit que 3 lignes.",
      ex(TETE_L + '''t = duckdb.sql("SELECT client_id, SUM(poids) AS poids FROM 'resultats/faits.parquet' GROUP BY client_id ORDER BY client_id").df()\ntotaux = t["poids"].astype(int).tolist()\n''',
         "Juste.", noms=["totaux"], requis=[(r"GROUP BY", "Regrouper avec GROUP BY, dans la requête.")])),
    X(5, "Moyen", "Comparer les tailles",
      "Écrire grand (déjà fait) en CSV et en Parquet dans resultats/, puis plus_petit : le Parquet est-il plus petit que le CSV ? et gain_x2 : est-il au moins 2 fois plus petit ?",
      "os.path.getsize(chemin) donne la taille en octets.",
      TETE_P + 'grand = pd.DataFrame({"jour": ["2026-12-01", "2026-12-02"] * 5000, "poids": range(10000)})\n',
      TETE_P + 'grand = pd.DataFrame({"jour": ["2026-12-01", "2026-12-02"] * 5000, "poids": range(10000)})\ngrand.to_csv("resultats/grand_ex5.csv", index=False)\n'
      + '''duckdb.sql("COPY (SELECT * FROM grand) TO 'resultats/grand_ex5.parquet' (FORMAT PARQUET)")\ntaille_csv = os.path.getsize("resultats/grand_ex5.csv")\ntaille_parquet = os.path.getsize("resultats/grand_ex5.parquet")\nplus_petit = taille_parquet < taille_csv\ngain_x2 = taille_parquet * 2 <= taille_csv\n''',
      "La colonne jour ne contient que deux valeurs différentes : Parquet ne les écrit presque qu'une fois.",
      ex(TETE_P + 'grand = pd.DataFrame({"jour": ["2026-12-01", "2026-12-02"] * 5000, "poids": range(10000)})\ngrand.to_csv("resultats/grand_ex5.csv", index=False)\n'
         + '''duckdb.sql("COPY (SELECT * FROM grand) TO 'resultats/grand_ex5.parquet' (FORMAT PARQUET)")\ntaille_csv = os.path.getsize("resultats/grand_ex5.csv")\ntaille_parquet = os.path.getsize("resultats/grand_ex5.parquet")\nplus_petit = taille_parquet < taille_csv\ngain_x2 = taille_parquet * 2 <= taille_csv\n''',
         "Juste.", noms=["plus_petit", "gain_x2"], requis=[(r"getsize", "Mesurer les tailles avec os.path.getsize.")])),
    X(6, "Défi", "Joindre deux fichiers Parquet",
      "Écrire clients.csv en resultats/clients_ex6.parquet. Puis, en une seule requête DuckDB sur les deux fichiers Parquet (faits et clients), calcule le retard moyen par ville, rangé par ville. "
      "Terminer par villes (la liste des villes) et retards (la liste des retards moyens, arrondir à 1 décimale avec ROUND).",
      "SELECT c.ville, ROUND(AVG(f.retard), 1) AS retard FROM 'resultats/faits.parquet' f JOIN 'resultats/clients_ex6.parquet' c ON f.client_id = c.client_id GROUP BY c.ville ORDER BY c.ville",
      TETE_L + 'clients = pd.read_csv("donnees/entrepot/clients.csv")\n',
      TETE_L + 'clients = pd.read_csv("donnees/entrepot/clients.csv")\n' + '''duckdb.sql("COPY (SELECT * FROM clients) TO 'resultats/clients_ex6.parquet' (FORMAT PARQUET)")
t = duckdb.sql("SELECT c.ville, ROUND(AVG(f.retard), 1) AS retard FROM 'resultats/faits.parquet' f JOIN 'resultats/clients_ex6.parquet' c ON f.client_id = c.client_id GROUP BY c.ville ORDER BY c.ville").df()
villes = t["ville"].tolist()
retards = t["retard"].tolist()
''',
      "Des fichiers Parquet qu'on interroge en SQL, avec des jointures : c'est exactement un data lake.",
      ex(TETE_L + 'clients = pd.read_csv("donnees/entrepot/clients.csv")\n' + '''duckdb.sql("COPY (SELECT * FROM clients) TO 'resultats/clients_ex6.parquet' (FORMAT PARQUET)")
t = duckdb.sql("SELECT c.ville, ROUND(AVG(f.retard), 1) AS retard FROM 'resultats/faits.parquet' f JOIN 'resultats/clients_ex6.parquet' c ON f.client_id = c.client_id GROUP BY c.ville ORDER BY c.ville").df()
villes = t["ville"].tolist()
retards = t["retard"].tolist()
''', "Bravo : une étoile en Parquet, interrogée en SQL.", noms=["villes", "retards"], requis=[(r"JOIN", "Joindre les deux fichiers dans la requête.")])),
]

# ---------------------------------------------------------------- 723 : les partitions
C723 = TETE_H + partition("historique") + '''dossiers = sorted(os.listdir("resultats/historique"))
print(dossiers)
decembre = duckdb.sql("SELECT * FROM 'resultats/historique/mois=2026-12/*.parquet'").df()
print(len(decembre))
total = duckdb.sql("SELECT mois, SUM(poids) AS poids FROM read_parquet('resultats/historique/*/*.parquet', hive_partitioning=true) GROUP BY mois ORDER BY mois").df()
print(total)'''

S723_R1 = TETE_H + partition("historique_r1") + '''dossiers = sorted(os.listdir("resultats/historique_r1"))
print(dossiers)'''
S723_R2 = TETE_H + partition("historique_r2") + '''novembre = duckdb.sql("SELECT * FROM 'resultats/historique_r2/mois=2026-11/*.parquet'").df()
nb = len(novembre)
print(nb)'''
S723_E = TETE_H + partition("par_client", "client_id") + '''dossiers = sorted(os.listdir("resultats/par_client"))
nb_client_2 = len(duckdb.sql("SELECT * FROM 'resultats/par_client/client_id=2/*.parquet'").df())'''

L723 = L(723, 3, "Comment ranger un gros historique pour ne lire que le nécessaire ?",
    "Après trois ans, l'historique des livraisons compte des millions de lignes. Le tableau de bord du matin ne regarde que le mois en cours : "
    "pourquoi tout relire ? On range l'historique en partitions, un dossier par mois : mois=2026-10, mois=2026-11… Une question sur décembre n'ouvre que son dossier. "
    "C'est ainsi que sont rangés les data lakes, et c'est ce que fait partitionBy en PySpark.",
    "Parquet et DuckDB (leçon précédente).",
    "Écrire un historique partitionné par mois avec PARTITION_BY, lire une seule partition, ou toutes avec hive_partitioning.",
    C723,
    {"1": E("On prend DuckDB.", [], "duckdb n'existe pas."),
     "2": E("os, pour lister les dossiers.", [], "os n'existe pas."),
     "3": E("shutil, pour effacer l'ancien rangement.", [], "shutil n'existe pas."),
     "4": E("On prend pandas.", [], "pd n'existe pas."),
     "6": E("L'historique : douze livraisons sur trois mois.", [], "il n'y a rien à ranger."),
     "7": E("La colonne qui servira à ranger : le mois.", [("str[:7]", "« 2026-12-01 » devient « 2026-12 »")], "on n'a rien pour découper."),
     "8": E("On efface le rangement d'avant : on repart de zéro à chaque fois.", [("ignore_errors=True", "pas d'erreur si le dossier n'existe pas encore")],
            "les fichiers d'une ancienne écriture se mélangeraient aux nouveaux."),
     "9": E("On écrit l'historique, rangé par mois.", [("TO 'resultats/historique'", "un dossier, plus un fichier"), ("PARTITION_BY (mois)", "un sous-dossier par valeur de mois")],
            "tout serait dans un seul fichier."),
     "10": E("Les sous-dossiers créés.", [("mois=2026-10", "le nom dit la valeur : on l'appelle le rangement « Hive »")], "on ne voit pas le rangement."),
     "11": E("Un dossier par mois.", [], "rien ne s'affiche."),
     "12": E("On ne lit que décembre : un seul dossier ouvert.", [("mois=2026-12/*.parquet", "tous les fichiers de ce dossier")], "on lirait tout l'historique."),
     "13": E("5 livraisons en décembre.", [], "rien ne s'affiche."),
     "14": E("Et quand il faut tout, on lit tous les dossiers d'un coup.", [("*/*.parquet", "tous les fichiers de tous les dossiers"),
                                                                           ("hive_partitioning=true", "DuckDB retrouve la colonne mois dans le nom des dossiers")],
             "pas de total par mois."),
     "15": E("Le poids livré chaque mois.", [], "rien ne s'affiche.")},
    [D("L'historique a 3 mois différents.", "PARTITION_BY (mois)", "Combien de sous-dossiers ?",
       [("1", "Non : un par valeur."), ("3", "Oui : mois=2026-10, mois=2026-11 et mois=2026-12."), ("12", "Non : ce serait une partition par livraison.")], 1),
     D("On partitionne par livraison, au lieu du mois.", "PARTITION_BY (livraison)", "Bonne idée ?",
       [("Oui, c'est plus précis", "Non : un dossier par ligne, des millions de minuscules fichiers. Tout devient lent."),
        ("Non : on partitionne par une colonne qui a peu de valeurs, et qui sert à filtrer", "Oui : le mois, le pays, le dépôt…"), ("Peu importe", "Non : le choix change tout.")], 1),
     D("On relance le programme sans la ligne shutil.rmtree.", "Les mêmes données sont réécrites.", "Que risque-t-on ?",
       [("Rien", "Non : selon les réglages, l'écriture plante ou les fichiers s'accumulent."),
        ("Des fichiers en trop, ou une erreur", "Oui : c'est pourquoi on efface avant de réécrire, ou on remplace seulement la partition du jour."),
        ("Les dossiers changent de nom", "Non.")], 1)],
    C(C723, [(7, "str"), (8, "rmtree"), (9, "PARTITION_BY"), (14, "hive_partitioning")],
      "Compléter le rangement par mois.",
      ["Pour prendre les 7 premiers caractères d'un texte, on passe par… ?", "Quelle fonction de shutil efface un dossier et tout son contenu ?",
       "Quel réglage de COPY range un sous-dossier par valeur ?", "Quel réglage fait retrouver la colonne mois dans le nom des dossiers ?"],
      "C'est juste : un historique rangé par mois, où chaque question n'ouvre que ce qu'il lui faut."),
    [R("Le rangement crée un dossier par jour au lieu d'un par mois. Réparer la colonne de partition.",
       TETE_H + partition("historique_r1", "jour") + '''dossiers = sorted(os.listdir("resultats/historique_r1"))
print(dossiers)''',
       ex(S723_R1, "Réparé : on range par la colonne qu'on filtre le plus, ici le mois.", noms=["dossiers"]),
       S723_R1),
     R("On veut les livraisons de novembre, mais la requête lit le dossier d'octobre. Réparer le chemin.",
       TETE_H + partition("historique_r2") + '''novembre = duckdb.sql("SELECT * FROM 'resultats/historique_r2/mois=2026-10/*.parquet'").df()
nb = len(novembre)
print(nb)''',
       ex(S723_R2, "Réparé : le nom du dossier dit ce qu'il contient.", noms=["nb"]),
       S723_R2)],
    {"consigne": "Ranger l'historique par client dans resultats/par_client (efface d'abord l'ancien rangement). Terminer par dossiers (la liste triée des sous-dossiers) "
                 "et nb_client_2 (le nombre de livraisons du client 2, en ne lisant que son dossier).",
     "code": TETE_H,
     "indices": ["shutil.rmtree(\"resultats/par_client\", ignore_errors=True), puis COPY … TO 'resultats/par_client' (FORMAT PARQUET, PARTITION_BY (client_id))",
                 "sorted(os.listdir(\"resultats/par_client\"))", "Le dossier du client 2 : 'resultats/par_client/client_id=2/*.parquet'"],
     "solution": S723_E,
     "exercice": ex(S723_E, "C'est juste : un rangement par client, et une lecture qui n'ouvre qu'un dossier.", noms=["dossiers", "nb_client_2"],
                    requis=[(r"PARTITION_BY", "Ranger avec PARTITION_BY.")])})

S723 = [
    X(1, "Facile", "Lister les partitions",
      "Ranger l'historique par mois dans resultats/h_ex1 (efface avant), puis dossiers = la liste triée des sous-dossiers.", "Reprendre les deux lignes de la leçon, avec h_ex1.",
      TETE_H, TETE_H + partition("h_ex1") + 'dossiers = sorted(os.listdir("resultats/h_ex1"))\n', "Le nom de chaque dossier dit ce qu'il contient.",
      ex(TETE_H + partition("h_ex1") + 'dossiers = sorted(os.listdir("resultats/h_ex1"))\n', "Juste.", noms=["dossiers"], requis=[(r"PARTITION_BY", "Ranger avec PARTITION_BY.")])),
    X(2, "Facile", "Un seul mois",
      "L'historique est rangé dans resultats/h_ex2. Lire seulement octobre, puis poids_octobre = le poids total d'octobre, en entier.",
      "duckdb.sql(\"SELECT SUM(poids) FROM 'resultats/h_ex2/mois=2026-10/*.parquet'\").fetchall()[0][0]", TETE_H + partition("h_ex2"),
      TETE_H + partition("h_ex2") + '''poids_octobre = int(duckdb.sql("SELECT SUM(poids) FROM 'resultats/h_ex2/mois=2026-10/*.parquet'").fetchall()[0][0])\n''',
      "Un seul dossier ouvert : sur trois ans d'historique, on lit 36 fois moins de données.",
      ex(TETE_H + partition("h_ex2") + '''poids_octobre = int(duckdb.sql("SELECT SUM(poids) FROM 'resultats/h_ex2/mois=2026-10/*.parquet'").fetchall()[0][0])\n''', "Juste.",
         noms=["poids_octobre"], requis=[(r"mois=2026-10", "Lire seulement le dossier mois=2026-10.")])),
    X(3, "Moyen", "Le retard moyen de chaque mois",
      "Sur tout l'historique rangé dans resultats/h_ex3, calculer le retard moyen par mois, rangé par mois. Terminer par retards : un dictionnaire mois → retard moyen arrondi à 1 décimale.",
      "read_parquet('resultats/h_ex3/*/*.parquet', hive_partitioning=true), GROUP BY mois, puis t.set_index(\"mois\")[\"retard\"].round(1).to_dict()", TETE_H + partition("h_ex3"),
      TETE_H + partition("h_ex3") + '''t = duckdb.sql("SELECT mois, AVG(retard) AS retard FROM read_parquet('resultats/h_ex3/*/*.parquet', hive_partitioning=true) GROUP BY mois ORDER BY mois").df()\nretards = t.set_index("mois")["retard"].round(1).to_dict()\n''',
      "hive_partitioning recrée la colonne mois à partir des noms de dossiers : elle n'est même pas écrite dans les fichiers.",
      ex(TETE_H + partition("h_ex3") + '''t = duckdb.sql("SELECT mois, AVG(retard) AS retard FROM read_parquet('resultats/h_ex3/*/*.parquet', hive_partitioning=true) GROUP BY mois ORDER BY mois").df()\nretards = t.set_index("mois")["retard"].round(1).to_dict()\n''',
         "Juste : novembre a été le mois le plus difficile.", noms=["retards"], requis=[(r"hive_partitioning", "Lire tous les dossiers avec hive_partitioning=true.")])),
    X(4, "Moyen", "Laisser DuckDB choisir les dossiers",
      "Sur tout l'historique rangé dans resultats/h_ex4, compter les livraisons de décembre avec WHERE mois = '2026-12' : nb_decembre. DuckDB n'ouvrira que le bon dossier.",
      "SELECT COUNT(*) FROM read_parquet('…/*/*.parquet', hive_partitioning=true) WHERE mois = '2026-12'", TETE_H + partition("h_ex4"),
      TETE_H + partition("h_ex4") + '''nb_decembre = duckdb.sql("SELECT COUNT(*) FROM read_parquet('resultats/h_ex4/*/*.parquet', hive_partitioning=true) WHERE mois = '2026-12'").fetchall()[0][0]\n''',
      "Un filtre sur la colonne de partition saute les autres dossiers sans les lire : on l'appelle l'élagage des partitions.",
      ex(TETE_H + partition("h_ex4") + '''nb_decembre = duckdb.sql("SELECT COUNT(*) FROM read_parquet('resultats/h_ex4/*/*.parquet', hive_partitioning=true) WHERE mois = '2026-12'").fetchall()[0][0]\n''',
         "Juste.", noms=["nb_decembre"], requis=[(r"WHERE", "Filtrer avec WHERE mois = '2026-12'.")])),
    X(5, "Moyen", "Choisir la bonne colonne",
      "Le dépôt regarde surtout les clients un par un. Ranger l'historique par client_id dans resultats/h_ex5 (efface avant), puis nb_dossiers = le nombre de sous-dossiers.",
      "PARTITION_BY (client_id), puis len(os.listdir(…))", TETE_H,
      TETE_H + partition("h_ex5", "client_id") + 'nb_dossiers = len(os.listdir("resultats/h_ex5"))\n',
      "La bonne colonne de partition dépend des questions qu'on pose le plus souvent.",
      ex(TETE_H + partition("h_ex5", "client_id") + 'nb_dossiers = len(os.listdir("resultats/h_ex5"))\n', "Juste.", noms=["nb_dossiers"],
         requis=[(r"PARTITION_BY \(client_id\)", "Ranger par client_id.")])),
    X(6, "Défi", "Ajouter le mois suivant",
      "Janvier arrive (déjà lu dans janvier). Ranger d'abord l'historique dans resultats/h_ex6 (efface avant), puis ajouter janvier dans le même dossier sans effacer le reste "
      "(un COPY de janvier avec PARTITION_BY (mois) et le réglage OVERWRITE_OR_IGNORE). Terminer par dossiers (la liste triée) et nb_total (le nombre de livraisons de tout le dossier).",
      "COPY (SELECT * FROM janvier) TO 'resultats/h_ex6' (FORMAT PARQUET, PARTITION_BY (mois), OVERWRITE_OR_IGNORE)",
      TETE_H + 'janvier = pd.DataFrame({"livraison": ["H13", "H14"], "jour": ["2027-01-04", "2027-01-05"], "client_id": [1, 3], "poids": [100, 160], "retard": [0, 5]})\njanvier["mois"] = janvier["jour"].str[:7]\n',
      TETE_H + 'janvier = pd.DataFrame({"livraison": ["H13", "H14"], "jour": ["2027-01-04", "2027-01-05"], "client_id": [1, 3], "poids": [100, 160], "retard": [0, 5]})\njanvier["mois"] = janvier["jour"].str[:7]\n'
      + partition("h_ex6") + '''duckdb.sql("COPY (SELECT * FROM janvier) TO 'resultats/h_ex6' (FORMAT PARQUET, PARTITION_BY (mois), OVERWRITE_OR_IGNORE)")
dossiers = sorted(os.listdir("resultats/h_ex6"))
nb_total = duckdb.sql("SELECT COUNT(*) FROM read_parquet('resultats/h_ex6/*/*.parquet', hive_partitioning=true)").fetchall()[0][0]
''',
      "Chaque nuit, le pipeline n'écrit que la partition du jour : l'historique grossit sans jamais être réécrit.",
      ex(TETE_H + 'janvier = pd.DataFrame({"livraison": ["H13", "H14"], "jour": ["2027-01-04", "2027-01-05"], "client_id": [1, 3], "poids": [100, 160], "retard": [0, 5]})\njanvier["mois"] = janvier["jour"].str[:7]\n'
         + partition("h_ex6") + '''duckdb.sql("COPY (SELECT * FROM janvier) TO 'resultats/h_ex6' (FORMAT PARQUET, PARTITION_BY (mois), OVERWRITE_OR_IGNORE)")
dossiers = sorted(os.listdir("resultats/h_ex6"))
nb_total = duckdb.sql("SELECT COUNT(*) FROM read_parquet('resultats/h_ex6/*/*.parquet', hive_partitioning=true)").fetchall()[0][0]
''', "Bravo : un historique qui s'allonge mois après mois.", noms=["dossiers", "nb_total"], requis=[(r"FROM janvier", "Écrire janvier avec un deuxième COPY.")])),
]

LECONS = [L721, L722, L723]
EXOS = {721: S721, 722: S722, 723: S723}
SUJETS = {721: "Types perdus en CSV", 722: "Parquet et DuckDB", 723: "Partitions"}
