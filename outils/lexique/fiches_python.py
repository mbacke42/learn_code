"""Fiches du lexique : Python et pandas."""
import statistics as st


def r(x, n=1):
    return f"{round(x, n):.{n}f}".replace(".", ",")


# ---------- calculs ----------
retards = [12, 0, 25, 8]
assert sum(retards) == 45 and len(retards) == 4
moy_ret = sum(retards) / len(retards)
assert moy_ret == 11.25
en_retard = [x for x in retards if x > 10]
assert en_retard == [12, 25]
doubles = [x * 2 for x in retards]
assert doubles == [24, 0, 50, 16]

villes = ["Reims", "Tagnon", "Reims", "Paris", "Tagnon"]
ret_v = [12, 4, 20, 30, 6]
par_ville = {}
for v, x in zip(villes, ret_v):
    par_ville.setdefault(v, []).append(x)
moy_ville = {v: sum(l) / len(l) for v, l in par_ville.items()}
assert moy_ville == {"Reims": 16, "Tagnon": 5, "Paris": 30}

notes_vides = [12, None, 25, None, 8]
connus = [x for x in notes_vides if x is not None]
assert connus == [12, 25, 8] and sum(connus) / 3 == 15
med_conn = st.median(connus)
assert med_conn == 12

FICHES = [
    # ---------------- Python ----------------
    {"id": "variable", "terme": "Variable", "theme": "Python",
     "variantes": ["variable", "variables"], "code": [],
     "definition": "Un nom qu'on donne à une valeur pour la retrouver plus tard. retard = 12 range 12 sous le nom retard.",
     "utilite": "Écrire un calcul une fois et le relancer avec d'autres valeurs : on change la valeur de la variable, pas tout le code. Un bon nom (retard_minutes plutôt que x) rend le code lisible par un collègue.",
     "exemple": "retard = 12\nretard = retard + 5\nprint(retard)   → 17\nLe signe = ne veut pas dire « égal » : Python calcule d'abord la droite (12 + 5), puis range le résultat sous le nom de gauche.",
     "confondre": [["condition", "== compare deux valeurs (vrai ou faux) ; = range une valeur dans une variable."]],
     "voir": [101, 102]},
    {"id": "type", "terme": "Type (int, float, str, bool)", "theme": "Python",
     "variantes": ["type", "types", "texte et un nombre"], "code": ["int", "float", "str", "bool", "type", "dtype", "dtypes", "astype"],
     "definition": "La nature d'une valeur : un nombre entier (int), un nombre à virgule (float), un texte (str) ou un vrai/faux (bool). Le type décide de ce qu'on peut faire avec.",
     "utilite": "Beaucoup d'erreurs viennent d'un nombre lu comme du texte : \"12\" + \"5\" colle les textes au lieu d'additionner. Dans un fichier, une colonne de retards en texte empêche de calculer une moyenne tant qu'on ne l'a pas convertie.",
     "exemple": "12 + 5        → 17      (deux int)\n\"12\" + \"5\"    → \"125\"   (deux str : on colle)\nint(\"12\") + 5 → 17      (on convertit d'abord)",
     "confondre": [["erreur", "Un mauvais type donne souvent une TypeError ou une ValueError."]],
     "voir": [101, 109, 116]},
    {"id": "liste", "terme": "Liste", "theme": "Python",
     "variantes": ["liste", "listes"], "code": ["append", "len"],
     "definition": "Une suite de valeurs rangées dans un ordre, entre crochets. On les retrouve par leur position, qui commence à 0.",
     "utilite": "Garder plusieurs mesures du même genre : les retards de la journée, les villes d'une tournée. On peut alors les compter, les additionner ou les parcourir avec une boucle.",
     "exemple": f"retards = {retards}\nretards[0]   → {retards[0]}   (le premier : position 0)\nretards[-1]  → {retards[-1]}    (le dernier)\nlen(retards) → {len(retards)} ; sum(retards) → {sum(retards)}",
     "confondre": [["dictionnaire", "Une liste se lit par position ; un dictionnaire se lit par nom."], ["numpy", "Un tableau NumPy calcule sur toutes les cases d'un coup ; une liste non."]],
     "voir": [102, 2, 107]},
    {"id": "dictionnaire", "terme": "Dictionnaire", "theme": "Python",
     "variantes": ["dictionnaire", "dictionnaires", "dict"], "code": ["dict", "keys", "values", "items"],
     "definition": "Des valeurs rangées par nom (la clé) plutôt que par position, entre accolades : {\"ville\": \"Reims\", \"retard\": 12}.",
     "utilite": "Décrire une chose qui a plusieurs informations différentes, comme une livraison (ville, retard, poids), ou ranger un résultat par groupe : un total par ville.",
     "exemple": f"livraison = {{\"ville\": \"Reims\", \"retard\": 12}}\nlivraison[\"retard\"]       → 12\nlivraison[\"poids\"] = 40    (on ajoute une clé)\nMoyenne par ville de {villes} avec {ret_v} : {moy_ville}",
     "confondre": [["liste", "Une liste se lit par position (0, 1, 2…) ; un dictionnaire par clé (\"ville\")."]],
     "voir": [103, 110]},
    {"id": "condition", "terme": "Condition (if)", "theme": "Python",
     "variantes": ["condition", "conditions", "if"], "sensible": ["if"], "code": ["if", "elif", "else", "and", "or", "not"],
     "definition": "Une question posée à Python, qui répond vrai (True) ou faux (False). Avec if, certaines lignes ne s'exécutent que si la réponse est vraie.",
     "utilite": "Toute règle métier est une condition : « si le retard dépasse 15 minutes, prévenir le client », « si le poids dépasse 1 000 kg, prendre le gros camion ».",
     "exemple": "retard = 25\nif retard > 15:\n    print(\"prévenir le client\")\nelse:\n    print(\"rien à faire\")\n→ prévenir le client   (car 25 > 15 est vrai)",
     "confondre": [["boucle", "if décide une fois ; for répète pour chaque élément. On met souvent un if dans un for."]],
     "voir": [104, 107]},
    {"id": "boucle", "terme": "Boucle (for)", "theme": "Python",
     "variantes": ["boucle", "boucles", "répéter"], "code": ["for", "while", "range", "in", "zip"],
     "definition": "Répéter les mêmes lignes pour chaque élément d'une liste, sans les réécrire.",
     "utilite": "Traiter toutes les livraisons de la journée de la même façon : additionner, compter celles en retard, construire une nouvelle liste.",
     "exemple": f"total = 0\nfor r in {retards}:\n    total = total + r\nÀ chaque tour : 12, puis 12, puis 37, puis {sum(retards)}.\nMoyenne : {sum(retards)} / {len(retards)} = {r(moy_ret, 2)}",
     "confondre": [["comprehension", "Une compréhension écrit une boucle simple sur une seule ligne."], ["numpy", "Avec NumPy ou pandas, on évite souvent la boucle : le calcul porte sur toute la colonne."]],
     "voir": [2, 107]},
    {"id": "comprehension", "terme": "Compréhension de liste", "theme": "Python",
     "variantes": ["compréhension", "compréhension de liste"], "code": [],
     "definition": "Une façon courte d'écrire une boucle qui construit une liste : [x * 2 for x in retards].",
     "utilite": "Transformer ou filtrer une liste en une ligne lisible : convertir des minutes en heures, garder les retards de plus de 10 minutes.",
     "exemple": f"retards = {retards}\n[x * 2 for x in retards]        → {doubles}\n[x for x in retards if x > 10]  → {en_retard}",
     "confondre": [["boucle", "Même résultat qu'une boucle for avec append, en plus court."]],
     "voir": [531, 529]},
    {"id": "fonction", "terme": "Fonction (def, return)", "theme": "Python",
     "variantes": ["fonction", "fonctions"], "code": ["def", "return", "lambda"],
     "definition": "Un calcul qu'on nomme une fois avec def, et qu'on réutilise en lui donnant des valeurs. return renvoie le résultat.",
     "utilite": "Ne pas copier-coller le même calcul partout : une fonction vitesse(distance, duree) sert pour toutes les tournées, et une correction se fait à un seul endroit.",
     "exemple": "def vitesse(distance, duree):\n    return distance / duree\nvitesse(120, 2)   → 60.0\nvitesse(45, 0.5)  → 90.0",
     "confondre": [["variable", "Une variable garde une valeur ; une fonction garde un calcul."]],
     "voir": [108, 110]},
    {"id": "erreur", "terme": "Message d'erreur (traceback)", "theme": "Python",
     "variantes": ["message d'erreur", "traceback", "erreur", "erreurs"], "code": ["TypeError", "ValueError", "KeyError", "NameError", "IndexError", "SyntaxError", "ZeroDivisionError"],
     "definition": "Le texte que Python affiche quand il s'arrête. Il se lit de bas en haut : la dernière ligne dit quoi (le type d'erreur), les lignes au-dessus disent où.",
     "utilite": "Trouver la vraie cause au lieu de deviner. Une KeyError dit qu'une clé ou une colonne n'existe pas ; une ValueError qu'une valeur a la mauvaise forme, comme int(\"12 min\").",
     "exemple": "int(\"12 min\")\n→ ValueError: invalid literal for int() with base 10: '12 min'\nLa cause : le texte contient « min ». On garde seulement le nombre : int(\"12 min\".split()[0]) → 12",
     "confondre": [["type", "Beaucoup d'erreurs viennent d'un type inattendu (un texte au lieu d'un nombre)."]],
     "voir": [109]},
    {"id": "numpy", "terme": "Tableau NumPy", "theme": "Python",
     "variantes": ["NumPy", "tableau NumPy", "vectorisé", "vectorisée"], "sensible": ["NumPy"], "code": ["np", "numpy", "array"],
     "definition": "Une liste de nombres qui sait calculer sur toutes ses cases d'un coup : tableau * 2 double chaque case, sans boucle.",
     "utilite": "Calculer vite sur des milliers de valeurs, et écrire des formules lisibles. pandas, scikit-learn et Keras reposent tous sur NumPy.",
     "exemple": f"retards = np.array({retards})\nretards * 2          → {doubles}\nretards[retards > 10] → {en_retard}   (on garde les cases qui répondent oui)",
     "confondre": [["liste", "Avec une liste, [12, 0] * 2 répète la liste : [12, 0, 12, 0]."]],
     "voir": [111, 510]},

    # ---------------- pandas ----------------
    {"id": "dataframe", "terme": "DataFrame (tableau pandas)", "theme": "pandas",
     "variantes": ["DataFrame", "DataFrames", "tableau pandas"], "sensible": ["DataFrame", "DataFrames"], "code": ["DataFrame", "pd", "head", "shape", "columns", "info", "describe"],
     "definition": "Un tableau avec des lignes et des colonnes nommées, comme une feuille Excel, que Python peut filtrer, trier et résumer.",
     "utilite": "C'est l'outil de base pour travailler sur un fichier de livraisons, de clients ou de camions : nettoyer, calculer de nouvelles colonnes, faire des moyennes par groupe.",
     "exemple": "df = pd.read_csv(\"livraisons.csv\")\ndf.shape   → (500, 6)   : 500 lignes, 6 colonnes\ndf.head()  : les 5 premières lignes\ndf[\"retard\"].mean() : la moyenne d'une colonne",
     "confondre": [["spark", "Un DataFrame Spark ressemble à un DataFrame pandas, mais il est réparti sur plusieurs machines et ne calcule qu'au moment d'une action."]],
     "voir": [112, 113]},
    {"id": "csv", "terme": "Fichier CSV", "theme": "pandas",
     "variantes": ["CSV", "fichier CSV"], "sensible": ["CSV"], "code": ["read_csv", "to_csv"],
     "definition": "Un fichier texte où chaque ligne est une ligne du tableau et où les valeurs sont séparées par des virgules (ou des points-virgules).",
     "utilite": "C'est le format d'échange le plus courant : export d'un logiciel de transport, d'Excel ou d'une base. Attention au séparateur et aux décimales : en France, Excel écrit souvent « ; » et « , ».",
     "exemple": "ville;retard\nReims;12,5\nTagnon;4\n→ pd.read_csv(\"f.csv\", sep=\";\", decimal=\",\")",
     "confondre": [["parquet", "Parquet garde les types des colonnes et se lit beaucoup plus vite ; un CSV n'est que du texte."]],
     "voir": [112]},
    {"id": "filtre", "terme": "Filtrer (masque booléen)", "theme": "pandas",
     "variantes": ["filtrer", "filtre", "masque"], "code": ["query", "isin", "between"],
     "definition": "Garder seulement les lignes qui répondent oui à une question. df[df[\"retard\"] > 10] garde les lignes où le retard dépasse 10.",
     "utilite": "Répondre à une question précise : les livraisons en retard à Reims, les camions de plus de 10 ans. On combine deux conditions avec & (et) ou | (ou), chacune entre parenthèses.",
     "exemple": f"retards {retards} → masque retard > 10 : [True, False, True, False]\nOn garde : {en_retard}\nDeux conditions : df[(df[\"retard\"] > 10) & (df[\"ville\"] == \"Reims\")]",
     "confondre": [["where_sql", "En SQL, c'est le rôle de WHERE."], ["condition", "Un if décide pour une seule valeur ; un masque répond pour chaque ligne."]],
     "voir": [114, 115]},
    {"id": "dates", "terme": "Dates (to_datetime)", "theme": "pandas",
     "variantes": ["date", "dates", "datetime"], "code": ["to_datetime", "dt", "Timedelta", "Timestamp"],
     "definition": "Transformer un texte comme \"2026-03-14 08:30\" en vraie date, avec laquelle Python sait calculer.",
     "utilite": "Tant qu'une date est du texte, on ne peut pas calculer une durée de livraison, trier dans le temps ou regrouper par semaine. Une fois convertie, livraison − départ donne directement une durée.",
     "exemple": "depart = pd.to_datetime(\"2026-03-14 08:30\")\narrivee = pd.to_datetime(\"2026-03-14 10:05\")\narrivee - depart → 1 heure 35 minutes, soit 95 minutes",
     "confondre": [["type", "Une colonne de dates lue comme texte a le type object : à vérifier avec dtypes."]],
     "voir": [116]},
    {"id": "valeurs_manquantes", "terme": "Valeurs manquantes (NaN)", "theme": "pandas",
     "variantes": ["valeur manquante", "valeurs manquantes", "cases vides", "case vide", "NaN"], "sensible": ["NaN"], "code": ["isna", "isnull", "dropna", "fillna", "notna"],
     "definition": "Une case sans valeur. pandas l'écrit NaN. On peut enlever les lignes concernées (dropna) ou remplir les cases (fillna).",
     "utilite": "Un fichier réel a presque toujours des trous : un poids non saisi, une heure d'arrivée oubliée. Il faut choisir : enlever perd des lignes, remplir invente une valeur. On compte d'abord combien il en manque.",
     "exemple": f"retards : {notes_vides}\nisna().sum() → 2 cases vides\ndropna() → {connus} (moyenne {r(sum(connus) / 3, 0)})\nfillna(médiane) → les vides deviennent {med_conn}",
     "confondre": [["doublons", "Une case vide est un trou ; un doublon est une ligne en trop."], ["fuite", "Si on remplit avec la moyenne, il faut la calculer sur l'entraînement seulement."]],
     "voir": [117, 120]},
    {"id": "doublons", "terme": "Doublons", "theme": "pandas",
     "variantes": ["doublon", "doublons", "en double", "lignes répétées"], "code": ["duplicated", "drop_duplicates"],
     "definition": "Des lignes qui apparaissent plusieurs fois, en entier ou pour une même clé (le même numéro de colis).",
     "utilite": "Un colis compté deux fois fausse les totaux et les moyennes. Ils viennent souvent d'un export relancé ou d'une jointure. drop_duplicates(subset=\"colis\", keep=\"last\") garde une seule ligne par colis.",
     "exemple": "colis : A1, A2, A1, A3\nduplicated(\"colis\") → False, False, True, False\nAprès drop_duplicates : A1, A2, A3 (3 colis au lieu de 4 lignes)",
     "confondre": [["jointure", "Une jointure sur une clé non unique crée des doublons."]],
     "voir": [118]},
    {"id": "groupby", "terme": "Regrouper (groupby)", "theme": "pandas",
     "variantes": ["par groupe", "groupby", "regrouper"], "sensible": ["groupby"], "code": ["groupby", "agg", "size", "count", "sum", "mean", "pivot_table", "value_counts"],
     "definition": "Ranger les lignes par groupe (par ville, par chauffeur), puis calculer un résultat pour chaque groupe.",
     "utilite": "Répondre aux questions de tableau de bord : retard moyen par ville, nombre de livraisons par chauffeur, chiffre d'affaires par client.",
     "exemple": f"villes : {villes}\nretards : {ret_v}\ndf.groupby(\"ville\")[\"retard\"].mean() → Paris 30, Reims 16, Tagnon 5",
     "confondre": [["group_by_sql", "C'est le GROUP BY de SQL, et le groupBy de Spark."]],
     "voir": [121, 125]},
    {"id": "jointure", "terme": "Jointure (merge, JOIN)", "theme": "pandas",
     "variantes": ["jointure", "jointures", "joindre", "réunir deux", "merge"], "sensible": ["merge"], "code": ["merge", "join", "JOIN", "concat"],
     "definition": "Réunir deux tableaux en reliant les lignes qui partagent une même clé, par exemple l'identifiant du client.",
     "utilite": "Les informations sont souvent éparpillées : les livraisons dans un fichier, les clients dans un autre. La jointure ajoute à chaque livraison le nom et la ville du client. Il faut toujours vérifier le nombre de lignes avant et après.",
     "exemple": "livraisons : 100 lignes ; clients : 40 lignes\nmerge(how=\"inner\") : garde les livraisons dont le client existe (ex. 97)\nmerge(how=\"left\")  : garde les 100 livraisons, avec du vide si le client manque",
     "confondre": [["left_join", "Inner garde les correspondances ; left garde toutes les lignes du tableau de gauche."], ["doublons", "Une clé répétée à droite multiplie les lignes."]],
     "voir": [122, 403, 307]},
    {"id": "matplotlib", "terme": "Graphique (Matplotlib)", "theme": "pandas",
     "variantes": ["Matplotlib", "graphique", "graphiques"], "sensible": ["Matplotlib"], "code": ["plt", "plot", "bar", "barh", "hist", "scatter", "xlabel", "ylabel", "title"],
     "definition": "La bibliothèque qui dessine des barres, des courbes ou des nuages de points à partir des données.",
     "utilite": "Montrer un résultat à quelqu'un qui ne lira pas le tableau : un titre qui dit la conclusion (« Paris a deux fois plus de retard que Reims ») et des axes nommés avec leur unité.",
     "exemple": "plt.bar([\"Paris\", \"Reims\", \"Tagnon\"], [30, 16, 5])\nplt.ylabel(\"retard moyen (min)\")\nplt.title(\"Paris a près de deux fois plus de retard que Reims\")",
     "confondre": [["moyenne", "Un graphique de moyennes cache la dispersion : une boîte à moustaches ou un histogramme la montre."]],
     "voir": [124, 125]},
]
