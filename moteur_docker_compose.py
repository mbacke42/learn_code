"""Docker Compose pour le Docker simulé : compose.yaml, docker compose up / ps / logs / exec / stop / down,
le réseau du projet (chaque service est joignable par son nom) et les volumes nommés."""
import re
import shlex

NOMS = ("compose.yaml", "compose.yml", "docker-compose.yml", "docker-compose.yaml")


def lire(texte):
    """compose.yaml → dict, avec la ligne de début et de fin de chaque service."""
    import yaml
    try:
        doc = yaml.safe_load(texte) or {}
    except yaml.YAMLError as e:
        m = getattr(e, "problem_mark", None)
        raise ValueError(("Le fichier compose.yaml est mal indenté ou mal écrit" + (f" vers la ligne {m.line + 1}" if m else "") +
                          ". En YAML, l'indentation se fait avec des espaces (jamais de tabulation), et chaque niveau est décalé de deux espaces."),
                         f"yaml: {str(e).splitlines()[0]}", (m.line + 1) if m else None)
    if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict) or not doc["services"]:
        raise ValueError("Un fichier compose.yaml commence par services:, puis un bloc par service, décalé de deux espaces.",
                         "no service selected", 1)
    lignes = texte.split("\n")
    pos, dans = {}, False
    for i, l in enumerate(lignes, 1):
        if re.match(r"^services:\s*$", l):
            dans = True
            continue
        if dans and re.match(r"^\S", l):
            dans = False
        m = re.match(r"^  ([A-Za-z0-9_.-]+):\s*$", l) if dans else None
        if m:
            pos[m.group(1)] = [i, i]
        elif dans and pos and l.strip():
            pos[list(pos)[-1]][1] = i
    blocs = {}
    for i, l in enumerate(lignes, 1):
        m = re.match(r"^(volumes|networks):\s*$", l)
        if m:
            fin = i
            for j in range(i + 1, len(lignes) + 1):
                if lignes[j - 1].strip() and not lignes[j - 1].startswith(" "):
                    break
                if lignes[j - 1].strip():
                    fin = j
            blocs[m.group(1)] = [i, fin]
    return doc, pos, blocs


def liste_env(e):
    if e is None:
        return []
    if isinstance(e, dict):
        return [[str(k), "" if v is None else str(v)] for k, v in e.items()]
    return [[x.split("=", 1)[0], x.split("=", 1)[1] if "=" in x else ""] for x in e]


def ordre(services):
    """L'ordre de démarrage : chaque service après ceux dont il dépend (depends_on)."""
    vus, res = set(), []

    def aller(n, pile=()):
        if n in vus:
            return
        if n in pile:
            raise ValueError(f"Les services {' et '.join(pile[-1:] + (n,))} dépendent l'un de l'autre : aucun ne peut démarrer en premier.", "dependency cycle detected", None)
        d = services[n].get("depends_on") or []
        for x in (d if isinstance(d, list) else list(d)):
            if x not in services:
                raise ValueError(f"Le service {n} dépend de « {x} », qui n'existe pas dans compose.yaml.", f'service "{n}" depends on undefined service "{x}": invalid compose project', None)
            aller(x, pile + (n,))
        vus.add(n)
        res.append(n)
    for n in services:
        aller(n)
    return res
