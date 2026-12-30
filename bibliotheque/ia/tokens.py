"""Un tokeniseur BPE (Byte Pair Encoding), comme ceux des vrais modèles, en beaucoup plus petit.

L'entraînement part des lettres, puis fusionne, encore et encore, la paire de morceaux voisins
la plus fréquente dans les textes. Les mots fréquents finissent en un seul token ; les mots rares
restent découpés en plusieurs morceaux. Le « ▁ » marque le début d'un mot."""
import re
from collections import Counter

from .commun import corpus

_CACHE = {}


def _entrainer(textes, fusions):
    mots = Counter()
    for t in textes:
        for m in re.findall(r"\w+|[^\w\s]", t.lower()):
            mots[(("▁",) if m[0].isalnum() else ()) + tuple(m)] += 1
    regles = []
    for _ in range(fusions):
        paires = Counter()
        for m, n in mots.items():
            for a, b in zip(m, m[1:]):
                paires[(a, b)] += n
        if not paires:
            break
        meilleure = min(paires, key=lambda p: (-paires[p], p))      # à égalité, l'ordre alphabétique : toujours le même résultat
        if paires[meilleure] < 2:
            break
        regles.append(meilleure)
        nouveaux = Counter()
        for m, n in mots.items():
            sortie, i = [], 0
            while i < len(m):
                if i + 1 < len(m) and (m[i], m[i + 1]) == meilleure:
                    sortie.append(m[i] + m[i + 1])
                    i += 2
                else:
                    sortie.append(m[i])
                    i += 1
            nouveaux[tuple(sortie)] += n
        mots = nouveaux
    return regles


class Tokeniseur:
    """Découpe un texte en tokens. tok.decouper(texte) donne les morceaux, tok.encoder(texte) leurs numéros."""

    def __init__(self, fusions=600):
        if fusions not in _CACHE:
            _CACHE[fusions] = _entrainer(corpus(), fusions)
        self.regles = _CACHE[fusions]
        self.rang = {p: i for i, p in enumerate(self.regles)}
        lettres = sorted({c for t in corpus() for c in t.lower()} | {"▁"})
        self.vocabulaire = lettres + [a + b for a, b in self.regles]
        self.numero = {m: i for i, m in enumerate(self.vocabulaire)}

    def _mot(self, m):
        morceaux = (["▁"] if m[0].isalnum() else []) + list(m)
        while len(morceaux) > 1:
            paires = [(self.rang.get((a, b), 10 ** 9), i) for i, (a, b) in enumerate(zip(morceaux, morceaux[1:]))]
            r, i = min(paires)
            if r == 10 ** 9:
                break
            morceaux[i:i + 2] = [morceaux[i] + morceaux[i + 1]]
        return morceaux

    def decouper(self, texte):
        """La liste des tokens du texte."""
        res = []
        for m in re.findall(r"\w+|[^\w\s]", texte.lower()):
            res += self._mot(m)
        return res

    def encoder(self, texte):
        """Les numéros des tokens : c'est ce que le modèle reçoit vraiment."""
        return [self.numero.get(t, len(self.vocabulaire)) for t in self.decouper(texte)]

    def compter(self, texte):
        return len(self.decouper(texte))

    def __repr__(self):
        return f"Tokeniseur BPE ({len(self.vocabulaire)} tokens dans le vocabulaire)"
