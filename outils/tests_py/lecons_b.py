"""Leçons pytest 921 à 933 : tester sans se répéter, tester un projet data."""
from commun import E, EXP, D, ex, C, R, X, lecon, ligne_test

E3, E4 = "pytest : tester sans se répéter", "pytest : tester un projet data"
IMP = "import pytest\n\n\n"
VIDE = "\n\ndef test_a_ecrire():\n    pass\n"

# ---------------------------------------------------------------- 921 : parametrize
PRIX = "def prix_livraison(poids):\n    return 5 + 0.1 * poids\n"
C921 = IMP + PRIX + '''

@pytest.mark.parametrize("poids, attendu", [
    (0, 5),
    (10, 6),
    (50, 10),
    (30, 8),
])
def test_prix(poids, attendu):
    assert prix_livraison(poids) == pytest.approx(attendu)'''
CAT = 'def categorie(poids):\n    if poids <= 50:\n        return "léger"\n    if poids <= 500:\n        return "moyen"\n    return "lourd"\n'
M_CAT = [{"nom": "< 50 au lieu de <= 50", "code": CAT.replace("poids <= 50:", "poids < 50:")},
         {"nom": "< 500 au lieu de <= 500", "code": CAT.replace("poids <= 500:", "poids < 500:")},
         {"nom": "jamais « lourd »", "code": 'def categorie(poids):\n    if poids <= 50:\n        return "léger"\n    return "moyen"\n'}]
SOL_CAT = IMP + CAT + '''

@pytest.mark.parametrize("poids, attendu", [
    (50, "léger"),
    (51, "moyen"),
    (500, "moyen"),
    (501, "lourd"),
])
def test_categorie(poids, attendu):
    assert categorie(poids) == attendu
'''
L921 = lecon(921, E3, 1, "Comment tester beaucoup de cas sans copier-coller ?", "@pytest.mark.parametrize",
    "Écrire un test par cas finit en dizaines de fonctions presque identiques. @pytest.mark.parametrize écrit le test une seule fois, avec des paramètres, et donne la liste des cas : "
    "pytest lance le test une fois par ligne de la liste, comme si on avait écrit quatre tests. Dans le rapport, chaque cas apparaît à part, avec ses valeurs : "
    "si un seul cas échoue, on sait lequel.",
    "Les étapes « Premiers tests » et « Bien tester ».",
    "@pytest.mark.parametrize(\"noms\", [cas…]) pour lancer un même test sur plusieurs cas.",
    C921,
    EXP(C921, {"test_prix": E("Un seul test, quatre cas : pytest le lance quatre fois, une par ligne de la liste. Regarder le tableau : chaque cas a sa ligne.",
                              [("@pytest.mark.parametrize", "« lance ce test avec chacun de ces cas »"), ("\"poids, attendu\"", "les noms des paramètres, séparés par des virgules"),
                               ("(10, 6)", "un cas : poids = 10, attendu = 6")], "il faudrait écrire quatre fonctions presque identiques.")}),
    [D("La liste contient 4 cas.", "pytest", "Combien de tests compte-t-il ?",
       [("1", "Non : un test par cas."), ("4", "Oui : test_prix[0-5], test_prix[10-6]…"), ("0", "Non.")], 1),
     D("On écrit \"poids, attendu\" mais la fonction s'appelle test_prix(p, a).", "pytest", "Que se passe-t-il ?",
       [("Ça marche", "Non : les noms doivent être les mêmes."), ("pytest refuse le test", "Oui : il ne trouve pas les paramètres poids et attendu."), ("Seul le premier cas tourne", "Non.")], 1),
     D("Le cas (10, 7) est faux.", "pytest", "Que dit le rapport ?",
       [("Tout le test échoue", "Non."), ("Seul le cas 10-7 échoue, les trois autres réussissent", "Oui : chaque cas est un test à part."), ("Rien", "Non.")], 1)],
    C(C921, [(7, "parametrize", "Le décorateur qui donne plusieurs cas."), (7, "attendu", "Le second nom de paramètre."), (9, "6", "Le prix de 10 kg."), (14, "poids", "Le premier paramètre.")],
      "Compléter le test paramétré.", "C'est juste : un test, quatre cas."),
    [R("pytest ne trouve pas les paramètres : les noms du décorateur et de la fonction ne sont pas les mêmes. Répare.",
       IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (10, 6)])\ndef test_prix(p, a):\n    assert prix_livraison(p) == pytest.approx(a)\n',
       ex(IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (10, 6)])\ndef test_prix(poids, attendu):\n    assert prix_livraison(poids) == pytest.approx(attendu)\n',
          "Réparé : les noms correspondent.")),
     R("Trois tests copiés-collés. Les remplacer par un seul test paramétré, test_prix, avec les mêmes cas.",
       IMP + PRIX + "\n\ndef test_0():\n    assert prix_livraison(0) == pytest.approx(5)\n\n\ndef test_10():\n    assert prix_livraison(10) == pytest.approx(6)\n\n\ndef test_50():\n    assert prix_livraison(50) == pytest.approx(10)\n",
       ex(IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (10, 6), (50, 10)])\ndef test_prix(poids, attendu):\n    assert prix_livraison(poids) == pytest.approx(attendu)\n',
          "Réparé : trois cas, une seule fonction.", requis=[(r"parametrize", "Utiliser @pytest.mark.parametrize.")], interdits=[(r"def test_0\b", "Il reste test_0 : remplacer les trois tests.")]))],
    {"consigne": "Avec un seul test paramétré, test_categorie, attrape les trois versions cassées de categorie (léger jusqu'à 50 kg compris, moyen jusqu'à 500 kg compris, sinon lourd).",
     "code": IMP + CAT + VIDE,
     "indices": ['@pytest.mark.parametrize("poids, attendu", [(50, "léger"), (51, "moyen"), …])', "Pile sur chaque limite, et juste après."],
     "exercice": ex(SOL_CAT, "C'est juste : quatre cas autour des limites, un seul test.", fonction="categorie", mutants=M_CAT, requis=[(r"parametrize", "Utiliser parametrize.")])},
    but={"phrase": "Vérifier le tarif sur quatre poids avec un seul test.", "explication": "parametrize lance le même test une fois par cas.",
         "etapes": [{"ligne": ligne_test(C921, "test_prix"), "texte": "un test, quatre cas", "court": "parametrize"}]})

RET = "def en_retard(minutes, seuil=10):\n    return minutes > seuil\n"
M_RET = [{"nom": ">= au lieu de >", "code": "def en_retard(minutes, seuil=10):\n    return minutes >= seuil\n"},
         {"nom": "ignore le seuil", "code": "def en_retard(minutes, seuil=10):\n    return minutes > 10\n"},
         {"nom": "répond toujours False", "code": "def en_retard(minutes, seuil=10):\n    return False\n"}]
SOL_RET = IMP + RET + '''

@pytest.mark.parametrize("minutes, seuil, attendu", [
    (10, 10, False),
    (11, 10, True),
    (20, 30, False),
])
def test_en_retard(minutes, seuil, attendu):
    assert en_retard(minutes, seuil) is attendu
'''
S921 = [
    X("Le premier parametrize", "Écrire test_prix paramétré avec les cas (0, 5), (20, 7) et (100, 15).", '@pytest.mark.parametrize("poids, attendu", [(0, 5), (20, 7), (100, 15)])', IMP + PRIX + VIDE,
      IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (20, 7), (100, 15)])\ndef test_prix(poids, attendu):\n    assert prix_livraison(poids) == pytest.approx(attendu)\n',
      "Ajouter un cas, c'est ajouter une ligne à la liste.",
      ex(IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (20, 7), (100, 15)])\ndef test_prix(poids, attendu):\n    assert prix_livraison(poids) == pytest.approx(attendu)\n',
         "Juste.", requis=[(r"parametrize", "Utiliser parametrize."), (r"\(100,\s*15\)", "Il manque le cas (100, 15).")], min_tests=3)),
    X("Trois paramètres", "Tester en_retard avec un test paramétré à trois paramètres (minutes, seuil, attendu), qui attrape ses trois versions cassées.",
      "Les cas : pile au seuil, juste après, et un autre seuil.", IMP + RET + VIDE, SOL_RET, "Un cas peut porter autant de valeurs qu'il faut.",
      ex(SOL_RET, "Bravo.", fonction="en_retard", mutants=M_RET, requis=[(r"parametrize", "Utiliser parametrize.")])),
    X("Ajouter un cas", "Le test paramétré oublie le cas d'un colis pile à 500 kg. Ajouter (500, \"moyen\") à la liste pour attraper la version cassée.",
      "Une ligne de plus dans la liste.", IMP + CAT + '\n\n@pytest.mark.parametrize("poids, attendu", [(10, "léger"), (100, "moyen"), (900, "lourd")])\ndef test_categorie(poids, attendu):\n    assert categorie(poids) == attendu\n',
      IMP + CAT + '\n\n@pytest.mark.parametrize("poids, attendu", [(10, "léger"), (100, "moyen"), (500, "moyen"), (900, "lourd")])\ndef test_categorie(poids, attendu):\n    assert categorie(poids) == attendu\n',
      "Les cas loin des limites passent tous : c'est le cas pile sur la limite qui attrape le bug.",
      ex(IMP + CAT + '\n\n@pytest.mark.parametrize("poids, attendu", [(10, "léger"), (100, "moyen"), (500, "moyen"), (900, "lourd")])\ndef test_categorie(poids, attendu):\n    assert categorie(poids) == attendu\n',
         "Juste.", fonction="categorie", mutants=M_CAT[1:2])),
    X("Des cas avec None", "Tester moyenne_retard avec un test paramétré : [10, 20] donne 15, [] donne 0, [10, None, 20] donne 15, [None] donne 0.", "Chaque cas : (retards, attendu).",
      "def moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n" + VIDE.replace("\n\ndef", "\n\nimport pytest\n\n\ndef", 1),
      "import pytest\n\n\ndef moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n"
      '\n\n@pytest.mark.parametrize("retards, attendu", [([10, 20], 15), ([], 0), ([10, None, 20], 15), ([None], 0)])\ndef test_moyenne(retards, attendu):\n    assert moyenne_retard(retards) == attendu\n',
      "Un paramètre peut être une liste : chaque cas limite tient sur une ligne.",
      ex("import pytest\n\n\ndef moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n"
         '\n\n@pytest.mark.parametrize("retards, attendu", [([10, 20], 15), ([], 0), ([10, None, 20], 15), ([None], 0)])\ndef test_moyenne(retards, attendu):\n    assert moyenne_retard(retards) == attendu\n',
         "Juste.", min_tests=4, requis=[(r"parametrize", "Utiliser parametrize.")], fonction="moyenne_retard",
         mutants=[{"nom": "plante sur une liste vide", "code": "def moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    return sum(valeurs) / len(valeurs)\n"},
                  {"nom": "compte les None comme des 0", "code": "def moyenne_retard(retards):\n    valeurs = [r or 0 for r in retards]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n"}])),
    X("Des erreurs paramétrées", "verifier_poids lève une ValueError pour un poids négatif ou de plus de 2000 kg. Écrire test_poids_refuse, paramétré sur -1, -100 et 2001, qui vérifie l'erreur.",
      '@pytest.mark.parametrize("poids", [-1, -100, 2001]) puis with pytest.raises(ValueError):',
      IMP + 'def verifier_poids(poids):\n    if poids < 0 or poids > 2000:\n        raise ValueError("poids impossible")\n    return poids\n' + VIDE,
      IMP + 'def verifier_poids(poids):\n    if poids < 0 or poids > 2000:\n        raise ValueError("poids impossible")\n    return poids\n\n\n@pytest.mark.parametrize("poids", [-1, -100, 2001])\ndef test_poids_refuse(poids):\n    with pytest.raises(ValueError):\n        verifier_poids(poids)\n',
      "parametrize et raises se combinent : une liste de mauvaises valeurs, un seul test.",
      ex(IMP + 'def verifier_poids(poids):\n    if poids < 0 or poids > 2000:\n        raise ValueError("poids impossible")\n    return poids\n\n\n@pytest.mark.parametrize("poids", [-1, -100, 2001])\ndef test_poids_refuse(poids):\n    with pytest.raises(ValueError):\n        verifier_poids(poids)\n',
         "Juste.", min_tests=3, requis=[(r"parametrize", "Utiliser parametrize."), (r"raises", "Vérifier l'erreur avec pytest.raises.")], fonction="verifier_poids",
         mutants=[{"nom": "accepte les colis trop lourds", "code": 'def verifier_poids(poids):\n    if poids < 0:\n        raise ValueError("poids impossible")\n    return poids\n'}])),
    X("Des noms lisibles", "Donner un nom à chaque cas avec ids=[\"vide\", \"court\", \"long\"] : le rapport affichera test_prix[vide] au lieu de test_prix[0-5].",
      'parametrize("poids, attendu", [...], ids=["vide", "court", "long"])',
      IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (10, 6), (100, 15)])\ndef test_prix(poids, attendu):\n    assert prix_livraison(poids) == pytest.approx(attendu)\n',
      IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (10, 6), (100, 15)], ids=["vide", "court", "long"])\ndef test_prix(poids, attendu):\n    assert prix_livraison(poids) == pytest.approx(attendu)\n',
      "Un nom de cas qui se lit, comme un nom de test qui se lit.",
      ex(IMP + PRIX + '\n\n@pytest.mark.parametrize("poids, attendu", [(0, 5), (10, 6), (100, 15)], ids=["vide", "court", "long"])\ndef test_prix(poids, attendu):\n    assert prix_livraison(poids) == pytest.approx(attendu)\n',
         "Juste.", requis=[(r"ids\s*=\s*\[", "Ajouter ids=[…].")])),
]

# ---------------------------------------------------------------- 922 : fixtures
FIX = '''@pytest.fixture
def livraisons():
    return pd.DataFrame({
        "ville": ["Reims", "Tagnon", "Reims"],
        "retard": [5, 30, 15],
    })
'''
C922 = "import pandas as pd\nimport pytest\n\n\ndef retard_moyen(df, ville):\n    return df.loc[df[\"ville\"] == ville, \"retard\"].mean()\n\n\n" + FIX + '''

def test_reims(livraisons):
    assert retard_moyen(livraisons, "Reims") == 10


def test_tagnon(livraisons):
    assert retard_moyen(livraisons, "Tagnon") == 30'''
HEAD = "import pandas as pd\nimport pytest\n\n\n"
RM = 'def retard_moyen(df, ville):\n    return df.loc[df["ville"] == ville, "retard"].mean()\n'
M_RM = [{"nom": "moyenne de toutes les villes", "code": 'def retard_moyen(df, ville):\n    return df["retard"].mean()\n'},
        {"nom": "prend le maximum", "code": 'def retard_moyen(df, ville):\n    return df.loc[df["ville"] == ville, "retard"].max()\n'}]
L922 = lecon(922, E3, 2, "Comment préparer des données de test une seule fois ?", "@pytest.fixture",
    "Beaucoup de tests ont besoin des mêmes données : un petit tableau de livraisons, par exemple. Plutôt que de le recréer dans chaque test, on écrit une fixture : "
    "une fonction marquée @pytest.fixture qui prépare les données. Un test qui a un paramètre du même nom les reçoit automatiquement. "
    "Chaque test reçoit un tableau tout neuf : si un test le modifie, les autres ne sont pas touchés.",
    "Les DataFrames pandas (Fondements) et les leçons précédentes.",
    "@pytest.fixture pour préparer des données, et les recevoir en paramètre d'un test.",
    C922,
    EXP(C922, {"test_reims": E("pytest voit le paramètre livraisons, lance la fixture du même nom, et passe le tableau au test. Reims : (5 + 15) / 2 = 10.",
                               [("@pytest.fixture", "une fonction qui prépare des données pour les tests"), ("def test_reims(livraisons)", "le nom du paramètre choisit la fixture")],
                               "le tableau serait recopié dans chaque test."),
               "test_tagnon": E("Même fixture, tableau tout neuf, autre ville : 30.", [("tout neuf", "la fixture est relancée pour chaque test")], "il faudrait recopier le tableau une deuxième fois.")}),
    [D("Le test s'appelle test_reims(livraisons).", "Il y a une fixture livraisons.", "Que reçoit le paramètre ?",
       [("Rien : il faut appeler livraisons()", "Non : pytest l'appelle."), ("Le DataFrame renvoyé par la fixture", "Oui."), ("La fonction elle-même", "Non.")], 1),
     D("test_reims supprime une ligne du tableau.", "test_tagnon tourne ensuite.", "Voit-il la ligne supprimée ?",
       [("Oui", "Non."), ("Non : chaque test reçoit un tableau neuf", "Oui : les tests restent indépendants."), ("Ça dépend de l'ordre", "Non.")], 1),
     D("On oublie @pytest.fixture au-dessus de def livraisons.", "pytest", "Que se passe-t-il ?",
       [("Rien de grave", "Non."), ("pytest ne trouve pas la fixture livraisons", "Oui : sans le décorateur, ce n'est qu'une fonction."), ("Le test reçoit None", "Non.")], 1)],
    C(C922, [(9, "fixture", "Le décorateur qui prépare des données."), (11, "DataFrame", "Le tableau pandas."), (17, "livraisons", "Le nom de la fixture, en paramètre."), (18, "10", "La moyenne de Reims.")],
      "Compléter la fixture et son test.", "C'est juste : les données sont préparées une fois, pour tous les tests."),
    [R("pytest ne trouve pas la fixture : il manque le décorateur. Répare.", HEAD + RM + "\n\ndef livraisons():\n    return pd.DataFrame({\"ville\": [\"Reims\", \"Tagnon\"], \"retard\": [5, 30]})\n\n\ndef test_reims(livraisons):\n    assert retard_moyen(livraisons, \"Reims\") == 5\n",
       ex(HEAD + RM + "\n\n@pytest.fixture\ndef livraisons():\n    return pd.DataFrame({\"ville\": [\"Reims\", \"Tagnon\"], \"retard\": [5, 30]})\n\n\ndef test_reims(livraisons):\n    assert retard_moyen(livraisons, \"Reims\") == 5\n",
          "Réparé : la fixture est déclarée.")),
     R("Le même tableau est recopié dans deux tests. Le mettre dans une fixture livraisons, et la faire recevoir par les deux tests.",
       HEAD + RM + "\n\ndef test_reims():\n    df = pd.DataFrame({\"ville\": [\"Reims\", \"Tagnon\", \"Reims\"], \"retard\": [5, 30, 15]})\n    assert retard_moyen(df, \"Reims\") == 10\n\n\ndef test_tagnon():\n    df = pd.DataFrame({\"ville\": [\"Reims\", \"Tagnon\", \"Reims\"], \"retard\": [5, 30, 15]})\n    assert retard_moyen(df, \"Tagnon\") == 30\n",
       ex(HEAD + RM + "\n\n" + FIX + "\n\ndef test_reims(livraisons):\n    assert retard_moyen(livraisons, \"Reims\") == 10\n\n\ndef test_tagnon(livraisons):\n    assert retard_moyen(livraisons, \"Tagnon\") == 30\n",
          "Réparé : les données sont écrites une seule fois.", requis=[(r"@pytest\.fixture", "Écrire une fixture."), (r"def test_reims\(livraisons\)", "test_reims doit recevoir la fixture livraisons.")],
          interdits=[(r"def test_\w+\(\):\s*\n\s*df\s*=", "Un test recrée encore le tableau.")], min_tests=2))],
    {"consigne": "Écrire une fixture colis (un DataFrame avec une colonne poids : 10, 600, 40) et un test qui vérifie que nb_lourds(colis) vaut 1. Il doit attraper deux versions cassées : seuil à 50 au lieu de 500, et >= au lieu de >.",
     "code": HEAD + 'def nb_lourds(df):\n    return int((df["poids"] > 500).sum())\n' + VIDE,
     "indices": ["@pytest.fixture\ndef colis():\n    return pd.DataFrame({\"poids\": [10, 600, 40]})", "Pour attraper >=, ajouter un colis de 500 kg tout pile : [10, 600, 40, 500] donne toujours 1."],
     "exercice": ex(HEAD + 'def nb_lourds(df):\n    return int((df["poids"] > 500).sum())\n\n\n@pytest.fixture\ndef colis():\n    return pd.DataFrame({"poids": [10, 600, 40, 500]})\n\n\ndef test_nb_lourds(colis):\n    assert nb_lourds(colis) == 1\n',
                    "C'est juste : la fixture contient les bons cas, et le test attrape les deux bugs.", requis=[(r"@pytest\.fixture", "Écrire une fixture.")], fonction="nb_lourds",
                    mutants=[{"nom": "seuil à 50", "code": 'def nb_lourds(df):\n    return int((df["poids"] > 50).sum())\n'}, {"nom": ">= au lieu de >", "code": 'def nb_lourds(df):\n    return int((df["poids"] >= 500).sum())\n'}])},
    but={"phrase": "Préparer un petit tableau de livraisons une fois, et le donner à deux tests.", "explication": "Une fixture prépare des données ; un test les reçoit par le nom de son paramètre.",
         "etapes": [{"ligne": ligne_test(C922, "test_reims"), "texte": "recevoir la fixture", "court": "livraisons"}, {"ligne": ligne_test(C922, "test_tagnon"), "texte": "un tableau tout neuf", "court": "neuf"}]})

S922 = [
    X("La première fixture", "Écrire une fixture retards qui renvoie la liste [5, 30, 15], et un test test_max(retards) qui vérifie que max(retards) vaut 30.", "@pytest.fixture\ndef retards():\n    return [5, 30, 15]",
      IMP.rstrip("\n") + "\n" + VIDE, IMP + "@pytest.fixture\ndef retards():\n    return [5, 30, 15]\n\n\ndef test_max(retards):\n    assert max(retards) == 30\n",
      "Une fixture peut renvoyer n'importe quoi : une liste, un tableau, un fichier, une connexion.",
      ex(IMP + "@pytest.fixture\ndef retards():\n    return [5, 30, 15]\n\n\ndef test_max(retards):\n    assert max(retards) == 30\n", "Juste.",
         requis=[(r"@pytest\.fixture", "Écrire une fixture."), (r"def test_max\(retards\)", "test_max doit recevoir retards.")])),
    X("Reçois la fixture", "La fixture livraisons existe. Écrire test_tagnon(livraisons), qui vérifie que le retard moyen de Tagnon vaut 30.", "def test_tagnon(livraisons): …",
      HEAD + RM + "\n\n" + FIX + VIDE, HEAD + RM + "\n\n" + FIX + "\n\ndef test_tagnon(livraisons):\n    assert retard_moyen(livraisons, \"Tagnon\") == 30\n",
      "Le nom du paramètre suffit : pytest fait le lien.",
      ex(HEAD + RM + "\n\n" + FIX + "\n\ndef test_tagnon(livraisons):\n    assert retard_moyen(livraisons, \"Tagnon\") == 30\n", "Juste.", requis=[(r"\(livraisons\)", "Reçois la fixture livraisons.")], fonction="retard_moyen", mutants=M_RM[:1])),
    X("Attraper les bugs", "Avec la fixture livraisons, écrire les tests qui attrapent les deux versions cassées de retard_moyen : l'une fait la moyenne de toutes les villes, l'autre prend le maximum.",
      "Reims (5 et 15) : la moyenne vaut 10, le maximum 15, la moyenne générale 16,7.", HEAD + RM + "\n\n" + FIX + VIDE,
      HEAD + RM + "\n\n" + FIX + "\n\ndef test_reims(livraisons):\n    assert retard_moyen(livraisons, \"Reims\") == 10\n",
      "Un seul cas bien choisi dans la fixture (une ville avec deux valeurs différentes) attrape les deux bugs.",
      ex(HEAD + RM + "\n\n" + FIX + "\n\ndef test_reims(livraisons):\n    assert retard_moyen(livraisons, \"Reims\") == 10\n", "Bravo.", fonction="retard_moyen", mutants=M_RM)),
    X("Un test qui modifie", "test_ajout ajoute une ligne au tableau et vérifie qu'il a 4 lignes ; test_taille vérifie qu'il en a 3. Les deux reçoivent la fixture : les écrire et constate qu'ils passent tous les deux.",
      "livraisons.loc[3] = [\"Reims\", 0] puis assert len(livraisons) == 4", HEAD + FIX + VIDE,
      HEAD + FIX + "\n\ndef test_ajout(livraisons):\n    livraisons.loc[3] = [\"Reims\", 0]\n    assert len(livraisons) == 4\n\n\ndef test_taille(livraisons):\n    assert len(livraisons) == 3\n",
      "Chaque test reçoit un tableau neuf : l'ajout de test_ajout ne fuit pas dans test_taille. Des tests indépendants, c'est des tests fiables.",
      ex(HEAD + FIX + "\n\ndef test_ajout(livraisons):\n    livraisons.loc[3] = [\"Reims\", 0]\n    assert len(livraisons) == 4\n\n\ndef test_taille(livraisons):\n    assert len(livraisons) == 3\n", "Juste.", min_tests=2,
         requis=[(r"== 4", "test_ajout doit vérifier 4 lignes."), (r"== 3", "test_taille doit vérifier 3 lignes.")])),
    X("Fixture et parametrize", "Combiner les deux : un test paramétré sur la ville et le retard attendu (Reims 10, Tagnon 30), qui reçoit aussi la fixture livraisons.",
      '@pytest.mark.parametrize("ville, attendu", [("Reims", 10), ("Tagnon", 30)])\ndef test_retard(livraisons, ville, attendu):', HEAD + RM + "\n\n" + FIX + VIDE,
      HEAD + RM + "\n\n" + FIX + '\n\n@pytest.mark.parametrize("ville, attendu", [("Reims", 10), ("Tagnon", 30)])\ndef test_retard(livraisons, ville, attendu):\n    assert retard_moyen(livraisons, ville) == attendu\n',
      "Les paramètres et la fixture se mélangent sans problème : pytest reconnaît chacun par son nom.",
      ex(HEAD + RM + "\n\n" + FIX + '\n\n@pytest.mark.parametrize("ville, attendu", [("Reims", 10), ("Tagnon", 30)])\ndef test_retard(livraisons, ville, attendu):\n    assert retard_moyen(livraisons, ville) == attendu\n',
         "Bravo.", min_tests=2, requis=[(r"parametrize", "Utiliser parametrize.")], fonction="retard_moyen", mutants=M_RM)),
    X("Une fixture qui en utilise une autre", "Écrire une fixture reims(livraisons) qui renvoie seulement les lignes de Reims, et un test test_reims(reims) qui vérifie qu'elle a 2 lignes.",
      "@pytest.fixture\ndef reims(livraisons):\n    return livraisons[livraisons[\"ville\"] == \"Reims\"]", HEAD + FIX + VIDE,
      HEAD + FIX + "\n\n@pytest.fixture\ndef reims(livraisons):\n    return livraisons[livraisons[\"ville\"] == \"Reims\"]\n\n\ndef test_reims(reims):\n    assert len(reims) == 2\n",
      "Une fixture peut recevoir une autre fixture : on construit ses données de test étage par étage.",
      ex(HEAD + FIX + "\n\n@pytest.fixture\ndef reims(livraisons):\n    return livraisons[livraisons[\"ville\"] == \"Reims\"]\n\n\ndef test_reims(reims):\n    assert len(reims) == 2\n", "Juste.",
         requis=[(r"def reims\(livraisons\)", "La fixture reims doit recevoir livraisons."), (r"def test_\w+\(reims\)", "Le test doit recevoir reims.")])),
]

# ---------------------------------------------------------------- 923 : tmp_path
SAUVE = 'def sauver_retards(df, chemin):\n    df[df["retard"] > 10].to_csv(chemin, index=False)\n'
C923 = HEAD + SAUVE + "\n\n" + FIX + '''

def test_fichier_cree(livraisons, tmp_path):
    chemin = tmp_path / "retards.csv"
    sauver_retards(livraisons, chemin)
    assert chemin.exists()


def test_contenu(livraisons, tmp_path):
    chemin = tmp_path / "retards.csv"
    sauver_retards(livraisons, chemin)
    relu = pd.read_csv(chemin)
    assert list(relu["retard"]) == [30, 15]'''
M_SAUVE = [{"nom": "garde toutes les lignes", "code": 'def sauver_retards(df, chemin):\n    df.to_csv(chemin, index=False)\n'},
           {"nom": ">= 30 au lieu de > 10", "code": 'def sauver_retards(df, chemin):\n    df[df["retard"] >= 30].to_csv(chemin, index=False)\n'},
           {"nom": "écrit l'index en plus", "code": 'def sauver_retards(df, chemin):\n    df[df["retard"] > 10].to_csv(chemin)\n'}]
L923 = lecon(923, E3, 3, "Comment tester une fonction qui écrit un fichier ?", "tmp_path",
    "Un pipeline écrit des fichiers. Pour le tester, on ne veut pas salir le vrai dossier du projet. tmp_path est une fixture fournie par pytest : "
    "un dossier temporaire tout neuf, différent pour chaque test, effacé plus tard. On y écrit, on relit, on vérifie. "
    "tmp_path / \"retards.csv\" construit le chemin d'un fichier dans ce dossier.",
    "Lire et écrire un CSV avec pandas (Fondements), et la leçon sur les fixtures.",
    "La fixture tmp_path pour écrire des fichiers de test, et relire pour vérifier.",
    C923,
    EXP(C923, {"test_fichier_cree": E("Le test reçoit un dossier temporaire, y fait écrire le CSV, et vérifie que le fichier existe.",
                                      [("tmp_path", "un dossier vide, rien que pour ce test"), ("tmp_path / \"retards.csv\"", "le chemin d'un fichier dans ce dossier"), (".exists()", "le fichier est-il là ?")],
                                      "le test écrirait dans le vrai dossier du projet."),
               "test_contenu": E("On relit le fichier écrit et on vérifie son contenu : seuls les retards de plus de 10 minutes, 30 et 15.", [("pd.read_csv", "relire ce qui a été écrit")],
                                 "un fichier vide ou faux passerait le premier test.")}),
    [D("Deux tests utilisent tmp_path.", "Chacun écrit retards.csv.", "Se gênent-ils ?",
       [("Oui, le second écrase le premier", "Non."), ("Non : chaque test a son propre dossier", "Oui."), ("pytest refuse", "Non.")], 1),
     D("test_fichier_cree vérifie seulement que le fichier existe.", "La fonction écrit toutes les lignes, sans filtre.", "Le test réussit-il ?",
       [("Oui", "Oui, hélas : il faut aussi relire le contenu, comme test_contenu."), ("Non", "Non."), ("Il plante", "Non.")], 0),
     D("tmp_path / \"retards.csv\"", "Qu'est-ce que c'est ?", "Quoi ?",
       [("Une division", "Non : avec un chemin, / colle les morceaux."), ("Le chemin d'un fichier dans le dossier temporaire", "Oui."), ("Le fichier lui-même, déjà créé", "Non : seulement son chemin.")], 1)],
    C(C923, [(18, "tmp_path", "La fixture du dossier temporaire."), (21, "exists", "La méthode qui dit si le fichier est là."), (27, "read_csv", "Relire le CSV."), (28, "30, 15", "Les retards de plus de 10 minutes.")],
      "Compléter les tests du fichier.", "C'est juste : on écrit dans un dossier jetable, puis on relit."),
    [R("Ce test écrit dans le dossier du projet. Le faire écrire dans tmp_path.", HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_contenu(livraisons):\n    sauver_retards(livraisons, \"retards.csv\")\n    assert list(pd.read_csv(\"retards.csv\")[\"retard\"]) == [30, 15]\n",
       ex(HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_contenu(livraisons, tmp_path):\n    chemin = tmp_path / \"retards.csv\"\n    sauver_retards(livraisons, chemin)\n    assert list(pd.read_csv(chemin)[\"retard\"]) == [30, 15]\n",
          "Réparé : le projet reste propre.", requis=[(r"tmp_path", "Utiliser tmp_path.")], interdits=[(r"sauver_retards\(livraisons,\s*\"", "Le test écrit encore dans le dossier du projet.")])),
     R("Ce test ne vérifie que l'existence du fichier : la version qui garde toutes les lignes passerait. Relire le fichier et vérifier les retards.",
       HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_fichier(livraisons, tmp_path):\n    chemin = tmp_path / \"retards.csv\"\n    sauver_retards(livraisons, chemin)\n    assert chemin.exists()\n",
       ex(HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_fichier(livraisons, tmp_path):\n    chemin = tmp_path / \"retards.csv\"\n    sauver_retards(livraisons, chemin)\n    assert list(pd.read_csv(chemin)[\"retard\"]) == [30, 15]\n",
          "Réparé : le contenu est vérifié.", fonction="sauver_retards", mutants=M_SAUVE[:1]))],
    {"consigne": "Écrire les tests de sauver_retards (avec livraisons et tmp_path) qui attrapent ses trois versions cassées : elle garde toutes les lignes, elle filtre à 30 au lieu de 10, elle écrit l'index en plus (une colonne de trop).",
     "code": HEAD + SAUVE + "\n\n" + FIX + VIDE,
     "indices": ["Relire le fichier et comparer les retards : [30, 15].", "Vérifier aussi les colonnes : list(relu.columns) == [\"ville\", \"retard\"]."],
     "exercice": ex(HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_contenu(livraisons, tmp_path):\n    chemin = tmp_path / \"retards.csv\"\n    sauver_retards(livraisons, chemin)\n    relu = pd.read_csv(chemin)\n    assert list(relu[\"retard\"]) == [30, 15]\n    assert list(relu.columns) == [\"ville\", \"retard\"]\n",
                    "C'est juste : les lignes et les colonnes du fichier sont vérifiées.", fonction="sauver_retards", mutants=M_SAUVE, requis=[(r"tmp_path", "Utiliser tmp_path.")])},
    but={"phrase": "Vérifier que le fichier des retards est écrit, et qu'il contient les bonnes lignes.", "explication": "tmp_path donne un dossier jetable ; on y écrit, puis on relit.",
         "etapes": [{"ligne": ligne_test(C923, "test_fichier_cree"), "texte": "le fichier est écrit", "court": "exists"}, {"ligne": ligne_test(C923, "test_contenu"), "texte": "son contenu est juste", "court": "read_csv"}]})

LIRE = 'def lire_retards(chemin):\n    df = pd.read_csv(chemin)\n    return df.dropna(subset=["retard"])\n'
S923 = [
    X("Le fichier existe", "Écrire test_fichier(livraisons, tmp_path) : sauver_retards écrit retards.csv, et le fichier doit exister.", "chemin = tmp_path / \"retards.csv\" puis assert chemin.exists()",
      HEAD + SAUVE + "\n\n" + FIX + VIDE, HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_fichier(livraisons, tmp_path):\n    chemin = tmp_path / \"retards.csv\"\n    sauver_retards(livraisons, chemin)\n    assert chemin.exists()\n",
      "Le premier test d'une fonction qui écrit : le fichier est-il là ?",
      ex(HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_fichier(livraisons, tmp_path):\n    chemin = tmp_path / \"retards.csv\"\n    sauver_retards(livraisons, chemin)\n    assert chemin.exists()\n", "Juste.",
         requis=[(r"tmp_path", "Utiliser tmp_path."), (r"exists\(\)", "Vérifier que le fichier existe.")])),
    X("Préparer un fichier à lire", "lire_retards(chemin) lit un CSV et enlève les lignes sans retard. Écrire un test qui crée d'abord un CSV dans tmp_path (avec write_text), puis vérifie que lire_retards en garde 2 lignes.",
      "(tmp_path / \"x.csv\").write_text(\"ville,retard\\nReims,5\\nTagnon,\\nReims,15\\n\")", HEAD + LIRE + VIDE,
      HEAD + LIRE + '\n\ndef test_lire(tmp_path):\n    chemin = tmp_path / "x.csv"\n    chemin.write_text("ville,retard\\nReims,5\\nTagnon,\\nReims,15\\n")\n    assert len(lire_retards(chemin)) == 2\n',
      "Pour tester une fonction qui lit, on écrit soi-même un petit fichier dans tmp_path : on maîtrise exactement ce qu'il contient.",
      ex(HEAD + LIRE + '\n\ndef test_lire(tmp_path):\n    chemin = tmp_path / "x.csv"\n    chemin.write_text("ville,retard\\nReims,5\\nTagnon,\\nReims,15\\n")\n    assert len(lire_retards(chemin)) == 2\n', "Juste.",
         requis=[(r"write_text", "Écrire le fichier avec write_text.")], fonction="lire_retards",
         mutants=[{"nom": "garde les lignes vides", "code": 'def lire_retards(chemin):\n    return pd.read_csv(chemin)\n'}])),
    X("Relire le contenu", "Écrire un test qui attrape la version de sauver_retards qui garde toutes les lignes.", "Relire le fichier : il doit contenir 2 lignes.",
      HEAD + SAUVE + "\n\n" + FIX + VIDE, HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_lignes(livraisons, tmp_path):\n    chemin = tmp_path / \"r.csv\"\n    sauver_retards(livraisons, chemin)\n    assert len(pd.read_csv(chemin)) == 2\n",
      "Le contenu compte plus que l'existence.",
      ex(HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_lignes(livraisons, tmp_path):\n    chemin = tmp_path / \"r.csv\"\n    sauver_retards(livraisons, chemin)\n    assert len(pd.read_csv(chemin)) == 2\n", "Juste.", fonction="sauver_retards", mutants=M_SAUVE[:1])),
    X("Aller-retour", "Tester que ce qu'on écrit se relit à l'identique : sauver_retards puis lire_retards doivent redonner les villes [\"Tagnon\", \"Reims\"].",
      "list(lire_retards(chemin)[\"ville\"]) == [\"Tagnon\", \"Reims\"]", HEAD + SAUVE + "\n\n" + LIRE + "\n\n" + FIX + VIDE,
      HEAD + SAUVE + "\n\n" + LIRE + "\n\n" + FIX + "\n\ndef test_aller_retour(livraisons, tmp_path):\n    chemin = tmp_path / \"r.csv\"\n    sauver_retards(livraisons, chemin)\n    assert list(lire_retards(chemin)[\"ville\"]) == [\"Tagnon\", \"Reims\"]\n",
      "Le test aller-retour est un classique : écrire puis relire doit redonner les mêmes données.",
      ex(HEAD + SAUVE + "\n\n" + LIRE + "\n\n" + FIX + "\n\ndef test_aller_retour(livraisons, tmp_path):\n    chemin = tmp_path / \"r.csv\"\n    sauver_retards(livraisons, chemin)\n    assert list(lire_retards(chemin)[\"ville\"]) == [\"Tagnon\", \"Reims\"]\n",
         "Juste.", requis=[(r"^\s+assert .*lire_retards\(", "Relire avec lire_retards dans l'assert."), (r"^\s+sauver_retards\(", "Écrire avec sauver_retards.")])),
    X("Un dossier qui n'existe pas", "sauver_rapport(df, dossier) doit créer le dossier s'il n'existe pas, puis y écrire rapport.csv. Le test est écrit : compléter la fonction.",
      "dossier.mkdir(parents=True, exist_ok=True)",
      HEAD + 'def sauver_rapport(df, dossier):\n    df.to_csv(dossier / "rapport.csv", index=False)\n\n\n' + FIX + '\n\ndef test_dossier_cree(livraisons, tmp_path):\n    dossier = tmp_path / "sorties" / "jour"\n    sauver_rapport(livraisons, dossier)\n    assert (dossier / "rapport.csv").exists()\n',
      HEAD + 'def sauver_rapport(df, dossier):\n    dossier.mkdir(parents=True, exist_ok=True)\n    df.to_csv(dossier / "rapport.csv", index=False)\n\n\n' + FIX + '\n\ndef test_dossier_cree(livraisons, tmp_path):\n    dossier = tmp_path / "sorties" / "jour"\n    sauver_rapport(livraisons, dossier)\n    assert (dossier / "rapport.csv").exists()\n',
      "tmp_path permet de tester aussi ce genre de cas : un dossier absent, sans risquer de toucher au vrai projet.",
      ex(HEAD + 'def sauver_rapport(df, dossier):\n    dossier.mkdir(parents=True, exist_ok=True)\n    df.to_csv(dossier / "rapport.csv", index=False)\n\n\n' + FIX + '\n\ndef test_dossier_cree(livraisons, tmp_path):\n    dossier = tmp_path / "sorties" / "jour"\n    sauver_rapport(livraisons, dossier)\n    assert (dossier / "rapport.csv").exists()\n',
         "Juste.", caches='def test_cache(livraisons, tmp_path):\n    d = tmp_path / "a"\n    sauver_rapport(livraisons, d)\n    sauver_rapport(livraisons, d)\n    assert (d / "rapport.csv").exists()\n')),
    X("Tous les bugs du fichier", "Attraper les trois versions cassées de sauver_retards : toutes les lignes, filtre à 30, index en plus.", "Vérifier les retards relus et les colonnes.",
      HEAD + SAUVE + "\n\n" + FIX + VIDE,
      HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_fichier(livraisons, tmp_path):\n    chemin = tmp_path / \"r.csv\"\n    sauver_retards(livraisons, chemin)\n    relu = pd.read_csv(chemin)\n    assert list(relu[\"retard\"]) == [30, 15]\n    assert list(relu.columns) == [\"ville\", \"retard\"]\n",
      "Un fichier se vérifie comme un tableau : ses lignes et ses colonnes.",
      ex(HEAD + SAUVE + "\n\n" + FIX + "\n\ndef test_fichier(livraisons, tmp_path):\n    chemin = tmp_path / \"r.csv\"\n    sauver_retards(livraisons, chemin)\n    relu = pd.read_csv(chemin)\n    assert list(relu[\"retard\"]) == [30, 15]\n    assert list(relu.columns) == [\"ville\", \"retard\"]\n",
         "Bravo.", fonction="sauver_retards", mutants=M_SAUVE)),
]

# ---------------------------------------------------------------- 931 : fonction pandas
NET = '''def nettoyer(df):
    df = df.dropna(subset=["poids"])
    df = df[df["poids"] > 0]
    df["ville"] = df["ville"].str.strip().str.title()
    return df.reset_index(drop=True)
'''
SALE = '''@pytest.fixture
def brut():
    return pd.DataFrame({
        "ville": [" reims", "TAGNON ", "Reims", "reims"],
        "poids": [10.0, None, -3.0, 25.0],
    })
'''
C931 = HEAD + NET + "\n\n" + SALE + '''

def test_lignes_gardees(brut):
    assert len(nettoyer(brut)) == 2


def test_villes_propres(brut):
    assert list(nettoyer(brut)["ville"]) == ["Reims", "Reims"]


def test_brut_intact(brut):
    nettoyer(brut)
    assert len(brut) == 4'''
M_NET = [{"nom": "garde les poids négatifs", "code": NET.replace('    df = df[df["poids"] > 0]\n', "")},
         {"nom": "ne nettoie pas les espaces", "code": NET.replace(".str.strip().str.title()", ".str.title()")},
         {"nom": "garde les poids manquants", "code": NET.replace('    df = df.dropna(subset=["poids"])\n    df = df[df["poids"] > 0]\n', '    df = df[~(df["poids"] <= 0)]\n')}]
L931 = lecon(931, E4, 1, "Comment tester une fonction de nettoyage pandas ?", "Tester un DataFrame : lignes, colonnes, valeurs",
    "Une fonction de nettoyage reçoit un tableau sale et rend un tableau propre. Pour la tester, on fabrique dans une fixture un petit tableau sale avec tous les défauts qu'on connaît "
    "(valeur manquante, poids négatif, espaces, majuscules), puis on vérifie le résultat : combien de lignes restent, et ce que contiennent les colonnes. "
    "On vérifie aussi que le tableau d'origine n'a pas été abîmé.",
    "La qualité des données (Ingénierie de données) et les fixtures.",
    "Tester une fonction pandas : nombre de lignes, valeurs d'une colonne avec list(...), et tableau d'origine intact.",
    C931,
    EXP(C931, {"test_lignes_gardees": E("Sur 4 lignes sales, il en reste 2 : le poids manquant et le poids négatif sont partis.", [("len(...)", "le nombre de lignes restantes")], "un filtre oublié passerait."),
               "test_villes_propres": E("Les villes sont nettoyées : sans espaces, avec une majuscule.", [("list(df[\"ville\"])", "transformer la colonne en liste pour la comparer")], "« reims » et « Reims » compteraient comme deux villes."),
               "test_brut_intact": E("Le tableau d'origine a toujours ses 4 lignes : nettoyer travaille sur une copie.", [], "une fonction qui abîme ses données d'entrée passerait.")}),
    [D("Le tableau brut a un poids manquant et un poids négatif.", "len(nettoyer(brut))", "Combien de lignes ?",
       [("4", "Non."), ("2", "Oui : 4 - 2."), ("3", "Non : les deux lignes sont enlevées.")], 1),
     D("On compare deux colonnes avec df[\"ville\"] == [\"Reims\", \"Reims\"].", "dans un assert", "Que se passe-t-il ?",
       [("Ça marche", "Non : ça donne une colonne de True/False, pas un seul booléen."), ("Il vaut mieux comparer list(df[\"ville\"])", "Oui : une liste se compare d'un coup."), ("Ça plante toujours", "Pas toujours, mais c'est piégeux.")], 1),
     D("La fixture ne contient aucun poids négatif.", "Une version cassée oublie le filtre > 0.", "Le test l'attrape-t-il ?",
       [("Oui", "Non : sans poids négatif dans les données, le bug ne se voit pas."), ("Non", "Oui : la fixture doit contenir chaque défaut."), ("Ça dépend", "Non.")], 1)],
    C(C931, [(15, "None", "Le poids manquant."), (21, "len", "Le nombre de lignes."), (25, "list", "Transformer la colonne en liste."), (30, "4", "Le tableau brut garde ses 4 lignes.")],
      "Compléter les tests du nettoyage.", "C'est juste : chaque défaut connu est dans la fixture, et vérifié."),
    [R("Cette fixture n'a aucun défaut : le test ne prouve rien. Ajouter un poids manquant (None) pour attraper la version qui le garde.",
       HEAD + NET + '\n\n@pytest.fixture\ndef brut():\n    return pd.DataFrame({"ville": ["Reims", "Tagnon"], "poids": [10.0, 20.0]})\n\n\ndef test_lignes(brut):\n    assert len(nettoyer(brut)) == 2\n',
       ex(HEAD + NET + '\n\n@pytest.fixture\ndef brut():\n    return pd.DataFrame({"ville": ["Reims", "Tagnon", "Reims"], "poids": [10.0, 20.0, None]})\n\n\ndef test_lignes(brut):\n    assert len(nettoyer(brut)) == 2\n',
          "Réparé : la fixture contient le défaut, le test le vérifie.", fonction="nettoyer", mutants=M_NET[2:])),
     R("La fonction garde les poids négatifs. La réparer (les tests sont justes).", HEAD + M_NET[0]["code"] + "\n\n" + SALE + "\n\ndef test_lignes_gardees(brut):\n    assert len(nettoyer(brut)) == 2\n",
       ex(HEAD + NET + "\n\n" + SALE + "\n\ndef test_lignes_gardees(brut):\n    assert len(nettoyer(brut)) == 2\n", "Réparé.",
          caches='def test_cache():\n    d = pd.DataFrame({"ville": ["a", "b"], "poids": [0.0, 5.0]})\n    assert list(nettoyer(d)["poids"]) == [5.0]\n'))],
    {"consigne": "Écrire les tests de nettoyer, avec la fixture brut, qui attrapent ses trois versions cassées : elle garde les poids négatifs, elle garde les poids manquants, elle ne retire pas les espaces des villes, elle ajoute une colonne index en trop (au moins 3 tests).",
     "code": HEAD + NET + "\n\n" + SALE + VIDE,
     "indices": ["Le nombre de lignes attrape les deux premières.", "La liste des villes attrape la troisième : [\"Reims\", \"Reims\"].", "La liste des colonnes attrape la dernière : [\"ville\", \"poids\"]."],
     "exercice": ex(HEAD + NET + "\n\n" + SALE + "\n\ndef test_lignes(brut):\n    assert len(nettoyer(brut)) == 2\n\n\ndef test_villes(brut):\n    assert list(nettoyer(brut)[\"ville\"]) == [\"Reims\", \"Reims\"]\n\n\ndef test_colonnes(brut):\n    assert list(nettoyer(brut).columns) == [\"ville\", \"poids\"]\n",
                    "C'est juste : chaque bug du nettoyage est attrapé.", fonction="nettoyer", min_tests=3,
                    mutants=M_NET + [{"nom": "garde l'ancien index en colonne", "code": NET.replace("reset_index(drop=True)", "reset_index()")}])},
    but={"phrase": "Vérifier qu'un tableau de livraisons sale ressort propre, sans abîmer l'original.", "explication": "On met chaque défaut connu dans une fixture, puis on vérifie lignes et valeurs.",
         "etapes": [{"ligne": ligne_test(C931, "test_lignes_gardees"), "texte": "les bonnes lignes restent", "court": "lignes"},
                    {"ligne": ligne_test(C931, "test_villes_propres"), "texte": "les villes sont propres", "court": "villes"},
                    {"ligne": ligne_test(C931, "test_brut_intact"), "texte": "l'original est intact", "court": "intact"}]})

PARV = 'def retard_par_ville(df):\n    return df.groupby("ville")["retard"].mean().round(1).to_dict()\n'
S931 = [
    X("Le nombre de lignes", "Écrire test_lignes(brut) : nettoyer(brut) garde 2 lignes.", "assert len(nettoyer(brut)) == 2", HEAD + NET + "\n\n" + SALE + VIDE,
      HEAD + NET + "\n\n" + SALE + "\n\ndef test_lignes(brut):\n    assert len(nettoyer(brut)) == 2\n", "Le nombre de lignes est le premier contrôle d'un nettoyage.",
      ex(HEAD + NET + "\n\n" + SALE + "\n\ndef test_lignes(brut):\n    assert len(nettoyer(brut)) == 2\n", "Juste.", fonction="nettoyer", mutants=M_NET[:1])),
    X("Les villes propres", "Écrire test_villes(brut), qui attrape la version qui ne retire pas les espaces.", "list(nettoyer(brut)[\"ville\"]) == [\"Reims\", \"Reims\"]",
      HEAD + NET + "\n\n" + SALE + VIDE, HEAD + NET + "\n\n" + SALE + "\n\ndef test_villes(brut):\n    assert list(nettoyer(brut)[\"ville\"]) == [\"Reims\", \"Reims\"]\n",
      "list(...) transforme la colonne en liste Python, qu'on compare d'un coup.",
      ex(HEAD + NET + "\n\n" + SALE + "\n\ndef test_villes(brut):\n    assert list(nettoyer(brut)[\"ville\"]) == [\"Reims\", \"Reims\"]\n", "Juste.", fonction="nettoyer", mutants=M_NET[1:2])),
    X("Les colonnes", "Écrire test_colonnes(brut) : le tableau nettoyé a exactement les colonnes ville et poids, dans cet ordre.", "list(nettoyer(brut).columns) == [\"ville\", \"poids\"]",
      HEAD + NET + "\n\n" + SALE + VIDE, HEAD + NET + "\n\n" + SALE + "\n\ndef test_colonnes(brut):\n    assert list(nettoyer(brut).columns) == [\"ville\", \"poids\"]\n",
      "Une colonne en trop ou renommée casse l'étape suivante du pipeline : on la vérifie.",
      ex(HEAD + NET + "\n\n" + SALE + "\n\ndef test_colonnes(brut):\n    assert list(nettoyer(brut).columns) == [\"ville\", \"poids\"]\n", "Juste.", fonction="nettoyer",
         mutants=[{"nom": "garde l'ancien index en colonne", "code": NET.replace("reset_index(drop=True)", "reset_index()")}])),
    X("Un regroupement", "retard_par_ville(df) renvoie un dictionnaire ville → retard moyen arrondi. Écrire une fixture et un test : Reims (10, 20) et Tagnon (30) donnent {\"Reims\": 15.0, \"Tagnon\": 30.0}.",
      "Comparer le dictionnaire d'un coup.", HEAD + PARV + VIDE,
      HEAD + PARV + '\n\n@pytest.fixture\ndef livraisons():\n    return pd.DataFrame({"ville": ["Reims", "Tagnon", "Reims"], "retard": [10, 30, 20]})\n\n\ndef test_par_ville(livraisons):\n    assert retard_par_ville(livraisons) == {"Reims": 15.0, "Tagnon": 30.0}\n',
      "Transformer un résultat pandas en dictionnaire ou en liste rend la comparaison simple et lisible.",
      ex(HEAD + PARV + '\n\n@pytest.fixture\ndef livraisons():\n    return pd.DataFrame({"ville": ["Reims", "Tagnon", "Reims"], "retard": [10, 30, 20]})\n\n\ndef test_par_ville(livraisons):\n    assert retard_par_ville(livraisons) == {"Reims": 15.0, "Tagnon": 30.0}\n',
         "Juste.", fonction="retard_par_ville", mutants=[{"nom": "prend le maximum", "code": 'def retard_par_ville(df):\n    return df.groupby("ville")["retard"].max().round(1).to_dict()\n'}])),
    X("L'original intact", "Cette version de nettoyer modifie le tableau qu'on lui donne (inplace). Le test test_brut_intact est écrit : réparer la fonction pour qu'elle travaille sur une copie.",
      "Remplacer les opérations inplace par des affectations : df = df.dropna(...).",
      HEAD + 'def nettoyer(df):\n    df.dropna(subset=["poids"], inplace=True)\n    return df.reset_index(drop=True)\n\n\n' + SALE + "\n\ndef test_brut_intact(brut):\n    nettoyer(brut)\n    assert len(brut) == 4\n",
      HEAD + 'def nettoyer(df):\n    df = df.dropna(subset=["poids"])\n    return df.reset_index(drop=True)\n\n\n' + SALE + "\n\ndef test_brut_intact(brut):\n    nettoyer(brut)\n    assert len(brut) == 4\n",
      "Une fonction qui abîme ses données d'entrée crée des bugs très difficiles à trouver plus loin dans le pipeline.",
      ex(HEAD + 'def nettoyer(df):\n    df = df.dropna(subset=["poids"])\n    return df.reset_index(drop=True)\n\n\n' + SALE + "\n\ndef test_brut_intact(brut):\n    nettoyer(brut)\n    assert len(brut) == 4\n",
         "Juste.", interdits=[(r"inplace\s*=\s*True", "Il reste un inplace=True.")], caches="def test_cache(brut):\n    assert len(nettoyer(brut)) == 3\n")),
    X("Tous les bugs du nettoyage", "Attraper les trois versions cassées de nettoyer avec la fixture brut.", "Les lignes et les villes.", HEAD + NET + "\n\n" + SALE + VIDE,
      HEAD + NET + "\n\n" + SALE + "\n\ndef test_lignes(brut):\n    assert len(nettoyer(brut)) == 2\n\n\ndef test_villes(brut):\n    assert list(nettoyer(brut)[\"ville\"]) == [\"Reims\", \"Reims\"]\n",
      "Une fixture riche en défauts plus deux contrôles simples : le nettoyage est protégé.",
      ex(HEAD + NET + "\n\n" + SALE + "\n\ndef test_lignes(brut):\n    assert len(nettoyer(brut)) == 2\n\n\ndef test_villes(brut):\n    assert list(nettoyer(brut)[\"ville\"]) == [\"Reims\", \"Reims\"]\n",
         "Bravo.", fonction="nettoyer", mutants=M_NET, min_tests=2)),
]

# ---------------------------------------------------------------- 932 : API
API = '''from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()
TARIFS = {"Reims": 5, "Tagnon": 8}


@app.get("/tarif/{ville}")
def tarif(ville: str):
    if ville not in TARIFS:
        raise HTTPException(status_code=404, detail="ville inconnue")
    return {"ville": ville, "prix": TARIFS[ville]}


client = TestClient(app)
'''
C932 = API + '''

def test_ville_connue():
    reponse = client.get("/tarif/Reims")
    assert reponse.status_code == 200
    assert reponse.json() == {"ville": "Reims", "prix": 5}


def test_ville_inconnue():
    reponse = client.get("/tarif/Paris")
    assert reponse.status_code == 404'''
M_API = [{"nom": "renvoie 200 et un prix 0 pour une ville inconnue", "code": '@app.get("/tarif/{ville}")\ndef tarif(ville: str):\n    return {"ville": ville, "prix": TARIFS.get(ville, 0)}\n'},
         {"nom": "renvoie le prix de Reims partout", "code": '@app.get("/tarif/{ville}")\ndef tarif(ville: str):\n    if ville not in TARIFS:\n        raise HTTPException(status_code=404, detail="ville inconnue")\n    return {"ville": ville, "prix": 5}\n'},
         {"nom": "oublie la ville dans la réponse", "code": '@app.get("/tarif/{ville}")\ndef tarif(ville: str):\n    if ville not in TARIFS:\n        raise HTTPException(status_code=404, detail="ville inconnue")\n    return {"prix": TARIFS[ville]}\n'}]
L932 = lecon(932, E4, 2, "Comment tester une API FastAPI ?", "TestClient, status_code, json()",
    "Une API se teste sans la lancer : TestClient de FastAPI fait semblant d'être un navigateur et envoie les requêtes directement à l'application. "
    "On vérifie deux choses : le code de statut (200 si tout va bien, 404 si la ressource n'existe pas…) et le contenu JSON de la réponse. "
    "Ces tests tournent en une fraction de seconde, et c'est eux qui protègent l'API quand on la modifie.",
    "Le FastAPI de « Construire une API » et les leçons précédentes.",
    "TestClient(app), client.get(...), reponse.status_code et reponse.json().",
    C932,
    EXP(C932, {"test_ville_connue": E("Le client demande le tarif de Reims : statut 200, et le JSON attendu.",
                                      [("client.get(\"/tarif/Reims\")", "envoie la requête, sans serveur"), ("status_code", "200 : tout va bien"), (".json()", "le contenu de la réponse, en dictionnaire")],
                                      "l'API pourrait renvoyer n'importe quoi."),
               "test_ville_inconnue": E("Une ville inconnue doit donner 404, pas un prix inventé.", [("404", "« introuvable »")], "un prix de 0 € pour Paris passerait.")}),
    [D("client.get(\"/tarif/Reims\")", "Faut-il lancer uvicorn avant ?", "Qu'en pense-t-on ?",
       [("Oui", "Non."), ("Non : TestClient parle directement à l'application", "Oui."), ("Seulement sous Windows", "Non.")], 1),
     D("reponse.json()", "Que renvoie-t-il ?", "Quoi ?",
       [("Un texte", "Non : le texte serait reponse.text."), ("Un dictionnaire Python", "Oui : {\"ville\": \"Reims\", \"prix\": 5}."), ("Le code 200", "Non.")], 1),
     D("On ne vérifie que status_code == 200.", "L'API renvoie le mauvais prix.", "Le test le voit-il ?",
       [("Oui", "Non."), ("Non : il faut aussi vérifier le JSON", "Oui."), ("Il plante", "Non.")], 1)],
    C(C932, [(15, "TestClient", "Le client de test de FastAPI."), (19, "get", "La méthode HTTP de la route."), (20, "200", "Le code « tout va bien »."), (26, "404", "Le code « introuvable ».")],
      "Compléter les tests de l'API.", "C'est juste : statut et contenu sont vérifiés."),
    [R("Ce test vérifie seulement le statut : la version qui renvoie le prix de Reims partout passerait. Vérifier aussi le prix de Tagnon.",
       API + "\n\ndef test_tagnon():\n    reponse = client.get(\"/tarif/Tagnon\")\n    assert reponse.status_code == 200\n",
       ex(API + "\n\ndef test_tagnon():\n    reponse = client.get(\"/tarif/Tagnon\")\n    assert reponse.status_code == 200\n    assert reponse.json()[\"prix\"] == 8\n", "Réparé : le contenu est vérifié.",
          fonction="tarif", mutants=M_API[1:2])),
     R("L'API renvoie un prix de 0 pour une ville inconnue au lieu d'une erreur 404. Réparer la route (le test est juste).",
       API.replace('    if ville not in TARIFS:\n        raise HTTPException(status_code=404, detail="ville inconnue")\n    return {"ville": ville, "prix": TARIFS[ville]}', '    return {"ville": ville, "prix": TARIFS.get(ville, 0)}')
       + "\n\ndef test_ville_inconnue():\n    assert client.get(\"/tarif/Paris\").status_code == 404\n",
       ex(API + "\n\ndef test_ville_inconnue():\n    assert client.get(\"/tarif/Paris\").status_code == 404\n", "Réparé : une ville inconnue donne 404.",
          caches='def test_cache():\n    assert client.get("/tarif/Lyon").status_code == 404\n    assert client.get("/tarif/Tagnon").json()["prix"] == 8\n'))],
    {"consigne": "Écrire les tests de l'API qui attrapent ses trois versions cassées : elle donne un prix de 0 aux villes inconnues, elle renvoie le prix de Reims partout, elle oublie la ville dans la réponse.",
     "code": API + VIDE,
     "indices": ["Une ville inconnue doit donner 404.", "Vérifier le JSON complet de Tagnon : {\"ville\": \"Tagnon\", \"prix\": 8}."],
     "exercice": ex(API + "\n\ndef test_inconnue():\n    assert client.get(\"/tarif/Paris\").status_code == 404\n\n\ndef test_tagnon():\n    reponse = client.get(\"/tarif/Tagnon\")\n    assert reponse.json() == {\"ville\": \"Tagnon\", \"prix\": 8}\n",
                    "C'est juste : l'API est protégée.", fonction="tarif", mutants=M_API, min_tests=2)},
    but={"phrase": "Vérifier que l'API de tarifs répond juste, et refuse les villes inconnues.", "explication": "TestClient envoie les requêtes ; on vérifie le statut et le JSON.",
         "etapes": [{"ligne": ligne_test(C932, "test_ville_connue"), "texte": "une ville connue", "court": "200"}, {"ligne": ligne_test(C932, "test_ville_inconnue"), "texte": "une ville inconnue", "court": "404"}]})

API_POST = '''from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()


class Colis(BaseModel):
    poids: float


@app.post("/prix")
def prix(colis: Colis):
    return {"prix": round(5 + 0.1 * colis.poids, 2)}


client = TestClient(app)
'''
S932 = [
    X("Le statut", "Écrire test_reims : la requête GET /tarif/Reims renvoie le statut 200.", "assert client.get(\"/tarif/Reims\").status_code == 200", API + VIDE,
      API + "\n\ndef test_reims():\n    assert client.get(\"/tarif/Reims\").status_code == 200\n", "Le statut est la première chose à vérifier.",
      ex(API + "\n\ndef test_reims():\n    assert client.get(\"/tarif/Reims\").status_code == 200\n", "Juste.", requis=[(r"\.status_code", "Vérifier le statut.")])),
    X("Le contenu", "Écrire test_tagnon : le JSON de GET /tarif/Tagnon vaut {\"ville\": \"Tagnon\", \"prix\": 8}.", "assert client.get(…).json() == {…}", API + VIDE,
      API + "\n\ndef test_tagnon():\n    assert client.get(\"/tarif/Tagnon\").json() == {\"ville\": \"Tagnon\", \"prix\": 8}\n", "Comparer le JSON entier attrape aussi un champ manquant.",
      ex(API + "\n\ndef test_tagnon():\n    assert client.get(\"/tarif/Tagnon\").json() == {\"ville\": \"Tagnon\", \"prix\": 8}\n", "Juste.", fonction="tarif", mutants=M_API[1:])),
    X("L'erreur 404", "Écrire test_inconnue : une ville inconnue donne 404, et le détail de l'erreur vaut « ville inconnue ».", "reponse.json()[\"detail\"] == \"ville inconnue\"", API + VIDE,
      API + "\n\ndef test_inconnue():\n    reponse = client.get(\"/tarif/Lille\")\n    assert reponse.status_code == 404\n    assert reponse.json()[\"detail\"] == \"ville inconnue\"\n",
      "Les erreurs d'une API se testent comme les bons cas : statut et message.",
      ex(API + "\n\ndef test_inconnue():\n    reponse = client.get(\"/tarif/Lille\")\n    assert reponse.status_code == 404\n    assert reponse.json()[\"detail\"] == \"ville inconnue\"\n", "Juste.",
         requis=[(r"detail", "Vérifier le détail de l'erreur.")], fonction="tarif", mutants=M_API[:1])),
    X("Tester un POST", "L'API calcule un prix avec POST /prix et un JSON {\"poids\": 10}. Écrire test_prix : la réponse vaut {\"prix\": 6.0}.", "client.post(\"/prix\", json={\"poids\": 10})",
      API_POST + VIDE, API_POST + "\n\ndef test_prix():\n    reponse = client.post(\"/prix\", json={\"poids\": 10})\n    assert reponse.json() == {\"prix\": 6.0}\n",
      "json= envoie le corps de la requête, comme le ferait une application cliente.",
      ex(API_POST + "\n\ndef test_prix():\n    reponse = client.post(\"/prix\", json={\"poids\": 10})\n    assert reponse.json() == {\"prix\": 6.0}\n", "Juste.", requis=[(r"client\.post", "Envoyer un POST.")], fonction="prix",
         mutants=[{"nom": "oublie la base de 5 €", "code": '@app.post("/prix")\ndef prix(colis: Colis):\n    return {"prix": round(0.1 * colis.poids, 2)}\n'}])),
    X("Une donnée invalide", "Si on envoie un poids qui n'est pas un nombre, FastAPI refuse avec le statut 422. Écrire test_poids_invalide.", "client.post(\"/prix\", json={\"poids\": \"lourd\"}).status_code == 422",
      API_POST + VIDE, API_POST + "\n\ndef test_poids_invalide():\n    assert client.post(\"/prix\", json={\"poids\": \"lourd\"}).status_code == 422\n",
      "422 veut dire « la demande est illisible » : pydantic a refusé la donnée avant même la fonction.",
      ex(API_POST + "\n\ndef test_poids_invalide():\n    assert client.post(\"/prix\", json={\"poids\": \"lourd\"}).status_code == 422\n", "Juste.", requis=[(r"422", "Vérifier le statut 422.")])),
    X("Toute l'API", "Tester l'API de tarifs avec un test paramétré sur (ville, statut) : Reims 200, Tagnon 200, Paris 404. Il doit attraper la version qui donne un prix aux villes inconnues.",
      '@pytest.mark.parametrize("ville, statut", [("Reims", 200), ("Tagnon", 200), ("Paris", 404)])', "import pytest\n" + API + VIDE,
      "import pytest\n" + API + '\n\n@pytest.mark.parametrize("ville, statut", [("Reims", 200), ("Tagnon", 200), ("Paris", 404)])\ndef test_statut(ville, statut):\n    assert client.get(f"/tarif/{ville}").status_code == statut\n',
      "Tout ce qu'on a appris se combine : parametrize marche aussi pour les routes d'une API.",
      ex("import pytest\n" + API + '\n\n@pytest.mark.parametrize("ville, statut", [("Reims", 200), ("Tagnon", 200), ("Paris", 404)])\ndef test_statut(ville, statut):\n    assert client.get(f"/tarif/{ville}").status_code == statut\n',
         "Bravo.", min_tests=3, requis=[(r"parametrize", "Utiliser parametrize.")], fonction="tarif", mutants=M_API[:1])),
]

# ---------------------------------------------------------------- 933 : mini-projet
ETL = '''def extraire(chemin):
    return pd.read_csv(chemin)


def transformer(df):
    df = df.dropna(subset=["retard"])
    df = df[df["retard"] >= 0]
    return df.groupby("ville", as_index=False)["retard"].mean()


def charger(df, chemin):
    df.to_csv(chemin, index=False)


def pipeline(entree, sortie):
    charger(transformer(extraire(entree)), sortie)
'''
FIX_ETL = '''@pytest.fixture
def fichier_brut(tmp_path):
    chemin = tmp_path / "brut.csv"
    chemin.write_text("ville,retard\\nReims,10\\nTagnon,\\nReims,20\\nTagnon,-5\\nTagnon,30\\n")
    return chemin
'''
C933 = HEAD + ETL + "\n\n" + FIX_ETL + '''

def test_transformer(fichier_brut):
    resultat = transformer(extraire(fichier_brut))
    assert resultat.to_dict("records") == [
        {"ville": "Reims", "retard": 15.0},
        {"ville": "Tagnon", "retard": 30.0},
    ]


def test_pipeline_complet(fichier_brut, tmp_path):
    sortie = tmp_path / "rapport.csv"
    pipeline(fichier_brut, sortie)
    assert pd.read_csv(sortie)["retard"].tolist() == [15.0, 30.0]'''
TR = 'def transformer(df):\n    df = df.dropna(subset=["retard"])\n    df = df[df["retard"] >= 0]\n    return df.groupby("ville", as_index=False)["retard"].mean()\n'
M_TR = [{"nom": "garde les retards négatifs", "code": 'def transformer(df):\n    df = df.dropna(subset=["retard"])\n    return df.groupby("ville", as_index=False)["retard"].mean()\n'},
        {"nom": "somme au lieu de moyenne", "code": TR.replace(".mean()", ".sum()")},
        {"nom": "remplace les manquants par 0", "code": TR.replace('df = df.dropna(subset=["retard"])', 'df = df.fillna({"retard": 0})')}]
L933 = lecon(933, E4, 3, "Mini-projet : tester un pipeline de bout en bout", "fixture + tmp_path + tests d'étape et de bout en bout",
    "Voici un petit pipeline ETL de livraisons : extraire lit un CSV, transformer enlève les retards manquants ou négatifs et fait la moyenne par ville, charger écrit le rapport. "
    "On le teste à deux niveaux : un test par étape (ici transformer, la plus risquée) et un test de bout en bout qui lance tout le pipeline sur un petit fichier et relit le rapport. "
    "La fixture fichier_brut écrit dans tmp_path un CSV qui contient tous les pièges : un manquant, un négatif.",
    "Les pipelines ETL (Ingénierie de données) et toutes les leçons pytest.",
    "Combiner fixtures, tmp_path et vérifications pandas pour tester un pipeline par étape et de bout en bout.",
    C933,
    EXP(C933, {"test_transformer": E("Le test d'étape : depuis le fichier piégé, transformer donne Reims 15 et Tagnon 30 (le manquant et le -5 sont ignorés).",
                                     [("fichier_brut(tmp_path)", "une fixture peut utiliser tmp_path"), ("to_dict(\"records\")", "le tableau en liste de dictionnaires, facile à comparer")],
                                     "un bug de transformation ne se verrait qu'à la fin, sans savoir où."),
               "test_pipeline_complet": E("Le test de bout en bout : tout le pipeline tourne, et le rapport relu contient les bons retards.", [("pipeline(...)", "les trois étapes à la suite")],
                                          "on ne saurait pas si les étapes s'enchaînent bien.")}),
    [D("Le fichier brut contient Tagnon : manquant, -5 et 30.", "transformer", "Que vaut le retard moyen de Tagnon ?",
       [("8.33", "Non : ce serait (0 - 5 + 30) / 3."), ("30", "Oui : seul 30 reste."), ("12.5", "Non : -5 est enlevé.")], 1),
     D("Le test de bout en bout échoue.", "Le test de transformer réussit.", "Où chercher le bug ?",
       [("Dans transformer", "Peu probable : son test réussit."), ("Dans extraire, charger ou leur enchaînement", "Oui : c'est l'intérêt des tests par étape."), ("Nulle part", "Non.")], 1),
     D("La fixture fichier_brut reçoit tmp_path.", "test_pipeline_complet reçoit aussi tmp_path.", "Est-ce le même dossier ?",
       [("Oui : dans un même test, tmp_path est le même partout", "Oui : brut.csv et rapport.csv sont côte à côte."), ("Non, deux dossiers différents", "Non."), ("pytest refuse", "Non.")], 0)],
    C(C933, [(23, "tmp_path", "La fixture du dossier temporaire."), (31, "records", "Le format liste de dictionnaires."), (32, "15.0", "La moyenne de Reims : (10 + 20) / 2."), (40, "read_csv", "Relire le rapport.")],
      "Compléter les tests du pipeline.", "C'est juste : chaque étape et le tout sont vérifiés."),
    [R("La fixture n'a aucun piège : le test ne voit pas le bug des retards négatifs. Ajouter la ligne Tagnon,-5 au fichier.",
       HEAD + ETL + '\n\n@pytest.fixture\ndef fichier_brut(tmp_path):\n    chemin = tmp_path / "brut.csv"\n    chemin.write_text("ville,retard\\nReims,10\\nReims,20\\nTagnon,30\\n")\n    return chemin\n\n\ndef test_transformer(fichier_brut):\n    assert transformer(extraire(fichier_brut))["retard"].tolist() == [15.0, 30.0]\n',
       ex(HEAD + ETL + '\n\n@pytest.fixture\ndef fichier_brut(tmp_path):\n    chemin = tmp_path / "brut.csv"\n    chemin.write_text("ville,retard\\nReims,10\\nReims,20\\nTagnon,-5\\nTagnon,30\\n")\n    return chemin\n\n\ndef test_transformer(fichier_brut):\n    assert transformer(extraire(fichier_brut))["retard"].tolist() == [15.0, 30.0]\n',
          "Réparé : le piège est dans les données, le bug est attrapé.", fonction="transformer", mutants=M_TR[:1])),
     R("transformer remplace les retards manquants par 0 au lieu de les enlever. La réparer (le test est juste).",
       HEAD + ETL.replace('df = df.dropna(subset=["retard"])', 'df = df.fillna({"retard": 0})') + "\n\n" + FIX_ETL + "\n\ndef test_transformer(fichier_brut):\n    assert transformer(extraire(fichier_brut))[\"retard\"].tolist() == [15.0, 30.0]\n",
       ex(HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_transformer(fichier_brut):\n    assert transformer(extraire(fichier_brut))[\"retard\"].tolist() == [15.0, 30.0]\n", "Réparé : les manquants sont enlevés.",
          caches='def test_cache():\n    d = pd.DataFrame({"ville": ["A", "A"], "retard": [None, 4]})\n    assert transformer(d)["retard"].tolist() == [4.0]\n'))],
    {"consigne": "Tester le pipeline soi-même : avec la fixture fichier_brut, écrire trois tests : un pour extraire (5 lignes lues), un pour transformer, et un de bout en bout pour pipeline. Ensemble, ils doivent attraper les trois versions cassées de transformer (négatifs gardés, somme au lieu de moyenne, manquants remplacés par 0).",
     "code": HEAD + ETL + "\n\n" + FIX_ETL + VIDE,
     "indices": ["assert len(extraire(fichier_brut)) == 5", "transformer(extraire(fichier_brut))[\"retard\"].tolist() == [15.0, 30.0]", "Pour le bout en bout : sortie = tmp_path / \"rapport.csv\", pipeline(fichier_brut, sortie), puis relire."],
     "exercice": ex(HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_extraire(fichier_brut):\n    assert len(extraire(fichier_brut)) == 5\n\n\ndef test_transformer(fichier_brut):\n    assert transformer(extraire(fichier_brut))[\"retard\"].tolist() == [15.0, 30.0]\n"
                    "\n\ndef test_pipeline(fichier_brut, tmp_path):\n    sortie = tmp_path / \"rapport.csv\"\n    pipeline(fichier_brut, sortie)\n    assert pd.read_csv(sortie)[\"ville\"].tolist() == [\"Reims\", \"Tagnon\"]\n",
                    "Bravo : le pipeline est testé par étape et de bout en bout.", fonction="transformer", mutants=M_TR, min_tests=3,
                    requis=[(r"^\s+pipeline\(", "Écrire aussi un test de bout en bout qui lance pipeline."), (r"len\(extraire\(", "Écrire aussi un test pour extraire : il lit 5 lignes.")])},
    but={"phrase": "Tester un pipeline de livraisons : l'étape de transformation, puis tout le chemin du CSV brut au rapport.", "explication": "Un test par étape dit où est le bug ; un test de bout en bout dit si tout s'enchaîne.",
         "etapes": [{"ligne": ligne_test(C933, "test_transformer"), "texte": "tester une étape", "court": "transformer"}, {"ligne": ligne_test(C933, "test_pipeline_complet"), "texte": "tester tout le pipeline", "court": "bout en bout"}]})

S933 = [
    X("Tester extraire", "Écrire test_extraire(fichier_brut) : extraire lit bien les 5 lignes du fichier.", "assert len(extraire(fichier_brut)) == 5", HEAD + ETL + "\n\n" + FIX_ETL + VIDE,
      HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_extraire(fichier_brut):\n    assert len(extraire(fichier_brut)) == 5\n", "Même l'étape la plus simple mérite son test : un mauvais séparateur la casserait.",
      ex(HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_extraire(fichier_brut):\n    assert len(extraire(fichier_brut)) == 5\n", "Juste.", requis=[(r"extraire\(fichier_brut\)", "Tester extraire sur fichier_brut.")])),
    X("Tester transformer seule", "Tester transformer sans fichier : construire un petit DataFrame dans le test (Reims 10 et -5) et vérifier que le retard de Reims vaut 10.",
      "df = pd.DataFrame({\"ville\": [\"Reims\", \"Reims\"], \"retard\": [10, -5]})", HEAD + ETL + VIDE,
      HEAD + ETL + '\n\ndef test_transformer_negatif():\n    df = pd.DataFrame({"ville": ["Reims", "Reims"], "retard": [10, -5]})\n    assert transformer(df)["retard"].tolist() == [10.0]\n',
      "Une étape qui prend un tableau se teste sans aucun fichier : c'est plus rapide et plus précis.",
      ex(HEAD + ETL + '\n\ndef test_transformer_negatif():\n    df = pd.DataFrame({"ville": ["Reims", "Reims"], "retard": [10, -5]})\n    assert transformer(df)["retard"].tolist() == [10.0]\n', "Juste.",
         fonction="transformer", mutants=M_TR[:1])),
    X("Tester charger", "Écrire test_charger(tmp_path) : charger écrit un petit tableau dans tmp_path, et le fichier relu a les mêmes colonnes [\"ville\", \"retard\"].",
      "charger(df, tmp_path / \"r.csv\") puis list(pd.read_csv(...).columns)", HEAD + ETL + VIDE,
      HEAD + ETL + '\n\ndef test_charger(tmp_path):\n    df = pd.DataFrame({"ville": ["Reims"], "retard": [15.0]})\n    chemin = tmp_path / "r.csv"\n    charger(df, chemin)\n    assert list(pd.read_csv(chemin).columns) == ["ville", "retard"]\n',
      "Les colonnes relues attrapent l'oubli classique de index=False.",
      ex(HEAD + ETL + '\n\ndef test_charger(tmp_path):\n    df = pd.DataFrame({"ville": ["Reims"], "retard": [15.0]})\n    chemin = tmp_path / "r.csv"\n    charger(df, chemin)\n    assert list(pd.read_csv(chemin).columns) == ["ville", "retard"]\n',
         "Juste.", fonction="charger", mutants=[{"nom": "écrit l'index", "code": "def charger(df, chemin):\n    df.to_csv(chemin)\n"}])),
    X("La moyenne, pas la somme", "Écrire un test qui attrape la version de transformer qui fait la somme au lieu de la moyenne.", "Reims a deux valeurs, 10 et 20 : la moyenne vaut 15, la somme 30.",
      HEAD + ETL + "\n\n" + FIX_ETL + VIDE, HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_moyenne(fichier_brut):\n    resultat = transformer(extraire(fichier_brut))\n    assert resultat[\"retard\"].tolist()[0] == 15.0\n",
      "Pour distinguer somme et moyenne, il faut une ville avec plusieurs valeurs dans les données.",
      ex(HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_moyenne(fichier_brut):\n    resultat = transformer(extraire(fichier_brut))\n    assert resultat[\"retard\"].tolist()[0] == 15.0\n", "Juste.", fonction="transformer", mutants=M_TR[1:2])),
    X("Réparer le pipeline", "pipeline oublie l'étape de transformation : le rapport contient les données brutes. Le test de bout en bout est écrit : réparer pipeline.",
      "charger(transformer(extraire(entree)), sortie)",
      HEAD + ETL.replace("charger(transformer(extraire(entree)), sortie)", "charger(extraire(entree), sortie)") + "\n\n" + FIX_ETL + "\n\ndef test_pipeline(fichier_brut, tmp_path):\n    sortie = tmp_path / \"rapport.csv\"\n    pipeline(fichier_brut, sortie)\n    assert len(pd.read_csv(sortie)) == 2\n",
      HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_pipeline(fichier_brut, tmp_path):\n    sortie = tmp_path / \"rapport.csv\"\n    pipeline(fichier_brut, sortie)\n    assert len(pd.read_csv(sortie)) == 2\n",
      "Chaque étape peut être juste et l'enchaînement faux : c'est ce que voit le test de bout en bout.",
      ex(HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_pipeline(fichier_brut, tmp_path):\n    sortie = tmp_path / \"rapport.csv\"\n    pipeline(fichier_brut, sortie)\n    assert len(pd.read_csv(sortie)) == 2\n", "Juste.",
         requis=[(r"charger\(transformer\(extraire\(entree\)\),\s*sortie\)", "pipeline doit enchaîner extraire, transformer et charger.")])),
    X("Le défi final", "Refais-le de mémoire, sans regarder : au moins 3 tests (extraire, transformer, bout en bout) qui, ensemble, attrapent les trois versions cassées de transformer.",
      "Utiliser fichier_brut partout ; le test de transformer compare les retards [15.0, 30.0].", HEAD + ETL + "\n\n" + FIX_ETL + VIDE,
      HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_extraire(fichier_brut):\n    assert len(extraire(fichier_brut)) == 5\n\n\ndef test_transformer(fichier_brut):\n    assert transformer(extraire(fichier_brut))[\"retard\"].tolist() == [15.0, 30.0]\n"
      "\n\ndef test_pipeline(fichier_brut, tmp_path):\n    sortie = tmp_path / \"rapport.csv\"\n    pipeline(fichier_brut, sortie)\n    assert pd.read_csv(sortie)[\"retard\"].tolist() == [15.0, 30.0]\n",
      "On vient de faire ce que fait une équipe data en vrai : des données de test piégées, un test par étape, un test de bout en bout.",
      ex(HEAD + ETL + "\n\n" + FIX_ETL + "\n\ndef test_extraire(fichier_brut):\n    assert len(extraire(fichier_brut)) == 5\n\n\ndef test_transformer(fichier_brut):\n    assert transformer(extraire(fichier_brut))[\"retard\"].tolist() == [15.0, 30.0]\n"
         "\n\ndef test_pipeline(fichier_brut, tmp_path):\n    sortie = tmp_path / \"rapport.csv\"\n    pipeline(fichier_brut, sortie)\n    assert pd.read_csv(sortie)[\"retard\"].tolist() == [15.0, 30.0]\n",
         "Bravo : le pipeline est entièrement protégé.", fonction="transformer", mutants=M_TR, min_tests=3, requis=[(r"pipeline\(", "Il manque le test de bout en bout.")])),
]

LECONS = [L921, L922, L923, L931, L932, L933]
EXOS = {921: S921, 922: S922, 923: S923, 931: S931, 932: S932, 933: S933}
