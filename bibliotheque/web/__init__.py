"""La bibliothèque « web » des leçons d'API.

demander(app, "/prevoir?distance=120&trafic=80") pose une question à ton application FastAPI, comme curl ou ton
navigateur le feraient, mais sans lancer de serveur : la question passe par le vrai FastAPI (les mêmes contrôles,
les mêmes erreurs 404 et 422), et la réponse revient tout de suite. Chaque question est notée, pour le dessin.

api_colis est une petite API toute faite, pour la première leçon : on l'interroge avant d'en écrire une.

Pour la leçon qui sert un modèle, joblib.load("modele.joblib") trouve le modèle de retard du projet (entraîné sur
donnees/retards.csv) sans que tu aies à le fabriquer, et l'appli compte combien de fois il est chargé.
"""
import asyncio
import json
import os
import sys
import tempfile
import warnings

warnings.filterwarnings("ignore", message="X does not have valid feature names")   # le modèle reçoit [[distance, trafic]] : c'est voulu

JOURNAL = []                     # une entrée par question : methode, adresse, statut, contenu, fonction
CHARGEMENTS = {"n": 0}           # combien de fois un modèle a été chargé avec joblib.load


class Reponse:
    """La réponse de l'API : statut (200, 404, 422…) et contenu (le JSON, déjà transformé en valeurs Python)."""

    def __init__(self, statut, texte):
        self.statut = statut
        self.texte = texte
        try:
            self.contenu = json.loads(texte)
        except ValueError:
            self.contenu = texte

    def __repr__(self):
        return f"Réponse {self.statut} : {self.contenu!r}"


def _direct():
    """FastAPI lance les fonctions ordinaires dans un autre fil d'exécution : ici, on les lance tout de suite,
    dans le même, pour que l'appli puisse suivre ta fonction ligne par ligne."""
    async def tout_de_suite(f, *a, **k):
        return f(*a, **k)
    for nom in ("fastapi.routing", "fastapi.dependencies.utils", "starlette.concurrency"):
        m = sys.modules.get(nom)
        if m is not None and hasattr(m, "run_in_threadpool"):
            m.run_in_threadpool = tout_de_suite


def _route(app, scope):
    try:
        from starlette.routing import Match
        for r in app.routes:
            m, _ = r.matches(scope)
            if m == Match.FULL and hasattr(r, "endpoint"):
                return r.endpoint.__name__
    except Exception:
        pass
    return None


def demander(app, adresse, methode="GET", donnees=None):
    """Pose une question à l'API et renvoie sa réponse. adresse : "/chemin?parametre=valeur". donnees : le corps JSON d'un POST."""
    import fastapi  # noqa: F401  (charge FastAPI avant de le régler)
    _direct()
    chemin, _, requete = adresse.partition("?")
    corps = json.dumps(donnees).encode() if donnees is not None else b""
    entetes = [(b"host", b"localhost")] + ([(b"content-type", b"application/json"), (b"content-length", str(len(corps)).encode())] if corps else [])
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": methode.upper(), "scheme": "http",
             "path": chemin, "raw_path": chemin.encode(), "query_string": requete.encode(), "headers": entetes,
             "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 8000), "root_path": "", "app": app}
    recu = {"statut": 500, "corps": b""}
    envoye = {"fait": False}

    async def receive():
        if envoye["fait"]:
            return {"type": "http.disconnect"}
        envoye["fait"] = True
        return {"type": "http.request", "body": corps, "more_body": False}

    async def send(m):
        if m["type"] == "http.response.start":
            recu["statut"] = m["status"]
        elif m["type"] == "http.response.body":
            recu["corps"] += m.get("body", b"")

    fonction = _route(app, scope)
    erreur = None
    try:
        asyncio.run(app(scope, receive, send))
    except Exception as e:
        erreur = f"{type(e).__name__}: {e}"
        recu["statut"], recu["corps"] = 500, b"Internal Server Error"
    r = Reponse(recu["statut"], recu["corps"].decode("utf-8", "replace"))
    JOURNAL.append({"methode": methode.upper(), "adresse": adresse, "statut": r.statut, "contenu": _court(r.contenu),
                    "fonction": fonction, "erreur": erreur, "app": id(app)})
    return r


def _court(v, n=90):
    t = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return t if len(t) <= n else t[: n - 1] + "…"


# ---------------------------------------------------------------- le modèle de retard, chargé avec joblib.load
def _installer_joblib():
    try:
        import joblib
    except ImportError:
        return
    if getattr(joblib.load, "_web", False):
        return
    vrai = joblib.load
    cache = {}

    def load(chemin, *a, **k):
        CHARGEMENTS["n"] += 1
        if chemin == "modele.joblib" and not os.path.exists(chemin):
            if "f" not in cache:
                sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
                import moteur_docker_image
                cache["f"] = os.path.join(tempfile.mkdtemp(prefix="web_"), "modele.joblib")
                moteur_docker_image.ecrire_genere("modele_retards", cache["f"])
            return vrai(cache["f"], *a, **k)
        return vrai(chemin, *a, **k)
    load._web = True
    joblib.load = load


_installer_joblib()


# ---------------------------------------------------------------- une API toute faite, pour la première leçon
def _api_colis():
    from fastapi import FastAPI, HTTPException
    api = FastAPI()
    colis = {"P12": {"numero": "P12", "ville": "Reims", "statut": "en route"},
             "P7": {"numero": "P7", "ville": "Lille", "statut": "livré"},
             "P31": {"numero": "P31", "ville": "Reims", "statut": "en retard"}}
    retards = {"Reims": [12, 30, 3], "Lille": [0, 8], "Lyon": [45, 22]}

    @api.get("/colis/{numero}")
    def suivi(numero: str):
        if numero not in colis:
            raise HTTPException(status_code=404, detail="colis inconnu")
        return colis[numero]

    @api.get("/retards")
    def retards_ville(ville: str):
        return {"ville": ville, "retards": retards.get(ville, [])}
    return api


try:
    api_colis = _api_colis()
except ImportError:          # FastAPI absent : la bibliothèque reste utilisable pour le reste
    api_colis = None


# ---------------------------------------------------------------- le dessin
def _type(a):
    t = getattr(a, "__name__", None) or str(a)
    return {"float": "nombre", "int": "entier", "str": "texte", "bool": "oui/non"}.get(t, t)


def dessin(variables, depuis):
    """L'état de l'API pour le dessin : ses guichets, les modèles chargés, et les questions posées depuis l'étape précédente."""
    apps = [(n, v) for n, v in variables.items() if type(v).__name__ == "FastAPI"]
    if not apps:
        return None
    nom, app = apps[0]
    modeles = [n for n, v in variables.items() if hasattr(v, "predict_proba") and not isinstance(v, type)]
    import inspect
    routes = []
    for r in app.routes:
        f = getattr(r, "endpoint", None)
        if f is None or not hasattr(r, "methods") or r.path in ("/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"):
            continue
        try:
            sig = inspect.signature(f)
            params = [[p, _type(q.annotation) if q.annotation is not inspect.Parameter.empty else "?",
                       q.default is not inspect.Parameter.empty] for p, q in sig.parameters.items()]
        except (TypeError, ValueError):
            params = []
        noms = set(getattr(getattr(f, "__code__", None), "co_names", ()))
        routes.append({"methode": sorted(r.methods - {"HEAD"})[0] if r.methods - {"HEAD"} else "GET", "chemin": r.path, "fonction": f.__name__,
                       "params": params, "modeles": [m for m in modeles if m in noms]})
    mien = [q for q in JOURNAL if q["app"] == id(app)]
    utilise = {m: sum(1 for q in mien if q["statut"] < 400 and any(q["fonction"] == r["fonction"] and m in r["modeles"] for r in routes)) for m in modeles}
    return {"t": "api", "nom": nom, "routes": routes, "modeles": [{"nom": m, "charge": CHARGEMENTS["n"], "utilise": utilise[m]} for m in modeles],
            "requetes": [q for q in JOURNAL[depuis:] if q["app"] == id(app)], "total": len(JOURNAL)}
