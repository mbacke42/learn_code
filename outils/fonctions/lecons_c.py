"""Leçons 138 à 140 : organiser et tester, le mini-projet de la boîte à outils, les fonctions avec pandas."""
from commun_fn import E, D, ex, C, R, X, MODULE, autre_fichier, valeurs
from lecons_a import L

# ---------------------------------------------------------------- 138 : organiser et tester
C138 = '''def charger():
    return [("Reims", 12), ("Lille", 0), ("Reims", 30), ("Lyon", 45)]

def moyenne_ville(lignes, ville):
    retards = [r for v, r in lignes if v == ville]
    return sum(retards) / len(retards) if retards else 0

def tester():
    assert moyenne_ville([("Reims", 10)], "Reims") == 10
    assert moyenne_ville([], "Reims") == 0
    print("Tests réussis")

if __name__ == "__main__":
    tester()
    print(moyenne_ville(charger(), "Reims"))'''

S138_R1 = C138

S138_R2 = '''def moyenne_ville(lignes, ville):
    retards = [r for v, r in lignes if v == ville]
    return sum(retards) / len(retards) if retards else 0

def tester():
    assert moyenne_ville([("Reims", 10), ("Reims", 20)], "Reims") == 15
    assert moyenne_ville([("Lille", 4)], "Reims") == 0
    print("Tests réussis")

tester()'''

S138_E = '''def total_ville(lignes, ville):
    return sum(r for v, r in lignes if v == ville)

def tester():
    assert total_ville([("Reims", 10), ("Lille", 5), ("Reims", 2)], "Reims") == 12
    assert total_ville([], "Reims") == 0
    print("Tests réussis")

if __name__ == "__main__":
    tester()'''

L138 = L(138, 8, "Comment organiser et vérifier ses fonctions ?",
    "Un script de 200 lignes d'un seul bloc est impossible à relire. On le découpe en petites fonctions qui font chacune une chose : charger, nettoyer, calculer, résumer. "
    "Chaque fonction se vérifie avec assert sur quelques exemples, dont les cas limites. Et le bloc if __name__ == \"__main__\": lancer le programme, "
    "sans gêner ceux qui importent les fonctions depuis un autre fichier.",
    "Écrire des fonctions, renvoyer, prévoir les erreurs.",
    "Découper un programme en fonctions, les tester avec assert, et le bloc if __name__ == \"__main__\".",
    C138,
    {"1": E("Une fonction qui charge les données. Ici une liste écrite à la main ; plus tard, ce sera un read_csv.",
            [("charger", "une seule tâche : fournir les données"), ("l'intérêt", "le jour où le fichier change, une seule fonction à modifier")], "charger n'existe pas."),
     "2": E("Renvoyer les lignes : (ville, retard).", [("return [...]", "les données sortent de la fonction")], "charger renvoie None."),
     "4": E("Une fonction de calcul, qui ne sait pas d'où viennent les données.", [("lignes, ville", "tout ce dont elle a besoin arrive en paramètres : on peut la tester avec n'importe quelles lignes")],
            "moyenne_ville n'existe pas."),
     "5": E("Garder les retards de la ville demandée.", [("[r for v, r in lignes if v == ville]", "une liste construite en une ligne")], "retards n'existe pas."),
     "6": E("La moyenne, ou 0 si la ville n'a aucune livraison.", [("if retards else 0", "le cas limite, prévu dès le départ")], "une ville absente ferait diviser par zéro."),
     "8": E("Une fonction qui vérifie les autres.", [("tester", "ses lignes assert sont des exemples calculés à la main, comme à l'étape 3 de la méthode")], "tester n'existe pas."),
     "9": E("Vérifier un cas simple. Si c'est faux, Python s'arrête avec AssertionError.", [("assert condition", "« je suis sûr que c'est vrai » ; sinon, tout s'arrête")],
            "ce cas n'est plus vérifié."),
     "10": E("Vérifier le cas limite : une liste vide.", [("== 0", "le résultat prévu par la fonction")], "le bug de la division par zéro pourrait revenir sans qu'on le voie."),
     "11": E("Si on arrive ici, tous les assert sont passés.", [("Tests réussis", "rien n'a planté au-dessus")], "on ne sait pas que les tests ont tourné."),
     "13": E("Le point de départ du programme.", [("__name__ == \"__main__\"", "vrai quand on lance ce fichier ; faux quand un autre fichier fait import de ces fonctions"),
                                                 ("l'intérêt", "un collègue peut écrire from outils import moyenne_ville sans lancer les tests ni les calculs")],
             "le bloc ne serait plus séparé : rien ne change ici, mais import lancerait tout."),
     "14": E("D'abord les tests.", [("tester()", "si une fonction est cassée, on le sait avant de calculer")], "les tests ne tournent jamais."),
     "15": E("Puis le vrai calcul : les fonctions s'enchaînent.", [("moyenne_ville(charger(), \"Reims\")", "charger fournit, moyenne_ville calcule : (12 + 30) / 2 = 21.0")], "rien n'est calculé.")},
    [D("assert moyenne_ville([(\"Reims\", 10)], \"Reims\") == 99", "tester()", "Que se passe-t-il ?",
       [("« Tests réussis »", "Non : 10 n'est pas égal à 99."), ("Python s'arrête avec AssertionError", "Oui : un assert faux arrête tout. C'est le but : on voit tout de suite qu'un résultat a changé."),
        ("assert renvoie False", "Non : assert ne renvoie rien, il arrête ou laisse passer.")], 1),
     D("Un autre fichier écrit : from outils import moyenne_ville", "Le bloc if __name__ == \"__main__\": de outils.py", "S'exécute-t-il ?",
       [("Oui", "Non : dans un fichier importé, __name__ vaut \"outils\", pas \"__main__\"."), ("Non", "Oui : on récupère les fonctions sans lancer les tests ni les calculs.")], 1),
     D("On découpe un gros script en charger(), nettoyer(), resumer().", "Le fichier change de format.", "Que faut-il modifier ?",
       [("Tout le script", "Non : c'est justement ce que le découpage évite."), ("Seulement charger()", "Oui : chaque fonction a une seule tâche, donc une seule raison de changer.")], 1)],
    C(C138, [(9, "assert"), (13, "__main__"), (14, "tester")],
      "Compléter les tests et le point de départ.",
      ["Premier trou : le mot qui vérifie qu'une condition est vraie.", "Deuxième trou : la valeur de __name__ quand on lance ce fichier.", "Troisième trou : on lance d'abord les vérifications."],
      "C'est juste : les fonctions se vérifient avant de servir."),
    [R("Le test du cas limite fait planter le programme : une ville sans livraison fait diviser par zéro. Réparer moyenne_ville pour qu'elle renvoie 0 dans ce cas.",
       C138.replace("    return sum(retards) / len(retards) if retards else 0", "    return sum(retards) / len(retards)"),
       ex(S138_R1, "Réparé : c'est exactement à ça que sert un test sur un cas limite.", tests=['moyenne_ville([], "Reims")', 'moyenne_ville([("Reims", 10), ("Reims", 20)], "Reims")'],
          affiche=["Tests réussis"]),
       S138_R1),
     R("Ici, c'est le test qui est faux, pas la fonction : la moyenne de 10 et 20 n'est pas 30. Corriger le test.",
       S138_R2.replace("== 15", "== 30"),
       ex(S138_R2, "Réparé : un test se calcule à la main, avec soin. Un test faux fait douter d'une fonction juste.",
          tests=['moyenne_ville([("Reims", 10), ("Reims", 20)], "Reims")'], affiche=["Tests réussis"],
          requis=[(r"==\s*15\b", "La moyenne de 10 et 20, c'est 15 : écris == 15 dans le test.")]),
       S138_R2)],
    {"consigne": "Écrire total_ville(lignes, ville), qui renvoie la somme des retards de la ville (0 si elle n'apparaît pas). "
                 "Écrire tester(), avec au moins deux assert dont un cas limite, qui affiche « Tests réussis ». Lancer tester() dans un bloc if __name__ == \"__main__\":.",
     "indices": ["La fonction : return sum(r for v, r in lignes if v == ville). La somme d'une liste vide vaut déjà 0.",
                 "Un test : assert total_ville([(\"Reims\", 10), (\"Reims\", 2)], \"Reims\") == 12", "En bas : if __name__ == \"__main__\":, puis tester() décalé."],
     "solution": S138_E,
     "exercice": ex(S138_E, "C'est juste : la fonction est vérifiée, et le fichier est prêt à être importé.",
                    tests=['total_ville([("Reims", 10), ("Lille", 5), ("Reims", 2)], "Reims")', 'total_ville([], "Lille")', 'total_ville([("Lyon", 4)], "Reims")'],
                    affiche=["Tests réussis"],
                    requis=[(r"(assert[\s\S]*){2}", "Écrire au moins deux assert dans tester()."), (r"if __name__ == .__main__.\s*:", "Lancer tester() dans un bloc if __name__ == \"__main__\":")])})

S138 = [
    X(1, "Facile", "Deux tests pour une fonction", "prix_livraison est écrite. Écrire tester(), avec deux assert : prix_livraison(0) vaut 5, et prix_livraison(10) vaut 13.0. Appeler tester().",
      "assert prix_livraison(0) == 5, puis le deuxième, puis tester() en bas.", "def prix_livraison(km):\n    return 5 + 0.8 * km\n\n",
      "def prix_livraison(km):\n    return 5 + 0.8 * km\n\ndef tester():\n    assert prix_livraison(0) == 5\n    assert prix_livraison(10) == 13.0\n    print(\"Tests réussis\")\n\ntester()\n",
      "Si quelqu'un change un jour le tarif par erreur, les tests le diront aussitôt.",
      ex("def prix_livraison(km):\n    return 5 + 0.8 * km\n\ndef tester():\n    assert prix_livraison(0) == 5\n    assert prix_livraison(10) == 13.0\n\ntester()\n", "Juste.",
         tests=["prix_livraison(10)"], requis=[(r"(assert[\s\S]*){2}", "Écrire deux assert."), (r"\ntester\(\)", "N'oublie pas d'appeler tester().")])),
    X(2, "Facile", "Sortir une fonction d'un script", "Le nettoyage est écrit en plein programme. Le mettre dans une fonction nettoyer(retards), qui renvoie la liste sans les valeurs négatives, puis l'utiliser.",
      "def nettoyer(retards): return [r for r in retards if r >= 0]. Puis propres = nettoyer(brut).",
      "brut = [12, -3, 25, -1, 0]\npropres = []\nfor r in brut:\n    if r >= 0:\n        propres.append(r)\nprint(propres)\n",
      "def nettoyer(retards):\n    return [r for r in retards if r >= 0]\n\nbrut = [12, -3, 25, -1, 0]\npropres = nettoyer(brut)\nprint(propres)\n",
      "Le même nettoyage peut maintenant servir sur n'importe quelle liste, et se tester.",
      ex("def nettoyer(retards):\n    return [r for r in retards if r >= 0]\n\nbrut = [12, -3, 25, -1, 0]\npropres = nettoyer(brut)\n", "Juste.",
         tests=["nettoyer([5, -2, 0])", "nettoyer([])"], noms=["propres"])),
    X(3, "Moyen", "Compléter un enchaînement", "charger et filtrer sont écrites. Écrire resumer(lignes), qui renvoie un dictionnaire {\"n\": nombre de lignes, \"moyenne\": retard moyen arrondi à 1 décimale}, puis enchaîne les trois.",
      "n = len(lignes). La moyenne : sum(r for v, r in lignes) / n, arrondie. Puis resultat = resumer(filtrer(charger(), \"Reims\")).",
      'def charger():\n    return [("Reims", 12), ("Lille", 0), ("Reims", 30), ("Reims", 3)]\n\ndef filtrer(lignes, ville):\n    return [l for l in lignes if l[0] == ville]\n\n',
      'def charger():\n    return [("Reims", 12), ("Lille", 0), ("Reims", 30), ("Reims", 3)]\n\ndef filtrer(lignes, ville):\n    return [l for l in lignes if l[0] == ville]\n\ndef resumer(lignes):\n    n = len(lignes)\n    return {"n": n, "moyenne": round(sum(r for v, r in lignes) / n, 1)}\n\nresultat = resumer(filtrer(charger(), "Reims"))\nprint(resultat)\n',
      "charger → filtrer → resumer : chaque étape reçoit ce que renvoie la précédente. C'est la forme de presque tous les pipelines de données.",
      ex('def charger():\n    return [("Reims", 12), ("Lille", 0), ("Reims", 30), ("Reims", 3)]\n\ndef filtrer(lignes, ville):\n    return [l for l in lignes if l[0] == ville]\n\ndef resumer(lignes):\n    n = len(lignes)\n    return {"n": n, "moyenne": round(sum(r for v, r in lignes) / n, 1)}\n\nresultat = resumer(filtrer(charger(), "Reims"))\n',
         "Juste.", tests=['resumer([("A", 4), ("A", 6)])'], noms=["resultat"])),
    X(4, "Moyen", "Un test qui trouve un bug", "Écrire tester() avec un assert qui vérifie que moyenne([]) vaut 0. Le lancer : il plante. Réparer ensuite moyenne pour que le test passe.",
      "Le test : assert moyenne([]) == 0. La réparation : if not valeurs: return 0.",
      "def moyenne(valeurs):\n    return sum(valeurs) / len(valeurs)\n\n",
      "def moyenne(valeurs):\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n\ndef tester():\n    assert moyenne([10, 20]) == 15\n    assert moyenne([]) == 0\n    print(\"Tests réussis\")\n\ntester()\n",
      "D'abord le test qui échoue, puis la réparation qui le fait passer : les développeurs appellent ça le TDD (développement piloté par les tests).",
      ex("def moyenne(valeurs):\n    if not valeurs:\n        return 0\n    return sum(valeurs) / len(valeurs)\n\ndef tester():\n    assert moyenne([10, 20]) == 15\n    assert moyenne([]) == 0\n\ntester()\n", "Juste.",
         tests=["moyenne([])", "moyenne([4, 6])"], requis=[(r"assert\s+moyenne\(\[\]\)\s*==\s*0", "Écrire le test du cas limite : assert moyenne([]) == 0")])),
    X(5, "Difficile", "Classer et tester",
      "Page vide. Écrire classer(retards), qui renvoie un dictionnaire {\"a_l_heure\": …, \"leger\": …, \"grave\": …} : 0 minute, de 1 à 15, plus de 15. "
      "Écrire tester() avec au moins deux assert (dont la liste vide) et l'appeler.",
      "Partir de {\"a_l_heure\": 0, \"leger\": 0, \"grave\": 0} et ajouter 1 dans la bonne case pour chaque retard.", "",
      'def classer(retards):\n    c = {"a_l_heure": 0, "leger": 0, "grave": 0}\n    for r in retards:\n        if r == 0:\n            c["a_l_heure"] += 1\n        elif r <= 15:\n            c["leger"] += 1\n        else:\n            c["grave"] += 1\n    return c\n\ndef tester():\n    assert classer([0, 5, 20]) == {"a_l_heure": 1, "leger": 1, "grave": 1}\n    assert classer([]) == {"a_l_heure": 0, "leger": 0, "grave": 0}\n    print("Tests réussis")\n\ntester()\n',
      "Les tests décrivent ce que la fonction doit faire. Quelqu'un qui les lit comprend la fonction sans lire son code.",
      ex('def classer(retards):\n    c = {"a_l_heure": 0, "leger": 0, "grave": 0}\n    for r in retards:\n        if r == 0:\n            c["a_l_heure"] += 1\n        elif r <= 15:\n            c["leger"] += 1\n        else:\n            c["grave"] += 1\n    return c\n',
         "Juste.", tests=["classer([0, 5, 20])", "classer([])", "classer([15, 16, 0, 0])"],
         requis=[(r"(assert[\s\S]*){2}", "Écrire au moins deux assert dans tester()."), (r"\ntester\(\)", "Appeler tester().")])),
    X(6, "Difficile", "La meilleure ville",
      "Page vide. Écrire meilleure_ville(lignes), qui renvoie la ville dont le retard moyen est le plus petit (lignes est une liste de (ville, retard)). "
      "La tester avec au moins deux assert.",
      "Regrouper d'abord les retards par ville dans un dictionnaire de listes, calcule les moyennes, puis min(moyennes, key=moyennes.get).", "",
      'def meilleure_ville(lignes):\n    par_ville = {}\n    for v, r in lignes:\n        par_ville.setdefault(v, []).append(r)\n    moyennes = {v: sum(rs) / len(rs) for v, rs in par_ville.items()}\n    return min(moyennes, key=moyennes.get)\n\ndef tester():\n    assert meilleure_ville([("Reims", 12), ("Lille", 0), ("Reims", 0)]) == "Lille"\n    assert meilleure_ville([("Lyon", 4)]) == "Lyon"\n    print("Tests réussis")\n\ntester()\n',
      "Trois petites étapes (regrouper, faire la moyenne, choisir) dans une seule fonction, chacune lisible. Et key=moyennes.get réutilise la leçon sur les fonctions comme valeurs.",
      ex('def meilleure_ville(lignes):\n    par_ville = {}\n    for v, r in lignes:\n        par_ville.setdefault(v, []).append(r)\n    moyennes = {v: sum(rs) / len(rs) for v, rs in par_ville.items()}\n    return min(moyennes, key=moyennes.get)\n',
         "Juste.", tests=['meilleure_ville([("Reims", 12), ("Lille", 0), ("Reims", 0)])', 'meilleure_ville([("Lyon", 4)])', 'meilleure_ville([("A", 10), ("B", 4), ("B", 8)])'],
         requis=[(r"(assert[\s\S]*){2}", "Écrire au moins deux assert.")])),
]

# ---------------------------------------------------------------- 139 : mini-projet, la boîte à outils
DEPART139 = 'LIGNES = ["Reims;12", "Lille;0", "Reims;30", "Lyon;45", "Lille 8", "Lyon;abc", "Reims;3"]\n'
SOL139 = DEPART139 + '''
def lire_ligne(ligne):
    """Renvoie (ville, retard) ; lève ValueError si la ligne est illisible."""
    if ";" not in ligne:
        raise ValueError(f"il manque le ; dans {ligne!r}")
    ville, retard = ligne.split(";")
    return ville, int(retard)

def charger(lignes):
    """Renvoie les lignes lisibles et le nombre de lignes rejetées."""
    bonnes, rejetees = [], 0
    for l in lignes:
        try:
            bonnes.append(lire_ligne(l))
        except ValueError:
            rejetees += 1
    return bonnes, rejetees

def moyennes(bonnes):
    """Renvoie le retard moyen de chaque ville, arrondi à 1 décimale."""
    par_ville = {}
    for v, r in bonnes:
        par_ville.setdefault(v, []).append(r)
    return {v: round(sum(rs) / len(rs), 1) for v, rs in par_ville.items()}

def a_surveiller(moy, seuil=20):
    """Renvoie les villes au-dessus du seuil, de la pire à la moins pire."""
    villes = [v for v in moy if moy[v] > seuil]
    return sorted(villes, key=lambda v: moy[v], reverse=True)

def tester():
    assert lire_ligne("Reims;12") == ("Reims", 12)
    assert charger(["A;1", "x"]) == ([("A", 1)], 1)
    assert moyennes([("A", 10), ("A", 20)]) == {"A": 15.0}
    assert a_surveiller({"A": 30, "B": 5}) == ["A"]
    print("Tests réussis")

if __name__ == "__main__":
    tester()
    bonnes, rejetees = charger(LIGNES)
    moy = moyennes(bonnes)
    alerte = a_surveiller(moy)
    print(alerte, rejetees)
'''

AUTRE139 = ["Metz;25", "Metz;35", "Nancy;5", "x"]

L139 = {"id": 139, "module": MODULE, "etape": 3, "numero": 9, "type": "projet", "titre": "Mini-projet : la boîte à outils pour les retards",
        "intro": "L'équipe reçoit chaque matin un export texte des livraisons, avec des lignes abîmées. Elle a besoin d'une petite boîte à outils : lire une ligne, "
                 "charger le fichier en comptant les rejets, calculer le retard moyen par ville, et lister les villes à surveiller. "
                 "On écrit tout, depuis une page presque vide : les fonctions, leurs docstrings, leurs tests, et le point de départ.",
        "deja": "Toute l'étape : la méthode, return, les paramètres, les fonctions comme valeurs, raise et try, assert.",
        "nouveau": "Assembler plusieurs fonctions testées en un vrai petit outil.",
        "ecrire": {"titre": "À faire", "code": DEPART139, "depart": DEPART139,
                   "consigne": "Écrire les quatre fonctions ci-dessous, une fonction tester() avec au moins trois assert, puis le bloc if __name__ == \"__main__\": "
                               "qui lance les tests, charge LIGNES, calcule les moyennes et range dans alerte les villes à surveiller. Afficher alerte et le nombre de lignes rejetées. "
                               "L'outil doit marcher avec n'importe quel export.",
                   "objectifs": [["lire_ligne", "lire_ligne(ligne) renvoie (ville, retard), ou lève ValueError si la ligne est illisible"],
                                 ["charger", "charger(lignes) renvoie la liste des lignes lisibles et le nombre de rejets"],
                                 ["moyennes", "moyennes(bonnes) renvoie {ville: retard moyen arrondi à 1 décimale}"],
                                 ["a_surveiller", "a_surveiller(moy, seuil=20) renvoie les villes au-dessus du seuil, de la pire à la moins pire"],
                                 ["alerte", "Les villes à surveiller pour LIGNES, calculées dans le bloc if __name__ == \"__main__\":"]],
                   "indices": ["lire_ligne : if \";\" not in ligne: raise ValueError(...). Puis ville, retard = ligne.split(\";\") et return ville, int(retard) : int lève aussi ValueError pour « abc ».",
                               "charger : try: bonnes.append(lire_ligne(l)) / except ValueError: rejetees += 1, puis return bonnes, rejetees.",
                               "moyennes : regrouper d'abord par ville avec par_ville.setdefault(v, []).append(r).",
                               "a_surveiller : garder les villes dont la moyenne dépasse le seuil, puis sorted(..., key=lambda v: moy[v], reverse=True)."],
                   "solution": SOL139,
                   "exercice": ex(SOL139, "Bravo, l'étape « Écrire ses fonctions » est terminée. La boîte à outils est testée, et elle marche aussi sur un autre export : c'est vérifiée.",
                                  tests=['lire_ligne("Reims;12")', {"appel": 'lire_ligne("Reims 12")', "leve": "ValueError"}, {"appel": 'lire_ligne("Lyon;abc")', "leve": "ValueError"},
                                         'charger(["A;1", "x", "B;2"])', 'moyennes([("A", 10), ("A", 21), ("B", 4)])', 'a_surveiller({"A": 30, "B": 5, "C": 45})',
                                         'a_surveiller({"A": 30, "B": 5}, seuil=2)'],
                                  noms=["alerte", "rejetees", "moy"], affiche=["alerte"],
                                  requis=[(r"(assert[\s\S]*){3}", "Écrire au moins trois assert dans tester()."),
                                          (r"if __name__ == .__main__.\s*:", "Lancer le tout dans un bloc if __name__ == \"__main__\":")])}}
L139["ecrire"]["exercice"]["entrees"] = {"LIGNES": ["Reims;12", "Lille;0", "Reims;30", "Lyon;45", "Lille 8", "Lyon;abc", "Reims;3"]}
L139["ecrire"]["exercice"]["autres"] = [{"entrees": {"LIGNES": AUTRE139},
                                         "attendus": valeurs(SOL139.replace(DEPART139.strip(), "LIGNES = " + repr(AUTRE139)), ["alerte", "rejetees"])}]

# ---------------------------------------------------------------- 140 : les fonctions avec pandas
C140 = '''import pandas as pd

commandes = pd.read_csv("donnees/commandes.csv")

def niveau(retard):
    if retard == 0:
        return "a l'heure"
    return "leger" if retard <= 15 else "grave"

commandes["niveau"] = commandes["retard"].apply(niveau)
pire = commandes.groupby("ville")["retard"].agg(max)
ecart = commandes.groupby("ville")["retard"].agg(lambda r: r.max() - r.min())
commandes["cout"] = commandes["distance"] * 0.8 + commandes["poids"] * 0.1
print(commandes[["ville", "retard", "niveau"]])'''

S140_R1 = C140.split("\npire")[0] + "\ngraves = (commandes[\"niveau\"] == \"grave\").sum()\nprint(graves)"
S140_E = '''import pandas as pd

commandes = pd.read_csv("donnees/commandes.csv")

def zone(distance):
    if distance < 150:
        return "proche"
    if distance < 300:
        return "moyenne"
    return "loin"

commandes["zone"] = commandes["distance"].apply(zone)
n_loin = (commandes["zone"] == "loin").sum()
print(n_loin)'''

L140 = {"id": 140, "module": MODULE, "etape": 5, "numero": 5, "titre": "Comment utiliser mes fonctions avec pandas ?",
        "intro": "Les fonctions servent aussi sur un tableau entier. apply appelle la fonction sur chaque valeur d'une colonne, agg sur chaque groupe. "
                 "Mais attention : quand un calcul s'écrit directement avec les colonnes (un calcul « vectorisé »), il est souvent 100 fois plus rapide qu'apply. "
                 "On réserve apply aux règles qu'on ne sait pas écrire autrement.",
        "deja": "Écrire des fonctions, les passer en argument (leçon « Comment donner une fonction à une autre fonction ? »), et les colonnes pandas.",
        "nouveau": "apply sur une colonne, agg avec sa propre fonction, et quand préférer un calcul vectorisé.",
        "code": C140, "explications": {}, "deviner": [], "completer": None, "reparer": [], "ecrire": None}


def remplir140():
    L140["explications"] = {
        "1": E("On charge pandas.", [("pd", "le nom court habituel")], "pd.read_csv plante."),
        "3": E("Les 8 commandes : ville, distance, poids, retard.", [("commandes", "un tableau")], "commandes n'existe pas."),
        "5": E("Une fonction ordinaire, pour une seule valeur.", [("retard", "un nombre, pas une colonne")], "apply ne trouve pas niveau."),
        "6": E("Si le retard vaut 0…", [("retard == 0", "une comparaison sur un seul nombre")], "les livraisons à l'heure seraient « leger »."),
        "7": E("… c'est « a l'heure ».", [("return", "la fonction s'arrête ici pour ce retard")], "on continuerait au cas suivant."),
        "8": E("Sinon, léger jusqu'à 15 minutes, grave au-delà.", [("x if condition else y", "un if écrit en une ligne")], "la fonction renvoie None."),
        "10": E("apply appelle niveau sur chaque retard de la colonne, et range les réponses dans une nouvelle colonne.",
                [("apply(niveau)", "la fonction, sans parenthèses : pandas l'appelle 8 fois"), ("commandes[\"niveau\"] =", "une colonne de plus")],
                "la colonne niveau n'existe pas."),
        "11": E("agg reçoit une fonction et l'applique à chaque groupe : ici, le pire retard de chaque ville.", [("agg(max)", "max reçoit la colonne retard d'une ville")],
                "pire n'existe pas."),
        "12": E("Sa propre règle, écrite sur place : l'écart entre le pire et le meilleur retard de chaque ville.", [("lambda r:", "r est la colonne retard d'une ville")],
                "ecart n'existe pas."),
        "13": E("Un calcul vectorisé : pas de fonction, pas d'apply. pandas calcule toute la colonne d'un coup.",
                [("colonne * 0.8", "s'applique aux 8 lignes à la fois"), ("à retenir", "sur un million de lignes, c'est des dizaines de fois plus rapide qu'apply")],
                "la colonne cout n'existe pas."),
        "14": E("Afficher les colonnes utiles.", [("[[\"ville\", \"retard\", \"niveau\"]]", "une liste de colonnes")], "rien ne s'affiche.")}
    L140["deviner"] = [
        D("def niveau(retard): …", 'commandes["retard"].apply(niveau())', "Que se passe-t-il ?",
          [("Ça marche", "Non : niveau() appelle la fonction tout de suite, sans retard."), ("Une erreur", "Oui : TypeError. On donne la fonction (niveau), pandas l'appelle."),
           ("Une colonne vide", "Non.")], 1),
        D("def niveau(retard): if retard == 0: …", 'niveau(commandes["retard"])', "Que se passe-t-il ?",
          [("Une colonne de niveaux", "Non : la fonction reçoit toute la colonne d'un coup, et if ne sait pas dire si une colonne entière est « égale à 0 »."),
           ("Une erreur « truth value … is ambiguous »", "Oui : ValueError. Une fonction écrite pour une valeur s'utilise avec apply, qui lui donne les valeurs une par une."),
           ("« a l'heure »", "Non.")], 1),
        D("On veut le coût : distance × 0.8 + poids × 0.1.", "Laquelle choisir sur un fichier d'un million de lignes ?",
          "Quelle écriture est la plus rapide ?",
          [("apply avec une fonction cout(ligne)", "Non : apply appelle la fonction un million de fois, en Python."),
           ("commandes[\"distance\"] * 0.8 + commandes[\"poids\"] * 0.1", "Oui : le calcul vectorisé est fait en une fois par pandas. apply sert pour les règles qu'on ne sait pas écrire avec les colonnes.")], 1)]
    L140["completer"] = C(C140, [(10, "apply"), (11, "groupby"), (11, "agg")],
                          "Compléter : la fonction appliquée à chaque retard, puis une fonction appliquée à chaque groupe.",
                          ["Premier trou : la méthode qui appelle une fonction sur chaque valeur d'une colonne.", "Deuxième trou : la méthode qui fait des groupes, un par ville.",
                           "Troisième trou : la méthode qui applique une fonction à chaque groupe."],
                          "C'est juste : apply pour les valeurs, agg pour les groupes.")
    L140["reparer"] = [
        R("La colonne niveau plante. Lire l'erreur : que reçoit apply ?", C140.split("\npire")[0].replace("apply(niveau)", "apply(niveau())") + "\ngraves = (commandes[\"niveau\"] == \"grave\").sum()\nprint(graves)",
          ex(S140_R1, "Réparé : apply reçoit la fonction, et l'appelle pour chaque retard.", noms=["graves"], fichiers=["donnees/commandes.csv"]),
          S140_R1),
        R("Ce code appelle la fonction sur toute la colonne d'un coup, et Python refuse. La faire appeler sur chaque retard.",
          C140.split("\ncommandes[\"niveau\"]")[0] + "\ncommandes[\"niveau\"] = niveau(commandes[\"retard\"])\ngraves = (commandes[\"niveau\"] == \"grave\").sum()\nprint(graves)",
          ex(S140_R1, "Réparé : niveau est écrite pour un seul retard, apply les lui donne un par un.", noms=["graves"], fichiers=["donnees/commandes.csv"]),
          S140_R1)]
    L140["ecrire"] = {"consigne": "Écrire zone(distance) : « proche » sous 150 km, « moyenne » sous 300 km, « loin » au-delà. Ajouter la colonne zone avec apply, "
                                  "puis range dans n_loin le nombre de commandes « loin ». Afficher n_loin.",
                      "indices": ["La fonction : deux if avec return, puis return \"loin\".", "commandes[\"zone\"] = commandes[\"distance\"].apply(zone)",
                                  "n_loin = (commandes[\"zone\"] == \"loin\").sum()"],
                      "solution": S140_E,
                      "exercice": ex(S140_E, "C'est juste : la fonction a classé chaque commande, et c'est vérifiée sur un autre fichier.",
                                     tests=["zone(100)", "zone(150)", "zone(470)"], noms=["n_loin"], affiche=["n_loin"], fichiers=["donnees/commandes.csv"],
                                     autres=[autre_fichier(S140_E, ["n_loin"])])}


remplir140()

BASE = 'import pandas as pd\n\ncommandes = pd.read_csv("donnees/commandes.csv")\n'
S140 = [
    X(1, "Facile", "Appliquer une fonction donnée", "en_heures est écrite. Ajouter la colonne heures (le retard en heures) avec apply, puis ranger dans total_heures la somme de cette colonne.",
      "commandes[\"heures\"] = commandes[\"retard\"].apply(en_heures), puis total_heures = commandes[\"heures\"].sum().",
      BASE + "\ndef en_heures(minutes):\n    return minutes / 60\n\n",
      BASE + "\ndef en_heures(minutes):\n    return minutes / 60\n\ncommandes[\"heures\"] = commandes[\"retard\"].apply(en_heures)\ntotal_heures = commandes[\"heures\"].sum()\nprint(total_heures)\n",
      "Ici, commandes[\"retard\"] / 60 ferait la même chose, plus vite. apply est utile quand la règle a des if.",
      ex(BASE + "\ndef en_heures(minutes):\n    return minutes / 60\n\ncommandes[\"heures\"] = commandes[\"retard\"].apply(en_heures)\ntotal_heures = commandes[\"heures\"].sum()\n", "Juste.",
         noms=["total_heures"], requis=[(r"\.apply\(en_heures\)", "Utiliser .apply(en_heures).")], fichiers=["donnees/commandes.csv"])),
    X(2, "Facile", "Une lambda dans apply", "Ajouter la colonne ville_maj (la ville en majuscules) avec apply et une lambda. Ranger dans premiere la première valeur de cette colonne.",
      "commandes[\"ville_maj\"] = commandes[\"ville\"].apply(lambda v: v.upper()). Puis premiere = commandes[\"ville_maj\"][0].", BASE,
      BASE + "commandes[\"ville_maj\"] = commandes[\"ville\"].apply(lambda v: v.upper())\npremiere = commandes[\"ville_maj\"][0]\nprint(premiere)\n",
      "Pour le texte, pandas a aussi commandes[\"ville\"].str.upper(), vectorisé. Bon à savoir quand le fichier est gros.",
      ex(BASE + "commandes[\"ville_maj\"] = commandes[\"ville\"].apply(lambda v: v.upper())\npremiere = commandes[\"ville_maj\"][0]\n", "Juste.", noms=["premiere"],
         requis=[(r"apply\(\s*lambda", "Utiliser apply avec une lambda.")], fichiers=["donnees/commandes.csv"])),
    X(3, "Moyen", "agg avec sa propre règle", "Ranger dans etendue l'écart entre le plus grand et le plus petit retard de chaque ville (groupby puis agg avec une lambda), puis dans etendue_lyon la valeur pour Lyon.",
      "etendue = commandes.groupby(\"ville\")[\"retard\"].agg(lambda r: r.max() - r.min()), puis etendue[\"Lyon\"].", BASE,
      BASE + "etendue = commandes.groupby(\"ville\")[\"retard\"].agg(lambda r: r.max() - r.min())\netendue_lyon = etendue[\"Lyon\"]\nprint(etendue_lyon)\n",
      "agg donne à la fonction toute la colonne d'un groupe : ici, les retards d'une ville.",
      ex(BASE + "etendue = commandes.groupby(\"ville\")[\"retard\"].agg(lambda r: r.max() - r.min())\netendue_lyon = etendue[\"Lyon\"]\n", "Juste.", noms=["etendue_lyon"],
         requis=[(r"\.agg\(", "Utiliser .agg(…) après groupby.")], fichiers=["donnees/commandes.csv"])),
    X(4, "Moyen", "Une fonction qui lit toute une ligne",
      "Écrire cout(ligne), qui renvoie ligne[\"distance\"] × 0.8 + ligne[\"poids\"] × 0.1. Ajouter la colonne cout avec apply(cout, axis=1), puis ranger dans total le total arrondi à 2 décimales.",
      "axis=1 donne à la fonction une ligne entière : ligne[\"distance\"], ligne[\"poids\"]…", BASE,
      BASE + "\ndef cout(ligne):\n    return ligne[\"distance\"] * 0.8 + ligne[\"poids\"] * 0.1\n\ncommandes[\"cout\"] = commandes.apply(cout, axis=1)\ntotal = round(commandes[\"cout\"].sum(), 2)\nprint(total)\n",
      "apply(…, axis=1) sert quand la règle mélange plusieurs colonnes. Ici, la leçon montre la version vectorisée, plus rapide.",
      ex(BASE + "\ndef cout(ligne):\n    return ligne[\"distance\"] * 0.8 + ligne[\"poids\"] * 0.1\n\ncommandes[\"cout\"] = commandes.apply(cout, axis=1)\ntotal = round(commandes[\"cout\"].sum(), 2)\n",
         "Juste.", noms=["total"], requis=[(r"axis\s*=\s*1", "Utiliser apply(cout, axis=1).")], fichiers=["donnees/commandes.csv"])),
    X(5, "Difficile", "Remplacer apply par un calcul vectorisé",
      "La colonne grave est calculée avec apply. L'écrire sans apply, avec np.where : « oui » si le retard dépasse 15, « non » sinon. Ranger dans n_graves le nombre de « oui ».",
      "import numpy as np. commandes[\"grave\"] = np.where(commandes[\"retard\"] > 15, \"oui\", \"non\").",
      BASE + 'commandes["grave"] = commandes["retard"].apply(lambda r: "oui" if r > 15 else "non")\n',
      'import numpy as np\n' + BASE + 'commandes["grave"] = np.where(commandes["retard"] > 15, "oui", "non")\nn_graves = (commandes["grave"] == "oui").sum()\nprint(n_graves)\n',
      "np.where fait le même travail qu'un if, mais sur toute la colonne d'un coup. Sur un gros fichier, la différence se compte en minutes.",
      ex('import numpy as np\n' + BASE + 'commandes["grave"] = np.where(commandes["retard"] > 15, "oui", "non")\nn_graves = (commandes["grave"] == "oui").sum()\n', "Juste.",
         noms=["n_graves"], requis=[(r"np\.where", "Utiliser np.where(condition, \"oui\", \"non\").")],
         interdits=[(r"\.apply\(", "Le but est d'écrire la colonne sans apply.")], fichiers=["donnees/commandes.csv"])),
    X(6, "Difficile", "La part de retards par ville",
      "Écrire part_retard(retards), qui renvoie la part des retards supérieurs à 0 (entre 0 et 1). L'appliquer à chaque ville avec groupby et agg, et ranger dans part_reims la valeur de Reims.",
      "Dans la fonction : (retards > 0).mean() : la moyenne de vrais et de faux donne une part. Puis commandes.groupby(\"ville\")[\"retard\"].agg(part_retard).", BASE,
      BASE + "\ndef part_retard(retards):\n    return (retards > 0).mean()\n\nparts = commandes.groupby(\"ville\")[\"retard\"].agg(part_retard)\npart_reims = parts[\"Reims\"]\nprint(part_reims)\n",
      "La fonction reçoit une colonne (les retards d'une ville) : à l'intérieur, on peut faire des calculs vectorisés.",
      ex(BASE + "\ndef part_retard(retards):\n    return (retards > 0).mean()\n\nparts = commandes.groupby(\"ville\")[\"retard\"].agg(part_retard)\npart_reims = parts[\"Reims\"]\n", "Juste.",
         noms=["part_reims"], requis=[(r"agg\(part_retard\)", "Appliquer la fonction avec .agg(part_retard).")], fichiers=["donnees/commandes.csv"],
         autres=[autre_fichier(BASE + "\ndef part_retard(retards):\n    return (retards > 0).mean()\n\nparts = commandes.groupby(\"ville\")[\"retard\"].agg(part_retard)\npart_reims = parts[\"Reims\"]\n", ["part_reims"])])),
]

LECONS = [L138, L139, L140]
EXOS = {138: S138, 140: S140}
