"""Suit ce que scikit-learn reçoit et renvoie, pour dessiner le modèle à chaque étape.

On entoure quelques fonctions (train_test_split, fit, predict...) : elles font
exactement la même chose qu'avant, mais on note au passage leurs données."""
import functools
import json
import math
import sys

courant = None
_dedans = 0          # > 0 quand scikit-learn s'appelle lui-même : on ne note rien


class Journal:
    def __init__(self):
        self.split = self.fit = self.predict = self.erreur = None
        self.mesures = set()
        self.perm = None
        self.roc = None          # courbe ROC : (taux de faux positifs, rappel, seuils)
        self.melange = False     # vrai pour EM et MCEM, écrits à la main
        self.groupes = False     # vrai si le code cherche des groupes, sans réponse connue
        self.moyens = None       # centres de K-means, pour les comparer à ceux de K-medoids
        self.vus = []            # les lignes sur lesquelles on a demandé des prédictions
        self.predit_avant = None # ligne d'une prédiction faite avant un nouveau fit : elle vient d'un ancien modèle
        self.scenes = []
        self.derniere = None
        self.keras = None        # le dernier entraînement Keras : le modèle et son historique
        self.keras_tous = []     # tous les entraînements du code, pour comparer leurs courbes


def _entourer(f, noter):
    @functools.wraps(f)
    def g(*a, **k):
        global _dedans
        _dedans += 1
        suivi = sys.gettrace()
        sys.settrace(None)       # pas de pas à pas à l'intérieur des bibliothèques : c'est bien plus rapide
        try:
            r = f(*a, **k)
        finally:
            _dedans -= 1
            sys.settrace(suivi)
        if courant is not None and not _dedans:
            _dedans += 1
            try:
                noter(courant, a, k, r)
            except Exception:
                pass
            finally:
                _dedans -= 1
        return r
    return g


def _arg(a, k, i, nom):
    return a[i] if len(a) > i else k[nom]


_fait = set()


def installer(code):
    """Entoure scikit-learn, et XGBoost seulement si le code s'en sert."""
    if "sklearn" not in _fait:
        _installer_sklearn()
        _fait.add("sklearn")
    if "xgboost" in code and "xgboost" not in _fait:
        try:
            import xgboost
        except Exception:
            return           # le code de l'élève affichera lui-même l'erreur
        _suivre_modeles([xgboost.XGBClassifier])
        _fait.add("xgboost")
    if "umap" in code and "umap" not in _fait:
        try:
            import umap
        except Exception:
            return
        _suivre_cartes([umap.UMAP])
        _fait.add("umap")
    if "kmedoids" in code and "kmedoids" not in _fait:
        try:
            import kmedoids
        except Exception:
            return
        _suivre_groupes([kmedoids.KMedoids])
        _fait.add("kmedoids")
    if "keras" in code and "keras" not in _fait:
        try:
            _installer_keras()
        except Exception:
            return
        _fait.add("keras")
    if "shap" in code and "shap" not in _fait:
        try:
            import shap      # chargé ici : c'est beaucoup plus lent pendant le pas à pas
        except Exception:
            return
        _fait.add("shap")


def _installer_keras():
    """Entoure fit et evaluate de Keras : on garde le modèle, l'historique et le score de test."""
    import keras
    fit, evaluate = keras.Model.fit, keras.Model.evaluate

    def fit_calme(self, *a, **k):
        k.setdefault("verbose", 0)        # pas de barres de progression dans la sortie écran
        return fit(self, *a, **k)

    def evaluate_calme(self, *a, **k):
        k.setdefault("verbose", 0)
        return evaluate(self, *a, **k)

    def note_fit(j, a, k, r):
        h = dict(getattr(r, "history", {}) or {})
        j.keras = {"modele": a[0], "hist": h, "test": None}
        if "loss" in h:
            j.keras_tous.append({"nom": _etiquette(a[0]), "loss": [round(float(x), 4) for x in h["loss"]],
                                 **({"val_loss": [round(float(x), 4) for x in h["val_loss"]]} if "val_loss" in h else {})})

    def note_eval(j, a, k, r):
        if j.keras is not None:
            j.keras["test"] = r

    predict = keras.Model.predict

    def predict_calme(self, *a, **k):
        k.setdefault("verbose", 0)
        return predict(self, *a, **k)

    keras.Model.fit = _entourer(fit_calme, note_fit)
    keras.Model.evaluate = _entourer(evaluate_calme, note_eval)
    keras.Model.predict = _entourer(predict_calme, lambda j, a, k, r: None)


def _etiquette(m):
    """Un nom court pour un entraînement : l'optimiseur, son taux, et ce qui freine le par-cœur."""
    o = getattr(m, "optimizer", None)
    nom = type(o).__name__ if o is not None else "?"
    try:
        lr = float(o.learning_rate)
        nom += f" {lr:g}"
    except Exception:
        pass
    try:
        if getattr(o, "momentum", 0):
            nom += f" momentum {float(o.momentum):g}"
    except Exception:
        pass
    plus = []
    for c in m.layers:
        if type(c).__name__ == "Dropout":
            plus.append(f"dropout {c.rate:g}")
        if getattr(c, "kernel_regularizer", None) is not None:
            plus.append("L2")
    tailles = [str(c.units) for c in m.layers if getattr(c, "units", None)]
    return " · ".join([nom, "-".join(tailles)] + sorted(set(plus)))


def _modele_keras(esp):
    for v in esp.values():
        if type(v).__module__.startswith("keras") and hasattr(v, "layers") and hasattr(v, "compile"):
            return v
    return None


def _keras(j, esp):
    """L'architecture du réseau Keras, et ses courbes d'apprentissage s'il a été entraîné."""
    m = j.keras["modele"] if j.keras else _modele_keras(esp)
    if m is None:
        return None
    couches = []
    for c in m.layers:
        act = getattr(c, "activation", None)
        try:
            n = int(c.count_params())
        except Exception:
            n = None
        e = {"nom": type(c).__name__, "unites": getattr(c, "units", None),
             "activation": getattr(act, "__name__", None) if act is not None else None,
             "taux": getattr(c, "rate", None), "params": n}
        if getattr(c, "filters", None):
            e["filtres"], e["noyau"] = int(c.filters), list(getattr(c, "kernel_size", []) or [])
        if getattr(c, "pool_size", None):
            e["pool"] = list(c.pool_size)
        try:
            e["forme"] = [int(x) for x in c.output.shape[1:]]
        except Exception:
            pass
        couches.append(e)
    try:
        forme = [int(x) for x in m.inputs[0].shape[1:]]
        entrees = forme[-1] if len(forme) == 1 else None
    except Exception:
        forme, entrees = [], None
    s = {"type": "keras", "modele": "Keras", "couches": couches, "entrees": entrees, "forme": forme}
    try:
        s["perte"] = m.loss if isinstance(m.loss, str) else getattr(m.loss, "name", None) or type(m.loss).__name__
    except Exception:
        pass
    if j.keras:
        h = j.keras["hist"]
        n = len(h.get("loss", []))
        garde = list(range(n)) if n <= 200 else sorted({round(i * (n - 1) / 199) for i in range(200)})
        s["hist"] = {k: [round(float(v[i]), 4) for i in garde] for k, v in h.items() if len(v) == n}
        s["epochs"] = [i + 1 for i in garde]
        if "loss" in h:
            s["etapes"] = [{"t": f"epoch {i + 1}", "train": round(float(h["loss"][i]), 4),
                            **({"test": round(float(h["val_loss"][i]), 4)} if "val_loss" in h else {})} for i in garde]
        if "val_loss" in h and h["val_loss"]:
            v = [float(x) for x in h["val_loss"]]
            s["meilleure"] = {"epoch": v.index(min(v)) + 1, "val_loss": round(min(v), 4)}
        if len(j.keras_tous) > 1:
            s["tous"] = [{**e, "loss": e["loss"][:300], **({"val_loss": e["val_loss"][:300]} if "val_loss" in e else {})} for e in j.keras_tous[-8:]]
        t = j.keras.get("test")
        if t is not None:
            s["test"] = [round(float(x), 4) for x in (t if isinstance(t, (list, tuple)) else [t])]
    return s


def _note_split(j, a, k, r):
    if len(a) >= 2:
        j.split = {"Xa": r[0], "Xt": r[1], "ya": r[2], "yt": r[3], "graine": k.get("random_state")}
        j.fit = j.predict = j.erreur = None


def _ligne_eleve():
    """La ligne du code de l'élève en cours d'exécution."""
    f = sys._getframe()
    while f is not None and f.f_code.co_filename != "<lecon>":
        f = f.f_back
    return f.f_lineno if f is not None else None


def _note_fit(j, a, k, r):
    if j.predict is not None:     # on réentraîne après avoir prédit : ces prédictions viennent de l'ancien modèle
        j.predit_avant = {"predict": j.predict.get("ligne"), "fit": _ligne_eleve()}
    j.fit = {"modele": a[0], "X": _arg(a, k, 1, "X"), "y": _arg(a, k, 2, "y")}
    j.predict = j.erreur = None


def _note_predict(j, a, k, r):
    j.predict = {"X": _arg(a, k, 1, "X"), "r": r, "ligne": _ligne_eleve()}
    j.vus.append(index(j.predict["X"]))
    j.predit_avant = None


def _note_proba(j, a, k, r):
    _note_predict(j, a, k, (r[:, 1] > 0.5).astype(int))


def _note_score(j, a, k, r):
    _note_predict(j, a, k, a[0].predict(_arg(a, k, 1, "X")))
    j.erreur = {"nom": "score", "v": float(r)}


def _note_mesure(nom):
    def noter(j, a, k, r):
        j.mesures.add(nom)
        if j.predict is not None and nom not in ("mean_absolute_error", "mean_squared_error", "r2_score"):
            p = _arg(a, k, 1, "y_pred")
            if len(p) == len(j.predict["X"]):
                j.predict = {**j.predict, "r": p}      # les vraies réponses du modèle, seuil compris
        if getattr(r, "ndim", 0) == 0:
            j.erreur = {"nom": nom, "v": float(r)}
    return noter


def _suivre_modeles(classes):
    for c in classes:
        for nom, f in (("fit", _note_fit), ("predict", _note_predict), ("predict_proba", _note_proba), ("score", _note_score)):
            setattr(c, nom, _entourer(getattr(c, nom), f))


def _note_groupes(j, a, k, r):
    if type(a[0]).__name__ == "KMeans":
        j.moyens = [[round(float(v), 3) for v in c] for c in a[0].cluster_centers_]
    j.fit = {"modele": a[0], "X": _arg(a, k, 1, "X")}
    j.groupes, j.erreur = True, None


def _suivre_groupes(classes):
    for c in classes:
        for nom in ("fit", "fit_predict"):
            setattr(c, nom, _entourer(getattr(c, nom), _note_groupes))


def _note_carte(j, a, k, r):
    _note_groupes(j, a, k, r)
    if hasattr(r, "shape"):
        j.fit["carte"] = r


def _suivre_cartes(classes):
    for c in classes:
        for nom in ("fit", "fit_transform"):
            setattr(c, nom, _entourer(getattr(c, nom), _note_carte))


def _installer_sklearn():
    import sklearn.decomposition as de
    import sklearn.manifold as mf
    import sklearn.neighbors as ne
    import sklearn.neural_network as nn
    import sklearn.cluster as cl
    import sklearn.discriminant_analysis as da
    import sklearn.linear_model as lm
    import sklearn.metrics as me
    import sklearn.ensemble as en
    import sklearn.inspection as ins
    import sklearn.model_selection as ms
    import sklearn.pipeline as pi
    import sklearn.tree as tr

    ms.train_test_split = _entourer(ms.train_test_split, _note_split)
    def perm(j, a, k, r):
        j.perm = (colonnes(_arg(a, k, 1, "X")), [float(v) for v in r.importances_mean])
    ins.permutation_importance = _entourer(ins.permutation_importance, perm)
    ms.cross_val_score = _entourer(ms.cross_val_score, lambda j, a, k, r: j.mesures.add("cross_val_score"))
    def roc(j, a, k, r):
        j.mesures.add("roc_curve")
        j.roc = r
    me.roc_curve = _entourer(me.roc_curve, roc)
    lm.LinearRegression.fit = _entourer(lm.LinearRegression.fit, _note_fit)
    lm.LinearRegression.predict = _entourer(lm.LinearRegression.predict, _note_predict)
    _suivre_modeles([lm.LogisticRegression, da.LinearDiscriminantAnalysis, da.QuadraticDiscriminantAnalysis,
                     tr.DecisionTreeClassifier, en.RandomForestClassifier, ms.GridSearchCV, nn.MLPClassifier,
                     pi.Pipeline])     # un Pipeline compte comme un seul modèle : on ne suit pas le modèle caché dedans
    for nom, f in (("fit", _note_fit), ("predict", _note_predict), ("score", _note_score)):
        setattr(tr.DecisionTreeRegressor, nom, _entourer(getattr(tr.DecisionTreeRegressor, nom), f))
    _suivre_groupes([cl.KMeans, cl.DBSCAN, cl.AffinityPropagation, ne.LocalOutlierFactor])
    _suivre_cartes([de.PCA])
    mf.trustworthiness = _entourer(mf.trustworthiness, _note_mesure("trustworthiness"))
    for nom in ("mean_absolute_error", "mean_squared_error", "r2_score", "accuracy_score", "precision_score",
                "recall_score", "f1_score", "confusion_matrix", "silhouette_score"):
        setattr(me, nom, _entourer(getattr(me, nom), _note_mesure(nom)))


def index(x):
    return list(x.index) if hasattr(x, "index") and hasattr(x, "shape") else None


def colonnes(x):
    return [str(c) for c in x.columns] if hasattr(x, "columns") else None


def _col(x):
    """La seule colonne de x, en liste de nombres, ou None."""
    import numpy as np
    a = np.asarray(x, dtype=float)
    if a.ndim == 2 and a.shape[1] != 1:
        return None
    return [float(v) for v in a.ravel()]


def _points(x, y, n=300):
    a, b = _col(x), _col(y)
    if a is None or b is None or len(a) != len(b):
        return None
    return [[round(p, 4), round(q, 4)] for p, q in zip(a, b) if math.isfinite(p) and math.isfinite(q)][:n]


def _donnees(esp):
    """Avant la séparation : cherche X (une ou deux colonnes) et une cible de même longueur."""
    import pandas as pd
    X = [v for k, v in esp.items() if isinstance(v, pd.DataFrame) and v.shape[1] in (1, 2) and not k.startswith("_")]
    y = [v for k, v in esp.items() if isinstance(v, pd.Series) and not k.startswith("_")]
    for a in reversed(X):
        for b in reversed(y):
            if len(a) == len(b) and b.name not in a.columns:
                return a, b
    return None


def scene(j, esp):
    """Décrit le dessin à cet instant. Renvoie son numéro, ou None s'il n'y a rien à dessiner."""
    global _dedans
    _dedans += 1
    try:
        if j.melange:
            s = _melange(esp)
            return _garder(j, s) if s else None
        if j.keras is not None or ("keras" in _fait and _modele_keras(esp) is not None):
            s = _keras(j, esp)
            return _garder(j, s) if s else None
        s = _explication(j, esp)
        if s:
            return _garder(j, s)
        if j.roc is not None:
            return _garder(j, _roc(j))
        if j.groupes:
            s = _groupes(j, esp)
            return _garder(j, s) if s else None
        if j.split:
            X, y = j.split["Xa"], j.split["ya"]
        elif j.fit:
            X, y = j.fit["X"], j.fit["y"]
        else:
            d = _donnees(esp)
            if not d:
                return None
            X, y = d
        nom = type(j.fit["modele"]).__name__ if j.fit else ""
        if getattr(X, "ndim", 1) == 2 and X.shape[1] == 2 and nom != "DecisionTreeRegressor":
            s = _classes(j, esp, X, y)
        else:
            s = None if nom in SIMPLES else _regression(j, esp, X, y)
        if not s and nom in SIMPLES:
            s = _scene_arbre(j)
        if not s:
            return None
        s["separe"] = bool(j.split)
        if j.erreur:
            s["erreur"] = j.erreur
        return _garder(j, s)
    except Exception:
        return None
    finally:
        _dedans -= 1


def _garder(j, s):
    """Ajoute le dessin s'il a changé, et renvoie son numéro."""
    t = json.dumps(s, sort_keys=True)
    if t != j.derniere:
        j.derniere = t
        j.scenes.append(s)
    return len(j.scenes) - 1


def _melange(esp):
    """EM : une liste x, deux centres m1 et m2, un écart s, et r (ou poids) : la part qui revient au premier groupe."""
    import numpy as np
    x = esp.get("x")
    if not hasattr(x, "shape") or x.ndim != 1 or len(x) < 10:
        return None
    s = {"type": "melange", "x": [round(float(v), 2) for v in x[:500]]}
    if all(isinstance(esp.get(n), (int, float)) and math.isfinite(esp[n]) for n in ("m1", "m2", "s")) and math.isfinite(esp.get("p", 0.5)):
        s.update(m1=round(float(esp["m1"]), 3), m2=round(float(esp["m2"]), 3), s=float(esp["s"]), p=round(float(esp.get("p", 0.5)), 3))
        for n in ("poids", "r"):
            v = esp.get(n)
            if hasattr(v, "shape") and v.shape == x.shape:
                s["r"] = [round(float(q), 2) for q in np.nan_to_num(v[:500], nan=0.5)]
                break
    return s


def _explication(j, esp):
    """Importance des variables (barres) ou valeurs SHAP : toutes les lignes (essaim) ou une seule (cascade)."""
    import numpy as np
    ex = [v for v in esp.values() if type(v).__name__ == "Explanation"]
    une = [v for v in ex if np.ndim(v.values) == 1]
    if une:
        v = une[-1]
        b, c = float(np.ravel(v.base_values)[0]), [float(x) for x in v.values]
        o = sorted(range(len(c)), key=lambda i: -abs(c[i]))[:10]
        return {"type": "cascade", "base": round(b, 4), "total": round(b + sum(c), 4),
                "lignes": [{"nom": str(v.feature_names[i]), "val": f"{float(v.data[i]):g}", "v": round(c[i], 4)} for i in o]}
    toutes = [v for v in ex if np.ndim(v.values) == 2]
    if toutes:
        v = toutes[-1]
        m = np.abs(v.values).mean(0)
        r = []
        for i in np.argsort(-m)[:10]:
            d = np.asarray(v.data[:, i], dtype=float)
            e = (d.max() - d.min()) or 1
            r.append({"nom": str(v.feature_names[i]), "m": round(float(m[i]), 3),
                      "pts": [[round(float(a), 3), round(float((b - d.min()) / e), 2)] for a, b in zip(v.values[:200, i], d)]})
        return {"type": "essaim", "lignes": r}
    if j.perm:
        o = sorted(zip(*j.perm), key=lambda q: -q[1])
        return {"type": "barres", "titre": "Baisse du score quand on mélange la colonne", "lignes": [{"nom": n, "v": round(v, 4)} for n, v in o]}
    return None


def _roc(j):
    """Courbe ROC : pour chaque seuil, la part des vrais 1 trouvés et la part des 0 pris à tort pour des 1."""
    import numpy as np
    fpr, tpr, seuils = (np.asarray(v, dtype=float) for v in j.roc)
    garde = np.unique(np.linspace(0, len(fpr) - 1, min(len(fpr), 120)).round().astype(int))
    seuils = np.where(np.isfinite(seuils), seuils, 1.0)
    return {"type": "roc", "fpr": [round(float(v), 4) for v in fpr[garde]], "tpr": [round(float(v), 4) for v in tpr[garde]],
            "seuils": [round(float(v), 4) for v in np.clip(seuils[garde], 0, 1)], "auc": round(float(((fpr[1:] - fpr[:-1]) * (tpr[1:] + tpr[:-1]) / 2).sum()), 4)}


def _groupes(j, esp):
    """Un nuage de points sans réponse connue, puis les groupes que le modèle a trouvés."""
    import numpy as np
    import pandas as pd
    if j.fit:
        X = j.fit["X"]
    else:
        c = [v for v in esp.values() if isinstance(v, pd.DataFrame) and v.shape[1] == 2]
        if not c:
            return None
        X = c[-1]
    P = np.asarray(X, dtype=float)
    if j.fit and type(j.fit["modele"]).__name__ in ("PCA", "UMAP"):
        return _carte(j, esp, P)
    if P.ndim != 2 or P.shape[1] != 2:
        return None
    if not colonnes(X):          # X.values a perdu les noms : on les reprend dans le tableau d'origine
        X = next((v for v in esp.values() if isinstance(v, pd.DataFrame) and v.shape == P.shape), X)
    n = colonnes(X) or ["x1", "x2"]
    s = {"type": "groupes", "x": n[0], "y": n[1], "pts": [[round(float(a), 2), round(float(b), 2)] for a, b in P[:500]]}
    if j.fit:
        m = j.fit["modele"]
        if type(m).__name__ == "LocalOutlierFactor":
            s.update(_anormal(j, m, X))
            return s
        if "etapes" not in j.fit:
            try:
                j.fit["etapes"] = _rejeu_groupes(m, P)
            except Exception:
                j.fit["etapes"] = []
            j.fit["etapes"].append(_etat("résultat", m, P))
        s["modele"], s["etapes"] = type(m).__name__, j.fit["etapes"]
        if s["modele"] == "KMedoids" and j.moyens:
            s["moyens"] = j.moyens
        if s["modele"] == "DBSCAN":
            s["eps"] = float(m.eps)
    if j.erreur:
        s["erreur"] = j.erreur
    return s


def _anormal(j, m, X):
    """LOF : le score de chaque point, et les voisins des plus bizarres (plus deux points ordinaires)."""
    import numpy as np
    if "lof" not in j.fit:
        n = -m.negative_outlier_factor_
        o = [int(i) for i in np.argsort(-n)]
        v = m.kneighbors(return_distance=False)
        choix = [(i, f"n° {k + 1} des plus bizarres") for k, i in enumerate(o[:10])] + [(o[len(o) // 2], "un point ordinaire"), (o[-1], "le point le plus banal")]
        j.fit["lof"] = {"type": "anormal", "scores": [round(float(q), 2) for q in n], "seuil": round(float(-m.offset_), 2),
                        "cas": [{"i": i, "v": [int(q) for q in v[i]], "t": t} for i, t in choix]}
    return j.fit["lof"]


def _carte(j, esp, P):
    """ACP et UMAP : beaucoup de colonnes ramenées à une carte en deux dimensions."""
    import numpy as np
    import pandas as pd
    m, C = j.fit["modele"], j.fit.get("carte")
    if C is None or C.ndim != 2 or C.shape[1] < 2:
        return None
    if "dessin" not in j.fit:
        tab = [v for v in esp.values() if isinstance(v, pd.DataFrame) and len(v) == len(P)]
        noms = next((colonnes(v) for v in tab if v.shape[1] == P.shape[1]), [f"colonne {i + 1}" for i in range(P.shape[1])])
        s = {"type": "carte", "modele": type(m).__name__, "dim": P.shape[1]}
        for v in tab:
            for c in v.columns:
                if v[c].dtype == object and 2 <= v[c].nunique() <= 8:
                    u = sorted(v[c].unique())
                    s["coul"], s["noms"], s["champ"] = [u.index(q) for q in v[c]], [str(q) for q in u], str(c)
        arr = lambda q: [[round(float(a), 3), round(float(b), 3)] for a, b in np.asarray(q)[:500, :2]]
        if s["modele"] == "PCA":
            s["parts"] = [round(float(q), 4) for q in m.explained_variance_ratio_]
            Z, V = P - P.mean(0), m.components_[:2].T
            E, total, r = np.eye(P.shape[1])[:, :2], (P - P.mean(0)).var(0).sum(), []
            for t in np.linspace(0, 1, 19):
                B, R = np.linalg.qr((1 - t) * E + t * V)      # la vue tourne, des deux premières colonnes aux axes de l'ACP
                B = B * np.sign(np.diag(R))
                part = round(float((Z @ B).var(0).sum() / total) * 100)
                nom = f"vue de départ : {noms[0]} et {noms[1]} seulement" if t == 0 else "les deux axes de l'ACP" if t == 1 else "on tourne autour du nuage"
                r.append({"t": f"{nom} — {part} % de l'information", "p": arr(Z @ B)})
            s["etapes"] = r
            L = m.components_[:2].T * np.sqrt(m.explained_variance_[:2])
            s["fleches"] = [{"nom": noms[i], "x": round(float(L[i, 0]), 3), "y": round(float(L[i, 1]), 3)} for i in np.argsort(-(L ** 2).sum(1))[:6]]
        else:
            r = []
            try:
                fin = int(m.n_epochs or (500 if len(P) <= 10000 else 200))
                ks = [k for k in (1, 3, 6, 10, 16, 25, 40, 60, 90, 130, 200, 300) if k < fin] + [fin]
                e = type(m)(**{**m.get_params(), "n_epochs": ks}).fit(P)
                r = [{"t": f"après {k} passage{'s' if k > 1 else ''}", "p": arr(q)} for k, q in zip(ks, e.embedding_list_)]
            except Exception:
                pass
            s["etapes"] = r[:-1] + [{"t": "résultat", "p": arr(C)}]
        j.fit["dessin"] = s
    s = dict(j.fit["dessin"])
    if j.erreur:
        s["erreur"] = j.erreur
    return s


def _etat(t, m, P):
    import numpy as np
    nom = type(m).__name__
    if nom == "KMeans":
        c = m.cluster_centers_
    elif nom == "KMedoids":
        c = P[np.asarray(m.medoid_indices_, dtype=int)]
    elif nom == "AffinityPropagation":
        c = P[m.cluster_centers_indices_] if len(m.cluster_centers_indices_) else []
    else:
        c = []
    return {"t": t, "g": [int(v) for v in m.labels_[:500]], "c": [[round(float(a), 2), round(float(b), 2)] for a, b in c]}


def _rejeu_groupes(m, P):
    import warnings
    import numpy as np
    from sklearn.base import clone
    nom = type(m).__name__
    if nom == "KMeans":
        return _rejeu_kmeans(m, P)
    if nom == "DBSCAN":
        return _rejeu_dbscan(m, P)
    r = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if nom == "KMedoids":
            vu = None
            for i in range(1, 15):      # la version « pam » avance échange après échange
                k = clone(m).set_params(method="pam", max_iter=i).fit(P)
                c = sorted(int(v) for v in k.medoid_indices_)
                if c == vu:
                    break
                vu = c
                r.append(_etat(f"tour {i}", k, P))
        elif nom == "AffinityPropagation":
            fin = int(m.n_iter_)
            for i in sorted({10, 20, 26, 29, 31, 33, 35, 37, 40, 44, 50} | {fin}):
                if i <= fin:
                    r.append(_etat(f"après {i} tours de messages", clone(m).set_params(max_iter=i).fit(P), P))
    return r


def _rejeu_kmeans(m, P):
    """Refait K-means à la main, depuis le même tirage : chacun rejoint un centre, puis les centres bougent."""
    import numpy as np
    from sklearn.utils import check_random_state
    from sklearn.utils.extmath import row_norms
    moyenne = P.mean(0)
    Z = P - moyenne
    alea = check_random_state(m.random_state)
    for _ in range(int(m._n_init)):
        c = m._init_centroids(Z, x_squared_norms=row_norms(Z, squared=True), init=m.init, random_state=alea, sample_weight=np.ones(len(Z)))
        c = np.array(c) + moyenne
        arr = lambda q: [[round(float(a), 2), round(float(b), 2)] for a, b in q]
        r = [{"t": "départ : centres tirés au sort", "g": [-2] * len(P), "c": arr(c)}]
        avant = None
        for i in range(1, 40):
            g = ((P[:, None] - c[None]) ** 2).sum(2).argmin(1)
            if avant is not None and (g == avant).all():
                break
            avant = g
            r.append({"t": f"tour {i} : chacun rejoint le centre le plus proche", "g": g.tolist(), "c": arr(c)})
            c = np.array([P[g == k].mean(0) if (g == k).any() else c[k] for k in range(len(c))])
            r.append({"t": f"tour {i} : les centres se déplacent", "g": g.tolist(), "c": arr(c)})
        if np.allclose(sorted(map(tuple, c)), sorted(map(tuple, m.cluster_centers_)), atol=0.05):
            if len(r) > 25:
                r = r[:17] + r[-8:]
            return r
    return []


def _rejeu_dbscan(m, P):
    """De proche en proche : chaque point assez entouré fait entrer ses voisins dans le groupe."""
    import numpy as np
    coeur = set(int(i) for i in m.core_sample_indices_)
    D = ((P[:, None] - P[None]) ** 2).sum(2) <= m.eps ** 2
    g, tout = np.full(len(P), -2), []
    for k in range(int(m.labels_.max()) + 1):
        file = [next(i for i in sorted(coeur) if m.labels_[i] == k)]
        g[file[0]] = k
        while file:
            i = file.pop(0)
            for v in np.flatnonzero(D[i]):
                if g[v] == -2:
                    g[v] = k
                    if int(v) in coeur:
                        file.append(int(v))
            tout.append((k, i, g.copy()))
    if not tout:
        return []
    r = []
    for i in sorted({int(q) for q in np.linspace(0, len(tout) - 1, min(22, len(tout)))}):
        k, p, e = tout[i]
        r.append({"t": f"groupe {k} : {int((e == k).sum())} points", "g": e.tolist(), "c": [], "ici": [round(float(v), 2) for v in P[p]]})
    return r


def _regression(j, esp, X, y):
    import numpy as np
    s = {"train": _points(X, y), "test": _points(j.split["Xt"], j.split["yt"]) if j.split else []}
    if not s["train"] or s["test"] is None:
        return None
    s["x"] = colonnes(X)[0] if colonnes(X) else "x"
    s["y"] = str(getattr(y, "name", None) or "y")
    if j.fit:
        m = j.fit["modele"]
        s["droite"] = [float(np.ravel(m.coef_)[0]), float(np.ravel(m.intercept_)[0])]
        s["appris"] = _points(j.fit["X"], j.fit["y"])
    elif any(type(v).__name__ == "LinearRegression" for v in esp.values()):
        s["vide"] = True
    if j.predict:
        s["pred"], s["vrai"] = _points(j.predict["X"], j.predict["r"]), None
        if j.split:
            for a, b in (("Xt", "yt"), ("Xa", "ya")):
                if index(j.split[a]) == index(j.predict["X"]):
                    s["vrai"] = _points(j.split[a], j.split[b])
                    break
    return s


NX, NY = 44, 34          # finesse du dessin ; doublée pour les arbres, dont les bords sont nets
ARBRES = ("DecisionTreeClassifier", "RandomForestClassifier", "XGBClassifier", "GridSearchCV")


def _hexa(p):
    """Des probabilités en texte compact : deux caractères chacune."""
    import numpy as np
    return bytes(np.clip(np.round(np.asarray(p) * 255), 0, 255).astype("uint8")).hex()


def _choix(n, k=14):
    """Au plus k valeurs entre 1 et n, serrées au début : c'est là que tout change."""
    return sorted({max(1, round(n ** (i / (k - 1)))) for i in range(k)} | {n}) if n > 1 else [1]


def _etapes(j, mod, G):
    """Rejoue l'entraînement : question après question, ou arbre après arbre."""
    import numpy as np
    from sklearn.base import clone
    nom, X, y = type(mod).__name__, j.fit["X"], np.asarray(j.fit["y"])
    arbres = []
    if nom == "DecisionTreeClassifier":
        fs = []
        for d in range(1, min(mod.get_depth(), 16) + 1):
            m = clone(mod).set_params(max_depth=d).fit(X, j.fit["y"])
            fs.append((f"profondeur {d}", lambda Z, m=m: m.predict_proba(Z)[:, 1]))
            arbres.append(_arbre(m, colonnes(X) or ["x1", "x2"]))
    elif nom == "RandomForestClassifier":
        def foret(k):
            return lambda Z: np.mean([a.predict_proba(np.asarray(Z))[:, 1] for a in mod.estimators_[:k]], axis=0)
        fs = [(f"{k} arbre{'s' if k > 1 else ''}", foret(k)) for k in _choix(len(mod.estimators_))]
    elif nom == "MLPClassifier":
        return _epochs(j, mod, G)
    elif nom == "XGBClassifier":
        def boost(k):
            return lambda Z: mod.predict_proba(Z, iteration_range=(0, k))[:, 1]
        fs = [(f"{k} arbre{'s' if k > 1 else ''}", boost(k)) for k in _choix(mod.get_booster().num_boosted_rounds())]
    else:
        return []
    r = []
    for i, (t, f) in enumerate(fs):
        e = {"t": t, "zone": _hexa(f(G)), "train": round(float(np.mean((f(X) > 0.5) != y)), 4)}
        if arbres:
            e["arbre"] = arbres[i]
        if j.split:
            e["test"] = round(float(np.mean((f(j.split["Xt"]) > 0.5) != np.asarray(j.split["yt"]))), 4)
        r.append(e)
    return r


def _reseau(m):
    """Les poids d'un petit réseau, et le trait que dessine chaque neurone de la première couche."""
    t = [m.coefs_[0].shape[0]] + [c.shape[1] for c in m.coefs_]
    if max(t) > 12 or len(t) > 5:
        return {"couches": t}
    w, b = m.coefs_[0], m.intercepts_[0]
    return {"couches": t, "poids": [[[round(float(v), 2) for v in l] for l in c] for c in m.coefs_],
            "traits": [[round(float(w[0, k]), 4), round(float(w[1, k]), 4), round(float(b[k]), 4)] for k in range(w.shape[1])]}


def _epochs(j, mod, G):
    """Rejoue l'entraînement d'un réseau : le même, arrêté de plus en plus tard."""
    import warnings
    import numpy as np
    from sklearn.base import clone
    X, y, n, r = j.fit["X"], np.asarray(j.fit["y"]), int(mod.n_iter_), []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for k in _choix(n, 16):
            m = mod if k == n else clone(mod).set_params(max_iter=k).fit(X, j.fit["y"])
            e = {"t": f"epoch {k}", "n": k, "zone": _hexa(m.predict_proba(G)[:, 1]), "train": round(float(np.mean(m.predict(X) != y)), 4), "reseau": _reseau(m)}
            if j.split:
                e["test"] = round(float(np.mean(m.predict(j.split["Xt"]) != np.asarray(j.split["yt"]))), 4)
            r.append(e)
    return r


SIMPLES = ("DecisionTreeClassifier", "DecisionTreeRegressor")


def _arbre(m, noms, prof=4):
    """Les questions d'un arbre de décision, jusqu'à `prof` niveaux, pour le dessiner en schéma.

    Chaque nœud dit combien de lignes y arrivent (n) et son impureté (g).
    Classement : la classe la plus fréquente (k), sa part (pk), et la part de la classe 1 (p) si la cible est 0 / 1.
    Régression : la moyenne de la cible (v)."""
    import numpy as np
    t = m.tree_
    classes = getattr(m, "classes_", None)
    noms = list(noms) if noms and len(noms) == t.n_features else [f"x{i + 1}" for i in range(t.n_features)]

    def cache(i):
        """Le nombre de questions qu'on ne dessine pas sous ce nœud."""
        g, d = t.children_left[i], t.children_right[i]
        return 0 if g == -1 else 1 + cache(g) + cache(d)

    def noeud(i, p):
        v = t.value[i][0]
        n = {"n": int(t.n_node_samples[i]), "g": round(float(t.impurity[i]), 3)}
        if classes is None:
            n["v"] = round(float(v[0]), 3)
        else:
            parts = v / v.sum()
            k = int(np.argmax(parts))
            n["k"], n["pk"] = k, round(float(parts[k]), 2)
            if len(classes) == 2:
                n["p"] = round(float(parts[1]), 2)
        if t.children_left[i] != -1 and p < prof:
            n["q"] = f"{noms[t.feature[i]]} ≤ {_seuil(t.threshold[i])}"
            n["oui"], n["non"] = noeud(t.children_left[i], p + 1), noeud(t.children_right[i], p + 1)
        elif t.children_left[i] != -1:
            n["suite"] = cache(i)
        return n
    return noeud(0, 0)


def _seuil(x):
    """Un seuil lisible : 336 000 plutôt que 3.36e+05."""
    return f"{x:,.0f}".replace(",", " ") if abs(x) >= 1000 else f"{x:.3g}"


def _erreur_arbre(m, X, y):
    """Taux d'erreur pour un classement, erreur moyenne (en unités de la cible) pour une régression."""
    import numpy as np
    p, y = m.predict(X), np.asarray(y)
    if type(m).__name__ == "DecisionTreeRegressor":
        return round(float(np.mean(np.abs(p - y))), 4)
    return round(float(np.mean(p != y)), 4)


def _scene_arbre(j):
    """Le schéma de l'arbre seul, quelles que soient les colonnes : il pousse profondeur après profondeur."""
    from sklearn.base import clone
    m, X, y = j.fit["modele"], j.fit["X"], j.fit["y"]
    if not hasattr(m, "tree_"):
        return None
    if "scene_arbre" not in j.fit:
        noms = colonnes(X) or [f"x{i + 1}" for i in range(m.n_features_in_)]
        regr = type(m).__name__ == "DecisionTreeRegressor"
        s = {"type": "arbre", "modele": type(m).__name__, "cible": str(getattr(y, "name", None) or "y"),
             "regression": regr, "profondeur": int(m.get_depth()), "feuilles": int(m.get_n_leaves()),
             "colonnes": len(noms), "lignes": int(m.tree_.n_node_samples[0])}
        if not regr:
            s["classes"] = [str(c) for c in m.classes_]
        etapes = []
        for d in range(1, min(m.get_depth(), 10) + 1):
            md = m if d == m.get_depth() else clone(m).set_params(max_depth=d).fit(X, y)
            e = {"t": f"profondeur {d}", "arbre": _arbre(md, noms), "train": _erreur_arbre(md, X, y)}
            if j.split:
                e["test"] = _erreur_arbre(md, j.split["Xt"], j.split["yt"])
            etapes.append(e)
        if not etapes:
            etapes = [{"t": "profondeur 0", "arbre": _arbre(m, noms), "train": _erreur_arbre(m, X, y)}]
        s["etapes"] = etapes
        j.fit["scene_arbre"] = s
    s = dict(j.fit["scene_arbre"])
    s["separe"] = bool(j.split)
    return s


def _grille(m):
    """Les scores de GridSearchCV, en tableau à deux entrées."""
    noms = list(m.param_grid) if isinstance(m.param_grid, dict) else []
    if len(noms) != 2:
        return None
    a, b = (list(m.param_grid[n]) for n in noms)
    sc = {(str(p[noms[0]]), str(p[noms[1]])): float(v) for p, v in zip(m.cv_results_["params"], m.cv_results_["mean_test_score"])}
    a, b = [str(q) for q in a], [str(q) for q in b]
    return {"noms": noms, "a": a, "b": b, "v": [[round(sc[x, y], 3) for y in b] for x in a], "best": [str(m.best_params_[n]) for n in noms]}


def _classes(j, esp, X, y):
    """Deux colonnes et une cible 0 / 1 : un nuage en deux couleurs, et la zone de chaque classe."""
    import numpy as np
    import pandas as pd

    def pts(a, b):
        return [[round(float(p), 3), round(float(q), 3), int(c)] for (p, q), c in zip(np.asarray(a, dtype=float), np.asarray(b))]
    if not set(np.unique(np.asarray(y))) <= {0, 1}:
        return None
    n = colonnes(X) or ["x1", "x2"]
    s = {"type": "classes", "x": n[0], "y": n[1], "cible": str(getattr(y, "name", None) or "y"),
         "train": pts(X, y), "test": pts(j.split["Xt"], j.split["yt"]) if j.split else []}
    t = np.array([p[:2] for p in s["train"] + s["test"]])
    a, b = t.min(0), t.max(0)
    m = (b - a) * 0.07
    a, b = a - m, b + m
    s["bornes"] = [float(a[0]), float(b[0]), float(a[1]), float(b[1])]
    if j.fit:
        mod = j.fit["modele"]
        if "zone" not in j.fit:
            nom = type(mod).__name__
            nx, ny = (NX * 2, NY * 2) if nom in ARBRES else (NX, NY)
            gx = a[0] + (np.arange(nx) + 0.5) * (b[0] - a[0]) / nx
            gy = b[1] - (np.arange(ny) + 0.5) * (b[1] - a[1]) / ny
            G = np.array([[p, q] for q in gy for p in gx])
            if colonnes(j.fit["X"]):
                G = pd.DataFrame(G, columns=j.fit["X"].columns)
            j.fit["zone"], j.fit["taille"] = _hexa(mod.predict_proba(G)[:, 1]), [nx, ny]
            j.fit["formes"] = _formes(nom, np.asarray(j.fit["X"], dtype=float), np.asarray(j.fit["y"]))
            j.fit["etapes"] = _etapes(j, mod, G)
            j.fit["arbre"] = _arbre(mod, n) if nom == "DecisionTreeClassifier" else None
            if nom == "MLPClassifier":
                j.fit["loss"], j.fit["reseau"] = [round(float(v), 4) for v in mod.loss_curve_], _reseau(mod)
            j.fit["grille"] = _grille(mod) if nom == "GridSearchCV" else None
        s["zone"], s["formes"], s["modele"] = j.fit["zone"], j.fit["formes"], type(mod).__name__
        s["taille"], s["arbre"], s["grille"] = j.fit["taille"], j.fit["arbre"], j.fit["grille"]
        if "loss" in j.fit:
            s["loss"], s["reseau"] = j.fit["loss"], j.fit["reseau"]
        if not j.predict:
            s["etapes"] = j.fit["etapes"]
    elif any(hasattr(v, "predict_proba") and not isinstance(v, type) for v in esp.values()):
        s["vide"] = True
    if j.predict:
        p = np.asarray(j.predict["r"]).astype(int)
        for c, d in (("Xt", "yt"), ("Xa", "ya")) if j.split else ():
            if index(j.split[c]) == index(j.predict["X"]):
                s["juge"] = "test" if c == "Xt" else "train"
                s["faux"] = [i for i, (u, v) in enumerate(zip(p, np.asarray(j.split[d]))) if u != v]
                break
        s["npred"] = len(p)
    return s


def _formes(nom, X, y):
    """Ce que LDA et QDA retiennent de chaque classe : un centre et une forme (ellipse)."""
    import numpy as np
    if "Discriminant" not in nom:
        return []
    cl = [X[y == c] for c in (0, 1)]
    cov = [np.cov(c.T) for c in cl]
    if nom.startswith("Linear"):
        commune = sum(len(c) * v for c, v in zip(cl, cov)) / len(X)
        cov = [commune, commune]
    t = np.linspace(0, 2 * math.pi, 41)
    r = []
    for i, (c, v) in enumerate(zip(cl, cov)):
        e = c.mean(0) + 1.8 * (np.linalg.cholesky(v) @ np.array([np.cos(t), np.sin(t)])).T
        r.append({"c": i, "centre": [round(float(q), 3) for q in c.mean(0)], "bord": [[round(float(p), 3), round(float(q), 3)] for p, q in e]})
    return r
