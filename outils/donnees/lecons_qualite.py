"""Étape « La qualité des données » (leçons 711 à 713) : repérer, écrire des règles, mettre en quarantaine."""
from commun_de import E, D, ex, C, R, X, autre_fichier, fabrique

ETAPE_TITRE = "La qualité des données"
BUT = "Objectif : contrôler un fichier avant de le charger : repérer les doublons, les trous et les valeurs impossibles, écrire les règles, et mettre de côté les lignes douteuses."
L = fabrique(ETAPE_TITRE)

ARR, ARR_B = "donnees/entrepot/arrivages.csv", "donnees/entrepot/arrivages_b.csv"
CLI = "donnees/entrepot/clients.csv"
TETE = f'import pandas as pd\n\narrivages = pd.read_csv("{ARR}")\n'
TETE2 = TETE + f'clients = pd.read_csv("{CLI}")\n'


def B(sol, noms):
    """Le même programme sur un autre arrivage : repère un résultat écrit à la main."""
    return autre_fichier(sol, noms, ARR, ARR_B)


# ---------------------------------------------------------------- 711 : repérer les problèmes
C711 = TETE + '''doublons = arrivages.duplicated().sum()
cles_doublees = arrivages["livraison"].duplicated().sum()
vides = arrivages["poids"].isna().sum()
negatifs = (arrivages["poids"] < 0).sum()
trop_longs = (arrivages["retard"] > 240).sum()
print(len(arrivages), "lignes")
print(doublons, cles_doublees, vides, negatifs, trop_longs)'''

S711_R1 = TETE + '''vides = arrivages["poids"].isna().sum()
print(vides)'''
S711_R2 = TETE + '''negatifs = (arrivages["poids"] < 0).sum()
print(negatifs)'''
S711_E = TETE + '''retards_vides = arrivages["retard"].isna().sum()
gros_colis = (arrivages["poids"] > 250).sum()
jours = arrivages["jour"].nunique()'''

L711 = L(711, 1, "Comment repérer les problèmes d'un fichier avant de le charger ?",
    "Le fichier des arrivages du matin vient d'un autre logiciel. Personne ne garantit qu'il est propre : une ligne envoyée deux fois, un poids oublié, "
    "un poids négatif, un retard de 600 minutes. Si on le charge tel quel, tous les tableaux de bord mentent. Avant de charger, on compte chaque sorte de problème : "
    "c'est le rapport de qualité.",
    "pandas : isna, les filtres avec des conditions, sum sur des True et False (Fondements, étape « Nettoyer »).",
    "Compter les lignes en double, les clés répétées, les valeurs vides et les valeurs impossibles.",
    C711,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "3": E("L'arrivage du matin : 8 lignes. Les regarder dans le dessin avant de lire la suite.", [("NaN", "une case vide dans le CSV")], "il n'y a rien à contrôler."),
     "4": E("Les lignes recopiées à l'identique.", [("duplicated()", "True pour une ligne déjà vue plus haut, toutes colonnes égales"), ("sum()", "compte les True")],
            "une livraison envoyée deux fois compterait double."),
     "5": E("Les numéros de livraison répétés, même si le reste diffère.", [("[\"livraison\"]", "on regarde seulement la clé"),
                                                                       ("2", "L22 revient trois fois : une fois vide, deux fois remplie")],
            "on ne verrait qu'un seul des deux doublons de L22."),
     "6": E("Les poids vides.", [("isna()", "True pour chaque case vide")], "les trous passeraient inaperçus."),
     "7": E("Les poids impossibles : un colis ne pèse jamais moins que rien.", [("< 0", "une condition donne une colonne de True et False")], "L24 passerait."),
     "8": E("Les retards impossibles : plus de 4 heures, c'est une erreur de saisie.", [("> 240", "la limite vient du métier, pas de Python")], "L25 passerait."),
     "9": E("8 lignes au total.", [], "rien ne s'affiche."),
     "10": E("Le rapport : 1 ligne en double, 2 clés répétées, 1 poids vide, 1 poids négatif, 1 retard impossible.",
             [("pourquoi compter", "on décide ensuite : réparer, mettre de côté, ou arrêter le chargement")], "on ne voit pas le rapport.")},
    [D("Les lignes 2 et 7 sont identiques : L22, 2026-12-08, 2, 300, 15.", "arrivages.duplicated().sum()", "Combien de True ?",
       [("2", "Non : la première apparition n'est pas un doublon."), ("1", "Oui : seule la copie, plus bas, est marquée."), ("0", "Non : elles sont bien identiques.")], 1),
     D("Le poids de L22 est vide (NaN).", "(arrivages[\"poids\"] < 0).sum()", "La ligne de L22 compte-t-elle ?",
       [("Oui, une case vide vaut 0", "Non : NaN n'est ni plus petit ni plus grand que 0."), ("Non, une comparaison avec NaN donne False", "Oui : c'est pour ça qu'on compte les vides à part, avec isna."),
        ("Ça fait une erreur", "Non : pandas répond False, sans rien dire.")], 1),
     D("Un retard vaut 600 minutes.", "Faut-il le corriger à 60 ?", "Que faire ?",
       [("Oui, c'est sûrement une faute de frappe", "Non : on n'en sait rien. Deviner, c'est inventer une donnée."),
        ("Le signaler et le mettre de côté", "Oui : on ne change jamais une donnée sans source. On la met de côté et on prévient qui l'a saisie."),
        ("Le garder tel quel", "Non : il fausserait la moyenne des retards.")], 1)],
    C(C711, [(4, "duplicated"), (6, "isna"), (7, "<"), (8, ">")],
      "Compléter le rapport de qualité.",
      ["Quelle méthode marque les lignes déjà vues ?", "Quelle méthode repère les cases vides ?", "Un poids impossible est plus petit que 0.", "Un retard impossible dépasse 240."],
      "C'est juste : on compte chaque sorte de problème avant de charger."),
    [R("Le contrôle des vides compte toutes les cases remplies au lieu des vides. Le réparer.",
       TETE + '''vides = arrivages["poids"].notna().sum()
print(vides)''',
       ex(S711_R1, "Réparé : isna pour les vides, notna pour les remplies.", noms=["vides"], autres=[B(S711_R1, ["vides"])]),
       S711_R1),
     R("Ce contrôle compte les poids nuls, alors qu'on cherche les poids négatifs. Réparer la condition.",
       TETE + '''negatifs = (arrivages["poids"] == 0).sum()
print(negatifs)''',
       ex(S711_R2, "Réparé : la condition dit exactement ce qu'on cherche.", noms=["negatifs"], autres=[B(S711_R2, ["negatifs"])]),
       S711_R2)],
    {"consigne": "Compléter le rapport : retards_vides (le nombre de retards vides), gros_colis (le nombre de poids au-dessus de 250 kg) et jours (le nombre de jours différents).",
     "code": TETE,
     "indices": ["arrivages[\"retard\"].isna().sum()", "(arrivages[\"poids\"] > 250).sum()", "arrivages[\"jour\"].nunique()"],
     "solution": S711_E,
     "exercice": ex(S711_E, "C'est juste : le rapport marche sur n'importe quel arrivage.", noms=["retards_vides", "gros_colis", "jours"],
                    autres=[B(S711_E, ["retards_vides", "gros_colis", "jours"])])})

S711 = [
    X(1, "Facile", "Les lignes en double",
      "Compter les lignes identiques de l'arrivage : nb_doublons.", "arrivages.duplicated().sum()", TETE,
      TETE + 'nb_doublons = arrivages.duplicated().sum()\n', "Un logiciel qui renvoie un fichier après une coupure crée souvent ces copies.",
      ex(TETE + 'nb_doublons = arrivages.duplicated().sum()\n', "Juste.", noms=["nb_doublons"], autres=[B(TETE + 'nb_doublons = arrivages.duplicated().sum()\n', ["nb_doublons"])],
         requis=[(r"duplicated", "Utiliser duplicated.")])),
    X(2, "Facile", "Les clés répétées",
      "Donner la liste des numéros de livraison qui apparaissent plus d'une fois, chacun une seule fois : repetees.",
      "arrivages[arrivages[\"livraison\"].duplicated()][\"livraison\"].unique().tolist()", TETE,
      TETE + 'repetees = arrivages[arrivages["livraison"].duplicated()]["livraison"].unique().tolist()\n',
      "Nommer les lignes fautives, c'est ce qui permet d'aller voir qui les a envoyées.",
      ex(TETE + 'repetees = arrivages[arrivages["livraison"].duplicated()]["livraison"].unique().tolist()\n', "Juste : L22.", noms=["repetees"],
         autres=[B(TETE + 'repetees = arrivages[arrivages["livraison"].duplicated()]["livraison"].unique().tolist()\n', ["repetees"])])),
    X(3, "Moyen", "Les vides de chaque colonne",
      "Faire un dictionnaire colonne → nombre de cases vides, pour toutes les colonnes : vides.", "arrivages.isna().sum().to_dict()", TETE,
      TETE + 'vides = arrivages.isna().sum().to_dict()\n', "isna marche sur tout le tableau d'un coup : un seul calcul pour toutes les colonnes.",
      ex(TETE + 'vides = arrivages.isna().sum().to_dict()\n', "Juste.", noms=["vides"], autres=[B(TETE + 'vides = arrivages.isna().sum().to_dict()\n', ["vides"])])),
    X(4, "Moyen", "Le taux de remplissage",
      "Calculer la part des poids remplis, en pourcentage arrondi à 1 décimale : remplissage.", "arrivages[\"poids\"].notna().mean() * 100, puis round(…, 1)", TETE,
      TETE + 'remplissage = round(arrivages["poids"].notna().mean() * 100, 1)\n',
      "La moyenne d'une colonne de True et False donne la part de True : c'est le taux de remplissage des rapports de qualité.",
      ex(TETE + 'remplissage = round(arrivages["poids"].notna().mean() * 100, 1)\n', "Juste.", noms=["remplissage"],
         autres=[B(TETE + 'remplissage = round(arrivages["poids"].notna().mean() * 100, 1)\n', ["remplissage"])])),
    X(5, "Moyen", "Toutes les valeurs impossibles",
      "Donner la liste des livraisons dont le poids est négatif ou le retard dépasse 240 : impossibles.",
      "Deux conditions entre parenthèses, reliées par | (ou).", TETE,
      TETE + 'impossibles = arrivages[(arrivages["poids"] < 0) | (arrivages["retard"] > 240)]["livraison"].tolist()\n',
      "| veut dire « ou » entre deux colonnes de conditions ; les parenthèses sont obligatoires.",
      ex(TETE + 'impossibles = arrivages[(arrivages["poids"] < 0) | (arrivages["retard"] > 240)]["livraison"].tolist()\n', "Juste : L24 et L25.", noms=["impossibles"],
         autres=[B(TETE + 'impossibles = arrivages[(arrivages["poids"] < 0) | (arrivages["retard"] > 240)]["livraison"].tolist()\n', ["impossibles"])])),
    X(6, "Défi", "Le rapport complet",
      "Faire le rapport en un dictionnaire rapport, avec les clés lignes, doublons, vides (poids vides), negatifs et trop_longs (retard au-dessus de 240). Chaque valeur est un entier : entoure chaque compte de int(…).",
      "rapport = {\"lignes\": len(arrivages), \"doublons\": int(arrivages.duplicated().sum()), …}", TETE,
      TETE + 'rapport = {"lignes": len(arrivages), "doublons": int(arrivages.duplicated().sum()), "vides": int(arrivages["poids"].isna().sum()), "negatifs": int((arrivages["poids"] < 0).sum()), "trop_longs": int((arrivages["retard"] > 240).sum())}\n',
      "Un rapport en dictionnaire peut être enregistré chaque matin : on voit si la qualité du fournisseur s'améliore.",
      ex(TETE + 'rapport = {"lignes": len(arrivages), "doublons": int(arrivages.duplicated().sum()), "vides": int(arrivages["poids"].isna().sum()), "negatifs": int((arrivages["poids"] < 0).sum()), "trop_longs": int((arrivages["retard"] > 240).sum())}\n',
         "Bravo : un vrai rapport de qualité.", noms=["rapport"],
         autres=[B(TETE + 'rapport = {"lignes": len(arrivages), "doublons": int(arrivages.duplicated().sum()), "vides": int(arrivages["poids"].isna().sum()), "negatifs": int((arrivages["poids"] < 0).sum()), "trop_longs": int((arrivages["retard"] > 240).sum())}\n', ["rapport"])])),
]

# ---------------------------------------------------------------- 712 : des règles de qualité
REGLES = '''
def non_vide(df, colonne):
    return df[df[colonne].isna()]

def entre(df, colonne, mini, maxi):
    return df[(df[colonne] < mini) | (df[colonne] > maxi)]
'''
C712 = TETE + REGLES + '''
problemes = {"poids vide": non_vide(arrivages, "poids"), "poids impossible": entre(arrivages, "poids", 0, 2000), "retard impossible": entre(arrivages, "retard", 0, 240)}
for regle, lignes in problemes.items():
    print(regle, lignes["livraison"].tolist())'''

S712_R1 = TETE + '''
def entre(df, colonne, mini, maxi):
    return df[(df[colonne] < mini) | (df[colonne] > maxi)]
'''
S712_R2 = TETE + '''
def non_vide(df, colonne):
    return df[df[colonne].isna()]
'''
S712_E = TETE + '''
def unique(df, colonne):
    return df[df[colonne].duplicated(keep=False)]
'''

L712 = L(712, 2, "Comment écrire des règles de qualité qu'on réutilise ?",
    "Compter à la main, c'est bien une fois. Mais demain un autre fichier arrive, avec d'autres colonnes à surveiller. On écrit donc chaque contrôle comme une règle : "
    "une fonction qui reçoit un tableau et renvoie les lignes qui ne la respectent pas. Une liste de règles, appliquées à chaque fichier, c'est ce que font "
    "les outils comme Great Expectations ou les tests de dbt.",
    "L'étape « Écrire ses fonctions » des Fondements, et la leçon précédente.",
    "Écrire des règles de qualité comme des fonctions, et les appliquer toutes d'un coup avec un dictionnaire et une boucle.",
    C712,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "3": E("L'arrivage du matin.", [], "il n'y a rien à contrôler."),
     "5": E("Règle 1 : la colonne ne doit pas être vide.", [("df, colonne", "la règle marche sur n'importe quel tableau et n'importe quelle colonne")],
            "chaque contrôle serait réécrit à la main."),
     "6": E("Elle renvoie les lignes fautives, pas un simple nombre.", [("df[…]", "un filtre : on garde les lignes où la condition est vraie")],
            "on saurait combien, mais pas lesquelles."),
     "8": E("Règle 2 : la valeur doit être entre mini et maxi.", [("mini, maxi", "les bornes changent d'une colonne à l'autre")], "pas de contrôle des bornes."),
     "9": E("Les lignes trop petites ou trop grandes.", [("|", "ou"), ("NaN", "une case vide n'est ni trop petite ni trop grande : c'est la règle 1 qui l'attrape")],
            "les valeurs impossibles passent."),
     "11": E("Les règles du métier, appliquées à l'arrivage : un nom lisible, et les lignes fautives.",
             [("2000", "un camion ne prend pas de colis de plus de 2 tonnes"), ("240", "4 heures de retard au plus")], "les règles ne sont jamais appliquées."),
     "12": E("Une boucle sur les règles : on affiche le nom de chaque règle.", [(".items()", "le nom et les lignes, ensemble")], "on ne voit rien."),
     "13": E("Et les livraisons qui la cassent.", [("tolist()", "juste les numéros, pour les lire facilement")], "on ne sait pas qui corriger.")},
    [D("arrivages a un poids vide (L22) et un poids de -40 (L24).", "entre(arrivages, \"poids\", 0, 2000)[\"livraison\"].tolist()", "Que renvoie-t-elle ?",
       [("[\"L22\", \"L24\"]", "Non : NaN < 0 vaut False, la case vide ne sort pas ici."), ("[\"L24\"]", "Oui : la case vide est le travail de non_vide."),
        ("[]", "Non : -40 est bien plus petit que 0.")], 1),
     D("On ajoute une règle pour les retards vides.", "problemes[\"retard vide\"] = …", "Que faut-il écrire ?",
       [("non_vide(arrivages, \"retard\")", "Oui : la même règle, sur une autre colonne. C'est l'intérêt d'une fonction."),
        ("arrivages[\"retard\"].isna().sum()", "Possible, mais on aurait un nombre, pas les lignes, et on réécrit la règle."),
        ("entre(arrivages, \"retard\", 0, 0)", "Non : ça cherche les retards non nuls.")], 0),
     D("Toutes les règles renvoient un tableau vide.", "Que peut-on en conclure ?", "Le fichier est-il bon ?",
       [("Oui, il est parfait", "Non : il respecte les règles, rien de plus. Un contrôle oublié ne trouvera rien."),
        ("Il passe les règles qu'on a écrites", "Oui : la qualité, c'est la liste de règles qu'on se donne. On l'enrichit à chaque surprise."),
        ("Les règles sont cassées", "Non, pas forcément.")], 1)],
    C(C712, [(6, "isna"), (9, "|"), (11, "entre"), (12, "items")],
      "Compléter les règles et leur application.",
      ["La règle non_vide cherche les cases… ?", "Trop petit OU trop grand : quel symbole ?", "Quelle règle vérifie les bornes ?",
       "Pour parcourir un dictionnaire, nom et valeur ensemble, quelle méthode ?"],
      "C'est juste : des règles écrites une fois, appliquées à chaque fichier."),
    [R("La règle entre renvoie les lignes dans les bornes, au lieu de celles qui en sortent. La réparer.",
       TETE + '''
def entre(df, colonne, mini, maxi):
    return df[(df[colonne] >= mini) & (df[colonne] <= maxi)]
''',
       ex(S712_R1, "Réparé : une règle renvoie toujours ce qui la casse.",
          tests=["entre(arrivages, 'poids', 0, 2000)['livraison'].tolist()", "entre(arrivages, 'retard', 0, 240)['livraison'].tolist()",
                 "entre(arrivages, 'client_id', 1, 3).shape[0]"]),
       S712_R1),
     R("La règle non_vide renvoie un nombre. On veut les lignes fautives, pour savoir lesquelles corriger.",
       TETE + '''
def non_vide(df, colonne):
    return df[colonne].isna().sum()
''',
       ex(S712_R2, "Réparé : avec les lignes, on peut aussi les compter (len), mais pas l'inverse.",
          tests=["non_vide(arrivages, 'poids')['livraison'].tolist()", "non_vide(arrivages, 'jour').shape[0]"]),
       S712_R2)],
    {"consigne": "Écrire la règle unique(df, colonne), qui renvoie toutes les lignes dont la valeur de colonne apparaît plus d'une fois (toutes les copies, y compris la première).",
     "code": TETE + "\ndef unique(df, colonne):\n    pass\n",
     "indices": ["duplicated(keep=False) marque toutes les copies, la première aussi.", "return df[df[colonne].duplicated(keep=False)]"],
     "solution": S712_E,
     "exercice": ex(S712_E, "C'est juste : la règle attrape les trois lignes de L22.",
                    tests=["unique(arrivages, 'livraison')['livraison'].tolist()", "unique(arrivages, 'jour').shape[0]", "unique(arrivages, 'poids').shape[0]"])})

S712 = [
    X(1, "Facile", "Une règle pour les poids vides",
      "Écrire la règle non_vide(df, colonne), qui renvoie les lignes où la colonne est vide.", "return df[df[colonne].isna()]", TETE + "\ndef non_vide(df, colonne):\n    pass\n",
      TETE + "\ndef non_vide(df, colonne):\n    return df[df[colonne].isna()]\n", "Une règle courte, mais qui servira sur chaque colonne de chaque fichier.",
      ex(TETE + "\ndef non_vide(df, colonne):\n    return df[df[colonne].isna()]\n", "Juste.",
         tests=["non_vide(arrivages, 'poids')['livraison'].tolist()", "non_vide(arrivages, 'retard')['livraison'].tolist()", "non_vide(arrivages, 'jour').shape[0]"])),
    X(2, "Facile", "Une règle de valeur minimale",
      "Écrire la règle au_moins(df, colonne, mini), qui renvoie les lignes où la colonne est plus petite que mini.", "return df[df[colonne] < mini]",
      TETE + "\ndef au_moins(df, colonne, mini):\n    pass\n", TETE + "\ndef au_moins(df, colonne, mini):\n    return df[df[colonne] < mini]\n",
      "Le mini est un paramètre : 0 pour un poids, 1 pour un nombre de colis…",
      ex(TETE + "\ndef au_moins(df, colonne, mini):\n    return df[df[colonne] < mini]\n", "Juste.",
         tests=["au_moins(arrivages, 'poids', 0)['livraison'].tolist()", "au_moins(arrivages, 'poids', 100)['livraison'].tolist()", "au_moins(arrivages, 'client_id', 1).shape[0]"])),
    X(3, "Moyen", "Une règle de liste",
      "Écrire la règle dans_liste(df, colonne, permises), qui renvoie les lignes dont la valeur n'est pas dans la liste permises.",
      "isin teste l'appartenance ; ~ inverse les True et False : df[~df[colonne].isin(permises)]",
      TETE + "\ndef dans_liste(df, colonne, permises):\n    pass\n", TETE + "\ndef dans_liste(df, colonne, permises):\n    return df[~df[colonne].isin(permises)]\n",
      "C'est la règle des codes : un statut doit être « livré », « en route » ou « retour », rien d'autre.",
      ex(TETE + "\ndef dans_liste(df, colonne, permises):\n    return df[~df[colonne].isin(permises)]\n", "Juste.",
         tests=["dans_liste(arrivages, 'client_id', [1, 2, 3])['livraison'].tolist()", "dans_liste(arrivages, 'jour', ['2026-12-08']).shape[0]",
                "dans_liste(arrivages, 'client_id', [1, 2, 3, 7]).shape[0]"])),
    X(4, "Moyen", "Compter chaque règle",
      "Les règles non_vide et entre sont écrites. Faire le dictionnaire compte : le nom de chaque règle → le nombre de lignes fautives, pour « poids vide », « poids impossible » (0 à 2000) et « retard impossible » (0 à 240).",
      "compte = {\"poids vide\": len(non_vide(arrivages, \"poids\")), …}", TETE + REGLES,
      TETE + REGLES + '\ncompte = {"poids vide": len(non_vide(arrivages, "poids")), "poids impossible": len(entre(arrivages, "poids", 0, 2000)), "retard impossible": len(entre(arrivages, "retard", 0, 240))}\n',
      "Le tableau de bord de la qualité, c'est ce dictionnaire, jour après jour.",
      ex(TETE + REGLES + '\ncompte = {"poids vide": len(non_vide(arrivages, "poids")), "poids impossible": len(entre(arrivages, "poids", 0, 2000)), "retard impossible": len(entre(arrivages, "retard", 0, 240))}\n',
         "Juste.", noms=["compte"], autres=[B(TETE + REGLES + '\ncompte = {"poids vide": len(non_vide(arrivages, "poids")), "poids impossible": len(entre(arrivages, "poids", 0, 2000)), "retard impossible": len(entre(arrivages, "retard", 0, 240))}\n', ["compte"])])),
    X(5, "Moyen", "Le fichier est-il bon ?",
      "Écrire fichier_ok(df), qui renvoie True seulement si aucun poids n'est vide, et si tous les poids sont entre 0 et 2000, et tous les retards entre 0 et 240. Utiliser les règles déjà écrites.",
      "Chaque règle renvoie un tableau ; il doit être vide : len(…) == 0. Relier les trois avec and.", TETE + REGLES + "\ndef fichier_ok(df):\n    pass\n",
      TETE + REGLES + '\ndef fichier_ok(df):\n    return len(non_vide(df, "poids")) == 0 and len(entre(df, "poids", 0, 2000)) == 0 and len(entre(df, "retard", 0, 240)) == 0\n',
      "C'est le feu vert du chargement : si fichier_ok répond False, le pipeline s'arrête.",
      ex(TETE + REGLES + '\ndef fichier_ok(df):\n    return len(non_vide(df, "poids")) == 0 and len(entre(df, "poids", 0, 2000)) == 0 and len(entre(df, "retard", 0, 240)) == 0\n', "Juste.",
         tests=["fichier_ok(arrivages)", "fichier_ok(arrivages.dropna())", "fichier_ok(arrivages[arrivages['poids'] > 100].dropna())",
                "fichier_ok(arrivages[(arrivages['poids'] >= 0) & (arrivages['retard'] <= 240)].dropna())"])),
    X(6, "Défi", "Les règles en liste",
      "Écrire controler(df, regles), où regles est une liste de couples (nom, fonction). Chaque fonction reçoit seulement df. Elle renvoie un dictionnaire nom → liste des livraisons fautives, sans les règles qui ne trouvent rien.",
      "Une boucle for nom, regle in regles: fautives = regle(df)[\"livraison\"].tolist(), puis on garde seulement si la liste n'est pas vide.",
      TETE + "\ndef controler(df, regles):\n    pass\n",
      TETE + '''
def controler(df, regles):
    resultat = {}
    for nom, regle in regles:
        fautives = regle(df)["livraison"].tolist()
        if fautives:
            resultat[nom] = fautives
    return resultat
''',
      "C'est le cœur d'un outil de qualité : la liste des règles est une donnée, qu'on peut allonger sans toucher au code.",
      ex(TETE + '''
def controler(df, regles):
    resultat = {}
    for nom, regle in regles:
        fautives = regle(df)["livraison"].tolist()
        if fautives:
            resultat[nom] = fautives
    return resultat
''', "Bravo : un petit outil de qualité, réutilisable.",
         tests=["controler(arrivages, [('poids vide', lambda d: d[d['poids'].isna()]), ('client inconnu', lambda d: d[d['client_id'] > 3])])",
                "controler(arrivages, [('jour vide', lambda d: d[d['jour'].isna()])])",
                "controler(arrivages, [('lourd', lambda d: d[d['poids'] > 250]), ('négatif', lambda d: d[d['poids'] < 0])])"])),
]

# ---------------------------------------------------------------- 713 : la quarantaine
C713 = TETE2 + '''arrivages = arrivages.drop_duplicates()
orphelins = ~arrivages["client_id"].isin(clients["client_id"])
mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0) | (arrivages["retard"] > 240) | orphelins
quarantaine = arrivages[mauvais]
bons = arrivages[~mauvais]
taux = len(quarantaine) / len(arrivages)
if taux > 0.6:
    raise ValueError(f"Chargement arrêté : {taux:.0%} de lignes en erreur")
print(bons["livraison"].tolist())
print(quarantaine["livraison"].tolist(), round(taux, 2))'''

S713_R1 = TETE2 + '''orphelins = ~arrivages["client_id"].isin(clients["client_id"])
liste = arrivages[orphelins]["livraison"].tolist()
print(liste)'''
S713_R2 = TETE2 + '''mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)
bons = arrivages[~mauvais]
nb_bons = len(bons)
print(nb_bons)'''
S713_E = TETE2 + '''
def trier(df, clients):
    df = df.drop_duplicates()
    mauvais = df["poids"].isna() | (df["poids"] < 0) | (df["retard"] > 240) | ~df["client_id"].isin(clients["client_id"])
    return df[~mauvais], df[mauvais]
'''

L713 = L(713, 3, "Que faire des lignes qui ne passent pas les règles ?",
    "On ne jette pas une ligne douteuse : on la met en quarantaine, une table à part qu'un humain viendra regarder. Les bonnes lignes, elles, partent vers l'entrepôt. "
    "Il reste une règle que la leçon précédente n'avait pas : une livraison pour un client qui n'existe pas dans la dimension, une clé orpheline. "
    "Et si presque tout le fichier est faux, ce n'est plus quelques erreurs : le fournisseur a un problème, on arrête tout.",
    "Les deux leçons précédentes, et les dimensions (étape « Modéliser les données »).",
    "Repérer les clés orphelines avec isin, séparer les bonnes lignes de la quarantaine, et arrêter le chargement avec raise au-delà d'un seuil.",
    C713,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "3": E("L'arrivage du matin.", [], "il n'y a rien à trier."),
     "4": E("La dimension clients : les clients qui existent.", [("1, 2, 3", "les seuls client_id permis")], "on ne peut pas repérer les orphelins."),
     "5": E("D'abord les copies exactes : on les retire sans débat, ce sont les mêmes livraisons.", [("7 lignes", "la copie de L22 a disparu")], "L22 serait chargée deux fois."),
     "6": E("Les clés orphelines : un client_id absent de la dimension.", [("isin", "True si la valeur est dans la liste"), ("~", "inverse : True si elle n'y est pas"),
                                                                        ("L23", "son client 7 n'existe pas")],
            "la livraison L23 disparaîtrait de tous les tableaux par client, sans que personne ne le sache."),
     "7": E("Une ligne est mauvaise si elle casse au moins une règle.", [("|", "ou : une seule règle cassée suffit")], "aucune ligne n'est triée."),
     "8": E("La quarantaine : les lignes à faire vérifier.", [("arrivages[mauvais]", "le filtre garde les True")], "les lignes douteuses seraient perdues."),
     "9": E("Les bonnes lignes : celles qui partent vers l'entrepôt.", [("~mauvais", "tout le reste")], "rien ne serait chargé."),
     "10": E("La part des lignes en erreur.", [("4 / 7", "0,57")], "on ne sait pas si c'est grave."),
     "11": E("Le seuil : au-delà de 60 %, on arrête.", [("0.6", "un choix du métier : à écrire avec le responsable")], "un fichier entièrement faux serait chargé à moitié."),
     "13": E("Les bonnes lignes : L21, L22 (la copie remplie) et L26.", [], "rien ne s'affiche."),
     "14": E("La quarantaine et le taux : 57 %, sous le seuil, le chargement continue.", [], "on ne voit pas ce qui a été mis de côté.")},
    [D("clients a les client_id 1, 2 et 3.", "arrivages[\"client_id\"].isin(clients[\"client_id\"])", "Que vaut-il pour L23, dont le client_id vaut 7 ?",
       [("True", "Non : 7 n'est pas dans la liste."), ("False", "Oui : avec ~ devant, il devient True, et L23 part en quarantaine."), ("NaN", "Non : isin répond toujours True ou False.")], 1),
     D("On change le seuil à 0.5.", "taux vaut 0,57.", "Que se passe-t-il ?",
       [("Le chargement continue", "Non : 0,57 dépasse 0,5."), ("raise arrête le programme avec le message", "Oui : rien n'est chargé, et le message explique pourquoi."),
        ("Les bonnes lignes sont chargées, pas les autres", "Non : raise arrête tout, tout de suite.")], 1),
     D("La règle des orphelins est oubliée.", "On charge bons dans l'entrepôt, puis on fait l'étoile avec merge.", "Que devient L23 ?",
       [("Elle apparaît sans nom de client", "Non : merge garde seulement les clés trouvées des deux côtés."),
        ("Elle disparaît des tableaux par client, sans erreur", "Oui : c'est le pire, car personne ne s'en rend compte."), ("Une erreur s'affiche", "Non : merge ne dit rien.")], 1)],
    C(C713, [(5, "drop_duplicates"), (6, "isin"), (9, "~"), (12, "raise")],
      "Compléter le tri entre bonnes lignes et quarantaine.",
      ["On retire d'abord les copies exactes.", "Quelle méthode teste si une valeur est dans une liste ?", "Les bonnes lignes sont celles qui ne sont pas mauvaises : quel symbole inverse ?",
       "Quel mot arrête le programme avec une erreur ?"],
      "C'est juste : rien n'est perdu, tout est trié, et un fichier trop faux arrête le chargement."),
    [R("On cherche les livraisons dont le client n'existe pas, mais le code renvoie celles dont le client existe. Réparer la ligne orphelins.",
       TETE2 + '''orphelins = arrivages["client_id"].isin(clients["client_id"])
liste = arrivages[orphelins]["livraison"].tolist()
print(liste)''',
       ex(S713_R1, "Réparé : ~ devant isin, pour garder ceux qui ne sont pas dans la dimension.", noms=["liste"], autres=[B(S713_R1, ["liste"])]),
       S713_R1),
     R("Le tri garde L23, dont le client n'existe pas, et L25, avec 600 minutes de retard. Ajouter les deux règles qui manquent à mauvais.",
       TETE2 + '''mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)
bons = arrivages[~mauvais]
nb_bons = len(bons)
print(nb_bons)''',
       ex(TETE2 + '''mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0) | (arrivages["retard"] > 240) | ~arrivages["client_id"].isin(clients["client_id"])
bons = arrivages[~mauvais]
nb_bons = len(bons)
print(nb_bons)''', "Réparé : chaque règle oubliée laisse passer une sorte d'erreur.", noms=["nb_bons"],
          autres=[B(TETE2 + '''mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0) | (arrivages["retard"] > 240) | ~arrivages["client_id"].isin(clients["client_id"])
bons = arrivages[~mauvais]
nb_bons = len(bons)
print(nb_bons)''', ["nb_bons"])]),
       TETE2 + '''mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0) | (arrivages["retard"] > 240) | ~arrivages["client_id"].isin(clients["client_id"])
bons = arrivages[~mauvais]
nb_bons = len(bons)
print(nb_bons)''')],
    {"consigne": "Écrire trier(df, clients) : elle retire les copies exactes, puis renvoie deux tableaux, les bonnes lignes et la quarantaine (dans cet ordre), avec les 4 règles de la leçon.",
     "code": TETE2 + "\ndef trier(df, clients):\n    pass\n",
     "indices": ["df = df.drop_duplicates() au début.", "mauvais = df[\"poids\"].isna() | (df[\"poids\"] < 0) | (df[\"retard\"] > 240) | ~df[\"client_id\"].isin(clients[\"client_id\"])",
                 "return df[~mauvais], df[mauvais]"],
     "solution": S713_E,
     "exercice": ex(S713_E, "C'est juste : la fonction trie n'importe quel arrivage.",
                    tests=["trier(arrivages, clients)[0]['livraison'].tolist()", "trier(arrivages, clients)[1]['livraison'].tolist()",
                           "trier(arrivages.head(3), clients)[0].shape[0]", "trier(arrivages, clients[clients['client_id'] < 3])[1].shape[0]"])})

S713 = [
    X(1, "Facile", "Les clés orphelines",
      "Donner la liste des livraisons dont le client_id n'existe pas dans clients : orphelines.", "arrivages[~arrivages[\"client_id\"].isin(clients[\"client_id\"])]", TETE2,
      TETE2 + 'orphelines = arrivages[~arrivages["client_id"].isin(clients["client_id"])]["livraison"].tolist()\n',
      "En SQL, c'est un LEFT JOIN où la dimension revient vide.",
      ex(TETE2 + 'orphelines = arrivages[~arrivages["client_id"].isin(clients["client_id"])]["livraison"].tolist()\n', "Juste.", noms=["orphelines"],
         autres=[B(TETE2 + 'orphelines = arrivages[~arrivages["client_id"].isin(clients["client_id"])]["livraison"].tolist()\n', ["orphelines"])])),
    X(2, "Facile", "Le taux d'erreur",
      "mauvais est déjà calculé (poids vide ou négatif). Calculer taux : la part des lignes mauvaises, arrondie à 2 décimales.", "mauvais.mean() donne la part de True.",
      TETE + 'mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)\n',
      TETE + 'mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)\ntaux = round(mauvais.mean(), 2)\n',
      "len(quarantaine) / len(arrivages) ou mauvais.mean() : deux façons d'écrire la même part.",
      ex(TETE + 'mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)\ntaux = round(mauvais.mean(), 2)\n', "Juste.", noms=["taux"],
         autres=[B(TETE + 'mauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)\ntaux = round(mauvais.mean(), 2)\n', ["taux"])])),
    X(3, "Moyen", "Garder la raison",
      "On veut savoir pourquoi chaque ligne est en quarantaine. Ajouter à l'arrivage une colonne raison : « poids vide » si le poids est vide, sinon « poids négatif » si le poids est négatif, sinon « ok ». Terminer par raisons = arrivages[\"raison\"].tolist().",
      "Commencer par arrivages[\"raison\"] = \"ok\", puis remplacer avec .loc[condition, \"raison\"] = \"…\".", TETE,
      TETE + 'arrivages["raison"] = "ok"\narrivages.loc[arrivages["poids"] < 0, "raison"] = "poids négatif"\narrivages.loc[arrivages["poids"].isna(), "raison"] = "poids vide"\nraisons = arrivages["raison"].tolist()\n',
      "Une quarantaine sans raison oblige à refaire le contrôle à la main. Avec la raison, celui qui corrige sait quoi chercher.",
      ex(TETE + 'arrivages["raison"] = "ok"\narrivages.loc[arrivages["poids"] < 0, "raison"] = "poids négatif"\narrivages.loc[arrivages["poids"].isna(), "raison"] = "poids vide"\nraisons = arrivages["raison"].tolist()\n',
         "Juste.", noms=["raisons"], autres=[B(TETE + 'arrivages["raison"] = "ok"\narrivages.loc[arrivages["poids"] < 0, "raison"] = "poids négatif"\narrivages.loc[arrivages["poids"].isna(), "raison"] = "poids vide"\nraisons = arrivages["raison"].tolist()\n', ["raisons"])])),
    X(4, "Moyen", "Arrêter au-delà d'un seuil",
      "Écrire verifier_taux(taux, seuil) : elle lève une ValueError si taux dépasse seuil, sinon elle renvoie True.", "if taux > seuil: raise ValueError(\"trop d'erreurs\")",
      TETE + "\ndef verifier_taux(taux, seuil):\n    pass\n",
      TETE + '\ndef verifier_taux(taux, seuil):\n    if taux > seuil:\n        raise ValueError("trop d\'erreurs")\n    return True\n',
      "Lever une erreur, c'est dire au programme qui appelle (et à l'orchestrateur) : « arrête-toi, ce n'est pas normal ».",
      ex(TETE + '\ndef verifier_taux(taux, seuil):\n    if taux > seuil:\n        raise ValueError("trop d\'erreurs")\n    return True\n', "Juste.",
         tests=["verifier_taux(0.2, 0.6)", "verifier_taux(0.6, 0.6)", {"appel": "verifier_taux(0.7, 0.6)", "leve": "ValueError"}, {"appel": "verifier_taux(1, 0)", "leve": "ValueError"}])),
    X(5, "Moyen", "Les bons et les mauvais",
      "Retirer les copies exactes, puis séparer : nb_bons (les lignes avec un poids rempli et positif) et nb_quarantaine (les autres).",
      "arrivages = arrivages.drop_duplicates(), puis mauvais = arrivages[\"poids\"].isna() | (arrivages[\"poids\"] < 0)", TETE,
      TETE + 'arrivages = arrivages.drop_duplicates()\nmauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)\nnb_bons = len(arrivages[~mauvais])\nnb_quarantaine = len(arrivages[mauvais])\n',
      "nb_bons + nb_quarantaine fait toujours le nombre de lignes : rien n'est perdu.",
      ex(TETE + 'arrivages = arrivages.drop_duplicates()\nmauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)\nnb_bons = len(arrivages[~mauvais])\nnb_quarantaine = len(arrivages[mauvais])\n',
         "Juste.", noms=["nb_bons", "nb_quarantaine"], autres=[B(TETE + 'arrivages = arrivages.drop_duplicates()\nmauvais = arrivages["poids"].isna() | (arrivages["poids"] < 0)\nnb_bons = len(arrivages[~mauvais])\nnb_quarantaine = len(arrivages[mauvais])\n', ["nb_bons", "nb_quarantaine"])])),
    X(6, "Défi", "Le contrôle complet du matin",
      "Écrire controle(df, clients, seuil) : retirer les copies exactes, applique les 4 règles de la leçon, lève une ValueError si la part de lignes mauvaises dépasse seuil, "
      "et sinon renvoie la liste des livraisons bonnes.",
      "Reprendre la leçon : drop_duplicates, mauvais, taux = mauvais.mean(), puis raise, puis return df[~mauvais][\"livraison\"].tolist().",
      TETE2 + "\ndef controle(df, clients, seuil):\n    pass\n",
      TETE2 + '''
def controle(df, clients, seuil):
    df = df.drop_duplicates()
    mauvais = df["poids"].isna() | (df["poids"] < 0) | (df["retard"] > 240) | ~df["client_id"].isin(clients["client_id"])
    if mauvais.mean() > seuil:
        raise ValueError("trop d'erreurs")
    return df[~mauvais]["livraison"].tolist()
''',
      "Voilà la première tâche de tout pipeline : un contrôle qui laisse passer, met de côté, ou arrête.",
      ex(TETE2 + '''
def controle(df, clients, seuil):
    df = df.drop_duplicates()
    mauvais = df["poids"].isna() | (df["poids"] < 0) | (df["retard"] > 240) | ~df["client_id"].isin(clients["client_id"])
    if mauvais.mean() > seuil:
        raise ValueError("trop d'erreurs")
    return df[~mauvais]["livraison"].tolist()
''', "Bravo : le contrôle du matin est prêt.",
         tests=["controle(arrivages, clients, 0.6)", "controle(arrivages.head(1), clients, 0)", {"appel": "controle(arrivages, clients, 0.5)", "leve": "ValueError"},
                {"appel": "controle(arrivages, clients[clients['client_id'] == 1], 0.6)", "leve": "ValueError"}])),
]

LECONS = [L711, L712, L713]
EXOS = {711: S711, 712: S712, 713: S713}
SUJETS = {711: "Doublons, vides, valeurs impossibles", 712: "Règles de qualité", 713: "Clés orphelines, quarantaine"}
