"""Outils communs aux programmes qui écrivent et vérifient les leçons Terminal (801 à 843).
Chaque leçon et chaque exercice sont joués avec le vrai moteur du terminal : la solution doit passer, le code de départ échouer."""
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ICI))
import moteur_terminal as mt  # noqa: E402

MODULE = "Outils"

# Le dossier personnel de départ, le même dans presque toutes les leçons
BASE = {
    "projet_livraisons/donnees/livraisons.csv": "@donnees/entrepot/livraisons.csv",
    "projet_livraisons/donnees/clients.csv": "@donnees/entrepot/clients.csv",
    "projet_livraisons/donnees/export_tms.csv": "@donnees/entrepot/export_tms.csv",
    "projet_livraisons/analyse.py": "import pandas as pd\n\nlivraisons = pd.read_csv(\"donnees/livraisons.csv\")\nprint(livraisons[\"retard\"].mean())\n",
    "projet_livraisons/README.md": "# Projet livraisons\n\nAnalyse des retards des dépôts de Reims et Tagnon.\n",
    "Telechargements/export_mardi.csv": "@donnees/entrepot/jours/2026-12-01.csv",
    "Telechargements/export_mercredi.csv": "@donnees/entrepot/jours/2026-12-02.csv",
    "Telechargements/facture_decembre.pdf": "(une facture)\n",
    "Telechargements/photo_camion.jpg": "(une photo)\n",
    "Telechargements/notes.txt": "appeler le dépôt de Tagnon\nvérifier les retards de Marc\n",
}


def E(fr, morceaux=(), sans=""):
    return {"fr": fr, "morceaux": [list(m) for m in morceaux], "sans": sans}


def D(avant, ligne, question, choix, bon):
    return {"avant": avant, "ligne": ligne, "question": question, "choix": [list(c) for c in choix], "bon": bon}


def ex(solution, bravo, **k):
    return {"terminal": True, "solution": solution, "bravo": bravo, **k}


def C(code, trous, consigne, bravo):
    """trous = [(numéro de ligne, mot, indice)] : le premier mot trouvé sur la ligne devient ___."""
    lignes = code.split("\n")
    out = []
    for n, mot, indice in sorted(trous, key=lambda x: x[0]):
        assert mot in lignes[n - 1], (n, mot, lignes[n - 1])
        lignes[n - 1] = lignes[n - 1].replace(mot, "___", 1)
        out.append({"ok": [mot], "indice": indice})
    return {"consigne": consigne, "code": "\n".join(lignes), "trous": out, "bravo": bravo}


def R(consigne, code, exercice):
    return {"consigne": consigne, "code": code, "exercice": exercice}


def X(titre, consigne, indice, solution, pourquoi, exercice, code=None):
    return {"titre": titre, "consigne": consigne, "indice": indice, "code": code, "solution": solution, "pourquoi": pourquoi, "exercice": exercice}


def lecon(id_, etape_titre, numero, titre, sujet, intro, deja, nouveau, code, explications, deviner, completer, reparer, ecrire, terminal=None, but=None):
    return {"id": id_, "module": MODULE, "etape": 0, "etape_titre": etape_titre, "langage": "terminal", "attente": "Le terminal répond…",
            "terminal": terminal if terminal is not None else {"arbre": BASE}, "numero": numero, "titre": titre, "sujet": sujet, "intro": intro,
            "deja": deja, "nouveau": nouveau, "code": code, "explications": explications, "deviner": deviner, "completer": completer,
            "reparer": reparer, "ecrire": ecrire, "_but": but}


def config(l):
    return dict(l.get("terminal") or {})


def verifier(L, EXOS):
    pb = []
    for l in L:
        r, _ = mt.executer(l["code"], config(l))
        if r["erreur"]:
            pb.append((l["id"], "code", r["erreur"]["fr"]))
        lignes = {s["l"] for s in r["steps"]}
        if lignes != {int(k) for k in l["explications"]}:
            pb.append((l["id"], "explications", "jouées", sorted(lignes), "expliquées", sorted(map(int, l["explications"]))))
        print(f"  {l['id']} sortie : {r['sortie'][:150]!r}")
        c = l["completer"]
        rempli = c["code"]
        for t in c["trous"]:
            rempli = rempli.replace("___", t["ok"][0], 1)
        if rempli != l["code"]:
            pb.append((l["id"], "completer : une fois rempli, le code n'est pas celui de la leçon"))
        for i, rp in enumerate(l["reparer"]):
            e = rp["exercice"]
            ok = mt.corriger(e["solution"], e, config(l))["verdict"]
            ko = mt.corriger(rp["code"], e, config(l))["verdict"]
            if not ok["ok"]:
                pb.append((l["id"], f"reparer {i} solution", ok["t"]))
            if ko["ok"]:
                pb.append((l["id"], f"reparer {i} : le code de départ passe déjà"))
            print(f"  {l['id']} réparer {i + 1} : départ → {ko['t'][:120]}")
        e = l["ecrire"]["exercice"]
        v = mt.corriger(e["solution"], e, config(l))["verdict"]
        if not v["ok"]:
            pb.append((l["id"], "ecrire", v["t"]))
        v2 = mt.corriger(l["code"], e, config(l))["verdict"]
        if v2["ok"]:
            pb.append((l["id"], "ecrire : le code de la leçon passe déjà"))
        for j, x in enumerate(EXOS.get(l["id"], [])):
            e = x["exercice"]
            v = mt.corriger(x["solution"], e, config(l))["verdict"]
            if not v["ok"]:
                pb.append((l["id"], f"exo {j}", v["t"]))
            v2 = mt.corriger(x.get("code") or "pwd", e, config(l))["verdict"]
            if v2["ok"]:
                pb.append((l["id"], f"exo {j} : le code de départ passe déjà"))
            for q, t in e.get("pieges", []):
                v3 = mt.corriger(q, e, config(l))["verdict"]
                if v3["t"] != t:
                    pb.append((l["id"], f"exo {j} piège non reconnu", v3["t"]))
        for q in l["deviner"]:
            assert 0 <= q["bon"] < len(q["choix"]), (l["id"], q["question"])
        b = l.get("_but")
        if b:
            for et in b["etapes"]:
                if et.get("ligne") and et["ligne"] not in lignes:
                    pb.append((l["id"], "but : la ligne n'est pas jouée", et["ligne"]))
    return pb


def ecrire(L, EXOS, BUT_ETAPES):
    d = ICI / "lecons"
    buts = json.loads((d / "buts.json").read_text(encoding="utf-8"))
    for l in L:
        sortie = {k: v for k, v in l.items() if k != "_but"}
        (d / f"lecon_{l['id']}.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
        ex_ = [{**x, "n": j + 1, "niveau": ["Échauffement", "Échauffement", "Entraînement", "Entraînement", "Entraînement", "Défi"][min(j, 5)]}
               for j, x in enumerate(EXOS.get(l["id"], []))]
        (d / f"exercices_{l['id']}.json").write_text(json.dumps(ex_, ensure_ascii=False, indent=1), encoding="utf-8")
        if l.get("_but"):
            buts[str(l["id"])] = l["_but"]
    (d / "buts.json").write_text(json.dumps(buts, ensure_ascii=False, indent=1), encoding="utf-8")
    p = json.loads((d / "parcours.json").read_text(encoding="utf-8"))
    ids = {l["id"] for l in L}
    p = [x for x in p if x["id"] not in ids]
    i = next(k for k, x in enumerate(p) if x["module"] == MODULE)
    p[i:i] = [{"id": l["id"], "module": MODULE, "etape": 0, "etape_titre": l["etape_titre"], "but": BUT_ETAPES[l["etape_titre"]], "numero": 0,
               "titre": l["titre"], "sujet": l["sujet"]} for l in L]
    (d / "parcours.json").write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
