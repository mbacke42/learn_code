"""La construction des images pour le Docker simulé : le Dockerfile, ses couches, le cache, pip,
et le vrai code Python lancé dans un conteneur (scripts, API FastAPI)."""
import asyncio
import builtins
import contextlib
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
import traceback

ICI = os.path.dirname(os.path.abspath(__file__))

# ---------- pip : version, taille en Mo, dépendances, secondes d'installation ----------
PAQUETS = {
    "numpy": ("2.2.1", 38, [], 3), "pandas": ("2.2.3", 62, ["numpy", "python-dateutil", "pytz", "tzdata"], 6),
    "scipy": ("1.14.1", 110, ["numpy"], 6), "scikit-learn": ("1.6.0", 45, ["numpy", "scipy", "joblib", "threadpoolctl"], 5),
    "joblib": ("1.4.2", 1.5, [], 1), "threadpoolctl": ("3.5.0", 0.1, [], 0.3), "python-dateutil": ("2.9.0", 0.8, ["six"], 0.3),
    "six": ("1.17.0", 0.1, [], 0.2), "pytz": ("2024.2", 2.8, [], 0.3), "tzdata": ("2024.2", 1.4, [], 0.3),
    "fastapi": ("0.115.6", 3, ["starlette", "pydantic"], 1), "starlette": ("0.41.3", 1, ["anyio"], 0.5), "anyio": ("4.7.0", 0.5, [], 0.3),
    "pydantic": ("2.10.4", 6, [], 1), "uvicorn": ("0.34.0", 0.8, ["click", "h11"], 0.5), "click": ("8.1.8", 0.5, [], 0.2), "h11": ("0.14.0", 0.2, [], 0.2),
    "matplotlib": ("3.10.0", 35, ["numpy", "pillow"], 4), "pillow": ("11.0.0", 12, [], 1), "requests": ("2.32.3", 1, [], 0.5),
    "psycopg2-binary": ("2.9.10", 9, [], 1), "sqlalchemy": ("2.0.36", 12, [], 1), "duckdb": ("1.1.3", 50, [], 3), "pyarrow": ("18.1.0", 120, [], 5),
    "xgboost": ("2.1.3", 250, ["numpy", "scipy"], 8), "openpyxl": ("3.1.5", 1, [], 0.5), "pyyaml": ("6.0.2", 2, [], 0.3),
}
SYNONYMES = {"scikit_learn": "scikit-learn", "psycopg2_binary": "psycopg2-binary", "dateutil": "python-dateutil", "pyyaml": "pyyaml", "yaml": "pyyaml"}
MODULES = {"sklearn": "scikit-learn", "pandas": "pandas", "numpy": "numpy", "scipy": "scipy", "joblib": "joblib", "fastapi": "fastapi",
           "uvicorn": "uvicorn", "matplotlib": "matplotlib", "requests": "requests", "psycopg2": "psycopg2-binary", "sqlalchemy": "sqlalchemy",
           "duckdb": "duckdb", "pyarrow": "pyarrow", "xgboost": "xgboost", "yaml": "pyyaml", "openpyxl": "openpyxl", "starlette": "starlette",
           "pydantic": "pydantic", "dateutil": "python-dateutil", "PIL": "pillow"}


class Echec(Exception):
    """Le build s'arrête : message en français et sortie du vrai Docker."""
    def __init__(self, fr, brut, ligne=None):
        super().__init__(brut)
        self.fr, self.brut, self.ligne = fr, brut, ligne


def empreinte(*x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()


def taille_fichier(f):
    if "taille" in f:
        return f["taille"]
    return len(f.get("texte", "").encode()) / 1e6


# ---------- le modèle de retard de référence, pour les fichiers « générés » ----------
_MODELES = {}


def ecrire_genere(genre, chemin):
    """Écrit un vrai fichier binaire, par exemple le modèle entraîné sur les retards."""
    if genre == "modele_retards":
        if genre not in _MODELES:
            import joblib
            import pandas as pd
            from sklearn.linear_model import LogisticRegression
            df = pd.read_csv(os.path.join(ICI, "donnees", "retards.csv"))
            m = LogisticRegression().fit(df[["distance", "trafic"]], df["retard"])
            b = io.BytesIO()
            joblib.dump(m, b)
            _MODELES[genre] = b.getvalue()
        with open(chemin, "wb") as f:
            f.write(_MODELES[genre])
    else:
        with open(chemin, "wb") as f:
            f.write(b"\0" * 64)


# ---------- lire un Dockerfile ----------
INSTRUCTIONS = {"FROM", "WORKDIR", "COPY", "ADD", "RUN", "CMD", "ENTRYPOINT", "ENV", "EXPOSE", "ARG", "USER", "LABEL", "VOLUME", "HEALTHCHECK"}


def lire_dockerfile(texte):
    """Une instruction par ligne (\\ continue la ligne) : (ligne de début, ligne de fin, MOT, reste)."""
    res, buf, debut = [], "", None
    for i, l in enumerate(texte.split("\n"), 1):
        t = l.rstrip()
        if not buf and (not t.strip() or t.strip().startswith("#")):
            continue
        if debut is None:
            debut = i
        if t.endswith("\\"):
            buf += t[:-1].strip() + " "
            continue
        buf += t.strip()
        mot, _, reste = buf.partition(" ")
        res.append((debut, i, mot, reste.strip()))
        buf, debut = "", None
    if buf:
        mot, _, reste = buf.partition(" ")
        res.append((debut, debut, mot, reste.strip()))
    return res


def forme_exec(reste):
    """CMD ["python", "x.py"] → ['python', 'x.py'] ; CMD python x.py → forme shell."""
    if reste.startswith("["):
        try:
            v = json.loads(reste)
            if isinstance(v, list) and all(isinstance(x, str) for x in v):
                return v, "exec"
        except ValueError:
            pass
        raise Echec("Les crochets de CMD contiennent du JSON : chaque mot entre guillemets doubles, séparés par des virgules. Par exemple : CMD [\"python\", \"calcul.py\"].",
                    f"failed to parse CMD: {reste}")
    return shlex.split(reste), "shell"


def chemin(base, p):
    if p.startswith("/"):
        r = p
    else:
        r = (base.rstrip("/") + "/" + p) if base else "/" + p
    morceaux = []
    for x in r.split("/"):
        if x in ("", "."):
            continue
        if x == "..":
            if morceaux:
                morceaux.pop()
        else:
            morceaux.append(x)
    return "/" + "/".join(morceaux)


def ignorer(nom, motifs):
    import fnmatch
    for m in motifs:
        m = m.strip().rstrip("/")
        if not m or m.startswith("#"):
            continue
        if fnmatch.fnmatch(nom, m) or fnmatch.fnmatch(nom, m + "/*") or nom.startswith(m + "/"):
            return True
    return False


def lire_requirements(texte):
    res = []
    for l in texte.split("\n"):
        l = l.split("#")[0].strip()
        if not l:
            continue
        m = re.match(r"([A-Za-z0-9_.\-]+)\s*(?:==\s*([\w.]+)|>=\s*([\w.]+))?", l)
        if m:
            res.append((m.group(1), m.group(2) or m.group(3), "==" if m.group(2) else ">=" if m.group(3) else None))
    return res


def installer(demandes, deja):
    """pip install : renvoie (paquets ajoutés {nom: version}, Mo, secondes, lignes affichées) ou lève Echec."""
    ajout, lignes, mo, sec = {}, [], 0, 0
    def un(nom, version, direct):
        nonlocal mo, sec
        n = SYNONYMES.get(nom.lower(), nom.lower())
        if n == "sklearn":
            raise Echec("Le paquet pip ne s'appelle pas sklearn mais scikit-learn : on écrit import sklearn dans le code, mais pip install scikit-learn.",
                        "error: subprocess-exited-with-error\n  The 'sklearn' PyPI package is deprecated, use 'scikit-learn'\n  rather than 'sklearn' for pip commands.")
        if n not in PAQUETS:
            raise Echec(f"pip ne trouve aucun paquet « {nom} ». Vérifier son nom exact sur pypi.org.",
                        f"ERROR: Could not find a version that satisfies the requirement {nom} (from versions: none)\nERROR: No matching distribution found for {nom}")
        v0, taille, deps, s = PAQUETS[n]
        v = version or v0
        if n in deja or n in ajout:
            return
        ajout[n] = v
        mo += taille
        sec += s
        lignes.append(f"Collecting {n}{'==' + version if version and direct else ''}")
        for d in deps:
            un(d, None, False)
    for nom, version, _ in demandes:
        un(nom, version, True)
    if ajout:
        lignes.append("Installing collected packages: " + ", ".join(ajout))
        lignes.append("Successfully installed " + " ".join(f"{k}-{v}" for k, v in ajout.items()))
    return ajout, mo, sec, lignes


# ---------- lancer du vrai Python dans un conteneur ----------
@contextlib.contextmanager
def bac_a_sable(fs, workdir, env, paquets):
    """Recopie les fichiers de l'image dans un dossier temporaire, et n'autorise que les bibliothèques installées dans l'image."""
    d = tempfile.mkdtemp(prefix="conteneur_")
    for p, f in fs.items():
        cible = os.path.join(d, p.lstrip("/"))
        os.makedirs(os.path.dirname(cible), exist_ok=True)
        if "genere" in f:
            ecrire_genere(f["genere"], cible)
        else:
            with open(cible, "w", encoding="utf-8") as x:
                x.write(f.get("texte", ""))
    vrai_import = builtins.__import__

    def garde(name, globals=None, locals=None, fromlist=(), level=0):
        haut = name.split(".")[0]
        if level == 0 and haut in MODULES and MODULES[haut] not in paquets:
            raise ModuleNotFoundError(f"No module named '{haut}'", name=haut)
        return vrai_import(name, globals, locals, fromlist, level)
    pg = "psycopg2-binary" in paquets and "psycopg2" not in sys.modules
    if pg:
        sys.modules["psycopg2"] = module_psycopg2()
    ancien_env, ancien_dir = dict(os.environ), os.getcwd()
    travail = os.path.join(d, (workdir or "/").lstrip("/"))
    os.makedirs(travail, exist_ok=True)
    try:
        os.environ.update({k: v for k, v in env})
        os.chdir(travail)
        builtins.__import__ = garde
        sys.path.insert(0, travail)
        yield d
    finally:
        builtins.__import__ = vrai_import
        sys.path.remove(travail)
        os.chdir(ancien_dir)
        os.environ.clear()
        os.environ.update(ancien_env)
        if pg:
            sys.modules.pop("psycopg2", None)
        shutil.rmtree(d, ignore_errors=True)


def relire(d, fs_avant):
    """Les fichiers texte écrits par le programme dans le conteneur."""
    neufs = {}
    for racine, _, fichiers in os.walk(d):
        for f in fichiers:
            p = "/" + os.path.relpath(os.path.join(racine, f), d).replace(os.sep, "/")      # sous Windows, os.sep est \\
            if "__pycache__" in p:
                continue
            try:
                with open(os.path.join(racine, f), encoding="utf-8") as x:
                    t = x.read()
            except (UnicodeDecodeError, OSError):
                continue
            if p.endswith("/.dossier"):
                continue
            if p not in fs_avant or fs_avant[p].get("texte") != t:
                neufs[p] = {"texte": t}
    return neufs


def executer_script(fs, workdir, env, paquets, fichier=None, code=None, argv=()):
    """Lance python fichier.py (ou python -c code) dans le conteneur. Renvoie (code de sortie, lignes, fichiers écrits)."""
    sortie = io.StringIO()
    rc = 0
    with bac_a_sable(fs, workdir, env, paquets) as d:
        try:
            if fichier is not None:
                p = chemin(workdir, fichier)
                if p not in fs:
                    return 2, [f"python: can't open file '{p}': [Errno 2] No such file or directory"], {}
                source, nom = fs[p].get("texte", ""), p
            else:
                source, nom = code, "<string>"
            vieux_argv = sys.argv
            sys.argv = [nom, *argv]
            try:
                with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(sortie):
                    exec(compile(source, nom, "exec"), {"__name__": "__main__", "__file__": nom})
            finally:
                sys.argv = vieux_argv
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        except BaseException as e:
            rc = 1
            pile = traceback.extract_tb(e.__traceback__)
            pile = [f for f in pile if f.filename.startswith("/") and not f.filename.startswith(("/usr", "/home", "/opt", "/root", sys.prefix)) or f.filename == "<string>"]
            sortie.write("Traceback (most recent call last):\n")
            for f in pile:
                sortie.write(f'  File "{f.filename}", line {f.lineno}, in {f.name}\n')
                src = (fs.get(f.filename, {}).get("texte") or (code if f.filename == "<string>" else "") or "").split("\n")
                if 0 < f.lineno <= len(src) and src[f.lineno - 1].strip():
                    sortie.write(f"    {src[f.lineno - 1].strip()}\n")
            sortie.write(f"{type(e).__name__}: {e}\n")
        neufs = relire(d, fs)
    shutil.rmtree(d, ignore_errors=True)
    return rc, sortie.getvalue().rstrip("\n").split("\n") if sortie.getvalue() else [], neufs


def charger_asgi(fs, workdir, env, paquets, cible):
    """uvicorn api:app : importe le module, trouve l'application. Renvoie (app ou None, lignes, dossier)."""
    module, _, attr = cible.partition(":")
    attr = attr or "app"
    p = chemin(workdir, module.replace(".", "/") + ".py")
    if p not in fs:
        return None, [f'ERROR:    Error loading ASGI app. Could not import module "{module}".'], None
    sortie = io.StringIO()
    pile = contextlib.ExitStack()
    d = pile.enter_context(bac_a_sable(fs, workdir, env, paquets))
    ns = {"__name__": module, "__file__": p}
    try:
        with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(sortie):
            exec(compile(fs[p].get("texte", ""), p, "exec"), ns)
    except BaseException as e:
        pile.close()
        lignes = sortie.getvalue().splitlines() + ["Traceback (most recent call last):", f'  File "{p}", line ?, in <module>', f"{type(e).__name__}: {e}"]
        tb = [f for f in traceback.extract_tb(e.__traceback__) if f.filename == p]
        if tb:
            src = fs[p].get("texte", "").split("\n")
            ligne_src = src[tb[-1].lineno - 1].strip() if 0 < tb[-1].lineno <= len(src) else ""
            lignes[-2] = f'  File "{p}", line {tb[-1].lineno}, in <module>\n    {ligne_src}'
        return None, lignes, None
    pile.close()
    app = ns.get(attr)
    if app is None:
        return None, [f'ERROR:    Error loading ASGI app. Attribute "{attr}" not found in module "{module}".'], None
    return {"app": app, "fs": fs, "workdir": workdir, "env": env, "paquets": paquets}, sortie.getvalue().splitlines(), d


def appeler_asgi(srv, methode, chemin_url):
    """Envoie une requête HTTP à l'application FastAPI, comme uvicorn : renvoie (statut, texte)."""
    chemin_seul, _, requete = chemin_url.partition("?")
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": methode, "scheme": "http", "path": chemin_seul or "/",
             "raw_path": (chemin_seul or "/").encode(), "query_string": requete.encode(), "headers": [(b"host", b"localhost")],
             "client": ("172.17.0.1", 50000), "server": ("0.0.0.0", 8000), "root_path": ""}
    recu = {"statut": 500, "corps": b""}

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(m):
        if m["type"] == "http.response.start":
            recu["statut"] = m["status"]
        elif m["type"] == "http.response.body":
            recu["corps"] += m.get("body", b"")
    with bac_a_sable(srv["fs"], srv["workdir"], srv["env"], srv["paquets"]):
        try:
            asyncio.run(srv["app"](scope, receive, send))
        except Exception as e:
            recu["erreur"] = f"{type(e).__name__}: {e}"
            if not recu["corps"]:
                recu["statut"], recu["corps"] = 500, b"Internal Server Error"
    return recu["statut"], recu["corps"].decode("utf-8", "replace"), recu.get("erreur")


# ---------- une base PostgreSQL joignable depuis le code Python d'un conteneur (psycopg2) ----------
RESEAU = None        # fonction (hôte, port, utilisateur, mot de passe, base) → connexion DuckDB, ou lève une erreur ; réglée par le Docker simulé


class Error(Exception):
    pass


class OperationalError(Error):
    pass


Error.__module__ = OperationalError.__module__ = "psycopg2"
_ErreurPG, _OperationalError = Error, OperationalError


class _Curseur:
    def __init__(self, base):
        self.b, self.r, self.description, self.rowcount = base, None, None, -1

    def execute(self, sql, params=None):
        q = re.sub(r"%s", "?", sql)
        try:
            self.r = self.b.execute(q, list(params) if params is not None else None)
        except Exception as e:
            raise _ErreurPG(str(e).split("\n")[0]) from None
        self.description = self.r.description
        self.rowcount = -1
        return None

    def executemany(self, sql, lignes):
        q = re.sub(r"%s", "?", sql)
        lignes = [list(x) for x in lignes]
        try:
            self.b.executemany(q, lignes)
        except Exception as e:
            raise _ErreurPG(str(e).split("\n")[0]) from None
        self.rowcount = len(lignes)

    def fetchall(self):
        return self.r.fetchall() if self.r is not None else []

    def fetchone(self):
        return self.r.fetchone() if self.r is not None else None

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        return iter(self.fetchall())


class _Connexion:
    def __init__(self, base):
        self.b = base

    def cursor(self):
        return _Curseur(self.b)

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _connect(dsn=None, **k):
    info = dict(k)
    if dsn:
        m = re.match(r"postgres(?:ql)?://(?:([^:@/]+)(?::([^@/]*))?@)?([^:/?]+)(?::(\d+))?(?:/([^?]+))?", dsn)
        if m:
            info.update({x: y for x, y in zip(("user", "password", "host", "port", "dbname"), m.groups()) if y})
        else:
            for morceau in dsn.split():
                a, _, b = morceau.partition("=")
                info[a] = b
    if RESEAU is None:
        raise _OperationalError("could not connect to server")
    return _Connexion(RESEAU(info.get("host", "localhost"), int(info.get("port", 5432)), info.get("user", "postgres"), info.get("password"), info.get("dbname") or info.get("database")))


def module_psycopg2():
    import types
    m = types.ModuleType("psycopg2")
    m.connect, m.OperationalError, m.Error, m.DatabaseError = _connect, _OperationalError, _ErreurPG, _ErreurPG
    m.__version__ = "2.9.10 (simulé)"
    return m
