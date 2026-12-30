"""Le Docker des leçons : un Docker simulé, qui suit les vraies règles (images, conteneurs, ports,
variables, volumes) et répond comme le vrai, mais instantanément et sans internet.
Chaque commande devient une étape : on voit ce qu'elle change sur la machine."""
import hashlib
import io
import json
import difflib
import re
import shlex
import contextlib
import copy
import moteur_docker_image as mi
import moteur_docker_compose as mc

# ---------- Les images connues (Docker Hub) : taille approximative en Mo, version, commande par défaut ----------
HUB = {
    "hello-world": {"tags": {"latest": 0.013}, "cmd": ["/hello"], "ecoute": []},
    "python": {"tags": {"3.13": 1020, "3.13-slim": 125, "3.12": 1020, "3.12-slim": 125, "3.11": 1010, "3.11-slim": 130, "latest": 1020, "slim": 125},
               "cmd": ["python3"], "ecoute": []},
    "postgres": {"tags": {"17": 440, "16": 435, "16-alpine": 275, "latest": 440}, "cmd": ["postgres"], "ecoute": [5432]},
    "nginx": {"tags": {"latest": 192, "1.27": 192, "alpine": 48}, "cmd": ["nginx", "-g", "daemon off;"], "ecoute": [80]},
    "jupyter/scipy-notebook": {"tags": {"latest": 4300}, "cmd": ["start-notebook.py"], "ecoute": [8888]},
    "metabase/metabase": {"tags": {"latest": 810}, "cmd": ["/app/run_metabase.sh"], "ecoute": [3000]},
}
STATUTS = {200: "OK", 404: "Not Found", 405: "Method Not Allowed", 422: "Unprocessable Entity", 500: "Internal Server Error"}
VERSION_PY = {"3.13": "3.13.1", "3.12": "3.12.8", "3.11": "3.11.11", "latest": "3.13.1", "slim": "3.13.1"}
NOMS_AUTO = ["brave_turing", "calme_hopper", "joyeux_lovelace", "sage_curie", "vif_euler", "doux_gauss", "fier_noether", "rapide_shannon"]
OPTIONS_RUN = {"-d", "--detach", "--name", "-p", "--publish", "-e", "--env", "-v", "--volume", "--rm", "-it", "-ti", "-i", "-t", "-w", "--workdir", "--network", "-dp", "-dit"}
MOTS_SHELL = {"echo", "ls", "sleep", "cat", "env", "hostname", "pwd", "true"}


# Les options de pip install que le simulateur reconnaît ; les autres sont refusées, comme le fait le vrai pip.
OPTIONS_PIP = {"--no-cache-dir", "-q", "--quiet", "-qq", "-U", "--upgrade", "--user", "--no-deps", "--pre", "-v", "--verbose",
               "--disable-pip-version-check", "--no-compile", "--force-reinstall", "--break-system-packages"}
OPTIONS_PIP_VALEUR = {"-i", "--index-url", "--extra-index-url", "-c", "--constraint", "-t", "--target", "--timeout", "--retries", "--root-user-action"}

class Refus(Exception):
    """Docker refuse la commande : on s'arrête, comme un script lancé avec set -e."""
    def __init__(self, fr, brut, ligne=None):
        super().__init__(brut)
        self.fr, self.brut, self.ligne = fr, brut, ligne


def taille_txt(mo):
    if mo < 1:
        return f"{mo * 1000:.1f} ko".replace(".", ",")
    if mo >= 1000:
        return f"{mo / 1000:.1f} Go".replace(".", ",")
    return f"{mo:.0f} Mo"


def taille_docker(mo):
    """Comme l'écrit docker images : 13.3kB, 192MB, 4.3GB."""
    if mo * 1e6 < 1000:
        return f"{max(0, round(mo * 1e6))}B"
    if mo < 1:
        return f"{mo * 1000:.1f}kB"
    return f"{mo / 1000:.2g}GB" if mo >= 1000 else f"{mo:.0f}MB"


def ident(*morceaux):
    return hashlib.sha256("-".join(map(str, morceaux)).encode()).hexdigest()


def duree(s):
    s = max(1, int(s))
    if s < 60:
        return f"{s} second{'s' if s > 1 else ''}"
    return "About a minute" if s < 120 else f"{s // 60} minutes"


def ref_image(nom):
    """« nginx » → (« nginx », « latest ») ; « python:3.12-slim » → (« python », « 3.12-slim »)."""
    nom = nom.strip()
    if nom.startswith("library/"):
        nom = nom[8:]
    if ":" in nom.split("/")[-1]:
        rep, tag = nom.rsplit(":", 1)
    else:
        rep, tag = nom, "latest"
    return rep.lower(), tag


class Docker:
    def __init__(self, config=None):
        config = config or {}
        self.contexte = {k: dict(v) for k, v in config.get("fichiers", {}).items()}     # ton dossier de projet, sur ton ordinateur
        self.touches = set()      # les fichiers du dossier modifiés par la dernière commande
        self.cache = {}           # le cache de construction : empreinte de couche → état de l'image
        self.donnees_volumes = {} # les fichiers écrits dans les volumes nommés
        self.build = None         # la dernière construction, pour le dessin
        self.reseaux = {}         # les réseaux créés (projets Compose, docker network create)
        self.services_compose = {}   # réseau → noms des services du projet, même pas encore démarrés
        self.projet = config.get("projet", "projet")      # le nom du dossier : il préfixe les noms des conteneurs Compose
        self.images = {}          # « nginx:latest » → infos
        self.conteneurs = []      # dans l'ordre de création
        self.volumes = {}         # nom → {"nom", "neuf"}
        self.bases = {}           # les bases PostgreSQL simulées, rangées par volume (ou par conteneur)
        self.temps = 0
        self.n = 0
        self.sortie = []
        self.curls = []
        self.dernier_supprime = {}

    # ---------- outils ----------
    def ecrire(self, t=""):
        self.sortie.append(t)

    def trouver(self, nom, obligatoire=True):
        for c in self.conteneurs:
            if nom in (c["nom"], c["id"][:12]) or (len(nom) >= 3 and c["id"].startswith(nom)):
                return c
        if obligatoire:
            meme = [c for c in self.conteneurs if ref_image(c["image"])[0] == ref_image(nom)[0]]
            if meme:
                raise Refus(f"« {nom} » est le nom de l'image. Le conteneur, lui, s'appelle « {meme[-1]['nom']} » : c'est ce nom qu'attendent stop, start, rm, logs et exec.",
                            f"Error response from daemon: No such container: {nom}")
            raise Refus(f"Il n'y a aucun conteneur qui s'appelle « {nom} ». Regarde les noms avec docker ps -a.",
                        f"Error response from daemon: No such container: {nom}")
        return None

    def telecharger(self, nom, bavard=True):
        rep, tag = ref_image(nom)
        cle = f"{rep}:{tag}"
        if cle in self.images:
            return cle, False
        if rep not in HUB:
            if "Dockerfile" in self.contexte or any(i.get("construite") for i in self.images.values()):
                faites = [i["nom"] for i in self.images.values() if i.get("construite")]
                raise Refus(f"L'image « {cle} » n'existe pas sur ton ordinateur" + (f" (tu as construit : {', '.join(faites)})" if faites else "") + f". Construis-la d'abord avec docker build -t {rep} . — ou vérifie son nom.",
                            f"Unable to find image '{cle}' locally\ndocker: Error response from daemon: pull access denied for {rep}, repository does not exist or may require 'docker login'.")
            raise Refus(f"L'image « {rep} » n'existe pas sur Docker Hub (ou elle est privée). Vérifie l'orthographe : python, postgres, nginx…",
                        f"Unable to find image '{cle}' locally\ndocker: Error response from daemon: pull access denied for {rep}, repository does not exist or may require 'docker login'.")
        if tag not in HUB[rep]["tags"]:
            connus = ", ".join(HUB[rep]["tags"])
            raise Refus(f"L'image {rep} existe, mais pas avec l'étiquette « {tag} ». Étiquettes possibles ici : {connus}.",
                        f"Error response from daemon: manifest for {cle} not found: manifest unknown: manifest unknown")
        mo = HUB[rep]["tags"][tag]
        self.images[cle] = {"nom": cle, "rep": rep, "tag": tag, "mo": mo, "id": ident("img", cle)[:12], "cree": self.temps,
                            "cmd": list(HUB[rep]["cmd"]), "ecoute": list(HUB[rep]["ecoute"])}
        if bavard:
            self.ecrire(f"{tag}: Pulling from {'library/' + rep if '/' not in rep else rep}")
            self.ecrire(f"Digest: sha256:{ident('dig', cle)[:64]}")
            self.ecrire(f"Status: Downloaded newer image for {cle}")
        return cle, True

    # ---------- ce que fait le programme dans le conteneur ----------
    def lancer_programme(self, c, cmd, dans=None):
        """Renvoie (code de sortie ou None s'il continue de tourner, lignes affichées, ports écoutés)."""
        img = self.images[c["image"]]
        if img.get("construite"):
            return self.programme_image(c, img, cmd)
        rep = img["rep"]
        env = dict(c["env"])
        if not cmd:
            cmd = list(img["cmd"])
        prog, args = cmd[0], cmd[1:]
        if prog.startswith("-") and prog.split("=")[0] not in OPTIONS_RUN:
            raise Refus(f"« {shlex.join(cmd)} » est donné au conteneur comme commande, mais une commande ne commence pas par un tiret : il manque le programme à lancer. Par exemple : python {shlex.join(cmd)}.",
                        f'docker: Error response from daemon: failed to create task for container: exec: "{prog}": executable file not found in $PATH: unknown.')
        if prog.startswith("-"):
            raise Refus(f"« {prog} » a été pris pour une commande à lancer dans le conteneur. Tout ce qui est écrit après le nom de l'image est donné au conteneur : les options de docker run (-p, -d, --name, -e…) se placent avant l'image.",
                        f'docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: exec: "{prog}": executable file not found in $PATH: unknown.')
        if prog in ("sh", "bash") and args[:1] == ["-c"] and len(args) > 1:
            return self.lancer_programme(c, shlex.split(args[1]), dans)
        if prog in ("sh", "bash"):
            return 0, ([] if c["it"] else []), []
        if prog in MOTS_SHELL:
            if prog == "echo":
                return 0, [" ".join(args)], []
            if prog == "sleep":
                return (None if args and args[0] in ("infinity", "inf") or (args and args[0].isdigit() and int(args[0]) > 5) else 0), [], []
            if prog == "ls":
                quoi = args[-1] if args and not args[-1].startswith("-") else (c.get("workdir") or "/")
                fichiers = c.get("fichiers", {})
                if quoi in fichiers:
                    return 0, ["  ".join(sorted(fichiers[quoi]))], []
                if quoi == "/":
                    return 0, ["bin   boot  dev  etc  home  lib  media  mnt  opt  proc  root  run  sbin  srv  sys  tmp  usr  var"], []
                return 2, [f"ls: cannot access '{quoi}': No such file or directory"], []
            if prog == "env":
                return 0, [f"{k}={v}" for k, v in c["env"]] + ["HOSTNAME=" + c["id"][:12], "HOME=/root"], []
            if prog == "hostname":
                return 0, [c["id"][:12]], []
            if prog == "pwd":
                return 0, [c.get("workdir") or "/"], []
            if prog == "cat":
                if args and args[0] == "/etc/os-release":
                    return 0, ['PRETTY_NAME="Debian GNU/Linux 12 (bookworm)"'], []
                return 1, [f"cat: {args[0] if args else ''}: No such file or directory"], []
            return 0, [], []
        if rep == "hello-world" and prog == "/hello":
            return 0, ["", "Hello from Docker!", "This message shows that your installation appears to be working correctly.", "",
                       "(Docker a téléchargé l'image hello-world, créé un conteneur, lancé son programme,", " affiché ce texte, puis le conteneur s'est arrêté : son travail est fini.)"], []
        if rep == "python":
            v = VERSION_PY.get(img["tag"].replace("-slim", ""), "3.13.1")
            if prog not in ("python", "python3", "pip", "pip3"):
                return self.introuvable(prog)
            if prog in ("pip", "pip3"):
                if args[:1] == ["install"] and len(args) > 1:
                    paquets = [a for a in args[1:] if not a.startswith("-")]
                    c.setdefault("paquets", []).extend(paquets)
                    return 0, [f"Collecting {p}" for p in paquets] + ["Successfully installed " + " ".join(p.split("==")[0] + "-" + (p.split("==")[1] if "==" in p else "2.2.3") for p in paquets)], []
                if args[:1] == ["list"]:
                    return 0, ["Package    Version", "---------- -------", "pip        24.3.1"] + [f"{p.split('==')[0]:<10} {p.split('==')[1] if '==' in p else '2.2.3'}" for p in c.get("paquets", [])], []
                return 0, [], []
            if args[:1] in (["--version"], ["-V"]):
                return 0, [f"Python {v}"], []
            if args[:1] == ["-c"] and len(args) > 1:
                return self.python_c(args[1], c)
            if args and not args[0].startswith("-"):
                f = args[0]
                if f in c.get("scripts", {}):
                    return self.python_c(c["scripts"][f], c)
                chemin = f if f.startswith("/") else (c.get("workdir") or "/").rstrip("/") + "/" + f
                return 2, [f"python3: can't open file '{chemin}': [Errno 2] No such file or directory"], []
            return 0, [], []        # Python sans terminal : il n'a rien à lire, il s'arrête aussitôt
        if rep == "postgres":
            if prog == "psql":
                return self.psql(c, args)
            if prog != "postgres":
                return self.introuvable(prog)
            if not env.get("POSTGRES_PASSWORD") and env.get("POSTGRES_HOST_AUTH_METHOD") != "trust":
                return 1, ["Error: Database is uninitialized and superuser password is not specified.",
                           "       You must specify POSTGRES_PASSWORD to a non-empty value for the",
                           "       superuser. For example, \"-e POSTGRES_PASSWORD=password\" on \"docker run\"."], []
            cle = self.cle_base(c)
            neuve = cle not in self.bases
            if neuve:
                import duckdb
                self.bases[cle] = duckdb.connect()
            lignes = (["The files belonging to this database system will be owned by user \"postgres\".", "PostgreSQL init process complete; ready for start up."] if neuve
                      else ["PostgreSQL Database directory appears to contain a database; Skipping initialization"])
            return None, lignes + ["LOG:  database system is ready to accept connections"], [5432]
        if rep == "nginx":
            if prog != "nginx":
                return self.introuvable(prog)
            return None, ["/docker-entrypoint.sh: Configuration complete; ready for start up", "nginx: start worker processes"], [80]
        if rep == "jupyter/scipy-notebook":
            return None, ["[I ServerApp] Jupyter Server is running at:", f"[I ServerApp] http://127.0.0.1:8888/lab?token={ident('jup', c['id'])[:24]}"], [8888]
        if rep == "metabase/metabase":
            return None, ["INFO metabase.core :: Metabase Initialization COMPLETE"], [3000]
        return self.introuvable(prog)

    def introuvable(self, prog):
        raise Refus(f"Il n'y a pas de programme « {prog} » dans cette image. Le conteneur ne peut lancer que ce qui est installé dedans.",
                    f'docker: Error response from daemon: failed to create task for container: exec: "{prog}": executable file not found in $PATH: unknown.')

    def python_c(self, code, c):
        sur = {k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k) for k in
               ("print", "range", "len", "sum", "round", "min", "max", "abs", "sorted", "str", "int", "float", "list", "dict", "enumerate", "zip")}
        f = io.StringIO()
        try:
            with contextlib.redirect_stdout(f):
                exec(compile(code, "<string>", "exec"), {"__builtins__": sur}, {})
        except Exception as e:
            return 1, f.getvalue().splitlines() + ["Traceback (most recent call last):", '  File "<string>", line 1, in <module>', f"{type(e).__name__}: {e}"], []
        return 0, f.getvalue().splitlines(), []

    def cle_base(self, c):
        for src, dst, genre in c["volumes"]:
            if dst.rstrip("/") == "/var/lib/postgresql/data":
                return "volume:" + src
        return "conteneur:" + c["id"]

    def psql(self, c, args):
        if c["etat"] != "running" or self.cle_base(c) not in self.bases:
            return 2, ["psql: error: connection to server on socket \"/var/run/postgresql/.s.PGSQL.5432\" failed: No such file or directory"], []
        sql = args[args.index("-c") + 1] if "-c" in args and args.index("-c") + 1 < len(args) else None
        if sql is None:
            return 0, ["(psql demande un terminal : ajoute -c \"une requête\" pour l'essayer ici)"], []
        b = self.bases[self.cle_base(c)]
        try:
            r = b.execute(sql)
        except Exception as e:
            m = str(e).splitlines()[0]
            t_ = re.search(r"Table with name (\w+) does not exist", m)
            c_ = re.search(r'column "?(\w+)"? (?:not found|does not exist)', m) or re.search(r'Referenced column "(\w+)" not found', m)
            if t_:
                m = f'relation "{t_.group(1)}" does not exist'
            elif c_:
                m = f'column "{c_.group(1)}" does not exist'
            elif "Parser Error" in m:
                m = "syntax error" + (" at or near " + re.search(r'at or near "([^"]+)"', m).group(1).join('""') if re.search(r'at or near "([^"]+)"', m) else "")
            return 1, [f"ERROR:  {m}"], []
        mot = sql.strip().split()[0].upper()
        if r.description is None or mot not in ("SELECT", "WITH", "SHOW", "TABLE", "VALUES"):
            row = r.fetchone() if r.description else None
            n = row[0] if row else 0
            return 0, [{"CREATE": "CREATE TABLE", "INSERT": f"INSERT 0 {n}", "DROP": "DROP TABLE", "DELETE": f"DELETE {n}", "UPDATE": f"UPDATE {n}"}.get(mot, mot)], []
        cols, rows = [d[0] for d in r.description], r.fetchall()
        larg = [max(len(str(x)) for x in [h] + [r_[i] for r_ in rows]) for i, h in enumerate(cols)]
        lignes = [" " + " | ".join(str(h).center(w) for h, w in zip(cols, larg)), "-" + "-+-".join("-" * w for w in larg) + "-"]
        lignes += [" " + " | ".join(str(v).ljust(w) for v, w in zip(row, larg)) for row in rows]
        lignes.append(f"({len(rows)} row{'s' if len(rows) != 1 else ''})")
        return 0, lignes, []

    # ---------- démarrer, arrêter ----------
    def demarrer(self, c, premiere=True):
        code, lignes, ecoute = self.lancer_programme(c, c["cmd"])
        c["logs"].extend(lignes)
        c["ecoute"] = ecoute
        c["debut"] = self.temps
        if code is None:
            c["etat"], c["code"] = "running", None
        else:
            c["etat"], c["code"], c["fin"] = "exited", code, self.temps
        return lignes

    def arreter(self, c, code=0):
        c["etat"], c["code"], c["fin"], c["ecoute"] = "exited", code, self.temps, []
        c["ecoute_local"], c["asgi"] = [], None
        if c["rm"]:
            self.conteneurs.remove(c)
            c["supprime"] = True

    # ---------- les commandes ----------
    def run(self, args, l):
        o = {"d": False, "it": False, "rm": False, "nom": None, "ports": [], "env": [], "volumes": [], "workdir": None, "reseau": None}
        i = 0
        while i < len(args) and args[i].startswith("-"):
            a = args[i]
            def valeur():
                nonlocal i
                if "=" in a and a.startswith("--"):
                    return a.split("=", 1)[1]
                i += 1
                if i >= len(args):
                    raise Refus(f"L'option {a} attend une valeur juste après elle.", f'flag needs an argument: {a}')
                return args[i]
            if a in ("-d", "--detach"):
                o["d"] = True
            elif a in ("-i", "-t", "-it", "-ti", "--interactive", "--tty"):
                o["it"] = True
            elif a == "--rm":
                o["rm"] = True
            elif a == "--name" or a.startswith("--name="):
                o["nom"] = valeur()
            elif a in ("-p", "--publish") or a.startswith("--publish="):
                o["ports"].append(valeur())
            elif a.startswith("-p") and len(a) > 2 and not a.startswith("--"):
                o["ports"].append(a[2:])
            elif a in ("-e", "--env") or a.startswith("--env="):
                o["env"].append(valeur())
            elif a in ("-v", "--volume") or a.startswith("--volume="):
                o["volumes"].append(valeur())
            elif a in ("-w", "--workdir") or a.startswith("--workdir="):
                o["workdir"] = valeur()
            elif a == "--network" or a.startswith("--network="):
                o["reseau"] = valeur()
            elif re.fullmatch(r"-[ditp]+", a):          # options collées : -dit, -dp 8080:80
                for x in a[1:]:
                    if x == "d":
                        o["d"] = True
                    elif x in "it":
                        o["it"] = True
                    elif x == "p":
                        o["ports"].append(valeur())
            else:
                raise Refus(f"docker run ne connaît pas l'option {a}. Les plus utiles : -d, --name, -p, -e, -v, --rm.", f"unknown flag: {a}\nSee 'docker run --help'.")
            i += 1
        if i >= len(args):
            raise Refus("Il manque le nom de l'image à lancer, à la fin des options : docker run [options] image.", '"docker run" requires at least 1 argument.')
        image_nom, cmd = args[i], args[i + 1:]
        # vérifications avant de créer quoi que ce soit, dans l'ordre du vrai Docker
        nom = o["nom"]
        if nom is not None:
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", nom):
                raise Refus(f"« {nom} » n'est pas un nom valable : lettres, chiffres, tirets, points et soulignés seulement, sans espace ni accent.",
                            f'docker: Error response from daemon: Invalid container name ({nom}), only [a-zA-Z0-9][a-zA-Z0-9_.-] are allowed.')
            if self.trouver(nom, False) and self.trouver(nom, False)["nom"] == nom:
                autre = self.trouver(nom, False)
                raise Refus(f"Un conteneur s'appelle déjà « {nom} » ({'en marche' if autre['etat'] == 'running' else 'arrêté, mais toujours là'}). Deux conteneurs ne peuvent pas avoir le même nom : supprime l'ancien avec docker rm (-f s'il tourne), ou choisis un autre nom.",
                            f'docker: Error response from daemon: Conflict. The container name "/{nom}" is already in use by container "{autre["id"]}". You have to remove (or rename) that container to be able to reuse that name.')
        ports = []
        for p in o["ports"]:
            m = re.fullmatch(r"(?:(?:\d{1,3}\.){3}\d{1,3}:)?(\d+):(\d+)(?:/tcp)?", p)
            if not m:
                if re.fullmatch(r"\d+", p):
                    raise Refus(f"Avec -p {p}, Docker choisit lui-même un port au hasard sur ton ordinateur. Écris les deux ports : -p {p}:{p} (ton ordinateur : conteneur).",
                                "Utilise la forme -p port_de_ton_ordinateur:port_du_conteneur.")
                raise Refus(f"« -p {p} » n'est pas compris. La forme est -p port_de_ton_ordinateur:port_du_conteneur, par exemple -p 8080:80.", f'docker: invalid publish opts format (should be name=value but got \'{p}\').')
            h, cp = int(m.group(1)), int(m.group(2))
            if not (0 < h < 65536 and 0 < cp < 65536):
                raise Refus("Un port est un nombre entre 1 et 65535.", f"docker: Error response from daemon: invalid port {h if not 0 < h < 65536 else cp}")
            ports.append([h, cp])
        for h, _ in ports:
            pris = next((c for c in self.conteneurs if c["etat"] == "running" and any(x[0] == h for x in c["ports"])), None)
            if pris:
                raise Refus(f"Le port {h} de ton ordinateur est déjà pris par le conteneur « {pris['nom']} ». Un port ne peut mener qu'à un seul conteneur : arrête l'autre, ou choisis un autre port (par exemple {h + 1}:…).",
                            f"docker: Error response from daemon: driver failed programming external connectivity on endpoint: Bind for 0.0.0.0:{h} failed: port is already allocated.")
        env = []
        for e in o["env"]:
            k, _, v = e.partition("=")
            env.append([k, v])
        vols = []
        for v in o["volumes"]:
            morceaux = v.split(":")
            if len(morceaux) < 2 or not morceaux[1].startswith("/"):
                raise Refus("Un volume s'écrit -v nom_du_volume:/chemin/dans/le/conteneur, ou -v ./dossier:/chemin pour un dossier de ton ordinateur. Le chemin dans le conteneur commence par /.",
                            f"docker: Error response from daemon: invalid volume specification: '{v}'.")
            src, dst = morceaux[0], morceaux[1]
            genre = "dossier" if src.startswith((".", "/", "~", "$")) else "volume"
            if genre == "volume" and src not in self.volumes:
                self.volumes[src] = {"nom": src, "cree": l}
            vols.append([src, dst, genre])
        cle, neuve = self.telecharger(image_nom, bavard=False)
        if neuve:
            rep, tag = ref_image(image_nom)
            self.ecrire(f"Unable to find image '{cle}' locally")
            self.ecrire(f"{tag}: Pulling from {'library/' + rep if '/' not in rep else rep}")
            self.ecrire(f"Status: Downloaded newer image for {cle}")
        self.n += 1
        if nom is None:
            nom = NOMS_AUTO[(self.n - 1) % len(NOMS_AUTO)] + ("" if self.n <= len(NOMS_AUTO) else str(self.n))
            auto = True
        else:
            auto = False
        c = {"nom": nom, "auto": auto, "id": ident("ctr", nom, self.n), "image": cle, "cmd": cmd, "ports": ports, "env": env, "volumes": vols,
             "workdir": o["workdir"], "detache": o["d"], "it": o["it"], "rm": o["rm"], "logs": [], "etat": "created", "code": None,
             "cree": self.temps, "ligne": l, "reseau": o["reseau"], "alias": None}
        if o["reseau"] and o["reseau"] not in self.reseaux and o["reseau"] not in ("bridge", "host", "none"):
            raise Refus(f"Le réseau « {o['reseau']} » n'existe pas : crée-le avec docker network create {o['reseau']}.", f"docker: Error response from daemon: network {o['reseau']} not found.")
        self.conteneurs.append(c)
        try:
            lignes = self.demarrer(c)
        except Refus:
            c["etat"] = "created"
            c["code"] = 127
            raise
        if o["d"]:
            self.ecrire(c["id"])
        else:
            for x in lignes:
                self.ecrire(x)
        if c["etat"] == "exited" and c["rm"]:
            self.conteneurs.remove(c)
            c["supprime"] = True
        return c, {"neuve": neuve, "o": o, "lignes": lignes}

    def ps(self, args):
        tous = any(a in ("-a", "--all") for a in args)
        q = any(a in ("-q", "--quiet", "-aq", "-qa") for a in args)
        tous = tous or any(a in ("-aq", "-qa") for a in args)
        liste = [c for c in self.conteneurs if tous or c["etat"] == "running"]
        if q:
            for c in liste:
                self.ecrire(c["id"][:12])
            return liste
        lignes = [["CONTAINER ID", "IMAGE", "COMMAND", "CREATED", "STATUS", "PORTS", "NAMES"]]
        for c in liste:
            commande = " ".join(c["cmd"] or self.images[c["image"]]["cmd"])
            commande = '"' + (commande[:17] + "…" if len(commande) > 18 else commande) + '"'
            if c["etat"] == "running":
                etat = f"Up {duree(self.temps - c['debut'])}"
            elif c["etat"] == "created":
                etat = "Created"
            else:
                etat = f"Exited ({c['code']}) {duree(self.temps - c.get('fin', self.temps))} ago"
            ports = ", ".join(f"0.0.0.0:{h}->{p}/tcp" for h, p in c["ports"]) if c["etat"] == "running" else ""
            lignes.append([c["id"][:12], c["image"].replace(":latest", ""), commande, f"{duree(self.temps - c['cree'])} ago", etat, ports, c["nom"]])
        larg = [max(len(r[i]) for r in lignes) for i in range(7)]
        for r in lignes:
            self.ecrire("   ".join(v.ljust(w) for v, w in zip(r, larg)).rstrip())
        return liste

    def images_ls(self):
        lignes = [["REPOSITORY", "TAG", "IMAGE ID", "CREATED", "SIZE"]]
        for i in self.images.values():
            lignes.append([i["rep"], i["tag"], i["id"], "2 weeks ago" if not i.get("construite") else f"{duree(self.temps - i['cree'])} ago", taille_docker(i["mo"])])
        larg = [max(len(r[i]) for r in lignes) for i in range(5)]
        for r in lignes:
            self.ecrire("   ".join(v.ljust(w) for v, w in zip(r, larg)).rstrip())

    def curl(self, args):
        url = next((a for a in args if not a.startswith("-")), None)
        if not url:
            raise Refus("curl attend une adresse, par exemple curl http://localhost:8080.", "curl: no URL specified!")
        m = re.match(r"(?:https?://)?(localhost|127\.0\.0\.1|0\.0\.0\.0)(?::(\d+))?(/.*)?$", url)
        if not m:
            r = {"port": None, "ok": False, "url": url}
            self.ecrire(f"curl: (6) Could not resolve host: {url.split('/')[2] if '//' in url else url}")
            self.ecrire("(ici, on ne joint que les conteneurs de ton ordinateur : localhost)")
            self.curls.append(r)
            return r
        port = int(m.group(2) or 80)
        c = next((c for c in self.conteneurs if c["etat"] == "running" and any(h == port for h, _ in c["ports"])), None)
        r = {"port": port, "ok": False, "url": url, "vers": c["nom"] if c else None}
        if c is None:
            self.ecrire(f"curl: (7) Failed to connect to localhost port {port} after 0 ms: Couldn't connect to server")
        else:
            cp = next(p for h, p in c["ports"] if h == port)
            r["cport"] = cp
            if cp in c.get("ecoute_local", []):
                self.ecrire("curl: (52) Empty reply from server")
                r["vide"], r["local"] = True, True
            elif cp not in c["ecoute"]:
                self.ecrire("curl: (56) Recv failure: Connection reset by peer")
                r["vide"] = True
            else:
                r["ok"] = True
                rep = self.images[c["image"]]["rep"]
                if rep == "nginx":
                    self.ecrire("<!DOCTYPE html>\n<html>\n<head><title>Welcome to nginx!</title></head>\n<body><h1>Welcome to nginx!</h1> …</body>\n</html>")
                elif rep == "postgres":
                    r["ok"] = False
                    self.ecrire("curl: (52) Empty reply from server")
                    self.ecrire("(PostgreSQL ne parle pas le langage du web : on s'y connecte avec psql, ou depuis Python)")
                elif rep == "jupyter/scipy-notebook":
                    self.ecrire('<html>… <title>JupyterLab</title> …</html>')
                elif rep == "metabase/metabase":
                    self.ecrire('<html>… <title>Metabase</title> …</html>')
                elif c.get("asgi"):
                    mi.RESEAU = self.resoudre_pg(c)
                    chemin_url = m.group(3) or "/"
                    statut, corps, err = mi.appeler_asgi(c["asgi"], "GET", chemin_url)
                    r["statut"], r["corps"] = statut, corps
                    r["ok"] = statut == 200
                    try:
                        r["json"] = json.loads(corps)
                    except ValueError:
                        r["json"] = None
                    c["logs"].append(f'INFO:     172.17.0.1:50000 - "GET {chemin_url} HTTP/1.1" {statut} {STATUTS.get(statut, "")}')
                    if err:
                        c["logs"].extend(["ERROR:    Exception in ASGI application", err])
                        r["erreur_api"] = err
                    self.ecrire(corps)
                else:
                    self.ecrire(c.get("page", "OK"))
        self.curls.append(r)
        return r

    # ---------- une ligne de commande ----------
    def commande(self, mots, l, heredoc=None):
        """Exécute une commande ; renvoie (ce qui a changé, explication, morceaux)."""
        if not mots:
            return None
        self.touches = set()
        if mots[0] in ("ls", "cat", "echo", "__heredoc__"):
            return self.hote(mots, l, heredoc)
        if mots[0] == "curl":
            r = self.curl(mots[1:])
            if r.get("statut") and r["ok"]:
                fr = f"Ton ordinateur appelle son port {r['port']} : Docker fait suivre vers le port {r['cport']} du conteneur « {r['vers']} ». L'API y exécute ton code et répond (statut 200)."
            elif r.get("statut"):
                fr = {404: f"L'API répond, mais elle ne connaît pas cette adresse (404) : vérifie le chemin après le port.",
                      422: "L'API répond, mais les paramètres ne vont pas (422) : il en manque un, ou il n'a pas le bon type. Le détail est dans la réponse.",
                      500: "L'API a planté en traitant la demande (500). Le message d'erreur est dans docker logs."}.get(r["statut"], f"L'API répond avec le statut {r['statut']}.")
            elif r["ok"]:
                fr = f"Ton ordinateur appelle son port {r['port']} : Docker fait suivre vers le port {r['cport']} du conteneur « {r['vers']} », qui répond."
            elif r.get("local"):
                fr = f"Le port {r['port']} mène bien au conteneur « {r['vers']} », mais l'API n'écoute que sur 127.0.0.1, c'est-à-dire à l'intérieur du conteneur. Il faut --host 0.0.0.0 pour accepter les appels venus de l'extérieur."
            elif r.get("vers") and r.get("vide"):
                fr = f"Le port {r['port']} mène bien au conteneur « {r['vers']} », mais rien n'écoute sur son port {r['cport']} à l'intérieur : vérifie le deuxième nombre de -p."
            elif r.get("vers"):
                fr = f"Le port {r['port']} mène au conteneur « {r['vers']} », mais ce programme ne répond pas comme un site web."
            elif r["port"]:
                fr = f"Personne ne répond sur le port {r['port']} de ton ordinateur : aucun conteneur en marche n'est relié à ce port avec -p."
            else:
                fr = "curl ne trouve pas cette adresse."
            return {"focus": r.get("vers"), "curl": r}, fr, [["curl", "appelle une adresse web depuis le terminal, comme un navigateur sans fenêtre"], ["localhost", "ton propre ordinateur"]]
        if mots[0] != "docker":
            raise Refus(f"« {mots[0]} » n'est pas une commande de ce terminal. Ici, chaque ligne commence par docker (ou curl pour tester un port).",
                        f"bash: {mots[0]}: command not found")
        if len(mots) == 1:
            raise Refus("Il manque la commande après docker : run, ps, stop, rm, logs, images…", "Usage:  docker [OPTIONS] COMMAND")
        sous, args = mots[1], mots[2:]
        if sous in ("container", "image") and args:      # docker container ls, docker image ls…
            sous, args = {"ls": "ps" if sous == "container" else "images", "rm": "rm" if sous == "container" else "rmi"}.get(args[0], args[0]), args[1:]
        if sous == "compose" or mots[0] == "docker-compose":
            return self.compose(args if sous == "compose" else mots[1:], l)
        if sous == "network":
            if args[:1] == ["create"] and len(args) > 1:
                self.reseaux.setdefault(args[1], {"nom": args[1]})
                self.ecrire(ident("net", args[1])[:64])
                return {}, f"Le réseau « {args[1]} » est créé : les conteneurs branchés dessus avec --network {args[1]} se joignent par leur nom.", [["docker network create", "crée un réseau privé"], ["--network", "branche un conteneur sur ce réseau"]]
            if args[:1] == ["ls"]:
                self.ecrire("NETWORK ID     NAME      DRIVER")
                for n in ["bridge", *self.reseaux]:
                    self.ecrire(f"{ident('net', n)[:12]}   {n:<9} bridge")
                return {}, "Les réseaux de Docker. bridge est celui par défaut : sur lui, les conteneurs ne se trouvent pas par leur nom.", [["docker network ls", "la liste des réseaux"]]
            raise Refus("docker network create ou ls ?", f"docker: 'network {' '.join(args[:1])}' is not a docker command.")
        if sous in ("build", "buildx") :
            if sous == "buildx":
                args = args[1:]
            tag, fichier, sans_cache, ctx = None, "Dockerfile", False, None
            i = 0
            while i < len(args):
                x = args[i]
                if x in ("-t", "--tag"):
                    tag = args[i + 1] if i + 1 < len(args) else None; i += 2; continue
                if x.startswith("--tag="):
                    tag = x.split("=", 1)[1]
                elif x in ("-f", "--file"):
                    fichier = args[i + 1]; i += 2; continue
                elif x == "--no-cache":
                    sans_cache = True
                elif not x.startswith("-"):
                    ctx = x
                i += 1
            if ctx is None:
                raise Refus("Il manque le dossier à envoyer à Docker, à la fin : le point « . » veut dire « le dossier où je suis ». Par exemple : docker build -t calcul .",
                            'ERROR: "docker buildx build" requires exactly 1 argument.')
            if tag is None:
                raise Refus("Donne un nom à l'image avec -t, sinon elle n'aura qu'un identifiant : docker build -t calcul .", "(l'image serait créée sans nom : <none>)")
            if fichier not in self.contexte:
                raise Refus(f"Il n'y a pas de fichier {fichier} dans le dossier du projet : docker build ne sait pas quoi construire.",
                            f"ERROR: failed to solve: failed to read dockerfile: open {fichier}: no such file or directory")
            im, lignes = self.construire(self.contexte[fichier]["texte"], tag, sans_cache=sans_cache)
            for x in lignes:
                self.ecrire(x)
            b = self.build
            n_cache = sum(1 for c_ in b["couches"] if c_["cache"])
            n_vraies = sum(1 for c_ in b["couches"] if not c_.get("meta"))
            fr = (f"Docker lit le Dockerfile et construit l'image {im['nom']} couche par couche : {taille_txt(im['mo'])}, en {b['secondes']:.1f} s."
                  + (f" {n_cache} couche{'s' if n_cache > 1 else ''} sur {n_vraies} viennent du cache : rien à refaire." if n_cache else ""))
            premiere_ratee = next((c_ for c_ in b["couches"] if not c_["cache"] and not c_.get("base") and not c_.get("meta")), None)
            if n_cache and premiere_ratee and any(c_.get("paquets") for c_ in b["couches"] if not c_["cache"]):
                fr += f" Mais le cache casse dès « {premiere_ratee['texte']} » : tout ce qui suit est refait, même l'installation des bibliothèques."
            return {"build": True, "image_neuve": im["nom"]}, fr, [["docker build", "construit une image à partir du Dockerfile"], [f"-t {tag}", "le nom de l'image"],
                                                                  [".", "le dossier envoyé à Docker : le contexte de build"], ["CACHED", "couche reprise telle quelle : rien n'a changé avant elle"]]
        if sous == "history":
            noms = [x for x in args if not x.startswith("-")]
            if not noms:
                raise Refus("docker history attend le nom d'une image.", '"docker history" requires exactly 1 argument.')
            rep, tg = ref_image(noms[0])
            im = self.images.get(f"{rep}:{tg}")
            if im is None:
                raise Refus(f"L'image {rep}:{tg} n'existe pas sur ton ordinateur.", f"Error response from daemon: No such image: {rep}:{tg}")
            self.ecrire("IMAGE          CREATED BY                                      SIZE")
            for c_ in reversed(im.get("couches", [])):
                self.ecrire(f"{'<missing>':<14} {c_['texte'][:46]:<47} {taille_docker(c_['mo']) if c_['mo'] else '0B'}")
            return {"build": True, "historique": im["nom"]}, "L'histoire de l'image, couche par couche, de la plus récente à la plus ancienne. Tout le monde peut la lire : un mot de passe écrit dans le Dockerfile se retrouve ici.", [["docker history", "les couches d'une image et ce qui les a créées"]]
        if sous == "run":
            c, info = self.run(args, l)
            o = info["o"]
            morceaux = [["docker run", "crée un conteneur à partir d'une image, puis lance son programme"]]
            if o["d"]:
                morceaux.append(["-d", "en arrière-plan : le terminal reste libre, Docker affiche juste l'identifiant"])
            if o["nom"]:
                morceaux.append([f"--name {o['nom']}", "le nom qui servira dans les autres commandes"])
            for h, p in c["ports"]:
                morceaux.append([f"-p {h}:{p}", f"le port {h} de ton ordinateur mène au port {p} du conteneur"])
            for k, v in c["env"]:
                morceaux.append([f"-e {k}", f"une variable d'environnement, lue par le programme au démarrage"])
            for s_, d_, g in c["volumes"]:
                morceaux.append([f"-v {s_}:{d_}", ("un volume : ce qui est écrit dans " + d_ + " survit au conteneur") if g == "volume" else ("le dossier " + s_ + " de ton ordinateur apparaît dans " + d_)])
            if o["rm"]:
                morceaux.append(["--rm", "le conteneur est supprimé dès qu'il s'arrête"])
            morceaux.append([c["image"].replace(":latest", ""), "l'image : un modèle figé, qui ne change jamais"])
            if c["cmd"]:
                morceaux.append([" ".join(c["cmd"]), "écrit après l'image : la commande lancée dans le conteneur, à la place de celle par défaut"])
            debut = ("Docker ne trouve pas l'image sur ton ordinateur : il la télécharge d'abord. " if info["neuve"] else "")
            if c["etat"] == "running":
                fr = debut + f"Le conteneur « {c['nom']} » tourne" + (f" ; il écoute sur le port {', '.join(map(str, c['ecoute']))}." if c["ecoute"] else ".")
                if any("Skipping initialization" in x for x in info["lignes"]):
                    fr += " Son volume contenait déjà une base : il la reprend telle quelle, avec ses données."
                if not o["d"]:
                    fr += " Sans -d, ton terminal reste accroché à lui : dans un vrai terminal, tu ne pourrais plus rien taper (Ctrl+C l'arrêterait). Ajoute -d."
                if c["ecoute"] and not c["ports"]:
                    fr += " Aucun -p : il n'est joignable que depuis Docker, pas depuis ton ordinateur."
            else:
                fr = debut + f"Le conteneur « {c['nom']} » a lancé son programme, qui s'est terminé (code {c['code']}). Un conteneur vit tant que son programme tourne."
                if c["code"]:
                    fr += " Le code n'est pas 0 : le programme a échoué. Lis ses messages avec docker logs."
                if c.get("supprime"):
                    fr += " Avec --rm, il a ensuite été supprimé."
            if c["auto"]:
                fr += f" Tu ne lui as pas donné de nom : Docker en a inventé un, « {c['nom']} »."
            return {"focus": c["nom"], "neuf": c["nom"], "image_neuve": c["image"] if info["neuve"] else None}, fr, morceaux
        if sous in ("ps", "ls"):
            liste = self.ps(args)
            tous = any("a" in a for a in args if a.startswith("-"))
            n = len(liste)
            fr = (f"La liste de {'tous les conteneurs, même arrêtés' if tous else 'tous les conteneurs en marche'} : {n} conteneur{'s' if n > 1 else ''}."
                  + ("" if tous else " Ceux qui sont arrêtés n'apparaissent pas : ajoute -a pour les voir."))
            return {"liste": True}, fr, [["docker ps", "les conteneurs en marche"], ["-a", "tous, même arrêtés"], ["STATUS", "Up = en marche ; Exited (0) = arrêté normalement"]]
        if sous == "images":
            self.images_ls()
            return {"liste_images": True}, f"Les images rangées sur ton ordinateur : {len(self.images)}. Une image ne tourne pas : c'est le modèle dont on fait des conteneurs.", [["docker images", "les images téléchargées ou construites"], ["SIZE", "la place prise sur le disque"]]
        if sous == "pull":
            if not args:
                raise Refus("Il manque le nom de l'image : docker pull nginx.", '"docker pull" requires exactly 1 argument.')
            cle, neuve = self.telecharger(args[0])
            if not neuve:
                self.ecrire(f"Status: Image is up to date for {cle}")
            return {"image_neuve": cle if neuve else None}, (f"Docker télécharge l'image {cle} ({taille_txt(self.images[cle]['mo'])}) depuis Docker Hub et la range sur ton ordinateur. Aucun conteneur n'est créé." if neuve
                                                            else f"L'image {cle} est déjà là : rien à télécharger."), [["docker pull", "télécharge une image sans rien lancer"], [":tag", "la version ; sans tag, c'est latest"]]
        if sous in ("stop", "kill"):
            if not args:
                raise Refus("Dis quel conteneur arrêter : docker stop nom.", f'"docker {sous}" requires at least 1 argument.')
            noms = []
            for a in args:
                if a.startswith("-"):
                    continue
                c = self.trouver(a)
                if c["etat"] == "running":
                    self.arreter(c, 0 if sous == "stop" else 137)
                self.ecrire(a)
                noms.append(c["nom"])
            fr = f"Docker demande au programme de « {', '.join(noms)} » de s'arrêter. Le conteneur reste là, arrêté : on peut le relancer avec docker start, ou le supprimer avec docker rm."
            if any(self.trouver(n, False) is None for n in noms):
                fr = f"Le conteneur « {', '.join(noms)} » s'arrête. Il avait été lancé avec --rm : il disparaît aussitôt."
            return {"focus": noms[-1], "change": noms}, fr, [["docker stop", "arrête proprement (le programme a 10 secondes pour finir)"], ["arrêté ≠ supprimé", "ses fichiers et ses messages sont toujours là"]]
        if sous in ("start", "restart"):
            if not args:
                raise Refus("Dis quel conteneur démarrer : docker start nom.", f'"docker {sous}" requires at least 1 argument.')
            noms = []
            for a in args:
                if a.startswith("-"):
                    continue
                c = self.trouver(a)
                if c["etat"] == "running" and sous == "restart":
                    self.arreter(c)
                if c["etat"] != "running":
                    for p in c["ports"]:
                        pris = next((x for x in self.conteneurs if x is not c and x["etat"] == "running" and any(y[0] == p[0] for y in x["ports"])), None)
                        if pris:
                            raise Refus(f"Le port {p[0]} est maintenant pris par « {pris['nom']} » : ce conteneur ne peut pas redémarrer.", f"Error response from daemon: Bind for 0.0.0.0:{p[0]} failed: port is already allocated")
                    self.demarrer(c, premiere=False)
                self.ecrire(a)
                noms.append(c["nom"])
            return {"focus": noms[-1], "change": noms}, f"Le conteneur « {', '.join(noms)} » repart, avec les mêmes réglages (ports, variables, volumes) et les fichiers qu'il avait déjà.", [[f"docker {sous}", "relance un conteneur qui existe déjà, sans en créer un nouveau"]]
        if sous == "rm":
            force = any(a in ("-f", "--force") for a in args)
            noms = [a for a in args if not a.startswith("-")]
            if not noms:
                raise Refus("Dis quel conteneur supprimer : docker rm nom.", '"docker rm" requires at least 1 argument.')
            for a in noms:
                c = self.trouver(a)
                if c["etat"] == "running" and not force:
                    raise Refus(f"« {c['nom']} » tourne encore : Docker refuse de supprimer un conteneur en marche. Arrête-le d'abord avec docker stop {c['nom']}, ou force avec docker rm -f.",
                                f"Error response from daemon: cannot remove container \"/{c['nom']}\": container is running: stop the container before removing or force remove")
                self.conteneurs.remove(c)
                self.dernier_supprime[a] = c
                self.ecrire(a)
            gardes = sorted({s_ for a in noms for c in [self.dernier_supprime.get(a)] if c for s_, _, g in c["volumes"] if g == "volume"})
            return {"supprimes": noms}, f"Le conteneur « {', '.join(noms)} » est supprimé, avec tout ce qui avait été écrit dedans. L'image, elle, reste là." + (" Avec -f, Docker l'a d'abord arrêté." if force else "") + (f" Le volume « {', '.join(gardes)} », lui, est gardé, avec ses données." if gardes else ""), [["docker rm", "supprime un conteneur arrêté"], ["-f", "arrête puis supprime"], ["à savoir", "ce qui n'était pas dans un volume est perdu"]]
        if sous == "rmi":
            noms = [a for a in args if not a.startswith("-")]
            force = any(a in ("-f", "--force") for a in args)
            for a in noms:
                rep, tag = ref_image(a)
                cle = f"{rep}:{tag}"
                if cle not in self.images:
                    raise Refus(f"L'image {cle} n'est pas sur ton ordinateur. Regarde la liste avec docker images.", f"Error response from daemon: No such image: {cle}")
                utilise = [c for c in self.conteneurs if c["image"] == cle]
                if utilise and not force:
                    raise Refus(f"Le conteneur « {utilise[0]['nom']} » est fait à partir de cette image ({'en marche' if utilise[0]['etat'] == 'running' else 'même arrêté'}) : Docker refuse de la supprimer. Supprime d'abord le conteneur avec docker rm.",
                                f"Error response from daemon: conflict: unable to remove repository reference \"{a}\" (must force) - container {utilise[0]['id'][:12]} is using its referenced image {self.images[cle]['id']}")
                del self.images[cle]
                self.ecrire(f"Untagged: {cle}")
            return {"supprimees": noms}, f"L'image {', '.join(noms)} est supprimée du disque. Pour la réutiliser, Docker devra la retélécharger.", [["docker rmi", "supprime une image"], ["à savoir", "impossible tant qu'un conteneur l'utilise"]]
        if sous == "logs":
            noms = [a for a in args if not a.startswith("-")]
            if not noms:
                raise Refus("Dis de quel conteneur tu veux les messages : docker logs nom.", '"docker logs" requires exactly 1 argument.')
            c = self.trouver(noms[0])
            for x in c["logs"]:
                self.ecrire(x)
            fr = f"Tout ce que le programme de « {c['nom']} » a affiché depuis son démarrage" + (", même s'il est arrêté." if c["etat"] != "running" else ".")
            if not c["logs"]:
                fr = f"Le programme de « {c['nom']} » n'a rien affiché."
            if c["etat"] == "exited" and c["code"]:
                fr += " C'est ici qu'on lit pourquoi un conteneur s'est arrêté tout seul."
            return {"focus": c["nom"]}, fr, [["docker logs", "les messages du programme (sa sortie écran)"], ["-f", "suit les nouveaux messages en direct (Ctrl+C pour sortir)"]]
        if sous == "exec":
            i = 0
            it = False
            while i < len(args) and args[i].startswith("-"):
                it = it or "i" in args[i] or "t" in args[i]
                i += 1
            if i >= len(args) - 1:
                raise Refus("Écris le conteneur puis la commande : docker exec nom commande.", '"docker exec" requires at least 2 arguments.')
            c = self.trouver(args[i])
            if c["etat"] != "running":
                raise Refus(f"« {c['nom']} » est arrêté : on ne peut entrer que dans un conteneur en marche. Relance-le avec docker start {c['nom']}.",
                            f"Error response from daemon: container {c['id']} is not running")
            cmd = args[i + 1:]
            if cmd[0] in ("bash", "sh") and len(cmd) == 1:
                fr = f"Tu ouvres un terminal à l'intérieur de « {c['nom']} » : dans un vrai terminal, tes commandes s'exécuteraient dedans, jusqu'à exit."
                return {"focus": c["nom"]}, fr, [["docker exec -it", "lance une commande dans un conteneur qui tourne déjà"], ["bash", "un terminal ; exit pour en sortir"]]
            code, lignes, _ = self.lancer_programme(c, cmd)
            for x in lignes:
                self.ecrire(x)
            fr = f"La commande « {shlex.join(cmd)} » s'exécute à l'intérieur de « {c['nom']} », qui continue de tourner."
            return {"focus": c["nom"], "exec": True}, fr, [["docker exec", "lance une commande dans un conteneur qui tourne déjà"], [shlex.join(cmd), "la commande, exécutée dedans"]]
        if sous == "volume":
            if not args:
                raise Refus("docker volume create, ls ou rm ?", "Usage:  docker volume COMMAND")
            act, reste = args[0], args[1:]
            if act == "create":
                if not reste:
                    raise Refus("Donne un nom au volume : docker volume create donnees.", '"docker volume create" requires 1 argument.')
                self.volumes.setdefault(reste[0], {"nom": reste[0], "cree": l})
                self.ecrire(reste[0])
                return {"volume_neuf": reste[0]}, f"Le volume « {reste[0]} » est créé : un espace de stockage géré par Docker, qui ne disparaît pas avec les conteneurs.", [["docker volume create", "crée un volume vide"]]
            if act == "ls":
                self.ecrire("DRIVER    VOLUME NAME")
                for v in self.volumes:
                    self.ecrire(f"local     {v}")
                return {}, f"Les volumes : {len(self.volumes)}.", [["docker volume ls", "la liste des volumes"]]
            if act == "rm":
                for v in reste:
                    if v not in self.volumes:
                        raise Refus(f"Il n'y a pas de volume « {v} ».", f"Error response from daemon: get {v}: no such volume")
                    qui = next((c for c in self.conteneurs if any(x[0] == v for x in c["volumes"])), None)
                    if qui:
                        raise Refus(f"Le conteneur « {qui['nom']} » utilise encore ce volume : supprime d'abord le conteneur.", f"Error response from daemon: remove {v}: volume is in use - [{qui['id']}]")
                    del self.volumes[v]
                    self.bases.pop("volume:" + v, None)
                    self.ecrire(v)
                return {}, "Le volume est supprimé, avec toutes ses données : c'est définitif.", [["docker volume rm", "supprime un volume et ce qu'il contient"]]
            raise Refus(f"docker volume {act} n'est pas géré ici : create, ls ou rm.", f"docker: 'volume {act}' is not a docker command.")
        if sous in ("version", "--version", "-v"):
            self.ecrire("Docker version 27.4.0, build bde2b89")
            return {}, "La version de Docker installée.", [["docker --version", "vérifie que Docker est bien installé"]]
        raise Refus(f"« docker {sous} » n'est pas une commande connue (ou pas encore dans cette leçon). Les principales : run, ps, stop, start, rm, logs, exec, images, pull, rmi, volume.",
                    f"docker: '{sous}' is not a docker command.\nSee 'docker --help'")


    # ---------- construire une image ----------
    def construire(self, texte, tag, suivi=None, sans_cache=False):
        """docker build : exécute le Dockerfile instruction par instruction. suivi(instruction, état) est appelé après chacune."""
        instr = mi.lire_dockerfile(texte)
        if not instr:
            raise Refus("Le Dockerfile est vide.", "ERROR: failed to solve: the Dockerfile cannot be empty")
        ignore = self.contexte.get(".dockerignore", {}).get("texte", "").split("\n")
        ctx = {k: v for k, v in self.contexte.items() if not mi.ignorer(k, ignore)}
        ctx_mo = sum(mi.taille_fichier(v) for v in ctx.values())
        etapes_vraies = [x for x in instr if x[2].upper() in ("FROM", "WORKDIR", "COPY", "ADD", "RUN")]
        n_tot = len(etapes_vraies)
        lignes = ["[+] Building", " => [internal] load build definition from Dockerfile"]
        if ".dockerignore" in self.contexte:
            lignes.append(" => [internal] load .dockerignore")
        lignes.append(f" => [internal] load build context : transferring context: {taille_docker(ctx_mo)}")
        im, cle, couches, k, rate, total = None, "", [], 0, sans_cache, 0.0
        for (l, fin, mot, reste) in instr:
            M = mot.upper()
            if M not in mi.INSTRUCTIONS:
                raise Refus(f"« {mot} » n'est pas une instruction de Dockerfile. Les principales : FROM, WORKDIR, COPY, RUN, ENV, EXPOSE, CMD.",
                            f"ERROR: failed to solve: dockerfile parse error on line {l}: unknown instruction: {mot}", ligne=l)
            if im is None and M not in ("FROM", "ARG"):
                raise Refus("Un Dockerfile commence par FROM : l'image de départ, par exemple FROM python:3.12-slim.",
                            "ERROR: failed to solve: no build stage in current context", ligne=l)
            info = {"ligne": l, "fin": fin, "mot": M, "texte": f"{M} {reste}".strip(), "mo": 0.0, "cache": False, "secondes": 0.0, "lignes": []}
            if M == "ARG":
                suivi and suivi(info, im)
                continue
            if M == "FROM":
                base = reste.split()[0]
                try:
                    cleb, neuve = self.telecharger(base, bavard=False)
                except Refus as e:
                    raise Refus(e.fr, e.brut, ligne=l)
                b = self.images[cleb]
                k += 1
                im = {"nom": tag, "rep": ref_image(tag)[0], "tag": ref_image(tag)[1], "construite": True, "base": cleb, "fs": copy.deepcopy(b.get("fs", {})),
                      "workdir": b.get("workdir", "/"), "env": list(b.get("env", [])), "cmd": list(b.get("cmd", [])), "entrypoint": list(b.get("entrypoint", [])),
                      "expose": list(b.get("expose", [])), "paquets": dict(b.get("paquets", {})), "demandes": [], "user": b.get("user", "root"), "mo": b["mo"],
                      "couches": [], "ordre": []}
                info.update(mo=b["mo"], secondes=6.0 if neuve else 0.0, base=True)
                cle = mi.empreinte("FROM", cleb)
                lignes.append(f" => [{k}/{n_tot}] FROM docker.io/library/{cleb}" if "/" not in cleb else f" => [{k}/{n_tot}] FROM docker.io/{cleb}")
                couches.append(info); im["couches"].append(info); total += info["secondes"]
                suivi and suivi(info, im)
                continue
            if M in ("ENV", "EXPOSE", "CMD", "ENTRYPOINT", "USER", "LABEL", "VOLUME", "HEALTHCHECK"):
                if M == "ENV":
                    if "=" in reste.split()[0]:
                        for x in shlex.split(reste):
                            a, _, b_ = x.partition("=")
                            im["env"] = [e for e in im["env"] if e[0] != a] + [[a, b_]]
                    else:
                        a, _, b_ = reste.partition(" ")
                        im["env"] = [e for e in im["env"] if e[0] != a] + [[a, b_.strip()]]
                elif M == "EXPOSE":
                    im["expose"] += [int(x.split("/")[0]) for x in reste.split() if x.split("/")[0].isdigit()]
                elif M in ("CMD", "ENTRYPOINT"):
                    try:
                        v, forme = mi.forme_exec(reste)
                    except mi.Echec as e:
                        raise Refus(e.fr, e.brut, ligne=l)
                    if forme == "shell":
                        v = ["/bin/sh", "-c", reste]
                    im["cmd" if M == "CMD" else "entrypoint"] = v
                    im["forme"] = forme
                elif M == "USER":
                    im["user"] = reste.strip()
                info["meta"] = True
                cle = mi.empreinte(cle, info["texte"])
                im["ordre"].append(info["texte"])
                suivi and suivi(info, im)
                continue
            # WORKDIR, COPY, ADD, RUN : de vraies couches, avec cache
            k += 1
            contenu = None
            if M in ("COPY", "ADD"):
                mots = [x for x in shlex.split(reste) if not x.startswith("--")]
                if len(mots) < 2:
                    raise Refus("COPY attend au moins deux choses : ce qu'on copie, puis où on le met dans l'image. Par exemple : COPY calcul.py .", f"ERROR: failed to solve: dockerfile parse error on line {l}: COPY requires at least two arguments", ligne=l)
                srcs, dst = mots[:-1], mots[-1]
                choisis = {}
                for s in srcs:
                    s0 = s.rstrip("/")
                    if s0 in (".", ""):
                        trouves = dict(ctx)
                    elif s0 in ctx:
                        trouves = {s0: ctx[s0]}
                    else:
                        trouves = {kk: vv for kk, vv in ctx.items() if kk.startswith(s0 + "/")}
                    if not trouves:
                        exclu = s0 in self.contexte or any(kk.startswith(s0 + "/") for kk in self.contexte)
                        raise Refus((f"« {s0} » est bien dans ton dossier, mais .dockerignore l'exclut : il n'est pas envoyé à Docker." if exclu
                                     else f"Docker ne trouve pas « {s0} » dans le dossier du projet (le contexte de build). Vérifie le nom, et que le fichier est bien dans ce dossier."),
                                    f'ERROR: failed to solve: failed to compute cache key: failed to calculate checksum of ref: "/{s0}": not found', ligne=l)
                    dossier = dst.endswith("/") or dst in (".", "./") or len(srcs) > 1 or s0 in (".", "") or s0 not in ctx
                    for kk, vv in trouves.items():
                        rel = kk if s0 in (".", "") else (kk[len(s0) + 1:] if kk.startswith(s0 + "/") else kk.split("/")[-1])
                        cible = mi.chemin(im["workdir"], (dst.rstrip("/") + "/" + rel) if dossier else dst)
                        choisis[cible] = vv
                contenu = {kk: mi.empreinte(vv) for kk, vv in choisis.items()}
            cle = mi.empreinte(cle, info["texte"], contenu, im["workdir"])
            if not rate and cle in self.cache:
                im_c, info_c = self.cache[cle]
                im = copy.deepcopy(im_c)
                info.update(mo=info_c["mo"], cache=True, secondes=0.0, lignes=[])
                lignes.append(f" => CACHED [{k}/{n_tot}] {info['texte']}")
            else:
                rate = True
                if M == "WORKDIR":
                    im["workdir"] = mi.chemin(im["workdir"], reste.strip())
                    info["secondes"] = 0.1
                elif M in ("COPY", "ADD"):
                    im["fs"].update(copy.deepcopy(choisis))
                    info["mo"] = sum(mi.taille_fichier(v) for v in choisis.values())
                    info["secondes"] = 0.1 + info["mo"] / 200
                    info["fichiers"] = sorted(choisis)
                else:
                    self.run_build(im, reste, info)
                lignes.append(f" => [{k}/{n_tot}] {info['texte']}" + (f"   {info['secondes']:.1f}s" if info["secondes"] >= 1 else ""))
                lignes += ["    " + x for x in info["lignes"][-4:]]
                im["mo"] += info["mo"]
                im["ordre"].append(info["texte"])
                self.cache[cle] = (copy.deepcopy(im), dict(info))
            if info["cache"]:
                pass
            couches.append(info)
            im["couches"] = list(couches)
            total += info["secondes"]
            suivi and suivi(info, im)
        if im is None:
            raise Refus("Un Dockerfile commence par FROM.", "ERROR: failed to solve: no build stage in current context")
        cle_img = f"{im['rep']}:{im['tag']}"
        im.update(nom=cle_img, id=ident("img", cle, cle_img)[:12], cree=self.temps, mo=round(im["mo"], 3), couches=couches, secondes=round(total, 1),
                  ecoute=[], cmd=im["cmd"])
        lignes[0] = f"[+] Building {total:.1f}s ({k}/{n_tot}) FINISHED"
        lignes += [" => exporting to image", f" => => naming to docker.io/library/{cle_img}"]
        ancienne = self.images.get(cle_img)
        self.images[cle_img] = im
        self.build = {"tag": cle_img, "couches": couches, "secondes": round(total, 1), "mo": im["mo"], "ctx_mo": ctx_mo, "remplace": bool(ancienne)}
        return im, lignes

    def run_build(self, im, reste, info):
        """RUN pendant la construction : pip, apt-get, python, mkdir, echo… enchaînés avec &&."""
        for morceau in [x.strip() for x in reste.split("&&")]:
            mots = shlex.split(morceau)
            if not mots:
                continue
            p, a = mots[0], mots[1:]
            if p in ("pip", "pip3") or (p in ("python", "python3") and a[:2] == ["-m", "pip"]):
                if p.startswith("python"):
                    a = a[2:]
                if a[:1] != ["install"]:
                    continue
                demandes = []
                opts = [x for x in a[1:]]
                i = 0
                while i < len(opts):
                    x = opts[i]
                    if x in ("-r", "--requirement"):
                        f = opts[i + 1] if i + 1 < len(opts) else ""
                        pf = mi.chemin(im["workdir"], f)
                        if pf not in im["fs"]:
                            raise Refus(f"pip cherche {f} dans l'image, dans {im['workdir']}, et ne le trouve pas : il faut le copier avant, avec COPY {f} .",
                                        f"ERROR: Could not open requirements file: [Errno 2] No such file or directory: '{f}'\nERROR: failed to solve: process \"/bin/sh -c {reste}\" did not complete successfully: exit code: 1", ligne=info["ligne"])
                        req = mi.lire_requirements(im["fs"][pf].get("texte", ""))
                        demandes += req
                        info.setdefault("requirements", []).extend(n for n, _, _ in req)
                        i += 2
                        continue
                    if x.startswith("-") and x.split("=")[0] not in OPTIONS_PIP | OPTIONS_PIP_VALEUR:
                        proche = difflib.get_close_matches(x, sorted(OPTIONS_PIP | OPTIONS_PIP_VALEUR), n=1, cutoff=0.6)
                        nom = x if x.startswith("--") else x[:2]          # pip lit « -no… » comme l'option courte -n
                        raise Refus(f"pip ne connaît pas l'option {x}." + (f" Tu voulais sans doute écrire {proche[0]} : deux tirets au début, un seul entre les mots." if proche else " Vérifie son orthographe avec pip install --help."),
                                    f"\nUsage:   \n  pip install [options] <requirement specifier> [package-index-options] ...\n\nno such option: {nom}\nERROR: failed to solve: process \"/bin/sh -c {reste}\" did not complete successfully: exit code: 2", ligne=info["ligne"])
                    if x.split("=")[0] in OPTIONS_PIP_VALEUR and "=" not in x:
                        i += 2
                        continue
                    if not x.startswith("-"):
                        m = re.match(r"([A-Za-z0-9_.\-]+)(?:==([\w.]+))?", x)
                        demandes.append((m.group(1), m.group(2), "==" if m.group(2) else None))
                    i += 1
                try:
                    ajout, mo, sec, lignes = mi.installer(demandes, im["paquets"])
                except mi.Echec as e:
                    raise Refus(e.fr, e.brut + f"\nERROR: failed to solve: process \"/bin/sh -c {reste}\" did not complete successfully: exit code: 1", ligne=info["ligne"])
                im["paquets"].update(ajout)
                im["demandes"] += [n.lower() for n, _, _ in demandes]
                info["mo"] += mo + (0 if "--no-cache-dir" in a else mo * 0.25)
                info["secondes"] += sec + 1.5
                info["lignes"] += lignes
                info["paquets"] = sorted(ajout)
                if "--no-cache-dir" not in a:
                    info["cache_pip"] = True
            elif p in ("apt-get", "apt"):
                if a[:1] == ["update"]:
                    info["mo"] += 18; info["secondes"] += 4; info["lignes"].append("Reading package lists... Done")
                elif a[:1] == ["install"]:
                    noms = [x for x in a[1:] if not x.startswith("-")]
                    info["mo"] += 25 * len(noms); info["secondes"] += 6 * len(noms)
                    info["lignes"].append("Setting up " + ", ".join(noms) + " ...")
            elif p in ("python", "python3") and a and not a[0].startswith("-"):
                rc, sortie, neufs = mi.executer_script(im["fs"], im["workdir"], im["env"], im["paquets"], fichier=a[0], argv=a[1:])
                info["lignes"] += sortie
                info["secondes"] += 2
                if rc:
                    raise Refus("Le script lancé par RUN a échoué pendant la construction : l'image n'est pas créée. Lis son message d'erreur.",
                                "\n".join(sortie[-6:]) + f"\nERROR: failed to solve: process \"/bin/sh -c {reste}\" did not complete successfully: exit code: {rc}", ligne=info["ligne"])
                for kk, vv in neufs.items():
                    im["fs"][kk] = vv
                    info["mo"] += mi.taille_fichier(vv)
            elif p in ("mkdir", "rm", "chmod", "useradd", "adduser", "groupadd", "true", "cd", "ls"):
                info["secondes"] += 0.2
            elif p == "echo":
                if ">" in a:
                    i = a.index(">")
                    im["fs"][mi.chemin(im["workdir"], a[i + 1])] = {"texte": " ".join(a[:i]) + "\n"}
                info["secondes"] += 0.1
            else:
                raise Refus(f"La commande « {p} » n'existe pas dans l'image de départ : RUN ne peut lancer que ce qui y est installé.",
                            f"/bin/sh: 1: {p}: not found\nERROR: failed to solve: process \"/bin/sh -c {reste}\" did not complete successfully: exit code: 127", ligne=info["ligne"])

    def fs_conteneur(self, c, img):
        """Ce que voit le conteneur : les fichiers de l'image, ses propres écritures, ses volumes et les dossiers montés."""
        fs = copy.deepcopy(img.get("fs", {}))
        fs.update(copy.deepcopy(c.setdefault("fs_ecrit", {})))
        for src, dst, genre in c["volumes"]:
            dst = dst.rstrip("/")
            fs[dst + "/.dossier"] = {"texte": ""}        # le dossier monté existe toujours, même vide
            if genre == "volume":
                for k, v in self.donnees_volumes.get(src, {}).items():
                    fs[dst + "/" + k] = copy.deepcopy(v)
            else:
                s = src[2:] if src.startswith("./") else src.lstrip("/")
                s = "" if s in (".", "$(pwd)", "${PWD}") else s.rstrip("/")
                for k, v in self.contexte.items():
                    if not s or k.startswith(s + "/"):
                        fs[dst + "/" + (k[len(s) + 1:] if s else k)] = copy.deepcopy(v)
        return fs

    def ranger_ecrits(self, c, neufs):
        """Un fichier écrit par le programme va dans le conteneur… ou dans le volume, ou sur ton ordinateur s'il est monté."""
        for p, v in neufs.items():
            place = False
            for src, dst, genre in c["volumes"]:
                dst = dst.rstrip("/")
                if p.startswith(dst + "/"):
                    rel = p[len(dst) + 1:]
                    if genre == "volume":
                        self.donnees_volumes.setdefault(src, {})[rel] = v
                    else:
                        s = src[2:] if src.startswith("./") else src.lstrip("/")
                        s = "" if s in (".", "$(pwd)", "${PWD}") else s.rstrip("/")
                        nom = (s + "/" + rel) if s else rel
                        self.contexte[nom] = v
                        self.touches.add(nom)
                    place = True
                    break
            if not place:
                c.setdefault("fs_ecrit", {})[p] = v

    def resoudre_pg(self, source):
        """Ce que voit le programme du conteneur « source » quand il se connecte à PostgreSQL."""
        def joindre(hote, port, user, password, base):
            if hote in ("localhost", "127.0.0.1", "::1"):
                raise mi._OperationalError(f'connection to server at "{hote}" (127.0.0.1), port {port} failed: Connection refused\n\tIs the server running on that host and accepting TCP/IP connections?')
            cible = None
            for c in self.conteneurs:
                meme_reseau = source.get("reseau") and c.get("reseau") == source.get("reseau") and source["reseau"] not in ("bridge",)
                if meme_reseau and hote in (c["nom"], c.get("alias")):
                    cible = c
            if cible is None:
                if source.get("reseau") and hote in self.services_compose.get(source["reseau"], set()):
                    raise mi._OperationalError(f'connection to server at "{hote}", port {port} failed: Connection refused\n\tIs the server running on that host and accepting TCP/IP connections?')
                raise mi._OperationalError(f'could not translate host name "{hote}" to address: Name or service not known')
            if cible["etat"] != "running" or ref_image(cible["image"])[0] != "postgres" or port != 5432:
                raise mi._OperationalError(f'connection to server at "{hote}" ({ident("ip", hote)[:2]}), port {port} failed: Connection refused')
            env = dict(cible["env"])
            if password != env.get("POSTGRES_PASSWORD") and env.get("POSTGRES_HOST_AUTH_METHOD") != "trust":
                raise mi._OperationalError(f'connection to server at "{hote}", port 5432 failed: FATAL:  password authentication failed for user "{user}"')
            if user != env.get("POSTGRES_USER", "postgres"):
                raise mi._OperationalError(f'connection to server at "{hote}", port 5432 failed: FATAL:  role "{user}" does not exist')
            if base and base not in (env.get("POSTGRES_DB", env.get("POSTGRES_USER", "postgres")), "postgres"):
                raise mi._OperationalError(f'connection to server at "{hote}", port 5432 failed: FATAL:  database "{base}" does not exist')
            return self.bases[self.cle_base(cible)]
        return joindre

    def programme_image(self, c, img, cmd):
        """Le programme d'une image que tu as construite : du vrai Python, lancé avec ses fichiers et ses bibliothèques."""
        mi.RESEAU = self.resoudre_pg(c)
        tout = list(img.get("entrypoint", [])) + (list(cmd) if cmd else list(img.get("cmd", [])))
        if not tout:
            return 0, [], []
        if tout[:2] == ["/bin/sh", "-c"] and len(tout) > 2:
            tout = shlex.split(tout[2])
        prog, args = tout[0], tout[1:]
        env = list(img.get("env", [])) + [list(e) for e in c["env"]]
        wd = c.get("workdir") or img.get("workdir", "/")
        fs = self.fs_conteneur(c, img)
        paquets = img.get("paquets", {})
        if prog in ("python", "python3"):
            if args[:1] in (["--version"], ["-V"]):
                base = self.images.get(img.get("base"), {})
                return 0, [f"Python {VERSION_PY.get(base.get('tag', '3.12').replace('-slim', ''), '3.12.8')}"], []
            if args[:1] == ["-c"] and len(args) > 1:
                rc, lignes, neufs = mi.executer_script(fs, wd, env, paquets, code=args[1])
            elif args[:2] == ["-m", "pip"]:
                return 0, [f"{k}=={v}" for k, v in sorted(paquets.items())], []
            elif args and not args[0].startswith("-"):
                rc, lignes, neufs = mi.executer_script(fs, wd, env, paquets, fichier=args[0], argv=args[1:])
            else:
                return 0, [], []
            self.ranger_ecrits(c, neufs)
            return rc, lignes, []
        if prog == "uvicorn":
            if "uvicorn" not in paquets:
                return self.introuvable("uvicorn")
            cible = next((x for x in args if not x.startswith("-") and ":" in x), None)
            hote, port = "127.0.0.1", 8000
            for i, x in enumerate(args):
                if x == "--host" and i + 1 < len(args):
                    hote = args[i + 1]
                if x == "--port" and i + 1 < len(args) and args[i + 1].isdigit():
                    port = int(args[i + 1])
            if not cible:
                return 1, ["Usage: uvicorn [OPTIONS] APP", "Error: Missing argument 'APP'."], []
            srv, lignes, _ = mi.charger_asgi(fs, wd, env, paquets, cible)
            if srv is None:
                return 1, lignes, []
            c["asgi"] = srv
            if hote in ("0.0.0.0", "::"):
                ecoute = [port]
            else:
                ecoute, c["ecoute_local"] = [], [port]
            return None, lignes + ["INFO:     Started server process [1]", "INFO:     Waiting for application startup.", "INFO:     Application startup complete.",
                                   f"INFO:     Uvicorn running on http://{hote}:{port} (Press CTRL+C to quit)"], ecoute
        if prog in ("pip", "pip3") and args[:1] in (["list"], ["freeze"]):
            return 0, [f"{k}=={v}" for k, v in sorted(paquets.items())], []
        if prog == "ls":
            quoi = mi.chemin(wd, args[-1]) if args and not args[-1].startswith("-") else wd
            enfants = sorted({p[len(quoi.rstrip("/")) + 1:].split("/")[0] + ("/" if "/" in p[len(quoi.rstrip("/")) + 1:] else "") for p in fs if p.startswith(quoi.rstrip("/") + "/") and not p.endswith("/.dossier") or (p.startswith(quoi.rstrip("/") + "/") and p.count("/") > quoi.rstrip("/").count("/") + 1)})
            if not enfants and quoi not in ("/", wd):
                return 2, [f"ls: cannot access '{quoi}': No such file or directory"], []
            return 0, ["  ".join(enfants)] if enfants else [], []
        if prog == "cat" and args:
            p = mi.chemin(wd, args[0])
            if p not in fs:
                return 1, [f"cat: {args[0]}: No such file or directory"], []
            return 0, (["(fichier binaire)"] if "genere" in fs[p] else fs[p].get("texte", "").rstrip("\n").split("\n")), []
        if prog == "env":
            return 0, [f"{k}={v}" for k, v in env] + ["HOSTNAME=" + c["id"][:12]], []
        if prog == "pwd":
            return 0, [wd], []
        if prog == "whoami":
            return 0, [img.get("user", "root")], []
        if prog in ("echo", "sleep", "hostname", "sh", "bash", "true"):
            return self.lancer_programme_base(c, [prog, *args])
        return self.introuvable(prog)

    def lancer_programme_base(self, c, cmd):
        """Les petites commandes du système, communes à toutes les images."""
        prog, args = cmd[0], cmd[1:]
        if prog == "echo":
            return 0, [" ".join(args)], []
        if prog == "sleep":
            return (None if args and (args[0] in ("infinity", "inf") or (args[0].isdigit() and int(args[0]) > 5)) else 0), [], []
        if prog == "hostname":
            return 0, [c["id"][:12]], []
        return 0, [], []

    # ---------- les commandes de ton ordinateur : ls, cat, echo > fichier ----------
    def hote(self, mots, l, heredoc=None):
        p, a = mots[0], mots[1:]
        if p == "__heredoc__":
            nom = a[0]
            self.contexte[nom] = {"texte": heredoc}
            self.touches = {nom}
            return {"dossier": True}, f"Écrit le fichier {nom} dans ton dossier : {heredoc.count(chr(10))} ligne{'s' if heredoc.count(chr(10)) > 1 else ''}.", [["cat > fichier <<'EOF'", "écrit les lignes qui suivent dans le fichier, jusqu'à EOF"]]
        if p == "ls":
            noms = sorted({k.split("/")[0] + ("/" if "/" in k else "") for k in self.contexte if not k.startswith(".") or "-a" in a})
            self.ecrire("  ".join(noms))
            return {"dossier": True}, "Les fichiers du dossier du projet, sur ton ordinateur. C'est ce dossier que docker build envoie à Docker.", [["ls", "liste les fichiers du dossier"]]
        if p == "cat":
            if not a:
                raise Refus("cat attend un nom de fichier.", "cat: missing operand")
            f = self.contexte.get(a[0])
            if f is None:
                raise Refus(f"Il n'y a pas de fichier « {a[0]} » dans le dossier.", f"cat: {a[0]}: No such file or directory")
            for x in (["(fichier binaire)"] if "genere" in f else f.get("texte", "").rstrip("\n").split("\n")):
                self.ecrire(x)
            return {"dossier": True}, f"Le contenu de {a[0]}.", [["cat", "affiche un fichier"]]
        if p == "echo":
            if ">" in a or ">>" in a:
                i = a.index(">>") if ">>" in a else a.index(">")
                if i + 1 >= len(a):
                    raise Refus("Il manque le nom du fichier après >.", "bash: syntax error near unexpected token `newline'")
                nom, texte = a[i + 1], " ".join(a[:i]) + "\n"
                if a[i] == ">>":
                    ancien = self.contexte.get(nom, {}).get("texte", "")
                    if ancien and not ancien.endswith("\n"):
                        ancien += "\n"
                    self.contexte[nom] = {"texte": ancien + texte}
                    fr = f"Ajoute une ligne à la fin de {nom}."
                else:
                    self.contexte[nom] = {"texte": texte}
                    fr = f"Remplace tout le contenu de {nom} par cette ligne."
                self.touches = {nom}
                return {"dossier": True}, fr, [[">", "remplace le contenu du fichier"], [">>", "ajoute à la fin du fichier"]]
            self.ecrire(" ".join(a))
            return {}, "Affiche le texte.", [["echo", "affiche un texte"]]
        raise Refus(f"« {p} » n'est pas une commande de ce terminal.", f"bash: {p}: command not found")


    # ---------- Docker Compose ----------
    def fichier_compose(self):
        for n in mc.NOMS:
            if n in self.contexte:
                return n
        raise Refus("Il n'y a pas de fichier compose.yaml dans le dossier du projet : docker compose ne sait pas quoi lancer.",
                    "no configuration file provided: not found")

    def lire_compose(self):
        nom = self.fichier_compose()
        try:
            doc, pos, blocs = mc.lire(self.contexte[nom]["texte"])
        except ValueError as e:
            fr, brut, ligne = e.args
            raise Refus(fr, brut, ligne=ligne)
        declares = set((doc.get("volumes") or {}).keys())
        for s, cfg in doc["services"].items():
            if cfg is not None and not isinstance(cfg, dict):
                raise Refus(f"Le bloc du service « {s} » est mal indenté : ses réglages (image, ports…) doivent être décalés de quatre espaces, sous son nom.",
                            f"services.{s} must be a mapping", ligne=pos.get(s, [None])[0])
            cfg = cfg or {}
            doc["services"][s] = cfg
            if not cfg.get("image") and not cfg.get("build"):
                raise Refus(f"Le service {s} n'a ni image: ni build: — Docker ne sait pas quoi lancer.", f'service "{s}" has neither an image nor a build context specified: invalid compose project', ligne=pos.get(s, [None])[0])
            for v in cfg.get("volumes") or []:
                src = str(v).split(":")[0]
                if ":" in str(v) and not src.startswith((".", "/", "~", "$")) and src not in declares:
                    raise Refus(f"Le service {s} utilise le volume « {src} », mais il n'est pas déclaré : ajoute tout en bas un bloc volumes: avec {src}: dedans.",
                                f'service "{s}" refers to undefined volume {src}: invalid compose project', ligne=pos.get(s, [None])[0])
        return doc, pos, blocs

    def nom_c(self, s, cfg):
        return cfg.get("container_name") or f"{self.projet}-{s}-1"

    def compose(self, args, l, suivi=None):
        if not args:
            raise Refus("docker compose up, ps, logs, exec, stop, down… ?", "Usage:  docker compose [OPTIONS] COMMAND")
        act, reste = args[0], args[1:]
        if act == "up":
            return self.compose_up(reste, l, suivi)
        doc, pos, blocs = self.lire_compose()
        services = doc["services"]
        reseau = f"{self.projet}_default"
        noms = [x for x in reste if not x.startswith("-")]
        if act == "ps":
            lignes = [["NAME", "IMAGE", "SERVICE", "STATUS", "PORTS"]]
            for s, cfg in services.items():
                c = self.trouver(self.nom_c(s, cfg), False)
                if c and (c["etat"] == "running" or "-a" in reste):
                    lignes.append([c["nom"], c["image"].replace(":latest", ""), s, f"Up {duree(self.temps - c['debut'])}" if c["etat"] == "running" else f"Exited ({c['code']})",
                                   ", ".join(f"0.0.0.0:{h}->{p}/tcp" for h, p in c["ports"]) if c["etat"] == "running" else ""])
            larg = [max(len(r[i]) for r in lignes) for i in range(5)]
            for r in lignes:
                self.ecrire("   ".join(v.ljust(w) for v, w in zip(r, larg)).rstrip())
            return {"liste": True}, f"Les conteneurs de ce projet Compose : {len(lignes) - 1} en marche." + ("" if "-a" in reste else " -a montre aussi ceux qui se sont arrêtés."), [["docker compose ps", "seulement les conteneurs du projet"], ["SERVICE", "le nom du service dans compose.yaml"]]
        if act == "logs":
            for s, cfg in services.items():
                if noms and s not in noms:
                    continue
                c = self.trouver(self.nom_c(s, cfg), False)
                if c:
                    for x in c["logs"]:
                        self.ecrire(f"{s}-1  | {x}")
            if noms and noms[0] not in services:
                raise Refus(f"Il n'y a pas de service « {noms[0]} » dans compose.yaml. Les services : {', '.join(services)}.", f"no such service: {noms[0]}")
            return {"focus": self.nom_c(noms[0], services[noms[0]]) if noms else None}, ("Les messages du service " + noms[0] if noms else "Les messages de tous les services, chacun préfixé par son nom") + ".", [["docker compose logs", "les messages des services"], ["service", "un seul service"]]
        if act == "exec":
            opts = [x for x in reste if x.startswith("-")]
            i = len([x for x in reste[:len(reste)] if False])
            j = 0
            while j < len(reste) and reste[j].startswith("-"):
                j += 2 if reste[j] in ("-u", "--user", "-w", "--workdir", "-e") else 1
            if j >= len(reste) - 1:
                raise Refus("Écris le service puis la commande : docker compose exec base psql …", '"docker compose exec" requires at least 2 arguments.')
            s, cmd = reste[j], reste[j + 1:]
            if s not in services:
                raise Refus(f"Il n'y a pas de service « {s} » dans compose.yaml. Les services : {', '.join(services)}." + (" Avec Compose, on donne le nom du service, pas celui du conteneur." if any(self.nom_c(x, services[x]) == s for x in services) else ""), f"service \"{s}\" is not running")
            return self.commande(["docker", "exec", self.nom_c(s, services[s]), *cmd], l)
        if act in ("stop", "start", "restart"):
            fait = []
            for s, cfg in services.items():
                if noms and s not in noms:
                    continue
                c = self.trouver(self.nom_c(s, cfg), False)
                if c is None:
                    continue
                if act in ("stop", "restart") and c["etat"] == "running":
                    self.arreter(c)
                if act in ("start", "restart") and c["etat"] != "running":
                    self.demarrer(c)
                self.ecrire(f" ✔ Container {c['nom']}  {'Stopped' if act == 'stop' else 'Started'}")
                fait.append(c["nom"])
            return {"change": fait}, ("Les services s'arrêtent : leurs conteneurs restent là, avec leurs données." if act == "stop" else "Les services repartent, avec leurs réglages et leurs données."), [[f"docker compose {act}", "agit sur tous les services du projet"]]
        if act in ("down", "rm"):
            supprimes = []
            for s, cfg in reversed(list(services.items())):
                c = self.trouver(self.nom_c(s, cfg), False)
                if c:
                    if c["etat"] == "running":
                        self.arreter(c)
                    if c in self.conteneurs:
                        self.conteneurs.remove(c)
                    self.ecrire(f" ✔ Container {c['nom']}  Removed")
                    supprimes.append(c["nom"])
            if act == "down":
                if reseau in self.reseaux:
                    del self.reseaux[reseau]
                    self.ecrire(f" ✔ Network {reseau}  Removed")
                if "-v" in reste or "--volumes" in reste:
                    for v in (doc.get("volumes") or {}):
                        n = f"{self.projet}_{v}"
                        if n in self.volumes:
                            del self.volumes[n]
                            self.donnees_volumes.pop(n, None)
                            self.bases.pop("volume:" + n, None)
                            self.ecrire(f" ✔ Volume {n}  Removed")
            fr = "Les conteneurs du projet et son réseau sont supprimés. Les volumes, eux, sont gardés : au prochain up, les données sont toujours là."
            if "-v" in reste or "--volumes" in reste:
                fr = "Tout est supprimé, volumes compris : les données de la base sont perdues pour de bon."
            return {"supprimes": supprimes}, fr, [["docker compose down", "arrête et supprime conteneurs et réseau"], ["-v", "supprime aussi les volumes, donc les données"]]
        if act == "build":
            for s, cfg in services.items():
                if cfg.get("build"):
                    self.compose_build(s, cfg)
            return {"build": True}, "Les images des services qui ont un build: sont construites.", [["docker compose build", "construit sans lancer"]]
        raise Refus(f"« docker compose {act} » n'est pas géré ici : up, ps, logs, exec, stop, start, restart, down, build.", f"unknown docker command: \"compose {act}\"")

    def compose_build(self, s, cfg):
        b = cfg["build"]
        ctx, fichier = (b, "Dockerfile") if isinstance(b, str) else (b.get("context", "."), b.get("dockerfile", "Dockerfile"))
        chemin = fichier if ctx in (".", "./") else ctx.rstrip("/").lstrip("./") + "/" + fichier
        if chemin not in self.contexte:
            raise Refus(f"Le service {s} doit être construit (build: {ctx}), mais il n'y a pas de {chemin} dans le dossier.", f"failed to solve: failed to read dockerfile: open {chemin}: no such file or directory")
        tag = cfg.get("image") or f"{self.projet}-{s}"
        im, lignes = self.construire(self.contexte[chemin]["texte"], tag)
        for x in lignes:
            if x.startswith(" =>") and "[internal]" not in x:
                self.ecrire(x.replace(" => ", f" => [{s} ", 1).replace("[" + s + " CACHED", "CACHED [" + s, 1) if False else x)
        return im["nom"]

    def compose_up(self, reste, l, suivi=None):
        doc, pos, blocs = self.lire_compose()
        services = doc["services"]
        detache = "-d" in reste or "--detach" in reste
        reconstruire = "--build" in reste
        reseau = f"{self.projet}_default"
        self.services_compose[reseau] = set(services)
        evts = []
        if reseau not in self.reseaux:
            self.reseaux[reseau] = {"nom": reseau}
            self.ecrire(f" ✔ Network {reseau}  Created")
            evts.append(("reseau", None))
        for v in (doc.get("volumes") or {}):
            n = f"{self.projet}_{v}"
            if n not in self.volumes:
                self.volumes[n] = {"nom": n, "cree": l}
                self.ecrire(f' ✔ Volume "{n}"  Created')
                evts.append(("volume", v))
                suivi and suivi("volume", v, {"volume_neuf": n})
        try:
            ordre = mc.ordre(services)
        except ValueError as e:
            raise Refus(e.args[0], e.args[1])
        lances = []
        for s in ordre:
            cfg = services[s]
            nom = self.nom_c(s, cfg)
            image = cfg.get("image")
            neuve = False
            if cfg.get("build"):
                tag = cfg.get("image") or f"{self.projet}-{s}"
                deja = f"{ref_image(tag)[0]}:{ref_image(tag)[1]}" in self.images
                if reconstruire or not deja:
                    image = self.compose_build(s, cfg)
                    neuve = True
                else:
                    image = tag
            ancien = self.trouver(nom, False)
            if ancien and ancien["nom"] == nom:
                if neuve:
                    if ancien["etat"] == "running":
                        self.arreter(ancien)
                    self.conteneurs.remove(ancien)
                elif ancien["etat"] == "running":
                    self.ecrire(f" ✔ Container {nom}  Running")
                    suivi and suivi("service", s, {"focus": nom})
                    continue
                else:
                    self.demarrer(ancien)
                    self.ecrire(f" ✔ Container {nom}  Started")
                    suivi and suivi("service", s, {"focus": nom, "change": [nom]})
                    continue
            args = ["-d", "--name", nom, "--network", reseau]
            for p in cfg.get("ports") or []:
                args += ["-p", str(p)]
            for k, v in mc.liste_env(cfg.get("environment")):
                args += ["-e", f"{k}={v}"]
            for v in cfg.get("volumes") or []:
                v = str(v)
                src = v.split(":")[0]
                if not src.startswith((".", "/", "~", "$")):
                    v = f"{self.projet}_{v}"
                args += ["-v", v]
            if cfg.get("working_dir"):
                args += ["-w", cfg["working_dir"]]
            args.append(image)
            cmd = cfg.get("command")
            if cmd:
                args += cmd if isinstance(cmd, list) else shlex.split(str(cmd))
            avant = len(self.sortie)
            try:
                c, _ = self.run(args, l)
            except Refus as e:
                raise Refus(f"Service {s} : " + e.fr[0].lower() + e.fr[1:], e.brut, ligne=pos.get(s, [None])[0])
            del self.sortie[avant:]
            c["alias"], c["service"], c["detache"] = s, s, detache
            self.ecrire(f" ✔ Container {nom}  Started")
            lances.append(c)
            suivi and suivi("service", s, {"focus": nom, "neuf": nom, "image_neuve": c["image"] if neuve else None})
        if not detache:
            for c in lances:
                for x in c["logs"]:
                    self.ecrire(f"{c['service']}-1  | {x}")
        fr = (f"Compose lit compose.yaml et lance {len(services)} service{'s' if len(services) > 1 else ''} dans l'ordre : {', '.join(ordre)}. Ils partagent le réseau {reseau} : chacun joint les autres par leur nom de service."
              + ("" if detache else " Sans -d, le terminal reste accroché aux messages des services (Ctrl+C les arrête)."))
        arretes = [c["service"] for c in lances if c["etat"] != "running"]
        if arretes:
            fr += f" Attention : {', '.join(arretes)} s'est arrêté aussitôt" + (" (c'est normal pour un traitement qui fait son travail puis s'arrête)." if all(c["code"] == 0 for c in lances if c["etat"] != "running") else " avec une erreur : lis docker compose logs.")
        return {"focus": None}, fr, [["docker compose up", "crée le réseau, les volumes et un conteneur par service"], ["-d", "en arrière-plan"], ["--build", "reconstruit les images des services qui ont un build:"]]

    # ---------- l'état de la machine, pour le dessin ----------
    def photo(self, chg):
        def cont(c):
            return {"nom": c["nom"], "id": c["id"][:12], "image": c["image"].replace(":latest", ""), "etat": c["etat"], "code": c["code"],
                    "ports": c["ports"], "ecoute": c.get("ecoute", []) + c.get("ecoute_local", []), "local": c.get("ecoute_local", []),
                    "env": [[k, v if "PASS" not in k.upper() and "SECRET" not in k.upper() else "•" * min(8, len(v))] for k, v in c["env"]],
                    "volumes": c["volumes"], "detache": c["detache"], "cmd": shlex.join(c["cmd"]) if c["cmd"] else None, "api": bool(c.get("asgi")),
                    "service": c.get("service"), "reseau": c.get("reseau") if c.get("reseau") not in (None, "bridge") else None,
                    "neuf": c["nom"] == chg.get("neuf"), "change": c["nom"] in (chg.get("change") or []) or c["nom"] == chg.get("focus")}
        res = {"t": "docker",
               "images": [{"nom": i["nom"].replace(":latest", ""), "taille": taille_txt(i["mo"]), "neuf": i["nom"] == chg.get("image_neuve"), "faite": bool(i.get("construite"))} for i in self.images.values()],
               "conteneurs": [cont(c) for c in self.conteneurs],
               "volumes": [{"nom": v, "neuf": v == chg.get("volume_neuf") or any(c["nom"] == chg.get("neuf") and any(x[0] == v for x in c["volumes"]) for c in self.conteneurs),
                            "fichiers": sorted(self.donnees_volumes.get(v, {}))} for v in self.volumes],
               "curl": chg.get("curl"), "focus": chg.get("focus"), "supprimes": chg.get("supprimes") or [], "liste": bool(chg.get("liste"))}
        if self.contexte:
            res["dossier"] = [{"nom": k, "neuf": k in self.touches, "taille": taille_txt(mi.taille_fichier(v)) if mi.taille_fichier(v) >= 0.1 else None} for k, v in sorted(self.contexte.items())]
        b = chg.get("construction") or (self.build if chg.get("build") else None)
        if b:
            res["build"] = {"tag": b["tag"].replace(":latest", ""), "secondes": b.get("secondes"), "mo_n": round(b.get("mo") or 0, 1), "fini": not chg.get("construction"), "mo": taille_txt(b["mo"]) if b.get("mo") else None, "en_cours": b.get("en_cours"),
                            "ctx": taille_txt(b["ctx_mo"]) if b.get("ctx_mo") is not None else None,
                            "couches": [{"ligne": c_["ligne"], "texte": c_["texte"], "mo": taille_txt(c_["mo"]) if c_["mo"] >= 0.01 else "", "cache": c_["cache"], "meta": bool(c_.get("meta")),
                                         "secondes": c_["secondes"], "paquets": c_.get("paquets", []), "fichiers": c_.get("fichiers", [])} for c_ in b["couches"]],
                            "fs": b.get("fs"), "workdir": b.get("workdir"), "cmd": b.get("cmd")}
        return res

    def etat(self):
        """Ce que le correcteur compare."""
        return {"conteneurs": {c["nom"]: {"image": c["image"], "etat": c["etat"], "code": c["code"], "ports": sorted(map(tuple, c["ports"])),
                                         "env": dict(c["env"]), "volumes": sorted((s, d) for s, d, _ in c["volumes"]), "detache": c["detache"],
                                         "cmd": c["cmd"], "auto": c["auto"], "rm": c["rm"]} for c in self.conteneurs},
                "images": sorted(self.images), "volumes": sorted(self.volumes), "curls": self.curls,
                "construites": {k: {"fs": sorted(v["fs"]), "workdir": v["workdir"], "cmd": v["cmd"], "paquets": sorted(v["paquets"]), "demandes": v["demandes"], "base": v["base"],
                                    "env": dict(map(tuple, v["env"])), "expose": v["expose"], "ordre": v["ordre"], "user": v["user"], "mo": v["mo"]}
                                for k, v in self.images.items() if v.get("construite")},
                "dossier": {k: v.get("texte") for k, v in self.contexte.items()}, "volumes_donnees": {k: sorted(v) for k, v in self.donnees_volumes.items()}}


# ---------- découper le texte en commandes ----------
HEREDOC = re.compile(r"""^\s*cat\s*>\s*(\S+)\s*<<\s*-?\s*['"]?(\w+)['"]?\s*$""")


def commandes(code):
    """Une commande par ligne ; \\ continue sur la ligne suivante ; # commence un commentaire.
    cat > fichier <<'EOF' … EOF écrit un fichier (un « heredoc »)."""
    res, buf, debut = [], "", None
    lignes = code.split("\n")
    i = 0
    while i < len(lignes):
        t = lignes[i].rstrip()
        n = i + 1
        i += 1
        if not buf:
            m = HEREDOC.match(t)
            if m:
                fin, corps = n, []
                while i < len(lignes) and lignes[i].strip() != m.group(2):
                    corps.append(lignes[i])
                    i += 1
                fin = i + 1 if i < len(lignes) else len(lignes)
                i += 1
                res.append((n, fin, f"__heredoc__ {shlex.quote(m.group(1))}", "\n".join(corps) + "\n"))
                continue
            if not t.strip() or t.strip().startswith("#"):
                continue
        if debut is None:
            debut = n
        if t.endswith("\\"):
            buf += t[:-1] + " "
            continue
        buf += t
        res.append((debut, n, buf.strip(), None))
        buf, debut = "", None
    if buf:
        res.append((debut, debut, buf.strip(), None))
    return res


def est_dockerfile(code):
    for l in code.split("\n"):
        s = l.strip()
        if s and not s.startswith("#"):
            return s.split()[0] in ("FROM", "ARG")
    return False


def est_compose(code):
    for l in code.split("\n"):
        s = l.strip()
        if s and not s.startswith("#"):
            return re.match(r"(services|version|name)\s*:", s) is not None
    return False


def est_docker(code):
    if est_dockerfile(code) or est_compose(code):
        return True
    c = commandes(code)
    return bool(c) and re.match(r"(docker|curl|__heredoc__)\b", c[0][2]) is not None


def pas(debut, fin, d, chg, fr, morceaux, partie, avant, **plus):
    return {"l": debut, "fin": fin, "vars": {}, "calc": None, "note": None, "boucles": [], "out": "\n".join(d.sortie), "fn": None,
            "fr": fr, "morceaux": morceaux, "partie": partie, "tamis": d.photo(chg or {}), "nouveau": "\n".join(d.sortie[avant:]), **plus}


EXPLIQUE_DF = {
    "FROM": ("L'image de départ : tout ce qu'elle contient (le système, Python…) devient la première couche.", [["FROM", "l'image de départ, téléchargée si besoin"], ["-slim", "une version légère, sans les outils inutiles"]]),
    "WORKDIR": ("Le dossier de travail dans l'image : les commandes suivantes s'y placent, et il est créé s'il n'existe pas.", [["WORKDIR", "comme un cd, pour la suite du Dockerfile et pour le conteneur"]]),
    "COPY": ("Copie des fichiers de ton dossier dans l'image.", [["COPY source destination", "de ton ordinateur vers l'image"], [".", "le dossier de travail (WORKDIR)"]]),
    "ADD": ("Comme COPY (COPY est à préférer pour de simples fichiers).", [["ADD", "COPY, avec en plus les archives et les adresses web"]]),
    "RUN": ("Lance une commande pendant la construction ; ce qu'elle installe ou crée est gardé dans l'image.", [["RUN", "exécuté une fois, au build, pas à chaque lancement"]]),
    "ENV": ("Une variable d'environnement, présente dans chaque conteneur créé à partir de l'image.", [["ENV", "une valeur par défaut, que docker run -e peut remplacer"]]),
    "EXPOSE": ("Indique le port sur lequel le programme écoute. C'est une documentation : seul -p au lancement relie vraiment le port.", [["EXPOSE", "« ce programme écoute ici »"]]),
    "CMD": ("La commande lancée au démarrage de chaque conteneur. Rien ne s'exécute au build.", [["CMD [\"…\"]", "la forme conseillée : chaque mot entre guillemets"], ["docker run image commande", "remplace CMD"]]),
    "ENTRYPOINT": ("Le programme toujours lancé ; CMD lui donne ses arguments par défaut.", [["ENTRYPOINT", "fixe le programme"]]),
    "USER": ("Les commandes suivantes, et le conteneur, tournent sous cet utilisateur plutôt que root.", [["USER", "moins de droits : plus sûr"]]),
    "ARG": ("Une valeur utilisable seulement pendant le build.", [["ARG", "un paramètre du build, pas du conteneur"]]),
    "LABEL": ("Une étiquette d'information sur l'image.", [["LABEL", "auteur, version…"]]),
}


def executer(code, config=None):
    config = config or {}
    r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "docker": True}
    d = Docker(config)
    if config.get("mode") == "dockerfile" or est_dockerfile(code):
        return executer_dockerfile(code, config, r, d)
    if config.get("mode") == "compose" or est_compose(code):
        return executer_compose(code, config, r, d)
    cmds = commandes(code)
    if len(cmds) > 60:
        r["trop"] = True
        cmds = cmds[:60]
    for debut, fin, texte, heredoc in cmds:
        d.temps += 3
        if not jouer(d, r, debut, fin, texte, heredoc):
            break
    r["sortie"] = "\n".join(d.sortie) + ("\n" if d.sortie else "")
    return r, d


def jouer(d, r, debut, fin, texte, heredoc=None, ligne_pas=None):
    """Joue une commande ; ajoute son étape ; renvoie False si Docker l'a refusée."""
    avant = len(d.sortie)
    mots = []
    lp = ligne_pas or (debut, fin)
    try:
        try:
            mots = shlex.split(texte, comments=True)
        except ValueError:
            raise Refus("Un guillemet n'est pas refermé sur cette ligne.", "unexpected EOF while looking for matching quote")
        chg, fr, morceaux = d.commande(mots, debut, heredoc)
    except Exception as e:
        if not isinstance(e, Refus):      # un cas que la simulation ne sait pas jouer : on le dit, sans planter
            e = Refus("Cette commande est juste peut-être, mais le Docker de l'appli ne sait pas encore la jouer. Essaie-la dans un vrai terminal.", f"(simulation) {type(e).__name__}: {e}")
        r["erreur"] = {"type": "Docker", "ligne": lp[0], "fr": e.fr, "msg": e.brut.split("\n")[-1][:200], "brut": e.brut}
        for x in e.brut.split("\n"):
            d.ecrire(x)
        r["steps"].append(pas(lp[0], lp[1], d, {}, "Docker refuse cette commande.", [], mots[1] if len(mots) > 1 and mots[0] == "docker" else (mots[0] if mots else "docker"), avant, erreur=True))
        return False
    partie = (("compose " + mots[2]) if len(mots) > 2 and mots[1] == "compose" else mots[1]) if mots[0] == "docker" and len(mots) > 1 else ("fichier" if mots[0] == "__heredoc__" else mots[0])
    r["steps"].append(pas(lp[0], lp[1], d, chg, fr, morceaux, partie, avant, **({"commande": texte, "cle": f"{lp[0]}-lancer-{len(r['steps'])}"} if ligne_pas else {})))
    return True


def executer_dockerfile(code, config, r, d):
    """Le Dockerfile est dans l'éditeur : une étape par instruction, puis les commandes de lancement de la leçon."""
    tag = config.get("tag", "mon-image")
    d.contexte["Dockerfile"] = {"texte": code}
    cmds = []
    etat = {"couches": []}
    instr = mi.lire_dockerfile(code)

    def suivi(info, im):
        d.temps += 1
        etat["couches"].append(info)
        b = {"tag": tag, "couches": list(etat["couches"]), "en_cours": len(etat["couches"]) - 1, "mo": im["mo"] if im else 0,
             "fs": sorted(im["fs"]) if im else [], "workdir": im["workdir"] if im else "/", "cmd": shlex.join(im["cmd"]) if im and im.get("cmd") else None}
        fr, morceaux = EXPLIQUE_DF.get(info["mot"], ("", []))
        if info["mot"] == "FROM":
            fr += f" ({taille_txt(info['mo'])})"
        if info.get("cache"):
            fr = "CACHED : rien n'a changé avant cette ligne ni dans ce qu'elle utilise, Docker reprend la couche déjà construite. " + fr
        if info.get("fichiers"):
            fr += " Copié : " + ", ".join(f.split("/")[-1] if len(info["fichiers"]) < 6 else f for f in info["fichiers"][:8]) + ("…" if len(info["fichiers"]) > 8 else "") + "."
        if info.get("paquets"):
            fr += f" pip installe {len(info['paquets'])} paquets ({', '.join(info['paquets'][:6])}{'…' if len(info['paquets']) > 6 else ''}) : {taille_txt(info['mo'])}, environ {info['secondes']:.0f} s."
        if info["mot"] == "WORKDIR":
            fr += f" Ici : {im['workdir']}."
        r["steps"].append(pas(info["ligne"], info["fin"], d, {"construction": b}, fr.strip(), morceaux, info["mot"], len(d.sortie)))
    try:
        im, lignes = d.construire(code, tag, suivi=suivi)
    except Refus as e:
        lg = e.ligne or (instr[0][0] if instr else 1)
        r["erreur"] = {"type": "Docker", "ligne": lg, "fr": e.fr, "msg": e.brut.split("\n")[-1][:200], "brut": e.brut}
        for x in e.brut.split("\n"):
            d.ecrire(x)
        b = {"tag": tag, "couches": list(etat["couches"]), "en_cours": None, "mo": 0}
        r["steps"].append(pas(lg, lg, d, {"construction": b}, "La construction s'arrête ici : l'image n'est pas créée.", [], "build", 0, erreur=True))
        r["sortie"] = "\n".join(d.sortie) + "\n"
        return r, d
    for x in lignes:
        d.ecrire(x)
    if r["steps"]:
        r["steps"][-1]["out"] = "\n".join(d.sortie)
        r["steps"][-1]["nouveau"] = "\n".join(lignes)
        r["steps"][-1]["tamis"] = d.photo({"build": True, "image_neuve": im["nom"]})
    ligne_cmd = next((x for x in reversed(instr) if x[2].upper() in ("CMD", "ENTRYPOINT")), instr[-1])
    for texte in config.get("lancer", [f"docker run --rm {tag}"]):
        d.temps += 3
        if not jouer(d, r, ligne_cmd[0], ligne_cmd[1], texte, ligne_pas=(ligne_cmd[0], ligne_cmd[1])):
            break
        s = r["steps"][-1]
        s["fr"] = f"Au lancement ({texte}) : " + s["fr"][0].lower() + s["fr"][1:]
    r["sortie"] = "\n".join(d.sortie) + ("\n" if d.sortie else "")
    return r, d


def executer_compose(code, config, r, d):
    """compose.yaml est dans l'éditeur : une étape par service lancé, puis les commandes de la leçon."""
    d.contexte["compose.yaml"] = {"texte": code}
    try:
        doc, pos, blocs = mc.lire(code)
    except ValueError as e:
        fr, brut, ligne = e.args
        r["erreur"] = {"type": "Docker", "ligne": ligne or 1, "fr": fr, "msg": brut, "brut": brut}
        d.ecrire(brut)
        r["steps"].append(pas(ligne or 1, ligne or 1, d, {}, "Compose ne peut pas lire ce fichier.", [], "compose", 0, erreur=True))
        r["sortie"] = "\n".join(d.sortie) + "\n"
        return r, d
    n_lignes = code.rstrip("\n").count("\n") + 1
    vus = []

    def suivi(genre, nom, chg):
        d.temps += 2
        if genre == "service":
            l0, l1 = pos.get(nom, [1, 1])
            c = d.trouver(chg.get("focus") or "", False)
            img = (doc["services"][nom] or {}).get("image")
            fr = f"Le service {nom} : un conteneur {c['nom'] if c else ''}, " + (f"à partir de l'image {img}." if img else "à partir de l'image construite avec le Dockerfile du dossier (build).")
            if c is not None:
                if c["ports"]:
                    fr += " Joignable depuis ton ordinateur sur le port " + ", ".join(str(h) for h, _ in c["ports"]) + "."
                if c["etat"] != "running":
                    fr += f" Il s'est arrêté (code {c['code']})" + (" : son travail est fini." if c["code"] == 0 else " : lis ses messages avec docker compose logs " + nom + ".")
                dep = (doc["services"][nom] or {}).get("depends_on")
                if dep:
                    fr += f" Il démarre après {', '.join(dep if isinstance(dep, list) else list(dep))} (depends_on)."
            morceaux = [["image / build", "l'image à lancer, ou le dossier à construire"], ["ports", "comme -p"], ["environment", "comme -e"], ["volumes", "comme -v"], ["depends_on", "démarre après ces services"]]
        else:
            l0, l1 = blocs.get("volumes", [n_lignes, n_lignes])
            fr = f"Le volume {d.projet}_{nom} est créé : Compose préfixe ses noms par celui du projet (le dossier)."
            morceaux = [["volumes:", "les volumes nommés du projet, déclarés tout en bas"]]
        r["steps"].append(pas(l0, l1, d, chg, fr, morceaux, nom if genre == "service" else "volume", len(d.sortie)))
        vus.append(nom)
    lancer = config.get("lancer", ["docker compose up -d"])
    for i, texte in enumerate(lancer):
        mots = shlex.split(texte)
        if mots[:3] == ["docker", "compose", "up"] and i == 0:
            avant = len(d.sortie)
            try:
                chg, fr, morceaux = d.compose(mots[2:], 1, suivi=suivi)
            except Refus as e:
                lg = e.ligne or 1
                r["erreur"] = {"type": "Docker", "ligne": lg, "fr": e.fr, "msg": e.brut.split("\n")[-1][:200], "brut": e.brut}
                for x in e.brut.split("\n"):
                    d.ecrire(x)
                r["steps"].append(pas(lg, lg, d, {}, "Compose s'arrête ici.", [], "compose", avant, erreur=True))
                break
            if r["steps"]:
                r["steps"][-1]["out"] = "\n".join(d.sortie)
            continue
        d.temps += 3
        if not jouer(d, r, 1, 1, texte, ligne_pas=(1, 1)):
            break
        s = r["steps"][-1]
        s["fr"] = f"Ensuite ({texte}) : " + s["fr"][0].lower() + s["fr"][1:]
    r["sortie"] = "\n".join(d.sortie) + ("\n" if d.sortie else "")
    return r, d


# ---------- corriger ----------
def nom_image(x):
    return x[:-7] if x.endswith(":latest") else x


def comparer(e, b, ex):
    """Ce qui ne va pas dans l'état e de l'élève par rapport à l'état b de la solution, ou rien."""
    ce, cb = e["conteneurs"], b["conteneurs"]
    for n, s in cb.items():
        if s["auto"]:
            continue
        if n not in ce:
            sans_nom = [x for x, y in ce.items() if y["auto"] and y["image"] == s["image"]]
            if sans_nom:
                return f"Ton conteneur s'appelle « {sans_nom[0]} », un nom inventé par Docker. Donne-lui le nom demandé avec --name {n}."
            return f"Il manque un conteneur appelé « {n} »."
        m = ce[n]
        if nom_image(m["image"]) != nom_image(s["image"]):
            return f"« {n} » est fait à partir de l'image {nom_image(m['image'])}, mais on attend {nom_image(s['image'])}."
        if s["detache"] and not m["detache"] and s["etat"] == "running":
            return f"« {n} » est lancé sans -d : ton terminal resterait bloqué dessus. Ajoute -d pour le lancer en arrière-plan."
        if m["ports"] != s["ports"]:
            if not m["ports"]:
                return f"« {n} » n'a aucun -p : il tourne, mais ton ordinateur ne peut pas le joindre. Ajoute -p {s['ports'][0][0]}:{s['ports'][0][1]}."
            mh, sh = m["ports"][0], s["ports"][0] if s["ports"] else None
            if sh and mh == (sh[1], sh[0]):
                return f"Les deux ports de « {n} » sont inversés. L'ordre est -p port_de_ton_ordinateur:port_du_conteneur, donc -p {sh[0]}:{sh[1]}."
            return f"Les ports de « {n} » ne sont pas ceux demandés : on attend " + ", ".join(f"-p {h}:{p}" for h, p in s["ports"]) + "."
        for k, v in s["env"].items():
            if k not in m["env"]:
                return f"Il manque la variable {k} à « {n} » : ajoute -e {k}=…"
            if ex.get("valeurs", True) and m["env"][k] != v:
                return f"La variable {k} de « {n} » vaut « {m['env'][k]} », on attend « {v} »."
        if m["volumes"] != s["volumes"]:
            if not m["volumes"]:
                return f"« {n} » n'a pas de volume : ses données disparaîtront avec lui. Ajoute -v " + ", ".join(f"{a}:{b_}" for a, b_ in s["volumes"]) + "."
            if not s["volumes"]:
                return f"« {n} » n'a pas besoin de volume ici : enlève -v."
            return f"Le volume de « {n} » n'est pas celui demandé : on attend -v " + ", ".join(f"{a}:{b_}" for a, b_ in s["volumes"]) + "."
        if (s["cmd"] or None) != (m["cmd"] or None) and ex.get("cmd", True):
            return f"La commande lancée dans « {n} » n'est pas la bonne : on attend « {shlex.join(s['cmd']) if s['cmd'] else 'celle de l’image (rien après le nom de l’image)'} »."
        if m["etat"] != s["etat"]:
            dit = {"running": "en marche", "exited": "arrêté", "created": "créé mais jamais démarré"}
            return f"À la fin, « {n} » est {dit[m['etat']]}, mais il devrait être {dit[s['etat']]}."
    if ex.get("strict", True):
        trop = [n for n in ce if n not in cb]
        if trop:
            t = trop[0]
            if any(not y["auto"] for y in cb.values()) or not ce[t]["auto"]:
                return f"Il reste un conteneur « {t} » qui n'est pas demandé" + (" : c'est sans doute un essai précédent, supprime-le avec docker rm -f." if ex.get("menage") else ".")
        if len(ce) != len(cb):
            return f"À la fin, il y a {len(ce)} conteneur{'s' if len(ce) > 1 else ''}, on en attend {len(cb)}."
    if ex.get("images") and set(map(nom_image, e["images"])) != set(map(nom_image, b["images"])):
        manque = set(map(nom_image, b["images"])) - set(map(nom_image, e["images"]))
        trop = set(map(nom_image, e["images"])) - set(map(nom_image, b["images"]))
        return (f"Il manque l'image {sorted(manque)[0]}." if manque else f"L'image {sorted(trop)[0]} devrait être supprimée.")
    if ex.get("volumes_attendus") and sorted(e["volumes"]) != sorted(b["volumes"]):
        return "Les volumes ne sont pas ceux demandés : on attend " + ", ".join(b["volumes"]) + "."
    if ex.get("curl"):
        ok_e, ok_b = [x["ok"] for x in e["curls"]], [x["ok"] for x in b["curls"]]
        if len(ok_e) < len(ok_b):
            return "Teste ton conteneur avec curl http://localhost:… à la fin, comme demandé."
        if ok_b and ok_b[-1] and not ok_e[-1]:
            return "Le dernier curl ne reçoit pas de réponse : vérifie que le conteneur tourne et que ses ports sont les bons."
    return None


def comparer_images(e, b, ex):
    """Les images construites par l'élève et par la solution."""
    for nom, s in b["construites"].items():
        m = e["construites"].get(nom)
        if m is None:
            autres = list(e["construites"])
            return f"Il manque l'image {nom_image(nom)}." + (f" Tu as construit {nom_image(autres[0])} : vérifie le nom donné avec -t." if autres else " Construis-la avec docker build -t " + nom_image(nom).split(":")[0] + " .")
        if ref_image(m["base"])[0] != ref_image(s["base"])[0]:
            return f"L'image part de {nom_image(m['base'])}, mais on attend {nom_image(s['base'])} (ligne FROM)."
        if ex.get("base_exacte", True) and m["base"] != s["base"]:
            gros = "-slim" in s["base"] and "-slim" not in m["base"]
            return f"L'image part de {m['base']}, on attend {nom_image(s['base'])}." + (" La version slim pèse environ 125 Mo au lieu d'1 Go." if gros else "") + (" latest change de version sans prévenir : fixe une étiquette." if m["base"].endswith(":latest") else "")
        if m["workdir"] != s["workdir"]:
            return f"Le dossier de travail de l'image est {m['workdir']}, on attend {s['workdir']} (ligne WORKDIR)."
        pm = set(s["demandes"]) - set(m["demandes"])
        if pm:
            return f"Il manque l'installation de {sorted(pm)[0]} (RUN pip install …)."
        manque = [f for f in s["fs"] if f not in m["fs"]]
        if manque:
            return f"Il manque {manque[0]} dans l'image : il faut le copier avec COPY."
        trop = [f for f in m["fs"] if f not in s["fs"]]
        if trop and ex.get("fichiers_stricts", True):
            return f"L'image contient {trop[0]}, qui n'y a pas sa place : copie seulement ce dont le programme a besoin" + (" (ou exclus-le avec .dockerignore)." if ex.get("dockerignore") else ".")
        if ex.get("cmd", True) and m["cmd"] != s["cmd"]:
            jolie = lambda c: shlex.join(c[2:]) if c[:2] == ["/bin/sh", "-c"] else shlex.join(c)
            return f"La commande de démarrage (CMD) est « {jolie(m['cmd']) if m['cmd'] else 'absente'} », on attend « {jolie(s['cmd'])} »." + (" Préfère la forme entre crochets : CMD [\"…\", \"…\"]." if m["cmd"][:2] == ["/bin/sh", "-c"] and s["cmd"][:2] != ["/bin/sh", "-c"] else "")
        for k, v in s["env"].items():
            if m["env"].get(k) != v and ex.get("env", True):
                return f"Il manque la variable {k}={v} dans l'image (ligne ENV)." if k not in m["env"] else f"La variable {k} vaut {m['env'][k]}, on attend {v}."
        if ex.get("expose", True) and sorted(m["expose"]) != sorted(s["expose"]):
            return f"Ajoute EXPOSE {', '.join(map(str, s['expose']))} : il documente le port sur lequel le programme écoute." if s["expose"] else f"EXPOSE n'est pas demandé ici."
        if ex.get("user") and m["user"] != s["user"]:
            return f"Le conteneur tourne sous l'utilisateur {m['user']} : ajoute USER {s['user']} pour qu'il ne tourne pas en root."
        if ex.get("ordre_cache"):
            def pos(o, motif):
                return next((i for i, x in enumerate(o) if re.search(motif, x)), None)
            pip, code_ = pos(m["ordre"], r"RUN .*pip install"), pos(m["ordre"], ex["ordre_cache"])
            if pip is not None and code_ is not None and code_ < pip:
                return "Le code est copié avant l'installation des bibliothèques : à chaque modification du code, le cache casse et pip réinstalle tout. Copie d'abord requirements.txt, lance pip, et copie le code ensuite."
    return None


def corriger(code, ex, config=None):
    config = {**(config or {}), **{k: ex[k] for k in ("fichiers", "lancer", "tag", "mode") if k in ex}}
    if not est_docker(code) and config.get("mode") not in ("dockerfile", "compose"):
        r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "docker": True}
        r["verdict"] = {"ok": False, "t": "Chaque ligne commence par docker (ou curl pour tester)." if config.get("mode") != "dockerfile" else "Un Dockerfile commence par FROM."}
        return r
    r, d = executer(code, config)

    def rep(ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r
    if r["erreur"]:
        return rep(False, ("La construction de l'image a échoué. Lis l'explication de l'erreur, corrige et relance." if any(s.get("partie") == "build" for s in r["steps"][-1:]) or est_dockerfile(code)
                           else "Docker a refusé une commande. Lis l'explication de l'erreur, corrige et relance."))
    r0, d0 = executer(ex["solution"], config)
    assert not r0["erreur"], r0["erreur"]
    for motif, t in ex.get("requis", []):
        if not re.search(motif, code, re.M):
            return rep(False, t)
    for motif, t in ex.get("interdits", []):
        if re.search(motif, code, re.M):
            return rep(False, t)
    e, b = d.etat(), d0.etat()
    pb = comparer_images(e, b, ex) or comparer(e, b, ex)
    if not pb and ex.get("dossier"):
        for f in ex["dossier"]:
            if (e["dossier"].get(f) or "").strip() != (b["dossier"].get(f) or "").strip():
                pb = f"Le fichier {f} de ton dossier n'a pas le contenu attendu." if f in e["dossier"] else f"Il manque le fichier {f} dans ton dossier."
                break
    if not pb and ex.get("donnees_volumes") and e["volumes_donnees"] != b["volumes_donnees"]:
        pb = "Les fichiers écrits dans le volume ne sont pas ceux attendus : le programme doit écrire dans le dossier relié au volume."
    if not pb and ex.get("api"):
        ce, cb = [x for x in e["curls"] if x.get("statut")], [x for x in b["curls"] if x.get("statut")]
        if not ce:
            pb = "Teste ton API avec curl, comme demandé."
        elif cb and cb[-1].get("json") is not None and ce[-1].get("json") != cb[-1].get("json"):
            pb = f"L'API répond {ce[-1]['corps'][:120]}, mais on attend {cb[-1]['corps'][:120]}."
    if pb:
        for q, t in ex.get("pieges", []):
            rq, dq = executer(q, config)
            if not rq["erreur"] and (comparer_images(e, dq.etat(), ex) or comparer(e, dq.etat(), ex)) is None:
                return rep(False, t)
        return rep(False, pb)
    for s in ex.get("sortie", []):
        if s not in r["sortie"]:
            return rep(False, ex.get("sortie_aide", f"Il manque une commande qui affiche « {s} »."))
    for s in ex.get("sans_sortie", []):
        if s in r["sortie"]:
            return rep(False, ex.get("sans_sortie_aide", f"La sortie ne devrait pas contenir « {s} »."))
    return rep(True, ex["bravo"])
