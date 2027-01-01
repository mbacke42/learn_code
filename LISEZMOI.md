# Apprendre Python

Une application pour apprendre Python, pandas, les statistiques, le machine learning, les réseaux de neurones,
SQL, l'ingénierie de données (entrepôt, qualité, Parquet, pipelines ETL, orchestration), PySpark, Docker, FastAPI et Git, en voyant ce que fait chaque ligne de code. Elle marche sur Mac, Windows et Linux.

## Deux façons de la lancer

### 1. Avec Docker : le plus simple, pareil sur tous les ordinateurs

Il faut seulement [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Mac, Windows ou Linux).
Dans un terminal ouvert dans ce dossier :

```
docker compose up --build
```

Puis ouvrir http://localhost:8765. La première construction prend plusieurs minutes : Python, Java, Git,
Spark et les bibliothèques de machine learning et de réseaux de neurones (Keras avec JAX) pèsent environ
2,5 à 3,5 Go. Les fois suivantes, `docker compose up` suffit.

- Toutes les leçons marchent, sans rien installer d'autre.
- La progression est rangée dans le dossier `sauvegarde/`, sur l'ordinateur. Elle survit quand on reconstruit l'image.
- Après une modification du code ou des leçons, relancer avec `--build`.
- Pour arrêter : Ctrl + C, ou `docker compose down`.
- L'application reste accessible seulement depuis l'ordinateur.

### 2. Avec Python, directement

Il faut [Python](https://www.python.org/downloads/) 3.9 ou plus récent (3.11 ou 3.12 conseillé), et
[Git](https://git-scm.com/downloads) pour les leçons Git. La première fois, l'installation des bibliothèques
prend plusieurs minutes ; elles vont dans le dossier `.venv`, rien n'est ajouté ailleurs.

| Système | Ce qu'il faut faire |
|---|---|
| **Mac** | Dans le terminal (ou celui de VS Code), depuis ce dossier : `bash lancer.sh`. Python et Git viennent avec les outils de développement d'Apple : s'ils manquent, le Mac propose de les installer. |
| **Windows** | Double-cliquer sur `lancer.bat` (ou taper `lancer.bat` dans un terminal ouvert dans ce dossier). Pendant l'installation de Python, cocher « Add python.exe to PATH ». Pour Git, installer « Git for Windows ». |
| **Linux** | `bash lancer.sh`. Si besoin : `sudo apt install python3-venv git` (Debian, Ubuntu). |

L'application s'ouvre dans le navigateur : http://127.0.0.1:8765. Pour l'arrêter : Ctrl + C.

Ce qu'il faut savoir selon le système :

- **PySpark a besoin de Java.** Il est installé tout seul dans `.venv` sur Mac, sur Windows et sur les PC Linux
  (processeurs Intel ou AMD). Sur un Linux à processeur ARM, installer Java 17 : `sudo apt install openjdk-17-jre-headless`.
- **Sous Windows, Spark ne sait pas écrire de fichiers** sans un outil en plus (winutils). Les leçons PySpark
  marchent, sauf l'écriture du mini-projet final : pour celui-là, utiliser Docker.
- **XGBoost sur Mac** a besoin d'un composant que `lancer.sh` relie tout seul. Si un message le demande : `brew install libomp`.

Les deux façons ne partagent pas la même progression : `progression.json` pour l'une,
`sauvegarde/progression.json` pour l'autre. Pour passer de l'une à l'autre, copier ce fichier.

## Partager l'application

Partage le dossier sans `.venv`, `progression.json` ni `sauvegarde/` : chacun recrée les siens au premier
lancement. Avec Git, c'est automatique (ils sont dans `.gitignore`), et `.gitattributes` garde des fins de
ligne justes entre Mac, Windows et Linux. En zip, supprimer ces trois éléments avant de compresser.

Si un camarade a une erreur, lui demander le message complet affiché dans le terminal.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `lancer.sh`, `lancer.bat` | Installent les bibliothèques si besoin, puis lancent l'application (Mac et Linux ; Windows) |
| `mac_xgboost.sh` | Relie XGBoost à un composant déjà présent dans ce dossier (Mac) |
| `app.py` | Le serveur : reçoit le code, renvoie le résultat, garde la progression |
| `moteur.py` | Exécute le code ligne par ligne et explique chaque ligne |
| `dessins.py` | Suit scikit-learn et Keras pour dessiner le modèle à chaque étape |
| `ouvrier_keras.py` | Garde Keras chargé entre deux exécutions : la première prend 10 à 20 secondes, les suivantes quelques secondes |
| `moteur_spark.py` | Démarre Spark, et prépare le dessin du plan et des partitions |
| `moteur_sql.py` | Exécute les requêtes SQL et montre chaque étape |
| `donnees/` | Les données des leçons. Les réseaux de neurones utilisent celles des TP : sonar, graines, diabète, logements. Les autres sont inventées : livraisons, retards, pannes, clients, adresses, trajets, capteurs, quartiers, durées, attentes, commandes, tournées, départs, relevés, scans, export, courses, villes, délais, mois, et les dossiers colis et brut pour PySpark, sql pour le SQL |
| `lecons/` | Les leçons et leurs exercices, en texte : on peut les modifier |
| `lecons/lexique.json` | Le lexique : 172 notions, chacune avec sa définition, à quoi elle sert concrètement, un exemple chiffré, ce qu'il ne faut pas confondre et les leçons où la voir |
| `outils/lexique/` | Le programme qui écrit `lexique.json` : une fiche par notion, rangées par thème. Pour ajouter ou corriger une notion, modifier le fichier du thème, puis lance `python3 outils/lexique/lexique.py` |
| `moteur_docker.py` | Un Docker simulé pour les leçons Docker : il suit les vraies règles (images, conteneurs, ports, variables, volumes) et répond comme le vrai, mais instantanément et sans internet |
| `moteur_docker_image.py` | La construction des images du Docker simulé : le Dockerfile, ses couches et son cache, pip, et le vrai code Python lancé dans un conteneur (scripts, API FastAPI) |
| `moteur_projet.py` | Les missions Python du projet Docker : le modèle enregistré avec joblib et l'API FastAPI, exécutés pour de vrai |
| `projets/retards-api/` | Le projet Docker en vrais fichiers (entraînement, API, Dockerfile), à lancer avec Docker Desktop : voir son LISEZMOI |
| `moteur_docker_compose.py` | Docker Compose pour le Docker simulé : compose.yaml, le réseau du projet où chaque service est joignable par son nom |
| `outils/docker/` | Les programmes qui écrivent les leçons Docker et vérifient chaque exercice avec le simulateur |
| `moteur_git.py` | Les leçons Git : le vrai Git, lancé dans un dossier temporaire isolé, avec un faux GitHub ; il lit l'état du dépôt après chaque commande pour le dessin |
| `outils/git/` | Les programmes qui écrivent les leçons Git et vérifient chaque exercice avec le vrai Git |
| `outils/cours/`, `outils/aide/` | Les programmes qui écrivent `static/contenus/cours.json` (les cours ; les modèles sont dans `outils/cours/modeles.py`) et `static/contenus/aide.json` (les aide-mémoire). Pour corriger un texte, modifier le programme puis lance `python3 outils/cours/cours.py` ou `python3 outils/aide/aide.py` |
| `bibliotheque/ia/` | La bibliothèque des leçons d'IA : tokeniseur BPE, embeddings de démonstration, LLM simulé, base de documents, outils d'agent |
| `donnees/ia/` | Les procédures inventées de l'entreprise, 200 réclamations de clients classées (`reclamations.csv`, écrit par `outils/ia/reclamations.py`), des messages et le jeu de test des leçons d'IA |
| `outils/ia/` | Les programmes qui écrivent les leçons d'IA et vérifient chaque exercice avec le vrai moteur (`python3 outils/ia/ia.py`) |
| `bibliotheque/web/` | La bibliothèque des leçons d'API : `demander(app, "/adresse")` interroge l'application FastAPI comme curl, sans lancer de serveur, et une petite API de suivi des colis toute faite |
| `outils/api/` | Les programmes qui écrivent l'étape « Construire une API » (leçons 435 à 439, avant le projet Docker) et vérifient chaque exercice avec le vrai FastAPI (`python3 outils/api/api.py`) |
| `outils/terminal/` | Les programmes qui écrivent l'outil Terminal (leçons 801 à 843) et vérifient chaque exercice avec le vrai moteur du terminal (`python3 outils/terminal/terminal.py`) |
| `moteur_pytest.py` | Les leçons pytest : lance le vrai pytest sur le fichier de tests, dans un processus à part, et prépare le tableau des tests ; il vérifie aussi que les tests attrapent des versions cassées de la fonction |
| `outils/tests_py/` | Les programmes qui écrivent l'outil pytest (leçons 901 à 933) et vérifient chaque exercice avec le vrai pytest (`python3 outils/tests_py/tests_py.py`) |
| `outils/modules/` | Range les leçons dans les modules et les étapes : « Outils » (Terminal, Git, Docker, FastAPI, pytest) et « Ingénierie de données » (SQL, modélisation, qualité, formats, ETL, orchestration, PySpark). Les autres générateurs le relancent tout seuls ; à la main : `python3 outils/modules/modules.py` |
| `outils/donnees/` | Les programmes qui écrivent les étapes d'ingénierie de données entre le SQL et PySpark (leçons 701 à 743) et vérifient chaque exercice avec le vrai moteur (`python3 outils/donnees/donnees.py`) |
| `donnees/entrepot/` | Les fichiers de ces étapes : l'export du logiciel de transport, la dimension clients, les arrivages à contrôler, un fichier par jour pour l'ETL |
| `outils/fonctions/` | Les programmes qui écrivent l'étape « Écrire ses fonctions » des Fondements (leçons 131 à 139) et la leçon 140 sur apply et agg, et vérifient chaque exercice avec le vrai moteur (`python3 outils/fonctions/fonctions.py`) |
| `static/rubriques.js` | Les pages Cours, Simulateurs et Aide-mémoire. Les simulateurs y sont calculés directement, sans serveur |
| `static/katex/` | KaTeX, qui affiche les formules de maths, avec sa licence libre |
| `static/` | La page : HTML, CSS, JavaScript. Les polices (Rubik pour les titres, Inter pour le texte, JetBrains Mono pour le code) sont dans `static/polices/`, avec leur licence libre : l'appli n'a pas besoin d'internet pour les afficher |
| `resultats/` | Créé par les leçons qui écrivent des fichiers (Parquet, partitions, le dernier projet PySpark). On peut le supprimer |
| `Dockerfile`, `compose.yaml` | Pour lancer l'application dans Docker |
| `.gitignore`, `.gitattributes` | Ce que Git ne garde pas, et les fins de ligne selon le système |
| `progression.json` | Créé quand on réussit une étape. Le supprimer pour repartir de zéro |

Supprimer `.venv` enlève tout ce qui a été installé, et `lancer.sh` ou `lancer.bat` le recrée.

Le code s'exécute vraiment sur l'ordinateur, comme dans un terminal. Ne pas coller dans
« Mon code » un programme inconnu.

## Les leçons Terminal

Dans le module « Outils », outil Terminal : c'est le premier, et il se fait dès la fin des Fondements. On tape des commandes
(pwd, cd, ls, mkdir, cp, mv, rm, cat, head, grep, sort, uniq, cut, le tuyau |, > et >>, les variables, les scripts, python3), une par ligne.
Le terminal est simulé en Python (moteur_terminal.py) : il travaille sur de vrais fichiers, dans un dossier personnel temporaire
(/home/eleve) effacé après chaque essai. Il marche pareil sur Mac, Windows et Linux, même sans bash. Le dessin montre l'arbre
des dossiers, l'endroit où on est, ce qui apparaît ou disparaît, et chaque étage d'un tuyau.

## Les leçons pytest

Dans le module « Outils », outil pytest : il se fait après les Fondements (et la leçon 932 utilise FastAPI). On écrit des tests
(assert, approx, raises, parametrize, fixtures, tmp_path, TestClient) sur les fonctions des livraisons, et l'appli lance le vrai pytest.
Le dessin montre chaque test, réussi ou échoué, avec ce qui a été obtenu et ce qui était attendu. Dans les exercices « attrape le bug »,
l'appli remplace la fonction par des versions cassées : les tests doivent les faire échouer toutes.

## Les leçons Docker

Dans le module « Outils », outil Docker (chaque outil se débloque indépendamment des autres). On tape des commandes `docker` (et `curl` pour tester un
port), une par ligne. Le Docker de l'appli est simulé : rien n'est installé ni téléchargé sur l'ordinateur,
et chaque commande montre ce qu'elle change sur la machine : les images, les conteneurs, les ports, les volumes.
Les messages sont ceux du vrai Docker, expliqués en français. Pour essayer en vrai, installer Docker Desktop.

Le parcours Docker : image et conteneur, écrire un Dockerfile, ports, variables et volumes, l'étape « Construire une API » avec FastAPI, le projet
« Mettre le modèle de retard en Docker » (une vraie API FastAPI), Docker Compose, puis les bonnes pratiques
et un mini-projet ETL. Le code Python des conteneurs tourne pour de vrai ; la base PostgreSQL est simulée.

## Les leçons Git

Dans le module « Outils », outil Git : on peut le commencer dès la fin des Fondements. On tape des commandes `git` (et `echo`, `cat`, `ls`,
`mkdir`, `rm`, `mv`, `cd` pour les fichiers), une par ligne. C'est le vrai Git, lancé dans un dossier
temporaire effacé après chaque exécution : les vrais projets ne sont jamais touchés. Le dessin montre les
trois zones (le dossier, la zone d'attente, le dépôt), le graphe des commits et ses branches, et un faux
GitHub pour `push`, `pull` et `clone`, sans compte ni internet.

Pour que tout le monde voie la même chose sur Mac, Windows et Linux, l'appli ignore la configuration Git de
l'ordinateur : même auteur (« Élève »), mêmes dates, branche `main`, messages de Git en anglais (expliqués
en français). Il faut Git installé, sauf avec Docker où il est déjà là.

Le parcours Git a trois étapes de quatre leçons :

- **Premiers pas** : créer un dépôt, enregistrer des versions, choisir ce qui part dans un commit, relire l'historique.
- **Voir et défaire** : `git diff`, `git restore`, `git revert`, `git commit --amend`, le fichier `.gitignore`.
- **Les branches et GitHub** : `git switch -c`, `git merge`, régler un conflit, puis `push`, `clone` et `pull`
  avec un faux GitHub (on joue aussi le collègue, dans un deuxième dossier).

## Les leçons d'ingénierie d'IA

Le module « Ingénierie d'IA » (21 leçons, 7 étapes) apprend à construire des assistants avec un LLM :
les tokens et les embeddings, l'attention, les prompts et le JSON, le RAG, les agents, l'évaluation,
puis le coût, les pannes et la sécurité en production. Deux mini-projets : un assistant RAG fait main sur
les procédures de l'entreprise, et un agent SQL qui ne peut rien casser.

Dans les étapes 1 et 2, on code soi-même chaque mécanisme avec NumPy : le comptage des paires d'un
tokeniseur BPE, la similarité cosinus, le vecteur d'une phrase (sur les 200 réclamations), l'attention
avec son masque, la température, top-k et top-p, et la boucle qui écrit une phrase mot après mot.
Dans les étapes 3 et 4, on écrit ses gabarits de prompt, on lit et valide le JSON des réponses, on compare
sur les 200 réclamations un modèle classique (TF-IDF et régression logistique) et le LLM, puis on code
soi-même la recherche d'un RAG (découpage, TF-IDF, top-k) et le prompt qui cite ses sources.
Dans les étapes 5 à 7, on code l'aiguillage des outils, la boucle d'un agent et ses garde-fous (sur
`ia.BaseLivraisons()`, une copie de la base qu'on peut casser sans risque), la notation d'un jeu de test,
un test A/B avec intervalle bootstrap, un cache, les nouvelles tentatives quand le service tombe en panne
(`ia.LLM(pannes=0.4)`), et les protections contre l'injection de prompt.
Chaque leçon a 6 exercices, du facile au difficile.

Les leçons utilisent la bibliothèque `bibliotheque/ia/`. Son modèle de langage est **simulé** : il répond
tout de suite, sans internet ni compte, et toujours de la même façon, ce qui permet de corriger les
exercices. Il a les défauts des vrais modèles (réponses vagues à un prompt vague, hallucinations sans
contexte, injections de prompt), pour qu'on apprenne à s'en protéger. Le tokeniseur, la recherche dans
les documents, l'attention et les requêtes SQL sont, eux, de vrais calculs.

Pour essayer un vrai modèle dans le Bac à sable, créer un fichier `.env` dans le dossier de l'appli
(il n'est jamais envoyé sur Git) :

```
IA_FOURNISSEUR=anthropic        # ou openai
IA_CLE_API=ta-clé
IA_MODELE=le-nom-du-modèle
```

puis écrire `llm = ia.LLM("vrai")`. Le vrai modèle répond aux textes ; les outils des agents restent ceux
du modèle simulé. Cette partie n'a pas pu être testée avec une vraie clé.

## Cours, simulateurs et aide-mémoire

Trois onglets en haut, à côté du parcours :

- **Cours** : d'abord 15 chapitres sur les modèles de machine learning : régression linéaire, Ridge et Lasso,
  régression logistique, arbre de décision, forêt aléatoire, boosting, k plus proches voisins, Naive Bayes,
  SVM, K-means, ACP, DBSCAN, le neurone, le réseau de neurones et la rétropropagation, les modèles de survie.
  Chacun suit le même plan : l'idée, la formule,
  comment il apprend, les réglages qui comptent, forces et faiblesses, le code et les questions d'entretien.
  Puis 7 chapitres d'IA générative (Transformers, embeddings, RAG, agents, évaluation, fine-tuning et LoRA,
  mise en production), et enfin les fondations : 12 chapitres de statistiques, de maths pour le ML et de théorie du ML. À droite : le sommaire, des liens vers les leçons qui mettent
  le chapitre en pratique, et les notes (gardées sur l'ordinateur).
- **Simulateurs** : 13 expériences à manipuler avec des curseurs : le théorème central limite,
  l'intervalle de confiance, la p-value, le taux d'apprentissage, le sur-apprentissage,
  le seuil de classification, les k plus proches voisins, la marge d'un SVM, K-means pas à pas,
  et pour l'IA générative : l'attention, la température et le top-p, la recherche dans un RAG et la boucle d'un agent.
- **Aide-mémoire** : 12 fiches d'une page (pandas, NumPy, Matplotlib, scikit-learn, métriques, SQL,
  PySpark, Git, Docker, formules de stats, LLM et prompts, RAG et agents), à copier ou à imprimer sur une feuille A4.

## Le lexique

Dans les textes des leçons, les mots du lexique sont soulignés en pointillés : passer la souris dessus pour
la définition courte, cliquer pour la fiche complète. Dans le code, cliquer sur un mot (`Dropout`, `groupby`…) :
une étiquette ouvre sa fiche. L'onglet « Lexique » les montre toutes, avec une recherche et un filtre par thème.
Les notions de Docker et de Git ne sont soulignées que dans leurs leçons : « image », « dépôt » ou « branche »
veulent dire autre chose ailleurs. Quand un mot a deux fiches (`merge` : la jointure de pandas, la fusion
de Git), c'est celle de la leçon en cours qui s'ouvre.

## Comment on avance

La page d'accueil présente l'appli et propose une recherche (⌘ K sur Mac, Ctrl K ailleurs, depuis n'importe quelle page) dans les leçons, le lexique, les cours et les aide-mémoire. Sa carte « Reprendre » ouvre toujours la bonne leçon : d'abord les révisions, puis la suite.
Une leçon s'ouvre quand la précédente est réussie. L'ordre est dans `lecons/parcours.json`.

## Licence

Licence MIT (voir le fichier `LICENSE`) : on peut utiliser, modifier et partager cette application, à condition de garder la mention du nom de l'auteur, Pape Ndiogou SEYE. Les polices et KaTeX gardent leur propre licence libre.
