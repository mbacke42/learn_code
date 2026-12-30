"""Un tout petit modèle de langue : pour un mot, les scores (logits) de chaque mot suivant possible.

Il compte, dans les textes de l'appli, quel mot suit quel mot. Un vrai LLM calcule ces scores avec
des milliards de poids et tout le texte précédent ; ici, seul le dernier mot compte. Mais la suite est
la même : on transforme les scores en probabilités avec softmax, puis on choisit le mot suivant."""
import math
import re
from collections import Counter, defaultdict

from .commun import corpus

_PHRASES = [
    "le camion part du dépôt à six heures",
    "le camion arrive chez le client à huit heures",
    "le camion arrive en retard à cause du trafic",
    "le camion arrive en retard à cause de la neige",
    "le camion tombe en panne sur l'autoroute",
    "le chauffeur prévient le client par sms",
    "le chauffeur livre le colis au client",
    "le chauffeur livre le colis à l'heure",
    "le client signe le bon de livraison",
    "le client refuse le colis abîmé",
]


class ModeleMots:
    """mm.scores(mot) donne un dictionnaire {mot suivant: score}. Plus le score est grand, plus le mot est probable."""

    def __init__(self):
        self.compte = defaultdict(Counter)
        textes = _PHRASES * 3 + corpus()
        for t in textes:
            m = re.findall(r"[\wàâçéèêëîïôûùüÿœ']+", t.lower())
            for a, b in zip(m, m[1:]):
                self.compte[a][b] += 1

    def scores(self, mot, n=5):
        """Les n mots suivants les plus fréquents et leur score : le logarithme de leur nombre d'apparitions."""
        c = self.compte.get(mot.lower())
        if not c:
            raise KeyError(f"Le modèle n'a jamais vu « {mot} » suivi d'un autre mot.")
        meilleurs = sorted(c.items(), key=lambda x: (-x[1], x[0]))[:n]
        return {m: round(math.log(k) + 1, 3) for m, k in meilleurs}

    def __repr__(self):
        return f"ModeleMots ({len(self.compte)} mots connus)"
