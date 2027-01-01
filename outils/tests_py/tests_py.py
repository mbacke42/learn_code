"""Écrit et vérifie l'outil pytest (leçons 901 à 933), à la fin du module « Outils ».

Lance depuis la racine du projet : python outils/tests_py/tests_py.py        (tout)
                                   python outils/tests_py/tests_py.py a      (un seul fichier de leçons, pour la mise au point)
Chaque commande est jouée avec le vrai pytest ; chaque solution doit passer et chaque code de départ échouer.
"""
import importlib
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
RACINE = os.path.dirname(os.path.dirname(ICI))
os.chdir(RACINE)
sys.path.insert(0, os.path.join(RACINE, "outils", "modules"))

from commun import verifier, ecrire  # noqa: E402
from modules import reorganiser  # noqa: E402

BUTS = {"pytest : premiers tests": "Objectif : écrire un test, le lancer avec pytest et lire ce qu'il dit quand il échoue.",
        "pytest : bien tester": "Objectif : choisir les bons cas : les cas limites, les nombres à virgule avec approx, les erreurs avec raises.",
        "pytest : tester sans se répéter": "Objectif : tester beaucoup de cas en peu de lignes, et préparer des données de test réutilisables.",
        "pytest : tester un projet data": "Objectif : tester une fonction pandas, une étape de pipeline et une API, comme dans un vrai projet."}

if __name__ == "__main__":
    noms = [f"lecons_{x}" for x in sys.argv[1:]] or [n[:-3] for n in sorted(os.listdir(ICI)) if n.startswith("lecons_") and n.endswith(".py")]
    mods = [importlib.import_module(n) for n in noms]
    pb = []
    for m in mods:
        pb += verifier(m.LECONS, m.EXOS)
    if pb:
        print("\nÀ CORRIGER :")
        for x in pb:
            print(" ", x)
        sys.exit(1)
    for m in mods:
        ecrire(m.LECONS, m.EXOS, BUTS)
    reorganiser()
    print(f"\n{sum(len(m.LECONS) for m in mods)} leçons écrites, {sum(len(v) for m in mods for v in m.EXOS.values())} exercices.")
