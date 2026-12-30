"""Des embeddings de démonstration : chaque mot est un vecteur de 8 nombres, un par dimension de sens.

Les vrais modèles apprennent des vecteurs de plusieurs centaines de dimensions, dont aucune n'a de nom.
Ici, les 8 dimensions sont nommées et les valeurs choisies à la main, pour qu'on puisse lire ce qu'elles
veulent dire. Le principe est le même : des mots de sens proche ont des vecteurs qui pointent dans la même direction."""
import numpy as np

DIMENSIONS = ["transport", "retard", "colis", "client", "froid", "danger", "argent", "dégât"]

_MOTS = {
    "camion":      [0.9, 0.1, 0.2, 0.0, 0.1, 0.1, 0.0, 0.0],
    "chauffeur":   [0.8, 0.2, 0.1, 0.1, 0.0, 0.1, 0.0, 0.0],
    "tournée":     [0.9, 0.3, 0.2, 0.1, 0.0, 0.0, 0.0, 0.0],
    "trajet":      [0.9, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "livraison":   [0.7, 0.2, 0.6, 0.3, 0.0, 0.0, 0.0, 0.0],
    "dépôt":       [0.7, 0.0, 0.5, 0.0, 0.1, 0.0, 0.0, 0.0],
    "retard":      [0.3, 0.9, 0.1, 0.2, 0.0, 0.0, 0.0, 0.1],
    "attente":     [0.2, 0.8, 0.0, 0.3, 0.0, 0.0, 0.0, 0.0],
    "bouchon":     [0.6, 0.8, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "embouteillage": [0.6, 0.9, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "colis":       [0.3, 0.0, 0.9, 0.2, 0.0, 0.0, 0.0, 0.0],
    "paquet":      [0.2, 0.0, 0.9, 0.2, 0.0, 0.0, 0.0, 0.0],
    "carton":      [0.1, 0.0, 0.8, 0.0, 0.0, 0.0, 0.0, 0.1],
    "client":      [0.1, 0.1, 0.2, 0.9, 0.0, 0.0, 0.3, 0.0],
    "réclamation": [0.0, 0.3, 0.1, 0.8, 0.0, 0.0, 0.3, 0.4],
    "facture":     [0.0, 0.0, 0.1, 0.6, 0.0, 0.0, 0.9, 0.0],
    "prix":        [0.1, 0.0, 0.0, 0.4, 0.0, 0.0, 0.9, 0.0],
    "remboursement": [0.0, 0.1, 0.1, 0.6, 0.0, 0.0, 0.8, 0.4],
    "frigo":       [0.3, 0.0, 0.1, 0.0, 0.9, 0.0, 0.0, 0.0],
    "surgelé":     [0.1, 0.0, 0.3, 0.0, 0.9, 0.0, 0.0, 0.0],
    "température": [0.1, 0.0, 0.0, 0.0, 0.8, 0.2, 0.0, 0.0],
    "explosif":    [0.2, 0.0, 0.1, 0.0, 0.0, 0.9, 0.0, 0.2],
    "inflammable": [0.2, 0.0, 0.1, 0.0, 0.0, 0.9, 0.0, 0.1],
    "abîmé":       [0.0, 0.1, 0.4, 0.2, 0.0, 0.0, 0.0, 0.9],
    "cassé":       [0.0, 0.1, 0.3, 0.1, 0.0, 0.1, 0.0, 0.9],
    "écrasé":      [0.1, 0.0, 0.4, 0.0, 0.0, 0.0, 0.0, 0.8],
}


def mots_connus():
    """Les mots qui ont un vecteur."""
    return sorted(_MOTS)


def vecteur(mot):
    """Le vecteur d'un mot : un tableau NumPy de 8 nombres."""
    m = mot.lower().strip()
    if m not in _MOTS:
        raise KeyError(f"« {mot} » n'a pas de vecteur. Les mots connus : {', '.join(mots_connus())}")
    return np.array(_MOTS[m])
