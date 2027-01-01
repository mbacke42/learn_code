"""Étape « Modéliser les données » (leçons 701 à 703) : faits et dimensions, schéma en étoile, grain et clés."""
from commun_de import E, D, ex, C, R, X, autre_fichier, fabrique

ETAPE_TITRE = "Modéliser les données"
BUT = "Objectif : ranger un export plat en tables de faits et de dimensions, et répondre à une question de tableau de bord avec un schéma en étoile."
L = fabrique(ETAPE_TITRE)

EXP, EXP_B = "donnees/entrepot/export_tms.csv", "donnees/entrepot/export_tms_b.csv"
LIV, CLI = "donnees/entrepot/livraisons.csv", "donnees/entrepot/clients.csv"
TETE = f'import pandas as pd\n\nexport = pd.read_csv("{EXP}")\n'
TETE2 = f'import pandas as pd\n\nlivraisons = pd.read_csv("{LIV}")\nclients = pd.read_csv("{CLI}")\n'


def B(sol, noms):
    """Le même programme sur un autre export : repère un résultat écrit à la main."""
    return autre_fichier(sol, noms, EXP, EXP_B)


# ---------------------------------------------------------------- 701 : faits et dimensions
C701 = TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
faits = export.merge(clients, on=["client", "ville_client"])
faits = faits[["livraison", "jour", "client_id", "chauffeur", "poids", "retard"]]
print(clients)
print(len(export), len(clients))'''

S701_R1 = TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
nb_clients = len(clients)
print(nb_clients)'''

S701_R2 = TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
faits = export.merge(clients, on=["client", "ville_client"])
faits = faits[["livraison", "jour", "client_id", "chauffeur", "poids", "retard"]]
colonnes = list(faits.columns)
print(colonnes)'''

S701_E = TETE + '''chauffeurs = export[["chauffeur"]].drop_duplicates().reset_index(drop=True)
chauffeurs["chauffeur_id"] = chauffeurs.index + 1
faits = export.merge(chauffeurs, on="chauffeur")
faits = faits[["livraison", "jour", "chauffeur_id", "poids", "retard"]]
noms = chauffeurs["chauffeur"].tolist()
ids = faits["chauffeur_id"].tolist()'''

L701 = L(701, 1, "Comment ranger un export plat en faits et en dimensions ?",
    "Le logiciel de transport sort un seul gros tableau : chaque livraison répète le nom du client et sa ville. Un entrepôt de données le range "
    "en deux sortes de tables. Les dimensions décrivent qui, où, quand (un client, une seule fois). Les faits racontent ce qui s'est passé, "
    "avec des nombres à additionner (le poids, le retard), et une clé qui pointe vers la dimension. C'est ce que lisent Power BI ou Tableau.",
    "pandas : lire un CSV, choisir des colonnes, drop_duplicates et merge (Fondements, étapes « Nettoyer » et « Analyser »).",
    "Séparer une dimension (une ligne par client, avec une clé client_id) et une table de faits (une ligne par livraison, avec la clé).",
    C701,
    {"1": E("On prend pandas.", [("pd", "le nom court habituel")], "pd n'existe pas."),
     "3": E("L'export plat du logiciel de transport : 8 livraisons, et le nom du client répété sur chaque ligne.",
            [("export", "regarde le tableau : « Champagne Durand, Épernay » revient trois fois")], "il n'y a rien à ranger."),
     "4": E("La dimension clients : on garde les colonnes qui décrivent le client, une seule fois chacun.",
            [("[[\"client\", \"ville_client\"]]", "seulement ce qui décrit le client, rien sur la livraison"),
             ("drop_duplicates()", "les lignes identiques ne restent qu'une fois : 3 clients"),
             ("reset_index(drop=True)", "renumérote 0, 1, 2 : on s'en sert pour la clé")],
            "la dimension n'existe pas."),
     "5": E("Chaque client reçoit un numéro : sa clé.", [("client_id", "un numéro court et stable, même si le client change de nom"),
                                                       ("index + 1", "1, 2, 3 : on commence à 1, comme dans une base")],
            "les faits n'ont rien pour pointer vers le client."),
     "6": E("On colle la clé sur chaque livraison, en reconnaissant le client par son nom et sa ville.",
            [("merge", "comme une jointure SQL"), ("on=", "les colonnes qui doivent être égales des deux côtés")], "les faits n'ont pas de client_id."),
     "7": E("La table de faits : la livraison, sa date, les clés, et les mesures. Le nom du client n'y est plus.",
            [("client_id", "la clé remplace le nom et la ville"), ("poids, retard", "les mesures : ce qu'on additionne ou qu'on moyenne")],
            "le nom du client resterait répété huit fois."),
     "8": E("Afficher la dimension.", [("3 lignes", "une par client")], "rien ne s'affiche."),
     "9": E("8 livraisons, 3 clients : chaque nom n'est plus écrit qu'une fois.",
            [("pourquoi", "si Champagne Durand déménage, on change une seule case, dans clients")], "on ne voit pas le gain.")},
    [D("export a 8 livraisons, pour 3 clients différents.", "export[[\"client\", \"ville_client\"]].drop_duplicates()", "Combien de lignes reste-t-il ?",
       [("8", "Non : drop_duplicates retire les lignes répétées."), ("3", "Oui : une ligne par client. C'est la dimension."),
        ("1", "Non : les clients sont différents, chacun garde sa ligne.")], 1),
     D("Champagne Durand déménage de Épernay à Reims.", "clients et faits", "Combien de cases faut-il changer ?",
       [("Une, dans clients", "Oui : les faits ne gardent que client_id, qui ne change pas."),
        ("Trois, une par livraison", "Non : c'était le cas dans l'export plat. Dans les faits, il n'y a plus de ville."),
        ("Aucune", "Non : la ville doit bien être changée quelque part.")], 0),
     D("faits a client_id, mais plus le nom du client.", "faits.merge(clients, on=\"client_id\")", "Qu'obtient-on ?",
       [("Une erreur", "Non : client_id existe des deux côtés."), ("Le nom et la ville à côté de chaque livraison", "Oui : la clé permet toujours de retrouver la description."),
        ("Seulement 3 lignes", "Non : chaque livraison trouve son client, on garde 8 lignes.")], 1)],
    C(C701, [(4, "drop_duplicates"), (5, "index"), (6, "merge"), (7, "client_id")],
      "Compléter le rangement de l'export en une dimension clients et une table de faits.",
      ["Quelle méthode retire les lignes répétées ?", "La clé vient du numéro de ligne de la dimension.", "Quelle méthode colle deux tableaux, comme une jointure ?",
       "Dans les faits, quelle colonne remplace le nom du client ?"],
      "C'est juste : une dimension sans répétition, et des faits qui pointent vers elle."),
    [R("La dimension a 8 lignes au lieu de 3 : le client est répété autant de fois qu'il a de livraisons. La réparer.",
       TETE + '''clients = export[["client", "ville_client"]].reset_index(drop=True)
clients["client_id"] = clients.index + 1
nb_clients = len(clients)
print(nb_clients)''',
       ex(S701_R1, "Réparé : un client = une ligne, c'est la règle d'une dimension.", noms=["nb_clients"], autres=[B(S701_R1, ["nb_clients"])],
          requis=[(r"drop_duplicates", "Retirer les lignes répétées avec drop_duplicates.")]),
       S701_R1),
     R("La table de faits garde encore le nom et la ville du client. Ne garde que la livraison, le jour, les clés et les mesures.",
       TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
faits = export.merge(clients, on=["client", "ville_client"])
colonnes = list(faits.columns)
print(colonnes)''',
       ex(S701_R2, "Réparé : les faits ne répètent plus de description, seulement la clé.", noms=["colonnes"]),
       S701_R2)],
    {"consigne": "Faire pareil pour les chauffeurs : une dimension chauffeurs (colonne chauffeur et une clé chauffeur_id qui commence à 1), "
                 "puis une table faits avec livraison, jour, chauffeur_id, poids et retard. Terminer par noms (la liste des chauffeurs) et ids (la liste des chauffeur_id des faits).",
     "code": TETE,
     "indices": ["export[[\"chauffeur\"]].drop_duplicates().reset_index(drop=True)", "chauffeurs[\"chauffeur_id\"] = chauffeurs.index + 1",
                 "export.merge(chauffeurs, on=\"chauffeur\"), puis choisir les colonnes. noms = chauffeurs[\"chauffeur\"].tolist()"],
     "solution": S701_E,
     "exercice": ex(S701_E, "C'est juste : la dimension chauffeurs a une ligne par chauffeur, et les faits pointent vers elle.", noms=["noms", "ids"],
                    autres=[B(S701_E, ["noms", "ids"])], requis=[(r"merge", "Coller la clé sur les livraisons avec merge.")])})

S701 = [
    X(1, "Facile", "La dimension des villes",
      "Faire une dimension villes avec la seule colonne ville_client, sans répétition. Mettre son nombre de lignes dans nb_villes.",
      "villes = export[[\"ville_client\"]].drop_duplicates(), puis nb_villes = len(villes)", TETE,
      TETE + 'villes = export[["ville_client"]].drop_duplicates()\nnb_villes = len(villes)\n',
      "Une dimension n'a qu'une ligne par chose décrite : ici, par ville.",
      ex(TETE + 'villes = export[["ville_client"]].drop_duplicates()\nnb_villes = len(villes)\n', "Juste : 3 villes.", noms=["nb_villes"],
         autres=[B(TETE + 'villes = export[["ville_client"]].drop_duplicates()\nnb_villes = len(villes)\n', ["nb_villes"])],
         requis=[(r"drop_duplicates|nunique|unique", "Retirer les répétitions : drop_duplicates.")])),
    X(2, "Facile", "Les mesures d'une table de faits",
      "livraisons est déjà une table de faits. Calculer le poids total de chaque client_id, en liste dans l'ordre des clés : poids_par_client.",
      "livraisons.groupby(\"client_id\")[\"poids\"].sum().tolist()", TETE2,
      TETE2 + 'poids_par_client = livraisons.groupby("client_id")["poids"].sum().tolist()\n',
      "Les mesures d'un fait s'additionnent par clé : c'est le premier calcul de tout tableau de bord.",
      ex(TETE2 + 'poids_par_client = livraisons.groupby("client_id")["poids"].sum().tolist()\n', "Juste.", noms=["poids_par_client"],
         requis=[(r"groupby", "Regrouper par client_id avec groupby.")])),
    X(3, "Moyen", "Donner une clé à chaque client",
      "Faire la dimension clients (client et ville_client, sans répétition), puis ajouter client_id qui commence à 1. Terminer par ids = clients[\"client_id\"].tolist() et noms = clients[\"client\"].tolist().",
      "N'oublie pas reset_index(drop=True) : sinon l'index garde les numéros de l'export (0, 1, 3…).", TETE,
      TETE + 'clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)\nclients["client_id"] = clients.index + 1\nids = clients["client_id"].tolist()\nnoms = clients["client"].tolist()\n',
      "Sans reset_index, les clés seraient 1, 2, 4 : des trous qui font croire à un client disparu.",
      ex(TETE + 'clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)\nclients["client_id"] = clients.index + 1\nids = clients["client_id"].tolist()\nnoms = clients["client"].tolist()\n',
         "Juste : des clés 1, 2, 3 sans trou.", noms=["ids", "noms"],
         autres=[B(TETE + 'clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)\nclients["client_id"] = clients.index + 1\nids = clients["client_id"].tolist()\nnoms = clients["client"].tolist()\n', ["ids", "noms"])])),
    X(4, "Moyen", "Remplacer le nom par la clé",
      "La dimension clients existe déjà dans clients.csv. Coller son client_id sur chaque ligne de l'export (le nom du client est dans la colonne client des deux tableaux). Terminer par cles = faits[\"client_id\"].tolist().",
      "faits = export.merge(clients, on=\"client\")",
      TETE + f'clients = pd.read_csv("{CLI}")\n',
      TETE + f'clients = pd.read_csv("{CLI}")\nfaits = export.merge(clients, on="client")\ncles = faits["client_id"].tolist()\n',
      "Quand la dimension existe déjà, on ne la refait pas : on y cherche la clé de chaque nouvelle livraison.",
      ex(TETE + f'clients = pd.read_csv("{CLI}")\nfaits = export.merge(clients, on="client")\ncles = faits["client_id"].tolist()\n', "Juste.", noms=["cles"],
         requis=[(r"merge", "Coller les deux tableaux avec merge.")])),
    X(5, "Moyen", "Retrouver le nom à partir de la clé",
      "Les faits (livraisons) n'ont que client_id. Leur coller la dimension clients, puis calculer le retard total de « Champagne Durand » : retard_durand.",
      "etoile = livraisons.merge(clients, on=\"client_id\"), puis filtre etoile[\"client\"] == \"Champagne Durand\".", TETE2,
      TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\nretard_durand = etoile[etoile["client"] == "Champagne Durand"]["retard"].sum()\n',
      "La clé marche dans les deux sens : on range avec elle, et on retrouve la description avec elle.",
      ex(TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\nretard_durand = etoile[etoile["client"] == "Champagne Durand"]["retard"].sum()\n', "Juste : 45 minutes.",
         noms=["retard_durand"], requis=[(r"merge", "Coller la dimension avec merge."), (r"Champagne Durand", "Filtrer sur le nom « Champagne Durand ».")])),
    X(6, "Défi", "Deux dimensions d'un coup",
      "Ranger l'export avec deux dimensions : clients (client, ville_client, client_id) et chauffeurs (chauffeur, chauffeur_id). La table faits garde livraison, jour, client_id, chauffeur_id, poids et retard. Terminer par colonnes = list(faits.columns) et cles = faits[\"chauffeur_id\"].tolist().",
      "Faire chaque dimension comme dans la leçon, puis deux merge à la suite, puis choisir les colonnes.", TETE,
      TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
chauffeurs = export[["chauffeur"]].drop_duplicates().reset_index(drop=True)
chauffeurs["chauffeur_id"] = chauffeurs.index + 1
faits = export.merge(clients, on=["client", "ville_client"]).merge(chauffeurs, on="chauffeur")
faits = faits[["livraison", "jour", "client_id", "chauffeur_id", "poids", "retard"]]
colonnes = list(faits.columns)
cles = faits["chauffeur_id"].tolist()
''',
      "C'est un vrai petit entrepôt : une table de faits au centre, et une dimension par question qu'on se pose (qui ? quel chauffeur ?).",
      ex(TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
chauffeurs = export[["chauffeur"]].drop_duplicates().reset_index(drop=True)
chauffeurs["chauffeur_id"] = chauffeurs.index + 1
faits = export.merge(clients, on=["client", "ville_client"]).merge(chauffeurs, on="chauffeur")
faits = faits[["livraison", "jour", "client_id", "chauffeur_id", "poids", "retard"]]
colonnes = list(faits.columns)
cles = faits["chauffeur_id"].tolist()
''', "Bravo : deux dimensions et une table de faits.", noms=["colonnes", "cles"])),
]

# ---------------------------------------------------------------- 702 : le schéma en étoile
JOURS = 'JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]\n'
C702 = TETE2 + JOURS + '''dates = pd.DataFrame({"jour": livraisons["jour"].unique()})
dates["jour_semaine"] = pd.to_datetime(dates["jour"]).dt.dayofweek.map(lambda i: JOURS[i])
etoile = livraisons.merge(clients, on="client_id").merge(dates, on="jour")
par_ville = etoile.groupby("ville")["retard"].mean().round(1)
print(par_ville)
print(etoile.groupby("jour_semaine")["poids"].sum())'''

DATES = TETE2 + JOURS + '''dates = pd.DataFrame({"jour": livraisons["jour"].unique()})
dates["jour_semaine"] = pd.to_datetime(dates["jour"]).dt.dayofweek.map(lambda i: JOURS[i])
'''
S702_R1 = DATES + '''etoile = livraisons.merge(clients, on="client_id").merge(dates, on="jour")
nb_lignes = len(etoile)
print(nb_lignes)'''
S702_R2 = TETE2 + '''etoile = livraisons.merge(clients, on="client_id")
par_ville = etoile.groupby("ville")["poids"].sum().to_dict()
print(par_ville)'''
S702_E = DATES + '''etoile = livraisons.merge(clients, on="client_id").merge(dates, on="jour")
nb_par_jour = etoile.groupby("jour_semaine")["livraison"].count().to_dict()
retard_mercredi = etoile[etoile["jour_semaine"] == "mercredi"]["retard"].mean()'''

L702 = L(702, 2, "Comment répondre à une question avec un schéma en étoile ?",
    "Le directeur demande : « quel est le retard moyen par ville ? ». La ville n'est pas dans les faits, elle est dans la dimension clients. "
    "On met la table de faits au centre et on colle autour d'elle les dimensions dont la question a besoin : clients, et une dimension des dates "
    "(le jour de la semaine, le mois). Dessiné, ça fait une étoile. C'est le modèle qu'on construit dans Power BI.",
    "La leçon précédente : faits, dimensions et clés.",
    "Construire une dimension des dates, coller plusieurs dimensions aux faits, puis regrouper par une colonne de dimension.",
    C702,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "3": E("La table de faits : une ligne par livraison, avec client_id.", [("livraisons", "le centre de l'étoile")], "il n'y a pas de faits."),
     "4": E("La dimension clients, avec la ville.", [("clients", "client_id, nom et ville")], "on ne connaît pas les villes."),
     "5": E("Les noms des jours, dans l'ordre de pandas : lundi vaut 0.", [("JOURS", "une simple liste")], "on ne peut pas écrire les jours en français."),
     "6": E("La dimension des dates : une ligne par jour présent dans les faits.", [("unique()", "chaque date une seule fois")], "on ne peut pas regrouper par jour de la semaine."),
     "7": E("On décrit chaque date : son jour de la semaine.", [("to_datetime", "transforme le texte « 2026-12-01 » en vraie date"),
                                                              ("dayofweek", "0 pour lundi, 6 pour dimanche"), ("map", "remplace chaque numéro par son nom")],
            "la dimension des dates ne dit rien de plus que les faits."),
     "8": E("L'étoile : les faits au centre, et chaque dimension collée par sa clé.", [("on=\"client_id\"", "la clé des clients"), ("on=\"jour\"", "la clé des dates")],
            "la ville et le jour de la semaine restent dans d'autres tables."),
     "9": E("La question du directeur : un paquet par ville, et la moyenne des retards.", [("ville", "vient de la dimension clients"), ("retard", "vient des faits")],
            "pas de réponse."),
     "10": E("Épernay est la ville qui attend le plus : 15 minutes en moyenne.", [], "rien ne s'affiche."),
     "11": E("Une autre question, sans rien refaire : le poids livré par jour de la semaine.", [("jour_semaine", "vient de la dimension des dates")],
             "on ne voit pas que l'étoile répond à plusieurs questions.")},
    [D("livraisons a 8 lignes. Chaque client_id existe dans clients.", "livraisons.merge(clients, on=\"client_id\")", "Combien de lignes a le résultat ?",
       [("3", "Non : on ne regroupe pas, on colle."), ("8", "Oui : chaque livraison trouve son client. Les faits gardent leur nombre de lignes."),
        ("24", "Non : merge ne fait pas toutes les combinaisons, il apparie par la clé.")], 1),
     D("Le 2026-12-01 est un mardi.", "pd.to_datetime(\"2026-12-01\").dayofweek", "Que vaut-il ?",
       [("1", "Oui : lundi vaut 0, donc mardi vaut 1."), ("2", "Non : pandas commence à 0 pour lundi."), ("mardi", "Non : dayofweek donne un numéro. C'est map qui met le nom.")], 0),
     D("On veut le retard moyen par mois.", "Dans quelle table ajouter la colonne mois ?", "Où ?",
       [("Dans les faits", "Possible, mais on répéterait le mois sur chaque livraison."), ("Dans la dimension des dates", "Oui : une fois par date, puis on regroupe dans l'étoile."),
        ("Dans clients", "Non : le mois décrit la date, pas le client.")], 1)],
    C(C702, [(6, "unique"), (7, "dayofweek"), (8, "client_id"), (9, "mean")],
      "Compléter la dimension des dates et l'étoile.",
      ["Chaque date une seule fois : quelle méthode ?", "Le numéro du jour dans la semaine, avec .dt.", "La clé qui relie les faits aux clients.",
       "Le directeur veut le retard… moyen : quelle méthode ?"],
      "C'est juste : une étoile, et une question qui se lit dans les dimensions."),
    [R("L'étoile a moins de lignes que les faits : une livraison a disparu. La dimension des dates a été faite à partir d'une liste de jours incomplète. La réparer pour qu'elle vienne des faits.",
       TETE2 + JOURS + '''dates = pd.DataFrame({"jour": ["2026-12-01", "2026-12-02"]})
dates["jour_semaine"] = pd.to_datetime(dates["jour"]).dt.dayofweek.map(lambda i: JOURS[i])
etoile = livraisons.merge(clients, on="client_id").merge(dates, on="jour")
nb_lignes = len(etoile)
print(nb_lignes)''',
       ex(S702_R1, "Réparé : la dimension des dates vient des faits, donc chaque livraison y trouve son jour.", noms=["nb_lignes"],
          requis=[(r"unique\(\)", "Prendre les jours des faits : livraisons[\"jour\"].unique().")]),
       S702_R1),
     R("On veut le poids livré par ville, mais le code regroupe par client_id. Réparer la dernière ligne de calcul.",
       TETE2 + '''etoile = livraisons.merge(clients, on="client_id")
par_ville = etoile.groupby("client_id")["poids"].sum().to_dict()
print(par_ville)''',
       ex(S702_R2, "Réparé : on regroupe par une colonne de la dimension, ici la ville.", noms=["par_ville"]),
       S702_R2)],
    {"consigne": "Avec l'étoile de la leçon (faits, clients et dates), calcule nb_par_jour : le nombre de livraisons par jour de la semaine, en dictionnaire. "
                 "Puis retard_mercredi : le retard moyen des livraisons du mercredi.",
     "code": DATES,
     "indices": ["D'abord l'étoile : livraisons.merge(clients, on=\"client_id\").merge(dates, on=\"jour\")",
                 "etoile.groupby(\"jour_semaine\")[\"livraison\"].count().to_dict()",
                 "Filtrer etoile[\"jour_semaine\"] == \"mercredi\", puis [\"retard\"].mean()"],
     "solution": S702_E,
     "exercice": ex(S702_E, "C'est juste : deux questions, une seule étoile.", noms=["nb_par_jour", "retard_mercredi"],
                    requis=[(r"merge", "Construire l'étoile avec merge.")])})

S702 = [
    X(1, "Facile", "Le poids par ville",
      "Coller clients aux livraisons, puis calculer le poids total de chaque ville : poids_ville, en dictionnaire.",
      "etoile = livraisons.merge(clients, on=\"client_id\"), puis groupby(\"ville\")", TETE2,
      TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\npoids_ville = etoile.groupby("ville")["poids"].sum().to_dict()\n',
      "La mesure vient des faits, le découpage vient de la dimension.",
      ex(TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\npoids_ville = etoile.groupby("ville")["poids"].sum().to_dict()\n', "Juste.",
         noms=["poids_ville"], requis=[(r"merge", "Coller d'abord la dimension avec merge.")])),
    X(2, "Facile", "Le mois de chaque date",
      "Faire une dimension dates avec les jours des faits, et ajouter la colonne mois : les 7 premiers caractères du jour (2026-12). Terminer par mois = dates[\"mois\"].tolist().",
      "dates[\"mois\"] = dates[\"jour\"].str[:7]", TETE2,
      TETE2 + 'dates = pd.DataFrame({"jour": livraisons["jour"].unique()})\ndates["mois"] = dates["jour"].str[:7]\nmois = dates["mois"].tolist()\n',
      "Une dimension des dates a souvent des dizaines de colonnes : mois, trimestre, jour férié, vacances… On les calcule une fois, pour toutes les questions.",
      ex(TETE2 + 'dates = pd.DataFrame({"jour": livraisons["jour"].unique()})\ndates["mois"] = dates["jour"].str[:7]\nmois = dates["mois"].tolist()\n', "Juste.",
         noms=["mois"], requis=[(r"unique", "Prendre chaque jour une seule fois : unique().")])),
    X(3, "Moyen", "Le nombre de livraisons par client",
      "Construire l'étoile avec clients, puis compter les livraisons de chaque client (par son nom) : nb_client, en dictionnaire.",
      "groupby(\"client\")[\"livraison\"].count()", TETE2,
      TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\nnb_client = etoile.groupby("client")["livraison"].count().to_dict()\n',
      "Le tableau de bord affiche des noms, pas des numéros : on regroupe par la colonne de la dimension.",
      ex(TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\nnb_client = etoile.groupby("client")["livraison"].count().to_dict()\n', "Juste.",
         noms=["nb_client"])),
    X(4, "Moyen", "Le jour le plus chargé",
      "Avec l'étoile et la dimension des dates de la leçon, trouver le jour de la semaine où le poids livré est le plus grand : jour_max (son nom).",
      "etoile.groupby(\"jour_semaine\")[\"poids\"].sum().idxmax()", DATES,
      DATES + 'etoile = livraisons.merge(dates, on="jour")\njour_max = etoile.groupby("jour_semaine")["poids"].sum().idxmax()\n',
      "idxmax donne l'étiquette du plus grand, ici un jour de la semaine.",
      ex(DATES + 'etoile = livraisons.merge(dates, on="jour")\njour_max = etoile.groupby("jour_semaine")["poids"].sum().idxmax()\n', "Juste : mercredi.",
         noms=["jour_max"], requis=[(r"groupby", "Regrouper par jour_semaine.")])),
    X(5, "Moyen", "Par ville et par jour",
      "Avec l'étoile complète (clients et dates), faire le tableau croisé du retard total : une ligne par ville, une colonne par jour de la semaine, 0 quand il n'y a rien. Terminer par croise = ….to_dict(\"index\"), qui donne ville → {jour → retard}.",
      "etoile.pivot_table(index=\"ville\", columns=\"jour_semaine\", values=\"retard\", aggfunc=\"sum\", fill_value=0)", DATES,
      DATES + 'etoile = livraisons.merge(clients, on="client_id").merge(dates, on="jour")\ncroise = etoile.pivot_table(index="ville", columns="jour_semaine", values="retard", aggfunc="sum", fill_value=0).to_dict("index")\n',
      "Une dimension en lignes, une autre en colonnes : c'est la matrice de Power BI.",
      ex(DATES + 'etoile = livraisons.merge(clients, on="client_id").merge(dates, on="jour")\ncroise = etoile.pivot_table(index="ville", columns="jour_semaine", values="retard", aggfunc="sum", fill_value=0).to_dict("index")\n',
         "Juste.", noms=["croise"])),
    X(6, "Défi", "La part de chaque ville",
      "Calculer la part du poids total livrée dans chaque ville, en pourcentage arrondi à 1 décimale : part_ville, en dictionnaire. Le total vaut 1500 kg.",
      "D'abord le poids par ville, puis divise par la somme de tous les poids, fois 100, et round(1).", TETE2,
      TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\npoids = etoile.groupby("ville")["poids"].sum()\npart_ville = (poids / poids.sum() * 100).round(1).to_dict()\n',
      "Une mesure rapportée au total : c'est la forme la plus fréquente d'un indicateur.",
      ex(TETE2 + 'etoile = livraisons.merge(clients, on="client_id")\npoids = etoile.groupby("ville")["poids"].sum()\npart_ville = (poids / poids.sum() * 100).round(1).to_dict()\n',
         "Bravo : Épernay pèse plus de la moitié des livraisons.", noms=["part_ville"], interdits=[(r"1500", "Ne tape pas 1500 : calculer le total avec .sum().")])),
]

# ---------------------------------------------------------------- 703 : le grain et les clés
C703 = TETE2 + '''grain_ok = not livraisons["livraison"].duplicated().any()
cle_ok = clients["client_id"].is_unique
par_jour = livraisons.groupby(["jour", "client_id"], as_index=False)["poids"].sum()
print(grain_ok, cle_ok)
print(len(livraisons), len(par_jour))
print(par_jour)'''

S703_R1 = TETE2 + '''doublons = livraisons["livraison"].duplicated().sum()
grain_ok = not livraisons["livraison"].duplicated().any()
print(doublons, grain_ok)'''
S703_R2 = TETE2 + '''par_client = livraisons.groupby("client_id", as_index=False)["poids"].sum()
nb_lignes = len(par_client)
print(nb_lignes)'''
S703_E = TETE2 + '''par_chauffeur = livraisons.groupby(["jour", "chauffeur"], as_index=False)["retard"].sum()
nb_lignes = len(par_chauffeur)
grain_ok = not par_chauffeur.duplicated(["jour", "chauffeur"]).any()'''

L703 = L(703, 3, "Que décrit une ligne, et comment vérifier les clés ?",
    "Avant de bâtir une table, on écrit en une phrase ce que décrit une ligne : c'est son grain. « Une ligne = une livraison ». "
    "Si on résume par jour et par client, le grain change : on gagne de la place, mais on ne peut plus savoir quel chauffeur a livré. "
    "Et on vérifie deux choses que rien ne garantit dans un CSV : aucune livraison n'est en double, et chaque clé de dimension est unique.",
    "Les deux leçons précédentes, et groupby.",
    "Le grain d'une table, duplicated et is_unique pour contrôler les clés, et une table résumée à un grain plus gros.",
    C703,
    {"1": E("On prend pandas.", [], "pd n'existe pas."),
     "3": E("Les faits, au grain « une ligne = une livraison ».", [], "il n'y a rien à vérifier."),
     "4": E("La dimension clients.", [], "on ne peut pas vérifier sa clé."),
     "5": E("Le grain est-il respecté ? Aucune livraison ne doit apparaître deux fois.",
            [("duplicated()", "True pour chaque ligne déjà vue plus haut"), ("any()", "True si au moins une"), ("not", "on veut « aucun doublon »")],
            "un doublon compterait la livraison deux fois dans tous les totaux."),
     "6": E("La clé de la dimension est-elle unique ?", [("is_unique", "True si aucune valeur ne se répète")],
            "deux clients avec le même client_id : chaque livraison serait collée deux fois."),
     "7": E("Une table résumée : une ligne par jour et par client.", [("[\"jour\", \"client_id\"]", "le nouveau grain"),
                                                                      ("as_index=False", "jour et client_id restent des colonnes")],
            "pas de table résumée."),
     "8": E("Les deux contrôles passent.", [], "rien ne s'affiche."),
     "9": E("8 livraisons, mais 7 lignes résumées : le 2026-12-01, Biscuits Reims avait deux livraisons.", [], "on ne voit pas la différence de grain."),
     "10": E("Regarder : le chauffeur a disparu. À ce grain, impossible de savoir qui a livré.", [("pourquoi garder le détail", "on peut toujours résumer le détail, jamais l'inverse")],
             "on ne voit pas la table.")},
    [D("par_jour a une ligne par jour et par client.", "par_jour.groupby(\"chauffeur\")", "Que se passe-t-il ?",
       [("Une erreur : la colonne chauffeur n'existe plus", "Oui : à ce grain, l'information a été perdue."),
        ("Le poids par chauffeur", "Non : il faudrait repartir des faits détaillés."), ("Rien", "Non : pandas signale la colonne inconnue.")], 0),
     D("Une livraison arrive deux fois dans le fichier.", "livraisons[\"poids\"].sum()", "Que devient le poids total ?",
       [("Il ne change pas", "Non : la ligne compte deux fois."), ("Il est trop grand", "Oui : c'est pour ça qu'on contrôle le grain avant de charger."),
        ("Il devient NaN", "Non : les nombres sont valides, juste répétés.")], 1),
     D("La colonne vaut [1, 2, 2, 3].", "s.is_unique, s.duplicated().sum()", "Que valent-ils ?",
       [("False, 1", "Oui : le deuxième 2 est un doublon."), ("False, 2", "Non : duplicated ne marque pas la première apparition."), ("True, 0", "Non : 2 se répète.")], 0)],
    C(C703, [(5, "duplicated"), (6, "is_unique"), (7, "client_id"), (7, "as_index")],
      "Compléter les contrôles et la table résumée.",
      ["Quelle méthode marque les lignes déjà vues ?", "Quel attribut dit si aucune valeur ne se répète ?", "Le grain résumé : jour et… ?",
       "Quel réglage garde jour et client_id comme colonnes ?"],
      "C'est juste : on a vérifié le grain et les clés, puis changé de grain en connaissance de cause."),
    [R("Le contrôle dit que le grain est bon, alors qu'il ne regarde rien. Compter les doublons de livraison et calculer grain_ok à partir d'eux.",
       TETE2 + '''doublons = 0
grain_ok = True
print(doublons, grain_ok)''',
       ex(S703_R1, "Réparé : un contrôle doit regarder les données, pas répondre d'avance.", noms=["doublons", "grain_ok"],
          requis=[(r"duplicated", "Utiliser duplicated sur la colonne livraison.")]),
       S703_R1),
     R("On veut une ligne par client, mais la table a encore une ligne par livraison. Changer le grain du groupby.",
       TETE2 + '''par_client = livraisons.groupby(["client_id", "livraison"], as_index=False)["poids"].sum()
nb_lignes = len(par_client)
print(nb_lignes)''',
       ex(S703_R2, "Réparé : le grain, c'est la liste des colonnes du groupby.", noms=["nb_lignes"]),
       S703_R2)],
    {"consigne": "Faire une table par_chauffeur au grain « une ligne par jour et par chauffeur », avec le retard total. "
                 "Puis nb_lignes, son nombre de lignes, et grain_ok, qui dit si aucun couple (jour, chauffeur) n'apparaît deux fois.",
     "code": TETE2,
     "indices": ["livraisons.groupby([\"jour\", \"chauffeur\"], as_index=False)[\"retard\"].sum()", "nb_lignes = len(par_chauffeur)",
                 "grain_ok = not par_chauffeur.duplicated([\"jour\", \"chauffeur\"]).any()"],
     "solution": S703_E,
     "exercice": ex(S703_E, "C'est juste : on a choisi le grain, puis on l'a vérifié.", noms=["nb_lignes", "grain_ok"],
                    requis=[(r"duplicated", "Vérifier le grain avec duplicated.")])})

S703 = [
    X(1, "Facile", "Compter les doublons",
      "Dans l'export, compter les clients répétés de la colonne client : nb_repetes (5 lignes sur 8 répètent un nom déjà vu).",
      "export[\"client\"].duplicated().sum()", TETE,
      TETE + 'nb_repetes = export["client"].duplicated().sum()\n',
      "Dans un export plat, les répétitions sont normales. C'est dans une dimension qu'elles sont interdites.",
      ex(TETE + 'nb_repetes = export["client"].duplicated().sum()\n', "Juste.", noms=["nb_repetes"],
         autres=[B(TETE + 'nb_repetes = export["client"].duplicated().sum()\n', ["nb_repetes"])], requis=[(r"duplicated", "Utiliser duplicated.")])),
    X(2, "Facile", "La clé est-elle unique ?",
      "Vérifier que la colonne livraison des faits est une bonne clé : cle_ok (True ou False), avec is_unique.",
      "livraisons[\"livraison\"].is_unique", TETE2,
      TETE2 + 'cle_ok = livraisons["livraison"].is_unique\n',
      "Une clé qui se répète n'est plus une clé : on ne sait plus de quelle ligne on parle.",
      ex(TETE2 + 'cle_ok = livraisons["livraison"].is_unique\n', "Juste.", noms=["cle_ok"], requis=[(r"is_unique|duplicated", "Utiliser is_unique.")])),
    X(3, "Moyen", "Un grain par jour",
      "Résumer les faits au grain « une ligne par jour » : le poids total et le nombre de livraisons. Terminer par poids_jour (dictionnaire jour → poids) et nb_lignes.",
      "par_jour = livraisons.groupby(\"jour\")[\"poids\"].sum(), puis .to_dict() et len(par_jour)", TETE2,
      TETE2 + 'par_jour = livraisons.groupby("jour")["poids"].sum()\npoids_jour = par_jour.to_dict()\nnb_lignes = len(par_jour)\n',
      "3 lignes au lieu de 8 : le tableau de bord du directeur n'a souvent besoin que de ce grain.",
      ex(TETE2 + 'par_jour = livraisons.groupby("jour")["poids"].sum()\npoids_jour = par_jour.to_dict()\nnb_lignes = len(par_jour)\n', "Juste.", noms=["poids_jour", "nb_lignes"])),
    X(4, "Moyen", "Repérer la ligne en double",
      "On a recopié par erreur la dernière livraison à la fin du tableau (déjà écrit). Garder dans en_double la liste des numéros de livraison répétés, puis les enlever : propre, et nb_propre son nombre de lignes.",
      "livraisons[livraisons[\"livraison\"].duplicated()][\"livraison\"].tolist(), puis drop_duplicates(\"livraison\")",
      TETE2 + 'livraisons = pd.concat([livraisons, livraisons.tail(1)])\n',
      TETE2 + 'livraisons = pd.concat([livraisons, livraisons.tail(1)])\nen_double = livraisons[livraisons["livraison"].duplicated()]["livraison"].tolist()\npropre = livraisons.drop_duplicates("livraison")\nnb_propre = len(propre)\n',
      "On garde la trace de ce qu'on enlève : c'est ce qui permet d'expliquer un chiffre qui a changé.",
      ex(TETE2 + 'livraisons = pd.concat([livraisons, livraisons.tail(1)])\nen_double = livraisons[livraisons["livraison"].duplicated()]["livraison"].tolist()\npropre = livraisons.drop_duplicates("livraison")\nnb_propre = len(propre)\n',
         "Juste : L08 était en double.", noms=["en_double", "nb_propre"])),
    X(5, "Moyen", "Une dimension avec une clé en double",
      "Quelqu'un a ajouté un client avec un client_id déjà pris (déjà écrit). Calculer cle_ok avec is_unique, puis nb_faits : le nombre de lignes de livraisons.merge(clients, on=\"client_id\").",
      "Regarder nb_faits : 10 au lieu de 8. Une clé en double dans la dimension multiplie les faits.",
      TETE2 + 'clients = pd.concat([clients, pd.DataFrame({"client_id": [2], "client": ["Durand Logistique"], "ville": ["Reims"]})])\n',
      TETE2 + 'clients = pd.concat([clients, pd.DataFrame({"client_id": [2], "client": ["Durand Logistique"], "ville": ["Reims"]})])\ncle_ok = clients["client_id"].is_unique\nnb_faits = len(livraisons.merge(clients, on="client_id"))\n',
      "Une clé en double ne fait aucune erreur : elle fausse les totaux en silence. C'est pour ça qu'on la contrôle à chaque chargement.",
      ex(TETE2 + 'clients = pd.concat([clients, pd.DataFrame({"client_id": [2], "client": ["Durand Logistique"], "ville": ["Reims"]})])\ncle_ok = clients["client_id"].is_unique\nnb_faits = len(livraisons.merge(clients, on="client_id"))\n',
         "Juste : 3 livraisons de Champagne Durand se retrouvent aussi chez Durand Logistique.", noms=["cle_ok", "nb_faits"])),
    X(6, "Défi", "L'entrepôt complet, contrôlé",
      "À partir de l'export plat : la dimension clients (client, ville_client, client_id à partir de 1), la table faits (livraison, jour, client_id, poids, retard), "
      "puis les contrôles cle_ok (client_id unique) et grain_ok (aucune livraison en double), et enfin retard_ville : le retard moyen par ville, arrondi à 1 décimale, en dictionnaire.",
      "Reprendre la leçon 701, ajoute les deux contrôles de cette leçon, puis coller clients aux faits pour regrouper par ville_client.", TETE,
      TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
faits = export.merge(clients, on=["client", "ville_client"])[["livraison", "jour", "client_id", "poids", "retard"]]
cle_ok = clients["client_id"].is_unique
grain_ok = not faits["livraison"].duplicated().any()
retard_ville = faits.merge(clients, on="client_id").groupby("ville_client")["retard"].mean().round(1).to_dict()
''',
      "On a fait le travail d'un data engineer BI : ranger, contrôler, puis répondre.",
      ex(TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
faits = export.merge(clients, on=["client", "ville_client"])[["livraison", "jour", "client_id", "poids", "retard"]]
cle_ok = clients["client_id"].is_unique
grain_ok = not faits["livraison"].duplicated().any()
retard_ville = faits.merge(clients, on="client_id").groupby("ville_client")["retard"].mean().round(1).to_dict()
''', "Bravo : un entrepôt rangé, contrôlé, et qui répond.", noms=["cle_ok", "grain_ok", "retard_ville"],
         autres=[B(TETE + '''clients = export[["client", "ville_client"]].drop_duplicates().reset_index(drop=True)
clients["client_id"] = clients.index + 1
faits = export.merge(clients, on=["client", "ville_client"])[["livraison", "jour", "client_id", "poids", "retard"]]
cle_ok = clients["client_id"].is_unique
grain_ok = not faits["livraison"].duplicated().any()
retard_ville = faits.merge(clients, on="client_id").groupby("ville_client")["retard"].mean().round(1).to_dict()
''', ["retard_ville"])])),
]

LECONS = [L701, L702, L703]
EXOS = {701: S701, 702: S702, 703: S703}
SUJETS = {701: "Faits et dimensions", 702: "Schéma en étoile", 703: "Grain, clés uniques"}
