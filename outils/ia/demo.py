"""Écrit static/contenus/ia_demo.json : les procédures et des déroulés réels de l'agent SQL,
pour les simulateurs « Recherche » et « Boucle d'agent ». Lancer : python3 outils/ia/demo.py"""
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ICI / "bibliotheque"))
import ia  # noqa: E402

llm = ia.LLM()
traces = []
for q in ["Quel est le retard moyen par ville ?", "Combien de livraisons ont eu du retard ?", "Quelle est la météo à Paris ?"]:
    messages, etapes = [{"role": "user", "content": q}], [{"qui": "question", "texte": q}]
    for tour in range(5):
        r = llm.repondre(messages=messages, outils=[ia.executer_sql])
        if r.outil is None:
            etapes.append({"qui": "final", "texte": r.texte, "jetons": r.jetons_entree + r.jetons_sortie, "cout": r.cout})
            break
        res = ia.executer_sql(**r.outil["arguments"])
        etapes.append({"qui": "outil", "texte": r.outil["arguments"]["requete"], "jetons": r.jetons_entree + r.jetons_sortie, "cout": r.cout})
        etapes.append({"qui": "resultat", "texte": json.dumps(res, ensure_ascii=False), "erreur": isinstance(res, dict)})
        messages += [{"role": "assistant", "content": "", "outil": r.outil}, {"role": "outil", "content": str(res)}]
    traces.append({"question": q, "etapes": etapes})
jeu = json.load(open(ICI / "donnees/ia/jeu_test.json", encoding="utf-8"))
sortie = {"procedures": ia.lire_procedures(), "traces": traces, "questions": jeu}
(ICI / "static/contenus/ia_demo.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(traces), "déroulés,", len(sortie["procedures"]), "procédures")
