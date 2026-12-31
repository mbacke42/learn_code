"""Écrit et vérifie les nouvelles étapes d'ingénierie de données (leçons 701 à 743), entre le SQL et PySpark.

Lance depuis la racine du projet : python outils/donnees/donnees.py            (tout)
                                   python outils/donnees/donnees.py modele     (une seule étape, pour la mise au point)
Chaque leçon est jouée avec le vrai moteur ; chaque solution doit passer et chaque code de départ échouer.
Ensuite outils/modules/modules.py range le parcours. Le programme peut être relancé.
"""
import importlib
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
RACINE = os.path.dirname(os.path.dirname(ICI))
os.chdir(RACINE)
sys.path.insert(0, os.path.join(RACINE, "outils", "modules"))

from commun_de import verifier, ecrire, MODULE  # noqa: E402
from modules import reorganiser  # noqa: E402

ETAPES = ["lecons_modele", "lecons_qualite", "lecons_formats", "lecons_etl", "lecons_orchestre"]


def parcours(mods):
    p = json.load(open("lecons/parcours.json", encoding="utf-8"))
    neuves = []
    for m in mods:
        neuves += [{"id": l["id"], "module": MODULE, "etape": 0, "etape_titre": m.ETAPE_TITRE, "but": m.BUT, "numero": 0, "titre": l["titre"],
                    "sujet": m.SUJETS[l["id"]], **({"conseil": l["conseil"]} if l.get("conseil") else {})} for l in m.LECONS]
    ids = {x["id"] for x in neuves}
    p = [x for x in p if x["id"] not in ids]
    i = max(k for k, x in enumerate(p) if x["id"] == 406) + 1
    p[i:i] = neuves
    json.dump(p, open("lecons/parcours.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    choix = [f"lecons_{a}" for a in sys.argv[1:]] or [e for e in ETAPES if os.path.exists(os.path.join(ICI, e + ".py"))]
    mods = [importlib.import_module(e) for e in choix]
    pb = []
    for m in mods:
        print(f"--- {m.ETAPE_TITRE}")
        pb += verifier(m.LECONS, m.EXOS)
    if pb:
        print("\nÀ CORRIGER :")
        for x in pb:
            print(" ", x)
        sys.exit(1)
    for m in mods:
        ecrire(m.LECONS, m.EXOS, [])
    parcours(mods)
    reorganiser()
    print(f"\n{sum(len(m.LECONS) for m in mods)} leçons écrites, {sum(len(v) for m in mods for v in m.EXOS.values())} exercices.")
