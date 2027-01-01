"""Écrit et vérifie l'étape « Écrire ses fonctions » des Fondements (leçons 131 à 139), et la leçon 140 (tes fonctions avec pandas).

Lance depuis la racine du projet : python outils/fonctions/fonctions.py
1. chaque leçon est jouée avec le vrai moteur : le code tourne, chaque ligne jouée a son explication ;
2. chaque solution passe, et chaque code de départ échoue ;
3. puis les fichiers lecons/lecon_N.json, exercices_N.json et le parcours sont écrits.
Le parcours est renuméroté par titre d'étape : le programme peut être relancé sans tout décaler.
"""
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
RACINE = os.path.dirname(os.path.dirname(ICI))
os.chdir(RACINE)                                   # les fichiers de données sont lus depuis la racine

import lecons_a  # noqa: E402
import lecons_b  # noqa: E402
import lecons_c  # noqa: E402
from commun_fn import verifier, ecrire, MODULE  # noqa: E402

LECONS = lecons_a.LECONS + lecons_b.LECONS + lecons_c.LECONS
EXOS = {**lecons_a.EXOS, **lecons_b.EXOS, **lecons_c.EXOS}

# L'ordre des étapes des Fondements, par titre : la nouvelle étape se place après « Automatiser ».
ETAPES = [("Le langage", "Objectif : décrire une livraison en Python."),
          ("Automatiser", "Objectif : écrire une fonction qui calcule un retard moyen."),
          ("Écrire ses fonctions", "Objectif : écrire, régler, documenter et tester ses propres fonctions, depuis une page vide."),
          ("Les tableaux", "Objectif : répondre à une question simple sur un fichier."),
          ("Nettoyer", "Objectif : rendre un fichier sale utilisable."),
          ("Analyser", "Objectif : comparer des groupes et montrer le résultat."),
          ("Projet final", "Objectif : mener une analyse complète, sans aide.")]
NUM = {t: i + 1 for i, (t, _) in enumerate(ETAPES)}
BUT = dict(ETAPES)

SUJETS = {131: "Méthode en 4 étapes", 132: "return, plusieurs valeurs", 133: "Paramètres et valeurs par défaut", 134: "Variables locales, effets de bord",
          135: "Types et docstrings", 136: "Fonctions en argument, lambda, @", 137: "raise, try / except", 138: "Découper et tester (assert)",
          139: "Mini-projet", 140: "apply, agg, vectoriser"}


def parcours():
    p = json.load(open("lecons/parcours.json", encoding="utf-8"))
    nouveaux = {l["id"] for l in LECONS}
    p = [x for x in p if x["id"] not in nouveaux]
    entree = lambda l, titre: {"id": l["id"], "module": MODULE, "etape": NUM[titre], "etape_titre": titre, "but": BUT[titre], "numero": 0,
                               "titre": l["titre"], "sujet": SUJETS[l["id"]]}
    # l'étape entière après la dernière leçon d'« Automatiser », et la leçon pandas après « Comment calculer une nouvelle information ? »
    fin_auto = max(i for i, x in enumerate(p) if x["module"] == MODULE and x["etape_titre"] == "Automatiser")
    etape = [entree(l, "Écrire ses fonctions") for l in LECONS if l["id"] != 140]
    p = p[:fin_auto + 1] + etape + p[fin_auto + 1:]
    i119 = next(i for i, x in enumerate(p) if x["id"] == 119)
    p.insert(i119 + 1, entree(next(l for l in LECONS if l["id"] == 140), "Nettoyer"))
    # renumérote les étapes et les leçons des Fondements
    compte = {}
    for x in p:
        if x["module"] != MODULE:
            continue
        x["etape"] = NUM[x["etape_titre"]]
        x["but"] = BUT[x["etape_titre"]]
        compte[x["etape"]] = compte.get(x["etape"], 0) + 1
        x["numero"] = compte[x["etape"]]
    json.dump(p, open("lecons/parcours.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    # les fichiers des leçons gardent la même étape et le même numéro que le parcours
    for x in p:
        if x["module"] != MODULE:
            continue
        for nom in (f"lecons/lecon_{x['id']:02d}.json", f"lecons/lecon_{x['id']}.json"):
            if os.path.exists(nom):
                l = json.load(open(nom, encoding="utf-8"))
                if l.get("etape") != x["etape"] or l.get("numero") != x["numero"]:
                    l["etape"], l["numero"] = x["etape"], x["numero"]
                    json.dump(l, open(nom, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                break


# Les textes qui citaient un numéro d'étape des Fondements citent maintenant son titre : ils restent justes quand on insère une étape.
TEXTES = {"lecons/lecon_105.json": [("l'étape 1 est terminée", "l'étape « Le langage » est terminée")],
          "lecons/lecon_110.json": [("l'étape 2 est terminée", "l'étape « Automatiser » est terminée"),
                                    ("en une ligne, à l'étape suivante.", "en une ligne, un peu plus loin dans le parcours.")],
          "lecons/lecon_115.json": [("l'étape 3 est terminée", "l'étape « Les tableaux » est terminée")],
          "lecons/lecon_120.json": [("l'étape 4 est terminée", "l'étape « Nettoyer » est terminée")],
          "lecons/lecon_125.json": [("l'étape 5 est terminée", "l'étape « Analyser » est terminée")],
          "lecons/parcours.json": [("(Fondements, étape 3)", "(Fondements, étape « Les tableaux »)")]}


def textes():
    for f, reps in TEXTES.items():
        t = open(f, encoding="utf-8").read()
        for a, b in reps:
            t = t.replace(a, b)
        open(f, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    pb = verifier(LECONS, EXOS)
    if pb:
        print("\nÀ CORRIGER :")
        for x in pb:
            print(" ", x)
        sys.exit(1)
    ecrire(LECONS, EXOS, [])
    parcours()
    textes()
    print(f"\n{len(LECONS)} leçons écrites, {sum(len(v) for v in EXOS.values())} exercices.")
