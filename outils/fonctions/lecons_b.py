"""Leçons 135 à 137 : documenter et typer, une fonction comme valeur, prévoir les erreurs."""
from commun_fn import E, D, ex, C, R, X
from lecons_a import L

DOC = r'def \w+\([^)]*\)[^:]*:\s*\n\s+(\"\"\"|\'\'\')'

# ---------------------------------------------------------------- 135 : documenter et typer
C135 = '''def cout_livraison(km: float, poids: float, tarif: float = 0.8) -> float:
    """Renvoie le coût d'une livraison, en euros.

    km : la distance ; poids : en kilos ; tarif : en euros par km.
    """
    return round(km * tarif + poids * 0.1, 2)

c = cout_livraison(120, 30)
print(c)
print(cout_livraison.__doc__)'''

S135_R1 = '''def prix_ttc(ht: float) -> float:
    """Renvoie le prix TTC."""
    return round(ht * 1.2, 2)

total = prix_ttc(100) + prix_ttc(50)
print(total)'''

S135_R2 = '''def vitesse(km: float, minutes: float) -> float:
    """Renvoie la vitesse moyenne en km/h."""
    return km / (minutes / 60)

print(vitesse(120, 90))'''

S135_E = '''def consommation(litres: float, km: float) -> float:
    """Renvoie la consommation en litres pour 100 km, arrondie à 1 décimale."""
    return round(litres / km * 100, 1)

print(consommation(60, 240))'''

L135 = L(135, 5, "Comment dire ce qu'une fonction attend et ce qu'elle renvoie ?",
    "Dans trois mois, quelqu'un relira la fonction. Les types (km: float, -> float) disent ce qu'elle attend et ce qu'elle renvoie ; "
    "la docstring, entre triple guillemets, explique à quoi elle sert. Python ne vérifie pas les types, mais les éditeurs, les outils de test "
    "et FastAPI, eux, s'en servent : c'est grâce à distance: float qu'une API refuse « abc ».",
    "Écrire une fonction avec des paramètres et des valeurs par défaut.",
    "Les annotations de type, la docstring, et ce qu'elles changent (ou pas) à l'exécution.",
    C135,
    {"1": E("Une fonction annotée : chaque paramètre dit ce qu'il attend, et la flèche dit ce qui sort.",
            [("km: float", "« km est un nombre à virgule »"), ("tarif: float = 0.8", "le type, puis la valeur par défaut"),
             ("-> float", "elle renvoie un nombre à virgule"), ("à savoir", "Python ne contrôle rien : ce sont des indications pour les humains et les outils")],
            "pas de fonction : l'appel plante."),
     "6": E("Le calcul, comme d'habitude. La docstring juste au-dessus n'est pas exécutée : Python la range dans la fonction.",
            [("\"\"\"…\"\"\"", "la docstring : la première chose écrite dans la fonction"), ("round(…, 2)", "arrondi au centime")],
            "la fonction renvoie None."),
     "8": E("Un appel normal : les annotations ne changent rien à la façon d'appeler.", [("cout_livraison(120, 30)", "120 × 0.8 + 30 × 0.1")], "c n'existe pas."),
     "9": E("Afficher le coût.", [("99.0", "le résultat")], "le coût ne s'affiche pas."),
     "10": E("Afficher la docstring : c'est ce que montre help(cout_livraison), et ce que l'éditeur affiche au survol.",
             [("__doc__", "la docstring, gardée dans la fonction")], "on ne voit pas la documentation.")},
    [D("def cout_livraison(km: float, poids: float) -> float: …", 'cout_livraison("120", 30)', "Que se passe-t-il ?",
       [("Python refuse avant d'appeler", "Non : Python ne vérifie pas les annotations."),
        ("Une erreur pendant le calcul", "Oui : TypeError, car on ne peut pas multiplier le texte \"120\" par 0.8. Les types ne protègent que si un outil les vérifie, comme FastAPI."),
        ("Ça marche", "Non : \"120\" est un texte.")], 1),
     D("On enlève -> float de la première ligne.", "cout_livraison(120, 30)", "Le résultat change-t-il ?",
       [("Oui", "Non : l'annotation est une indication, pas une instruction."), ("Non", "Oui : 99.0 dans les deux cas. Les annotations servent à ceux qui lisent et aux outils.")], 1),
     D("La fonction commence par \"\"\"Renvoie le coût d'une livraison.\"\"\"", "help(cout_livraison)", "Qu'affiche help ?",
       [("Le code de la fonction", "Non : help ne montre pas le code."), ("Sa signature et sa docstring", "Oui : c'est la même chose que help(pd.read_csv) pour pandas."),
        ("Rien", "Non.")], 1)],
    C(C135, [(1, "float"), (1, "->"), (2, '"""')],
      "Compléter les annotations et le début de la docstring.",
      ["Premier trou : le type d'une distance qui peut avoir des décimales.", "Deuxième trou : le symbole qui annonce ce que la fonction renvoie.",
       "Troisième trou : comment commence une docstring ?"],
      "C'est juste : la première ligne dit tout ce qu'il faut savoir pour appeler la fonction."),
    [R("L'annotation promet un nombre (-> float), mais la fonction renvoie du texte. Le programme plante au moment d'additionner. Tiens la promesse : renvoyer un nombre arrondi au centime.",
       '''def prix_ttc(ht: float) -> float:
    """Renvoie le prix TTC."""
    return f"{ht * 1.2} €"

total = prix_ttc(100) + prix_ttc(50)
print(total)''',
       ex(S135_R1, "Réparé : la fonction renvoie bien ce qu'elle annonce. L'affichage avec « € » se fait au moment de print, pas dans le calcul.",
          tests=["prix_ttc(100)", "prix_ttc(9.99)"], noms=["total"], affiche=["total"]),
       S135_R1),
     R("La collègue ne sait pas quoi donner à cette fonction ni ce qu'elle renvoie. Ajouter les types (float pour chaque paramètre, -> float) et une docstring d'une ligne.",
       '''def vitesse(km, minutes):
    return km / (minutes / 60)

print(vitesse(120, 90))''',
       ex(S135_R2, "Réparé : la première ligne et la docstring suffisent pour l'utiliser sans lire le calcul.",
          tests=["vitesse(120, 90)"],
          requis=[(r"km\s*:\s*float", "Annoter km : km: float."), (r"minutes\s*:\s*float", "Annoter minutes : minutes: float."),
                  (r"\)\s*->\s*float\s*:", "Ajouter ce que la fonction renvoie : -> float, juste avant les deux-points."),
                  (DOC, "Ajouter une docstring : une ligne entre triple guillemets, juste sous def.")]),
       S135_R2)],
    {"consigne": "Écrire consommation(litres, km), avec des types (float) et une docstring, qui renvoie la consommation en litres pour 100 km, arrondie à 1 décimale. "
                 "Afficher le résultat pour 60 litres sur 240 km.",
     "indices": ["La première ligne : def consommation(litres: float, km: float) -> float:", "Juste dessous : \"\"\"Renvoie la consommation en litres pour 100 km.\"\"\"",
                 "Le calcul : round(litres / km * 100, 1)"],
     "solution": S135_E,
     "exercice": ex(S135_E, "C'est juste : une fonction qu'on peut utiliser sans la relire.", tests=["consommation(60, 240)", "consommation(33, 100)"],
                    affiche=["25.0"], requis=[(r"litres\s*:\s*float", "Annoter litres : litres: float."), (r"km\s*:\s*float", "Annoter km : km: float."),
                                              (r"->\s*float", "Indiquer ce qu'elle renvoie : -> float."), (DOC, "Ajouter une docstring juste sous def.")])})

S135 = [
    X(1, "Facile", "Ajouter les types", "Ajouter les annotations : poids est un nombre à virgule, et la fonction renvoie un nombre à virgule.",
      "def en_kg(poids: float) -> float:", "def en_kg(poids):\n    return poids / 1000\n", "def en_kg(poids: float) -> float:\n    return poids / 1000\n",
      "Une première ligne annotée se lit comme une phrase : « en_kg reçoit un nombre et renvoie un nombre ».",
      ex("def en_kg(poids: float) -> float:\n    return poids / 1000\n", "Juste.", tests=["en_kg(2500)"],
         requis=[(r"poids\s*:\s*float", "Annoter poids : poids: float."), (r"->\s*float", "Ajouter -> float avant les deux-points.")])),
    X(2, "Facile", "Écrire une docstring", "Ajouter une docstring d'une ligne qui dit ce que renvoie la fonction.",
      "Juste sous def, décalé : \"\"\"Renvoie le nombre de colis en retard.\"\"\"",
      "def nb_en_retard(retards: list) -> int:\n    return len([r for r in retards if r > 0])\n",
      "def nb_en_retard(retards: list) -> int:\n    \"\"\"Renvoie le nombre de livraisons en retard.\"\"\"\n    return len([r for r in retards if r > 0])\n",
      "Une bonne docstring commence par un verbe : « Renvoie… ». Elle dit quoi, pas comment.",
      ex("def nb_en_retard(retards: list) -> int:\n    \"\"\"Renvoie le nombre de livraisons en retard.\"\"\"\n    return len([r for r in retards if r > 0])\n", "Juste.",
         tests=["nb_en_retard([0, 5, 12])"], requis=[(DOC, "Ajouter la docstring juste sous la ligne def, entre triple guillemets.")])),
    X(3, "Moyen", "Est-ce urgent ?",
      "Écrire est_urgent(delai_h), annotée (delai_h est un entier, elle renvoie un booléen) et documentée : elle renvoie True si le délai est de moins de 24 heures.",
      "def est_urgent(delai_h: int) -> bool:, une docstring, puis return delai_h < 24.", "def est_urgent(delai_h):\n    pass\n",
      "def est_urgent(delai_h: int) -> bool:\n    \"\"\"Renvoie True si le délai est de moins de 24 heures.\"\"\"\n    return delai_h < 24\n",
      "bool est le type de True et False. Annoter -> bool dit qu'on peut écrire if est_urgent(…):.",
      ex("def est_urgent(delai_h: int) -> bool:\n    \"\"\"Renvoie True si le délai est de moins de 24 heures.\"\"\"\n    return delai_h < 24\n", "Juste.",
         tests=["est_urgent(12)", "est_urgent(24)", "est_urgent(48)"],
         requis=[(r"delai_h\s*:\s*int", "Annoter delai_h : delai_h: int."), (r"->\s*bool", "Elle renvoie un booléen : -> bool."), (DOC, "Ajouter une docstring.")])),
    X(4, "Moyen", "Lire la documentation",
      "frais_stockage est documentée. Lire sa docstring, puis ranger dans f le coût de 3 palettes stockées 10 jours en zone froide. Afficher f.",
      "La docstring dit l'ordre : jours, puis palettes, puis froid. Le froid est une option : froid=True.",
      'def frais_stockage(jours: int, palettes: int, froid: bool = False) -> float:\n    """Renvoie le coût du stockage en euros.\n\n    jours : durée ; palettes : nombre de palettes ; froid : True pour la zone froide (prix doublé).\n    """\n    prix = jours * palettes * 1.5\n    return prix * 2 if froid else prix\n\n',
      'def frais_stockage(jours: int, palettes: int, froid: bool = False) -> float:\n    """Renvoie le coût du stockage en euros.\n\n    jours : durée ; palettes : nombre de palettes ; froid : True pour la zone froide (prix doublé).\n    """\n    prix = jours * palettes * 1.5\n    return prix * 2 if froid else prix\n\nf = frais_stockage(10, 3, froid=True)\nprint(f)\n',
      "On a utilisé la fonction sans lire son calcul : c'est à ça que sert une docstring.",
      ex('def frais_stockage(jours: int, palettes: int, froid: bool = False) -> float:\n    prix = jours * palettes * 1.5\n    return prix * 2 if froid else prix\n\nf = frais_stockage(10, 3, froid=True)\nprint(f)\n',
         "Juste.", noms=["f"], affiche=["f"],
         erreurs=[{"nom": "f", "valeur": 45.0, "message": "C'est le prix sans la zone froide. Ajouter froid=True."}])),
    X(5, "Difficile", "Des types pour des listes et des dictionnaires",
      "Écrire retards_par_ville(villes, retards), annotée : villes: list[str], retards: list[int], et elle renvoie dict[str, int]. "
      "Elle renvoie le total des retards de chaque ville (les deux listes vont ensemble : la ville i a le retard i).",
      "zip(villes, retards) parcourt les deux listes ensemble. totaux[v] = totaux.get(v, 0) + r.",
      "def retards_par_ville(villes, retards):\n    pass\n",
      "def retards_par_ville(villes: list[str], retards: list[int]) -> dict[str, int]:\n    \"\"\"Renvoie le total des retards de chaque ville.\"\"\"\n    totaux = {}\n    for v, r in zip(villes, retards):\n        totaux[v] = totaux.get(v, 0) + r\n    return totaux\n",
      "list[str] se lit « une liste de textes ». C'est la même notation que celle de FastAPI ou de Pydantic.",
      ex("def retards_par_ville(villes: list[str], retards: list[int]) -> dict[str, int]:\n    totaux = {}\n    for v, r in zip(villes, retards):\n        totaux[v] = totaux.get(v, 0) + r\n    return totaux\n",
         "Juste.", tests=['retards_par_ville(["Reims", "Lille", "Reims"], [12, 0, 30])', "retards_par_ville([], [])"],
         requis=[(r"villes\s*:\s*list\[str\]", "Annoter villes : villes: list[str]."), (r"retards\s*:\s*list\[int\]", "Annoter retards : retards: list[int]."),
                 (r"->\s*dict\[str,\s*int\]", "Elle renvoie dict[str, int].")])),
    X(6, "Difficile", "Une étiquette documentée",
      "Écrire etiquette(colis, ville, poids), annotée et documentée, qui renvoie par exemple « P12 · REIMS · 3.5 kg ».",
      "f\"{colis} · {ville.upper()} · {poids} kg\". Types : str, str, float, et -> str.", "def etiquette(colis, ville, poids):\n    pass\n",
      "def etiquette(colis: str, ville: str, poids: float) -> str:\n    \"\"\"Renvoie le texte de l'étiquette d'un colis.\"\"\"\n    return f\"{colis} · {ville.upper()} · {poids} kg\"\n",
      "Une fonction bien annotée et documentée peut être utilisée par toute l'équipe sans explication.",
      ex("def etiquette(colis: str, ville: str, poids: float) -> str:\n    return f\"{colis} · {ville.upper()} · {poids} kg\"\n", "Juste.",
         tests=['etiquette("P12", "Reims", 3.5)', 'etiquette("P1", "lille", 12.0)'],
         requis=[(r"colis\s*:\s*str", "Annoter colis : colis: str."), (r"poids\s*:\s*float", "Annoter poids : poids: float."), (r"->\s*str", "Elle renvoie un texte : -> str."),
                 (DOC, "Ajouter une docstring.")])),
]

# ---------------------------------------------------------------- 136 : une fonction comme valeur
C136 = '''livraisons = [("Reims", 12), ("Lyon", 45), ("Lille", 0)]

def retard(l):
    return l[1]

triees = sorted(livraisons, key=retard)
pires = sorted(livraisons, key=lambda l: l[1], reverse=True)
en_retard = list(filter(lambda l: l[1] > 10, livraisons))
print(triees[0], pires[0], len(en_retard))'''

S136_R1 = '''livraisons = [("Reims", 12), ("Lyon", 45), ("Lille", 0)]

def retard(l):
    return l[1]

triees = sorted(livraisons, key=retard)
print(triees)'''

S136_R2 = '''livraisons = [("Reims", 12), ("Lyon", 45), ("Lille", 0)]
pires = sorted(livraisons, key=lambda l: l[1], reverse=True)
ville = pires[0][0]
print(ville)'''

S136_E = '''colis = [{"id": "P1", "poids": 3.5}, {"id": "P2", "poids": 0.8}, {"id": "P3", "poids": 12.0}, {"id": "P4", "poids": 2.4}]
ordre = sorted(colis, key=lambda c: c["poids"], reverse=True)
lourds = [c["id"] for c in colis if c["poids"] > 2]
print(ordre[0]["id"], lourds)'''

L136 = L(136, 6, "Comment donner une fonction à une autre fonction ?",
    "En Python, une fonction est une valeur comme une autre : on peut la donner à sorted pour dire comment trier, à filter pour dire quoi garder, "
    "à apply en pandas, ou à agg. Pour une petite règle d'une ligne, on l'écrit sur place avec lambda. "
    "Et le @ qu'on voit au-dessus de certaines fonctions (comme @app.get en FastAPI) repose sur la même idée.",
    "Écrire des fonctions, les listes et les tuples.",
    "Passer une fonction en argument (key=, filter), écrire une lambda, et comprendre ce que fait un @ (un décorateur).",
    C136,
    {"1": E("Trois livraisons : (ville, retard).", [("(\"Reims\", 12)", "un tuple : la ville en position 0, le retard en position 1")], "livraisons n'existe pas."),
     "3": E("Une petite fonction qui dit quoi regarder dans une livraison.", [("retard", "le nom qu'on donnera à sorted, sans parenthèses")], "key=retard plante."),
     "4": E("Renvoyer le retard d'une livraison.", [("l[1]", "la deuxième case du tuple")], "la fonction renvoie None et le tri plante."),
     "6": E("Trier selon ce que renvoie retard pour chaque livraison.", [("key=retard", "on donne la fonction elle-même, sans () : sorted l'appellera pour chaque livraison"),
                                                                       ("à savoir", "regarde le dessin : retard est appelée trois fois, une par livraison")],
            "triees n'existe pas."),
     "7": E("La même règle écrite sur place, avec lambda, et dans l'ordre décroissant.", [("lambda l: l[1]", "une fonction sans nom : reçoit l, renvoie l[1]"),
                                                                                        ("reverse=True", "du plus grand au plus petit")],
            "pires n'existe pas."),
     "8": E("Garder les livraisons dont la règle répond vrai.", [("filter(règle, liste)", "appelle la règle sur chaque élément"), ("list(…)", "filter donne les résultats au fur et à mesure : list les rassemble")],
            "en_retard n'existe pas."),
     "9": E("La plus en avance, la plus en retard, et combien dépassent 10 minutes.", [("triees[0]", "(\"Lille\", 0)"), ("pires[0]", "(\"Lyon\", 45)")], "rien ne s'affiche.")},
    [D("def retard(l): return l[1]", "sorted(livraisons, key=retard())", "Que se passe-t-il ?",
       [("Le tri marche", "Non : avec (), on appelle retard tout de suite, sans livraison."), ("Une erreur", "Oui : TypeError, il manque l'argument l. On donne la fonction (retard), on ne l'appelle pas (retard())."),
        ("Le tri est inversé", "Non.")], 1),
     D("lambda l: l[1]", "C'est la même chose que…", "Laquelle ?",
       [("def f(l): print(l[1])", "Non : une lambda renvoie, elle n'affiche pas."), ("def f(l): return l[1]", "Oui : une lambda, c'est une fonction d'une seule expression, renvoyée automatiquement."),
        ("l[1]", "Non : l[1] est une valeur, pas une fonction.")], 1),
     D("En FastAPI, on écrit @app.get(\"/prevoir\") juste au-dessus de def prevoir(...).", "@app.get(\"/prevoir\")", "Que fait ce @ ?",
       [("Il commente la fonction", "Non : un commentaire commence par #."), ("Il donne la fonction à app.get, qui l'enregistre comme guichet", "Oui : c'est comme écrire prevoir = app.get(\"/prevoir\")(prevoir). Un décorateur reçoit la fonction et la renvoie, enregistrée ou emballée."),
        ("Il l'exécute tout de suite", "Non : la fonction sera appelée plus tard, à chaque question.")], 1)],
    C(C136, [(6, "retard"), (7, "lambda"), (7, "True")],
      "Compléter les deux tris.",
      ["Premier trou : le nom de la fonction qui donne le retard, sans parenthèses.", "Deuxième trou : le mot pour écrire une petite fonction sur place.", "Troisième trou : pour trier du plus grand au plus petit, reverse vaut…"],
      "C'est juste : la même règle, une fois nommée, une fois écrite sur place."),
    [R("Le tri plante. Lire l'erreur : que reçoit vraiment sorted ?",
       '''livraisons = [("Reims", 12), ("Lyon", 45), ("Lille", 0)]

def retard(l):
    return l[1]

triees = sorted(livraisons, key=retard())
print(triees)''',
       ex(S136_R1, "Réparé : on donne la fonction à sorted, c'est lui qui l'appelle pour chaque livraison.", noms=["triees"]),
       S136_R1),
     R("On veut la livraison la plus en retard, mais le programme affiche Reims : il trie par ordre alphabétique décroissant.",
       '''livraisons = [("Reims", 12), ("Lyon", 45), ("Lille", 0)]
pires = sorted(livraisons, key=lambda l: l[0], reverse=True)
ville = pires[0][0]
print(ville)''',
       ex(S136_R2, "Réparé : l[1] est le retard, l[0] était la ville.", noms=["ville"], affiche=["ville"]),
       S136_R2)],
    {"consigne": "colis est une liste de dictionnaires. Ranger dans ordre les colis du plus lourd au plus léger (sorted avec une lambda), "
                 "et dans lourds la liste des id des colis de plus de 2 kg, dans l'ordre de départ. Afficher l'id du plus lourd et lourds.",
     "code": 'colis = [{"id": "P1", "poids": 3.5}, {"id": "P2", "poids": 0.8}, {"id": "P3", "poids": 12.0}, {"id": "P4", "poids": 2.4}]\n',
     "indices": ["ordre = sorted(colis, key=lambda c: c[\"poids\"], reverse=True)", "lourds = [c[\"id\"] for c in colis if c[\"poids\"] > 2]"],
     "solution": S136_E,
     "exercice": ex(S136_E, "C'est juste : une règle donnée à sorted, une autre pour filtrer.", noms=["ordre", "lourds"], affiche=["lourds"],
                    requis=[(r"key\s*=\s*lambda", "Trier avec sorted(colis, key=lambda c: …).")])})

S136 = [
    X(1, "Facile", "Trier par distance", "Écrire distance(l), qui renvoie la distance d'une livraison (position 1), puis range dans proches les livraisons triées de la plus proche à la plus loin.",
      "def distance(l): return l[1]. Puis proches = sorted(livraisons, key=distance).",
      'livraisons = [("Lyon", 470), ("Reims", 95), ("Lille", 220)]\n',
      'livraisons = [("Lyon", 470), ("Reims", 95), ("Lille", 220)]\n\ndef distance(l):\n    return l[1]\n\nproches = sorted(livraisons, key=distance)\nprint(proches)\n',
      "Une fonction de clé dit à sorted quoi comparer.",
      ex('livraisons = [("Lyon", 470), ("Reims", 95), ("Lille", 220)]\n\ndef distance(l):\n    return l[1]\n\nproches = sorted(livraisons, key=distance)\n', "Juste.",
         tests=['distance(("Metz", 60))'], noms=["proches"])),
    X(2, "Facile", "La plus proche, avec une lambda", "Ranger dans proche la livraison la plus proche, avec min et une lambda.",
      "min accepte aussi key= : min(livraisons, key=lambda l: l[1]).", 'livraisons = [("Lyon", 470), ("Reims", 95), ("Lille", 220)]\n',
      'livraisons = [("Lyon", 470), ("Reims", 95), ("Lille", 220)]\nproche = min(livraisons, key=lambda l: l[1])\nprint(proche)\n',
      "min, max et sorted acceptent tous key=. La même idée sert partout.",
      ex('livraisons = [("Lyon", 470), ("Reims", 95), ("Lille", 220)]\nproche = min(livraisons, key=lambda l: l[1])\n', "Juste.", noms=["proche"],
         requis=[(r"lambda", "Utiliser une lambda dans key=.")])),
    X(3, "Moyen", "Appliquer une fonction à chaque valeur", "Ranger dans heures les retards convertis en heures, avec map et une lambda (minutes / 60).",
      "heures = list(map(lambda m: m / 60, retards))", "retards = [30, 90, 15]\n", "retards = [30, 90, 15]\nheures = list(map(lambda m: m / 60, retards))\nprint(heures)\n",
      "map applique une fonction à chaque élément. En pandas, c'est le rôle de .apply et de .map sur une colonne.",
      ex("retards = [30, 90, 15]\nheures = list(map(lambda m: m / 60, retards))\n", "Juste.", noms=["heures"], requis=[(r"map\(", "Utiliser map(…).")])),
    X(4, "Moyen", "Une fonction qui reçoit une fonction",
      "Écrire appliquer(f, valeurs), qui renvoie la liste des f(v) pour chaque valeur. Exemple : appliquer(lambda x: x * 2, [1, 2]) == [2, 4].",
      "return [f(v) for v in valeurs] : f est une fonction, on l'appelle avec des parenthèses.", "def appliquer(f, valeurs):\n    pass\n",
      "def appliquer(f, valeurs):\n    return [f(v) for v in valeurs]\n",
      "On vient d'écrire son propre map. C'est ce que font apply et agg : ils reçoivent la fonction et l'appellent.",
      ex("def appliquer(f, valeurs):\n    return [f(v) for v in valeurs]\n", "Juste.",
         tests=["appliquer(lambda x: x * 2, [1, 2])", "appliquer(str.upper, ['reims', 'lille'])", "appliquer(abs, [])"])),
    X(5, "Difficile", "Un décorateur qui note les appels",
      "journal est un décorateur : il emballe une fonction pour noter chaque appel dans la liste APPELS. Le mettre au-dessus de prix avec @journal, "
      "puis appelle prix(10) et prix(20).",
      "La ligne @journal se place juste au-dessus de def prix(km):. Ensuite, deux appels.",
      'APPELS = []\n\ndef journal(f):\n    def emballee(x):\n        APPELS.append(f"{f.__name__}({x})")\n        return f(x)\n    return emballee\n\ndef prix(km):\n    return km * 0.8\n',
      'APPELS = []\n\ndef journal(f):\n    def emballee(x):\n        APPELS.append(f"{f.__name__}({x})")\n        return f(x)\n    return emballee\n\n@journal\ndef prix(km):\n    return km * 0.8\n\nprix(10)\nprix(20)\nprint(APPELS)\n',
      "@journal revient à écrire prix = journal(prix) : prix est remplacée par une version emballée, qui note puis appelle la vraie. FastAPI, pytest ou les caches utilisent ce mécanisme.",
      ex('APPELS = []\n\ndef journal(f):\n    def emballee(x):\n        APPELS.append(f"{f.__name__}({x})")\n        return f(x)\n    return emballee\n\n@journal\ndef prix(km):\n    return km * 0.8\n\nprix(10)\nprix(20)\n',
         "Juste : chaque appel est passé par la version emballée.", noms=["APPELS"], requis=[(r"@journal\s*\n\s*def prix", "Place @journal juste au-dessus de def prix.")])),
    X(6, "Difficile", "Filtrer avec une règle au choix",
      "Écrire filtrer(livraisons, regle), qui renvoie les livraisons pour lesquelles regle(l) est vrai. Exemple : filtrer(livraisons, lambda l: l[1] > 10).",
      "return [l for l in livraisons if regle(l)]", "def filtrer(livraisons, regle):\n    pass\n", "def filtrer(livraisons, regle):\n    return [l for l in livraisons if regle(l)]\n",
      "La règle change, la fonction reste la même : c'est tout l'intérêt de passer une fonction en argument.",
      ex("def filtrer(livraisons, regle):\n    return [l for l in livraisons if regle(l)]\n", "Juste.",
         tests=['filtrer([("Reims", 12), ("Lille", 0)], lambda l: l[1] > 10)', 'filtrer([("Reims", 12), ("Lille", 0)], lambda l: l[0] == "Lille")', "filtrer([], lambda l: True)"])),
]

# ---------------------------------------------------------------- 137 : prévoir les erreurs
C137 = '''def vitesse(km, minutes):
    if minutes <= 0:
        raise ValueError("la durée doit être positive")
    return km / (minutes / 60)

lignes = [(120, 90), (80, 0), (60, 30)]
for km, minutes in lignes:
    try:
        print(vitesse(km, minutes))
    except ValueError as e:
        print("Ligne ignorée :", e)'''

S137_R1 = '''def poids_kg(grammes):
    if grammes < 0:
        raise ValueError("poids négatif")
    return grammes / 1000

print(poids_kg(2500))
try:
    print(poids_kg(-300))
except ValueError as e:
    print("Refusé :", e)'''

S137_R2 = '''def vitesse(km, minutes):
    if minutes <= 0:
        raise ValueError("durée nulle")
    return km / (minutes / 60)

for km, minutes in [(120, 90), (60, 30)]:
    try:
        print(vitesse(km, minutes))
    except ValueError:
        print("Ligne ignorée")'''

S137_E = '''def lire_retard(texte):
    if texte == "":
        return 0
    return int(texte)

total = 0
for t in ["12", "", "abc", "7"]:
    try:
        total = total + lire_retard(t)
    except ValueError:
        print("Illisible :", t)
print(total)'''

L137 = L(137, 7, "Que doit faire une fonction quand on lui donne n'importe quoi ?",
    "Dans un vrai fichier, il y a des durées à 0, des cases vides, du texte à la place d'un nombre. Une fonction ne doit pas renvoyer un résultat faux "
    "en silence : elle refuse avec raise, et un message clair. Celui qui appelle décide ensuite quoi faire, avec try / except : ignorer la ligne, la noter, arrêter tout.",
    "Écrire des fonctions et lire une erreur Python.",
    "Lever une erreur avec raise, l'attraper avec try / except, et choisir laquelle attraper.",
    C137,
    {"1": E("Une fonction qui calcule une vitesse.", [("km, minutes", "une durée de 0 n'a pas de sens : impossible de diviser")], "vitesse n'existe pas."),
     "2": E("Vérifier ce qu'on a reçu avant de calculer. Si la durée est nulle, la ligne suivante refuse : la fonction s'arrête et envoie une erreur avec un message clair.",
            [("minutes <= 0", "le cas qu'on refuse"), ("raise", "« lever » une erreur : la fonction s'arrête là, sans rien renvoyer"),
             ("ValueError", "le type d'erreur pour « valeur reçue invalide »"), ("le message", "ce que lira celui qui attrape l'erreur")],
            "on calculerait quand même, et on diviserait par zéro."),
     "4": E("Le calcul, quand tout va bien.", [("minutes / 60", "la durée en heures")], "la fonction renvoie None."),
     "6": E("Trois lignes d'un fichier : l'une a une durée de 0.", [("(80, 0)", "la ligne à problème")], "lignes n'existe pas."),
     "7": E("Traite chaque ligne.", [("km, minutes", "chaque tuple est déballé en deux noms")], "rien n'est traité."),
     "8": E("« Essaie » : si une erreur arrive dans ce bloc, Python saute au except au lieu de tout arrêter.", [("try", "« essayer »")],
            "la première erreur arrêterait tout le programme."),
     "9": E("Calculer et afficher la vitesse.", [("vitesse(80, 0)", "lève ValueError : la suite du bloc try n'est pas exécutée")], "rien ne s'affiche."),
     "10": E("Attraper seulement les ValueError, et donner au message le nom e.", [("except ValueError", "les autres erreurs (une faute de frappe…) ne sont pas cachées"),
                                                                              ("as e", "e contient le message écrit dans raise")],
             "le programme s'arrête à la deuxième ligne."),
     "11": E("Note la ligne ignorée, puis la boucle continue avec la suivante.", [("e", "« la durée doit être positive »")], "l'erreur serait avalée sans trace.")},
    [D("vitesse refuse les durées nulles avec raise ValueError. On enlève try et except.", "vitesse(80, 0)", "Que se passe-t-il ?",
       [("La boucle continue", "Non : sans try, une erreur arrête tout le programme."), ("Le programme s'arrête avec ValueError", "Oui : c'est raise qui l'a levée, et personne ne l'attrape."),
        ("vitesse renvoie 0", "Non : raise ne renvoie rien.")], 1),
     D("Une fonction renvoie -1 quand le poids est négatif, au lieu de lever une erreur.", "total = poids_kg(2500) + poids_kg(-300)", "Que vaut total ?",
       [("Une erreur", "Non : -1 est un nombre comme un autre."), ("1.5, un résultat faux, sans prévenir", "Oui : 2.5 + (-1). C'est pour ça qu'on lève une erreur : un résultat faux en silence est le pire des bugs."),
        ("2.5", "Non : le -1 est additionné.")], 1),
     D("try:\n    print(vitesse(km, minute))\nexcept:\n    print(\"Ligne ignorée\")", "minute est mal écrit (il manque le s).", "Que se passe-t-il ?",
       [("NameError s'affiche", "Non : except tout seul attrape toutes les erreurs, même celle-là."),
        ("« Ligne ignorée » pour chaque ligne, et le bug passe inaperçu", "Oui : c'est pour ça qu'on écrit except ValueError, et pas except tout seul."),
        ("La vitesse s'affiche", "Non.")], 1)],
    C(C137, [(3, "raise"), (8, "try"), (10, "ValueError")],
      "Compléter : la fonction refuse, et la boucle attrape le refus.",
      ["Premier trou : le mot pour lever une erreur.", "Deuxième trou : le mot qui ouvre le bloc qu'on essaie.", "Troisième trou : le type d'erreur qu'on attrape, le même que celui levé."],
      "C'est juste : la fonction refuse proprement, et la boucle continue."),
    [R("poids_kg renvoie -1 pour un poids négatif : quelqu'un finira par additionner ce -1. La faire refuser avec raise ValueError(...), "
       "puis attrape le refus avec try / except pour afficher « Refusé : » et le message.",
       '''def poids_kg(grammes):
    if grammes < 0:
        return -1
    return grammes / 1000

print(poids_kg(2500))
print(poids_kg(-300))''',
       ex(S137_R1, "Réparé : la fonction ne renvoie plus de faux résultat, et le programme sait quoi faire du refus.",
          tests=["poids_kg(2500)", {"appel": "poids_kg(-300)", "leve": "ValueError", "aide": "Remplacer return -1 par raise ValueError(\"poids négatif\")."}],
          affiche=["Refusé"], requis=[(r"except\s+ValueError", "Attraper le refus avec try: … except ValueError as e: …")]),
       S137_R1),
     R("Toutes les lignes sont « ignorées », alors que les durées sont bonnes. Il y a une faute de frappe dans la fonction, mais except la cache.",
       '''def vitesse(km, minutes):
    if minutes <= 0:
        raise ValueError("durée nulle")
    return km / (minute / 60)

for km, minutes in [(120, 90), (60, 30)]:
    try:
        print(vitesse(km, minutes))
    except:
        print("Ligne ignorée")''',
       ex(S137_R2, "Réparé : avec except ValueError, une faute de frappe se voit tout de suite au lieu d'être cachée.",
          tests=["vitesse(120, 90)"], affiche=["80.0", "120.0"],
          interdits=[(r"except\s*:", "except tout seul attrape toutes les erreurs, même les fautes de frappe. Écrire except ValueError:")]),
       S137_R2)],
    {"consigne": "Écrire lire_retard(texte), qui transforme un texte en nombre entier : \"12\" donne 12, une case vide \"\" donne 0, et un texte illisible lève ValueError "
                 "(int le fait tout seul). Puis additionne dans total les retards de [\"12\", \"\", \"abc\", \"7\"] : attraper l'erreur pour afficher « Illisible : » et continuer. Afficher total.",
     "indices": ["Dans la fonction : if texte == \"\": return 0, puis return int(texte). int(\"abc\") lève ValueError tout seul.",
                 "Dans la boucle : try: total = total + lire_retard(t) / except ValueError: print(\"Illisible :\", t)"],
     "solution": S137_E,
     "exercice": ex(S137_E, "C'est juste : la ligne illisible est signalée, et les autres sont comptées.",
                    tests=['lire_retard("12")', 'lire_retard("")', {"appel": 'lire_retard("abc")', "leve": "ValueError"}],
                    noms=["total"], affiche=["total", "Illisible"])})

S137 = [
    X(1, "Facile", "Refuser une distance négative", "Écrire distance_valide(km), qui lève ValueError si km est négatif, et renvoie km sinon.",
      "if km < 0: raise ValueError(\"distance négative\"). Puis return km.", "def distance_valide(km):\n    pass\n",
      "def distance_valide(km):\n    if km < 0:\n        raise ValueError(\"distance négative\")\n    return km\n",
      "Vérifier ce qu'on reçoit en premier, c'est protéger tout le reste de la fonction.",
      ex("def distance_valide(km):\n    if km < 0:\n        raise ValueError(\"distance négative\")\n    return km\n", "Juste.",
         tests=["distance_valide(12)", "distance_valide(0)", {"appel": "distance_valide(-5)", "leve": "ValueError"}])),
    X(2, "Facile", "Garder ce qui est lisible", "Additionner dans somme les nombres lisibles de textes. int(\"x\") lève ValueError : l'attraper pour passer à la suite.",
      "for t in textes: try: somme = somme + int(t) / except ValueError: pass", 'textes = ["5", "x", "8"]\nsomme = 0\n',
      'textes = ["5", "x", "8"]\nsomme = 0\nfor t in textes:\n    try:\n        somme = somme + int(t)\n    except ValueError:\n        pass\nprint(somme)\n',
      "pass veut dire « ne rien faire » : ici, on ignore exprès les cases illisibles.",
      ex('textes = ["5", "x", "8"]\nsomme = 0\nfor t in textes:\n    try:\n        somme = somme + int(t)\n    except ValueError:\n        pass\n', "Juste.", noms=["somme"],
         requis=[(r"except\s+ValueError", "Attraper seulement ValueError.")])),
    X(3, "Moyen", "Une moyenne qui refuse le vide", "Écrire moyenne(retards), qui lève ValueError(\"liste vide\") pour une liste vide, et renvoie la moyenne sinon.",
      "if not retards: raise ValueError(\"liste vide\").", "def moyenne(retards):\n    pass\n",
      "def moyenne(retards):\n    if not retards:\n        raise ValueError(\"liste vide\")\n    return sum(retards) / len(retards)\n",
      "Renvoyer 0 ou lever une erreur ? Ça dépend : une moyenne de 0 minute de retard serait trompeuse. Ici, mieux vaut refuser.",
      ex("def moyenne(retards):\n    if not retards:\n        raise ValueError(\"liste vide\")\n    return sum(retards) / len(retards)\n", "Juste.",
         tests=["moyenne([10, 20])", {"appel": "moyenne([])", "leve": "ValueError", "aide": "Sans vérification, Python lève ZeroDivisionError : lève plutôt ValueError avec un message clair."}])),
    X(4, "Moyen", "Lire une ligne de fichier", "Écrire lire_ligne(ligne), qui transforme \"Reims;12\" en (\"Reims\", 12). S'il n'y a pas de « ; », elle lève ValueError.",
      "if \";\" not in ligne: raise ValueError(…). Puis ville, retard = ligne.split(\";\") et return ville, int(retard).", "def lire_ligne(ligne):\n    pass\n",
      "def lire_ligne(ligne):\n    if \";\" not in ligne:\n        raise ValueError(\"il manque le ;\")\n    ville, retard = ligne.split(\";\")\n    return ville, int(retard)\n",
      "C'est le travail d'un lecteur de fichier : découper, convertir, et refuser ce qui ne ressemble pas à une ligne.",
      ex("def lire_ligne(ligne):\n    if \";\" not in ligne:\n        raise ValueError(\"il manque le ;\")\n    ville, retard = ligne.split(\";\")\n    return ville, int(retard)\n", "Juste.",
         tests=['lire_ligne("Reims;12")', 'lire_ligne("Lille;0")', {"appel": 'lire_ligne("Reims 12")', "leve": "ValueError"}])),
    X(5, "Difficile", "Compter les lignes rejetées",
      "lire_ligne est écrite. Ranger dans bonnes les lignes lisibles (les tuples) et dans rejetees le nombre de lignes refusées. "
      "Une ligne peut être refusée par lire_ligne, ou par int si le retard n'est pas un nombre : les deux lèvent ValueError.",
      "bonnes = [], rejetees = 0, puis pour chaque ligne : try: bonnes.append(lire_ligne(l)) / except ValueError: rejetees += 1",
      'def lire_ligne(ligne):\n    if ";" not in ligne:\n        raise ValueError("il manque le ;")\n    ville, retard = ligne.split(";")\n    return ville, int(retard)\n\nfichier = ["Reims;12", "Lille 0", "Lyon;abc", "Paris;3"]\n',
      'def lire_ligne(ligne):\n    if ";" not in ligne:\n        raise ValueError("il manque le ;")\n    ville, retard = ligne.split(";")\n    return ville, int(retard)\n\nfichier = ["Reims;12", "Lille 0", "Lyon;abc", "Paris;3"]\nbonnes = []\nrejetees = 0\nfor l in fichier:\n    try:\n        bonnes.append(lire_ligne(l))\n    except ValueError:\n        rejetees += 1\nprint(bonnes, rejetees)\n',
      "Compter les rejets, c'est savoir si le fichier est fiable. Un nettoyage qui jette des lignes sans le dire cache des problèmes.",
      ex('def lire_ligne(ligne):\n    if ";" not in ligne:\n        raise ValueError("il manque le ;")\n    ville, retard = ligne.split(";")\n    return ville, int(retard)\n\nfichier = ["Reims;12", "Lille 0", "Lyon;abc", "Paris;3"]\nbonnes = []\nrejetees = 0\nfor l in fichier:\n    try:\n        bonnes.append(lire_ligne(l))\n    except ValueError:\n        rejetees += 1\n',
         "Juste.", noms=["bonnes", "rejetees"])),
    X(6, "Difficile", "Un message qui aide",
      "Écrire poids_colis(colis), qui renvoie colis[\"poids\"]. Si la clé « poids » manque, Python lève KeyError ; la transformer en ValueError avec un message qui donne l'id du colis.",
      "try: return colis[\"poids\"] / except KeyError: raise ValueError(f\"poids manquant pour {colis['id']}\")", "def poids_colis(colis):\n    pass\n",
      "def poids_colis(colis):\n    try:\n        return colis[\"poids\"]\n    except KeyError:\n        raise ValueError(f\"poids manquant pour {colis['id']}\")\n",
      "« KeyError: 'poids' » ne dit pas quel colis pose problème. « poids manquant pour P7 », si.",
      ex("def poids_colis(colis):\n    try:\n        return colis[\"poids\"]\n    except KeyError:\n        raise ValueError(f\"poids manquant pour {colis['id']}\")\n", "Juste.",
         tests=['poids_colis({"id": "P1", "poids": 3.5})', {"appel": 'poids_colis({"id": "P7"})', "leve": "ValueError", "aide": "Attraper KeyError et lève ValueError à la place."}])),
]

LECONS = [L135, L136, L137]
EXOS = {135: S135, 136: S136, 137: S137}
