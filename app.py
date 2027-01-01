"""Apprendre Python : le serveur. Il tourne seulement sur ton ordinateur."""
import datetime
from typing import Optional
import atexit
import queue
import signal
import json
import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

import moteur_sql
import moteur_docker
import moteur_git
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
SECONDES_SPARK = 150       # la première fois, Spark démarre un programme Java ; ensuite il reste allumé
SECONDES_KERAS = 150       # la première fois, Keras et JAX se chargent ; ensuite l'ouvrier reste allumé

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
    lecon: Optional[int] = None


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


BUTS = json.loads((ICI / "lecons" / "buts.json").read_text(encoding="utf-8")) if (ICI / "lecons" / "buts.json").exists() else {}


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


class OuvrierSpark:
    """Un programme à part qui garde Spark (et Java) allumé entre deux exécutions.
    S'il dépasse le temps permis ou s'arrête, on le tue ; le suivant redémarre Spark.
    Le même mécanisme sert à garder Keras chargé (ouvrier_keras.py)."""
    MARQUE = "REPONSE "

    def __init__(self, script="ouvrier_spark.py"):
        self.script = script
        self.p, self.reponses = None, None
        self.verrou = threading.Lock()

    def _demarrer(self):
        self.p = subprocess.Popen([sys.executable, "-I", str(ICI / self.script)], cwd=ICI,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  text=True, encoding="utf-8", bufsize=1, start_new_session=True)
        self.reponses = queue.Queue()
        threading.Thread(target=self._lire, args=(self.p, self.reponses), daemon=True).start()

    def _lire(self, p, q):
        for ligne in p.stdout:                       # Java peut écrire d'autres lignes : on les ignore
            if ligne.startswith(self.MARQUE):
                q.put(ligne[len(self.MARQUE):])
        q.put(None)                                  # l'ouvrier s'est arrêté

    def arreter(self):
        if self.p and self.p.poll() is None:
            try:
                if os.name == "nt":                         # Windows : taskkill /T emporte aussi le programme Java
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.p.pid)], capture_output=True)
                else:
                    os.killpg(self.p.pid, signal.SIGKILL)  # emporte aussi le programme Java
            except (ProcessLookupError, PermissionError, AttributeError, OSError):
                self.p.kill()
        self.p = None

    def executer(self, demande, temps):
        with self.verrou:
            if not self.p or self.p.poll() is not None:
                self._demarrer()
            try:
                self.p.stdin.write(json.dumps(demande) + "\n")
                self.p.stdin.flush()
                r = self.reponses.get(timeout=temps)
            except queue.Empty:
                self.arreter()
                raise subprocess.TimeoutExpired("ouvrier_spark", temps)
            except OSError:
                r = None
            if r is None:
                self.arreter()
                raise ValueError("ouvrier arrêté")
            return json.loads(r)


OUVRIER_SPARK = OuvrierSpark()
atexit.register(OUVRIER_SPARK.arreter)
OUVRIER_KERAS = OuvrierSpark("ouvrier_keras.py")
atexit.register(OUVRIER_KERAS.arreter)


def lancer(demande):
    """Exécute le code dans un programme à part, arrêté s'il dure trop longtemps."""
    def souci(t):
        return {"steps": [], "lignes": {}, "trop": False, "sortie": "",
                "erreur": {"type": "Arrêt", "ligne": None, "fr": t, "msg": ""},
                "verdict": {"ok": False, "t": t} if demande.get("exercice") else None}
    ex = demande.get("exercice") or {}
    if moteur_docker.est_docker(demande["code"]) or moteur_git.est_git(demande["code"]) or ex.get("docker") or ex.get("git") or demande.get("docker") or "git" in demande or ex.get("terminal") or "terminal" in demande or ex.get("tests_py") or "pytest" in demande:
        temps = SECONDES_ML                # Docker simulé, Git dans un dossier à part : aucun ouvrier à réveiller, même si une commande parle de Spark ou de Keras
        try:
            p = subprocess.run([sys.executable, "-I", str(ICI / "moteur.py")], input=json.dumps(demande),
                               capture_output=True, text=True, encoding="utf-8", timeout=temps, cwd=ICI)
            return json.loads(p.stdout.strip().split("\n")[-1])
        except subprocess.TimeoutExpired:
            return souci(f"Les commandes tournaient encore après {temps} secondes, je les ai arrêtées.")
        except ValueError:
            return souci("Le programme s'est arrêté brutalement. Relire les commandes et relancer.")
    temps = SECONDES_ML if any(m in demande["code"] for m in ("sklearn", "pandas", "numpy", "xgboost", "shap", "kmedoids", "umap", "matplotlib")) else SECONDES
    if "keras" in demande["code"] and "pyspark" not in demande["code"]:
        try:
            return OUVRIER_KERAS.executer(demande, SECONDES_KERAS)
        except subprocess.TimeoutExpired:
            return souci(f"Le code tournait encore après {SECONDES_KERAS} secondes, je l'ai arrêté. Réduire le nombre d'epochs.")
        except ValueError:
            return souci("Keras s'est arrêté brutalement. Relancer le code : il redémarre.")
    if "pyspark" in demande["code"]:
        try:
            return OUVRIER_SPARK.executer(demande, SECONDES_SPARK)
        except subprocess.TimeoutExpired:
            return souci(f"Le code tournait encore après {SECONDES_SPARK} secondes, je l'ai arrêté. Vérifier les boucles.")
        except ValueError:
            return souci("Spark s'est arrêté brutalement. Relancer le code : il redémarre.")
    try:
        p = subprocess.run([sys.executable, "-I", str(ICI / "moteur.py")], input=json.dumps(demande),
                           capture_output=True, text=True, encoding="utf-8",
                           timeout=temps, cwd=ICI)
        return json.loads(p.stdout.strip().split("\n")[-1])      # la réponse est toujours la dernière ligne
    except subprocess.TimeoutExpired:
        return souci(f"Le code tournait encore après {temps} secondes, je l'ai arrêté. Vérifier les boucles.")
    except ValueError:
        return souci("Le programme s'est arrêté brutalement. Relire le code et relancer.")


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
    finis = {m for m in {l["module"] for l in liste} if all(l["faite"] for l in liste if l["module"] == m and not l.get("approfondissement"))}
    ouvert = {}
    for l in liste:
        m = (l["module"], l.get("groupe"))   # dans « Outils », chaque outil (Git, Docker, FastAPI) se débloque à part
        libre = ouvert.setdefault(m, "apres" not in l or l["apres"] in finis)
        if not l["existe"]:
            l["statut"] = "avenir"
        elif l["faite"]:
            l["statut"] = "faite"
        else:
            l["statut"] = "ouverte" if libre or l["etapes"] else "verrouillee"
            if l.get("approfondissement"):   # facultative : jamais proposée d'office, et elle ne bloque pas la suite
                l["a_son_tour"] = False
                continue
            l["a_son_tour"] = libre      # une leçon commencée en avance reste ouverte, mais n'est pas proposée
            ouvert[m] = False
    return liste


@app.get("/api/lexique")
def lexique():
    """Les fiches du lexique : définition, utilité, exemple chiffré, notions voisines et leçons où les voir."""
    f = ICI / "lecons" / "lexique.json"
    return lire(f) if f.exists() else []


@app.get("/api/lecon/{n}")
def lecon(n: int):
    """La leçon, avec ses exercices et ceux que tu as déjà réussis."""
    l = lire_lecon(n)
    but = BUTS.get(str(n))
    if but:
        l["but"] = but                                 # « Le but » : la phrase, les étapes et le schéma de l'état final
    if l.get("langage") == "sql":
        l["tables"] = moteur_sql.tables()
    return {**l, "exercices": lire_exercices(n), "exos": lire_progression().get(str(n), {}).get("exos", {})}


@app.post("/api/executer")
def executer(c: Code):
    demande = {"code": c.code}
    if c.lecon is not None:
        try:
            l = lire_lecon(c.lecon)
            demande.update(limite(l))
            if l.get("docker"):
                demande["docker"] = l["docker"]       # le dossier du projet et les commandes de lancement des leçons Docker
            if "git" in l:
                demande["git"] = l["git"]             # ce qui est déjà en place au début d'une leçon Git
            if "terminal" in l:
                demande["terminal"] = l["terminal"]   # les dossiers et fichiers déjà là au début d'une leçon Terminal
            if "pytest" in l:
                demande["pytest"] = l["pytest"]       # une leçon de tests : le code est lancé par le vrai pytest
        except Exception:
            pass
    return lancer(demande)


def limite(l):
    """Une leçon qui entraîne un réseau peut demander plus d'étapes que la limite habituelle (600)."""
    m = l.get("etapes_max")
    return {"etapes_max": min(int(m), 6000)} if m else {}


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
    return lancer({"code": e.code, "exercice": ex, **limite(l), **({"docker": l["docker"]} if l.get("docker") else {}), **({"git": l["git"]} if "git" in l else {}), **({"terminal": l["terminal"]} if "terminal" in l else {}), **({"pytest": l["pytest"]} if "pytest" in l else {})})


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
