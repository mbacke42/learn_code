"""Apprendre Python : le serveur. Il tourne seulement sur ton ordinateur."""
import datetime
import json
import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

import moteur_sql
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ICI = Path(__file__).resolve().parent
# Trois réglages possibles, utiles dans Docker. Sans eux, rien ne change.
SAUVEGARDE = Path(os.environ.get("DOSSIER_SAUVEGARDE", ICI))
PROGRESSION = SAUVEGARDE / "progression.json"
PORT = int(os.environ.get("PORT", 8765))
HOTE = os.environ.get("HOTE", "127.0.0.1")
ADRESSES = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
JOURS = [1, 3, 7]          # délais avant chaque révision
ETAPES = 5                 # comprendre, deviner, compléter, réparer, écrire
SECONDES = 5               # temps maximum pour un code simple
SECONDES_ML = 60           # scikit-learn est long à charger la première fois
SECONDES_SPARK = 150       # Spark démarre un programme Java à chaque exécution

app = FastAPI(title="Apprendre Python")


@app.middleware("http")
async def seulement_cette_page(request: Request, suite):
    """Refuse les demandes venant d'un autre site ouvert dans le navigateur."""
    origine = request.headers.get("origin")
    if request.headers.get("host") not in ADRESSES or (origine and origine.split("://")[-1] not in ADRESSES):
        return JSONResponse({"detail": "Accès refusé"}, status_code=403)
    reponse = await suite(request)
    reponse.headers["Cache-Control"] = "no-store"
    return reponse


class Code(BaseModel):
    code: str = Field(max_length=20000)


class Exercice(Code):
    lecon: int
    partie: str
    numero: int = 0


class Etape(BaseModel):
    lecon: int
    etape: int = Field(ge=0, lt=ETAPES)


class Exo(BaseModel):
    lecon: int
    numero: int = Field(ge=0)
    reussi: bool


def lire(chemin):
    return json.loads(chemin.read_text(encoding="utf-8"))


def lire_lecon(n):
    chemin = ICI / "lecons" / f"lecon_{n:02d}.json"
    if not chemin.exists():
        raise HTTPException(404, "Cette leçon n'existe pas encore.")
    return lire(chemin)


def lire_exercices(n):
    """Les dix exercices d'une leçon, ou une liste vide s'ils n'existent pas encore."""
    chemin = ICI / "lecons" / f"exercices_{n:02d}.json"
    return lire(chemin) if chemin.exists() else []


def lire_progression():
    try:
        return lire(PROGRESSION)
    except (FileNotFoundError, ValueError):
        return {}


def lancer(demande):
    """Exécute le code dans un programme à part, arrêté s'il dure trop longtemps."""
    def souci(t):
        return {"steps": [], "lignes": {}, "trop": False, "sortie": "",
                "erreur": {"type": "Arrêt", "ligne": None, "fr": t, "msg": ""},
                "verdict": {"ok": False, "t": t} if demande.get("exercice") else None}
    temps = SECONDES_ML if any(m in demande["code"] for m in ("sklearn", "pandas", "numpy", "xgboost", "shap", "kmedoids", "umap", "matplotlib")) else SECONDES
    if "pyspark" in demande["code"]:
        temps = SECONDES_SPARK
    try:
        p = subprocess.run([sys.executable, "-I", str(ICI / "moteur.py")], input=json.dumps(demande),
                           capture_output=True, text=True, encoding="utf-8",
                           timeout=temps, cwd=ICI)
        return json.loads(p.stdout.strip().split("\n")[-1])      # la réponse est toujours la dernière ligne
    except subprocess.TimeoutExpired:
        return souci(f"Ton code tournait encore après {temps} secondes, je l'ai arrêté. Vérifie tes boucles.")
    except ValueError:
        return souci("Le programme s'est arrêté brutalement. Relis ton code et relance.")


@app.get("/api/parcours")
def parcours():
    """Chaque leçon est faite, ouverte, verrouillée ou à venir. Une leçon s'ouvre quand les précédentes sont réussies."""
    prog, jour = lire_progression(), datetime.date.today().isoformat()
    liste = lire(ICI / "lecons" / "parcours.json")
    for l in liste:
        p = prog.get(str(l["id"]), {})
        l["etapes"] = p.get("etapes", [])
        l["prochaine"] = p.get("prochaine")
        l["a_revoir"] = bool(p.get("prochaine") and p["prochaine"] <= jour)
        l["existe"] = (ICI / "lecons" / f"lecon_{l['id']:02d}.json").exists()
        l["faite"] = ETAPES - 1 in l["etapes"]
        l["exercices"] = len(lire_exercices(l["id"]))
        l["exercices_faits"] = sum(v == "ok" for v in p.get("exos", {}).values())
    finis = {m for m in {l["module"] for l in liste} if all(l["faite"] for l in liste if l["module"] == m)}
    ouvert = {}
    for l in liste:
        m = l["module"]
        libre = ouvert.setdefault(m, "apres" not in l or l["apres"] in finis)
        if not l["existe"]:
            l["statut"] = "avenir"
        elif l["faite"]:
            l["statut"] = "faite"
        else:
            l["statut"] = "ouverte" if libre or l["etapes"] else "verrouillee"
            l["a_son_tour"] = libre      # une leçon commencée en avance reste ouverte, mais n'est pas proposée
            ouvert[m] = False
    return liste


@app.get("/api/lecon/{n}")
def lecon(n: int):
    """La leçon, avec ses exercices et ceux que tu as déjà réussis."""
    l = lire_lecon(n)
    if l.get("langage") == "sql":
        l["tables"] = moteur_sql.tables()
    return {**l, "exercices": lire_exercices(n), "exos": lire_progression().get(str(n), {}).get("exos", {})}


@app.post("/api/executer")
def executer(c: Code):
    return lancer({"code": c.code})


@app.post("/api/corriger")
def corriger(e: Exercice):
    l = lire_lecon(e.lecon)
    if e.partie == "ecrire":
        ex = l["ecrire"]["exercice"]
    elif e.partie == "reparer" and 0 <= e.numero < len(l["reparer"]):
        ex = l["reparer"][e.numero]["exercice"]
    elif e.partie == "exos" and 0 <= e.numero < len(lire_exercices(e.lecon)):
        ex = lire_exercices(e.lecon)[e.numero]["exercice"]
    else:
        raise HTTPException(404, "Exercice inconnu.")
    return lancer({"code": e.code, "exercice": ex})


@app.post("/api/etape")
def etape(e: Etape):
    """Note une étape réussie. Réussir « Écrire » programme la prochaine révision."""
    projet = lire_lecon(e.lecon).get("type") == "projet"
    prog, jour = lire_progression(), datetime.date.today()
    p = prog.setdefault(str(e.lecon), {"etapes": [], "revisions": 0, "prochaine": None})
    p["etapes"] = sorted(set(p["etapes"]) | {e.etape})
    if e.etape == ETAPES - 1 and not projet:
        if p["prochaine"] is None and p["revisions"] == 0:
            p["prochaine"] = (jour + datetime.timedelta(days=JOURS[0])).isoformat()
        elif p["prochaine"] and p["prochaine"] <= jour.isoformat():
            p["revisions"] += 1
            p["prochaine"] = ((jour + datetime.timedelta(days=JOURS[p["revisions"]])).isoformat()
                              if p["revisions"] < len(JOURS) else None)
    PROGRESSION.write_text(json.dumps(prog, indent=2), encoding="utf-8")
    return p


@app.post("/api/exo")
def exo(e: Exo):
    """Note un exercice réussi, ou dont tu as regardé la solution avant de réussir."""
    if not e.numero < len(lire_exercices(e.lecon)):
        raise HTTPException(404, "Exercice inconnu.")
    prog = lire_progression()
    p = prog.setdefault(str(e.lecon), {"etapes": [], "revisions": 0, "prochaine": None})
    faits = p.setdefault("exos", {})
    if faits.get(str(e.numero)) != "ok":
        faits[str(e.numero)] = "ok" if e.reussi else "vu"
    PROGRESSION.write_text(json.dumps(prog, indent=2), encoding="utf-8")
    return faits


@app.get("/")
def page():
    return FileResponse(ICI / "static" / "index.html")


app.mount("/static", StaticFiles(directory=ICI / "static"), name="static")

if __name__ == "__main__":
    SAUVEGARDE.mkdir(parents=True, exist_ok=True)
    adresse = f"http://127.0.0.1:{PORT}"
    print(f"\n  Apprendre Python est ouvert : {adresse}\n  Pour l'arrêter : Ctrl + C\n")
    if "--sans-navigateur" not in sys.argv:
        threading.Timer(1.2, webbrowser.open, [adresse]).start()
    uvicorn.run(app, host=HOTE, port=PORT, log_level="warning")
