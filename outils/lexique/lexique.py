"""Pour régénérer lecons/lexique.json : python3 outils/lexique/lexique.py
Le lexique de l'appli : une fiche par notion (définition, à quoi ça sert, exemple chiffré, à ne pas confondre, où la voir).
Les exemples chiffrés sont calculés ici, et les leçons où voir chaque notion sont trouvées dans les fichiers des leçons."""
import json, math, pathlib, re

ICI = pathlib.Path(__file__).resolve().parents[2]   # le dossier de l'appli


def r(x, n=1):
    return f"{round(x, n):.{n}f}".replace(".", ",")


# ---------- les exemples chiffrés, calculés ----------
vrai, prevu = [100, 120, 90], [110, 115, 90]
err = [p - v for p, v in zip(prevu, vrai)]
MSE = sum(e * e for e in err) / len(err)
RMSE = math.sqrt(MSE)
MAE = sum(abs(e) for e in err) / len(err)
assert round(RMSE, 1) == 6.5 and MAE == 5 and round(MSE, 1) == 41.7

n_train, batch, epochs = 576, 32, 50
corrections = math.ceil(n_train / batch)
assert corrections == 18

w, pente = 0.0, 2 * (0 - 3)
w_petit, w_grand = w - 0.1 * pente, w - 1.1 * pente
assert round(w_petit, 1) == 0.6 and round(w_grand, 1) == 6.6

sorties, masque, taux_d = [0.8, 0.2, 0.5, 0.9], [1, 0, 1, 0], 0.5
apres = [s * m / (1 - taux_d) for s, m in zip(sorties, masque)]
assert apres == [1.6, 0.0, 1.0, 0.0]

moy, ecart, x = 120, 30, 150
z = (x - moy) / ecart
assert z == 1

plis = [0.77, 0.72, 0.75]
moy_plis = sum(plis) / 3
assert round(moy_plis, 2) == 0.75

vn, fp, fn, vp = 105, 20, 33, 34          # la matrice de la leçon 524
prec, rap = vp / (vp + fp), vp / (vp + fn)
F1 = 2 * prec * rap / (prec + rap)
justesse = (vp + vn) / (vp + vn + fp + fn)

FICHES = [
    {"id": "mse", "terme": "MSE (erreur quadratique moyenne)", "theme": "Statistiques",
     "variantes": ["MSE", "erreur quadratique moyenne", "erreur quadratique"], "sensible": ["MSE"], "code": ["mean_squared_error"],
     "definition": "La moyenne des erreurs mises au carré. Pour chaque prévision, on calcule l'écart avec la vraie valeur, on le met au carré, puis on fait la moyenne.",
     "utilite": "C'est la perte habituelle d'un modèle qui prédit un nombre (une durée de livraison, un prix, un nombre de colis). Comme elle met les écarts au carré, elle punit très fort les grosses erreurs : le modèle apprend en priorité à ne pas se tromper lourdement.",
     "exemple": f"Trois livraisons durent vraiment {vrai[0]}, {vrai[1]} et {vrai[2]} minutes ; le modèle prévoit {prevu[0]}, {prevu[1]} et {prevu[2]}.\nÉcarts : {err[0]}, {err[1]} et {err[2]}.\nAu carré : {err[0]**2}, {err[1]**2} et {err[2]**2}.\nMSE = ({err[0]**2} + {err[1]**2} + {err[2]**2}) / 3 ≈ {r(MSE)} « minutes au carré ».",
     "confondre": [["rmse", "La RMSE est la racine de la MSE : elle revient en minutes, donc elle se lit plus facilement."], ["mae", "La MAE fait la moyenne des écarts sans les mettre au carré."]]},
    {"id": "rmse", "terme": "RMSE (racine de l'erreur quadratique moyenne)", "theme": "Statistiques",
     "variantes": ["RMSE"], "sensible": ["RMSE"], "code": ["root_mean_squared_error"],
     "definition": "La racine carrée de la MSE. Elle dit de combien le modèle se trompe en moyenne, dans l'unité de ce qu'on prédit.",
     "utilite": "Pour annoncer à quelqu'un la précision d'un modèle de prévision : « nos durées de livraison prévues sont fausses d'environ 6 minutes en moyenne ». Comme la MSE, elle pèse plus lourd quand il y a quelques très grosses erreurs.",
     "exemple": f"Trois livraisons durent vraiment {vrai[0]}, {vrai[1]} et {vrai[2]} minutes ; le modèle prévoit {prevu[0]}, {prevu[1]} et {prevu[2]}.\nÉcarts au carré : {err[0]**2}, {err[1]**2} et {err[2]**2} ; leur moyenne (la MSE) ≈ {r(MSE)}.\nRMSE = √{r(MSE)} ≈ {r(RMSE)} minutes.",
     "confondre": [["mae", f"La MAE des mêmes livraisons vaut {r(MAE, 0)} minutes. La RMSE est toujours au moins égale à la MAE ; l'écart grandit quand quelques erreurs sont très grosses."], ["mse", "La MSE est en unités au carré : elle ne se lit pas directement."]]},
    {"id": "mae", "terme": "MAE (erreur absolue moyenne)", "theme": "Statistiques",
     "variantes": ["MAE", "erreur absolue moyenne"], "sensible": ["MAE"], "code": ["mean_absolute_error"],
     "definition": "La moyenne des écarts, sans tenir compte de leur signe.",
     "utilite": "La mesure d'erreur la plus simple à expliquer : « on se trompe de 5 minutes en moyenne ». Elle est moins sensible qu'une RMSE à quelques prévisions très ratées.",
     "exemple": f"Trois livraisons durent vraiment {vrai[0]}, {vrai[1]} et {vrai[2]} minutes ; le modèle prévoit {prevu[0]}, {prevu[1]} et {prevu[2]}.\nÉcarts : {err[0]}, {err[1]} et {err[2]}.\nSans le signe : {abs(err[0])}, {abs(err[1])} et {abs(err[2])}.\nMAE = ({abs(err[0])} + {abs(err[1])} + {abs(err[2])}) / 3 = {r(MAE, 0)} minutes.",
     "confondre": [["rmse", f"La RMSE des mêmes livraisons vaut {r(RMSE)} : elle punit plus la grosse erreur de 10 minutes."]]},
    {"id": "epoch", "terme": "Epoch", "theme": "Réseaux de neurones",
     "variantes": ["epoch", "epochs", "époque", "époques"], "code": ["epochs"],
     "definition": "Un passage complet sur toutes les données d'entraînement. Avec epochs=50, le réseau voit chaque exemple 50 fois.",
     "utilite": "Régler le temps d'entraînement. Trop peu d'epochs : le réseau n'a pas fini d'apprendre. Trop : il finit par apprendre par cœur. On regarde val_loss pour savoir quand s'arrêter.",
     "exemple": f"{n_train} exemples d'entraînement, par paquets de {batch} (batch_size={batch}) :\n{n_train} / {batch} = {corrections} corrections des poids par epoch.\nAvec {epochs} epochs : {corrections} × {epochs} = {corrections * epochs} corrections en tout.",
     "confondre": [["sur_apprentissage", "Plus d'epochs n'est pas toujours mieux : au-delà d'un point, le réseau apprend par cœur."]]},
    {"id": "taux_apprentissage", "terme": "Taux d'apprentissage", "theme": "Réseaux de neurones",
     "variantes": ["taux d'apprentissage", "learning rate"], "code": ["learning_rate"],
     "definition": "La taille de chaque pas quand on corrige les poids : nouveau poids = poids − taux × pente.",
     "utilite": "C'est le réglage le plus important d'un réseau. Trop petit, l'entraînement n'avance pas ; trop grand, les poids sautent par-dessus le bon endroit et l'erreur remonte. Avec Adam, on part en général de 0,001.",
     "exemple": f"Le poids vaut 0 et la pente vaut {r(pente, 0)}.\nAvec un taux de 0,1 : 0 − 0,1 × ({r(pente, 0)}) = {r(w_petit)}. On avance vers le minimum, situé en 3.\nAvec un taux de 1,1 : 0 − 1,1 × ({r(pente, 0)}) = {r(w_grand)}. On saute bien au-delà de 3.",
     "confondre": [["epoch", "Le taux règle la taille de chaque pas ; les epochs règlent combien de fois on parcourt les données."]]},
    {"id": "sur_apprentissage", "terme": "Sur-apprentissage", "theme": "Machine learning",
     "variantes": ["sur-apprentissage", "surapprentissage", "par cœur", "overfitting"],
     "definition": "Le modèle retient les exemples d'entraînement, bruit compris, au lieu d'apprendre la règle. Il est excellent sur les données qu'il a vues et mauvais sur les nouvelles.",
     "utilite": "Le repérer évite de mettre en service un modèle qui semblait parfait mais qui se trompe sur les vraies données. On le voit quand la perte d'entraînement baisse alors que la perte de validation remonte.",
     "exemple": "Dans la leçon 520, avec seulement 150 patientes :\nla perte d'entraînement descend jusqu'à environ 0,03,\nmais val_loss est au plus bas vers l'epoch 10, puis remonte jusqu'à environ 1,5.",
     "confondre": [["dropout", "Dropout est un des remèdes."], ["validation_croisee", "La validation (croisée ou non) est ce qui permet de le détecter."]]},
    {"id": "dropout", "terme": "Dropout", "theme": "Réseaux de neurones",
     "variantes": ["Dropout"], "sensible": ["Dropout"], "code": ["Dropout"],
     "definition": "Pendant l'entraînement, éteindre au hasard une part des neurones à chaque correction. À la prévision, tous les neurones travaillent.",
     "utilite": "Freiner le par-cœur : aucun neurone ne peut compter sur un autre en particulier, donc le réseau apprend des règles plus solides. On prend en général un taux entre 0,2 et 0,5.",
     "exemple": f"Quatre neurones sortent {' ; '.join(r(s) for s in sorties)}. Avec Dropout(0.5), le hasard éteint le 2e et le 4e.\nKeras multiplie ceux qui restent par 1 / (1 − 0,5) = 2, pour garder la même taille moyenne :\n{' ; '.join(r(a) for a in apres)}.",
     "confondre": [["sur_apprentissage", "Dropout ne sert que s'il y a du par-cœur à freiner ; trop fort, il empêche d'apprendre."]]},
    {"id": "normalisation", "terme": "Normalisation (StandardScaler)", "theme": "Machine learning",
     "variantes": ["normalisation", "normaliser", "normalise", "normalisé", "normalisée", "normalisées", "normalisés", "StandardScaler"], "sensible": ["StandardScaler"], "code": ["StandardScaler", "MinMaxScaler"],
     "definition": "Ramener chaque colonne à une même échelle. StandardScaler retire la moyenne et divise par l'écart-type : chaque colonne a alors une moyenne de 0 et un écart-type de 1.",
     "utilite": "Sans elle, une colonne qui vaut autour de 120 écrase une colonne qui vaut moins de 1, et un réseau apprend mal. On apprend la moyenne et l'écart-type sur l'entraînement seulement, puis on applique les mêmes nombres au test et aux nouvelles données.",
     "exemple": f"Une colonne a pour moyenne {moy} et pour écart-type {ecart} sur l'entraînement. Une valeur de {x} devient ({x} − {moy}) / {ecart} = {r(z, 0)}.\nDans la leçon 513, la même architecture passe d'environ 63 % à 72 % de bonnes réponses grâce à elle.",
     "confondre": [["validation_croisee", "Dans une validation croisée, chaque pli apprend sa propre normalisation sur son entraînement."]]},
    {"id": "validation_croisee", "terme": "Validation croisée (k-fold)", "theme": "Machine learning",
     "variantes": ["validation croisée", "k-fold", "KFold"], "sensible": ["KFold"], "code": ["KFold", "cross_val_score", "StratifiedKFold"],
     "definition": "Couper les données en k plis, puis entraîner k modèles : chacun apprend sur k − 1 plis et se fait noter sur le pli restant. On garde la moyenne des k notes.",
     "utilite": "Avoir une note fiable, qui ne dépend pas de la chance d'un seul découpage. Indispensable pour comparer deux réglages quand on a peu de données.",
     "exemple": f"Dans la leçon 517, 3 plis donnent environ {' ; '.join(r(p, 2) for p in plis)}.\nMoyenne : ({' + '.join(r(p, 2) for p in plis)}) / 3 ≈ {r(moy_plis, 2)}.\nUn seul découpage aurait pu donner 0,72 ou 0,77.",
     "confondre": [["sur_apprentissage", "Elle ne corrige pas le par-cœur : elle le rend visible."]]},
    {"id": "f1", "terme": "Score F1", "theme": "Machine learning",
     "variantes": ["F1", "score F1"], "sensible": ["F1"], "code": ["f1_score"],
     "definition": "Un résumé de la précision (parmi les alertes, combien sont justes) et du rappel (parmi les vrais cas, combien on en trouve). Il est haut seulement si les deux sont hauts.",
     "utilite": "Juger un modèle quand la classe qui compte est rare : colis en retard, avaries, malades. Une bonne précision globale peut cacher un modèle qui rate presque tous ces cas.",
     "exemple": f"Dans la leçon 524 : {vp} diabétiques trouvées, {fn} ratées, {fp} fausses alertes.\nPrécision = {vp} / ({vp} + {fp}) ≈ {r(prec, 2)} ; rappel = {vp} / ({vp} + {fn}) ≈ {r(rap, 2)}.\nF1 = 2 × {r(prec, 2)} × {r(rap, 2)} / ({r(prec, 2)} + {r(rap, 2)}) ≈ {r(F1, 2)}, alors que {r(justesse * 100, 0)} % des réponses sont justes.",
     "confondre": [["validation_croisee", "Le F1 est une note ; la validation croisée est une façon fiable de calculer une note."]]},
]


import fiches_python, fiches_stats, fiches_ml, fiches_nn, fiches_data, fiches_docker, fiches_git, fiches_ia
FICHES += fiches_python.FICHES + fiches_stats.FICHES + fiches_ml.FICHES + fiches_nn.FICHES + fiches_data.FICHES + fiches_docker.FICHES + fiches_git.FICHES + fiches_ia.FICHES

# des mots qui, dans une appli de logistique ou en français courant, ont d'abord un autre sens : jamais soulignés
TROP_COURANTS = {"poids", "réglage", "réglages", "logistique", "transfert", "attention", "série", "couche", "couches", "centres", "paquet", "paquets",
                 "patience", "élan", "sans y", "importance", "erreur", "erreurs", "type", "types", "filtres",
                 "action", "actions", "transformation", "transformations", "voyager", "classer", "requête", "requêtes",
                 "paresseux", "pente", "densité", "date", "dates", "filtre"}
# des mots du code trop généraux pour ouvrir une fiche
CODE_GENERAL = {"in", "AS", "ON", "F", "mode", "write", "score", "show", "filter", "select", "X", "y", "col", "when", "cast", "sql", "info", "fit"}


def ou_la_voir(f, parcours):
    """Les leçons dont le titre ou « Tu vas apprendre » nomme la notion, dans l'ordre du parcours."""
    motifs = [re.compile(r"(?<![\w])" + re.escape(v) + r"(?![\w])", 0 if v in f.get("sensible", []) else re.I) for v in f["variantes"] + f.get("code", [])]
    if f.get("voir"):
        par_id = {e["id"]: e for e in parcours}
        return [{"id": i, "titre": json.loads((ICI / "lecons" / f"lecon_{i:02d}.json").read_text(encoding="utf-8"))["titre"], "module": par_id[i]["module"]} for i in f["voir"]][:6]
    trouve = []
    for e in parcours:
        p = ICI / "lecons" / f"lecon_{e['id']:02d}.json"
        if not p.exists():
            continue
        L = json.loads(p.read_text(encoding="utf-8"))
        texte = " ".join(str(L.get(k, "")) for k in ("titre", "nouveau"))
        if any(m.search(texte) for m in motifs):
            trouve.append({"id": e["id"], "titre": L["titre"], "module": e["module"]})
    return trouve[:6]


if __name__ == "__main__":
    parcours = json.loads((ICI / "lecons" / "parcours.json").read_text(encoding="utf-8"))
    ids = [f["id"] for f in FICHES]
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    ids = set(ids)
    vus_txt, vus_code = {}, {}
    for f in FICHES:
        if not f.get("seulement"):          # une notion propre à un langage (Docker) garde ses mots : ils ne sont soulignés que là
            f["variantes"] = [v for v in f["variantes"] if v not in TROP_COURANTS]
        f["sensible"] = [v for v in f.get("sensible", []) if v in f["variantes"]]
        assert f["variantes"], f["id"]
        for v in f["variantes"]:
            k = (f.get("seulement", ""), v if v in f["sensible"] else v.lower())   # merge : la jointure de pandas, et la fusion dans Git
            assert vus_txt.get(k, f["id"]) == f["id"], (v, f["id"], vus_txt.get(k))
            vus_txt[k] = f["id"]
        garde = []
        for c in f.get("code", []):
            cle = (f.get("seulement", ""), c)      # un mot de code peut avoir une fiche par langage (merge : pandas, et Git)
            if c in CODE_GENERAL or cle in vus_code:
                continue
            vus_code[cle] = f["id"]; garde.append(c)
        f["code"] = garde
    for f in FICHES:
        for c in f.get("confondre", []):
            assert c[0] in ids, (f["id"], c[0])
        f["lecons"] = ou_la_voir(f, parcours)
        assert f["lecons"], (f["id"], "aucune leçon")
        f.pop("voir", None)
    (ICI / "lecons" / "lexique.json").write_text(json.dumps(FICHES, ensure_ascii=False, indent=2), encoding="utf-8")
    for f in FICHES:
        print(f["id"], "→", [l["id"] for l in f["lecons"]])
