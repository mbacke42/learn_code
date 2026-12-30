"""Les briques du RAG : découper des documents, les ranger dans une base, retrouver les passages utiles.

La base cherche ici par TF-IDF sur des morceaux de mots (3 à 5 lettres) : elle compare les textes à
partir des morceaux de mots qu'ils partagent, pondérés par leur rareté. C'est une vraie méthode de
recherche, qui tourne sans internet. Un système en production utilise plutôt un modèle d'embeddings,
qui retrouve aussi des passages écrits avec d'autres mots (« cassé » pour « abîmé »)."""
import os
import re

import numpy as np

from .commun import DONNEES, MOTS_VIDES, lire_texte, sans_accents


def lire_procedures():
    """Les procédures de l'entreprise : un dictionnaire {nom du fichier: texte}."""
    d = os.path.join(DONNEES, "procedures")
    return {f[:-3]: lire_texte(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".md")}


def decouper(texte, taille=40, chevauchement=0):
    """Coupe un texte en morceaux d'au plus `taille` mots, sans jamais couper une phrase.
    Les dernières phrases d'un morceau, jusqu'à `chevauchement` mots, sont répétées au début du suivant :
    une idée qui tient sur deux phrases n'est pas perdue à la coupure."""
    if chevauchement >= taille:
        raise ValueError("Le chevauchement doit être plus petit que la taille des morceaux.")
    corps = re.sub(r"^#.*\n", "", texte.strip())
    phrases = [p.strip() for p in re.split(r"(?<=[.!?])\s+", corps) if p.strip()]
    morceaux, courant = [], []
    for p in phrases:
        if courant and len(" ".join(courant + [p]).split()) > taille:
            morceaux.append(" ".join(courant))
            garde = []
            for q in reversed(courant):
                if len(" ".join([q] + garde).split()) > chevauchement:
                    break
                garde.insert(0, q)
            courant = garde
        courant.append(p)
    if courant:
        morceaux.append(" ".join(courant))
    return morceaux


def _prepare(t):
    return sans_accents(t.lower())


class BaseVectorielle:
    """base.ajouter(morceaux, source) range des textes ; base.chercher(question, k) renvoie les k plus proches."""

    def __init__(self):
        self.textes, self.sources = [], []
        self._vec = self._mat = None

    def ajouter(self, textes, source=""):
        if isinstance(textes, str):
            textes = [textes]
        self.textes += list(textes)
        self.sources += [source] * len(textes)
        from sklearn.feature_extraction.text import TfidfVectorizer
        self._vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), preprocessor=_prepare, sublinear_tf=True)
        self._mat = self._vec.fit_transform(self.textes)
        return len(self.textes)

    def chercher(self, question, k=3):
        """Les k morceaux les plus proches de la question, du plus proche au moins proche."""
        if not self.textes:
            raise ValueError("La base est vide : ajoute d'abord des morceaux avec base.ajouter(...).")
        q = self._vec.transform([question])
        scores = (self._mat @ q.T).toarray().ravel()
        ordre = sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:k]
        return [{"texte": self.textes[i], "source": self.sources[i], "score": round(float(scores[i]), 3)} for i in ordre]

    def __len__(self):
        return len(self.textes)

    def __repr__(self):
        return f"BaseVectorielle ({len(self.textes)} morceaux)"
