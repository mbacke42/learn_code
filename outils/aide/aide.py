"""Génère static/contenus/aide.json : les aide-mémoire de l'application.

Chaque fiche tient sur une page A4 : quatre blocs de lignes « code → ce que ça fait »,
puis les pièges fréquents. Lancer : python outils/aide/aide.py
"""
import json
import pathlib

ICI = pathlib.Path(__file__).resolve().parents[2]

FICHES = [
    {
        "id": "pandas", "groupe": "Python pour la data", "titre": "pandas",
        "lead": "Lire un fichier, choisir des lignes, nettoyer, résumer.",
        "cours": None,
        "blocs": [
            ["Lire et regarder", "hot", [
                ['import pandas as pd', "l'import habituel"],
                ['df = pd.read_csv("f.csv")', "lire un fichier"],
                ['df.head(5)', "les 5 premières lignes"],
                ['df.info()', "colonnes, types, cases vides"],
                ['df.describe()', "moyenne, écart-type, quartiles"],
                ['df.shape', "(lignes, colonnes)"],
            ]],
            ["Choisir des lignes", "g1", [
                ['df["retard"]', "une colonne"],
                ['df[["ville", "retard"]]', "plusieurs colonnes"],
                ['df[df["retard"] > 10]', "les lignes qui vérifient"],
                ['df[(df["retard"] > 10) & (df["ville"] == "Reims")]', "deux conditions"],
                ['df.loc[2, "ville"]', "par étiquette"],
                ['df.iloc[0:3]', "par position"],
            ]],
            ["Nettoyer", "g3", [
                ['df.isna().sum()', "compter les vides par colonne"],
                ['df = df.dropna(subset=["retard"])', "enlever les lignes vides"],
                ['df["retard"] = df["retard"].fillna(0)', "remplir les vides"],
                ['df = df.drop_duplicates()', "enlever les doublons"],
                ['df["date"] = pd.to_datetime(df["date"])', "lire des dates"],
                ['df = df.rename(columns={"r": "retard"})', "renommer"],
            ]],
            ["Résumer et joindre", "g2", [
                ['df.groupby("ville")["retard"].mean()', "une moyenne par groupe"],
                ['df.groupby("ville").agg(moy=("retard", "mean"), n=("id", "count"))', "plusieurs calculs par groupe"],
                ['df["ville"].value_counts()', "compter chaque valeur"],
                ['df.sort_values("retard", ascending=False)', "trier, du plus grand au plus petit"],
                ['df.merge(clients, on="client_id", how="left")', "joindre deux tableaux"],
                ['df["en_retard"] = df["retard"] > 10', "une nouvelle colonne"],
            ]],
        ],
        "pieges": [
            "& et | entre deux conditions, chacune entre parenthèses",
            "dropna() rend une copie : écrire df = df.dropna()",
            "loc inclut la fin, iloc non",
            "Pour modifier des lignes choisies : df.loc[condition, \"col\"] = valeur",
        ],
    },
    {
        "id": "numpy", "groupe": "Python pour la data", "titre": "NumPy",
        "lead": "Calculer sur un tableau entier d'un coup, sans boucle.",
        "cours": "vecteurs",
        "blocs": [
            ["Créer", "hot", [
                ['import numpy as np', "l'import habituel"],
                ['a = np.array([12, 5, 30])', "un tableau à partir d'une liste"],
                ['np.arange(0, 10, 2)', "0, 2, 4, 6, 8"],
                ['np.linspace(0, 1, 5)', "5 valeurs régulières de 0 à 1"],
                ['np.zeros((3, 2))', "un tableau de zéros, 3 lignes et 2 colonnes"],
                ['rng = np.random.default_rng(0)', "un tirage au hasard reproductible"],
            ]],
            ["Forme", "g1", [
                ['a.shape', "la forme : (lignes, colonnes)"],
                ['a.reshape(2, 3)', "changer la forme"],
                ['a.T', "transposer"],
                ['a.ravel()', "remettre à plat"],
                ['np.concatenate([a, b])', "mettre bout à bout"],
                ['np.column_stack([x1, x2])', "côte à côte, en colonnes"],
            ]],
            ["Calculer", "g3", [
                ['a.mean(), a.sum(), a.max()', "moyenne, somme, maximum"],
                ['m.mean(axis=0)', "une moyenne par colonne"],
                ['a.std(ddof=1)', "écart-type d'un échantillon"],
                ['np.sqrt(a), np.log(a)', "case par case"],
                ['a * b', "multiplier case par case"],
                ['X @ w', "produit matriciel"],
            ]],
            ["Choisir", "g2", [
                ['a[0], a[-1]', "le premier, le dernier"],
                ['a[1:3]', "du 2e au 3e"],
                ['m[:, 0]', "la première colonne"],
                ['a[a > 10]', "les valeurs qui vérifient"],
                ['np.where(a > 10, 1, 0)', "1 si oui, 0 sinon"],
                ['np.argmax(a)', "la position du maximum"],
            ]],
        ],
        "pieges": [
            "a * b multiplie case par case ; le produit matriciel s'écrit a @ b",
            "std() divise par n ; pour un échantillon : std(ddof=1)",
            "a[1:3] est une vue : la modifier modifie a. Utiliser .copy()",
        ],
    },
    {
        "id": "matplotlib", "groupe": "Python pour la data", "titre": "Matplotlib",
        "lead": "Tracer, habiller et enregistrer un graphique.",
        "cours": None,
        "blocs": [
            ["Tracer", "hot", [
                ['import matplotlib.pyplot as plt', "l'import habituel"],
                ['fig, ax = plt.subplots()', "une figure et ses axes"],
                ['ax.plot(x, y)', "une courbe"],
                ['ax.scatter(x, y)', "un nuage de points"],
                ['ax.bar(villes, moyennes)', "des barres"],
                ['ax.hist(retards, bins=20)', "un histogramme"],
            ]],
            ["Habiller", "g1", [
                ['ax.set_title("Retard moyen par ville")', "le titre"],
                ['ax.set_xlabel("ville"); ax.set_ylabel("min")', "les noms des axes"],
                ['ax.plot(x, y, label="Reims"); ax.legend()', "une légende"],
                ['ax.set_ylim(0, None)', "l'axe des y part de 0"],
                ['ax.grid(alpha=0.3)', "une grille discrète"],
                ['ax.axhline(10, linestyle="--")', "une ligne de référence"],
            ]],
            ["Plusieurs graphiques", "g3", [
                ['fig, axes = plt.subplots(1, 2, figsize=(10, 4))', "deux graphiques côte à côte"],
                ['axes[0].hist(x); axes[1].boxplot(x)', "un graphique par case"],
                ['plt.subplots(2, 2, sharey=True)', "le même axe des y partout"],
                ['fig.tight_layout()', "éviter que les textes se chevauchent"],
                ['fig.savefig("g.png", dpi=150, bbox_inches="tight")', "enregistrer"],
                ['plt.show()', "afficher"],
            ]],
            ["Depuis pandas", "g2", [
                ['df.plot(x="date", y="retard")', "une courbe"],
                ['df["retard"].hist(bins=20)', "un histogramme"],
                ['df.groupby("ville")["retard"].mean().plot.bar()', "barres par groupe"],
                ['df.plot.scatter(x="km", y="retard")', "un nuage de points"],
                ['df.boxplot(column="retard", by="ville")', "une boîte par ville"],
                ['ax = df.plot(); ax.set_title("…")', "puis habiller avec ax"],
            ]],
        ],
        "pieges": [
            "Ne mélange pas plt.plot et ax.plot : choisir ax partout",
            "savefig avant show : après show, la figure est vide",
            "Des barres dont l'axe ne part pas de 0 exagèrent les écarts",
        ],
    },
    {
        "id": "sklearn", "groupe": "Machine learning", "titre": "scikit-learn",
        "lead": "Découper, préparer, entraîner, régler. Toujours dans cet ordre.",
        "cours": "surapprentissage",
        "blocs": [
            ["Découper", "hot", [
                ['from sklearn.model_selection import train_test_split', "l'import"],
                ['X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=0)', "80 % pour apprendre, 20 % pour tester"],
                ['train_test_split(…, stratify=y)', "garder la part de chaque classe"],
                ['cross_val_score(modele, X, y, cv=5)', "5 découpages, 5 scores"],
                ['KFold(n_splits=5, shuffle=True, random_state=0)', "choisir soi-même les découpages"],
            ]],
            ["Préparer", "g1", [
                ['StandardScaler()', "moyenne 0, écart-type 1"],
                ['OneHotEncoder(handle_unknown="ignore")', "une colonne par catégorie"],
                ['SimpleImputer(strategy="median")', "remplir les vides"],
                ['ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(), cat)])', "un traitement par type de colonne"],
                ['pipe = make_pipeline(prep, LogisticRegression())', "préparation et modèle d'un bloc"],
            ]],
            ["Entraîner et prédire", "g3", [
                ['modele = LogisticRegression(max_iter=1000)', "choisir un modèle"],
                ['modele.fit(X_tr, y_tr)', "apprendre"],
                ['modele.predict(X_te)', "prédire des classes ou des nombres"],
                ['modele.predict_proba(X_te)[:, 1]', "la probabilité de la classe 1"],
                ['RandomForestClassifier(n_estimators=300, random_state=0)', "une forêt de 300 arbres"],
                ['modele.feature_importances_', "ce qui compte le plus (arbres)"],
            ]],
            ["Régler", "g2", [
                ['grille = {"logisticregression__C": [0.1, 1, 10]}', "les réglages à essayer"],
                ['gs = GridSearchCV(pipe, grille, cv=5, scoring="f1")', "tout essayer, en validation croisée"],
                ['gs.fit(X_tr, y_tr)', "lancer la recherche"],
                ['gs.best_params_, gs.best_score_', "le meilleur réglage et son score"],
                ['RandomizedSearchCV(pipe, grille, n_iter=30)', "essayer au hasard, plus vite"],
            ]],
        ],
        "pieges": [
            "fit sur l'entraînement seulement ; le test ne sert qu'à la toute fin",
            "Normaliser avant de découper fait fuiter le test : mettre le scaler dans le Pipeline",
            "Dans une grille, le nom du réglage est étape__paramètre (deux soulignés)",
        ],
    },
    {
        "id": "metriques", "groupe": "Machine learning", "titre": "Les métriques",
        "lead": "Mesurer la qualité d'un modèle avec le bon chiffre.",
        "cours": "metriques",
        "blocs": [
            ["Prédire un nombre", "hot", [
                ['from sklearn.metrics import mean_absolute_error, r2_score', "l'import"],
                ['mean_absolute_error(y, p)', "MAE : l'erreur moyenne, dans l'unité de y"],
                ['root_mean_squared_error(y, p)', "RMSE : punit les grosses erreurs"],
                ['r2_score(y, p)', "R² : part de la variance expliquée"],
                ['(y - p).abs().sort_values()', "regarder les erreurs une par une"],
            ]],
            ["Classer", "g1", [
                ['confusion_matrix(y, p)', "vrais et faux, positifs et négatifs"],
                ['precision_score(y, p)', "quand je dis oui, ai-je raison ?"],
                ['recall_score(y, p)', "combien de oui ai-je trouvés ?"],
                ['f1_score(y, p)', "l'équilibre entre les deux"],
                ['classification_report(y, p)', "tout d'un coup, par classe"],
            ]],
            ["Seuil et probabilités", "g3", [
                ['proba = modele.predict_proba(X_te)[:, 1]', "les probabilités"],
                ['p = (proba >= 0.3).astype(int)', "baisser le seuil : plus de rappel"],
                ['roc_auc_score(y, proba)', "AUC : 0,5 au hasard, 1 parfait"],
                ['average_precision_score(y, proba)', "l'aire précision-rappel, pour les classes rares"],
                ['precision_recall_curve(y, proba)', "précision et rappel pour chaque seuil"],
            ]],
            ["Quel chiffre choisir ?", "g2", [
                ['Une erreur lisible, en minutes', "MAE"],
                ['Les grosses erreurs coûtent cher', "RMSE"],
                ['Des classes équilibrées', "exactitude, F1"],
                ['Des avaries rares', "rappel, F1, aire précision-rappel"],
                ['Les fausses alertes coûtent cher', "précision"],
            ], "texte"],
        ],
        "pieges": [
            "L'exactitude trompe dès que les classes sont déséquilibrées",
            "roc_auc_score prend des probabilités, pas des classes prédites",
            "Comparer deux RMSE n'a de sens que sur le même jeu de test",
            "root_mean_squared_error existe depuis scikit-learn 1.4 ; avant : mean_squared_error(y, p) ** 0.5",
        ],
    },
    {
        "id": "sql", "groupe": "Données", "titre": "SQL",
        "lead": "Lire, résumer, joindre, comparer une ligne à ses voisines.",
        "cours": None,
        "blocs": [
            ["Lire", "hot", [
                ["SELECT ville, retard FROM livraisons", "choisir des colonnes"],
                ["WHERE retard > 10 AND ville = 'Reims'", "garder certaines lignes"],
                ["ORDER BY retard DESC", "trier, du plus grand au plus petit"],
                ["LIMIT 10", "les 10 premières"],
                ["SELECT DISTINCT ville", "chaque valeur une seule fois"],
                ["CASE WHEN retard > 10 THEN 1 ELSE 0 END", "une condition dans une colonne"],
            ]],
            ["Résumer", "g1", [
                ["COUNT(*), AVG(retard), MAX(retard)", "compter, moyenne, maximum"],
                ["GROUP BY ville", "un résultat par ville"],
                ["HAVING COUNT(*) > 30", "garder certains groupes"],
                ["ROUND(AVG(retard), 1)", "arrondir"],
                ["COUNT(DISTINCT client_id)", "compter des valeurs différentes"],
            ]],
            ["Joindre et découper", "g3", [
                ["JOIN clients c ON c.id = l.client_id", "les lignes qui ont une correspondance"],
                ["LEFT JOIN clients c ON …", "toutes les lignes de gauche"],
                ["WHERE c.id IS NULL", "après un LEFT JOIN : celles sans correspondance"],
                ["WITH t AS (SELECT …) SELECT … FROM t", "nommer une étape"],
                ["WHERE ville IN (SELECT ville FROM …)", "une sous-requête"],
            ]],
            ["Fenêtres", "g2", [
                ["ROW_NUMBER() OVER (PARTITION BY ville ORDER BY retard DESC)", "le rang dans chaque ville"],
                ["RANK() OVER (ORDER BY retard DESC)", "le rang, ex aequo compris"],
                ["SUM(retard) OVER (ORDER BY jour)", "le cumul"],
                ["LAG(retard) OVER (ORDER BY jour)", "la valeur de la ligne d'avant"],
                ["AVG(retard) OVER (ORDER BY jour ROWS 6 PRECEDING)", "la moyenne sur 7 lignes"],
            ]],
        ],
        "pieges": [
            "WHERE filtre les lignes, HAVING filtre les groupes",
            "= NULL ne marche jamais : écrire IS NULL",
            "Un JOIN qui multiplie les lignes : vérifier que la clé est unique",
            "Un LEFT JOIN suivi d'un WHERE sur la table de droite redevient un JOIN",
        ],
    },
    {
        "id": "pyspark", "groupe": "Données", "titre": "PySpark",
        "lead": "Les mêmes questions que pandas, sur des fichiers trop gros pour une seule machine.",
        "cours": None,
        "blocs": [
            ["Démarrer", "hot", [
                ["from pyspark.sql import SparkSession, functions as F", "les imports"],
                ["spark = SparkSession.builder.getOrCreate()", "la session"],
                ['df = spark.read.csv("dossier/", header=True, inferSchema=True)', "lire tout un dossier"],
                ["df.printSchema()", "colonnes et types"],
                ["df.show(5)", "afficher 5 lignes (une action)"],
                ["df.count()", "compter (une action)"],
            ]],
            ["Transformer", "g1", [
                ['df.select("ville", "retard")', "choisir des colonnes"],
                ['df.filter(F.col("retard") > 10)', "garder certaines lignes"],
                ['df.withColumn("en_retard", F.when(F.col("retard") > 10, 1).otherwise(0))', "une colonne avec une condition"],
                ['df.withColumn("retard", F.col("retard").cast("double"))', "changer de type"],
                ['df.orderBy(F.desc("retard"))', "trier"],
                ['df.dropna(subset=["retard"])', "enlever les vides"],
            ]],
            ["Regrouper et joindre", "g3", [
                ['df.groupBy("ville").agg(F.avg("retard").alias("moy"))', "une moyenne par ville"],
                ['df.join(villes, on="ville", how="left")', "joindre"],
                ['df.join(F.broadcast(petit), "ville")', "envoyer la petite table partout"],
                ['df.createOrReplaceTempView("l")', "donner un nom pour le SQL"],
                ['spark.sql("SELECT ville, AVG(retard) FROM l GROUP BY ville")', "écrire du SQL"],
            ]],
            ["Fenêtres et vitesse", "g2", [
                ["from pyspark.sql import Window", "l'import"],
                ['w = Window.partitionBy("ville").orderBy(F.desc("retard"))', "une fenêtre par ville"],
                ['df.withColumn("rang", F.row_number().over(w))', "le rang dans chaque ville"],
                ['F.lag("retard").over(Window.orderBy("jour"))', "la ligne d'avant"],
                ["df.cache()", "garder en mémoire pour la réutiliser"],
                ["df.repartition(8)", "répartir en 8 morceaux"],
            ]],
        ],
        "pieges": [
            "Rien ne se calcule avant une action : show, count, collect, write",
            "& et | entre deux conditions, chacune entre parenthèses, comme en pandas",
            "collect() ramène tout sur la machine : le réserver aux petits résultats",
        ],
    },
    {
        "id": "git", "groupe": "Outils", "titre": "Git",
        "lead": "Enregistrer des versions, les relire, revenir en arrière, travailler à plusieurs.",
        "cours": None,
        "blocs": [
            ["Enregistrer", "hot", [
                ["git init", "créer un dépôt dans le dossier"],
                ["git status", "où en sont les fichiers"],
                ["git add analyse.py", "préparer un fichier pour la photo"],
                ["git add .", "préparer tout le dossier"],
                ['git commit -m "Ajoute le nettoyage"', "prendre la photo"],
                ['git commit -am "…"', "ajouter les fichiers déjà suivis et prendre la photo"],
            ]],
            ["Relire", "g1", [
                ["git log --oneline", "l'historique, une ligne par commit"],
                ["git show HEAD", "le dernier commit et ses changements"],
                ["git diff", "ce qui a changé, pas encore ajouté"],
                ["git diff --staged", "ce qui partira dans le prochain commit"],
                ["HEAD~1", "le commit d'avant"],
            ]],
            ["Défaire", "g3", [
                ["git restore analyse.py", "annuler les changements pas encore ajoutés"],
                ["git restore --staged analyse.py", "retirer de la préparation"],
                ["git revert HEAD", "un nouveau commit qui annule le dernier"],
                ['git commit --amend -m "…"', "corriger le dernier commit (pas encore partagé)"],
                [".gitignore", "les fichiers que Git doit ignorer"],
            ]],
            ["Branches et partage", "g2", [
                ["git switch -c essai", "créer une branche et y aller"],
                ["git switch main", "revenir sur main"],
                ["git merge essai", "rapatrier la branche dans la branche actuelle"],
                ["git clone <adresse>", "copier un dépôt"],
                ["git pull / git push", "récupérer / envoyer les commits"],
            ]],
        ],
        "pieges": [
            "Jamais de mot de passe, de clé ni de données clients dans un commit",
            "git add . ajoute tout : regarder git status d'abord",
            "amend et reset réécrivent l'historique : pas sur ce qui est déjà partagé",
        ],
    },
    {
        "id": "docker", "groupe": "Outils", "titre": "Docker",
        "lead": "Lancer un programme dans une boîte qui a tout ce qu'il faut.",
        "cours": None,
        "blocs": [
            ["Conteneurs", "hot", [
                ['docker run --rm python:3.12-slim python -c "print(1)"', "lancer, puis supprimer"],
                ["docker run -d --name web -p 8080:80 nginx", "en arrière-plan, port 8080 en local"],
                ["docker ps / docker ps -a", "ceux qui tournent / tous"],
                ["docker logs web", "ce qu'il a affiché"],
                ["docker stop web; docker rm web", "arrêter, puis supprimer"],
                ["docker exec -it web sh", "ouvrir un terminal dedans"],
            ]],
            ["Images", "g1", [
                ["docker build -t mon-modele .", "fabriquer l'image du dossier"],
                ["docker images", "les images présentes"],
                ["docker pull python:3.12-slim", "télécharger une image"],
                ["docker rmi mon-modele", "supprimer une image"],
                ["docker system df", "la place occupée"],
            ]],
            ["Dockerfile", "g3", [
                ["FROM python:3.12-slim", "partir d'une image légère"],
                ["WORKDIR /app", "le dossier de travail"],
                ["COPY requirements.txt .", "d'abord la liste des bibliothèques"],
                ["RUN pip install --no-cache-dir -r requirements.txt", "les installer"],
                ["COPY . .", "puis le code"],
                ['CMD ["python", "app.py"]', "la commande au démarrage"],
            ]],
            ["Réglages et Compose", "g2", [
                ["docker run -e SEUIL=0.3 …", "une variable"],
                ["docker run -v donnees:/app/data …", "un volume qui garde les données"],
                ["docker compose up -d --build", "lancer tout le projet"],
                ["docker compose logs -f", "suivre les messages"],
                ["docker compose down", "arrêter et supprimer les conteneurs"],
                ["docker compose down -v", "… et les volumes aussi"],
            ]],
        ],
        "pieges": [
            "Copier requirements.txt avant le code, sinon chaque modification réinstalle tout",
            "-p hôte:conteneur : 8080:80 veut dire port 8080 en local",
            "Un conteneur s'arrête quand sa commande se termine : lire docker logs",
            "Pas de secret dans le Dockerfile : le passer par une variable",
        ],
    },
    {
        "id": "formules", "groupe": "Statistiques", "titre": "Formules de statistiques",
        "lead": "Les formules à connaître, avec ce qu'elles veulent dire.",
        "cours": "moyenne-variance",
        "blocs": [
            ["Décrire", "hot", [
                [r"\bar x = \frac{1}{n}\sum_i x_i", "la moyenne"],
                [r"s^2 = \frac{1}{n-1}\sum_i (x_i - \bar x)^2", "la variance d'un échantillon"],
                [r"s = \sqrt{s^2}", "l'écart-type, dans l'unité des données"],
                [r"\mathrm{cov}(x,y) = \frac{\sum_i (x_i-\bar x)(y_i-\bar y)}{n-1}", "la covariance"],
                [r"r = \frac{\mathrm{cov}(x,y)}{s_x\, s_y}", "la corrélation, entre −1 et 1"],
            ], "tex"],
            ["Lois", "g1", [
                [r"z = \frac{x-\mu}{\sigma}", "à combien d'écarts-types de la moyenne"],
                [r"P(|X-\mu| < 2\sigma) \approx 95\,\%", "loi normale : la règle des 95 %"],
                [r"E[X] = np", "loi binomiale : la moyenne"],
                [r"V[X] = np(1-p)", "loi binomiale : la variance"],
                [r"E[X] = V[X] = \lambda", "loi de Poisson"],
                [r"\sigma_{\bar x} = \frac{\sigma}{\sqrt n}", "l'écart-type d'une moyenne"],
            ], "tex"],
            ["Estimer", "g3", [
                [r"\bar x \pm 1{,}96\,\frac{s}{\sqrt n}", "intervalle de confiance à 95 % d'une moyenne"],
                [r"\hat p \pm 1{,}96\sqrt{\frac{\hat p(1-\hat p)}{n}}", "intervalle à 95 % d'une proportion"],
                [r"n = \left(\frac{1{,}96\,\sigma}{E}\right)^2", "la taille d'échantillon pour une marge E"],
            ], "tex"],
            ["Tester et ajuster", "g2", [
                [r"t = \frac{\bar x_1-\bar x_2}{\sqrt{s_1^2/n_1+s_2^2/n_2}}", "comparer deux moyennes"],
                [r"\chi^2 = \sum \frac{(O-E)^2}{E}", "observé contre attendu"],
                [r"\hat y = \beta_0 + \beta_1 x", "la droite de régression"],
                [r"\beta_1 = \frac{\mathrm{cov}(x,y)}{s_x^2}", "sa pente"],
                [r"R^2 = 1-\frac{\sum (y_i-\hat y_i)^2}{\sum (y_i-\bar y)^2}", "la part de variance expliquée"],
            ], "tex"],
        ],
        "pieges": [
            "n − 1 pour un échantillon, n pour toute la population",
            "Une p-value n'est pas la probabilité que l'hypothèse soit vraie",
            "Une corrélation ne prouve pas une cause",
        ],
    },
    {
        "id": "llm", "groupe": "IA générative", "titre": "LLM : prompts et API",
        "lead": "Appeler un modèle, écrire un bon prompt, obtenir du JSON fiable, maîtriser le coût.",
        "cours": "transformers",
        "blocs": [
            ["Appeler un modèle", "hot", [
                ["from anthropic import Anthropic", "le kit officiel (pip install anthropic)"],
                ["client = Anthropic()", "lit la clé dans la variable ANTHROPIC_API_KEY"],
                ['r = client.messages.create(model="…", max_tokens=300, messages=[{"role": "user", "content": q}])', "un appel"],
                ["r.content[0].text", "le texte de la réponse"],
                ["r.usage.input_tokens, r.usage.output_tokens", "les tokens facturés"],
                ['system="Tu réponds en français, en 3 phrases."', "le prompt système : rôle et règles"],
            ]],
            ["Écrire un bon prompt", "g1", [
                ["La tâche, précise", "« Résume », « Extrais », « Classe en 3 catégories »"],
                ["La forme attendue", "« en 3 points », « en JSON avec les clés … »"],
                ["Le lecteur et le ton", "« pour un chauffeur », « vouvoiement »"],
                ["Deux ou trois exemples", "entrée → sortie voulue : le modèle imite"],
                ["Une porte de sortie", "« si tu ne sais pas, réponds « Je ne sais pas » »"],
                ["Les données entre balises", "<document>…</document> : jamais confondues avec les consignes"],
            ], "texte"],
            ["Du JSON fiable", "g3", [
                ['"Réponds uniquement en JSON, avec les clés …"', "pas de phrase autour"],
                ["donnees = json.loads(r.content[0].text)", "texte → dictionnaire"],
                ["class Commande(BaseModel): colis: int", "le schéma attendu, avec Pydantic"],
                ["Commande(**donnees)", "valide les types, ou lève ValidationError"],
                ["temperature=0", "des réponses stables pour extraire"],
            ]],
            ["Réglages et coût", "g2", [
                ["temperature", "0 à 0,3 pour extraire ou coder ; 0,7 à 1 pour rédiger"],
                ["max_tokens", "plafonne la longueur, donc le coût"],
                ["coût = tokens_entrée × prix_e + tokens_sortie × prix_s", "les tokens de sortie coûtent plus cher"],
                ["1 mot ≈ 1,5 token en français", "pour estimer avant d'appeler"],
                ["un cache : {question: réponse}", "les questions répétées deviennent gratuites"],
            ], "texte"],
        ],
        "pieges": [
            "Jamais de clé d'API dans le code ni dans Git : une variable d'environnement, et .env dans .gitignore",
            "Un modèle sans contexte invente avec assurance : lui donner les documents (RAG)",
            "json.loads plante si le modèle ajoute une phrase : demander « uniquement en JSON » et valide",
            "Jamais de secret dans un prompt : une injection peut le faire sortir",
        ],
    },
    {
        "id": "rag-agents", "groupe": "IA générative", "titre": "RAG, agents et évaluation",
        "lead": "Répondre avec ses documents, donner des outils à un modèle, et prouver que ça marche.",
        "cours": "rag",
        "blocs": [
            ["Le RAG", "hot", [
                ["morceaux = decouper(texte, taille=300, chevauchement=50)", "des morceaux sans couper les phrases"],
                ["vecteurs = modele.encode(morceaux, normalize_embeddings=True)", "les embeddings"],
                ["scores = vecteurs @ modele.encode(question, normalize_embeddings=True)", "la similarité cosinus"],
                ["meilleurs = scores.argsort()[::-1][:k]", "les k plus proches"],
                ['contexte = "\\n".join(f"[{i+1}] {m}" for i, m in enumerate(passages))', "numérotés, pour citer"],
            ]],
            ["Le prompt RAG", "g1", [
                ["Consigne", "« Réponds uniquement avec le contexte »"],
                ["Porte de sortie", "« sinon, réponds « Je ne sais pas » »"],
                ["Citations", "« cite le numéro du passage utilisé »"],
                ["Contexte", "les k passages, numérotés"],
                ["Question", "à la fin"],
            ], "texte"],
            ["Un agent", "g3", [
                ["@outil def statut(numero: int): \"\"\"Donne le statut…\"\"\"", "un outil décrit pour le modèle"],
                ["for tour in range(5):", "le garde-fou : 5 tours au plus"],
                ["if reponse.outil is None: break", "plus d'outil demandé : réponse finale"],
                ["resultat = executer(reponse.outil)", "le code de l'application exécute, après vérification"],
                ['messages.append({"role": "outil", "content": str(resultat)})', "le résultat, même une erreur, revient au modèle"],
            ]],
            ["Évaluer", "g2", [
                ["jeu = [{\"question\": …, \"attendu\": …}]", "des questions dont on connaît la réponse"],
                ['justes = sum(c["attendu"] in repondre(c["question"]) for c in jeu)', "l'exactitude"],
                ["p ± 1.96 * (p * (1 - p) / n) ** 0.5", "son incertitude : 8 questions, c'est trop peu"],
                ["rappel@k", "le bon passage est-il dans les k premiers ?"],
                ["comparer A et B sur le même jeu", "une seule chose change à la fois"],
            ]],
        ],
        "pieges": [
            "Si la recherche rate le bon passage, le modèle ne peut pas répondre : évaluer la recherche à part",
            "Plus de passages (k) = plus de tokens et plus de bruit",
            "Un agent lit des contenus extérieurs : moindre privilège et validation humaine des actions sensibles",
            "Ne règle pas le prompt sur le jeu de test lui-même : garder des questions de côté",
        ],
    },
]


def verifier(fiches):
    ids = set()
    for f in fiches:
        assert f["id"] not in ids, f["id"]
        ids.add(f["id"])
        assert len(f["blocs"]) == 4, f["id"]
        for b in f["blocs"]:
            assert b[1] in {"hot", "g1", "g2", "g3"}, b
            assert 3 <= len(b[2]) <= 6, (f["id"], b[0])
            for ligne in b[2]:
                assert len(ligne) == 2 and all(ligne), ligne


if __name__ == "__main__":
    verifier(FICHES)
    cours = {c["id"] for c in json.loads((ICI / "static/contenus/cours.json").read_text(encoding="utf-8"))}
    for f in FICHES:
        assert f["cours"] is None or f["cours"] in cours, f["cours"]
    sortie = []
    for f in FICHES:
        sortie.append({**f, "blocs": [{"titre": b[0], "couleur": b[1], "lignes": b[2], "genre": b[3] if len(b) > 3 else "code"} for b in f["blocs"]]})
    (ICI / "static/contenus/aide.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(sortie), "fiches écrites")
