"""Range les leçons dans les modules et les étapes, dans le bon ordre.

- « Outils » : Git, Docker et FastAPI, qui servent dans tous les métiers de la data.
- « Ingénierie de données » : SQL, modélisation, qualité, formats, pipelines ETL, orchestration, puis PySpark.

Le parcours est rangé d'après les titres d'étapes ci-dessous, et chaque leçon reçoit son module, son numéro d'étape et
son numéro dans l'étape. Les textes qui citaient une étape par son ancien numéro la citent par son titre.
Le programme peut être relancé autant de fois qu'on veut : lance-le après chaque générateur de leçons.

Lance depuis la racine du projet : python outils/modules/modules.py
"""
import json
import pathlib

ICI = pathlib.Path(__file__).resolve().parents[2]
D = ICI / "lecons"

MODULES = ["Fondements Python pour la data", "Machine learning", "Réseaux de neurones", "Outils", "Ingénierie de données", "Ingénierie d'IA"]

ETAPES = {
    "Outils": ["Terminal : se repérer", "Terminal : gérer ses fichiers", "Terminal : lire et chercher", "Terminal : enchaîner les commandes",
               "Terminal : scripts et environnement",
               "Git : premiers pas", "Git : voir et défaire", "Git : les branches et GitHub",
               "Docker : image et conteneur", "Docker : écrire un Dockerfile", "Docker : ports, variables et volumes",
               "Docker : mettre un modèle en service", "Docker Compose : plusieurs services ensemble", "Docker : bonnes pratiques",
               "Construire une API",
               "pytest : premiers tests", "pytest : bien tester", "pytest : tester sans se répéter", "pytest : tester un projet data"],
    "Ingénierie de données": ["SQL", "Modéliser les données", "La qualité des données", "Formats et stockage",
                              "Les pipelines ETL", "Orchestrer un pipeline", "PySpark : les bases", "PySpark : regrouper et aller vite"],
}
RENOMMER = {("PySpark", "Les bases"): "PySpark : les bases", ("PySpark", "Regrouper et aller vite"): "PySpark : regrouper et aller vite"}

# Dans « Outils », chaque outil a sa page dans la bande de gauche, et se débloque indépendamment des autres.
GROUPES = {"Terminal : se repérer": "Terminal", "Terminal : gérer ses fichiers": "Terminal", "Terminal : lire et chercher": "Terminal",
           "Terminal : enchaîner les commandes": "Terminal", "Terminal : scripts et environnement": "Terminal",
           "Git : premiers pas": "Git", "Git : voir et défaire": "Git", "Git : les branches et GitHub": "Git",
           "Docker : image et conteneur": "Docker", "Docker : écrire un Dockerfile": "Docker", "Docker : ports, variables et volumes": "Docker",
           "Docker : mettre un modèle en service": "Docker", "Docker Compose : plusieurs services ensemble": "Docker", "Docker : bonnes pratiques": "Docker",
           "Construire une API": "FastAPI",
           "pytest : premiers tests": "pytest", "pytest : bien tester": "pytest", "pytest : tester sans se répéter": "pytest", "pytest : tester un projet data": "pytest"}
ORDRE_GROUPES = ["Terminal", "Git", "Docker", "FastAPI", "pytest"]
PASTILLES = {441: "fais d'abord FastAPI"}

CONSEILS = {411: None, 471: "les Fondements suffisent : Git sert dès ton premier projet",
            301: "les Fondements et l'étape SQL"}

IMG, DF, PORTS, COMP = "« Docker : image et conteneur »", "« Docker : écrire un Dockerfile »", "« Docker : ports, variables et volumes »", "« PySpark : les bases »"
TEXTES = {
    421: [("(étape 2)", f"(étape {IMG})")],
    431: [("(étape 2)", f"(étape {IMG})")],
    432: [("(étape 3)", f"(étape {DF})"), ("(étape 2)", f"(étape {IMG})")],
    434: [("(étape 3)", f"(étape {DF})")],
    451: [("(étape 4)", f"(étape {PORTS})")],
    452: [("(étape 3)", f"(étape {DF})")],
    461: [("(étape 3)", f"(étape {DF})"), ("(étape 4)", f"(étape {PORTS})")],
    462: [("surtout Compose (étape 6)", "surtout Compose")],
    302: [("Tu le verras à l'étape 2.", "Tu le verras à l'étape « PySpark : regrouper et aller vite ».")],
    305: [("l'étape 1 de PySpark est terminée", f"l'étape {COMP} est terminée")],
    310: [("comme à l'étape 1 (", f"comme à l'étape {COMP} (")],
    308: [("les requêtes SQL du module Ingénierie de données", "les requêtes SQL de l'étape « SQL »")],
    311: [("(leçon 5 du module Ingénierie de données)", "(étape « SQL », leçon « Comment comparer une ligne à ses voisines ? »)")],
}


def _lire(f):
    return json.loads(f.read_text(encoding="utf-8"))


def _ecrire(f, v, indent):
    t = json.dumps(v, ensure_ascii=False, indent=indent)
    if not f.exists() or f.read_text(encoding="utf-8") != t:
        f.write_text(t, encoding="utf-8")


def reorganiser(bavard=True):
    p = _lire(D / "parcours.json")
    for x in p:
        x["etape_titre"] = RENOMMER.get((x["module"], x.get("etape_titre")), x.get("etape_titre"))
        for m, titres in ETAPES.items():
            if x["etape_titre"] in titres:
                x["module"] = m
        if x["id"] in CONSEILS:
            if CONSEILS[x["id"]]:
                x["conseil"] = CONSEILS[x["id"]]
            else:
                x.pop("conseil", None)
    inconnus = {x["module"] for x in p} - set(MODULES)
    assert not inconnus, f"modules inconnus : {inconnus}"
    ordre_mod = {m: i for i, m in enumerate(MODULES)}
    rang = {x["id"]: i for i, x in enumerate(p)}

    def cle(x):
        titres = ETAPES.get(x["module"])
        e = titres.index(x["etape_titre"]) if titres else x["etape"]
        return (ordre_mod[x["module"]], e, rang[x["id"]])

    for x in p:
        if x["module"] == "Outils":
            x["groupe"] = GROUPES[x["etape_titre"]]
        else:
            x.pop("groupe", None)
            x.pop("etape_groupe", None)
        if x["id"] in PASTILLES:
            x["pastille"] = PASTILLES[x["id"]]

    def cle(x):
        titres = ETAPES.get(x["module"])
        e = titres.index(x["etape_titre"]) if titres else x["etape"]
        g = ORDRE_GROUPES.index(x["groupe"]) if x.get("groupe") else 0
        return (ordre_mod[x["module"]], g, e, rang[x["id"]])

    p.sort(key=cle)
    compte = {}
    for x in p:
        titres = ETAPES.get(x["module"])
        if titres:
            x["etape"] = titres.index(x["etape_titre"]) + 1
        k = (x["module"], x["etape"])
        compte[k] = compte.get(k, 0) + 1
        x["numero"] = compte[k]
    vus = {}
    for x in p:
        if x.get("groupe"):
            ets = vus.setdefault(x["groupe"], [])
            if x["etape"] not in ets:
                ets.append(x["etape"])
            x["etape_groupe"] = ets.index(x["etape"]) + 1
    _ecrire(D / "parcours.json", p, 2)

    par_id = {x["id"]: x for x in p}
    for x in p:
        f = D / f"lecon_{x['id']:02d}.json"
        if not f.exists():
            continue
        brut = f.read_text(encoding="utf-8")
        indent = 1 if brut.startswith("{\n \"") else 2
        for a, b in TEXTES.get(x["id"], []):
            brut = brut.replace(json.dumps(a, ensure_ascii=False)[1:-1], json.dumps(b, ensure_ascii=False)[1:-1])
        l = json.loads(brut)
        l["module"], l["etape"], l["numero"] = x["module"], x["etape"], x["numero"]
        _ecrire(f, l, indent)

    lex = D / "lexique.json"
    if lex.exists():
        fiches = _lire(lex)
        for fiche in fiches:
            for v in fiche.get("lecons", []) or []:
                if isinstance(v, dict) and v.get("id") in par_id:
                    v["module"] = par_id[v["id"]]["module"]
        _ecrire(lex, fiches, 2)
    if bavard:
        for m in MODULES:
            ls = [x for x in p if x["module"] == m]
            print(f"{m} : {len(ls)} leçons, {len({x['etape'] for x in ls})} étapes")


if __name__ == "__main__":
    reorganiser()
