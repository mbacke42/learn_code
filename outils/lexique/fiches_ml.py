"""Fiches du lexique : machine learning."""
import math


def r(x, n=1):
    return f"{round(x, n):.{n}f}".replace(".", ",")


# matrice de confusion d'un modèle de retards (sur 200 livraisons de test)
VP, FN, FP, VN = 30, 10, 20, 140
assert VP + FN + FP + VN == 200
prec, rap = VP / (VP + FP), VP / (VP + FN)
just = (VP + VN) / 200
F1 = 2 * prec * rap / (prec + rap)
assert prec == 0.6 and rap == 0.75 and just == 0.85 and round(F1, 3) == 0.667
naif = (FP + VN) / 200          # toujours répondre « pas de retard »
assert naif == 0.8

# seuil : probabilités de 6 livraisons, vraies étiquettes
probas = [0.9, 0.7, 0.55, 0.4, 0.3, 0.1]
vraies = [1, 1, 0, 1, 0, 0]
def compte(s):
    pred = [int(p >= s) for p in probas]
    vp = sum(a and b for a, b in zip(pred, vraies)); fp = sum(a and not b for a, b in zip(pred, vraies))
    return vp, fp
assert compte(0.5) == (2, 1) and compte(0.35) == (3, 1)

# régression logistique
z = -3 + 0.08 * 50
p_log = 1 / (1 + math.exp(-z))
assert round(p_log, 2) == 0.73

# régression linéaire
a_lin, b_lin = 0.8, 27.5
assert a_lin * 100 + b_lin == 107.5

# one-hot
villes = ["Reims", "Paris", "Tagnon"]

# arbre : impureté de Gini
def gini(n1, n0):
    t = n1 + n0
    return 1 - (n1 / t) ** 2 - (n0 / t) ** 2
g_avant = gini(10, 10)
g_g, g_d = gini(8, 2), gini(2, 8)
assert g_avant == 0.5 and round(g_g, 2) == 0.32

# forêt : vote
votes = [1] * 62 + [0] * 38
assert sum(votes) / 100 == 0.62

# boosting
vrai_b, p1 = 100, 80
res1 = vrai_b - p1
p2 = p1 + 0.1 * res1
assert res1 == 20 and p2 == 82

# grille
grille = len([3, 5, 10]) * len([50, 100, 200]) * 5
assert grille == 45

# permutation
score_ref, score_mel = 0.85, 0.71
assert round(score_ref - score_mel, 2) == 0.14

# shap
base, pous = 0.20, [0.25, 0.12, -0.05]
assert round(base + sum(pous), 2) == 0.52

# k-means : centre
pts = [(2, 4), (4, 6), (6, 5)]
cx, cy = sum(p[0] for p in pts) / 3, sum(p[1] for p in pts) / 3
assert (cx, cy) == (4, 5)

# silhouette
a_s, b_s = 2.0, 5.0
sil = (b_s - a_s) / max(a_s, b_s)
assert sil == 0.6

# k-médoïdes
km = [10, 11, 12, 14, 90]
med_km = min(km, key=lambda c: sum(abs(c - x) for x in km))
assert med_km == 12 and sum(km) / 5 == 27.4

# ACP
var_axes = [0.52, 0.23, 0.11]
assert round(sum(var_axes[:2]), 2) == 0.75

# validation croisée stratifiée
n_rare = 30

FICHES = [
    {"id": "supervise", "terme": "Apprentissage supervisé", "theme": "Machine learning",
     "variantes": ["apprentissage supervisé", "supervisé"], "code": [],
     "definition": "Apprendre à partir d'exemples dont on connaît déjà la bonne réponse (y), pour prévoir la réponse sur de nouveaux cas.",
     "utilite": "C'est le cas le plus courant en entreprise : prévoir la durée d'une livraison à partir de l'historique, prévoir si un camion va tomber en panne à partir des pannes passées.",
     "exemple": "Historique : 5 000 livraisons avec leur distance, leur heure de départ… et leur durée réelle (la réponse).\nLe modèle apprend le lien, puis prévoit la durée d'une livraison de demain.",
     "confondre": [["non_supervise", "Sans réponse connue, on parle d'apprentissage non supervisé (groupes, anomalies)."], ["regression_vs_classif", "Supervisé se divise en régression (un nombre) et classification (une catégorie)."]],
     "voir": [211, 21, 212]},
    {"id": "non_supervise", "terme": "Apprentissage non supervisé", "theme": "Machine learning",
     "variantes": ["non supervisé", "sans y"], "code": [],
     "definition": "Chercher une structure dans des données sans bonne réponse connue : des groupes, des points isolés, une carte.",
     "utilite": "Découvrir ce qu'on ne savait pas chercher : des familles de clients aux habitudes proches, des livraisons anormales, des véhicules qui se ressemblent.",
     "exemple": "500 clients décrits par leur fréquence de commande, leur panier moyen et leur distance au dépôt, sans étiquette.\nUn k-means trouve par exemple 3 groupes : petits clients fréquents, gros clients rares, clients éloignés.",
     "confondre": [["supervise", "Ici, aucun y : on ne peut pas calculer une précision, on juge la qualité autrement (silhouette…)."]],
     "voir": [241, 251, 261]},
    {"id": "x_y", "terme": "X et y (variables et cible)", "theme": "Machine learning",
     "variantes": ["cible", "variable cible", "variables explicatives", "X et y"], "code": ["X", "y", "X_train", "X_test", "y_train", "y_test"],
     "definition": "X regroupe les colonnes qui servent à prévoir (distance, heure, ville…). y est la colonne qu'on veut prévoir (la durée, le retard oui/non).",
     "utilite": "Bien séparer X et y évite l'erreur classique : laisser dans X une colonne qui contient la réponse (comme l'heure d'arrivée réelle pour prévoir le retard).",
     "exemple": "Tableau : distance | heure | ville | duree\nX = df[[\"distance\", \"heure\", \"ville\"]]   (une matrice : une ligne par livraison)\ny = df[\"duree\"]                           (une colonne)",
     "confondre": [["fuite", "Une colonne de X qui ne sera pas connue au moment de prévoir est une fuite de données."]],
     "voir": [211]},
    {"id": "train_test", "terme": "Entraînement et test (train_test_split)", "theme": "Machine learning",
     "variantes": ["jeu de test", "données de test", "entraînement et le test", "train_test_split"], "sensible": ["train_test_split"], "code": ["train_test_split", "test_size", "random_state"],
     "definition": "Couper les données en deux : une partie pour apprendre (l'entraînement), une partie cachée pour noter le modèle (le test).",
     "utilite": "Un modèle noté sur les données qu'il a apprises paraît toujours bon. Le test simule les nouvelles livraisons qu'il n'a jamais vues : c'est la seule note honnête.",
     "exemple": "1 000 livraisons, test_size=0.2 :\n800 pour apprendre, 200 pour noter.\nrandom_state=0 fixe le tirage : on retrouve le même découpage à chaque exécution.",
     "confondre": [["validation_croisee", "La validation croisée répète le découpage k fois pour une note plus fiable."], ["validation", "La validation sert à régler le modèle ; le test ne se regarde qu'à la fin."]],
     "voir": [211]},
    {"id": "regression_vs_classif", "terme": "Régression ou classification", "theme": "Machine learning",
     "variantes": ["classification", "prédire une catégorie", "prédire un nombre"], "code": [],
     "definition": "En régression, on prévoit un nombre (une durée, un prix). En classification, on prévoit une catégorie (retard ou non, type de panne).",
     "utilite": "Le type de tâche décide de tout le reste : le modèle, la dernière couche d'un réseau, la perte et les mesures pour le noter (RMSE d'un côté, précision et rappel de l'autre).",
     "exemple": "« Combien de minutes durera la livraison ? » → régression, notée en RMSE.\n« La livraison sera-t-elle en retard ? » → classification, notée avec la matrice de confusion.",
     "confondre": [["regression_logistique", "Malgré son nom, la régression logistique est un modèle de classification."]],
     "voir": [21, 212, 516]},
    {"id": "regression_lineaire", "terme": "Régression linéaire", "theme": "Machine learning",
     "variantes": ["régression linéaire", "LinearRegression", "modèle linéaire"], "sensible": ["LinearRegression"], "code": ["LinearRegression", "coef_", "intercept_"],
     "definition": "Prévoir un nombre avec une droite (ou un plan) : durée = a × distance + b. Le modèle choisit a et b pour que les erreurs au carré soient les plus petites possible.",
     "utilite": "Le premier modèle à essayer pour prévoir un nombre. Ses coefficients se lisent : « chaque kilomètre ajoute 0,8 minute ». Il sert aussi de référence pour juger les modèles plus compliqués.",
     "exemple": f"Le modèle trouve : durée = {r(a_lin)} × distance + {r(b_lin)}.\nPour 100 km : {r(a_lin)} × 100 + {r(b_lin)} = {r(a_lin * 100 + b_lin)} minutes.",
     "confondre": [["regression_logistique", "La logistique passe la droite dans une sigmoïde pour sortir une probabilité."]],
     "voir": [21, 219]},
    {"id": "regression_logistique", "terme": "Régression logistique", "theme": "Machine learning",
     "variantes": ["régression logistique", "LogisticRegression"], "sensible": ["LogisticRegression"], "code": ["LogisticRegression"],
     "definition": "Un modèle de classification : il calcule un score en ligne droite, puis le transforme en probabilité entre 0 et 1 avec la sigmoïde.",
     "utilite": "Prévoir un oui/non (retard, panne, désabonnement) avec un modèle simple, rapide et dont les coefficients s'expliquent.",
     "exemple": f"Score = −3 + 0,08 × distance. Pour 50 km : −3 + 4 = {r(z, 0)}.\nProbabilité = 1 / (1 + e^−{r(z, 0)}) ≈ {r(p_log, 2)} : 73 % de risque de retard.",
     "confondre": [["sigmoide", "La sigmoïde est aussi l'activation de sortie d'un réseau qui répond oui/non."], ["neurone", "Un neurone avec une sigmoïde fait exactement une régression logistique."]],
     "voir": [212]},
    {"id": "frontiere", "terme": "Frontière de décision", "theme": "Machine learning",
     "variantes": ["frontière", "frontière de décision", "séparation linéaire"], "code": [],
     "definition": "La ligne (ou la surface) qui sépare, dans l'espace des données, la zone où le modèle répond « oui » de celle où il répond « non ».",
     "utilite": "La dessiner montre ce que le modèle a compris : une droite pour un modèle linéaire, une courbe pour QDA, des marches d'escalier pour un arbre. On voit tout de suite les cas qu'il ne peut pas séparer.",
     "exemple": "Avec deux colonnes (distance, poids), une régression logistique trace une droite.\nSi les livraisons en retard forment un cercle au milieu, aucune droite ne peut les séparer : il faut un modèle courbe.",
     "confondre": [["xor", "XOR est l'exemple classique de points qu'aucune droite ne sépare."]],
     "voir": [212, 214, 503]},
    {"id": "lda", "terme": "LDA (analyse discriminante linéaire)", "theme": "Machine learning",
     "variantes": ["LDA", "analyse discriminante linéaire"], "sensible": ["LDA"], "code": ["LinearDiscriminantAnalysis"],
     "definition": "Un modèle de classification qui résume chaque classe par son centre, avec une même forme de nuage pour toutes. La frontière est alors une droite.",
     "utilite": "Un classifieur simple et stable quand les classes ont des nuages de forme proche. Il sert aussi à réduire les colonnes en gardant ce qui sépare le mieux les classes.",
     "exemple": "Classe « retard » : centre à (80 km, 600 kg). Classe « à l'heure » : centre à (30 km, 300 kg).\nMême forme de nuage pour les deux → frontière droite entre les deux centres.",
     "confondre": [["qda", "QDA laisse à chaque classe sa propre forme : la frontière devient courbe."], ["acp", "L'ACP résume sans regarder y ; LDA cherche ce qui sépare les classes."]],
     "voir": [213]},
    {"id": "qda", "terme": "QDA (analyse discriminante quadratique)", "theme": "Machine learning",
     "variantes": ["QDA", "analyse discriminante quadratique"], "sensible": ["QDA"], "code": ["QuadraticDiscriminantAnalysis"],
     "definition": "Comme LDA, mais chaque classe a sa propre forme de nuage. La frontière devient courbe.",
     "utilite": "Utile quand une classe est très étalée et l'autre très serrée. Il demande plus de données que LDA, car il estime une forme par classe.",
     "exemple": "Les livraisons à l'heure sont serrées autour de 30 km ; celles en retard s'étalent de 40 à 200 km.\nQDA trace une courbe qui entoure le petit nuage, là où LDA tracerait une droite.",
     "confondre": [["lda", "LDA : une forme commune, frontière droite. QDA : une forme par classe, frontière courbe."]],
     "voir": [214]},
    {"id": "matrice_confusion", "terme": "Matrice de confusion", "theme": "Machine learning",
     "variantes": ["matrice de confusion", "faux positif", "faux positifs", "faux négatif", "faux négatifs", "vrais positifs"], "code": ["confusion_matrix", "ConfusionMatrixDisplay"],
     "definition": "Un tableau qui compte, sur le test, les quatre cas : vrais positifs, faux positifs (fausses alertes), faux négatifs (cas ratés) et vrais négatifs.",
     "utilite": "Voir quel genre d'erreur fait le modèle. Rater un camion qui va tomber en panne (faux négatif) ne coûte pas la même chose qu'une fausse alerte : la matrice permet d'en discuter avec le métier.",
     "exemple": f"200 livraisons de test :\nretards trouvés {VP} | retards ratés {FN}\nfausses alertes {FP} | à l'heure bien vues {VN}",
     "confondre": [["precision", f"La précision se lit dans la colonne des alertes : {VP} / ({VP} + {FP})."], ["rappel", f"Le rappel se lit dans la ligne des vrais retards : {VP} / ({VP} + {FN})."]],
     "voir": [215, 524]},
    {"id": "precision", "terme": "Précision", "theme": "Machine learning",
     "variantes": ["précision"], "code": ["precision_score"],
     "definition": "Parmi les cas que le modèle signale (ses alertes), la part qui est vraiment juste.",
     "utilite": "À surveiller quand chaque alerte coûte : envoyer un technicien, prévenir un client. Une précision basse veut dire beaucoup de déplacements pour rien.",
     "exemple": f"Le modèle signale {VP + FP} retards ; {VP} le sont vraiment.\nPrécision = {VP} / {VP + FP} = {r(prec, 2)}.",
     "confondre": [["rappel", "Le rappel regarde les vrais cas et compte ceux qu'on a trouvés."], ["justesse", f"La justesse compte toutes les réponses : ici {r(just, 2)}."]],
     "voir": [215]},
    {"id": "rappel", "terme": "Rappel", "theme": "Machine learning",
     "variantes": ["rappel"], "code": ["recall_score"],
     "definition": "Parmi les vrais cas (tous les vrais retards), la part que le modèle a trouvée.",
     "utilite": "À surveiller quand rater un cas coûte cher : une panne non prévue qui immobilise un camion, une fraude non vue. On accepte alors plus de fausses alertes pour en rater moins.",
     "exemple": f"Il y a {VP + FN} vrais retards ; le modèle en trouve {VP}.\nRappel = {VP} / {VP + FN} = {r(rap, 2)}.",
     "confondre": [["precision", "Baisser le seuil fait monter le rappel et baisser la précision."]],
     "voir": [215]},
    {"id": "justesse", "terme": "Justesse (accuracy)", "theme": "Machine learning",
     "variantes": ["justesse", "accuracy", "bonnes réponses"], "sensible": [], "code": ["accuracy_score", "accuracy"],
     "definition": "La part de toutes les réponses du modèle qui sont justes.",
     "utilite": "Facile à comprendre, mais trompeuse quand une classe est rare : un modèle qui répond toujours « pas de retard » peut avoir 80 % de justesse sans jamais trouver un seul retard.",
     "exemple": f"({VP} + {VN}) / 200 = {r(just, 2)}.\nLe modèle naïf « jamais de retard » obtient déjà ({FP} + {VN}) / 200 = {r(naif, 2)}.",
     "confondre": [["f1", f"Le F1 du même modèle vaut {r(F1, 2)} : il regarde seulement la classe qui compte."], ["modele_naif", "Il faut toujours comparer la justesse à celle du modèle naïf."]],
     "voir": [215, 220, 524]},
    {"id": "seuil", "terme": "Seuil de décision", "theme": "Machine learning",
     "variantes": ["seuil", "seuils"], "code": ["threshold"],
     "definition": "La probabilité à partir de laquelle on répond « oui ». Par défaut 0,5, mais c'est un choix métier.",
     "utilite": "Régler le compromis entre fausses alertes et cas ratés selon leur coût. Pour les pannes, on baisse souvent le seuil : on préfère un contrôle de trop qu'un camion immobilisé.",
     "exemple": f"Probabilités de 6 livraisons : {' ; '.join(r(p, 2).rstrip('0').rstrip(',') for p in probas)}.\nVrais retards : 1er, 2e et 4e.\nSeuil 0,5 : {compte(0.5)[0]} retards trouvés sur 3, {compte(0.5)[1]} fausse alerte.\nSeuil 0,35 : {compte(0.35)[0]} sur 3, toujours {compte(0.35)[1]} fausse alerte.",
     "confondre": [["roc_auc", "La courbe ROC montre tous les seuils à la fois."], ["probabilite", "Le modèle donne la probabilité ; le seuil la transforme en décision."]],
     "voir": [215, 524]},
    {"id": "roc_auc", "terme": "Courbe ROC et AUC", "theme": "Machine learning",
     "variantes": ["courbe ROC", "ROC", "AUC"], "sensible": ["ROC", "AUC"], "code": ["roc_curve", "roc_auc_score", "RocCurveDisplay"],
     "definition": "La courbe ROC montre, pour tous les seuils possibles, la part de vrais cas trouvés contre la part de fausses alertes. L'AUC est l'aire sous cette courbe : 1 = parfait, 0,5 = hasard.",
     "utilite": "Comparer deux modèles sans avoir encore choisi de seuil. L'AUC dit aussi : si je prends un retard et une livraison à l'heure au hasard, quelle chance que le modèle donne une probabilité plus haute au retard ?",
     "exemple": "AUC = 0,5 : le modèle classe comme une pièce de monnaie.\nAUC = 0,85 : dans 85 % des paires (un retard, une livraison à l'heure), le retard reçoit la probabilité la plus haute.",
     "confondre": [["seuil", "L'AUC ne dépend d'aucun seuil ; la précision et le rappel, si."]],
     "voir": [220]},
    {"id": "modele_naif", "terme": "Modèle naïf (de référence)", "theme": "Machine learning",
     "variantes": ["modèle naïf", "modèle de référence", "modèle de base", "modèle paresseux", "DummyClassifier"], "sensible": ["DummyClassifier"], "code": ["DummyClassifier", "DummyRegressor"],
     "definition": "Le modèle le plus bête possible : toujours répondre la classe la plus fréquente, ou toujours prévoir la moyenne, ou « demain comme aujourd'hui ».",
     "utilite": "Il donne la note à battre. Un modèle compliqué qui fait à peine mieux que lui ne vaut pas la peine d'être mis en service.",
     "exemple": f"80 % des livraisons sont à l'heure. Répondre toujours « à l'heure » donne {r(naif * 100, 0)} % de justesse.\nUn modèle à 85 % ne gagne que 5 points sur ce modèle naïf.",
     "confondre": [["justesse", "Une justesse élevée ne veut rien dire tant qu'on ne l'a pas comparée au modèle naïf."]],
     "voir": [220, 516, 531]},
    {"id": "stratify", "terme": "Découpage stratifié (stratify)", "theme": "Machine learning",
     "variantes": ["stratifié", "stratify", "stratifiée"], "sensible": ["stratify"], "code": ["stratify", "StratifiedKFold"],
     "definition": "Couper les données en gardant la même proportion de chaque classe dans l'entraînement et dans le test.",
     "utilite": "Quand une classe est rare (avaries, pannes), un découpage au hasard peut mettre presque toutes les avaries d'un seul côté. Le test ne veut alors plus rien dire.",
     "exemple": f"1 000 livraisons dont {n_rare} avaries (3 %), test de 20 % :\navec stratify=y, le test contient exactement 6 avaries (3 % de 200) ;\nsans, il peut en contenir 2 ou 11.",
     "confondre": [["validation_croisee", "StratifiedKFold applique la même idée à chaque pli."]],
     "voir": [220]},
    {"id": "one_hot", "terme": "Encodage one-hot", "theme": "Machine learning",
     "variantes": ["one-hot", "OneHotEncoder", "encodage"], "sensible": ["OneHotEncoder"], "code": ["OneHotEncoder", "get_dummies", "to_categorical"],
     "definition": "Transformer une colonne de catégories (une ville) en plusieurs colonnes 0/1, une par catégorie.",
     "utilite": "Un modèle ne sait calculer qu'avec des nombres. Remplacer Paris par 1, Reims par 2, Tagnon par 3 inventerait un ordre (Tagnon = 3 × Paris) qui n'a aucun sens ; le one-hot l'évite.",
     "exemple": f"ville = Reims → Paris 0 | Reims 1 | Tagnon 0\nville = Tagnon → Paris 0 | Reims 0 | Tagnon 1\n{len(villes)} villes → {len(villes)} colonnes.",
     "confondre": [["normalisation", "On normalise les colonnes de nombres ; on encode les colonnes de catégories."]],
     "voir": [218, 515]},
    {"id": "pipeline", "terme": "Pipeline et ColumnTransformer", "theme": "Machine learning",
     "variantes": ["Pipeline", "ColumnTransformer", "pipeline"], "sensible": ["Pipeline", "ColumnTransformer"], "code": ["Pipeline", "make_pipeline", "ColumnTransformer"],
     "definition": "Un Pipeline enchaîne la préparation (normaliser, encoder) et le modèle en un seul objet. ColumnTransformer applique une préparation différente à chaque groupe de colonnes.",
     "utilite": "Éviter les fuites de données : quand on fait fit sur le pipeline, la préparation n'apprend que sur l'entraînement, y compris dans chaque pli d'une validation croisée. Et on met en service un seul objet.",
     "exemple": "prep = ColumnTransformer([(\"nb\", StandardScaler(), [\"distance\"]),\n                          (\"cat\", OneHotEncoder(), [\"ville\"])])\nmodele = Pipeline([(\"prep\", prep), (\"lr\", LogisticRegression())])\nmodele.fit(X_train, y_train)",
     "confondre": [["fuite", "Le Pipeline est le moyen le plus sûr d'éviter la fuite de données."]],
     "voir": [218]},
    {"id": "fuite", "terme": "Fuite de données", "theme": "Machine learning",
     "variantes": ["fuite de données", "fuite", "sans fuite"], "code": [],
     "definition": "Laisser le modèle apprendre, sans le vouloir, une information qu'il n'aura pas au moment de prévoir : une colonne qui contient la réponse, ou une préparation calculée sur le test.",
     "utilite": "C'est l'erreur la plus fréquente et la plus traîtresse : le modèle a une note excellente au test, puis s'effondre en service. La repérer, c'est se demander pour chaque colonne : « la connaîtrai-je au moment de prévoir ? »",
     "exemple": "Prévoir le retard avec la colonne heure_arrivee_reelle : note parfaite, modèle inutile.\nCalculer la moyenne de normalisation sur tout le tableau, test compris : le test a « fuité » dans l'entraînement.",
     "confondre": [["pipeline", "Un Pipeline évite les fuites de préparation."], ["fenetre_glissante", "Pour une série dans le temps, couper au hasard fait fuir le futur dans le passé."]],
     "voir": [218, 513, 526]},
    {"id": "arbre", "terme": "Arbre de décision", "theme": "Machine learning",
     "variantes": ["arbre de décision", "arbre", "arbres", "DecisionTreeClassifier"], "sensible": ["DecisionTreeClassifier"], "code": ["DecisionTreeClassifier", "DecisionTreeRegressor", "max_depth", "plot_tree"],
     "definition": "Un modèle qui pose une suite de questions oui/non (« distance > 80 km ? ») jusqu'à une réponse. Il choisit à chaque étape la question qui sépare le mieux les classes.",
     "utilite": "Il se lit comme une règle métier, ce qui le rend facile à expliquer. Seul, il apprend vite par cœur ; c'est la brique des forêts aléatoires et du boosting.",
     "exemple": f"20 camions, 10 pannes : impureté de Gini = 1 − 0,5² − 0,5² = {r(g_avant)}.\nQuestion « âge > 8 ans ? » → à gauche 8 pannes sur 10 (Gini {r(g_g, 2)}), à droite 2 sur 10 (Gini {r(g_d, 2)}).\nL'impureté baisse : c'est une bonne question.",
     "confondre": [["profondeur", "Plus l'arbre est profond, plus il apprend par cœur."], ["foret", "Une forêt fait voter beaucoup d'arbres différents."]],
     "voir": [221]},
    {"id": "profondeur", "terme": "Profondeur d'un arbre (max_depth)", "theme": "Machine learning",
     "variantes": ["profondeur", "max_depth"], "sensible": ["max_depth"], "code": ["max_depth", "min_samples_leaf"],
     "definition": "Le nombre maximal de questions posées à la suite avant de répondre.",
     "utilite": "Le principal réglage contre le par-cœur d'un arbre : trop profond, il crée une feuille pour presque chaque exemple ; trop court, il ne voit pas les règles utiles.",
     "exemple": "Profondeur 2 : au plus 4 feuilles (2 × 2).\nProfondeur 10 : jusqu'à 1 024 feuilles, presque une par camion sur 1 000.",
     "confondre": [["sur_apprentissage", "Un arbre sans limite de profondeur est l'exemple type de sur-apprentissage."]],
     "voir": [221]},
    {"id": "foret", "terme": "Forêt aléatoire", "theme": "Machine learning",
     "variantes": ["forêt aléatoire", "forêts aléatoires", "RandomForest", "random forest"], "sensible": ["RandomForest"], "code": ["RandomForestClassifier", "RandomForestRegressor", "n_estimators"],
     "definition": "Beaucoup d'arbres entraînés chacun sur un tirage différent des lignes et des colonnes, qui votent ensemble.",
     "utilite": "Les erreurs des arbres se compensent : le modèle est bien plus stable qu'un arbre seul, demande peu de réglages et marche bien sur des tableaux de données d'entreprise.",
     "exemple": f"100 arbres. {sum(votes)} votent « panne », {100 - sum(votes)} « pas de panne ».\nProbabilité de panne = {sum(votes)} / 100 = {r(sum(votes) / 100, 2)}.",
     "confondre": [["boosting", "La forêt entraîne ses arbres en parallèle ; le boosting les entraîne l'un après l'autre, chacun corrigeant le précédent."]],
     "voir": [222]},
    {"id": "boosting", "terme": "Boosting (gradient boosting)", "theme": "Machine learning",
     "variantes": ["boosting", "gradient boosting", "XGBoost"], "sensible": ["XGBoost"], "code": ["GradientBoostingClassifier", "GradientBoostingRegressor", "HistGradientBoostingClassifier", "XGBClassifier"],
     "definition": "Des petits arbres entraînés l'un après l'autre : chacun apprend à corriger les erreurs qui restent après les précédents.",
     "utilite": "Souvent le modèle le plus précis sur des tableaux de données (prévision de durée, de demande, de pannes). Il faut régler ensemble le nombre d'arbres et le taux d'apprentissage pour ne pas apprendre par cœur.",
     "exemple": f"Vraie durée : {vrai_b} min. Le 1er arbre prévoit {p1} : il reste {res1} min d'erreur.\nLe 2e arbre apprend ces {res1} min ; avec un taux de 0,1, on ajoute 0,1 × {res1} = 2.\nNouvelle prévision : {r(p2, 0)}. Et ainsi de suite.",
     "confondre": [["foret", "Forêt : arbres indépendants qui votent. Boosting : arbres qui se corrigent à la suite."], ["taux_apprentissage", "Le taux d'apprentissage du boosting règle la part de chaque correction."]],
     "voir": [223]},
    {"id": "hyperparametre", "terme": "Hyperparamètre", "theme": "Machine learning",
     "variantes": ["hyperparamètre", "hyperparamètres", "réglage", "réglages"], "code": [],
     "definition": "Un réglage qu'on choisit avant l'entraînement (profondeur d'un arbre, taux d'apprentissage, nombre de neurones), par opposition aux paramètres que le modèle apprend lui-même (les poids).",
     "utilite": "Le même modèle peut être excellent ou mauvais selon ses réglages. On les choisit en comparant des notes de validation, jamais en regardant le test.",
     "exemple": "Paramètres (appris) : les coefficients d'une régression, les poids d'un réseau.\nHyperparamètres (choisis) : max_depth=5, n_estimators=200, learning_rate=0.001.",
     "confondre": [["recherche_grille", "La recherche en grille essaie des combinaisons d'hyperparamètres."], ["poids", "Les poids sont appris ; les hyperparamètres sont choisis."]],
     "voir": [224, 523]},
    {"id": "recherche_grille", "terme": "Recherche en grille (GridSearchCV)", "theme": "Machine learning",
     "variantes": ["recherche en grille", "GridSearchCV", "GridSearch", "RandomizedSearchCV", "recherche au hasard"], "sensible": ["GridSearchCV", "GridSearch", "RandomizedSearchCV"], "code": ["GridSearchCV", "RandomizedSearchCV", "param_grid", "best_params_"],
     "definition": "Essayer toutes les combinaisons de réglages d'une liste, chacune notée par validation croisée, et garder la meilleure. La recherche au hasard n'essaie qu'un tirage de combinaisons.",
     "utilite": "Choisir les réglages de façon honnête et reproductible, sans toucher au test. La recherche au hasard trouve souvent aussi bien en beaucoup moins d'essais.",
     "exemple": f"max_depth dans [3, 5, 10] et n_estimators dans [50, 100, 200] : 3 × 3 = 9 combinaisons.\nAvec 5 plis : 9 × 5 = {grille} entraînements.",
     "confondre": [["validation_croisee", "Chaque combinaison est notée par validation croisée."], ["train_test", "Le test reste caché pendant toute la recherche."]],
     "voir": [224, 523]},
    {"id": "importance_permutation", "terme": "Importance par permutation", "theme": "Machine learning",
     "variantes": ["importance", "permutation", "importance des variables"], "code": ["permutation_importance", "feature_importances_"],
     "definition": "Mesurer combien une colonne compte en la mélangeant au hasard et en regardant de combien la note du modèle baisse.",
     "utilite": "Savoir sur quoi le modèle s'appuie vraiment, pour l'expliquer à un responsable et repérer une colonne suspecte (une fuite donne souvent une importance énorme).",
     "exemple": f"Note du modèle : {r(score_ref, 2)}.\nOn mélange la colonne distance : la note tombe à {r(score_mel, 2)}.\nImportance de la distance = {r(score_ref, 2)} − {r(score_mel, 2)} = {r(score_ref - score_mel, 2)}.",
     "confondre": [["shap", "La permutation donne une importance globale ; SHAP explique une seule prévision."]],
     "voir": [231]},
    {"id": "shap", "terme": "SHAP (explication d'une prévision)", "theme": "Machine learning",
     "variantes": ["SHAP"], "sensible": ["SHAP"], "code": ["shap", "TreeExplainer"],
     "definition": "Une façon de découper une prévision en un point de départ (la moyenne) et une poussée vers le haut ou vers le bas par colonne.",
     "utilite": "Répondre à « pourquoi cette livraison est-elle jugée risquée ? » de façon chiffrée, pour un client, un chauffeur ou un auditeur.",
     "exemple": f"Point de départ (risque moyen) : {r(base, 2)}.\nDistance longue : +{r(pous[0], 2)} ; départ à 17 h : +{r(pous[1], 2)} ; client habituel : {r(pous[2], 2)}.\nRisque de cette livraison : {r(base + sum(pous), 2)}.",
     "confondre": [["importance_permutation", "SHAP explique une ligne ; la permutation résume tout le modèle."]],
     "voir": [232, 233]},
    {"id": "kmeans", "terme": "K-means", "theme": "Machine learning",
     "variantes": ["k-means", "KMeans", "centres"], "sensible": ["KMeans"], "code": ["KMeans", "n_clusters", "cluster_centers_", "inertia_"],
     "definition": "Former k groupes : chaque point va au centre le plus proche, puis chaque centre se place au milieu de ses points ; on recommence jusqu'à ce que rien ne bouge.",
     "utilite": "Segmenter des clients, des tournées ou des produits en familles. Il faut choisir k soi-même et normaliser les colonnes avant.",
     "exemple": f"Un groupe contient les clients {pts}.\nNouveau centre : ((2 + 4 + 6) / 3 ; (4 + 6 + 5) / 3) = ({r(cx, 0)} ; {r(cy, 0)}).",
     "confondre": [["kmedoides", "Le k-médoïdes prend un vrai point comme centre."], ["dbscan", "DBSCAN trouve le nombre de groupes tout seul et laisse les points isolés de côté."]],
     "voir": [241, 245]},
    {"id": "silhouette", "terme": "Score de silhouette", "theme": "Machine learning",
     "variantes": ["silhouette"], "code": ["silhouette_score", "silhouette_samples"],
     "definition": "Une note entre −1 et 1 qui dit si chaque point est bien dans son groupe : proche des siens et loin du groupe voisin.",
     "utilite": "Choisir le nombre de groupes avec un chiffre plutôt qu'à l'œil, et repérer les points mal rangés.",
     "exemple": f"Un client est en moyenne à {r(a_s)} des clients de son groupe et à {r(b_s)} du groupe voisin.\nSilhouette = ({r(b_s)} − {r(a_s)}) / {r(b_s)} = {r(sil)} : il est bien rangé.",
     "confondre": [["kmeans", "On calcule la silhouette pour k = 2, 3, 4… et on garde le k le mieux noté."]],
     "voir": [241, 245]},
    {"id": "kmedoides", "terme": "K-médoïdes", "theme": "Machine learning",
     "variantes": ["k-médoïdes", "médoïde", "médoïdes", "KMedoids"], "sensible": ["KMedoids"], "code": ["KMedoids"],
     "definition": "Comme k-means, mais le centre de chaque groupe est un vrai point du groupe (le médoïde), celui qui est le plus proche de tous les autres.",
     "utilite": "Le représentant est un vrai client qu'on peut présenter ; et un client extrême ne tire pas le centre vers lui.",
     "exemple": f"Groupe : des clients à {', '.join(map(str, km))} km du dépôt.\nk-means : centre à {r(sum(km) / len(km))} km (personne n'est là).\nk-médoïdes : centre = le client à {med_km} km, le plus proche de tous les autres.",
     "confondre": [["kmeans", "Le centre de k-means est une moyenne, souvent un point qui n'existe pas."]],
     "voir": [242]},
    {"id": "dbscan", "terme": "DBSCAN (groupes par densité)", "theme": "Machine learning",
     "variantes": ["DBSCAN", "densité"], "sensible": ["DBSCAN"], "code": ["DBSCAN", "eps", "min_samples"],
     "definition": "Former des groupes là où les points sont serrés : un point avec assez de voisins proches (min_samples à moins de eps) forme ou agrandit un groupe ; les points isolés restent seuls.",
     "utilite": "Trouver des groupes de toutes les formes sans choisir leur nombre, et mettre de côté les points bizarres (étiquette −1).",
     "exemple": "eps = 2 km, min_samples = 5.\nUn point de livraison avec 7 voisins à moins de 2 km est au cœur d'une zone.\nUne adresse isolée à 15 km de tout reçoit l'étiquette −1 (bruit).",
     "confondre": [["kmeans", "k-means range tous les points, même isolés, et fait des groupes ronds."]],
     "voir": [243]},
    {"id": "propagation_affinite", "terme": "Propagation d'affinité", "theme": "Machine learning",
     "variantes": ["propagation d'affinité", "AffinityPropagation", "préférence"], "sensible": ["AffinityPropagation"], "code": ["AffinityPropagation", "preference"],
     "definition": "Les points s'envoient des messages pour élire, ensemble, quelques représentants parmi eux. Le réglage preference fait varier le nombre de représentants.",
     "utilite": "Trouver des représentants réels sans fixer le nombre de groupes à l'avance, par exemple quelques dépôts types parmi tous les dépôts.",
     "exemple": "preference basse → peu de points acceptent d'être représentants : peu de groupes.\npreference haute → beaucoup de représentants : beaucoup de petits groupes.",
     "confondre": [["kmedoides", "Les deux choisissent de vrais points comme centres ; k-médoïdes demande le nombre de groupes, pas la propagation d'affinité."]],
     "voir": [244]},
    {"id": "anomalie", "terme": "Score d'anomalie (LOF)", "theme": "Machine learning",
     "variantes": ["anomalie", "anomalies", "LOF", "score d'anomalie"], "sensible": ["LOF"], "code": ["LocalOutlierFactor", "IsolationForest", "n_neighbors"],
     "definition": "Un score qui dit à quel point un point est isolé par rapport à ses voisins. Le LOF compare la densité autour d'un point à celle autour de ses voisins.",
     "utilite": "Repérer automatiquement les livraisons ou les relevés bizarres (erreur de saisie, fraude, capteur défaillant) parmi des milliers, en regardant plusieurs colonnes à la fois.",
     "exemple": "LOF ≈ 1 : le point est aussi entouré que ses voisins, rien d'anormal.\nLOF = 3 : la zone autour de lui est trois fois moins dense que chez ses voisins : à vérifier.",
     "confondre": [["valeur_aberrante", "La règle des quartiles regarde une seule colonne ; le LOF regarde toutes les colonnes ensemble."]],
     "voir": [251]},
    {"id": "acp", "terme": "ACP (analyse en composantes principales)", "theme": "Machine learning",
     "variantes": ["ACP", "PCA", "composantes principales", "composante principale"], "sensible": ["ACP", "PCA"], "code": ["PCA", "explained_variance_ratio_", "n_components"],
     "definition": "Remplacer beaucoup de colonnes par quelques axes, qui sont des mélanges des colonnes de départ et gardent le plus possible de leurs variations.",
     "utilite": "Faire une carte en deux dimensions de données à neuf colonnes, repérer les colonnes qui disent la même chose, ou réduire la taille des données avant un modèle.",
     "exemple": f"Neuf colonnes de véhicules. Les trois premiers axes gardent {r(var_axes[0] * 100, 0)} %, {r(var_axes[1] * 100, 0)} % et {r(var_axes[2] * 100, 0)} % des variations.\nAvec deux axes, on garde {r(sum(var_axes[:2]) * 100, 0)} % de l'information.",
     "confondre": [["umap", "UMAP garde les voisins proches ensemble mais déforme les distances ; l'ACP garde les grandes directions."]],
     "voir": [261]},
    {"id": "umap", "terme": "UMAP (carte des voisins)", "theme": "Machine learning",
     "variantes": ["UMAP", "t-SNE"], "sensible": ["UMAP", "t-SNE"], "code": ["UMAP", "TSNE", "n_neighbors", "min_dist"],
     "definition": "Une méthode qui dessine les données en deux dimensions en gardant ensemble les points qui étaient voisins.",
     "utilite": "Voir des familles apparaître sur une carte. Attention : la taille des groupes et la distance entre groupes ne veulent rien dire, seuls les voisinages comptent.",
     "exemple": "n_neighbors petit (5) : la carte montre beaucoup de petits îlots.\nn_neighbors grand (50) : elle montre la forme générale.\nDeux îlots éloignés sur la carte ne sont pas forcément très différents.",
     "confondre": [["acp", "L'ACP est linéaire et ses distances se lisent ; UMAP non."]],
     "voir": [262, 263]},
    {"id": "em", "terme": "Algorithme EM (mélange gaussien)", "theme": "Machine learning",
     "variantes": ["algorithme EM", "EM", "mélange gaussien"], "sensible": ["EM"], "code": ["GaussianMixture"],
     "definition": "Former des groupes « en douceur » : chaque point reçoit une probabilité d'appartenir à chaque groupe, puis chaque groupe se recalcule avec ces probabilités ; on répète.",
     "utilite": "Comme k-means, mais un point entre deux groupes n'est pas forcé de choisir : utile quand les familles se chevauchent, et pour avoir des groupes de formes différentes.",
     "exemple": "Un client est à 70 % dans le groupe « petits fréquents » et à 30 % dans « gros rares ».\nIl compte pour 0,7 dans le calcul du centre du premier groupe et pour 0,3 dans le second.",
     "confondre": [["kmeans", "k-means donne à chaque point un seul groupe (0 ou 100 %)."]],
     "voir": [281]},
]
