"""Le moteur : exécute du code Python ligne par ligne, garde une photo des
variables après chaque ligne, et décrit chaque ligne en français."""
import operator
import ast, base64, re, sys, io, json, difflib, os, traceback, types
os.environ["MPLBACKEND"] = "Agg"        # les graphiques sont dessinés dans la page, pas dans une fenêtre
os.environ.setdefault("KERAS_BACKEND", "jax")   # Keras avec JAX : le moteur le plus léger

_ici = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _ici)
import dessins
import moteur_spark
import moteur_sql
import moteur_docker
import moteur_git
import moteur_terminal
import moteur_pytest
sys.path.remove(_ici)
sys.path.insert(0, os.path.join(_ici, "bibliotheque"))     # la bibliothèque « ia » des leçons d'ingénierie d'IA

NOM = "<lecon>"
MAX = 600
LEGER = 600               # étapes gardées en entier ; une leçon peut autoriser plus d'étapes (etapes_max)

class Trop(BaseException):
    pass

def court(v, n=60):
    if type(v).__module__ == "numpy" and getattr(v, "ndim", 1) == 0:
        v = v.item()
    r = repr(round(v, 4) if isinstance(v, float) else v)
    return r if len(r) <= n else r[:n - 1] + "…"

def case(x):
    if x is None or x != x:
        return "NaN"
    if type(x).__name__ == "Timestamp":
        return str(x)[:10] if str(x).endswith("00:00:00") else str(x)[:16]
    return f"{x:.4g}" if isinstance(x, float) else court(x, 16).strip("'")

def court_texte(t, n=300):
    return t if len(t) <= n else t[:n] + "…"

def genre(c):
    """Le type d'une colonne, en un mot."""
    k = c.dtype.kind
    return {"b": "vrai/faux", "i": "nombre", "u": "nombre", "f": "nombre", "M": "date", "m": "durée"}.get(k, "texte")

def photo(v):
    if type(v).__name__ == "WindowSpec":
        return {"t": "modèle", "v": "fenêtre", "etat": "des groupes et un ordre, notés pour plus tard : rien n'est encore calculé"}
    if moteur_spark.est_df(v):
        return moteur_spark.photo(v)
    if type(v).__name__ == "SparkSession":
        return {"t": "modèle", "v": "Spark", "etat": "démarré sur cet ordinateur, avec 3 ouvriers"}
    if type(v).__name__ == "FastAPI":
        n = sum(1 for r in getattr(v, "routes", []) if getattr(r, "path", "") not in ("/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"))
        return {"t": "application", "v": f"API FastAPI, {n} guichet{'s' if n > 1 else ''}"}
    if type(v).__name__ == "TestClient":
        return {"t": "client de test", "v": "TestClient(app)"}
    if type(v).__module__ == "numpy" and getattr(v, "ndim", 1) == 0:
        v = v.item()
    lib = type(v).__module__.split(".")[0]
    nom = type(v).__name__
    if lib == "pandas" and nom == "DataFrame":
        t = v.iloc[:5, :8]
        return {"t": "tableau", "cols": [str(c) for c in t.columns], "n": len(v), "m": v.shape[1], "types": [genre(t.iloc[:, i]) for i in range(t.shape[1])],
                "idx": [str(i) for i in t.index], "rows": [[case(x) for x in l] for l in t.astype(object).values.tolist()]}
    if lib == "pandas" and nom == "Series":
        t = v.iloc[:5]
        return {"t": "colonne", "cols": ["valeur" if v.name is None else str(v.name)], "n": len(v), "m": 1, "idx": [str(i) for i in t.index],
                "rows": [[case(x)] for x in t.tolist()]}
    if lib == "numpy" and nom == "ndarray" and v.ndim == 1:
        return {"t": "valeurs", "cols": ["valeur"], "n": len(v), "m": 1, "idx": [str(i) for i in range(min(5, len(v)))],
                "rows": [[case(x)] for x in v[:5].tolist()]}
    if lib == "numpy" and nom == "ndarray" and v.ndim == 2:
        return {"t": "tableau", "cols": [str(i) for i in range(min(8, v.shape[1]))], "n": len(v), "m": v.shape[1],
                "idx": [str(i) for i in range(min(5, len(v)))], "rows": [[case(x) for x in l] for l in v[:5, :8].tolist()]}
    if lib == "keras" and hasattr(v, "layers") and hasattr(v, "compile"):
        try:
            n = int(v.count_params()) if v.built else 0
        except Exception:
            n = 0
        etat = f"{len(v.layers)} couche{'s' if len(v.layers) > 1 else ''}" + (f", {n} poids" if n else "")
        try:
            pas = int(v.optimizer.iterations) if getattr(v, "optimizer", None) is not None else 0
        except Exception:
            pas = 0
        etat += ", entraîné" if pas else (", compilé" if getattr(v, "loss", None) is not None else "")
        return {"t": "modèle", "v": "réseau Keras", "etat": etat}
    if lib == "keras" and nom == "History":
        h = getattr(v, "history", {}) or {}
        n = len(h.get("loss", []))
        return {"t": "modèle", "v": "historique", "etat": f"{n} epoch{'s' if n > 1 else ''} : " + ", ".join(h)}
    if nom == "Generator" and lib == "numpy":
        return {"t": "modèle", "v": "hasard", "etat": "prêt à tirer des nombres au hasard"}
    if nom == "Explanation":
        return {"t": "modèle", "v": "Explications SHAP", "etat": " × ".join(str(x) for x in v.values.shape) + " contributions" if v.values.ndim > 1
                else f"{len(v.values)} contributions, pour une seule ligne"}
    if nom in ("Tree", "TreeExplainer") and lib == "shap":
        return {"t": "modèle", "v": "TreeExplainer", "etat": "prêt à expliquer un modèle à base d'arbres"}
    if hasattr(v, "get_params") and hasattr(v, "fit"):
        etat = "vide, il n'a encore rien appris"
        if nom == "LocalOutlierFactor" and hasattr(v, "offset_"):
            return {"t": "modèle", "v": nom, "etat": f"{len(v.negative_outlier_factor_)} points notés"}
        if nom == "PCA" and hasattr(v, "components_"):
            return {"t": "modèle", "v": nom, "etat": f"{v.n_components_} axes, {v.explained_variance_ratio_.sum() * 100:.0f} % de l'information"}
        if nom == "UMAP" and hasattr(v, "embedding_"):
            return {"t": "modèle", "v": nom, "etat": f"une carte de {len(v.embedding_)} points"}
        if nom == "MLPClassifier" and hasattr(v, "coefs_"):
            return {"t": "modèle", "v": nom, "etat": f"entraîné : {sum(c.size for c in v.coefs_) + sum(c.size for c in v.intercepts_)} réglages appris en {v.n_iter_} epochs"}
        if nom == "ColumnTransformer" and hasattr(v, "transformers_"):
            try:
                n = len(v.get_feature_names_out())
            except Exception:
                n = None
            return {"t": "modèle", "v": nom, "etat": "a appris sur ses colonnes" + (f" : il en donne {n}" if n else "")}
        if nom == "OneHotEncoder" and hasattr(v, "categories_"):
            return {"t": "modèle", "v": nom, "etat": "a appris les catégories : " + ", ".join(str(c) for c in v.categories_[0][:8])}
        if nom == "StandardScaler" and hasattr(v, "mean_"):
            return {"t": "modèle", "v": nom, "etat": "a appris la moyenne et l'écart de chaque colonne"}
        if hasattr(v, "labels_"):
            g = set(int(x) for x in v.labels_)
            return {"t": "modèle", "v": nom, "etat": f"{len(g - {-1})} groupe{'s' if len(g - {-1}) > 1 else ''}" + (f", {sum(1 for x in v.labels_ if x == -1)} points isolés" if -1 in g else "")}
        if hasattr(v, "classes_"):
            if nom == "DecisionTreeClassifier":
                return {"t": "modèle", "v": nom, "etat": f"entraîné : profondeur {v.get_depth()}, {v.get_n_leaves()} zones"}
            if nom == "GridSearchCV":
                return {"t": "modèle", "v": nom, "etat": f"meilleurs réglages : {v.best_params_}"}
            etat = "entraîné : il sait séparer " + " et ".join(str(c) for c in v.classes_)
        elif hasattr(v, "coef_"):
            import numpy as np
            etat = "pente " + ", ".join(f"{c:.2f}" for c in np.ravel(v.coef_)[:5]) + f" ; départ {np.ravel(v.intercept_)[0]:.2f}"
        return {"t": "modèle", "v": nom, "etat": etat}
    if isinstance(v, (list, tuple)) and len(v) <= 40:
        return {"t": "liste" if isinstance(v, list) else "tuple", "items": [court(x, 70 if isinstance(x, dict) else 24) for x in v]}
    if isinstance(v, dict) and len(v) <= 20:
        return {"t": "dictionnaire", "paires": [[court(k, 24), court(x, 24)] for k, x in v.items()]}
    noms = {int: "nombre entier", float: "nombre à virgule", str: "texte", bool: "vrai / faux", type(None): "rien"}
    return {"t": noms.get(type(v), type(v).__name__), "v": court(v)}

def visibles(d):
    return {k: photo(v) for k, v in d.items()
            if not k.startswith("__") and not isinstance(v, (types.ModuleType, type, types.FunctionType, types.BuiltinFunctionType))}

class Remplace(ast.NodeTransformer):
    def __init__(self, vals):
        self.vals = vals
    def visit_Name(self, n):
        if isinstance(n.ctx, ast.Load) and type(self.vals.get(n.id)) in (int, float, str, bool, list):
            try:
                return ast.parse(repr(self.vals[n.id]), mode="eval").body
            except Exception:
                return n
        return n
    def visit_ListComp(self, n): return n
    visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_Lambda = visit_ListComp

CALCULS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Gt: ">", ast.Lt: "<", ast.GtE: ">=", ast.LtE: "<=",
           ast.Eq: "==", ast.NotEq: "!=", ast.BitAnd: "&", ast.BitOr: "|"}
FAIRE = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv, ">": operator.gt, "<": operator.lt,
         ">=": operator.ge, "<=": operator.le, "==": operator.eq, "!=": operator.ne, "&": operator.and_, "|": operator.or_}

def est(v, lib, *noms):
    return type(v).__module__.split(".")[0] == lib and type(v).__name__ in noms

def valeur(n, av):
    """Recalcule un petit morceau sans appel de fonction : une variable, un nombre, une comparaison."""
    if isinstance(n, ast.Constant):
        return n.value
    if isinstance(n, ast.Name):
        return av[n.id]
    if isinstance(n, ast.Compare) and len(n.ops) == 1:
        return FAIRE[CALCULS[type(n.ops[0])]](valeur(n.left, av), valeur(n.comparators[0], av))
    if isinstance(n, ast.BinOp):
        return FAIRE[CALCULS[type(n.op)]](valeur(n.left, av), valeur(n.right, av))
    raise ValueError

def change(nom, a, b):
    """Compare un tableau avant et après une ligne de code, case par case."""
    if not a.index.equals(b.index) or len(a) > 60 or not (a.columns.is_unique and b.columns.is_unique):
        return None
    t = b.iloc[:12, :9]
    cols = list(t.columns)
    for c in [x for x in b.columns[9:] if x not in a.columns][:2]:
        cols.append(c)
    neuves = [c not in a.columns for c in cols]
    apres = [[case(x) for x in b[c].astype(object).tolist()] for c in cols]
    avant = [None if k else [case(x) for x in a[c].astype(object).tolist()] for c, k in zip(cols, neuves)]
    diff = [[k or x != y for x, y in zip(p, v or p)] for p, v, k in zip(apres, avant, neuves)]
    types = [[None if k else genre(a[c]), genre(b[c])] for c, k in zip(cols, neuves)]
    if not any(map(any, diff)) and all(x[0] == x[1] for x in types):
        return None
    return {"t": "change", "nom": nom, "cols": [str(c) for c in cols], "idx": [str(i) for i in t.index], "n": len(b), "types": types,
            "nb": sum(map(sum, diff)), "neuves": neuves,
            "rows": [[[avant[c][i] if diff[c][i] and not neuves[c] else None, apres[c][i], diff[c][i]] for c in range(len(cols))] for i in range(len(t))]}

STATS = {"mean": "moyenne", "median": "médiane", "std": "écart-type", "min": "minimum", "max": "maximum", "quantile": "quantile"}
BILANS = {"mean": "moyenne", "median": "médiane", "sum": "somme", "count": "nombre", "size": "nombre", "min": "minimum", "max": "maximum"}

def colonne_de(n, av):
    """Reconnaît tableau["colonne"] et renvoie le nom du tableau et celui de la colonne."""
    if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and est(av.get(n.value.id), "pandas", "DataFrame"):
        c = [x.value for x in ast.walk(n) if isinstance(x, ast.Constant)]
        if len(c) == 1 and c[0] in av[n.value.id].columns and isinstance(n.slice if hasattr(n.slice, "value") else None, (ast.Constant, ast.Index)):
            return n.value.id, c[0]
    return None

def regroupe(n, av):
    """tableau.groupby("cle")["colonne"].mean() : les valeurs de chaque groupe, puis le résultat."""
    for x in ast.walk(n.value):
        if (isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr in BILANS and isinstance(x.func.value, ast.Subscript)
                and isinstance(x.func.value.value, ast.Call) and getattr(x.func.value.value.func, "attr", "") == "groupby"):
            g = x.func.value.value
            df = av.get(getattr(g.func.value, "id", ""))
            cle = g.args[0].value if g.args and isinstance(g.args[0], ast.Constant) else None
            col = [k.value for k in ast.walk(x.func.value) if isinstance(k, ast.Constant) and k.value != cle]
            if not est(df, "pandas", "DataFrame") or cle not in df.columns or len(col) != 1 or len(df) > 60:
                return None
            vu = df.groupby(cle)[col[0]]
            res = getattr(vu, x.func.attr)()
            return {"t": "groupes", "nom": g.func.value.id, "cle": cle, "col": col[0], "calcul": BILANS[x.func.attr],
                    "groupes": [[str(k), [case(v) for v in c.tolist()][:12], case(float(res[k]) if hasattr(res[k], "item") else res[k])] for k, c in list(vu)[:12]]}
    return None

def jointure(n, av, res):
    """gauche.merge(droite, on="cle") : quelles lignes trouvent leur correspondance."""
    v = n.value
    if not (isinstance(v, ast.Call) and getattr(v.func, "attr", "") == "merge" and est(res, "pandas", "DataFrame")):
        return None
    noms = [getattr(x, "id", None) for x in (v.func.value, *v.args[:1])]
    if not all(est(av.get(k), "pandas", "DataFrame") for k in noms):
        return None
    cle = [k.value.value for k in v.keywords if k.arg == "on" and isinstance(k.value, ast.Constant)]
    if len(noms) != 2 or not cle or max(len(res), *(len(av[k]) for k in noms)) > 30:
        return None
    a, b = (av[k] for k in noms)
    def cote(nom, t, autre):
        return {"nom": nom, "cols": [str(c) for c in t.columns], "rows": [[case(x) for x in l] for l in t.astype(object).values.tolist()],
                "trouve": [x in set(autre[cle[0]]) for x in t[cle[0]]]}
    return {"t": "jointure", "cle": cle[0], "gauche": cote(noms[0], a, b), "droite": cote(noms[1], b, a),
            "res": {"nom": n.targets[0].id, "cols": [str(c) for c in res.columns], "rows": [[case(x) for x in l] for l in res.astype(object).values.tolist()]}}

def repartition(n, av, res, reperes):
    """Les valeurs d'une colonne sur une ligne, avec la moyenne, la médiane et les autres repères déjà calculés."""
    v = n.value
    if not (isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr in STATS):
        return None
    c = colonne_de(v.func.value, av)
    if not c:
        return None
    vals = [float(x) for x in av[c[0]][c[1]].dropna().tolist()]
    if not 1 < len(vals) <= 60:
        return None
    nom = n.targets[0].id
    reperes.setdefault(c, {})[nom] = [STATS[v.func.attr], float(res)]
    return {"t": "points", "nom": c[0], "col": c[1], "vals": vals, "reperes": [[k, *x] for k, x in reperes[c].items()]}

def image():
    """Le graphique Matplotlib en cours, en image."""
    plt = sys.modules.get("matplotlib.pyplot")
    if not plt or not plt.get_fignums():
        return None
    f = io.BytesIO()
    plt.gcf().savefig(f, format="png", dpi=80, bbox_inches="tight")
    return base64.b64encode(f.getvalue()).decode()

def resume_graphique():
    """Ce que montre le graphique, pour pouvoir le corriger."""
    plt = sys.modules.get("matplotlib.pyplot")
    if not plt or not plt.get_fignums():
        return None
    fig = plt.gcf()
    if not fig.axes:
        return None
    a = fig.axes[0]
    fig.canvas.draw()
    d = {"titre": a.get_title().strip(), "x": a.get_xlabel().strip(), "y": a.get_ylabel().strip(), "type": None, "donnees": []}
    if a.containers and a.patches:
        couche = getattr(a.containers[0], "orientation", "vertical") == "horizontal"
        axe = a.yaxis if couche else a.xaxis
        noms = {round(p, 3): t.get_text() for p, t in zip(axe.get_ticklocs(), axe.get_ticklabels())}
        d["type"] = "barres"
        d["couche"] = couche
        for p in a.patches:
            m, h = (p.get_y() + p.get_height() / 2, p.get_width()) if couche else (p.get_x() + p.get_width() / 2, p.get_height())
            d["donnees"].append([noms.get(round(m, 3), str(round(m, 3))), float(h)])
    elif a.collections:
        d["type"], d["donnees"] = "points", [[float(x), float(y)] for x, y in a.collections[0].get_offsets().tolist()]
    elif a.lines:
        d["type"], d["donnees"] = "ligne", [[str(x), float(y)] for x, y in zip(a.lines[0].get_xdata(), a.lines[0].get_ydata())]
    d["donnees"].sort(key=str)
    return d

def juger_graphique(g, att):
    """Renvoie un conseil, ou rien si le graphique est bon."""
    if not g or not g["type"]:
        return "Il manque le graphique. Vérifier qu'on appelle bien une fonction de plt, comme plt.bar."
    if g["type"] != att["type"]:
        return f"On attend un graphique en {att['type']}, et celui du code est en {g['type']}."
    a, b = g["donnees"], att["donnees"]
    if len(a) > len({x[0] for x in a}) and g["type"] == "barres":
        return f"Le graphique contient {len(a)} barres pour {len({x[0] for x in a})} noms : certaines sont cachées derrière les autres. Regrouper avant de dessiner."
    if len(a) != len(b) or any(str(x[0]) != str(y[0]) or abs(x[1] - y[1]) > 1e-6 for x, y in zip(a, b)):
        return f"Le graphique ne montre pas les bonnes valeurs. On attend {', '.join(f'{x[0]} : {case(x[1])}' for x in b[:6])}."
    if att["titre"] and not g["titre"]:
        return "Il manque un titre, avec plt.title."
    if g["type"] == "barres" and not (g["x"] if g.get("couche") else g["y"]):
        return f"L'axe des valeurs n'a pas de nom. Ajouter plt.{'xlabel' if g.get('couche') else 'ylabel'}, avec l'unité."
    if g["type"] == "points" and not (g["x"] and g["y"]):
        return "Donner un nom aux deux axes, avec plt.xlabel et plt.ylabel."
    return None

def tamis(n, av, res):
    """Ce que la ligne garde du tableau de départ, ou le calcul case par case. Sert au dessin."""
    v = n.value
    if est(res, "numpy", "ndarray") and res.ndim == 1:
        if isinstance(v, (ast.BinOp, ast.Compare)) and 0 < len(res) <= 12:
            g, dr = (v.left, v.right) if isinstance(v, ast.BinOp) else (v.left, v.comparators[0])
            op = CALCULS[type(v.op if isinstance(v, ast.BinOp) else v.ops[0])]
            a, b = valeur(g, av), valeur(dr, av)
            if not any(est(x, "numpy", "ndarray") for x in (a, b)):
                return None
            col = lambda x: [case(i) for i in x.tolist()] if est(x, "numpy", "ndarray") and x.ndim else [case(x)] * len(res)
            return {"t": "calcul", "op": op, "lignes": [list(x) for x in zip(col(a), col(b), col(res))]}
        if isinstance(v, ast.Subscript) and isinstance(v.value, ast.Name):
            src, m = av[v.value.id], valeur(v.slice.value if type(v.slice).__name__ == "Index" else v.slice, av)
            if m.dtype == bool and len(src) <= 12:
                return {"t": "tri", "nom": v.value.id, "cols": ["valeur"], "idx": [str(i) for i in range(len(src))], "n": len(src),
                        "rows": [[case(x)] for x in src.tolist()], "lignes": m.tolist(), "colonnes": [True], "masque": None}
        return None
    noms = [x.id for x in ast.walk(v) if isinstance(x, ast.Name)]
    tab = [k for k in noms if est(av.get(k), "pandas", "DataFrame")]
    bool_ = est(res, "pandas", "Series") and res.dtype == bool and not isinstance(v, ast.Subscript)
    if not tab and bool_:
        tab = [k for k, x in av.items() if est(x, "pandas", "DataFrame") and len(x) == len(res)]
    if not tab:
        return None
    src = av[tab[0]]
    if not src.index.is_unique or len(src) > 60:
        return None
    cites = {x.value for x in ast.walk(v) if isinstance(x, ast.Constant) and isinstance(x.value, str)}
    masque = None
    if bool_:
        lignes, cols, masque = res.tolist(), [c in cites for c in src.columns], [str(x) for x in res.tolist()]
    elif isinstance(v, ast.Subscript) and est(res, "pandas", "DataFrame", "Series"):
        lignes = src.index.isin(res.index).tolist()
        garde = set(res.columns) if est(res, "pandas", "DataFrame") else {res.name}
        cols = [c in garde for c in src.columns]
    elif (isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and not v.args and isinstance(v.func.value, ast.Subscript)
          and isinstance(v.func.value.value, ast.Name) and len(cites) == 1):
        lignes, cols = [True] * len(src), [c in cites for c in src.columns]
    elif est(res, "pandas", "DataFrame") and isinstance(v, ast.Call) and res.index.is_unique and list(res.columns) == list(src.columns) and res.index.isin(src.index).all():
        if len(res) == len(src):
            return None if all(x.kind == "b" for x in res.dtypes) else change(tab[0], src, res)
        lignes, cols = src.index.isin(res.index).tolist(), [True] * src.shape[1]
    else:
        return None
    if masque and not any(cols):
        cols = [True] * len(cols)
    t = src.iloc[:12, :8]
    return {"t": "tri", "nom": tab[0], "cols": [str(c) for c in t.columns], "idx": [str(i) for i in t.index], "n": len(src),
            "rows": [[case(x) for x in l] for l in t.astype(object).values.tolist()], "lignes": lignes, "colonnes": cols[:8], "masque": masque}

OPS = {ast.Add: "ajoute", ast.Sub: "soustrait", ast.Mult: "multiplie", ast.Div: "divise",
       ast.FloorDiv: "divise sans garder la virgule", ast.Mod: "donne le reste de la division", ast.Pow: "élève à la puissance"}
CMP = {ast.Gt: "est plus grand que", ast.Lt: "est plus petit que", ast.GtE: "est plus grand ou égal à",
       ast.LtE: "est plus petit ou égal à", ast.Eq: "est égal à", ast.NotEq: "est différent de",
       ast.In: "est dans", ast.NotIn: "n'est pas dans"}
FONC = {"len": "compte le nombre d'éléments", "sum": "additionne tous les éléments", "max": "prend le plus grand",
        "min": "prend le plus petit", "range": "fabrique une suite de nombres", "print": "affiche à l'écran",
        "round": "arrondit", "str": "transforme en texte", "int": "transforme en nombre entier",
        "float": "transforme en nombre à virgule", "sorted": "range dans l'ordre", "append": "ajoute à la fin de la liste",
        "abs": "enlève le signe moins", "enumerate": "donne la position et l'élément", "zip": "avance dans deux listes en même temps",
        "list": "transforme en liste", "over": "calcule dans la fenêtre", "row_number": "numérote 1, 2, 3 dans chaque groupe", "rank": "donne un rang, avec des ex aequo",
        "dense_rank": "donne un rang, avec des ex aequo et sans trou", "lag": "va chercher la valeur de la ligne d'avant", "lead": "va chercher la valeur de la ligne d'après",
        "partitionBy": "sépare en groupes, sans perdre de lignes", "rowsBetween": "dit combien de lignes regarder autour", "datediff": "compte les jours entre deux dates",
        "date_format": "écrit une date sous forme de texte", "isin": "vrai si la valeur est dans la liste", "isNotNull": "vrai si la case n'est pas vide", "agg": "calcule un ou plusieurs résultats par groupe", "avg": "calcule la moyenne", "alias": "donne un nom à la colonne",
        "groupBy": "regroupe les lignes", "join": "réunit deux tableaux", "broadcast": "copie ce petit tableau dans chaque partition", "isNull": "vrai si la case est vide",
        "createOrReplaceTempView": "donne un nom de table, pour SQL", "sql": "exécute une question écrite en SQL", "cache": "demande de garder le tableau en mémoire",
        "coalesce": "réunit des partitions, sans shuffle", "parquet": "lit ou écrit au format Parquet", "mode": "dit quoi faire si le dossier existe déjà", "getOrCreate": "démarre Spark, ou reprend celui qui tourne déjà", "csv": "lit un ou plusieurs fichiers CSV",
        "filter": "garde les lignes qui répondent oui", "select": "garde seulement ces colonnes", "withColumn": "ajoute ou remplace une colonne",
        "orderBy": "range les lignes", "col": "désigne une colonne", "desc": "du plus grand au plus petit", "when": "choisit une valeur si la condition est vraie",
        "otherwise": "la valeur dans les autres cas", "cast": "change le type", "regexp_replace": "remplace un morceau de texte", "collect": "ramène toutes les lignes dans Python",
        "dropDuplicates": "enlève les lignes en double", "getNumPartitions": "compte les partitions", "repartition": "redistribue les lignes dans de nouvelles partitions", "merge": "réunit deux tableaux", "sort_values": "range du plus petit au plus grand", "count": "compte les valeurs",
        "std": "calcule l'écart-type", "quantile": "donne la valeur sous laquelle se trouve cette part des données", "describe": "résume la colonne en huit nombres",
        "bar": "dessine des barres", "scatter": "dessine un point par ligne", "title": "écrit le titre", "xlabel": "nomme l'axe du bas",
        "ylabel": "nomme l'axe de gauche", "show": "affiche le graphique", "to_datetime": "transforme du texte en dates", "isna": "répond True quand une case est vide",
        "dropna": "enlève les lignes qui ont une case vide", "fillna": "remplit les cases vides", "duplicated": "répond True quand la ligne est déjà passée",
        "drop_duplicates": "enlève les lignes en double", "astype": "change le type de la colonne", "where": "choisit entre deux valeurs, ligne par ligne",
        "median": "donne la valeur du milieu", "replace": "remplace un morceau de texte par un autre", "array": "transforme une liste en tableau NumPy", "split": "coupe le texte en morceaux", "read_csv": "lit un fichier et en fait un tableau",
        "train_test_split": "sépare les données en deux groupes : apprendre et tester", "fit": "le modèle apprend à partir de ces données",
        "predict": "le modèle donne ses prédictions", "LinearRegression": "crée un modèle linéaire vide",
        "mean_absolute_error": "fait la moyenne des écarts entre les vraies valeurs et les prédictions",
        "LogisticRegression": "crée une régression logistique vide", "LinearDiscriminantAnalysis": "crée un modèle LDA vide",
        "QuadraticDiscriminantAnalysis": "crée un modèle QDA vide", "predict_proba": "donne la probabilité de chaque réponse",
        "DecisionTreeClassifier": "crée un arbre de décision vide", "RandomForestClassifier": "crée une forêt vide",
        "XGBClassifier": "crée un modèle XGBoost vide", "GridSearchCV": "prépare l'essai de tous les réglages",
        "permutation_importance": "mélange chaque colonne, l'une après l'autre, et mesure la perte",
        "TreeExplainer": "prépare l'outil qui explique les arbres", "copy": "fait une copie, pour ne pas abîmer l'original",
        "sample": "tire des lignes au hasard", "idxmax": "donne le nom de la plus grande valeur",
        "argmax": "donne la position de la plus grande valeur",
        "LocalOutlierFactor": "crée un détecteur d'anomalies vide", "fit_predict": "apprend, puis donne tout de suite les réponses",
        "StandardScaler": "met les colonnes à la même échelle", "PCA": "crée une ACP vide", "UMAP": "crée un UMAP vide",
        "fit_transform": "apprend, puis transforme les données", "trustworthiness": "mesure si les voisins sont restés voisins",
        "MLPClassifier": "crée un réseau de neurones vide", "exp": "calcule une exponentielle", "random": "tire des nombres au hasard, entre 0 et 1",
        "default_rng": "prépare un tirage au hasard qui se répète à l'identique",
        "KMeans": "crée un modèle K-means vide", "KMedoids": "crée un modèle K-medoids vide", "DBSCAN": "crée un modèle DBSCAN vide",
        "AffinityPropagation": "crée un modèle Affinity Propagation vide",
        "silhouette_score": "note la séparation des groupes, de -1 à 1",
        "accuracy_score": "calcule la part de bonnes réponses", "score": "calcule la part de bonnes réponses",
        "confusion_matrix": "compte les bonnes et les mauvaises réponses", "precision_score": "calcule la précision",
        "recall_score": "calcule le rappel", "cross_val_score": "entraîne et teste plusieurs fois, sur des parts différentes",
        "mean": "calcule la moyenne", "head": "montre les premières lignes", "groupby": "regroupe les lignes", "upper": "met en majuscules", "lower": "met en minuscules"}

def morceaux(e):
    out, vus = [], set()
    def mettre(a, b):
        if a not in vus:
            vus.add(a); out.append([a, b])
    for n in ast.walk(e):
        if isinstance(n, ast.Call):
            f = n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", "")
            mettre(ast.unparse(n), FONC.get(f, "appelle la fonction " + f))
        elif isinstance(n, ast.BinOp) and type(n.op) in OPS:
            mettre(ast.unparse(n), OPS[type(n.op)])
        elif isinstance(n, ast.Compare) and len(n.ops) == 1 and type(n.ops[0]) in CMP:
            mettre(ast.unparse(n), "vrai si " + ast.unparse(n.left) + " " + CMP[type(n.ops[0])] + " " + ast.unparse(n.comparators[0]))
        elif isinstance(n, ast.Subscript):
            mettre(ast.unparse(n), "prend un morceau de " + ast.unparse(n.value))
        elif isinstance(n, (ast.ListComp,)):
            mettre(ast.unparse(n), "fabrique une liste avec une boucle écrite sur une seule ligne")
    return out[:5]

def decrire(n):
    u = ast.unparse
    if isinstance(n, ast.Assign):
        c = u(n.targets[0]).strip("()"); v = n.value
        if isinstance(n.targets[0], ast.Subscript):
            return f"Changer une case : {c} reçoit une nouvelle valeur.", morceaux(v)
        if isinstance(v, ast.List):
            return f"Créer une liste et la range sous le nom {c}.", [["[ ]", "les crochets fabriquent une liste"], [c + " =", "le nom donné à la liste"]]
        if isinstance(v, ast.Dict):
            return f"Créer un dictionnaire et le range sous le nom {c}.", [["{ }", "les accolades fabriquent un dictionnaire"], [c + " =", "le nom donné au dictionnaire"]]
        if isinstance(v, ast.Constant):
            return f"Ranger {u(v)} sous le nom {c}.", [[c, "le nom de la variable"], ["=", "range la valeur de droite dans le nom de gauche"], [u(v), "la valeur"]]
        return f"Calculer la partie droite, puis ranger le résultat sous le nom {c}.", morceaux(v) + [[c + " =", "le nom qui reçoit le résultat"]]
    if isinstance(n, ast.AugAssign):
        c = u(n.target)
        return f"Met à jour {c} : prend sa valeur actuelle, {OPS.get(type(n.op), 'calcule')} avec {u(n.value)}, et garde le résultat.", [[u(n), "raccourci de " + c + " = " + u(ast.BinOp(n.target, n.op, n.value))]]
    if isinstance(n, ast.For):
        return f"Boucle : prend les éléments de {u(n.iter)} un par un, et appelle chacun {u(n.target)}.", [["for", "« pour chaque »"], [u(n.target), "le nom de l'élément en cours"], ["in " + u(n.iter), "là où on prend les éléments"], [":", "annonce les lignes décalées à répéter"]] + morceaux(n.iter)
    if isinstance(n, ast.While):
        return f"Boucle : recommence tant que {u(n.test)} est vrai.", morceaux(n.test)
    if isinstance(n, ast.If):
        return f"Question : est-ce que {u(n.test)} ? Si oui, Python exécute les lignes décalées en dessous.", morceaux(n.test)
    if isinstance(n, ast.FunctionDef):
        return f"Fabriquer une fonction appelée {n.name}. Son contenu ne s'exécute pas encore : il attend qu'on l'appelle.", [["def", "« définir »"], ["(" + u(n.args) + ")", "ce que la fonction reçoit"]]
    if isinstance(n, ast.Return):
        return "Terminer la fonction et renvoyer ce résultat à la ligne qui l'a appelée.", morceaux(n.value) if n.value else []
    if isinstance(n, (ast.Import, ast.ImportFrom)):
        return "Charger une bibliothèque : du code déjà écrit par d'autres.", []
    if isinstance(n, ast.Break):
        return "Sort de la boucle tout de suite.", []
    if isinstance(n, ast.Continue):
        return "Passer directement à l'élément suivant.", []
    if isinstance(n, ast.Expr):
        if isinstance(n.value, ast.Call):
            f = n.value.func
            nom = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
            if nom == "print":
                return "Afficher le résultat à l'écran.", morceaux(n.value)
            return f"Appeler {nom}.", morceaux(n.value)
        return "Calculer quelque chose, mais ne range le résultat nulle part : il est perdu.", morceaux(n.value)
    return "Python exécute cette instruction.", []

def _bibliotheque(nom):
    """Le module d'où vient un nom oublié dans les imports (scikit-learn surtout), s'il est déjà chargé."""
    for mod in ("sklearn.metrics", "sklearn.model_selection", "sklearn.linear_model", "sklearn.preprocessing",
                "sklearn.pipeline", "sklearn.compose", "sklearn.tree", "sklearn.ensemble", "sklearn.cluster", "sklearn.decomposition"):
        m = sys.modules.get(mod)
        if m is not None and nom in getattr(m, "__all__", ()):
            return mod
    return None


def erreur_fr(e, code):
    lig = None
    if isinstance(e, SyntaxError):
        lig = e.lineno
        m = str(e.msg)
        if isinstance(e, IndentationError):
            t = "Le décalage au début de la ligne n'est pas bon. Après une ligne qui finit par « : », décale de 4 espaces. Les lignes d'un même bloc ont le même décalage."
        elif "expected ':'" in m:
            t = "Il manque les deux-points « : » à la fin de la ligne."
        elif "never closed" in m:
            t = "Une parenthèse, un crochet ou un guillemet est ouvert mais jamais fermé."
        elif "unterminated string" in m:
            t = "Un texte commence par un guillemet mais il n'y a pas de guillemet à la fin."
        elif lig and lig <= len(code.split("\n")) and code.split("\n")[lig - 1].split("#")[0].strip().split(" ")[0] in ("for", "if", "while", "def", "else", "elif") and not code.split("\n")[lig - 1].split("#")[0].rstrip().endswith(":"):
            t = "Il manque les deux-points « : » à la fin de la ligne."
        elif "==" in m or (lig and re.match(r"\s*(if|elif|while)\b.*[^=!<>]=[^=]", (code.split("\n") + [""] * lig)[lig - 1])):
            t = "Pour comparer, on écrit « == ». Un seul « = » sert à ranger une valeur."
        else:
            t = "Python n'arrive pas à lire cette ligne. Vérifier les parenthèses, les virgules et les « : »."
        return {"type": type(e).__name__, "ligne": lig, "fr": t, "msg": m}
    for f in traceback.extract_tb(e.__traceback__):
        if f.filename == NOM:
            lig = f.lineno
    m = str(e)
    if "pyspark" in code and moteur_spark.erreur(e):
        return {"type": type(e).__name__, "ligne": lig, "fr": moteur_spark.erreur(e), "msg": court_texte(m.split(";\n")[0])}
    if isinstance(e, NameError):
        nom = (re.findall(r"'([^']+)'", m) or ["?"])[0]
        t = f"Python ne connaît pas le nom « {nom} ». "
        try:
            connus = {x.id for x in ast.walk(ast.parse(code)) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)} | set(FONC)
            p = difflib.get_close_matches(nom, connus - {nom}, 1)
        except Exception:
            p = []
        source = _bibliotheque(nom)
        if source:
            t += f"C'est un outil de {source} : le charger d'abord, avec « from {source} import {nom} » ou en l'ajoutant à la ligne qui importe déjà depuis {source}."
        else:
            t += f"On voulait peut-être écrire « {p[0]} » ?" if p else "Il faut le créer avec « = » avant de l'utiliser. Si c'est du texte, mettre des guillemets."
    elif isinstance(e, ZeroDivisionError):
        t = "On divise par zéro, et c'est impossible. Regarder ce que vaut le nombre du bas à ce moment-là."
    elif isinstance(e, IndexError):
        t = "On demande une case qui n'existe pas. Les positions commencent à 0 : une liste de 4 éléments va de 0 à 3."
    elif isinstance(e, KeyError) and "None of" in m and lig and ".fit(" in code.split("\n")[lig - 1]:
        t = "Cette bibliothèque ne sait pas lire un tableau Pandas. Lui donner seulement les nombres, avec X.values."
    elif "expected min_ndim=4" in m:
        t = "Une couche Conv2D attend des images avec un canal : la forme est (hauteur, largeur, canaux), par exemple keras.Input(shape=(8, 8, 1)). Pour des images en gris, ajouter ce canal avec X[..., None]."
    elif "Data cardinality is ambiguous" in m:
        t = "Les entrées et les réponses n'ont pas le même nombre de lignes. Si on a multiplié les images (augmentation), multiplie aussi les réponses de la même façon."
    elif "Invalid filepath extension for saving" in m:
        t = "Le nom du fichier doit finir par .keras : par exemple model.save(\"resultats/diabete.keras\")."
    elif "must end in `.weights.h5`" in m:
        t = "Pour enregistrer seulement les poids, le nom du fichier doit finir par .weights.h5."
    elif "must call `compile()`" in m:
        t = "Le réseau n'est pas compilé. Avant fit, il faut model.compile(loss=..., optimizer=...) : Keras doit savoir quelle perte faire baisser, et comment."
    elif "same shape" in m and "target" in m and "output" in m:
        f = re.search(r"target\.shape=\(([^)]*)\), output\.shape=\(([^)]*)\)", m)
        t = "La sortie du réseau n'a pas la même forme que les réponses" + (f" (réponses : {f.group(1)}, sortie : {f.group(2)})" if f else "") + ". Le dernier Dense doit avoir un neurone par colonne de réponse : 1 pour deux classes ou un nombre, 3 pour 3 classes en one-hot."
    elif "expected axis -1 of input shape to have value" in m:
        f = re.search(r"to have value (\d+).*?shape \(([^)]*)\)", m, re.S)
        t = "Le réseau n'attend pas ce nombre de colonnes en entrée" + (f" : il en attend {f.group(1)}, il reçoit un tableau de forme ({f.group(2)})" if f else "") + ". keras.Input(shape=(n,)) doit avoir autant de valeurs que X a de colonnes."
    elif "could not be broadcast" in m:
        t = "On combine deux listes qui n'ont pas la même longueur. Regarder la ligne qui a fabriqué l'une d'elles."
    elif "time data" in m and "match format" in m:
        t = "Une date n'est pas écrite comme le format l'annonce. %d est le jour, %m le mois et %Y l'année, avec les mêmes barres que dans le fichier."
    elif ".dt accessor" in m:
        t = "Cette colonne ne contient pas des dates, mais du texte. La convertir d'abord avec pd.to_datetime."
    elif ".str accessor" in m:
        t = "Cette colonne ne contient pas du texte. Elle a peut-être déjà été convertie."
    elif "to numeric" in m or "agg function failed" in m:
        t = "Le tableau contient une colonne de texte, et on ne peut pas calculer dessus. Choisir d'abord la colonne de nombres, par exemple tableau[\"retard\"]."
    elif "shape mismatch" in m or "must have same first dimension" in m or "must be the same size" in m:
        t = "Les deux axes n'ont pas le même nombre de valeurs. Leur donner la même source."
    elif "'height'" in m:
        t = "plt.bar a besoin de deux choses : les noms sous les barres, puis leur hauteur."
    elif "non-finite" in m:
        t = "Il reste des cases vides dans cette colonne, et une case vide ne peut pas devenir un nombre entier. Occupe-toi d'elles d'abord."
    elif "Length of values" in m:
        t = "On donne une liste qui n'a pas autant de valeurs que le tableau a de lignes."
    elif "could not convert string to float" in m and not (lig and re.search(r"\.(fit|predict|score)\(", code.split("\n")[lig - 1])):
        t = "Python ne sait pas lire ce texte comme un nombre. S'il y a une virgule, la remplacer d'abord par un point."
    elif "could not convert string to float" in m and ("OneHotEncoder" in code or "ColumnTransformer" in code):
        t = "Le modèle a reçu du texte, mais il ne calcule qu'avec des nombres. La préparation existe, mais le modèle ne s'en sert pas : les mettre ensemble, model = Pipeline([(\"prep\", prep), (\"modele\", ...)])."
    elif "could not convert string to float" in m:
        t = "Le modèle a reçu du texte, mais il ne calcule qu'avec des nombres. Retirer la colonne de texte de X, ou la transformer en colonnes de 0 et de 1 avec OneHotEncoder."
    elif "unknown categor" in m:
        inconnue = re.findall(r"\[([^\]]+)\]", m)
        t = (f"Le modèle rencontre une catégorie qu'il n'a jamais vue à l'entraînement ({inconnue[0]}). " if inconnue else "Le modèle rencontre une catégorie qu'il n'a jamais vue à l'entraînement. ") + "Ajouter handle_unknown=\"ignore\" dans OneHotEncoder : elle aura alors des 0 dans toutes ses colonnes."
    elif isinstance(e, KeyError) and m.startswith("("):
        t = "Pour choisir plusieurs colonnes, il faut deux paires de crochets : tableau[[\"ville\", \"retard\"]]."
    elif "truth value" in m:
        t = "« if », « and » et « or » attendent une seule réponse, mais une colonne en donne une par ligne. Pour combiner deux conditions, écrire & ou |, avec des parenthèses. Pour choisir une valeur à chaque ligne, utiliser np.where."
    elif isinstance(e, KeyError):
        m2 = re.findall(r"\['([^']+)'", m)
        t = f"Le nom {repr(m2[0]) if m2 else m} n'existe pas dans ce dictionnaire ou ce tableau. Vérifier son orthographe."
    elif "libomp" in m or type(e).__name__ == "XGBoostError" and "could not be loaded" in m:
        t = "XGBoost est installé, mais il lui manque un composant du Mac. Dans le terminal, taper : brew install libomp, puis relance l'application."
    elif "Invalid parameter" in m:
        t = "Ce modèle n'a pas de réglage qui porte ce nom. Le message donne le nom refusé et, souvent, la liste des noms acceptés."
    elif type(e).__name__ in ("InvalidParameterError", "XGBoostError") or (isinstance(e, ValueError) and "must be" in m):
        t = "Un réglage du modèle a une valeur impossible. Lire le message : il donne le nom du réglage et les valeurs permises."
    elif isinstance(e, ImportError) and not isinstance(e, ModuleNotFoundError):
        t = "Cet outil n'est pas dans cette partie de la bibliothèque. Vérifier le nom du module, juste après from."
    elif isinstance(e, ModuleNotFoundError):
        t = f"La bibliothèque « {e.name} » n'est pas installée. Vérifier d'abord son nom."
    elif isinstance(e, TypeError) and ("concatenate" in m or "unsupported operand" in m):
        t = "On mélange deux types qui ne vont pas ensemble, par exemple un nombre et un texte, ou un nombre et une liste entière."
        if "'str' and 'str'" in m:
            t = "On calcule avec deux textes. Même s'ils ressemblent à des nombres ou à des dates, il faut d'abord les convertir."
        if "NoneType" in m:
            t = "Une des deux valeurs est None, c'est-à-dire rien. Elle vient souvent d'une fonction qui n'a pas de return."
    elif "'NoneType' object is not subscriptable" in m:
        t = "La valeur avant les crochets est None, c'est-à-dire rien. Le tableau est peut-être vide, ou une fonction n'a rien renvoyé."
    elif isinstance(e, TypeError) and "not iterable" in m:
        t = "« for » a besoin de plusieurs éléments à parcourir, comme une liste. Ici, on lui donne une seule valeur."
    elif "2D array" in m or "2-dimensional" in m or "2 dimensional" in m:
        t = "Le modèle attend un tableau pour X, même avec une seule colonne. Utiliser deux crochets : df[[\"distance\"]] est un tableau, df[\"distance\"] est une simple colonne."
    elif "too many values to unpack" in m:
        t = "À droite, il y a plus de valeurs que de noms à gauche. train_test_split(X, y) renvoie quatre morceaux, donc il faut quatre noms."
    elif "mix of" in m and "target" in m:
        t = "Cette mesure compare des réponses 0 ou 1, mais on lui donne des probabilités. Les transformer d'abord en 0 ou 1."
    elif "invalid literal for int" in m:
        t = "int sait lire « 25 », mais pas ce texte-là. Regarder la valeur entre guillemets dans le message."
    elif isinstance(e, TypeError) and "positional argument" in m:
        t = "Il manque une valeur entre les parenthèses. Si c'est un modèle, vérifie qu'on l'a bien créé avec des parenthèses : Nom()."
    elif type(e).__name__ == "NotFittedError":
        t = "Le modèle est encore vide. Appeler fit avant predict."
    elif isinstance(e, ValueError) and "inconsistent numbers of samples" in m:
        t = "X et y n'ont pas le même nombre de lignes. On a peut-être mélangé des données d'entraînement et de test."
    elif isinstance(e, FileNotFoundError):
        t = "Ce fichier n'existe pas. Vérifier son nom et le dossier."
    elif "novelty" in m or ("LocalOutlierFactor" in m and "predict" in m):
        t = "Ici, on note les données elles-mêmes, pas de nouvelles données. Utiliser fit_predict(X), qui fait tout en une fois."
    elif isinstance(e, AttributeError) and lig and re.search(r"\.(fit|predict|score)\(", code.split("\n")[lig - 1]) and "DataFrame" in m:
        t = "Le modèle n'a pas été créé. Il manque sûrement les parenthèses : on écrit model = NomDuModele(), avec ( ) à la fin."
    elif isinstance(e, AttributeError):
        t = "Cette action n'existe pas pour ce type de valeur. Vérifier son nom."
    elif isinstance(e, EOFError):
        t = "« input » ne marche pas ici. Écrire directement la valeur dans le code."
    else:
        t = "Python s'est arrêté sur cette ligne."
    return {"type": type(e).__name__, "ligne": lig, "fr": t, "msg": m}

def pas_de_saisie(*a):
    raise EOFError("input")

def executer(code, arbre=None):
    r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": ""}
    try:
        arbre = arbre or ast.parse(code, NOM)
        prog = compile(arbre, NOM, "exec")
    except (SyntaxError, ValueError) as e:
        r["erreur"] = erreur_fr(e, code) if isinstance(e, SyntaxError) else {"type": "Erreur", "ligne": None, "fr": "Ce code contient un caractère illisible.", "msg": str(e)}
        return r
    debut = {}                  # une instruction écrite sur plusieurs lignes compte pour une seule étape
    for n in ast.walk(arbre):
        if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr, ast.Return)):
            for k in range(n.lineno + 1, n.end_lineno + 1):
                debut[k] = n.lineno
    longues = set(debut.values())
    # Depuis Python 3.12, une compréhension tourne dans la même fonction : chaque élément ferait une étape.
    # On la compte comme une seule ligne, comme avec les versions précédentes.
    comprehensions = {k for n in ast.walk(arbre) if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp))
                      for k in range(n.lineno, n.end_lineno + 1)}
    noeuds = {}
    for n in ast.walk(arbre):
        if isinstance(n, ast.stmt) and n.lineno not in noeuds:
            noeuds[n.lineno] = n
            fr, mo = decrire(n)
            r["lignes"][n.lineno] = {"fr": fr, "morceaux": mo}
    spark, plans = "pyspark" in code, {}
    avec_pile = any(isinstance(n, ast.FunctionDef) for n in ast.walk(arbre)) and not spark
    web_actif = bool(re.search(r"^\s*(from web import|import web\b)", code, re.M))   # les leçons d'API : le dessin de l'application
    vu_web = [0]
    if web_actif and "web" in sys.modules:
        sys.modules["web"].JOURNAL.clear()
        sys.modules["web"].CHARGEMENTS["n"] = 0

    def api_en_cours(s, fr, d):
        """Une question est en train d'être traitée : le dessin de l'API, avec la fonction qui répond et ses variables."""
        try:
            t = sys.modules["web"].dessin(fr.f_globals, vu_web[0])
            if t:
                t["requetes"] = []
                t["en_cours"] = {"fonction": fr.f_code.co_name,
                                 "vars": [[k, court(v, 40)] for k, v in d.items() if not k.startswith("__")][:6]}
                s["tamis"] = t
        except Exception:
            pass

    def pile(fr, ici):
        """Les fonctions en cours, de la plus extérieure (le programme) à celle qui tourne : leurs variables et leurs arguments."""
        cadres = []
        while fr is not None:
            if fr.f_code.co_filename == NOM and not (fr.f_code.co_name.startswith("<") and fr.f_code.co_name != "<module>"):
                cadres.append(fr)
            fr = fr.f_back
        out = []
        for f in reversed(cadres):
            d = dict(f.f_locals)
            mut = {k: id(v) % 1000003 for k, v in d.items() if not k.startswith("__")
                   and (isinstance(v, (list, dict, set)) or est(v, "pandas", "DataFrame", "Series"))}
            out.append({"fn": None if f.f_code.co_name == "<module>" else f.f_code.co_name,
                        "vars": ici if f is cadres[0] else visibles(d), "ids": mut,
                        "args": list(f.f_code.co_varnames[:f.f_code.co_argcount + f.f_code.co_kwonlyargcount])})
        return out
    if spark:
        moteur_spark.preparer()
    j = None
    if any(b in code for b in ("sklearn", "xgboost", "shap", "kmedoids", "umap", "keras")):
        try:
            dessins.installer(code)
            j = dessins.Journal()
            j.groupes = any(b in code for b in ("sklearn.cluster", "kmedoids", "LocalOutlierFactor", "PCA", "umap"))
        except ImportError:
            pass
    if j is None and "np." in code and "m1" in code and "m2" in code:
        j = dessins.Journal()
        j.melange = True
    dessins.courant = j
    sortie = io.StringIO()
    etats, reperes, images = {}, {}, []
    stats = any(x in code for x in (".median()", ".std()", ".quantile("))

    def finir(fr, suivante):
        et = etats[id(fr)]
        L = et["l"]
        if L is None:
            return
        n = noeuds.get(L)
        if len(r["steps"]) >= LEGER:      # au-delà, on ne garde que les nombres simples : la trace reste légère
            simples = {k: v for k, v in fr.f_locals.items() if not k.startswith("__")
                       and (type(v) in (int, float, bool) or (type(v).__module__ == "numpy" and getattr(v, "ndim", 1) == 0))}
            r["steps"].append({"l": L, "vars": visibles(simples), "calc": None, "boucles": [], "leger": True,
                               "note": f"Au-delà de {LEGER} étapes, la mémoire ne montre plus que les nombres simples.",
                               "fn": None if fr.f_code.co_name == "<module>" else fr.f_code.co_name, "out": sortie.getvalue()[-2000:]})
            if len(r["steps"]) >= MAX:
                raise Trop()
            return
        d = dict(fr.f_locals)
        s = {"l": L, "vars": visibles(d), "calc": None, "note": None, "boucles": [],
             "fn": None if fr.f_code.co_name == "<module>" else fr.f_code.co_name}
        av = et["avant"]
        try:
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and not isinstance(n.value, (ast.Constant, ast.List, ast.Dict, ast.JoinedStr)):
                if type(d[n.targets[0].id]).__name__ not in ("int", "float", "str", "bool", "list", "float64", "int64"):
                    raise ValueError
                g, dr = ast.unparse(Remplace(av).visit(ast.parse(ast.unparse(n.value), mode="eval").body)), court(d[n.targets[0].id])
                if g != dr and len(g) < 90: s["calc"] = g + "  →  " + dr
            elif isinstance(n, ast.AugAssign) and isinstance(n.target, ast.Name):
                e = ast.BinOp(ast.Name(n.target.id, ast.Load()), n.op, ast.parse(ast.unparse(n.value), mode="eval").body)
                s["calc"] = ast.unparse(Remplace(av).visit(e)) + "  →  " + court(d[n.target.id])
            elif isinstance(n, (ast.If, ast.While)):
                corps = suivante is not None and n.body[0].lineno <= suivante <= n.body[-1].end_lineno
                if n.body[0].lineno > L:
                    g = ast.unparse(Remplace(av).visit(ast.parse(ast.unparse(n.test), mode="eval").body))
                    s["calc"] = g + "  →  " + ("vrai" if corps else "faux")
                    s["note"] = "C'est vrai : on entre dans les lignes décalées." if corps else "C'est faux : on saute les lignes décalées."
            elif isinstance(n, ast.For) and n.body[0].lineno > L:
                corps = suivante is not None and n.body[0].lineno <= suivante <= n.body[-1].end_lineno
                if corps:
                    et["b"][L] = et["b"].get(L, -1) + 1
                    s["note"] = f"Tour {et['b'][L] + 1} : {ast.unparse(n.target)} vaut {court(d.get(n.target.id)) if isinstance(n.target, ast.Name) else 'les éléments suivants'}."
                else:
                    et["b"].pop(L, None)
                    s["note"] = "Il n'y a plus d'élément : la boucle est finie, on continue en dessous."
        except Exception:
            pass
        for bl, i in et["b"].items():
            b = noeuds[bl]
            if isinstance(b.iter, ast.Name) and bl <= L <= b.end_lineno:
                s["boucles"].append([b.iter.id, i])
        if spark and et["m"] and isinstance(n, (ast.Assign, ast.Expr)):
            try:
                t = moteur_spark.dessin(n, av, d, plans)
                if t:
                    s["tamis"] = t
            except Exception:
                pass
        if web_actif and not et["m"] and "web" in sys.modules:
            api_en_cours(s, fr, d)
        if web_actif and et["m"] and "web" in sys.modules:
            try:
                t = sys.modules["web"].dessin(d, vu_web[0])
                if t:
                    s["tamis"] = t
                    vu_web[0] = t["total"]
            except Exception:
                pass
        if j is None and "tamis" not in s and isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            try:
                x = d[n.targets[0].id]
                t = regroupe(n, av) or jointure(n, av, x) or (stats and repartition(n, av, x, reperes)) or tamis(n, av, x)
                if t:
                    s["tamis"] = t
            except Exception:
                pass
        elif j is None and isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and isinstance(n.targets[0].value, ast.Name):
            try:
                k = n.targets[0].value.id
                t = est(d[k], "pandas", "DataFrame") and change(k, av[k], d[k])
                if t:
                    s["tamis"] = t
            except Exception:
                pass
        if "matplotlib" in code and et["m"]:
            try:
                im = image()
                if im:
                    if im not in images:
                        images.append(im)
                    s["image"] = images.index(im)
            except Exception:
                pass
        if j and et["m"]:
            s["scene"] = dessins.scene(j, d)
        if avec_pile and len(r["steps"]) < LEGER:
            try:
                s["pile"] = pile(fr, s["vars"])
            except Exception:
                pass
        s["out"] = sortie.getvalue()[-2000:]
        r["steps"].append(s)
        if len(r["steps"]) >= MAX:
            raise Trop()

    def entrer(fr):
        """Ajoute une étape quand Python quitte une ligne pour aller dans une fonction de l'élève."""
        av = fr.f_back
        while av is not None and (av.f_code.co_filename != NOM or av.f_code.co_name in ("<listcomp>", "<genexpr>", "<dictcomp>", "<setcomp>", "<lambda>")):
            av = av.f_back
        if av is None or len(r["steps"]) >= MAX - 1:
            return
        recu = ", ".join(f"{k} = {court(v, 40)}" for k, v in fr.f_locals.items())
        r["steps"].append({"l": debut.get(av.f_lineno, av.f_lineno), "vars": visibles(dict(av.f_locals)), "calc": None, "boucles": [],
                           "note": f"Python part dans la fonction {fr.f_code.co_name}" + (f", avec {recu}." if recu else "."),
                           "fn": None if av.f_code.co_name == "<module>" else av.f_code.co_name, "out": sortie.getvalue()[-2000:]})
        if avec_pile and len(r["steps"]) < LEGER:
            try:
                r["steps"][-1]["pile"] = pile(fr, visibles(dict(fr.f_locals)))
                r["steps"][-1]["entree"] = True
            except Exception:
                pass
        if web_actif and "web" in sys.modules:
            api_en_cours(r["steps"][-1], fr, dict(fr.f_locals))

    def suivre(fr, ev, arg):
        if fr.f_code.co_filename != NOM or (fr.f_code.co_name.startswith("<") and fr.f_code.co_name != "<module>"):
            return None
        et = etats[id(fr)] if ev != "call" else None
        if ev == "call":
            if fr.f_code.co_name != "<module>":
                entrer(fr)
            etats[id(fr)] = {"l": None, "avant": {}, "b": {}, "err": False, "m": fr.f_code.co_name == "<module>"}
        elif ev == "line":
            ici = debut.get(fr.f_lineno, fr.f_lineno)
            if (ici in longues or ici in comprehensions) and et["l"] == ici:
                return suivre
            if not et["err"]:
                finir(fr, ici)
            et["err"] = False
            et["l"] = ici
            et["avant"] = {} if len(r["steps"]) >= LEGER else {k: (list(v) if isinstance(v, list) else v.copy() if j is None and est(v, "pandas", "DataFrame") and len(v) <= 60 else v) for k, v in fr.f_locals.items()}
        elif ev == "exception":
            et["err"] = True
        elif ev == "return":
            if not et["err"]:
                n0 = len(r["steps"])
                finir(fr, None)
                if avec_pile and fr.f_code.co_name != "<module>" and len(r["steps"]) > n0:
                    r["steps"][-1]["retour"] = court(arg, 60)
            etats.pop(id(fr), None)
        return suivre

    def casse(e):
        """Ajoute la ligne qui a planté, avec les variables à cet instant, et le message tel que Python l'écrit."""
        tb, dernier, textes, lignes = e.__traceback__, None, ["Traceback (most recent call last):"], code.split("\n")
        while tb:
            if tb.tb_frame.f_code.co_filename == NOM:
                dernier = tb
                textes += [f'  File "mon_code.py", line {tb.tb_lineno}, in {tb.tb_frame.f_code.co_name}', "    " + lignes[tb.tb_lineno - 1].strip()]
            tb = tb.tb_next
        r["erreur"]["brut"] = "\n".join(textes + [f"{type(e).__name__}: {court_texte(str(e))}"])
        if dernier is None:
            return
        d, L, calc = dict(dernier.tb_frame.f_locals), debut.get(dernier.tb_lineno, dernier.tb_lineno), None
        try:
            n = noeuds[L]
            if isinstance(n, (ast.Assign, ast.Return)) and n.value is not None:
                g = ast.unparse(Remplace(d).visit(ast.parse(ast.unparse(n.value), mode="eval").body))
                calc = g + "  →  erreur" if len(g) < 90 else None
        except Exception:
            pass
        nom = dernier.tb_frame.f_code.co_name
        r["steps"].append({"l": L, "vars": visibles(d), "calc": calc, "note": "Python s'arrête ici. Les lignes suivantes ne s'exécutent pas.",
                           "boucles": [], "fn": None if nom == "<module>" else nom, "casse": True, "out": sortie.getvalue()[-2000:]})

    import builtins
    b = dict(vars(builtins)); b["input"] = pas_de_saisie
    esp = {"__name__": "__main__", "__builtins__": b}
    vieux = sys.stdout
    sys.stdout = sortie
    try:
        sys.settrace(suivre)
        try:
            exec(prog, esp)
        finally:
            sys.settrace(None)
    except Trop:
        r["trop"] = True
    except Exception as e:
        r["erreur"] = erreur_fr(e, code)
        casse(e)
    except BaseException as e:
        if "PanicException" in type(e).__name__:
            r["erreur"] = {**erreur_fr(e, code), "fr": "KMedoids attend, par défaut, des distances déjà calculées. Ajouter metric=\"euclidean\" entre ses parenthèses."}
        else:
            r["erreur"] = {"type": type(e).__name__, "ligne": None, "fr": "Le programme s'est arrêté.", "msg": str(e)}
    finally:
        sys.stdout = vieux
    r["sortie"] = sortie.getvalue()[-5000:]
    r["images"] = images
    try:
        r["_fig"] = resume_graphique()
        if "matplotlib.pyplot" in sys.modules:
            sys.modules["matplotlib.pyplot"].close("all")
    except Exception:
        r["_fig"] = None
    r["fin"] = visibles(esp)
    r["_esp"], r["_j"] = esp, j
    r["scenes"] = j.scenes if j else []
    dessins.courant = None
    return r

def propre(r):
    return {k: v for k, v in r.items() if not k.startswith("_")}

def lancer(code):
    r = propre(executer(code))
    return json.dumps(r, ensure_ascii=False)

def corriger(code, ex):
    """Corrige un exercice décrit dans le fichier de la leçon."""
    if ex.get("projet") in ("entrainer", "api"):          # les missions Python du projet Docker
        sys.path.insert(0, _ici)
        import moteur_projet
        f = moteur_projet.corriger_entrainer if ex["projet"] == "entrainer" else moteur_projet.corriger_api
        return f(code, ex, executer, propre)
    if "attendus" in ex:
        return corriger_valeurs(code, ex)
    if ex.get("calcul"):
        return corriger_calcul(code, ex)
    if ex.get("groupes"):
        return corriger_groupes(code, ex)
    if "solution" in ex:
        return corriger_modele(code, ex)
    r = executer(code)
    esp = r.pop("_esp", {})
    r.pop("_j", None)
    ent, res = ex["entree"], ex["resultat"]

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r

    def juste(v, a):
        return isinstance(v, (int, float)) and abs(v - a) < 1e-9

    if r["erreur"]:
        return rep(False, "Python s'est arrêté avant la fin. Lire l'explication de l'erreur, corrige et relancer.")
    if r["trop"]:
        return rep(False, "Le code fait trop d'étapes ou ne s'arrête jamais. Vérifier la boucle.")
    if esp.get(ent["nom"]) != ent["valeur"]:
        return rep(False, f"Commencer par la liste : elle doit s'appeler {ent['nom']} et valoir {ent['valeur']}.")
    if res not in esp:
        return rep(False, f"La liste est bonne. Il manque une variable appelée {res}, qui contient le résultat.")
    v = esp[res]
    if not juste(v, ex["attendu"]):
        for f in ex.get("erreurs", []):
            if juste(v, f["valeur"]):
                return rep(False, f["message"])
        return rep(False, f"{res} vaut {court(v)}, mais on attend {ex['attendu']}. Avance ligne par ligne et cherche où le calcul part de travers.")
    # On relance le même code avec une autre liste, pour repérer un résultat écrit à la main.
    a = ast.parse(code, NOM)
    for n in ast.walk(a):
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == ent["nom"]:
            n.value = ast.parse(repr(ex["autre"]["valeur"]), mode="eval").body
            for x in ast.walk(n.value):
                ast.copy_location(x, n)
            break
    if not juste(executer(code, a).get("_esp", {}).get(res), ex["autre"]["attendu"]):
        return rep(False, "Le résultat est juste pour ces valeurs, mais faux quand je change la liste. Calculer à partir de la liste, sans écrire de résultat à la main.")
    if ex.get("affiche") and str(v) not in r["sortie"]:
        return rep(False, f"Le calcul est juste. Il reste à afficher {res} avec print.")
    boucles = [n for n in ast.walk(ast.parse(code, NOM)) if isinstance(n, (ast.For, ast.While))]
    if any(isinstance(x, ast.Call) and getattr(x.func, "id", "") == "print" for b in boucles for x in ast.walk(b)):
        return rep(False, "Le résultat est juste, mais il s'affiche à chaque tour. Enlever le décalage devant les lignes à faire une seule fois, après la boucle.")
    return rep(True, ex["bravo"])


def simple(v):
    """Transforme un tableau NumPy ou Pandas en listes ordinaires, pour pouvoir le comparer."""
    if moteur_spark.est_df(v):              # l'ordre des lignes ne compte pas : avec Spark, il peut changer
        t = moteur_spark.tableau(v)
        lignes = sorted(([t[c][i] for c in sorted(t)] for i in range(len(next(iter(t.values()), [])))), key=str)
        return {"$tableau": {c: [simple(l[k]) for l in lignes] for k, c in enumerate(sorted(t))}}
    if isinstance(v, float) and v != v:
        return None
    if type(v).__name__ == "Timestamp" or (type(v).__module__ == "datetime" and type(v).__name__ in ("date", "datetime")):
        return "date " + str(v)[:10]
    if est(v, "pandas", "DataFrame"):
        return {"$tableau": {str(c): [simple(x) for x in v[c].tolist()] for c in v.columns}} if v.columns.is_unique else None
    if est(v, "pandas", "Series") and v.index.is_unique and len(v) and all(isinstance(x, str) for x in v.index):
        return {str(k): simple(x) for k, x in v.items()}
    if type(v).__module__.split(".")[0] in ("pandas", "numpy") and hasattr(v, "tolist"):
        v = v.tolist()
        return [simple(x) for x in v] if isinstance(v, list) else v
    return v


def dire(v):
    v = simple(v)
    if isinstance(v, dict) and "$tableau" in v:
        c = v["$tableau"]
        n = len(next(iter(c.values()), []))
        return f"un tableau de {n} ligne{'s' if n > 1 else ''}, avec : {', '.join(c)}"
    return repr(v) if len(repr(v)) < 90 else repr(v)[:89] + "…"


def pareil(a, b):
    """Compare deux valeurs, avec une petite tolérance pour les nombres à virgule."""
    a = simple(a)
    if isinstance(b, bool) or isinstance(a, bool):
        return a is b
    if isinstance(b, (int, float)):
        return isinstance(a, (int, float)) and abs(a - b) < 1e-9
    if isinstance(b, list):            # une réponse attendue lue dans un fichier JSON : un tuple y devient une liste
        return isinstance(a, (list, tuple)) and len(a) == len(b) and all(map(pareil, a, b))
    if isinstance(b, dict):
        return isinstance(a, dict) and a.keys() == b.keys() and all(pareil(a[k], b[k]) for k in b)
    return a == b


def affectation(arbre, nom):
    """La première ligne « nom = ... » du programme."""
    for n in arbre.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == nom:
            return n


def essayer(esp, appel, attendu):
    """Appelle une fonction de l'élève et vérifie ce qu'elle renvoie."""
    nom = appel.split("(")[0]
    if "." in nom:                         # client.get(...) : il suffit que client existe
        if nom.split(".")[0] not in esp:
            return False, None, f"Il manque {nom.split('.')[0]}. Relis la consigne : il doit être créé dans le programme."
    elif not callable(esp.get(nom)):
        return False, None, f"Il manque une fonction appelée {nom}. Commence par : def {nom}(...):"
    vieux, sys.stdout = sys.stdout, io.StringIO()
    try:
        donne = eval(appel, esp)
    except Exception as e:
        return False, None, f"J'ai essayé {appel}, et la fonction plante : {type(e).__name__}. " + (
            "Elle divise par zéro : prévois ce cas avec un if." if isinstance(e, ZeroDivisionError)
            else "Utiliser seulement ce qu'elle reçoit entre parenthèses." if isinstance(e, NameError)
            else "Essayer cet appel soi-même pour voir l'erreur.")
    finally:
        sys.stdout = vieux
    if pareil(donne, attendu):
        return True, donne, ""
    api = nom in ("demander",) or nom.startswith("client.")
    if donne is None:
        if api:
            return False, None, f"J'ai essayé {appel} : le guichet renvoie null. Sa fonction affiche au lieu de renvoyer, ou il lui manque return."
        return False, None, f"{nom} ne renvoie rien. Elle doit se terminer par return, avec le résultat. print affiche, mais ne renvoie pas."
    return False, donne, f"J'ai essayé {appel} : on attend {attendu!r}, mais {'l\'API répond' if api else 'la fonction renvoie'} {court(donne, 90)}."


def neuf(code):
    """Un espace tout neuf : le programme de l'élève relancé, sans trace (pour des appels qui ne doivent pas se gêner)."""
    import builtins
    b = dict(vars(builtins)); b["input"] = pas_de_saisie
    esp = {"__name__": "__main__", "__builtins__": b}
    vieux, sys.stdout = sys.stdout, io.StringIO()
    try:
        exec(compile(code, NOM, "exec"), esp)
    finally:
        sys.stdout = vieux
    return esp


def essayer_plus(code, esp, c):
    """Un appel avec des conditions : du code avant, une erreur attendue, ou une variable à regarder après."""
    if not any(k in c for k in ("avant", "puis", "leve", "neuf")):
        ok, donne, pb = essayer(esp, c["appel"], c["attendu"])
        return ok, (pb + (" " + c["aide"] if c.get("aide") and donne is not None else "")) if not ok else ""
    try:
        e2 = neuf(code)
    except Exception as e:
        return False, f"Le programme plante : {type(e).__name__}."
    nom = c["appel"].split("(")[0]
    if "." in nom:
        if nom.split(".")[0] not in e2:
            return False, f"Il manque {nom.split('.')[0]}. Relis la consigne : il doit être créé dans le programme."
    elif not callable(e2.get(nom)):
        return False, f"Il manque une fonction appelée {nom}. Commence par : def {nom}(...):"
    vieux, sys.stdout = sys.stdout, io.StringIO()
    try:
        if c.get("avant"):
            try:
                exec(c["avant"], e2)
            except Exception as e:
                return False, f"J'ai préparé l'essai ({court_texte(c['avant'].splitlines()[-1])[:80]}), et le programme plante : {type(e).__name__} ({court_texte(str(e))[:80]})."
        try:
            donne = eval(c["appel"], e2)
        except Exception as e:
            if c.get("leve") and type(e).__name__ == c["leve"]:
                return True, ""
            if c.get("leve"):
                return False, f"J'ai essayé {c['appel']} : on attend une erreur {c['leve']}, mais la fonction lève {type(e).__name__}." + (" " + c["aide"] if c.get("aide") else "")
            return False, f"J'ai essayé {c['appel']}, et la fonction plante : {type(e).__name__} ({court_texte(str(e))[:80]})."
        if c.get("leve"):
            return False, f"J'ai essayé {c['appel']} : on attend que la fonction refuse avec raise {c['leve']}(...), mais elle renvoie {court(donne, 60)}." + (" " + c["aide"] if c.get("aide") else "")
        if "attendu" in c and not pareil(donne, c["attendu"]):
            if donne is None:
                return False, f"{nom} ne renvoie rien. Elle doit se terminer par return, avec le résultat."
            qui = "l'API répond" if nom == "demander" or nom.startswith("client.") else "la fonction renvoie"
            return False, f"J'ai essayé {(c['avant'] + ' puis ') if c.get('avant') else ''}{c['appel']} : on attend {c['attendu']!r}, mais {qui} {court(donne, 90)}." + (" " + c["aide"] if c.get("aide") else "")
        if "puis" in c:
            try:
                v = eval(c["puis"], e2)
            except Exception as e:
                return False, f"Après {c['appel']}, je n'arrive pas à lire {c['puis']} : {type(e).__name__} ({court_texte(str(e))[:80]})." + (" " + c["aide"] if c.get("aide") else "")
            if not pareil(v, c["puis_attendu"]):
                return False, f"Après {c['appel']}, {c['puis']} vaut {court(v, 60)}, mais on attend {c['puis_attendu']!r}." + (" " + c["aide"] if c.get("aide") else "")
    finally:
        sys.stdout = vieux
    return True, ""


EXEMPLE = re.compile(r"^\s*#\s*(?:-\s*)?([A-Za-z_]\w*\(.*\))\s*==\s*(.+?)\s*$")


def exemples_eleve(code, esp, ex):
    """La méthode en 4 étapes : les exemples que l'élève a écrits (# f(...) == résultat) deviennent des tests."""
    regle = ex.get("exemples_eleve")
    if not regle:
        return None
    nom, mini = regle["fonction"], regle.get("mini", 2)
    vus = [(m.group(1), m.group(2)) for m in map(EXEMPLE.match, code.split("\n")) if m and m.group(1).startswith(nom + "(")]
    if len(vus) < mini:
        return (f"À l'étape 3, écrire au moins {mini} exemples, chacun sur une ligne de commentaire : # {nom}(...) == résultat. "
                "Ils servent à réfléchir avant de coder, et l'appli les utilise pour tester la fonction.")
    vieux, sys.stdout = sys.stdout, io.StringIO()
    try:
        for i, (appel, res) in enumerate(vus, 1):
            try:
                attendu = eval(res, dict(esp))
            except Exception:
                return f"L'exemple n°{i} n'est pas lisible : après ==, écrire une valeur Python, par exemple 2, 9.5 ou [12, 25]."
            try:
                donne = eval(appel, esp)
            except Exception as e:
                return f"L'exemple n°{i} : {appel} fait planter la fonction ({type(e).__name__}). Le dessin rejoue cet appel.", appel
            if not pareil(donne, attendu):
                return (f"L'exemple n°{i} dit {appel} == {res}, mais la fonction renvoie {court(donne, 60)}. "
                        "Soit l'exemple est faux (refais le calcul à la main), soit la fonction se trompe : le dessin rejoue cet appel, avance ligne par ligne pour voir où."), appel
    finally:
        sys.stdout = vieux
    return None


def rejouer(r, code, appel, avant=""):
    """Rejoue l'appel qui a échoué, pour que le dessin montre ce qui se passe dans la fonction."""
    try:
        r2 = executer(code + "\n" + (avant + "\n" if avant else "") + "resultat_de_l_appel = " + appel)
        if r2["steps"]:
            r["steps"], r["lignes"], r["rejoue"] = r2["steps"], r2["lignes"], appel
    except Exception:
        pass


def corriger_valeurs(code, ex):
    """Vérifie les données de départ, puis chaque résultat, puis relance avec d'autres données."""
    r = executer(code)
    esp = r.get("_esp", {})
    fig = r.get("_fig")
    r = propre(r)
    att = ex["attendus"]
    r["objectifs"] = {n: n in esp and pareil(esp[n], v) for n, v in att.items()}
    bornes = ex.get("bornes", {})
    r["objectifs"].update({n: n in esp and dans_bornes(esp[n], b) for n, b in bornes.items()})
    for c in ex.get("appels", []):
        f = c["appel"].split("(")[0]
        if not any(k in c for k in ("avant", "puis", "leve", "neuf")):
            r["objectifs"][f] = r["objectifs"].get(f, True) and essayer(esp, c["appel"], c["attendu"])[0]

    conseil = juger_graphique(fig, ex["graphique"]) if ex.get("graphique") else None
    if ex.get("graphique"):
        r["objectifs"]["graphique"] = not conseil

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r

    if r["erreur"]:
        return rep(False, "Python s'est arrêté avant la fin. Lire l'explication de l'erreur, corrige et relancer.")
    if r["trop"]:
        return rep(False, "Le code fait trop d'étapes ou ne s'arrête jamais. Vérifier les boucles.")
    arbre = ast.parse(code, NOM)
    for f in ex.get("fichiers", []):
        if not any(isinstance(x, ast.Constant) and x.value == f for x in ast.walk(arbre)):
            return rep(False, f"Le programme doit utiliser {f}, écrit exactement comme ça." if "pyspark" in code else f"Le programme doit lire le fichier {f}, avec pd.read_csv.")
    for motif, message in ex.get("interdits", []):      # ce que les scores ne montrent pas : une fuite de données
        if re.search(motif, code):
            return rep(False, message)
    for motif, message in ex.get("requis", []):         # un réglage qui doit être écrit, comme restore_best_weights=True
        if not re.search(motif, code):
            return rep(False, message)
    for nom, v in ex["entrees"].items():
        n = affectation(arbre, nom)
        if n is not None and nom in ex.get("numpy", []):
            if not (isinstance(n.value, ast.Call) and getattr(n.value.func, "attr", "") == "array" and n.value.args):
                return rep(False, f"{nom} est une simple liste. Pour calculer sur toutes les cases d'un coup, écrire : {nom} = np.array({v!r})")
            n = ast.Assign(n.targets, n.value.args[0])
        if n is None:
            return rep(False, f"Il manque {nom}. Commence par : {nom} = {v!r}")
        try:
            donne = ast.literal_eval(n.value)
        except ValueError:
            return rep(False, f"Au départ, {nom} doit valoir directement {v!r}.")
        if not pareil(donne, v):
            if isinstance(donne, str) and isinstance(v, (int, float)):
                return rep(False, f"{nom} contient le texte {donne!r}, pas un nombre. Enlever les guillemets.")
            return rep(False, f"Au départ, {nom} doit valoir {v!r}. Ici, il vaut {court(donne)}.")
    pb = exemples_eleve(code, esp, ex)       # tes exemples d'abord : ce sont tes propres tests
    if pb:
        if isinstance(pb, tuple):
            rejouer(r, code, pb[1])
            pb = pb[0]
        return rep(False, pb)
    for c in ex.get("appels", []):           # les fonctions d'abord : les variables en dépendent
        ok, pb = essayer_plus(code, esp, c)
        if not ok:
            f = c["appel"].split("(")[0]
            r["objectifs"][f] = False
            if callable(esp.get(f.split(".")[0])) and "\n" not in c.get("avant", ""):
                rejouer(r, code, c["appel"], c.get("avant", ""))
                pb += " Le dessin rejoue cet appel."
            return rep(False, pb)
    for nom, v in att.items():
        if nom not in esp:
            return rep(False, f"Il manque une variable appelée {nom}.")
        if not pareil(esp[nom], v):
            for f in ex["erreurs"]:
                if f["nom"] == nom and pareil(esp[nom], f["valeur"]):
                    return rep(False, f["message"])
            if dire(esp[nom]) == dire(v):
                return rep(False, f"{nom} a la bonne taille, mais pas les bonnes valeurs. Avancer ligne par ligne et chercher où ça part de travers.")
            return rep(False, f"{nom} vaut {dire(esp[nom])}, mais on attend {dire(v)}. Avance ligne par ligne et cherche où ça part de travers.")
    for nom, cles in ex.get("cles", {}).items():
        if nom not in esp:
            return rep(False, f"Il manque une variable appelée {nom}.")
        donne = [list(k) if isinstance(k, tuple) else k for k in esp[nom]] if isinstance(esp[nom], dict) else None
        if donne != cles:
            return rep(False, f"{nom} devrait contenir {len(cles)} entrées : {', '.join(map(str, cles))}. Ici : {', '.join(map(str, donne)) if donne else 'rien'}.")
    if ex.get("keras"):
        pb = verifier_keras(esp, ex["keras"])
        if pb:
            return rep(False, pb)
    for nom, b in bornes.items():
        if nom not in esp:
            return rep(False, f"Il manque une variable appelée {nom}.")
        if not dans_bornes(esp[nom], b):
            v = simple(esp[nom])
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                return rep(False, f"{nom} doit être un nombre. Ici, il vaut {dire(esp[nom])}.")
            return rep(False, ex.get("hors_bornes", {}).get(nom) or f"{nom} vaut {v:.3f}, mais on attend un résultat entre {b[0]} et {b[1]}. Vérifie les réglages.")
    if conseil:
        return rep(False, conseil)
    for cas in ex["autres"]:
        a = ast.parse(code, NOM)
        for nom, v in cas["entrees"].items():
            n = affectation(a, nom)
            neuf = ast.parse(repr(v), mode="eval").body
            for x in ast.walk(neuf):
                ast.copy_location(x, n)
            if nom in ex.get("numpy", []):
                n.value.args[0] = neuf
            else:
                n.value = neuf
        for x in ast.walk(a):
            if isinstance(x, ast.Constant) and isinstance(x.value, str) and x.value in cas.get("fichiers", {}):
                x.value = cas["fichiers"][x.value]
        r2 = executer(code, a)
        for nom, v in cas["attendus"].items():
            donne = r2.get("_esp", {}).get(nom)
            if r2["erreur"] or not pareil(donne, v):
                r["objectifs"][nom] = False
                depart = ", ".join(f"{k} = {x!r}" for k, x in cas["entrees"].items())
                fin = "le code plante" if r2["erreur"] else f"{nom} vaut {dire(donne)}"
                if cas.get("fichiers"):
                    return rep(False, f"C'est juste avec ce fichier, mais pas avec un autre. Sur mon fichier d'essai, on attend {nom} = {dire(v)}, et {fin}. Calcule le résultat à partir du tableau, sans l'écrire à la main.")
                return rep(False, f"C'est juste avec ces valeurs, mais pas avec d'autres. Quand je mets {depart}, on attend {nom} = {v!r}, et {fin}. " + ("Relire les conditions." if any(isinstance(x, ast.If) for x in ast.walk(arbre)) else "Utiliser les variables plutôt qu'un résultat écrit à la main."))
        if cas.get("graphique") and juger_graphique(r2.get("_fig"), cas["graphique"]):
            r["objectifs"]["graphique"] = False
            return rep(False, "Le graphique est juste avec ce fichier, mais pas avec un autre. Lui donner les variables, pas des valeurs écrites à la main.")
    for nom in ex["affiche"]:
        v = att.get(nom, ex["entrees"].get(nom, nom))
        if nom in bornes and isinstance(simple(esp.get(nom)), (int, float)):
            x = float(simple(esp[nom]))      # un score s'affiche arrondi, ou en pourcentage
            vu = any(abs(float(t) - x) < 0.006 or abs(float(t) - 100 * x) < 0.6 for t in re.findall(r"-?\d+(?:\.\d+)?", r["sortie"]))
        elif type(esp.get(nom)).__name__ == "Timestamp":
            vu = str(esp[nom]) in r["sortie"] or str(esp[nom])[:10] in r["sortie"]
        elif nom in esp and type(esp[nom]).__module__.split(".")[0] in ("pandas", "numpy") and getattr(esp[nom], "ndim", 0):
            vu = str(esp[nom]) in r["sortie"] or str(simple(esp[nom])) in r["sortie"]
        elif isinstance(v, (int, float)):
            vu = any(abs(float(t) - v) < 0.51 for t in re.findall(r"-?\d+(?:\.\d+)?", r["sortie"]))
        else:
            vu = str(v) in r["sortie"]
        if not vu and "pyspark" in code and nom not in att:
            return rep(False, "Le tableau est juste. Il reste à montrer ses lignes : print affiche seulement sa description. Quelle action de Spark montre les lignes ?")
        if not vu:
            return rep(False, f"Le résultat est juste. Il reste à l'afficher avec print{'.' if nom not in att else '(' + nom + ').'}")
    return rep(True, ex["bravo"])


def dans_bornes(v, b):
    v = simple(v)
    return isinstance(v, (int, float)) and not isinstance(v, bool) and b[0] <= v <= b[1]


def verifier_keras(esp, k):
    """Vérifie l'architecture d'un réseau Keras : ses couches, sa perte, et qu'il a bien été entraîné.
    Les scores ne sont pas comparés au chiffre près : ils changent un peu d'un ordinateur à l'autre."""
    nom = k.get("modele", "model")
    m = esp.get(nom)
    if m is None or not hasattr(m, "layers"):
        return f"Il manque le réseau : une variable appelée {nom}, créée avec keras.Sequential."
    def decrire(c):
        return c[0] + (f"({c[1]}" + (f", activation=\"{c[2]}\"" if c[2] else "") + ")" if c[1] is not None else (f"({c[2]})" if c[2] is not None else ""))
    vu = []
    for c in m.layers:
        act = getattr(c, "activation", None)
        unites = getattr(c, "units", None)
        if unites is None:
            unites = getattr(c, "filters", None)        # Conv2D : le nombre de filtres
        vu.append([type(c).__name__, unites, getattr(c, "rate", None) if type(c).__name__ == "Dropout" else (getattr(act, "__name__", None) if act is not None else None)])
    voulu = k["couches"]
    texte = " puis ".join(decrire(c) for c in voulu)
    if len(vu) != len(voulu):
        return f"Le réseau a {len(vu)} couche{'s' if len(vu) > 1 else ''} (sans compter Input), on en attend {len(voulu)} : {texte}."
    for i, (a, b) in enumerate(zip(vu, voulu), 1):
        if a[0] != b[0]:
            return f"La couche {i} est une couche {a[0]}, on attend {decrire(b)}."
        if b[1] is not None and a[1] != b[1]:
            return f"La couche {i} a {a[1]} {'filtres' if b[0].startswith('Conv') else 'neurones'}, on en attend {b[1]}."
        if b[2] is not None and a[2] != b[2]:
            if b[0] == "Dropout":
                return f"La couche {i} éteint une part {a[2]} des neurones, on attend {b[2]}."
            return f"La couche {i} utilise l'activation {a[2]}, on attend {b[2]}." + (" Sans activation, Dense calcule une simple somme pondérée (linear)." if a[2] == "linear" else "")
    if getattr(m, "optimizer", None) is None or getattr(m, "loss", None) is None:
        return "Le réseau n'est pas compilé : il manque model.compile(loss=..., optimizer=...)."
    perte = m.loss if isinstance(m.loss, str) else getattr(m.loss, "name", type(m.loss).__name__)
    if k.get("perte") and perte != k["perte"]:
        return f"La perte choisie est {perte}, on attend {k['perte']}."
    if k.get("optimiseur"):
        o = type(m.optimizer).__name__.lower()
        if o != k["optimiseur"].lower():
            return f"L'optimiseur est {type(m.optimizer).__name__}, on attend {k['optimiseur']}."
    try:
        n = int(m.optimizer.iterations)
    except Exception:
        n = 1
    if n == 0:
        return "Le réseau n'est pas entraîné : il manque model.fit(...)."
    return None


def corriger_modele(code, ex):
    """Corrige une leçon de modèle : compare chaque étape avec celle de la solution."""
    r = executer(code)
    esp, j = r.get("_esp", {}), r.get("_j")
    r = propre(r)

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r

    if r["erreur"]:
        return rep(False, "Python s'est arrêté avant la fin. Lire l'explication de l'erreur, corrige et relancer.")
    if r["trop"]:
        return rep(False, "Le code fait trop d'étapes ou ne s'arrête jamais. Vérifier les boucles.")
    if not j or not j.split:
        return rep(False, "Il manque la séparation des données. Utiliser train_test_split pour garder des lignes de test.")
    r0 = executer(ex["solution"])
    ref, bon = r0["_j"], r0["_esp"]
    idx, s, attendu = dessins.index, j.split, ref.split
    noms = ex.get("resultats", ["erreur"])
    r["objectifs"] = {n: n in esp and proche(esp[n], bon[n]) for n in noms}
    X, Xb, cible = dessins.colonnes(s["Xa"]), dessins.colonnes(attendu["Xa"]), attendu["ya"].name
    if X and cible in X:
        return rep(False, f"X contient la colonne {cible}, c'est-à-dire la réponse. Le modèle n'a plus rien à deviner : l'enlever.")
    if X != Xb:
        if X and Xb and all(any(c == x or c.startswith(x + "_") for x in Xb) for c in X):
            return rep(False, f"On a transformé X avant de séparer. Garder X = df[[{', '.join(repr(c) for c in Xb)}]] tel quel, et faire l'encodage dans un Pipeline : il n'apprend que sur l'entraînement.")
        return rep(False, f"X doit contenir seulement : {', '.join(Xb)}.")
    if getattr(s["ya"], "name", cible) != cible:
        return rep(False, f"On prédit « {s['ya'].name} », mais on demande de prédire « {cible} ».")
    if len(s["Xa"]) + len(s["Xt"]) != len(attendu["Xa"]) + len(attendu["Xt"]):
        return rep(False, "On n'utilise pas le bon fichier. Relire la consigne.")
    if idx(s["Xt"]) != idx(attendu["Xt"]):
        return rep(False, "Ajouter random_state dans train_test_split : le tirage sera le même à chaque fois, et je pourrai vérifier." if s["graine"] is None
                   else f"La séparation n'est pas celle demandée. Utiliser {ex.get('split', 'test_size=0.3 et random_state=0')}.")
    if ref.fit:
        if not j.fit:
            return rep(False, "Le modèle est encore vide. Il manque fit avec les données d'entraînement.")
        veut, a = type(ref.fit["modele"]).__name__, type(j.fit["modele"]).__name__
        if len(noms) < 3 and a != veut:
            return rep(False, f"On utilise {a}, mais on demande {veut}.")
        if idx(j.fit["X"]) == idx(s["Xt"]):
            return rep(False, "Le modèle apprend sur les données de test. Il doit apprendre sur X_train et y_train.")
        if idx(j.fit["X"]) != idx(s["Xa"]):
            return rep(False, "Le modèle apprend sur toutes les lignes, test compris : il a déjà vu les réponses, donc le résultat ne prouve rien. Lui donner seulement X_train et y_train.")
    if ref.predict:
        if not j.predict:
            pa = getattr(j, "predit_avant", None)
            if pa:
                ou = f" (ligne {pa['fit']})" if pa.get("fit") else ""
                return rep(False, f"On entraîne de nouveau le modèle après avoir prédit{ou} : les prédictions viennent de l'ancien modèle. Supprimer ce deuxième fit, ou refais predict après lui.")
            return rep(False, "Le modèle a appris. Il manque ses prédictions sur X_test.")
        if idx(s["Xt"]) not in j.vus:
            return rep(False, "On teste le modèle sur des lignes qu'il connaît déjà. Utiliser X_test.")
    if ref.erreur and ref.erreur["nom"] == "mean_absolute_error" and "mean_absolute_error" not in j.mesures:
        return rep(False, "Les prédictions sont là. Il reste à mesurer l'erreur avec mean_absolute_error(y_test, y_pred).")
    for n in noms:
        if n not in esp:
            return rep(False, f"Il manque une variable appelée {n}.")
        if not proche(esp[n], bon[n]):
            aide = ex.get("aides", {}).get(n, "Avancer ligne par ligne et vérifier qu'on compare y_test avec les prédictions sur X_test.")
            return rep(False, f"{n} vaut {court(esp[n])}, mais on attend {court(bon[n])}. {aide}")
    for n in ex.get("affiche", noms[:1]):
        v = bon[n]
        vu = v in r["sortie"] if isinstance(v, str) else any(abs(float(t) - v) < (0.51 if abs(v) > 2 else 0.006) for t in re.findall(r"\d+(?:\.\d+)?", r["sortie"]))
        if not vu:
            return rep(False, f"Le calcul est juste. Il reste à afficher {n} avec print.")
    return rep(True, ex["bravo"])


def corriger_calcul(code, ex):
    """Compare les résultats d'un calcul écrit à la main avec ceux de la solution."""
    r = executer(code)
    esp = r.get("_esp", {})
    r = propre(r)

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r

    if r["erreur"]:
        return rep(False, "Python s'est arrêté avant la fin. Lire l'explication de l'erreur, corrige et relancer.")
    if r["trop"]:
        return rep(False, "Le code fait trop d'étapes ou ne s'arrête jamais. Vérifier les boucles.")
    for mot, t in ex.get("contient", []):
        if mot not in code:
            return rep(False, t)
    bon, marge = executer(ex["solution"])["_esp"], ex.get("marge", 1e-6)
    for n in ex["resultats"]:
        if n not in esp:
            return rep(False, f"Il manque une variable appelée {n}.")
        try:
            ok = abs(float(esp[n]) - float(bon[n])) <= marge
        except (TypeError, ValueError):
            ok = False
        if not ok:
            return rep(False, f"{n} vaut {court(esp[n])}, mais on attend {'environ ' if marge > 0.01 else ''}{court(bon[n])}. {ex['aides'].get(n, 'Avancer pas à pas et comparer avec la leçon.')}")
    for n in ex["resultats"]:
        v = float(esp[n])
        if not any(abs(float(t) - v) < 0.06 for t in re.findall(r"-?\d+(?:\.\d+)?", r["sortie"])):
            return rep(False, f"Le calcul est juste. Il reste à afficher {n} avec print.")
    return rep(True, ex["bravo"])


def corriger_groupes(code, ex):
    """Corrige une leçon où l'on cherche des groupes : il n'y a ni réponse connue, ni test."""
    r = executer(code)
    esp, j = r.get("_esp", {}), r.get("_j")
    r = propre(r)

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r

    if r["erreur"]:
        return rep(False, "Python s'est arrêté avant la fin. Lire l'explication de l'erreur, corrige et relancer.")
    if r["trop"]:
        return rep(False, "Le code fait trop d'étapes ou ne s'arrête jamais. Vérifier les boucles.")
    r0 = executer(ex["solution"])
    ref, bon, noms = r0["_j"], r0["_esp"], ex["resultats"]
    r["objectifs"] = {n: n in esp and proche(esp[n], bon[n]) for n in noms}
    if not j or not j.fit:
        return rep(False, "Aucun modèle n'a encore cherché de groupes. Il manque fit(X).")
    X, Xb = dessins.colonnes(j.fit["X"]), dessins.colonnes(ref.fit["X"])
    if X != Xb and (X is None or Xb is None):
        return rep(False, "Le modèle n'a pas reçu les bonnes données. Lui donner les colonnes mises à l'échelle avec StandardScaler." if Xb is None else "Donner au modèle le tableau X, avec ses colonnes.")
    if X != Xb:
        return rep(False, f"X doit contenir seulement : {', '.join(Xb)}." if set(X or []) != set(Xb) else f"Mettre les colonnes dans cet ordre : {', '.join(Xb)}.")
    if len(j.fit["X"]) != len(ref.fit["X"]):
        return rep(False, "On n'utilise pas le bon fichier. Relire la consigne.")
    veut, a = type(ref.fit["modele"]).__name__, type(j.fit["modele"]).__name__
    if a != veut:
        return rep(False, f"On utilise {a}, mais on demande {veut}.")
    for n in noms:
        if n not in esp:
            return rep(False, f"Il manque une variable appelée {n}.")
        if not proche(esp[n], bon[n]):
            return rep(False, f"{n} vaut {court(esp[n])}, mais on attend {court(bon[n])}. {ex.get('aides', {}).get(n, 'Vérifier les réglages du modèle.')}")
    for n in ex.get("affiche", noms[:1]):
        v = bon[n]
        if isinstance(v, (list, str)):
            vu = str(v) in r["sortie"]
        else:
            vu = any(abs(float(t) - v) < 0.006 for t in re.findall(r"-?\d+(?:\.\d+)?", r["sortie"]))
        if not vu:
            return rep(False, f"Le calcul est juste. Il reste à afficher {n} avec print.")
    return rep(True, ex["bravo"])


def proche(a, b):
    if isinstance(b, list):
        return isinstance(a, (list, tuple)) and len(a) == len(b) and all(proche(x, y) for x, y in zip(a, b))
    if isinstance(b, str) or isinstance(a, str):
        return a == b
    try:
        return abs(float(a) - float(b)) < 1e-6
    except (TypeError, ValueError):
        return False


if __name__ == "__main__":
    demande = json.load(sys.stdin)
    if demande.get("etapes_max"):
        MAX = min(int(demande["etapes_max"]), 6000)
    if (demande.get("exercice") or {}).get("tests_py"):
        resultat = moteur_pytest.corriger(demande["code"], demande["exercice"], demande.get("pytest"))
    elif not demande.get("exercice") and "pytest" in demande:
        resultat = moteur_pytest.executer(demande["code"], demande.get("pytest"))
    elif (demande.get("exercice") or {}).get("terminal"):
        resultat = moteur_terminal.corriger(demande["code"], demande["exercice"], demande.get("terminal"))
    elif not demande.get("exercice") and "terminal" in demande:
        resultat = moteur_terminal.executer(demande["code"], demande.get("terminal"))[0]
    elif (demande.get("exercice") or {}).get("git"):
        resultat = moteur_git.corriger(demande["code"], demande["exercice"], demande.get("git"))
    elif not demande.get("exercice") and ("git" in demande or moteur_git.est_git(demande["code"])):
        resultat = moteur_git.executer(demande["code"], demande.get("git"))[0]
    elif (demande.get("exercice") or {}).get("docker"):
        resultat = moteur_docker.corriger(demande["code"], demande["exercice"], demande.get("docker"))
    elif not demande.get("exercice") and (moteur_docker.est_docker(demande["code"]) or demande.get("docker")):
        resultat = moteur_docker.executer(demande["code"], demande.get("docker"))[0]
    elif (demande.get("exercice") or {}).get("sql"):
        resultat = moteur_sql.corriger(demande["code"], demande["exercice"])
    elif not demande.get("exercice") and moteur_sql.est_sql(demande["code"]):
        resultat = moteur_sql.executer(demande["code"])[0]
    elif demande.get("exercice"):
        resultat = corriger(demande["code"], demande["exercice"])
    else:
        resultat = propre(executer(demande["code"]))
    print(json.dumps(resultat))
