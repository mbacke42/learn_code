# retards-api : un modèle de retard, servi par Docker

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

       curl "http://localhost:8000/prevoir?distance=120&trafic=80"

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
