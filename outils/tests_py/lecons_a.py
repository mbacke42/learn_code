"""Leçons pytest 901 à 913 : premiers tests, bien tester."""
from commun import E, EXP, D, ex, C, R, X, lecon, ligne_test

E1, E2 = "pytest : premiers tests", "pytest : bien tester"

PROBA = "def proba_retard(distance):\n    return round(min(distance / 200, 1), 3)\n"
M_PLAFOND = {"nom": "oublie le plafond de 1", "code": "def proba_retard(distance):\n    return round(distance / 200, 3)\n"}
M_100 = {"nom": "divise par 100 au lieu de 200", "code": "def proba_retard(distance):\n    return round(min(distance / 100, 1), 3)\n"}
M_ENTIER = {"nom": "arrondit à l'entier", "code": "def proba_retard(distance):\n    return round(min(distance / 200, 1))\n"}
VIDE = "\n\ndef test_a_ecrire():\n    pass\n"

# ---------------------------------------------------------------- 901 : premier test
C901 = PROBA + '''

def test_trajet_court():
    assert proba_retard(100) == 0.5


def test_trajet_tres_long():
    assert proba_retard(500) == 1


def test_trajet_nul():
    assert proba_retard(0) == 0'''
L901 = lecon(901, E1, 1, "À quoi sert un test ?", "assert, def test_, pytest",
    "Un test, c'est une petite fonction qui vérifie qu'une autre fonction donne le bon résultat. On l'écrit une fois, et pytest la relance à chaque changement : "
    "si quelqu'un casse la fonction dans six mois, le test le dit tout de suite. Une fonction de test commence par test_, et vérifie avec assert : "
    "« affirme que ceci est vrai ». pytest trouve tout seul les fonctions test_ et les lance.",
    "Écrire ses fonctions (Fondements) : def, return, les paramètres.",
    "Écrire une fonction de test avec assert, et lire le tableau des résultats de pytest.",
    C901,
    EXP(C901, {"test_trajet_court": E("Premier test : 100 km donne une probabilité de 0,5. Il réussit.", [("def test_…", "pytest lance toutes les fonctions dont le nom commence par test"),
                                                                                                    ("assert", "« affirme que » : si c'est faux, le test échoue")], "rien ne vérifie la fonction."),
              "test_trajet_tres_long": E("Au-delà de 200 km, la probabilité est plafonnée à 1 : le test le vérifie.", [("== 1", "le résultat attendu, écrit à la main")],
                                         "un oubli du plafond passerait inaperçu."),
              "test_trajet_nul": E("Un trajet de 0 km : probabilité 0. Trois tests, trois réussites : regarder le tableau.", [], "le cas 0 ne serait jamais vérifié.")}),
    [D("proba_retard(100) vaut 0.5.", "assert proba_retard(100) == 0.5", "Que se passe-t-il ?",
       [("Rien, le test réussit", "Oui : un assert vrai ne dit rien. pytest compte un test réussi."), ("Il affiche True", "Non : assert n'affiche rien."), ("Il plante", "Non.")], 0),
     D("On renomme la fonction verifier_court() au lieu de test_trajet_court().", "pytest", "Que fait pytest ?",
       [("Il la lance quand même", "Non : il ne lance que les fonctions qui commencent par test."), ("Il l'ignore", "Oui : il faut le préfixe test."), ("Il plante", "Non.")], 1),
     D("Quelqu'un change la fonction en distance / 100.", "Les tests sont relancés", "Lequel échoue ?",
       [("Aucun", "Non."), ("test_trajet_court : 1 au lieu de 0,5", "Oui. Les deux autres passent encore : 500 km est plafonné, 0 donne 0."), ("Tous", "Non.")], 1)],
    C(C901, [(5, "def", "Une fonction de test se définit comme une autre fonction."), (6, "assert", "Le mot qui vérifie."), (9, "test_", "Le début obligatoire du nom."), (14, "==", "Égal à…")],
      "Compléter les tests.", "C'est juste : trois tests, que pytest relancera à chaque changement."),
    [R("Ce test ne vérifie rien : il calcule mais n'affirme rien. Ajouter l'assert.", PROBA + "\n\ndef test_court():\n    proba_retard(100) == 0.5\n",
       ex(PROBA + "\n\ndef test_court():\n    assert proba_retard(100) == 0.5\n", "Réparé : sans assert, un test réussit toujours, même si la fonction est fausse.", requis=[(r"assert", "Il manque assert.")],
          fonction="proba_retard", mutants=[M_100])),
     R("pytest ne trouve aucun test : le nom ne va pas.", PROBA + "\n\ndef verifie_long():\n    assert proba_retard(500) == 1\n",
       ex(PROBA + "\n\ndef test_long():\n    assert proba_retard(500) == 1\n", "Réparé : pytest ne lance que les fonctions qui commencent par test."))],
    {"consigne": "Écrire deux tests pour proba_retard : test_200_km (200 km donne 1) et test_50_km (50 km donne 0.25).",
     "code": PROBA + VIDE,
     "indices": ["def test_200_km():", "    assert proba_retard(200) == 1", "Pareil pour 50 et 0.25."],
     "exercice": ex(PROBA + "\n\ndef test_200_km():\n    assert proba_retard(200) == 1\n\n\ndef test_50_km():\n    assert proba_retard(50) == 0.25\n", "C'est juste : deux tests de plus.",
                    min_tests=2, requis=[(r"proba_retard\(200\)", "Tester 200 km."), (r"proba_retard\(50\)", "Tester 50 km.")])},
    but={"phrase": "Vérifier proba_retard sur trois trajets, et voir pytest les valider.", "explication": "Un test est une fonction test_… qui affirme un résultat avec assert.",
         "etapes": [{"ligne": ligne_test(C901, "test_trajet_court"), "texte": "un trajet court", "court": "100 km"},
                    {"ligne": ligne_test(C901, "test_trajet_tres_long"), "texte": "un trajet très long", "court": "500 km"},
                    {"ligne": ligne_test(C901, "test_trajet_nul"), "texte": "un trajet nul", "court": "0 km"}]})

S901 = [
    X("Le premier test", "Écrire test_200_km, qui vérifie que proba_retard(200) vaut 1.", "def test_200_km(): puis assert proba_retard(200) == 1", PROBA + VIDE,
      PROBA + "\n\ndef test_200_km():\n    assert proba_retard(200) == 1\n", "Un test, c'est trois lignes : on l'écrit une fois, il veille pour toujours.",
      ex(PROBA + "\n\ndef test_200_km():\n    assert proba_retard(200) == 1\n", "Juste.", requis=[(r"proba_retard\(200\)", "Tester proba_retard(200).")])),
    X("Voir un test échouer", "Écrire exprès un test faux, test_faux, qui affirme que proba_retard(100) vaut 0.6, et regarde ce que dit pytest.",
      "assert proba_retard(100) == 0.6 : pytest montrera obtenu 0.5, attendu 0.6.", PROBA + VIDE, PROBA + "\n\ndef test_faux():\n    assert proba_retard(100) == 0.6\n",
      "Lire un échec, c'est lire deux valeurs : ce qu'on a obtenu, et ce que le test attendait.",
      ex(PROBA + "\n\ndef test_faux():\n    assert proba_retard(100) == 0.6\n", "Juste : on a vu pytest échouer, et on sait lire pourquoi.", echecs_attendus=["test_faux"], interdits=[(r"test_a_ecrire", "Remplacer test_a_ecrire par test_faux.")])),
    X("Attraper le bug : le plafond", "Une version cassée de proba_retard oublie le plafond de 1. Écrire un test qui passe sur la bonne fonction, et qui ferait échouer cette version cassée.",
      "Il faut un trajet de plus de 200 km : 400 km doit donner 1, pas 2.", PROBA + VIDE, PROBA + "\n\ndef test_plafond():\n    assert proba_retard(400) == 1\n",
      "Un bon test est celui qui échouerait si la fonction était fausse.", ex(PROBA + "\n\ndef test_plafond():\n    assert proba_retard(400) == 1\n", "Bravo : la version cassée est attrapée.",
                                                                         fonction="proba_retard", mutants=[M_PLAFOND])),
    X("Attraper le bug : le diviseur", "Cette fois, la version cassée divise par 100 au lieu de 200. Écrire un test qui l'attrape.",
      "Avec 100 km, la bonne fonction donne 0.5, la cassée donne 1.", PROBA + VIDE, PROBA + "\n\ndef test_100_km():\n    assert proba_retard(100) == 0.5\n",
      "Un test sur 500 km ne l'attraperait pas : les deux versions donnent 1. Il faut un cas où elles diffèrent.",
      ex(PROBA + "\n\ndef test_100_km():\n    assert proba_retard(100) == 0.5\n", "Bravo.", fonction="proba_retard", mutants=[M_100])),
    X("Trois bugs d'un coup", "Trois versions cassées : sans plafond, divisée par 100, arrondie à l'entier. Écrire assez de tests (au moins deux) pour les attraper toutes.",
      "Un trajet long pour le plafond ; un trajet dont le résultat a des décimales (50 km donne 0.25) pour les deux autres.", PROBA + VIDE,
      PROBA + "\n\ndef test_plafond():\n    assert proba_retard(400) == 1\n\n\ndef test_decimales():\n    assert proba_retard(50) == 0.25\n",
      "Chaque test vise un risque précis. C'est ainsi qu'on choisit ses tests : en se demandant ce qui pourrait casser.",
      ex(PROBA + "\n\ndef test_plafond():\n    assert proba_retard(400) == 1\n\n\ndef test_decimales():\n    assert proba_retard(50) == 0.25\n", "Bravo : trois bugs, tous attrapés.",
         fonction="proba_retard", mutants=[M_PLAFOND, M_100, M_ENTIER], min_tests=2)),
    X("Une autre fonction", "en_retard(minutes) dit si une livraison est en retard : plus de 10 minutes. Trois versions cassées se cachent (>= 10, > 0, < 10). Écrire les tests qui les attrapent toutes.",
      "Tester juste au seuil (10 : pas en retard), juste après (11 : en retard), et 0.",
      "def en_retard(minutes):\n    return minutes > 10\n" + VIDE,
      "def en_retard(minutes):\n    return minutes > 10\n\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_apres_le_seuil():\n    assert en_retard(11) is True\n",
      "Le seuil est l'endroit où les bugs se cachent : on teste juste avant, pile dessus, juste après.",
      ex("def en_retard(minutes):\n    return minutes > 10\n\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_apres_le_seuil():\n    assert en_retard(11) is True\n",
         "Bravo : on a testé autour du seuil.", fonction="en_retard", min_tests=2,
         mutants=[{"nom": ">= 10 au lieu de > 10", "code": "def en_retard(minutes):\n    return minutes >= 10\n"}, {"nom": "> 0 au lieu de > 10", "code": "def en_retard(minutes):\n    return minutes > 0\n"},
                  {"nom": "< 10, à l'envers", "code": "def en_retard(minutes):\n    return minutes < 10\n"}])),
]

# ---------------------------------------------------------------- 902 : lire un échec
PRIX_FAUX = "def prix_livraison(poids):\n    return 0.1 * poids\n"
PRIX = "def prix_livraison(poids):\n    return 5 + 0.1 * poids\n"
C902 = PRIX_FAUX + '''

def test_colis_de_10_kg():
    assert prix_livraison(10) == 6


def test_colis_vide():
    assert prix_livraison(0) == 5


def test_colis_de_50_kg():
    assert prix_livraison(50) == 10'''
TESTS_PRIX = "\n\ndef test_colis_de_10_kg():\n    assert prix_livraison(10) == 6\n\n\ndef test_colis_vide():\n    assert prix_livraison(0) == 5\n"
L902 = lecon(902, E1, 2, "Comment lire un test qui échoue ?", "obtenu et attendu, chercher le bug",
    "Le tarif d'une livraison : 5 € de base, plus 10 centimes par kilo. Les tests sont justes, mais la fonction a un bug. Quand un test échoue, pytest montre deux valeurs : "
    "ce que la fonction a renvoyé (obtenu) et ce que le test attendait. L'écart dit presque toujours où est le bug : ici, il manque 5 à chaque fois. "
    "Le bon réflexe : ne jamais changer le test pour qu'il passe, sauf si c'est le test qui se trompe.",
    "La leçon précédente.",
    "Lire « obtenu » et « attendu » dans un échec, et en déduire le bug.",
    C902,
    EXP(C902, {"test_colis_de_10_kg": E("Échec : obtenu 1.0, attendu 6. Il manque 5.", [("obtenu", "ce que la fonction a vraiment renvoyé"), ("attendu", "ce que le test affirme")],
                                        "le bug ne serait vu qu'en facturant un client."),
               "test_colis_vide": E("Échec encore : 0 au lieu de 5. Pour 0 kilo, il ne reste que la base : c'est elle qui manque.", [("cas vide", "le cas le plus simple montre souvent le bug le plus clairement")],
                                    "on hésiterait entre plusieurs bugs possibles."),
               "test_colis_de_50_kg": E("Troisième échec : 5 au lieu de 10. Toujours 5 de moins : il faut ajouter 5 dans la fonction.", [], "on n'aurait pas la confirmation.")}),
    [D("pytest dit : assert 1.0 == 6.", "Que vaut prix_livraison(10) ?", "Laquelle des deux valeurs ?",
       [("1.0", "Oui : à gauche, ce que la fonction a renvoyé."), ("6", "Non : c'est ce que le test attendait."), ("5", "Non.")], 0),
     D("Les trois tests échouent avec toujours 5 de moins.", "Que corriger ?", "Quoi ?",
       [("Les tests : mettre 1, 0 et 5", "Non : les tests décrivent le bon tarif. Changer le test cacherait le bug."), ("La fonction : ajouter 5", "Oui."), ("Rien", "Non.")], 1),
     D("On corrige la fonction en return 5 + 0.1 * poids.", "Les tests sont relancés", "Combien réussissent ?",
       [("0", "Non."), ("3", "Oui : le même bug faisait échouer les trois."), ("1", "Non.")], 1)],
    C(C902, [(5, "def", "Une fonction de test commence comme une fonction."), (6, "assert", "Le mot qui vérifie."), (10, "5", "Le prix d'un colis vide : la base."), (14, "10", "5 + 0,1 × 50.")],
      "Compléter les tests du tarif.", "C'est juste : les tests décrivent le tarif ; c'est la fonction qu'il faut réparer."),
    [R("Les tests sont justes : réparer la fonction.", PRIX_FAUX + TESTS_PRIX,
       ex(PRIX + TESTS_PRIX, "Réparé : 5 € de base, plus 10 centimes par kilo.", caches="def test_cache_100():\n    assert prix_livraison(100) == 15\n")),
     R("Quelqu'un a « réparé » en changeant le test. Remettre le vrai tarif dans le test, puis réparer la fonction.", PRIX_FAUX + "\n\ndef test_colis_vide():\n    assert prix_livraison(0) == 0\n",
       ex(PRIX + "\n\ndef test_colis_vide():\n    assert prix_livraison(0) == 5\n", "Réparé : un test qu'on modifie pour qu'il passe ne protège plus rien.",
          caches="def test_cache_vide():\n    assert prix_livraison(0) == 5\n", requis=[(r"prix_livraison\(0\) == 5", "Le test doit affirmer le vrai tarif : 5 € pour un colis vide.")]))],
    {"consigne": "Le tarif change : 8 € de base et 20 centimes par kilo. Écrire d'abord deux tests (0 kg donne 8, 10 kg donne 10), puis changer la fonction pour qu'ils passent.",
     "code": PRIX + VIDE,
     "indices": ["def test_vide(): assert prix_livraison(0) == 8", "def test_10_kg(): assert prix_livraison(10) == 10", "return 8 + 0.2 * poids"],
     "exercice": ex("def prix_livraison(poids):\n    return 8 + 0.2 * poids\n\n\ndef test_vide():\n    assert prix_livraison(0) == 8\n\n\ndef test_10_kg():\n    assert prix_livraison(10) == 10\n",
                    "C'est juste : écrire le test d'abord, puis le code, c'est ce qu'on appelle le développement piloté par les tests.", min_tests=2,
                    caches="def test_cache_50():\n    assert prix_livraison(50) == 18\n")},
    but={"phrase": "Trouver le bug du tarif en lisant ce que disent les tests.", "explication": "Un échec montre ce qui est obtenu et ce qui est attendu : l'écart pointe le bug.",
         "etapes": [{"ligne": ligne_test(C902, "test_colis_de_10_kg"), "texte": "lire le premier échec", "court": "1.0 ≠ 6"},
                    {"ligne": ligne_test(C902, "test_colis_vide"), "texte": "le cas vide montre ce qui manque", "court": "0 ≠ 5"}]})

S902 = [
    X("Réparer le tarif", "Les tests sont justes. Réparer prix_livraison.", "Il manque les 5 € de base.", PRIX_FAUX + TESTS_PRIX, PRIX + TESTS_PRIX,
      "On répare la fonction, jamais le test (sauf si le test se trompe).", ex(PRIX + TESTS_PRIX, "Juste.", caches="def test_cache():\n    assert prix_livraison(30) == 8\n")),
    X("Le mauvais coefficient", "Cette fois, la fonction ajoute bien 5, mais avec 1 € par kilo au lieu de 10 centimes. Lire l'échec et réparer.",
      "pytest montre 15 au lieu de 6 pour 10 kg : 10 de trop.", "def prix_livraison(poids):\n    return 5 + poids\n" + TESTS_PRIX, PRIX + TESTS_PRIX,
      "Le cas vide réussit (5 == 5) : c'est le signe que la base est bonne et que le bug est dans la partie par kilo.",
      ex(PRIX + TESTS_PRIX, "Juste.", caches="def test_cache():\n    assert prix_livraison(50) == 10\n")),
    X("Un test qui se trompe", "La fonction est juste. C'est un test qui affirme une erreur : un colis de 20 kg coûte 7 €, pas 6. Corriger le test.",
      "5 + 0,1 × 20 = 7.", PRIX + "\n\ndef test_20_kg():\n    assert prix_livraison(20) == 6\n", PRIX + "\n\ndef test_20_kg():\n    assert prix_livraison(20) == 7\n",
      "Ça arrive aussi : avant de réparer, on vérifie à la main qui a raison.",
      ex(PRIX + "\n\ndef test_20_kg():\n    assert prix_livraison(20) == 7\n", "Juste.", requis=[(r"prix_livraison\(20\)", "Garder le test de 20 kg.")], fonction="prix_livraison",
         mutants=[{"nom": "oublie la base", "code": PRIX_FAUX}])),
    X("Le plafond du tarif", "Nouveau : le prix ne dépasse jamais 50 €. Les tests sont écrits (dont un pour 1000 kg). Changer la fonction.",
      "return min(5 + 0.1 * poids, 50)", PRIX + TESTS_PRIX + "\n\ndef test_plafond():\n    assert prix_livraison(1000) == 50\n",
      "def prix_livraison(poids):\n    return min(5 + 0.1 * poids, 50)\n" + TESTS_PRIX + "\n\ndef test_plafond():\n    assert prix_livraison(1000) == 50\n",
      "Les anciens tests restent : ils vérifient que le plafond n'a rien cassé pour les petits colis.",
      ex("def prix_livraison(poids):\n    return min(5 + 0.1 * poids, 50)\n" + TESTS_PRIX + "\n\ndef test_plafond():\n    assert prix_livraison(1000) == 50\n", "Juste.",
         caches="def test_cache():\n    assert prix_livraison(2000) == 50\n    assert prix_livraison(100) == 15\n")),
    X("Attraper le bug du tarif", "Écrire des tests pour prix_livraison (la bonne version) qui attrapent deux versions cassées : l'une oublie la base, l'autre compte 1 € par kilo.",
      "Un colis de 10 kg suffit-il pour les deux ? Vérifie : la première donne 1, la seconde 15.", PRIX + VIDE, PRIX + "\n\ndef test_10_kg():\n    assert prix_livraison(10) == 6\n",
      "Un seul cas bien choisi peut attraper plusieurs bugs.", ex(PRIX + "\n\ndef test_10_kg():\n    assert prix_livraison(10) == 6\n", "Bravo.", fonction="prix_livraison",
                                                                   mutants=[{"nom": "oublie la base", "code": PRIX_FAUX}, {"nom": "1 € par kilo", "code": "def prix_livraison(poids):\n    return 5 + poids\n"}])),
    X("Tarif express", "Écrire prix_express(poids), qui vaut le double de prix_livraison, et deux tests pour elle (0 kg donne 10, 10 kg donne 12).", "def prix_express(poids): return 2 * prix_livraison(poids)",
      PRIX + VIDE, PRIX + "\n\ndef prix_express(poids):\n    return 2 * prix_livraison(poids)\n\n\ndef test_express_vide():\n    assert prix_express(0) == 10\n\n\ndef test_express_10_kg():\n    assert prix_express(10) == 12\n",
      "Une fonction qui en utilise une autre se teste pareil : si prix_livraison casse, ces tests le diront aussi.",
      ex(PRIX + "\n\ndef prix_express(poids):\n    return 2 * prix_livraison(poids)\n\n\ndef test_express_vide():\n    assert prix_express(0) == 10\n\n\ndef test_express_10_kg():\n    assert prix_express(10) == 12\n",
         "Bravo.", min_tests=2, requis=[(r"prix_express\(", "Tester prix_express.")], caches="def test_cache():\n    assert prix_express(50) == 20\n")),
]

# ---------------------------------------------------------------- 903 : que tester ?
RET = "def en_retard(minutes, seuil=10):\n    return minutes > seuil\n"
C903 = RET + '''

def test_livraison_a_l_heure():
    assert en_retard(0) is False


def test_pile_au_seuil():
    assert en_retard(10) is False


def test_juste_apres_le_seuil():
    assert en_retard(11) is True


def test_seuil_change():
    assert en_retard(20, seuil=30) is False'''
L903 = lecon(903, E1, 3, "Que faut-il tester, et comment nommer ses tests ?", "Choisir les cas, nommer, un test par idée",
    "On ne peut pas tester tous les nombres. On choisit les cas qui ont le plus de chances de révéler un bug : un cas normal, les cas autour d'une limite (juste avant, pile dessus, juste après), "
    "et chaque option de la fonction. Chaque test vérifie une seule idée, et son nom la dit : test_pile_au_seuil se lit comme une phrase. "
    "Quand il échoue, on sait tout de suite ce qui ne va plus.",
    "Les deux leçons précédentes.",
    "Choisir des cas autour d'une limite, un test par idée, des noms qui se lisent, et is True / is False pour les booléens.",
    C903,
    EXP(C903, {"test_livraison_a_l_heure": E("Le cas normal : pas de retard.", [("is False", "pour un booléen, on vérifie qu'il est bien False, pas seulement « faux »")], "le cas le plus courant ne serait pas vérifié."),
               "test_pile_au_seuil": E("Pile sur la limite : 10 minutes, ce n'est pas encore un retard.", [("la limite", "là où se cachent les erreurs de > contre >=")], "une erreur >= passerait."),
               "test_juste_apres_le_seuil": E("Juste après : 11 minutes, c'est un retard.", [], "une fonction qui répond toujours False passerait."),
               "test_seuil_change": E("L'option seuil : avec 30, 20 minutes ne sont pas un retard.", [("seuil=30", "chaque paramètre mérite au moins un test")], "le paramètre seuil ne serait jamais vérifié.")}),
    [D("La fonction est écrite minutes >= seuil par erreur.", "Lequel de ces tests échoue ?", "Lequel ?",
       [("test_livraison_a_l_heure", "Non : 0 >= 10 est faux, comme attendu."), ("test_pile_au_seuil", "Oui : 10 >= 10 donne True. Sans ce test, le bug passait."), ("test_juste_apres_le_seuil", "Non.")], 1),
     D("On a 4 tests qui vérifient en_retard(0), en_retard(1), en_retard(2), en_retard(3).", "Sont-ils utiles ?", "Qu'en pense-t-on ?",
       [("Oui, plus il y en a, mieux c'est", "Non : ils testent tous la même idée."), ("Ils se répètent : il manque le seuil", "Oui : mieux vaut 0, 10 et 11."), ("Ils sont faux", "Non.")], 1),
     D("Un test s'appelle test_2.", "Il échoue dans six mois.", "Que sait-on ?",
       [("Tout", "Non."), ("Rien, il faut lire son code", "Oui : test_pile_au_seuil dirait tout de suite ce qui a cassé."), ("Que la fonction est fausse", "Pas forcément.")], 1)],
    C(C903, [(6, "False", "0 minute : pas en retard."), (10, "10", "Pile sur le seuil."), (14, "True", "11 minutes : en retard."), (18, "seuil", "Le paramètre qu'on change.")],
      "Compléter les cas autour du seuil.", "C'est juste : avant, pile dessus, après, et l'option."),
    [R("Ces tests ne vérifient pas la limite : un bug >= passerait. Ajouter un test pile au seuil.", RET + "\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_tres_en_retard():\n    assert en_retard(60) is True\n",
       ex(RET + "\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_tres_en_retard():\n    assert en_retard(60) is True\n\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n",
          "Réparé : le test au seuil attrape maintenant l'erreur >=.", fonction="en_retard", mutants=[{"nom": ">= au lieu de >", "code": "def en_retard(minutes, seuil=10):\n    return minutes >= seuil\n"}])),
     R("Le paramètre seuil n'est jamais testé : une version qui l'ignore passerait. Ajouter un test qui l'utilise.", RET + "\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_apres():\n    assert en_retard(11) is True\n",
       ex(RET + "\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_apres():\n    assert en_retard(11) is True\n\n\ndef test_seuil_30():\n    assert en_retard(20, seuil=30) is False\n",
          "Réparé : chaque paramètre a son test.", fonction="en_retard", mutants=[{"nom": "ignore le seuil", "code": "def en_retard(minutes, seuil=10):\n    return minutes > 10\n"}]))],
    {"consigne": "La fonction categorie(poids) range un colis : « léger » jusqu'à 50 kg compris, « moyen » jusqu'à 500 kg compris, sinon « lourd ». Écrire les tests autour des deux limites (au moins 4).",
     "code": "def categorie(poids):\n    if poids <= 50:\n        return \"léger\"\n    if poids <= 500:\n        return \"moyen\"\n    return \"lourd\"\n" + VIDE,
     "indices": ["Pour chaque limite : pile dessus, et juste après.", "categorie(50) == \"léger\", categorie(51) == \"moyen\", categorie(500) == \"moyen\", categorie(501) == \"lourd\""],
     "exercice": ex("def categorie(poids):\n    if poids <= 50:\n        return \"léger\"\n    if poids <= 500:\n        return \"moyen\"\n    return \"lourd\"\n"
                    "\n\ndef test_pile_50():\n    assert categorie(50) == \"léger\"\n\n\ndef test_juste_apres_50():\n    assert categorie(51) == \"moyen\"\n"
                    "\n\ndef test_pile_500():\n    assert categorie(500) == \"moyen\"\n\n\ndef test_juste_apres_500():\n    assert categorie(501) == \"lourd\"\n",
                    "C'est juste : deux limites, quatre tests bien placés.", min_tests=4, fonction="categorie",
                    mutants=[{"nom": "< 50 au lieu de <= 50", "code": "def categorie(poids):\n    if poids < 50:\n        return \"léger\"\n    if poids <= 500:\n        return \"moyen\"\n    return \"lourd\"\n"},
                             {"nom": "< 500 au lieu de <= 500", "code": "def categorie(poids):\n    if poids <= 50:\n        return \"léger\"\n    if poids < 500:\n        return \"moyen\"\n    return \"lourd\"\n"},
                             {"nom": "jamais « lourd »", "code": "def categorie(poids):\n    if poids <= 50:\n        return \"léger\"\n    return \"moyen\"\n"}])},
    but={"phrase": "Tester en_retard aux bons endroits : avant, pile sur le seuil, après, et avec un autre seuil.", "explication": "Les bugs se cachent aux limites : on y place ses tests.",
         "etapes": [{"ligne": ligne_test(C903, "test_pile_au_seuil"), "texte": "pile au seuil", "court": "10"}, {"ligne": ligne_test(C903, "test_juste_apres_le_seuil"), "texte": "juste après", "court": "11"},
                    {"ligne": ligne_test(C903, "test_seuil_change"), "texte": "un autre seuil", "court": "seuil=30"}]})

M_RET = [{"nom": ">= au lieu de >", "code": "def en_retard(minutes, seuil=10):\n    return minutes >= seuil\n"},
         {"nom": "ignore le seuil", "code": "def en_retard(minutes, seuil=10):\n    return minutes > 10\n"},
         {"nom": "répond toujours False", "code": "def en_retard(minutes, seuil=10):\n    return False\n"}]
S903 = [
    X("Pile sur la limite", "Écrire test_pile_au_seuil : 10 minutes, ce n'est pas un retard.", "assert en_retard(10) is False", RET + VIDE,
      RET + "\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n", "Le test le plus utile de tous : celui qui est pile sur la limite.",
      ex(RET + "\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n", "Juste.", fonction="en_retard", mutants=M_RET[:1])),
    X("Un nom qui se lit", "Renommer ces tests pour que leur nom dise ce qu'ils vérifient : test_1 devient test_a_l_heure, test_2 devient test_en_retard.", "def test_a_l_heure(): …",
      RET + "\n\ndef test_1():\n    assert en_retard(0) is False\n\n\ndef test_2():\n    assert en_retard(30) is True\n",
      RET + "\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_en_retard():\n    assert en_retard(30) is True\n",
      "Dans un rapport d'échec, le nom est la première chose qu'on lit.", ex(RET + "\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_en_retard():\n    assert en_retard(30) is True\n",
                                                                         "Juste.", requis=[(r"def test_a_l_heure", "Il manque test_a_l_heure."), (r"def test_en_retard", "Il manque test_en_retard.")],
                                                                         interdits=[(r"def test_\d", "Il reste un test nommé par un numéro.")])),
    X("Toujours False ?", "Une version cassée répond toujours False. Écrire un test qui l'attrape.", "Il faut un cas où la bonne réponse est True.", RET + VIDE,
      RET + "\n\ndef test_en_retard():\n    assert en_retard(30) is True\n", "Si tous les tests attendent False, une fonction vide les passerait tous.",
      ex(RET + "\n\ndef test_en_retard():\n    assert en_retard(30) is True\n", "Juste.", fonction="en_retard", mutants=M_RET[2:])),
    X("Tous les bugs de en_retard", "Écrire les tests (au moins 3) qui attrapent les trois versions cassées : >= au lieu de >, seuil ignoré, toujours False.",
      "Pile au seuil ; un cas en retard ; un cas avec un autre seuil.", RET + VIDE,
      RET + "\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_en_retard():\n    assert en_retard(11) is True\n\n\ndef test_seuil_30():\n    assert en_retard(20, seuil=30) is False\n",
      "Trois idées, trois tests : la fonction est maintenant bien protégée.",
      ex(RET + "\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_en_retard():\n    assert en_retard(11) is True\n\n\ndef test_seuil_30():\n    assert en_retard(20, seuil=30) is False\n",
         "Bravo.", fonction="en_retard", mutants=M_RET, min_tests=3)),
    X("Un test, une idée", "Ce test vérifie trois idées à la fois. Le découper en trois tests, un par assert, avec des noms clairs.", "Trois fonctions test_…, chacune avec un seul assert.",
      RET + "\n\ndef test_tout():\n    assert en_retard(0) is False\n    assert en_retard(10) is False\n    assert en_retard(11) is True\n",
      RET + "\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_juste_apres():\n    assert en_retard(11) is True\n",
      "Si le premier assert de test_tout échoue, les deux autres ne sont même pas vérifiés : avec trois tests, pytest les vérifie tous.",
      ex(RET + "\n\ndef test_a_l_heure():\n    assert en_retard(0) is False\n\n\ndef test_pile_au_seuil():\n    assert en_retard(10) is False\n\n\ndef test_juste_apres():\n    assert en_retard(11) is True\n",
         "Juste.", min_tests=3, interdits=[(r"def test_tout", "Il reste test_tout : le découper.")])),
    X("Les tranches de retard", "gravite(minutes) renvoie « ok » jusqu'à 10 compris, « gênant » jusqu'à 60 compris, sinon « grave ». Écrire assez de tests (au moins 4) pour attraper les trois versions cassées.",
      "Autour de 10 et autour de 60 : pile dessus et juste après.",
      "def gravite(minutes):\n    if minutes <= 10:\n        return \"ok\"\n    if minutes <= 60:\n        return \"gênant\"\n    return \"grave\"\n" + VIDE,
      "def gravite(minutes):\n    if minutes <= 10:\n        return \"ok\"\n    if minutes <= 60:\n        return \"gênant\"\n    return \"grave\"\n"
      "\n\ndef test_10():\n    assert gravite(10) == \"ok\"\n\n\ndef test_11():\n    assert gravite(11) == \"gênant\"\n\n\ndef test_60():\n    assert gravite(60) == \"gênant\"\n\n\ndef test_61():\n    assert gravite(61) == \"grave\"\n",
      "Deux limites, quatre tests : la règle se vérifie pour toutes les limites, partout.",
      ex("def gravite(minutes):\n    if minutes <= 10:\n        return \"ok\"\n    if minutes <= 60:\n        return \"gênant\"\n    return \"grave\"\n"
         "\n\ndef test_10():\n    assert gravite(10) == \"ok\"\n\n\ndef test_11():\n    assert gravite(11) == \"gênant\"\n\n\ndef test_60():\n    assert gravite(60) == \"gênant\"\n\n\ndef test_61():\n    assert gravite(61) == \"grave\"\n",
         "Bravo.", min_tests=4, fonction="gravite",
         mutants=[{"nom": "< 10", "code": "def gravite(minutes):\n    if minutes < 10:\n        return \"ok\"\n    if minutes <= 60:\n        return \"gênant\"\n    return \"grave\"\n"},
                  {"nom": "< 60", "code": "def gravite(minutes):\n    if minutes <= 10:\n        return \"ok\"\n    if minutes < 60:\n        return \"gênant\"\n    return \"grave\"\n"},
                  {"nom": "jamais « grave »", "code": "def gravite(minutes):\n    if minutes <= 10:\n        return \"ok\"\n    return \"gênant\"\n"}])),
]

# ---------------------------------------------------------------- 911 : cas limites
NB = 'def nb_retards(retards, seuil=10):\n    return sum(1 for r in retards if r is not None and r > seuil)\n'
MOY = "def moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n"
C911 = MOY + '''

def test_cas_normal():
    assert moyenne_retard([10, 20]) == 15


def test_liste_vide():
    assert moyenne_retard([]) == 0


def test_valeur_manquante():
    assert moyenne_retard([10, None, 20]) == 15


def test_que_des_manquantes():
    assert moyenne_retard([None, None]) == 0'''
M_MOY = [{"nom": "plante sur une liste vide", "code": "def moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    return sum(valeurs) / len(valeurs)\n"},
         {"nom": "compte les None comme des 0", "code": "def moyenne_retard(retards):\n    valeurs = [r or 0 for r in retards]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n"},
         {"nom": "divise par le nombre total", "code": "def moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(retards)\n"}]
L911 = lecon(911, E2, 1, "Quels cas limites tester ?", "Liste vide, valeur manquante, zéro",
    "En data, les fichiers réels sont pleins de surprises : un jour sans livraison (liste vide), une mesure oubliée (None). Une fonction qui marche sur les cas normaux "
    "peut planter ou mentir sur ces cas-là. On les appelle les cas limites, et ce sont eux qu'il faut tester en premier : la liste vide, une seule valeur, une valeur manquante, que des valeurs manquantes.",
    "Les leçons de l'étape « Premiers tests ».",
    "Tester les cas limites : liste vide, None, un seul élément.",
    C911,
    EXP(C911, {"test_cas_normal": E("Le cas normal : la moyenne de 10 et 20.", [], "on ne saurait pas si le calcul de base marche."),
               "test_liste_vide": E("Un jour sans livraison : la fonction renvoie 0 au lieu de planter sur une division par zéro.", [("[]", "la liste vide : le cas limite le plus fréquent")],
                                    "le tableau de bord planterait le premier jour férié."),
               "test_valeur_manquante": E("Une mesure manquante est ignorée : moyenne de 10 et 20, pas de 10, 0 et 20.", [("None", "la valeur manquante, souvent un NaN dans pandas")],
                                          "un None compté comme 0 ferait baisser la moyenne en silence."),
               "test_que_des_manquantes": E("Que des valeurs manquantes : comme une liste vide.", [], "ce cas planterait.")}),
    [D("La fonction n'a pas la ligne if not valeurs.", "moyenne_retard([])", "Que se passe-t-il ?",
       [("Elle renvoie 0", "Non."), ("ZeroDivisionError", "Oui : 0 / 0. test_liste_vide l'aurait vu."), ("Elle renvoie None", "Non.")], 1),
     D("Une version compte les None comme 0.", "moyenne_retard([10, None, 20])", "Que renvoie-t-elle ?",
       [("15", "Non : (10 + 0 + 20) / 3."), ("10", "Oui : une moyenne fausse, sans aucune erreur. Le pire des bugs."), ("Une erreur", "Non.")], 1),
     D("Tous les tests utilisent des listes de 3 nombres sans None.", "Que risque-t-on ?", "Quoi ?",
       [("Rien", "Non."), ("Rater les bugs des cas limites", "Oui : ce sont eux qui arrivent en production."), ("Des tests trop lents", "Non.")], 1)],
    C(C911, [(9, "10, 20", "Les deux valeurs du cas normal."), (13, "[]", "La liste vide."), (17, "None", "La valeur manquante."), (21, "0", "Que des None : comme une liste vide.")],
      "Compléter les cas limites.", "C'est juste : les cas limites sont couverts."),
    [R("La fonction plante sur une liste vide. La réparer (les tests sont justes).",
       "def moyenne_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    return sum(valeurs) / len(valeurs)\n\n\ndef test_liste_vide():\n    assert moyenne_retard([]) == 0\n",
       ex(MOY + "\n\ndef test_liste_vide():\n    assert moyenne_retard([]) == 0\n", "Réparé : la liste vide renvoie 0.", caches="def test_cache():\n    assert moyenne_retard([None]) == 0\n    assert moyenne_retard([4, 6]) == 5\n")),
     R("La fonction compte les None comme 0 : la moyenne est fausse. La réparer.",
       "def moyenne_retard(retards):\n    valeurs = [r or 0 for r in retards]\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n\n\ndef test_valeur_manquante():\n    assert moyenne_retard([10, None, 20]) == 15\n",
       ex(MOY + "\n\ndef test_valeur_manquante():\n    assert moyenne_retard([10, None, 20]) == 15\n", "Réparé : les valeurs manquantes sont ignorées, pas remplacées par 0.",
          caches="def test_cache():\n    assert moyenne_retard([0, None, 30]) == 15\n"))],
    {"consigne": "nb_retards(retards, seuil=10) compte les livraisons de plus de 10 minutes de retard, en ignorant les None. Écrire les tests qui attrapent ses trois versions cassées : elle plante sur un None, elle compte pile 10 comme un retard, elle ignore le seuil.",
     "code": NB + VIDE,
     "indices": ["Une liste avec un None : [5, None, 30] doit donner 1.", "Pile au seuil : [10] donne 0.", "Un autre seuil : nb_retards([20], seuil=30) donne 0."],
     "exercice": ex(NB + "\n\ndef test_avec_none():\n    assert nb_retards([5, None, 30]) == 1\n\n\ndef test_pile_au_seuil():\n    assert nb_retards([10]) == 0\n\n\ndef test_autre_seuil():\n    assert nb_retards([20], seuil=30) == 0\n",
                    "C'est juste : cas limites et seuil, tout est couvert.", fonction="nb_retards", min_tests=2,
                    mutants=[{"nom": "plante sur un None", "code": "def nb_retards(retards, seuil=10):\n    return sum(1 for r in retards if r > seuil)\n"},
                             {"nom": ">= au lieu de >", "code": "def nb_retards(retards, seuil=10):\n    return sum(1 for r in retards if r is not None and r >= seuil)\n"},
                             {"nom": "ignore le seuil", "code": "def nb_retards(retards, seuil=10):\n    return sum(1 for r in retards if r is not None and r > 10)\n"}])},
    but={"phrase": "Vérifier que la moyenne des retards tient bon les jours sans livraison et avec des mesures manquantes.", "explication": "Les cas limites (liste vide, None) révèlent les bugs que les cas normaux cachent.",
         "etapes": [{"ligne": ligne_test(C911, "test_liste_vide"), "texte": "la liste vide", "court": "[]"}, {"ligne": ligne_test(C911, "test_valeur_manquante"), "texte": "une valeur manquante", "court": "None"}]})

S911 = [
    X("La liste vide", "Écrire test_liste_vide : moyenne_retard([]) vaut 0.", "assert moyenne_retard([]) == 0", MOY + VIDE, MOY + "\n\ndef test_liste_vide():\n    assert moyenne_retard([]) == 0\n",
      "Le premier cas limite à tester, toujours.", ex(MOY + "\n\ndef test_liste_vide():\n    assert moyenne_retard([]) == 0\n", "Juste.", fonction="moyenne_retard", mutants=M_MOY[:1])),
    X("Un seul élément", "Écrire test_une_valeur : la moyenne d'une liste d'un seul retard, 7, vaut 7.", "assert moyenne_retard([7]) == 7", MOY + VIDE,
      MOY + "\n\ndef test_une_valeur():\n    assert moyenne_retard([7]) == 7\n", "Un seul élément : un autre cas limite classique.",
      ex(MOY + "\n\ndef test_une_valeur():\n    assert moyenne_retard([7]) == 7\n", "Juste.", requis=[(r"\[7\]", "Tester la liste [7].")])),
    X("Le None qui ment", "Écrire un test qui attrape la version qui compte les None comme 0.", "Une liste avec un None : [10, None, 20] doit donner 15.", MOY + VIDE,
      MOY + "\n\ndef test_valeur_manquante():\n    assert moyenne_retard([10, None, 20]) == 15\n", "Ce bug ne fait aucune erreur : seul un test le voit.",
      ex(MOY + "\n\ndef test_valeur_manquante():\n    assert moyenne_retard([10, None, 20]) == 15\n", "Juste.", fonction="moyenne_retard", mutants=M_MOY[1:2])),
    X("Réparer la fonction", "Le total des poids doit ignorer les None et valoir 0 pour une liste vide. Les tests sont écrits : réparer total_poids.",
      "sum(p for p in poids if p is not None)",
      "def total_poids(poids):\n    return sum(poids)\n\n\ndef test_avec_none():\n    assert total_poids([100, None, 50]) == 150\n\n\ndef test_vide():\n    assert total_poids([]) == 0\n",
      "def total_poids(poids):\n    return sum(p for p in poids if p is not None)\n\n\ndef test_avec_none():\n    assert total_poids([100, None, 50]) == 150\n\n\ndef test_vide():\n    assert total_poids([]) == 0\n",
      "sum([]) vaut déjà 0 ; c'est le None qui fait planter sum.",
      ex("def total_poids(poids):\n    return sum(p for p in poids if p is not None)\n\n\ndef test_avec_none():\n    assert total_poids([100, None, 50]) == 150\n\n\ndef test_vide():\n    assert total_poids([]) == 0\n",
         "Juste.", caches="def test_cache():\n    assert total_poids([None, None]) == 0\n")),
    X("Le maximum", "max_retard(retards) renvoie le plus grand retard en ignorant les None, ou None si la liste ne contient aucune valeur. L'écrire, avec trois tests : un cas normal, la liste vide, un None.",
      "valeurs = [r for r in retards if r is not None] ; return max(valeurs) if valeurs else None", VIDE.strip() + "\n",
      "def max_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    return max(valeurs) if valeurs else None\n\n\ndef test_normal():\n    assert max_retard([5, 30, 10]) == 30\n\n\ndef test_vide():\n    assert max_retard([]) is None\n\n\ndef test_avec_none():\n    assert max_retard([None, 12]) == 12\n",
      "Pour le maximum d'une liste vide, 0 serait un mensonge : None dit « il n'y a pas de valeur ».",
      ex("def max_retard(retards):\n    valeurs = [r for r in retards if r is not None]\n    return max(valeurs) if valeurs else None\n\n\ndef test_normal():\n    assert max_retard([5, 30, 10]) == 30\n\n\ndef test_vide():\n    assert max_retard([]) is None\n\n\ndef test_avec_none():\n    assert max_retard([None, 12]) == 12\n",
         "Juste.", min_tests=3, caches="def test_cache():\n    assert max_retard([None]) is None\n    assert max_retard([3]) == 3\n")),
    X("Tous les bugs de la moyenne", "Attraper les trois versions cassées de moyenne_retard avec le moins de tests possible (au moins 2).",
      "Une liste vide, et une liste avec un None.", MOY + VIDE,
      MOY + "\n\ndef test_vide():\n    assert moyenne_retard([]) == 0\n\n\ndef test_none():\n    assert moyenne_retard([10, None, 20]) == 15\n",
      "Deux cas limites bien choisis valent mieux que dix cas normaux.",
      ex(MOY + "\n\ndef test_vide():\n    assert moyenne_retard([]) == 0\n\n\ndef test_none():\n    assert moyenne_retard([10, None, 20]) == 15\n", "Bravo.", fonction="moyenne_retard", mutants=M_MOY, min_tests=2)),
]

# ---------------------------------------------------------------- 912 : approx
TAUX = "def taux_retard(nb_retards, nb_livraisons):\n    return nb_retards / nb_livraisons\n"
C912 = PRIX + "\n\n" + TAUX + '''

def test_egalite_stricte():
    assert prix_livraison(30) == 8


def test_avec_approx():
    assert prix_livraison(30) == pytest.approx(8)


def test_taux():
    assert taux_retard(1, 3) == pytest.approx(0.333, abs=0.001)'''
C912 = "import pytest\n\n\n" + C912
L912 = lecon(912, E2, 2, "Comment tester des nombres à virgule ?", "pytest.approx",
    "En Python, 0.1 * 30 ne vaut pas exactement 3 : l'ordinateur range les nombres à virgule avec une toute petite erreur, et 5 + 0.1 * 30 donne 8.000000000000002. "
    "Un test avec == échoue alors pour rien. pytest.approx compare « à peu près » : à une toute petite différence près. Avec abs=0.001, on choisit soi-même la tolérance. "
    "Dès qu'il y a une division, une moyenne ou un modèle, on compare avec approx.",
    "Les leçons précédentes.",
    "pytest.approx pour comparer des nombres à virgule, et la tolérance abs.",
    C912,
    EXP(C912, {"test_egalite_stricte": E("Échec, alors que la fonction est juste : obtenu 8.000000000000002, attendu 8.", [("8.000000000000002", "la petite erreur des nombres à virgule")],
                                         "on croirait à un bug qui n'existe pas."),
               "test_avec_approx": E("Le même test avec approx : il réussit.", [("pytest.approx(8)", "« environ 8 », à une infime différence près")], "le test échouerait pour rien."),
               "test_taux": E("1 sur 3 vaut 0,3333… : avec abs=0.001, 0.333 suffit.", [("abs=0.001", "la différence permise, en valeur absolue")], "il faudrait écrire 0.3333333333333333.")}),
    [D("0.1 + 0.2", "== 0.3 ?", "Que répond Python ?",
       [("True", "Non : 0.1 + 0.2 vaut 0.30000000000000004."), ("False", "Oui. D'où pytest.approx."), ("Une erreur", "Non.")], 1),
     D("assert 2 / 3 == pytest.approx(0.67)", "Avec la tolérance par défaut (très petite)", "Le test réussit-il ?",
       [("Oui", "Non : 0.6666… et 0.67 diffèrent de 0.003, bien plus que la tolérance par défaut."), ("Non : il faut abs=0.01", "Oui."), ("Une erreur", "Non.")], 1),
     D("On compare deux entiers : prix d'un colis vide, 5.", "Faut-il approx ?", "Qu'en pense-t-on ?",
       [("Oui, toujours", "Pas besoin : les entiers sont exacts."), ("Non, == suffit pour des entiers", "Oui : approx sert aux nombres à virgule."), ("Ça ne marche pas avec approx", "Si, mais c'est inutile.")], 1)],
    C(C912, [(1, "pytest", "Il faut importer la bibliothèque."), (17, "approx", "La fonction de pytest qui compare à peu près."), (21, "abs", "Le nom de la tolérance absolue."),
             (21, "0.333", "La valeur attendue, arrondie.")],
      "Compléter les comparaisons approchées.", "C'est juste : avec approx, plus de faux échecs."),
    [R("Ce test échoue alors que la fonction est juste. Utiliser pytest.approx.", "import pytest\n\n\n" + PRIX + "\n\ndef test_30_kg():\n    assert prix_livraison(30) == 8\n",
       ex("import pytest\n\n\n" + PRIX + "\n\ndef test_30_kg():\n    assert prix_livraison(30) == pytest.approx(8)\n", "Réparé : le test compare maintenant à peu près.", requis=[(r"approx", "Utiliser pytest.approx.")])),
     R("Le test du taux échoue : 0.67 est trop loin de 2/3 pour la tolérance par défaut. Donner une tolérance de 0.01.", "import pytest\n\n\n" + TAUX + "\n\ndef test_deux_sur_trois():\n    assert taux_retard(2, 3) == pytest.approx(0.67)\n",
       ex("import pytest\n\n\n" + TAUX + "\n\ndef test_deux_sur_trois():\n    assert taux_retard(2, 3) == pytest.approx(0.67, abs=0.01)\n", "Réparé : on choisit la tolérance selon ce qui compte pour le métier."))],
    {"consigne": "moyenne_ponderee(retards, poids) fait la moyenne des retards pondérée par les poids des colis. Écrire deux tests avec approx : retards [10, 20] et poids [1, 2] donnent 16.67 (à 0.01 près) ; "
                 "retards [0.1, 0.2] et poids [1, 1] donnent 0.15.",
     "code": "import pytest\n\n\ndef moyenne_ponderee(retards, poids):\n    return sum(r * p for r, p in zip(retards, poids)) / sum(poids)\n" + VIDE,
     "indices": ["assert moyenne_ponderee([10, 20], [1, 2]) == pytest.approx(16.67, abs=0.01)", "assert moyenne_ponderee([0.1, 0.2], [1, 1]) == pytest.approx(0.15)"],
     "exercice": ex("import pytest\n\n\ndef moyenne_ponderee(retards, poids):\n    return sum(r * p for r, p in zip(retards, poids)) / sum(poids)\n"
                    "\n\ndef test_ponderee():\n    assert moyenne_ponderee([10, 20], [1, 2]) == pytest.approx(16.67, abs=0.01)\n\n\ndef test_petits_nombres():\n    assert moyenne_ponderee([0.1, 0.2], [1, 1]) == pytest.approx(0.15)\n",
                    "C'est juste.", min_tests=2, requis=[(r"approx", "Comparer avec pytest.approx.")], fonction="moyenne_ponderee",
                    mutants=[{"nom": "moyenne simple, sans les poids", "code": "def moyenne_ponderee(retards, poids):\n    return sum(retards) / len(retards)\n"}])},
    but={"phrase": "Comparer des prix et des taux sans être piégé par les nombres à virgule.", "explication": "pytest.approx compare à une petite tolérance près.",
         "etapes": [{"ligne": ligne_test(C912, "test_egalite_stricte"), "texte": "voir == échouer pour rien", "court": "=="}, {"ligne": ligne_test(C912, "test_avec_approx"), "texte": "comparer avec approx", "court": "approx"}]})

IMP = "import pytest\n\n\n"
S912 = [
    X("Un prix avec approx", "Écrire test_30_kg : prix_livraison(30) vaut 8, comparé avec pytest.approx.", "assert prix_livraison(30) == pytest.approx(8)", IMP + PRIX + VIDE,
      IMP + PRIX + "\n\ndef test_30_kg():\n    assert prix_livraison(30) == pytest.approx(8)\n", "Sans approx, ce test échouerait : 8.000000000000002.",
      ex(IMP + PRIX + "\n\ndef test_30_kg():\n    assert prix_livraison(30) == pytest.approx(8)\n", "Juste.", requis=[(r"approx", "Utiliser approx."), (r"prix_livraison\(30\)", "Tester 30 kg.")])),
    X("Un tiers", "Écrire test_un_tiers : taux_retard(1, 3) vaut 0.33 à 0.01 près.", "pytest.approx(0.33, abs=0.01)", IMP + TAUX + VIDE,
      IMP + TAUX + "\n\ndef test_un_tiers():\n    assert taux_retard(1, 3) == pytest.approx(0.33, abs=0.01)\n", "La tolérance dit la précision qui compte vraiment pour le métier.",
      ex(IMP + TAUX + "\n\ndef test_un_tiers():\n    assert taux_retard(1, 3) == pytest.approx(0.33, abs=0.01)\n", "Juste.", requis=[(r"abs\s*=", "Donner une tolérance avec abs=.")])),
    X("Une liste à peu près", "approx marche aussi sur une liste. Écrire test_taux_par_jour : taux_par_jour([1, 2], [3, 3]) vaut environ [0.333, 0.667], à 0.001 près.",
      "assert taux_par_jour(…) == pytest.approx([0.333, 0.667], abs=0.001)",
      IMP + "def taux_par_jour(retards, livraisons):\n    return [r / n for r, n in zip(retards, livraisons)]\n" + VIDE,
      IMP + "def taux_par_jour(retards, livraisons):\n    return [r / n for r, n in zip(retards, livraisons)]\n\n\ndef test_taux_par_jour():\n    assert taux_par_jour([1, 2], [3, 3]) == pytest.approx([0.333, 0.667], abs=0.001)\n",
      "Une liste, un dictionnaire, un tableau NumPy : approx les compare tous, case par case.",
      ex(IMP + "def taux_par_jour(retards, livraisons):\n    return [r / n for r, n in zip(retards, livraisons)]\n\n\ndef test_taux_par_jour():\n    assert taux_par_jour([1, 2], [3, 3]) == pytest.approx([0.333, 0.667], abs=0.001)\n",
         "Juste.", requis=[(r"approx\(\[", "Comparer toute la liste avec approx.")])),
    X("Le bug caché par l'arrondi", "Une version cassée de taux_retard inverse la division (livraisons / retards). Écrire un test avec approx qui l'attrape.",
      "taux_retard(1, 4) doit valoir 0.25 ; la version cassée donne 4.", IMP + TAUX + VIDE,
      IMP + TAUX + "\n\ndef test_un_quart():\n    assert taux_retard(1, 4) == pytest.approx(0.25)\n", "approx tolère les toutes petites erreurs, pas les grosses : le bug est bien attrapé.",
      ex(IMP + TAUX + "\n\ndef test_un_quart():\n    assert taux_retard(1, 4) == pytest.approx(0.25)\n", "Juste.", fonction="taux_retard",
         mutants=[{"nom": "division à l'envers", "code": "def taux_retard(nb_retards, nb_livraisons):\n    return nb_livraisons / nb_retards\n"}])),
    X("Une tolérance trop large", "Ce test passe sur la version cassée (qui arrondit à 0.3), car la tolérance est trop large. Resserre-la à 0.001.",
      "abs=0.001", IMP + TAUX + "\n\ndef test_un_tiers():\n    assert taux_retard(1, 3) == pytest.approx(0.333, abs=0.1)\n",
      IMP + TAUX + "\n\ndef test_un_tiers():\n    assert taux_retard(1, 3) == pytest.approx(0.333, abs=0.001)\n", "Une tolérance trop large laisse passer les vrais bugs : on la choisit au plus juste.",
      ex(IMP + TAUX + "\n\ndef test_un_tiers():\n    assert taux_retard(1, 3) == pytest.approx(0.333, abs=0.001)\n", "Juste.", fonction="taux_retard",
         mutants=[{"nom": "arrondit à 1 décimale", "code": "def taux_retard(nb_retards, nb_livraisons):\n    return round(nb_retards / nb_livraisons, 1)\n"}])),
    X("La moyenne des poids", "Écrire poids_moyen(poids), qui renvoie la moyenne arrondie à 2 décimales, et deux tests avec approx : [1, 2, 2] donne 1.67 ; [0.1, 0.2] donne 0.15.",
      "return round(sum(poids) / len(poids), 2)", IMP.rstrip("\n") + "\n" + VIDE,
      IMP + "def poids_moyen(poids):\n    return round(sum(poids) / len(poids), 2)\n\n\ndef test_trois():\n    assert poids_moyen([1, 2, 2]) == pytest.approx(1.67)\n\n\ndef test_petits():\n    assert poids_moyen([0.1, 0.2]) == pytest.approx(0.15)\n",
      "Même un résultat arrondi se compare avec approx : 0.15 n'est pas exactement représentable en machine.",
      ex(IMP + "def poids_moyen(poids):\n    return round(sum(poids) / len(poids), 2)\n\n\ndef test_trois():\n    assert poids_moyen([1, 2, 2]) == pytest.approx(1.67)\n\n\ndef test_petits():\n    assert poids_moyen([0.1, 0.2]) == pytest.approx(0.15)\n",
         "Bravo.", min_tests=2, caches="def test_cache():\n    assert poids_moyen([3, 4]) == pytest.approx(3.5)\n")),
]

# ---------------------------------------------------------------- 913 : raises
VERIF = 'def verifier_poids(poids):\n    if poids < 0:\n        raise ValueError("un poids ne peut pas être négatif")\n    if poids > 2000:\n        raise ValueError("trop lourd pour un camion")\n    return poids\n'
C913 = IMP + VERIF + '''

def test_poids_normal():
    assert verifier_poids(120) == 120


def test_poids_negatif():
    with pytest.raises(ValueError):
        verifier_poids(-5)


def test_trop_lourd():
    with pytest.raises(ValueError, match="trop lourd"):
        verifier_poids(5000)'''
M_VERIF = [{"nom": "accepte les poids négatifs", "code": 'def verifier_poids(poids):\n    if poids > 2000:\n        raise ValueError("trop lourd pour un camion")\n    return poids\n'},
           {"nom": "accepte les colis trop lourds", "code": 'def verifier_poids(poids):\n    if poids < 0:\n        raise ValueError("un poids ne peut pas être négatif")\n    return poids\n'},
           {"nom": "mauvais message pour les trop lourds", "code": 'def verifier_poids(poids):\n    if poids < 0:\n        raise ValueError("un poids ne peut pas être négatif")\n    if poids > 2000:\n        raise ValueError("un poids ne peut pas être négatif")\n    return poids\n'}]
M_LIM = [{"nom": "refuse 0 kg", "code": 'def verifier_poids(poids):\n    if poids <= 0:\n        raise ValueError("un poids ne peut pas être négatif")\n    if poids > 2000:\n        raise ValueError("trop lourd pour un camion")\n    return poids\n'},
         {"nom": "refuse 2000 kg tout pile", "code": 'def verifier_poids(poids):\n    if poids < 0:\n        raise ValueError("un poids ne peut pas être négatif")\n    if poids >= 2000:\n        raise ValueError("trop lourd pour un camion")\n    return poids\n'}]
L913 = lecon(913, E2, 3, "Comment vérifier qu'une erreur est bien levée ?", "pytest.raises, match",
    "Une bonne fonction refuse les données impossibles : un poids négatif doit lever une erreur, pas passer en silence. Mais comment tester qu'une erreur arrive ? "
    "Avec with pytest.raises(ValueError): le test réussit si le code en dessous lève bien une ValueError, et échoue s'il n'en lève pas. "
    "match= vérifie en plus le message, pour être sûr que c'est la bonne erreur.",
    "raise ValueError (étape « La qualité des données ») et les leçons précédentes.",
    "with pytest.raises(…) pour tester une erreur, et match= pour vérifier son message.",
    C913,
    EXP(C913, {"test_poids_normal": E("Un poids normal passe et revient tel quel.", [], "on ne saurait pas si la fonction laisse passer les bons poids."),
               "test_poids_negatif": E("Un poids négatif doit lever une ValueError : c'est le cas, le test réussit.", [("with pytest.raises(ValueError):", "réussit seulement si le bloc lève cette erreur")],
                                       "une fonction qui accepte -5 kg passerait."),
               "test_trop_lourd": E("Trop lourd : une ValueError, et son message contient bien « trop lourd ».", [("match=", "un morceau du message attendu")],
                                    "une erreur avec un mauvais message passerait aussi.")}),
    [D("verifier_poids(-5) lève ValueError.", "with pytest.raises(ValueError): verifier_poids(-5)", "Le test réussit-il ?",
       [("Oui", "Oui : l'erreur attendue est arrivée."), ("Non, une erreur fait toujours échouer un test", "Non : pytest.raises l'attend."), ("Ça dépend du message", "Non : sans match, seul le type compte.")], 0),
     D("La fonction est cassée : elle accepte -5 et renvoie -5.", "with pytest.raises(ValueError): verifier_poids(-5)", "Que dit pytest ?",
       [("Réussi", "Non."), ("Échoué : DID NOT RAISE", "Oui : l'erreur attendue n'est pas venue."), ("Une ValueError", "Non.")], 1),
     D("La fonction lève une TypeError au lieu d'une ValueError.", "pytest.raises(ValueError)", "Que se passe-t-il ?",
       [("Le test réussit", "Non : ce n'est pas la bonne erreur."), ("Le test échoue, avec la TypeError", "Oui : pytest.raises vérifie le type."), ("Rien", "Non.")], 1)],
    C(C913, [(14, "120", "Un poids normal."), (18, "raises", "La fonction de pytest qui attend une erreur."), (23, "ValueError", "Le type d'erreur attendu."), (23, "match", "Le paramètre qui vérifie le message.")],
      "Compléter les tests d'erreurs.", "C'est juste : la fonction refuse bien les poids impossibles."),
    [R("Ce test plante au lieu de vérifier l'erreur : l'appel n'est pas dans un bloc pytest.raises.", IMP + VERIF + "\n\ndef test_poids_negatif():\n    verifier_poids(-5)\n",
       ex(IMP + VERIF + "\n\ndef test_poids_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-5)\n", "Réparé : l'erreur est attendue, donc le test réussit.",
          fonction="verifier_poids", mutants=M_VERIF[:1])),
     R("La fonction accepte les poids négatifs : la réparer (le test est juste).", IMP + M_VERIF[0]["code"] + "\n\ndef test_poids_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-5)\n",
       ex(IMP + VERIF + "\n\ndef test_poids_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-5)\n", "Réparé : un poids négatif lève maintenant une erreur.",
          caches="def test_cache():\n    with pytest.raises(ValueError):\n        verifier_poids(-0.5)\n    assert verifier_poids(0) == 0\n"))],
    {"consigne": "Écrire les tests de verifier_poids qui attrapent ses cinq versions cassées : elle accepte les poids négatifs, ou les colis trop lourds, ou donne le mauvais message, ou refuse 0 kg, ou refuse 2000 kg tout pile (les deux sont autorisés).",
     "code": IMP + VERIF + VIDE,
     "indices": ["Un test avec pytest.raises pour -5.", "Un test avec pytest.raises(ValueError, match=\"trop lourd\") pour 5000.", "Et deux tests sans erreur : verifier_poids(0) == 0 et verifier_poids(2000) == 2000."],
     "exercice": ex(IMP + VERIF + "\n\ndef test_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-5)\n\n\ndef test_trop_lourd():\n    with pytest.raises(ValueError, match=\"trop lourd\"):\n        verifier_poids(5000)\n"
                    "\n\ndef test_zero():\n    assert verifier_poids(0) == 0\n\n\ndef test_pile_2000():\n    assert verifier_poids(2000) == 2000\n",
                    "C'est juste : les erreurs, leurs messages, et les deux limites autorisées.", fonction="verifier_poids", mutants=M_VERIF + M_LIM, min_tests=4)},
    but={"phrase": "Vérifier que verifier_poids refuse bien les poids impossibles, avec le bon message.", "explication": "pytest.raises réussit seulement si l'erreur attendue arrive.",
         "etapes": [{"ligne": ligne_test(C913, "test_poids_negatif"), "texte": "un poids négatif est refusé", "court": "raises"},
                    {"ligne": ligne_test(C913, "test_trop_lourd"), "texte": "le bon message", "court": "match"}]})

S913 = [
    X("Le poids négatif", "Écrire test_negatif : verifier_poids(-1) doit lever une ValueError.", "with pytest.raises(ValueError):", IMP + VERIF + VIDE,
      IMP + VERIF + "\n\ndef test_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-1)\n", "Le bloc with contient seulement l'appel qui doit planter.",
      ex(IMP + VERIF + "\n\ndef test_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-1)\n", "Juste.", fonction="verifier_poids", mutants=M_VERIF[:1])),
    X("Le bon message", "Écrire test_trop_lourd : verifier_poids(3000) lève une ValueError dont le message contient « trop lourd ».", "pytest.raises(ValueError, match=\"trop lourd\")", IMP + VERIF + VIDE,
      IMP + VERIF + "\n\ndef test_trop_lourd():\n    with pytest.raises(ValueError, match=\"trop lourd\"):\n        verifier_poids(3000)\n", "match vérifie qu'on a bien la bonne erreur, pas une autre ValueError.",
      ex(IMP + VERIF + "\n\ndef test_trop_lourd():\n    with pytest.raises(ValueError, match=\"trop lourd\"):\n        verifier_poids(3000)\n", "Juste.", fonction="verifier_poids", mutants=M_VERIF[1:])),
    X("La limite autorisée", "2000 kg tout pile est autorisé. Écrire test_pile_2000 : verifier_poids(2000) renvoie 2000, sans erreur.", "assert verifier_poids(2000) == 2000", IMP + VERIF + VIDE,
      IMP + VERIF + "\n\ndef test_pile_2000():\n    assert verifier_poids(2000) == 2000\n", "Tester l'erreur ne suffit pas : on vérifie aussi que la limite elle-même passe.",
      ex(IMP + VERIF + "\n\ndef test_pile_2000():\n    assert verifier_poids(2000) == 2000\n", "Juste.", fonction="verifier_poids",
         mutants=[{"nom": ">= 2000 au lieu de > 2000", "code": 'def verifier_poids(poids):\n    if poids < 0:\n        raise ValueError("un poids ne peut pas être négatif")\n    if poids >= 2000:\n        raise ValueError("trop lourd pour un camion")\n    return poids\n'}])),
    X("Ajouter l'erreur", "lire_minutes(texte) transforme « 15 » en 15. Elle doit lever une ValueError quand le texte est vide. Le test est écrit : compléter la fonction.",
      "if texte == \"\": raise ValueError(\"texte vide\")", IMP + "def lire_minutes(texte):\n    return int(texte)\n\n\ndef test_vide():\n    with pytest.raises(ValueError, match=\"vide\"):\n        lire_minutes(\"\")\n",
      IMP + "def lire_minutes(texte):\n    if texte == \"\":\n        raise ValueError(\"texte vide\")\n    return int(texte)\n\n\ndef test_vide():\n    with pytest.raises(ValueError, match=\"vide\"):\n        lire_minutes(\"\")\n",
      "int(\"\") lève déjà une ValueError, mais avec un message obscur : match oblige à donner un message clair.",
      ex(IMP + "def lire_minutes(texte):\n    if texte == \"\":\n        raise ValueError(\"texte vide\")\n    return int(texte)\n\n\ndef test_vide():\n    with pytest.raises(ValueError, match=\"vide\"):\n        lire_minutes(\"\")\n",
         "Juste.", caches="def test_cache():\n    assert lire_minutes(\"15\") == 15\n")),
    X("Le bon type d'erreur", "diviser_tournee(colis, camions) doit lever une ValueError quand il n'y a aucun camion (au lieu de la ZeroDivisionError de Python). Écrire la fonction et son test.",
      "if camions == 0: raise ValueError(\"aucun camion\") ; return colis / camions", IMP.rstrip("\n") + "\n" + VIDE,
      IMP + "def diviser_tournee(colis, camions):\n    if camions == 0:\n        raise ValueError(\"aucun camion\")\n    return colis / camions\n\n\ndef test_aucun_camion():\n    with pytest.raises(ValueError):\n        diviser_tournee(10, 0)\n",
      "Une erreur avec un message du métier (« aucun camion ») est bien plus utile qu'une division par zéro.",
      ex(IMP + "def diviser_tournee(colis, camions):\n    if camions == 0:\n        raise ValueError(\"aucun camion\")\n    return colis / camions\n\n\ndef test_aucun_camion():\n    with pytest.raises(ValueError):\n        diviser_tournee(10, 0)\n",
         "Juste.", caches="def test_cache():\n    assert diviser_tournee(10, 2) == 5\n    with pytest.raises(ValueError):\n        diviser_tournee(3, 0)\n")),
    X("Tous les bugs de verifier_poids", "Attraper les trois versions cassées de verifier_poids avec au moins 2 tests.", "Un test pour -5, un test avec match pour 5000.", IMP + VERIF + VIDE,
      IMP + VERIF + "\n\ndef test_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-5)\n\n\ndef test_trop_lourd():\n    with pytest.raises(ValueError, match=\"trop lourd\"):\n        verifier_poids(5000)\n",
      "Tester les erreurs, c'est tester la moitié du travail d'une fonction.",
      ex(IMP + VERIF + "\n\ndef test_negatif():\n    with pytest.raises(ValueError):\n        verifier_poids(-5)\n\n\ndef test_trop_lourd():\n    with pytest.raises(ValueError, match=\"trop lourd\"):\n        verifier_poids(5000)\n",
         "Bravo.", fonction="verifier_poids", mutants=M_VERIF, min_tests=2)),
]

LECONS = [L901, L902, L903, L911, L912, L913]
EXOS = {901: S901, 902: S902, 903: S903, 911: S911, 912: S912, 913: S913}
