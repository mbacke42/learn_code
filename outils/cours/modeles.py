"""Les cours sur les modèles de machine learning : linéaires, arbres et ensembles, voisins et marges,
sans étiquettes, réseaux de neurones, durées.

Chaque chapitre suit le même plan :
  l'idée · la formule · comment il apprend · les réglages qui comptent ·
  forces et faiblesses · le code · les questions d'entretien.

Blocs en plus de ceux de cours.py :
  ["reglages", [[nom, effet, conseil], …]]       un tableau des hyperparamètres
  ["choisir", [forces], [faiblesses], quand]     forces, faiblesses, et quand le choisir
  ["questions", [[question, réponse], …]]        les questions d'entretien, à déplier
"""

LIN, ARB = "Modèles linéaires", "Arbres et ensembles"


def ajouter(chapitre):
    # ------------------------------------------------------------------ modèles linéaires
    chapitre("regression", LIN, "La régression linéaire", 12,
             "Prédire un nombre, comme un retard en minutes, comme une somme pondérée des variables. C'est le modèle le plus simple, le plus lisible, et celui auquel on compare tous les autres.", [
        ["L'idée", [
            ["p", "On suppose que chaque variable ajoute ou retire une quantité fixe à la prédiction : chaque kilomètre ajoute quelques secondes de retard, chaque niveau de trafic quelques minutes. Le modèle trace la droite (ou le plan, avec plusieurs variables) qui passe au plus près des points."],
            ["fig", "regression", "Les résidus, en pointillés, sont les écarts entre les points et la droite : le modèle choisit la droite qui rend la somme de leurs carrés la plus petite."],
        ]],
        ["La formule", [
            ["f", r"\hat{y} = \beta_0 + \beta_1 x_1 + \beta_2 x_2 + \dots + \beta_p x_p", "ŷ la prédiction · β₀ la constante · βⱼ l'effet de la variable xⱼ"],
            ["p", "Chaque coefficient se lit « à autres variables égales » : si $\\beta_{\\text{distance}} = 0{,}16$, un kilomètre de plus ajoute 0,16 minute de retard, à trafic égal."],
        ]],
        ["Comment il apprend", [
            ["p", "Il cherche les β qui rendent l'erreur quadratique la plus petite : ce sont les moindres carrés. Pour ce modèle, la solution se calcule directement, sans itérations."],
            ["f", r"\min_{\beta}\ \sum_{i=1}^{n}\bigl(y_i-\hat{y}_i\bigr)^2 \quad\Longrightarrow\quad \hat{\beta} = (X^\top X)^{-1}X^\top y", "X le tableau des variables (une colonne de 1 pour la constante) · y les valeurs à prédire"],
            ["p", "Sur de très grands jeux de données, on utilise plutôt la descente de gradient, qui arrive au même résultat sans inverser de matrice."],
        ]],
        ["Bien lire le résultat", [
            ["p", "Le R² dit la part de la variance de y expliquée : 0,6 veut dire 60 %. Le RMSE donne l'erreur typique, en minutes. Avec statsmodels, chaque coefficient a une p-value qui teste s'il est différent de zéro."],
            ["code", "import statsmodels.formula.api as smf\nm = smf.ols(\"retard ~ distance + trafic\", data=df).fit()\nprint(m.summary())        # coefficients, p-values, R²"],
        ]],
        ["Les hypothèses", [
            ["retenir", ["Une relation à peu près linéaire (sinon transforme une variable, ou ajoute x²).",
                         "Des erreurs indépendantes, de variance constante, à peu près normales : regarder le graphique des résidus.",
                         "Pas de variables trop liées entre elles (colinéarité), sinon les coefficients deviennent instables."]],
            ["attention", "Un coefficient significatif ne prouve pas que x cause y : la régression mesure une association, pas une cause."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["fit_intercept", "ajoute la constante β₀", "laisse True, sauf si les données sont déjà centrées"],
                ["Variables ajoutées", "x², interactions x₁·x₂, logarithme", "c'est le vrai réglage : il rend le modèle plus souple"],
                ["Mise à l'échelle", "ne change pas les prédictions", "utile seulement pour comparer les coefficients entre eux"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Très lisible : chaque coefficient a un sens métier.", "Rapide à entraîner, même sur des millions de lignes.", "Un excellent modèle de référence."],
                        ["Ne voit que des effets additifs et linéaires.", "Sensible aux valeurs extrêmes.", "Instable si les variables sont très corrélées."],
                        "Pour un premier modèle, quand il faut expliquer la prédiction, ou quand les données sont peu nombreuses."],
        ]],
        ["Le code", [
            ["code", "from sklearn.linear_model import LinearRegression\nfrom sklearn.metrics import mean_absolute_error\nmodele = LinearRegression().fit(X_train, y_train)\nprint(modele.intercept_, modele.coef_)\nprint(mean_absolute_error(y_test, modele.predict(X_test)))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Que minimise la régression linéaire ?", "La somme des carrés des erreurs (les moindres carrés). Les carrés pénalisent fort les grosses erreurs et donnent une solution exacte, calculable directement."],
                ["Comment interpréter un coefficient ?", "C'est la variation moyenne de y quand cette variable augmente d'une unité et que toutes les autres restent égales."],
                ["Que se passe-t-il si deux variables sont très corrélées ?", "Les coefficients deviennent instables : ils peuvent changer de signe d'un échantillon à l'autre, même si les prédictions restent bonnes. On retire une variable, ou on utilise Ridge."],
                ["Comment vérifier les hypothèses ?", "On trace les résidus en fonction des prédictions : ils doivent former un nuage sans forme, de largeur constante. Un entonnoir ou une courbe signale un problème."],
                ["Le R² peut-il baisser quand on ajoute une variable ?", "Sur l'entraînement, non : il monte toujours un peu. C'est pour ça qu'on regarde le R² ajusté, ou mieux, l'erreur sur des données de test."],
            ]],
        ]],
    ], lecons=[21, 219], voir=["vecteurs", "ridge-lasso", "metriques"])

    chapitre("ridge-lasso", LIN, "Ridge et Lasso", 10,
             "La régression linéaire, avec un frein sur la taille des coefficients. Ridge les rétrécit tous ; Lasso en met certains exactement à zéro, et choisit ainsi les variables utiles.", [
        ["L'idée", [
            ["p", "Avec beaucoup de variables, ou des variables très liées, la régression linéaire donne de grands coefficients qui collent aux hasards de l'échantillon. On ajoute une pénalité qui coûte d'autant plus que les coefficients sont grands : le modèle n'accepte un grand coefficient que s'il réduit vraiment l'erreur."],
            ["fig", "chemin-coefs", "Quand la pénalité α augmente, les coefficients de Ridge rétrécissent doucement vers zéro sans jamais l'atteindre ; ceux de Lasso tombent un par un exactement à zéro."],
        ]],
        ["La formule", [
            ["f", r"\text{Ridge : } \min_{\beta}\ \sum_i (y_i-\hat{y}_i)^2 + \alpha\sum_j \beta_j^2 \qquad \text{Lasso : } \min_{\beta}\ \sum_i (y_i-\hat{y}_i)^2 + \alpha\sum_j |\beta_j|", "α la force de la pénalité · la constante β₀ n'est pas pénalisée"],
            ["p", "Elastic Net mélange les deux pénalités. Son réglage l1_ratio dit la part de Lasso : 1 donne Lasso, 0 donne Ridge."],
        ]],
        ["Comment il apprend", [
            ["p", "Ridge a encore une solution exacte : $\\hat{\\beta} = (X^\\top X + \\alpha I)^{-1} X^\\top y$. Le $\\alpha I$ rend la matrice toujours inversible, même avec des variables corrélées. Lasso n'en a pas : la valeur absolue n'est pas dérivable en zéro, donc on optimise un coefficient à la fois (descente par coordonnées)."],
            ["p", "Pourquoi Lasso donne des zéros : la pénalité |β| coûte autant pour passer de 0,1 à 0 que de 5 à 4,9. Une variable qui aide peu ne vaut donc pas le coût, et son coefficient s'arrête pile à zéro. Avec β², le coût devient minuscule près de zéro : Ridge rétrécit sans jamais annuler."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["alpha", "la force de la pénalité", "à choisir par validation croisée (RidgeCV, LassoCV), sur une échelle logarithmique : 0,01, 0,1, 1, 10…"],
                ["l1_ratio (ElasticNet)", "la part de Lasso dans le mélange", "0,5 est un bon départ quand des variables sont corrélées"],
                ["Mise à l'échelle", "indispensable", "sans StandardScaler, une variable en mètres est plus pénalisée qu'en kilomètres"],
                ["max_iter (Lasso)", "le nombre de passes", "augmente-le si scikit-learn signale qu'il n'a pas convergé"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Moins de sur-apprentissage que la régression simple.", "Ridge stabilise les variables corrélées.", "Lasso choisit les variables tout seul."],
                        ["Il faut normaliser les variables.", "Lasso garde une seule variable d'un groupe corrélé, un peu au hasard.", "Reste un modèle linéaire."],
                        "Quand il y a beaucoup de variables par rapport au nombre de lignes, ou des variables liées entre elles."],
        ]],
        ["Le code", [
            ["code", "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import RidgeCV, LassoCV\nridge = make_pipeline(StandardScaler(), RidgeCV(alphas=[0.01, 0.1, 1, 10, 100]))\nlasso = make_pipeline(StandardScaler(), LassoCV(cv=5))\nlasso.fit(X_train, y_train)\nprint(lasso[-1].alpha_, lasso[-1].coef_)   # les zéros : variables écartées"],
            ["attention", "Dans scikit-learn, le réglage s'appelle alpha, alors que les livres l'appellent souvent λ. Et pour LogisticRegression, c'est C = 1 / α : un grand C veut dire une faible pénalité."],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Quelle différence entre Ridge et Lasso ?", "Ridge pénalise les carrés des coefficients et les rétrécit tous ; Lasso pénalise leurs valeurs absolues et en met certains exactement à zéro, ce qui sélectionne les variables."],
                ["Pourquoi normaliser avant de régulariser ?", "La pénalité porte sur la taille des coefficients, qui dépend de l'unité de chaque variable. Sans normalisation, une variable serait plus ou moins punie selon qu'on l'exprime en mètres ou en kilomètres."],
                ["Comment choisir alpha ?", "Par validation croisée : on essaie plusieurs valeurs sur une échelle logarithmique et on garde celle qui donne la plus petite erreur de validation."],
                ["Que se passe-t-il si alpha est très grand ?", "Tous les coefficients sont écrasés vers zéro : le modèle prédit presque la moyenne. C'est du sous-apprentissage."],
                ["Avec deux variables très corrélées, que fait chaque méthode ?", "Ridge partage le poids entre les deux ; Lasso en garde souvent une seule. Elastic Net fait un compromis."],
            ]],
        ]],
    ], simulateur="surapprentissage", voir=["regression", "regularisation", "biais-variance"])

    chapitre("logistique", LIN, "La régression logistique", 12,
             "Prédire une probabilité : celle qu'une livraison soit en retard, qu'un colis soit abîmé. Malgré son nom, c'est un modèle de classification.", [
        ["L'idée", [
            ["p", "On calcule d'abord un score, comme en régression linéaire. Puis on le passe dans la sigmoïde, qui écrase n'importe quel nombre entre 0 et 1 : c'est la probabilité. Au-dessus d'un seuil (0,5 par défaut), on prédit la classe 1."],
            ["fig", "sigmoide", "La sigmoïde transforme le score en probabilité. Les points du bas sont les livraisons à l'heure, ceux du haut les retards ; le seuil de 0,5 coupe là où le score vaut 0."],
        ]],
        ["La formule", [
            ["f", r"p = P(y=1 \mid x) = \sigma(z) = \frac{1}{1+e^{-z}} \qquad z = \beta_0 + \beta_1 x_1 + \dots + \beta_p x_p", "z le score · σ la sigmoïde · p la probabilité de la classe 1"],
            ["p", "Les coefficients se lisent sur les cotes, $p/(1-p)$ : une unité de plus sur $x_j$ multiplie la cote par $e^{\\beta_j}$. Avec $\\beta_{\\text{trafic}} = 0{,}7$, chaque niveau de trafic multiplie la cote du retard par $e^{0{,}7} \\approx 2$."],
            ["p", "La frontière entre les deux classes, là où $z = 0$, est une droite (un plan, avec plus de variables) : c'est un modèle linéaire."],
        ]],
        ["Comment il apprend", [
            ["p", "Il cherche les β qui rendent les vraies classes les plus probables (le maximum de vraisemblance). Cela revient à minimiser la log-loss, aussi appelée entropie croisée : elle punit très fort une probabilité confiante et fausse."],
            ["f", r"L = -\frac{1}{n}\sum_{i=1}^{n}\Bigl[y_i \log p_i + (1-y_i)\log(1-p_i)\Bigr]", "yᵢ vaut 0 ou 1 · pᵢ la probabilité prédite"],
            ["p", "Il n'y a pas de solution exacte : on utilise une méthode itérative (descente de gradient, ou une méthode de Newton comme lbfgs). Scikit-learn ajoute par défaut une pénalité Ridge."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["C", "l'inverse de la pénalité", "petit C = plus de pénalité ; à régler par validation croisée (0,01 à 100)"],
                ["penalty", "\"l2\" (Ridge), \"l1\" (Lasso), \"elasticnet\"", "l1 a besoin du solver \"liblinear\" ou \"saga\""],
                ["class_weight", "donne plus de poids à la classe rare", "\"balanced\" quand une classe est beaucoup plus rare que l'autre"],
                ["max_iter", "le nombre d'itérations", "monte à 1 000 si un message signale que ça n'a pas convergé"],
                ["Seuil de décision", "pas un réglage du modèle, mais il compte autant", "à choisir après coup, selon le coût d'une fausse alerte et d'un oubli"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Donner de vraies probabilités, souvent bien calibrées.", "Lisible : chaque coefficient multiplie une cote.", "Rapide, solide, peu de réglages."],
                        ["Frontière linéaire : il rate les formes courbes, sauf si on ajoute des variables.", "Il faut normaliser les variables.", "Sensible aux variables très corrélées."],
                        "Pour un premier classifieur, quand il faut une probabilité fiable ou expliquer la décision (crédit, médecine, risque)."],
        ]],
        ["Le code", [
            ["code", "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.linear_model import LogisticRegression\nmodele = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))\nmodele.fit(X_train, y_train)\nproba = modele.predict_proba(X_test)[:, 1]\nalerte = proba >= 0.3            # un seuil plus bas : plus de rappel"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Pourquoi ne pas utiliser une régression linéaire pour classer ?", "Elle peut prédire des valeurs en dessous de 0 ou au-dessus de 1, et les valeurs extrêmes déplacent beaucoup la droite. La sigmoïde garde la sortie entre 0 et 1 et la lit comme une probabilité."],
                ["La régression logistique est-elle un modèle linéaire ?", "Oui : la probabilité n'est pas linéaire, mais la frontière de décision (z = 0) l'est. On dit que c'est un modèle linéaire généralisé."],
                ["Que minimise-t-elle ?", "La log-loss (entropie croisée), ce qui revient au maximum de vraisemblance. Elle est convexe : il n'y a qu'un seul minimum."],
                ["Comment interpréter un coefficient ?", "e^β est le facteur par lequel la cote p/(1−p) est multipliée quand la variable augmente d'une unité, toutes choses égales par ailleurs."],
                ["Comment faire avec plus de deux classes ?", "On remplace la sigmoïde par la softmax, qui donne une probabilité par classe dont la somme vaut 1 (régression logistique multinomiale)."],
                ["Classes déséquilibrées : que faire ?", "Régler class_weight=\"balanced\", choisir le seuil selon les coûts, et juger avec le rappel, le F1 ou l'aire précision-rappel plutôt qu'avec l'exactitude."],
            ]],
        ]],
    ], simulateur="seuil", lecons=[212, 215, 220], voir=["metriques", "descente", "ridge-lasso"])

    # ------------------------------------------------------------------ arbres et ensembles
    chapitre("arbre", ARB, "L'arbre de décision", 11,
             "Une suite de questions oui ou non, comme « distance > 120 km ? » puis « camion de plus de 8 ans ? ». Chaque chemin mène à une feuille qui donne la prédiction.", [
        ["L'idée", [
            ["p", "L'arbre découpe l'espace des données en rectangles, une question à la fois. Dans chaque rectangle (une feuille), il prédit la classe la plus fréquente, ou la moyenne pour un nombre. On peut lire la règle de bout en bout : c'est son grand atout."],
            ["fig", "arbre", "À gauche, l'arbre et ses questions. À droite, les mêmes questions découpent le plan en zones : chaque zone est une feuille."],
        ]],
        ["La formule : choisir la meilleure question", [
            ["p", "À chaque nœud, l'arbre essaie toutes les variables et tous les seuils, et garde la question qui rend les deux groupes les plus purs. Pour classer, on mesure l'impureté avec l'indice de Gini ou l'entropie."],
            ["f", r"G = 1 - \sum_{k} p_k^2 \qquad H = -\sum_k p_k \log_2 p_k", "pₖ la part de la classe k dans le nœud · G = 0 si le nœud est pur"],
            ["p", "Un nœud de 40 camions dont 10 en panne : $p = 0{,}25$, donc $G = 1 - (0{,}25^2 + 0{,}75^2) = 0{,}375$. La question choisie est celle qui fait le plus baisser l'impureté moyenne des deux enfants, pondérée par leur taille. Pour prédire un nombre, on remplace l'impureté par la variance (l'erreur quadratique)."],
        ]],
        ["Comment il apprend", [
            ["p", "Il coupe, puis recommence dans chaque groupe, jusqu'à ce qu'un critère d'arrêt soit atteint : profondeur maximale, nombre minimal de lignes par feuille, ou nœud pur. C'est un algorithme glouton : il prend la meilleure question tout de suite, sans revenir en arrière."],
            ["attention", "Sans limite, l'arbre continue jusqu'à des feuilles d'une seule ligne : 100 % de réussite sur l'entraînement, et beaucoup d'erreurs sur des données nouvelles. Il faut toujours le freiner."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["max_depth", "le nombre maximal de questions à la suite", "commence entre 3 et 8 ; plus profond = plus de sur-apprentissage"],
                ["min_samples_leaf", "le nombre minimal de lignes dans une feuille", "5 à 50 : évite les feuilles qui ne reposent sur presque rien"],
                ["min_samples_split", "le nombre minimal de lignes pour couper un nœud", "proche de 2 × min_samples_leaf"],
                ["ccp_alpha", "l'élagage : couper les branches qui aident peu", "à régler par validation croisée"],
                ["criterion", "\"gini\" ou \"entropy\"", "change rarement le résultat ; garder gini"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Se lit comme une suite de règles.", "Pas besoin de normaliser les variables.", "Voit les interactions et les effets de seuil."],
                        ["Très instable : changer quelques lignes peut changer tout l'arbre.", "Sur-apprend vite.", "Frontières en escalier, peu précises."],
                        "Pour expliquer une décision avec des règles simples, ou comme brique de base des forêts et du boosting."],
        ]],
        ["Le code", [
            ["code", "from sklearn.tree import DecisionTreeClassifier, export_text\narbre = DecisionTreeClassifier(max_depth=4, min_samples_leaf=20, random_state=0)\narbre.fit(X_train, y_train)\nprint(export_text(arbre, feature_names=list(X_train.columns)))\nprint(arbre.score(X_test, y_test))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Comment l'arbre choisit-il une question ?", "Il essaie chaque variable et chaque seuil, et garde la coupure qui réduit le plus l'impureté (Gini ou entropie) pondérée par la taille des groupes. Pour un nombre à prédire, il réduit la variance."],
                ["Pourquoi un arbre sur-apprend-il facilement ?", "Il peut continuer à couper jusqu'à isoler chaque ligne. On le limite avec max_depth, min_samples_leaf ou l'élagage."],
                ["Faut-il normaliser les variables ?", "Non : une question « x > seuil » donne le même découpage quelle que soit l'unité de x."],
                ["Gini ou entropie ?", "Les deux mesurent l'impureté et donnent presque toujours le même arbre. Gini est un peu plus rapide à calculer."],
                ["Quelle limite ont les importances des variables d'un arbre ?", "Elles favorisent les variables avec beaucoup de valeurs possibles et se calculent sur l'entraînement. L'importance par permutation, sur le test, est plus fiable."],
            ]],
        ]],
    ], lecons=[221], voir=["biais-variance", "foret"])

    chapitre("foret", ARB, "La forêt aléatoire", 10,
             "Demander l'avis de centaines d'arbres un peu différents, et faire voter. Chaque arbre se trompe, mais pas aux mêmes endroits : leurs erreurs se compensent.", [
        ["L'idée", [
            ["p", "Un arbre seul est instable : il a beaucoup de variance. La forêt en entraîne plusieurs centaines, chacun sur un échantillon tiré au hasard, et en ne regardant qu'une partie des variables à chaque question. Pour classer, les arbres votent ; pour un nombre, on fait la moyenne."],
            ["fig", "foret", "Trois arbres, chacun entraîné sur un échantillon différent, donnent leur avis sur la même livraison. La majorité l'emporte."],
        ]],
        ["La formule : pourquoi la moyenne aide", [
            ["p", "Faire la moyenne de B prédictions réduit la variance, mais seulement si les arbres ne se trompent pas tous de la même façon. Leur corrélation ρ fixe la limite :"],
            ["f", r"\operatorname{Var}\bigl(\bar{f}\bigr) = \rho\,\sigma^2 + \frac{1-\rho}{B}\,\sigma^2", "σ² la variance d'un arbre · B le nombre d'arbres · ρ leur corrélation"],
            ["p", "Plus on ajoute d'arbres, plus le second terme disparaît. Il reste $\\rho\\sigma^2$ : c'est pour baisser ρ que la forêt tire les variables au hasard à chaque question."],
        ]],
        ["Comment elle apprend", [
            ["retenir", ["Le bootstrap : chaque arbre apprend sur un tirage avec remise de n lignes (environ 63 % de lignes différentes).",
                         "À chaque question, l'arbre ne choisit que parmi max_features variables tirées au hasard.",
                         "Les arbres poussent profonds, sans élagage : la moyenne se charge d'enlever la variance.",
                         "Le score « out-of-bag » utilise les 37 % de lignes que chaque arbre n'a pas vues : une validation gratuite."]],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["n_estimators", "le nombre d'arbres", "300 à 500 suffisent souvent ; plus d'arbres ne fait jamais sur-apprendre, ça coûte juste du temps"],
                ["max_features", "les variables tirées à chaque question", "\"sqrt\" pour classer ; essayer aussi 0,3 à 0,5"],
                ["min_samples_leaf", "la taille minimale des feuilles", "1 à 10 ; un peu plus lisse les prédictions"],
                ["max_depth", "la profondeur maximale", "None par défaut ; à limiter si le modèle est trop lourd"],
                ["oob_score, n_jobs", "la validation gratuite, et tous les cœurs", "oob_score=True, n_jobs=-1"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Très bon résultat sans beaucoup de réglages.", "Résiste bien au sur-apprentissage.", "Pas besoin de normaliser ; accepte beaucoup de variables."],
                        ["Moins lisible qu'un arbre seul.", "Lourde en mémoire et plus lente à prédire.", "Ne prédit jamais en dehors des valeurs vues (pas d'extrapolation)."],
                        "Pour un bon modèle rapidement sur des données en tableau, et comme référence solide avant le boosting."],
        ]],
        ["Le code", [
            ["code", "from sklearn.ensemble import RandomForestClassifier\nforet = RandomForestClassifier(n_estimators=400, max_features=\"sqrt\", min_samples_leaf=2,\n                               oob_score=True, n_jobs=-1, random_state=0)\nforet.fit(X_train, y_train)\nprint(foret.oob_score_, foret.score(X_test, y_test))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Qu'est-ce que le bagging ?", "Bootstrap aggregating : entraîner plusieurs modèles sur des tirages avec remise des données, puis faire la moyenne ou le vote. Cela réduit la variance."],
                ["Pourquoi tirer les variables au hasard ?", "Sans cela, tous les arbres commenceraient par la même variable forte et se ressembleraient. Les rendre moins corrélés rend la moyenne plus efficace."],
                ["Ajouter des arbres peut-il faire sur-apprendre ?", "Non : l'erreur se stabilise. Le sur-apprentissage vient plutôt d'arbres trop profonds sur peu de données ; on le règle avec min_samples_leaf."],
                ["Qu'est-ce que le score out-of-bag ?", "Chaque ligne est jugée seulement par les arbres qui ne l'ont pas vue pendant l'entraînement. Cela donne une estimation de l'erreur sans jeu de validation."],
                ["Forêt ou boosting ?", "La forêt est plus simple à régler et plus robuste. Le boosting gagne souvent quelques points de plus, mais demande plus de réglages et sur-apprend plus facilement."],
            ]],
        ]],
    ], simulateur="surapprentissage", lecons=[222, 224, 231], voir=["arbre", "boosting", "biais-variance"])

    chapitre("boosting", ARB, "Le boosting (Gradient Boosting, XGBoost)", 12,
             "Des arbres entraînés l'un après l'autre, chacun corrigeant les erreurs de tous les précédents. Sur les données en tableau, c'est souvent le modèle le plus précis.", [
        ["L'idée", [
            ["p", "Le premier modèle prédit la moyenne. On regarde ce qu'il rate : les résidus. Un petit arbre apprend à prédire ces résidus, et on ajoute une fraction de sa réponse. Puis on recommence avec les nouveaux résidus, des centaines de fois. Chaque arbre est faible ; leur somme est forte."],
            ["fig", "boosting", "Après 1 arbre, le modèle est presque plat. Après 5, il suit la tendance. Après 50, il colle à la forme des données."],
        ]],
        ["La formule", [
            ["f", r"F_m(x) = F_{m-1}(x) + \eta\, h_m(x)", "Fₘ le modèle après m arbres · hₘ le nouvel arbre · η le taux d'apprentissage (learning_rate)"],
            ["p", "Chaque arbre $h_m$ apprend le gradient de l'erreur, c'est-à-dire la direction qui la fait baisser le plus. Pour l'erreur quadratique, ce gradient est exactement le résidu $y - F_{m-1}(x)$ : c'est une descente de gradient, faite avec des arbres."],
        ]],
        ["Comment il apprend", [
            ["p", "La forêt réduit la variance en faisant la moyenne d'arbres profonds et indépendants. Le boosting réduit le biais en additionnant des arbres peu profonds, qui dépendent les uns des autres."],
            ["p", "XGBoost, LightGBM et CatBoost sont des versions rapides et régularisées : une pénalité sur les feuilles (reg_lambda), un tirage de lignes et de colonnes à chaque arbre, et la gestion des valeurs manquantes sans les remplir. XGBoost utilise aussi la dérivée seconde de l'erreur pour mieux placer chaque arbre."],
            ["attention", "Le boosting continue de réduire l'erreur d'entraînement à chaque arbre, et finit par apprendre le bruit. Surveiller l'erreur sur un jeu de validation, et arrêter quand elle remonte (early stopping)."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["learning_rate", "la part de chaque arbre qu'on garde", "0,05 à 0,1 ; plus petit = plus d'arbres, mais souvent meilleur"],
                ["n_estimators", "le nombre d'arbres", "élevé (1 000), et laisse l'early stopping choisir"],
                ["max_depth", "la profondeur de chaque arbre", "3 à 8 : des arbres courts, c'est le principe"],
                ["subsample, colsample_bytree", "la part des lignes et des colonnes tirée pour chaque arbre", "0,7 à 0,9 : moins de sur-apprentissage"],
                ["reg_lambda, min_child_weight", "la pénalité sur les feuilles, le poids minimal d'une feuille", "à monter si le modèle sur-apprend"],
                ["early_stopping_rounds", "l'arrêt quand la validation ne progresse plus", "50 tours, avec un eval_set"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Souvent le plus précis sur les données en tableau.", "Gère les valeurs manquantes et les interactions.", "Pas besoin de normaliser."],
                        ["Beaucoup de réglages qui interagissent.", "Sur-apprend si on ne surveille pas la validation.", "Moins lisible : il faut des outils comme SHAP pour l'expliquer."],
                        "Quand la précision compte le plus, sur des données en tableau (concours, scoring, prévision de pannes)."],
        ]],
        ["Le code", [
            ["code", "from xgboost import XGBClassifier\nmodele = XGBClassifier(n_estimators=1000, learning_rate=0.05, max_depth=4,\n                       subsample=0.8, colsample_bytree=0.8,\n                       early_stopping_rounds=50, eval_metric=\"logloss\")\nmodele.fit(X_train, y_train, eval_set=[(X_valid, y_valid)], verbose=False)\nprint(modele.best_iteration, modele.score(X_test, y_test))"],
            ["p", "Sans XGBoost, scikit-learn propose HistGradientBoostingClassifier, rapide et très proche, avec early_stopping=True."],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Quelle différence entre bagging et boosting ?", "Le bagging entraîne des modèles indépendants en parallèle et fait la moyenne : il réduit la variance. Le boosting les entraîne l'un après l'autre, chacun corrigeant les erreurs des précédents : il réduit surtout le biais."],
                ["Pourquoi « gradient » boosting ?", "Chaque nouvel arbre apprend le gradient de la fonction de perte par rapport aux prédictions actuelles. Pour l'erreur quadratique, c'est le résidu."],
                ["Pourquoi un petit learning_rate ?", "Chaque arbre corrige un peu moins, donc il en faut plus, mais le modèle avance par petits pas et généralise mieux. On compense avec plus d'arbres et l'early stopping."],
                ["Comment éviter le sur-apprentissage ?", "Early stopping sur un jeu de validation, arbres peu profonds, subsample et colsample_bytree inférieurs à 1, et pénalités reg_lambda ou min_child_weight."],
                ["Qu'apporte XGBoost par rapport au Gradient Boosting classique ?", "Une pénalité sur la complexité des arbres, l'usage de la dérivée seconde, la gestion native des valeurs manquantes, et des calculs parallèles beaucoup plus rapides."],
            ]],
        ]],
    ], lecons=[223, 224, 225, 232], voir=["foret", "descente", "biais-variance"])


VPM, NON, RN, DUR = "Voisins, probabilités et marges", "Sans étiquettes", "Réseaux de neurones", "Durées"


def ajouter_suite(chapitre):
    # ------------------------------------------------------------------ voisins, probabilités, marges
    chapitre("knn", VPM, "Les k plus proches voisins (k-NN)", 9,
             "Pour une nouvelle livraison, on cherche les k livraisons passées qui lui ressemblent le plus, et on fait comme elles. Pas d'entraînement : le modèle, ce sont les données.", [
        ["L'idée", [
            ["p", "On mesure la distance entre la nouvelle ligne et toutes les lignes connues, on garde les k plus proches, et on les fait voter (pour classer) ou on fait leur moyenne (pour un nombre). Avec k = 5 et 4 voisins en retard sur 5, on prédit « retard », avec une probabilité de 0,8."],
            ["fig", "knn", "Le point à classer (le losange) et ses 5 plus proches voisins dans le cercle : 4 en retard, 1 à l'heure. La prédiction est « retard »."],
        ]],
        ["La formule", [
            ["f", r"d(x, x') = \sqrt{\sum_{j=1}^{p}(x_j - x'_j)^2} \qquad \hat{y}(x) = \text{vote majoritaire parmi les } k \text{ voisins de } x", "d la distance euclidienne · p le nombre de variables"],
            ["p", "Avec weights=\"distance\", chaque voisin vote avec un poids $1/d$ : les plus proches comptent davantage."],
        ]],
        ["Comment il apprend", [
            ["p", "Il n'apprend rien : fit se contente de ranger les données (dans un arbre KD ou un « ball tree », pour retrouver vite les voisins). Tout le travail se fait au moment de prédire : c'est un modèle « paresseux »."],
            ["p", "Le choix de k règle l'équilibre biais-variance. Avec k = 1, la frontière suit chaque point, y compris le bruit : beaucoup de variance. Avec un très grand k, tout le monde reçoit la classe majoritaire : beaucoup de biais."],
            ["attention", "Les distances mélangent toutes les variables. Sans normalisation, une distance en kilomètres (0 à 300) écrase un nombre de colis (0 à 5) : seule la distance compterait."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["n_neighbors", "le nombre de voisins k", "à choisir par validation croisée ; souvent entre 5 et 30, impair pour deux classes"],
                ["weights", "\"uniform\" ou \"distance\"", "\"distance\" aide quand les classes se mélangent"],
                ["metric", "la distance utilisée", "euclidienne par défaut ; \"manhattan\" résiste mieux aux valeurs extrêmes"],
                ["Mise à l'échelle", "indispensable", "StandardScaler dans un Pipeline"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Très simple à comprendre et à expliquer.", "Frontières de toutes les formes.", "Aucun entraînement."],
                        ["Lent à prédire sur de grandes données.", "Se perd quand il y a beaucoup de variables (malédiction de la dimension).", "Il faut normaliser, et les variables inutiles brouillent les distances."],
                        "Pour des données petites ou moyennes, avec peu de variables, ou comme référence simple."],
        ]],
        ["Le code", [
            ["code", "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.neighbors import KNeighborsClassifier\nfrom sklearn.model_selection import GridSearchCV\npipe = make_pipeline(StandardScaler(), KNeighborsClassifier())\ngs = GridSearchCV(pipe, {\"kneighborsclassifier__n_neighbors\": [3, 5, 11, 21, 41]}, cv=5)\ngs.fit(X_train, y_train)\nprint(gs.best_params_, gs.score(X_test, y_test))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Pourquoi normaliser avant k-NN ?", "Parce que la prédiction repose sur des distances : une variable avec de grandes valeurs dominerait toutes les autres."],
                ["Que se passe-t-il avec k = 1 ?", "Le modèle est parfait sur l'entraînement (chaque point est son propre voisin) et sur-apprend : la frontière suit le bruit."],
                ["Qu'est-ce que la malédiction de la dimension ?", "Avec beaucoup de variables, tous les points deviennent presque aussi loin les uns des autres : « le plus proche voisin » ne veut plus dire grand-chose."],
                ["k-NN est-il rapide ?", "À l'entraînement, oui (il ne fait rien). À la prédiction, non : il faut comparer chaque nouvelle ligne à toutes les lignes connues."],
                ["Comment choisir k ?", "Par validation croisée, en essayant plusieurs valeurs. Un k impair évite les égalités entre deux classes."],
            ]],
        ]],
    ], simulateur="knn", voir=["biais-variance", "svm"])

    chapitre("naive-bayes", VPM, "Naive Bayes", 9,
             "Appliquer la règle de Bayes en faisant une hypothèse « naïve » : les variables sont indépendantes une fois la classe connue. Faux en général, mais étonnamment efficace, surtout sur du texte.", [
        ["L'idée", [
            ["p", "On veut la probabilité de chaque classe sachant ce qu'on observe. La règle de Bayes la calcule à partir de la fréquence de la classe et de la probabilité de chaque observation dans cette classe. L'hypothèse naïve permet de multiplier les variables une par une, ce qui rend le calcul très simple."],
            ["fig", "naive-bayes", "Pour une variable, chaque classe a sa propre courbe. Le modèle compare, pour la valeur observée, la hauteur de chaque courbe multipliée par la fréquence de la classe."],
        ]],
        ["La formule", [
            ["f", r"P(c \mid x_1,\dots,x_p) \;\propto\; P(c)\,\prod_{j=1}^{p} P(x_j \mid c)", "P(c) la fréquence de la classe (l'a priori) · P(xⱼ | c) la probabilité de la variable dans cette classe"],
            ["p", "Exemple : 10 % des colis sont abîmés. Le mot « fragile » apparaît dans 60 % des descriptions de colis abîmés et 20 % des autres. Pour une description qui le contient : $0{,}1 \\times 0{,}6 = 0{,}06$ contre $0{,}9 \\times 0{,}2 = 0{,}18$. Après division par la somme, $P(\\text{abîmé}) = 0{,}06 / 0{,}24 = 0{,}25$ : le mot multiplie le risque par 2,5, sans suffire à conclure."],
        ]],
        ["Comment il apprend", [
            ["p", "Il compte. Pour chaque classe, il estime la fréquence de la classe et, pour chaque variable, sa loi : une moyenne et une variance (GaussianNB), ou la fréquence de chaque mot (MultinomialNB). Un seul passage sur les données suffit."],
            ["p", "Un mot jamais vu dans une classe donnerait une probabilité nulle, qui annulerait tout le produit. Le lissage de Laplace ajoute un petit compte (alpha = 1) à chaque mot pour l'éviter."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["La variante", "GaussianNB (nombres), MultinomialNB (comptes de mots), BernoulliNB (présent ou absent)", "choisis d'après la forme des variables"],
                ["alpha", "le lissage de Laplace (Multinomial, Bernoulli)", "1 par défaut ; essayer 0,1 à 1"],
                ["var_smoothing", "ajoute un peu de variance (Gaussian)", "rarement à toucher"],
                ["priors", "impose les fréquences des classes", "les laisser estimer, sauf si on connaît la vraie proportion"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Extrêmement rapide, même sur des millions de lignes.", "Marche avec peu de données.", "Très bon sur du texte (spam, tri de messages)."],
                        ["L'hypothèse d'indépendance est presque toujours fausse.", "Probabilités trop confiantes, mal calibrées.", "Les variables très liées comptent deux fois."],
                        "Pour classer du texte, comme référence rapide, ou quand les données sont très peu nombreuses."],
        ]],
        ["Le code", [
            ["code", "from sklearn.pipeline import make_pipeline\nfrom sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.naive_bayes import MultinomialNB\nmodele = make_pipeline(CountVectorizer(), MultinomialNB(alpha=0.5))\nmodele.fit(descriptions_train, abime_train)\nprint(modele.predict([\"carton écrasé, contenu fragile\"]))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Pourquoi « naïf » ?", "Parce qu'il suppose que les variables sont indépendantes les unes des autres une fois la classe connue, ce qui est rarement vrai."],
                ["Pourquoi marche-t-il quand même ?", "Pour décider, il suffit que la bonne classe ait le plus grand score, même si les probabilités elles-mêmes sont fausses. Le classement reste souvent bon."],
                ["À quoi sert le lissage de Laplace ?", "À éviter qu'un mot jamais vu dans une classe donne une probabilité nulle, qui annulerait tout le produit."],
                ["Ses probabilités sont-elles fiables ?", "Non : elles sont souvent trop proches de 0 ou de 1. Si on en a besoin, calibre-les avec CalibratedClassifierCV."],
                ["Modèle génératif ou discriminant ?", "Génératif : il modélise comment les données sont produites dans chaque classe, P(x | c). La régression logistique est discriminante : elle modélise directement P(c | x)."],
            ]],
        ]],
    ], voir=["lois", "logistique"])

    chapitre("svm", VPM, "Les SVM (machines à vecteurs de support)", 11,
             "Séparer deux classes par la frontière qui laisse la plus large marge possible. Seuls les points au bord de la marge comptent : ce sont les vecteurs de support.", [
        ["L'idée", [
            ["p", "Beaucoup de droites séparent deux nuages de points. Le SVM choisit celle qui passe le plus loin des deux : la plus large « route » entre les classes. Une marge large résiste mieux aux nouvelles données."],
            ["fig", "svm-marge", "La frontière (trait plein) et la marge (pointillés). Les points cerclés sont les vecteurs de support : déplacer un autre point ne change rien."],
        ]],
        ["La formule", [
            ["f", r"f(x) = w \cdot x + b \qquad \text{marge} = \frac{2}{\lVert w \rVert} \qquad \min_{w,b}\ \tfrac12\lVert w\rVert^2 + C\sum_i \max\bigl(0,\ 1 - y_i f(x_i)\bigr)", "yᵢ vaut −1 ou +1 · C le prix de chaque point mal placé"],
            ["p", "Rendre $\\lVert w\\rVert$ petit élargit la marge. Le second terme, la perte « hinge », coûte quelque chose pour chaque point qui entre dans la marge ou passe du mauvais côté. C règle le compromis : grand C, peu d'erreurs tolérées et une marge étroite ; petit C, une marge large avec quelques points mal placés."],
        ]],
        ["Les noyaux", [
            ["p", "Pour une frontière courbe, on pourrait ajouter des variables (x², x₁x₂…) et chercher une droite dans ce grand espace. L'astuce du noyau fait ce calcul sans jamais construire ces variables : il suffit de savoir mesurer la ressemblance entre deux points."],
            ["f", r"K_{\text{RBF}}(x, x') = \exp\bigl(-\gamma\,\lVert x - x'\rVert^2\bigr)", "γ règle la portée de chaque point : grand γ = frontière très sinueuse"],
        ]],
        ["Comment il apprend", [
            ["p", "C'est un problème d'optimisation quadratique, résolu par libsvm. Sa solution ne dépend que des vecteurs de support. Le temps de calcul croît au moins comme le carré du nombre de lignes : au-delà de quelques dizaines de milliers, préfère LinearSVC ou un autre modèle."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["C", "le prix d'un point mal placé", "0,1 à 100, sur une échelle logarithmique, par validation croisée"],
                ["kernel", "\"linear\", \"rbf\", \"poly\"", "\"rbf\" par défaut ; \"linear\" quand il y a beaucoup de variables (texte)"],
                ["gamma", "la portée d'un point (noyau rbf)", "\"scale\" par défaut ; à régler avec C, ensemble"],
                ["class_weight", "le poids de chaque classe", "\"balanced\" pour une classe rare"],
                ["probability", "calcule aussi des probabilités", "lent : n'active que si on en a besoin"],
                ["Mise à l'échelle", "indispensable", "StandardScaler dans un Pipeline"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Très bon avec beaucoup de variables et peu de lignes.", "Frontières courbes grâce aux noyaux.", "Résiste bien au sur-apprentissage si C est bien réglé."],
                        ["Lent sur de grands jeux de données.", "Pas de probabilités directement.", "C et gamma à régler ensemble ; il faut normaliser."],
                        "Pour des données de taille moyenne avec beaucoup de variables (texte, signaux), ou une frontière courbe nette."],
        ]],
        ["Le code", [
            ["code", "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.svm import SVC\nfrom sklearn.model_selection import GridSearchCV\npipe = make_pipeline(StandardScaler(), SVC(kernel=\"rbf\"))\ngrille = {\"svc__C\": [0.1, 1, 10, 100], \"svc__gamma\": [\"scale\", 0.01, 0.1, 1]}\ngs = GridSearchCV(pipe, grille, cv=5).fit(X_train, y_train)\nprint(gs.best_params_, gs.score(X_test, y_test))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Qu'est-ce qu'un vecteur de support ?", "Un point situé sur le bord de la marge ou à l'intérieur. Ce sont les seuls qui fixent la frontière : les autres pourraient disparaître sans rien changer."],
                ["Quel est le rôle de C ?", "C est le prix d'un point mal placé. Grand C : peu d'erreurs tolérées, marge étroite, risque de sur-apprentissage. Petit C : marge large, quelques erreurs acceptées."],
                ["Qu'est-ce que l'astuce du noyau ?", "Calculer directement la ressemblance entre deux points dans un espace de très grande dimension, sans construire les nouvelles variables. On obtient une frontière courbe avec un problème linéaire."],
                ["Que fait un gamma très grand ?", "Chaque point n'influence que son voisinage immédiat : la frontière entoure chaque point et le modèle sur-apprend."],
                ["SVM ou régression logistique ?", "Les deux tracent une frontière linéaire (sans noyau). La logistique donne des probabilités et passe mieux à l'échelle ; le SVM se concentre sur les points difficiles et gère les frontières courbes avec les noyaux."],
            ]],
        ]],
    ], simulateur="svm", voir=["logistique", "knn", "regularisation"])

    # ------------------------------------------------------------------ sans étiquettes
    chapitre("kmeans", NON, "K-means", 9,
             "Former k groupes de clients qui se ressemblent, sans réponse à prédire. Chaque groupe est résumé par son centre : le client moyen du groupe.", [
        ["L'idée", [
            ["p", "On place k centres. Chaque point rejoint le centre le plus proche, puis chaque centre se déplace au milieu de ses points. On recommence jusqu'à ce que plus rien ne bouge."],
            ["fig", "kmeans", "Trois groupes et leurs centres (les carrés). À droite, la méthode du coude : l'inertie baisse vite jusqu'à k = 3, puis lentement."],
        ]],
        ["La formule", [
            ["f", r"J = \sum_{k=1}^{K}\ \sum_{i \in C_k} \lVert x_i - \mu_k \rVert^2", "J l'inertie · Cₖ le groupe k · μₖ son centre"],
            ["p", "K-means cherche les groupes qui rendent l'inertie la plus petite : des groupes serrés autour de leur centre."],
        ]],
        ["Comment il apprend", [
            ["retenir", ["Placer k centres de départ (k-means++ les choisit loin les uns des autres).",
                         "Affecter chaque point au centre le plus proche.",
                         "Déplacer chaque centre à la moyenne de ses points.",
                         "Recommencer les deux étapes précédentes jusqu'à ce que les groupes ne changent plus."]],
            ["p", "Chaque étape fait baisser l'inertie : l'algorithme s'arrête toujours, mais parfois sur une solution moins bonne que la meilleure. On le lance donc plusieurs fois (n_init) et on garde le meilleur résultat."],
        ]],
        ["Choisir k", [
            ["p", "La méthode du coude trace l'inertie selon k et cherche la cassure. Le score de silhouette compare, pour chaque point, la distance moyenne à son groupe (a) et au groupe voisin le plus proche (b) :"],
            ["f", r"s = \frac{b - a}{\max(a, b)}", "s proche de 1 : point bien placé · proche de 0 : entre deux groupes · négatif : mal placé"],
            ["p", "Le meilleur critère reste métier : des groupes que l'équipe commerciale sait décrire et utiliser."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["n_clusters", "le nombre de groupes k", "coude, silhouette, et bon sens métier"],
                ["init", "le placement des centres de départ", "\"k-means++\" (par défaut)"],
                ["n_init", "le nombre de lancements", "10 ; garder la meilleure inertie"],
                ["Mise à l'échelle", "indispensable", "StandardScaler : sinon la variable la plus grande décide seule"],
                ["MiniBatchKMeans", "une version par petits paquets", "pour des millions de lignes"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Simple, rapide, facile à expliquer.", "Chaque groupe a un centre lisible : le profil moyen.", "Passer à l'échelle sur de gros volumes."],
                        ["Il faut choisir k à l'avance.", "Suppose des groupes ronds et de tailles proches.", "Sensible aux valeurs extrêmes et à l'échelle des variables."],
                        "Pour segmenter des clients ou des produits en groupes compacts, quand on a une idée du nombre de groupes."],
        ]],
        ["Le code", [
            ["code", "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import KMeans\nfrom sklearn.metrics import silhouette_score\nfor k in range(2, 8):\n    m = make_pipeline(StandardScaler(), KMeans(n_clusters=k, n_init=10, random_state=0)).fit(X)\n    print(k, m[-1].inertia_, silhouette_score(m[0].transform(X), m[-1].labels_))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Comment choisir k ?", "Méthode du coude sur l'inertie, score de silhouette, et surtout l'utilité métier des groupes obtenus."],
                ["Le résultat est-il toujours le même ?", "Non : il dépend des centres de départ. On lance plusieurs fois (n_init) et on garde la plus petite inertie ; random_state rend le résultat reproductible."],
                ["Quelles sont ses limites ?", "Il faut fixer k, il suppose des groupes ronds de tailles semblables, et les valeurs extrêmes déplacent les centres. Pour des formes quelconques, DBSCAN convient mieux."],
                ["K-means ou K-medoids ?", "K-medoids prend comme centre un vrai point du groupe : plus robuste aux valeurs extrêmes et utilisable avec n'importe quelle distance, mais plus lent."],
                ["Pourquoi normaliser ?", "K-means compare des distances : une variable en euros (0 à 10 000) écraserait une variable en nombre de commandes (0 à 20)."],
            ]],
        ]],
    ], simulateur="kmeans", lecons=[241, 242, 245], voir=["dbscan", "acp"])

    chapitre("acp", NON, "L'analyse en composantes principales (ACP)", 10,
             "Résumer neuf colonnes en deux ou trois nouvelles, en gardant le plus d'information possible. Ces nouvelles colonnes sont des directions où les données varient le plus.", [
        ["L'idée", [
            ["p", "Imaginer un nuage de points allongé comme un cigare. La première composante est l'axe du cigare : la direction où les points s'étalent le plus. La deuxième lui est perpendiculaire, et ainsi de suite. On garde les premières et on jette le reste, qui contient peu de variance."],
            ["fig", "acp", "Le nuage, sa première composante (la plus longue flèche) et la deuxième, perpendiculaire. Projeter sur la première garde ici 88 % de la variance."],
        ]],
        ["La formule", [
            ["f", r"\Sigma = \frac{1}{n-1}X^\top X \qquad \Sigma\, v_k = \lambda_k\, v_k \qquad \text{part de variance}_k = \frac{\lambda_k}{\sum_j \lambda_j}", "X les données centrées · vₖ la k-ième composante · λₖ la variance qu'elle porte"],
            ["p", "Les composantes sont les vecteurs propres de la matrice de covariance, rangés par valeur propre décroissante. Les nouvelles coordonnées s'obtiennent par projection : $Z = X V_k$."],
        ]],
        ["Comment elle apprend", [
            ["p", "En pratique, on ne calcule pas la covariance : scikit-learn fait une décomposition en valeurs singulières (SVD) des données centrées, $X = U S V^\\top$. Les lignes de $V^\\top$ sont les composantes, et $s_k^2 / (n-1)$ donne leur variance."],
            ["p", "Chaque composante est une combinaison des variables d'origine. Ses coefficients (les « loadings ») disent quelles variables comptent : une composante qui pèse fort sur poids, volume et nombre de colis peut se lire comme « taille de la commande »."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["n_components", "le nombre de composantes gardées", "2 ou 3 pour un graphique ; 0,95 pour garder 95 % de la variance"],
                ["Mise à l'échelle", "presque toujours nécessaire", "StandardScaler, sinon la variable de plus grande unité fait toute la première composante"],
                ["whiten", "met chaque composante à variance 1", "utile avant certains modèles, rarement sinon"],
                ["svd_solver", "la méthode de calcul", "\"randomized\" pour de très grandes données"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Réduit le nombre de variables en gardant l'essentiel.", "Supprimer les corrélations : composantes indépendantes.", "Rapide, sans réglage difficile, et réversible."],
                        ["Ne voit que des structures linéaires.", "Les composantes sont moins faciles à nommer que les variables.", "Sensible à l'échelle et aux valeurs extrêmes."],
                        "Pour visualiser des données à beaucoup de colonnes, compresser avant un modèle, ou éliminer des variables très corrélées."],
        ]],
        ["Le code", [
            ["code", "from sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.decomposition import PCA\nacp = make_pipeline(StandardScaler(), PCA(n_components=2))\nZ = acp.fit_transform(X)\nprint(acp[-1].explained_variance_ratio_)   # part de variance de chaque composante\nprint(acp[-1].components_)                 # le poids de chaque variable"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Pourquoi standardiser avant l'ACP ?", "L'ACP cherche la variance maximale. Sans standardisation, la variable avec la plus grande unité aurait la plus grande variance et ferait seule la première composante."],
                ["Combien de composantes garder ?", "Assez pour une part de variance fixée (souvent 80 à 95 %), ou au coude du graphique des valeurs propres, ou 2 à 3 pour visualiser."],
                ["Que représente une valeur propre ?", "La variance des données le long de la composante correspondante. Divisée par la somme, c'est la part de variance expliquée."],
                ["L'ACP est-elle supervisée ?", "Non : elle ignore la réponse à prédire. Une composante peu variable peut pourtant être très utile au modèle."],
                ["ACP, t-SNE ou UMAP ?", "L'ACP est linéaire, rapide, reproductible et garde les grandes distances. t-SNE et UMAP sont non linéaires et gardent surtout les voisinages : meilleurs pour voir des groupes, mais leurs axes n'ont pas de sens."],
            ]],
        ]],
    ], lecons=[261, 262, 263], voir=["vecteurs", "kmeans"])

    chapitre("dbscan", NON, "DBSCAN", 8,
             "Trouver des groupes de toutes les formes, là où les points sont serrés, et mettre de côté les points isolés comme du bruit. Pas besoin de dire combien de groupes on veut.", [
        ["L'idée", [
            ["p", "Un groupe, c'est une zone dense. Un point qui a assez de voisins proches est au cœur d'un groupe ; ses voisins rejoignent ce groupe, et le groupe s'étend de proche en proche. Les points trop isolés ne rejoignent aucun groupe : ce sont des anomalies possibles."],
            ["fig", "dbscan", "Points de cœur (pleins), points de bord (cerclés) et bruit (gris). Le cercle montre le rayon ε autour d'un point de cœur."],
        ]],
        ["Les définitions", [
            ["retenir", ["Le voisinage d'un point : tous les points à une distance inférieure à ε (eps).",
                         "Un point de cœur a au moins min_samples points dans son voisinage (lui compris).",
                         "Un point de bord est dans le voisinage d'un point de cœur, sans en être un lui-même.",
                         "Le bruit, ce sont tous les autres points : scikit-learn leur donne l'étiquette −1."]],
        ]],
        ["Comment il apprend", [
            ["p", "Il part d'un point de cœur pas encore visité, crée un groupe, y ajoute tous ses voisins, puis les voisins des voisins qui sont eux-mêmes des points de cœur, jusqu'à ce que le groupe ne grandisse plus. Puis il passe au point de cœur suivant."],
            ["p", "Pour choisir ε, on trace, pour chaque point, la distance à son k-ième voisin (k = min_samples), triée par ordre croissant. Le coude de cette courbe donne une bonne valeur."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["eps", "le rayon du voisinage", "le coude du graphique des distances au k-ième voisin"],
                ["min_samples", "les voisins nécessaires pour un point de cœur", "au moins le nombre de variables + 1 ; souvent 2 × le nombre de variables"],
                ["Mise à l'échelle", "indispensable", "eps est une distance : toutes les variables doivent avoir la même échelle"],
                ["HDBSCAN", "une version qui gère des densités différentes", "à essayer quand un seul eps ne convient pas partout"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Groupes de toutes les formes.", "Détecte le bruit et les anomalies.", "Pas besoin de fixer le nombre de groupes."],
                        ["Un seul eps pour tout : il peine si les groupes ont des densités différentes.", "Sensible au choix de eps.", "Se perd avec beaucoup de variables."],
                        "Pour des groupes aux formes irrégulières, ou pour repérer des points anormaux (GPS, capteurs)."],
        ]],
        ["Le code", [
            ["code", "from sklearn.preprocessing import StandardScaler\nfrom sklearn.cluster import DBSCAN\nXs = StandardScaler().fit_transform(X)\nm = DBSCAN(eps=0.4, min_samples=6).fit(Xs)\nprint(set(m.labels_))                 # -1 = bruit\nprint((m.labels_ == -1).sum(), \"points de bruit\")"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Que veut dire l'étiquette −1 ?", "Le point est du bruit : il n'est ni point de cœur, ni à portée d'un point de cœur."],
                ["Comment choisir eps ?", "On trace la distance de chaque point à son k-ième voisin, triée, et on prend la valeur au coude de la courbe."],
                ["DBSCAN ou K-means ?", "K-means veut k et des groupes ronds, mais passe bien à l'échelle. DBSCAN trouve des formes quelconques et le bruit, mais un seul eps doit convenir à tous les groupes."],
                ["Le résultat dépend-il de l'ordre des points ?", "Les points de cœur et le bruit, non. Un point de bord à portée de deux groupes peut, lui, rejoindre l'un ou l'autre selon l'ordre de visite."],
            ]],
        ]],
    ], lecons=[243, 251], voir=["kmeans"])

    # ------------------------------------------------------------------ réseaux de neurones
    chapitre("neurone", RN, "Le neurone artificiel", 9,
             "Un neurone fait une somme pondérée de ses entrées, puis la passe dans une fonction d'activation. Seul, il trace une frontière droite ; en réseau, il peut tout apprendre.", [
        ["L'idée", [
            ["p", "Chaque entrée est multipliée par un poids qui dit son importance, on ajoute un biais, et on obtient un score. La fonction d'activation transforme ce score en sortie : une probabilité avec la sigmoïde, un nombre positif avec ReLU."],
            ["fig", "neurone", "Trois entrées, leurs poids, la somme Σ et l'activation φ qui donne la sortie."],
        ]],
        ["La formule", [
            ["f", r"z = \sum_{j=1}^{p} w_j x_j + b \qquad a = \varphi(z)", "w les poids · b le biais · φ l'activation · a la sortie"],
            ["f", r"\sigma(z) = \frac{1}{1+e^{-z}} \qquad \tanh(z) \qquad \mathrm{ReLU}(z) = \max(0, z)", "les trois activations les plus courantes"],
            ["p", "Un neurone avec une activation sigmoïde et une log-loss, c'est exactement une régression logistique."],
        ]],
        ["Comment il apprend", [
            ["p", "Le perceptron, le premier neurone, corrige ses poids à chaque erreur : $w \\leftarrow w + \\eta\\,(y - \\hat{y})\\,x$. Avec une activation dérivable, on fait mieux : on calcule le gradient de l'erreur par rapport à chaque poids, et on descend la pente (descente de gradient)."],
            ["attention", "Un neurone seul ne trace qu'une frontière droite : il ne peut pas apprendre le XOR (« vrai si une seule des deux entrées est vraie »). Il faut une couche cachée."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["Activation", "la forme de la sortie", "ReLU dans les couches cachées ; sigmoïde ou softmax en sortie pour classer"],
                ["Taux d'apprentissage", "la taille des pas", "0,001 avec Adam ; trop grand, ça diverge"],
                ["Initialisation", "les poids de départ", "petits et aléatoires, jamais tous à zéro"],
                ["Normalisation des entrées", "met les entrées à la même échelle", "indispensable : sinon une entrée domine les gradients"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Brique simple et rapide.", "Avec la sigmoïde, donner une probabilité.", "Base de tous les réseaux profonds."],
                        ["Seul, frontière linéaire uniquement.", "Sensible à l'échelle des entrées.", "La sigmoïde sature : gradients minuscules aux extrémités."],
                        "Pour comprendre les réseaux ; en pratique, on l'utilise dans des couches, pas seul."],
        ]],
        ["Le code", [
            ["code", "import numpy as np\nw, b = np.array([0.8, -0.4, 0.3]), 0.1\nx = np.array([1.2, 0.5, 2.0])\nz = w @ x + b\nprint(1 / (1 + np.exp(-z)))     # sigmoïde\nprint(max(0, z))                # ReLU"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Pourquoi une activation non linéaire ?", "Sans elle, empiler des couches revient à une seule transformation linéaire : le réseau ne pourrait tracer que des frontières droites."],
                ["Pourquoi le perceptron échoue-t-il sur XOR ?", "Les deux classes du XOR ne se séparent pas par une droite, et un neurone seul ne trace que des droites."],
                ["Quel lien avec la régression logistique ?", "Un neurone à activation sigmoïde, entraîné avec la log-loss, est exactement une régression logistique."],
                ["Pourquoi ReLU plutôt que la sigmoïde dans les couches cachées ?", "Sa dérivée vaut 1 pour z > 0 : le gradient ne s'éteint pas en traversant les couches, et elle est très rapide à calculer."],
                ["Pourquoi ne pas mettre tous les poids à zéro au départ ?", "Tous les neurones d'une couche calculeraient la même chose et recevraient la même correction : ils resteraient identiques. Le hasard brise cette symétrie."],
            ]],
        ]],
    ], simulateur="gradient", lecons=[501, 502, 503, 504, 510, 514], voir=["logistique", "reseau"])

    chapitre("reseau", RN, "Le réseau de neurones et la rétropropagation", 12,
             "Des couches de neurones empilées, chacune transformant la sortie de la précédente. La rétropropagation calcule comment corriger chaque poids, de la sortie vers l'entrée.", [
        ["L'idée", [
            ["p", "La première couche combine les variables brutes, la suivante combine ces combinaisons, et ainsi de suite : le réseau construit lui-même des variables de plus en plus utiles. On fait passer les données de l'entrée vers la sortie (propagation avant), on mesure l'erreur, puis on renvoie la correction de la sortie vers l'entrée (rétropropagation)."],
            ["fig", "reseau", "La propagation avant (flèches pleines) calcule la prédiction ; la rétropropagation (flèches pointillées) remonte l'erreur pour corriger chaque poids."],
        ]],
        ["La formule", [
            ["f", r"a^{(l)} = \varphi\bigl(W^{(l)} a^{(l-1)} + b^{(l)}\bigr), \qquad a^{(0)} = x", "W⁽ˡ⁾ la matrice des poids de la couche l · a⁽ˡ⁾ ses sorties"],
            ["p", "La rétropropagation applique la règle de dérivation en chaîne, couche par couche, en partant de l'erreur :"],
            ["f", r"\delta^{(l)} = \bigl(W^{(l+1)\top}\,\delta^{(l+1)}\bigr) \odot \varphi'\bigl(z^{(l)}\bigr) \qquad \frac{\partial L}{\partial W^{(l)}} = \delta^{(l)}\,a^{(l-1)\top}", "δ⁽ˡ⁾ l'erreur ramenée à la couche l · ⊙ le produit case par case"],
        ]],
        ["Comment il apprend", [
            ["retenir", ["On coupe les données en petits paquets (batch), de 32 lignes par exemple.",
                         "Pour chaque paquet : propagation avant, calcul de l'erreur, rétropropagation, correction des poids.",
                         "Une epoch, c'est un passage complet sur toutes les données ; on en fait plusieurs.",
                         "On surveille l'erreur de validation, et on arrête quand elle remonte (early stopping)."]],
            ["p", "L'optimiseur décide comment corriger : la descente de gradient stochastique (SGD) suit le gradient du paquet ; Adam adapte en plus le pas de chaque poids, et marche bien sans beaucoup de réglages."],
            ["attention", "Avec beaucoup de couches et des activations sigmoïdes, le gradient se multiplie par de petits nombres à chaque couche et s'éteint : les premières couches n'apprennent plus. ReLU, une bonne initialisation et la normalisation par lots limitent ce problème."],
        ]],
        ["La couche de sortie", [
            ["reglages", [
                ["Classer en deux", "1 neurone, sigmoïde", "perte binary_crossentropy"],
                ["Classer en plusieurs", "1 neurone par classe, softmax", "perte categorical_crossentropy (ou sparse_ avec des numéros)"],
                ["Prédire un nombre", "1 neurone, sans activation", "perte mse ou mae"],
            ]],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["Couches et neurones", "la capacité du réseau", "commence petit (2 couches de 32 à 64) et grandis si ça sous-apprend"],
                ["optimizer, learning_rate", "comment et de combien on corrige", "Adam avec 0,001 ; baisse si l'erreur oscille"],
                ["batch_size", "la taille des paquets", "32 à 256"],
                ["epochs + EarlyStopping", "combien de passages", "beaucoup d'epochs, et EarlyStopping(patience=10, restore_best_weights=True)"],
                ["Dropout, L2", "les freins contre le par-cœur", "Dropout 0,2 à 0,5 entre les couches"],
                ["Normalisation des entrées", "indispensable", "StandardScaler, appris sur l'entraînement seulement"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Apprend des relations très complexes.", "Imbattable sur les images, le son, le texte, les séries longues.", "Construit ses propres variables."],
                        ["Beaucoup de données et de réglages nécessaires.", "Boîte noire, difficile à expliquer.", "Sur données en tableau, souvent battu par le boosting."],
                        "Pour des images, du texte, du son, des séries, ou de très grands jeux de données ; sur un tableau, le comparer toujours au boosting."],
        ]],
        ["Le code", [
            ["code", "from tensorflow import keras\nmodele = keras.Sequential([\n    keras.Input(shape=(X_train.shape[1],)),\n    keras.layers.Dense(64, activation=\"relu\"),\n    keras.layers.Dropout(0.3),\n    keras.layers.Dense(32, activation=\"relu\"),\n    keras.layers.Dense(1, activation=\"sigmoid\"),\n])\nmodele.compile(optimizer=keras.optimizers.Adam(1e-3), loss=\"binary_crossentropy\", metrics=[\"AUC\"])\narret = keras.callbacks.EarlyStopping(patience=10, restore_best_weights=True)\nmodele.fit(X_train, y_train, validation_split=0.2, epochs=200, batch_size=32, callbacks=[arret])"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Qu'est-ce que la rétropropagation ?", "Le calcul du gradient de l'erreur par rapport à chaque poids, en appliquant la dérivation en chaîne de la sortie vers l'entrée. L'optimiseur utilise ensuite ces gradients pour corriger les poids."],
                ["Batch, epoch, itération ?", "Un batch est un paquet de lignes ; une itération corrige les poids une fois, sur un batch ; une epoch est un passage complet sur toutes les données."],
                ["Qu'est-ce que la disparition du gradient ?", "En traversant beaucoup de couches, le gradient est multiplié par de petites dérivées et devient presque nul : les premières couches n'apprennent plus. ReLU et la normalisation par lots aident."],
                ["Comment lutter contre le sur-apprentissage ?", "Plus de données, Dropout, pénalité L2, un réseau plus petit, et l'arrêt précoce sur l'erreur de validation."],
                ["Quelle activation et quelle perte en sortie ?", "Sigmoïde et binary_crossentropy pour deux classes ; softmax et categorical_crossentropy pour plusieurs ; aucune activation et mse pour un nombre."],
                ["Réseau de neurones ou boosting sur un tableau ?", "Sur des données en tableau de taille moyenne, le boosting gagne souvent, plus vite et avec moins de réglages. Les réseaux prennent l'avantage sur les images, le texte, le son et les très gros volumes."],
            ]],
        ]],
    ], simulateur="gradient", lecons=[506, 507, 508, 509, 511, 512, 513, 515, 516, 517, 518, 519, 520, 521, 522, 523, 524, 526],
       voir=["neurone", "descente", "derivees", "regularisation"])

    # ------------------------------------------------------------------ durées
    chapitre("survie", DUR, "Les modèles de survie", 12,
             "Prévoir combien de temps avant un événement : la panne d'un camion, le départ d'un client. La difficulté : pour beaucoup, l'événement n'est pas encore arrivé quand on arrête d'observer.", [
        ["L'idée", [
            ["p", "On suit 200 camions pendant deux ans. 120 tombent en panne ; pour les 80 autres, on sait seulement qu'ils ont tenu au moins jusqu'à la fin de l'étude : ces durées sont censurées. Les jeter, ou les traiter comme des pannes, fausserait tout. Les modèles de survie utilisent l'information « a tenu au moins jusqu'ici »."],
            ["fig", "kaplan-meier", "Courbes de Kaplan-Meier pour deux groupes de camions. Chaque marche est une panne ; les petits traits verticaux sont les camions censurés."],
        ]],
        ["Les formules", [
            ["f", r"S(t) = P(T > t) \qquad h(t) = \lim_{\Delta t \to 0}\frac{P(t \le T < t+\Delta t \mid T \ge t)}{\Delta t}", "S la fonction de survie · h le risque instantané (hazard) à l'instant t"],
            ["f", r"\hat{S}(t) = \prod_{t_i \le t}\Bigl(1 - \frac{d_i}{n_i}\Bigr)", "Kaplan-Meier · dᵢ les pannes à l'instant tᵢ · nᵢ les camions encore suivis juste avant"],
            ["f", r"h(t \mid x) = h_0(t)\,\exp\bigl(\beta_1 x_1 + \dots + \beta_p x_p\bigr)", "le modèle de Cox · h₀ le risque de base · e^β le rapport de risques (hazard ratio)"],
            ["p", "Un camion censuré compte dans les $n_i$ tant qu'on l'observe, puis sort du calcul sans être compté comme une panne. Dans le modèle de Cox, $e^{\\beta} = 1{,}3$ pour l'âge veut dire : chaque année de plus multiplie le risque instantané de panne par 1,3."],
        ]],
        ["Comment il apprend", [
            ["p", "Kaplan-Meier ne fait que compter, à chaque panne, la part des camions encore en service qui tombent en panne. Le modèle de Cox maximise une vraisemblance partielle qui compare, à chaque panne, le camion tombé en panne à tous ceux encore à risque : il estime les β sans jamais avoir besoin de h₀(t)."],
            ["p", "Pour comparer deux courbes de Kaplan-Meier, on utilise le test du log-rank. Pour juger un modèle, l'indice de concordance (C-index) : la part des paires de camions où celui qui tombe en panne en premier avait bien le risque prédit le plus élevé (0,5 au hasard, 1 parfait)."],
            ["attention", "Le modèle de Cox suppose que les risques restent proportionnels dans le temps : si un facteur compte beaucoup au début puis plus du tout, l'hypothèse est fausse. La vérifier (résidus de Schoenfeld, check_assumptions dans lifelines)."],
        ]],
        ["Les choix qui comptent", [
            ["reglages", [
                ["Kaplan-Meier", "décrire la survie d'un groupe", "toujours en premier : une courbe par groupe, plus le log-rank"],
                ["Cox", "mesurer l'effet de plusieurs variables", "lis les hazard ratios et vérifie les risques proportionnels"],
                ["penalizer (lifelines)", "une pénalité Ridge sur les β", "0,01 à 0,1 avec beaucoup de variables"],
                ["Modèles paramétriques (Weibull)", "supposer une forme pour la durée", "pour prévoir au-delà des durées observées"],
                ["Forêts de survie", "des arbres adaptés à la censure", "scikit-survival, quand les effets ne sont pas proportionnels"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Utiliser correctement les observations censurées.", "Répond à « quand ? » et pas seulement à « si ? ».", "Hazard ratios lisibles."],
                        ["L'hypothèse des risques proportionnels (Cox) est souvent fragile.", "La censure doit être sans rapport avec le risque.", "Moins d'outils prêts à l'emploi que pour la classification."],
                        "Dès que la réponse est une durée et que certaines durées ne sont pas finies : pannes, départs de clients, délais, maintenance."],
        ]],
        ["Le code", [
            ["code", "from lifelines import KaplanMeierFitter, CoxPHFitter\nkm = KaplanMeierFitter().fit(df[\"duree\"], event_observed=df[\"panne\"])\nkm.plot_survival_function()\ncox = CoxPHFitter(penalizer=0.01).fit(df, duration_col=\"duree\", event_col=\"panne\")\ncox.print_summary()            # exp(coef) = hazard ratio\nprint(cox.concordance_index_)\ncox.check_assumptions(df)"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Qu'est-ce qu'une donnée censurée ?", "Une observation dont on ne connaît pas la durée exacte, seulement qu'elle dépasse une certaine valeur : le camion n'est pas encore tombé en panne quand l'étude s'arrête."],
                ["Pourquoi ne pas faire une régression sur la durée ?", "Il faudrait jeter les censurés (on perd de l'information et on sous-estime les durées) ou les traiter comme des événements (faux). Les modèles de survie utilisent l'information partielle correctement."],
                ["Comment lire un hazard ratio de 2 ?", "Le risque instantané de l'événement est deux fois plus élevé, à tout instant, pour une unité de plus de la variable, les autres étant égales."],
                ["Quelle hypothèse fait le modèle de Cox ?", "Les risques proportionnels : le rapport des risques entre deux individus reste constant dans le temps. On la vérifie avec les résidus de Schoenfeld."],
                ["Comment évaluer un modèle de survie ?", "Avec l'indice de concordance (C-index), et, pour des prédictions à un horizon donné, le score de Brier dépendant du temps."],
            ]],
        ]],
    ], voir=["lois", "regression"])
