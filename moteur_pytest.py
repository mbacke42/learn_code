"""Les leçons de tests : lance le vrai pytest sur le code de l'élève et rend le résultat de chaque test, pour le dessin.

Le code (la fonction et ses tests, dans un seul fichier) est écrit dans un dossier temporaire, puis pytest le lance dans un
processus à part, depuis la racine du projet (pour que "donnees/…" marche). Un petit greffon note chaque test : réussi ou échoué,
le message de pytest, et pour un assert « obtenu » et « attendu ».

Les exercices « attrape les bugs » rejouent les tests de l'élève sur des versions cassées de la fonction (des mutants) :
les tests doivent passer sur la bonne version et échouer sur chaque version cassée.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))

GREFFON = r'''
import json, os
RES = {"tests": [], "collecte": []}

def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        crash = getattr(getattr(report, "longrepr", None), "reprcrash", None)
        texte = ""
        if report.outcome == "failed":
            try:
                texte = report.longreprtext
            except Exception:
                texte = str(report.longrepr)
        RES["tests"].append({"id": report.nodeid, "issue": report.outcome, "phase": report.when,
                             "message": crash.message if crash else "", "ligne": crash.lineno if crash else None, "texte": texte[-3000:]})

def pytest_collectreport(report):
    if report.outcome == "failed":
        RES["collecte"].append({"id": report.nodeid, "texte": str(report.longrepr)[-3000:]})

def pytest_sessionfinish(session, exitstatus):
    with open(os.environ["APPLI_RAPPORT"], "w", encoding="utf-8") as f:
        json.dump(RES, f)
'''


def trouver_tests(code):
    """Les fonctions de test du fichier, avec la ligne où elles commencent (décorateur compris)."""
    try:
        arbre = ast.parse(code)
    except SyntaxError as e:
        return None, e
    res = []
    for n in arbre.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
            debut = min([d.lineno for d in n.decorator_list] + [n.lineno])
            res.append({"nom": n.name, "l": debut, "def": n.lineno, "fin": n.end_lineno})
    return res, None


def lancer(fichiers, delai=40):
    """Lance pytest une seule fois sur plusieurs fichiers {nom: code}. Renvoie (rapport, sortie)."""
    tmp = tempfile.mkdtemp(prefix="tests_")
    try:
        for nom, code in fichiers.items():
            with open(os.path.join(tmp, nom), "w", encoding="utf-8") as f:
                f.write(code)
        with open(os.path.join(tmp, "appli_rapport.py"), "w", encoding="utf-8") as f:
            f.write(GREFFON)
        with open(os.path.join(tmp, "pytest.ini"), "w", encoding="utf-8") as f:
            f.write("[pytest]\n")
        rapport = os.path.join(tmp, "rapport.json")
        env = dict(os.environ)
        env["APPLI_RAPPORT"] = rapport
        env["PYTHONPATH"] = os.pathsep.join([tmp, ICI, os.path.join(ICI, "bibliotheque")])
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        cmd = [sys.executable, "-m", "pytest", *[os.path.join(tmp, n) for n in fichiers], "-q", "-p", "appli_rapport", "-p", "no:cacheprovider",
               "-c", os.path.join(tmp, "pytest.ini"), "--rootdir", tmp, "--color=no", "-o", "console_output_style=classic", "--tb=short"]
        try:
            p = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, encoding="utf-8", timeout=delai, env=env)
        except subprocess.TimeoutExpired:
            return None, "Les tests tournaient encore après 40 secondes : une boucle sans fin ?"
        sortie = (p.stdout + p.stderr).replace(tmp + os.sep, "").replace(tmp, "")
        if not os.path.exists(rapport):
            return None, sortie
        with open(rapport, encoding="utf-8") as f:
            return json.load(f), sortie
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def obtenu_attendu(message):
    """« assert 0.789 == 0.8 » donne (0.789, 0.8) ; sinon (None, None)."""
    m = re.match(r"^(?:AssertionError: )?assert (.+?) (==|!=|<=|>=|<|>|in|not in|is|is not) (.+?)$", (message or "").split("\n")[0])
    if not m:
        return None, None, None
    return m.group(1)[:120], m.group(3)[:120], m.group(2)


def nom_court(id_):
    return id_.split("::", 1)[1] if "::" in id_ else id_


def resume_tests(rap, tests_def):
    """Les résultats rangés dans l'ordre du fichier, regroupés par fonction de test."""
    par_nom = {}
    for t in rap["tests"]:
        n = nom_court(t["id"])
        base, _, param = n.partition("[")
        o, a, op = obtenu_attendu(t["message"])
        par_nom.setdefault(base, []).append({"nom": n, "param": param[:-1] if param else "", "ok": t["issue"] == "passed",
                                             "message": t["message"][:400] if t["issue"] != "passed" else "", "obtenu": o, "attendu": a, "op": op,
                                             "phase": t["phase"], "ligne": t["ligne"]})
    res = []
    for d in tests_def:
        for r in par_nom.get(d["nom"], []):
            res.append({**r, "fonction": d["nom"], "l": d["l"]})
    return res


def expliquer(groupe):
    nom = groupe[0]["fonction"]
    ok = [g for g in groupe if g["ok"]]
    if len(groupe) > 1:
        return (f"{nom} a tourné {len(groupe)} fois, une par cas : {len(ok)} réussi{'s' if len(ok) > 1 else ''}"
                + (f", {len(groupe) - len(ok)} échoué{'s' if len(groupe) - len(ok) > 1 else ''}." if len(ok) < len(groupe) else "."))
    g = groupe[0]
    if g["ok"]:
        return f"{nom} réussit : chaque assert était vrai."
    if g["obtenu"] is not None:
        return f"{nom} échoue : on a obtenu {g['obtenu']}, alors que le test attendait {g['attendu']}."
    if "DID NOT RAISE" in g["message"]:
        return f"{nom} échoue : pytest.raises attendait une erreur ({g['message'].split()[-1]}), mais la fonction n'en a levé aucune."
    if g["phase"] == "setup":
        return f"{nom} n'a même pas pu commencer : sa préparation (une fixture) a planté. {g['message'][:160]}"
    return f"{nom} échoue : {g['message'][:200]}"


def nettoyer_sortie(s):
    s = re.sub(r"(?:\.\./)*\.\.(?=test_)", "", s)
    lignes = [l for l in s.splitlines() if not l.startswith(("rootdir:", "configfile:", "plugins:", "cachedir:"))]
    return "\n".join(lignes).strip()


def executer(code, config=None, leger=False):
    config = config or {}
    r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "tests_py": True}
    defs, err = trouver_tests(code)
    if err is not None:
        r["erreur"] = {"type": "SyntaxError", "ligne": err.lineno, "fr": f"Python ne comprend pas la ligne {err.lineno} : {err.msg}. "
                       "Regarde les parenthèses, les deux-points et l'indentation.", "msg": err.msg}
        return r
    if not defs:
        r["erreur"] = {"type": "Tests", "ligne": 1, "fr": "pytest n'a trouvé aucun test : une fonction de test doit commencer par test_ (par exemple def test_retard():).",
                       "msg": "no tests ran"}
        return r
    rap, sortie = lancer({"test_eleve.py": code})
    r["sortie"] = nettoyer_sortie(sortie) + "\n"
    if rap is None:
        r["erreur"] = {"type": "Tests", "ligne": 1, "fr": "pytest n'a pas pu tourner.", "msg": sortie[-300:], "brut": sortie[-1500:]}
        return r
    if rap["collecte"]:
        texte = rap["collecte"][0]["texte"]
        m = re.search(r"test_eleve\.py:(\d+)", texte)
        derniere = [l for l in texte.splitlines() if l.startswith("E ")]
        r["erreur"] = {"type": "Tests", "ligne": int(m.group(1)) if m else 1,
                       "fr": "Le fichier plante avant même de lancer les tests : " + (derniere[-1][2:].strip() if derniere else "regarde le message."),
                       "msg": (derniere[-1][2:].strip() if derniere else "")[:200], "brut": texte[-1500:]}
        return r
    tests = resume_tests(rap, defs)
    total = {"ok": sum(t["ok"] for t in tests), "ko": sum(not t["ok"] for t in tests)}
    vus = []
    for d in defs:
        groupe = [t for t in tests if t["fonction"] == d["nom"]]
        if not groupe:
            continue
        vus.append(d["nom"])
        if leger:
            r["steps"].append({"l": d["l"]})
            continue
        etat = {"t": "tests", "tests": tests, "courant": d["nom"], "faits": list(vus), "bilan": total}
        r["steps"].append({"l": d["l"], "fin": d["fin"], "vars": {}, "calc": None, "note": None, "boucles": [], "out": r["sortie"], "fn": None,
                           "fr": expliquer(groupe), "morceaux": [], "partie": d["nom"], "tamis": etat, "nouveau": "",
                           **({"erreur": True} if not all(g["ok"] for g in groupe) else {})})
    return r


# ---------- corriger ----------
def remplacer_fonction(code, nom, nouveau):
    """Remplace la définition de la fonction nom par le code nouveau (une autre version de la même fonction)."""
    arbre = ast.parse(code)
    for n in arbre.body:
        if isinstance(n, ast.FunctionDef) and n.name == nom:
            lignes = code.split("\n")
            debut = min([d.lineno for d in n.decorator_list] + [n.lineno]) - 1
            return "\n".join(lignes[:debut] + nouveau.rstrip("\n").split("\n") + lignes[n.end_lineno:])
    return None


def corriger(code, ex, config=None):
    def rep(r, ok, t, **plus):
        r["verdict"] = {"ok": ok, "t": t}
        if plus.get("mutants") is not None and r["steps"]:
            for s in r["steps"]:
                s["tamis"]["mutants"] = plus["mutants"]
        return r
    r = executer(code, config)
    if r["erreur"]:
        return rep(r, False, "Le fichier ne tourne pas : corrige l'erreur d'abord.")
    for motif, t in ex.get("requis", []):
        if not re.search(motif, code, re.M):
            return rep(r, False, t)
    for motif, t in ex.get("interdits", []):
        if re.search(motif, code, re.M):
            return rep(r, False, t)
    tests = [t for s in r["steps"][:1] for t in s["tamis"]["tests"]]
    n_tests = len(tests)
    mini = ex.get("min_tests", 1)
    if n_tests < mini:
        return rep(r, False, f"Il faut au moins {mini} cas testés : tu en as {n_tests}.")
    rates = [t for t in tests if not t["ok"]]
    if rates and not ex.get("echecs_attendus"):
        t = rates[0]
        return rep(r, False, f"{t['nom']} échoue" + (f" : obtenu {t['obtenu']}, attendu {t['attendu']}." if t["obtenu"] is not None else f" : {t['message'][:160]}"))
    if ex.get("echecs_attendus") is not None:
        noms = sorted({t["fonction"] for t in rates})
        if noms != sorted(ex["echecs_attendus"]):
            return rep(r, False, f"On attend que seuls ces tests échouent : {', '.join(ex['echecs_attendus'])}. Chez toi : {', '.join(noms) or 'aucun'}.")
    if ex.get("caches") or ex.get("mutants"):
        fichiers = {}
        if ex.get("caches"):
            fichiers["test_cache.py"] = code + "\n\n" + ex["caches"]
        nom = ex.get("fonction")
        for i, m in enumerate(ex.get("mutants", [])):
            mc = remplacer_fonction(code, nom, m["code"])
            if mc is None:
                return rep(r, False, f"Garde la fonction {nom} dans ton fichier : tes tests doivent la tester.")
            fichiers[f"test_mutant_{i}.py"] = mc
        rap, sortie = lancer(fichiers)
        if rap is None:
            return rep(r, False, "Les essais cachés n'ont pas pu tourner : " + sortie[-200:])
        par_fichier = {}
        for t in rap["tests"]:
            par_fichier.setdefault(t["id"].split("::")[0], []).append(t["issue"] == "passed")
        for c in rap["collecte"]:
            par_fichier.setdefault(c["id"].split("::")[0], []).append(False)
        if ex.get("caches") and not all(par_fichier.get("test_cache.py", [False])):
            return rep(r, False, ex.get("aide_caches", "Ta fonction passe tes tests, mais pas tous les miens : relis la consigne, un cas n'est pas traité."))
        etat = []
        for i, m in enumerate(ex.get("mutants", [])):
            res = par_fichier.get(f"test_mutant_{i}.py", [])
            etat.append({"nom": m["nom"], "attrape": bool(res) and not all(res)})
        manques = [m for m in etat if not m["attrape"]]
        if manques:
            return rep(r, False, f"Tes tests passent sur la bonne fonction, mais ils laissent passer {len(manques)} version{'s' if len(manques) > 1 else ''} cassée{'s' if len(manques) > 1 else ''} : "
                       + " ; ".join(m["nom"] for m in manques) + ". Ajoute un test qui la ferait échouer.", mutants=etat)
        return rep(r, True, ex["bravo"], mutants=etat)
    return rep(r, True, ex["bravo"])
