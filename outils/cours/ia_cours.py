"""Les cours « IA générative » : Transformers, embeddings, RAG, agents, évaluation, fine-tuning, production.
Même plan que les chapitres sur les modèles (voir modeles.py)."""

IA = "IA générative"


def ajouter(chapitre):
    chapitre("transformers", IA, "Les Transformers et les LLM", 12,
             "Un grand modèle de langage (LLM) est un Transformer entraîné à prédire le token suivant sur une énorme quantité de texte. Tout ce qu'il sait faire (résumer, traduire, coder) vient de cette seule tâche.", [
        ["L'idée", [
            ["p", "Le texte est découpé en tokens, des morceaux de mots. Chaque token devient un vecteur (son embedding). Des dizaines de couches d'attention mélangent ces vecteurs pour que chaque token tienne compte de tous ceux qui le précèdent. À la fin, le modèle donne un score à chaque token possible pour la suite, en choisit un, l'ajoute au texte, et recommence."],
            ["fig", "tokens", "Une phrase découpée en tokens par le tokeniseur de l'appli : les mots fréquents tiennent en un token, les mots rares en plusieurs morceaux."],
        ]],
        ["La formule : l'attention", [
            ["f", r"\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d}}\right)V", "Q les requêtes · K les clés · V les valeurs · d la taille des vecteurs"],
            ["p", "Chaque token pose une question (sa requête), chaque token offre une clé. Le produit $QK^\\top$ mesure qui doit regarder qui ; la softmax transforme chaque ligne en poids dont la somme vaut 1 ; et chaque token reçoit le mélange des valeurs, pondéré par ces poids. La division par $\\sqrt{d}$ évite des scores trop grands."],
            ["fig", "attention", "Les poids d'attention de la leçon 603 : la ligne de « abîmé » met 0,76 sur « colis ». C'est ainsi que le modèle relie un adjectif à son nom."],
            ["p", "Un vrai modèle a plusieurs têtes d'attention par couche (chacune apprend un type de relation), ajoute la position de chaque token, et empile des dizaines de couches. Un masque empêche chaque token de regarder ceux qui viennent après lui."],
        ]],
        ["Comment il apprend", [
            ["retenir", ["Le pré-entraînement : prédire le token suivant sur des milliers de milliards de tokens. Le modèle apprend la langue, des faits, du raisonnement.",
                         "L'ajustement aux instructions : on l'entraîne sur des paires « demande → bonne réponse ». Il apprend à suivre des consignes.",
                         "L'alignement par les préférences humaines (RLHF ou méthodes proches) : on lui apprend à préférer les réponses utiles, honnêtes et sans danger."]],
            ["p", "La perte du pré-entraînement est l'entropie croisée sur le token suivant : $L = -\\log p(\\text{token réel})$, en moyenne sur tout le texte. C'est la même que pour une classification, avec une classe par token du vocabulaire."],
            ["attention", "Un LLM produit le texte le plus plausible, pas le plus vrai. Sur un sujet qu'il ne connaît pas (tes procédures internes, l'actualité récente), il invente une réponse qui en a l'air : c'est une hallucination."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["temperature", "l'audace du choix du token suivant", "0 à 0,3 pour extraire ou coder ; 0,7 à 1 pour rédiger ou proposer des idées"],
                ["top_p", "ne tire que parmi les tokens qui font p % de la probabilité", "0,9 à 1 ; ne règle pas temperature et top_p en même temps"],
                ["max_tokens", "la longueur maximale de la réponse", "limite le coût et le temps d'attente"],
                ["Fenêtre de contexte", "le nombre maximal de tokens (prompt + réponse)", "de quelques milliers à plus d'un million selon les modèles ; au-delà, il faut résumer ou chercher (RAG)"],
                ["Prompt système", "le rôle et les règles permanentes", "le ton, la forme, ce qu'il doit refuser, quand dire « je ne sais pas »"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Fait des centaines de tâches de langage sans entraînement spécifique.", "Comprend des consignes en langage naturel.", "Écrit du code, du texte, du JSON structuré."],
                        ["Hallucine sur ce qu'il ne connaît pas.", "Coûte à chaque appel, et peut être lent.", "Ses réponses varient ; il faut les évaluer."],
                        "Pour les tâches de langage (extraire, résumer, classer du texte, répondre, coder). Pour prédire un nombre à partir d'un tableau, un modèle classique reste meilleur et bien moins cher."],
        ]],
        ["Le code", [
            ["code", "from anthropic import Anthropic           # pip install anthropic ; la clé dans ANTHROPIC_API_KEY\nclient = Anthropic()\nmessage = client.messages.create(\n    model=\"le-nom-du-modele\", max_tokens=300, temperature=0,\n    system=\"Tu réponds en français, en trois phrases au plus.\",\n    messages=[{\"role\": \"user\", \"content\": \"Explique l'attention en une phrase.\"}],\n)\nprint(message.content[0].text, message.usage.input_tokens, message.usage.output_tokens)"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Qu'est-ce qu'un token ?", "Un morceau de texte, souvent un bout de mot, produit par le tokeniseur (BPE ou équivalent). Le modèle ne voit que des numéros de tokens ; le prix et la fenêtre de contexte se comptent en tokens."],
                ["Expliquez l'attention.", "Chaque token calcule une requête, une clé et une valeur. Les poids softmax(QKᵀ/√d) disent combien chaque token regarde les autres, et sa nouvelle représentation est le mélange des valeurs pondéré par ces poids."],
                ["Pourquoi diviser par √d ?", "Avec de grands vecteurs, les produits scalaires deviennent grands et la softmax devient presque un « tout ou rien », ce qui rend les gradients minuscules. Diviser par √d garde des scores d'ordre raisonnable."],
                ["Pourquoi les Transformers ont-ils remplacé les RNN ?", "L'attention relie directement deux tokens éloignés, et tous les tokens se calculent en parallèle pendant l'entraînement. Un RNN avance token par token et oublie les débuts de longues séquences."],
                ["Que fait la température ?", "Elle divise les scores avant la softmax : basse, le modèle choisit presque toujours le token le plus probable ; haute, les probabilités s'aplatissent et les réponses deviennent plus variées."],
                ["Qu'est-ce qu'une hallucination, et comment la limiter ?", "Une réponse fausse dite avec assurance. On la limite avec le RAG (donner les documents), une consigne qui autorise « je ne sais pas », des sorties vérifiables (citations, JSON validé) et un jeu de test."],
            ]],
        ]],
    ], simulateur="attention", lecons=[601, 603, 604], voir=["embeddings", "reseau", "lois"])

    chapitre("embeddings", IA, "Les embeddings et la recherche sémantique", 10,
             "Un embedding transforme un texte en vecteur de nombres, de façon que des textes de sens proche aient des vecteurs proches. C'est ce qui permet de chercher par le sens, et pas seulement par les mots.", [
        ["L'idée", [
            ["p", "Un modèle d'embeddings lit un texte (un mot, une phrase, un paragraphe) et renvoie un vecteur de quelques centaines à quelques milliers de nombres. « Mon carton est cassé » et « colis abîmé » n'ont aucun mot en commun, mais leurs vecteurs pointent dans la même direction. On range les vecteurs de tous ses documents, puis on cherche ceux qui sont les plus proches de la question."],
            ["fig", "embeddings-carte", "Les embeddings de démonstration de l'appli, projetés en 2 dimensions par une ACP : les mots du même domaine se regroupent."],
        ]],
        ["La formule", [
            ["f", r"\cos(u, v) = \frac{u \cdot v}{\lVert u\rVert\,\lVert v\rVert}", "1 : même direction · 0 : aucun rapport · −1 : sens opposés"],
            ["p", "Si les vecteurs sont normalisés (longueur 1), la similarité cosinus est un simple produit scalaire : c'est ce que font la plupart des bases vectorielles."],
        ]],
        ["Comment on les obtient", [
            ["p", "Les modèles d'embeddings sont entraînés par apprentissage contrastif : on leur montre des paires de textes qui vont ensemble (une question et sa réponse, deux phrases qui se paraphrasent) et des paires qui ne vont pas ensemble. Ils apprennent à rapprocher les premières et à éloigner les secondes."],
            ["p", "Pour chercher vite parmi des millions de vecteurs, les bases vectorielles (pgvector, FAISS, Chroma, Qdrant…) utilisent des index approximatifs comme HNSW : ils trouvent presque toujours les plus proches voisins, beaucoup plus vite qu'une comparaison avec chaque vecteur."],
            ["attention", "Les vecteurs de deux modèles d'embeddings différents ne se comparent pas. Si tu changes de modèle, il faut recalculer les vecteurs de tous les documents."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["Le modèle d'embeddings", "multilingue ou non, petit ou grand", "pour du français, un modèle multilingue ; compare-en deux sur ton propre jeu de questions"],
                ["La dimension", "la taille des vecteurs", "plus grand = souvent un peu meilleur, mais plus de mémoire et de calcul"],
                ["La normalisation", "met chaque vecteur à longueur 1", "permet d'utiliser le produit scalaire comme similarité"],
                ["La recherche hybride", "combine mots-clés (BM25) et embeddings", "rattrape les noms propres et les codes que les embeddings ratent"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Retrouve des textes écrits avec d'autres mots.", "Marche dans plusieurs langues.", "Rapide une fois les vecteurs calculés."],
                        ["Rate parfois les noms propres, les numéros, les codes.", "Une similarité élevée ne garantit pas que le passage répond à la question.", "Il faut tout recalculer si on change de modèle."],
                        "Pour la recherche de documents, le RAG, le regroupement de textes, la détection de doublons, la recommandation."],
        ]],
        ["Le code", [
            ["code", "from sentence_transformers import SentenceTransformer   # pip install sentence-transformers\nmodele = SentenceTransformer(\"paraphrase-multilingual-MiniLM-L12-v2\")\ndocs = [\"Le colis est arrivé abîmé.\", \"Le dépôt ouvre à 5 h.\"]\nv_docs = modele.encode(docs, normalize_embeddings=True)\nv_q = modele.encode(\"Mon carton est cassé\", normalize_embeddings=True)\nprint(v_docs @ v_q)          # similarités cosinus : la première est la plus grande"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Qu'est-ce qu'un embedding ?", "Une représentation d'un objet (mot, phrase, image) par un vecteur, apprise de façon que des objets proches par le sens aient des vecteurs proches."],
                ["Pourquoi la similarité cosinus plutôt que la distance euclidienne ?", "Elle compare des directions et ignore la longueur des vecteurs, qui dépend souvent de la longueur du texte. Avec des vecteurs normalisés, les deux classent les documents de la même façon."],
                ["Qu'est-ce que HNSW ?", "Un index de recherche approximative des plus proches voisins, en graphe à plusieurs niveaux. Il trouve les voisins en temps quasi logarithmique, au prix d'un petit risque d'en rater un."],
                ["Quand la recherche par mots-clés bat-elle les embeddings ?", "Pour des identifiants exacts (numéro de commande, référence produit, nom rare) : les embeddings les « lissent ». D'où la recherche hybride."],
                ["Comment choisir un modèle d'embeddings ?", "Sur un jeu de questions de son propre domaine, en mesurant le rappel@k (la bonne réponse est-elle dans les k premiers résultats ?), et en tenant compte de la taille, du coût et des langues."],
            ]],
        ]],
    ], lecons=[602, 607], voir=["transformers", "rag", "vecteurs", "acp"])

    chapitre("rag", IA, "Le RAG (génération augmentée par recherche)", 12,
             "Le RAG fait répondre un modèle à partir de tes propres documents : on cherche les passages utiles, on les met dans le prompt, et on demande une réponse appuyée sur eux, avec ses sources.", [
        ["L'idée", [
            ["p", "Un LLM ne connaît ni tes procédures, ni tes contrats, ni les nouvelles de ce matin. Plutôt que de le réentraîner, on lui donne les bons passages au moment de la question. Il y a deux temps : l'indexation (une fois) et la réponse (à chaque question)."],
            ["fig", "rag-schema", "En haut, l'indexation : découper, calculer les vecteurs, ranger. En bas, la réponse : chercher les k passages, construire le prompt, générer une réponse citée."],
        ]],
        ["La formule : le prompt", [
            ["code", "Réponds uniquement avec le contexte. Si la réponse n'y est pas, réponds « Je ne sais pas ».\nCite le numéro du passage utilisé.\nContexte :\n[1] Le dépôt de Tagnon est ouvert du lundi au samedi de 5 h à 22 h.\n[2] Le dépôt de Reims est ouvert du lundi au vendredi de 6 h à 20 h…\nQuestion : À quelle heure ouvre le dépôt de Tagnon ?"],
            ["p", "Trois éléments comptent : la consigne de s'en tenir au contexte, une porte de sortie honnête (« je ne sais pas »), et des passages numérotés pour que la réponse soit vérifiable."],
        ]],
        ["Comment ça marche, étape par étape", [
            ["retenir", ["Découper les documents en morceaux (souvent 200 à 800 tokens), sans couper les phrases, avec un peu de chevauchement.",
                         "Calculer l'embedding de chaque morceau et le ranger dans une base vectorielle, avec sa source.",
                         "À chaque question : calculer son embedding, retrouver les k morceaux les plus proches (souvent 3 à 8).",
                         "Optionnel : les reclasser avec un modèle plus précis (re-ranking), ou combiner avec une recherche par mots-clés.",
                         "Construire le prompt et générer la réponse, avec les citations."]],
            ["attention", "Si la recherche rate le bon passage, le meilleur modèle du monde ne pourra pas répondre. La plupart des échecs d'un RAG viennent de la recherche, pas de la génération : évalue-les séparément."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["Taille des morceaux", "le nombre de mots ou de tokens par morceau", "petits = précis mais une idée peut être coupée ; grands = plus de contexte mais plus de bruit"],
                ["Chevauchement", "les mots répétés d'un morceau à l'autre", "10 à 20 % de la taille"],
                ["k", "le nombre de passages donnés au modèle", "3 à 8 ; plus = plus de chances d'avoir la réponse, mais plus de tokens et de bruit"],
                ["Re-ranking", "un second modèle qui reclasse les passages trouvés", "améliore souvent la précision des premiers résultats"],
                ["Recherche hybride", "embeddings + mots-clés (BM25)", "pour les noms propres, références, numéros"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Répond avec des informations à jour et internes, sans réentraîner.", "Réponses vérifiables grâce aux sources.", "On met à jour la base, pas le modèle."],
                        ["Dépend entièrement de la qualité de la recherche.", "Ajoute des tokens, donc du coût, à chaque question.", "Les documents mal écrits ou contradictoires donnent de mauvaises réponses."],
                        "Pour un assistant sur une base documentaire (procédures, support client, juridique, documentation technique). C'est le projet d'IA le plus demandé en entreprise."],
        ]],
        ["Comment l'évaluer", [
            ["p", "On mesure deux choses. La recherche : le rappel@k, la part des questions dont le bon passage est dans les k premiers résultats. La génération : l'exactitude (la réponse contient-elle la bonne information ?) et la fidélité (n'affirme-t-elle rien qui ne soit dans le contexte ?)."],
            ["f", r"\text{rappel@}k = \frac{\#\{\text{questions dont le bon passage est dans les } k \text{ premiers}\}}{\#\{\text{questions}\}}", "à mesurer sur un jeu de questions dont on connaît le bon passage"],
        ]],
        ["Le code", [
            ["code", "import ia                                 # la bibliothèque de l'appli ; en vrai : un modèle d'embeddings et une base vectorielle\nllm, base = ia.LLM(), ia.BaseVectorielle()\nfor nom, texte in ia.lire_procedures().items():\n    base.ajouter(ia.decouper(texte, taille=30), nom)\nquestion = \"À quelle heure ouvre le dépôt de Tagnon ?\"\ncontexte = \"\\n\".join(f\"[{i + 1}] {p['texte']}\" for i, p in enumerate(base.chercher(question, k=3)))\nprint(llm.repondre(f\"Réponds avec le contexte, sinon « Je ne sais pas ». Cite ta source.\\nContexte :\\n{contexte}\\nQuestion : {question}\").texte)"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["RAG ou fine-tuning ?", "Le RAG pour apporter des connaissances (documents internes, informations qui changent) ; le fine-tuning pour changer un comportement (un format, un ton, une tâche très spécifique). On commence presque toujours par un bon prompt, puis le RAG."],
                ["Comment choisir la taille des morceaux ?", "En testant sur un jeu de questions : on mesure le rappel@k et l'exactitude pour plusieurs tailles. Des morceaux alignés sur la structure (paragraphes, sections) marchent souvent mieux qu'un découpage aveugle."],
                ["Mon RAG répond mal : par où commencer ?", "Regarder si le bon passage est parmi ceux retrouvés. Si non, c'est la recherche (découpage, modèle d'embeddings, k, recherche hybride). Si oui, c'est le prompt ou le modèle."],
                ["Comment éviter les hallucinations dans un RAG ?", "Consigne de s'en tenir au contexte, « je ne sais pas » autorisé, citations obligatoires, et vérification automatique que les citations existent et soutiennent la réponse."],
                ["Qu'est-ce que le re-ranking ?", "Un second modèle, plus précis mais plus lent (souvent un cross-encoder), qui note chaque paire question-passage parmi les premiers résultats et les remet dans le bon ordre."],
            ]],
        ]],
    ], simulateur="recherche", lecons=[607, 608, 609], voir=["embeddings", "evaluation-llm", "agents"])

    chapitre("agents", IA, "Les agents et les outils", 11,
             "Un agent est un modèle qu'on laisse agir en boucle : il choisit un outil, ton programme l'exécute, le modèle lit le résultat et décide de la suite, jusqu'à pouvoir répondre.", [
        ["L'idée", [
            ["p", "Un modèle seul ne peut ni consulter ta base de données, ni envoyer un mail, ni lancer un calcul. On lui décrit des outils : des fonctions avec un nom, une description et des paramètres. Quand il en a besoin, il demande à en appeler un, avec des arguments. Il ne l'exécute jamais lui-même : c'est ton code qui décide et qui exécute."],
            ["fig", "agent-boucle", "La boucle d'un agent : le modèle demande un outil, le programme l'exécute et renvoie le résultat, jusqu'à la réponse finale. Le garde-fou limite le nombre de tours."],
        ]],
        ["La boucle", [
            ["code", "messages = [{\"role\": \"user\", \"content\": question}]\nfor tour in range(5):                               # garde-fou : 5 tours au plus\n    reponse = llm.repondre(messages=messages, outils=outils)\n    if reponse.outil is None:                       # plus d'outil demandé : c'est la réponse finale\n        break\n    resultat = executer(reponse.outil)              # TON code exécute, après vérification\n    messages += [{\"role\": \"assistant\", \"outil\": reponse.outil}, {\"role\": \"outil\", \"content\": str(resultat)}]"],
            ["p", "Le résultat de chaque outil, même une erreur, retourne dans l'historique : c'est en lisant l'erreur que l'agent corrige sa requête. Ce schéma « réfléchir, agir, observer » s'appelle souvent ReAct."],
        ]],
        ["Comment bien le construire", [
            ["retenir", ["Des outils peu nombreux, avec des descriptions claires et différentes : le modèle choisit d'après elles.",
                         "Des paramètres typés, vérifiés avant l'exécution.",
                         "Le moins de droits possible : lecture seule quand c'est suffisant, jamais de suppression sans validation humaine.",
                         "Un nombre de tours maximal, et un budget en tokens ou en euros.",
                         "Un journal de chaque tour (outil, arguments, résultat, coût) pour comprendre et déboguer."]],
            ["p", "Des protocoles comme MCP (Model Context Protocol) standardisent la façon de brancher des outils et des sources de données sur un modèle : un même outil sert alors à plusieurs applications."],
            ["attention", "Un agent qui lit des contenus extérieurs (mails, pages web, documents) peut être détourné par une injection de prompt. Plus ses outils sont puissants, plus le risque est grand : limite ses droits et demande une confirmation humaine avant toute action irréversible."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["Nombre de tours maximal", "le garde-fou contre les boucles", "5 à 10 pour une tâche simple"],
                ["Descriptions des outils", "ce que le modèle lit pour choisir", "une phrase claire : ce que fait l'outil, quand l'utiliser, ce qu'il renvoie"],
                ["Droits des outils", "ce que l'agent peut faire", "lecture seule par défaut ; validation humaine pour écrire, payer, envoyer, supprimer"],
                ["Mémoire", "ce que l'agent garde entre deux conversations", "souvent un résumé, ou une base de notes ; attention aux données personnelles"],
                ["temperature", "la stabilité des choix", "basse (0 à 0,3) pour des agents qui appellent des outils"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Répond avec des données réelles et à jour.", "Enchaîne plusieurs étapes et se corrige.", "Automatise des tâches entières."],
                        ["Plusieurs appels au modèle par question : plus cher et plus lent.", "Peut tourner en rond ou choisir le mauvais outil.", "Surface d'attaque plus grande (injection de prompt)."],
                        "Quand la réponse demande des données externes ou plusieurs étapes. Si un simple prompt, ou un RAG, suffit, c'est plus fiable et moins cher."],
        ]],
        ["Le code", [
            ["code", "import ia\n@ia.outil\ndef statut_livraison(numero: int):\n    \"\"\"Donne le statut d'une livraison à partir de son numéro.\"\"\"\n    return {104: \"en route\"}.get(numero, \"inconnue\")\nr = ia.LLM().repondre(messages=[{\"role\": \"user\", \"content\": \"Où en est la livraison 104 ?\"}], outils=[statut_livraison])\nprint(r.outil, statut_livraison(**r.outil[\"arguments\"]))"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Qu'est-ce que le function calling ?", "La capacité d'un modèle à répondre, au lieu d'un texte, par une demande structurée d'appel d'outil (nom et arguments en JSON), d'après les descriptions qu'on lui a données. Le programme exécute l'appel et renvoie le résultat."],
                ["Comment empêcher un agent de tourner en rond ?", "Un nombre de tours maximal, un budget, la détection d'appels répétés à l'identique, et une réponse honnête quand la limite est atteinte."],
                ["Quels risques de sécurité ?", "L'injection de prompt via les contenus lus, l'usage abusif d'outils puissants, la fuite de données. On applique le moindre privilège, la validation humaine des actions sensibles et la journalisation."],
                ["Agent ou workflow fixe ?", "Si les étapes sont toujours les mêmes, un workflow codé (chercher, puis résumer, puis envoyer) est plus fiable et moins cher. L'agent se justifie quand les étapes dépendent de la situation."],
                ["Comment évaluer un agent ?", "Sur un jeu de tâches : taux de réussite, nombre de tours, coût, et respect des règles (n'a-t-il jamais appelé un outil interdit ?). On rejoue les mêmes tâches à chaque changement."],
            ]],
        ]],
    ], simulateur="agent", lecons=[610, 611, 612], voir=["rag", "evaluation-llm", "production-llm"])

    chapitre("evaluation-llm", IA, "Évaluer un assistant à base de LLM", 10,
             "Un assistant qui « a l'air de marcher » sur trois exemples ne prouve rien. On mesure sur un jeu de test, à chaque changement, la qualité, le coût et le temps de réponse.", [
        ["L'idée", [
            ["p", "On écrit une liste de questions dont on connaît la bonne réponse (ou l'information qu'elle doit contenir), y compris des questions pièges et des questions sans réponse. À chaque modification (prompt, modèle, découpage, k), on refait passer tout le jeu et on compare les chiffres."],
            ["fig", "evaluation", "Les deux versions de la leçon 614 sur le même jeu de test : la version qui peut dire « je ne sais pas » passe de 7 à 8 bonnes réponses sur 8."],
        ]],
        ["La formule : l'exactitude et son incertitude", [
            ["f", r"\hat{p} = \frac{\text{bonnes réponses}}{n} \qquad \hat{p} \pm 1{,}96\sqrt{\frac{\hat{p}(1-\hat{p})}{n}}", "l'intervalle de confiance à 95 % d'une proportion"],
            ["p", "Avec 8 questions et 7 bonnes réponses, $\\hat p = 0{,}875$, mais l'intervalle va d'environ 0,65 à 1 : on ne peut pas distinguer sérieusement deux versions. Avec 200 questions, l'intervalle se resserre à ± 5 points. Ton bagage de statisticien est un vrai atout ici."],
        ]],
        ["Comment noter les réponses", [
            ["retenir", ["Vérification exacte quand c'est possible : un chiffre, un champ JSON, une classe, un « je ne sais pas » attendu.",
                         "Contient l'information : la réponse contient-elle « 15 minutes » ? Simple et robuste.",
                         "Un modèle juge : un second LLM note la réponse selon une grille précise. Pratique pour des réponses libres, mais lui aussi doit être vérifié sur un échantillon noté à la main.",
                         "La fidélité : chaque affirmation est-elle appuyée par le contexte donné ? C'est la mesure anti-hallucination d'un RAG."]],
            ["attention", "Ne règle pas ton prompt en regardant le jeu de test lui-même, question par question : tu finirais par l'apprendre par cœur, comme un modèle qui sur-apprend. Garde une partie des questions de côté pour la vérification finale."],
        ]],
        ["Ce qu'on mesure aussi", [
            ["reglages", [
                ["Exactitude", "la part de bonnes réponses", "par catégorie de questions, pour voir où ça coince"],
                ["Taux de « je ne sais pas »", "les refus honnêtes", "à séparer des erreurs : une erreur avouée vaut mieux qu'une invention"],
                ["Coût par question", "les tokens d'entrée et de sortie × le prix", "à multiplier par le volume attendu"],
                ["Temps de réponse", "la médiane et le 95e centile", "le 95e centile dit ce que vivent les utilisateurs les moins chanceux"],
                ["Sécurité", "les injections, les fuites, les refus", "un jeu de questions malveillantes, rejoué à chaque version"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Des décisions prises avec des chiffres.", "Repère tout de suite une régression.", "Permet de comparer des modèles et des coûts."],
                        ["Un bon jeu de test demande du travail humain.", "Un modèle juge a ses propres biais.", "Un petit jeu de test donne des résultats très incertains."],
                        "Toujours. Le jeu de test se construit dès le premier jour, avant même d'écrire le premier prompt."],
        ]],
        ["Le code", [
            ["code", "import json, ia\nllm = ia.LLM()\njeu = json.load(open(\"donnees/ia/jeu_test.json\", encoding=\"utf-8\"))\njustes = sum(cas[\"attendu\"] in llm.repondre(cas[\"question\"]).texte for cas in jeu)\np = justes / len(jeu)\nmarge = 1.96 * (p * (1 - p) / len(jeu)) ** 0.5\nprint(f\"exactitude {p:.0%} ± {marge:.0%}\")"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Comment évaluer un chatbot ?", "Un jeu de test représentatif (questions réelles, pièges, questions sans réponse), des métriques adaptées (exactitude, fidélité, refus), le coût et la latence, et un échantillon relu par des humains pour valider le juge automatique."],
                ["Qu'est-ce qu'un LLM juge (LLM-as-a-judge) ?", "Un modèle qui note les réponses d'un autre selon une grille. Il faut contrôler son accord avec des notes humaines, et se méfier de ses biais (il préfère souvent les réponses longues, ou les siennes)."],
                ["Comment savoir si une nouvelle version est vraiment meilleure ?", "La faire passer sur le même jeu de test, assez grand, et regarder l'écart avec son incertitude. Pour des paires de réponses aux mêmes questions, un test apparié (par exemple McNemar) est adapté."],
                ["Qu'est-ce que la fidélité (faithfulness) ?", "Le fait que chaque affirmation de la réponse soit soutenue par le contexte fourni. Une réponse peut être juste mais infidèle (le modèle a deviné), ou fidèle mais incomplète."],
                ["Pourquoi suivre le 95e centile du temps de réponse ?", "La moyenne cache les cas lents. Le 95e centile dit le temps sous lequel 95 % des utilisateurs sont servis : c'est lui qui fait l'expérience vécue."],
            ]],
        ]],
    ], lecons=[613, 614, 609], voir=["ic", "tests", "rag", "surapprentissage"])

    chapitre("fine-tuning", IA, "Le fine-tuning et LoRA", 10,
             "Réentraîner un modèle existant sur ses propres exemples, pour lui apprendre un format, un ton ou une tâche précise. LoRA le fait en n'entraînant qu'une toute petite partie des poids.", [
        ["L'idée", [
            ["p", "Le modèle a déjà tout appris de la langue. Le fine-tuning continue son entraînement sur quelques centaines ou milliers d'exemples « entrée → sortie voulue ». Plutôt que de modifier ses milliards de poids, LoRA gèle le modèle et ajoute à certaines couches deux petites matrices, les seules à être entraînées."],
            ["fig", "lora", "LoRA : la matrice de poids W reste gelée ; on apprend seulement B et A, deux matrices fines dont le produit corrige W."],
        ]],
        ["La formule", [
            ["f", r"W' = W + \frac{\alpha}{r}\,B A \qquad W \in \mathbb{R}^{d \times k},\ B \in \mathbb{R}^{d \times r},\ A \in \mathbb{R}^{r \times k},\ r \ll d", "W les poids gelés · B et A les matrices apprises · r le rang · α un facteur d'échelle"],
            ["p", "Pour une matrice de 4 096 × 4 096 (16,8 millions de poids) et un rang $r = 8$, LoRA entraîne $8 \\times (4096 + 4096) = 65\\,536$ poids : 0,4 %. On peut garder un seul modèle de base et plusieurs petits adaptateurs, un par tâche."],
        ]],
        ["Quand le faire, et quand ne pas le faire", [
            ["retenir", ["D'abord un bon prompt, avec quelques exemples : c'est gratuit et immédiat.",
                         "Pour apporter des connaissances (documents, faits qui changent) : le RAG, pas le fine-tuning.",
                         "Le fine-tuning sert à changer un comportement : un format de sortie strict, un style, une classification très spécifique, ou rendre un petit modèle aussi bon qu'un grand sur une seule tâche (moins cher et plus rapide).",
                         "Il faut des exemples de qualité : quelques centaines de bons exemples valent mieux que des milliers de médiocres."]],
            ["attention", "Un modèle ajusté peut perdre une partie de ses capacités générales (l'oubli catastrophique) et apprendre par cœur ses exemples. Évalue-le sur un jeu de test séparé, et compare-le toujours au modèle de base avec un bon prompt."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["r (le rang)", "la capacité de l'adaptateur", "4 à 16 suffisent souvent ; plus grand = plus de poids à entraîner"],
                ["lora_alpha", "l'échelle de la correction", "souvent 2 × r"],
                ["target_modules", "les couches qui reçoivent un adaptateur", "souvent les projections de l'attention (q_proj, v_proj…)"],
                ["learning_rate", "la taille des pas", "1e-4 à 2e-4 pour LoRA ; plus petit pour un fine-tuning complet"],
                ["epochs", "le nombre de passages sur les exemples", "1 à 3 ; au-delà, risque d'apprendre par cœur"],
                ["QLoRA", "le modèle de base chargé en 4 bits", "permet d'ajuster un modèle de plusieurs milliards de poids sur une seule carte graphique"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Format et style très réguliers.", "Un petit modèle ajusté peut remplacer un grand, pour moins cher.", "Prompts plus courts, donc moins de tokens."],
                        ["Il faut des exemples de qualité, et du calcul (une carte graphique).", "Ne met pas à jour les connaissances : pour ça, le RAG.", "Risque d'oubli et de sur-apprentissage."],
                        "Quand un bon prompt et le RAG ne suffisent pas, sur une tâche précise et répétée, avec assez d'exemples."],
        ]],
        ["Le code", [
            ["code", "from transformers import AutoModelForCausalLM              # pip install transformers peft\nfrom peft import LoraConfig, get_peft_model\nmodele = AutoModelForCausalLM.from_pretrained(\"un-petit-modele-ouvert\")\nconfig = LoraConfig(r=8, lora_alpha=16, target_modules=[\"q_proj\", \"v_proj\"], lora_dropout=0.05, task_type=\"CAUSAL_LM\")\nmodele = get_peft_model(modele, config)\nmodele.print_trainable_parameters()      # une toute petite part des poids est entraînable"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Prompt, RAG ou fine-tuning ?", "Prompt d'abord. RAG pour les connaissances qui changent ou qui sont internes. Fine-tuning pour un comportement précis et répété, quand on a assez de bons exemples. Souvent, on combine RAG et petit modèle ajusté."],
                ["Comment marche LoRA ?", "On gèle les poids W et on apprend une correction de rang faible BA, avec B de taille d × r et A de taille r × k. Seuls A et B sont entraînés ; à la fin, on peut fusionner BA dans W."],
                ["Qu'est-ce que QLoRA ?", "LoRA appliqué à un modèle de base quantifié en 4 bits : la mémoire nécessaire est divisée par quatre environ, ce qui permet d'ajuster de gros modèles sur une seule carte graphique."],
                ["Qu'est-ce que l'oubli catastrophique ?", "Un modèle ajusté sur une tâche étroite perd une partie de ses capacités générales. LoRA le limite, car les poids d'origine restent intacts."],
                ["Combien d'exemples faut-il ?", "Cela dépend de la tâche : quelques centaines d'exemples très soignés suffisent souvent pour un format ou un style. On mesure sur un jeu de test séparé, en augmentant progressivement."],
            ]],
        ]],
    ], voir=["transformers", "reseau", "surapprentissage", "regularisation"])

    chapitre("production-llm", IA, "Mettre un assistant LLM en production", 10,
             "Passer d'un prototype qui marche sur ton ordinateur à un service fiable : maîtriser le coût et le temps de réponse, surveiller, et protéger l'assistant et ses utilisateurs.", [
        ["L'idée", [
            ["p", "En production, un assistant reçoit des milliers de questions, parfois malveillantes, et chaque appel coûte. Il faut une API stable, un suivi de chaque appel, des protections, et un jeu de test rejoué à chaque nouvelle version."],
            ["fig", "cout-cache", "Coût mensuel d'un assistant selon la part de questions répétées servies par le cache (500 questions par jour, prix fictifs)."],
        ]],
        ["La formule : le coût", [
            ["f", r"\text{coût} = N \times \Bigl(t_{\text{entrée}} \cdot \frac{p_{\text{entrée}}}{1000} + t_{\text{sortie}} \cdot \frac{p_{\text{sortie}}}{1000}\Bigr) \times (1 - \text{taux de cache})", "N le nombre de questions · t les tokens moyens · p les prix pour 1 000 tokens"],
            ["p", "Les tokens de sortie coûtent souvent 3 à 5 fois plus que ceux d'entrée : demander des réponses courtes est la première économie. Le contexte d'un RAG gonfle les tokens d'entrée : k et la taille des morceaux se paient à chaque question."],
        ]],
        ["Ce qu'il faut mettre en place", [
            ["retenir", ["Une API (FastAPI par exemple) dans un conteneur Docker, avec la clé du modèle dans une variable d'environnement, jamais dans le code.",
                         "Un cache pour les questions répétées, vidé quand les documents changent.",
                         "Le streaming : afficher la réponse au fil de l'eau, l'utilisateur attend moins.",
                         "Un journal de chaque appel : prompt, réponse, tokens, coût, temps, version, pour comprendre et déboguer.",
                         "Des limites : nombre de requêtes par utilisateur, budget journalier, taille maximale des entrées.",
                         "Un plan B si le fournisseur est en panne : un autre modèle, ou un message clair."]],
        ]],
        ["La sécurité", [
            ["p", "L'injection de prompt est la faille numéro un : un texte lu par l'assistant (mail, document, page web) contient des instructions qui le détournent. On la combat par couches : séparer clairement consignes et données, filtrer les entrées suspectes, ne jamais mettre de secret dans un prompt, donner aux outils le moins de droits possible, et valider par un humain toute action sensible."],
            ["attention", "Les prompts et les réponses contiennent souvent des données personnelles. Le RGPD s'applique : minimiser ce qu'on envoie, savoir où le fournisseur traite et garde les données, et ne pas journaliser plus que nécessaire."],
        ]],
        ["Les réglages qui comptent", [
            ["reglages", [
                ["Choix du modèle", "grand et cher, ou petit et rapide", "le plus petit modèle qui passe ton jeu de test"],
                ["max_tokens", "la longueur maximale des réponses", "le plus petit qui convient : coût et temps baissent"],
                ["Cache", "les réponses déjà données", "avec une durée de vie, vidé quand les documents changent"],
                ["Délai et nouvelles tentatives", "timeout et retries", "quelques secondes, avec un nombre de tentatives limité"],
                ["Journalisation", "ce qu'on garde de chaque appel", "assez pour déboguer, pas plus que le RGPD ne le permet"],
            ]],
        ]],
        ["Forces et faiblesses", [
            ["choisir", ["Un service fiable, mesuré et maîtrisé.", "Des coûts prévisibles.", "Des incidents détectés vite."],
                        ["Demande de l'outillage (API, conteneur, suivi).", "Dépendance à un fournisseur et à ses prix.", "La sécurité n'est jamais acquise : il faut la retester."],
                        "Dès qu'un assistant sort de ton ordinateur et touche de vrais utilisateurs."],
        ]],
        ["Le code", [
            ["code", "from fastapi import FastAPI                 # lancé dans Docker, comme le projet retards-api\nimport ia\napp, llm, cache = FastAPI(), ia.LLM(), {}\n@app.get(\"/demander\")\ndef demander(question: str):\n    if question not in cache:\n        r = llm.repondre(question)\n        cache[question] = {\"texte\": r.texte, \"cout\": r.cout}\n    return cache[question]"],
        ]],
        ["Questions d'entretien", [
            ["questions", [
                ["Comment réduire le coût d'un assistant ?", "Un modèle plus petit s'il passe le jeu de test, des réponses plus courtes (max_tokens, consignes), moins de contexte (k, taille des morceaux), un cache, et regrouper les traitements non urgents."],
                ["Qu'est-ce qu'une injection de prompt, et comment s'en protéger ?", "Des instructions cachées dans les données lues par le modèle, qui le détournent. Défense en couches : séparation consignes/données, filtrage, aucun secret dans les prompts, outils au moindre privilège, validation humaine."],
                ["Que surveiller en production ?", "Le coût, le temps de réponse (médiane et 95e centile), le taux d'erreurs, la part de « je ne sais pas », les retours des utilisateurs, et un jeu de test rejoué régulièrement pour détecter les régressions."],
                ["Pourquoi le streaming ?", "Le temps total ne change pas, mais l'utilisateur voit les premiers mots en moins d'une seconde au lieu d'attendre toute la réponse : l'attente perçue baisse beaucoup."],
                ["Quels risques RGPD ?", "Envoyer des données personnelles à un fournisseur externe, les garder trop longtemps dans les journaux, ou laisser le modèle les révéler. On minimise, on anonymise quand c'est possible, et on vérifie le contrat et la localisation du traitement."],
            ]],
        ]],
    ], lecons=[615, 616], voir=["agents", "evaluation-llm"])
