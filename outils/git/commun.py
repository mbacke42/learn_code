"""Outils communs aux programmes qui écrivent et vérifient les leçons Git.
Chaque exercice est joué avec le vrai Git : la solution doit passer, le code de départ doit échouer."""
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ICI))
import moteur_git as mg

MODULE = "Outils"


def ex(solution, bravo, **k):
    return {"git": True, "solution": solution, "bravo": bravo, **k}


def lecon(etape, **k):
    return {"id": k["id"], "module": MODULE, "etape": etape, "langage": "git", "attente": "Git répond…", "git": k.pop("git", {}), **k}


def config(l, e=None):
    c = dict(l.get("git") or {})
    if e:
        c.update({k: e[k] for k in ("preparer", "fichiers", "dossier") if k in e})
    return c


def verifier(L, EXOS):
    pb = []
    for l in L:
        r, _ = mg.executer(l["code"], config(l))
        if r["erreur"] and not l.get("plante"):
            pb.append((l["id"], "code", r["erreur"]["fr"]))
        lignes = {s["l"] for s in r["steps"]}
        if lignes != {int(k) for k in l["explications"]}:
            pb.append((l["id"], "explications", sorted(lignes), sorted(map(int, l["explications"]))))
        c = l["completer"]
        rempli = c["code"]
        for t in c["trous"]:
            rempli = rempli.replace("___", t["ok"][0], 1)
        r, _ = mg.executer(rempli, config(l))
        if r["erreur"]:
            pb.append((l["id"], "completer", r["erreur"]["fr"]))
        for i, rp in enumerate(l.get("reparer", [])):
            e = rp["exercice"]
            ok = mg.corriger(e["solution"], e, config(l))["verdict"]
            ko = mg.corriger(rp["code"], e, config(l))["verdict"]
            if not ok["ok"]:
                pb.append((l["id"], f"reparer {i} solution", ok["t"]))
            if ko["ok"]:
                pb.append((l["id"], f"reparer {i} : le code de départ passe déjà"))
            print(f"  {l['id']} réparer {i + 1} : départ → {ko['t'][:130]}")
        if l.get("ecrire"):
            e = l["ecrire"]["exercice"]
            v = mg.corriger(e["solution"], e, config(l))["verdict"]
            if not v["ok"]:
                pb.append((l["id"], "ecrire", v["t"]))
            v2 = mg.corriger(l["code"], e, config(l))["verdict"]
            if v2["ok"] and not l.get("type") == "projet" and not e.get("de_memoire"):
                pb.append((l["id"], "ecrire : le code de la leçon passe déjà"))
            print(f"  {l['id']} écrire, avec le code de la leçon → {v2['t'][:130]}")
        for j, x in enumerate(EXOS.get(l["id"], [])):
            e = x["exercice"]
            v = mg.corriger(x["solution"], e, config(l))["verdict"]
            if not v["ok"]:
                pb.append((l["id"], f"exo {j}", v["t"]))
            v2 = mg.corriger(x.get("code") or "git status", e, config(l))["verdict"]
            if v2["ok"]:
                pb.append((l["id"], f"exo {j} : le code de départ passe déjà"))
            print(f"  {l['id']} exo {j + 1} : départ → {v2['t'][:130]}")
            for q, t in e.get("pieges", []):
                v3 = mg.corriger(q, e, config(l))["verdict"]
                if v3["t"] != t:
                    pb.append((l["id"], f"exo {j} piège non reconnu", v3["t"]))
        for q in l.get("deviner", []):
            assert 0 <= q["bon"] < len(q["choix"])
    return pb


def ecrire(L, EXOS, PARCOURS, etape, titre, but, apres):
    """Écrit les leçons et leurs exercices, et les range dans le parcours juste après la leçon « apres »."""
    for l in L:
        (ICI / "lecons" / f"lecon_{l['id']}.json").write_text(json.dumps(l, ensure_ascii=False, indent=1), encoding="utf-8")
        ex_ = [{**x, "code": x.get("code"), "n": j + 1, "niveau": "Missions" if l.get("type") == "projet" else ["Échauffement", "Entraînement", "Défi"][min(j, 2)]} for j, x in enumerate(EXOS.get(l["id"], []))]
        (ICI / "lecons" / f"exercices_{l['id']}.json").write_text(json.dumps(ex_, ensure_ascii=False, indent=1), encoding="utf-8")
    p = ICI / "lecons" / "parcours.json"
    ids = {x["id"] for x in PARCOURS}
    P = [x for x in json.loads(p.read_text(encoding="utf-8")) if x["id"] not in ids]
    i = max(k for k, x in enumerate(P) if x["id"] == apres) + 1
    P[i:i] = [{"id": x["id"], "module": MODULE, "etape": etape, "etape_titre": titre, "but": but, "numero": k + 1, "titre": x["titre"], "sujet": x["sujet"],
               **({"conseil": x["conseil"]} if x.get("conseil") else {})} for k, x in enumerate(PARCOURS)]
    p.write_text(json.dumps(P, ensure_ascii=False, indent=2), encoding="utf-8")
    import sys as _s; _s.path.insert(0, str(ICI / "outils" / "modules"))
    from modules import reorganiser; reorganiser(False)   # range les modules et les étapes (Outils, Ingénierie de données)
    print("écrit :", [l["id"] for l in L])
