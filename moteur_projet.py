"""Les missions Python du projet « Mettre le modèle en Docker » : entraîner et enregistrer le modèle,
puis écrire l'API FastAPI. Le code de l'élève est exécuté pour de vrai, dans un dossier temporaire."""
import asyncio
import contextlib
import io
import json
import os
import shutil
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
POINTS = [(120, 80), (30, 10), (200, 45)]


@contextlib.contextmanager
def dossier_projet(modele=False):
    """Un dossier de projet temporaire : les données y sont accessibles, et le modèle de référence si besoin."""
    d = tempfile.mkdtemp(prefix="projet_")
    os.makedirs(os.path.join(d, "donnees"))
    shutil.copy(os.path.join(ICI, "donnees", "retards.csv"), os.path.join(d, "donnees", "retards.csv"))   # une copie : Windows refuse souvent les liens
    if modele:
        import moteur_docker_image
        moteur_docker_image.ecrire_genere("modele_retards", os.path.join(d, "modele.joblib"))
    avant = os.getcwd()
    os.chdir(d)
    try:
        yield d
    finally:
        os.chdir(avant)
        shutil.rmtree(d, ignore_errors=True)


def reference():
    import pandas as pd
    from sklearn.linear_model import LogisticRegression
    df = pd.read_csv(os.path.join(ICI, "donnees", "retards.csv"))
    return LogisticRegression().fit(df[["distance", "trafic"]], df["retard"])


def proba(m, d, t):
    import pandas as pd
    return float(m.predict_proba(pd.DataFrame([[d, t]], columns=["distance", "trafic"]))[0, 1])


def corriger_entrainer(code, ex, executer, propre):
    with dossier_projet() as d:
        r = executer(code)
        r = propre(r)
        chemin = os.path.join(d, "modele.joblib")
        existe = os.path.exists(chemin)
        autres = [f for f in os.listdir(d) if f.endswith((".joblib", ".pkl", ".pickle"))]
        m = None
        if existe:
            import joblib
            try:
                m = joblib.load(chemin)
            except Exception as e:
                m = e

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r
    if r["erreur"]:
        return rep(False, "Python s'est arrêté avant la fin. Lire l'explication de l'erreur, corrige et relancer.")
    if not existe:
        if autres:
            return rep(False, f"Le modèle est enregistré dans {autres[0]}, mais l'API attend le fichier modele.joblib : garder exactement ce nom.")
        return rep(False, "Le modèle n'est pas enregistré dans un fichier. Terminer par joblib.dump(modele, \"modele.joblib\").")
    if isinstance(m, Exception) or not hasattr(m, "predict"):
        return rep(False, "modele.joblib ne contient pas un modèle scikit-learn : c'est le modèle entraîné qu'il faut donner à joblib.dump, pas les données.")
    if type(m).__name__ != "LogisticRegression":
        return rep(False, f"Le fichier contient un {type(m).__name__} ; on attend une LogisticRegression.")
    cols = list(getattr(m, "feature_names_in_", []))
    if not hasattr(m, "coef_"):
        return rep(False, "Le modèle enregistré n'a pas été entraîné : appeler modele.fit(X, y) avant joblib.dump.")
    if "retard" in cols:
        return rep(False, "X contient la colonne retard, c'est-à-dire la réponse : le modèle n'a plus rien à deviner. L'enlever.")
    if cols != ["distance", "trafic"]:
        return rep(False, f"Le modèle a appris sur {', '.join(cols) or 'des colonnes sans nom'} ; l'API lui donnera distance et trafic, dans cet ordre : X = df[[\"distance\", \"trafic\"]].")
    ref = reference()
    ecarts = [abs(proba(m, a, b) - proba(ref, a, b)) for a, b in POINTS]
    if max(ecarts) > 0.01:
        return rep(False, "Le modèle ne donne pas les probabilités attendues. Pour le modèle mis en service, on l'entraîne sur toutes les lignes du fichier, sans séparation : fit(X, y).")
    texte = f"\n(vérification) modele.joblib relu : probabilité de retard pour 120 km et un trafic de 80 → {proba(m, 120, 80):.3f}\n"
    r["sortie"] = (r.get("sortie") or "") + texte
    if r.get("steps"):
        r["steps"][-1]["out"] = (r["steps"][-1].get("out") or "") + texte
    return rep(True, ex["bravo"])


def appeler(app, url):
    """Une requête GET à l'application, comme uvicorn la ferait : (statut, texte, erreur)."""
    chemin, _, requete = url.partition("?")
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "GET", "scheme": "http", "path": chemin, "raw_path": chemin.encode(),
             "query_string": requete.encode(), "headers": [(b"host", b"localhost")], "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 8000), "root_path": ""}
    recu = {"statut": 500, "corps": b""}

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(m):
        if m["type"] == "http.response.start":
            recu["statut"] = m["status"]
        elif m["type"] == "http.response.body":
            recu["corps"] += m.get("body", b"")
    err = None
    try:
        asyncio.run(app(scope, receive, send))
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
        if not recu["corps"]:
            recu["statut"], recu["corps"] = 500, b"Internal Server Error"
    return recu["statut"], recu["corps"].decode("utf-8", "replace"), err


def corriger_api(code, ex, executer, propre):
    urls = ex.get("urls", ["/prevoir?distance=120&trafic=80", "/prevoir?distance=30&trafic=10"])
    with dossier_projet(modele=True):
        r = executer(code)
        esp = r.get("_esp", {})
        r = propre(r)
        app = esp.get("app")
        reponses = []
        if app is not None and not r["erreur"]:
            for u in urls:
                reponses.append((u, *appeler(app, u)))
        ns = {"__name__": "reference"}
        exec(compile(ex["solution"], "reference", "exec"), ns)
        attendues = [appeler(ns["app"], u) for u in urls]

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r
    if r["erreur"]:
        return rep(False, "Python s'est arrêté avant la fin. Lire l'explication de l'erreur, corrige et relancer.")
    if app is None:
        return rep(False, "Il manque l'application : app = FastAPI(). C'est elle que uvicorn lancera, sous le nom app.")
    if type(app).__name__ != "FastAPI":
        return rep(False, "app doit être une application FastAPI : app = FastAPI().")
    texte = "".join(f"\nGET {u} → statut {s}\n{c}\n" for u, s, c, _ in reponses)
    r["sortie"] = (r.get("sortie") or "") + texte
    if r.get("steps"):
        r["steps"][-1]["out"] = (r["steps"][-1].get("out") or "") + "(l'appli appelle l'API)" + texte
    for (u, s, c, err), (s0, c0, _) in zip(reponses, attendues):
        if s == 404:
            return rep(False, "L'API ne connaît pas l'adresse /prevoir. Vérifier le décorateur : @app.get(\"/prevoir\").")
        if s == 405:
            return rep(False, "L'adresse /prevoir existe, mais pas pour une demande GET : utiliser @app.get, pas @app.post.")
        if s == 422:
            return rep(False, "L'API refuse les paramètres (422). La fonction doit recevoir distance et trafic, avec leur type : def prevoir(distance: float, trafic: float).")
        if s == 500:
            return rep(False, f"L'API plante en répondant : {err}. Les données envoyées au modèle doivent avoir les colonnes distance et trafic.")
        try:
            j, j0 = json.loads(c), json.loads(c0)
        except ValueError:
            return rep(False, "La fonction doit renvoyer un dictionnaire : FastAPI le transforme en JSON.")
        if not isinstance(j, dict):
            return rep(False, "La fonction doit renvoyer un dictionnaire, par exemple {\"proba_retard\": …}.")
        for k in j0:
            if k not in j:
                return rep(False, f"La réponse n'a pas de clé {k} : renvoyer un dictionnaire avec " + ", ".join(j0) + ".")
            if isinstance(j0[k], (int, float)) and not isinstance(j[k], (int, float)):
                return rep(False, f"{k} doit être un nombre. Penser à float(…) : FastAPI ne sait pas renvoyer certains nombres de numpy.")
        if j.get("proba_retard") in (0, 1) and j0["proba_retard"] not in (0, 1):
            return rep(False, "proba_retard vaut 0 ou 1 : c'est la classe prévue. On veut la probabilité : modele.predict_proba(x)[0, 1].")
        if abs(float(j["proba_retard"]) - float(j0["proba_retard"])) > 0.002:
            return rep(False, f"Pour {u}, proba_retard vaut {j['proba_retard']}, on attend {j0['proba_retard']}. La probabilité de retard est la deuxième colonne de predict_proba : [0, 1].")
    return rep(True, ex["bravo"])
