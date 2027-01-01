"""Étape « Les pipelines ETL » (leçons 731 à 734) : extraire, transformer, charger ; relancer sans doublon ; l'incrémental ; mini-projet."""
from commun_de import E, D, ex, C, R, X, fabrique

ETAPE_TITRE = "Les pipelines ETL"
BUT = "Objectif : écrire un pipeline qui extrait un fichier, le nettoie et le charge dans une base, qu'on peut relancer sans doublon, et qui ne charge que les nouveaux jours."
L = fabrique(ETAPE_TITRE)

J1, J2, J3 = "donnees/entrepot/jours/2026-12-01.csv", "donnees/entrepot/jours/2026-12-02.csv", "donnees/entrepot/jours/2026-12-03.csv"
ARR = "donnees/entrepot/arrivages.csv"
IMP = "import pandas as pd\nimport sqlite3\n"
TABLE = 'CREATE TABLE IF NOT EXISTS livraisons (livraison TEXT, jour TEXT, client_id INTEGER, poids REAL, retard REAL)'
EXT = '''
def extraire(chemin):
    return pd.read_csv(chemin)
'''
TRA = '''
def transformer(df):
    df = df.drop_duplicates()
    df = df[df["poids"].notna() & (df["poids"] >= 0)]
    return df
'''
CHA = '''
def charger(df, base):
    df.to_sql("livraisons", base, if_exists="append", index=False)
'''
CHA_J = f'''
def charger(df, base, jour):
    base.execute("{TABLE}")
    base.execute("DELETE FROM livraisons WHERE jour = ?", (jour,))
    df.to_sql("livraisons", base, if_exists="append", index=False)
'''
COMPTE = 'pd.read_sql("SELECT COUNT(*) AS n FROM livraisons", {b})["n"][0]'


# ---------------------------------------------------------------- 731 : extraire, transformer, charger
C731 = IMP + EXT + '''
def transformer(df):
    df = df.drop_duplicates()
    df = df[df["poids"].notna() & (df["poids"] >= 0)]
    df = df.assign(en_retard=df["retard"] > 10)
    return df
''' + CHA + f'''
base = sqlite3.connect(":memory:")
brut = extraire("{ARR}")
propre = transformer(brut)
charger(propre, base)
print(len(brut), len(propre))
print(pd.read_sql("SELECT livraison, poids, en_retard FROM livraisons", base))'''

S731_R1 = IMP + TRA
S731_R2 = IMP + EXT + TRA + CHA + f'''
base = sqlite3.connect(":memory:")
charger(transformer(extraire("{ARR}")), base)
nb = {COMPTE.format(b="base")}
print(nb)'''
S731_E = IMP + '''
def extraire(chemin):
    return pd.read_csv(chemin)

def transformer(df):
    df = df[df["retard"] <= 240]
    return df.assign(poids_t=df["poids"] / 1000)

def charger(df, base):
    df.to_sql("livraisons", base, if_exists="append", index=False)
'''

L731 = L(731, 1, "Comment écrire un pipeline ETL ?",
    "Un pipeline ETL, ce sont trois fonctions qui se passent le relais. Extraire : aller chercher les données là où elles sont (un fichier, une API). "
    "Transformer : les nettoyer et calculer ce qu'il faut (le contrôle de qualité vit ici). Charger : les écrire dans l'entrepôt. "
    "Ici l'entrepôt est une base SQLite, la base SQL livrée avec Python. Avec trois fonctions séparées, on peut tester, remplacer ou relancer chaque morceau seul.",
    "Les fonctions (Fondements), le contrôle de qualité (étape « La qualité des données ») et SQL.",
    "Découper un traitement en extraire, transformer et charger, et écrire dans une base avec to_sql.",
    C731,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "2": E("sqlite3 : une vraie base SQL, dans un fichier ou en mémoire, sans rien installer.", [], "il n'y a pas d'entrepôt."),
     "4": E("Extraire : on définit la fonction qui va chercher les données.", [("chemin", "le fichier change chaque jour : c'est un paramètre")], "rien n'est lu."),
     "5": E("Elle lit le fichier tel qu'il est, sans rien changer.", [("pourquoi ne rien changer", "si le résultat est faux, on sait que ce n'est pas la lecture")], "extraire ne renvoie rien."),
     "7": E("Transformer : le nettoyage.", [], "les données brutes iraient dans l'entrepôt."),
     "8": E("On retire les copies exactes.", [], "L22 serait chargée deux fois."),
     "9": E("On garde les poids remplis et positifs.", [("&", "et : les deux conditions à la fois")], "les poids vides ou négatifs passeraient."),
     "10": E("On calcule une colonne utile pour le tableau de bord.", [("assign", "renvoie un nouveau tableau avec la colonne en plus"), ("> 10", "plus de 10 minutes")],
             "le tableau de bord devrait refaire ce calcul à chaque fois."),
     "11": E("Le tableau propre repart vers celui qui a appelé.", [], "propre vaudrait None."),
     "13": E("Charger : écrire dans l'entrepôt.", [("base", "la connexion à la base")], "rien n'est écrit."),
     "14": E("to_sql écrit le tableau dans une table SQL.", [("\"livraisons\"", "le nom de la table"), ("if_exists=\"append\"", "ajoute à la suite si la table existe déjà"),
                                                         ("index=False", "n'écrit pas les numéros de ligne de pandas")], "la base reste vide."),
     "16": E("On ouvre l'entrepôt.", [("\":memory:\"", "une base en mémoire, qui disparaît à la fin ; en vrai, un fichier comme entrepot.db")], "pas de base."),
     "17": E("E : l'arrivage du matin, brut.", [], "rien à traiter."),
     "18": E("T : le nettoyage.", [], "rien à charger."),
     "19": E("L : le chargement.", [], "la base reste vide."),
     "20": E("8 lignes reçues, 5 gardées.", [], "rien ne s'affiche."),
     "21": E("On relit l'entrepôt en SQL : la table existe, avec la colonne en_retard.", [("read_sql", "le résultat d'une requête, en tableau pandas"), ("0 et 1", "SQLite n'a pas de True et False : il range 1 et 0")], "on ne vérifie pas ce qui a été chargé.")},
    [D("transformer reçoit 8 lignes, dont une copie exacte et deux poids impossibles (un vide, un négatif).", "len(transformer(brut))", "Combien en reste-t-il ?",
       [("8", "Non : le nettoyage retire des lignes."), ("5", "Oui : 8 moins la copie, moins le poids vide, moins le poids négatif."), ("6", "Non : les deux poids impossibles partent.")], 1),
     D("On appelle charger(propre, base) une deuxième fois.", "if_exists=\"append\"", "Combien de lignes dans la table ?",
       [("5", "Non : append ajoute à la suite."), ("10", "Oui : tout est chargé deux fois. C'est le problème de la leçon suivante."), ("Une erreur", "Non : la table existe, append ajoute.")], 1),
     D("Le fournisseur change son fichier en API.", "Quelle fonction faut-il réécrire ?", "Laquelle ?",
       [("Les trois", "Non : c'est tout l'intérêt de les séparer."), ("Seulement extraire", "Oui : transformer et charger reçoivent toujours un tableau."),
        ("Seulement charger", "Non : charger écrit dans l'entrepôt, qui ne change pas.")], 1)],
    C(C731, [(5, "read_csv"), (9, "notna"), (14, "to_sql"), (14, "append")],
      "Compléter les trois étages du pipeline.",
      ["Extraire lit un fichier CSV.", "Garder les poids qui ne sont pas vides : quelle méthode ?", "Quelle méthode écrit un tableau dans une base SQL ?",
       "Quel réglage ajoute à la suite d'une table existante ?"],
      "C'est juste : trois fonctions, trois responsabilités."),
    [R("La transformation laisse passer les poids négatifs. La réparer.",
       IMP + '''
def transformer(df):
    df = df.drop_duplicates()
    df = df[df["poids"].notna()]
    return df
''',
       ex(S731_R1, "Réparé : la règle de qualité vit dans transformer.",
          tests=[f"transformer(pd.read_csv('{ARR}'))['livraison'].tolist()", f"transformer(pd.read_csv('{J1}')).shape[0]"]),
       S731_R1),
     R("Le pipeline tourne, mais la base est vide : charger n'écrit rien. La réparer.",
       IMP + EXT + TRA + '''
def charger(df, base):
    df.to_csv("livraisons.csv", index=False)
''' + f'''
base = sqlite3.connect(":memory:")
charger(transformer(extraire("{ARR}")), base)
nb = {COMPTE.format(b="base")}
print(nb)''',
       ex(S731_R2, "Réparé : charger écrit dans l'entrepôt, pas dans un fichier à côté.", noms=["nb"]),
       S731_R2)],
    {"consigne": "Écrire les trois fonctions d'un autre pipeline : extraire(chemin) lit le CSV ; transformer(df) garde les retards de 240 minutes au plus, et ajouter la colonne poids_t "
                 "(le poids en tonnes) ; charger(df, base) écrit dans la table livraisons, à la suite.",
     "code": IMP + "\ndef extraire(chemin):\n    pass\n\ndef transformer(df):\n    pass\n\ndef charger(df, base):\n    pass\n",
     "indices": ["return pd.read_csv(chemin)", "df = df[df[\"retard\"] <= 240], puis return df.assign(poids_t=df[\"poids\"] / 1000)",
                 "df.to_sql(\"livraisons\", base, if_exists=\"append\", index=False)"],
     "solution": S731_E,
     "exercice": ex(S731_E, "C'est juste : le pipeline a ses trois étages.",
                    tests=[f"extraire('{J2}')['livraison'].tolist()", f"transformer(extraire('{ARR}'))['poids_t'].tolist()",
                           {"avant": f"b = sqlite3.connect(':memory:')", "appel": f"charger(transformer(extraire('{J1}')), b)",
                            "puis": COMPTE.format(b="b").replace('"', "'")}])})

S731 = [
    X(1, "Facile", "Extraire",
      "Écrire extraire(chemin), qui lit le fichier CSV et renvoie le tableau.", "return pd.read_csv(chemin)", IMP + "\ndef extraire(chemin):\n    pass\n",
      IMP + EXT, "La plus petite fonction du pipeline, mais c'est elle qu'on change quand la source change.",
      ex(IMP + EXT, "Juste.", tests=[f"extraire('{J1}')['livraison'].tolist()", f"extraire('{J3}').shape[0]"])),
    X(2, "Facile", "Transformer",
      "Écrire transformer(df), qui retire les copies exactes et garde seulement les poids remplis et positifs (0 compris).",
      "drop_duplicates(), puis df[df[\"poids\"].notna() & (df[\"poids\"] >= 0)]", IMP + "\ndef transformer(df):\n    pass\n",
      IMP + TRA, "Le contrôle de qualité de l'étape précédente devient une étape du pipeline.",
      ex(IMP + TRA, "Juste.", tests=[f"transformer(pd.read_csv('{ARR}'))['livraison'].tolist()", f"transformer(pd.read_csv('{J2}')).shape[0]"])),
    X(3, "Moyen", "Charger",
      "Écrire charger(df, base), qui écrit df dans la table livraisons de la base, à la suite de ce qui y est déjà.",
      "df.to_sql(\"livraisons\", base, if_exists=\"append\", index=False)", IMP + "\ndef charger(df, base):\n    pass\n", IMP + CHA,
      "if_exists vaut « fail » par défaut : sans append, le deuxième jour planterait.",
      ex(IMP + CHA, "Juste.", tests=[{"avant": "b = sqlite3.connect(':memory:')", "appel": f"charger(pd.read_csv('{J1}'), b)", "puis": COMPTE.format(b="b").replace('"', "'")},
                                     {"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b)", "appel": f"charger(pd.read_csv('{J2}'), b)",
                                      "puis": COMPTE.format(b="b").replace('"', "'")}])),
    X(4, "Moyen", "Une transformation qui calcule",
      "Écrire transformer(df), qui renvoie df avec une colonne en_retard : True si le retard dépasse 10 minutes.", "return df.assign(en_retard=df[\"retard\"] > 10)",
      IMP + "\ndef transformer(df):\n    pass\n", IMP + '\ndef transformer(df):\n    return df.assign(en_retard=df["retard"] > 10)\n',
      "assign renvoie un nouveau tableau : le tableau reçu n'est pas modifié, ce qui évite bien des surprises.",
      ex(IMP + '\ndef transformer(df):\n    return df.assign(en_retard=df["retard"] > 10)\n', "Juste.",
         tests=[f"transformer(pd.read_csv('{J1}'))['en_retard'].tolist()", f"transformer(pd.read_csv('{J2}'))['en_retard'].tolist()"])),
    X(5, "Moyen", "Lancer le pipeline",
      "Les trois fonctions sont écrites. Ouvrir une base en mémoire, faire passer le fichier du 2026-12-02 par le pipeline, puis nb = le nombre de lignes de la table livraisons.",
      "base = sqlite3.connect(\":memory:\"), puis charger(transformer(extraire(…)), base), puis pd.read_sql(\"SELECT COUNT(*) AS n FROM livraisons\", base)[\"n\"][0]",
      IMP + EXT + TRA + CHA, IMP + EXT + TRA + CHA + f'\nbase = sqlite3.connect(":memory:")\ncharger(transformer(extraire("{J2}")), base)\nnb = {COMPTE.format(b="base")}\n',
      "Une ligne pour tout le pipeline : charger(transformer(extraire(…))). Chaque fonction reçoit ce que la précédente renvoie.",
      ex(IMP + EXT + TRA + CHA + f'\nbase = sqlite3.connect(":memory:")\ncharger(transformer(extraire("{J2}")), base)\nnb = {COMPTE.format(b="base")}\n', "Juste.", noms=["nb"],
         requis=[(r"charger\(", "Lancer le pipeline avec charger(transformer(extraire(…)), base).")])),
    X(6, "Défi", "Le pipeline en une fonction",
      "Écrire pipeline(chemin, base), qui enchaîne extraire, transformer et charger, puis renvoie le nombre de lignes chargées par cet appel.",
      "propre = transformer(extraire(chemin)), charger(propre, base), return len(propre)", IMP + EXT + TRA + CHA + "\ndef pipeline(chemin, base):\n    pass\n",
      IMP + EXT + TRA + CHA + '\ndef pipeline(chemin, base):\n    propre = transformer(extraire(chemin))\n    charger(propre, base)\n    return len(propre)\n',
      "Renvoyer le nombre de lignes chargées, c'est le minimum pour qu'un orchestrateur sache ce qui s'est passé.",
      ex(IMP + EXT + TRA + CHA + '\ndef pipeline(chemin, base):\n    propre = transformer(extraire(chemin))\n    charger(propre, base)\n    return len(propre)\n', "Bravo.",
         tests=[{"avant": "b = sqlite3.connect(':memory:')", "appel": f"pipeline('{ARR}', b)", "puis": COMPTE.format(b="b").replace('"', "'")},
                {"avant": "b = sqlite3.connect(':memory:')", "appel": f"pipeline('{J3}', b)"}])),
]

# ---------------------------------------------------------------- 732 : relancer sans doublon
C732 = IMP + CHA_J + f'''
base = sqlite3.connect(":memory:")
jour1 = pd.read_csv("{J1}")
charger(jour1, base, "2026-12-01")
charger(jour1, base, "2026-12-01")
print({COMPTE.format(b="base")})
charger(pd.read_csv("{J2}"), base, "2026-12-02")
print(pd.read_sql("SELECT jour, COUNT(*) AS n FROM livraisons GROUP BY jour", base))'''

S732_R1 = IMP + CHA_J
S732_R2 = IMP + CHA_J.replace("    base.execute(\"DELETE", "    base.execute(\"DELETE")
S732_E = IMP + f'''
def charger(df, base):
    base.execute("{TABLE}")
    for numero in df["livraison"]:
        base.execute("DELETE FROM livraisons WHERE livraison = ?", (numero,))
    df.to_sql("livraisons", base, if_exists="append", index=False)
'''
L732 = L(732, 2, "Comment relancer un pipeline sans créer de doublons ?",
    "Un pipeline tombe en panne : coupure réseau, fichier en retard. On le relance, parfois deux ou trois fois. Si chaque lancement ajoute ses lignes, "
    "l'entrepôt se remplit de doublons. Un bon pipeline est idempotent : le lancer une fois ou dix fois donne le même résultat. "
    "La façon la plus simple : effacer d'abord ce qu'on s'apprête à recharger, ici le jour, puis écrire.",
    "La leçon précédente, et DELETE … WHERE en SQL.",
    "Créer la table si elle n'existe pas, effacer le jour avant de le recharger, et passer une valeur à une requête avec ?.",
    C732,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "2": E("Et sqlite3.", [], "il n'y a pas d'entrepôt."),
     "4": E("charger reçoit maintenant le jour qu'elle charge.", [("jour", "ce qu'on remplacera si on relance")], "on ne saurait pas quoi effacer."),
     "5": E("On crée la table si elle n'existe pas encore, avec ses colonnes et leurs types.", [("IF NOT EXISTS", "ne fait rien la deuxième fois"),
                                                                                               ("TEXT, INTEGER, REAL", "texte, entier, nombre à virgule")],
            "le premier DELETE planterait : la table n'existe pas encore."),
     "6": E("On efface ce jour-là, s'il a déjà été chargé.", [("?", "une place pour une valeur, remplie par (jour,)"),
                                                            ("pourquoi ?", "on ne colle jamais une valeur dans le texte SQL : c'est la porte ouverte aux erreurs et aux attaques")],
            "chaque relance ajouterait une copie du jour."),
     "7": E("Puis on écrit le jour, comme avant.", [], "la base resterait vide."),
     "9": E("L'entrepôt, vide.", [], "pas de base."),
     "10": E("Le fichier du premier jour.", [], "rien à charger."),
     "11": E("Premier chargement : 3 lignes.", [], "rien n'est chargé."),
     "12": E("On relance, comme après une panne.", [("effet", "le DELETE retire les 3 lignes, puis on réécrit les mêmes 3")], "on ne voit pas que la relance est sans danger."),
     "13": E("Toujours 3 lignes : le pipeline est idempotent.", [], "rien ne s'affiche."),
     "14": E("Le jour suivant s'ajoute sans toucher au premier.", [("WHERE jour = ?", "n'efface que le jour chargé")], "le deuxième jour manquerait."),
     "15": E("3 lignes par jour, pas une de plus.", [], "rien ne s'affiche.")},
    [D("Sans la ligne DELETE, on charge trois fois le même jour de 3 lignes.", "SELECT COUNT(*) FROM livraisons", "Combien de lignes ?",
       [("3", "Non : chaque chargement ajoute."), ("9", "Oui : trois copies de chaque livraison."), ("Une erreur", "Non : SQLite ne sait pas que ce sont des doublons.")], 1),
     D("On écrit DELETE FROM livraisons, sans WHERE.", "charger(jour2, base, \"2026-12-02\")", "Que devient le premier jour ?",
       [("Il reste", "Non : sans WHERE, on efface tout."), ("Il disparaît", "Oui : la table ne contient plus que le dernier jour chargé. Le WHERE est la ligne la plus importante."),
        ("Il est en double", "Non.")], 1),
     D("Le fichier du jour est corrigé par le fournisseur à midi.", "On relance le pipeline pour ce jour.", "Que contient la table ?",
       [("L'ancienne et la nouvelle version", "Non : le DELETE efface l'ancienne."), ("Seulement la version corrigée", "Oui : effacer puis réécrire remplace proprement le jour."),
        ("Seulement l'ancienne", "Non : on a bien réécrit.")], 1)],
    C(C732, [(5, "IF NOT EXISTS"), (6, "DELETE"), (6, "?"), (7, "append")],
      "Compléter le chargement idempotent.",
      ["Créer la table seulement si elle n'existe pas : CREATE TABLE … ?", "Quelle commande SQL efface des lignes ?", "La place de la valeur dans la requête.",
       "Après avoir effacé, on ajoute à la suite."],
      "C'est juste : on peut relancer ce pipeline autant de fois qu'on veut."),
    [R("Relancer le même jour double les lignes. Ajouter l'effacement du jour avant l'écriture.",
       IMP + f'''
def charger(df, base, jour):
    base.execute("{TABLE}")
    df.to_sql("livraisons", base, if_exists="append", index=False)
''',
       ex(S732_R1, "Réparé : effacer, puis écrire. Le pipeline est idempotent.",
          tests=[{"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b, '2026-12-01')", "appel": f"charger(pd.read_csv('{J1}'), b, '2026-12-01')",
                  "puis": COMPTE.format(b="b").replace('"', "'"), "aide": "Après deux chargements du même jour, il doit rester 3 lignes."}]),
       S732_R1),
     R("Charger le deuxième jour efface le premier. Réparer la ligne DELETE.",
       IMP + f'''
def charger(df, base, jour):
    base.execute("{TABLE}")
    base.execute("DELETE FROM livraisons")
    df.to_sql("livraisons", base, if_exists="append", index=False)
''',
       ex(S732_R2, "Réparé : le WHERE limite l'effacement au jour qu'on recharge.",
          tests=[{"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b, '2026-12-01')", "appel": f"charger(pd.read_csv('{J2}'), b, '2026-12-02')",
                  "puis": COMPTE.format(b="b").replace('"', "'"), "aide": "Après le deuxième jour, il doit y avoir 6 lignes : 3 par jour."}]),
       S732_R2)],
    {"consigne": "Une autre façon d'être idempotent : écrire charger(df, base), qui crée la table si besoin, efface une à une les livraisons de df déjà présentes (par leur numéro), puis écrit df.",
     "code": IMP + "\ndef charger(df, base):\n    pass\n",
     "indices": [f"base.execute(\"{TABLE}\")", "for numero in df[\"livraison\"]: base.execute(\"DELETE FROM livraisons WHERE livraison = ?\", (numero,))",
                 "Puis df.to_sql(\"livraisons\", base, if_exists=\"append\", index=False)"],
     "solution": S732_E,
     "exercice": ex(S732_E, "C'est juste : chaque livraison est remplacée par sa dernière version.",
                    tests=[{"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b)", "appel": f"charger(pd.read_csv('{J1}'), b)", "puis": COMPTE.format(b="b").replace('"', "'")},
                           {"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b)", "appel": f"charger(pd.read_csv('{J1}').head(1), b)",
                            "puis": COMPTE.format(b="b").replace('"', "'")},
                           {"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b)", "appel": f"charger(pd.read_csv('{J2}'), b)",
                            "puis": COMPTE.format(b="b").replace('"', "'")}])})

S732 = [
    X(1, "Facile", "Créer la table",
      "Écrire creer(base), qui crée la table livraisons si elle n'existe pas (avec les colonnes de la leçon).", f"base.execute(\"{TABLE}\")",
      IMP + "\ndef creer(base):\n    pass\n", IMP + f'\ndef creer(base):\n    base.execute("{TABLE}")\n',
      "Écrire le schéma de la table, c'est décider des types une fois pour toutes, au lieu de laisser deviner pandas.",
      ex(IMP + f'\ndef creer(base):\n    base.execute("{TABLE}")\n', "Juste.",
         tests=[{"avant": "b = sqlite3.connect(':memory:')", "appel": "creer(b)", "puis": COMPTE.format(b="b").replace('"', "'")},
                {"avant": "b = sqlite3.connect(':memory:')\ncreer(b)", "appel": "creer(b)", "puis": "[r[1] for r in b.execute('PRAGMA table_info(livraisons)')]"}])),
    X(2, "Facile", "Effacer un jour",
      "Écrire effacer(base, jour), qui efface les livraisons de ce jour, avec une requête à ?.", "base.execute(\"DELETE FROM livraisons WHERE jour = ?\", (jour,))",
      IMP + "\ndef effacer(base, jour):\n    pass\n", IMP + '\ndef effacer(base, jour):\n    base.execute("DELETE FROM livraisons WHERE jour = ?", (jour,))\n',
      "(jour,) avec une virgule : c'est un tuple d'une seule valeur, ce qu'attend execute.",
      ex(IMP + '\ndef effacer(base, jour):\n    base.execute("DELETE FROM livraisons WHERE jour = ?", (jour,))\n', "Juste.",
         tests=[{"avant": f"b = sqlite3.connect(':memory:')\npd.concat([pd.read_csv('{J1}'), pd.read_csv('{J2}')]).to_sql('livraisons', b, index=False)",
                 "appel": "effacer(b, '2026-12-01')", "puis": COMPTE.format(b="b").replace('"', "'")},
                {"avant": f"b = sqlite3.connect(':memory:')\npd.read_csv('{J1}').to_sql('livraisons', b, index=False)", "appel": "effacer(b, '2026-12-09')",
                 "puis": COMPTE.format(b="b").replace('"', "'")}],
         interdits=[(r"f\"DELETE|f'DELETE|\+ *jour", "Ne colle pas le jour dans le texte : utiliser ? et (jour,).")])),
    X(3, "Moyen", "Vérifier l'idempotence",
      "charger (celle de la leçon) est écrite. Charger le premier jour deux fois de suite dans une base en mémoire, puis nb = le nombre de lignes.",
      "Deux appels à charger(…, base, \"2026-12-01\"), puis le COUNT(*).", IMP + CHA_J,
      IMP + CHA_J + f'\nbase = sqlite3.connect(":memory:")\ncharger(pd.read_csv("{J1}"), base, "2026-12-01")\ncharger(pd.read_csv("{J1}"), base, "2026-12-01")\nnb = {COMPTE.format(b="base")}\n',
      "Lancer deux fois et compter : c'est le test qu'on écrit pour tout pipeline.",
      ex(IMP + CHA_J + f'\nbase = sqlite3.connect(":memory:")\ncharger(pd.read_csv("{J1}"), base, "2026-12-01")\ncharger(pd.read_csv("{J1}"), base, "2026-12-01")\nnb = {COMPTE.format(b="base")}\n',
         "Juste : 3, pas 6.", noms=["nb"], requis=[(r"charger\([\s\S]*charger\(", "Appeler charger deux fois.")])),
    X(4, "Moyen", "Remplacer par une version corrigée",
      "Charger le premier jour, puis une version corrigée où la livraison L02 a un retard de 20 (déjà préparée dans corrige). Terminer par retard_l02, lu dans la base.",
      "charger(jour1, …), charger(corrige, …), puis base.execute(\"SELECT retard FROM livraisons WHERE livraison = 'L02'\").fetchone()[0]",
      IMP + CHA_J + f'\nbase = sqlite3.connect(":memory:")\njour1 = pd.read_csv("{J1}")\ncorrige = jour1.copy()\ncorrige.loc[corrige["livraison"] == "L02", "retard"] = 20\n',
      IMP + CHA_J + f'\nbase = sqlite3.connect(":memory:")\njour1 = pd.read_csv("{J1}")\ncorrige = jour1.copy()\ncorrige.loc[corrige["livraison"] == "L02", "retard"] = 20\n'
      + 'charger(jour1, base, "2026-12-01")\ncharger(corrige, base, "2026-12-01")\nretard_l02 = base.execute("SELECT retard FROM livraisons WHERE livraison = \'L02\'").fetchone()[0]\n',
      "La correction remplace l'ancienne version : un seul L02, avec la bonne valeur.",
      ex(IMP + CHA_J + f'\nbase = sqlite3.connect(":memory:")\njour1 = pd.read_csv("{J1}")\ncorrige = jour1.copy()\ncorrige.loc[corrige["livraison"] == "L02", "retard"] = 20\n'
         + 'charger(jour1, base, "2026-12-01")\ncharger(corrige, base, "2026-12-01")\nretard_l02 = base.execute("SELECT retard FROM livraisons WHERE livraison = \'L02\'").fetchone()[0]\n',
         "Juste.", noms=["retard_l02"])),
    X(5, "Moyen", "Combien de fois chaque livraison ?",
      "Écrire doublons(base), qui renvoie la liste des numéros de livraison présents plus d'une fois dans la table, triée.",
      "SELECT livraison FROM livraisons GROUP BY livraison HAVING COUNT(*) > 1 ORDER BY livraison, puis [r[0] for r in base.execute(…)]",
      IMP + "\ndef doublons(base):\n    pass\n",
      IMP + '\ndef doublons(base):\n    return [r[0] for r in base.execute("SELECT livraison FROM livraisons GROUP BY livraison HAVING COUNT(*) > 1 ORDER BY livraison")]\n',
      "Cette requête est le contrôle qu'on lance après chaque chargement : elle doit renvoyer une liste vide.",
      ex(IMP + '\ndef doublons(base):\n    return [r[0] for r in base.execute("SELECT livraison FROM livraisons GROUP BY livraison HAVING COUNT(*) > 1 ORDER BY livraison")]\n', "Juste.",
         tests=[{"avant": f"b = sqlite3.connect(':memory:')\nj = pd.read_csv('{J1}')\npd.concat([j, j.head(2)]).to_sql('livraisons', b, index=False)", "appel": "doublons(b)"},
                {"avant": f"b = sqlite3.connect(':memory:')\npd.read_csv('{J2}').to_sql('livraisons', b, index=False)", "appel": "doublons(b)"}])),
    X(6, "Défi", "Charger et vérifier",
      "Écrire charger(df, base, jour) idempotente, comme dans la leçon, mais qui renvoie aussi le nombre total de lignes de la table après le chargement.",
      "Reprendre la leçon, puis return base.execute(\"SELECT COUNT(*) FROM livraisons\").fetchone()[0]", IMP + "\ndef charger(df, base, jour):\n    pass\n",
      IMP + CHA_J + '    return base.execute("SELECT COUNT(*) FROM livraisons").fetchone()[0]\n',
      "Un chargement qui dit combien de lignes il laisse : l'orchestrateur pourra comparer d'un jour à l'autre.",
      ex(IMP + CHA_J + '    return base.execute("SELECT COUNT(*) FROM livraisons").fetchone()[0]\n', "Bravo.",
         tests=[{"avant": "b = sqlite3.connect(':memory:')", "appel": f"charger(pd.read_csv('{J1}'), b, '2026-12-01')"},
                {"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b, '2026-12-01')", "appel": f"charger(pd.read_csv('{J1}'), b, '2026-12-01')"},
                {"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J1}'), b, '2026-12-01')", "appel": f"charger(pd.read_csv('{J3}'), b, '2026-12-03')"}])),
]

# ---------------------------------------------------------------- 733 : l'incrémental
DOSSIER = "donnees/entrepot/jours"
DERNIER = '''
def dernier_jour(base):
    base.execute("''' + TABLE + '''")
    return base.execute("SELECT MAX(jour) FROM livraisons").fetchone()[0] or ""
'''
C733 = "import os\n" + IMP + CHA_J + DERNIER + f'''
base = sqlite3.connect(":memory:")
charger(pd.read_csv("{J1}"), base, "2026-12-01")
charges = []
for fichier in sorted(os.listdir("{DOSSIER}")):
    jour = fichier[:10]
    if jour > dernier_jour(base):
        charger(pd.read_csv("{DOSSIER}/" + fichier), base, jour)
        charges.append(jour)
print(charges)
print({COMPTE.format(b="base")})'''

S733_R1 = "import os\n" + IMP + DERNIER
S733_R2 = "import os\n" + IMP + f'''
def nouveaux(dossier, dernier):
    return [f[:10] for f in sorted(os.listdir(dossier)) if f[:10] > dernier]
'''
S733_E = "import os\n" + IMP + CHA_J + DERNIER + f'''
def incremental(base, dossier):
    charges = []
    for fichier in sorted(os.listdir(dossier)):
        jour = fichier[:10]
        if jour > dernier_jour(base):
            charger(pd.read_csv(dossier + "/" + fichier), base, jour)
            charges.append(jour)
    return charges
'''
L733 = L(733, 3, "Comment ne charger que les nouveaux jours ?",
    "Chaque nuit, un nouveau fichier arrive dans le dossier : 2026-12-01.csv, 2026-12-02.csv… Tout recharger chaque nuit marche au début, puis devient de plus en plus long. "
    "Un chargement incrémental ne prend que ce qui est nouveau. Pour savoir où il en est, il regarde dans l'entrepôt le dernier jour déjà chargé : on l'appelle le filigrane "
    "(watermark). Si une nuit le pipeline n'a pas tourné, la nuit suivante rattrape les deux jours toute seule.",
    "La leçon précédente (charger un jour sans doublon), os.listdir (étape « Formats et stockage »), et MAX en SQL.",
    "Lire le dernier jour chargé, comparer des dates écrites AAAA-MM-JJ, et ne charger que les fichiers plus récents.",
    C733,
    {"1": E("os, pour lister les fichiers du dossier.", [], "os n'existe pas."),
     "2": E("On prend pandas.", [], "pd n'existe pas."),
     "3": E("Et sqlite3.", [], "il n'y a pas d'entrepôt."),
     "5": E("charger, de la leçon précédente : elle efface puis écrit le jour.", [], "rien n'est chargé."),
     "6": E("La table est créée si besoin.", [], "le DELETE planterait."),
     "7": E("Le jour est effacé s'il existait.", [], "une relance doublerait le jour."),
     "8": E("Puis écrit.", [], "rien n'est écrit."),
     "10": E("Le filigrane : jusqu'où est-on déjà allé ?", [], "on ne sait pas quoi charger."),
     "11": E("La table doit exister pour qu'on l'interroge.", [], "la première nuit, la requête planterait."),
     "12": E("Le plus grand jour de la table, ou un texte vide si elle est vide.", [("MAX(jour)", "le dernier jour chargé"),
                                                                                  ("or \"\"", "la table vide renvoie None ; \"\" est plus petit que n'importe quel jour")],
             "la comparaison avec None planterait."),
     "14": E("L'entrepôt.", [], "pas de base."),
     "15": E("Le premier jour a déjà été chargé hier soir.", [], "tout serait nouveau."),
     "16": E("La liste des jours chargés cette nuit.", [], "on ne saurait pas ce qui a été fait."),
     "17": E("On parcourt les fichiers du dossier, dans l'ordre.", [("sorted", "les dates AAAA-MM-JJ se rangent dans l'ordre du calendrier")], "aucun fichier n'est regardé."),
     "18": E("Le jour se lit dans le nom du fichier.", [("[:10]", "« 2026-12-02.csv » donne « 2026-12-02 »")], "on ne connaît pas le jour."),
     "19": E("Seulement s'il est plus récent que le filigrane.", [("> entre deux textes", "marche pour les dates écrites AAAA-MM-JJ, pas pour JJ/MM/AAAA")],
             "chaque fichier serait rechargé."),
     "20": E("On charge ce jour-là.", [], "rien n'est chargé."),
     "21": E("Et on le note.", [], "le compte rendu serait vide."),
     "22": E("2026-12-02 et 2026-12-03 : le premier jour, déjà présent, a été sauté.", [], "rien ne s'affiche."),
     "23": E("8 lignes : 3 + 3 + 2.", [], "rien ne s'affiche.")},
    [D("La table contient déjà le 2026-12-01 et le 2026-12-02.", "dernier_jour(base)", "Que renvoie-t-elle ?",
       [("\"2026-12-02\"", "Oui : MAX du texte, et l'ordre AAAA-MM-JJ est celui du calendrier."), ("\"2026-12-01\"", "Non : c'est le plus petit."), ("2", "Non : c'est le jour entier, en texte.")], 0),
     D("Le pipeline n'a pas tourné le 2 ni le 3 décembre (serveur éteint).", "Le 4 au soir, il tourne avec les fichiers du 2, du 3 et du 4.", "Que charge-t-il ?",
       [("Seulement le 4", "Non : il compare au filigrane, qui est resté au 1er."), ("Le 2, le 3 et le 4", "Oui : il rattrape tout seul les jours manqués."),
        ("Rien", "Non : trois jours sont plus récents que le filigrane.")], 1),
     D("Les fichiers s'appellent 01-12-2026.csv, 02-12-2026.csv, 01-01-2027.csv.", "On les compare comme du texte.", "Que se passe-t-il le 1er janvier ?",
       [("Tout va bien", "Non : « 01-01-2027 » est plus petit que « 02-12-2026 » en texte."), ("Le 1er janvier n'est jamais chargé", "Oui : c'est pour ça qu'on écrit toujours les dates AAAA-MM-JJ."),
        ("Une erreur", "Non : Python compare sans rien dire.")], 1)],
    C(C733, [(12, "MAX"), (17, "listdir"), (18, "10"), (19, ">")],
      "Compléter le chargement incrémental.",
      ["Le dernier jour de la table : quelle fonction SQL ?", "Quelle fonction de os donne la liste des fichiers d'un dossier ?", "Combien de caractères fait AAAA-MM-JJ ?",
       "On charge seulement si le jour est plus… que le filigrane : quel signe ?"],
      "C'est juste : le pipeline ne charge que ce qu'il n'a pas encore vu."),
    [R("Quand la table est vide, dernier_jour renvoie None, et la comparaison jour > None plante. La réparer.",
       "import os\n" + IMP + '''
def dernier_jour(base):
    base.execute("''' + TABLE + '''")
    return base.execute("SELECT MAX(jour) FROM livraisons").fetchone()[0]
''',
       ex(S733_R1, "Réparé : or \"\" donne un point de départ plus petit que tous les jours.",
          tests=[{"avant": "b = sqlite3.connect(':memory:')", "appel": "dernier_jour(b)", "aide": "La table est vide : on attend \"\", pas None."},
                 {"avant": f"b = sqlite3.connect(':memory:')\npd.read_csv('{J2}').to_sql('livraisons', b, index=False)", "appel": "dernier_jour(b)"}]),
       S733_R1),
     R("nouveaux(dossier, dernier) doit renvoyer les jours plus récents que dernier, mais elle renvoie les plus anciens. Réparer la comparaison.",
       "import os\n" + IMP + '''
def nouveaux(dossier, dernier):
    return [f[:10] for f in sorted(os.listdir(dossier)) if f[:10] < dernier]
''',
       ex(S733_R2, "Réparé : on charge ce qui vient après le filigrane.",
          tests=[f"nouveaux('{DOSSIER}', '2026-12-01')", f"nouveaux('{DOSSIER}', '')", f"nouveaux('{DOSSIER}', '2026-12-03')"]),
       S733_R2)],
    {"consigne": "Mettre la boucle de la leçon dans une fonction incremental(base, dossier) : elle charge chaque fichier plus récent que le filigrane, et renvoie la liste des jours chargés.",
     "code": "import os\n" + IMP + CHA_J + DERNIER + "\ndef incremental(base, dossier):\n    pass\n",
     "indices": ["charges = [], puis for fichier in sorted(os.listdir(dossier)):", "jour = fichier[:10] ; if jour > dernier_jour(base): …",
                 "charger(pd.read_csv(dossier + \"/\" + fichier), base, jour), charges.append(jour), et return charges à la fin."],
     "solution": S733_E,
     "exercice": ex(S733_E, "C'est juste : le chargement incrémental rattrape tout seul les jours manqués.",
                    tests=[{"avant": "b = sqlite3.connect(':memory:')", "appel": f"incremental(b, '{DOSSIER}')", "puis": COMPTE.format(b="b").replace('"', "'")},
                           {"avant": f"b = sqlite3.connect(':memory:')\nincremental(b, '{DOSSIER}')", "appel": f"incremental(b, '{DOSSIER}')",
                            "aide": "Le deuxième lancement ne doit rien recharger : la liste est vide."},
                           {"avant": f"b = sqlite3.connect(':memory:')\ncharger(pd.read_csv('{J2}'), b, '2026-12-02')", "appel": f"incremental(b, '{DOSSIER}')"}])})

S733 = [
    X(1, "Facile", "Le jour d'un fichier",
      "Écrire jour_du_fichier(nom), qui renvoie le jour écrit au début du nom : « 2026-12-02.csv » donne « 2026-12-02 ».", "return nom[:10]",
      "def jour_du_fichier(nom):\n    pass\n", "def jour_du_fichier(nom):\n    return nom[:10]\n", "Le nom des fichiers est une donnée : on le choisit pour qu'il soit facile à lire par un programme.",
      ex("def jour_du_fichier(nom):\n    return nom[:10]\n", "Juste.", tests=["jour_du_fichier('2026-12-02.csv')", "jour_du_fichier('2027-01-15.csv')"])),
    X(2, "Facile", "Les fichiers du dossier",
      "Faire jours : la liste triée des jours des fichiers du dossier donnees/entrepot/jours.", "[f[:10] for f in sorted(os.listdir(…))]", "import os\n",
      f'import os\n\njours = [f[:10] for f in sorted(os.listdir("{DOSSIER}"))]\n', "sorted est indispensable : os.listdir ne promet aucun ordre.",
      ex(f'import os\n\njours = [f[:10] for f in sorted(os.listdir("{DOSSIER}"))]\n', "Juste.", noms=["jours"], requis=[(r"listdir", "Liste le dossier avec os.listdir.")])),
    X(3, "Moyen", "Le filigrane",
      "Écrire dernier_jour(base), qui renvoie le plus grand jour de la table livraisons, ou \"\" si la table est vide. La table existe déjà.",
      "base.execute(\"SELECT MAX(jour) FROM livraisons\").fetchone()[0] or \"\"", IMP + "\ndef dernier_jour(base):\n    pass\n",
      IMP + '\ndef dernier_jour(base):\n    return base.execute("SELECT MAX(jour) FROM livraisons").fetchone()[0] or ""\n',
      "Le filigrane est lu dans l'entrepôt lui-même : pas de fichier à part qui pourrait dire autre chose que la vérité.",
      ex(IMP + '\ndef dernier_jour(base):\n    return base.execute("SELECT MAX(jour) FROM livraisons").fetchone()[0] or ""\n', "Juste.",
         tests=[{"avant": f"b = sqlite3.connect(':memory:')\npd.read_csv('{J1}').head(0).to_sql('livraisons', b, index=False)", "appel": "dernier_jour(b)"},
                {"avant": f"b = sqlite3.connect(':memory:')\npd.concat([pd.read_csv('{J1}'), pd.read_csv('{J3}')]).to_sql('livraisons', b, index=False)", "appel": "dernier_jour(b)"}])),
    X(4, "Moyen", "Les jours à charger",
      "Écrire a_charger(jours, dernier) : elle reçoit une liste de jours et le filigrane, et renvoie la liste des jours plus récents, triée.",
      "return sorted(j for j in jours if j > dernier)", "def a_charger(jours, dernier):\n    pass\n",
      "def a_charger(jours, dernier):\n    return sorted(j for j in jours if j > dernier)\n", "Tout le chargement incrémental tient dans cette comparaison.",
      ex("def a_charger(jours, dernier):\n    return sorted(j for j in jours if j > dernier)\n", "Juste.",
         tests=["a_charger(['2026-12-03', '2026-12-01', '2026-12-02'], '2026-12-01')", "a_charger(['2026-12-01'], '')", "a_charger(['2026-12-01', '2026-12-02'], '2026-12-02')"])),
    X(5, "Moyen", "Rattraper une nuit manquée",
      "La table contient seulement le 2026-12-01. Lancer la boucle de la leçon, puis nb_par_jour : un dictionnaire jour → nombre de lignes, lu dans la base.",
      "Après la boucle : pd.read_sql(\"SELECT jour, COUNT(*) AS n FROM livraisons GROUP BY jour\", base).set_index(\"jour\")[\"n\"].to_dict()",
      "import os\n" + IMP + CHA_J + DERNIER + f'\nbase = sqlite3.connect(":memory:")\ncharger(pd.read_csv("{J1}"), base, "2026-12-01")\n',
      "import os\n" + IMP + CHA_J + DERNIER + f'\nbase = sqlite3.connect(":memory:")\ncharger(pd.read_csv("{J1}"), base, "2026-12-01")\n' + f'''for fichier in sorted(os.listdir("{DOSSIER}")):
    jour = fichier[:10]
    if jour > dernier_jour(base):
        charger(pd.read_csv("{DOSSIER}/" + fichier), base, jour)
nb_par_jour = pd.read_sql("SELECT jour, COUNT(*) AS n FROM livraisons GROUP BY jour", base).set_index("jour")["n"].to_dict()
''',
      "Chaque jour une seule fois, même si la boucle les a tous regardés.",
      ex("import os\n" + IMP + CHA_J + DERNIER + f'\nbase = sqlite3.connect(":memory:")\ncharger(pd.read_csv("{J1}"), base, "2026-12-01")\n' + f'''for fichier in sorted(os.listdir("{DOSSIER}")):
    jour = fichier[:10]
    if jour > dernier_jour(base):
        charger(pd.read_csv("{DOSSIER}/" + fichier), base, jour)
nb_par_jour = pd.read_sql("SELECT jour, COUNT(*) AS n FROM livraisons GROUP BY jour", base).set_index("jour")["n"].to_dict()
''', "Juste.", noms=["nb_par_jour"], requis=[(r"dernier_jour\(", "Comparer chaque jour au filigrane, dernier_jour(base).")])),
    X(6, "Défi", "Recharger les derniers jours",
      "Les fournisseurs corrigent parfois le fichier de la veille. Écrire a_recharger(jours, dernier, marge) : elle renvoie, triés, les jours plus récents que le filigrane, "
      "et aussi les marge derniers jours déjà chargés (ceux qui sont inférieurs ou égaux au filigrane).",
      "anciens = sorted(j for j in jours if j <= dernier)[-marge:] si marge > 0, sinon [] ; nouveaux = … ; return sorted(anciens + nouveaux)",
      "def a_recharger(jours, dernier, marge):\n    pass\n",
      "def a_recharger(jours, dernier, marge):\n    anciens = sorted(j for j in jours if j <= dernier)\n    anciens = anciens[-marge:] if marge > 0 else []\n    nouveaux = [j for j in jours if j > dernier]\n    return sorted(anciens + nouveaux)\n",
      "Recharger un ou deux jours en arrière n'est pas dangereux, puisque charger est idempotente : c'est ce que font les vrais pipelines.",
      ex("def a_recharger(jours, dernier, marge):\n    anciens = sorted(j for j in jours if j <= dernier)\n    anciens = anciens[-marge:] if marge > 0 else []\n    nouveaux = [j for j in jours if j > dernier]\n    return sorted(anciens + nouveaux)\n",
         "Bravo : un incrémental avec une marge de sécurité.",
         tests=["a_recharger(['2026-12-01', '2026-12-02', '2026-12-03'], '2026-12-02', 1)", "a_recharger(['2026-12-01', '2026-12-02', '2026-12-03'], '2026-12-02', 0)",
                "a_recharger(['2026-12-01', '2026-12-02', '2026-12-03'], '2026-12-03', 2)", "a_recharger(['2026-12-01'], '', 3)"])),
]

# ---------------------------------------------------------------- 734 : mini-projet
CLI = "donnees/entrepot/clients.csv"
C734 = IMP + f'''
def extraire(chemin):
    return pd.read_csv(chemin)

def transformer(df, clients):
    df = df.drop_duplicates()
    mauvais = df["poids"].isna() | (df["poids"] < 0) | (df["retard"] > 240) | ~df["client_id"].isin(clients["client_id"])
    return df[~mauvais], df[mauvais]

def charger(df, base, table):
    df.to_sql(table, base, if_exists="append", index=False)

base = sqlite3.connect(":memory:")
clients = extraire("{CLI}")
charger(clients, base, "clients")
bons, quarantaine = transformer(extraire("{ARR}"), clients)
charger(bons, base, "livraisons")
charger(quarantaine, base, "quarantaine")
rapport = pd.read_sql("SELECT c.ville, COUNT(*) AS livraisons, SUM(l.poids) AS poids FROM livraisons l JOIN clients c ON l.client_id = c.client_id GROUP BY c.ville", base)
print(rapport)
print(pd.read_sql("SELECT livraison FROM quarantaine", base)["livraison"].tolist())'''

S734_R1 = IMP + '''
def transformer(df, clients):
    df = df.drop_duplicates()
    mauvais = df["poids"].isna() | (df["poids"] < 0) | (df["retard"] > 240) | ~df["client_id"].isin(clients["client_id"])
    return df[~mauvais], df[mauvais]
'''
S734_R2 = IMP + f'''
base = sqlite3.connect(":memory:")
pd.read_csv("{CLI}").to_sql("clients", base, index=False)
pd.read_csv("{J1}").to_sql("livraisons", base, index=False)
villes = pd.read_sql("SELECT c.ville, COUNT(*) AS n FROM livraisons l JOIN clients c ON l.client_id = c.client_id GROUP BY c.ville ORDER BY c.ville", base)["ville"].tolist()
print(villes)'''
S734_E = C734.split("\nbase = sqlite3")[0] + f'''

def pipeline(chemin, base, clients):
    bons, quarantaine = transformer(extraire(chemin), clients)
    charger(bons, base, "livraisons")
    charger(quarantaine, base, "quarantaine")
    return {{"chargees": len(bons), "quarantaine": len(quarantaine)}}
'''
L734 = L(734, 4, "Mini-projet : le pipeline du matin",
    "Tout ce qu'on a appris dans cette partie, réuni. Le matin, l'arrivage tombe. Le pipeline extrait le fichier, le contrôle avec les règles de qualité, "
    "charge les bonnes lignes dans l'entrepôt et les douteuses en quarantaine, à côté de la dimension clients. "
    "Puis le tableau de bord du directeur se calcule en une requête SQL, avec une jointure en étoile.",
    "Les étapes « Modéliser les données » et « La qualité des données », et les trois leçons d'avant.",
    "Assembler un pipeline complet : dimension, faits, quarantaine, et le rapport en SQL sur l'entrepôt.",
    C734,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "2": E("Et sqlite3.", [], "il n'y a pas d'entrepôt."),
     "4": E("E : extraire.", [], "rien n'est lu."),
     "5": E("Le fichier, tel quel.", [], "extraire ne renvoie rien."),
     "7": E("T : transformer reçoit aussi la dimension, pour repérer les clés orphelines.", [], "on ne pourrait pas repérer L23."),
     "8": E("Les copies exactes partent.", [], "L22 serait en double."),
     "9": E("Les 4 règles de l'étape « La qualité des données ».", [], "aucune ligne n'est triée."),
     "10": E("Deux tableaux : les bonnes lignes et la quarantaine.", [("return a, b", "une fonction peut renvoyer deux valeurs")], "la quarantaine serait perdue."),
     "12": E("L : charger reçoit le nom de la table.", [("table", "livraisons, quarantaine ou clients : la même fonction pour les trois")], "il faudrait une fonction par table."),
     "13": E("Écrit à la suite.", [], "rien n'est écrit."),
     "15": E("L'entrepôt.", [], "pas de base."),
     "16": E("La dimension clients.", [], "on ne peut pas repérer les orphelins."),
     "17": E("Elle est chargée dans l'entrepôt, pour la jointure du rapport.", [], "le rapport ne connaîtrait pas les villes."),
     "18": E("L'arrivage est extrait puis trié.", [("bons, quarantaine =", "on récupère les deux tableaux renvoyés")], "rien à charger."),
     "19": E("Les bonnes lignes vont dans les faits.", [], "le rapport serait vide."),
     "20": E("Les autres en quarantaine, une table à part, pour qu'un humain les regarde.", [], "les lignes douteuses seraient perdues."),
     "21": E("Le rapport du directeur, en une requête : une étoile, en SQL.", [("JOIN … ON", "colle la dimension aux faits par la clé"), ("GROUP BY c.ville", "un paquet par ville")],
             "pas de rapport."),
     "22": E("Le rapport.", [], "rien ne s'affiche."),
     "23": E("Et ce qui attend une vérification.", [], "personne ne saurait quoi corriger.")},
    [D("transformer renvoie bons, quarantaine.", "bons, quarantaine = transformer(…)", "Que se passe-t-il si on écrit seulement x = transformer(…) ?",
       [("x vaut bons", "Non."), ("x vaut le couple (bons, quarantaine)", "Oui : un tuple. Il faudrait x[0] et x[1]."), ("Une erreur", "Non : Python range les deux valeurs dans un tuple.")], 1),
     D("La quarantaine contient L23, dont le client 7 n'existe pas.", "Le lendemain, le client 7 est ajouté à clients.", "Que faire de L23 ?",
       [("La laisser en quarantaine pour toujours", "Non : elle est devenue bonne."), ("La refaire passer par le pipeline", "Oui : la quarantaine est une salle d'attente, pas une poubelle."),
        ("L'effacer", "Non : c'est une vraie livraison.")], 1),
     D("Le rapport est fait par une requête SQL sur l'entrepôt.", "Pourquoi pas en pandas ?", "Qu'en pense-t-on ?",
       [("SQL est toujours plus rapide", "Pas forcément."), ("Power BI et les autres outils lisent l'entrepôt en SQL : le rapport marche pour tous", "Oui : l'entrepôt est le point de rendez-vous."),
        ("pandas ne sait pas joindre", "Non : merge le fait très bien.")], 1)],
    C(C734, [(10, "~mauvais"), (17, "\"clients\""), (21, "JOIN"), (21, "GROUP BY")],
      "Compléter le pipeline du matin.",
      ["Les bonnes lignes sont celles qui ne sont pas mauvaises.", "Le nom de la table de la dimension.", "Quel mot SQL colle la dimension aux faits ?", "Un paquet par ville : quels mots SQL ?"],
      "C'est juste : un pipeline complet, de l'arrivage au rapport."),
    [R("transformer ne renvoie que les bonnes lignes : la quarantaine est perdue. La faire renvoyer les deux tableaux, les bons puis la quarantaine.",
       IMP + '''
def transformer(df, clients):
    df = df.drop_duplicates()
    mauvais = df["poids"].isna() | (df["poids"] < 0) | (df["retard"] > 240) | ~df["client_id"].isin(clients["client_id"])
    return df[~mauvais]
''',
       ex(S734_R1, "Réparé : rien ne se perd, tout est trié.",
          tests=[f"transformer(pd.read_csv('{ARR}'), pd.read_csv('{CLI}'))[1]['livraison'].tolist()", f"transformer(pd.read_csv('{ARR}'), pd.read_csv('{CLI}'))[0].shape[0]"]),
       S734_R1),
     R("Le rapport affiche des villes en double, une par livraison : il manque le regroupement. Réparer la requête.",
       IMP + f'''
base = sqlite3.connect(":memory:")
pd.read_csv("{CLI}").to_sql("clients", base, index=False)
pd.read_csv("{J1}").to_sql("livraisons", base, index=False)
villes = pd.read_sql("SELECT c.ville FROM livraisons l JOIN clients c ON l.client_id = c.client_id ORDER BY c.ville", base)["ville"].tolist()
print(villes)''',
       ex(S734_R2, "Réparé : GROUP BY fait un paquet par ville.", noms=["villes"]),
       S734_R2)],
    {"consigne": "Écrire pipeline(chemin, base, clients) avec les trois fonctions de la leçon : elle trie l'arrivage, charge les bonnes lignes dans livraisons et les autres dans quarantaine, "
                 "puis renvoie un dictionnaire {\"chargees\": …, \"quarantaine\": …} avec les deux nombres de lignes.",
     "code": C734.split("\nbase = sqlite3")[0] + "\n\ndef pipeline(chemin, base, clients):\n    pass\n",
     "indices": ["bons, quarantaine = transformer(extraire(chemin), clients)", "charger(bons, base, \"livraisons\") et charger(quarantaine, base, \"quarantaine\")",
                 "return {\"chargees\": len(bons), \"quarantaine\": len(quarantaine)}"],
     "solution": S734_E,
     "exercice": ex(S734_E, "Bravo : le pipeline du matin est complet.",
                    tests=[{"avant": f"b = sqlite3.connect(':memory:')\nc = pd.read_csv('{CLI}')", "appel": f"pipeline('{ARR}', b, c)",
                            "puis": "pd.read_sql('SELECT COUNT(*) AS n FROM quarantaine', b)['n'][0]"},
                           {"avant": f"b = sqlite3.connect(':memory:')\nc = pd.read_csv('{CLI}')", "appel": f"pipeline('{J2}', b, c)"},
                           {"avant": f"b = sqlite3.connect(':memory:')\nc = pd.read_csv('{CLI}').head(1)", "appel": f"pipeline('{J1}', b, c)"}])})

T734 = C734.split("\nbase = sqlite3")[0] + "\n"
S734 = [
    X(1, "Facile", "Charger la dimension",
      "Ouvrir une base en mémoire, charge clients dans la table clients avec charger, puis villes = la liste des villes lues dans la base, triées.",
      "charger(extraire(…), base, \"clients\"), puis pd.read_sql(\"SELECT ville FROM clients ORDER BY ville\", base)[\"ville\"].tolist()", T734,
      T734 + f'\nbase = sqlite3.connect(":memory:")\ncharger(extraire("{CLI}"), base, "clients")\nvilles = pd.read_sql("SELECT ville FROM clients ORDER BY ville", base)["ville"].tolist()\n',
      "La dimension va dans l'entrepôt, à côté des faits : c'est elle qui donne les noms au rapport.",
      ex(T734 + f'\nbase = sqlite3.connect(":memory:")\ncharger(extraire("{CLI}"), base, "clients")\nvilles = pd.read_sql("SELECT ville FROM clients ORDER BY ville", base)["ville"].tolist()\n',
         "Juste.", noms=["villes"], requis=[(r"charger\(", "Charger avec la fonction charger.")])),
    X(2, "Facile", "Ce qui attend en quarantaine",
      "Trier l'arrivage avec transformer, puis en_attente = la liste des livraisons de la quarantaine.", "bons, quarantaine = transformer(extraire(…), extraire(…clients…))", T734,
      T734 + f'\nbons, quarantaine = transformer(extraire("{ARR}"), extraire("{CLI}"))\nen_attente = quarantaine["livraison"].tolist()\n',
      "Le même tri que dans l'étape « La qualité des données », devenu une étape du pipeline.",
      ex(T734 + f'\nbons, quarantaine = transformer(extraire("{ARR}"), extraire("{CLI}"))\nen_attente = quarantaine["livraison"].tolist()\n', "Juste.", noms=["en_attente"])),
    X(3, "Moyen", "Le rapport par client",
      "Lancer le pipeline de la leçon (clients, livraisons, quarantaine), puis rapport : un dictionnaire nom du client → poids total, avec une requête SQL et une jointure.",
      "SELECT c.client, SUM(l.poids) AS poids FROM livraisons l JOIN clients c ON l.client_id = c.client_id GROUP BY c.client, puis .set_index(\"client\")[\"poids\"].to_dict()",
      T734 + f'\nbase = sqlite3.connect(":memory:")\nclients = extraire("{CLI}")\ncharger(clients, base, "clients")\nbons, quarantaine = transformer(extraire("{ARR}"), clients)\ncharger(bons, base, "livraisons")\n',
      T734 + f'\nbase = sqlite3.connect(":memory:")\nclients = extraire("{CLI}")\ncharger(clients, base, "clients")\nbons, quarantaine = transformer(extraire("{ARR}"), clients)\ncharger(bons, base, "livraisons")\n'
      + 'rapport = pd.read_sql("SELECT c.client, SUM(l.poids) AS poids FROM livraisons l JOIN clients c ON l.client_id = c.client_id GROUP BY c.client", base).set_index("client")["poids"].to_dict()\n',
      "Le même entrepôt répond à une autre question en changeant une seule colonne du GROUP BY.",
      ex(T734 + f'\nbase = sqlite3.connect(":memory:")\nclients = extraire("{CLI}")\ncharger(clients, base, "clients")\nbons, quarantaine = transformer(extraire("{ARR}"), clients)\ncharger(bons, base, "livraisons")\n'
         + 'rapport = pd.read_sql("SELECT c.client, SUM(l.poids) AS poids FROM livraisons l JOIN clients c ON l.client_id = c.client_id GROUP BY c.client", base).set_index("client")["poids"].to_dict()\n',
         "Juste.", noms=["rapport"], requis=[(r"JOIN", "Faire la jointure en SQL, avec JOIN.")])),
    X(4, "Moyen", "Le taux de quarantaine",
      "Écrire taux_quarantaine(base), qui renvoie la part des lignes en quarantaine parmi toutes les lignes (livraisons + quarantaine), arrondie à 2 décimales.",
      "Deux COUNT(*) avec base.execute(…).fetchone()[0], puis round(q / (l + q), 2)", IMP + "\ndef taux_quarantaine(base):\n    pass\n",
      IMP + '\ndef taux_quarantaine(base):\n    l = base.execute("SELECT COUNT(*) FROM livraisons").fetchone()[0]\n    q = base.execute("SELECT COUNT(*) FROM quarantaine").fetchone()[0]\n    return round(q / (l + q), 2)\n',
      "Suivi chaque matin, ce taux dit si le fournisseur s'améliore ou se dégrade.",
      ex(IMP + '\ndef taux_quarantaine(base):\n    l = base.execute("SELECT COUNT(*) FROM livraisons").fetchone()[0]\n    q = base.execute("SELECT COUNT(*) FROM quarantaine").fetchone()[0]\n    return round(q / (l + q), 2)\n',
         "Juste.", tests=[{"avant": f"b = sqlite3.connect(':memory:')\nj = pd.read_csv('{J1}')\nj.to_sql('livraisons', b, index=False)\nj.head(1).to_sql('quarantaine', b, index=False)", "appel": "taux_quarantaine(b)"},
                          {"avant": f"b = sqlite3.connect(':memory:')\nj = pd.read_csv('{J1}')\nj.head(1).to_sql('livraisons', b, index=False)\nj.to_sql('quarantaine', b, index=False)", "appel": "taux_quarantaine(b)"}])),
    X(5, "Moyen", "Deux jours de suite",
      "Lancer le pipeline de la leçon pour l'arrivage, puis pour le fichier du 2026-12-02 (mêmes tables). Terminer par nb_livraisons : le nombre de lignes de la table livraisons.",
      "Deux fois : bons, quarantaine = transformer(…) ; charger(bons, …) ; charger(quarantaine, …)",
      T734 + f'\nbase = sqlite3.connect(":memory:")\nclients = extraire("{CLI}")\n',
      T734 + f'\nbase = sqlite3.connect(":memory:")\nclients = extraire("{CLI}")\nfor chemin in ["{ARR}", "{J2}"]:\n    bons, quarantaine = transformer(extraire(chemin), clients)\n    charger(bons, base, "livraisons")\n    charger(quarantaine, base, "quarantaine")\nnb_livraisons = base.execute("SELECT COUNT(*) FROM livraisons").fetchone()[0]\n',
      "Une boucle sur les fichiers : c'est déjà un petit orchestrateur. La partie suivante va plus loin.",
      ex(T734 + f'\nbase = sqlite3.connect(":memory:")\nclients = extraire("{CLI}")\nfor chemin in ["{ARR}", "{J2}"]:\n    bons, quarantaine = transformer(extraire(chemin), clients)\n    charger(bons, base, "livraisons")\n    charger(quarantaine, base, "quarantaine")\nnb_livraisons = base.execute("SELECT COUNT(*) FROM livraisons").fetchone()[0]\n',
         "Juste : 3 + 3.", noms=["nb_livraisons"])),
    X(6, "Défi", "Rejouer la quarantaine",
      "Le client 7 vient d'être créé. Écrire rejouer(base, clients) : elle relit la table quarantaine, la refait passer par transformer, ajoute les lignes devenues bonnes à livraisons, "
      "remplace la table quarantaine par ce qui reste encore mauvais (if_exists=\"replace\"), et renvoie la liste des livraisons sauvées.",
      "q = pd.read_sql(\"SELECT * FROM quarantaine\", base) ; bons, reste = transformer(q, clients) ; charger(bons, base, \"livraisons\") ; reste.to_sql(\"quarantaine\", base, if_exists=\"replace\", index=False)",
      T734 + "\ndef rejouer(base, clients):\n    pass\n",
      T734 + '''
def rejouer(base, clients):
    q = pd.read_sql("SELECT * FROM quarantaine", base)
    bons, reste = transformer(q, clients)
    charger(bons, base, "livraisons")
    reste.to_sql("quarantaine", base, if_exists="replace", index=False)
    return bons["livraison"].tolist()
''',
      "La quarantaine se vide toute seule quand la cause disparaît : personne n'a à retaper la livraison.",
      ex(T734 + '''
def rejouer(base, clients):
    q = pd.read_sql("SELECT * FROM quarantaine", base)
    bons, reste = transformer(q, clients)
    charger(bons, base, "livraisons")
    reste.to_sql("quarantaine", base, if_exists="replace", index=False)
    return bons["livraison"].tolist()
''', "Bravo : la quarantaine est une salle d'attente, et on sait la vider.",
         tests=[{"avant": f"b = sqlite3.connect(':memory:')\nc = pd.read_csv('{CLI}')\nbo, qu = transformer(pd.read_csv('{ARR}'), c)\ncharger(bo, b, 'livraisons')\ncharger(qu, b, 'quarantaine')\n"
                           "c2 = pd.concat([c, pd.DataFrame({'client_id': [7], 'client': ['Nouveau'], 'ville': ['Rethel']})])",
                 "appel": "rejouer(b, c2)", "puis": "pd.read_sql('SELECT livraison FROM quarantaine', b)['livraison'].tolist()"},
                {"avant": f"b = sqlite3.connect(':memory:')\nc = pd.read_csv('{CLI}')\nbo, qu = transformer(pd.read_csv('{ARR}'), c)\ncharger(bo, b, 'livraisons')\ncharger(qu, b, 'quarantaine')",
                 "appel": "rejouer(b, c)", "puis": "pd.read_sql('SELECT COUNT(*) AS n FROM livraisons', b)['n'][0]"}])),
]

LECONS = [L731, L732, L733, L734]
EXOS = {731: S731, 732: S732, 733: S733, 734: S734}
SUJETS = {731: "Extraire, transformer, charger", 732: "Idempotence", 733: "Chargement incrémental", 734: "Mini-projet"}
