"""Docker, étape 5 : le projet « Mettre ton modèle de retard en Docker » (leçon 441),
et le même projet en vrais fichiers dans projets/retards-api/.
Pour régénérer et vérifier : python3 outils/docker/lecons_projet.py"""
import json
import shutil
import sys
from commun import ex, verifier, ecrire, ICI, md

sys.path.insert(0, str(ICI))
import moteur

ETAPE, TITRE = 5, "Docker : mettre un modèle en service"
BUT = "Tu sauras transformer un modèle entraîné en une API que n'importe qui peut lancer avec deux commandes."

ENTRAINER = '''import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression

df = pd.read_csv("donnees/retards.csv")
X = df[["distance", "trafic"]]
y = df["retard"]
modele = LogisticRegression()
modele.fit(X, y)
joblib.dump(modele, "modele.joblib")
print("modèle enregistré, justesse sur les données :", round(modele.score(X, y), 3))
'''
API = '''import joblib
import pandas as pd
from fastapi import FastAPI

app = FastAPI()
modele = joblib.load("modele.joblib")


@app.get("/prevoir")
def prevoir(distance: float, trafic: float):
    x = pd.DataFrame([[distance, trafic]], columns=["distance", "trafic"])
    proba = modele.predict_proba(x)[0, 1]
    return {"distance": distance, "trafic": trafic, "proba_retard": round(float(proba), 3)}
'''
REQ = "fastapi==0.115.6\nuvicorn==0.34.0\npandas==2.2.3\nscikit-learn==1.6.0\njoblib==1.4.2\n"
REQ_SANS = "fastapi==0.115.6\nuvicorn==0.34.0\npandas==2.2.3\njoblib==1.4.2\n"
DOCKERFILE = '''FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY modele.joblib api.py .
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
'''
IGNORE = ".venv/\n__pycache__/\n*.ipynb\ndonnees/\nentrainer.py\n"
CURL = 'curl "http://localhost:8000/prevoir?distance=120&trafic=80"'
LANCER = ["docker run -d --name api -p 8000:8000 retards-api", CURL]

with open(ICI / "donnees" / "retards.csv", encoding="utf-8") as f:
    CSV = f.read()
FICHIERS = {"entrainer.py": {"texte": ENTRAINER}, "donnees/retards.csv": {"texte": CSV}, "modele.joblib": {"genere": "modele_retards", "taille": 0.001},
            "api.py": {"texte": API}, "requirements.txt": {"texte": REQ}}
F_SANS_DF = {k: v for k, v in FICHIERS.items()}
F_AVEC_DF = {**FICHIERS, "Dockerfile": {"texte": DOCKERFILE}}
F_PANNE = {**F_AVEC_DF, "requirements.txt": {"texte": REQ_SANS}}

L = [{"id": 441, "module": "Ingénierie de données", "etape": ETAPE, "numero": 1, "type": "projet", "langage": "docker", "attente": "Docker répond…",
      "titre": "Projet : mettre ton modèle de retard en Docker",
      "intro": "Le dépôt veut une petite application qui donne, pour une livraison, la probabilité qu'elle soit en retard. Tu vas faire tout le chemin d'un modèle mis en service : l'entraîner et l'enregistrer, l'emballer dans une API FastAPI, écrire son Dockerfile, le lancer, le tester, puis réparer la version d'un collègue. Les missions Python tournent pour de vrai ; la dernière réponse de ton API vient vraiment de ton modèle. Pour le refaire avec le vrai Docker, le dossier projets/retards-api de l'appli contient les mêmes fichiers et les commandes.",
      "deja": "La régression logistique (Machine learning, étape 1), et les étapes Docker 2 à 4.",
      "nouveau": "Enregistrer un modèle avec joblib, écrire une API avec FastAPI, et la mettre dans une image Docker que n'importe qui peut lancer.",
      "docker": {"fichiers": F_SANS_DF},
      "ecrire": {"consigne": "Fais les cinq missions dans l'ordre.", "indices": [], "exercice": ex("docker ps", "Bravo.")}}]

M1 = {"titre": "Entraîner et enregistrer le modèle", "langage": "python", "fichier": "entrainer.py",
      "consigne": "Dans entrainer.py : lis donnees/retards.csv avec pandas.\nX contient les colonnes distance et trafic, y la colonne retard (1 = en retard).\nEntraîne une LogisticRegression sur toutes les lignes : c'est le modèle qu'on met en service, il apprend sur tout l'historique.\nEnregistre-le avec joblib.dump(modele, \"modele.joblib\").",
      "indice": "import joblib, puis à la fin : joblib.dump(modele, \"modele.joblib\").",
      "code": "import joblib\nimport pandas as pd\nfrom sklearn.linear_model import LogisticRegression\n\n# 1. lis les données\n\n# 2. X et y\n\n# 3. entraîne le modèle\n\n# 4. enregistre-le dans modele.joblib\n",
      "solution": ENTRAINER,
      "pourquoi": "joblib.dump écrit tout le modèle appris (ses coefficients) dans un fichier. L'API le relira au démarrage avec joblib.load, sans réentraîner. On entraîne sur toutes les lignes : l'évaluation sur un jeu de test se fait avant, pour choisir le modèle.",
      "exercice": {"projet": "entrainer", "bravo": "Mission 1 réussie : modele.joblib contient ton modèle entraîné."}}
M2 = {"titre": "Écrire l'API", "langage": "python", "fichier": "api.py",
      "consigne": "Dans api.py : crée l'application avec app = FastAPI(), et charge le modèle une fois, au démarrage : modele = joblib.load(\"modele.joblib\").\nÉcris une adresse GET /prevoir qui reçoit distance et trafic (deux nombres), et renvoie un dictionnaire avec distance, trafic et proba_retard : la probabilité de retard arrondie à 3 décimales.\nLe modèle attend un DataFrame avec les colonnes distance et trafic.",
      "indice": "@app.get(\"/prevoir\") au-dessus de def prevoir(distance: float, trafic: float): ; la probabilité de retard est modele.predict_proba(x)[0, 1].",
      "code": "import joblib\nimport pandas as pd\nfrom fastapi import FastAPI\n\napp = FastAPI()\n# charge le modèle\n\n\n# l'adresse /prevoir\n",
      "solution": API,
      "pourquoi": "FastAPI transforme la fonction en adresse web : les paramètres de la fonction deviennent ?distance=…&trafic=…, et le dictionnaire renvoyé devient du JSON. Le modèle est chargé une seule fois, pas à chaque demande : c'est beaucoup plus rapide.",
      "exercice": {"projet": "api", "solution": API, "bravo": "Mission 2 réussie : ton API répond, avec la vraie probabilité calculée par ton modèle."}}
M3 = {"titre": "Écrire le Dockerfile", "langage": "docker", "fichier": "Dockerfile",
      "consigne": "Écris le Dockerfile de l'API, dans le dossier du projet (bouton « Fichiers du projet ») :\npython:3.12-slim, dossier /app ;\ncopie requirements.txt et installe-le avec pip, sans cache ;\ncopie ensuite seulement modele.joblib et api.py ;\nindique avec EXPOSE que l'API écoute sur le port 8000 ;\nau démarrage : uvicorn api:app --host 0.0.0.0 --port 8000.\nL'appli construit l'image (retards-api), lance un conteneur avec -p 8000:8000 et appelle ton API.",
      "indice": 'CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"] ; sans --host 0.0.0.0, l\'API n\'écoute que dans le conteneur.',
      "code": "FROM python:3.12-slim\n",
      "solution": DOCKERFILE,
      "pourquoi": "Les bibliothèques d'abord, le code ensuite : quand tu changes api.py ou que tu réentraînes le modèle, pip vient du cache et la construction prend une seconde. --host 0.0.0.0 fait écouter l'API sur toutes les adresses du conteneur, donc aussi sur celle que Docker relie à ton ordinateur.",
      "exercice": ex(DOCKERFILE, "Mission 3 réussie : ton API tourne dans un conteneur et répond depuis ton ordinateur.", mode="dockerfile", fichiers=F_SANS_DF, tag="retards-api",
                     lancer=LANCER + ["docker logs api"], api=True, cmd=False, ordre_cache=r"COPY (api|modele|\.)",
                     requis=[[r"0\.0\.0\.0", "Ajoute --host 0.0.0.0 à la commande uvicorn : sans lui, l'API n'écoute que dans le conteneur et ton ordinateur ne peut pas la joindre."]])}
M4 = {"titre": "Construire, lancer, tester", "langage": "docker", "fichier": "commandes.sh",
      "consigne": "Le Dockerfile est maintenant dans le dossier du projet. Tape les commandes :\nconstruis l'image retards-api ;\nlance-la en arrière-plan sous le nom api, avec le port 8000 de ton ordinateur relié au port 8000 du conteneur ;\nappelle l'API pour une livraison de 120 km avec un trafic de 80 : " + CURL,
      "indice": "docker build -t retards-api . puis docker run -d --name api -p 8000:8000 retards-api", "code": None,
      "solution": "docker build -t retards-api .\ndocker run -d --name api -p 8000:8000 retards-api\n" + CURL,
      "pourquoi": "Ces trois commandes suffisent à n'importe qui pour utiliser ton modèle : pas besoin d'installer Python, pandas ou scikit-learn, ni de connaître ton code.",
      "exercice": ex("docker build -t retards-api .\ndocker run -d --name api -p 8000:8000 retards-api\n" + CURL, "Mission 4 réussie : ton modèle répond, servi par Docker.",
                     fichiers=F_AVEC_DF, api=True, curl=True)}
M5 = {"titre": "Réparer la version d'un collègue", "langage": "docker", "fichier": "commandes.sh",
      "consigne": "Un collègue a refait requirements.txt : l'image se construit, mais l'API ne répond pas.\n1) Lis les messages du conteneur pour comprendre.\n2) Corrige requirements.txt avec une ligne de plus : echo \"…\" >> requirements.txt\n3) Reconstruis l'image, supprime l'ancien conteneur, relance-le et teste.",
      "indice": "docker logs api montre ModuleNotFoundError: No module named 'sklearn' : il manque scikit-learn==1.6.0 dans requirements.txt.",
      "code": "docker build -t retards-api .\ndocker run -d --name api -p 8000:8000 retards-api\n" + CURL + "\n",
      "solution": "docker build -t retards-api .\ndocker run -d --name api -p 8000:8000 retards-api\n" + CURL + "\ndocker logs api\necho \"scikit-learn==1.6.0\" >> requirements.txt\ndocker build -t retards-api .\ndocker rm -f api\ndocker run -d --name api -p 8000:8000 retards-api\n" + CURL,
      "pourquoi": "Le modèle a été enregistré avec scikit-learn : pour le relire, joblib a besoin de scikit-learn, même si api.py ne l'importe jamais. Et docker logs est toujours le premier réflexe quand un conteneur s'arrête.",
      "exercice": ex("docker build -t retards-api .\ndocker run -d --name api -p 8000:8000 retards-api\n" + CURL + "\ndocker logs api\necho \"scikit-learn==1.6.0\" >> requirements.txt\ndocker build -t retards-api .\ndocker rm -f api\ndocker run -d --name api -p 8000:8000 retards-api\n" + CURL,
                     "Projet terminé : tu as entraîné, emballé, lancé et réparé un modèle en service.", fichiers=F_PANNE, api=True, curl=True,
                     requis=[[r"docker logs api", "Commence par lire les messages du conteneur : docker logs api."], [r"scikit-learn", "Ajoute scikit-learn à requirements.txt, avec sa version : echo \"scikit-learn==1.6.0\" >> requirements.txt"]])}
EXOS = {441: [M1, M2, M3, M4, M5]}

PARCOURS = [{"id": 441, "titre": "Projet : mettre ton modèle de retard en Docker", "sujet": "Projet"}]

LISEZMOI = f"""# retards-api : un modèle de retard, servi par Docker

Le même projet que dans l'appli (Ingénierie de données, étape 5), en vrais fichiers, pour le refaire avec le vrai Docker.

## Ce qu'il faut

- Docker Desktop, lancé ;
- Python avec pandas et scikit-learn, seulement pour entraîner le modèle (l'appli les a déjà).

## Les étapes

1. Entraîner et enregistrer le modèle (crée modele.joblib) :

       python3 entrainer.py

2. Construire l'image, puis lancer l'API :

       docker build -t retards-api .
       docker run -d --name api -p 8000:8000 retards-api

3. Tester, dans le terminal ou dans ton navigateur :

       {CURL}

   FastAPI écrit aussi une documentation interactive : http://localhost:8000/docs

4. Les messages de l'API, puis le ménage :

       docker logs api
       docker rm -f api

## Les fichiers

| Fichier | Rôle |
|---|---|
| `entrainer.py` | entraîne la régression logistique sur donnees/retards.csv et l'enregistre dans modele.joblib |
| `api.py` | l'API FastAPI : charge le modèle au démarrage, répond sur /prevoir |
| `requirements.txt` | les bibliothèques de l'image, versions figées ; scikit-learn est nécessaire pour relire le modèle |
| `Dockerfile` | la recette de l'image : les bibliothèques d'abord, le code ensuite, pour profiter du cache |
| `.dockerignore` | ce qui n'est jamais envoyé à Docker : environnement virtuel, notebooks, données brutes |

Attention : le modèle doit être relu avec la même version de scikit-learn que celle qui l'a enregistré.
Si `python3 entrainer.py` utilise une autre version que celle de requirements.txt, mets les deux à la même.
"""


def projet_reel():
    d = ICI / "projets" / "retards-api"
    if d.exists():
        shutil.rmtree(d)
    (d / "donnees").mkdir(parents=True)
    for nom, texte in {"entrainer.py": ENTRAINER, "api.py": API, "requirements.txt": REQ, "Dockerfile": DOCKERFILE, ".dockerignore": IGNORE, "LISEZMOI.md": LISEZMOI}.items():
        (d / nom).write_text(texte, encoding="utf-8")
    (d / "donnees" / "retards.csv").write_text(CSV, encoding="utf-8")
    print("projet réel écrit :", sorted(p.name for p in d.iterdir()))


def verifier_python():
    pb = []
    for x in (M1, M2):
        e = x["exercice"]
        ok = moteur.corriger(x["solution"], e)
        if not ok["verdict"]["ok"]:
            pb.append((x["titre"], "solution", ok["verdict"]["t"]))
        print(f"  {x['titre']} : solution → {ok['verdict']['t'][:90]}")
        ko = moteur.corriger(x["code"], e)
        if ko["verdict"]["ok"]:
            pb.append((x["titre"], "le code de départ passe"))
        print(f"  {x['titre']} : départ → {ko['verdict']['t'][:110]}")
    pieges = {
        "entrainer sans dump": ENTRAINER.replace('joblib.dump(modele, "modele.joblib")\n', ""),
        "entrainer nom": ENTRAINER.replace('"modele.joblib"', '"modele.pkl"'),
        "entrainer avec retard": ENTRAINER.replace('[["distance", "trafic"]]', '[["distance", "trafic", "retard"]]'),
        "api predict": API.replace("modele.predict_proba(x)[0, 1]", "modele.predict(x)[0]"),
        "api route": API.replace('"/prevoir"', '"/prevision"'),
        "api param": API.replace("trafic: float", "trafic_moyen: float"),
    }
    for n, c in pieges.items():
        e = (M1 if n.startswith("entrainer") else M2)["exercice"]
        v = moteur.corriger(c, e)["verdict"]
        print(f"  piège {n} → {v['t'][:120]}")
        if v["ok"]:
            pb.append((n, "piège accepté"))
    return pb


if __name__ == "__main__":
    pb = verifier_python()
    for x in (M3, M4, M5):
        e = x["exercice"]
        v = md.corriger(x["solution"], e)["verdict"]
        print(f"  {x['titre']} : solution → {v['t'][:90]}")
        if not v["ok"]:
            pb.append((x["titre"], v["t"]))
        dep = x["code"] or "docker ps"
        v = md.corriger(dep, e)["verdict"]
        print(f"  {x['titre']} : départ → {v['t'][:120]}")
        if v["ok"]:
            pb.append((x["titre"], "le départ passe"))
    for n, c in {"host oublié": DOCKERFILE.replace('"--host", "0.0.0.0", ', ""), "ordre": DOCKERFILE.replace("COPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY modele.joblib api.py .", "COPY modele.joblib api.py requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt"),
                 "COPY . .": DOCKERFILE.replace("COPY modele.joblib api.py .", "COPY . ."), "sans modèle": DOCKERFILE.replace("COPY modele.joblib api.py .", "COPY api.py .")}.items():
        v = md.corriger(c, M3["exercice"])["verdict"]
        print(f"  piège Dockerfile {n} → {v['t'][:130]}")
        if v["ok"]:
            pb.append((n, "piège Dockerfile accepté"))
    for p in pb:
        print("PROBLÈME", p)
    if pb:
        sys.exit(1)
    ecrire(L, EXOS, PARCOURS, ETAPE, TITRE, BUT, apres=434)
    projet_reel()
