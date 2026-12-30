"""Outils communs aux programmes qui écrivent et vérifient les leçons d'ingénierie d'IA.
Chaque leçon est jouée avec le vrai moteur : le code doit tourner, chaque ligne jouée doit avoir son explication,
la solution de chaque exercice doit passer, et le code de départ des exercices doit échouer."""
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ICI))
import moteur  # noqa: E402

MODULE = "Ingénierie d'IA"


def E(fr, morceaux=(), sans=""):
    """L'explication d'une ligne."""
    return {"fr": fr, "morceaux": [list(m) for m in morceaux], "sans": sans}


def D(avant, ligne, question, choix, bon):
    """Une question « Deviner » : choix = [(réponse, ce qu'on dit si on la choisit), …]."""
    return {"avant": avant, "ligne": ligne, "question": question, "choix": [list(c) for c in choix], "bon": bon}


def att(attendus, bravo, affiche=(), requis=(), interdits=(), entrees=None, autres=(), erreurs=(), appels=()):
    """Un exercice vérifié par ses résultats."""
    e = {"entrees": entrees or {}, "attendus": attendus, "autres": list(autres), "affiche": list(affiche),
         "erreurs": list(erreurs), "bravo": bravo}
    if requis:
        e["requis"] = [list(r) for r in requis]
    if interdits:
        e["interdits"] = [list(r) for r in interdits]
    if appels:
        e["appels"] = [{"appel": a, "attendu": v} for a, v in appels]
    return e


def calc(solution, resultats, aides, bravo, contient=(), marge=1e-6):
    """Un exercice dont les résultats (des nombres) sont comparés à ceux de la solution."""
    return {"calcul": True, "solution": solution, "resultats": list(resultats), "aides": aides, "bravo": bravo,
            "contient": [list(c) for c in contient], "marge": marge}


def exo(titre, consigne, indice, solution, pourquoi, exercice, n, niveau="Moyen", code=None):
    return {"titre": titre, "consigne": consigne, "indice": indice, "code": code, "solution": solution,
            "pourquoi": pourquoi, "exercice": exercice, "n": n, "niveau": niveau}


def valeurs(code, noms):
    """Les valeurs que prend le code pour ces variables : elles servent de réponses attendues."""
    moteur.MAX = 6000
    r = moteur.executer(code)
    assert not r["erreur"], r["erreur"]
    assert not r["trop"], ("trop d'étapes", code[:80])
    # comme l'appli, qui lit les réponses attendues dans un fichier JSON (un tuple y devient une liste)
    return json.loads(json.dumps({n: moteur.simple(r["_esp"][n]) for n in noms}, ensure_ascii=False))


def lancer(code):
    r = moteur.executer(code)
    return r


def appels(solution, exprs):
    """Les appels d'une fonction de l'élève, avec ce que renvoie la fonction de la solution."""
    moteur.MAX = 6000
    r = moteur.executer(solution)
    assert not r["erreur"], r["erreur"]
    esp = r["_esp"]
    return json.loads(json.dumps([(e, moteur.simple(eval(e, esp))) for e in exprs], ensure_ascii=False))


def A(solution, noms, bravo, **k):
    """Un exercice vérifié par ses résultats : les réponses attendues sont celles de la solution."""
    return att(valeurs(solution, noms), bravo, **k)


def F(solution, exprs, bravo, **k):
    """Un exercice où l'élève écrit une fonction : on l'appelle avec ces arguments."""
    return att({}, bravo, appels=appels(solution, exprs), **k)


def autre(solution, entrees, noms):
    """Un deuxième jeu de données, pour repérer un résultat écrit à la main."""
    code = solution
    for nom, v in entrees.items():
        lignes = code.split("\n")
        for i, l in enumerate(lignes):
            if l.startswith(nom + " = "):
                lignes[i] = f"{nom} = {v!r}"
                break
        code = "\n".join(lignes)
    return {"entrees": entrees, "attendus": valeurs(code, noms)}


def verifier(L, EXOS):
    pb = []
    for l in L:
        moteur.MAX = int(l.get("etapes_max", 600))       # comme l'appli : la leçon peut autoriser plus d'étapes
        if l.get("type") == "projet":
            e = l["ecrire"]["exercice"]
            v = moteur.corriger(e["solution"] if "solution" in e else l["ecrire"]["solution"], e)["verdict"]
            if not v["ok"]:
                pb.append((l["id"], "projet", v["t"]))
            v2 = moteur.corriger(l["ecrire"].get("depart", "import ia"), e)["verdict"]
            if v2["ok"]:
                pb.append((l["id"], "projet : le code de départ passe déjà"))
            print(f"  {l['id']} projet : départ → {v2['t'][:120]}")
            continue
        r = lancer(l["code"])
        if r["erreur"]:
            pb.append((l["id"], "code", r["erreur"].get("fr") if isinstance(r["erreur"], dict) else r["erreur"]))
            continue
        lignes = {s["l"] for s in r["steps"]}
        if lignes != {int(k) for k in l["explications"]}:
            pb.append((l["id"], "explications", "jouées", sorted(lignes), "expliquées", sorted(map(int, l["explications"]))))
        print(f"  {l['id']} sortie : {r['sortie'][:160]!r}")
        c = l["completer"]
        rempli = c["code"]
        for t in c["trous"]:
            rempli = rempli.replace("___", t["ok"][0], 1)
        if rempli != l["code"]:
            pb.append((l["id"], "completer : une fois rempli, le code n'est pas celui de la leçon"))
        for i, rp in enumerate(l.get("reparer", [])):
            e = rp["exercice"]
            sol = e.get("solution_reparee") or l["code"]
            ok = moteur.corriger(sol, e)["verdict"]
            ko = moteur.corriger(rp["code"], e)["verdict"]
            if not ok["ok"]:
                pb.append((l["id"], f"reparer {i} solution", ok["t"]))
            if ko["ok"]:
                pb.append((l["id"], f"reparer {i} : le code de départ passe déjà"))
            print(f"  {l['id']} réparer {i + 1} : départ → {ko['t'][:120]}")
        e = l["ecrire"]["exercice"]
        sol = l["ecrire"]["solution"]
        v = moteur.corriger(sol, e)["verdict"]
        if not v["ok"]:
            pb.append((l["id"], "ecrire", v["t"]))
        v2 = moteur.corriger(l["code"], e)["verdict"]
        if v2["ok"]:
            pb.append((l["id"], "ecrire : le code de la leçon passe déjà"))
        print(f"  {l['id']} écrire, avec le code de la leçon → {v2['t'][:120]}")
        for j, x in enumerate(EXOS.get(l["id"], [])):
            ex = x["exercice"]
            v = moteur.corriger(x["solution"], ex)["verdict"]
            if not v["ok"]:
                pb.append((l["id"], f"exo {j}", v["t"]))
            v2 = moteur.corriger(x.get("code") or "import ia", ex)["verdict"]
            if v2["ok"]:
                pb.append((l["id"], f"exo {j} : le code de départ passe déjà"))
        for q in l.get("deviner", []):
            assert 0 <= q["bon"] < len(q["choix"]), (l["id"], q["question"])
    return pb


def ecrire(L, EXOS, PARCOURS):
    d = ICI / "lecons"
    for l in L:
        sortie = {k: v for k, v in l.items()}
        if sortie.get("type") != "projet":
            sortie["ecrire"] = {k: v for k, v in l["ecrire"].items() if k != "solution"}
            sortie["ecrire"]["exercice"] = {**l["ecrire"]["exercice"]}
            if "calcul" not in sortie["ecrire"]["exercice"]:
                sortie["ecrire"]["exercice"]["solution"] = l["ecrire"]["solution"]
            for rp in sortie.get("reparer", []):
                rp["exercice"].setdefault("solution", rp["exercice"].pop("solution_reparee", None) or l["code"])
        (d / f"lecon_{l['id']}.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
        if EXOS.get(l["id"]):
            (d / f"exercices_{l['id']}.json").write_text(json.dumps(EXOS[l["id"]], ensure_ascii=False, indent=1), encoding="utf-8")
    p = json.loads((d / "parcours.json").read_text(encoding="utf-8"))
    ids = {x["id"] for x in PARCOURS}
    p = [x for x in p if x["id"] not in ids] + PARCOURS
    (d / "parcours.json").write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
