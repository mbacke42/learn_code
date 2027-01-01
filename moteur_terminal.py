"""Le terminal des leçons : un shell simulé en Python, qui travaille sur de vrais fichiers dans un dossier temporaire.

Chaque exécution crée un dossier personnel neuf (affiché ~, c'est-à-dire /home/eleve), y joue les commandes une par une,
puis lit l'arbre des dossiers pour le dessin. Le dossier est effacé à la fin : tes vrais fichiers ne sont jamais touchés.
Comme tout est écrit en Python, le terminal se comporte pareil sur Mac, Windows et Linux, même sans bash installé.

Ce qui marche : pwd, cd, ls, tree, mkdir, touch, cp, mv, rm, rmdir, cat, head, tail, wc, grep, sort, uniq, cut, find,
echo, les variables (NOM=valeur, export, $NOM, $(commande)), le tuyau |, les redirections > >> <, ; et &&,
chmod +x, les scripts (bash script.sh, ./script.sh avec $1 $2 $# $@) et python3 fichier.py.
"""
import fnmatch
import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
MAISON = "/home/eleve"
HEREDOC = re.compile(r"""^\s*cat\s*>\s*(\S+)\s*<<\s*-?\s*['"]?(\w+)['"]?\s*$""")
COMMANDES = ("pwd cd ls tree mkdir touch cp mv rm rmdir cat head tail wc grep sort uniq cut find echo export env printenv unset "
             "chmod bash sh python python3 which clear true false").split()


class Refus(Exception):
    def __init__(self, fr, brut="", code=1):
        super().__init__(fr)
        self.fr, self.brut, self.code = fr, brut, code


# ---------- découper le code : une commande par ligne, \ continue, # commente, cat > f <<'EOF' écrit un fichier ----------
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


def est_terminal(code):
    c = commandes(code)
    return bool(c) and c[0][2].split()[0] in ("pwd", "ls", "cd", "tree", "mkdir", "wc", "head", "grep")


def nb_lignes(t):
    return len(t.splitlines()) if t else 0


# ---------- le dossier personnel ----------
class Bac:
    def __init__(self, config=None):
        self.config = config or {}
        self.tmp = tempfile.mkdtemp(prefix="terminal_")
        self.racine = os.path.join(self.tmp, "eleve")
        os.makedirs(self.racine)
        self.cwd = ""                       # relatif à ~
        self.vars = {}                      # les variables de l'élève
        self.exportees = set()
        self.executables = set()            # chmod +x : gardé ici, car Windows ne connaît pas ce droit
        self.sortie = []
        self.dernier_code = 0
        self.tuyau = []                     # ce qu'a fait la dernière commande, étage par étage
        self.redir = None
        self.profondeur = 0
        for rel, contenu in (self.config.get("arbre") or {}).items():
            chemin = os.path.join(self.racine, *rel.split("/"))
            if rel.endswith("/"):
                os.makedirs(chemin, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(chemin), exist_ok=True)
            if isinstance(contenu, str) and contenu.startswith("@"):
                shutil.copyfile(os.path.join(ICI, *contenu[1:].split("/")), chemin)
            else:
                with open(chemin, "w", encoding="utf-8", newline="\n") as f:
                    f.write(contenu)
        for rel in self.config.get("executables", []):
            self.executables.add(rel)
        self.cwd = self.config.get("cwd", "")

    def fermer(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def abs(self, rel):
        return os.path.join(self.racine, *[x for x in rel.split("/") if x])

    def affiche(self, rel):
        return MAISON + ("/" + rel if rel else "")

    def court(self, rel):
        return "~" + ("/" + rel if rel else "")

    def chemin(self, arg):
        """Le chemin relatif à ~ ; refuse ce qui sort du dossier personnel."""
        if arg in ("~", MAISON) or arg.startswith("~/") or arg.startswith(MAISON + "/"):
            base, reste = [], arg.split("/", 1)[1] if "/" in arg else ""
            if arg.startswith(MAISON):
                reste = arg[len(MAISON) + 1:]
        elif arg.startswith("/"):
            raise Refus(f"{arg} est en dehors du dossier personnel ({MAISON}) : l'appli n'y a pas accès. "
                        "Ici, tous les fichiers sont sous ~.", f"{arg}: Permission denied")
        else:
            base, reste = [x for x in self.cwd.split("/") if x], arg
        parts = list(base)
        for x in reste.replace("\\", "/").split("/"):
            if x in ("", "."):
                continue
            if x == "..":
                if not parts:
                    raise Refus("On est déjà dans le dossier personnel : l'appli ne laisse pas remonter plus haut.", "Permission denied")
                parts.pop()
            else:
                parts.append(x)
        return "/".join(parts)

    def ecrire(self, t):
        if t:
            self.sortie.append(t[:-1] if t.endswith("\n") else t)

    def lire(self, nom, cmd):
        rel = self.chemin(nom)
        p = self.abs(rel)
        if os.path.isdir(p):
            raise Refus(f"{nom} est un dossier, pas un fichier.", f"{cmd}: {nom}: Is a directory")
        if not os.path.isfile(p):
            raise Refus(f"Il n'y a pas de fichier « {nom} » ici ({self.court(self.cwd)}). Vérifier son nom avec ls.", f"{cmd}: {nom}: No such file or directory")
        with open(p, "rb") as f:
            return f.read().decode("utf-8", "replace").replace("\r\n", "\n")

    # ----- l'état pour le dessin -----
    def etat(self):
        elems = []
        for dossier, sous, fichiers in os.walk(self.racine):
            sous.sort()
            rel_d = os.path.relpath(dossier, self.racine).replace("\\", "/")
            rel_d = "" if rel_d == "." else rel_d
            for d in sous:
                r = (rel_d + "/" if rel_d else "") + d
                elems.append({"chemin": r, "type": "d"})
            for fic in sorted(fichiers):
                r = (rel_d + "/" if rel_d else "") + fic
                with open(os.path.join(dossier, fic), "rb") as f:
                    brut = f.read()
                texte = brut.decode("utf-8", "replace")
                elems.append({"chemin": r, "type": "f", "taille": len(brut), "lignes": texte.count("\n") + (0 if not texte or texte.endswith("\n") else 1),
                              "h": hashlib.md5(brut).hexdigest()[:10], "apercu": texte[:400], "exec": r in self.executables})
        elems.sort(key=lambda e: e["chemin"].split("/"))
        return {"t": "terminal", "cwd": self.cwd, "cwd_affiche": self.affiche(self.cwd), "elems": elems,
                "vars": {k: v for k, v in self.vars.items()}, "tuyau": list(self.tuyau), "redir": self.redir}


# ---------- remplacer $NOM et $(commande) ----------
VAR = re.compile(r"\$(\{(\w+)\}|(\w+)|([?#@*]))")


def developper(b, texte, args):
    """$NOM, ${NOM}, $1, $#, $@, $? et $(commande), sauf entre apostrophes."""
    out, i, apos = [], 0, False
    while i < len(texte):
        c = texte[i]
        if c == "'" and not apos:
            j = texte.find("'", i + 1)
            if j < 0:
                raise Refus("Une apostrophe n'est pas refermée sur cette ligne.", "unexpected EOF while looking for matching `''")
            out.append(texte[i:j + 1])
            i = j + 1
            continue
        if texte.startswith("$(", i):
            prof, j = 1, i + 2
            while j < len(texte) and prof:
                prof += {"(": 1, ")": -1}.get(texte[j], 0)
                j += 1
            if prof:
                raise Refus("Une parenthèse de $( … ) n'est pas refermée.", "unexpected EOF while looking for matching `)'")
            sous = texte[i + 2:j - 1]
            avant = len(b.sortie)
            jouer_ligne(b, sous, args, capture=True)
            res = "\n".join(b.sortie[avant:])
            del b.sortie[avant:]
            out.append(res.strip())
            i = j
            continue
        m = VAR.match(texte, i) if c == "$" else None
        if m:
            nom = m.group(2) or m.group(3) or m.group(4)
            if nom.isdigit():
                v = args[int(nom) - 1] if 0 < int(nom) <= len(args) else ""
            elif nom == "#":
                v = str(len(args))
            elif nom in ("@", "*"):
                v = " ".join(args)
            elif nom == "?":
                v = str(b.dernier_code)
            elif nom == "HOME":
                v = MAISON
            elif nom == "PWD":
                v = b.affiche(b.cwd)
            elif nom == "USER":
                v = "eleve"
            else:
                v = b.vars.get(nom, "")
            out.append(v)
            i = m.end()
            continue
        out.append(c)
        i += 1
    return "".join(out)


def decouper(texte):
    s = shlex.shlex(texte, posix=True, punctuation_chars="|;&<>")
    s.whitespace_split = True
    s.commenters = ""
    try:
        return list(s)
    except ValueError:
        raise Refus("Un guillemet n'est pas refermé sur cette ligne.", "unexpected EOF while looking for matching `\"'")


def jokers(b, mots, brut):
    """*.csv devient la liste des fichiers qui correspondent (sauf si le mot est entre guillemets)."""
    res = []
    for m in mots:
        if ("*" in m or "?" in m) and f'"{m}"' not in brut and f"'{m}'" not in brut:
            dossier, motif = (m.rsplit("/", 1) if "/" in m else ("", m))
            try:
                rel = b.chemin(dossier) if dossier else b.cwd
            except Refus:
                res.append(m)
                continue
            p = b.abs(rel)
            noms = sorted(x for x in os.listdir(p) if fnmatch.fnmatchcase(x, motif) and not x.startswith(".")) if os.path.isdir(p) else []
            res += [(dossier + "/" if dossier else "") + x for x in noms] or [m]
        else:
            res.append(m)
    return res


# ---------- les commandes ----------
def options(a, avec_valeur=""):
    """Sépare les options (-n 3, -l, -nr) des autres mots. avec_valeur : les lettres qui prennent une valeur."""
    opts, reste, i = {}, [], 0
    while i < len(a):
        x = a[i]
        if x.startswith("-") and len(x) > 1 and not re.match(r"^-\d", x) or (re.match(r"^-\d+$", x) and not reste):
            if re.match(r"^-\d+$", x):
                opts["n"] = x[1:]
            elif x.startswith("--"):
                opts[x[2:]] = True
            else:
                k = 1
                while k < len(x):
                    l = x[k]
                    if l in avec_valeur:
                        v = x[k + 1:] or (a[i + 1] if i + 1 < len(a) else None)
                        if v is None:
                            raise Refus(f"L'option -{l} attend une valeur.", f"option requires an argument -- '{l}'")
                        if not x[k + 1:]:
                            i += 1
                        opts[l] = v
                        break
                    opts[l] = True
                    k += 1
        else:
            reste.append(x)
        i += 1
    return opts, reste


def lignes_de(b, fichiers, entree, cmd):
    if fichiers:
        return [(f, b.lire(f, cmd)) for f in fichiers]
    if entree is None:
        raise Refus(f"{cmd} attend un nom de fichier (ou des lignes qui arrivent par un tuyau |).", f"{cmd}: missing operand")
    return [(None, entree)]


def fin_ligne(t):
    return t if not t or t.endswith("\n") else t + "\n"


def cmd_ls(b, a, entree):
    o, noms = options(a)
    cibles = noms or ["."]
    res = []
    for c in cibles:
        rel = b.chemin(c)
        p = b.abs(rel)
        if os.path.isfile(p):
            res.append((None, [os.path.basename(p)], os.path.dirname(rel)))
            continue
        if not os.path.isdir(p):
            raise Refus(f"Il n'y a ni fichier ni dossier « {c} » ici ({b.court(b.cwd)}).", f"ls: cannot access '{c}': No such file or directory")
        tous = sorted(x for x in os.listdir(p) if o.get("a") or not x.startswith("."))
        if o.get("a"):
            tous = [".", ".."] + tous
        res.append((c if len(cibles) > 1 else None, tous, rel))
    lignes = []
    for titre, liste, rel in res:
        if titre:
            lignes.append(f"{titre}:")
        if o.get("l"):
            total = 0
            corps = []
            for x in liste:
                p = os.path.join(b.abs(rel), x) if x not in (".", "..") else b.abs(rel)
                d = os.path.isdir(p)
                t = 4096 if d else os.path.getsize(p)
                r = ((rel + "/") if rel else "") + x
                droits = "drwxr-xr-x" if d else ("-rwxr-xr-x" if r in b.executables else "-rw-r--r--")
                corps.append(f"{droits} 1 eleve eleve {t:>6} déc. 31 10:00 {x}")
                total += t
            lignes += corps
        elif o.get("1"):
            lignes += liste
        elif liste:
            lignes.append("  ".join(liste))
        if titre:
            lignes.append("")
    return "\n".join(lignes).rstrip("\n") + ("\n" if lignes else "")


def cmd_tree(b, a, entree):
    o, noms = options(a)
    rel = b.chemin(noms[0] if noms else ".")
    p = b.abs(rel)
    if not os.path.isdir(p):
        raise Refus(f"Il n'y a pas de dossier « {noms[0] if noms else '.'} ».", f"{noms[0] if noms else '.'} [error opening dir]")
    lignes, nd, nf = [noms[0] if noms else "."], [0], [0]

    def descendre(chemin, prefixe):
        enfants = sorted(x for x in os.listdir(chemin) if not x.startswith("."))
        for i, x in enumerate(enfants):
            dernier = i == len(enfants) - 1
            lignes.append(prefixe + ("└── " if dernier else "├── ") + x)
            q = os.path.join(chemin, x)
            if os.path.isdir(q):
                nd[0] += 1
                descendre(q, prefixe + ("    " if dernier else "│   "))
            else:
                nf[0] += 1
    descendre(p, "")
    lignes += ["", f"{nd[0]} director{'ies' if nd[0] != 1 else 'y'}, {nf[0]} file{'s' if nf[0] != 1 else ''}"]
    return "\n".join(lignes) + "\n"


def cmd_cat(b, a, entree):
    o, noms = options(a)
    return "".join(fin_ligne(t) for _, t in lignes_de(b, noms, entree, "cat"))


def cmd_head_tail(b, a, entree, tete):
    cmd = "head" if tete else "tail"
    o, noms = options(a, "n")
    n = str(o.get("n", "10"))
    res = []
    for nom, t in lignes_de(b, noms, entree, cmd):
        ls = t.splitlines()
        if not tete and n.startswith("+"):
            sel = ls[int(n[1:]) - 1:]
        else:
            try:
                k = int(n)
            except ValueError:
                raise Refus(f"-n attend un nombre de lignes, pas « {n} ».", f"{cmd}: invalid number of lines: '{n}'")
            sel = ls[:k] if tete else (ls[-k:] if k else [])
        if len(noms) > 1:
            res.append(f"==> {nom} <==")
        res += sel
    return "\n".join(res) + ("\n" if res else "")


def cmd_wc(b, a, entree):
    o, noms = options(a)
    quoi = [k for k in ("l", "w", "c") if o.get(k)] or ["l", "w", "c"]
    res, tot = [], {"l": 0, "w": 0, "c": 0}
    for nom, t in lignes_de(b, noms, entree, "wc"):
        v = {"l": t.count("\n"), "w": len(t.split()), "c": len(t.encode("utf-8"))}
        for k in tot:
            tot[k] += v[k]
        nums = " ".join(str(v[k]) for k in quoi)
        res.append(f"{nums} {nom}" if nom else nums)
    if len(noms) > 1:
        res.append(" ".join(str(tot[k]) for k in quoi) + " total")
    return "\n".join(res) + "\n"


def cmd_grep(b, a, entree):
    o, reste = options(a, "e")
    motif = o.get("e")
    if motif is None:
        if not reste:
            raise Refus("grep attend ce qu'il faut chercher, puis le fichier : grep Reims livraisons.csv", "usage: grep [OPTION]... PATTERNS [FILE]...")
        motif, reste = reste[0], reste[1:]
    try:
        rx = re.compile(r"\b" + motif + r"\b" if o.get("w") else motif, re.I if o.get("i") else 0)
    except re.error:
        rx = re.compile(re.escape(motif), re.I if o.get("i") else 0)
    res, trouve = [], False
    sources = lignes_de(b, reste, entree, "grep")
    for nom, t in sources:
        n = 0
        for k, l in enumerate(t.splitlines(), 1):
            ok = bool(rx.search(l)) != bool(o.get("v"))
            if ok:
                n += 1
                trouve = True
                if not o.get("c"):
                    pre = (f"{nom}:" if len(sources) > 1 else "") + (f"{k}:" if o.get("n") else "")
                    res.append(pre + l)
        if o.get("c"):
            res.append((f"{nom}:" if len(sources) > 1 else "") + str(n))
    if not trouve and not o.get("c"):
        b.code_silencieux = 1
    return "\n".join(res) + ("\n" if res else "")


def cle_tri(l, o):
    sep = o.get("t")
    k = o.get("k")
    champ = l
    if k:
        debut, _, fin = str(k).partition(",")
        d = int(re.match(r"\d+", debut).group()) - 1
        f = int(re.match(r"\d+", fin).group()) if fin else None
        morceaux = l.split(sep) if sep else l.split()
        champ = (sep or " ").join(morceaux[d:f]) if f else (sep or " ").join(morceaux[d:])
        if f is None and "n" in str(k) or f is None and o.get("n"):
            champ = morceaux[d] if d < len(morceaux) else ""
    if o.get("n") or (k and "n" in str(k)):
        m = re.match(r"\s*(-?\d+(?:\.\d+)?)", champ)
        return (0, float(m.group(1))) if m else (0, 0.0)
    return (1, champ)


def cmd_sort(b, a, entree):
    o, noms = options(a, "tk")
    ls = [l for _, t in lignes_de(b, noms, entree, "sort") for l in t.splitlines()]
    ls.sort(key=lambda l: cle_tri(l, o), reverse=bool(o.get("r")))
    if o.get("u"):
        vus, u = set(), []
        for l in ls:
            c = cle_tri(l, o) if o.get("k") else l
            if c not in vus:
                vus.add(c)
                u.append(l)
        ls = u
    return "\n".join(ls) + ("\n" if ls else "")


def cmd_uniq(b, a, entree):
    o, noms = options(a)
    ls = [l for _, t in lignes_de(b, noms[:1], entree, "uniq") for l in t.splitlines()]
    res, prec, n = [], None, 0
    for l in ls + [None]:
        if l == prec:
            n += 1
            continue
        if prec is not None and (not o.get("d") or n > 1):
            res.append(f"{n:>7} {prec}" if o.get("c") else prec)
        prec, n = l, 1
    return "\n".join(res) + ("\n" if res else "")


def cmd_cut(b, a, entree):
    o, noms = options(a, "df")
    if "f" not in o:
        raise Refus("cut attend les colonnes à garder : cut -d , -f 2 (la deuxième colonne, avec la virgule comme séparateur).", "cut: you must specify a list of bytes, characters, or fields")
    sep = o.get("d", "\t")
    champs = []
    for morceau in str(o["f"]).split(","):
        if "-" in morceau:
            x, y = morceau.split("-")
            champs += list(range(int(x or 1), int(y or 99) + 1))
        else:
            champs.append(int(morceau))
    res = []
    for _, t in lignes_de(b, noms, entree, "cut"):
        for l in t.splitlines():
            m = l.split(sep)
            res.append(sep.join(m[c - 1] for c in champs if c - 1 < len(m)) if sep in l else l)
    return "\n".join(res) + ("\n" if res else "")


def cmd_find(b, a, entree):
    dossier = a[0] if a and not a[0].startswith("-") else "."
    reste = a[1:] if a and not a[0].startswith("-") else a
    nom = typ = None
    i = 0
    while i < len(reste):
        if reste[i] == "-name" and i + 1 < len(reste):
            nom = reste[i + 1]
            i += 2
        elif reste[i] == "-type" and i + 1 < len(reste):
            typ = reste[i + 1]
            i += 2
        else:
            raise Refus(f"Ici, find connaît -name et -type, pas « {reste[i]} ».", f"find: unknown predicate `{reste[i]}'")
    rel = b.chemin(dossier)
    base = b.abs(rel)
    if not os.path.isdir(base):
        raise Refus(f"Il n'y a pas de dossier « {dossier} ».", f"find: '{dossier}': No such file or directory")
    res = [dossier] if (not nom and typ != "f") else []
    for d, sous, fics in os.walk(base):
        sous.sort()
        r = os.path.relpath(d, base).replace("\\", "/")
        for x, t in [(s, "d") for s in sous] + [(f, "f") for f in sorted(fics)]:
            if typ and typ != t:
                continue
            if nom and not fnmatch.fnmatchcase(x, nom):
                continue
            res.append(dossier.rstrip("/") + "/" + ("" if r == "." else r + "/") + x)
    return "\n".join(res) + ("\n" if res else "")


def cmd_echo(b, a, entree):
    o = a[:1] == ["-n"]
    return " ".join(a[1:] if o else a) + ("" if o else "\n")


def cmd_cd(b, a, entree):
    cible = a[0] if a else "~"
    rel = b.chemin(cible)
    p = b.abs(rel)
    if os.path.isfile(p):
        raise Refus(f"{cible} est un fichier : cd n'entre que dans un dossier.", f"cd: {cible}: Not a directory")
    if not os.path.isdir(p):
        raise Refus(f"Il n'y a pas de dossier « {cible} » ici ({b.court(b.cwd)}). ls montre ce qu'il y a.", f"cd: {cible}: No such file or directory")
    b.cwd = rel
    return ""


def cmd_mkdir(b, a, entree):
    o, noms = options(a)
    if not noms:
        raise Refus("mkdir attend un nom de dossier.", "mkdir: missing operand")
    for x in noms:
        p = b.abs(b.chemin(x))
        if os.path.exists(p) and not o.get("p"):
            raise Refus(f"« {x} » existe déjà.", f"mkdir: cannot create directory '{x}': File exists")
        if not os.path.isdir(os.path.dirname(p)) and not o.get("p"):
            raise Refus(f"Le dossier parent de {x} n'existe pas : le créer d'abord, ou utilise mkdir -p, qui crée tout le chemin.",
                        f"mkdir: cannot create directory '{x}': No such file or directory")
        os.makedirs(p, exist_ok=True)
    return ""


def cmd_touch(b, a, entree):
    if not a:
        raise Refus("touch attend un nom de fichier.", "touch: missing file operand")
    for x in a:
        p = b.abs(b.chemin(x))
        if not os.path.isdir(os.path.dirname(p)):
            raise Refus(f"Le dossier de {x} n'existe pas.", f"touch: cannot touch '{x}': No such file or directory")
        if not os.path.exists(p):
            open(p, "w").close()
    return ""


def cmd_cp_mv(b, a, entree, deplacer):
    cmd = "mv" if deplacer else "cp"
    o, noms = options(a)
    if len(noms) < 2:
        raise Refus(f"{cmd} attend au moins deux noms : ce qu'on {'déplace' if deplacer else 'copie'}, puis où.", f"{cmd}: missing destination file operand")
    srcs, dest = noms[:-1], noms[-1]
    pd = b.abs(b.chemin(dest))
    if len(srcs) > 1 and not os.path.isdir(pd):
        raise Refus(f"Avec plusieurs fichiers, la destination doit être un dossier qui existe : {dest} n'en est pas un.", f"{cmd}: target '{dest}' is not a directory")
    for s in srcs:
        rs = b.chemin(s)
        ps = b.abs(rs)
        if not os.path.exists(ps):
            raise Refus(f"Il n'y a pas de fichier « {s} » ici ({b.court(b.cwd)}).", f"{cmd}: cannot stat '{s}': No such file or directory")
        cible = os.path.join(pd, os.path.basename(ps)) if os.path.isdir(pd) else pd
        if not os.path.isdir(os.path.dirname(cible)):
            raise Refus(f"Le dossier de destination n'existe pas : le créer d'abord avec mkdir.", f"{cmd}: cannot create regular file '{dest}': No such file or directory")
        if os.path.isdir(ps):
            if not deplacer and not (o.get("r") or o.get("R")):
                raise Refus(f"{s} est un dossier : pour le copier avec tout ce qu'il contient, il faut cp -r.", f"cp: -r not specified; omitting directory '{s}'")
            if deplacer:
                shutil.move(ps, cible)
            else:
                shutil.copytree(ps, cible, dirs_exist_ok=True)
        else:
            (shutil.move if deplacer else shutil.copyfile)(ps, cible)
            rc = os.path.relpath(cible, b.racine).replace("\\", "/")
            if rs in b.executables:
                b.executables.add(rc)
                if deplacer:
                    b.executables.discard(rs)
    return ""


def cmd_rm(b, a, entree):
    o, noms = options(a)
    if not noms:
        raise Refus("rm attend un nom de fichier.", "rm: missing operand")
    for x in noms:
        rel = b.chemin(x)
        p = b.abs(rel)
        if not rel:
            raise Refus("On essaie d'effacer tout le dossier personnel : l'appli refuse.", "rm: refusing to remove '~'")
        if os.path.isdir(p):
            if not (o.get("r") or o.get("R")):
                raise Refus(f"{x} est un dossier : rm -r l'efface avec tout ce qu'il contient (attention, sans corbeille).", f"rm: cannot remove '{x}': Is a directory")
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)
            b.executables.discard(rel)
        elif not o.get("f"):
            raise Refus(f"Il n'y a pas de fichier « {x} » ici ({b.court(b.cwd)}).", f"rm: cannot remove '{x}': No such file or directory")
    return ""


def cmd_rmdir(b, a, entree):
    for x in a:
        p = b.abs(b.chemin(x))
        if not os.path.isdir(p):
            raise Refus(f"Il n'y a pas de dossier « {x} ».", f"rmdir: failed to remove '{x}': No such file or directory")
        if os.listdir(p):
            raise Refus(f"{x} n'est pas vide : rmdir n'efface que les dossiers vides (rm -r efface tout).", f"rmdir: failed to remove '{x}': Directory not empty")
        os.rmdir(p)
    return ""


def cmd_chmod(b, a, entree):
    if len(a) < 2:
        raise Refus("chmod attend le droit puis le fichier : chmod +x script.sh", "chmod: missing operand")
    droit, noms = a[0], a[1:]
    for x in noms:
        rel = b.chemin(x)
        if not os.path.isfile(b.abs(rel)):
            raise Refus(f"Il n'y a pas de fichier « {x} ».", f"chmod: cannot access '{x}': No such file or directory")
        if "+x" in droit or droit in ("755", "700", "775"):
            b.executables.add(rel)
        elif "-x" in droit or droit in ("644", "600"):
            b.executables.discard(rel)
    return ""


def cmd_env(b, a, entree):
    vus = {"HOME": MAISON, "USER": "eleve", "PWD": b.affiche(b.cwd), "PATH": "/usr/local/bin:/usr/bin:/bin"}
    vus.update({k: b.vars[k] for k in sorted(b.exportees) if k in b.vars})
    if a:
        return "".join(vus[k] + "\n" for k in a if k in vus)
    return "".join(f"{k}={v}\n" for k, v in vus.items())


def cmd_which(b, a, entree):
    res = []
    for x in a:
        if x in COMMANDES:
            res.append(f"/usr/bin/{x}")
    if len(res) < len(a):
        b.code_silencieux = 1
    return "\n".join(res) + ("\n" if res else "")


def lancer_script(b, rel, args, nom):
    texte = b.lire(nom, "bash")
    cwd, vars_, exp = b.cwd, dict(b.vars), set(b.exportees)
    b.vars = {k: v for k, v in vars_.items() if k in exp}           # un script ne voit que les variables exportées
    b.profondeur += 1
    if b.profondeur > 5:
        raise Refus("Ce script se lance lui-même sans fin : arrêté.", "too many nested scripts")
    try:
        for debut, fin, ligne, heredoc in commandes(texte):
            if ligne.startswith("#!"):
                continue
            if heredoc is not None:
                jouer_ligne(b, ligne, args, heredoc=heredoc)
            else:
                jouer_ligne(b, ligne, args)
    except Refus as e:
        raise Refus(f"Dans le script {nom} : {e.fr}", e.brut, e.code)
    finally:
        b.profondeur -= 1
        b.cwd, b.vars, b.exportees = cwd, vars_, exp                 # le script tourne à part : ses cd et ses variables ne restent pas
    return ""


def cmd_bash(b, a, entree):
    if not a:
        raise Refus("bash attend le nom du script : bash script.sh", "bash: missing operand")
    rel = b.chemin(a[0])
    return lancer_script(b, rel, a[1:], a[0])


def cmd_python(b, a, entree):
    if not a:
        raise Refus("Ici, python3 lance un fichier : python3 mon_script.py (la console interactive n'est pas dans l'appli).", "python3: interactive mode not available")
    if a[0] in ("--version", "-V"):
        return "Python 3.12.0\n"
    if a[0] == "-c":
        raise Refus("python3 -c n'est pas permis ici : écrire le code dans un fichier, puis python3 fichier.py.", "refusé")
    rel = b.chemin(a[0])
    if not os.path.isfile(b.abs(rel)):
        raise Refus(f"Il n'y a pas de fichier « {a[0]} » ici ({b.court(b.cwd)}).", f"python3: can't open file '{a[0]}': [Errno 2] No such file or directory")
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8", "HOME": b.racine, **{k: b.vars[k] for k in b.exportees if k in b.vars}}
    for k in ("SYSTEMROOT", "TEMP", "TMP"):
        if k in os.environ:
            env[k] = os.environ[k]
    try:
        p = subprocess.run([sys.executable, "-I", b.abs(rel)] + a[1:], cwd=b.abs(b.cwd), input=entree or "", capture_output=True, text=True,
                           encoding="utf-8", timeout=15, env=env)
    except subprocess.TimeoutExpired:
        raise Refus("Le programme Python tournait encore après 15 secondes : arrêté.", "timeout")
    if p.returncode:
        derniere = (p.stderr.strip().splitlines() or [""])[-1].replace(b.racine, MAISON)
        raise Refus(f"Le programme Python s'est arrêté sur une erreur : {derniere}", p.stdout + p.stderr.replace(b.racine, MAISON), p.returncode)
    return p.stdout


EXEC = {"ls": cmd_ls, "tree": cmd_tree, "cat": cmd_cat, "head": lambda b, a, e: cmd_head_tail(b, a, e, True), "tail": lambda b, a, e: cmd_head_tail(b, a, e, False),
        "wc": cmd_wc, "grep": cmd_grep, "sort": cmd_sort, "uniq": cmd_uniq, "cut": cmd_cut, "find": cmd_find, "echo": cmd_echo, "cd": cmd_cd,
        "mkdir": cmd_mkdir, "touch": cmd_touch, "cp": lambda b, a, e: cmd_cp_mv(b, a, e, False), "mv": lambda b, a, e: cmd_cp_mv(b, a, e, True),
        "rm": cmd_rm, "rmdir": cmd_rmdir, "chmod": cmd_chmod, "env": cmd_env, "printenv": cmd_env, "which": cmd_which, "bash": cmd_bash, "sh": cmd_bash,
        "python": cmd_python, "python3": cmd_python, "pwd": lambda b, a, e: b.affiche(b.cwd) + "\n", "clear": lambda b, a, e: "",
        "true": lambda b, a, e: "", "false": lambda b, a, e: ""}
LECTURE = {"ls", "tree", "cat", "head", "tail", "wc", "grep", "sort", "uniq", "cut", "find", "echo", "pwd", "env", "printenv", "which", "clear", "true", "false"}


def une_commande(b, mots, entree, args):
    p, a = mots[0], mots[1:]
    if p.startswith("./") or (p.endswith(".sh") and "/" in p):
        rel = b.chemin(p)
        if not os.path.isfile(b.abs(rel)):
            raise Refus(f"Il n'y a pas de fichier « {p} » ici ({b.court(b.cwd)}).", f"bash: {p}: No such file or directory")
        if rel not in b.executables:
            raise Refus(f"{p} n'a pas le droit d'être lancé comme un programme. Le donner-lui une fois avec chmod +x {p[2:] if p.startswith('./') else p}, "
                        f"ou le lancer avec bash {p[2:] if p.startswith('./') else p}.", f"bash: {p}: Permission denied", 126)
        return lancer_script(b, rel, a, p)
    if p == "false":
        raise Refus("false échoue toujours : c'est fait exprès.", "", 1)
    f = EXEC.get(p)
    if not f:
        import difflib
        proche = difflib.get_close_matches(p, COMMANDES, n=1, cutoff=0.6)
        raise Refus(f"« {p} » n'est pas une commande connue." + (f" On voulait peut-être {proche[0]} ?" if proche else
                    " Les commandes de ce terminal : " + ", ".join(sorted(EXEC)) + "."), f"bash: {p}: command not found", 127)
    return f(b, a, entree)


def ecrire_redir(b, nom, texte, ajout):
    rel = b.chemin(nom)
    p = b.abs(rel)
    if os.path.isdir(p):
        raise Refus(f"{nom} est un dossier : on ne peut pas y écrire comme dans un fichier.", f"bash: {nom}: Is a directory")
    if not os.path.isdir(os.path.dirname(p)):
        raise Refus(f"Le dossier de {nom} n'existe pas : le créer d'abord avec mkdir.", f"bash: {nom}: No such file or directory")
    with open(p, "a" if ajout else "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


def jouer_tuyau(b, mots, args, brut, capture):
    """Une suite de commandes reliées par |, avec ses redirections."""
    etages, cour = [], []
    for m in mots:
        if m == "|":
            if not cour:
                raise Refus("Il manque une commande avant le tuyau |.", "syntax error near unexpected token `|'")
            etages.append(cour)
            cour = []
        else:
            cour.append(m)
    if not cour:
        raise Refus("Il manque une commande après le tuyau |.", "syntax error near unexpected token `newline'")
    etages.append(cour)
    entree, sortie_fic, ajout = None, None, False
    nets = []
    for k, e in enumerate(etages):
        net, i = [], 0
        while i < len(e):
            if e[i] in (">", ">>", "<"):
                if i + 1 >= len(e):
                    raise Refus(f"Il manque le nom du fichier après {e[i]}.", "syntax error near unexpected token `newline'")
                if e[i] == "<":
                    if k:
                        raise Refus("< ne sert qu'à la première commande.", "ambiguous redirect")
                    entree = b.lire(e[i + 1], "bash")
                else:
                    if k != len(etages) - 1:
                        raise Refus("> doit être à la fin : c'est la dernière commande qui écrit dans le fichier.", "ambiguous redirect")
                    sortie_fic, ajout = e[i + 1], e[i] == ">>"
                i += 2
            else:
                net.append(e[i])
                i += 1
        if not net:
            raise Refus("Il manque la commande.", "syntax error")
        nets.append(jokers(b, net, brut))
    tuyau = []
    donnees = entree
    for k, net in enumerate(nets):
        b.code_silencieux = 0
        donnees = une_commande(b, net, donnees if k or entree is not None else None, args) or ""
        tuyau.append({"cmd": " ".join(net), "lignes": nb_lignes(donnees), "apercu": "\n".join(donnees.splitlines()[:4])})
    code = getattr(b, "code_silencieux", 0)
    if sortie_fic:
        ecrire_redir(b, sortie_fic, donnees, ajout)
        if not capture:
            b.redir = {"fichier": sortie_fic, "mode": ">>" if ajout else ">", "lignes": nb_lignes(donnees)}
    else:
        b.ecrire(donnees)
    if not capture and b.profondeur == 0:
        b.tuyau = tuyau if len(tuyau) > 1 else []
    return code, nets


def jouer_ligne(b, texte, args, capture=False, heredoc=None):
    """Une ligne : des tuyaux reliés par ; ou &&, et les variables (NOM=valeur, export)."""
    if heredoc is not None:
        nom = shlex.split(texte)[1]
        ecrire_redir(b, nom, heredoc, False)
        return [["__heredoc__", nom]]
    texte = developper(b, texte, args)
    mots = decouper(texte)
    if not mots:
        return []
    for m in mots:
        if m in ("||", "&", ";;") or m.startswith("&") and m != "&&":
            raise Refus(f"« {m} » n'est pas permis dans ce terminal : utiliser ; ou &&, ou passer à la ligne.", "refusé")
    groupes, cour, lien = [], [], None
    for m in mots:
        if m in (";", "&&"):
            groupes.append((lien, cour))
            lien, cour = m, []
        else:
            cour.append(m)
    groupes.append((lien, cour))
    joues = []
    for lien, g in groupes:
        if not g:
            continue
        if lien == "&&" and b.dernier_code:
            break
        if g[0] == "export":
            for x in g[1:]:
                nom, egal, v = x.partition("=")
                if egal:
                    b.vars[nom] = v
                b.exportees.add(nom)
            b.dernier_code = 0
            joues.append(g)
            continue
        if g[0] == "unset":
            for x in g[1:]:
                b.vars.pop(x, None)
                b.exportees.discard(x)
            joues.append(g)
            continue
        if re.match(r"^[A-Za-z_]\w*=", g[0]) and len(g) == 1:
            nom, _, v = g[0].partition("=")
            b.vars[nom] = v
            b.dernier_code = 0
            joues.append(g)
            continue
        if re.match(r"^[A-Za-z_]\w*=", g[0]):
            raise Refus("Pas d'espace autour du = : écrire NOM=valeur, tout collé. Pour une valeur avec des espaces, mettre des guillemets.",
                        f"bash: {g[1]}: command not found", 127)
        if len(g) > 1 and g[1] == "=" or (len(g) > 1 and g[1].startswith("=")):
            raise Refus("Pas d'espace autour du = : écrire NOM=valeur, tout collé.", f"bash: {g[0]}: command not found", 127)
        try:
            code, nets = jouer_tuyau(b, g, args, texte, capture)
        except Refus as e:
            b.dernier_code = e.code
            raise
        b.dernier_code = code
        joues += nets
    return joues


# ---------- exécuter tout un code ----------
def comparer_etats(av, ap):
    """Ce qui a changé : neuf, modifié, ou effacé (gardé à part pour le dessin)."""
    a = {e["chemin"]: e for e in av["elems"]}
    for e in ap["elems"]:
        x = a.get(e["chemin"])
        e["neuf"] = x is None
        e["modifie"] = bool(x) and e["type"] == "f" and x.get("h") != e.get("h")
    vus = {e["chemin"] for e in ap["elems"]}
    ap["effaces"] = [c for c in a if c not in vus]
    return ap


def expliquer(cmds, b, av, ap):
    if not cmds:
        return "", []
    p = cmds[0][0]
    neufs = [e["chemin"] for e in ap["elems"] if e.get("neuf")]
    modif = [e["chemin"] for e in ap["elems"] if e.get("modifie")]
    morceaux = [[c[0], DEF.get(c[0], "une commande")] for c in cmds[:4] if c and c[0] in DEF]
    if p == "__heredoc__":
        return f"Écrit le fichier {cmds[0][1]}.", [["cat > fichier <<'EOF'", "écrit les lignes qui suivent dans le fichier, jusqu'à EOF"]]
    if b.tuyau:
        etapes = " → ".join(f"{t['cmd'].split()[0]} ({t['lignes']} ligne{'s' if t['lignes'] > 1 else ''})" for t in b.tuyau)
        return f"Un tuyau : chaque commande reçoit la sortie de la précédente. {etapes}.", morceaux + [["|", "le tuyau : la sortie de gauche devient l'entrée de droite"]]
    if b.redir:
        r = b.redir
        return (f"La sortie part dans le fichier {r['fichier']} au lieu de l'écran" + (" (ajoutée à la fin)." if r["mode"] == ">>" else " (qui est remplacé).")), \
            morceaux + [[r["mode"], "ajoute à la fin du fichier" if r["mode"] == ">>" else "écrit dans le fichier, en remplaçant son contenu"]]
    if p == "cd":
        return f"On est maintenant dans {b.court(ap['cwd'])}.", morceaux
    if re.match(r"^[A-Za-z_]\w*=", p) or p == "export":
        return "La variable est rangée en mémoire : $NOM la remplace par sa valeur.", [["NOM=valeur", "range une valeur, sans espace autour du ="], ["$NOM", "la valeur de la variable"]]
    if neufs:
        return f"Créé : {', '.join(neufs[:4])}.", morceaux
    if modif:
        return f"Modifié : {', '.join(modif[:4])}.", morceaux
    if ap.get("effaces"):
        return f"Effacé : {', '.join(ap['effaces'][:4])}. Attention, il n'y a pas de corbeille.", morceaux
    return DEF.get(p, "La commande a tourné.").capitalize() + ".", morceaux


DEF = {"pwd": "affiche le dossier où on est", "cd": "change de dossier", "ls": "liste ce qu'il y a dans un dossier", "tree": "dessine l'arbre des dossiers",
       "mkdir": "crée un dossier", "touch": "crée un fichier vide", "cp": "copie", "mv": "déplace ou renomme", "rm": "efface (sans corbeille)",
       "rmdir": "efface un dossier vide", "cat": "affiche un fichier", "head": "les premières lignes", "tail": "les dernières lignes",
       "wc": "compte les lignes, les mots et les caractères", "grep": "garde les lignes qui contiennent un mot", "sort": "range les lignes",
       "uniq": "enlève les lignes répétées qui se suivent", "cut": "garde certaines colonnes", "find": "cherche des fichiers par leur nom",
       "echo": "affiche un texte", "export": "rend une variable visible des programmes lancés", "env": "les variables d'environnement",
       "chmod": "change les droits d'un fichier", "bash": "lance un script", "python3": "lance un programme Python", "which": "où se trouve une commande"}


def pas(debut, fin, b, etat, fr, morceaux, partie, avant, **plus):
    return {"l": debut, "fin": fin, "vars": {}, "calc": None, "note": None, "boucles": [], "out": "\n".join(b.sortie), "fn": None,
            "fr": fr, "morceaux": morceaux, "partie": partie, "tamis": etat, "nouveau": "\n".join(b.sortie[avant:]), **plus}


def executer(code, config=None, garder=False, leger=False):
    config = config or {}
    r = {"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "terminal": True}
    b = Bac(config)
    try:
        etat = b.etat()
        r["depart"] = etat
        cmds = commandes(code)
        if len(cmds) > 60:
            r["trop"] = True
            cmds = cmds[:60]
        for debut, fin, texte, heredoc in cmds:
            avant = len(b.sortie)
            b.tuyau, b.redir = [], None
            try:
                joues = jouer_ligne(b, texte, [], heredoc=heredoc)
            except Refus as e:
                if e.brut:
                    b.ecrire(e.brut)
                r["erreur"] = {"type": "Terminal", "ligne": debut, "fr": e.fr, "msg": (e.brut.strip().split("\n") or [""])[-1][:200], "brut": e.brut}
                if not leger:
                    r["steps"].append(pas(debut, fin, b, comparer_etats(etat, b.etat()), e.fr, [], "erreur", avant, erreur=True))
                break
            if leger:
                r["steps"].append({"l": debut})
                continue
            nouvel = comparer_etats(etat, b.etat())
            fr, morceaux = expliquer(joues, b, etat, nouvel)
            etat = nouvel
            partie = joues[0][0] if joues and joues[0] else ""
            r["steps"].append(pas(debut, fin, b, etat, fr, morceaux, "fichier" if partie == "__heredoc__" else partie, avant))
        r["sortie"] = "\n".join(b.sortie) + ("\n" if b.sortie else "")
        return r, b
    finally:
        if not garder:
            b.fermer()


# ---------- corriger un exercice ----------
def resume(b, r):
    fichiers, dossiers = {}, set()
    for e in b.etat()["elems"]:
        if e["type"] == "d":
            dossiers.add(e["chemin"])
        else:
            with open(b.abs(e["chemin"]), "rb") as f:
                fichiers[e["chemin"]] = f.read().decode("utf-8", "replace").replace("\r\n", "\n")
    return {"fichiers": fichiers, "dossiers": dossiers, "sortie": "\n".join(l.rstrip() for l in r["sortie"].strip("\n").splitlines()), "cwd": b.cwd,
            "exec": set(b.executables)}


def comparer(m, s, ex):
    v = ex.get("verifier", ("fichiers", "sortie"))
    if "fichiers" in v:
        libres = ex.get("fichiers_libres", [])
        for d in sorted(s["dossiers"] - m["dossiers"]):
            return f"Il manque le dossier ~/{d}."
        for n in sorted(set(s["fichiers"]) | set(m["fichiers"])):
            if any(fnmatch.fnmatchcase(n, x) for x in libres):
                continue
            if n not in m["fichiers"]:
                return f"Il manque le fichier ~/{n}."
            if n not in s["fichiers"]:
                return f"Le fichier ~/{n} n'était pas demandé (ou il devait être déplacé, pas copié)."
            if m["fichiers"][n].strip() != s["fichiers"][n].strip():
                return f"Le fichier ~/{n} n'a pas le contenu attendu (cat {n} montre ce qu'il contient)."
        for d in sorted(m["dossiers"] - s["dossiers"]):
            if not any(fnmatch.fnmatchcase(d, x) for x in libres):
                return f"Le dossier ~/{d} n'était pas demandé."
    if "exec" in v and m["exec"] != s["exec"]:
        manque = sorted(s["exec"] - m["exec"])
        return f"{manque[0]} n'a pas le droit d'être lancé : il manque chmod +x." if manque else "Un fichier a reçu un droit qui n'était pas demandé."
    if "cwd" in v and m["cwd"] != s["cwd"]:
        return f"À la fin, on attend qu'on soit dans ~/{s['cwd']}" if s["cwd"] else "À la fin, on attend qu'on soit dans le dossier personnel (~)."
    if "sortie" in v and m["sortie"] != s["sortie"]:
        lm, ls = m["sortie"].splitlines(), s["sortie"].splitlines()
        if not lm:
            return "Rien ne s'affiche : la consigne demande d'afficher un résultat." if ls else None
        if not ls:
            return "Ici, rien ne devrait s'afficher."
        for i, (x, y) in enumerate(zip(lm, ls)):
            if x != y:
                return f"Ce qui s'affiche n'est pas le résultat attendu : à la ligne {i + 1}, on affiche « {x[:70]} »."
        return (f"Le résultat a {len(lm)} ligne{'s' if len(lm) > 1 else ''}, on en attend {len(ls)}.")
    return None


def corriger(code, ex, config=None):
    config = {**(config or {}), **({k: ex[k] for k in ("arbre", "cwd", "executables") if k in ex})}

    def rep(r, ok, t):
        r["verdict"] = {"ok": ok, "t": t}
        return r
    if not commandes(code):
        return rep({"steps": [], "lignes": {}, "erreur": None, "trop": False, "sortie": "", "terminal": True}, False, "Écrire les commandes, une par ligne.")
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
        m = resume(b, r)
    finally:
        b.fermer()
    r0, b0 = executer(ex["solution"], config, garder=True, leger=True)
    try:
        assert not r0["erreur"], r0["erreur"]
        s = resume(b0, r0)
    finally:
        b0.fermer()
    pb = comparer(m, s, ex)
    if pb:
        for q, t in ex.get("pieges", []):
            rq, bq = executer(q, config, garder=True, leger=True)
            try:
                if not rq["erreur"] and comparer(m, resume(bq, rq), ex) is None:
                    return rep(r, False, t)
            finally:
                bq.fermer()
        return rep(r, False, pb)
    return rep(r, True, ex["bravo"])
