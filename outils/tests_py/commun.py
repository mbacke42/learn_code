"""Outils communs aux programmes qui écrivent et vérifient l'outil pytest (leçons 901 à 933).
Chaque leçon et chaque exercice sont joués avec le vrai pytest : la solution doit passer, le code de départ échouer."""
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ICI))
import moteur_pytest as mp  # noqa: E402

MODULE = "Outils"


def E(fr, morceaux=(), sans=""):
    return {"fr": fr, "morceaux": [list(m) for m in morceaux], "sans": sans}


def EXP(code, par_test):
    """Les explications rangées par la ligne où commence chaque test (on les écrit par nom de test)."""
    defs, err = mp.trouver_tests(code)
    assert err is None, err
    lignes = {d["nom"]: d["l"] for d in defs}
    assert set(par_test) == set(lignes), (sorted(par_test), sorted(lignes))
    return {str(lignes[n]): v for n, v in par_test.items()}


def ligne_test(code, nom):
    return {d["nom"]: d["l"] for d in mp.trouver_tests(code)[0]}[nom]


def D(avant, ligne, question, choix, bon):
    return {"avant": avant, "ligne": ligne, "question": question, "choix": [list(c) for c in choix], "bon": bon}


def ex(solution, bravo, **k):
    return {"tests_py": True, "solution": solution, "bravo": bravo, **k}


def C(code, trous, consigne, bravo):
    lignes = code.split("\n")
    out = []
    places, dernier = [], 0
    for n, mot, indice in trous:          # n : la ligne ; si le mot n'y est pas, on prend la suivante qui le contient
        if not (1 <= n <= len(lignes) and mot in lignes[n - 1]):
            n = next(k for k in range(max(dernier, 1), len(lignes) + 1) if mot in lignes[k - 1])
        dernier = n
        places.append((n, mot, indice))
    for n, mot, indice in sorted(places, key=lambda x: (x[0], lignes[x[0] - 1].find(x[1]))):
        lignes[n - 1] = lignes[n - 1].replace(mot, "___", 1)
        out.append({"ok": [mot], "indice": indice})
    return {"consigne": consigne, "code": "\n".join(lignes), "trous": out, "bravo": bravo}


def R(consigne, code, exercice):
    return {"consigne": consigne, "code": code, "exercice": exercice}


def X(titre, consigne, indice, code, solution, pourquoi, exercice):
    return {"titre": titre, "consigne": consigne, "indice": indice, "code": code, "solution": solution, "pourquoi": pourquoi, "exercice": exercice}


def lecon(id_, etape_titre, numero, titre, sujet, intro, deja, nouveau, code, explications, deviner, completer, reparer, ecrire, but=None):
    return {"id": id_, "module": MODULE, "etape": 0, "etape_titre": etape_titre, "langage": "pytest", "attente": "pytest lance les tests…", "pytest": {},
            "numero": numero, "titre": titre, "sujet": sujet, "intro": intro, "deja": deja, "nouveau": nouveau, "code": code, "explications": explications,
            "deviner": deviner, "completer": completer, "reparer": reparer, "ecrire": ecrire, "_but": but}


def verifier(L, EXOS):
    pb = []
    for l in L:
        r = mp.executer(l["code"])
        if r["erreur"]:
            pb.append((l["id"], "code", r["erreur"]["fr"]))
        lignes = {s["l"] for s in r["steps"]}
        if lignes != {int(k) for k in l["explications"]}:
            pb.append((l["id"], "explications", sorted(lignes), sorted(map(int, l["explications"]))))
        print(f"  {l['id']} : " + " | ".join(s["fr"][:70] for s in r["steps"]))
        c = l["completer"]
        rempli = c["code"]
        for t in c["trous"]:
            rempli = rempli.replace("___", t["ok"][0], 1)
        if rempli != l["code"]:
            pb.append((l["id"], "completer : une fois rempli, le code n'est pas celui de la leçon"))
        for i, rp in enumerate(l["reparer"]):
            e = rp["exercice"]
            ok = mp.corriger(e["solution"], e)["verdict"]
            ko = mp.corriger(rp["code"], e)["verdict"]
            if not ok["ok"]:
                pb.append((l["id"], f"reparer {i} solution", ok["t"]))
            if ko["ok"]:
                pb.append((l["id"], f"reparer {i} : le code de départ passe déjà"))
            print(f"  {l['id']} réparer {i + 1} : départ → {ko['t'][:110]}")
        e = l["ecrire"]["exercice"]
        v = mp.corriger(e["solution"], e)["verdict"]
        if not v["ok"]:
            pb.append((l["id"], "ecrire", v["t"]))
        if mp.corriger(l["code"], e)["verdict"]["ok"]:
            pb.append((l["id"], "ecrire : le code de la leçon passe déjà"))
        if l["ecrire"].get("code") is not None and mp.corriger(l["ecrire"]["code"], e)["verdict"]["ok"]:
            pb.append((l["id"], "ecrire : le code de départ passe déjà"))
        for j, x in enumerate(EXOS.get(l["id"], [])):
            e = x["exercice"]
            v = mp.corriger(x["solution"], e)["verdict"]
            if not v["ok"]:
                pb.append((l["id"], f"exo {j}", v["t"]))
            v2 = mp.corriger(x["code"], e)["verdict"]
            if v2["ok"]:
                pb.append((l["id"], f"exo {j} : le code de départ passe déjà"))
            print(f"  {l['id']} exo {j + 1} : départ → {v2['t'][:110]}")
        for q in l["deviner"]:
            assert 0 <= q["bon"] < len(q["choix"])
        b = l.get("_but")
        if b:
            for et in b["etapes"]:
                if et.get("ligne") and et["ligne"] not in lignes:
                    pb.append((l["id"], "but : la ligne n'est pas un test", et["ligne"]))
    return pb


def ecrire(L, EXOS, BUT_ETAPES):
    d = ICI / "lecons"
    buts = json.loads((d / "buts.json").read_text(encoding="utf-8"))
    for l in L:
        (d / f"lecon_{l['id']}.json").write_text(json.dumps({k: v for k, v in l.items() if k != "_but"}, ensure_ascii=False, indent=1), encoding="utf-8")
        ex_ = [{**x, "n": j + 1, "niveau": ["Échauffement", "Échauffement", "Entraînement", "Entraînement", "Entraînement", "Défi"][min(j, 5)]}
               for j, x in enumerate(EXOS.get(l["id"], []))]
        (d / f"exercices_{l['id']}.json").write_text(json.dumps(ex_, ensure_ascii=False, indent=1), encoding="utf-8")
        if l.get("_but"):
            buts[str(l["id"])] = l["_but"]
    (d / "buts.json").write_text(json.dumps(buts, ensure_ascii=False, indent=1), encoding="utf-8")
    p = json.loads((d / "parcours.json").read_text(encoding="utf-8"))
    ids = {l["id"] for l in L}
    p = [x for x in p if x["id"] not in ids]
    i = max(k for k, x in enumerate(p) if x["module"] == MODULE) + 1
    p[i:i] = [{"id": l["id"], "module": MODULE, "etape": 0, "etape_titre": l["etape_titre"], "but": BUT_ETAPES[l["etape_titre"]], "numero": 0,
               "titre": l["titre"], "sujet": l["sujet"]} for l in L]
    (d / "parcours.json").write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
