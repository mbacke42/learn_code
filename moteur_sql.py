"""Le SQL des leçons. DuckDB répond aux requêtes ; sqlglot les découpe, pour montrer
ce que fait chaque partie dans l'ordre où une base de données la comprend :
FROM, JOIN, WHERE, GROUP BY, HAVING, SELECT, fenêtres, ORDER BY, LIMIT."""
import csv
import datetime
import decimal
import os
import re

ICI = os.path.dirname(os.path.abspath(__file__))
MONTRE = 24


def est_sql(code):
    c = re.sub(r"--[^\n]*|/\*.*?\*/", " ", code, flags=re.S).strip()
    return bool(re.match(r"(select\b|with\s+(recursive\s+)?\w+\s*(\([^)]*\)\s*)?as\s*\()", c, re.I))


def base(dossier="sql"):
    """Une base neuve en mémoire, remplie avec les fichiers CSV du dossier."""
    import duckdb
    c = duckdb.connect()
    d = os.path.join(ICI, "donnees", dossier)
    for f in sorted(os.listdir(d)):
        if f.endswith(".csv"):
            chemin = os.path.join(d, f).replace("'", "''")
            c.execute(f"CREATE TABLE {f[:-4]} AS SELECT * FROM read_csv('{chemin}', header=true)")
    c.execute("SET enable_external_access = false")     # la requête de l'élève ne touche à aucun fichier
    return c


def tables(dossier="sql"):
    """Le contenu des tables, pour l'affichage à côté des exercices."""
    d, res = os.path.join(ICI, "donnees", dossier), []
    for f in sorted(os.listdir(d)):
        if f.endswith(".csv"):
            with open(os.path.join(d, f), encoding="utf-8") as x:
                l = list(csv.reader(x))
            res.append({"nom": f[:-4], "cols": l[0], "rows": [[v or "NULL" for v in r] for r in l[1:]]})
    return res


def case(v):
    if v is None:
        return "NULL"
    if isinstance(v, decimal.Decimal):
        v = float(v)
    if isinstance(v, float):
        return f"{v:.2f}".rstrip("0").rstrip(".")
    if isinstance(v, datetime.datetime):
        return str(v)[:16]
    return str(v)


def question(c, sql):
    r = c.execute(sql)
    return [d[0] for d in r.description], r.fetchall()


# ---------- Découper la requête ----------
def morceau(noeud, *noms):
    """sqlglot a changé le nom de certaines parties selon les versions : on essaie chacun."""
    for n in noms:
        if noeud.args.get(n) is not None:
            return noeud.args[n]
    return None


def reperer(code):
    """La première et la dernière ligne de chaque partie, pour la requête principale et pour chaque WITH."""
    import sqlglot
    cles = {"SELECT": "SELECT", "FROM": "FROM", "WHERE": "WHERE", "GROUP_BY": "GROUP", "HAVING": "HAVING", "ORDER_BY": "ORDER", "LIMIT": "LIMIT",
            "QUALIFY": "QUALIFY", "JOIN": "JOIN", "LEFT": "JOIN", "RIGHT": "JOIN", "INNER": "JOIN", "FULL": "JOIN", "CROSS": "JOIN"}
    prof, blocs, pile, jetons = 0, [], [], sqlglot.tokenize(code, read="duckdb")
    for i, j in enumerate(jetons):
        t = j.token_type.name
        if t == "L_PAREN":
            prof += 1
        elif t == "R_PAREN":
            prof -= 1
            if pile and pile[-1]["prof"] > prof:
                pile.pop()["fin"] = j.line
        elif t == "OVER" and pile and pile[-1]["prof"] == prof:
            pile[-1]["over"].append(j.line)
        elif t in cles:
            # left(…) est aussi une fonction : une jointure n'est jamais suivie d'une parenthèse
            if t in ("LEFT", "RIGHT") and i + 1 < len(jetons) and jetons[i + 1].token_type.name == "L_PAREN":
                continue
            if t == "SELECT":
                b = {"prof": prof, "parts": [], "fin": None, "over": []}
                blocs.append(b)
                pile.append(b)
            if pile and pile[-1]["prof"] == prof:
                p = pile[-1]["parts"]
                if not (cles[t] == "JOIN" and p and p[-1][0] == "JOIN" and p[-1][2] == i - 1):
                    p.append([cles[t], j.line, i])
                else:
                    p[-1][2] = i
    derniere = jetons[-1].line if jetons else 1
    for b in blocs:
        fin, lignes = b["fin"] or derniere, {}
        for k, (nom, l, _) in enumerate(b["parts"]):
            suiv = b["parts"][k + 1][1] if k + 1 < len(b["parts"]) else fin + 1
            lignes.setdefault(nom, []).append((l, max(l, suiv - 1)))
        b["lignes"] = lignes
    return blocs


def cadre(f, lignes, k, spec, ordre):
    """Les positions que regarde la ligne k, dans son groupe déjà rangé."""
    from sqlglot import exp
    n, nom = len(lignes), type(f).__name__
    if isinstance(f, (exp.Lag, exp.Lead)):
        pas = f.args.get("offset")
        d = int(pas.name) if pas is not None and pas.name.isdigit() else 1
        i = k - d if isinstance(f, exp.Lag) else k + d
        return [i] if 0 <= i < n else []
    if nom in ("RowNumber", "Rank", "DenseRank", "PercentRank", "CumeDist"):
        return list(range(0, k + 1))
    if spec is not None and (spec.args.get("kind") or "").upper() == "ROWS":
        def borne(v, cote, defaut):
            if v is None:
                return defaut
            t = v if isinstance(v, str) else v.name
            if t.upper() == "UNBOUNDED":
                return 0 if (cote or "").upper() == "PRECEDING" else n - 1
            if t.upper() == "CURRENT ROW":
                return k
            return k - int(t) if (cote or "").upper() == "PRECEDING" else k + int(t)
        a, b = borne(spec.args.get("start"), spec.args.get("start_side"), 0), borne(spec.args.get("end"), spec.args.get("end_side"), k)
        return list(range(max(0, a), min(n - 1, b) + 1))
    if ordre:                                   # par défaut : du début du groupe jusqu'aux lignes à égalité avec celle-ci
        return [i for i in range(n) if i <= k or lignes[i] == lignes[k]]
    return list(range(n))


def etapes(c, code):
    """Chaque partie de la requête, avec son tableau."""
    import sqlglot
    from sqlglot import exp
    arbre = sqlglot.parse_one(code, read="duckdb")
    blocs, sortie = reperer(code), []
    avec = morceau(arbre, "with_", "with")
    ctes = list(avec.expressions) if avec is not None else []
    toutes = [(x.alias, x.this, ctes[:i]) for i, x in enumerate(ctes)] + [(None, arbre, ctes)]

    def bloc_de(i, sel):
        """Le bloc de texte qui correspond : les WITH d'abord, la requête principale en dernier parmi les moins profonds."""
        if i < len(ctes):
            b = [x for x in blocs if x["prof"] == 1]
            return b[i] if i < len(b) else None
        b = [x for x in blocs if x["prof"] == 0]
        return b[0] if b else None

    for i, (nom, sel, prec) in enumerate(toutes):
        if not isinstance(sel, exp.Select):
            continue
        b = bloc_de(i, sel)
        lignes = b["lignes"] if b else {}
        pre = ("WITH " + ", ".join(x.sql("duckdb") for x in prec) + " ") if prec else ""
        d = lambda x: x.sql("duckdb")

        def ajoute(partie, dessin, texte, rang=0, over=None):
            l = lignes.get(partie, [(1, 1)])
            l = l[min(rang, len(l) - 1)]
            cle = str(l[0])
            if over is not None and b and over < len(b["over"]):
                l, cle = (b["over"][over], b["over"][over]), "f" + str(over + 1)
            sortie.append({"l": l[0], "cle": cle, "fin": l[1], "vars": {}, "calc": None, "note": None, "boucles": [], "out": "", "fn": None,
                           "fr": texte, "partie": partie, "tamis": {"t": "sql", "dans": nom, **dessin}})

        source = morceau(sel, "from_", "from")
        if source is None:
            cols, rows = question(c, pre + d(sel))
            ajoute("SELECT", {"genre": "table", "cols": cols, "rows": [[case(v) for v in r] for r in rows], "n": len(rows)}, "Calculer sans lire de table.")
            continue
        joints = sel.args.get("joins") or []

        def colonnes(sources):
            """Les noms complets, comme c.nom, quand il y a plusieurs tables."""
            res = []
            for s in sources:
                cs, _ = question(c, f"{pre}SELECT * FROM {d(s)} LIMIT 0")
                res += [(s.alias_or_name, x) for x in cs]
            return [f"{a}.{x}" for a, x in res] if len(sources) > 1 else [x for _, x in res]

        de = d(source)
        cols, rows = question(c, f"{pre}SELECT * {de}")
        ajoute("FROM", {"genre": "table", "cols": cols, "rows": [[case(v) for v in r] for r in rows[:MONTRE]], "n": len(rows)},
               f"Prend toutes les lignes de {source.this.name if source.this.name else 'la sous-requête'}.")
        vus = [source.this]
        for k, jn in enumerate(joints):
            avant = len(rows)
            de += " " + d(jn)
            cols, rows = question(c, f"{pre}SELECT * {de}")
            vus.append(jn.this)
            noms = colonnes(vus)
            cote = (jn.args.get("side") or "").upper()
            ajoute("JOIN", {"genre": "table", "cols": noms if len(noms) == len(cols) else cols, "rows": [[case(v) for v in r] for r in rows[:MONTRE]], "n": len(rows), "avant": avant},
                   f"Ajouter {jn.this.name} à droite de chaque ligne" + (", quand la condition est vraie." if cote != "LEFT" else ", en gardant aussi les lignes sans correspondance."), k)
            cols = noms if len(noms) == len(cols) else cols
        noms_source = cols
        ou = sel.args.get("where")
        if ou is not None:
            _, r2 = question(c, f"{pre}SELECT *, ({d(ou.this)}) {de}")
            ajoute("WHERE", {"genre": "filtre", "cols": noms_source, "rows": [[case(v) for v in r[:-1]] for r in r2[:MONTRE]],
                             "reponse": [r[-1] for r in r2[:MONTRE]], "n": len(r2), "garde": sum(r[-1] is True for r in r2)}, "Poser la question à chaque ligne, et garder les True.")
            de += " " + d(ou)
        gr, hv = sel.args.get("group"), sel.args.get("having")
        agregats = []
        for zone in (*sel.expressions, *([hv] if hv is not None else []), *([sel.args["order"]] if sel.args.get("order") is not None else [])):
            for a in zone.find_all(exp.AggFunc):
                if not isinstance(a.parent, exp.Window) and not a.find_ancestor(exp.Subquery) and type(a).__name__ not in ("RowNumber", "Lag", "Lead", "FirstValue", "LastValue") and d(a) not in [d(x) for x in agregats]:
                    agregats.append(a)
        if gr is not None or agregats:
            cles = []
            for x in (gr.expressions if gr is not None else []):
                if isinstance(x, exp.Literal) and x.name.isdigit():
                    x = sel.expressions[int(x.name) - 1]
                for s in sel.expressions:               # GROUP BY peut utiliser un alias de SELECT
                    if isinstance(s, exp.Alias) and isinstance(x, exp.Column) and s.alias == x.name and not isinstance(s.this, exp.Column):
                        x = s
                cles.append(d(x.unalias()))
            infos = []
            for a in agregats:
                arg = a.this.expressions[0] if isinstance(a.this, exp.Distinct) and a.this.expressions else a.this
                f = a.parent if isinstance(a.parent, exp.Filter) else a
                infos.append((d(f), d(arg) if isinstance(arg, exp.Expression) and not isinstance(arg, exp.Star) else None))
            champs = cles + ["COUNT(*)"] + [x for f, arg in infos for x in (f, f"LIST({arg})" if arg else "NULL")]
            ord_ = " ORDER BY " + ", ".join(str(k + 1) for k in range(len(cles))) if cles else ""
            regr = " GROUP BY " + ", ".join(cles) if cles else ""
            _, rg = question(c, f"{pre}SELECT {', '.join(champs)} {de}{regr}{ord_}")
            q = len(cles)
            def paquet(r):
                return {"cle": " · ".join(case(v) for v in r[:q]) or "toutes les lignes", "n": r[q],
                        "calculs": [{"f": infos[k][0], "vals": [case(v) for v in (r[q + 2 + 2 * k] or [])][:14], "res": case(r[q + 1 + 2 * k])} for k in range(len(infos))]}
            ajoute("GROUP" if gr is not None else "SELECT", {"genre": "paquets", "cles": ", ".join(cles), "paquets": [paquet(r) for r in rg[:MONTRE]], "n": len(rg)},
                   "Ranger les lignes en paquets, puis calculer un résultat par paquet." if cles else "Calculer un seul résultat, pour toutes les lignes ensemble.")
            if hv is not None:
                _, rh = question(c, f"{pre}SELECT {', '.join(champs + [f'({d(hv.this)})'])} {de}{regr}{ord_}")
                ajoute("HAVING", {"genre": "paquets", "cles": ", ".join(cles), "paquets": [{**paquet(r), "garde": r[-1] is True} for r in rh[:MONTRE]], "n": len(rh)},
                       "Poser la question à chaque paquet, et garder les True.")
        nu = sel.copy()
        for x in ("order", "limit", "offset", "with_", "with"):
            nu.args.pop(x, None)
        cols, rows = question(c, pre + d(nu))
        ajoute("SELECT", {"genre": "table", "cols": cols, "rows": [[case(v) for v in r] for r in rows[:MONTRE]], "n": len(rows), "final": True}, "Garder ou calculer les colonnes demandées.")
        # Les fenêtres : on range comme elles le demandent, et on retient ce que regarde chaque ligne
        rang_fenetre = -1
        for s in sel.expressions:
            fen = next(iter(s.find_all(exp.Window)), None)
            rang_fenetre += sum(1 for _ in s.find_all(exp.Window))
            if fen is None or sel.args.get("group") is not None and any(isinstance(z, exp.AggFunc) for z in fen.walk() if z is not fen.this):
                continue
            par, orde = fen.args.get("partition_by") or [], fen.args.get("order")
            tri = [d(x) for x in (orde.expressions if orde is not None else [])]
            autres = [d(x) for x in sel.expressions if not x.find(exp.Window)]
            cp, co = [d(x) for x in par], [d(x.this) for x in (orde.expressions if orde is not None else [])]
            arg = fen.this.this if isinstance(getattr(fen.this, "this", None), exp.Expression) and not isinstance(fen.this.this, exp.Star) else None
            champs = cp + co + autres + [d(s)]
            rangs = ", ".join(cp + tri)
            suite = (" " + d(gr) if gr is not None else "") + (" " + d(hv) if hv is not None else "") + (f" ORDER BY {rangs}" if rangs else "")
            nc, rf = question(c, f"{pre}SELECT {', '.join(champs)} {de}{suite}")
            p, o = len(cp), len(co)
            groupes, dernier = [], object()
            for r in rf[:60]:
                if not groupes or tuple(r[:p]) != dernier:
                    groupes.append([])
                    dernier = tuple(r[:p])
                groupes[-1].append(r)
            rows_, vue = [], []
            for g in groupes:
                debut = len(rows_)
                for k, r in enumerate(g):
                    rows_.append([case(v) for v in r[p + o:]])
                    vue.append([debut + x for x in cadre(fen.this, [tuple(z[p:p + o]) for z in g], k, fen.args.get("spec"), bool(tri))])
            noms = nc[p + o:]
            ajoute("SELECT", {"genre": "fenetre", "cols": noms, "rows": rows_, "vue": vue, "coupes": [sum(map(len, groupes[:k])) for k in range(len(groupes))],
                              "arg": next((k for k, x in enumerate(autres) if arg is not None and d(arg) == d(sqlglot.parse_one(x, read="duckdb").unalias())), None), "f": d(fen), "n": len(rf)},
                   "Calculer pour chaque ligne, en regardant ses voisines.", over=rang_fenetre)
        for x, t in (("order", "Ranger les lignes du résultat."), ("limit", "Couper le résultat.")):
            y = sel.args.get(x)
            if y is None:
                continue
            complet = sel.copy()
            for z in ("with_", "with") + (("limit", "offset") if x == "order" else ()):
                complet.args.pop(z, None)
            cols, rows = question(c, pre + d(complet))
            ajoute("ORDER" if x == "order" else "LIMIT", {"genre": "table", "cols": cols, "rows": [[case(v) for v in r] for r in rows[:MONTRE]], "n": len(rows), "final": True}, t)
    return sortie


EXPLIQUE = {
    "FROM": [["FROM", "la table de départ ; la base commence par là, même si SELECT est écrit avant"]],
    "JOIN": [["JOIN … ON", "colle une autre table, ligne par ligne, selon la condition"]],
    "WHERE": [["WHERE", "filtre les lignes, avant tout regroupement"], ["NULL", "une comparaison avec une case vide ne donne ni True ni False : la ligne est enlevée"]],
    "GROUP": [["GROUP BY", "un paquet par valeur différente"], ["ensuite", "chaque paquet donne une seule ligne"]],
    "HAVING": [["HAVING", "filtre les paquets, après le calcul"]],
    "SELECT": [["SELECT", "les colonnes du résultat"], ["AS", "donne un nom à une colonne"]],
    "ORDER": [["ORDER BY", "range le résultat"], ["DESC", "du plus grand au plus petit"]],
    "LIMIT": [["LIMIT", "garde seulement les premières lignes"]]}


def erreur_fr(e):
    m, t = str(e), type(e).__name__
    col = (re.findall(r'[Rr]eferenced column "([^"]+)"', m) or [""])[0]
    if "FROM clause is missing" in m:
        fr = "Il manque FROM, ou il est mal écrit. Vérifier aussi la virgule : il n'en faut pas après la dernière colonne de SELECT."
    elif col:
        c = re.findall(r"Candidate bindings: (.+)", m)
        fr = f"La colonne « {col} » n'existe pas ici." + (f" On voulait peut-être : {c[0].strip()}." if c else "") + " Pour écrire un texte, utilise des apostrophes : 'Reims'."
    elif "Referenced table" in m:
        fr = "Ce nom de table n'est pas connu dans cette requête. Si on a donné un alias à la table, comme livraisons AS l, il faut utiliser l partout."
    elif "Table with name" in m:
        fr = "Cette table n'existe pas. Les tables sont listées sous le titre de la leçon."
    elif "must appear in the GROUP BY" in m:
        fr = "Avec un calcul comme COUNT ou SUM, chaque autre colonne de SELECT doit être dans GROUP BY. Sinon, la base ne sait pas quelle valeur choisir dans le paquet."
    elif "WHERE clause cannot contain aggregates" in m:
        fr = "WHERE passe avant le regroupement : il ne connaît pas encore COUNT ou SUM. Pour filtrer sur un calcul, utiliser HAVING."
    elif "cannot contain window" in m:
        fr = "WHERE passe avant les fenêtres. Mettre la requête dans un WITH, puis filtrer sur la nouvelle colonne dans la requête suivante."
    elif "Ambiguous reference" in m:
        fr = "Plusieurs tables ont une colonne de ce nom. Précise laquelle avec l'alias de la table, par exemple c.id."
    elif "Could not convert string" in m or t == "ConversionException":
        fr = "On compare un nombre ou une date avec un texte qui n'y ressemble pas. Une date s'écrit '2026-12-01'."
    elif "does not exist" in m and "Function" in m:
        fr = "Cette fonction n'existe pas. Vérifier son orthographe."
    elif t == "ParserException" or "syntax error" in m:
        pres = (re.findall(r'at or near "([^"]+)"', m) or [""])[0]
        fr = (f"La base ne comprend pas la requête près de « {pres} ». " if pres else "La base ne comprend pas la requête. ") + "Vérifier les virgules, les parenthèses et l'ordre : SELECT, FROM, JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT."
    else:
        fr = "La base de données refuse cette requête."
    l = re.findall(r"LINE (\d+):", m)
    return {"type": t, "ligne": int(l[0]) if l else None, "fr": fr, "msg": m.split("\n")[0], "brut": m.strip()[:500]}


def executer(code, c=None):
    r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "sql": True}
    c = c or base()
    code = code.strip().rstrip(";") if code.count(";") <= 1 else code
    if code.count(";"):
        r["erreur"] = {"type": "Plusieurs requêtes", "ligne": None, "fr": "Écrire une seule requête à la fois.", "msg": ""}
        return r, None
    try:
        res = question(c, code)
    except Exception as e:
        r["erreur"] = erreur_fr(e)
        return r, None
    try:
        r["steps"] = etapes(c, code)
    except Exception:
        r["steps"] = []
    if not r["steps"]:                          # requête trop inhabituelle pour être découpée : on montre au moins le résultat
        r["steps"] = [{"l": 1, "fin": code.count("\n") + 1, "vars": {}, "calc": None, "note": None, "boucles": [], "out": "", "fn": None, "fr": "Le résultat de la requête.", "partie": "SELECT",
                       "tamis": {"t": "sql", "dans": None, "genre": "table", "cols": res[0], "rows": [[case(v) for v in x] for x in res[1][:MONTRE]], "n": len(res[1]), "final": True}}]
    for s in r["steps"]:
        s["morceaux"] = EXPLIQUE.get(s["partie"], []) if s["tamis"]["genre"] != "fenetre" else [["OVER ( )", "la fenêtre : les lignes que chaque ligne a le droit de regarder"], ["PARTITION BY", "des groupes séparés, sans perdre de lignes"], ["ORDER BY", "l'ordre à l'intérieur de chaque groupe"]]
    return r, res


# ---------- Corriger ----------
def normal(v):
    if isinstance(v, decimal.Decimal):
        v = float(v)
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        return round(float(v), 4)
    return str(v)


def lignes_de(res, ordre):
    l = [tuple(normal(v) for v in x) for x in res[1]]
    return l if ordre else sorted(l, key=lambda x: tuple((v is None, str(type(v)), str(v)) for v in x))


def comparer(res, att, ordre):
    """Renvoie ce qui ne va pas, ou rien."""
    a, b = [x.lower() for x in res[0]], [x.lower() for x in att[0]]
    if a != b:
        manque, trop = [x for x in b if x not in a], [x for x in a if x not in b]
        if manque:
            return f"Il manque la colonne {manque[0]}." + (f" On a une colonne {trop[0]} : lui donner le bon nom avec AS." if trop else "")
        if trop:
            return f"La colonne {trop[0]} n'est pas demandée."
        return f"Les colonnes sont les bonnes, mais pas dans l'ordre demandé : {', '.join(b)}."
    x, y = lignes_de(res, False), lignes_de(att, False)
    if x != y:
        texte = lambda l: " | ".join(case(v) for v in l)
        if len(x) != len(y):
            reste = list(x)
            for l in y:
                if l in reste:
                    reste.remove(l)
            plus = f" Par exemple, cette ligne est en trop : {texte(reste[0])}." if len(x) > len(y) and reste else ""
            if len(x) < len(y):
                r2 = [l for l in y if l not in x]
                plus = f" Par exemple, il manque : {texte(r2[0])}." if r2 else ""
            return f"La requête renvoie {len(x)} ligne{'s' if len(x) > 1 else ''}, et on en attend {len(y)}.{plus}"
        i = next(k for k in range(len(x)) if x[k] != y[k])
        j = next((k for k in range(len(b)) if [l[k] for l in x] != [l[k] for l in y]), 0)
        return f"Le nombre de lignes est bon, mais pas toutes les valeurs. Regarder la colonne {b[j]} : on a {case(x[i][j])} là où on attend {case(y[i][j])}."
    if ordre and lignes_de(res, True) != lignes_de(att, True):
        return "Les lignes sont les bonnes, mais pas dans l'ordre demandé. Relire la consigne : sur quoi faut-il ranger, et dans quel sens ?"
    return None


def corriger(code, ex):
    c = base()
    if not est_sql(code):
        r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "sql": True}
        r["verdict"] = {"ok": False, "t": "La requête doit commencer par SELECT, ou par WITH … AS ( … )."}
        return r
    r, res = executer(code, c)
    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r
    if r["erreur"]:
        return rep(False, "La base n'a pas pu répondre. Lire l'explication de l'erreur, corrige et relancer.")
    att, ordre = question(c, ex["solution"]), ex.get("ordre", False)
    pb = comparer(res, att, ordre)
    if pb:
        for q, t in ex.get("pieges", []):
            if comparer(res, question(c, q), False) is None:
                return rep(False, t)
        return rep(False, pb)
    d = base("sql_b")
    try:
        if comparer(question(d, code.strip().rstrip(";")), question(d, ex["solution"]), ordre):
            return rep(False, "C'est juste avec ces données, mais pas avec une autre base. Chercher une valeur écrite à la main, ou un cas oublié : une case vide, une égalité, un client sans livraison.")
    except Exception:
        return rep(False, "C'est juste avec ces données, mais la requête plante sur une autre base.")
    return rep(True, ex["bravo"])
