"""Leçons 131 à 134 : la méthode, renvoyer, les paramètres, ce que voit une fonction."""
from commun_fn import E, D, ex, methode, C, R, X, MODULE

ETAPE = 3


def L(id_, numero, titre, intro, deja, nouveau, code, explications, deviner, completer, reparer, ecrire, **k):
    return {"id": id_, "module": MODULE, "etape": ETAPE, "numero": numero, "titre": titre, "intro": intro, "deja": deja,
            "nouveau": nouveau, "code": code, "explications": explications, "deviner": deviner, "completer": completer,
            "reparer": reparer, "ecrire": ecrire, **k}


# ---------------------------------------------------------------- 131 : la méthode en 4 étapes
C131 = '''# 1. Elle reçoit : une liste de retards et un seuil
# 2. Elle renvoie : combien de retards dépassent le seuil
# 3. Mes exemples :
#    compter_retards([12, 0, 25], 10) == 2
#    compter_retards([], 10) == 0
# 4. Les étapes : partir de 0, regarder chaque retard, ajouter 1 s'il dépasse
def compter_retards(retards, seuil):
    n = 0
    for r in retards:
        if r > seuil:
            n = n + 1
    return n

print(compter_retards([12, 0, 25], 10))'''

S131_R1 = '''# 3. Mes exemples :
#    compter_retards([12, 0, 25], 10) == 2
#    compter_retards([10, 11], 10) == 1
def compter_retards(retards, seuil):
    n = 0
    for r in retards:
        if r > seuil:
            n = n + 1
    return n

print(compter_retards([10, 11], 10))'''

S131_E = '''# 1. Elle reçoit : une liste de retards
# 2. Elle renvoie : le plus grand retard, ou 0 si la liste est vide
# 3. Mes exemples :
#    retard_max([12, 0, 25]) == 25
#    retard_max([]) == 0
# 4. Les étapes : partir de 0, regarder chaque retard, garder le plus grand vu jusqu'ici
def retard_max(retards):
    plus_grand = 0
    for r in retards:
        if r > plus_grand:
            plus_grand = r
    return plus_grand'''

L131 = L(131, 1, "Comment écrire une fonction sans partir de rien ?",
    "Devant une page vide, on ne commence pas par def. On répond d'abord à 4 questions : que reçoit la fonction, que renvoie-t-elle, "
    "deux exemples calculés à la main, puis les étapes en français. Le code vient en dernier, presque tout seul. "
    "Et les exemples deviennent des tests : l'appli les essaie sur la fonction.",
    "def, return, les boucles et les conditions (leçon « Comment réutiliser mon calcul ? »).",
    "Une méthode en 4 étapes pour écrire n'importe quelle fonction, et des exemples qui servent de tests.",
    C131,
    {"7": E("On écrit def seulement maintenant : les étapes 1 et 2 ont déjà donné le nom et les paramètres.",
            [("compter_retards", "un nom qui dit ce qu'elle renvoie (étape 2)"), ("(retards, seuil)", "ce qu'elle reçoit (étape 1), dans l'ordre où on les donnera"),
             ("les lignes #", "des commentaires : Python les ignore, mais ils gardent la trace de la réflexion menée avant de coder")],
            "les lignes décalées n'ont pas de début, et Python refuse le code."),
     "8": E("Étape 4, « partir de 0 » : le compteur.", [("n = 0", "une variable de la fonction : elle n'existe que pendant l'appel")],
            "n + 1 plante plus bas : n n'existe pas."),
     "9": E("« Regarder chaque retard » : une boucle sur ce que la fonction a reçu.", [("retards", "la liste donnée au moment de l'appel")],
            "on ne regarde aucun retard : n reste à 0."),
     "10": E("« S'il dépasse » : la condition.", [("r > seuil", "strictement plus grand : un retard de 10 pile ne compte pas")],
             "tous les retards seraient comptés."),
     "11": E("« Ajouter 1 ».", [("n = n + 1", "le compteur grandit d'un")], "n reste à 0."),
     "12": E("Étape 2 : on renvoie le nombre trouvé.", [("return n", "après la boucle, pas dedans : sinon la fonction s'arrêterait au premier retard")],
             "la fonction renvoie None, c'est-à-dire rien."),
     "14": E("On vérifie le premier exemple de l'étape 3 : on attend 2.", [("compter_retards([12, 0, 25], 10)", "12 et 25 dépassent 10, pas 0")],
             "la fonction existe, mais personne ne l'appelle : rien ne s'affiche.")},
    [D("Les exemples de l'étape 3 disent : compter_retards([12, 0, 25], 10) == 2.", "compter_retards([10, 11], 10)", "Que renvoie la fonction ?",
       [("2", "Non : 10 n'est pas plus grand que 10."), ("1", "Oui : seul 11 dépasse. Un bon exemple teste aussi ce cas limite."), ("0", "Non : 11 dépasse bien 10.")], 1),
     D("On place return n dans la boucle, juste sous n = n + 1.", "compter_retards([12, 0, 25], 10)", "Que renvoie-t-elle ?",
       [("2", "Non : return arrête la fonction tout de suite."), ("1", "Oui : dès le premier retard qui dépasse, return arrête tout. L'exemple « == 2 » l'aurait montré."),
        ("None", "Non : elle renvoie bien quelque chose, mais trop tôt.")], 1),
     D("On a déjà un exemple : compter_retards([12, 0, 25], 10) == 2.", "compter_retards([], 10) == 0", "Pourquoi ajouter cet exemple avec une liste vide ?",
       [("Pour rien, c'est le même calcul", "Non : les cas vides font souvent planter une fonction."),
        ("Pour tester un cas limite", "Oui : une liste vide, une valeur pile égale au seuil, un nombre négatif… c'est là que se cachent les bugs."),
        ("Parce que Python l'exige", "Non : Python ne lit pas les commentaires. Ici, c'est l'appli qui lit les exemples pour tester.")], 1)],
    C(C131, [(8, "0"), (9, "retards"), (10, ">"), (12, "return")],
      "Les 4 étapes sont écrites. Compléter le code qui les traduit.",
      ["Premier trou : « partir de 0 ».", "Deuxième trou : la liste reçue, qu'on regarde retard par retard.", "Troisième trou : « s'il dépasse ».",
       "Quatrième trou : quel mot donne le résultat à la ligne qui appelle ?"],
      "C'est juste : chaque ligne du code vient d'une phrase de l'étape 4."),
    [R("Les exemples de l'étape 3 sont justes, mais la fonction ne les respecte pas. Cliquer sur Vérifier : l'appli essaie les exemples et dit lequel échoue.",
       '''# 3. Mes exemples :
#    compter_retards([12, 0, 25], 10) == 2
#    compter_retards([10, 11], 10) == 1
def compter_retards(retards, seuil):
    n = 0
    for r in retards:
        if r >= seuil:
            n = n + 1
    return n

print(compter_retards([10, 11], 10))''',
       ex(S131_R1, "Réparé : 10 pile ne dépasse pas 10. C'est l'exemple avec un cas limite qui a trouvé le bug.",
          tests=["compter_retards([12, 0, 25], 10)", "compter_retards([10, 11], 10)", "compter_retards([10], 10)"], exemples=("compter_retards", 2)),
       S131_R1),
     R("Cette fonction répond 1 alors qu'on attend 2. Avancer ligne par ligne : regarder quand elle s'arrête.",
       '''def compter_retards(retards, seuil):
    n = 0
    for r in retards:
        if r > seuil:
            n = n + 1
        return n

print(compter_retards([12, 0, 25], 10))''',
       ex(C131.split("\n", 6)[6], "Réparé : return se place après la boucle, quand tous les retards ont été regardés.",
          tests=[{"appel": "compter_retards([12, 0, 25], 10)", "aide": "return est décalé dans la boucle : la fonction s'arrête après le premier retard."},
                 "compter_retards([0, 12], 10)", "compter_retards([], 10)"]),
       C131.split("\n", 6)[6])],
    {"consigne": "Écrire retard_max(retards), qui renvoie le plus grand retard de la liste, ou 0 si la liste est vide. "
                 "Suivre les 4 étapes : compléter les commentaires, écrire au moins 2 exemples (dont la liste vide), puis le code.",
     "code": methode(exemples=["retard_max([12, 0, 25]) == 25", "retard_max([]) == "], sig="def retard_max(retards):"),
     "indices": ["Étape 3 : compléter retard_max([]) == 0. C'est le cas limite.",
                 "Étape 4 : partir de 0, regarder chaque retard, garder le plus grand vu jusqu'ici.",
                 "Dans la boucle : if r > plus_grand: plus_grand = r. Puis return plus_grand, après la boucle."],
     "solution": S131_E,
     "exercice": ex(S131_E, "C'est juste : les exemples passent, et les miens aussi.",
                    tests=["retard_max([12, 0, 25])", "retard_max([5])", "retard_max([])", "retard_max([0, 0, 3])"], exemples=("retard_max", 2))})

S131 = [
    X(1, "Facile", "Le prix d'une livraison",
      "Une livraison coûte 5 € de prise en charge, plus 0,8 € par km. Les étapes 1, 2 et 4 sont écrites. Ajouter un deuxième exemple à l'étape 3, puis écrire le corps de prix_livraison(km).",
      "Le calcul est dans l'étape 4. Pour l'exemple : prix_livraison(100) == 85.0.",
      methode("une distance en km", "le prix en euros", ["prix_livraison(10) == 13.0", ""], "5 € fixes, plus 0.8 fois les km", "def prix_livraison(km):"),
      methode("une distance en km", "le prix en euros", ["prix_livraison(10) == 13.0", "prix_livraison(100) == 85.0"], "5 € fixes, plus 0.8 fois les km",
              "def prix_livraison(km):", "    return 5 + 0.8 * km"),
      "Avec les étapes écrites, le code tient en une ligne. C'est souvent le cas quand on a bien réfléchi avant.",
      ex(methode("", "", [], "", "def prix_livraison(km):", "    return 5 + 0.8 * km"), "Juste.", tests=["prix_livraison(10)", "prix_livraison(100)", "prix_livraison(0)"],
         exemples=("prix_livraison", 2))),
    X(2, "Facile", "Des minutes en heures",
      "Écrire en_heures(minutes), qui renvoie la durée en heures. Écrire d'abord deux exemples à l'étape 3, dont un avec 90 minutes.",
      "90 minutes font 1.5 heure. Le calcul : minutes / 60.",
      methode("une durée en minutes", "la même durée en heures", ["", ""], "diviser par 60", "def en_heures(minutes):"),
      methode("une durée en minutes", "la même durée en heures", ["en_heures(90) == 1.5", "en_heures(30) == 0.5"], "diviser par 60",
              "def en_heures(minutes):", "    return minutes / 60"),
      "Deux exemples simples suffisent pour vérifier la formule.",
      ex(methode("", "", [], "", "def en_heures(minutes):", "    return minutes / 60"), "Juste.", tests=["en_heures(90)", "en_heures(30)", "en_heures(0)"],
         exemples=("en_heures", 2))),
    X(3, "Moyen", "Une moyenne qui ne plante pas",
      "Écrire moyenne(retards) : la moyenne des retards, ou 0 si la liste est vide. Remplir les 4 étapes avant d'écrire le code.",
      "Le cas limite, c'est la liste vide : sans if, len vaut 0 et Python divise par zéro.",
      methode(sig="def moyenne(retards):"),
      methode("une liste de retards", "leur moyenne, ou 0 si la liste est vide", ["moyenne([10, 20]) == 15.0", "moyenne([]) == 0"],
              "si la liste est vide, renvoyer 0 ; sinon la somme divisée par le nombre", "def moyenne(retards):",
              "    if len(retards) == 0:\n        return 0\n    return sum(retards) / len(retards)"),
      "Un cas limite écrit dans les exemples, c'est un bug évité avant même de lancer le code.",
      ex(methode("", "", [], "", "def moyenne(retards):", "    if len(retards) == 0:\n        return 0\n    return sum(retards) / len(retards)"), "Juste.",
         tests=["moyenne([10, 20])", "moyenne([])", "moyenne([7])"], exemples=("moyenne", 2))),
    X(4, "Moyen", "Combien de livraisons pour une ville",
      "Écrire compter_ville(villes, ville) : combien de fois la ville apparaît dans la liste villes. Suivre les 4 étapes.",
      "Exemple : compter_ville([\"Reims\", \"Lille\", \"Reims\"], \"Reims\") == 2. Une boucle, un if, un compteur.",
      methode(sig="def compter_ville(villes, ville):"),
      methode("une liste de villes et une ville", "le nombre de fois où cette ville apparaît",
              ['compter_ville(["Reims", "Lille", "Reims"], "Reims") == 2', 'compter_ville([], "Reims") == 0'],
              "partir de 0, regarder chaque ville, ajouter 1 si c'est la bonne", "def compter_ville(villes, ville):",
              "    n = 0\n    for v in villes:\n        if v == ville:\n            n = n + 1\n    return n"),
      "Même squelette que compter_retards : seul le test du if change. Beaucoup de fonctions se ressemblent.",
      ex(methode("", "", [], "", "def compter_ville(villes, ville):", "    n = 0\n    for v in villes:\n        if v == ville:\n            n = n + 1\n    return n"), "Juste.",
         tests=['compter_ville(["Reims", "Lille", "Reims"], "Reims")', 'compter_ville(["Lyon"], "Reims")', 'compter_ville([], "Lille")'],
         exemples=("compter_ville", 2))),
    X(5, "Difficile", "La part de livraisons à l'heure",
      "Le service client veut la part des livraisons à l'heure (retard égal à 0), entre 0 et 1. Appeler la fonction part_a_l_heure. "
      "Elle renvoie 0 pour une liste vide. Page vide : il reste à remplir les 4 étapes et d'écrire toute la fonction.",
      "Exemple : part_a_l_heure([0, 12, 0, 5]) == 0.5. Compter les zéros, puis diviser par le nombre de livraisons.",
      methode(),
      methode("une liste de retards", "la part de retards égaux à 0, entre 0 et 1", ["part_a_l_heure([0, 12, 0, 5]) == 0.5", "part_a_l_heure([]) == 0"],
              "compter les 0, diviser par le nombre de retards, sauf si la liste est vide", "def part_a_l_heure(retards):",
              "    if not retards:\n        return 0\n    a_l_heure = 0\n    for r in retards:\n        if r == 0:\n            a_l_heure = a_l_heure + 1\n    return a_l_heure / len(retards)"),
      "Une part, c'est un compte divisé par un total. Le total peut être 0 : c'est le cas limite à prévoir.",
      ex(methode("", "", [], "", "def part_a_l_heure(retards):",
                 "    if not retards:\n        return 0\n    a_l_heure = 0\n    for r in retards:\n        if r == 0:\n            a_l_heure = a_l_heure + 1\n    return a_l_heure / len(retards)"),
         "Juste : le service client a son indicateur.", tests=["part_a_l_heure([0, 12, 0, 5])", "part_a_l_heure([])", "part_a_l_heure([3, 4])", "part_a_l_heure([0])"],
         exemples=("part_a_l_heure", 2))),
    X(6, "Difficile", "Le coût du carburant",
      "Écrire cout_carburant(km, conso_100, prix_litre) : le prix du carburant d'un trajet, arrondi à 2 décimales. conso_100 est la consommation en litres pour 100 km. "
      "Page vide : 4 étapes, puis la fonction.",
      "Exemple : 200 km à 30 L/100 km et 1,80 €/L : 200 × 30 / 100 = 60 litres, soit 108.0 €. Arrondir avec round(x, 2).",
      methode(),
      methode("une distance, une consommation aux 100 km et un prix au litre", "le coût en euros, arrondi à 2 décimales",
              ["cout_carburant(200, 30, 1.8) == 108.0", "cout_carburant(0, 30, 1.8) == 0"],
              "calculer les litres (km × conso / 100), multiplier par le prix, arrondir", "def cout_carburant(km, conso_100, prix_litre):",
              "    litres = km * conso_100 / 100\n    return round(litres * prix_litre, 2)"),
      "Découper le calcul en deux lignes (les litres, puis le prix) le rend lisible et facile à vérifier à la main.",
      ex(methode("", "", [], "", "def cout_carburant(km, conso_100, prix_litre):", "    litres = km * conso_100 / 100\n    return round(litres * prix_litre, 2)"),
         "Juste.", tests=["cout_carburant(200, 30, 1.8)", "cout_carburant(0, 30, 1.8)", "cout_carburant(155, 28.5, 1.92)"], exemples=("cout_carburant", 2))),
]

# ---------------------------------------------------------------- 132 : renvoyer plutôt qu'afficher
C132 = '''def resume(retards):
    plus_petit = min(retards)
    plus_grand = max(retards)
    moyenne = sum(retards) / len(retards)
    return plus_petit, plus_grand, moyenne

mini, maxi, moy = resume([12, 0, 25, 7])
print("Écart :", maxi - mini)
print("Moyenne :", moy)'''

S132_E = '''def stats_tournee(distances):
    total = sum(distances)
    n = len(distances)
    return total, n, total / n

total, n, moy = stats_tournee([95, 220, 110])
print(total)'''

L132 = L(132, 2, "Pourquoi renvoyer plutôt qu'afficher ?",
    "print montre un résultat à l'écran, puis il est perdu. return le donne au programme, qui peut s'en resservir : l'additionner, le comparer, "
    "le mettre dans un tableau. Une fonction de data renvoie presque toujours, et peut même renvoyer plusieurs valeurs d'un coup.",
    "Écrire une fonction avec def et return.",
    "La différence entre return et print, renvoyer plusieurs valeurs, et return qui arrête la fonction.",
    C132,
    {"1": E("Une fonction qui résume une liste de retards.", [("resume", "elle renverra trois nombres, pas un seul")], "rien n'est défini : resume(…) plante plus bas."),
     "2": E("Le plus petit retard.", [("min", "le minimum de la liste")], "plus_petit n'existe pas, et return plante."),
     "3": E("Le plus grand.", [("max", "le maximum")], "plus_grand n'existe pas."),
     "4": E("La moyenne.", [("sum / len", "la somme divisée par le nombre")], "moyenne n'existe pas."),
     "5": E("Renvoyer les trois résultats d'un coup.", [("return a, b, c", "Python les emballe dans un tuple : (0, 25, 11.0)"),
                                                      ("à savoir", "return termine la fonction : une ligne écrite après ne serait jamais lue")],
            "la fonction renvoie None : la ligne d'appel plante, car il n'y a rien à déballer."),
     "7": E("Appeler la fonction et déballe les trois valeurs dans trois noms.", [("mini, maxi, moy =", "le premier nom reçoit la première valeur, et ainsi de suite")],
            "mini, maxi et moy n'existent pas."),
     "8": E("Réutilise deux résultats pour calculer l'écart : c'est possible parce qu'ils ont été renvoyés.", [("maxi - mini", "25 − 0")],
            "l'écart ne s'affiche pas."),
     "9": E("Afficher la moyenne.", [("moy", "la troisième valeur renvoyée")], "la moyenne ne s'affiche pas.")},
    [D("def cout(km):\n    print(km * 0.8)", "x = cout(100)", "Que vaut x ?",
       [("80.0", "Non : 80.0 s'affiche à l'écran, mais n'est pas donné au programme."), ("None", "Oui : sans return, une fonction renvoie None. print montre, return donne."),
        ("Une erreur", "Non : l'appel marche, il ne renvoie juste rien.")], 1),
     D("def f():\n    return 1\n    print(\"fin\")", "f()", "« fin » s'affiche-t-il ?",
       [("Oui", "Non : return quitte la fonction immédiatement."), ("Non", "Oui : tout ce qui est après return, au même niveau, n'est jamais exécuté.")], 1),
     D("La fonction se termine par return plus_petit, plus_grand, moyenne.", "r = resume([4, 8])", "Que vaut r ?",
       [("4", "Non : elle renvoie les trois valeurs."), ("(4, 8, 6.0)", "Oui : un tuple. On peut le déballer avec a, b, c = resume([4, 8])."),
        ("Une erreur", "Non : renvoyer plusieurs valeurs est permis.")], 1)],
    C(C132, [(5, "return"), (7, "mini"), (8, "maxi")],
      "Compléter : la fonction donne ses trois résultats, et le programme les récupère.",
      ["Premier trou : quel mot donne les résultats ?", "Deuxième trou : le premier nom reçoit la première valeur, le minimum.", "Troisième trou : l'écart, c'est le plus grand moins le plus petit."],
      "C'est juste : les trois valeurs sortent de la fonction et servent ensuite."),
    [R("Ce code plante au moment d'additionner les deux coûts. Lire l'erreur, puis réparer la fonction.",
       '''def cout(km):
    print(km * 0.8)

total = cout(100) + cout(50)
print(total)''',
       ex("def cout(km):\n    return km * 0.8\n\ntotal = cout(100) + cout(50)\nprint(total)",
          "Réparé : avec return, les deux coûts arrivent au programme, qui peut les additionner.", tests=["cout(100)", "cout(50)"], noms=["total"], affiche=["total"]),
       "def cout(km):\n    return km * 0.8\n\ntotal = cout(100) + cout(50)\nprint(total)"),
     R("Cette fonction devait renvoyer le prix TTC, mais elle renvoie le prix hors taxe. Pourquoi la ligne du calcul ne sert-elle à rien ?",
       '''def prix_ttc(ht):
    return ht
    ttc = ht * 1.2

print(prix_ttc(100))''',
       ex("def prix_ttc(ht):\n    ttc = ht * 1.2\n    return ttc\n\nprint(prix_ttc(100))", "Réparé : le calcul doit être fait avant return, qui termine la fonction.",
          tests=["prix_ttc(100)", "prix_ttc(50)"]),
       "def prix_ttc(ht):\n    ttc = ht * 1.2\n    return ttc\n\nprint(prix_ttc(100))")],
    {"consigne": "Écrire stats_tournee(distances), qui renvoie trois valeurs : la distance totale, le nombre d'arrêts et la distance moyenne. "
                 "Les récupérer dans total, n et moy pour la tournée [95, 220, 110], puis afficher total.",
     "indices": ["La fin de la fonction : return total, n, total / n", "L'appel : total, n, moy = stats_tournee([95, 220, 110])"],
     "solution": S132_E,
     "exercice": ex(S132_E, "C'est juste : les trois valeurs sont sorties de la fonction.", tests=["stats_tournee([95, 220, 110])", "stats_tournee([10, 20])"],
                    noms=["total", "n"], affiche=["total"])})

S132 = [
    X(1, "Facile", "Rendre au lieu de montrer", "en_km affiche son résultat au lieu de le renvoyer. La changer pour qu'elle le renvoie.",
      "Remplacer print(...) par return ...", "def en_km(metres):\n    print(metres / 1000)\n", "def en_km(metres):\n    return metres / 1000\n",
      "Une fonction qui affiche ne peut pas servir dans un calcul. Une fonction qui renvoie, si.",
      ex("def en_km(metres):\n    return metres / 1000\n", "Juste.", tests=["en_km(2500)", "en_km(0)"])),
    X(2, "Facile", "Deux valeurs d'un coup", "Écrire min_max(retards), qui renvoie le plus petit puis le plus grand retard.",
      "return min(retards), max(retards)", "def min_max(retards):\n    pass\n", "def min_max(retards):\n    return min(retards), max(retards)\n",
      "Les deux valeurs sortent dans un tuple : on les déballe avec mini, maxi = min_max(...).",
      ex("def min_max(retards):\n    return min(retards), max(retards)\n", "Juste.", tests=["min_max([12, 0, 25])", "min_max([5])"])),
    X(3, "Moyen", "Renvoyer tôt",
      "Écrire statut(retard) : « a l'heure » si le retard vaut 0, « leger » jusqu'à 15 minutes, « grave » au-delà (sans accents). Utiliser un return dans chaque cas.",
      "if retard == 0: return \"a l'heure\". Puis if retard <= 15: return \"leger\". Et en dernier : return \"grave\". Pas besoin de else : return a déjà arrêté la fonction.",
      "def statut(retard):\n    pass\n",
      "def statut(retard):\n    if retard == 0:\n        return \"a l'heure\"\n    if retard <= 15:\n        return \"leger\"\n    return \"grave\"\n",
      "Chaque return quitte la fonction : la suite n'est lue que si les cas précédents n'ont pas répondu.",
      ex("def statut(retard):\n    if retard == 0:\n        return \"a l'heure\"\n    if retard <= 15:\n        return \"leger\"\n    return \"grave\"\n", "Juste.",
         tests=["statut(0)", "statut(15)", "statut(16)", "statut(7)"])),
    X(4, "Moyen", "Une fonction qui en utilise une autre",
      "en_heures est déjà écrite. Écrire vitesse(km, minutes), qui renvoie la vitesse en km/h en se servant de en_heures.",
      "La vitesse, c'est km / en_heures(minutes).",
      "def en_heures(minutes):\n    return minutes / 60\n\n",
      "def en_heures(minutes):\n    return minutes / 60\n\ndef vitesse(km, minutes):\n    return km / en_heures(minutes)\n",
      "C'est parce que en_heures renvoie (et n'affiche pas) qu'on peut s'en servir dans une autre fonction.",
      ex("def en_heures(minutes):\n    return minutes / 60\n\ndef vitesse(km, minutes):\n    return km / en_heures(minutes)\n", "Juste.",
         tests=["vitesse(120, 90)", "vitesse(60, 30)"])),
    X(5, "Difficile", "Le bilan d'une ville",
      "Écrire bilan(retards), qui renvoie trois valeurs : le nombre de livraisons, le nombre de livraisons en retard (retard > 0) et le pire retard. "
      "Pour une liste vide, elle renvoie 0, 0, 0.",
      "Commencer par le cas vide : if not retards: return 0, 0, 0. Puis compte les retards > 0.",
      "def bilan(retards):\n    pass\n",
      "def bilan(retards):\n    if not retards:\n        return 0, 0, 0\n    en_retard = 0\n    for r in retards:\n        if r > 0:\n            en_retard = en_retard + 1\n    return len(retards), en_retard, max(retards)\n",
      "Le cas vide se traite en premier, avec un return : le reste de la fonction n'a plus à s'en soucier.",
      ex("def bilan(retards):\n    if not retards:\n        return 0, 0, 0\n    en_retard = 0\n    for r in retards:\n        if r > 0:\n            en_retard = en_retard + 1\n    return len(retards), en_retard, max(retards)\n",
         "Juste.", tests=["bilan([12, 0, 25, 7])", "bilan([])", "bilan([0, 0])"])),
    X(6, "Difficile", "Le premier gros retard",
      "Écrire premier_gros(retards, seuil), qui renvoie la position (0, 1, 2…) du premier retard qui dépasse le seuil, ou -1 s'il n'y en a aucun.",
      "Parcours les positions avec for i in range(len(retards)). Dès que retards[i] > seuil : return i. Après la boucle : return -1.",
      "def premier_gros(retards, seuil):\n    pass\n",
      "def premier_gros(retards, seuil):\n    for i in range(len(retards)):\n        if retards[i] > seuil:\n            return i\n    return -1\n",
      "Ici, le return dans la boucle est voulu : on arrête de chercher dès qu'on a trouvé.",
      ex("def premier_gros(retards, seuil):\n    for i in range(len(retards)):\n        if retards[i] > seuil:\n            return i\n    return -1\n", "Juste.",
         tests=["premier_gros([3, 12, 40], 10)", "premier_gros([1, 2], 10)", "premier_gros([], 5)", "premier_gros([30, 2], 10)"])),
]

# ---------------------------------------------------------------- 133 : les paramètres
C133 = '''def prix(km, poids, tarif=0.8, express=False):
    total = km * tarif + poids * 0.1
    if express:
        total = total * 1.5
    return round(total, 2)

normal = prix(100, 20)
rapide = prix(100, 20, express=True)
pro = prix(km=100, poids=20, tarif=0.6)
print(normal, rapide, pro)'''

S133_R1 = '''def ajouter_colis(colis, tournee=None):
    if tournee is None:
        tournee = []
    tournee.append(colis)
    return tournee

lundi = ajouter_colis("P1")
mardi = ajouter_colis("P2")
print(mardi)'''

S133_E = '''def cout_trajet(km, conso=30, prix_litre=1.8):
    return round(km * conso / 100 * prix_litre, 2)

a = cout_trajet(200)
b = cout_trajet(200, prix_litre=2.0)
print(a, b)'''

L133 = L(133, 3, "Comment régler une fonction avec ses paramètres ?",
    "Une fonction utile a des réglages : un tarif, un seuil, une option. Avec une valeur par défaut, on n'a pas à les donner à chaque fois. "
    "Avec leur nom, on les donne dans n'importe quel ordre. C'est exactement comme ça que marchent pandas et scikit-learn : "
    "read_csv(sep=\";\"), RandomForestClassifier(max_depth=5).",
    "Écrire une fonction qui renvoie.",
    "Les valeurs par défaut, les arguments nommés, l'ordre des arguments, et le piège de la liste par défaut.",
    C133,
    {"1": E("Une fonction à quatre paramètres, dont deux ont une valeur par défaut.",
            [("km, poids", "obligatoires : il faut toujours les donner"), ("tarif=0.8", "facultatif : 0.8 si on ne dit rien"),
             ("express=False", "une option, désactivée par défaut"), ("à savoir", "les paramètres avec valeur par défaut se mettent après les autres")],
            "prix n'existe pas, et les appels plantent."),
     "2": E("Le prix de base : les km au tarif, plus 10 centimes par kilo.", [("tarif", "0.8, ou la valeur donnée à l'appel")], "total n'existe pas."),
     "3": E("L'option express est-elle demandée ?", [("if express", "vrai seulement si on a écrit express=True")], "l'option ne sert à rien."),
     "4": E("Express : 50 % plus cher.", [("total * 1.5", "on remplace le total par le total majoré")], "l'express coûte le même prix."),
     "5": E("Renvoyer le prix arrondi au centime.", [("round(total, 2)", "2 chiffres après la virgule")], "la fonction renvoie None."),
     "7": E("L'appel le plus simple : seulement les deux obligatoires.", [("prix(100, 20)", "km = 100, poids = 20 : dans l'ordre des paramètres"),
                                                                        ("le reste", "tarif vaut 0.8 et express vaut False")], "normal n'existe pas."),
     "8": E("On active l'option, en la nommant.", [("express=True", "nommer l'option évite de devoir donner tarif avant")], "rapide n'existe pas."),
     "9": E("Tous les arguments nommés : l'ordre n'a plus d'importance.", [("tarif=0.6", "un tarif pro, à la place de 0.8")], "pro n'existe pas."),
     "10": E("Afficher les trois prix.", [("82.0 123.0 62.0", "même fonction, trois réglages")], "rien ne s'affiche.")},
    [D("def prix(km, poids, tarif=0.8, express=False): …", "prix(100)", "Que se passe-t-il ?",
       [("Le prix de 100 km", "Non : poids n'a pas de valeur par défaut."), ("Une erreur", "Oui : TypeError, il manque l'argument obligatoire poids."),
        ("poids vaut 0", "Non : Python n'invente pas de valeur.")], 1),
     D("def prix(km, poids, tarif=0.8, express=False): …", "prix(100, 20, True)", "Que vaut tarif dans la fonction ?",
       [("0.8", "Non : le troisième argument sans nom va dans le troisième paramètre."), ("True", "Oui : tarif reçoit True, qui compte comme 1 dans un calcul. C'est pour ça qu'on nomme les options : express=True."),
        ("Une erreur", "Non : Python accepte, et c'est bien le piège.")], 1),
     D("def ajouter(colis, tournee=[]):\n    tournee.append(colis)\n    return tournee", "ajouter(\"P1\") puis ajouter(\"P2\")", "Que renvoie le deuxième appel ?",
       [("[\"P2\"]", "Non, et c'est le piège : la liste par défaut est créée une seule fois, quand Python lit def."),
        ("[\"P1\", \"P2\"]", "Oui : les deux appels partagent la même liste. Pour une liste par défaut, on écrit tournee=None, puis on crée la liste dans la fonction."),
        ("Une erreur", "Non : ça marche, mais pas comme on le croit.")], 1)],
    C(C133, [(1, "0.8"), (3, "express"), (8, "express")],
      "Compléter la fonction et l'appel express.",
      ["Premier trou : le tarif par défaut, en euros par km.", "Deuxième trou : on teste l'option.", "Troisième trou : on nomme l'option qu'on active."],
      "C'est juste : un réglage par défaut, et une option qu'on nomme quand on l'active."),
    [R("lundi et mardi devraient être deux tournées différentes, mais mardi contient aussi le colis de lundi. Pourquoi ?",
       '''def ajouter_colis(colis, tournee=[]):
    tournee.append(colis)
    return tournee

lundi = ajouter_colis("P1")
mardi = ajouter_colis("P2")
print(mardi)''',
       ex(S133_R1, "Réparé : avec tournee=None, une liste neuve est créée à chaque appel.",
          tests=[{"avant": "ajouter_colis('A')", "appel": "ajouter_colis('B')",
                  "aide": "La liste par défaut est créée une seule fois, quand Python lit def : elle se remplit d'un appel à l'autre. Mettre tournee=None, puis créer la liste dans la fonction."},
                 "ajouter_colis('C', ['X'])"], noms=["mardi"], affiche=["mardi"]),
       S133_R1),
     R("Le prix normal devrait être 82.0, mais le programme affiche 26.0. La fonction est juste : c'est l'appel qui se trompe.",
       C133.split("\n\n")[0] + "\n\nnormal = prix(20, 100)\nprint(normal)",
       ex(C133.split("\n\n")[0] + "\n\nnormal = prix(100, 20)\nprint(normal)", "Réparé : sans nom, les arguments vont dans l'ordre des paramètres. Écrire prix(km=100, poids=20) évite ce piège.",
          noms=["normal"], affiche=["normal"]),
       C133.split("\n\n")[0] + "\n\nnormal = prix(100, 20)\nprint(normal)")],
    {"consigne": "Écrire cout_trajet(km, conso=30, prix_litre=1.8), qui renvoie le coût du carburant arrondi à 2 décimales (km × conso / 100 × prix_litre). "
                 "Ranger dans a le coût de 200 km avec les réglages par défaut, et dans b le coût de 200 km avec un litre à 2 €. Afficher a et b.",
     "indices": ["La première ligne : def cout_trajet(km, conso=30, prix_litre=1.8):", "Pour b, nommer le réglage : cout_trajet(200, prix_litre=2.0)"],
     "solution": S133_E,
     "exercice": ex(S133_E, "C'est juste : les mêmes calculs, réglés différemment.",
                    tests=["cout_trajet(200)", "cout_trajet(100, conso=25)", "cout_trajet(50, prix_litre=2.0)", "cout_trajet(10, 20, 1.5)"],
                    noms=["a", "b"], affiche=["a", "b"])})

S133 = [
    X(1, "Facile", "Un seuil par défaut", "Écrire en_retard(retard, seuil=10), qui renvoie True si le retard dépasse le seuil, False sinon.",
      "return retard > seuil : la comparaison donne déjà True ou False.", "def en_retard(retard, seuil=10):\n    pass\n",
      "def en_retard(retard, seuil=10):\n    return retard > seuil\n", "Sans seuil donné, on prend 10. Avec en_retard(12, seuil=15), on change le réglage pour un seul appel.",
      ex("def en_retard(retard, seuil=10):\n    return retard > seuil\n", "Juste.", tests=["en_retard(12)", "en_retard(12, 15)", "en_retard(10)", "en_retard(3, seuil=2)"])),
    X(2, "Facile", "Appeler avec des noms",
      "remise est déjà écrite. Ranger dans v le prix de 200 € avec un minimum de remise de 50 €, sans changer le taux. Afficher v.",
      "Nommer seulement ce qu'on change : remise(200, minimum=50).",
      "def remise(prix, taux=0.1, minimum=0):\n    reduction = max(prix * taux, minimum)\n    return prix - reduction\n\n",
      "def remise(prix, taux=0.1, minimum=0):\n    reduction = max(prix * taux, minimum)\n    return prix - reduction\n\nv = remise(200, minimum=50)\nprint(v)\n",
      "En nommant minimum, on n'a pas à redonner le taux. C'est comme ça qu'on règle les modèles de scikit-learn.",
      ex("def remise(prix, taux=0.1, minimum=0):\n    reduction = max(prix * taux, minimum)\n    return prix - reduction\n\nv = remise(200, minimum=50)\nprint(v)\n", "Juste.",
         noms=["v"], affiche=["v"])),
    X(3, "Moyen", "Une étiquette de colis",
      "Écrire etiquette(ville, colis, urgent=False), qui renvoie par exemple « REIMS-P12 », ou « REIMS-P12-URGENT » si urgent vaut True.",
      "ville.upper() met en majuscules. Construire le texte, puis ajouter \"-URGENT\" dans un if.",
      "def etiquette(ville, colis, urgent=False):\n    pass\n",
      "def etiquette(ville, colis, urgent=False):\n    texte = ville.upper() + \"-\" + colis\n    if urgent:\n        texte = texte + \"-URGENT\"\n    return texte\n",
      "Une option à False par défaut : on ne l'écrit que quand on en a besoin.",
      ex("def etiquette(ville, colis, urgent=False):\n    texte = ville.upper() + \"-\" + colis\n    if urgent:\n        texte = texte + \"-URGENT\"\n    return texte\n", "Juste.",
         tests=['etiquette("Reims", "P12")', 'etiquette("Lille", "P3", urgent=True)', 'etiquette("lyon", "P8", True)'])),
    X(4, "Moyen", "Le piège de la liste",
      "Écrire ajouter_arret(arret, tournee=None), qui ajoute l'arrêt à la tournée et la renvoie. Sans tournée donnée, elle en crée une neuve à chaque appel.",
      "if tournee is None: tournee = []. Puis tournee.append(arret) et return tournee.",
      "def ajouter_arret(arret, tournee=None):\n    pass\n",
      "def ajouter_arret(arret, tournee=None):\n    if tournee is None:\n        tournee = []\n    tournee.append(arret)\n    return tournee\n",
      "Jamais de liste (ou de dictionnaire) comme valeur par défaut : elle serait partagée entre tous les appels.",
      ex("def ajouter_arret(arret, tournee=None):\n    if tournee is None:\n        tournee = []\n    tournee.append(arret)\n    return tournee\n", "Juste.",
         tests=[{"avant": "ajouter_arret('Reims')", "appel": "ajouter_arret('Lille')", "aide": "Le deuxième appel ne doit pas voir l'arrêt du premier."},
                "ajouter_arret('Lyon', ['Paris'])"])),
    X(5, "Difficile", "Autant de retards qu'on veut",
      "Écrire pire(*retards), qui reçoit autant de retards qu'on veut, séparés par des virgules, et renvoie le plus grand, ou 0 s'il n'y en a aucun.",
      "Avec *retards, Python range tous les arguments dans un tuple. if not retards: return 0, sinon return max(retards).",
      "def pire(*retards):\n    pass\n", "def pire(*retards):\n    if not retards:\n        return 0\n    return max(retards)\n",
      "*args sert quand le nombre d'arguments varie : print(a, b, c) est écrite comme ça.",
      ex("def pire(*retards):\n    if not retards:\n        return 0\n    return max(retards)\n", "Juste.", tests=["pire(12, 3, 25)", "pire()", "pire(7)"])),
    X(6, "Difficile", "Des frais selon la zone",
      "Écrire frais(km, poids, zone=\"ville\"). Le tarif au km dépend de la zone : 0.5 en ville, 0.8 en campagne, 1.2 en montagne. "
      "Elle renvoie km × tarif + poids × 0.05, arrondi à 2 décimales.",
      "Ranger les tarifs dans un dictionnaire : tarifs = {\"ville\": 0.5, \"campagne\": 0.8, \"montagne\": 1.2}, puis tarifs[zone].",
      "def frais(km, poids, zone=\"ville\"):\n    pass\n",
      "def frais(km, poids, zone=\"ville\"):\n    tarifs = {\"ville\": 0.5, \"campagne\": 0.8, \"montagne\": 1.2}\n    return round(km * tarifs[zone] + poids * 0.05, 2)\n",
      "Un dictionnaire de réglages évite une longue suite de if.",
      ex("def frais(km, poids, zone=\"ville\"):\n    tarifs = {\"ville\": 0.5, \"campagne\": 0.8, \"montagne\": 1.2}\n    return round(km * tarifs[zone] + poids * 0.05, 2)\n", "Juste.",
         tests=["frais(10, 20)", 'frais(10, 20, "montagne")', 'frais(100, 0, zone="campagne")'])),
]

# ---------------------------------------------------------------- 134 : ce que voit une fonction
C134 = '''seuil = 10

def marquer(retards):
    graves = []
    for r in retards:
        if r > seuil:
            graves.append(r)
    retards.append(0)
    return graves

semaine = [12, 3, 25]
graves = marquer(semaine)
print(graves, semaine)'''

S134_R1 = '''def sans_negatifs(retards):
    propres = []
    for r in retards:
        if r >= 0:
            propres.append(r)
    return propres

brut = [12, -3, 25, -1]
propre = sans_negatifs(brut)
print(brut, propre)'''

S134_R2 = '''seuil = 10

def compter(retards, limite):
    n = 0
    for r in retards:
        if r > limite:
            n += 1
    return n

print(compter([12, 3, 25], 20))'''

S134_E = '''def ajouter_tva(prix):
    ttc = []
    for p in prix:
        ttc.append(round(p * 1.2, 2))
    return ttc

ht = [10, 20]
avec_tva = ajouter_tva(ht)
print(ht, avec_tva)'''

L134 = L(134, 4, "Qu'est-ce qu'une fonction voit, et qu'est-ce qu'elle change ?",
    "Chaque appel ouvre sa propre boîte : les variables créées dedans n'existent pas dehors. Mais une liste qu'on donne à une fonction "
    "n'est pas copiée : la fonction travaille sur la même liste. Si elle la modifie, la liste change aussi, dehors. "
    "C'est la même question qu'avec pandas : est-ce que je modifie mon tableau, ou j'en fabrique un nouveau ?",
    "Écrire une fonction, ses paramètres et return.",
    "Les variables locales, les variables de dehors, et la différence entre renvoyer une nouvelle liste et modifier celle qu'on reçoit.",
    C134,
    {"1": E("Une variable écrite hors de toute fonction : le programme principal.", [("seuil", "la fonction pourra la lire, mais c'est risqué : elle dépend de quelque chose qu'elle n'a pas reçu")],
            "seuil n'existe pas, et la fonction plante."),
     "3": E("Une fonction qui garde les retards graves.", [("retards", "le nom que la liste reçue porte dans la fonction")], "marquer n'existe pas."),
     "4": E("Une liste neuve, créée dans la boîte de la fonction.", [("graves", "une variable locale : elle naît à chaque appel et disparaît à la fin")],
            "append plante : graves n'existe pas."),
     "5": E("Parcourt la liste reçue.", [("retards", "la même liste que semaine, dehors : regarder le dessin")], "rien n'est parcouru."),
     "6": E("Comparer au seuil de dehors.", [("seuil", "pas reçu en paramètre : la fonction va le chercher dans le programme")], "tous les retards seraient gardés."),
     "7": E("Garder le retard grave dans la liste locale.", [("graves.append(r)", "ajoute à la liste de la fonction")], "graves reste vide."),
     "8": E("Ajouter 0 à la liste reçue… donc à semaine, dehors. C'est un effet de bord : souvent un bug.",
            [("retards.append(0)", "modifie l'objet lui-même, pas une copie"), ("à retenir", "modifier ce qu'on reçoit, c'est changer les données de celui qui appelle")],
            "semaine resterait [12, 3, 25], ce qu'on veut en général."),
     "9": E("Renvoyer la liste des graves ; la boîte de la fonction disparaît.", [("return graves", "la valeur sort, le nom graves de la fonction disparaît")],
            "la fonction renvoie None."),
     "11": E("La liste de la semaine.", [("semaine", "dans le programme principal")], "semaine n'existe pas."),
     "12": E("Appeler la fonction : retards et semaine désignent la même liste pendant l'appel.",
             [("graves =", "un autre graves que celui de la fonction : ils ont le même nom, mais pas la même boîte")], "graves n'existe pas dehors."),
     "13": E("Afficher le résultat… et semaine, qui a pris un 0 au passage.", [("[12, 3, 25, 0]", "la preuve de l'effet de bord")], "rien ne s'affiche.")},
    [D("def f():\n    total = 5\nf()", "print(total)", "Que se passe-t-il ?",
       [("5", "Non : total n'existait que dans la boîte de f."), ("NameError", "Oui : la boîte de f a disparu avec ses variables. Pour récupérer une valeur, return."),
        ("None", "Non : Python ne connaît pas total dehors.")], 1),
     D("def vider(l):\n    l = []\nma_liste = [1, 2]\nvider(ma_liste)", "print(ma_liste)", "Que s'affiche-t-il ?",
       [("[]", "Non : l = [] fabrique une nouvelle liste dans la boîte. ma_liste n'est pas touchée."), ("[1, 2]", "Oui : donner un nouveau nom à l ne change pas l'objet de dehors. Seules les modifications de l'objet (append, remove…) se voient dehors."),
        ("Une erreur", "Non.")], 1),
     D("def ajoute(l):\n    l.append(9)\nma_liste = [1, 2]\najoute(ma_liste)", "print(ma_liste)", "Que s'affiche-t-il ?",
       [("[1, 2]", "Non : append modifie la liste elle-même, et c'est la même que dehors."), ("[1, 2, 9]", "Oui : la fonction a modifié la liste. Parfois c'est voulu (comme list.append), souvent c'est un bug."),
        ("Une erreur", "Non.")], 1)],
    C(C134, [(4, "[]"), (8, "append"), (9, "graves")],
      "Compléter la fonction.", ["Premier trou : une liste vide, neuve, dans la fonction.", "Deuxième trou : l'action qui ajoute 0 à la liste reçue.", "Troisième trou : ce que la fonction renvoie."],
      "C'est juste. Et maintenant, regarde ce que devient semaine dans le dessin."),
    [R("La fonction devait renvoyer une liste propre sans abîmer la liste brute. Mais après l'appel, brut a perdu ses valeurs négatives.",
       '''def sans_negatifs(retards):
    for r in list(retards):
        if r < 0:
            retards.remove(r)
    return retards

brut = [12, -3, 25, -1]
propre = sans_negatifs(brut)
print(brut, propre)''',
       ex(S134_R1, "Réparé : la fonction fabrique une nouvelle liste et laisse les données brutes intactes.",
          tests=[{"avant": "l = [5, -2]", "appel": "sans_negatifs(l)", "puis": "l",
                  "aide": "La fonction modifie la liste qu'on lui donne. Construire une nouvelle liste propres = [] et la renvoyer."}],
          noms=["brut", "propre"]),
       S134_R1),
     R("compter([12, 3, 25], 20) devrait répondre 1 (seul 25 dépasse 20), mais elle répond 2. Que regarde-t-elle vraiment ?",
       '''seuil = 10

def compter(retards, limite):
    n = 0
    for r in retards:
        if r > seuil:
            n += 1
    return n

print(compter([12, 3, 25], 20))''',
       ex(S134_R2, "Réparé : une fonction travaille avec ce qu'elle reçoit, pas avec une variable de dehors.",
          tests=[{"appel": "compter([12, 3, 25], 20)", "aide": "Elle compare à seuil (dehors) au lieu de limite (reçue)."}, "compter([5], 0)"]),
       S134_R2)],
    {"consigne": "Écrire ajouter_tva(prix), qui renvoie une nouvelle liste avec chaque prix multiplié par 1.2 (arrondi à 2 décimales), sans modifier la liste reçue. "
                 "La tester avec ht = [10, 20] : ranger le résultat dans avec_tva, puis afficher ht et avec_tva.",
     "indices": ["Dans la fonction : ttc = [], une boucle, ttc.append(round(p * 1.2, 2)), puis return ttc.", "Dehors : avec_tva = ajouter_tva(ht). ht doit rester [10, 20]."],
     "solution": S134_E,
     "exercice": ex(S134_E, "C'est juste : ht n'a pas bougé, et avec_tva est une nouvelle liste.",
                    tests=[{"avant": "x = [100]", "appel": "ajouter_tva(x)", "puis": "x", "aide": "La liste reçue ne doit pas changer."}, "ajouter_tva([])"],
                    noms=["ht", "avec_tva"])})

S134 = [
    X(1, "Facile", "Une nouvelle liste", "Écrire doubler(valeurs), qui renvoie une nouvelle liste avec chaque valeur multipliée par 2. La liste reçue ne doit pas changer.",
      "resultat = [], une boucle, resultat.append(v * 2), return resultat.", "def doubler(valeurs):\n    pass\n",
      "def doubler(valeurs):\n    resultat = []\n    for v in valeurs:\n        resultat.append(v * 2)\n    return resultat\n",
      "Fabriquer une nouvelle liste, c'est la façon sûre : les données de départ restent intactes.",
      ex("def doubler(valeurs):\n    resultat = []\n    for v in valeurs:\n        resultat.append(v * 2)\n    return resultat\n", "Juste.",
         tests=[{"avant": "l = [1, 5]", "appel": "doubler(l)", "puis": "l"}, "doubler([])"])),
    X(2, "Facile", "Ne plus dépendre de dehors",
      "convertir utilise taux, une variable de dehors. La changer pour qu'elle reçoive le taux : convertir(montant, taux).",
      "def convertir(montant, taux): return montant * taux. La variable taux de dehors ne sert plus.",
      "taux = 1.1\n\ndef convertir(montant):\n    return montant * taux\n",
      "def convertir(montant, taux):\n    return montant * taux\n",
      "Une fonction qui reçoit tout ce dont elle a besoin donne toujours le même résultat pour les mêmes arguments. On peut la tester et la réutiliser.",
      ex("def convertir(montant, taux):\n    return montant * taux\n", "Juste.", tests=["convertir(100, 1.1)", "convertir(50, 2)"])),
    X(3, "Moyen", "Modifier exprès",
      "Parfois on veut modifier la liste reçue, comme le fait list.append. Écrire enregistrer(retards, r), qui ajoute r à la liste reçue et ne renvoie rien.",
      "Une seule ligne : retards.append(r). Pas de return : la fonction renvoie None, et c'est voulu.",
      "def enregistrer(retards, r):\n    pass\n", "def enregistrer(retards, r):\n    retards.append(r)\n",
      "Règle utile : une fonction qui modifie ce qu'elle reçoit ne renvoie rien. Comme ça, personne ne la confond avec une fonction qui fabrique du neuf.",
      ex("def enregistrer(retards, r):\n    retards.append(r)\n", "Juste.",
         tests=[{"avant": "l = [3]", "appel": "enregistrer(l, 8)", "puis": "l", "aide": "La liste reçue doit contenir le nouveau retard."}])),
    X(4, "Moyen", "Compter les villes",
      "Écrire compter_villes(villes), qui renvoie un nouveau dictionnaire : chaque ville, puis son nombre de livraisons.",
      "comptes = {}. Pour chaque ville : comptes[v] = comptes.get(v, 0) + 1. Puis return comptes.",
      "def compter_villes(villes):\n    pass\n",
      "def compter_villes(villes):\n    comptes = {}\n    for v in villes:\n        comptes[v] = comptes.get(v, 0) + 1\n    return comptes\n",
      "Le dictionnaire est créé dans la fonction : chaque appel a le sien.",
      ex("def compter_villes(villes):\n    comptes = {}\n    for v in villes:\n        comptes[v] = comptes.get(v, 0) + 1\n    return comptes\n", "Juste.",
         tests=['compter_villes(["Reims", "Lille", "Reims"])', "compter_villes([])",
                {"avant": "compter_villes(['Lyon'])", "appel": "compter_villes(['Metz'])", "aide": "Chaque appel doit repartir d'un dictionnaire vide."}])),
    X(5, "Difficile", "Trier sans abîmer",
      "Écrire trier_copie(retards), qui renvoie les retards du plus petit au plus grand, sans changer l'ordre de la liste reçue.",
      "sorted(retards) fabrique une nouvelle liste triée. retards.sort() trierait la liste reçue elle-même.",
      "def trier_copie(retards):\n    pass\n", "def trier_copie(retards):\n    return sorted(retards)\n",
      "sorted renvoie du neuf, .sort() modifie sur place. C'est la même différence qu'entre df.sort_values(...) et inplace=True en pandas.",
      ex("def trier_copie(retards):\n    return sorted(retards)\n", "Juste.",
         tests=[{"avant": "l = [25, 3, 12]", "appel": "trier_copie(l)", "puis": "l", "aide": "La liste reçue doit garder son ordre : utiliser sorted, pas .sort()."}])),
    X(6, "Difficile", "Normaliser une tournée",
      "Écrire normaliser(distances), qui renvoie une nouvelle liste : chaque distance divisée par la plus grande, arrondie à 2 décimales. "
      "Liste vide : renvoyer []. La liste reçue ne doit pas changer.",
      "Cas vide d'abord. Puis plus_grande = max(distances), et une nouvelle liste avec round(d / plus_grande, 2).",
      "def normaliser(distances):\n    pass\n",
      "def normaliser(distances):\n    if not distances:\n        return []\n    plus_grande = max(distances)\n    return [round(d / plus_grande, 2) for d in distances]\n",
      "Mettre des valeurs entre 0 et 1, c'est ce que font les outils de préparation des données avant un modèle. Eux aussi renvoient un nouveau tableau.",
      ex("def normaliser(distances):\n    if not distances:\n        return []\n    plus_grande = max(distances)\n    return [round(d / plus_grande, 2) for d in distances]\n", "Juste.",
         tests=[{"avant": "l = [50, 100, 25]", "appel": "normaliser(l)", "puis": "l"}, "normaliser([])", "normaliser([7])"])),
]

LECONS = [L131, L132, L133, L134]
EXOS = {131: S131, 132: S132, 133: S133, 134: S134}
