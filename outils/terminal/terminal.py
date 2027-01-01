"""Écrit et vérifie l'outil Terminal (leçons 801 à 843), au début du module « Outils ».

Lance depuis la racine du projet : python outils/terminal/terminal.py        (tout)
                                   python outils/terminal/terminal.py a      (un seul fichier de leçons, pour la mise au point)
Chaque commande est jouée avec le vrai moteur du terminal ; chaque solution doit passer et chaque code de départ échouer.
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

BUTS = {"Terminal : se repérer": "Objectif : où on est, ce qu'il y a autour, et désigner n'importe quel fichier par son chemin.",
        "Terminal : gérer ses fichiers": "Objectif : créer, copier, déplacer, renommer et effacer des fichiers, un par un ou par paquets.",
        "Terminal : lire et chercher": "Objectif : regarder un fichier de données sans l'ouvrir, compter ses lignes et retrouver ce qu'on cherche.",
        "Terminal : enchaîner les commandes": "Objectif : répondre à une question sur un CSV en une ligne, en reliant les commandes par des tuyaux.",
        "Terminal : scripts et environnement": "Objectif : ranger les commandes dans un script, lui passer des réglages, et lancer un programme Python avec des arguments."}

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
