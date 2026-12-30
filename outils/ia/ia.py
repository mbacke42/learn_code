"""Écrit et vérifie les leçons du module Ingénierie d'IA. Lancer : python3 outils/ia/ia.py"""
import sys

from commun import ecrire, verifier
import lecons_0
import lecons_1

L = lecons_0.L + lecons_1.L
EXOS = {**lecons_0.EXOS, **lecons_1.EXOS}
PARCOURS = lecons_0.PARCOURS + lecons_1.PARCOURS
try:
    import lecons_2
    L, PARCOURS = L + lecons_2.L, PARCOURS + lecons_2.PARCOURS
    EXOS.update(lecons_2.EXOS)
except ImportError:
    pass

if __name__ == "__main__":
    pb = verifier(L, EXOS)
    if pb:
        print("\nPROBLÈMES :")
        for p in pb:
            print(" ", p)
        sys.exit(1)
    ecrire(L, EXOS, PARCOURS)
    print(f"\n{len(L)} leçons écrites, {sum(len(v) for v in EXOS.values())} exercices.")
