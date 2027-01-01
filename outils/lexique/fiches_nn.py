"""Fiches du lexique : réseaux de neurones."""
import math


def r(x, n=1):
    return f"{round(x, n):.{n}f}".replace(".", ",")


sig = lambda z: 1 / (1 + math.exp(-z))

# neurone
x1, x2, w1, w2, b = 2, 1, 0.5, -1.0, 0.3
z = w1 * x1 + w2 * x2 + b
assert round(z, 1) == 0.3 and round(sig(z), 2) == 0.57

# perceptron
wp, lr, xp, err = 0.2, 0.1, 3, 1
wp2 = wp + lr * err * xp
assert round(wp2, 1) == 0.5

# ET
et = lambda a, c: int(1 * a + 1 * c - 1.5 > 0)
assert [et(a, c) for a, c in [(0, 0), (0, 1), (1, 0), (1, 1)]] == [0, 0, 0, 1]

# relu
assert [max(0, v) for v in [-2, 0.5, 3]] == [0, 0.5, 3]
th = math.tanh(1)
assert round(th, 2) == 0.76

# softmax
sc = [2.0, 1.0, 0.1]
ex = [math.exp(s) for s in sc]
sm = [e / sum(ex) for e in ex]
assert [round(s, 2) for s in sm] == [0.66, 0.24, 0.10]

# log loss
ll_bon, ll_mauvais = -math.log(0.9), -math.log(0.1)
assert round(ll_bon, 2) == 0.11 and round(ll_mauvais, 2) == 2.30

# descente de gradient sur (w - 3)²
w = 0.0
etapes = []
for _ in range(3):
    w = w - 0.1 * 2 * (w - 3)
    etapes.append(round(w, 2))
assert etapes == [0.6, 1.08, 1.46]

# rétropropagation : règle de la chaîne
d_sortie, w_cache, deriv = 0.4, 0.5, 0.25
d_cache = d_sortie * w_cache * deriv
assert d_cache == 0.05

# mini-batch
n, bs = 1000, 32
par_epoch = math.ceil(n / bs)
assert par_epoch == 32

# Glorot
fan_in, fan_out = 8, 4
lim = math.sqrt(6 / (fan_in + fan_out))
assert round(lim, 2) == 0.71

# Dense : nombre de paramètres
p1 = 8 * 16 + 16
p2 = 16 * 1 + 1
assert p1 == 144 and p2 == 17

# momentum
v1 = 0.9 * 0 + 1.0
v2 = 0.9 * v1 + 1.0
assert round(v2, 1) == 1.9

# décroissance du taux
lr0, dec = 0.01, 0.96
lr_100 = lr0 * dec ** (1000 / 100)
assert round(lr_100, 4) == 0.0066

# L2
poids_l2 = [3, -1, 0.5]
pen = 0.01 * sum(p * p for p in poids_l2)
assert round(pen, 4) == 0.1025

# early stopping
vl = [0.62, 0.55, 0.51, 0.50, 0.52, 0.53, 0.55]
best = min(range(len(vl)), key=vl.__getitem__)
assert best == 3

# convolution 3×3 sur un bout d'image
img = [[0, 0, 9], [0, 0, 9], [0, 0, 9]]
filt = [[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]]
conv = sum(img[i][j] * filt[i][j] for i in range(3) for j in range(3))
assert conv == 27

# max pooling
bloc = [1, 7, 3, 2]
assert max(bloc) == 7

# Flatten
assert 5 * 5 * 16 == 400

# fenêtre glissante
serie = [10, 12, 11, 15, 14, 16]
fen = [(serie[i:i + 3], serie[i + 3]) for i in range(len(serie) - 3)]
assert fen[0] == ([10, 12, 11], 15) and len(fen) == 3

# attention
q = [1, 0]
ks = [[1, 0], [0, 1]]
vs = [10, 20]
s = [sum(a * c for a, c in zip(q, k)) / math.sqrt(2) for k in ks]
e = [math.exp(v) for v in s]
poids_att = [v / sum(e) for v in e]
sortie = sum(p * v for p, v in zip(poids_att, vs))
assert [round(p, 2) for p in poids_att] == [0.67, 0.33] and round(sortie, 1) == 13.3

FICHES = [
    {"id": "neurone", "terme": "Neurone artificiel", "theme": "Réseaux de neurones",
     "variantes": ["neurone", "neurones", "neurone formel"], "code": [],
     "definition": "Un petit calcul : il multiplie chaque entrée par un poids, additionne, ajoute un biais, puis passe le total dans une fonction d'activation.",
     "utilite": "C'est la brique de tous les réseaux. Un seul neurone sait déjà tracer une frontière droite, par exemple entre livraisons à risque et sans risque.",
     "exemple": f"Entrées {x1} et {x2}, poids {r(w1)} et {r(w2)}, biais {r(b)}.\nTotal : {r(w1)} × {x1} + ({r(w2)}) × {x2} + {r(b)} = {r(z)}.\nAvec une sigmoïde : 1 / (1 + e^−{r(z)}) ≈ {r(sig(z), 2)}.",
     "confondre": [["perceptron", "Le perceptron est un neurone avec un seuil : il répond 0 ou 1."], ["regression_logistique", "Un neurone avec une sigmoïde, c'est une régression logistique."]],
     "voir": [501, 502]},
    {"id": "poids", "terme": "Poids et biais", "theme": "Réseaux de neurones",
     "variantes": ["poids", "biais"], "code": ["weights", "get_weights", "kernel", "bias"],
     "definition": "Les nombres que le réseau apprend. Chaque poids dit combien une entrée compte ; le biais décale le résultat, comme l'ordonnée à l'origine d'une droite.",
     "utilite": "Entraîner un réseau, c'est uniquement ajuster ces nombres pour que l'erreur baisse. Les sauvegarder, c'est sauvegarder ce que le réseau a appris.",
     "exemple": "Poids de 2 sur la distance et de 0,1 sur le poids du colis : le neurone s'appuie surtout sur la distance.\nBiais de −5 : il faut un total assez grand pour que le neurone « s'allume ».",
     "confondre": [["hyperparametre", "Les poids sont appris ; les hyperparamètres (nombre de neurones, taux) sont choisis avant."]],
     "voir": [501, 510]},
    {"id": "perceptron", "terme": "Perceptron", "theme": "Réseaux de neurones",
     "variantes": ["perceptron", "Perceptron"], "code": ["Perceptron"],
     "definition": "Le premier neurone qui apprend : il répond 0 ou 1 avec un seuil, et à chaque erreur il corrige ses poids : poids ← poids + taux × erreur × entrée.",
     "utilite": "Comprendre l'idée de base de tout apprentissage : se tromper, puis corriger un peu dans le bon sens. Il ne sait séparer que par une droite.",
     "exemple": f"Poids {r(wp)}, taux {r(lr)}, entrée {xp}. Il fallait répondre 1, il a répondu 0 : erreur = {err}.\nNouveau poids = {r(wp)} + {r(lr)} × {err} × {xp} = {r(wp2)}.",
     "confondre": [["xor", "Le perceptron seul ne peut pas apprendre XOR."]],
     "voir": [502, 505]},
    {"id": "portes_logiques", "terme": "Portes ET, OU, NON", "theme": "Réseaux de neurones",
     "variantes": ["porte ET", "portes ET", "porte OU", "porte logique", "portes logiques"], "code": [],
     "definition": "Des règles à deux entrées 0/1. ET répond 1 si les deux valent 1 ; OU si au moins une vaut 1 ; NON inverse.",
     "utilite": "Le terrain d'essai pour comprendre ce qu'un neurone sait faire : ET et OU se font avec un seul neurone, pas XOR.",
     "exemple": "Neurone ET : poids 1 et 1, seuil 1,5.\n(0,0) → 0 ; (0,1) → 1 − 1,5 < 0 → 0 ; (1,0) → 0 ; (1,1) → 2 − 1,5 > 0 → 1.",
     "confondre": [["xor", "XOR = « l'un ou l'autre mais pas les deux » : impossible pour un seul neurone."]],
     "voir": [501]},
    {"id": "xor", "terme": "XOR et séparation linéaire", "theme": "Réseaux de neurones",
     "variantes": ["XOR"], "sensible": ["XOR"], "code": [],
     "definition": "XOR répond 1 quand une seule des deux entrées vaut 1. Ses points ne peuvent pas être séparés par une droite : on dit qu'ils ne sont pas linéairement séparables.",
     "utilite": "L'exemple qui montre pourquoi il faut des couches cachées : beaucoup de vrais problèmes (risque élevé si « soir OU loin, mais pas les deux ») ne se séparent pas d'un trait.",
     "exemple": "(0,0) → 0 ; (1,1) → 0 ; (0,1) → 1 ; (1,0) → 1.\nLes deux 1 sont sur une diagonale, les deux 0 sur l'autre : aucune droite ne les sépare.\nAvec une couche cachée : XOR = ET(NON ET, OU).",
     "confondre": [["couche_cachee", "Une seule couche cachée de deux neurones suffit pour XOR."]],
     "voir": [503, 504]},
    {"id": "couche_cachee", "terme": "Couche cachée", "theme": "Réseaux de neurones",
     "variantes": ["couche cachée", "couches cachées", "couche", "couches"], "code": ["Dense", "hidden_layer_sizes", "units"],
     "definition": "Une rangée de neurones placée entre les entrées et la sortie : leurs réponses servent d'entrées à la couche suivante.",
     "utilite": "Chaque neurone caché trace son propre trait ; la couche suivante les combine. C'est ce qui permet de dessiner des frontières courbes et de résoudre XOR.",
     "exemple": "Réseau 8 → 16 → 1 : 8 entrées, une couche cachée de 16 neurones, 1 sortie.\nLes 16 neurones cachés tracent 16 traits ; le neurone de sortie les combine.",
     "confondre": [["dense", "En Keras, une couche cachée s'écrit en général Dense(16, activation=\"relu\")."]],
     "voir": [504, 512]},
    {"id": "activation", "terme": "Fonction d'activation", "theme": "Réseaux de neurones",
     "variantes": ["activation", "fonction d'activation", "activations"], "code": ["activation", "Activation"],
     "definition": "La fonction appliquée au total de chaque neurone. Elle doit être non linéaire, sinon empiler des couches revient à une seule droite.",
     "utilite": "Dans les couches cachées, on prend en général ReLU. Pour la sortie, on choisit selon la tâche : sigmoïde pour oui/non, softmax pour plusieurs classes, rien pour un nombre.",
     "exemple": "Oui/non (retard) → Dense(1, activation=\"sigmoid\")\n3 classes (type de panne) → Dense(3, activation=\"softmax\")\nUn nombre (durée) → Dense(1), sans activation",
     "confondre": [["relu", "ReLU pour les couches cachées."], ["sigmoide", "Sigmoïde surtout pour une sortie oui/non."], ["softmax", "Softmax pour une sortie à plusieurs classes."]],
     "voir": [514]},
    {"id": "sigmoide", "terme": "Sigmoïde", "theme": "Réseaux de neurones",
     "variantes": ["sigmoïde", "sigmoid", "logistique"], "code": ["sigmoid"],
     "definition": "La fonction 1 / (1 + e^−z), qui transforme n'importe quel nombre en un nombre entre 0 et 1.",
     "utilite": "Sortir une probabilité pour une question oui/non. Dans les couches cachées, on la remplace souvent par ReLU : pour les grands totaux, sa pente devient presque nulle et le réseau apprend lentement.",
     "exemple": "z = −4 → 0,02 ; z = 0 → 0,5 ; z = 4 → 0,98.\nEntre −2 et 2, elle change vite ; au-delà, elle s'aplatit.",
     "confondre": [["softmax", "Softmax généralise la sigmoïde à plus de deux classes."], ["tanh", "tanh a la même forme, mais va de −1 à 1."]],
     "voir": [508, 514]},
    {"id": "relu", "terme": "ReLU", "theme": "Réseaux de neurones",
     "variantes": ["ReLU", "LeakyReLU"], "sensible": ["ReLU", "LeakyReLU"], "code": ["relu", "LeakyReLU", "leaky_relu"],
     "definition": "La fonction max(0, z) : elle laisse passer les nombres positifs et remplace les négatifs par 0.",
     "utilite": "Le choix par défaut dans les couches cachées : très rapide, et sa pente ne s'écrase pas pour les grands nombres, donc les réseaux profonds apprennent bien. LeakyReLU garde une petite pente pour les négatifs.",
     "exemple": "ReLU(−2) = 0 ; ReLU(0,5) = 0,5 ; ReLU(3) = 3.\nLeakyReLU(−2) = −0,02 avec une pente de 0,01.",
     "confondre": [["sigmoide", "La sigmoïde sert à la sortie, ReLU dans les couches cachées."]],
     "voir": [514]},
    {"id": "tanh", "terme": "tanh (tangente hyperbolique)", "theme": "Réseaux de neurones",
     "variantes": ["tanh", "tangente hyperbolique"], "sensible": ["tanh"], "code": ["tanh"],
     "definition": "Une fonction en S comme la sigmoïde, mais qui va de −1 à 1 et vaut 0 en 0.",
     "utilite": "Elle est centrée sur 0, ce qui aide parfois l'apprentissage par rapport à la sigmoïde. On la retrouve à l'intérieur des LSTM et des GRU.",
     "exemple": f"tanh(−1) ≈ −{r(th, 2)} ; tanh(0) = 0 ; tanh(1) ≈ {r(th, 2)}.",
     "confondre": [["sigmoide", "Même forme, mais sigmoïde entre 0 et 1, tanh entre −1 et 1."]],
     "voir": [514, 532]},
    {"id": "softmax", "terme": "Softmax", "theme": "Réseaux de neurones",
     "variantes": ["softmax"], "code": ["softmax"],
     "definition": "Transformer une liste de scores en probabilités positives dont la somme fait 1 : chaque score passe par l'exponentielle, puis on divise par le total.",
     "utilite": "La sortie d'un réseau qui choisit entre plusieurs classes (type de panne, catégorie de colis). On lit directement la probabilité de chaque classe.",
     "exemple": f"Scores {' ; '.join(r(s) for s in sc)} → probabilités {' ; '.join(r(p, 2) for p in sm)}.\nSomme : 1. La classe 1 l'emporte avec {r(sm[0] * 100, 0)} %.",
     "confondre": [["sigmoide", "Avec deux classes, softmax et sigmoïde donnent la même chose."], ["entropie_croisee", "On l'associe à l'entropie croisée (categorical_crossentropy)."]],
     "voir": [515, 506, 533]},
    {"id": "perte", "terme": "Perte (loss)", "theme": "Réseaux de neurones",
     "variantes": ["perte", "loss", "fonction de perte", "courbe de loss"], "code": ["loss"],
     "definition": "Le nombre qui mesure à quel point le modèle se trompe sur les données. L'entraînement cherche à le faire baisser.",
     "utilite": "La courbe de la perte, epoch après epoch, est le tableau de bord de l'entraînement : si elle stagne, le taux est peut-être trop petit ; si elle remonte ou oscille, trop grand.",
     "exemple": "Pour un nombre (durée) : loss=\"mse\".\nPour oui/non : loss=\"binary_crossentropy\".\nPour plusieurs classes : loss=\"categorical_crossentropy\".",
     "confondre": [["val_loss", "loss est mesurée sur l'entraînement, val_loss sur la validation."], ["mse", "La MSE est la perte habituelle pour prédire un nombre."]],
     "voir": [506, 520]},
    {"id": "entropie_croisee", "terme": "Entropie croisée (log loss)", "theme": "Réseaux de neurones",
     "variantes": ["entropie croisée", "log loss", "logloss", "binary_crossentropy", "categorical_crossentropy"], "sensible": ["binary_crossentropy", "categorical_crossentropy"], "code": ["binary_crossentropy", "categorical_crossentropy", "sparse_categorical_crossentropy", "log_loss"],
     "definition": "La perte des modèles de classification : −log de la probabilité donnée à la bonne réponse. Elle punit très fort une erreur faite avec assurance.",
     "utilite": "Elle pousse le modèle à donner des probabilités honnêtes, pas seulement la bonne classe. Un modèle sûr de lui et faux coûte beaucoup plus qu'un modèle qui hésite.",
     "exemple": f"Le vrai résultat est « retard ».\nLe modèle dit 90 % : perte = −log(0,9) ≈ {r(ll_bon, 2)}.\nLe modèle dit 10 % : perte = −log(0,1) ≈ {r(ll_mauvais, 2)}, vingt fois plus.",
     "confondre": [["mse", "La MSE sert pour les nombres ; l'entropie croisée pour les classes."]],
     "voir": [506, 515]},
    {"id": "descente_gradient", "terme": "Descente de gradient", "theme": "Réseaux de neurones",
     "variantes": ["descente de gradient", "gradient", "pente"], "code": ["SGD", "gradient"],
     "definition": "Trouver les poids qui donnent la plus petite erreur en faisant des petits pas dans le sens où l'erreur descend : poids ← poids − taux × pente.",
     "utilite": "C'est ainsi qu'apprennent presque tous les modèles modernes. Comprendre ce pas aide à régler le taux d'apprentissage et à lire une courbe de perte.",
     "exemple": f"Erreur = (w − 3)², pente = 2 × (w − 3). On part de w = 0, taux 0,1.\nPas 1 : 0 − 0,1 × (−6) = {r(etapes[0])}.\nPas 2 : {r(etapes[1], 2)} ; pas 3 : {r(etapes[2], 2)}. On s'approche de 3 de plus en plus doucement.",
     "confondre": [["taux_apprentissage", "Le taux règle la longueur de chaque pas."], ["retropropagation", "La rétropropagation calcule les pentes ; la descente de gradient s'en sert pour avancer."]],
     "voir": [507, 511]},
    {"id": "retropropagation", "terme": "Rétropropagation", "theme": "Réseaux de neurones",
     "variantes": ["rétropropagation", "backpropagation", "règle de la chaîne", "delta", "deltas"], "code": [],
     "definition": "La méthode qui calcule, pour chaque poids du réseau, dans quel sens et de combien il faut le corriger, en partant de l'erreur de sortie et en remontant couche par couche.",
     "utilite": "Sans elle, impossible d'entraîner un réseau à plusieurs couches. Keras la fait automatiquement, mais la comprendre explique pourquoi certaines activations bloquent l'apprentissage.",
     "exemple": f"Delta de la sortie : {r(d_sortie)}. Poids vers un neurone caché : {r(w_cache)}. Pente de son activation : {r(deriv, 2)}.\nDelta du neurone caché = {r(d_sortie)} × {r(w_cache)} × {r(deriv, 2)} = {r(d_cache, 2)}.",
     "confondre": [["descente_gradient", "La rétropropagation calcule les pentes ; la descente de gradient fait le pas."]],
     "voir": [508, 511]},
    {"id": "mini_batch", "terme": "Mini-batch (batch_size)", "theme": "Réseaux de neurones",
     "variantes": ["mini-batch", "batch_size", "stochastique", "paquet", "paquets"], "sensible": ["batch_size"], "code": ["batch_size"],
     "definition": "Corriger les poids après un petit paquet d'exemples (souvent 32), plutôt qu'après chaque exemple (stochastique) ou après toutes les données (gradient complet).",
     "utilite": "Le bon compromis : assez d'exemples pour que la correction soit fiable, assez souvent pour avancer vite. Un petit paquet donne une courbe plus bruitée.",
     "exemple": f"{n} exemples, batch_size={bs} : {n} / {bs} arrondi au-dessus = {par_epoch} corrections par epoch.\nbatch_size=1 : {n} corrections ; batch_size={n} : une seule.",
     "confondre": [["epoch", "Une epoch contient plusieurs paquets."]],
     "voir": [509]},
    {"id": "initialisation", "terme": "Initialisation des poids", "theme": "Réseaux de neurones",
     "variantes": ["initialisation", "Glorot", "symétrie"], "sensible": ["Glorot"], "code": ["kernel_initializer", "glorot_uniform", "he_normal", "he_uniform"],
     "definition": "Les valeurs de départ des poids, tirées au hasard dans une plage bien choisie (méthodes de Glorot ou de He).",
     "utilite": "Si tous les poids partent à zéro, tous les neurones d'une couche calculent la même chose et restent identiques (symétrie) : le réseau n'apprend rien. Une plage trop large ou trop étroite ralentit l'apprentissage.",
     "exemple": f"Glorot pour une couche de {fan_in} entrées et {fan_out} sorties :\nlimite = √(6 / ({fan_in} + {fan_out})) ≈ {r(lim, 2)} ; les poids sont tirés entre −{r(lim, 2)} et {r(lim, 2)}.",
     "confondre": [["poids", "L'initialisation fixe le point de départ ; l'entraînement fait le reste."]],
     "voir": [510]},
    {"id": "keras", "terme": "Keras (Sequential, compile, fit)", "theme": "Réseaux de neurones",
     "variantes": ["Keras", "Sequential"], "sensible": ["Keras", "Sequential"], "code": ["keras", "Sequential", "Input", "compile", "fit", "evaluate", "predict", "summary"],
     "definition": "La bibliothèque qui écrit un réseau en quelques lignes : Sequential empile les couches, compile choisit la perte et l'optimiseur, fit entraîne, evaluate note, predict prévoit.",
     "utilite": "Passer d'un réseau écrit à la main (pour comprendre) à un vrai réseau, rapide et fiable, avec les mêmes idées : couches, perte, taux, epochs.",
     "exemple": "modele = keras.Sequential([keras.Input((8,)), Dense(16, activation=\"relu\"), Dense(1, activation=\"sigmoid\")])\nmodele.compile(optimizer=\"adam\", loss=\"binary_crossentropy\", metrics=[\"accuracy\"])\nmodele.fit(X_train, y_train, epochs=50, batch_size=32)",
     "confondre": [["dense", "Dense est le type de couche le plus courant."]],
     "voir": [512]},
    {"id": "dense", "terme": "Couche Dense", "theme": "Réseaux de neurones",
     "variantes": ["Dense"], "sensible": ["Dense"], "code": ["Dense"],
     "definition": "Une couche où chaque neurone est relié à toutes les sorties de la couche précédente.",
     "utilite": "La couche de base pour des données en tableau. Compter ses paramètres aide à repérer un réseau trop gros pour le nombre d'exemples.",
     "exemple": f"8 entrées → Dense(16) : 8 × 16 poids + 16 biais = {p1} paramètres.\nPuis Dense(1) : 16 × 1 + 1 = {p2}. Total : {p1 + p2}.",
     "confondre": [["conv2d", "Une Conv2D ne regarde qu'un petit carré d'image à la fois, avec les mêmes poids partout."]],
     "voir": [512, 515, 516]},
    {"id": "validation", "terme": "Validation (val_loss)", "theme": "Réseaux de neurones",
     "variantes": ["validation", "val_loss", "validation_split", "validation_data"], "sensible": ["val_loss", "validation_split", "validation_data"], "code": ["validation_split", "validation_data", "val_loss", "val_accuracy"],
     "definition": "Une part des données d'entraînement mise de côté pour noter le réseau à chaque epoch. val_loss est la perte mesurée sur cette part.",
     "utilite": "C'est elle qui dit quand le réseau commence à apprendre par cœur, et qui permet de choisir les réglages sans toucher au test.",
     "exemple": "fit(X_train, y_train, validation_split=0.2) : les derniers 20 % de X_train servent à la validation.\nloss qui baisse et val_loss qui remonte → sur-apprentissage.",
     "confondre": [["train_test", "Validation : pour régler. Test : pour la note finale, une seule fois."], ["perte", "loss est mesurée sur l'entraînement."]],
     "voir": [517, 520]},
    {"id": "val_loss", "terme": "loss et val_loss sur la même courbe", "theme": "Réseaux de neurones",
     "variantes": ["meilleure epoch", "sous-apprentissage", "sous-apprend"], "code": ["history"],
     "definition": "Les deux courbes de perte, entraînement et validation, tracées epoch après epoch. Leur écart raconte l'état de l'apprentissage.",
     "utilite": "Diagnostiquer en un coup d'œil : les deux hautes = sous-apprentissage (modèle trop simple ou pas assez entraîné) ; écart qui grandit = sur-apprentissage ; le creux de val_loss = la meilleure epoch.",
     "exemple": f"val_loss par epoch : {' ; '.join(r(v, 2) for v in vl)}.\nLe creux est à l'epoch {best + 1} ({r(vl[best], 2)}) : c'est la meilleure epoch.",
     "confondre": [["early_stopping", "EarlyStopping trouve ce creux automatiquement."]],
     "voir": [520, 522]},
    {"id": "optimiseur", "terme": "Optimiseur (SGD, Adam)", "theme": "Réseaux de neurones",
     "variantes": ["optimiseur", "optimiseurs", "Adam", "RMSprop", "SGD"], "sensible": ["Adam", "RMSprop", "SGD"], "code": ["Adam", "SGD", "RMSprop", "optimizer"],
     "definition": "La règle qui transforme les pentes en corrections de poids. SGD fait le pas simple ; momentum ajoute de l'élan ; RMSprop et Adam adaptent le pas pour chaque poids.",
     "utilite": "Adam avec un taux de 0,001 marche bien dans la plupart des cas et c'est le choix par défaut. SGD avec momentum peut mieux généraliser mais demande plus de réglages.",
     "exemple": "optimizer=keras.optimizers.Adam(learning_rate=0.001)\noptimizer=keras.optimizers.SGD(learning_rate=0.01, momentum=0.9)",
     "confondre": [["momentum", "Le momentum est une option de SGD ; Adam en contient l'idée."], ["taux_apprentissage", "Chaque optimiseur a son propre taux à régler."]],
     "voir": [518]},
    {"id": "momentum", "terme": "Momentum", "theme": "Réseaux de neurones",
     "variantes": ["momentum", "élan"], "sensible": [], "code": ["momentum"],
     "definition": "Garder une partie du pas précédent dans le pas suivant, comme une bille qui prend de l'élan en descendant.",
     "utilite": "Avancer plus vite dans les longues pentes douces et moins zigzaguer dans les vallées étroites.",
     "exemple": f"momentum = 0,9 et une pente constante de 1.\nPas 1 : 0,9 × 0 + 1 = {r(v1)} ; pas 2 : 0,9 × {r(v1)} + 1 = {r(v2)}.\nLe pas grandit tant que la pente garde le même sens (jusqu'à 10).",
     "confondre": [["optimiseur", "SGD + momentum ; Adam l'intègre déjà."]],
     "voir": [518]},
    {"id": "decroissance_taux", "terme": "Décroissance du taux (ExponentialDecay)", "theme": "Réseaux de neurones",
     "variantes": ["décroissance du taux", "ExponentialDecay"], "sensible": ["ExponentialDecay"], "code": ["ExponentialDecay", "LearningRateScheduler", "ReduceLROnPlateau"],
     "definition": "Faire baisser le taux d'apprentissage au fil de l'entraînement : de grands pas au début, de petits pas à la fin.",
     "utilite": "Descendre vite au départ, puis se poser précisément au fond sans osciller autour.",
     "exemple": f"Taux de départ {r(lr0, 2)}, multiplié par {r(dec, 2)} toutes les 100 corrections.\nAprès 1 000 corrections : {r(lr0, 2)} × {r(dec, 2)}^10 ≈ {r(lr_100, 4)}.",
     "confondre": [["taux_apprentissage", "Ici le taux n'est plus fixe."]],
     "voir": [519]},
    {"id": "regularisation", "terme": "Régularisation L2", "theme": "Réseaux de neurones",
     "variantes": ["régularisation", "L2", "kernel_regularizer", "alpha"], "sensible": ["L2", "kernel_regularizer"], "code": ["kernel_regularizer", "l2", "regularizers", "alpha"],
     "definition": "Ajouter à la perte une pénalité sur la taille des poids : λ × (somme des poids au carré). Le réseau préfère alors des poids modestes.",
     "utilite": "Freiner le par-cœur : de gros poids servent souvent à coller à des détails de l'entraînement. alpha joue le même rôle dans MLPClassifier de scikit-learn.",
     "exemple": f"Poids {poids_l2}, λ = 0,01.\nPénalité = 0,01 × (9 + 1 + 0,25) = {r(pen, 4)}, ajoutée à la perte.",
     "confondre": [["dropout", "Dropout freine aussi le par-cœur, mais en éteignant des neurones au hasard."]],
     "voir": [521]},
    {"id": "early_stopping", "terme": "EarlyStopping (arrêt précoce)", "theme": "Réseaux de neurones",
     "variantes": ["EarlyStopping", "arrêt précoce", "patience", "restore_best_weights", "callbacks", "callback"], "sensible": ["EarlyStopping", "restore_best_weights"], "code": ["EarlyStopping", "patience", "restore_best_weights", "callbacks", "ModelCheckpoint"],
     "definition": "Un callback qui arrête l'entraînement quand val_loss ne s'améliore plus depuis un certain nombre d'epochs (la patience), et peut remettre les meilleurs poids.",
     "utilite": "Ne plus deviner le bon nombre d'epochs : on en met beaucoup, et l'arrêt se fait au bon moment, avant le par-cœur.",
     "exemple": f"val_loss : {' ; '.join(r(v, 2) for v in vl)}. Réglage : patience=3.\nMeilleure à l'epoch {best + 1} ; trois epochs sans mieux → arrêt après l'epoch {best + 4}.\nAvec restore_best_weights=True, on récupère les poids de l'epoch {best + 1}.",
     "confondre": [["val_loss", "EarlyStopping lit la courbe val_loss à votre place."]],
     "voir": [522]},
    {"id": "sauvegarde", "terme": "Sauvegarder un modèle", "theme": "Réseaux de neurones",
     "variantes": ["sauvegarder", "model.save", "load_model"], "sensible": ["model.save", "load_model"], "code": ["save", "load_model", "save_weights", "load_weights", "to_json", "model_from_json", "joblib"],
     "definition": "Écrire sur le disque l'architecture et les poids appris, pour réutiliser le modèle sans le réentraîner.",
     "utilite": "Entraîner une fois, prévoir tous les jours : un service qui prévoit les durées de livraison charge le modèle au démarrage. Il faut sauvegarder aussi la préparation (le scaler), sinon les prévisions seront fausses.",
     "exemple": "modele.save(\"retards.keras\")\nplus tard : modele = keras.models.load_model(\"retards.keras\")\nsave_weights garde seulement les poids ; to_json seulement l'architecture.",
     "confondre": [["normalisation", "Le scaler appris sur l'entraînement doit être sauvegardé avec le modèle."]],
     "voir": [525]},
    {"id": "convolution", "terme": "Convolution et carte de caractéristiques", "theme": "Réseaux de neurones",
     "variantes": ["convolution", "filtre", "filtres", "carte de caractéristiques", "cartes de caractéristiques"], "code": [],
     "definition": "Faire glisser un petit filtre (par exemple 3 × 3) sur toute l'image ; à chaque position, on multiplie case par case et on additionne. Le résultat, une nouvelle image, est la carte de caractéristiques.",
     "utilite": "Un filtre repère le même motif (un bord, un coin) partout dans l'image avec très peu de poids. Les réseaux apprennent eux-mêmes leurs filtres.",
     "exemple": "Bout d'image : colonnes 0 | 0 | 9 sur trois lignes. Filtrer « bord vertical » : −1 | 0 | 1 sur trois lignes.\nSomme des produits : 3 × (0 × −1 + 0 × 0 + 9 × 1) = " + str(conv) + " : un bord fort est détecté.",
     "confondre": [["conv2d", "Conv2D est la couche Keras qui apprend des filtres."], ["pooling", "Le pooling réduit la carte ; il n'apprend rien."]],
     "voir": [527, 528]},
    {"id": "conv2d", "terme": "Conv2D et CNN", "theme": "Réseaux de neurones",
     "variantes": ["Conv2D", "CNN", "réseau convolutif"], "sensible": ["Conv2D", "CNN"], "code": ["Conv2D", "kernel_size", "filters"],
     "definition": "Un CNN est un réseau qui empile des couches de convolution (Conv2D) et de pooling, puis termine par des couches Dense. Les images entrent avec la forme (hauteur, largeur, canaux).",
     "utilite": "Reconnaître des images : chiffres, étiquettes de colis, photos d'avaries. Les premières couches voient des bords, les suivantes des formes de plus en plus complètes.",
     "exemple": "Image 28 × 28 en niveaux de gris : forme (28, 28, 1).\nConv2D(16, 3) : 16 filtres de 3 × 3 → 16 cartes de 26 × 26.\nParamètres : 16 × (3 × 3 × 1 + 1) = 160.",
     "confondre": [["dense", "Une Dense relie tout à tout ; une Conv2D réutilise les mêmes petits filtres partout."]],
     "voir": [528, 529]},
    {"id": "pooling", "terme": "Pooling (MaxPooling2D)", "theme": "Réseaux de neurones",
     "variantes": ["pooling", "MaxPooling2D", "MaxPooling"], "sensible": ["MaxPooling2D", "MaxPooling"], "code": ["MaxPooling2D", "AveragePooling2D", "GlobalAveragePooling2D", "pool_size"],
     "definition": "Réduire une carte en gardant, dans chaque petit carré (souvent 2 × 2), seulement la plus grande valeur.",
     "utilite": "Diviser la taille par 4 et rendre le réseau moins sensible à un petit décalage du motif dans l'image.",
     "exemple": f"Carré 2 × 2 : {bloc} → on garde {max(bloc)}.\nUne carte de 26 × 26 devient 13 × 13.",
     "confondre": [["convolution", "La convolution cherche des motifs avec des poids appris ; le pooling n'a aucun poids."]],
     "voir": [528]},
    {"id": "flatten", "terme": "Flatten", "theme": "Réseaux de neurones",
     "variantes": ["Flatten", "aplatir"], "sensible": ["Flatten"], "code": ["Flatten", "reshape"],
     "definition": "Mettre à plat des cartes (hauteur × largeur × filtres) en une seule longue liste de nombres.",
     "utilite": "Faire la jonction entre la partie convolution d'un CNN et les couches Dense de la fin.",
     "exemple": f"16 cartes de 5 × 5 → Flatten → 5 × 5 × 16 = {5 * 5 * 16} nombres, qui entrent dans une Dense.",
     "confondre": [["pooling", "Le pooling réduit la taille ; Flatten change seulement la forme."]],
     "voir": [528]},
    {"id": "augmentation", "terme": "Augmentation de données", "theme": "Réseaux de neurones",
     "variantes": ["augmentation de données", "augmentation"], "code": ["RandomFlip", "RandomRotation", "RandomZoom", "RandomTranslation"],
     "definition": "Créer de nouvelles images d'entraînement en modifiant légèrement les anciennes : rotation, zoom, décalage, retournement.",
     "utilite": "Avoir plus d'exemples sans en collecter, et rendre le réseau robuste à ce qu'on a fait varier (un colis photographié de travers). Elle n'apprend rien sur ce qu'on n'a pas fait varier.",
     "exemple": "1 000 photos de colis, chacune tournée au hasard de ±15° à chaque epoch.\nEn 30 epochs, le réseau voit 30 versions un peu différentes de chaque photo.",
     "confondre": [["dropout", "Les deux freinent le par-cœur ; l'augmentation agit sur les données, Dropout sur le réseau."]],
     "voir": [529]},
    {"id": "transfert", "terme": "Transfert et réglage fin (fine-tuning)", "theme": "Réseaux de neurones",
     "variantes": ["transfert", "fine-tuning", "réglage fin", "trainable"], "sensible": ["trainable"], "code": ["trainable", "include_top", "MobileNetV2", "ResNet50"],
     "definition": "Partir d'un réseau déjà entraîné sur beaucoup d'images, geler sa base (trainable = False) et entraîner seulement une nouvelle tête. Ensuite, on peut dégeler les dernières couches avec un très petit taux : c'est le réglage fin.",
     "utilite": "Avoir un bon modèle d'images avec quelques centaines de photos seulement, parce que la base sait déjà reconnaître bords, textures et formes.",
     "exemple": "base = MobileNetV2(include_top=False, weights=\"imagenet\")\nbase.trainable = False\nmodele = Sequential([base, GlobalAveragePooling2D(), Dense(3, activation=\"softmax\")])",
     "confondre": [["taux_apprentissage", "Pour le réglage fin, on baisse fortement le taux (par exemple 10 fois) pour ne pas abîmer la base."]],
     "voir": [530]},
    {"id": "fenetre_glissante", "terme": "Fenêtre glissante (série temporelle)", "theme": "Réseaux de neurones",
     "variantes": ["fenêtre glissante", "fenêtres glissantes", "série temporelle", "séries temporelles", "série"], "code": ["timeseries_dataset_from_array"],
     "definition": "Transformer une série dans le temps en exemples : les n dernières valeurs servent à prévoir la suivante, et la fenêtre avance d'un pas.",
     "utilite": "Prévoir la demande de livraisons de demain à partir des derniers jours. Le découpage entraînement/test doit suivre le temps : on apprend sur le passé, on teste sur la suite, jamais au hasard.",
     "exemple": f"Série : {serie}, fenêtre de 3 :\n{fen[0][0]} → {fen[0][1]} ; {fen[1][0]} → {fen[1][1]} ; {fen[2][0]} → {fen[2][1]}.",
     "confondre": [["fuite", "Mélanger les jours au hasard fait voir l'avenir au modèle."], ["modele_naif", "Le modèle de référence : « demain = aujourd'hui »."]],
     "voir": [531, 534]},
    {"id": "lstm", "terme": "Réseau récurrent (LSTM, GRU)", "theme": "Réseaux de neurones",
     "variantes": ["LSTM", "GRU", "réseau récurrent", "réseaux récurrents", "récurrent"], "sensible": ["LSTM", "GRU"], "code": ["LSTM", "GRU", "SimpleRNN", "return_sequences"],
     "definition": "Un réseau qui lit une séquence pas à pas en gardant une mémoire mise à jour à chaque pas. LSTM et GRU ont des « portes » qui décident quoi garder et quoi oublier.",
     "utilite": "Prévoir une série (demande, trafic, consommation) ou lire un texte, quand l'ordre compte. Ses entrées ont la forme (fenêtre, nombre de colonnes), par exemple (7, 1).",
     "exemple": "7 jours de demande → forme (7, 1).\nmodele = Sequential([Input((7, 1)), LSTM(16), Dense(1)])\nLe LSTM lit lundi, puis mardi… et sa mémoire résume la semaine.",
     "confondre": [["attention", "L'attention regarde tous les pas d'un coup au lieu de les lire un par un."]],
     "voir": [532, 534]},
    {"id": "attention", "terme": "Attention (auto-attention)", "theme": "Réseaux de neurones",
     "variantes": ["attention", "auto-attention", "transformer", "transformers"], "code": ["MultiHeadAttention", "Attention"],
     "definition": "Chaque élément d'une séquence calcule un score avec tous les autres (Q·K / √d), transforme ces scores en poids avec softmax, puis fait la moyenne pondérée de leurs valeurs.",
     "utilite": "C'est le cœur des Transformers, donc des grands modèles de langage : chaque mot va chercher l'information utile n'importe où dans la phrase, sans la lire pas à pas.",
     "exemple": f"Requête {q}, deux clés {ks[0]} et {ks[1]}, valeurs {vs[0]} et {vs[1]}, d = 2.\nScores : 1 / √2 et 0 → softmax → poids {r(poids_att[0], 2)} et {r(poids_att[1], 2)}.\nSortie : {r(poids_att[0], 2)} × {vs[0]} + {r(poids_att[1], 2)} × {vs[1]} ≈ {r(sortie)}.",
     "confondre": [["lstm", "Un LSTM lit dans l'ordre ; l'attention compare tout avec tout."], ["softmax", "Les poids d'attention viennent d'un softmax."]],
     "voir": [533]},
]
