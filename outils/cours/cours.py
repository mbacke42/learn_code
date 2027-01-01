"""Les cours théoriques de l'appli : les modèles de machine learning (dans modeles.py),
puis les fondations : statistiques, maths pour le ML, théorie du ML.
Écrit static/contenus/cours.json. Pour régénérer : python3 outils/cours/cours.py

Chaque chapitre a des sections ; chaque section, des blocs :
  ["p", texte]            un paragraphe ; $...$ pour une formule dans la phrase
  ["f", tex, légende]     une formule centrée
  ["fig", nom, légende]   un schéma dessiné par l'appli (voir FIGURES dans static/app.js)
  ["retenir", [..]]       les points à retenir
  ["code", texte]         un exemple de code Python
  ["attention", texte]    un piège fréquent
  ["reglages", …], ["choisir", …], ["questions", …]   voir modeles.py
liens : simulateur (id), lecons (ids du parcours), voir (autres chapitres)."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import modeles  # noqa: E402
import ia_cours  # noqa: E402

ICI = pathlib.Path(__file__).resolve().parents[2]

C = []


def chapitre(id, groupe, titre, duree, lead, sections, simulateur=None, lecons=(), voir=()):
    C.append({"id": id, "groupe": groupe, "titre": titre, "duree": duree, "lead": lead, "sections": sections,
              "simulateur": simulateur, "lecons": list(lecons), "voir": list(voir)})


S, M, T = "Fondations · Statistiques", "Fondations · Maths pour le ML", "Fondations · Théorie du ML"

# Les modèles de machine learning viennent en premier : ce sont les chapitres les plus consultés
modeles.ajouter(chapitre)
modeles.ajouter_suite(chapitre)
ia_cours.ajouter(chapitre)

# ------------------------------------------------------------------ statistiques
chapitre("moyenne-variance", S, "Moyenne, médiane, variance", 7,
         "Avant tout modèle, on résume les données : où elles se trouvent (la moyenne, la médiane) et à quel point elles s'étalent (la variance, l'écart-type).", [
    ["Le centre : moyenne et médiane", [
        ["p", "La moyenne additionne tout et divise par le nombre de valeurs. La médiane est la valeur du milieu, une fois les valeurs rangées : la moitié est en dessous, la moitié au-dessus."],
        ["f", r"\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i", "x̄ la moyenne · n le nombre de valeurs · xᵢ chaque valeur"],
        ["p", "Sur les retards 2, 3, 3, 4 et 48 minutes, la moyenne vaut 12 minutes, alors que la médiane vaut 3. Un seul gros retard tire la moyenne vers le haut ; la médiane, elle, ne bouge presque pas."],
        ["attention", "Avec des valeurs extrêmes (un camion bloqué toute une journée), la moyenne ment sur le cas « typique ». Donner la médiane, ou les deux."],
    ]],
    ["L'étalement : variance et écart-type", [
        ["p", "La variance est la moyenne des carrés des écarts à la moyenne. L'écart-type est sa racine carrée : il s'exprime dans la même unité que les données (des minutes), ce qui le rend lisible."],
        ["f", r"s^2 = \frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar{x})^2 \qquad s=\sqrt{s^2}", "on divise par n − 1 sur un échantillon : c'est la correction de Bessel"],
        ["p", "Deux dépôts ont le même retard moyen de 10 minutes. À Reims, l'écart-type vaut 2 minutes : les retards sont réguliers. À Tagnon, il vaut 9 minutes : certains jours tout va bien, d'autres non. Le planning ne se prépare pas de la même façon."],
        ["code", "import pandas as pd\ndf = pd.read_csv(\"donnees/retards.csv\")\nprint(df[\"retard\"].mean(), df[\"retard\"].median())\nprint(df[\"retard\"].std())      # écart-type, avec n - 1\nprint(df[\"retard\"].quantile([0.25, 0.5, 0.75]))"],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["La moyenne est sensible aux valeurs extrêmes ; la médiane non.",
                     "L'écart-type mesure l'étalement, dans l'unité des données.",
                     "Un résumé honnête donne le centre et l'étalement : « 12 minutes en moyenne, écart-type 7 »."]],
    ]],
], lecons=[123], voir=["lois"])

chapitre("lois", S, "Les lois de probabilité", 9,
         "Une loi de probabilité décrit comment une quantité varie : combien de livraisons arrivent dans l'heure, combien de temps entre deux pannes, quelle taille font les colis.", [
    ["La loi normale", [
        ["p", "La courbe en cloche. Beaucoup de grandeurs s'en approchent : la taille, les erreurs de mesure, et surtout les moyennes (voir le théorème central limite). Elle se résume par deux nombres : sa moyenne μ et son écart-type σ."],
        ["f", r"f(x)=\frac{1}{\sigma\sqrt{2\pi}}\,e^{-\frac{(x-\mu)^2}{2\sigma^2}}", "μ le centre · σ la largeur"],
        ["fig", "cloche-689599", "Environ 68 % des valeurs à moins d'un σ de la moyenne, 95 % à moins de 2σ, 99,7 % à moins de 3σ."],
    ]],
    ["Compter : binomiale et Poisson", [
        ["p", "La loi binomiale compte les succès sur n essais indépendants de même probabilité p : sur 20 livraisons, chacune en retard avec une probabilité de 0,1, combien seront en retard ? En moyenne $np = 2$."],
        ["f", r"P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}", "n essais · p la probabilité de succès · k le nombre de succès"],
        ["p", "La loi de Poisson compte des événements rares sur une période : le nombre de pannes par mois, d'appels par heure. Un seul paramètre λ, qui est à la fois sa moyenne et sa variance."],
        ["f", r"P(X=k)=\frac{\lambda^k e^{-\lambda}}{k!}", "λ le nombre moyen d'événements par période"],
    ]],
    ["Attendre : la loi exponentielle", [
        ["p", "Le temps entre deux événements de Poisson suit une loi exponentielle. Si l'on compte en moyenne 2 pannes par mois, le temps moyen entre deux pannes vaut un demi-mois. Elle n'a pas de mémoire : qu'un camion roule sans panne depuis longtemps ne change pas le risque du jour suivant."],
        ["code", "from scipy import stats\nprint(stats.norm(loc=12, scale=7).cdf(20))   # P(retard < 20 min)\nprint(stats.binom(n=20, p=0.1).pmf(3))       # P(exactement 3 retards)\nprint(stats.poisson(mu=2).sf(4))            # P(plus de 4 pannes)"],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["Normale : une grandeur continue autour d'un centre, ou une moyenne.",
                     "Binomiale : un nombre de succès sur n essais ; Poisson : un nombre d'événements rares.",
                     "Exponentielle : le temps d'attente entre deux événements."]],
    ]],
], voir=["moyenne-variance", "tcl"])

chapitre("tcl", S, "Le théorème central limite", 7,
         "Pourquoi la courbe en cloche est partout : quelle que soit la forme des données, la moyenne de nombreuses valeurs suit à peu près une loi normale.", [
    ["L'énoncé", [
        ["p", "Prenons n valeurs indépendantes d'une même loi, de moyenne μ et d'écart-type σ. Quand n grandit, leur moyenne x̄ suit approximativement une loi normale, centrée sur μ, d'écart-type σ/√n."],
        ["f", r"\bar{X}_n \approx \mathcal{N}\!\left(\mu,\ \frac{\sigma^2}{n}\right)", "la moyenne se concentre autour de μ, de plus en plus serrée"],
        ["fig", "tcl", "Des retards très asymétriques (beaucoup de courts, quelques très longs) : leurs moyennes par 2, par 5 puis par 30 deviennent une cloche."],
    ]],
    ["Pourquoi c'est si utile", [
        ["p", "On n'a pas besoin de connaître la forme des données pour raisonner sur une moyenne : la cloche suffit. C'est ce qui permet de construire des intervalles de confiance et des tests, même sur des retards ou des montants très asymétriques."],
        ["p", "L'écart-type de la moyenne, σ/√n, s'appelle l'erreur standard. Pour la diviser par 2, il faut 4 fois plus de données : la précision coûte cher."],
        ["attention", "Il faut des valeurs indépendantes, et assez nombreuses. Avec des données très asymétriques, 30 valeurs ne suffisent pas toujours."],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["La moyenne de nombreuses valeurs suit à peu près une loi normale, quelle que soit la loi de départ.",
                     "Son écart-type vaut σ/√n : c'est l'erreur standard.",
                     "C'est la base des intervalles de confiance et des tests."]],
    ]],
], simulateur="tcl", voir=["lois", "ic"])

chapitre("ic", S, "L'intervalle de confiance", 8,
         "Le retard moyen de 40 livraisons vaut 12,4 minutes. D'autres jours, on aurait trouvé un autre chiffre. L'intervalle de confiance dit à quel point on peut se fier à ce 12,4.", [
    ["L'idée", [
        ["p", "On ne connaît pas le vrai retard moyen μ de toutes les livraisons. On n'a qu'un échantillon, et sa moyenne x̄ change d'un échantillon à l'autre. L'intervalle donne une fourchette autour de x̄ qui contient μ dans 95 % des échantillons."],
    ]],
    ["La formule", [
        ["f", r"\bar{x} \pm 1{,}96 \times \frac{s}{\sqrt{n}}", "x̄ la moyenne de l'échantillon · s son écart-type · n le nombre de livraisons · 1,96 pour 95 %"],
        ["fig", "cloche-ic", "Avec s = 7,4 et n = 40 : 12,4 ± 1,96 × 7,4 / √40 ≈ 12,4 ± 2,3, soit de 10,1 à 14,7 minutes."],
        ["code", "import numpy as np\nfrom scipy import stats\nx = df[\"retard\"]\nm, se = x.mean(), x.std() / np.sqrt(len(x))\nprint(m - 1.96 * se, m + 1.96 * se)\nprint(stats.t.interval(0.95, len(x) - 1, loc=m, scale=se))  # plus juste pour un petit n"],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["Plus n est grand, plus l'intervalle est étroit : il se resserre comme √n.",
                     "« 95 % » parle de la méthode, pas de μ : sur 100 échantillons, environ 95 intervalles contiennent la vraie moyenne.",
                     "Pour être plus sûr (99 %), l'intervalle s'élargit : 2,58 au lieu de 1,96."]],
        ["attention", "Dire « μ a 95 % de chances d'être dans l'intervalle » est un raccourci faux en statistique classique : μ est fixe, c'est l'intervalle qui varie."],
    ]],
], simulateur="ic", lecons=[123], voir=["tcl", "tests"])

chapitre("tests", S, "Les tests et la p-value", 10,
         "Le nouveau planning a-t-il vraiment réduit les retards, ou est-ce le hasard ? Un test statistique répond à cette question avec un chiffre : la p-value.", [
    ["La logique du test", [
        ["p", "On part d'une hypothèse de départ H₀ : « le planning ne change rien ». On mesure l'écart observé, puis on se demande : si H₀ était vraie, quelle serait la probabilité d'observer un écart au moins aussi grand ? Cette probabilité, c'est la p-value."],
        ["fig", "pvalue", "La p-value est l'aire des queues : la part des résultats au moins aussi extrêmes que celui observé, si H₀ est vraie."],
        ["p", "Si la p-value est petite (en général sous 0,05), l'écart est difficile à expliquer par le hasard : on rejette H₀. Sinon, on ne peut pas conclure, ce qui ne prouve pas que H₀ est vraie."],
    ]],
    ["Le test t de deux moyennes", [
        ["f", r"t=\frac{\bar{x}_1-\bar{x}_2}{\sqrt{\frac{s_1^2}{n_1}+\frac{s_2^2}{n_2}}}", "l'écart des moyennes, rapporté à son incertitude"],
        ["code", "from scipy import stats\navant = df[df.planning == \"ancien\"][\"retard\"]\napres = df[df.planning == \"nouveau\"][\"retard\"]\nt, p = stats.ttest_ind(avant, apres, equal_var=False)   # test de Welch\nprint(t, p)"],
    ]],
    ["Les deux erreurs", [
        ["p", "Erreur de type I : conclure à un effet qui n'existe pas (on la fixe à 5 % avec le seuil 0,05). Erreur de type II : passer à côté d'un effet réel, souvent parce que l'échantillon est trop petit. La puissance d'un test est la probabilité de détecter un effet qui existe."],
        ["attention", "Faire 20 tests au seuil de 5 % donne en moyenne un « effet » par pur hasard. Avec beaucoup de tests, corriger le seuil (Bonferroni : 0,05 divisé par le nombre de tests)."],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["La p-value est la probabilité d'un résultat au moins aussi extrême si H₀ est vraie, pas la probabilité que H₀ soit vraie.",
                     "Significatif ne veut pas dire important : regarder aussi la taille de l'effet, en minutes.",
                     "Un test non significatif ne prouve pas l'absence d'effet."]],
    ]],
], simulateur="pvalue", voir=["ic"])


# ------------------------------------------------------------------ maths pour le ML
chapitre("vecteurs", M, "Vecteurs et matrices", 8,
         "Un tableau de données est une matrice ; une livraison, un vecteur. Presque tout le machine learning s'écrit avec ces deux objets.", [
    ["Vecteurs", [
        ["p", "Une livraison décrite par sa distance, son trafic et son poids est un vecteur à 3 nombres. Le produit scalaire de deux vecteurs multiplie terme à terme et additionne : c'est le calcul que fait un neurone, ou une régression."],
        ["f", r"\mathbf{w}\cdot\mathbf{x}=\sum_{j=1}^{p} w_j x_j = w_1x_1+\dots+w_px_p", "w les poids · x les variables d'une livraison"],
        ["fig", "vecteurs", "La norme d'un vecteur est sa longueur ; deux vecteurs perpendiculaires ont un produit scalaire nul."],
    ]],
    ["Matrices", [
        ["p", "La matrice X empile les n livraisons, une par ligne, et les p variables, une par colonne. Multiplier X par le vecteur des poids w donne d'un coup les n prédictions : c'est pour cela que numpy et les GPU vont si vite."],
        ["f", r"\hat{\mathbf{y}} = X\mathbf{w}, \qquad X\in\mathbb{R}^{n\times p},\ \mathbf{w}\in\mathbb{R}^{p}", "n lignes, p colonnes : les tailles doivent s'accorder"],
        ["code", "import numpy as np\nX = np.array([[120, 80], [40, 20], [200, 95]])   # 3 livraisons, 2 variables\nw = np.array([0.05, 0.1])\nprint(X @ w)          # les 3 prédictions d'un coup\nprint(X.T.shape)      # la transposée : (2, 3)"],
        ["attention", "L'erreur la plus fréquente : des tailles qui ne s'accordent pas (« shapes not aligned »). Vérifier .shape avant de multiplier."],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["Une ligne de données est un vecteur ; le tableau, une matrice.",
                     "Le produit scalaire w·x est le calcul de base d'un modèle linéaire et d'un neurone.",
                     "X @ w calcule toutes les prédictions en une fois."]],
    ]],
], lecons=[111, 504], voir=["derivees", "regression"])

chapitre("derivees", M, "Dérivées et gradient", 8,
         "Pour améliorer un modèle, il faut savoir dans quel sens bouger chaque poids. La dérivée, puis le gradient, donnent cette direction.", [
    ["La dérivée", [
        ["p", "La dérivée d'une fonction en un point est la pente de sa tangente : de combien la fonction monte quand on avance un tout petit peu. Positive, la fonction monte ; négative, elle descend ; nulle, on est en haut d'une bosse ou au fond d'un creux."],
        ["f", r"f'(x)=\lim_{h\to 0}\frac{f(x+h)-f(x)}{h}", "la pente sur un pas h de plus en plus petit"],
        ["fig", "derivee", "Au point choisi, la tangente donne la pente : ici négative, donc il faut aller vers la droite pour descendre."],
    ]],
    ["Le gradient", [
        ["p", "Avec plusieurs poids, on calcule une dérivée par poids, en gardant les autres fixes : ce sont les dérivées partielles. Rangées dans un vecteur, elles forment le gradient, qui pointe vers la montée la plus raide."],
        ["f", r"\nabla L(\mathbf{w})=\left(\frac{\partial L}{\partial w_1},\ \dots,\ \frac{\partial L}{\partial w_p}\right)", "L l'erreur du modèle · une dérivée par poids"],
        ["p", "Pour l'erreur quadratique d'une régression, $L = \\frac{1}{n}\\sum (\\mathbf{w}\\cdot\\mathbf{x}_i - y_i)^2$, le gradient vaut $\\frac{2}{n}X^\\top(X\\mathbf{w}-\\mathbf{y})$ : il se calcule en une ligne de numpy."],
        ["p", "La règle de la chaîne permet de dériver une fonction de fonction : c'est elle que la rétropropagation applique, couche après couche, dans un réseau de neurones."],
        ["f", r"(f\circ g)'(x)=f'(g(x))\,g'(x)", "dériver de l'extérieur vers l'intérieur"],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["La dérivée est une pente ; elle dit dans quel sens la fonction monte.",
                     "Le gradient rassemble les pentes de chaque poids et pointe vers la montée la plus raide.",
                     "La règle de la chaîne est le cœur de la rétropropagation."]],
    ]],
], lecons=[507, 508], voir=["descente"])

chapitre("descente", M, "La descente de gradient", 8,
         "Entraîner un modèle, c'est chercher les poids qui rendent l'erreur la plus petite. La descente de gradient y va pas à pas, en suivant la pente vers le bas.", [
    ["L'algorithme", [
        ["p", "On part de poids au hasard. À chaque pas, on calcule le gradient de l'erreur, puis on fait un petit pas dans la direction opposée, celle qui descend. On recommence jusqu'à ce que l'erreur ne baisse presque plus."],
        ["f", r"\mathbf{w}\leftarrow \mathbf{w}-\eta\,\nabla L(\mathbf{w})", "η le taux d'apprentissage : la longueur du pas"],
        ["fig", "descente", "Avec un bon taux, les pas descendent vers le fond ; trop grand, ils rebondissent d'un bord à l'autre."],
    ]],
    ["Le taux d'apprentissage", [
        ["p", "Trop petit, l'entraînement est interminable. Trop grand, les pas sautent par-dessus le minimum et l'erreur peut même exploser. On essaie souvent 0,1, 0,01 et 0,001, puis on regarde la courbe de l'erreur."],
        ["code", "w = np.zeros(X.shape[1])\neta = 0.01\nfor pas in range(500):\n    grad = 2 / len(y) * X.T @ (X @ w - y)\n    w = w - eta * grad"],
    ]],
    ["Les variantes", [
        ["p", "Le gradient sur toutes les données à chaque pas est coûteux. La descente stochastique (SGD) utilise un petit paquet d'exemples (un mini-batch) : plus bruitée, mais bien plus rapide. Momentum et Adam lissent et adaptent les pas : Adam est le choix par défaut des réseaux de neurones."],
        ["attention", "Normaliser les variables avant : si l'une va de 0 à 1 et l'autre de 0 à 10 000, la descente zigzague et avancer très lentement."],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["On avance à l'opposé du gradient, d'un pas η.",
                     "Le taux d'apprentissage est le réglage le plus important.",
                     "Mini-batch et Adam rendent l'entraînement rapide et stable."]],
    ]],
], simulateur="gradient", lecons=[507, 509, 518, 519], voir=["derivees"])

# ------------------------------------------------------------------ théorie du ML
chapitre("biais-variance", T, "Biais et variance", 8,
         "Pourquoi un modèle se trompe : soit il est trop simple pour la réalité (le biais), soit il colle trop aux hasards de ses données (la variance).", [
    ["Deux sources d'erreur", [
        ["p", "Un modèle trop simple, comme une droite pour une relation courbe, se trompe de la même façon quelles que soient les données : il a un fort biais. Un modèle trop souple, comme un arbre très profond, change beaucoup si l'on change quelques lignes : il a une forte variance."],
        ["f", r"\mathbb{E}\big[(y-\hat{f}(x))^2\big]=\text{biais}^2+\text{variance}+\sigma^2", "σ² le bruit qu'aucun modèle ne peut enlever"],
        ["fig", "biais-variance", "Quand la complexité augmente, le biais baisse et la variance monte : l'erreur totale est la plus basse entre les deux."],
    ]],
    ["Comment le voir", [
        ["p", "Erreur forte à l'entraînement et au test : biais, le modèle est trop simple. Erreur faible à l'entraînement mais forte au test : variance, le modèle apprend par cœur. On compare toujours les deux."],
        ["retenir", ["Contre le biais : un modèle plus riche, de meilleures variables.",
                     "Contre la variance : plus de données, de la régularisation, des modèles moyennés (forêt aléatoire).",
                     "Le bon modèle est celui qui se trompe le moins sur des données qu'il n'a jamais vues."]],
    ]],
], simulateur="surapprentissage", lecons=[221, 222, 224], voir=["surapprentissage", "regularisation"])

chapitre("surapprentissage", T, "Le sur-apprentissage et la validation", 9,
         "Un modèle qui connaît ses données par cœur paraît excellent, puis échoue sur les nouvelles. Pour le repérer, on le juge toujours sur des données qu'il n'a pas vues.", [
    ["Entraînement, validation, test", [
        ["p", "On coupe les données en trois. L'entraînement sert à apprendre, la validation à choisir les réglages, le test à donner la note finale, une seule fois, à la fin."],
        ["fig", "surapprentissage", "L'erreur d'entraînement baisse toujours avec la complexité ; l'erreur de test remonte quand le modèle apprend par cœur."],
    ]],
    ["La validation croisée", [
        ["p", "Avec peu de données, un seul découpage est fragile. La validation croisée en k parts entraîne k fois, chaque part servant tour à tour de validation, puis fait la moyenne des k scores."],
        ["code", "from sklearn.model_selection import cross_val_score\nscores = cross_val_score(modele, X, y, cv=5, scoring=\"neg_root_mean_squared_error\")\nprint(-scores.mean(), scores.std())"],
    ]],
    ["La fuite de données", [
        ["attention", "Si une information du test se glisse dans l'entraînement, le score devient trop beau pour être vrai. Exemples : normaliser avant de découper, garder une colonne calculée après coup (« retard constaté »), mélanger des données dans le temps. Mettre les traitements dans un Pipeline, et découper dans le temps pour les séries."],
        ["retenir", ["Ne regarde le test qu'une fois, à la fin.",
                     "La validation croisée donne un score plus fiable et son incertitude.",
                     "Un score parfait est d'abord un signe de fuite."]],
    ]],
], simulateur="surapprentissage", lecons=[211, 217, 218, 520], voir=["biais-variance", "regularisation"])

chapitre("regularisation", T, "La régularisation", 7,
         "Freiner un modèle trop souple en punissant les grands coefficients : il colle moins aux hasards des données, et se trompe moins sur les nouvelles.", [
    ["Ridge et Lasso", [
        ["p", "On ajoute à l'erreur une pénalité sur la taille des coefficients. Ridge (L2) pénalise leurs carrés : tous rétrécissent. Lasso (L1) pénalise leurs valeurs absolues : certains tombent exactement à zéro, ce qui choisit les variables."],
        ["f", r"L_{\text{Ridge}}=\sum_i (y_i-\hat{y}_i)^2+\lambda\sum_j w_j^2 \qquad L_{\text{Lasso}}=\sum_i (y_i-\hat{y}_i)^2+\lambda\sum_j |w_j|", "λ la force de la pénalité"],
        ["p", "λ = 0 redonne la régression habituelle ; un λ trop grand écrase tous les coefficients et le modèle devient trop simple. On choisit λ par validation croisée."],
        ["code", "from sklearn.linear_model import RidgeCV, LassoCV\nridge = RidgeCV(alphas=[0.1, 1, 10]).fit(X_train, y_train)\nlasso = LassoCV(cv=5).fit(X_train, y_train)\nprint(lasso.coef_)   # des zéros : les variables écartées"],
    ]],
    ["Dans les réseaux de neurones", [
        ["p", "Même idée : la pénalité L2 sur les poids (weight decay), le Dropout qui éteint des neurones au hasard pendant l'entraînement, et l'arrêt précoce qui stoppe quand l'erreur de validation remonte."],
        ["retenir", ["La régularisation échange un peu de biais contre beaucoup moins de variance.",
                     "Lasso met des coefficients à zéro ; Ridge les rétrécit tous.",
                     "Normaliser les variables avant de régulariser, sinon la pénalité est injuste."]],
    ]],
], lecons=[521, 522], voir=["biais-variance", "surapprentissage"])

chapitre("metriques", T, "Choisir sa métrique", 9,
         "Un modèle « juste à 95 % » peut être inutile. La bonne métrique dépend du problème et du coût de chaque erreur.", [
    ["Pour prédire un nombre", [
        ["f", r"\text{RMSE}=\sqrt{\tfrac{1}{n}\textstyle\sum(y_i-\hat{y}_i)^2}\qquad \text{MAE}=\tfrac{1}{n}\textstyle\sum|y_i-\hat{y}_i|", "en minutes, comme le retard"],
        ["p", "Le RMSE punit fort les grosses erreurs ; le MAE les traite toutes pareil et se lit comme « l'erreur moyenne ». Le R² dit la part de variance expliquée, sans unité."],
    ]],
    ["Pour classer", [
        ["p", "Sur 1 000 livraisons, 20 ont une avarie. Un modèle qui répond toujours « pas d'avarie » est juste à 98 %, et ne sert à rien. On regarde la matrice de confusion, puis précision et rappel."],
        ["f", r"\text{précision}=\frac{VP}{VP+FP}\qquad \text{rappel}=\frac{VP}{VP+FN}\qquad F_1=\frac{2\,\text{P}\,\text{R}}{\text{P}+\text{R}}", "VP vrais positifs · FP fausses alertes · FN avaries manquées"],
        ["fig", "roc", "La courbe ROC montre tous les seuils : plus elle monte vite vers le coin en haut à gauche, meilleur est le modèle. L'AUC est l'aire sous la courbe."],
        ["p", "Le seuil de décision (0,5 par défaut) se règle selon le coût : rater une avarie coûte-t-il plus cher qu'une fausse alerte ? Alors baisse le seuil pour gagner du rappel."],
    ]],
    ["Ce qu'il faut retenir", [
        ["retenir", ["L'exactitude trompe dès que les classes sont déséquilibrées.",
                     "Précision : quand je dis « avarie », ai-je raison ? Rappel : combien d'avaries ai-je trouvées ?",
                     "Choisir la métrique avant d'entraîner, d'après le coût des erreurs."]],
    ]],
], simulateur="seuil", lecons=[219, 215, 220, 524], voir=["surapprentissage"])

if __name__ == "__main__":
    ids = [c["id"] for c in C]
    assert len(ids) == len(set(ids))
    types = {"p", "f", "fig", "retenir", "code", "attention", "reglages", "choisir", "questions"}
    for c in C:
        for v in c["voir"]:
            assert v in ids, (c["id"], v)
        for s in c["sections"]:
            for b in s[1]:
                assert b[0] in types, (c["id"], b[0])
    sortie = ICI / "static" / "contenus" / "cours.json"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(C, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(C), "chapitres écrits dans", sortie.relative_to(ICI))
