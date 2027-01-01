"""PySpark dans les leçons : démarre Spark sur cet ordinateur, et prépare le dessin
des partitions et du plan. Spark a besoin de Java : le paquet jdk4py en fournit un
dans le dossier .venv, sans rien installer ailleurs."""
import ast
import os
import sys

ACTIONS = {"show", "count", "collect", "toPandas", "first", "head", "take", "tail", "isEmpty"}
VOYAGES = {"orderBy", "sort", "repartition", "dropDuplicates", "distinct", "groupBy", "join"}
_vus, _parts, _remplis, _fenetres = {}, {}, set(), {}


def preparer():
    """À faire avant que le code de l'élève n'importe pyspark."""
    try:
        import jdk4py
        os.environ["JAVA_HOME"] = str(jdk4py.JAVA_HOME)
    except ImportError:
        pass                                    # on essaie alors le Java de l'ordinateur
    os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"
    os.environ["PYSPARK_PYTHON"] = os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
    reglages = {"spark.ui.enabled": "false", "spark.sql.shuffle.partitions": "3",
                # Spark réunit tout seul les petites partitions, et copie tout seul les petits tableaux : on l'en empêche, pour les voir
                "spark.sql.adaptive.coalescePartitions.enabled": "false", "spark.sql.autoBroadcastJoinThreshold": "-1", "spark.driver.host": "127.0.0.1",
                "spark.driver.bindAddress": "127.0.0.1", "spark.ui.showConsoleProgress": "false", "spark.log.level": "ERROR",
                "spark.sql.warehouse.dir": os.path.join(os.path.dirname(os.path.abspath(__file__)), ".venv", "spark")}
    os.environ["PYSPARK_SUBMIT_ARGS"] = "--master local[3] " + " ".join(f'--conf "{k}={v}"' for k, v in reglages.items()) + " pyspark-shell"


def est_df(v):
    return type(v).__name__ == "DataFrame" and type(v).__module__.startswith("pyspark")


def case(x):
    if x is None:
        return "null"
    return f"{x:.4g}" if isinstance(x, float) else str(x)[:24]


def tableau(df):
    """Toutes les lignes, dans l'ordre où Spark les donne, pour les comparer avec la solution."""
    if id(df) not in _vus:
        lignes = df.limit(500).collect()
        _vus[id(df)] = (df, {c: [l[i] for l in lignes] for i, c in enumerate(df.columns)})
    return _vus[id(df)][1]


def photo(df):
    types = {"string": "texte", "int": "nombre", "bigint": "nombre", "double": "nombre", "boolean": "vrai/faux", "date": "date"}
    return {"t": "modèle", "v": "DataFrame Spark", "etat": "colonnes : " + ", ".join(f"{c} ({types.get(t, t)})" for c, t in df.dtypes[:10])}


def partitions(df):
    """Les lignes de chaque partition. Spark fait ce calcul en plus, seulement pour le dessin."""
    if id(df) in _parts:
        return _parts[id(df)][1]
    from pyspark.sql import functions as F
    res = None
    # on compte d'abord, à part : mettre une limite dans la lecture changerait les partitions
    if df.limit(121).count() <= 120:
        lignes = df.select("*", F.spark_partition_id().alias("_p")).collect()
        n = min(12, max([df.rdd.getNumPartitions()] + [l[-1] + 1 for l in lignes]))
        res = [[[case(x) for x in l[:-1]] for l in lignes if l[-1] == p] for p in range(n)]
    _parts[id(df)] = (df, res)
    return res


def chaine(n):
    """colis.filter(...).count() : le nom de départ, puis la suite des opérations."""
    ops = []
    while True:
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
            arg = ", ".join([ast.unparse(a) for a in n.args] + [f"{k.arg}={ast.unparse(k.value)}" for k in n.keywords])
            ops.append([n.func.attr, arg if len(arg) < 64 else arg[:62] + "…"])
            n = n.func.value
        elif isinstance(n, ast.Attribute):
            ops.append([n.attr, None])
            n = n.value
        else:
            return (n.id if isinstance(n, ast.Name) else None), ops[::-1]


def texte(o):
    return o[0] + (f"({o[1]})" if o[1] is not None else "")


def voyage_des_groupes(src, cle, q):
    """Les lignes rangées comme Spark le fait avant un groupBy : toutes celles d'une même clé au même endroit."""
    d = partitions(src.repartition(3, cle))
    return {"parts": d, "origine": origines(q, src.columns, d, src.columns)}


def origines(q, cq, p, cp):
    """Pour chaque ligne de p, le numéro de la partition de q d'où elle vient, ou rien si on ne sait pas."""
    cle = cq[0]
    if cle not in cp:
        return None
    k = cp.index(cle)
    return [[next((i for i, s in enumerate(q) if any(x[0] == l[k] for x in s)), None) for l in b] for b in p]


def memoire(plan):
    """Après cache(), la première action remplit la mémoire, et les suivantes en repartent."""
    if "cache()" not in plan:
        return None
    i = len(plan) - plan[::-1].index("cache()")
    deja = tuple(plan[:i]) in _remplis
    _remplis.add(tuple(plan[:i]))
    return [i, deja]


# ---------- Les fenêtres : quelles lignes regarde chaque ligne ----------
def _nom_col(a):
    """("prix", False) pour "prix" ou F.col("prix") ; True quand la colonne est rangée en descendant."""
    if isinstance(a, ast.Constant) and isinstance(a.value, str):
        return a.value, False
    if isinstance(a, ast.Call) and isinstance(a.func, ast.Attribute):
        if a.func.attr.startswith(("desc", "asc")) and not a.args:
            n = _nom_col(a.func.value)
            return (n[0], a.func.attr.startswith("desc")) if n else None
        if a.func.attr in ("col", "column", "desc", "asc") and a.args and isinstance(a.args[0], ast.Constant):
            return a.args[0].value, a.func.attr == "desc"
    return None


def _borne(a):
    if isinstance(a, ast.Attribute):
        return {"unboundedPreceding": -10 ** 9, "unboundedFollowing": 10 ** 9, "currentRow": 0}.get(a.attr)
    try:
        return int(ast.literal_eval(a))
    except Exception:
        return None


def _spec(a, vus=()):
    """Les groupes, l'ordre et le cadre d'une fenêtre, même définie quelques lignes plus haut."""
    d = {"part": [], "ordre": [], "rows": None}
    for x in ast.walk(a):
        if isinstance(x, ast.Name) and x.id in _fenetres and x.id not in vus:
            b = _spec(_fenetres[x.id], vus + (x.id,))
            d = {k: d[k] or b[k] for k in d}
    for x in ast.walk(a):
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute):
            if x.func.attr == "partitionBy":
                d["part"] = [c for c in map(_nom_col, x.args) if c]
            elif x.func.attr == "orderBy":
                d["ordre"] = [c for c in map(_nom_col, x.args) if c]
            elif x.func.attr == "rowsBetween" and len(x.args) == 2:
                d["rows"] = (_borne(x.args[0]), _borne(x.args[1]))
    return d


def _cadre(fn, f, valeurs, k, sp):
    n = len(valeurs)
    if fn in ("lag", "lead"):
        pas = 1
        if len(f.args) > 1:
            try:
                pas = int(ast.literal_eval(f.args[1]))
            except Exception:
                pass
        i = k - pas if fn == "lag" else k + pas
        return [i] if 0 <= i < n else []
    if fn in ("row_number", "rank", "dense_rank", "percent_rank", "cume_dist", "ntile"):
        return list(range(k + 1))
    if sp["rows"] and None not in sp["rows"]:
        a, b = sp["rows"]
        return list(range(max(0, k + a), min(n - 1, k + b) + 1))
    if sp["ordre"]:                 # par défaut : du début du groupe jusqu'aux lignes à égalité avec celle-ci
        return [i for i in range(n) if i <= k or valeurs[i] == valeurs[k]]
    return list(range(n))


def dessin_fenetre(appel, res):
    """withColumn("nom", … .over(fenêtre)) : les lignes rangées par groupe, et celles que regarde chaque ligne."""
    from pyspark.sql import functions as F
    nom, expr = appel.args[0].value, appel.args[1]
    over = next((x for x in ast.walk(expr) if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr == "over" and x.args), None)
    if over is None or res.limit(61).count() > 60:
        return None
    f = over.func.value
    fn = f.func.attr if isinstance(f, ast.Call) and isinstance(f.func, ast.Attribute) else ""
    sp, cols = _spec(over.args[0]), res.columns
    tri = [F.col(c) for c, _ in sp["part"]] + [F.col(c).desc() if d else F.col(c) for c, d in sp["ordre"]]
    lignes = (res.orderBy(*tri) if tri else res).collect()
    args = [x.value for x in ast.walk(f) if isinstance(x, ast.Constant) and isinstance(x.value, str)]
    montre = []
    for c in [cols[0]] + [c for c, _ in sp["part"]] + [c for c, _ in sp["ordre"]] + args + [nom]:
        if c in cols and c not in montre:
            montre.append(c)
    idx = [cols.index(c) for c in montre]
    pk = [cols.index(c) for c, _ in sp["part"] if c in cols]
    ok = [cols.index(c) for c, _ in sp["ordre"] if c in cols]
    groupes = []
    for l in lignes:
        cle = tuple(l[i] for i in pk)
        if not groupes or groupes[-1][0] != cle:
            groupes.append((cle, []))
        groupes[-1][1].append(l)
    rows, vue, coupes = [], [], []
    for _, g in groupes:
        debut = len(rows)
        coupes.append(debut)
        valeurs = [tuple(l[i] for i in ok) for l in g]
        for k, l in enumerate(g):
            rows.append([case(l[i]) for i in idx])
            vue.append([debut + i for i in _cadre(fn, f, valeurs, k, sp)])
    texte = ast.unparse(expr)
    return {"t": "sql", "dans": None, "genre": "fenetre", "cols": montre, "rows": rows, "vue": vue, "coupes": coupes,
            "f": texte if len(texte) < 110 else texte[:108] + "…", "n": len(rows)}


def dessin(n, avant, apres, plans):
    """Ce que la ligne ajoute au plan, ou ce qu'elle fait calculer."""
    nom = n.targets[0].id if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else None
    res = apres.get(nom) if nom else None
    if nom and type(res).__name__ == "WindowSpec":
        _fenetres[nom] = n.value
    if est_df(res):
        base, ops = chaine(n.value)
        src = avant.get(base)
        if est_df(src):
            debut = plans.get(base, [])
        elif ops and ops[-1][0] == "sql":
            debut, src = [], None
            t = next((x.value for x in ast.walk(n.value) if isinstance(x, ast.Constant) and isinstance(x.value, str)), "")
            mots = t.replace(",", " ").split()
            vue = next((mots[i + 1] for i, m in enumerate(mots[:-1]) if m.upper() == "FROM"), "")
            debut = plans.get(vue, [])
            ops = [["sql", " ".join(t.split())]]
        else:
            debut, src = [], None
            ops = [["lire", ops[-1][1].split(",")[0].strip("'\"") if ops and ops[-1][1] else ""]]
        plans[nom] = debut + [texte(o) for o in ops]
        app = next((x for x in ast.walk(n.value) if isinstance(x, ast.Call) and getattr(x.func, "attr", "") == "withColumn" and len(x.args) == 2
                    and isinstance(x.args[0], ast.Constant) and ".over(" in ast.unparse(x.args[1])), None)
        if app is not None:
            try:
                w = dessin_fenetre(app, res)
                if w:
                    return w
            except Exception:
                pass
        faits, p = {o[0] for o in ops}, partitions(res)
        if p is None:
            return None
        d = {"t": "spark", "nom": nom, "plan": plans[nom], "neufs": len(ops), "action": None, "cols": res.columns, "parts": p, "neuves": [], "source": None}
        q = partitions(src) if src is not None else None
        if q:
            if faits <= {"filter", "where", "dropna"} and src.columns == res.columns and len(p) == len(q):
                # un filtre garde l'ordre : on retrouve chaque ligne gardée dans sa partition de départ
                marques = []
                for avant_p, apres_p in zip(q, p):
                    reste, m = list(apres_p), []
                    for l in avant_p:
                        m.append(bool(reste) and reste[0] == l)
                        if m[-1]:
                            reste.pop(0)
                    marques.append(m)
                d["parts"], d["garde"] = q, marques
            elif faits & (VOYAGES | {"coalesce"}):
                d["source"], d["cols_source"] = q, src.columns
                d["origine"] = origines(q, src.columns, p, res.columns)
                d["shuffle"] = bool(faits & VOYAGES)
                appel = next((x for x in ast.walk(n.value) if isinstance(x, ast.Call) and getattr(x.func, "attr", "") in ("groupBy", "join")), None)
                if "groupBy" in faits and appel.args and isinstance(appel.args[0], ast.Constant):
                    d["groupe"] = {"cle": appel.args[0].value, **voyage_des_groupes(src, appel.args[0].value, q)}
                    d["origine"] = None
                if "join" in faits:
                    copie = "broadcast" in ast.unparse(appel)
                    nom2 = next((x.id for x in ast.walk(appel.args[0]) if isinstance(x, ast.Name) and est_df(avant.get(x.id))), None)
                    d["droite"] = {"nom": nom2, "copie": copie, "cols": avant[nom2].columns, "parts": partitions(avant[nom2])}
                    d["shuffle"] = not copie
            else:
                d["neuves"] = [c not in src.columns or (len(p) == len(q) and [[l[res.columns.index(c)] for l in b] for b in p] != [[l[src.columns.index(c)] for l in b] for b in q]) for c in res.columns]
        return d
    for x in ast.walk(n):
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute):
            base, ops = chaine(x)
            if x.func.attr == "cache" and est_df(avant.get(base)) and isinstance(n, ast.Expr):
                plans[base] = plans.get(base, []) + ["cache()"]
                p = partitions(avant[base])
                return {"t": "spark", "nom": base, "plan": plans[base], "neufs": 1, "action": None, "cols": avant[base].columns, "parts": p, "neuves": [], "source": None} if p else None
            ecrit = base and any(o[0] == "write" for o in ops) and x is getattr(n, "value", None)
            if ecrit:
                ops = [["write", None]]
            elif x.func.attr not in ACTIONS:
                continue
            if base and est_df(avant.get(base)):
                p = partitions(avant[base])
                avant_action = [texte(o) for o in ops[:next(i for i, o in enumerate(ops) if o[0] in ACTIONS or ecrit)]]
                return p is not None and {"t": "spark", "nom": base, "plan": plans.get(base, []) + avant_action, "neufs": 0, "action": "write" if ecrit else x.func.attr, "memoire": memoire(plans.get(base, []) + avant_action), "cols": avant[base].columns,
                                          "parts": p, "neuves": [], "source": None} or None
    return None


def erreur(e):
    """L'explication en français des erreurs propres à Spark, ou rien."""
    m, t = str(e), type(e).__name__
    if "JAVA_GATEWAY_EXITED" in m or "Java gateway process exited" in m:
        return "Spark n'a pas pu démarrer Java. Arrêter l'application, la relancer (lancer.sh ou lancer.bat), et si ça continue, copie ce message à Claude."
    if "winutils" in m or "HADOOP_HOME" in m or ("NativeIO$Windows" in m):
        return "Sous Windows, Spark a besoin d'un petit outil en plus (winutils) pour écrire des fichiers. Le plus simple : lancer l'application avec Docker (voir le LISEZMOI), où tout est prêt. Lire et calculer marche sans."
    if "UNRESOLVED_COLUMN" in m:
        return "Cette colonne n'existe pas. Le message propose les noms les plus proches. Spark vérifie les noms tout de suite, même s'il n'a encore rien calculé."
    if "ORDER_SPEC" in m or "requires window to be ordered" in m:
        return "Cette fonction classe les lignes, donc sa fenêtre doit dire dans quel ordre : ajouter .orderBy(…) à la fenêtre."
    if "WINDOW_FUNCTION_WITHOUT_OVER" in m or "requires an OVER clause" in m:
        return "Cette fonction a besoin d'une fenêtre : ajouter .over(fenetre) juste après elle."
    if "USING_COLUMN" in m:
        return "Cette colonne n'existe pas dans les deux tableaux. La clé d'une jointure doit porter le même nom des deux côtés."
    if "TABLE_OR_VIEW_NOT_FOUND" in m:
        return "Cette table n'existe pas pour SQL. Vérifier le nom donné à createOrReplaceTempView : c'est lui qu'il faut écrire après FROM."
    if "MISSING_AGGREGATION" in m or "MISSING_GROUP_BY" in m:
        return "Avec GROUP BY, chaque colonne de SELECT doit être soit la colonne du groupe, soit un calcul comme AVG ou SUM."
    if "PARSE_SYNTAX_ERROR" in m:
        return "Spark n'arrive pas à lire le SQL. Vérifier les virgules et l'ordre : SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY."
    if "'GroupedData'" in m:
        return "groupBy ne donne pas encore un tableau : il faut dire quoi calculer pour chaque groupe, avec .agg(…)."
    if "PATH_NOT_FOUND" in m:
        return "Ce fichier ou ce dossier n'existe pas. Vérifier son nom."
    if "CANNOT_CONVERT_COLUMN_INTO_BOOL" in m or "Cannot convert column into bool" in m:
        return "« and », « or » et « if » ne marchent pas sur une colonne Spark. Écrire & ou |, avec des parenthèses autour de chaque condition, ou F.when pour choisir une valeur."
    if "DataFrame" in m and "item assignment" in m:
        return "Un DataFrame Spark ne se modifie jamais. Pour ajouter ou changer une colonne, utiliser withColumn, et range le résultat."
    if "NOT_COLUMN" in m:
        return "Spark attend une colonne ici, et on lui donne une simple valeur. Entoure-la : F.lit(valeur)."
    if "has no len()" in m:
        return "Un DataFrame Spark n'a pas de longueur toute prête : elle est répartie entre les partitions. Demander à Spark de compter, avec une méthode du tableau."
    if t == "AttributeError" and "DataFrame" in m:
        return "Cette action n'existe pas pour un DataFrame Spark. C'est peut-être un mot de Pandas : en Spark, il a souvent un autre nom."
    return None
