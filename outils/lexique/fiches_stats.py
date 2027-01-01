"""Fiches du lexique : statistiques."""
import math, random, statistics as st


def r(x, n=1):
    return f"{round(x, n):.{n}f}".replace(".", ",")


d = [10, 12, 12, 14, 15, 16, 95]          # durées de livraison, dont une bloquée
moy, med = sum(d) / len(d), st.median(d)
assert round(moy, 1) == 24.9 and med == 14
d6 = d[:-1]
moy6 = sum(d6) / 6
assert round(moy6, 1) == 13.2

e = [8, 10, 12, 14, 16]
m_e = sum(e) / 5
var_e = sum((x - m_e) ** 2 for x in e) / 5
et_e = math.sqrt(var_e)
assert m_e == 12 and var_e == 8 and round(et_e, 2) == 2.83

q1, q2, q3 = st.quantiles(d, n=4, method="inclusive")
assert (q1, q2, q3) == (12, 14, 15.5)
eiq = q3 - q1
borne = q3 + 1.5 * eiq
assert borne == 20.75

dist = [10, 20, 30, 40, 50]
duree = [15, 28, 41, 50, 66]
mx, my = sum(dist) / 5, sum(duree) / 5
cov = sum((a - mx) * (b - my) for a, b in zip(dist, duree))
corr = cov / math.sqrt(sum((a - mx) ** 2 for a in dist) * sum((b - my) ** 2 for b in duree))
assert round(corr, 3) == 0.997

vrai = [100, 120, 90, 110]
prevu = [104, 114, 92, 110]
mv = sum(vrai) / 4
sce = sum((v - p) ** 2 for v, p in zip(vrai, prevu))
sct = sum((v - mv) ** 2 for v in vrai)
R2 = 1 - sce / sct
assert sce == 56 and sct == 500 and round(R2, 3) == 0.888

p_ret, n_liv = 0.1, 3
p_aucun = (1 - p_ret) ** n_liv
assert round(p_aucun, 3) == 0.729

random.seed(1)
N = 10_000
dedans = sum(1 for _ in range(N) if random.random() + random.random() > 1.5)
p_mc = dedans / N
assert abs(p_mc - 0.125) < 0.01

FICHES = [
    {"id": "moyenne", "terme": "Moyenne", "theme": "Statistiques",
     "variantes": ["moyenne", "moyennes"], "code": ["mean", "AVG", "avg"],
     "definition": "La somme des valeurs divisée par leur nombre.",
     "utilite": "Résumer une colonne par un seul chiffre : durée moyenne d'une livraison, retard moyen d'une ville. Elle se laisse tirer par une seule valeur extrême : à comparer avec la médiane.",
     "exemple": f"Durées : {d}\nMoyenne = {sum(d)} / {len(d)} ≈ {r(moy)} minutes.\nSans la livraison bloquée (95) : {r(moy6)} minutes.",
     "confondre": [["mediane", f"La médiane des mêmes durées vaut {med} : elle ne bouge presque pas à cause du 95."]],
     "voir": [2, 123]},
    {"id": "mediane", "terme": "Médiane", "theme": "Statistiques",
     "variantes": ["médiane", "médianes"], "code": ["median"],
     "definition": "La valeur du milieu quand on range les valeurs dans l'ordre : la moitié est en dessous, la moitié au-dessus.",
     "utilite": "Donner une valeur « typique » quand il y a des cas extrêmes : la durée habituelle d'une livraison même si un camion est resté bloqué 1 h 30. Elle sert aussi à remplir des cases vides sans se faire tirer par les extrêmes.",
     "exemple": f"Durées rangées : {d}\nLa 4e valeur sur 7 est au milieu : médiane = {med} minutes.\nLa moyenne, elle, vaut {r(moy)} à cause du 95.",
     "confondre": [["moyenne", "Quand moyenne et médiane sont très différentes, il y a des valeurs extrêmes d'un côté."]],
     "voir": [123]},
    {"id": "ecart_type", "terme": "Écart-type et variance", "theme": "Statistiques",
     "variantes": ["écart-type", "écart type", "variance", "dispersion"], "code": ["std", "var"],
     "definition": "La variance est la moyenne des écarts à la moyenne mis au carré ; l'écart-type est sa racine. Il dit de combien les valeurs s'éloignent de la moyenne, en général.",
     "utilite": "Deux villes peuvent avoir le même retard moyen, l'une très régulière, l'autre imprévisible. L'écart-type le dit. Il sert aussi à normaliser les colonnes et à juger si une note de validation croisée est stable.",
     "exemple": f"Valeurs : {e}, moyenne {r(m_e, 0)}.\nÉcarts : −4, −2, 0, 2, 4 ; au carré : 16, 4, 0, 4, 16.\nVariance = 40 / 5 = {r(var_e, 0)} ; écart-type = √{r(var_e, 0)} ≈ {r(et_e, 2)}.",
     "confondre": [["normalisation", "StandardScaler divise par l'écart-type pour mettre les colonnes à la même échelle."], ["mse", "La MSE a la même formule, mais avec les écarts aux prévisions au lieu des écarts à la moyenne."]],
     "voir": [123, 217]},
    {"id": "quartiles", "terme": "Quartiles et boîte à moustaches", "theme": "Statistiques",
     "variantes": ["quartile", "quartiles", "quantile", "quantiles", "percentile", "boîte à moustaches"], "code": ["quantile", "boxplot", "describe"],
     "definition": "Les trois valeurs qui coupent les données rangées en quatre parts égales : Q1 (25 %), la médiane (50 %) et Q3 (75 %). La boîte à moustaches les dessine.",
     "utilite": "Dire « 75 % des livraisons durent moins de 16 minutes » est plus utile qu'une moyenne pour fixer un engagement client. L'écart Q3 − Q1 sert aussi à repérer les valeurs bizarres.",
     "exemple": f"Durées : {d}\nQ1 = {r(q1, 0)}, médiane = {r(q2, 0)}, Q3 = {r(q3)}.\nÉcart interquartile : {r(q3)} − {r(q1, 0)} = {r(eiq)}.",
     "confondre": [["valeur_aberrante", f"La règle habituelle : au-delà de Q3 + 1,5 × {r(eiq)} = {r(borne, 2)}, une valeur est suspecte."]],
     "voir": [123]},
    {"id": "valeur_aberrante", "terme": "Valeur aberrante", "theme": "Statistiques",
     "variantes": ["valeur aberrante", "valeurs aberrantes", "valeur bizarre", "valeurs bizarres", "valeurs extrêmes", "valeur extrême"], "code": [],
     "definition": "Une valeur très éloignée des autres : une erreur de saisie, ou un vrai cas exceptionnel.",
     "utilite": "Il faut la repérer avant de calculer : une seule livraison de 95 minutes tire la moyenne vers le haut. Ensuite on décide : corriger une erreur, ou garder un vrai incident qu'il faut justement étudier.",
     "exemple": f"Durées : {d}\nQ3 + 1,5 × (Q3 − Q1) = {r(q3)} + 1,5 × {r(eiq)} = {r(borne, 2)}.\n95 > {r(borne, 2)} : la livraison de 95 minutes est suspecte.",
     "confondre": [["anomalie", "Le score d'anomalie (LOF) fait le même travail sur plusieurs colonnes à la fois."], ["mediane", "La médiane résiste aux valeurs aberrantes, la moyenne non."]],
     "voir": [123, 251]},
    {"id": "correlation", "terme": "Corrélation", "theme": "Statistiques",
     "variantes": ["corrélation", "corrélations", "corrélé", "corrélées"], "code": ["corr"],
     "definition": "Un nombre entre −1 et 1 qui dit si deux colonnes montent ensemble (proche de 1), l'une monte quand l'autre descend (proche de −1), ou n'ont pas de lien en ligne droite (proche de 0).",
     "utilite": "Repérer vite les informations liées : la distance et la durée d'une livraison, l'âge d'un camion et ses pannes. Attention : deux choses corrélées ne veulent pas dire que l'une cause l'autre.",
     "exemple": f"Distances : {dist} km ; durées : {duree} min.\nCorrélation ≈ {r(corr, 3)} : presque une ligne droite.",
     "confondre": [["r2", "Pour une régression avec une seule colonne, le R² est le carré de la corrélation."]],
     "voir": [123]},
    {"id": "r2", "terme": "R² (coefficient de détermination)", "theme": "Statistiques",
     "variantes": ["R²", "R2", "coefficient de détermination"], "sensible": ["R²", "R2"], "code": ["r2_score", "score"],
     "definition": "La part des variations de ce qu'on prédit que le modèle explique. 1 = parfait ; 0 = pas mieux que de toujours prédire la moyenne ; négatif = pire que ça.",
     "utilite": "Comparer des modèles de régression sur une échelle simple. Il ne dit pas de combien on se trompe en minutes : pour ça, on lit la RMSE ou la MAE.",
     "exemple": f"Vraies durées : {vrai} ; prévues : {prevu}.\nErreurs au carré du modèle : {sce}. Écarts au carré à la moyenne ({r(mv, 0)}) : {sct}.\nR² = 1 − {sce} / {sct} ≈ {r(R2, 2)}.",
     "confondre": [["rmse", "La RMSE dit de combien on se trompe, dans l'unité ; le R² dit quelle part on explique, sans unité."]],
     "voir": [219]},
    {"id": "probabilite", "terme": "Probabilité", "theme": "Statistiques",
     "variantes": ["probabilité", "probabilités"], "code": ["predict_proba"],
     "definition": "Un nombre entre 0 et 1 (ou 0 et 100 %) qui dit à quel point un événement est attendu.",
     "utilite": "Un bon modèle de classement ne dit pas juste « retard » ou « pas retard » : il donne une probabilité, que l'on compare ensuite à un seuil selon le coût d'une erreur.",
     "exemple": f"Chaque livraison a {r(p_ret * 100, 0)} % de risque d'être en retard, indépendamment des autres.\nAucun retard sur {n_liv} livraisons : 0,9 × 0,9 × 0,9 ≈ {r(p_aucun, 3)}, soit {r(p_aucun * 100)} %.",
     "confondre": [["seuil", "La probabilité vient du modèle ; le seuil est un choix métier qui la transforme en décision."]],
     "voir": [212, 215, 281]},
    {"id": "monte_carlo", "terme": "Simulation (Monte Carlo)", "theme": "Statistiques",
     "variantes": ["Monter Carlo", "Monte-Carlo", "simulation", "simuler"], "sensible": ["Monter Carlo", "Monte-Carlo"], "code": [],
     "definition": "Remplacer un calcul difficile par des milliers de tirages au hasard, puis compter ce qui arrive.",
     "utilite": "Estimer un risque quand la formule est trop compliquée : la probabilité qu'une tournée de 12 arrêts dépasse 8 heures, en tirant au hasard la durée de chaque arrêt.",
     "exemple": f"Deux arrêts durent chacun entre 0 et 1 heure, au hasard. Quelle chance que le total dépasse 1 h 30 ?\nSur {N:_} tirages, {dedans:_} dépassent : ≈ {r(p_mc, 3)}.\nLa valeur exacte est 0,125.".replace("_", " "),
     "confondre": [["probabilite", "La simulation estime une probabilité ; plus on tire, plus l'estimation est précise."]],
     "voir": [282]},
]
