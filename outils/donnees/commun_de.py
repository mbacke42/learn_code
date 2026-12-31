"""Outils communs aux leçons d'ingénierie de données (701 à 743) : on reprend ceux de l'étape « Écrire ses fonctions »."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonctions"))
from commun_fn import E, D, ex, C, R, X, T, autre_fichier, verifier, ecrire  # noqa: E402,F401

MODULE = "Ingénierie de données"


def fabrique(etape_titre):
    """Renvoie la fonction L qui construit une leçon de cette étape (le numéro d'étape est rangé par outils/modules)."""
    def L(id_, numero, titre, intro, deja, nouveau, code, explications, deviner, completer, reparer, ecrire, **k):
        return {"id": id_, "module": MODULE, "etape": 0, "etape_titre": etape_titre, "numero": numero, "titre": titre, "intro": intro,
                "deja": deja, "nouveau": nouveau, "code": code, "explications": explications, "deviner": deviner, "completer": completer,
                "reparer": reparer, "ecrire": ecrire, **k}
    return L
