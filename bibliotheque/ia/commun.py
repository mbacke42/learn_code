"""Chemins et textes partagés par les modules de la bibliothèque."""
import os
import re
import unicodedata

ICI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # le dossier de l'appli
DONNEES = os.path.join(ICI, "donnees", "ia")


def lire_texte(chemin):
    with open(chemin, encoding="utf-8") as f:
        return f.read()


def corpus():
    """Les textes de l'appli : les procédures et les messages de clients."""
    d = os.path.join(DONNEES, "procedures")
    textes = [lire_texte(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".md")]
    import json
    with open(os.path.join(DONNEES, "messages.json"), encoding="utf-8") as f:
        textes += [m["texte"] for m in json.load(f)]
    return textes


def sans_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


MOTS_VIDES = set("""le la les l un une des de du d et ou a à au aux en dans par pour sur avec sans est sont
ce cet cette ces se sa son ses qui que qu quel quelle quels quelles il elle ils elles on y ne pas plus
chaque tout tous toute toutes être a-t-il combien comment pourquoi quand faut-il je tu nous vous moins""".split())


def mots(t):
    """Les mots importants d'un texte, en minuscules et sans accents."""
    return [m for m in re.findall(r"[a-z0-9]+", sans_accents(t.lower())) if m not in MOTS_VIDES and len(m) > 1]
