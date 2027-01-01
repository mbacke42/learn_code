"""Git dans les leçons : le vrai Git, lancé dans un dossier temporaire, isolé de ton ordinateur.

Chaque exécution crée un dossier neuf (~/projet), y joue les commandes une par une, puis lit l'état du
dépôt pour le dessin : ton dossier, la zone d'attente, le dépôt et son graphe de commits, et un faux GitHub
(un dépôt local qui joue le rôle du serveur). Le dossier est effacé à la fin.

Pour que tout le monde voie la même chose sur Mac, Windows et Linux, Git ignore ici la configuration de
l'ordinateur : même nom d'auteur, mêmes dates, branche main, fins de ligne inchangées, messages en anglais.
Seules les commandes git et quelques commandes de fichiers (echo >, cat, ls, mkdir, rm, mv, cd) sont acceptées.
"""
import os
import re
import shlex
import shutil
import subprocess
import tempfile

HEREDOC = re.compile(r"""^\s*cat\s*>\s*(\S+)\s*<<\s*-?\s*['"]?(\w+)['"]?\s*$""")
DEBUT = 1767600000              # le lundi 5 janvier 2026 à 9 h, heure de Paris : chaque commande avance d'une minute
AUTEUR = ("Élève", "eleve@exemple.fr")
SOUS = {"init", "status", "add", "commit", "log", "diff", "show", "restore", "reset", "revert", "rm", "mv", "branch",
        "switch", "checkout", "merge", "tag", "stash", "clone", "remote", "push", "pull", "fetch", "config", "blame",
        "shortlog", "ls-files", "rebase", "cherry-pick", "reflog", "clean", "describe", "rev-parse", "cat-file", "lfs"}
CONFIG_PERMISE = re.compile(r"^(user\.(name|email)|init\.defaultbranch|pull\.rebase|color\.ui|merge\.conflictstyle)$", re.I)
INTERDITES = ("-C", "-c", "--git-dir", "--work-tree", "--exec-path", "--upload-pack", "--receive-pack", "--exec",
              "--template", "--separate-git-dir", "--config", "--config-env", "--namespace", "--output")
COMMANDES_FICHIERS = {"echo", "cat", "ls", "mkdir", "rm", "mv", "cd", "pwd", "touch", "__heredoc__"}
RESERVES = {"github", "home", ".modele", ".crochets"}


def chemin_long(p):
    """Sous Windows, le dossier temporaire peut avoir un nom court (PAPEND~1) que Git écrit en entier : on prend le nom entier."""
    p = os.path.realpath(p)
    if os.name == "nt":
        try:
            import ctypes
            tampon = ctypes.create_unicode_buffer(32768)
            if ctypes.windll.kernel32.GetLongPathNameW(p, tampon, 32768):
                p = tampon.value
        except Exception:
            pass
    return p


class Refus(Exception):
    def __init__(self, fr, brut=""):
        super().__init__(fr)
        self.fr, self.brut = fr, brut


def git_absent():
    return Refus("Git n'est pas installé sur cet ordinateur, ou le terminal ne le trouve pas. L'installer, puis relancer l'application : "
                 "Mac : taper « git » dans le Terminal, le Mac propose de l'installer ; Windows : « Git for Windows » sur https://git-scm.com/downloads ; "
                 "Linux : sudo apt install git. Avec Docker (docker compose up --build), Git est déjà là.",
                 "git: command not found")


# ---------- découper les commandes : une par ligne, \ continue, # commente, cat > f <<'EOF' écrit un fichier ----------
def commandes(code):
    res, buf, debut = [], "", None
    lignes = code.replace("\r\n", "\n").split("\n")
    i = 0
    while i < len(lignes):
        t = lignes[i].rstrip()
        n = i + 1
        i += 1
        if not buf:
            m = HEREDOC.match(t)
            if m:
                corps = []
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


def est_git(code):
    c = commandes(code)
    return bool(c) and re.match(r"git\b", c[0][2]) is not None


def decouper(texte):
    """Les mots d'une commande ; > et >> sont des mots à part, même collés (echo a>b)."""
    s = shlex.shlex(texte, posix=True, punctuation_chars=">|;&")
    s.whitespace_split = True
    s.commenters = "#"
    return list(s)


# ---------- le bac à sable ----------
class Bac:
    def __init__(self, config=None):
        self.config = config or {}
        self.git = shutil.which("git")
        self.racine = chemin_long(tempfile.mkdtemp(prefix="git_"))
        for d in ("home", "github", ".modele", ".crochets"):
            os.makedirs(os.path.join(self.racine, d), exist_ok=True)
        self.dossier = self.config.get("dossier", "projet")
        os.makedirs(os.path.join(self.racine, self.dossier), exist_ok=True)
        self.cwd = self.dossier                       # relatif à la racine, avec des /
        self.tic = 0
        self.sortie = []
        r = self.racine.replace("\\", "/")
        with open(os.path.join(self.racine, "home", ".gitconfig"), "w", encoding="utf-8", newline="\n") as f:
            f.write(f"""[user]
\tname = {AUTEUR[0]}
\temail = {AUTEUR[1]}
[init]
\tdefaultBranch = main
\ttemplateDir = {r}/.modele
[core]
\tautocrlf = false
\tsafecrlf = false
\tpager = cat
\tquotepath = false
\thooksPath = {r}/.crochets
\tfsmonitor = false
[log]
\tdecorate = short
[color]
\tui = false
[pull]
\trebase = false
[merge]
\tconflictstyle = merge
[advice]
\tdefaultBranchName = false
[safe]
\tdirectory = *
[url "{r}/github/"]
\tinsteadOf = https://github.com/
""")
        # les variantes du chemin du bac à sable, pour les remplacer par ~ dans les messages
        v = {self.racine, os.path.realpath(self.racine)}
        self.variantes = sorted({x for p in v for x in (p, p.replace("\\", "/"))}, key=len, reverse=True)
        for nom, texte in (self.config.get("fichiers") or {}).items():
            self.ecrire_fichier(nom, texte)

    def fermer(self):
        shutil.rmtree(self.racine, ignore_errors=True)

    def abs(self, rel):
        return os.path.join(self.racine, *rel.split("/"))

    def env(self):
        e = {k: v for k, v in os.environ.items() if k.upper() in ("PATH", "SYSTEMROOT", "COMSPEC", "PATHEXT", "WINDIR", "TEMP", "TMP", "SYSTEMDRIVE")}
        date = f"{DEBUT + 60 * self.tic} +0100"
        e.update({"HOME": os.path.join(self.racine, "home"), "USERPROFILE": os.path.join(self.racine, "home"),
                  "GIT_CONFIG_GLOBAL": os.path.join(self.racine, "home", ".gitconfig"), "GIT_CONFIG_NOSYSTEM": "1",
                  "LC_ALL": "C", "LANG": "C", "LANGUAGE": "C", "GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true",
                  "GIT_SEQUENCE_EDITOR": "true", "GIT_PAGER": "cat", "PAGER": "cat", "GIT_MERGE_AUTOEDIT": "no",
                  "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date, "GIT_OPTIONAL_LOCKS": "0",
                  "GIT_CEILING_DIRECTORIES": os.path.dirname(self.racine)})   # jamais un dépôt au-dessus du bac à sable
        return e

    def lancer(self, args, cwd=None, entree=None):
        """Lance git ; renvoie (code de sortie, texte). Le texte a le chemin du bac à sable remplacé par ~."""
        if not self.git:
            raise git_absent()
        try:
            p = subprocess.run([self.git, *args], cwd=self.abs(cwd or self.cwd), env=self.env(), input=entree,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
        except subprocess.TimeoutExpired:
            raise Refus("Git n'a pas répondu en 15 secondes : la commande attendait peut-être quelque chose au clavier.", "timeout")
        return p.returncode, self.propre(p.stdout.decode("utf-8", "replace"))

    def q(self, args, cwd=None):
        """Une question à Git pour le dessin : le texte, ou None si Git refuse."""
        c, t = self.lancer(args, cwd)
        return t if c == 0 else None

    def propre(self, t):
        drapeau = re.I if os.name == "nt" else 0              # sous Windows, C: et c: sont le même disque
        for v in self.variantes:
            t = re.sub(re.escape(v) + r"[/\\]github[/\\]", "https://github.com/", t, flags=drapeau)
        for v in self.variantes:
            t = re.sub(re.escape(v), "~", t, flags=drapeau)
        t = re.sub(r"(https://github\.com/[\w.-]+/[\w.-]+)/(?=\s|$)", r"\1", t)
        return t.replace("\r\n", "\n")

    # ---------- les chemins : tout reste dans le bac à sable ----------
    def chemin(self, arg, ecriture=False):
        if os.path.isabs(arg) or arg.startswith(("~", "\\")) or re.match(r"^[A-Za-z]:", arg) or "\\" in arg:
            raise Refus("Ici, les chemins restent dans le dossier de la leçon : écrire un nom relatif (README.md, donnees/ventes.csv…).", f"refusé : {arg}")
        parts = [p for p in self.cwd.split("/") if p]
        for p in arg.split("/"):
            if p in ("", "."):
                continue
            if p == "..":
                if not parts:
                    raise Refus("Ce chemin sort du dossier de la leçon.", f"refusé : {arg}")
                parts.pop()
            else:
                parts.append(p)
        if parts and parts[0] in RESERVES:
            raise Refus("Ce dossier est réservé à l'application.", f"refusé : {arg}")
        if ecriture and ".git" in parts:
            raise Refus("Le dossier .git appartient à Git : on ne le modifie qu'avec des commandes git.", f"refusé : {arg}")
        return "/".join(parts)

    def ecrire_fichier(self, rel, texte, ajout=False):
        a = self.abs(rel)
        os.makedirs(os.path.dirname(a), exist_ok=True)
        if ajout and os.path.isfile(a):
            with open(a, "rb") as f:
                ancien = f.read().decode("utf-8", "replace")
            if ancien and not ancien.endswith("\n"):
                ancien += "\n"
            texte = ancien + texte
        with open(a, "w", encoding="utf-8", newline="\n") as f:
            f.write(texte)

    def ecrire(self, t):
        for x in t.rstrip("\n").split("\n") if t.strip() else []:
            self.sortie.append(x)

    # ---------- l'état, pour le dessin ----------
    def toplevel(self):
        """Le dossier du dépôt (relatif à la racine) et son dossier .git ; (None, None) hors d'un dépôt."""
        if not self.git or not os.path.isdir(self.abs(self.cwd)):
            return None, None
        t = self.q(["rev-parse", "--show-toplevel", "--absolute-git-dir"])
        if t is None:
            return None, None
        l = [x.strip() for x in t.strip().split("\n")]
        rel = lambda x: x[1:].lstrip("/") if x.startswith("~") else None
        top = rel(l[0])
        return (top, rel(l[1]) if len(l) > 1 else None) if top is not None and (top.split("/")[0] not in RESERVES) else (None, None)

    def fichiers_du(self, rel):
        base, res = self.abs(rel), {}
        for d, sous, fs in os.walk(base):
            sous[:] = sorted(x for x in sous if x != ".git")
            for f in sorted(fs):
                a = os.path.join(d, f)
                nom = os.path.relpath(a, base).replace(os.sep, "/")
                try:
                    with open(a, "rb") as x:
                        b = x.read(20001)
                    res[nom] = b[:20000].decode("utf-8", "replace")
                except OSError:
                    res[nom] = ""
        return res

    def etat(self):
        top, gd = self.toplevel()
        e = {"t": "git", "cwd": "~/" + self.cwd if self.cwd else "~", "depot": None, "dossier": [], "attente": [], "photo": [],
             "commits": [], "branches": {}, "tete": None, "detache": False, "conflits": [], "fusion": False, "tags": {},
             "distants": [], "suivis": {}, "github": self.github(), "contenus": {}}
        if top is None:
            fs = self.fichiers_du(self.cwd)
            e["dossier"] = [{"nom": n, "etat": "hors"} for n in fs]
            e["contenus"] = fs
            return e
        e["depot"] = "~/" + top
        fs = self.fichiers_du(top)
        e["contenus"] = fs
        st = self.q(["status", "--porcelain=v2", "--branch", "-z", "-uall", "--ignored"], top) or ""
        codes, morceaux, k, tete, branche = {}, st.split("\0"), 0, None, None
        while k < len(morceaux):
            m = morceaux[k]
            k += 1
            if m.startswith("# branch.oid "):
                tete = None if "(initial)" in m else m.split()[2]
            elif m.startswith("# branch.head "):
                branche = m.split(" ", 2)[2]
            elif m[:2] in ("1 ", "2 ", "u "):
                champs = m.split(" ", {"1": 8, "2": 9, "u": 10}[m[0]])
                codes[champs[-1]] = "UU" if m[0] == "u" else champs[1].replace(".", " ")
                if m[0] == "2":
                    k += 1                               # l'ancien nom suit
            elif m[:2] == "? ":
                codes[m[2:]] = "??"
            elif m[:2] == "! ":
                codes[m[2:]] = "!!"
        photo = set((self.q(["ls-tree", "-r", "-z", "--name-only", "HEAD"], top) or "").split("\0")) - {""} if tete else set()
        for nom in sorted(set(fs) | {n for n, c in codes.items() if c not in ("??", "!!") and not n.endswith("/")}):
            c = codes.get(nom, "  ")
            if c == "UU":
                etat = "conflit"
            elif c == "??":
                etat = "non_suivi"
            elif c == "!!":
                etat = "ignore"
            elif nom not in fs:
                etat = "supprime"
            elif c[1] == "M" or c[1] == "T":
                etat = "modifie"
            else:
                etat = "propre"
            e["dossier"].append({"nom": nom, "etat": etat})
            if c not in ("UU", "??", "!!") and c[0] in "AMDRT":
                e["attente"].append({"nom": nom, "quoi": {"A": "nouveau", "M": "modifié", "D": "supprimé", "R": "renommé", "T": "modifié"}[c[0]]})
        # un dossier ignoré entier (« donnees/ ») : status ne donne que le dossier
        for nom, c in codes.items():
            if c == "!!" and nom.endswith("/"):
                for d in e["dossier"]:
                    if d["nom"].startswith(nom):
                        d["etat"] = "ignore"
        e["photo"] = sorted(photo)
        e["conflits"] = [d["nom"] for d in e["dossier"] if d["etat"] == "conflit"]
        e["fusion"] = bool(gd) and os.path.exists(os.path.join(self.abs(gd), "MERGE_HEAD"))
        e["tete"] = None if branche in (None, "(detached)") else branche
        e["detache"] = branche == "(detached)"
        if tete:
            refs = self.q(["for-each-ref", "--format=%(refname)%09%(objectname:short)%09%(upstream:short)"], top) or ""
            for l in refs.splitlines():
                p = l.split("\t")
                if len(p) < 2:
                    continue
                if p[0].startswith("refs/heads/"):
                    e["branches"][p[0][11:]] = p[1]
                    if len(p) > 2 and p[2]:
                        e["suivis"][p[0][11:]] = p[2]
                elif p[0].startswith("refs/remotes/") and not p[0].endswith("/HEAD"):
                    e["distants"].append({"nom": p[0][13:], "h": p[1]})
                elif p[0].startswith("refs/tags/"):
                    e["tags"].setdefault(p[1], []).append(p[0][10:])
            e["tete_h"] = tete[:7]
            refs_g = list(e["branches"].items()) + [(d["nom"], d["h"]) for d in e["distants"]]
            if e["detache"]:
                refs_g.append(("HEAD", tete[:7]))
            e["commits"] = self.graphe(top, refs_g, e)
        return e

    def graphe(self, top, refs, e):
        log = self.q(["log", "--branches", "--tags", "--remotes", "HEAD", "--date-order", "--reverse", "-z",
                      "--format=%H%x1f%h%x1f%p%x1f%s%x1f%an%x1f%T"], top) or ""
        cs = []
        for bloc in log.split("\0"):
            p = bloc.strip("\n").split("\x1f")
            if len(p) >= 6:
                cs.append({"h": p[1], "parents": p[2].split(), "msg": p[3], "auteur": p[4], "arbre": p[5][:7]})
        cs = cs[-40:]
        par = {c["h"]: c for c in cs}
        # une ligne par branche : main d'abord, puis les autres ; chaque commit prend la ligne de la première branche qui le porte
        ordre = sorted(refs, key=lambda r: (r[0] not in ("main", "master"), "/" in r[0], r[0]))
        voie, n = {}, 0
        for nom, h in ordre:
            pris = False
            while h in par and h not in voie:
                voie[h] = n
                pris = True
                h = par[h]["parents"][0] if par[h]["parents"] else None
            if pris:
                n += 1
        for c in reversed(cs):                      # les commits qu'aucune branche ne porte plus (une branche fusionnée puis supprimée…)
            h, pris = c["h"], False
            while h in par and h not in voie:
                voie[h] = n
                pris = True
                h = par[h]["parents"][0] if par[h]["parents"] else None
            n += pris
        for i, c in enumerate(cs):
            c["x"], c["voie"] = i, voie.get(c["h"], 0)
            c["etiquettes"] = [nom for nom, h in refs if h == c["h"]]
            c["tags"] = e["tags"].get(c["h"], [])
        return cs

    def github(self):
        res = []
        base = os.path.join(self.racine, "github")
        for u in sorted(os.listdir(base)):
            for d in sorted(os.listdir(os.path.join(base, u))) if os.path.isdir(os.path.join(base, u)) else []:
                rel = f"github/{u}/{d}"
                refs = self.q(["for-each-ref", "--format=%(refname:short)%09%(objectname:short)", "refs/heads"], rel) or ""
                br = dict(l.split("\t") for l in refs.splitlines() if "\t" in l)
                log = self.q(["log", "--branches", "--date-order", "--reverse", "--format=%h%x1f%s%x1f%p"], rel) if br else ""
                cs = [dict(zip(("h", "msg", "parents"), l.split("\x1f"))) for l in (log or "").splitlines() if l]
                for c in cs:
                    c["parents"] = c["parents"].split()
                    c["etiquettes"] = [b for b, h in br.items() if h == c["h"]]
                res.append({"nom": f"{u}/{d[:-4] if d.endswith('.git') else d}", "branches": br, "commits": cs[-30:]})
        return res

    def creer_github(self, url):
        m = re.match(r"^https://github\.com/([\w.-]+)/([\w.-]+?)(\.git)?$", url)
        if not m:
            raise Refus("Ici, le seul serveur est le faux GitHub de l'appli : une adresse comme https://github.com/awa/retards.git.", f"refusé : {url}")
        d = os.path.join(self.racine, "github", m.group(1), m.group(2) + ".git")
        if not os.path.isdir(d):
            os.makedirs(d)
            self.lancer(["init", "--bare", "-q", "-b", "main"], cwd=f"github/{m.group(1)}/{m.group(2)}.git")
        return m.group(1) + "/" + m.group(2)


# ---------- jouer une commande ----------
def verifier_git(b, a):
    if not a:
        raise Refus("git tout seul affiche l'aide. Écrire la commande voulue : git init, git status, git add…", "usage: git [--version] [--help] …")
    if a[0] in ("--version", "version"):
        return
    if a[0].startswith("-"):
        if a[0] in INTERDITES or a[0].split("=")[0] in INTERDITES:
            raise Refus(f"L'option {a[0]} n'est pas permise dans l'appli.", f"refusé : git {a[0]}")
        raise Refus("Écrire la commande juste après git : git status, git add…", f"refusé : git {a[0]}")
    if a[0] not in SOUS:
        import difflib
        proches = difflib.get_close_matches(a[0], sorted(SOUS), n=1, cutoff=0.6)
        raise Refus(f"« git {a[0]} » n'existe pas." + (f" On voulait peut-être git {proches[0]} ?" if proches else ""),
                    f"git: '{a[0]}' is not a git command. See 'git --help'.")
    for x in a[1:]:
        if x.startswith("--") and x.split("=")[0] in INTERDITES:      # -c et -C ne sont dangereux qu'avant la commande (git -c …)
            raise Refus(f"L'option {x.split('=')[0]} n'est pas permise dans l'appli.", f"refusé : {x}")
    if a[0] == "config":
        cles = [x for x in a[1:] if not x.startswith("-")]
        if cles and not CONFIG_PERMISE.match(cles[0]):
            raise Refus("Ici, git config ne règle que user.name, user.email, init.defaultBranch et pull.rebase.", f"refusé : git config {cles[0]}")
    libre = {"-m", "--message", "-F"}
    prec = None
    for x in a[1:]:
        if prec in libre or prec == "-m":
            prec = x
            continue
        if x.startswith("https://") or x.startswith("http://") or x.startswith("git@") or x.startswith("file:"):
            b.creer_github(x)                            # le faux GitHub : le dépôt vide est créé s'il n'existe pas
        elif not x.startswith("-") and (os.path.isabs(x) or x.startswith("~") or "\\" in x or re.match(r"^[A-Za-z]:", x) or x.startswith("..")):
            b.chemin(x)                                  # lève Refus si le chemin sort du dossier
        prec = x


def jouer_fichiers(b, mots, heredoc):
    p, a = mots[0], mots[1:]
    if p == "__heredoc__":
        rel = b.chemin(a[0], ecriture=True)
        b.ecrire_fichier(rel, heredoc)
        n = heredoc.count("\n")
        return f"Écrit le fichier {a[0]} : {n} ligne{'s' if n > 1 else ''}.", [["cat > fichier <<'EOF'", "écrit les lignes qui suivent dans le fichier, jusqu'à EOF"]], {a[0]}
    if p == "echo":
        if ">" in a or ">>" in a:
            i = a.index(">>") if ">>" in a else a.index(">")
            if i + 1 >= len(a):
                raise Refus("Il manque le nom du fichier après >.", "bash: syntax error near unexpected token `newline'")
            nom = a[i + 1]
            rel = b.chemin(nom, ecriture=True)
            if os.path.isdir(b.abs(rel)):
                raise Refus(f"{nom} est un dossier, pas un fichier.", f"bash: {nom}: Is a directory")
            neuf = not os.path.exists(b.abs(rel))
            b.ecrire_fichier(rel, " ".join(a[:i]) + "\n", ajout=a[i] == ">>")
            if a[i] == ">>":
                return f"Ajouter une ligne à la fin de {nom}" + (" (le fichier n'existait pas : il est créé)." if neuf else "."), [[">>", "ajoute à la fin du fichier"]], {nom}
            return (f"Créer le fichier {nom}, avec cette ligne." if neuf else f"Remplacer tout le contenu de {nom} par cette ligne."), [[">", "écrit dans le fichier (et remplace ce qu'il y avait)"]], {nom}
        b.ecrire(" ".join(a) + "\n")
        return "Afficher le texte.", [["echo", "affiche un texte"]], set()
    if p == "cat":
        if not a:
            raise Refus("cat attend un nom de fichier.", "cat: missing operand")
        for x in a:
            rel = b.chemin(x)
            if not os.path.isfile(b.abs(rel)):
                raise Refus(f"Il n'y a pas de fichier « {x} » ici.", f"cat: {x}: No such file or directory")
            with open(b.abs(rel), "rb") as f:
                b.ecrire(f.read().decode("utf-8", "replace"))
        return f"Le contenu de {' '.join(a)}.", [["cat", "affiche un fichier"]], set()
    if p == "ls":
        tous = any(x.startswith("-") and "a" in x for x in a)
        cible = b.chemin(next((x for x in a if not x.startswith("-")), "."))
        if not os.path.isdir(b.abs(cible)):
            raise Refus("Ce dossier n'existe pas.", f"ls: cannot access: No such file or directory")
        noms = sorted(x + ("/" if os.path.isdir(os.path.join(b.abs(cible), x)) else "") for x in os.listdir(b.abs(cible))
                      if (tous or not x.startswith(".")) and not (cible == "" and x in RESERVES))
        b.ecrire(("  ".join(([".", ".."] if tous else []) + noms)) + "\n")
        return ("Les fichiers du dossier, même cachés (ceux qui commencent par un point, comme .git)." if tous else "Les fichiers du dossier. Le dossier .git est caché : ls -a le montre."), [["ls", "liste les fichiers"], ["-a", "montre aussi les fichiers cachés"]], set()
    if p == "mkdir":
        noms = [x for x in a if not x.startswith("-")]
        if not noms:
            raise Refus("mkdir attend un nom de dossier.", "mkdir: missing operand")
        for x in noms:
            os.makedirs(b.abs(b.chemin(x, ecriture=True)), exist_ok=True)
        return f"Créer le dossier {' '.join(noms)}. Git ne garde pas les dossiers vides : seulement les fichiers qu'ils contiennent.", [["mkdir", "crée un dossier"]], set()
    if p == "touch":
        for x in a:
            rel = b.chemin(x, ecriture=True)
            if not os.path.exists(b.abs(rel)):
                b.ecrire_fichier(rel, "")
        return f"Créer le fichier vide {' '.join(a)}.", [["touch", "crée un fichier vide"]], set(a)
    if p == "rm":
        noms = [x for x in a if not x.startswith("-")]
        if not noms:
            raise Refus("rm attend un nom de fichier.", "rm: missing operand")
        for x in noms:
            rel = b.chemin(x, ecriture=True)
            if os.path.isdir(b.abs(rel)):
                if not any(y.startswith("-") and "r" in y for y in a):
                    raise Refus(f"{x} est un dossier : il faut rm -r.", f"rm: cannot remove '{x}': Is a directory")
                shutil.rmtree(b.abs(rel))
            elif os.path.exists(b.abs(rel)):
                os.remove(b.abs(rel))
            else:
                raise Refus(f"Il n'y a pas de fichier « {x} » ici.", f"rm: cannot remove '{x}': No such file or directory")
        return f"Supprimer {' '.join(noms)} du dossier. Git, lui, garde les versions déjà enregistrées dans les commits.", [["rm", "supprime un fichier du dossier"]], set(noms)
    if p == "mv":
        noms = [x for x in a if not x.startswith("-")]
        if len(noms) != 2:
            raise Refus("mv attend deux noms : l'ancien et le nouveau.", "mv: missing destination file operand")
        s, d = b.chemin(noms[0], ecriture=True), b.chemin(noms[1], ecriture=True)
        if not os.path.exists(b.abs(s)):
            raise Refus(f"Il n'y a pas de fichier « {noms[0]} » ici.", f"mv: cannot stat '{noms[0]}': No such file or directory")
        dest = os.path.join(b.abs(d), os.path.basename(b.abs(s))) if os.path.isdir(b.abs(d)) else b.abs(d)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.move(b.abs(s), dest)
        return f"Renommer {noms[0]} en {noms[1]}. Pour Git, c'est un fichier supprimé et un nouveau, jusqu'au prochain git add.", [["mv", "renomme ou déplace"]], set(noms)
    if p == "cd":
        cible = b.chemin(a[0] if a else b.dossier)
        if not os.path.isdir(b.abs(cible)):
            raise Refus(f"Il n'y a pas de dossier « {a[0] if a else ''} » ici.", f"cd: {a[0] if a else ''}: No such file or directory")
        b.cwd = cible
        return f"Le terminal se place dans ~/{cible}." if cible else "Le terminal se place dans ~.", [["cd", "change de dossier"], ["..", "le dossier parent"]], set()
    if p == "pwd":
        b.ecrire(("~/" + b.cwd if b.cwd else "~") + "\n")
        return "Le dossier où se trouve le terminal.", [["pwd", "affiche le dossier actuel"]], set()
    raise Refus(f"« {p} » n'est pas une commande de ce terminal : ici, il y a git et echo, cat, ls, mkdir, rm, mv, cd.", f"bash: {p}: command not found")


# ---------- les messages de Git, en français ----------
ERREURS = [
    (r"not a git repository", "Ce dossier n'est pas (encore) un dépôt Git. Commencer par git init, ou aller dans le dossier du dépôt avec cd."),
    (r"nothing to commit, working tree clean", "Rien à enregistrer : aucun fichier n'a changé depuis le dernier commit."),
    (r"nothing added to commit but untracked files present", "La zone d'attente est vide : git commit n'enregistre que ce qui y est. Ajouter d'abord les fichiers avec git add."),
    (r"no changes added to commit", "La zone d'attente est vide : les modifications ne sont pas encore ajoutées. Faire git add avant git commit (ou git commit -a pour les fichiers déjà suivis)."),
    (r"nothing to commit", "Rien à enregistrer : la zone d'attente est vide."),
    (r"Aborting commit due to empty commit message", "Il manque le message du commit : écrire git commit -m \"ce qui a été fait\"."),
    (r"pathspec '([^']+)' did not match any files", "Git ne trouve pas de fichier « {0} » : vérifier son nom (majuscules comprises) avec ls."),
    (r"pathspec '([^']+)' did not match any file\(s\) known to git", "Git ne connaît ni branche ni fichier « {0} ». Vérifier le nom avec git branch."),
    (r"invalid reference: (\S+)", "Il n'y a pas de branche « {0} ». git branch montre celles qui existent ; git switch -c {0} la crée."),
    (r"a branch named '([^']+)' already exists", "La branche « {0} » existe déjà : git switch {0} pour y aller."),
    (r"Your local changes to the following files would be overwritten", "On a des modifications pas encore enregistrées que cette commande écraserait. Faire d'abord un commit (ou git stash pour les mettre de côté)."),
    (r"untracked working tree files would be overwritten", "Des fichiers non suivis du dossier seraient écrasés. Les ajouter dans un commit, ou les renommer."),
    (r"You have not concluded your merge", "Une fusion est en cours : règle les conflits, puis git add et git commit pour la terminer (ou git merge --abort pour l'annuler)."),
    (r"Exiting because of an unresolved conflict|you need to resolve your current index first|Committing is not possible because you have unmerged files",
     "Il reste un conflit : ouvrir le fichier, garde la bonne version, enlève les marques <<<<<<< ======= >>>>>>>, puis git add et git commit."),
    (r"not something we can merge", "Il n'y a rien de ce nom à fusionner : vérifier le nom de la branche avec git branch."),
    (r"refusing to merge unrelated histories", "Ces deux histoires n'ont aucun commit en commun : Git refuse de les mélanger."),
    (r"has no upstream branch", "Cette branche n'est pas encore reliée à GitHub. La première fois : git push -u origin main (avec le nom de la branche)."),
    (r"\[rejected\].*\(fetch first\)|\[rejected\].*\(non-fast-forward\)|Updates were rejected",
     "GitHub refuse : il a des commits qu'on n'a pas encore. Les récupérer d'abord avec git pull, puis renvoyer avec git push."),
    (r"does not appear to be a git repository|repository '[^']*' not found|Could not read from remote repository",
     "Ce dépôt n'existe pas sur GitHub, ou origin n'est pas réglé. git remote -v montre l'adresse enregistrée."),
    (r"remote (\S+) already exists", "Un serveur appelé « {0} » est déjà enregistré : git remote -v pour voir son adresse."),
    (r"No such remote '?([^'\s]+)'?", "Aucun serveur ne s'appelle « {0} » : l'ajouter avec git remote add {0} <adresse>."),
    (r"src refspec (\S+) does not match any", "Il n'y a rien à envoyer sous le nom « {0} » : soit la branche n'existe pas, soit elle n'a encore aucun commit."),
    (r"destination path '([^']+)' already exists", "Un dossier « {0} » existe déjà ici : cloner ailleurs, ou donner un autre nom."),
    (r"tag '([^']+)' already exists", "L'étiquette « {0} » existe déjà."),
    (r"You are on a branch yet to be born|does not have any commits yet|ambiguous argument 'HEAD'[:\s]",
     "Il n'y a encore aucun commit : cette commande a besoin d'au moins un commit. Faire git add puis git commit."),
    (r"ambiguous argument '([^']+)': unknown revision", "Git ne trouve pas « {0} » : ni un commit, ni une branche, ni un fichier. Pour le commit d'avant, écrire HEAD~1 ; deux avant : HEAD~2."),
    (r"unrecognized argument: (\S+)|unknown option [`']?([^`'\s]+)", "Git ne connaît pas l'option « {0} » : vérifier son orthographe (par exemple --oneline, --staged)."),
    (r"Not a valid object name (\S+)", "Git ne trouve pas « {0} » : vérifier le nom (git log --oneline montre les commits, git branch les branches)."),
    (r"Cannot delete branch '([^']+)' checked out", "On ne peut pas supprimer la branche « {0} » : on est dessus. Aller d'abord sur une autre avec git switch."),
    (r"branch '([^']+)' is not fully merged", "La branche « {0} » a des commits qui ne sont pas encore fusionnés : les supprimer les perdrait. La fusionner, ou force avec -D si on en est sûr."),
    (r"is outside repository", "Ce fichier est en dehors du dépôt : Git ne suit que les fichiers de son dossier."),
    (r"is in the middle of|already in progress", "Une opération est déjà en cours (fusion, revert…) : la terminer ou annule-la avec --abort."),
    (r"Not possible to fast-forward", "Les deux branches ont avancé chacune de leur côté : il faut une vraie fusion."),
]
LECTURE = {"status", "log", "diff", "show", "ls-files", "--version", "version", "blame", "shortlog", "reflog", "describe", "rev-parse", "cat-file"}


def relire(e):
    """Le même état qu'avant, sans rien de surligné."""
    import copy
    e = copy.deepcopy(e)
    for x in e["dossier"] + e["attente"] + e["commits"]:
        x["neuf"] = False
    e["photo_neufs"], e["sortis"] = [], []
    return e


SUIVRE_MALGRE = ("merge", "pull", "revert", "cherry-pick", "stash", "rebase")


def en_francais(t):
    for motif, fr in ERREURS:
        m = re.search(motif, t)
        if m:
            return fr.format(*[g for g in m.groups() if g is not None])
    return "Git refuse cette commande : son message (en anglais) est juste en dessous."


def liste(noms, n=4):
    noms = list(noms)
    return ", ".join(noms[:n]) + (f" et {len(noms) - n} autre{'s' if len(noms) - n > 1 else ''}" if len(noms) > n else "")


def pl(n, mot):
    return f"{n} {mot}{'s' if n > 1 and not mot.endswith('s') else ''}"


def expliquer(a, sortie, av, ap):
    """Ce que la commande a fait, en français, d'après l'état avant et après ; et les morceaux de la commande."""
    s = a[0] if a else ""
    opts = [x for x in a[1:] if x.startswith("-")]
    ad = {d["nom"]: d["quoi"] for d in av["attente"]}
    ap_att = {d["nom"]: d["quoi"] for d in ap["attente"]}
    nouveaux_c = [c for c in ap["commits"] if c["h"] not in {x["h"] for x in av["commits"]}]
    dos = {d["nom"]: d["etat"] for d in ap["dossier"]}
    if s in ("--version", "version"):
        return "La version de Git installée : la preuve que Git est là.", [["git --version", "vérifie que Git est installé"]]
    if s == "init":
        deja = "Reinitialized" in sortie
        fr = (f"Le dossier {ap['depot']} était déjà un dépôt : rien n'est perdu." if deja else
                 f"Le dossier {ap['depot']} devient un dépôt Git : Git y crée un dossier caché .git, où il rangera tout l'historique. "
                 "Pour l'instant, il ne garde encore aucun fichier : il faudra les lui donner avec git add, puis git commit.")
        return fr, [["git init", "transforme le dossier en dépôt Git (une seule fois par projet)"], [".git", "le dossier caché où Git range l'historique : n'y touche pas"]]
    if s == "status":
        if not ap["depot"]:
            return "Ce dossier n'est pas un dépôt Git.", [["git status", "où en sont les fichiers"]]
        ns = [d["nom"] for d in ap["dossier"] if d["etat"] == "non_suivi"]
        md = [d["nom"] for d in ap["dossier"] if d["etat"] in ("modifie", "supprime")]
        att = [d["nom"] for d in ap["attente"]]
        bouts = [f"On est sur la branche {ap['tete']}." if ap["tete"] else "On n'est sur aucune branche (HEAD détachée)."]
        if not ap["commits"]:
            bouts.append("Aucun commit pour l'instant.")
        if ap["conflits"]:
            bouts.append(f"En conflit : {liste(ap['conflits'])}.")
        if att:
            bouts.append(f"Prêt pour le prochain commit (zone d'attente) : {liste(att)}.")
        if md:
            bouts.append(f"Modifié depuis, mais pas encore ajouté : {liste(md)}.")
        if ns:
            bouts.append(f"Non suivi (Git le voit, mais ne le garde pas) : {liste(ns)}.")
        if not (att or md or ns or ap["conflits"]):
            bouts.append("Tout est enregistré : le dossier est identique au dernier commit.")
        return " ".join(bouts), [["git status", "où en sont les fichiers : la commande à taper tout le temps"], ["Untracked", "non suivi : Git ne le garde pas encore"],
                                 ["Changes to be committed", "dans la zone d'attente"], ["Changes not staged", "modifié, pas encore ajouté"]]
    if s == "add":
        ajoutes = [n for n in ap_att if ad.get(n) != ap_att[n] or n not in ad]
        ajoutes += [n for n in ap_att if n in ad and n not in ajoutes and any(x["nom"] == n and x["etat"] == "modifie" for x in av["dossier"])]
        tout = any(x in (".", "-A", "--all") for x in a[1:])
        if not ajoutes:
            return "Rien de nouveau à ajouter : ces fichiers sont déjà dans la zone d'attente, ou identiques au dernier commit.", [["git add", "met un fichier dans la zone d'attente"]]
        ign = [d["nom"] for d in ap["dossier"] if d["etat"] == "ignore"]
        fr = (f"{liste(ajoutes)} {'passe' if len(ajoutes) == 1 else 'passent'} dans la zone d'attente : {'il sera' if len(ajoutes) == 1 else 'ils seront'} dans la prochaine photo (le prochain commit)."
                + (" Le point veut dire « tout ce qui a changé dans ce dossier »." if "." in a[1:] else "")
                + (f" Les fichiers ignorés ({liste(ign, 2)}) restent dehors." if tout and ign else ""))
        return fr, [["git add fichier", "met ce fichier dans la zone d'attente"], ["git add .", "tout ce qui a changé dans le dossier"], ["zone d'attente", "ce qui partira dans le prochain commit"]]
    if s == "commit":
        if not nouveaux_c:
            return "Aucun commit n'a été créé.", [["git commit -m", "enregistre la zone d'attente avec un message"]]
        c = nouveaux_c[-1]
        n = len(ap["photo"])
        changes = [f"{q} : {nom}" for nom, q in ad.items()] if ad else []
        premier = not av["commits"]
        if len(c["parents"]) > 1:
            return (f"Le commit de fusion {c['h']} « {c['msg']} » est enregistré : il a deux parents, un sur chaque branche. La fusion est terminée.",
                    [["commit de fusion", "réunit deux histoires"], [c["h"], "son identifiant"]])
        fr = ((f"Le commit {c['h']} « {c['msg']} » est enregistré : une photo des {pl(n, 'fichier')} du projet. " if n > 1 else f"Le commit {c['h']} « {c['msg']} » est enregistré : une photo du projet ({pl(n, 'fichier')}). ")
                + ("C'est le premier : la branche main naît avec lui. " if premier else f"Il change : {liste(changes, 3)}. " if changes else "")
                + f"La branche {ap['tete'] or '(détachée)'} avance dessus, et la zone d'attente est vide de nouveau."
                + (" Avec -a, Git a d'abord ajouté tout seul les fichiers déjà suivis." if any("a" in o and not o.startswith("--") for o in opts) else ""))
        return fr, [["git commit", "enregistre une photo de la zone d'attente dans l'historique"], ["-m \"…\"", "le message : ce qu'on a fait, en quelques mots"],
                                    [c["h"], "l'identifiant du commit (son hash), unique"]]
    if s == "log":
        visibles = len([l for l in sortie.splitlines() if l.startswith("commit ")]) or len([l for l in sortie.splitlines() if l.strip()])
        court = "--oneline" in a
        fr = ((f"L'historique, du plus récent au plus ancien : {pl(visibles, 'commit')}. " if visibles else "L'historique. ")
                + ("Une ligne par commit : son identifiant court, puis son message." if court else "Chaque commit a un identifiant (hash), un auteur, une date et un message.")
                + (" HEAD -> main veut dire : on est sur la branche main, et elle pointe sur ce commit." if "HEAD ->" in sortie else ""))
        return fr, [["git log", "l'historique des commits"], ["--oneline", "une ligne par commit"], ["HEAD", "là où on est"]]
    if s == "diff":
        if not sortie.strip():
            return ("Aucune différence : " + ("la zone d'attente est identique au dernier commit." if "--staged" in a or "--cached" in a else "le dossier est identique à la zone d'attente (ou au dernier commit).")), [["git diff", "ce qui a changé, pas encore ajouté"], ["--staged", "ce qui est dans la zone d'attente"]]
        plus = len([l for l in sortie.splitlines() if l.startswith("+") and not l.startswith("+++")])
        moins = len([l for l in sortie.splitlines() if l.startswith("-") and not l.startswith("---")])
        fr = (f"Les changements ligne par ligne : {pl(plus, 'ligne')} en plus (+), {pl(moins, 'ligne')} en moins (−). "
                + ("C'est ce qui partira dans le prochain commit." if "--staged" in a or "--cached" in a else "C'est ce qui a changé et n'est pas encore dans la zone d'attente."))
        return fr, [["git diff", "les modifications pas encore ajoutées"], ["--staged", "celles de la zone d'attente"], ["+ / −", "ligne ajoutée / ligne enlevée"]]
    if s in ("switch", "checkout"):
        cree = any(o in ("-c", "-b", "-C") for o in a[1:])
        if ap["detache"]:
            return f"On regarde le commit {ap.get('tete_h')} sans être sur une branche (HEAD détachée) : le dossier redevient comme à ce moment-là.", [["HEAD détachée", "on est sur un commit, pas sur une branche"], ["git switch main", "pour revenir"]]
        if cree:
            return (f"La branche {ap['tete']} est créée sur le commit où on était, et on passe dessus. Les prochains commits iront sur elle, sans toucher à {av['tete'] or 'main'}.",
                    [["git switch -c nom", "crée une branche et va dessus"], ["branche", "une étiquette qui avance avec chaque commit"]])
        if s == "checkout" and any(not x.startswith("-") for x in a[1:]) and ap["tete"] == av["tete"]:
            return "Les fichiers reviennent à leur version enregistrée.", [["git checkout -- fichier", "l'ancienne façon de défaire ; aujourd'hui : git restore"]]
        return (f"On passe sur la branche {ap['tete']} : Git remet le dossier comme au dernier commit de cette branche.",
                [["git switch nom", "va sur une branche"], ["HEAD", "suit la branche où on est"]])
    if s == "branch":
        noms = [x for x in a[1:] if not x.startswith("-")]
        if any(o in ("-d", "-D", "--delete") for o in opts):
            return f"La branche {liste(noms)} est supprimée. Ses commits restent dans l'historique s'ils ont été fusionnés.", [["git branch -d", "supprime une branche déjà fusionnée"], ["-D", "force, même si elle n'est pas fusionnée"]]
        if noms and set(ap["branches"]) - set(av["branches"]):
            return f"La branche {noms[0]} est créée sur le commit où on est. On reste sur {ap['tete']} : git switch {noms[0]} pour y aller.", [["git branch nom", "crée une branche, sans y aller"]]
        return f"Les branches du dépôt ({len(ap['branches'])}). L'étoile marque celle où on est : {ap['tete']}.", [["git branch", "la liste des branches"], ["*", "la branche où on est"]]
    if s == "merge":
        if "--abort" in a:
            return "La fusion est annulée : tout revient comme avant git merge.", [["git merge --abort", "annule une fusion en cours"]]
        if "Already up to date" in sortie:
            return "Rien à fusionner : cette branche n'a aucun commit qu'on n'a pas déjà.", [["git merge", "réunit une autre branche dans la branche courante"]]
        if "Fast-forward" in sortie:
            return (f"Fusion en avance rapide : {ap['tete']} n'avait pas bougé, elle avance simplement jusqu'au dernier commit de l'autre branche. Aucun nouveau commit.",
                    [["git merge", "réunit une autre branche dans la branche courante"], ["Fast-forward", "avance rapide : pas besoin de commit de fusion"]])
        return (f"Les deux branches avaient avancé chacune de leur côté : Git crée un commit de fusion, qui a deux parents, sur {ap['tete']}.",
                [["git merge nom", "réunit la branche nom dans celle où on est"], ["commit de fusion", "un commit à deux parents"]])
    if s == "restore":
        if "--staged" in a:
            return "Le fichier sort de la zone d'attente. Les modifications, elles, restent dans le dossier.", [["git restore --staged", "enlève de la zone d'attente"]]
        return "Le fichier revient à sa dernière version enregistrée : les modifications sont effacées (sans retour possible).", [["git restore fichier", "annule les modifications pas encore ajoutées"]]
    if s == "remote":
        if "add" in a:
            return "L'adresse du dépôt sur GitHub est enregistrée sous le nom origin. Rien n'est encore envoyé : c'est git push qui envoie.", [["git remote add origin adresse", "enregistre le serveur"], ["origin", "le nom habituel du serveur principal"]]
        return "Les serveurs enregistrés et leur adresse.", [["git remote -v", "la liste des serveurs"]]
    if s == "push":
        if "Everything up-to-date" in sortie:
            return "GitHub a déjà tous les commits : rien à envoyer.", [["git push", "envoie les commits sur GitHub"]]
        return ("Les commits partent sur GitHub. " + ("Avec -u, la branche est désormais reliée à celle de GitHub : la prochaine fois, git push suffit." if "-u" in a or "--set-upstream" in a else ""),
                [["git push", "envoie les commits sur GitHub"], ["origin", "le serveur"], ["-u", "relie la branche, une seule fois"]])
    if s in ("pull", "fetch"):
        if "Already up to date" in sortie:
            return "On a déjà tout : GitHub n'a rien de nouveau.", [[f"git {s}", "récupère les commits de GitHub"]]
        return (("Les commits de GitHub sont récupérés et réunir dans la branche." if s == "pull" else "Les commits de GitHub sont récupérés (dans origin/…), sans toucher à la branche : il reste à fusionner."),
                [["git pull", "récupère et fusionne"], ["git fetch", "récupère seulement"]])
    if s == "clone":
        return "Le dépôt de GitHub est copié sur l'ordinateur, avec tout son historique, dans un nouveau dossier. Il est déjà relié à GitHub (origin).", [["git clone adresse", "copie un dépôt existant"], ["origin", "réglé tout seul"]]
    if s == "show":
        return "Le détail d'un commit : son message, puis ce qu'il a changé ligne par ligne.", [["git show", "le dernier commit (ou celui qu'on donne)"]]
    if s == "config":
        return "Un réglage de Git.", [["git config", "règle Git"], ["user.name / user.email", "le nom et l'adresse écrits dans chaque commit"]]
    if s == "ls-files":
        return "Les fichiers que Git suit : ceux de la zone d'attente et du dernier commit.", [["git ls-files", "les fichiers suivis"]]
    return "Git a fait la commande.", [[f"git {s}", "une commande Git"]]


# ---------- exécuter tout un code ----------
def pas(debut, fin, b, etat, fr, morceaux, partie, avant, **plus):
    return {"l": debut, "fin": fin, "vars": {}, "calc": None, "note": None, "boucles": [], "out": "\n".join(b.sortie), "fn": None,
            "fr": fr, "morceaux": morceaux, "partie": partie, "tamis": etat, "nouveau": "\n".join(b.sortie[avant:]), **plus}


def marquer(av, ap, touches):
    """Ce qui a changé d'une étape à l'autre, pour le surligner."""
    da = {d["nom"]: d["etat"] for d in av["dossier"]}
    for d in ap["dossier"]:
        d["neuf"] = da.get(d["nom"]) != d["etat"] or d["nom"] in touches
    aa = {d["nom"]: d["quoi"] for d in av["attente"]}
    for d in ap["attente"]:
        d["neuf"] = aa.get(d["nom"]) != d["quoi"] or (d["nom"] in touches)
    ph = set(av["photo"])
    ap["photo_neufs"] = [n for n in ap["photo"] if n not in ph] if ap.get("tete_h") != av.get("tete_h") else []
    hs = {c["h"] for c in av["commits"]}
    for c in ap["commits"]:
        c["neuf"] = c["h"] not in hs
    dans = {x["nom"] for x in ap["attente"]}
    ap["sortis"] = [x["nom"] for x in av["attente"] if x["nom"] not in dans] if ap.get("tete_h") != av.get("tete_h") else []
    return ap


def preparer(b, config):
    """Les commandes cachées qui mettent la leçon en place (un dépôt déjà commencé, un GitHub déjà rempli…)."""
    for debut, fin, texte, heredoc in commandes(config.get("preparer", "")):
        b.tic += 1
        mots = decouper(texte) if not texte.startswith("__heredoc__") else shlex.split(texte)
        if mots[0] == "git":
            for x in mots[2:]:
                if x.startswith("https://github.com/"):
                    b.creer_github(x)                    # le faux GitHub, comme pour les commandes de l'élève
            c, t = b.lancer(mots[1:])
            if c != 0 and not any(x in t for x in ("CONFLICT",)):
                raise RuntimeError(f"préparation : {texte} → {t}")
        else:
            jouer_fichiers(b, mots, heredoc)
    b.sortie = []


def executer(code, config=None, garder=False, leger=False):
    config = config or {}
    r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "git": True}
    b = Bac(config)
    try:
        if not b.git:
            e = git_absent()
            r["erreur"] = {"type": "Git", "ligne": 1, "fr": e.fr, "msg": e.brut, "brut": e.brut}
            return r, b
        preparer(b, config)
        VIDE = {"t": "git", "dossier": [], "attente": [], "photo": [], "commits": [], "conflits": [], "branches": {}, "tete": None, "depot": None}
        etat = VIDE if leger else b.etat()
        r["depart"] = etat
        cmds = commandes(code)
        if len(cmds) > 60:
            r["trop"] = True
            cmds = cmds[:60]
        for debut, fin, texte, heredoc in cmds:
            b.tic += 1
            avant = len(b.sortie)
            mots = []
            try:
                try:
                    mots = decouper(texte) if not texte.startswith("__heredoc__") else shlex.split(texte)
                except ValueError:
                    raise Refus("Un guillemet n'est pas refermé sur cette ligne.", "unexpected EOF while looking for matching quote")
                if not mots:
                    continue
                if any(m in ("|", ";", "&&", "&", "||") for m in mots):
                    raise Refus("Une seule commande par ligne, sans | ni ; ni && : passer à la ligne.", "refusé")
                touches = set()
                if mots[0] == "git":
                    verifier_git(b, mots[1:])
                    code_sortie, t = b.lancer(mots[1:])
                    b.ecrire(t)
                    if code_sortie != 0 and not (mots[1] in SUIVRE_MALGRE and "CONFLICT" in t):
                        raise Refus(en_francais(t), t.strip())
                    if leger:
                        r["steps"].append({"l": debut})
                        continue
                    nouvel = b.etat() if mots[1] not in LECTURE or (mots[1] == "branch" and len(mots) > 2 and not mots[2].startswith("-v")) else relire(etat)
                    fr, morceaux = expliquer(mots[1:], t, etat, nouvel)
                    if "CONFLICT" in t:
                        fr = (f"Conflit dans {liste(nouvel['conflits'])} : les deux branches ont changé les mêmes lignes, et Git ne sait pas laquelle garder. "
                              "Ouvrir le fichier : Git y a mis les deux versions entre <<<<<<< et >>>>>>>. Garder la bonne, enlève les marques, puis git add et git commit.")
                        morceaux = [["CONFLICT", "Git a besoin d'une décision humaine pour choisir"], ["<<<<<<< HEAD", "la version (la branche où on est)"], ["=======", "la séparation"], [">>>>>>>", "la version de l'autre branche"]]
                    partie = mots[1] if len(mots) > 1 else "git"
                else:
                    fr, morceaux, touches = jouer_fichiers(b, mots, heredoc)
                    if leger:
                        r["steps"].append({"l": debut})
                        continue
                    nouvel = b.etat() if mots[0] not in ("cat", "ls", "pwd") and not (mots[0] == "echo" and ">" not in mots and ">>" not in mots) else relire(etat)
                    partie = "fichier" if mots[0] in ("__heredoc__", "echo", "touch") and touches else mots[0]
            except Refus as e:
                b.ecrire(e.brut) if e.brut and not (mots and mots[0] == "git" and e.brut and b.sortie[avant:]) else None
                r["erreur"] = {"type": "Git", "ligne": debut, "fr": e.fr, "msg": (e.brut.strip().split("\n") or [""])[-1][:200], "brut": e.brut}
                r["steps"].append(pas(debut, fin, b, VIDE if leger else marquer(etat, b.etat(), set()), e.fr, [], mots[1] if len(mots) > 1 and mots[0] == "git" else (mots[0] if mots else "git"), avant, erreur=True))
                break
            etat = marquer(etat, nouvel, touches)
            r["steps"].append(pas(debut, fin, b, etat, fr, morceaux, partie, avant))
        r["sortie"] = "\n".join(b.sortie) + ("\n" if b.sortie else "")
        return r, b
    finally:
        if not garder:
            b.fermer()


# ---------- corriger un exercice ----------
def resume(b):
    """Ce qu'on compare entre ton code et la solution : tout ce qui ne dépend pas des dates ni des identifiants."""
    e = b.etat()
    top = b.toplevel()[0]
    hist = []
    if top and e.get("tete_h"):
        log = b.q(["log", "--format=%T%x1f%s%x1f%p", "--reverse", "HEAD"], top) or ""
        hist = [dict(zip(("arbre", "msg", "parents"), l.split("\x1f"))) for l in log.splitlines() if l]
    index = b.q(["ls-files", "-s"], top) if top else ""
    return {"etat": e, "hist": hist, "index": index or "", "branches": sorted(e["branches"]), "tete": e["tete"],
            "fichiers": {n: t for n, t in e["contenus"].items()}, "attente": sorted((d["nom"], d["quoi"]) for d in e["attente"]),
            "github": {g["nom"]: sorted(g["branches"]) for g in e["github"]}, "github_msgs": {g["nom"]: [c["msg"] for c in g["commits"]] for g in e["github"]},
            "tags": sorted(t for ts in e["tags"].values() for t in ts), "conflits": e["conflits"], "ignores": sorted(d["nom"] for d in e["dossier"] if d["etat"] == "ignore")}


VERIFS = ("depot", "fichiers", "attente", "commits", "branches", "tete", "github", "tags", "conflits")


def comparer(m, s, ex):
    """La première différence entre ton résultat (m) et celui de la solution (s), en français ; None si c'est pareil."""
    v = ex.get("verifier", VERIFS)
    if "depot" in v and bool(m["etat"]["depot"]) != bool(s["etat"]["depot"]):
        return "Le dossier n'est pas un dépôt Git : il manque git init." if s["etat"]["depot"] else "Ici, il ne fallait pas créer de dépôt."
    if "depot" in v and m["etat"]["depot"] != s["etat"]["depot"]:
        return f"Le dépôt n'est pas au bon endroit : il est dans {m['etat']['depot']}, on l'attend dans {s['etat']['depot']}."
    if "fichiers" in v:
        for n in sorted(set(s["fichiers"]) | set(m["fichiers"])):
            if n not in m["fichiers"]:
                return f"Il manque le fichier {n} dans le dossier."
            if n not in s["fichiers"] and not ex.get("fichiers_libres"):
                return f"Le fichier {n} n'était pas demandé."
            if n in s["fichiers"] and m["fichiers"][n].strip() != s["fichiers"][n].strip() and n not in ex.get("contenu_libre", []):
                return f"Le fichier {n} n'a pas le contenu attendu. Relire la consigne (cat {n} montre ce qu'il contient)."
    if "conflits" in v and m["conflits"] != s["conflits"]:
        return (f"Il reste un conflit dans {liste(m['conflits'])} : enlever les marques, puis git add et git commit." if m["conflits"] else "Le conflit attendu n'a pas eu lieu.")
    if "commits" in v:
        hm, hs = m["hist"], s["hist"]
        if len(hm) != len(hs):
            return (f"Le dépôt a {pl(len(hm), 'commit')}, on en attend {len(hs)}." if hm else f"Le dépôt n'a encore aucun commit : on en attend {len(hs)}.")
        for i, (a, b) in enumerate(zip(hm, hs)):
            if a["arbre"] != b["arbre"] and not ex.get("photos_libres"):
                return ("Le premier commit" if i == 0 else f"Le commit n°{i + 1}") + " ne contient pas les mêmes fichiers que prévu : vérifier ce qu'on met dans la zone d'attente (git status) avant chaque git commit."
            if len(a["parents"].split()) != len(b["parents"].split()):
                return f"Le commit n°{i + 1} " + ("devrait être une fusion (deux parents)." if len(b["parents"].split()) > 1 else "ne devrait pas être une fusion.")
        for i, motif in enumerate(ex.get("messages", [])):
            if i < len(hm) and motif and not re.search(motif, hm[i]["msg"], re.I):
                return f"Le message du commit n°{i + 1} (« {hm[i]['msg']} ») ne correspond pas à la consigne."
    if "attente" in v and m["attente"] != s["attente"]:
        if not s["attente"]:
            return f"Il reste des fichiers dans la zone d'attente : {liste(n for n, _ in m['attente'])}. Ils ne sont pas encore dans un commit."
        manque = [n for n, _ in s["attente"] if n not in {x for x, _ in m["attente"]}]
        if manque:
            return f"Il manque {liste(manque)} dans la zone d'attente : git add."
        return f"Dans la zone d'attente, on attend seulement {liste(n for n, _ in s['attente'])}."
    if "attente" in v and m["index"].split() and s["index"].split() and sorted(m["index"].splitlines()) != sorted(s["index"].splitlines()) and not ex.get("photos_libres"):
        return "La zone d'attente ne contient pas la bonne version des fichiers : refais git add après la dernière modification."
    if "branches" in v and m["branches"] != s["branches"]:
        manque = [x for x in s["branches"] if x not in m["branches"]]
        return (f"Il manque la branche {liste(manque)}." if manque else f"Les branches attendues : {liste(s['branches'])} ; on a aussi {liste(x for x in m['branches'] if x not in s['branches'])}.")
    if "tete" in v and m["tete"] != s["tete"]:
        return f"À la fin, on devrait être sur la branche {s['tete']}, on est sur {m['tete'] or 'aucune branche'}." if s["tete"] else "À la fin, HEAD devrait être détachée."
    if "github" in v and (m["github"] != s["github"] or [len(x) for x in m["github_msgs"].values()] != [len(x) for x in s["github_msgs"].values()]):
        if not m["github"] and s["github"]:
            return "Rien n'est arrivé sur GitHub : il manque git push."
        return "Sur GitHub, on n'a pas les mêmes branches ou commits que prévu : vérifier le git push."
    if "tags" in v and m["tags"] != s["tags"]:
        return f"Les étiquettes attendues : {liste(s['tags']) or 'aucune'}."
    return None


def corriger(code, ex, config=None):
    config = {**(config or {}), **{k: ex[k] for k in ("preparer", "fichiers", "dossier") if k in ex}}

    def rep(r, ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r
    if not commandes(code):
        return rep({"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "git": True}, False, "Écrire les commandes, une par ligne.")
    r, b = executer(code, config, garder=True)
    try:
        if r["erreur"]:
            return rep(r, False, "Une commande a été refusée. Lire l'explication de l'erreur, corrige et relancer.")
        for motif, t in ex.get("requis", []):
            if not re.search(motif, code, re.M):
                return rep(r, False, t)
        for motif, t in ex.get("interdits", []):
            if re.search(motif, code, re.M):
                return rep(r, False, t)
        m = resume(b)
    finally:
        b.fermer()
    r0, b0 = executer(ex["solution"], config, garder=True, leger=True)
    try:
        assert not r0["erreur"], r0["erreur"]
        s = resume(b0)
    finally:
        b0.fermer()
    pb = comparer(m, s, ex)
    if pb:
        for q, t in ex.get("pieges", []):
            rq, bq = executer(q, config, garder=True, leger=True)
            try:
                if not rq["erreur"] and comparer(m, resume(bq), ex) is None:
                    return rep(r, False, t)
            finally:
                bq.fermer()
        return rep(r, False, pb)
    for x in ex.get("sortie", []):
        if not re.search(x, r["sortie"], re.M):
            return rep(r, False, ex.get("sortie_aide", "Il manque une commande demandée par la consigne."))
    return rep(r, True, ex["bravo"])
