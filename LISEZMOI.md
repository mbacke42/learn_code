# Apprendre Python

Dans le terminal de VS Code, depuis ce dossier :

```
bash lancer.sh
```

L'application s'ouvre dans ton navigateur : http://127.0.0.1:8765. Pour l'arrêter : Ctrl + C.

## Avec Docker

Il faut Docker Desktop. Depuis ce dossier :

```
docker compose up --build
```

Puis ouvre http://localhost:8765. La première construction prend plusieurs minutes : Spark, Java et les
bibliothèques de machine learning et de réseaux de neurones (Keras avec JAX) pèsent environ 2,5 à 3,5 Go. Les fois suivantes, `docker compose up` suffit.

- Ta progression est rangée dans le dossier `sauvegarde/`, sur ton Mac. Elle survit quand tu reconstruis l'image.
- Après une modification du code ou des leçons, relance avec `--build`.
- Pour arrêter : Ctrl + C, ou `docker compose down`.
- L'application reste accessible seulement depuis ton ordinateur.

Sans Docker, `bash lancer.sh` marche toujours. Les deux façons ne partagent pas la même progression :
`progression.json` pour l'une, `sauvegarde/progression.json` pour l'autre. Pour passer de l'une à l'autre,
copie ce fichier.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `lancer.sh` | Installe les bibliothèques si besoin, puis lance l'application |
| `mac_xgboost.sh` | Relie XGBoost à un composant déjà présent dans ce dossier (Mac) |
| `app.py` | Le serveur : reçoit ton code, renvoie le résultat, garde ta progression |
| `moteur.py` | Exécute ton code ligne par ligne et explique chaque ligne |
| `dessins.py` | Suit scikit-learn et Keras pour dessiner le modèle à chaque étape |
| `ouvrier_keras.py` | Garde Keras chargé entre deux exécutions : la première prend 10 à 20 secondes, les suivantes quelques secondes |
| `moteur_spark.py` | Démarre Spark, et prépare le dessin du plan et des partitions |
| `moteur_sql.py` | Exécute tes requêtes SQL et montre chaque étape |
| `donnees/` | Les données des leçons. Les réseaux de neurones utilisent celles de tes TP : sonar, graines, diabète, logements, et une série inventée, demande (les colis de chaque jour pendant deux ans). Les autres sont inventées : livraisons, retards, pannes, clients, adresses, trajets, capteurs, quartiers, durées, attentes, commandes, tournées, départs, relevés, scans, export, courses, villes, délais, mois, et les dossiers colis et brut pour PySpark, sql pour le SQL |
| `lecons/` | Les leçons et leurs exercices, en texte : tu peux les modifier |
| `static/` | La page : HTML, CSS, JavaScript |
| `resultats/` | Créé par le dernier projet PySpark. Tu peux le supprimer |
| `Dockerfile`, `compose.yaml` | Pour lancer l'application dans Docker |
| `progression.json` | Créé quand tu réussis une étape. Supprime-le pour repartir de zéro |

PySpark a besoin de Java. Il est installé dans `.venv`, avec les autres bibliothèques : rien n'est ajouté
ailleurs sur ton Mac. Supprimer `.venv` enlève tout, et `bash lancer.sh` le recrée.

Ton code s'exécute vraiment sur ton ordinateur, comme dans un terminal. Ne colle pas dans
« Mon code » un programme que tu ne connais pas.

## Comment on avance

Le bouton de l'accueil ouvre toujours la bonne leçon : d'abord les révisions, puis la suite.
Une leçon s'ouvre quand la précédente est réussie. L'ordre est dans `lecons/parcours.json`.
