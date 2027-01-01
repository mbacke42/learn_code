"use strict";
const $ = (i) => document.getElementById(i);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => "&#" + c.charCodeAt(0) + ";");
const tit = (s) => esc(s).replace(/ ([?:!])/g, "\u00a0$1");
const NOMS = ["Comprendre", "Deviner", "Compléter", "Réparer", "Écrire"];
let L = null, etapes = [], aRevoir = false, parcoursCache = [];
let filtreModule = "all", filtreStatut = "all", filtreGroupe = null;
/* Parcours : l'étape ouverte de chaque module, et la leçon d'où l'on revient (pour y redescendre) */
const etapeOuverte = {};
let derniereLecon = null, retourParcours = false;
let actifLecteur = null; // { prev, next, stop }

async function api(chemin, corps) {
  let r;
  try {
    r = await fetch("/api/" + chemin, corps ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps) } : {});
  } catch (e) {
    $("panne").textContent = "L'application est arrêtée. La relancer (« bash lancer.sh » sur Mac et Linux, « lancer.bat » sous Windows), puis réessayer.";
    $("panne").hidden = false;
    throw e;
  }
  $("panne").hidden = true;
  const d = await r.json();
  if (!r.ok) {
    $("panne").textContent = typeof d.detail === "string" ? d.detail : "Cette demande a été refusée.";
    $("panne").hidden = false;
    throw new Error("api");
  }
  if (d && (d.terminal || d.tests_py)) d.git = true;   /* terminal et tests : une suite d'étapes expliquées, comme Git (sortie, erreurs, explications) */          /* le terminal : une suite de commandes, comme Git (sortie, erreurs, explications) */
  return d;
}

/* ---------- Thème ---------- */
(function initTheme() {
  try {
    const saved = localStorage.getItem("ap-theme");
    if (saved === "light" || saved === "dark") document.documentElement.dataset.theme = saved;
  } catch (e) { /* sans mémoire */ }
  const btn = $("btn-theme");
  const maj = () => {
    const t = document.documentElement.dataset.theme;
    btn.textContent = t === "dark" ? "☀" : t === "light" ? "☾" : "◐";
    btn.title = t === "dark" ? "Passer en thème clair" : t === "light" ? "Passer en thème automatique" : "Passer en thème sombre";
  };
  btn.onclick = () => {
    const t = document.documentElement.dataset.theme;
    const next = !t ? "dark" : t === "dark" ? "light" : "";
    if (next) document.documentElement.dataset.theme = next;
    else delete document.documentElement.dataset.theme;
    try { localStorage.setItem("ap-theme", next); } catch (e) { /* sans mémoire */ }
    maj();
  };
  maj();
})();

/* ---------- Rendu compact des variables (puces pour scalaires, bloc pour structures) ---------- */
function tableauFocus(trace, s) {
  const S = trace.steps;
  for (let j = S.indexOf(s); j >= 0; j--) {
    const a = S[j], b = j ? S[j - 1] : null;
    const noms = Object.keys(a.vars).filter((n) => a.vars[n].rows && s.vars[n] && (!b || b.fn !== a.fn || JSON.stringify(b.vars[n]) !== JSON.stringify(a.vars[n])));
    if (noms.length) return noms[noms.length - 1];
  }
  return null;
}
function renduVariables(s, p, D, trace, compact) {
  const neuf = (n) => !p || p.fn !== s.fn || JSON.stringify(p.vars[n]) !== JSON.stringify(s.vars[n]);
  let noms = Object.keys(s.vars);
  if (s.scene != null || s.tamis || s.image != null) noms = [...noms.filter(neuf), ...noms.filter((n) => !neuf(n))];
  if (trace.tests_py && s.tamis && s.tamis.t === "tests") {  /* Tests : le bilan */
    const b = s.tamis.bilan;
    return `<div class="vars-chips"><div class="var-chip"><span class="vn">réussis</span><span class="vv">${b.ok}</span></div><div class="var-chip ${b.ko ? "neuf" : ""}"><span class="vn">échoués</span><span class="vv">${b.ko}</span></div></div>`;
  }
  if (trace.terminal && s.tamis && s.tamis.t === "terminal") {  /* Terminal : où tu es, et tes variables */
    const x = s.tamis, nf = x.elems.filter((e) => e.type === "f").length, nd = x.elems.filter((e) => e.type === "d").length;
    const puces = [`<div class="var-chip"><span class="vn">dossier actuel</span><span class="vv">${esc(x.cwd ? "~/" + x.cwd : "~")}</span></div>`,
      `<div class="var-chip"><span class="vn">contenu</span><span class="vv">${nd} dossier${nd > 1 ? "s" : ""}, ${nf} fichier${nf > 1 ? "s" : ""}</span></div>`,
      ...Object.entries(x.vars || {}).map(([k, v]) => `<div class="var-chip ${p && p.tamis && p.tamis.vars && p.tamis.vars[k] === v ? "" : "neuf"}"><span class="vn">$${esc(k)}</span><span class="vv">${esc(v)}</span></div>`)];
    return `<div class="vars-chips">${puces.join("")}</div>`;
  }
  if (trace.git && s.tamis && s.tamis.t === "git") {            /* Git : chaque fichier et son état */
    const x = s.tamis, ET = { non_suivi: "non suivi", modifie: "modifié", propre: "enregistré", supprime: "supprimé", ignore: "ignoré", conflit: "en conflit", hors: "hors dépôt" };
    const att = new Set(x.attente.map((d) => d.nom));
    const liste = x.dossier.map((d) => `<div class="var-chip ${d.neuf ? "neuf" : ""}"><span class="vn">${esc(d.nom)}</span><span class="vv">${esc(ET[d.etat] || d.etat)}${att.has(d.nom) ? " · prêt" : ""}</span></div>`);
    if (x.commits.length) liste.push(`<div class="var-chip"><span class="vn">commits</span><span class="vv">${x.commits.length}</span></div>`);
    return liste.length ? `<div class="vars-chips">${liste.join("")}</div>` : '<p class="soft petit">Le dossier est vide pour l\'instant.</p>';
  }
  if (trace.docker && s.tamis && s.tamis.t === "docker") {      /* Docker : ce qui existe sur la machine à cette étape */
    const x = s.tamis, puce = (n, v, neuf) => `<div class="var-chip ${neuf ? "neuf" : ""}"><span class="vn">${esc(n)}</span><span class="vv">${esc(v)}</span></div>`;
    const etat = (c) => (c.etat === "running" ? "en marche" : c.etat === "created" ? "créé" : `arrêté (${c.code})`);
    const liste = [...x.conteneurs.map((c) => puce(c.nom, etat(c), c.neuf || c.change)), ...x.images.map((i) => puce(i.nom, "image " + i.taille, i.neuf)), ...x.volumes.map((v) => puce(v.nom, "volume", v.neuf))];
    return liste.length ? `<div class="vars-chips">${liste.join("")}</div>` : '<p class="soft petit">Rien sur la machine pour l\'instant.</p>';
  }
  if (!noms.length) return trace.sql ? "" : '<p class="soft petit">Aucune variable pour l\'instant.</p>';

  const chips = [];
  const wides = [];
  const focus = compact ? null : tableauFocus(trace, s);
  noms.forEach((nom) => {
    const v = s.vars[nom], estNeuf = neuf(nom);
    const cl = estNeuf ? "neuf" : "";
    if (v.items) {
      const b = s.boucles.find((x) => x[0] === nom);
      const et = D && D.liste === nom ? D.etiquettes : null;
      wides.push(`<div class="var-wide ${cl}"><div class="name">${esc(nom)} <span class="soft">${esc(v.t)}</span></div><div class="cells">${v.items.map((x, i) => `<div class="cell ${x[0] === "{" ? "grand " : ""}${b && b[1] === i ? "on" : ""}"><b>${esc(x)}</b>${et ? esc(et[i]) : i}</div>`).join("") || '<span class="soft">vide</span>'}</div></div>`);
    } else if (v.rows) {
      const taille = `${v.n} lignes` + (v.t === "tableau" ? ` × ${v.m} col.` : "");
      if ((!estNeuf && nom !== focus) || (s.tamis && s.tamis.t === "jointure" && s.tamis.res.nom === nom) || (s.tamis && s.tamis.t === "change" && s.tamis.nom === nom && trace.lignes[s.l] && v.n === s.tamis.n)) {
        chips.push(`<div class="var-chip ${cl}"><span class="vn">${esc(nom)}</span><span class="vv" title="${taille}">${v.n}×${v.m}</span></div>`);
      } else {
        wides.push(`<div class="var-wide ${cl}"><div class="name">${esc(nom)} <span class="soft">${v.t}, ${taille}</span></div><div class="tab"><table><thead><tr><th></th>${v.cols.map((c, i) => `<th>${esc(c)}${v.types ? `<small>${v.types[i]}</small>` : ""}</th>`).join("")}</tr></thead><tbody>${v.rows.map((r, i) => `<tr><th>${esc(v.idx[i])}</th>${r.map((x) => `<td${x === "NaN" ? ' class="trou"' : ""}>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${v.n > v.rows.length ? `<p class="soft petit">et ${v.n - v.rows.length} autre${v.n - v.rows.length > 1 ? "s lignes" : " ligne"}</p>` : ""}</div>`);
      }
    } else if (v.etat) {
      wides.push(`<div class="var-wide ${cl}"><div class="name">${esc(nom)} = <em>${esc(v.v)}</em></div><p class="soft petit">${esc(v.etat)}</p></div>`);
    } else if (v.paires) {
      wides.push(`<div class="var-wide ${cl}"><div class="name">${esc(nom)} <span class="soft">dictionnaire</span></div><div class="cells">${v.paires.map((q) => `<div class="cell"><b>${esc(q[1])}</b>${esc(q[0])}</div>`).join("") || '<span class="soft">vide</span>'}</div></div>`);
    } else {
      const liste = D && s.vars[D.liste] && s.vars[D.liste].items.map(Number);
      let bar = "";
      if (liste && nom === D.total) {
        const tout = liste.reduce((a, x) => a + x, 0);
        let somme = 0, morceaux = "";
        const faits = Number(v.v), b2 = s.boucles[0];
        const n = b2 ? b2[1] + (s.l === D.ligneAjout ? 1 : 0) : faits ? liste.length : 0;
        liste.slice(0, n).forEach((x, i) => { somme += x; if (x) morceaux += `<span class="${s.l === D.ligneAjout && i === n - 1 ? "new" : ""}" style="width:${(x / tout) * 100}%">${x}</span>`; });
        if (somme === faits) bar = `<div class="bar">${morceaux}</div>`;
      }
      if (liste && nom === D.moyenne) bar = `<div class="bar">${liste.map(() => `<span class="new" style="width:${100 / liste.length}%">${esc(v.v)}</span>`).join("")}</div>`;
      if (bar) {
        wides.push(`<div class="var-wide ${cl}"><div class="name">${esc(nom)} = <em>${esc(v.v)}</em> <span class="soft">${esc(v.t)}</span></div>${bar}</div>`);
      } else {
        chips.push(`<div class="var-chip ${cl}" title="${esc(nom)} = ${esc(v.v)} (${esc(v.t)})"><span class="vn">${esc(nom)}</span><span class="vv">${esc(v.v)}</span></div>`);
      }
    }
  });
  return `<div class="vars-chips">${chips.join("")}${wides.join("")}</div>`;
}

/* ---------- Le dessin de l'étape ; les variables vont dans « Mémoire » quand il y a un vrai dessin ---------- */
/* Les fonctions : chaque appel ouvre sa propre boîte. On voit les arguments arriver, les variables locales vivre,
   la valeur renvoyée ressortir, puis la boîte disparaître. Une liste partagée est reliée à son nom dehors. */
function texteVar(v) {
  const t = texteVar0(v);
  return t.length > 70 ? t.slice(0, 69) + "…" : t;
}
function texteVar0(v) {
  if (!v) return "";
  if (v.items) return (v.t === "tuple" ? "(" : "[") + v.items.slice(0, 8).join(", ") + (v.items.length > 8 ? ", …" : "") + (v.t === "tuple" ? ")" : "]");
  if (v.paires) return "{" + v.paires.slice(0, 4).map(([a, b]) => `${a}: ${b}`).join(", ") + (v.paires.length > 4 ? ", …" : "") + "}";
  if (v.rows) return `tableau ${v.n} × ${v.m}`;
  return v.v != null ? String(v.v) : v.t;
}
function htmlPile(s, p) {
  const pile = s.pile || [], prev = (p && p.pile) || [];
  const partages = {};                 /* id d'une liste → les noms qui la désignent, dans chaque boîte */
  pile.forEach((f, i) => Object.entries(f.ids || {}).forEach(([n, id]) => (partages[id] = partages[id] || []).push([i, n])));
  const cartes = pile.map((f, i) => {
    const av = prev[i] && prev[i].fn === f.fn ? prev[i].vars : null, interne = i === pile.length - 1 && i > 0;
    const chips = Object.entries(f.vars || {}).map(([n, v]) => {
      const recu = f.args.includes(n), change = av && JSON.stringify(av[n]) !== JSON.stringify(v);
      const autres = (partages[(f.ids || {})[n]] || []).filter(([j]) => j !== i);
      return `<span class="pl-var ${change || (s.entree && interne) ? "neuf" : ""}">${recu ? '<b class="pl-recu">reçu</b>' : ""}<code>${esc(n)}</code> = <span class="mono">${esc(texteVar(v))}</span>${autres.length ? `<b class="pl-meme">même objet que « ${esc(autres[0][1])} » ${autres[0][0] < i ? "dehors" : "dedans"}</b>` : ""}</span>`;
    }).join("") || '<span class="soft petit">aucune variable pour l\'instant</span>';
    const appel = i > 0 ? `<div class="pl-fleche">↓ appelle <code>${esc(f.fn)}(${f.args.map((a) => esc(a)).join(", ")})</code>${s.entree && interne ? " : les arguments arrivent dans sa boîte" : ""}</div>` : "";
    const retour = interne && s.retour != null ? `<div class="pl-retour">↩ <b>return</b> : la fonction renvoie <code>${esc(s.retour)}</code> à la ligne qui l'a appelée</div>` : "";
    return `${appel}<div class="pl-boite ${i ? "fonc" : ""} ${interne ? "active" : ""}">
      <div class="pl-tete">${i ? `Fonction <code>${esc(f.fn)}</code> · sa propre boîte` : "Le programme"}</div><div class="pl-vars">${chips}</div>${retour}</div>`;
  }).join("");
  let fantome = "";
  if (prev.length > pile.length && prev.length > 1) {
    const f = prev[prev.length - 1], r = p.retour != null ? p.retour : "None";
    fantome = `<div class="pl-fini">La fonction <code>${esc(f.fn)}</code> a fini : sa boîte et ses variables (${Object.keys(f.vars || {}).map(esc).join(", ") || "aucune"}) ont disparu.
      Il reste ce qu'elle a renvoyé : <code>${esc(r)}</code>${p.retour == null ? " (pas de return, donc None)" : ""}.</div>`;
  }
  return `<div class="pl">${cartes}${fantome}</div>`;
}

function peindreScene(stageEl, trace, s, p, D, lignes, filmRef, memEl) {
  const aDessin = !!(D && (D.neurone || D.logique || D.descente || D.reseau)) || s.scene != null || s.image != null || !!s.tamis;
  const vars = renduVariables(s, p, D, trace, aDessin);
  const appels = !aDessin && s.pile && trace.steps.some((x) => x.pile && x.pile.length > 1);
  if (appels) {      /* le code a des fonctions : on dessine les boîtes des appels, et la mémoire garde les cartes habituelles */
    stageEl.innerHTML = (s.calc ? `<div class="calc">${esc(s.calc)}</div>` : "") + htmlPile(s, p);
    if (memEl) memEl.innerHTML = vars;
    return { aDessin: true, formule: "" };
  }
  stageEl.innerHTML = (s.fn ? `<p class="soft petit">Dans la fonction <code>${esc(s.fn)}</code></p>` : "")
    + (D && D.neurone ? '<div class="neu"></div>' : "")
    + (D && D.logique ? '<div class="logique"></div>' : "")
    + (D && D.descente ? '<div class="logique descente"></div>' : "")
    + (D && D.reseau ? '<div class="reseau"></div>' : "")
    + (s.scene != null ? '<div class="scene"></div>' : "")
    + (s.image != null ? `<img class="graphe" alt="Le graphique à cette étape" src="data:image/png;base64,${trace.images[s.image]}">` : "")
    + (s.tamis ? `<div class="scene">${htmlTamis(s.tamis)}</div>` : "")
    + (aDessin ? "" : (s.calc ? `<div class="calc">${esc(s.calc)}</div>` : "") + vars);
  if (memEl) memEl.innerHTML = aDessin ? vars : "";
  let formule = "";
  if (s.tamis && s.tamis.genre === "fenetre") glisser(stageEl.querySelector(".scene"), s.tamis);
  if (s.tamis && s.tamis.t === "docker") animerDocker(stageEl, s.tamis, filmRef);
  if (s.tamis && s.tamis.t === "api") animerApi(stageEl, s.tamis, filmRef);
  if (D && D.logique) formule = dessinLogique(stageEl.querySelector(".logique"), D.logique, s, trace.steps.slice(0, trace.steps.indexOf(s) + 1));
  if (D && D.descente) dessinDescente(stageEl.querySelector(".descente"), D.descente, s, trace.steps.slice(0, trace.steps.indexOf(s) + 1));
  if (D && D.reseau) dessinReseau(stageEl.querySelector(".reseau"), D.reseau, s, trace.steps.slice(0, trace.steps.indexOf(s) + 1));
  if (D && D.neurone) formule = dessinNeurone(stageEl.querySelector(".neu"), D.neurone, trace.steps, trace.steps.indexOf(s));
  if (s.scene != null) {
    const sc = trace.scenes[s.scene], av = p && p.scene != null ? trace.scenes[p.scene] : null, el2 = stageEl.querySelector(".scene");
    const garder = (f) => { cancelAnimationFrame(filmRef.id); filmRef.id = f; };
    if (sc.type === "roc") sceneRoc(el2, sc, seuilDuCode(lignes));
    else if (sc.type === "arbre") sceneArbre(el2, sc);
    else if (sc.type === "keras") sceneKeras(el2, sc);
    else if (sc.type === "melange") sceneMelange(el2, sc, trace.steps.slice(0, trace.steps.indexOf(s) + 1), lignes);
    else if (sc.type === "anormal") sceneAnormal(el2, sc, garder);
    else if (sc.type === "carte") sceneCarte(el2, sc, !(av && av.type === "carte" && av.modele === sc.modele) && !matchMedia("(prefers-reduced-motion:reduce)").matches, garder);
    else if (sc.type === "groupes") {
      const bouge = sc.etapes && !(av && av.etapes && av.modele === sc.modele) && !matchMedia("(prefers-reduced-motion:reduce)").matches;
      sceneGroupes(el2, sc, bouge, garder);
    } else {
      const nouveau = (sc.droite && !(av && av.droite)) || (sc.zone && !(av && av.zone && av.modele === sc.modele));
      const bouge = nouveau && !matchMedia("(prefers-reduced-motion:reduce)").matches;
      if (sc.etapes && sc.etapes.length > 1) rejouer(el2, sc, bouge, garder);
      else if (bouge) {
        const t0 = performance.now();
        const pas = (t) => { const u = Math.min(1, Math.max(0, (t - t0) / 1400)); scene(el2, sc, 1 - (1 - u) ** 3); if (u < 1) filmRef.id = requestAnimationFrame(pas); };
        scene(el2, sc, 0); filmRef.id = requestAnimationFrame(pas);
      } else scene(el2, sc, 1);
    }
  }
  const mc = matriceConfusion(s, lignes) + partsValidation(s, lignes) + (s.scene != null ? erreursUneParUne(trace.scenes[s.scene], lignes) : "");
  if (mc) stageEl.insertAdjacentHTML("beforeend", mc);
  const large = stageEl.querySelector(".tab.change");
  if (large && s.tamis && s.tamis.neuves && s.tamis.neuves.some(Boolean)) large.scrollLeft = large.scrollWidth;
  return { aDessin, formule };
}

/* Sortie écran : un tableau (colonnes alignées par des espaces) ne se replie pas, il défile */
function ecrireSortie(pre, texte, nouveau) {
  /* commandes (Git, Docker) : ce qu'a écrit la commande en cours ressort, l'ancien est grisé, et on fait défiler jusqu'à lui */
  const n = nouveau ? nouveau.replace(/\n$/, "") : "";
  if (n && texte.endsWith(n) && texte.length > n.length) {
    pre.innerHTML = `<span class="ancien">${esc(texte.slice(0, texte.length - n.length))}</span><span class="recent">${esc(n)}</span>`;
    requestAnimationFrame(() => { const r = pre.querySelector(".recent"); if (r) pre.scrollTop = Math.max(0, r.offsetTop - pre.offsetTop - 4); });
  } else {
    pre.textContent = texte;
    if (nouveau !== undefined) pre.scrollTop = 0;
  }
  pre.classList.toggle("tableau", texte.split("\n").filter((x) => /\S {2,}\S/.test(x)).length >= 2);
}

/* Portes logiques et perceptron : les 4 entrées possibles, la droite de chaque neurone,
   la zone où il répond 1, et les points mal classés entourés. */
const PORTES = { "0001": "ET", "0111": "OU", "1110": "NON ET", "1000": "NI", "0110": "XOR", "1001": "XNOR", "0000": "toujours 0", "1111": "toujours 1" };
function lireNombre(v) { if (!v) return null; const x = parseFloat(String(v.v ?? "").replace(",", ".")); return Number.isFinite(x) ? x : null; }
function lirePoids(s, n) {
  if (Array.isArray(n.w)) { const w = n.w.map((k) => lireNombre(s.vars[k])); return w.every((x) => x !== null) ? w : null; }
  const v = s.vars[n.var];
  if (!v || !v.items || v.items.length !== 3) return null;
  const w = v.items.map((x) => parseFloat(x));
  return w.every(Number.isFinite) ? w : null;
}
/* Descente de gradient : la courbe du coût, et chaque pas de w posé dessus.
   cfg : { w: "w", centre: 3 } pour un coût (w − centre)². */
function dessinDescente(el, cfg, s, avant) {
  const c = cfg.centre ?? 0, nomW = cfg.w || "w", cout = (w) => (w - c) ** 2;
  const lo = c - 5, hi = c + 5, top = 25;
  const W = 340, H = 210, m = 30;
  const X = (v) => m + ((v - lo) / (hi - lo)) * (W - 2 * m), Y = (v) => H - m - (Math.min(v, top) / top) * (H - 2 * m);
  /* les valeurs successives de w, dans l'ordre où le code les a données */
  const ws = [];
  avant.forEach((st) => { if (st.fn) return; const v = lireNombre(st.vars[nomW]); if (v !== undefined && v !== null && !isNaN(v) && (!ws.length || ws[ws.length - 1] !== v)) ws.push(v); });
  let h = "", d = "";
  for (let i = 0; i <= 80; i++) { const v = lo + (i / 80) * (hi - lo); d += `${i ? "L" : "M"}${X(v).toFixed(1)},${Y(cout(v)).toFixed(1)}`; }
  h += `<line x1="${m}" y1="${H - m}" x2="${W - m}" y2="${H - m}" stroke="var(--line)"/>`;
  h += `<path d="${d}" fill="none" stroke="var(--soft)" stroke-width="2"/>`;
  [lo, c, hi].forEach((v) => { h += `<text x="${X(v)}" y="${H - m + 17}" text-anchor="middle" font-size="13">${+v.toFixed(2)}</text>`; });
  h += `<text x="${W - 4}" y="${H - 6}" text-anchor="end" font-size="13">w</text><text x="4" y="16" font-size="13">coût</text>`;
  h += `<line x1="${X(c)}" y1="${H - m}" x2="${X(c)}" y2="${Y(0) - 6}" stroke="var(--ok)" stroke-dasharray="3 3"/>`;
  const dedans = (v) => v >= lo && v <= hi && cout(v) <= top;
  const pas = ws.slice(-14);
  for (let i = 1; i < pas.length; i++) {
    const a = pas[i - 1], b = pas[i];
    if (dedans(a) && dedans(b)) h += `<line x1="${X(a)}" y1="${Y(cout(a))}" x2="${X(b)}" y2="${Y(cout(b))}" stroke="var(--hot)" stroke-width="1.6" opacity="${0.35 + 0.65 * i / pas.length}"/>`;
  }
  pas.forEach((v, i) => {
    if (!dedans(v)) return;
    const dernier = i === pas.length - 1;
    h += `<circle cx="${X(v)}" cy="${Y(cout(v))}" r="${dernier ? 7 : 4}" fill="${dernier ? "var(--hot)" : "var(--card)"}" stroke="var(--hot)" stroke-width="2"/>`;
  });
  const w = ws.length ? ws[ws.length - 1] : null;
  let info = "";
  if (w === null) info = "Pas encore de w : la descente n'a pas commencé.";
  else {
    const pente = 2 * (w - c);
    if (dedans(w)) {
      const dx = 0.9, y0 = cout(w);
      h += `<line x1="${X(w - dx)}" y1="${Y(y0 - pente * dx)}" x2="${X(w + dx)}" y2="${Y(y0 + pente * dx)}" stroke="var(--ink)" stroke-width="1.8"/>`;
    } else h += `<text x="${w > c ? W - m : m}" y="${top}" text-anchor="${w > c ? "end" : "start"}" font-size="13" fill="var(--warn)">w = ${+w.toFixed(2)} : hors du dessin ${w > c ? "→" : "←"}</text>`;
    const ecarts = ws.slice(-3).map((v) => Math.abs(v - c));
    const etat = Math.abs(w - c) < 1e-6 ? `<b style="color:var(--ok)">w est au minimum.</b>`
      : ecarts.length > 2 && ecarts[2] > ecarts[1] + 1e-9 && ecarts[1] > ecarts[0] + 1e-9 ? `<b style="color:var(--warn)">Les pas s'éloignent du minimum : ça diverge.</b>`
      : ecarts.length > 2 && Math.abs(ecarts[2] - ecarts[0]) < 1e-9 && ecarts[2] > 1e-6 ? `<b style="color:var(--warn)">w rebondit d'un côté à l'autre, sans jamais arriver.</b>`
      : `w se rapproche du minimum (w = ${c}).`;
    info = `${etat}<br><span class="mono">en ce point : w = ${+w.toFixed(4)} · coût = ${+cout(w).toFixed(4)} · pente = ${+pente.toFixed(4)}</span>`;
  }
  el.innerHTML = `<div class="logique-grille"><svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="La courbe du coût et les pas de la descente">${h}</svg>`
    + `<div class="logique-info"><p>${info}</p><p class="soft petit">● plein : w maintenant · ○ : les pas d'avant. Le trait droit est la pente : on descend du côté où elle baisse.</p></div></div>`;
}

/* Petit réseau : les neurones, leurs valeurs, les poids sur les liens, et les deltas qui remontent.
   cfg : { couches: [[noms…], …], aretes: [[de, vers, poids], …], biais: {neurone: var}, deltas: {neurone: var} } */
function dessinReseau(el, cfg, s, avant) {
  const base = s.fn ? [...avant].reverse().find((x) => !x.fn) || s : s, v = (n) => lireNombre(base.vars[n]);
  const premier = (n) => { for (const st of avant) { if (st.fn) continue; const x = lireNombre(st.vars[n]); if (x !== undefined && x !== null) return x; } return undefined; };
  const W = 540, H = 240, couches = cfg.couches, pos = {};
  couches.forEach((c, i) => c.forEach((n, j) => { pos[n] = [70 + i * ((W - 140) / (couches.length - 1)), H / 2 + (j - (c.length - 1) / 2) * 120]; }));
  const f = (x) => (x === undefined || x === null ? "?" : +x.toFixed(4));
  let h = "";
  const deltas = cfg.deltas || {}, enRetour = Object.values(deltas).some((n) => v(n) !== undefined);
  (cfg.aretes || []).forEach(([a, b, p]) => {
    const [x1, y1] = pos[a], [x2, y2] = pos[b], val = v(p), ini = premier(p), change = val !== undefined && ini !== undefined && Math.abs(val - ini) > 1e-12;
    h += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${change ? "var(--hot)" : "var(--line)"}" stroke-width="${change ? 2.4 : 1.6}"/>`;
    const t = couches[couches.length - 1].includes(b) ? 0.56 : 0.62, lx = x1 + t * (x2 - x1), ly = y1 + t * (y2 - y1);
    h += `<text x="${lx}" y="${ly - 6}" text-anchor="middle" font-size="12" class="mono" fill="${change ? "var(--hot)" : "var(--soft)"}">${esc(p)} ${val === undefined ? "" : "= " + f(val)}</text>`;
  });
  couches.forEach((c) => c.forEach((n) => {
    const [x, y] = pos[n], val = v(n), d = deltas[n] ? v(deltas[n]) : undefined;
    h += `<circle cx="${x}" cy="${y}" r="30" fill="var(--card)" stroke="${d !== undefined ? "var(--warn)" : "var(--ink)"}" stroke-width="2"/>`;
    h += `<text x="${x}" y="${y - 4}" text-anchor="middle" font-size="13" font-weight="600">${esc(n)}</text><text x="${x}" y="${y + 13}" text-anchor="middle" font-size="12" class="mono">${val === undefined ? "?" : f(val)}</text>`;
    if (d !== undefined) h += `<text x="${x}" y="${y + 48}" text-anchor="middle" font-size="12" class="mono" fill="var(--warn)">δ = ${f(d)}</text>`;
  }));
  const fini = couches[couches.length - 1].every((n) => v(n) !== undefined);
  const etat = enRetour ? "<b style=\"color:var(--warn)\">Rétropropagation :</b> l'erreur remonte de la sortie vers l'entrée (δ en orange). Les poids déjà corrigés passent en rose."
    : fini ? "<b>Propagation finie :</b> le réseau a donné sa réponse. Reste à mesurer l'erreur et à la faire remonter."
    : "<b>Propagation :</b> les valeurs avancent de gauche à droite.";
  const biais = [...new Set(Object.values(cfg.biais || {}))].map((b) => { const x = v(b), x0 = premier(b), ch = x !== undefined && x0 !== undefined && Math.abs(x - x0) > 1e-12; return `<span class="mono"${ch ? ' style="color:var(--hot)"' : ""}>${esc(b)} = ${f(x)}</span>`; }).join(" · ");
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Le réseau, ses poids et ses deltas">${h}</svg><p class="soft petit reseau-etat">${etat}${biais ? `<br>Biais : ${biais}` : ""}</p>`;
}

/* Keras : l'architecture (une colonne par couche) et le bilan de l'entraînement.
   La courbe d'apprentissage (loss et val_loss) est dessinée en bas, dans « Courbe ». */
function sceneKeras(el, sc) {
  const C = sc.couches || [], denses = C.filter((c) => c.unites);
  const forme = (f) => (f && f.length ? f.join(" × ") : "");
  const cols = [sc.entrees ? { n: sc.entrees, titre: "Entrées", sous: `${sc.entrees} valeurs` } : { n: null, titre: "Image", sous: "", forme: forme(sc.forme), special: true }]
    .concat(C.map((c) => c.unites ? { n: c.unites, titre: `${c.nom} ${c.unites}`, sous: c.activation || "", params: c.params }
      : c.filtres ? { n: null, titre: `${c.nom}`, sous: `${c.filtres} filtres ${(c.noyau || []).join("×")}${c.activation && c.activation !== "linear" ? " · " + c.activation : ""}`, forme: forme(c.forme), params: c.params, special: true }
      : { n: null, titre: c.nom, sous: c.taux != null ? `taux ${c.taux}` : c.pool ? `max de ${c.pool.join("×")}` : "", forme: forme(c.forme), params: c.params, special: true }));
  const W = Math.max(360, 135 * cols.length), H = 230, top = 34, bas = H - 46, maxN = 8;
  let h = "";
  const posX = (i) => 55 + i * ((W - 110) / Math.max(1, cols.length - 1));
  const points = cols.map((c, i) => {
    if (!c.n) return null;
    const k = Math.min(c.n, maxN), pas = Math.min(20, (bas - top) / Math.max(1, k));
    const y0 = (top + bas) / 2 - ((k - 1) * pas) / 2;
    return Array.from({ length: k }, (_, j) => [posX(i), y0 + j * pas]);
  });
  /* les liens entre deux couches qui ont des neurones */
  for (let i = 1; i < cols.length; i++) {
    let a = i - 1; while (a >= 0 && !points[a]) a--;
    if (a < 0 || !points[i]) continue;
    points[a].forEach((p) => points[i].forEach((q) => { h += `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}" stroke="var(--line)" stroke-width=".6"/>`; }));
  }
  cols.forEach((c, i) => {
    const x = posX(i);
    if (points[i]) points[i].forEach(([px, py]) => { h += `<circle cx="${px}" cy="${py}" r="6" fill="${i === 0 ? "var(--card)" : "var(--hot)"}" stroke="${i === 0 ? "var(--soft)" : "var(--hot)"}" stroke-width="1.5"/>`; });
    else {
      h += `<rect x="${x - 16}" y="${top}" width="32" height="${bas - top}" rx="6" fill="none" stroke="var(--soft)" stroke-dasharray="4 3"/>`;
      if (c.forme) h += `<text x="${x}" y="${(top + bas) / 2 + 4}" text-anchor="middle" font-size="11" class="mono" fill="var(--soft)" transform="rotate(-90 ${x} ${(top + bas) / 2})">${esc(c.forme)}</text>`;
    }
    if (c.n > maxN) h += `<text x="${x}" y="${bas + 4}" text-anchor="middle" font-size="11" fill="var(--soft)">… ${c.n} en tout</text>`;
    h += `<text x="${x}" y="16" text-anchor="middle" font-size="13" font-weight="600">${esc(c.titre)}</text>`;
    h += `<text x="${x}" y="${H - 24}" text-anchor="middle" font-size="12" class="mono" fill="var(--soft)">${esc(c.sous || "")}</text>`;
    if (c.params && i > 0) h += `<text x="${x}" y="${H - 8}" text-anchor="middle" font-size="11" fill="var(--soft)">${c.params} poids</text>`;
  });
  const total = C.reduce((s, c) => s + (c.params || 0), 0);
  const H2 = sc.hist || {}, dernier = (k) => (H2[k] && H2[k].length ? H2[k][H2[k].length - 1] : null);
  const pct = (v) => (v == null ? "?" : `${Math.round(v * 1000) / 10} %`), nb = (v) => (v == null ? "?" : +v.toFixed(4));
  const lignes = [];
  if (sc.perte) lignes.push(`Perte : <code>${esc(sc.perte)}</code> · ${total} poids à apprendre`);
  if (sc.hist) {
    const n = (sc.epochs || []).slice(-1)[0];
    lignes.push(`Après ${n} epoch${n > 1 ? "s" : ""} : loss ${nb(dernier("loss"))}${dernier("val_loss") != null ? ` · val_loss ${nb(dernier("val_loss"))}` : ""}`);
    if (dernier("accuracy") != null) lignes.push(`accuracy ${pct(dernier("accuracy"))}${dernier("val_accuracy") != null ? ` · val_accuracy ${pct(dernier("val_accuracy"))}` : ""}`);
  } else lignes.push(denses.length ? "Pas encore entraîné : les poids sont tirés au hasard." : "");
  if (sc.test) lignes.push(`<b>Sur le test :</b> perte ${nb(sc.test[0])}${sc.test.length > 1 ? ` · ${sc.hist && sc.hist.accuracy ? "accuracy " + pct(sc.test[1]) : nb(sc.test[1])}` : ""}`);
  if (sc.meilleure && sc.hist && (sc.epochs || []).length > 1) lignes.push(`Meilleure epoch pour val_loss : ${sc.meilleure.epoch} (val_loss ${nb(sc.meilleure.val_loss)})`);
  if (sc.tous && sc.tous.length > 1) {
    /* plusieurs entraînements dans le même code : on compare leurs courbes de perte */
    const archi = cols.map((c) => c.titre + (c.sous && c.n ? " " + c.sous : "")).join(" → ");
    el.innerHTML = comparerPertes(sc.tous) + `<div class="keras-bilan soft petit"><div>Dernier réseau : ${esc(archi)}</div>${lignes.slice(1).filter(Boolean).map((l) => `<div>${l}</div>`).join("")}</div>`;
    return;
  }
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="L'architecture du réseau Keras">${h}</svg>`
    + `<div class="keras-bilan soft petit">${lignes.filter(Boolean).map((l) => `<div>${l}</div>`).join("")}</div>`;
}

/* Les courbes de perte de plusieurs entraînements, sur le même graphique. */
function comparerPertes(tous) {
  const W = 560, H = 210, g = 46, d = 12, hm = 12, bm = 26;
  const couleurs = ["var(--hot)", "var(--g1)", "var(--ink)", "var(--warn)", "var(--ok)", "var(--soft)", "var(--hot)", "var(--g1)"];
  const toutes = tous.flatMap((e) => e.loss.concat(e.val_loss || [])).filter((v) => isFinite(v));
  const n = Math.max(...tous.map((e) => e.loss.length));
  /* une perte qui explose écraserait les autres courbes : on coupe le haut à 3 fois la médiane des pertes de départ */
  const departs = tous.map((e) => e.loss[0]).filter(isFinite).sort((a, b) => a - b);
  const haut = Math.min(Math.max(...toutes), 3 * departs[Math.floor(departs.length / 2)] || Infinity), bas = Math.min(...toutes, haut);
  const X = (i) => g + (n > 1 ? (i / (n - 1)) * (W - g - d) : 0), Y = (v) => hm + (1 - (Math.min(v, haut) - bas) / ((haut - bas) || 1)) * (H - hm - bm);
  let h = `<line x1="${g}" y1="${H - bm}" x2="${W - d}" y2="${H - bm}" stroke="var(--line)"/><line x1="${g}" y1="${hm}" x2="${g}" y2="${H - bm}" stroke="var(--line)"/>`;
  h += `<text x="${g - 6}" y="${hm + 4}" text-anchor="end" font-size="11" fill="var(--soft)">${+haut.toFixed(2)}</text><text x="${g - 6}" y="${H - bm}" text-anchor="end" font-size="11" fill="var(--soft)">${+bas.toFixed(2)}</text>`;
  h += `<text x="${g}" y="${H - 8}" font-size="11" fill="var(--soft)">epoch 1</text><text x="${W - d}" y="${H - 8}" text-anchor="end" font-size="11" fill="var(--soft)">epoch ${n}</text>`;
  tous.forEach((e, k) => {
    const c = couleurs[k % couleurs.length], tiret = k >= 6 ? ' stroke-dasharray="5 3"' : "";
    const chemin = (L) => L.map((v, i) => `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(isFinite(v) ? v : haut).toFixed(1)}`).join("");
    h += `<path d="${chemin(e.loss)}" fill="none" stroke="${c}" stroke-width="2"${tiret}/>`;
    if (e.val_loss) h += `<path d="${chemin(e.val_loss)}" fill="none" stroke="${c}" stroke-width="1.4" stroke-dasharray="2 3" opacity=".9"/>`;
  });
  const avecVal = tous.some((e) => e.val_loss);
  const legende = tous.map((e, k) => {
    const fin = e.loss[e.loss.length - 1];
    return `<span><i class="lg-trait" style="background:${couleurs[k % couleurs.length]}"></i>${esc(e.nom)} : <b>${isFinite(fin) ? +fin.toFixed(3) : "explose"}</b>${e.val_loss ? ` <span class="soft">(val ${+e.val_loss[e.val_loss.length - 1].toFixed(3)})</span>` : ""}</span>`;
  }).join("");
  return `<p class="soft petit" style="margin:0 0 4px">${avecVal ? "Perte de chaque réseau, epoch après epoch : trait plein pour loss, pointillés pour val_loss" : "Perte d'entraînement de chaque réseau, epoch après epoch"}</p><svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Les courbes de perte des réseaux entraînés">${h}</svg><div class="logique-legende keras-legende petit">${legende}</div>`;
}

function dessinLogique(el, cfg, s, avant) {
  /* dans une fonction, on ne voit que ses variables : les poids viennent de la dernière étape hors fonction */
  const base = s.fn ? [...(avant || [])].reverse().find((x) => !x.fn) || s : s;
  let pts = cfg.points || [[0, 0], [0, 1], [1, 0], [1, 1]];
  const vr = cfg.vrais && base.vars[cfg.vrais];
  if (vr && vr.items && vr.items.length === pts.length) pts = pts.map((p, i) => [p[0], p[1], +vr.items[i]]);
  const neurones = (cfg.neurones || []).map((n) => ({ nom: n.nom, w: lirePoids(base, n) })).filter((n) => n.w);
  const f = (w, x1, x2) => w[0] * x1 + w[1] * x2 + w[2];
  const repond = (x1, x2) => (neurones.length ? (neurones.every((n) => f(n.w, x1, x2) > 0) ? 1 : 0) : null);
  const W = 220, H = W, m = 28, lo = -0.5, hi = 1.5;
  const X = (v) => m + ((v - lo) / (hi - lo)) * (W - 2 * m), Y = (v) => H - m - ((v - lo) / (hi - lo)) * (H - 2 * m);
  /* zone où la sortie vaut 1 : le carré, coupé par chaque demi-plan */
  let poly = [[lo, lo], [hi, lo], [hi, hi], [lo, hi]];
  neurones.forEach((n) => {
    const out = [];
    poly.forEach((p, i) => {
      const q = poly[(i + 1) % poly.length], fp = f(n.w, p[0], p[1]), fq = f(n.w, q[0], q[1]);
      if (fp > 0) out.push(p);
      if ((fp > 0) !== (fq > 0)) { const t2 = fp / (fp - fq); out.push([p[0] + t2 * (q[0] - p[0]), p[1] + t2 * (q[1] - p[1])]); }
    });
    poly = out;
  });
  const couleurs = ["var(--hot)", "var(--ink)", "var(--g1)"];
  let h = `<rect x="${X(lo)}" y="${Y(hi)}" width="${X(hi) - X(lo)}" height="${Y(lo) - Y(hi)}" fill="none" stroke="var(--line)"/>`;
  if (neurones.length && poly.length > 2) h += `<polygon points="${poly.map((p) => `${X(p[0])},${Y(p[1])}`).join(" ")}" fill="var(--hot)" opacity=".13"/>`;
  [0, 1].forEach((v) => { h += `<text x="${X(v)}" y="${H - m + 17}" text-anchor="middle" font-size="14">${v}</text><text x="${m - 7}" y="${Y(v) + 5}" text-anchor="end" font-size="14">${v}</text>`; });
  h += `<text x="${W - 4}" y="${H - 6}" text-anchor="end" font-size="14">x1</text><text x="4" y="16" font-size="14">x2</text>`;
  neurones.forEach((n, k) => {
    const [a, b, c] = n.w; let seg = null;
    if (Math.abs(b) > 1e-9) seg = [[lo, -(a * lo + c) / b], [hi, -(a * hi + c) / b]];
    else if (Math.abs(a) > 1e-9) seg = [[-c / a, lo], [-c / a, hi]];
    if (!seg) return;
    h += `<svg x="${X(lo)}" y="${Y(hi)}" width="${X(hi) - X(lo)}" height="${Y(lo) - Y(hi)}" viewBox="${X(lo)} ${Y(hi)} ${X(hi) - X(lo)} ${Y(lo) - Y(hi)}" overflow="hidden"><line x1="${X(seg[0][0])}" y1="${Y(seg[0][1])}" x2="${X(seg[1][0])}" y2="${Y(seg[1][1])}" stroke="${couleurs[k % 3]}" stroke-width="2.4"${k ? ' stroke-dasharray="6 4"' : ""}/></svg>`;
  });
  const cx = lireNombre(s.vars.x1), cy = lireNombre(s.vars.x2);
  const sorties = [];
  let fautes = 0;
  pts.forEach((p) => {
    const r = repond(p[0], p[1]), vrai = p.length > 2 ? p[2] : r;
    sorties.push(r);
    const faux = p.length > 2 && r !== null && r !== vrai;
    if (faux) fautes++;
    if (cx === p[0] && cy === p[1]) h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="17" fill="none" stroke="var(--ink)" stroke-width="2" opacity=".6"/>`;
    h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="10" fill="${vrai ? "var(--hot)" : "var(--card)"}" stroke="var(--hot)" stroke-width="2.6"/>`;
    if (faux) h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="14" fill="none" stroke="var(--warn)" stroke-width="2.4" stroke-dasharray="4 3"/>`;
  });
  const suite = sorties.every((x) => x !== null) ? sorties.join("") : "";
  const porte = suite && pts.length === 4 ? PORTES[suite] : null;
  const sommes = neurones.length === 1 ? `<div class="logique-sommes">${pts.map((p) => { const sv = f(neurones[0].w, p[0], p[1]); return `<span${cx === p[0] && cy === p[1] ? ' class="ici"' : ""}>(${p[0]}, ${p[1]}) → ${+sv.toFixed(2)} → <b>${sv > 0 ? 1 : 0}</b></span>`; }).join("")}</div>` : "";
  const legende = neurones.map((n, k) => `<span><i class="lg-trait" style="background:${couleurs[k % 3]}"></i>${esc(n.nom)} : ${+n.w[0].toFixed(2)}·x1 ${n.w[1] < 0 ? "−" : "+"} ${Math.abs(+n.w[1].toFixed(2))}·x2 ${n.w[2] < 0 ? "−" : "+"} ${Math.abs(+n.w[2].toFixed(2))}</span>`).join("");
  const bilan = !neurones.length ? "Pas encore de poids : le neurone n'existe pas encore."
    : pts[0].length > 2 ? (fautes ? `<b style="color:var(--warn)">${fautes} point${fautes > 1 ? "s" : ""} mal classé${fautes > 1 ? "s" : ""}</b> (entourés)` : "<b style=\"color:var(--ok)\">Les 4 points sont bien classés.</b>")
    : `Sorties : [${sorties.join(", ")}]${porte ? ` → la porte <b>${porte}</b>` : ""}`;
  el.innerHTML = `<div class="logique-grille"><svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Les quatre entrées et la droite du neurone">${h}</svg>`
    + `<div class="logique-info"><p>${bilan}</p><p class="soft petit">● plein : la bonne réponse est 1 · ○ vide : 0. La zone rose est celle où ${neurones.length > 1 ? "toutes les droites disent 1" : "le neurone répond 1"}.</p><div class="logique-legende soft petit">${legende}</div>${sommes ? `<p class="soft petit">Somme pour chaque entrée, puis la sortie :</p>${sommes}` : ""}</div></div>`;
  return "";
}

/* Seuil écrit dans le code : « proba >= 0.3 » */
function seuilDuCode(lignes) {
  const m = lignes.map((l) => l.match(/proba\w*\s*>=?\s*(\d*\.?\d+)/)).find(Boolean);
  return m ? Number(m[1]) : 0.5;
}

/* Courbe ROC : tous les seuils d'un coup, et le point du seuil choisi dans le code */
function sceneRoc(el, s, seuil) {
  const W = Math.min(el.clientWidth || 360, 460), H = Math.min(W, 300), g = 42, d = 12, hb = 30;
  const X = (v) => g + v * (W - g - d), Y = (v) => H - hb - v * (H - hb - 10);
  let h = `<rect x="${g}" y="10" width="${W - g - d}" height="${H - hb - 10}" fill="none" stroke="var(--line)"/>`;
  [0, 0.5, 1].forEach((v) => { h += `<text x="${X(v)}" y="${H - hb + 14}" text-anchor="middle">${v * 100} %</text><text x="${g - 5}" y="${Y(v) + 4}" text-anchor="end">${v * 100} %</text>`; });
  h += `<text x="${(g + W - d) / 2}" y="${H - 2}" text-anchor="middle">fausses alertes (part des 0 pris pour des 1)</text>`;
  h += `<text transform="translate(11 ${(H - hb) / 2}) rotate(-90)" text-anchor="middle">1 trouvés (rappel)</text>`;
  h += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(1)}" y2="${Y(1)}" stroke="var(--soft)" stroke-dasharray="4 4"/><text x="${X(0.62)}" y="${Y(0.55)}" class="soft">au hasard</text>`;
  const pts = s.fpr.map((f, i) => `${X(f).toFixed(1)},${Y(s.tpr[i]).toFixed(1)}`);
  h += `<polygon points="${X(0)},${Y(0)} ${pts.join(" ")} ${X(1)},${Y(0)}" fill="var(--hot)" opacity=".12"/>`;
  h += `<polyline points="${pts.join(" ")}" fill="none" stroke="var(--hot)" stroke-width="2.6"/>`;
  let i = 0;
  s.seuils.forEach((v, k) => { if (v >= seuil) i = k; });
  const fx = s.fpr[i], ty = s.tpr[i];
  h += `<circle cx="${X(fx)}" cy="${Y(ty)}" r="6.5" fill="var(--ink)" stroke="var(--card)" stroke-width="2"/>`;
  h += `<text x="${X(fx) + 10}" y="${Y(ty) + 16}">seuil ${seuil}</text>`;
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Courbe ROC">${h}</svg>`
    + `<p class="name">AUC <em>${s.auc.toFixed(2)}</em> : l'aire sous la courbe (1 = parfait, 0,5 = au hasard) · au seuil ${seuil} : <em>${Math.round(ty * 100)} %</em> des 1 trouvés, <em>${Math.round(fx * 100)} %</em> de fausses alertes</p>`;
}

/* Régression : chaque erreur du test, la plus grosse en premier, et son poids dans le RMSE */
function erreursUneParUne(sc, lignes) {
  if (!sc || sc.type || !sc.pred || !sc.vrai || sc.pred.length !== sc.vrai.length || !/r2_score|mean_squared_error/.test(lignes.join("\n"))) return "";
  const e = sc.vrai.map((p, i) => ({ x: p[0], r: p[1] - sc.pred[i][1] })).sort((a, b) => Math.abs(b.r) - Math.abs(a.r)).slice(0, 12);
  const max = Math.abs(e[0].r) || 1, carres = sc.vrai.reduce((t, p, i) => t + (p[1] - sc.pred[i][1]) ** 2, 0) || 1;
  const part = Math.round((e[0].r ** 2 / carres) * 100);
  const ligne = (q, k) => `<div class="err-l"><span class="soft">${esc(sc.x)} ${q.x}</span><div class="err-axe"><span class="${q.r < 0 ? "neg" : "pos"}${k ? "" : " top"}" style="width:${(Math.abs(q.r) / max) * 50}%"></span></div><b class="tabular">${q.r > 0 ? "+" : "−"}${Math.abs(q.r).toFixed(0)}</b></div>`;
  return `<div class="erreurs-lignes"><div class="duo-head"><b>Erreurs du test, une par une</b><span class="soft">réel − prévu</span></div>${e.map(ligne).join("")}<p class="soft petit">La plus grosse erreur pèse ${part} % de la somme des erreurs au carré : c'est pour ça que le RMSE la remarque plus que le MAE.</p></div>`;
}

/* Validation croisée : chaque part sert de test à son tour, avec sa note */
function partsValidation(s, lignes) {
  const m = lignes.map((l) => l.match(/^\s*(\w+)\s*=\s*(?:\w+\.)*cross_val_score\(/)).find(Boolean), nom = m && m[1], v = nom && s.vars[nom];
  if (!v || !v.rows || v.n < 2 || v.n > 12 || v.rows.length < v.n) return "";
  const notes = v.rows.map((r) => Number(r[0])), moy = notes.reduce((a, b) => a + b, 0) / notes.length, k = notes.length;
  const ligne = (i) => `<div class="pli"><span class="soft">${i + 1}</span><div class="pli-parts">${notes.map((_, j) => `<i class="${i === j ? "test" : ""}" title="${i === j ? "test" : "apprentissage"}"></i>`).join("")}</div><div class="pli-note"><span style="width:${Math.round(notes[i] * 100)}%"></span></div><b class="tabular">${notes[i].toFixed(2)}</b></div>`;
  return `<div class="plis"><div class="duo-head"><b>Validation croisée · <code>${esc(nom)}</code></b><span class="soft"><i class="lg lg-test"></i> part de test · moyenne <b style="color:var(--hot)">${moy.toFixed(2)}</b></span></div>${notes.map((_, i) => ligne(i)).join("")}<p class="soft petit">${k} entraînements : chaque ligne du tableau sert une fois au test.</p></div>`;
}

/* Matrice de confusion 2×2 : les quatre cases nommées, au lieu d'une étiquette « 2×2 » */
function matriceConfusion(s, lignes) {
  const nom = lignes.map((l) => (l.match(/^\s*(\w+)\s*=\s*(?:\w+\.)*confusion_matrix\(/) || [])[1]).find(Boolean);
  const v = nom && s.vars[nom];
  if (!v || !v.rows || v.n !== 2 || v.m !== 2) return "";
  const [[vn, fp], [fn, vp]] = v.rows.map((r) => r.map(Number)), tot = vn + fp + fn + vp || 1;
  const c = (x, bon, t) => `<td class="${bon ? "bon" : "faux"}" style="--f:${Math.round((x / tot) * 100)}%"><b>${x}</b><small>${t}</small></td>`;
  return `<div class="matrice-conf"><div class="duo-head"><b>Matrice de confusion · <code>${esc(nom)}</code></b><span class="soft">${vn + vp} justes sur ${tot}</span></div><table><thead><tr><th></th><th>prédit 0</th><th>prédit 1</th></tr></thead><tbody><tr><th>vrai 0</th>${c(vn, 1, "vrais négatifs")}${c(fp, 0, "faux positifs")}</tr><tr><th>vrai 1</th>${c(fn, 0, "faux négatifs")}${c(vp, 1, "vrais positifs")}</tr></tbody></table></div>`;
}

/* Le dessin principal se réduit pour tenir dans son cadre, au lieu d'être coupé (écrans larges) */
function ajusterScene(card, slot) {
  if (!card.isConnected || card.offsetParent === null) return;
  if (!matchMedia("(min-width:960px)").matches) { slot.style.removeProperty("--h-fit"); return; }
  const svgs = [...slot.querySelectorAll("svg.fit")].filter((x) => x.getBoundingClientRect().height > 0);
  if (!svgs.length) return;
  const haut = (x) => x.getBoundingClientRect().height;
  const svg = svgs.reduce((a, b) => (haut(b) > haut(a) ? b : a));
  const cs = getComputedStyle(card), vus = [...card.children].filter((c) => c.offsetParent !== null);
  const contenu = vus.reduce((t2, c) => t2 + c.offsetHeight, 0) + (parseFloat(cs.rowGap) || 0) * Math.max(0, vus.length - 1) + parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom);
  const cible = Math.max(150, Math.floor(haut(svg) + card.clientHeight - contenu - 2));
  const avant = parseFloat(slot.style.getPropertyValue("--h-fit")) || 0;
  if (Math.abs(cible - avant) >= 3) slot.style.setProperty("--h-fit", cible + "px");
}

/* ---------- Poignées : on règle la taille des zones à la souris (ou au clavier), comme dans VS Code ----------
   Chaque poignée change une variable CSS de son parent. Les tailles sont gardées pour toutes les leçons. */
const POIGNEES = {
  colonnes: { axe: "x", v: "--g-gauche", cible: "avant", min: 0.25, max: 0.75 },
  explication: { axe: "x", v: "--d-exp", cible: "avant", min: 0.2, max: 0.8 },
  completer: { axe: "x", v: "--c-gauche", cible: "avant", min: 0.3, max: 0.7 },
  dock: { axe: "y", v: "--h-dock", cible: "apres", min: 70, reste: 180, classe: "dock-regle" },
  bento: { axe: "y", v: "--h-bento", cible: "apres", min: 90, reste: 160, classe: "bento-regle" },
};
let tailles = (() => { try { return JSON.parse(localStorage.getItem("ap-tailles")) || {}; } catch (e) { return {}; } })();
const garderTailles = () => { try { localStorage.setItem("ap-tailles", JSON.stringify(tailles)); } catch (e) { /* sans mémoire */ } };
function poserTaille(h, c, val) {
  const boite = h.parentElement;
  if (val == null) { boite.style.removeProperty(c.v); if (c.classe) boite.classList.remove(c.classe); h.removeAttribute("aria-valuenow"); return; }
  boite.style.setProperty(c.v, c.axe === "x" ? (val * 100).toFixed(2) + "%" : Math.round(val) + "px");
  if (c.classe) boite.classList.add(c.classe);
  h.setAttribute("aria-valuenow", String(Math.round(c.axe === "x" ? val * 100 : val)));
}
function brancherPoignees(racine) {
  racine.querySelectorAll(".poignee[data-cle]").forEach((h) => {
    const cle = h.dataset.cle, c = POIGNEES[cle];
    if (!c || h.dataset.branchee) return;
    h.dataset.branchee = "1";
    const cible = () => (c.cible === "avant" ? h.previousElementSibling : h.nextElementSibling);
    const borner = (val) => {
      const b = h.parentElement.getBoundingClientRect();
      return c.axe === "x" ? Math.min(c.max, Math.max(c.min, val)) : Math.min(Math.max(c.min, b.height - c.reste), Math.max(c.min, val));
    };
    const regler = (val, garder) => { const v = borner(val); tailles[cle] = v; poserTaille(h, c, v); if (garder) garderTailles(); };
    const actuelle = () => {
      const b = h.parentElement.getBoundingClientRect(), t = cible().getBoundingClientRect();
      return c.axe === "x" ? t.width / b.width : t.height;
    };
    if (tailles[cle] != null) poserTaille(h, c, tailles[cle]);
    h.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      e.preventDefault();
      h.setPointerCapture(e.pointerId);
      const b = h.parentElement.getBoundingClientRect(), t = cible().getBoundingClientRect();
      const depart = c.axe === "x" ? e.clientX : e.clientY, base = c.axe === "x" ? t.width : t.height;
      document.body.classList.add(c.axe === "x" ? "glisse-x" : "glisse-y");
      h.classList.add("actif");
      const bouger = (ev) => {
        const d = (c.axe === "x" ? ev.clientX : ev.clientY) - depart;
        regler(c.axe === "x" ? (base + d) / b.width : base - d, false);
      };
      const lacher = () => {
        h.removeEventListener("pointermove", bouger);
        document.body.classList.remove("glisse-x", "glisse-y");
        h.classList.remove("actif");
        garderTailles();
      };
      h.addEventListener("pointermove", bouger);
      h.addEventListener("pointerup", lacher, { once: true });
      h.addEventListener("pointercancel", lacher, { once: true });
    });
    h.addEventListener("dblclick", () => { delete tailles[cle]; poserTaille(h, c, null); garderTailles(); });
    h.addEventListener("keydown", (e) => {
      if (e.key === "Home") { e.preventDefault(); delete tailles[cle]; poserTaille(h, c, null); garderTailles(); return; }
      const sens = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: 1, ArrowDown: -1 }[e.key];
      if (!sens || (c.axe === "x") !== (e.key === "ArrowLeft" || e.key === "ArrowRight")) return;
      e.preventDefault();
      regler(actuelle() + sens * (c.axe === "x" ? 0.02 : 16), true);
    });
  });
}


let sparkPret = false;      // Spark reste démarré côté serveur après la première exécution
let kerasPret = false;      // Keras reste chargé côté serveur après la première exécution
let bentoPref = (() => { try { return localStorage.getItem("ap-bento"); } catch (e) { return null; } })();
const bentoOuvert = (place) => (innerWidth < 960 ? true : bentoPref !== null ? bentoPref === "1" : !(place && innerHeight < 860));

/* ---------- Helper : branche les boutons de transport ---------- */
function brancherTransport(root, S, onStep, tete) {
  let k = 0, playTimer = 0;
  const stop = () => {
    if (playTimer) { clearInterval(playTimer); playTimer = 0; }
    const bp = root.querySelector(".play");
    if (bp) bp.textContent = "▶ Auto";
  };
  const aller = (n) => { k = Math.max(0, Math.min(S.length - 1, n)); onStep(k); };
  const q = (sel) => root.querySelector(sel);
  if (q(".scrub")) { q(".scrub").max = Math.max(0, S.length - 1); q(".scrub").value = 0; q(".scrub").disabled = !S.length; q(".scrub").oninput = (e) => { stop(); aller(+e.target.value); }; }
  if (q(".reset")) { q(".reset").disabled = !S.length; q(".reset").onclick = () => { stop(); aller(0); }; }
  if (q(".prev")) { q(".prev").disabled = !S.length; q(".prev").onclick = () => { stop(); aller(k - 1); }; }
  if (q(".next")) { q(".next").disabled = !S.length; q(".next").onclick = () => { stop(); aller(k + 1); }; }
  if (q(".play")) {
    q(".play").disabled = !S.length;
    q(".play").onclick = () => {
      if (playTimer) { stop(); return; }
      if (k >= S.length - 1) aller(0);
      q(".play").textContent = "⏸ Pause";
      playTimer = setInterval(() => { if (k < S.length - 1) aller(k + 1); else stop(); }, 750);
    };
  }
  if (q(".tour")) {
    q(".tour").hidden = !tete;
    q(".tour").onclick = () => { stop(); const i = S.findIndex((s, n) => n > k && s.l === tete); aller(i < 0 ? S.length - 1 : i); };
  }
  return { aller, stop, getK: () => k };
}

/* ---------- Coloration syntaxique (Python & SQL), sur le texte brut puis échappée ---------- */
const MOTS_PY = new Set("from import as def return for in while if elif else and or not True False None range len print round sum min max float int str list dict lambda with class try except is pass break continue".split(" "));
const MOTS_SQL = new Set("SELECT FROM WHERE JOIN LEFT RIGHT INNER FULL ON GROUP BY HAVING ORDER ASC DESC LIMIT WITH AS OVER PARTITION ROUND AVG SUM COUNT MIN MAX AND OR NOT IS NULL IN DISTINCT CASE WHEN THEN ELSE END QUALIFY UNION ALL".split(" "));
const MOTS_DOCKER = new Set("docker curl run ps stop start restart rm rmi logs exec images pull volume create ls build compose up down push tag inspect network kill history network FROM WORKDIR COPY ADD RUN CMD ENTRYPOINT ENV EXPOSE ARG USER LABEL VOLUME AS services image ports environment volumes depends_on command networks container_name working_dir restart".split(" "));
function colorerLigne(ligne, estSql) {
  if (estSql === "docker") return colorerDocker(ligne);
  if (estSql === "git") return colorerDocker(ligne, MOTS_GIT);
  if (estSql === "terminal") return colorerDocker(ligne, MOTS_TERM);
  const re = estSql
    ? /(--.*$)|('(?:[^'\\]|\\.)*'?|"(?:[^"\\]|\\.)*"?)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)/g
    : /(#.*$)|('(?:[^'\\]|\\.)*'?|"(?:[^"\\]|\\.)*"?)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)/g;
  let out = "", i = 0, m;
  while ((m = re.exec(ligne))) {
    out += esc(ligne.slice(i, m.index));
    const t = esc(m[0]);
    if (m[1]) out += `<span class="syn-cm">${t}</span>`;
    else if (m[2]) out += `<span class="syn-str">${t}</span>`;
    else if (m[3]) out += `<span class="syn-num">${t}</span>`;
    else if (estSql ? MOTS_SQL.has(m[0].toUpperCase()) : MOTS_PY.has(m[0])) out += `<span class="syn-kw">${t}</span>`;
    else out += t;
    i = re.lastIndex;
  }
  return out + esc(ligne.slice(i));
}

const MOTS_TERM = new Set("pwd cd ls tree mkdir touch cp mv rm rmdir cat head tail wc grep sort uniq cut find echo export env printenv unset chmod bash sh python python3 which clear".split(" "));
const MOTS_GIT = new Set("git init status add commit log diff show restore reset revert rm mv branch switch checkout merge tag stash clone remote push pull fetch config blame ls-files rebase cherry-pick reflog clean echo cat ls mkdir cd touch pwd origin main HEAD".split(" "));
function colorerDocker(ligne, MOTS = MOTS_DOCKER) {
  const re = /(#.*$)|('(?:[^'\\]|\\.)*'?|"(?:[^"\\]|\\.)*"?)|((?:^|(?<=\s))--?[A-Za-z][\w-]*)|(\b\d+(?::\d+)?\b)|([A-Za-z_][\w.\/:-]*)/g;
  let out = "", i = 0, m;
  while ((m = re.exec(ligne))) {
    out += esc(ligne.slice(i, m.index));
    const t = esc(m[0]);
    if (m[1]) out += `<span class="syn-cm">${t}</span>`;
    else if (m[2]) out += `<span class="syn-str">${t}</span>`;
    else if (m[3]) out += `<span class="syn-opt">${t}</span>`;
    else if (m[4]) out += `<span class="syn-num">${t}</span>`;
    else if (MOTS.has(m[0]) || (m[0].endsWith(":") && MOTS.has(m[0].slice(0, -1)))) out += m[0].endsWith(":") ? `<span class="syn-kw">${esc(m[0].slice(0, -1))}</span>:` : `<span class="syn-kw">${t}</span>`;
    else out += t;
    i = re.lastIndex;
  }
  return out + esc(ligne.slice(i));
}
const estDockerfile = (code) => /^(?:\s*(?:#.*)?\n)*\s*(FROM|ARG)\s/.test(code || "");
/* le nom du fichier montré dans l'éditeur d'une leçon Docker : Dockerfile, ou une suite de commandes */
const estCompose = (code) => /^(?:\s*(?:#.*)?\n)*\s*(services|version|name)\s*:/.test(code || "");
const fichierDocker = (L, code, ex) => {
  const mode = (ex && ex.mode) || (L.docker && L.docker.mode);
  return mode === "dockerfile" || (!mode && estDockerfile(code)) ? "Dockerfile" : mode === "compose" || (!mode && estCompose(code)) ? "compose.yaml" : "commandes.sh";
};
const estCodeDocker = (code) => estDockerfile(code) || estCompose(code) || /^(?:\s*(?:#.*)?\n)*\s*(docker|curl|cat\s*>)/.test(code);
const estCodeGit = (code) => /^(?:\s*(?:#.*)?\n)*\s*git\b/.test(code || "");

/* Le code coloré et surligné derrière la zone de saisie ; la gouttière suit les lignes repliées. */
function peindreOverlay(code, gutter, mirror, opt = {}) {
  const lignes = code.split("\n");
  const { active = 0, fin = active, err = 0, estSql = false } = opt;
  const classe = (ln) => (err === ln ? "bad" : active && ln >= active && ln <= fin ? "on" : "");
  if (mirror) mirror.innerHTML = lignes.map((c, i) => `<div class="${classe(i + 1)}">${colorerLigne(c, estSql) || " "}</div>`).join("");
  if (gutter) {
    gutter.innerHTML = lignes.map((_, i) => `<div class="${classe(i + 1)}">${i + 1}</div>`).join("");
    if (mirror) [...mirror.children].forEach((d, i) => { const g = gutter.children[i]; if (g) g.style.height = `${d.offsetHeight || 21}px`; });
  }
}

/* ---------- Curseurs qui réécrivent une ligne du code ---------- */
const motif = (c) => new RegExp((c.avant || c.nom + "=").replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/ /g, "\\s*") + "(-?[\\d.]+)");
const valeurCurseur = (c, inp) => (c.valeurs ? String(c.valeurs[+inp.value]) : (+inp.value).toFixed(c.decimales || 0));

/* Reconnaît un neurone écrit à la main : somme pondérée, sigmoïde, erreur. */
function detecterNeurone(code) {
  const ls = code.split("\n");
  for (const l of ls) {
    const sig = l.match(/^\s*(\w+)\s*=\s*1\s*\/\s*\(\s*1\s*\+\s*(?:math\.)?exp\(\s*-\s*\(?\s*(\w+)\s*\)?\s*\)\s*\)/);
    if (!sig) continue;
    const [, sortie, somme] = sig;
    const def = ls.find((x) => new RegExp(`^\\s*${somme}\\s*=`).test(x));
    if (!def) return null;
    const termes = def.split("=").slice(1).join("=").split("+").map((t) => t.trim());
    const entrees = [];
    let biais = null;
    termes.forEach((t) => {
      const p = t.split("*").map((x) => x.trim());
      if (p.length === 2 && p.every((x) => /^\w+$/.test(x))) entrees.push(/^w/i.test(p[0]) && !/^w/i.test(p[1]) ? [p[1], p[0]] : [p[0], p[1]]);
      else if (p.length === 1 && /^[A-Za-z_]\w*$/.test(p[0])) biais = p[0];
    });
    if (!entrees.length) return null;
    const errL = ls.map((x) => x.match(new RegExp(`^\\s*(\\w+)\\s*=\\s*${sortie}\\s*-\\s*(\\w+)`))).find(Boolean);
    return { entrees, biais, somme, sortie, vrai: errL ? errL[2] : null, erreur: errL ? errL[1] : null };
  }
  return null;
}
function detecterCurseurs(code) {
  if (estCodeDocker(code) || estCodeGit(code) || /^\s*def test_/m.test(code)) return [];
  if (!detecterNeurone(code)) return curseursDuCode(code, /^\s*(select|with)\b/i.test(code));
  const c = [];
  if (/^\s*taux\s*=\s*-?[\d.]+/m.test(code)) c.push({ nom: "taux", avant: "taux = ", min: 0.5, max: 8, pas: 0.5, decimales: 1, aide: "Taille des corrections à chaque tour" });
  if (/range\(\s*\d+\s*\)/.test(code)) c.push({ nom: "tours", avant: "range(", min: 1, max: 12, pas: 1, decimales: 0, aide: "Nombre de tours d'apprentissage" });
  return c;
}

/* ---------- Le neurone, comme dans la maquette, avec les valeurs réelles de l'étape ---------- */
function dessinNeurone(el, d, S, k) {
  const num = (st, n) => { const x = n && st && st.vars[n]; return x && x.v !== undefined && x.v !== "" && !isNaN(+x.v) ? Number(x.v) : undefined; };
  const s = S[k], p = k ? S[k - 1] : null;
  const v = (n) => num(s, n), change = (n) => n && v(n) !== undefined && (!p || num(p, n) !== v(n));
  const fmt = (x, c = 2) => (x === undefined ? "?" : x.toFixed(c));
  const coul = (w) => (w !== undefined && w < 0 ? "var(--g1)" : "var(--hot)"), larg = (w) => (w === undefined ? 2 : Math.min(9, 1.5 + Math.abs(w) * 2.2));
  const T = (x, y, txt, o = {}) => `<text x="${x}" y="${y}" text-anchor="${o.a || "middle"}" style="fill:${o.c || "var(--ink)"};font:${o.w || 400} ${o.t || 12}px ${o.m ? "var(--mono)" : "var(--sans)"}">${txt}</text>`;
  const n = d.entrees.length, ys = d.entrees.map((_, i) => (n === 1 ? 114 : 50 + (i * 128) / (n - 1)));
  let h = "";
  d.entrees.forEach(([x, w], i) => {
    const y = ys[i], wv = v(w);
    h += wv !== undefined
      ? `<line x1="88" y1="${y}" x2="232" y2="114" stroke="${coul(wv)}" stroke-width="${larg(wv).toFixed(1)}" stroke-linecap="round" opacity=".88"/>`
      : `<line x1="88" y1="${y}" x2="232" y2="114" stroke="var(--line)" stroke-width="2" stroke-dasharray="4 4"/>`;
  });
  d.entrees.forEach(([x, w], i) => {
    const y = ys[i], wv = v(w), my = y + (114 - y) * 0.42, mx = 88 + (232 - 88) * 0.42;
    h += `<circle cx="62" cy="${y}" r="26" fill="var(--card)" stroke="${change(x) ? "var(--hot)" : "var(--ink)"}" stroke-width="2"/>`;
    h += T(62, y + 5, fmt(v(x), 1), { w: 700, t: 13, m: 1 }) + T(62, y - 33, esc(x), { c: "var(--soft)", w: 500 });
    h += `<rect x="${mx - 36}" y="${my - 11}" width="72" height="22" rx="6" fill="var(--card)" stroke="${wv !== undefined ? coul(wv) : "var(--line)"}" stroke-width="${change(w) ? 2.6 : 1.5}"/>`;
    h += T(mx, my + 4, `${esc(w)} ${fmt(wv)}`, { c: wv !== undefined ? coul(wv) : "var(--soft)", w: 700, m: 1 });
  });
  const so = v(d.somme), o = v(d.sortie), cible = v(d.vrai);
  h += `<circle cx="264" cy="114" r="34" fill="var(--card)" stroke="${change(d.somme) ? "var(--hot)" : "var(--ink)"}" stroke-width="${change(d.somme) ? 3.5 : 2.2}"/>`;
  h += T(264, 107, "somme", { c: "var(--soft)" }) + T(264, 127, fmt(so), { w: 700, t: 14, m: 1 });
  if (d.biais) h += T(264, 170, `biais ${esc(d.biais)} = ${fmt(v(d.biais))}`, { c: change(d.biais) ? "var(--hot)" : "var(--soft)", w: 600, m: 1 });
  h += `<line x1="298" y1="114" x2="352" y2="114" stroke="var(--ink)" stroke-width="2"/><polygon points="352,109 362,114 352,119" fill="var(--ink)"/>`;
  const gx = 374, gy = 30, gw = 242, gh = 162, sx = (z) => gx + ((Math.max(-5, Math.min(5, z)) + 5) / 10) * gw, sy = (y) => gy + gh - y * gh;
  h += `<rect x="${gx}" y="${gy}" width="${gw}" height="${gh}" rx="12" fill="var(--card)" stroke="var(--line)" stroke-width="1.2"/>`;
  h += `<line x1="${gx}" y1="${sy(0.5)}" x2="${gx + gw}" y2="${sy(0.5)}" stroke="var(--line)" stroke-dasharray="3 3"/><line x1="${sx(0)}" y1="${gy}" x2="${sx(0)}" y2="${gy + gh}" stroke="var(--line)" stroke-dasharray="3 3"/>`;
  h += T(gx + 8, sy(1) + 14, "1", { a: "start", c: "var(--soft)" }) + T(gx + 8, sy(0.5) - 4, "0.5", { a: "start", c: "var(--soft)" }) + T(gx + 8, sy(0) - 6, "0", { a: "start", c: "var(--soft)" });
  h += T(gx + gw / 2, gy + gh + 20, "courbe sigmoïde (sortie)", { c: "var(--soft)" });
  if (cible !== undefined) h += `<line x1="${gx}" y1="${sy(cible)}" x2="${gx + gw}" y2="${sy(cible)}" stroke="var(--ok)" stroke-width="2" stroke-dasharray="6 4"/>` + T(gx + gw, cible > 0.5 ? gy - 8 : sy(cible) - 8, `cible = ${fmt(cible, 0)}`, { a: "end", c: "var(--ok)", w: 600 });
  h += `<polyline points="${Array.from({ length: 51 }, (_, i) => { const z = -5 + i / 5; return `${sx(z).toFixed(1)},${sy(1 / (1 + Math.exp(-z))).toFixed(1)}`; }).join(" ")}" fill="none" stroke="var(--soft)" stroke-width="2.6" stroke-linecap="round"/>`;
  if (o !== undefined && so !== undefined) {
    const cx = sx(so), cy = sy(o);
    if (cible !== undefined) h += `<line x1="${cx}" y1="${cy}" x2="${cx}" y2="${sy(cible)}" stroke="var(--hot)" stroke-width="3" opacity=".9"/>`;
    h += `<circle cx="${cx}" cy="${cy}" r="7.5" fill="var(--hot)" stroke="var(--card)" stroke-width="2.2"/>`;
    h += T(Math.min(gx + gw - 46, Math.max(gx + 46, cx)), o > 0.72 ? cy + 24 : cy - 14, `${(o * 100).toFixed(0)} %`, { c: "var(--hot)", w: 700, m: 1 });
  }
  el.innerHTML = `<svg viewBox="0 0 640 232" class="neurone-svg" role="img" aria-label="Schéma du neurone et de sa courbe sigmoïde à cette étape">${h}</svg>`;
  return so !== undefined ? `somme = ${fmt(so)} → sortie = ${fmt(o, 3)}` : "en attente du calcul";
}

/* ---------- Courbe « sortie & erreur par tour » ---------- */
function resumeTours(S, d, boucle) {
  if (!boucle) return [];
  const tours = [];
  const num = (st, n) => { const x = n && st.vars[n]; return x && !isNaN(+x.v) ? Number(x.v) : undefined; };
  S.forEach((s, k) => {
    const t = boucle.tourA[k];
    if (!t) return;
    const o = num(s, d.sortie);
    if (!tours[t - 1]) tours[t - 1] = { t, debut: k, saut: null };
    const r = tours[t - 1];
    if (r.saut === null && s.l === boucle.ligneSortie) r.saut = k;
    if (o !== undefined && s.l > boucle.debut && s.l <= boucle.fin) { r.sortie = o; r.vrai = num(s, d.vrai); }
  });
  return tours.filter((r) => r && r.sortie !== undefined).map((r) => ({ ...r, saut: r.saut === null ? r.debut : r.saut, erreur: r.vrai !== undefined ? r.sortie - r.vrai : undefined }));
}
function dessinCourbe(svg, tours, tourCourant, aller) {
  const gx = 32, gy = 14, gw = 276, gh = 86, n = Math.max(1, tours.length);
  const X = (i) => gx + (n === 1 ? gw / 2 : (i / (n - 1)) * gw), Y = (val) => gy + gh - Math.max(0, Math.min(1, val)) * gh;
  const T = (x, y, txt, o = {}) => `<text x="${x}" y="${y}" text-anchor="${o.a || "middle"}" style="fill:${o.c || "var(--soft)"};font:${o.w || 400} 12px var(--sans)">${txt}</text>`;
  const vrai = tours.length ? tours[tours.length - 1].vrai : undefined;
  let h = `<line x1="${gx}" y1="${Y(0)}" x2="${gx + gw}" y2="${Y(0)}" stroke="var(--line)"/><line x1="${gx}" y1="${Y(0.5)}" x2="${gx + gw}" y2="${Y(0.5)}" stroke="var(--line)" stroke-dasharray="3 3"/>`;
  if (vrai !== undefined) h += `<line x1="${gx}" y1="${Y(vrai)}" x2="${gx + gw}" y2="${Y(vrai)}" stroke="var(--ok)" stroke-width="1.8" stroke-dasharray="5 4"/>`;
  h += T(gx - 6, Y(1) + 4, "1", { a: "end" }) + T(gx - 6, Y(0.5) + 4, ".5", { a: "end" }) + T(gx - 6, Y(0) + 4, "0", { a: "end" });
  if (tours.length) {
    h += `<polyline points="${tours.map((q, i) => `${X(i).toFixed(1)},${Y(q.sortie).toFixed(1)}`).join(" ")}" fill="none" stroke="var(--hot)" stroke-width="2.5" stroke-linejoin="round"/>`;
    tours.forEach((q, i) => {
      const cur = q.t === tourCourant;
      h += `<g class="pt-tour" data-saut="${q.saut}" tabindex="0" role="button" aria-label="Aller au tour ${q.t}, sortie ${q.sortie.toFixed(3)}"><circle cx="${X(i)}" cy="${Y(q.sortie)}" r="10" fill="transparent"/><circle cx="${X(i)}" cy="${Y(q.sortie)}" r="${cur ? 6 : 4}" fill="${cur ? "var(--hot)" : "var(--card)"}" stroke="var(--hot)" stroke-width="2"/></g>`;
      if (n <= 8 || i === 0 || i === n - 1 || cur) h += T(X(i), gy + gh + 16, `T${q.t}`, { c: cur ? "var(--hot)" : "var(--soft)", w: cur ? 700 : 400 });
    });
  }
  svg.innerHTML = h;
  svg.querySelectorAll(".pt-tour").forEach((g) => {
    const go = () => aller(+g.dataset.saut);
    g.onclick = go;
    g.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } };
  });
}

/* Repère la boucle principale : ses lignes et le numéro du tour à chaque étape. */
function trouverBoucle(S, lignes, d, impose) {
  const vis = {};
  S.forEach((s) => { if (/^\s*(for|while)\b/.test(lignes[s.l - 1] || "")) vis[s.l] = (vis[s.l] || 0) + 1; });
  /* une leçon peut imposer sa boucle (la boucle des epochs plutôt que celle des exemples) */
  const debut = impose && vis[impose] ? impose : +(Object.keys(vis).sort((a, b) => vis[b] - vis[a])[0] || 0);
  if (!debut || vis[debut] < 2) return null;
  const ind = (l) => l.match(/^ */)[0].length, base = ind(lignes[debut - 1]);
  let fin = debut;
  for (let i = debut; i < lignes.length; i++) { if (!lignes[i].trim()) continue; if (ind(lignes[i]) <= base) break; fin = i + 1; }
  const tourA = [], corps = new Set();
  let t = 0;
  S.forEach((s, k) => { if (s.l === debut) t++; tourA[k] = s.l >= debut && s.l <= fin ? t : 0; if (s.l > debut && s.l <= fin) corps.add(t); });
  tourA.forEach((x, k) => { if (x && !corps.has(x)) tourA[k] = 0; });
  t = corps.size;
  const ligneSortie = d ? lignes.findIndex((l) => new RegExp(`^\\s*${d.sortie}\\s*=`).test(l)) + 1 : 0;
  return { debut, fin, tourA, total: t, ligneSortie };
}

/* ---------- Courbe de progression cliquable, adaptée à chaque module ---------- */
const nombre = (v) => (v && v.v !== undefined && v.v !== "" && !isNaN(+v.v) ? +v.v : undefined);
function construireProgression(r, S, lignes, boucle, neur, suivre) {
  if (neur) return null;
  const finales = S.map((s) => (s.scene != null ? r.scenes[s.scene] : null));
  const avecEtapes = (f) => { for (let k = S.length - 1; k >= 0; k--) { const sc = finales[k]; if (sc && f(sc)) return { sc, k }; } return null; };
  /* 1. Entraînement : erreur train / test à chaque étape (arbres, forêt, boosting, époques) */
  let t = avecEtapes((sc) => sc.etapes && sc.etapes.length > 1 && sc.etapes[0].train !== undefined);
  if (t && t.sc.type === "keras") {
    const E = t.sc.etapes, v = E[0].test !== undefined;
    return { mode: "scene", kScene: t.k, titre: "Perte au fil des epochs", aide: v ? "loss : entraînement · val_loss : validation" : "clique un point", labels: E.map((e) => e.t),
      series: [{ nom: "loss", v: E.map((e) => e.train), c: "var(--ink)" }, ...(v ? [{ nom: "val_loss", v: E.map((e) => e.test), c: "var(--hot)" }] : [])],
      pied: (i) => `${E[i].t} : loss ${E[i].train}${v ? ` · val_loss ${E[i].test}` : ""}` };
  }
  if (t) {
    const E = t.sc.etapes, m = t.sc.modele || "";
    const titre = /Tree/.test(m) && !/Forest/.test(m) ? "Erreur selon la profondeur" : /Forest/.test(m) ? "Erreur selon le nombre d'arbres" : /XGB|Boost/.test(m) ? "Erreur, arbre après arbre" : /MLP/.test(m) ? "Erreur au fil des époques" : "Erreur à chaque étape";
    return { mode: "scene", kScene: t.k, titre, aide: "clique un point", labels: E.map((e) => e.t), series: [{ nom: "train", v: E.map((e) => e.train), c: "var(--ink)" }, ...(E[0].test !== undefined ? [{ nom: "test", v: E.map((e) => e.test), c: "var(--hot)" }] : [])], pct: true,
      pied: (i) => `${E[i].t} : train ${Math.round(E[i].train * 100)} %${E[i].test !== undefined ? ` · test ${Math.round(E[i].test * 100)} %` : ""}` };
  }
  /* 2. Regroupement : inertie (K-means, K-medoids…) ou points rangés (DBSCAN) à chaque itération */
  t = avecEtapes((sc) => sc.type === "groupes" && sc.etapes && sc.etapes.length > 1);
  if (t) {
    const E = t.sc.etapes, P = t.sc.pts, avecCentres = E.some((e) => e.c && e.c.length);
    const val = E.map((e) => {
      if (!avecCentres) return e.g.filter((g) => g >= 0).length;
      if (!e.c || !e.c.length) return null;
      let s = 0, n = 0;
      e.g.forEach((g, i) => { if (g >= 0 && e.c[g]) { s += (P[i][0] - e.c[g][0]) ** 2 + (P[i][1] - e.c[g][1]) ** 2; n++; } });
      return n ? s : null;
    });
    return { mode: "scene", kScene: t.k, titre: avecCentres ? "Inertie à chaque itération" : "Points rangés dans un groupe", aide: avecCentres ? "plus bas = groupes plus serrés" : "clique un point", labels: E.map((e, i) => `${i + 1}`), series: [{ nom: avecCentres ? "inertie" : "points", v: val, c: "var(--hot)" }],
      pied: (i) => `Itération ${i + 1} : ${E[i].t}` };
  }
  /* 3. Réduction : part de l'information gardée à chaque étape */
  t = avecEtapes((sc) => sc.type === "carte" && sc.etapes && sc.etapes.filter((e) => /\d+\s*%/.test(e.t)).length > 1);
  if (t) {
    const E = t.sc.etapes, val = E.map((e) => { const m = e.t.match(/(\d+)\s*%/); return m ? +m[1] / 100 : null; });
    return { mode: "scene", kScene: t.k, titre: "Information gardée", aide: "clique un point", labels: E.map((_, i) => `${i + 1}`), series: [{ nom: "information", v: val, c: "var(--hot)" }], pct: true, pied: (i) => E[i].t };
  }
  /* 4 bis. Docker : conteneurs en marche après chaque commande */
  if (r.tests_py && S.length) {                      /* Tests : les cas réussis de chaque fonction de test */
    const T = S[0].tamis.tests, noms = S.map((s) => s.partie);
    const ok = noms.map((n) => T.filter((x) => x.fonction === n && x.ok).length), tot = noms.map((n) => T.filter((x) => x.fonction === n).length);
    return { mode: "etapes", titre: "Cas réussis dans chaque test", aide: "clique une barre", barres: ok, labels: noms.map((n) => n.replace(/^test_?/, "")), k: S.map((_, k) => k),
             pied: (i) => `${noms[i]} : ${ok[i]} réussi${ok[i] > 1 ? "s" : ""} sur ${tot[i]}` };
  }
  if (r.terminal && S.length > 1) {                  /* Terminal : les fichiers du dossier personnel après chaque commande */
    const n = S.map((s) => (s.tamis && s.tamis.elems ? s.tamis.elems.filter((e) => e.type === "f").length : 0));
    return { mode: "etapes", titre: "Fichiers dans le dossier après chaque commande", aide: "clique une barre", barres: n, labels: S.map((s) => s.partie || `L${s.l}`), k: S.map((_, k) => k),
             pied: (i) => `ligne ${S[i].l}, ${S[i].partie || "commande"} : ${n[i]} fichier${n[i] > 1 ? "s" : ""}` };
  }
  if (r.git && S.length > 1) {                       /* Git : les commits du dépôt après chaque commande */
    const n = S.map((s) => (s.tamis && s.tamis.commits ? s.tamis.commits.length : 0));
    return { mode: "etapes", titre: "Commits dans le dépôt après chaque commande", aide: "clique une barre", barres: n, labels: S.map((s) => s.partie || `L${s.l}`), k: S.map((_, k) => k),
             pied: (i) => `ligne ${S[i].l}, ${S[i].partie === "fichier" ? "fichier modifié" : ["cat", "ls", "cd", "mkdir", "rm", "mv", "pwd"].includes(S[i].partie) ? S[i].partie : "git " + S[i].partie} : ${n[i]} commit${n[i] > 1 ? "s" : ""}` };
  }
  if (r.docker && S.length > 1) {
    const B = (s) => s.tamis && s.tamis.build;
    if (S.some((s) => B(s) && !B(s).fini)) {          /* Dockerfile : la taille de l'image après chaque instruction */
      let der = 0;
      const n = S.map((s) => (B(s) ? (der = Math.round(B(s).mo_n)) : der));
      return { mode: "etapes", titre: "Taille de l'image (Mo) après chaque ligne", aide: "clique une barre", barres: n, labels: S.map((s) => (B(s) && !B(s).fini ? s.partie : "run")), k: S.map((_, k) => k),
               pied: (i) => `ligne ${S[i].l} : ${n[i]} Mo${B(S[i]) && B(S[i]).couches.length && B(S[i]).couches[B(S[i]).couches.length - 1].cache ? " (couche reprise du cache)" : ""}` };
    }
    if (S.some((s) => s.partie === "build" && B(s))) {   /* commandes : le temps de chaque construction, pour voir le cache */
      const n = S.map((s) => (s.partie === "build" && B(s) ? Math.max(0.1, +(+B(s).secondes).toFixed(1)) : 0));
      return { mode: "etapes", titre: "Temps de chaque construction (secondes)", aide: "clique une barre", barres: n, labels: S.map((s) => s.partie || `L${s.l}`), k: S.map((_, k) => k),
               pied: (i) => (n[i] ? `ligne ${S[i].l}, docker build : ${String(n[i]).replace(".", ",")} s${n[i] < 1 ? " grâce au cache" : ""}` : `ligne ${S[i].l} : pas de construction`) };
    }
    const enMarche = S.map((s) => (s.tamis && s.tamis.conteneurs ? s.tamis.conteneurs.filter((c) => c.etat === "running").length : 0));
    const tous = Math.max(...enMarche) === 0, n = tous ? S.map((s) => (s.tamis && s.tamis.conteneurs ? s.tamis.conteneurs.length : 0)) : enMarche;
    return { mode: "etapes", titre: tous ? "Conteneurs sur la machine après chaque commande" : "Conteneurs en marche après chaque commande", aide: "clique une barre", barres: n, labels: S.map((s) => s.partie || `L${s.l}`), k: S.map((_, k) => k), pied: (i) => `ligne ${S[i].l}, ${S[i].partie === "curl" ? "curl" : "docker " + S[i].partie} : ${n[i]} ${tous ? "conteneur" + (n[i] > 1 ? "s" : "") : "en marche"}` };
  }
  /* 4. SQL : lignes gardées à chaque clause */
  if (r.sql && S.length > 1) {
    const n = S.map((s) => { const x = s.tamis || {}; if (x.genre === "filtre") return +x.garde; if (x.genre === "paquets" && x.paquets && x.paquets.some((p) => p.garde !== undefined)) return x.paquets.filter((p) => p.garde).length; return x.n !== undefined ? +x.n : null; });
    return { mode: "etapes", titre: "Lignes à chaque étape de la requête", aide: "clique une barre", barres: n, labels: S.map((s) => s.partie || `L${s.l}`), k: S.map((_, k) => k), pied: (i) => `${S[i].partie || "étape"} : ${n[i] ?? "?"} ligne${n[i] > 1 ? "s" : ""}` };
  }
  /* 5. PySpark : lignes dans chaque partition, à l'étape affichée */
  if (S.some((s) => s.tamis && s.tamis.t === "spark" && s.tamis.parts)) return { mode: "spark", titre: "Lignes par partition", aide: "à cette étape" };
  /* 6. Boucle : les valeurs qui changent, à la fin de chaque tour */
  if (boucle && boucle.total > 1) {
    const corps = S.map((s, k) => ({ s, k })).filter(({ s, k }) => boucle.tourA[k]);
    const comptes = {};
    corps.forEach(({ s, k }) => { const p = S[k - 1]; Object.keys(s.vars).forEach((n) => { if (nombre(s.vars[n]) !== undefined && (!p || !p.vars[n] || p.vars[n].v !== s.vars[n].v)) comptes[n] = (comptes[n] || 0) + 1; }); });
    const varBoucle = (lignes[boucle.debut - 1].match(/^\s*for\s+(\w+)/) || [])[1];
    const imposes = (suivre || []).filter((n) => corps.some(({ s }) => nombre(s.vars[n]) !== undefined));
    const noms = imposes.length ? imposes.slice(0, 2) : Object.keys(comptes).filter((n) => n !== varBoucle).sort((a, b) => comptes[b] - comptes[a]).slice(0, 2);
    if (noms.length) {
      const fins = [];
      for (let t2 = 1; t2 <= boucle.total; t2++) { let last = -1; boucle.tourA.forEach((x, k) => { if (x === t2) last = k; }); if (last >= 0) fins.push(last); }
      const debuts = [];
      for (let t2 = 1; t2 <= boucle.total; t2++) debuts.push(boucle.tourA.indexOf(t2));
      const couleurs = ["var(--hot)", "var(--g1)"];
      return { mode: "tours", titre: "Valeurs à la fin de chaque tour", aide: "clique un point", labels: fins.map((_, i) => `T${i + 1}`), sauts: debuts, series: noms.map((n, j) => ({ nom: n, v: fins.map((k) => nombre(S[k].vars[n]) ?? null), c: couleurs[j] })),
        pied: (i) => noms.map((n) => `${n} = ${S[fins[i]].vars[n] ? S[fins[i]].vars[n].v : "?"}`).join(" · ") + ` (tour ${i + 1})` };
    }
  }
  /* 7. Tableaux : nombre de lignes à chaque étape qui crée ou change un tableau */
  const pts = [];
  S.forEach((s, k) => {
    const p = S[k - 1];
    Object.keys(s.vars).forEach((n) => { const v = s.vars[n]; if (v.rows === undefined || v.n === undefined) return; const a = p && p.vars[n]; if (!a || a.n !== v.n || JSON.stringify(a.cols) !== JSON.stringify(v.cols)) pts.push({ k, n, lignes: +v.n }); });
  });
  if (pts.length > 1 && !S.some((s) => s.scene != null) && !/sklearn|xgboost/.test(lignes.join("\n")) && new Set(pts.map((x) => x.lignes)).size > 1) return { mode: "etapes", titre: "Taille des tableaux, étape par étape", aide: "clique une barre", barres: pts.map((x) => x.lignes), labels: pts.map((x) => x.n), k: pts.map((x) => x.k), pied: (i) => `${pts[i].n} : ${pts[i].lignes} ligne${pts[i].lignes > 1 ? "s" : ""} (ligne ${S[pts[i].k].l} du code)` };
  return null;
}
function dessinProgression(svg, prog, ctx) {
  const T = (x, y, txt, o = {}) => `<text x="${x}" y="${y}" text-anchor="${o.a || "middle"}" style="fill:${o.c || "var(--soft)"};font:${o.w || 400} ${o.t || 11}px var(--sans)">${esc(String(txt))}</text>`;
  const deux = !!(prog.series && prog.series.length > 1);
  const W = Math.max(320, Math.round(svg.clientWidth || 320)), gx = 52, gy = deux ? 24 : 12, gw = W - 64, gh = deux ? 72 : 84;
  svg.setAttribute("viewBox", `0 0 ${W} 124`);
  let h = "", courant = -1;
  if (prog.mode === "spark") {
    const x = ctx.spark;
    const parts = x ? x.parts.map((p) => p.length) : [];
    if (!parts.length) { svg.innerHTML = T(W / 2, 62, "Pas de tableau Spark à cette étape"); return ""; }
    const mx = Math.max(1, ...parts), bw = Math.min(46, gw / parts.length - 8);
    parts.forEach((n, i) => {
      const cx = gx + ((i + 0.5) * gw) / parts.length, hb = (n / mx) * gh;
      h += `<rect x="${cx - bw / 2}" y="${gy + gh - hb}" width="${bw}" height="${hb}" rx="4" fill="var(--g${i % 8})" opacity=".85"/>` + T(cx, gy + gh - hb - 4, n, { c: "var(--ink)", w: 700 }) + T(cx, gy + gh + 14, `P${i}`);
    });
    svg.innerHTML = h + `<line x1="${gx}" y1="${gy + gh}" x2="${gx + gw}" y2="${gy + gh}" stroke="var(--line)"/>`;
    return `${parts.length} partition${parts.length > 1 ? "s" : ""}, ${parts.reduce((a, b) => a + b, 0)} lignes${x.shuffle ? " · données mélangées (shuffle)" : ""}`;
  }
  if (prog.mode === "etapes") {
    const n = prog.barres.length, mx = Math.max(1, ...prog.barres.filter((v) => v !== null)), bw = Math.max(6, Math.min(56, gw / n - 10));
    prog.k.forEach((k, i) => { if (k <= ctx.k) courant = i; });
    prog.barres.forEach((v, i) => {
      const cx = gx + ((i + 0.5) * gw) / n, hb = v === null ? 0 : Math.max(2, (v / mx) * gh), cur = i === courant;
      h += `<g class="pt-tour" data-i="${i}" tabindex="0" role="button" aria-label="Aller à ${esc(prog.labels[i])} : ${v ?? "?"} lignes"><rect x="${cx - bw / 2 - 3}" y="${gy}" width="${bw + 6}" height="${gh + 18}" fill="transparent"/><rect x="${cx - bw / 2}" y="${gy + gh - hb}" width="${bw}" height="${hb}" rx="4" fill="${cur ? "var(--hot)" : "var(--line)"}"/></g>`;
      if (v !== null) h += T(cx, gy + gh - hb - 4, v, { c: cur ? "var(--hot)" : "var(--ink)", w: cur ? 700 : 500 });
      const place = Math.floor(gw / n / 6.2);
      if ((place >= 4 && n <= 14) || cur) h += T(cx, gy + gh + 14, prog.labels[i].length > Math.max(place, cur ? 10 : 0) ? prog.labels[i].slice(0, Math.max(place, cur ? 10 : 0) - 1) + "…" : prog.labels[i], { c: cur ? "var(--hot)" : "var(--soft)", w: cur ? 700 : 400 });
    });
    h += `<line x1="${gx}" y1="${gy + gh}" x2="${gx + gw}" y2="${gy + gh}" stroke="var(--line)"/>`;
  } else {
    const n = prog.labels.length, toutes = prog.series.flatMap((s) => s.v).filter((v) => v !== null && v !== undefined);
    if (!toutes.length) { svg.innerHTML = ""; return ""; }
    let lo = Math.min(...toutes), hi = Math.max(...toutes);
    if (prog.pct) { lo = 0; hi = Math.max(hi * 1.1, 0.05); } else { const m = (hi - lo) * 0.12 || Math.abs(hi) * 0.1 || 1; lo -= m; hi += m; }
    const X = (i) => gx + (n === 1 ? gw / 2 : (i / (n - 1)) * gw), Y = (v) => gy + gh - ((v - lo) / (hi - lo)) * gh;
    const fmt = (v) => (prog.pct ? `${Math.round(v * 100)} %` : Math.abs(v) >= 1000 ? Math.round(v).toLocaleString("fr-FR") : +v.toPrecision(3));
    courant = prog.mode === "scene" ? ctx.idxScene : prog.mode === "tours" ? (ctx.tour ? ctx.tour - 1 : -1) : -1;
    h += `<line x1="${gx}" y1="${gy + gh}" x2="${gx + gw}" y2="${gy + gh}" stroke="var(--line)"/><line x1="${gx}" y1="${gy}" x2="${gx + gw}" y2="${gy}" stroke="var(--line)" stroke-dasharray="3 3"/>`;
    h += T(gx - 5, gy + 4, fmt(hi), { a: "end" }) + T(gx - 5, gy + gh + 4, fmt(lo), { a: "end" });
    if (courant >= 0) h += `<line x1="${X(courant)}" y1="${gy}" x2="${X(courant)}" y2="${gy + gh}" stroke="var(--line)" stroke-width="2"/>`;
    prog.series.forEach((s) => {
      const p = s.v.map((v, i) => (v === null || v === undefined ? null : `${X(i).toFixed(1)},${Y(v).toFixed(1)}`)).filter(Boolean);
      h += `<polyline points="${p.join(" ")}" fill="none" stroke="${s.c}" stroke-width="2.4" stroke-linejoin="round"/>`;
    });
    for (let i = 0; i < n; i++) {
      const cur = i === courant;
      h += `<g class="pt-tour" data-i="${i}" tabindex="0" role="button" aria-label="Aller à ${esc(prog.labels[i])}"><rect x="${X(i) - 7}" y="${gy}" width="14" height="${gh}" fill="transparent"/>`;
      prog.series.forEach((s) => { if (s.v[i] !== null && s.v[i] !== undefined) h += `<circle cx="${X(i)}" cy="${Y(s.v[i])}" r="${cur ? 5.5 : n > 20 ? 2 : 3.5}" fill="${cur ? s.c : "var(--card)"}" stroke="${s.c}" stroke-width="2"/>`; });
      h += "</g>";
      if (n <= 8 || i === 0 || i === n - 1 || cur) h += T(X(i), gy + gh + 14, prog.labels[i].length > 12 ? prog.labels[i].slice(0, 11) + "…" : prog.labels[i], { c: cur ? "var(--hot)" : "var(--soft)", w: cur ? 700 : 400, a: i === 0 && n > 1 ? "start" : i === n - 1 && n > 1 ? "end" : "middle" });
    }
    if (prog.series.length > 1) h += prog.series.map((s, j) => `<rect x="${gx + j * 74}" y="4" width="10" height="4" rx="2" fill="${s.c}"/>` + T(gx + 14 + j * 74, 10, s.nom, { a: "start", c: s.c, w: 600 })).join("");
  }
  svg.innerHTML = h;
  svg.querySelectorAll(".pt-tour").forEach((g) => {
    const go = () => ctx.choisir(+g.dataset.i);
    g.onclick = go;
    g.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } };
  });
  return courant >= 0 && prog.pied ? prog.pied(courant) : prog.pied ? prog.pied(prog.mode === "etapes" ? prog.barres.length - 1 : prog.labels.length - 1) : "";
}

/* ---------- Curseurs proposés automatiquement quand la leçon n'en a pas ---------- */
const PARAMS_CONNUS = [
  ["test_size", "test_size=", 0.1, 0.5, 0.05, 2, "Part des lignes gardées pour le test"],
  ["max_depth", "max_depth=", 1, 10, 1, 0, "Nombre maximum de questions à la suite"],
  ["n_estimators", "n_estimators=", 1, 200, 1, 0, "Nombre d'arbres"],
  ["learning_rate", "learning_rate=", 0.01, 1, 0.01, 2, "Taille de chaque correction"],
  ["learning_rate_init", "learning_rate_init=", 0.001, 0.3, 0.001, 3, "Vitesse d'apprentissage"],
  ["n_clusters", "n_clusters=", 2, 8, 1, 0, "Nombre de groupes"],
  ["eps", "eps=", 0.1, 5, 0.1, 1, "Rayon du voisinage"],
  ["min_samples", "min_samples=", 2, 15, 1, 0, "Voisins minimum pour former un groupe"],
  ["n_neighbors", "n_neighbors=", 2, 50, 1, 0, "Nombre de voisins regardés"],
  ["n_components", "n_components=", 1, 9, 1, 0, "Nombre de dimensions gardées"],
  ["C", "(C=", 0.01, 10, 0.01, 2, "Liberté du modèle (petit = prudent)"],
  ["max_iter", "max_iter=", 10, 1000, 10, 0, "Nombre maximum d'époques"],
  ["hidden_layer_sizes", "hidden_layer_sizes=(", 1, 12, 1, 0, "Neurones dans la couche cachée"],
  ["LIMIT", "LIMIT ", 1, 20, 1, 0, "Nombre de lignes du résultat"],
  ["head", ".head(", 1, 20, 1, 0, "Nombre de lignes montrées"],
  ["partitions", "repartition(", 1, 12, 1, 0, "Nombre de partitions"],
  ["show", ".show(", 1, 20, 1, 0, "Nombre de lignes montrées"],
];
function curseursDuCode(code, estSql) {
  const c = [], prend = (nom, avant, min, max, pas, dec, aide) => {
    const m = code.match(motif({ avant }));
    if (!m || c.some((x) => x.nom === nom) || c.length >= 3) return;
    const v = +m[1];
    c.push({ nom, avant, min: Math.min(min, v), max: Math.max(max, v), pas, decimales: dec, aide });
  };
  PARAMS_CONNUS.forEach((x) => prend(...x));
  if (estSql) {
    const m = code.match(/(\b[\w.]+(?:\([^)]*\))?\s*(?:>=|<=|<>|>|<|=)\s*)(\d+(?:\.\d+)?)\b/);
    if (m) prend(m[1].replace(/\s+/g, " ").trim(), m[1], 0, Math.max(20, +m[2] * 3), +m[2] % 1 ? 0.1 : 1, +m[2] % 1 ? 1 : 0, "Seuil de la condition");
  } else if (!c.length && !/sklearn|pyspark|keras/.test(code)) {
    code.split("\n").forEach((l) => {
      const m = l.match(/^(\w+)\s*=\s*(-?\d+(?:\.\d+)?)\s*(#.*)?$/);
      const reecrit = m && new RegExp(`^\\s+${m[1]}\\s*[-+*/]?=|^${m[1]}\\s*[-+*/]=`, "m").test(code.split(l).slice(1).join(l));
      if (m && !reecrit && +m[2] !== 0 && c.length < 2) { const v = +m[2], dec = m[2].includes(".") ? 1 : 0; prend(m[1], `${m[1]} = `, Math.min(0, v), Math.max(10, Math.abs(v) * 3), dec ? 0.1 : 1, dec, `Valeur de ${m[1]}`); }
    });
  }
  if (!estSql && c.length < 3) {
    const m = code.match(/(\b[\w.]+(?:\[[^\]]+\]|\([^)]*\))?\s*(?:>=|<=|>|<)\s*)(\d+(?:\.\d+)?)\b/);
    if (m) { const dec = m[2].includes(".") ? 1 : 0; prend("seuil", m[1], 0, Math.max(dec ? 1 : 20, +m[2] * 3), dec ? 0.1 : 1, dec, "Seuil de la comparaison"); }
  }
  return c;
}

/* « Le but » : en haut d'une leçon Docker ou Git, ce qu'on cherche à obtenir, les étapes (cochées quand la ligne a tourné)
   et le schéma de l'état final. Les données viennent de lecons/buts.json. */
const enCode = (t) => esc(t).replace(/`([^`]+)`/g, "<code>$1</code>");
let butReplie = (() => { try { return localStorage.getItem("ap-but") === "1"; } catch (e) { return false; } })();
function htmlBut(b) {
  return `<section class="but-card ${butReplie ? "replie" : ""}" aria-label="Le but de la leçon">
    <div class="but-txt">
      <div class="but-tete"><span class="badge badge-pri">Le but</span><b class="but-phrase">${enCode(b.phrase)}</b>
        <button type="button" class="btn-soft btn-xs but-plier">${butReplie ? "Voir le schéma" : "Masquer"}</button></div>
      ${b.explication ? `<p class="soft petit but-expl">${enCode(b.explication)}</p>` : ""}
      <ol class="but-etapes">${b.etapes.map((e, i) => `<li data-i="${i}"><b class="n">${i + 1}</b><span class="long">${enCode(e.texte)}</span><span class="court">${enCode(e.court || e.texte)}</span></li>`).join("")}</ol>
    </div>
    <div class="but-droite"><p class="soft petit but-legende">À la fin, si tout va bien :</p><div class="but-schema"><p class="soft petit">Le schéma arrive…</p></div></div>
  </section>`;
}
function brancherBut(el) {
  const c = el.querySelector(".but-card");
  if (!c) return;
  c.querySelector(".but-plier").onclick = (ev) => {
    butReplie = !c.classList.toggle("replie") ? false : true;
    ev.target.textContent = butReplie ? "Voir le schéma" : "Masquer";
    try { localStorage.setItem("ap-but", butReplie ? "1" : "0"); } catch (e) {}
    if (typeof refit === "function") refit();
  };
}
/* une étape est faite quand une ligne qui la contient a tourné (et que la condition éventuelle est vraie à ce moment-là) */
function etapeButFaite(e, S, k, err) {
  if (e.exo != null) return !!(L && L.exos && L.exos[e.exo] === "ok");
  if (err && e.ligne != null && err.ligne === e.ligne) return false;
  for (let j = 0; j <= k && j < S.length; j++) {
    const s = S[j], t = s.tamis || {};
    if (e.ligne != null && !(s.l <= e.ligne && e.ligne <= (s.fin || s.l))) continue;
    if (e.sortie && !(s.out || "").includes(e.sortie)) continue;
    const cs = t.conteneurs || [];
    if (e.port && !cs.some((c) => c.etat === "running" && c.ports.some(([h]) => h === e.port))) continue;
    if (e.curl && !(t.curl && t.curl.ok)) continue;
    if (e.conteneur && !cs.some((c) => c.nom === e.conteneur || c.service === e.conteneur)) continue;
    if (e.image && !(t.images || []).some((i) => i.nom === e.image)) continue;
    if (e.volume && !(t.volumes || []).some((v) => v.nom === e.volume)) continue;
    if (e.commits && !((t.commits || []).length >= e.commits)) continue;
    return true;
  }
  return false;
}
/* projets : le schéma est l'état final de la solution de référence (b.schema = {partie, numero}), jamais celui du code en cours */
async function schemaProjet(el, b) {
  if (!b.schema) return;
  const { partie, numero } = b.schema;
  const x = partie === "ecrire" ? L.ecrire.exercice : (L.exercices[numero] || {});
  const code = x.solution || (x.exercice || {}).solution;
  if (!code) return;
  try { schemaBut(el, b, await api("corriger", { code, lecon: L.id, partie, numero })); } catch (e) { /* le schéma reste vide */ }
}
function majButExos(el, b) {
  el.querySelectorAll(".but-etapes li").forEach((li, i) => {
    const f = etapeButFaite(b.etapes[i], [], 0, null);
    li.classList.toggle("fait", f); li.querySelector("b.n").textContent = f ? "✓" : i + 1;
  });
}
function majBut(el, b, S, k, r, stageEl) {
  const err = r.erreur, faits = b.etapes.map((e) => etapeButFaite(e, S, k, err));
  el.querySelectorAll(".but-etapes li").forEach((li, i) => li.classList.toggle("fait", faits[i]));
  el.querySelectorAll(".but-etapes li b.n").forEach((n, i) => { n.textContent = faits[i] ? "✓" : i + 1; });
  if (stageEl) stageEl.insertAdjacentHTML("afterbegin", `<div class="but-mini" aria-label="Étapes du but">${b.etapes.map((e, i) => `<span class="${faits[i] ? "fait" : ""}">${faits[i] ? "✓" : i + 1} ${esc(e.court || e.texte.replace(/`/g, ""))}</span>`).join("")}</div>`);
}
/* le schéma du but : l'état de la machine (ou du dépôt) à la fin du code de départ */
function schemaBut(el, b, r) {
  const z = el.querySelector(".but-schema"), S = r.steps || [];
  if (!z || !S.length || z.dataset.fait) return;
  let s = S[S.length - 1];
  if (b.schema_ligne) s = S.filter((x) => x.l <= b.schema_ligne && b.schema_ligne <= (x.fin || x.l)).pop() || s;
  const t = s.tamis;
  if (!t) return;
  z.dataset.fait = "1";
  if (t.t === "docker") {
    const curl = S.slice(0, S.indexOf(s) + 1).map((x) => x.tamis && x.tamis.curl).filter((c) => c && c.ok).pop();
    z.innerHTML = svgDocker({ ...t, supprimes: [], curl: null }, { but: true, curl, label: "L'état final visé" }).svg;
  } else if (t.t === "terminal") {
    z.innerHTML = htmlTerminal(t, { but: true });
  } else if (t.t === "tests") {
    z.innerHTML = htmlTests(t, { but: true });
  } else if (t.t === "git") {
    z.innerHTML = `<div class="but-git">${t.commits && t.commits.length ? grapheGit(t.commits, t.tete, t.detache, { tete_h: t.tete_h }) + htmlGithub(t) : htmlGit(t)}</div>`;
  }
}

/* ---------- Le cockpit : un seul code (modifiable et surligné), le dessin et la mémoire en face ---------- */
let directActif = (() => { try { return localStorage.getItem("ap-direct") !== "0"; } catch (e) { return true; } })();
function editeurCockpit(el, cfg) {
  const estSql = cfg.lang === "sql", libre = !!cfg.direct;
  /* PySpark : chaque exécution occupe Spark quelques secondes, donc pas de relance à chaque touche (sauf si on coche Direct) */
  const avecSpark = /pyspark|keras/.test(cfg.code || "");
  let direct = avecSpark ? false : directActif;
  el.innerHTML = (cfg.but ? htmlBut(cfg.but) : "") + `<div class="cockpit-grid">
    <div class="pane pane-left">
      ${cfg.consigne ? `<div class="mission-strip">
        <div class="mission-head"><b>${esc(cfg.titre)}</b>${cfg.indices ? '<button type="button" class="btn-soft btn-xs indice">Indice</button>' : ""}</div>
        <div class="mission-body">${esc(cfg.consigne)}</div>
        ${cfg.objectifs ? `<ul class="buts">${cfg.objectifs.map((o) => `<li data-o="${esc(o[0])}"><span class="coche" aria-hidden="true"></span><code>${esc(o[0])}</code> <span>${esc(o[1])}</span></li>`).join("")}</ul>` : ""}
        <div class="aide soft petit" role="status" hidden></div>
      </div>` : ""}
      ${cfg.objectif ? `<div class="objectif-strip">
        <div class="objectif-txt" title="${esc(cfg.objectif)}"><span class="badge-obj">Objectif</span><span class="soft">${esc(cfg.objectif)}</span></div>
        ${libre ? `<label class="direct" title="Relancer le code automatiquement à chaque modification"><input type="checkbox" class="direct-cb"${direct ? " checked" : ""}><span>Direct</span></label>` : ""}
      </div>
      <div class="note-curseur" hidden></div>` : ""}
      <div class="card code-pane">
        <div class="pane-head">
          <span class="editor-title"><span class="dot"></span><span>${esc(cfg.fichier || (estSql ? "requete.sql" : cfg.lang === "docker" || cfg.lang === "git" || cfg.lang === "terminal" ? "commandes.sh" : cfg.lang === "pytest" ? "test_livraisons.py" : "mon_code.py"))}</span><span class="soft" style="font-weight:400">· éditable &amp; surligné</span></span>
          <div class="row" style="gap:6px">
            <span class="count soft">—</span>
            ${cfg.code ? '<button type="button" class="btn-soft btn-xs remettre" title="Remettre le code de départ">↺</button>' : ""}
            ${cfg.suivant ? `<button type="button" class="btn-soft btn-xs go-suite">${esc(cfg.suivant.label)}</button>` : ""}
          </div>
        </div>
        <div class="code-surface">
          <div class="gutter" aria-hidden="true"></div>
          <div class="code-overlay">
            <pre class="code-mirror" aria-hidden="true"></pre>
            <textarea id="${cfg.id}" class="code-textarea" spellcheck="false" autocapitalize="off" aria-label="Le code"></textarea>
          </div>
        </div>
        <div class="transport">
          <div class="scrub-row">
            <input type="range" class="scrub" min="0" max="0" value="0" disabled aria-label="Étape d'exécution">
            <span class="tour-badge" hidden>init</span>
          </div>
          <div class="transport-row">
            <div class="row" style="gap:4px">
              <button type="button" class="reset" disabled title="Début" aria-label="Début">⏮</button>
              <button type="button" class="prev" disabled title="Flèche gauche" aria-label="Étape précédente">←</button>
              <button type="button" class="play" disabled>▶ Auto</button>
              <button type="button" class="next btn-pri" disabled title="Flèche droite">Suivant →</button>
              <button type="button" class="tour" hidden title="Sauter au tour de boucle suivant">Tour ↷</button>
            </div>
            <button type="button" class="exec-btn">${esc(cfg.btnLabel || "Vérifier")} ⌘↵</button>
          </div>
        </div>
      </div>
      <div class="err-slot err-inline" role="status" hidden></div>
      <div class="poignee h" data-cle="dock" role="separator" tabindex="0" aria-orientation="horizontal" aria-label="Hauteur de l'explication et de la sortie" title="Glisser pour redimensionner · double-clic : taille d'origine"></div>
      <div class="dock-bottom">
        <div class="card exp-strip exp-slot" aria-live="polite"><span class="soft petit">${esc(cfg.attente || `Modifie le code puis clique sur « ${cfg.btnLabel || "Vérifier"} » : chaque ligne sera expliquée ici.`)}</span></div>
        <div class="poignee v" data-cle="explication" role="separator" tabindex="0" aria-orientation="vertical" aria-label="Largeur de l'explication et de la sortie" title="Glisser pour redimensionner · double-clic : taille d'origine"></div><div class="card console-strip"><div class="console-head"><span class="label">Sortie écran</span><button type="button" class="console-agrandir" aria-pressed="false" title="Agrandir la sortie">⤢</button></div><pre class="out-slot">—</pre></div>
      </div>
    </div>
    <div class="poignee v" data-cle="colonnes" role="separator" tabindex="0" aria-orientation="vertical" aria-label="Largeur du code et du dessin" title="Glisser pour redimensionner · double-clic : taille d'origine"></div>
    <div class="pane pane-right">
      <div class="msg verdict-box" role="status"></div>
      <div class="row apres"></div>
      <div class="sliders-bar" hidden><div class="sliders"></div><div class="scores tabular" hidden></div></div>
      <div class="card stage-card">
        <div class="stage-head">
          <div class="stage-titre-row"><h3 class="stage-titre">Ce que fait le code en direct</h3><span class="formule soft"></span></div>
          <div class="stage-droite"><div class="legende soft"></div><button type="button" class="btn-soft btn-xs bento-btn" hidden aria-expanded="false"></button></div>
        </div>
        <div class="stage-slot stack" style="gap:10px">
          <div class="stage-empty"><span class="empty-ico">▶</span><div><b>Prêt à visualiser</b><p class="soft petit">Le dessin du code s'affichera ici, en face de lui, sans scroller.</p></div></div>
        </div>
      </div>
      <div class="poignee h" data-cle="bento" role="separator" tabindex="0" aria-orientation="horizontal" aria-label="Hauteur de la courbe et de la mémoire" title="Glisser pour redimensionner · double-clic : taille d'origine"></div>
      <div class="bento" hidden>
        <div class="card curve-card" hidden>
          <div class="bento-head"><b class="curve-titre">Sortie &amp; erreur par tour</b><span class="soft curve-aide">clique un point</span></div>
          <svg class="curve-svg" viewBox="0 0 320 124" role="img" aria-label="Sortie du neurone tour après tour"></svg>
          <div class="bento-foot"><span class="curve-status tabular"></span><span class="curve-cible"></span></div>
        </div>
        <div class="card mem-card">
          <div class="bento-head"><b>Mémoire à cette étape</b><span class="soft">modifiée = encadrée</span></div>
          <div class="mem-slot"></div>
        </div>
      </div>
    </div>
  </div>`;

  brancherBut(el);
  const q = (s) => el.querySelector(s);
  brancherPoignees(el);
  const instance = {};
  el.__cockpit = instance;
  const actuel = () => el.__cockpit === instance;      // un ancien cockpit (leçon quittée) ne touche plus à l'écran
  const ta = q("textarea"), gutter = q(".gutter"), mirror = q(".code-mirror"), btn = q(".exec-btn"), m = q(".msg"), aide = q(".aide");
  const stageEl = q(".stage-slot"), expEl = q(".exp-slot"), outEl = q(".out-slot"), errEl = q(".err-slot");
  const filmRef = { id: 0 };
  const stageCard = q(".stage-card");
  let rafFit = 0, bentoVeut = false, bentoPlace = false;
  const roFit = new ResizeObserver(() => refit());
  const refit = () => { cancelAnimationFrame(rafFit); rafFit = requestAnimationFrame(() => { if (!actuel()) { roFit.disconnect(); return; } ajusterScene(stageCard, stageEl); }); };
  roFit.observe(stageCard); roFit.observe(stageEl);
  const majBento = () => {
    const b = q(".bento-btn"), ouvert = bentoOuvert(bentoPlace);
    q(".bento").hidden = !bentoVeut || !ouvert;
    b.hidden = !bentoVeut || innerWidth < 960;
    const parts = [!q(".curve-card").hidden && "courbe", !q(".mem-card").hidden && "mémoire"].filter(Boolean);
    b.textContent = (parts.join(" et ") || "détails").replace(/^./, (c) => c.toUpperCase()) + (ouvert ? " ▴" : " ▾");
    b.title = ouvert ? "Replier pour agrandir le dessin" : "Afficher sous le dessin";
    b.setAttribute("aria-expanded", String(ouvert && bentoVeut));
  };
  q(".bento-btn").onclick = () => { bentoPref = bentoOuvert(bentoPlace) ? "0" : "1"; try { localStorage.setItem("ap-bento", bentoPref); } catch (e) { /* sans mémoire */ } majBento(); };
  let lastTrace = null, ctrl = null, indiceIdx = 0, rates = 0, jeton = 0, minuteur = 0, kCourant = null, curseurs = [], kAvant = null, progCourant = null, dessinerProgression = () => {}, finAnim = 0;
  const kAvantMaj = () => { kAvant = kCourant; };

  ta.value = cfg.code || "";
  try { const d = cfg.cle && localStorage.getItem(cfg.cle); if (d !== null && d !== "" && d !== undefined) ta.value = d; } catch (e) { /* sans mémoire */ }
  if (cfg.vide) ta.value = "";
  const estSqlActuel = () => (cfg.lang === "terminal" ? "terminal" : cfg.lang === "git" || estCodeGit(ta.value) ? "git" : cfg.lang === "docker" || estCodeDocker(ta.value) ? "docker" : estSql || /^\s*(select\b|with\s+)/i.test(ta.value));
  const synchro = () => { mirror.scrollTop = ta.scrollTop; mirror.scrollLeft = ta.scrollLeft; gutter.scrollTop = ta.scrollTop; };
  const redessinerEditeur = (active = 0, fin = active, err = 0) => { peindreOverlay(ta.value, gutter, mirror, { active, fin, err, estSql: estSqlActuel() }); synchro(); };
  const montrerLigne = () => {
    const on = mirror.querySelector(".on, .bad");
    if (!on) return;
    const y = on.offsetTop - 10;
    if (y < ta.scrollTop || y + on.offsetHeight > ta.scrollTop + ta.clientHeight - 20) { ta.scrollTop = Math.max(0, y - ta.clientHeight / 3); synchro(); }
  };
  const transportActif = (oui) => {
    [".scrub", ".reset", ".prev", ".play", ".next"].forEach((s) => { const b = q(s); if (b) b.disabled = !oui; });
    if (!oui) { q(".tour").hidden = true; q(".tour-badge").hidden = true; q(".count").textContent = "—"; }
  };
  redessinerEditeur();
  stageEl.addEventListener("input", (e) => { if (progCourant && progCourant.mode === "scene" && e.target.closest(".rejeu") && kCourant !== null) dessinerProgression(kCourant, +e.target.value); });
  new ResizeObserver(() => actuel() && redessinerEditeur(...(lastTrace && kCourant !== null && lastTrace.steps[kCourant] ? [lastTrace.steps[kCourant].l, lastTrace.steps[kCourant].fin || lastTrace.steps[kCourant].l] : []))).observe(ta);

  /* Curseurs : ils réécrivent la ligne du code, puis relancent en mode Direct */
  const noteCurseur = () => {
    const box = q(".note-curseur");
    if (!box || !cfg.notes) return;
    const morceaux = curseurs.map((c) => {
      const t = cfg.notes[c.nom], mm = ta.value.match(motif(c));
      if (!t || !mm) return "";
      const val = +mm[1], r = t.find(([max]) => val <= max) || t[t.length - 1];
      return r ? r[1] : "";
    }).filter(Boolean);
    box.hidden = !morceaux.length;
    box.innerHTML = morceaux.length ? `<b>Ce que change ce réglage :</b> <span>${esc(morceaux.join(" "))}</span>` : "";
    box.title = morceaux.join(" ");
  };
  const construireCurseurs = (liste) => {
    const cle = liste.map((c) => c.nom).join(",");
    if (cle === curseurs.map((c) => c.nom).join(",") && curseurs.length) { syncCurseurs(); return; }
    curseurs = liste;
    const box = q(".sliders");
    box.innerHTML = liste.map((c, i) => `<label class="sl-inline" title="${esc(c.aide || "")}"><code>${esc(c.nom)}</code><input type="range" data-i="${i}" min="${c.valeurs ? 0 : c.min}" max="${c.valeurs ? c.valeurs.length - 1 : c.max}" step="${c.valeurs ? 1 : c.pas}" aria-label="${esc(c.nom)} : ${esc(c.aide || "")}"><output></output></label>`).join("");
    box.querySelectorAll("input").forEach((inp) => {
      const c = liste[+inp.dataset.i];
      inp.oninput = () => {
        const val = valeurCurseur(c, inp);
        inp.nextElementSibling.textContent = val;
        if (!motif(c).test(ta.value)) return;
        ta.value = ta.value.replace(motif(c), (c.avant || c.nom + "=") + val);
        try { if (cfg.cle) localStorage.setItem(cfg.cle, ta.value); } catch (e) { /* sans mémoire */ }
        redessinerEditeur();
        noteCurseur();
        kAvantMaj();
        planifier(c.ligne || 0, true);
      };
    });
    syncCurseurs();
    majBarre();
  };
  const syncCurseurs = () => {
    q(".sliders").querySelectorAll("input").forEach((inp) => {
      const c = curseurs[+inp.dataset.i], mm = ta.value.match(motif(c));
      inp.disabled = !mm;
      if (!mm) { inp.nextElementSibling.textContent = "—"; return; }
      inp.value = c.valeurs ? Math.max(0, c.valeurs.indexOf(+mm[1])) : mm[1];
      inp.nextElementSibling.textContent = mm[1];
    });
    noteCurseur();
  };
  const majBarre = () => { const sc = q(".scores"); q(".sliders-bar").hidden = !curseurs.length && sc.hidden; };
  construireCurseurs(cfg.curseurs && cfg.curseurs.length ? cfg.curseurs : cfg.curseursAuto ? detecterCurseurs(ta.value) : []);

  /* Exécution (bouton, Ctrl + Entrée, ou mode Direct) */
  const planifier = (depart = 0, force = false) => {
    if (!libre || (!direct && !force)) { if (lastTrace && libre) { transportActif(false); lastTrace = null; redessinerEditeur(); } return; }
    clearTimeout(minuteur);
    q(".count").textContent = "…";
    minuteur = setTimeout(() => { if (actuel()) executer({ garder: true, depart }).catch(() => {}); }, 450);
  };
  const executer = async (o = {}) => {
    const code = ta.value.replace(/\s+$/, "");
    if (!code) { m.className = "msg verdict-box non"; m.textContent = "Écrire d'abord le code."; return; }
    const moi = ++jeton;
    q(".count").textContent = "…";
    if (!lastTrace) stageEl.innerHTML = `<div class="stage-empty"><span class="empty-ico" aria-hidden="true">⏳</span><div><b>Python exécute le code…</b><p class="soft petit">${/pyspark/.test(code) ? (sparkPret ? "Spark est déjà démarré : quelques secondes." : "La première fois, Spark démarre un programme Java : compte 10 à 20 secondes. Ensuite, c'est plus rapide.") : /keras/.test(code) ? (kerasPret ? "Le réseau s'entraîne : quelques secondes." : "La première fois, Keras se charge : compte 10 à 20 secondes. Ensuite, c'est plus rapide.") : /sklearn|xgboost|shap|umap/.test(code) ? "Les modèles s'entraînent : quelques secondes." : "Un instant."}</p></div></div>`;
    const r = await cfg.run(code);
    if (/pyspark/.test(code) && !r.erreur) sparkPret = true;
    if (/keras/.test(code) && !r.erreur) kerasPret = true;
    if (moi !== jeton || !el.isConnected || !actuel()) return;
    afficher(r, code, o);
    if (r.verdict && r.verdict.ok && cfg.ok) await cfg.ok(q(".apres"));
    else if (r.verdict && !r.verdict.ok && cfg.rate) cfg.rate(q(".apres"), ++rates);
  };
  btn.onclick = () => occupe(btn, () => executer({ debut: cfg.debut }));
  q(".console-agrandir").onclick = (e) => { const on = q(".dock-bottom").classList.toggle("console-grande"); e.currentTarget.setAttribute("aria-pressed", String(on)); e.currentTarget.title = on ? "Revenir à l'explication" : "Agrandir la sortie"; };

  const afficher = (r, code, o) => {
    if (ctrl) ctrl.stop();
    lastTrace = r;
    if (r.verdict) { m.className = "msg verdict-box " + (r.verdict.ok ? "oui" : "non"); m.textContent = (r.verdict.ok ? "✓ " : "") + (r.verdict.t || (r.verdict.ok ? "C'est juste." : "")); }
    else { m.className = "msg verdict-box"; m.textContent = ""; }
    el.querySelectorAll(".buts li").forEach((x) => { const ok = !!(r.objectifs || {})[x.dataset.o]; x.classList.toggle("ok", ok); x.querySelector(".coche").textContent = ok ? "✓" : ""; });
    if (r.verdict) q(".apres").innerHTML = "";
    const err = r.erreur;
    errEl.classList.remove("perime");
    errEl.hidden = !err;
    errEl.innerHTML = err ? `<b>${r.sql ? "La base refuse la requête" : r.docker ? "Docker refuse la commande" : r.tests_py ? "pytest ne peut pas lancer les tests" : r.git ? "Commande refusée" : "Python s'est arrêté"}${err.ligne ? " · ligne " + err.ligne : ""} :</b> ${esc(err.fr)}${err.brut ? `<pre>${esc(err.brut)}</pre>` : err.msg ? ` <code>${esc(err.type)}: ${esc(err.msg)}</code>` : ""}` : "";
    if (cfg.curseursAuto && !(cfg.curseurs && cfg.curseurs.length)) construireCurseurs(detecterCurseurs(code)); else syncCurseurs();

    const S = r.steps || [], lignes = code.split("\n");
    const neur = cfg.dessin && cfg.dessin.neurone ? cfg.dessin.neurone : !r.sql && !r.docker && !r.git ? detecterNeurone(code) : null;
    const D = neur ? { ...(cfg.dessin || {}), neurone: neur } : cfg.dessin || null;
    const expl = cfg.explications && code === (cfg.codeOrigine || "").replace(/\s+$/, "") ? cfg.explications : null;
    const boucle = trouverBoucle(S, lignes, neur, D && D.boucle);
    const tours = neur ? resumeTours(S, neur, boucle) : [];
    const prog = construireProgression(r, S, lignes, boucle, neur, D && D.suivre);
    progCourant = prog;

    /* Scores (train / test) lus dans les variables de la dernière étape */
    const der = S.length ? S[S.length - 1].vars : {};
    const sc = Object.keys(der).filter((n) => /^score/i.test(n) && !isNaN(+der[n].v));
    const scEl = q(".scores");
    scEl.hidden = !sc.length;
    scEl.innerHTML = sc.map((n) => `<span>${esc(n.replace(/^score_?/i, "") || n)} <b class="${/test/i.test(n) ? "hot" : ""}">${Math.round(+der[n].v * 100)} %</b></span>`).join("");
    majBarre();

    q(".bento").hidden = true;
    q(".curve-card").hidden = !tours.length && !prog;
    q(".curve-titre").textContent = prog ? prog.titre : "Sortie & erreur par tour";
    q(".curve-aide").textContent = prog ? prog.aide : "clique un point";
    q(".stage-card").classList.toggle("avec-progression", !!(prog && prog.mode === "scene"));
    q(".stage-titre").textContent = neur ? "Le neurone en direct" : "Ce que fait le code en direct";
    q(".legende").innerHTML = neur ? '<span><i class="lg lg-pos"></i>poids +</span><span><i class="lg lg-neg"></i>poids −</span><span><i class="lg lg-ok"></i>cible</span>' : `<span>${r.sql ? "SQL" : `${S.length} ${r.tests_py ? "test" : r.docker || r.git ? "commande" : "étape"}${S.length > 1 ? "s" : ""}`}</span>`;
    q(".formule").textContent = "";

    if (!S.length) {
      kCourant = null;
      transportActif(false);
      redessinerEditeur(0, 0, err ? err.ligne : 0);
      stageEl.innerHTML = `<div class="stage-empty"><span class="empty-ico">!</span><div><b>Aucune étape à afficher</b><p class="soft petit">${err ? "Corriger la ligne surlignée en rouge dans le code." : "Vérifier le code."}</p></div></div>`;
      ecrireSortie(outEl, r.sortie ? r.sortie.replace(/\n$/, "") : "—");
      expEl.innerHTML = '<span class="soft petit">Rien à expliquer pour l\'instant.</span>';
      return;
    }
    const tete = boucle && S.filter((s) => s.l === boucle.debut).length > 2 ? boucle.debut : 0;
    const dessiner = (k) => {
      if (!actuel()) { ctrl.stop(); return; }
      const s = S[k], p = k ? S[k - 1] : null;
      kCourant = k;
      cancelAnimationFrame(filmRef.id);
      redessinerEditeur(s.l, s.fin || s.l, err ? err.ligne : 0);
      montrerLigne();
      q(".count").textContent = `${k + 1} / ${S.length}`;
      q(".scrub").value = k;
      const tb = q(".tour-badge");
      tb.hidden = !boucle;
      if (boucle) tb.textContent = boucle.tourA[k] ? `tour ${boucle.tourA[k]}/${boucle.total}` : s.l < boucle.debut ? "init" : "fin";
      const x = (expl || {})[s.cle || s.l] || (r.sql || r.docker || r.git ? s : r.lignes[s.l]) || { fr: "", morceaux: [] };
      expEl.innerHTML = `<div class="exp-strip-head"><b class="fr">${esc(s.note || x.fr)}</b><span class="badge badge-pri">${s.fin && s.fin !== s.l ? `L${s.l}–${s.fin}` : `L${s.l}`}</span></div>`
        + (s.calc ? `<p class="calc-mini">${esc(s.calc)}</p>` : "")
        + ((x.morceaux || []).length ? `<dl>${x.morceaux.map((q2) => `<dt>${esc(q2[0])}</dt><dd>${esc(q2[1])}</dd>`).join("")}</dl>` : "")
        + (x.sans ? `<p class="sans"><b>Sans cette ligne :</b> ${esc(x.sans)}</p>` : "");
      ecrireSortie(outEl, s.out ? s.out.replace(/\n$/, "") : "—", r.git || r.docker ? s.nouveau || "" : undefined);
      const res = peindreScene(stageEl, r, s, p, D, lignes, filmRef, q(".mem-slot"));
      if (cfg.but) { if (!cfg.but.schema) schemaBut(el, cfg.but, r); majBut(el, cfg.but, S, k, r, stageEl); }
      q(".formule").textContent = res.formule || "";
      q(".mem-card").hidden = !res.aDessin || !q(".mem-slot").innerHTML.trim();
      bentoVeut = !!(res.aDessin || tours.length || prog) && !(q(".curve-card").hidden && q(".mem-card").hidden);
      bentoPlace = s.scene != null;
      majBento();
      refit();
      if (tours.length) {
        dessinCourbe(q(".curve-svg"), tours, boucle.tourA[k], (j) => { ctrl.stop(); ctrl.aller(j); });
        const t = tours[tours.length - 1];
        q(".curve-status").textContent = `Dernier tour : ${(t.sortie * 100).toFixed(1)} %${t.erreur !== undefined ? ` (écart ${Math.abs(t.erreur).toFixed(2)})` : ""}`;
        q(".curve-cible").textContent = t.vrai !== undefined ? `cible = ${t.vrai.toFixed(2)}` : "";
      }
      if (prog) dessinerProgression(k);
      if (k === S.length - 1 && cfg.fin && (!err || cfg.plante)) cfg.fin();
    };
    dessinerProgression = (k, idxForce) => {
      if (!actuel()) return;
      const s = S[k], rj = stageEl.querySelector(".rejeu input");
      const idxScene = idxForce !== undefined ? idxForce : rj ? +rj.value : k >= (prog.kScene ?? Infinity) ? (prog.labels || []).length - 1 : -1;
      const pied = dessinProgression(q(".curve-svg"), prog, {
        k, s, tour: boucle ? boucle.tourA[k] : 0, idxScene,
        spark: (() => { for (let j = k; j >= 0; j--) { const t = S[j].tamis; if (t && t.t === "spark" && t.parts) return t; } return null; })(),
        choisir: (i) => {
          ctrl.stop();
          if (prog.mode === "etapes") ctrl.aller(prog.k[i]);
          else if (prog.mode === "tours") ctrl.aller(prog.sauts[i]);
          else if (prog.mode === "scene") {
            if (!stageEl.querySelector(".rejeu input")) ctrl.aller(prog.kScene);
            const inp = stageEl.querySelector(".rejeu input");
            if (inp) { inp.value = i; inp.dispatchEvent(new Event("input", { bubbles: true })); }
          }
        },
      });
      q(".curve-status").textContent = pied || "";
      q(".curve-cible").textContent = "";
      if (rj && idxForce === undefined) { clearTimeout(finAnim); finAnim = setTimeout(() => { if (progCourant === prog && kCourant === k) dessinerProgression(k); }, 2900); }
    };
    ctrl = brancherTransport(el, S, dessiner, tete);
    actifLecteur = { prev: () => { ctrl.stop(); ctrl.aller(ctrl.getK() - 1); }, next: () => { ctrl.stop(); ctrl.aller(ctrl.getK() + 1); }, stop: ctrl.stop, vivant: () => el.isConnected && el.offsetParent !== null };
    let k0;
    if (err) k0 = S.length - 1;
    else if (o.garder && o.depart) k0 = Math.max(0, S.findIndex((s) => s.l === o.depart));
    else if (o.garder && kAvant !== null) k0 = Math.min(kAvant, S.length - 1);
    else if (o.debut === "fin") k0 = S.length - 1;
    else if (neur) k0 = Math.max(0, S.findIndex((s) => s.vars[neur.sortie] !== undefined));
    else k0 = 0;
    ctrl.aller(k0);
  };

  /* le code a changé depuis la dernière exécution : le verdict et l'erreur affichés ne le concernent plus */
  const perimer = () => {
    const nom = btn.textContent.replace(/[⌘↵]/g, "").trim() || "Exécuter";
    [errEl, m].forEach((x) => {
      if (x.hidden || !x.textContent.trim() || x.classList.contains("perime")) return;
      x.classList.add("perime");
      x.insertAdjacentHTML("afterbegin", `<span class="perime-note">Ce message vient de l'exécution précédente. Cliquer sur « ${esc(nom)} » pour relancer le code.</span>`);
    });
  };
  ta.addEventListener("input", () => {
    try { if (cfg.cle) localStorage.setItem(cfg.cle, ta.value); } catch (e) { /* sans mémoire */ }
    kAvantMaj();
    syncCurseurs();
    redessinerEditeur();
    if (libre && direct) planifier(); else { perimer(); if (lastTrace) { if (ctrl) ctrl.stop(); lastTrace = null; transportActif(false); } }
  });
  ta.addEventListener("scroll", synchro);
  let sortir = false;
  ta.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") { e.preventDefault(); btn.click(); return; }
    if (e.key === "Escape") { sortir = true; return; }
    const mettre = (x) => { e.preventDefault(); ta.setRangeText(x, ta.selectionStart, ta.selectionEnd, "end"); ta.dispatchEvent(new Event("input")); };
    if (e.key === "Tab" && !e.shiftKey && !sortir) { mettre("    "); return; }
    if (e.key === "Tab" && e.shiftKey && !sortir) {
      e.preventDefault();
      const s = ta.selectionStart, ls = ta.value.lastIndexOf("\n", s - 1) + 1;
      if (ta.value.slice(ls, ls + 4) === "    ") { ta.setRangeText("", ls, ls + 4, "end"); ta.setSelectionRange(Math.max(ls, s - 4), Math.max(ls, s - 4)); ta.dispatchEvent(new Event("input")); }
      return;
    }
    if (e.key === "Enter" && !e.metaKey && !e.ctrlKey && !e.isComposing) {
      const l = ta.value.slice(0, ta.selectionStart).split("\n").pop();
      mettre("\n" + l.match(/^ */)[0] + (/:\s*$/.test(l) ? "    " : ""));
    }
    sortir = false;
  });
  const cb = q(".direct-cb");
  if (cb) cb.onchange = () => {
    direct = cb.checked;
    if (!avecSpark) { directActif = direct; try { localStorage.setItem("ap-direct", directActif ? "1" : "0"); } catch (e) { /* sans mémoire */ } }
    if (direct) planifier();
  };
  const charger = (code) => {
    ta.value = code;
    try { if (cfg.cle) localStorage.setItem(cfg.cle, ta.value); } catch (e) { /* sans mémoire */ }
    clearTimeout(minuteur); kAvant = null;
    if (cfg.curseursAuto && !(cfg.curseurs && cfg.curseurs.length)) construireCurseurs(detecterCurseurs(code)); else syncCurseurs();
    redessinerEditeur(); ta.scrollTop = 0; synchro();
    occupe(btn, () => executer({ debut: cfg.debut }));
  };
  if (cfg.code && q(".remettre")) q(".remettre").onclick = () => charger(cfg.code);
  if (cfg.suivant && q(".go-suite")) q(".go-suite").onclick = cfg.suivant.action;
  if (cfg.indices && q(".indice")) q(".indice").onclick = () => { aide.hidden = false; aide.textContent = cfg.indices[indiceIdx]; indiceIdx = Math.min(indiceIdx + 1, cfg.indices.length - 1); };
  if (cfg.autorun) executer({ debut: cfg.debut }).catch(() => {});

  return { ta, btn, executer, redessinerEditeur, charger };
}

/* Schéma d'un arbre de décision : chaque question est une boîte, chaque feuille une réponse. */
const COULEURS_CLASSES = ["var(--fill)", "var(--hot)", "#2f9e44", "#e8590c", "#1971c2", "#9c36b5"];
function dessinArbre(racine, s) {
  const HB = 50, EX = 14, EY = 46, fois = (k) => (k * 100).toFixed(0) + " %", lignes = (k) => `${k} ligne${k > 1 ? "s" : ""}`;
  const plusLong = (n) => Math.max((n.q || "").length + 2, n.q ? Math.max(plusLong(n.oui), plusLong(n.non)) : 0);
  const LB = Math.max(150, Math.ceil(plusLong(racine) * 7.4 + 18));
  const nb = (n) => (n.q ? nb(n.oui) + nb(n.non) : 1);
  const prof = (n) => (n.q ? 1 + Math.max(prof(n.oui), prof(n.non)) : 0);
  const texteFeuille = (n) => (s.regression ? [`${s.cible} ≈ ${n.v}`, lignes(n.n)] : [`${s.cible} = ${s.classes ? s.classes[n.k] : n.k}`, `${fois(n.pk)} de ${lignes(n.n)}`]);
  const plusLongF = (n) => (n.q ? Math.max(plusLongF(n.oui), plusLongF(n.non)) : Math.max(texteFeuille(n)[0].length * 7.4, texteFeuille(n)[1].length * 6.4) + 18);
  const LF = Math.min(LB, Math.max(96, Math.ceil(plusLongF(racine)), Math.ceil((LB - EX) / 2)));
  const W = nb(racine) * (LF + EX) - EX + 8, H = (prof(racine) + 1) * (HB + EY) - EY + 8;
  const couleur = (n) => (s.regression ? "var(--bg)" : COULEURS_CLASSES[n.k % COULEURS_CLASSES.length]);
  const texteSur = (n) => (s.regression ? "var(--ink)" : n.k === 0 ? "var(--on)" : "#fff");
  let traits = "", boites = "", gauche = 0;
  const place = (n, d) => {
    let x;
    if (n.q) { const a = place(n.oui, d + 1), b = place(n.non, d + 1); x = (a.x + b.x) / 2; n._f = [a, b]; }
    else { x = 4 + gauche * (LF + EX) + LF / 2; gauche++; }
    n._x = x; n._y = 4 + d * (HB + EY);
    return { x, y: n._y, n };
  };
  place(racine, 0);
  const dessine = (n) => {
    const x = n._x - LB / 2, y = n._y;
    if (n.q) {
      n._f.forEach((f, i) => {
        const mx = (n._x + f.x) / 2, my = y + HB + EY / 2;
        traits += `<path d="M${n._x} ${y + HB} C${n._x} ${my},${f.x} ${my},${f.x} ${f.y}" fill="none" stroke="var(--line)" stroke-width="2"/>`
          + `<text x="${mx + (i ? 6 : -6)}" y="${my - 2}" text-anchor="${i ? "start" : "end"}" class="arbre-oui">${i ? "non" : "oui"}</text>`;
        dessine(f.n);
      });
      boites += `<rect x="${x}" y="${y}" width="${LB}" height="${HB}" rx="7" fill="var(--card)" stroke="var(--ink)" stroke-width="1.4"/>`
        + `<text x="${n._x}" y="${y + 21}" text-anchor="middle" class="arbre-q">${esc(n.q)} ?</text>`
        + `<text x="${n._x}" y="${y + 39}" text-anchor="middle" class="arbre-n">${lignes(n.n)} · ${s.regression ? "var." : "gini"} ${n.g}</text>`;
    } else {
      const [rep, det] = texteFeuille(n).map(esc);
      boites += `<rect x="${n._x - LF / 2}" y="${y}" width="${LF}" height="${HB}" rx="7" fill="${couleur(n)}" stroke="${s.regression ? "var(--ink)" : "none"}" stroke-width="1.4"/>`
        + `<text x="${n._x}" y="${y + 21}" text-anchor="middle" class="arbre-q" style="fill:${texteSur(n)}">${rep}</text>`
        + `<text x="${n._x}" y="${y + 39}" text-anchor="middle" class="arbre-n" style="fill:${texteSur(n)}">${det}</text>`
        + (n.suite ? `<text x="${n._x}" y="${y + HB + 14}" text-anchor="middle" class="arbre-n">+ ${n.suite} question${n.suite > 1 ? "s" : ""} cachée${n.suite > 1 ? "s" : ""}</text>` : "");
    }
  };
  dessine(racine);
  const z = zoomArbre, taille = z ? `width="${Math.round(W * z)}" height="${Math.round((H + 16) * z)}"` : `class="fit" width="${W}" height="${H + 16}"`;
  return `<div class="arbre-schema"><div class="arbre-zoom" role="group" aria-label="Taille du schéma"><button type="button" class="btn-soft btn-xs" data-z="-" aria-label="Réduire le schéma">−</button><button type="button" class="btn-soft btn-xs" data-z="0" aria-pressed="${!z}">Ajuster</button><button type="button" class="btn-soft btn-xs" data-z="+" aria-label="Agrandir le schéma">+</button></div><div class="arbre-vue"><svg ${taille} viewBox="0 0 ${W} ${H + 16}" data-w="${W}" role="img" aria-label="Schéma de l'arbre de décision">${traits}${boites}</svg></div></div>`;
}
let zoomArbre = 0, vueClasses = "arbre";
document.addEventListener("click", (e) => {
  const b = e.target.closest(".arbre-zoom button");
  if (!b) return;
  const wrap = b.closest(".arbre-schema"), svg = wrap.querySelector(".arbre-vue svg"), W = +svg.dataset.w, H = svg.viewBox.baseVal.height;
  const echelle = svg.getBoundingClientRect().width / W;
  zoomArbre = b.dataset.z === "0" ? 0 : Math.min(2.5, Math.max(0.3, echelle * (b.dataset.z === "+" ? 1.25 : 0.8)));
  if (zoomArbre) { svg.classList.remove("fit"); svg.setAttribute("width", Math.round(W * zoomArbre)); svg.setAttribute("height", Math.round(H * zoomArbre)); }
  else { svg.classList.add("fit"); svg.setAttribute("width", W); svg.setAttribute("height", H); }
  wrap.querySelector('[data-z="0"]').setAttribute("aria-pressed", String(!zoomArbre));
});
function sceneArbre(el, s) {
  const E = s.etapes, n = E.length - 1, pc = (v) => (v * 100).toFixed(0) + " %";
  const mesure = (v) => (s.regression ? `${v.toFixed(2)}` : pc(v));
  el.innerHTML = `<p class="name">${esc(s.modele)} · ${s.lignes} lignes pour apprendre · ${s.colonnes} colonne${s.colonnes > 1 ? "s" : ""}</p>`
    + (n > 0 ? `<label class="rejeu"><span>Faire pousser l'arbre <output></output></span><input type="range" min="0" max="${n}" value="${n}"></label>` : "")
    + `<p class="soft petit erreurs"></p><div class="dess"></div>`;
  const d = el.querySelector(".dess"), inp = el.querySelector("input"), out = el.querySelector("output"), err = el.querySelector(".erreurs");
  const voir = (i) => {
    const e = E[i];
    if (out) out.textContent = e.t;
    err.innerHTML = `${s.regression ? "Erreur moyenne" : "Erreurs"} : <b>${mesure(e.train)}</b> sur les lignes d'apprentissage`
      + (e.test != null ? ` · <b>${mesure(e.test)}</b> sur les lignes de test` : "");
    d.innerHTML = dessinArbre(e.arbre, s);
  };
  if (inp) inp.oninput = () => voir(+inp.value);
  voir(n);
}

async function occupe(b, f) { const t = b.textContent; b.disabled = true; b.textContent = "Calcul…"; const att = setTimeout(() => { b.textContent = "Patiente…"; }, 3000); try { await f(); } catch (e) { if (e.message !== "api" && !(e instanceof TypeError)) throw e; } finally { clearTimeout(att); b.disabled = false; b.textContent = t; } }

/* ---------- SQL : une étape de la requête ---------- */
function htmlSql(t) {
  const ou = t.dans ? `<p class="soft petit">Dans ${esc(t.dans)}, avant la requête principale</p>` : "";
  const vu = (v) => (v === "NULL" ? ' class="trou"' : ""), pl = (n, m) => `${n} ${m}${n > 1 ? "s" : ""}`;
  const reste = (t.rows || t.paquets).length < t.n ? `<p class="soft petit">et ${t.n - (t.rows || t.paquets).length} de plus</p>` : "";
  if (t.genre === "paquets") {
    const filtre = t.paquets.some((p) => p.garde !== undefined), g = t.paquets.filter((p) => p.garde).length;
    return `${ou}<p class="name soft">${t.cles ? `${pl(t.n, "paquet")}, par ${esc(t.cles)}` : "Toutes les lignes ensemble"}${filtre ? ` : ${g} gardé${g > 1 ? "s" : ""}` : ""}</p><div class="paquets">${t.paquets.map((p, i) => `<div class="pq ${p.garde === false ? "non-garde" : ""}" style="--c:var(--g${i % 8})"><p><b>${esc(p.cle)}</b> <span class="soft petit">${pl(p.n, "ligne")}</span>${p.garde !== undefined ? ` <span class="petit">${p.garde ? "True" : "False"}</span>` : ""}</p>${p.calculs.map((c) => `<p class="calcul-p"><span class="soft">${esc(c.f)}</span> ${c.vals.length ? `<span class="vals">${c.vals.map((v) => `<i${vu(v)}>${esc(v)}</i>`).join("")}</span> → ` : "→ "}<strong>${esc(c.res)}</strong></p>`).join("")}</div>`).join("")}</div>${reste}`;
  }
  const filtre = t.genre === "filtre", fen = t.genre === "fenetre";
  const titre = filtre ? `${pl(t.garde, "ligne")} gardée${t.garde > 1 ? "s" : ""} sur ${t.n}` : fen ? esc(t.f) : `${t.final ? "Résultat : " : ""}${pl(t.n, "ligne")}${t.avant !== undefined && t.avant !== t.n ? `, au lieu de ${t.avant} avant la jointure` : ""}`;
  return `${ou}<div class="tab sqlt ${filtre ? "tamis" : ""}"><table><caption>${titre}</caption><thead><tr>${filtre ? '<th class="col">réponse</th>' : ""}${t.cols.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${t.rows.map((r, i) => `<tr data-r="${i}" class="${fen && i && t.coupes.includes(i) ? "coupe" : ""}">${filtre ? `<td class="${t.reponse[i] === true ? "pris" : t.reponse[i] === null ? "trou" : ""}">${t.reponse[i] === null ? "NULL" : t.reponse[i] ? "True" : "False"}</td>` : ""}${r.map((v) => `<td class="${filtre && t.reponse[i] !== true ? "laisse" : v === "NULL" ? "trou" : ""}">${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${reste}${fen ? '<label class="rejeu"><span>Ligne à calculer<output></output></span><input type="range" min="0" step="1"></label><p class="petit leg"><span class="fond">lignes regardées</span><span style="color:var(--hot)">ligne calculée</span></p>' : ""}`;
}
function glisser(el, t) {
  const inp = el.querySelector("input"), tr = [...el.querySelectorAll("tr[data-r]")];
  inp.max = tr.length - 1; inp.value = Math.min(2, tr.length - 1);
  const voir = () => {
    const k = +inp.value, v = new Set(t.vue[k]);
    tr.forEach((x, i) => { x.classList.toggle("vue", v.has(i)); x.classList.toggle("moi", i === k); });
    el.querySelector("output").textContent = `${k + 1} sur ${tr.length}`;
  };
  inp.oninput = voir; voir();
}

/* ---------- Spark ---------- */
function htmlSpark(t) {
  const n = t.plan.length, fait = !!t.action;
  const plan = `<ol class="plan ${fait ? "fait" : ""}">${t.plan.map((p, i) => `<li class="${t.memoire && t.memoire[1] && i < t.memoire[0] ? "garde" : ""} ${!fait && i >= n - t.neufs ? "neuf" : ""}">${esc(p)}</li>`).join("")}${fait ? `<li class="go">${esc(t.action)}()</li>` : ""}</ol>`;
  const total = (b) => b.reduce((a, x) => a + x.length, 0);
  const boite = (b, i, cols, o) => {
    const garde = o.garde && o.garde[i], nb = garde ? garde.filter(Boolean).length : b.length;
    return `<div class="part" ${o.bord ? `style="--c:var(--g${i % 8})"` : ""}><p class="petit"><b>Partition ${i}</b> <span class="soft">${garde ? `${nb} sur ${b.length}` : `${nb} ligne${nb > 1 ? "s" : ""}`}</span></p>${b.length ? `<div class="tab"><table><thead><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${b.slice(0, 8).map((l, r) => `<tr${o.origine && o.origine[i][r] !== null ? ` class="venu" style="--c:var(--g${o.origine[i][r] % 8})"` : ""}>${l.map((x, k) => `<td class="${garde ? (garde[r] ? "pris" : "laisse") : t.neuves[k] && o.neuf ? "pris" : x === "null" ? "trou" : ""}">${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${b.length > 8 ? `<p class="soft petit">et ${b.length - 8} de plus</p>` : ""}` : '<p class="soft petit">vide</p>'}</div>`;
  };
  const zoneEl = (b, cols, o) => `<div class="parts-spark ${o.garde ? "tamis" : ""}">${b.map((x, i) => boite(x, i, cols, o)).join("")}</div>`;
  const etat = fait ? `<p class="petit"><b>${esc(t.action)} est une action :</b> ${t.memoire ? (t.memoire[1] ? "Spark repart du tableau gardé en mémoire." : "Spark exécute tout le plan et le garde en mémoire.") : "Spark exécute maintenant tout le plan."}</p>` : '<p class="petit"><b>Noté, pas encore calculé.</b> <span class="soft">Aperçu de ce que Spark obtiendrait.</span></p>';
  let corps;
  if (t.source) {
    const titre = (x) => `<p class="soft petit" style="margin-top:8px">${x}</p>`, n1 = t.source.length, bouge = t.shuffle;
    corps = titre(`Avant : ${n1} partition${n1 > 1 ? "s" : ""}`) + zoneEl(t.source, t.cols_source, { bord: true });
    if (t.droite) corps += titre(t.droite.copie ? `${esc(t.droite.nom)} est copié sur chaque partition` : esc(t.droite.nom)) + zoneEl(t.droite.parts, t.droite.cols, {});
    if (t.groupe) corps += titre(`Shuffle par ${esc(t.groupe.cle)}`) + zoneEl(t.groupe.parts, t.cols_source, { origine: t.groupe.origine }) + titre("Résultat : une ligne par groupe");
    else corps += titre(`Après : ${total(t.parts)} lignes. ${bouge ? "Shuffle." : "Pas de shuffle."}`);
    corps += zoneEl(t.parts, t.cols, { origine: t.origine });
  } else corps = zoneEl(t.parts, t.cols, { garde: t.garde, neuf: true });
  return `<p class="name soft">Le plan de ${esc(t.nom)}</p>${plan}${etat}<div class="${fait ? "" : "apercu"}">${corps}</div>`;
}

/* ---------- Tableaux ---------- */
/* Les leçons d'API : toi dehors, ton application avec ses guichets (une adresse, ses paramètres, la fonction qui répond),
   le modèle chargé une fois, et la dernière question qui fait l'aller-retour (ou se fait refuser). */
function svgApi(t, opts = {}) {
  const W = 640, X0 = 150, GX = 170, FX = 335, MX = 498, coupe = (x, n) => (x.length > n ? x.slice(0, n - 1) + "…" : x);
  const tx = (x, y, s, c = "", a = "") => `<text x="${x}" y="${y}" class="${c}"${a}>${esc(s)}</text>`;
  const routes = t.routes, haut = (r) => 46 + Math.max(1, r.params.length) * 15;
  let y = 56, corps = "";
  const geo = { routes: {}, modeles: {} };
  if (!routes.length) {
    corps += `<rect x="${GX}" y="${y}" width="${FX + 130 - GX}" height="80" rx="10" class="dks-vide"/>` + tx((GX + FX + 130) / 2, y + 44, "aucun guichet : on ne peut rien lui demander", "soft petit", ' text-anchor="middle"');
    y += 100;
  }
  routes.forEach((r) => {
    const h = haut(r), cy = y + h / 2;
    geo.routes[r.fonction] = { y: cy, haut: y - 7, bas: y + h + 7, modeles: r.modeles };
    corps += `<rect x="${GX}" y="${y}" width="140" height="${h}" rx="10" class="api-gui"/>
      ${tx(GX + 70, y + 20, `${r.methode} ${coupe(r.chemin, 14)}`, "mono b petit bleu", ' text-anchor="middle"')}
      ${(r.params.length ? r.params : [["", "", false]]).map(([n, ty, def], i) => tx(GX + 70, y + 38 + i * 15, n ? `${n} : ${ty}${def ? " (facultatif)" : ""}` : "sans paramètre", "petit soft", ' text-anchor="middle"')).join("")}
      <rect x="${FX}" y="${y}" width="130" height="${h}" rx="10" class="dks-boite"/>
      ${tx(FX + 65, y + h / 2 - 2, coupe(r.fonction, 14) + "()", "mono b", ' text-anchor="middle"')}${tx(FX + 65, y + h / 2 + 15, "la fonction", "petit soft", ' text-anchor="middle"')}
      <line x1="${GX + 140}" y1="${cy}" x2="${FX}" y2="${cy}" class="api-fil"/>`;
    y += h + 14;
  });
  const bas = y - 14;
  t.modeles.forEach((m, i) => {
    const my = 56 + i * 96;
    geo.modeles[m.nom] = my + 40;
    corps += `<rect x="${MX}" y="${my}" width="124" height="80" rx="10" class="api-mod"/>${tx(MX + 62, my + 22, m.nom, "b", ' text-anchor="middle"')}
      ${tx(MX + 62, my + 42, `chargé : ${m.charge} fois`, m.charge > 1 ? "petit hot b" : "petit okt b", ' text-anchor="middle"')}${tx(MX + 62, my + 60, `utilisé : ${m.utilise} fois`, "petit", ' text-anchor="middle"')}`;
    routes.filter((r) => r.modeles.includes(m.nom)).forEach((r) => { corps += `<line x1="${FX + 130}" y1="${geo.routes[r.fonction].y}" x2="${MX}" y2="${my + 40}" class="api-fil"/>`; });
  });
  const ec = t.en_cours && geo.routes[t.en_cours.fonction];
  if (ec) {     /* une question est dans la fonction : on la montre au travail */
    const h = haut(routes.find((r) => r.fonction === t.en_cours.fonction));
    corps += `<rect x="${FX}" y="${ec.y - h / 2}" width="130" height="${h}" rx="10" class="dks-boite neuf"/>
      ${tx(FX + 65, ec.y - 2, coupe(t.en_cours.fonction, 14) + "()", "mono b", ' text-anchor="middle"')}${tx(FX + 65, ec.y + 15, "répond…", "petit hot b", ' text-anchor="middle"')}
      <circle cx="${FX - 18}" cy="${ec.y}" r="7" class="dks-point"/>`;
  }
  const H = Math.max(bas + 30, 56 + t.modeles.length * 96 + 10, 230) + (opts.but ? 0 : 96);
  const toiY = Math.min(140, (56 + bas) / 2 + 10);
  geo.toi = [82, toiY - 10]; geo.H = H; geo.bulle = Math.max(bas, 56 + t.modeles.length * 96) + 20;
  const fond = `<rect x="${X0}" y="14" width="${W - X0 - 6}" height="${Math.max(bas, 56 + t.modeles.length * 96) + 6}" rx="16" class="dks-cadre"/>
    ${tx(X0 + 20, 38, `L'API · ${t.nom}`, "soft petit b")}${tx(W - 20, 38, "chaque adresse est un guichet", "soft petit", ' text-anchor="end"')}`;
  const toi = `<circle cx="52" cy="${toiY - 34}" r="15" class="dks-trait"/><path d="M27 ${toiY + 16} Q52 ${toiY - 14} 77 ${toiY + 16}" class="dks-trait"/>
    ${tx(52, toiY + 38, "Toi", "b", ' text-anchor="middle"')}${tx(52, toiY + 54, "navigateur, curl", "soft petit", ' text-anchor="middle"')}`;
  const enc = ec ? (() => { const yb = Math.max(bas, 56 + t.modeles.length * 96) + 20, v = t.en_cours.vars.map(([k, x]) => `${k} = ${x}`).join(" · ");
    return `<rect x="6" y="${yb}" width="${W - 12}" height="30" rx="8" class="api-bulle"/>` + tx(14, yb + 20, coupe(`dans ${t.en_cours.fonction}() : ${v || "aucune variable"}`, 86), "mono petit b"); })() : "";
  return `<svg class="dks api" viewBox="0 0 ${W} ${H}" data-geo="${esc(JSON.stringify(geo))}" role="img" aria-label="L'API : ses guichets, ses fonctions et la dernière question posée">${fond}${toi}${corps}${enc}<g class="dks-anim"></g></svg>`;
}
function htmlApi(t) {
  const q = t.requetes || [];
  return `<div class="dk-dessin">${svgApi(t)}</div>` + (q.length > 1 ? `<p class="soft petit">${q.length} questions à cette étape : le dessin montre la dernière.</p>` : "");
}
function animerApi(racine, t, filmRef) {
  const svg = racine.querySelector("svg.api"), q = (t.requetes || []).slice(-1)[0];
  if (!svg || !q) return;
  const g = svg.querySelector(".dks-anim"), geo = JSON.parse(svg.dataset.geo), NS = "http://www.w3.org/2000/svg", [x0, y0] = geo.toi;
  const nv = (n, a) => { const e = document.createElementNS(NS, n); Object.entries(a).forEach(([k, v]) => e.setAttribute(k, v)); g.appendChild(e); return e; };
  const ecrit = (x, y, s, cl) => { const e = nv("text", { x, y, class: cl }); e.textContent = s; return e; };
  const r = q.fonction && geo.routes[q.fonction], yb = geo.bulle;
  nv("rect", { x: 6, y: yb, width: 330, height: 30, rx: 8, class: "api-bulle" });
  ecrit(14, yb + 20, `① ${q.methode} ${q.adresse}`.slice(0, 52), "mono petit hot b");
  /* jusqu'où va la question : refusée devant l'API (404 sans guichet), au guichet (422), ou jusqu'à la fonction */
  const etape = !r ? "dehors" : q.statut === 422 ? "guichet" : "fonction";
  const mod = r && etape === "fonction" && q.statut < 400 ? r.modeles.map((m) => geo.modeles[m]).filter((v) => v != null)[0] : null;
  /* l'aller passe au-dessus des guichets, le retour en dessous : les textes restent lisibles */
  const ok = q.statut < 400;
  const loin = ok ? 480 : 400;      /* une erreur de la fonction (404 levé, 500) s'arrête à la fonction et revient en rouge */
  const aller = !r ? [[x0, y0], [140, y0]] : etape === "guichet" ? [[x0, y0], [160, r.y]] : [[x0, y0], [160, r.haut], [loin, r.haut]].concat(mod != null ? [[498, mod - 6]] : []);
  const retour = etape === "fonction" ? (mod != null ? [[498, mod + 6], [480, r.bas]] : [[loin, r.bas]]).concat([[160, r.bas], [x0, y0 + 10]]) : [];
  nv("polyline", { points: aller.map((p) => p.join(",")).join(" "), class: "dks-aller" });
  const fin = () => {
    pt.remove();
    if (retour.length) nv("polyline", { points: retour.map((p) => p.join(",")).join(" "), class: ok ? "dks-retour" : "dks-aller" });
    if (!ok) {
      const [xx, yy] = etape === "fonction" ? [400, r.y - 10] : aller[aller.length - 1];
      nv("path", { d: `M${xx - 10} ${yy - 4} l20 20 M${xx + 10} ${yy - 4} l-20 20`, class: "dks-croix" });
    }
    const raison = q.statut === 404 && !r ? "aucun guichet à cette adresse" : q.statut === 422 ? "le guichet refuse les paramètres" : q.statut >= 500 ? "la fonction a planté" : "";
    nv("rect", { x: 6, y: yb + 38, width: 628, height: 30, rx: 8, class: ok ? "dks-recu dks-apparait" : "dks-refus dks-apparait" });
    const ligne = `② réponse ${q.statut}${raison ? " : " + raison : ""} · ${q.contenu}`;
    ecrit(14, yb + 58, ligne.length > 84 ? ligne.slice(0, 83) + "…" : ligne, ok ? "mono petit okt b" : "mono petit hot b");
  };
  const ch = aller.concat(retour), L = [];
  let T = 0;
  for (let i = 1; i < ch.length; i++) { const l = Math.hypot(ch[i][0] - ch[i - 1][0], ch[i][1] - ch[i - 1][1]); L.push(l); T += l; }
  const pt = nv("circle", { r: 7, class: "dks-point", cx: x0, cy: y0 });
  if (matchMedia("(prefers-reduced-motion:reduce)").matches) { fin(); return; }
  const d = retour.length ? 2400 : 1000, t0 = performance.now(), na = aller.length - 1;
  const im = (tt) => {
    if (!svg.isConnected) return;
    const p = Math.min(1, (tt - t0) / d);
    let rest = p * T, i = 0;
    while (i < L.length - 1 && rest > L[i]) { rest -= L[i]; i++; }
    const a = ch[i], b = ch[i + 1], f = Math.min(1, rest / L[i]);
    pt.setAttribute("cx", a[0] + (b[0] - a[0]) * f); pt.setAttribute("cy", a[1] + (b[1] - a[1]) * f);
    pt.classList.toggle("retour", i >= na && ok);
    if (p < 1) filmRef.id = requestAnimationFrame(im); else fin();
  };
  filmRef.id = requestAnimationFrame(im);
}

/* Docker : le dessin de la maquette validée. Toi dehors, le mur de ton ordinateur, les portes (ports) percées dans le mur,
   les conteneurs derrière, puis les images et les volumes. svgDocker renvoie le SVG et les positions utiles à l'animation. */
function svgDocker(t, opts = {}) {
  const W = 680, MUR = 160, CX = 400, CW = 266, coupe = (x, n) => (x.length > n ? x.slice(0, n - 1) + "…" : x);
  const tx = (x, y, s, c = "", a = "") => `<text x="${x}" y="${y}" class="${c}"${a}>${esc(s)}</text>`;
  const reseau = t.conteneurs.find((c) => c.reseau);
  let y = reseau ? 74 : 52, corps = "", portes = "", fonds = "";
  const geo = { portes: {}, cports: {}, mur: MUR };
  const boites = [];
  const liste = t.conteneurs.length ? t.conteneurs : [];
  liste.forEach((c) => {
    const lignes = opts.but ? [] : [["mono soft", "image " + coupe(c.image, 24)]];     /* le schéma du but garde l'essentiel */
    if (c.cmd && !opts.but) lignes.push(["mono soft", "lance : " + coupe(c.cmd, 23)]);
    if (c.service) lignes.push(["soft", `les autres le joignent par « ${coupe(c.service, 10)} »`]);
    if (c.env.length && !opts.but) lignes.push(["mono soft", coupe(c.env.map(([k, v]) => `${k}=${v}`).join(" "), 30)]);
    c.volumes.forEach(([s, d, g]) => lignes.push([g === "volume" ? "mono vio" : "mono soft", coupe(`${g === "volume" ? "volume" : "dossier"} ${s} → ${d}`, 30)]));
    const sourd = c.etat === "running" ? c.ports.filter(([, p]) => !c.ecoute.includes(p)) : [];
    if (sourd.length) lignes.push(["hot b", c.local && c.local.length ? "n'écoute que sur 127.0.0.1 : injoignable" : `rien n'écoute sur ${sourd.map((x) => x[1]).join(", ")}`]);
    const nbp = Math.max(1, c.ports.length || (c.ecoute.length ? 1 : 0));
    const h = Math.max(62 + lignes.length * 16, 30 + nbp * 32);
    boites.push({ c, y, h, lignes });
    y += h + 18;
  });
  t.supprimes.forEach((n) => { boites.push({ parti: n, y, h: 34 }); y += 34 + 14; });
  const seul = !boites.length;      /* aucun conteneur : on ne dessine que la machine et ses images */
  if (seul) y = 46;
  const bas = y - 18;
  const toiY = seul ? 80 : Math.max(84, Math.min(bas - 40, (boites[0].y + bas) / 2));
  geo.toi = [82, toiY - 10];
  if (reseau) {
    const b0 = boites[0], bn = boites.filter((b) => b.c && b.c.reseau).pop() || b0;
    fonds += `<rect x="${CX - 40}" y="${b0.y - 30}" width="${W - CX + 24}" height="${bn.y + bn.h - b0.y + 40}" rx="14" class="dks-res"/>`
      + tx(CX - 28, b0.y - 14, `réseau ${coupe(reseau.reseau, 18)} : on se joint par le nom`, "vio petit b");
  }
  boites.forEach((b) => {
    if (b.parti) { corps += `<g class="dks-parti"><rect x="${CX}" y="${b.y}" width="${CW}" height="${b.h}" rx="10" class="dks-vide"/>${tx(CX + 14, b.y + 21, `« ${b.parti} » supprimé`, "soft")}</g>`; return; }
    const c = b.c, marche = c.etat === "running", neuf = c.neuf || c.change;
    const etat = marche ? "en marche" : c.etat === "created" ? "créé, jamais démarré" : `arrêté · code ${c.code}${c.code ? " (échec)" : ""}`;
    corps += `<g class="${c.neuf ? "dks-apparait" : ""}"><rect x="${CX}" y="${b.y}" width="${CW}" height="${b.h}" rx="12" class="dks-boite ${neuf ? "neuf" : ""} ${marche ? "" : "arrete"}"/>
      <circle cx="${CX + 40}" cy="${b.y + 20}" r="5" class="${marche ? "dks-ok" : c.code ? "dks-ko" : "dks-gris"}"/>
      ${tx(CX + 52, b.y + 25, coupe(`conteneur « ${c.service || c.nom} »`, 30), "b")}
      ${tx(CX + 40, b.y + 44, etat, marche ? "okt petit" : c.code ? "hot petit" : "soft petit")}
      ${b.lignes.map(([cl, s], i) => tx(CX + 40, b.y + 62 + i * 16, s, cl + " petit")).join("")}</g>`;
    if (opts.liste && marche) corps += `<rect x="${CX - 6}" y="${b.y - 6}" width="${CW + 12}" height="${b.h + 12}" rx="15" class="dks-ps"/>`;
    /* ses portes à lui, sur son bord gauche, et les portes du mur qui y mènent */
    const pp = c.ports.length ? c.ports : c.ecoute.length ? [[null, c.ecoute[0]]] : [];
    pp.forEach(([h, p], i) => {
      const py = b.y + 26 + i * 32 + (pp.length === 1 ? Math.max(0, b.h / 2 - 26) : 0);
      geo.cports[c.nom + ":" + p] = [CX, py];
      if (h != null && marche) {
        geo.portes[h] = { y: py, x: CX - 30, vers: c.nom };
        portes += `<g class="${c.neuf ? "dks-apparait" : ""}"><line x1="${MUR + 30}" y1="${py}" x2="${CX - 26}" y2="${py}" class="dks-lien"/>
          <rect x="${MUR - 30}" y="${py - 14}" width="60" height="28" rx="7" class="dks-porte"/>${tx(MUR, py + 5, String(h), "mono b bleu", ' text-anchor="middle"')}
          ${tx((MUR + CX) / 2, py - 18, `-p ${h}:${p}`, "mono petit bleu", ' text-anchor="middle"')}</g>`;
      } else if (h != null) {
        portes += `<rect x="${MUR - 30}" y="${py - 14}" width="60" height="28" rx="7" class="dks-porte ferme"/>${tx(MUR, py + 5, String(h), "mono soft", ' text-anchor="middle"')}${tx(MUR + 38, py + 4, "fermée : il est arrêté", "soft petit")}`;
      } else if (marche && !opts.but) portes += tx(MUR + 16, py - 2, "pas de porte dans le mur :", "soft petit") + tx(MUR + 16, py + 12, "injoignable de dehors", "soft petit");
      corps += `<rect x="${CX - 26}" y="${py - 12}" width="52" height="24" rx="6" class="dks-cport ${marche ? "" : "ferme"}"/>${tx(CX, py + 5, ":" + p, "mono b petit bleu", ' text-anchor="middle"')}`;
    });
  });
  /* les images (les modèles figés) et les volumes (les données qui restent) */
  let bloc = "";
  const rangee = (titre, items, dessin) => {
    if (!items.length) return;
    y += 6; bloc += tx(MUR + 22, y + 8, titre, "soft petit b");
    y += 18;
    items.forEach((it, i) => {
      const col = i % 3, x = MUR + 22 + col * 160;
      if (i && !col) y += 50;
      bloc += dessin(it, x, y);
    });
    y += 50;
  };
  rangee("IMAGES · les modèles figés", opts.but && t.conteneurs.length ? [] : t.images, (i, x, yy) => `<g class="${i.neuf ? "dks-apparait" : ""}"><rect x="${x}" y="${yy}" width="148" height="38" rx="8" class="dks-img ${i.neuf || (opts.but && i.faite) ? "neuf" : ""}"/>${tx(x + 10, yy + 16, coupe(i.nom, 17), "mono b petit")}${tx(x + 10, yy + 31, i.taille + (i.faite ? " · construite" : ""), "soft petit")}</g>`);
  const yVol = {};
  rangee("VOLUMES · les données qui restent", t.volumes, (v, x, yy) => {
    yVol[v.nom] = [x + 74, yy];
    return `<g class="${v.neuf ? "dks-apparait" : ""}"><path d="M${x} ${yy + 6} a74 6 0 0 0 148 0 v28 a74 6 0 0 1 -148 0 z" class="dks-vol ${v.neuf ? "neuf" : ""}"/><ellipse cx="${x + 74}" cy="${yy + 6}" rx="74" ry="6" class="dks-vol"/>${tx(x + 10, yy + 26, coupe(v.nom, 17), "mono b petit")}${v.fichiers && v.fichiers.length ? tx(x + 10, yy + 40, coupe(v.fichiers.join(", "), 22), "soft petit") : ""}</g>`;
  });
  let voie = 0;      /* le fil d'un conteneur vers son volume passe à droite des boîtes, sans les traverser */
  boites.forEach((b) => b.c && b.c.volumes.forEach(([s, , g]) => {
    if (g !== "volume" || !yVol[s]) return;
    const [vx, vy] = yVol[s], xv = W - 13 + (voie++ % 2) * 4;
    fonds += `<path d="M${CX + CW} ${b.y + 30} H${xv} V${vy + 20} H${vx + 74}" class="dks-fil"/>`;
  }));
  const H = seul ? y + 14 : Math.max(y + 14, toiY + 130);
  geo.H = H;
  const fond = `<rect x="${MUR}" y="12" width="${W - MUR - 8}" height="${H - 24}" rx="16" class="dks-cadre"/>
    <rect x="${MUR - 5}" y="12" width="10" height="${H - 24}" rx="4" class="dks-mur"/>
    ${tx(MUR + 22, 34, "L'ORDINATEUR", "soft petit b")}${tx(W - 22, 34, seul ? (opts.but ? "docker run en fera un conteneur" : "aucun conteneur pour l'instant") : "le mur : rien n'entre sans une porte", "soft petit", ' text-anchor="end"')}`;
  const toi = `<circle cx="52" cy="${toiY - 34}" r="15" class="dks-trait"/><path d="M27 ${toiY + 16} Q52 ${toiY - 14} 77 ${toiY + 16}" class="dks-trait"/>
    ${tx(52, toiY + 38, "Toi", "b", ' text-anchor="middle"')}${tx(52, toiY + 54, "navigateur, curl", "soft petit", ' text-anchor="middle"')}`;
  let extra = "";
  if (opts.but && opts.curl && geo.portes[opts.curl.port]) {     /* le schéma du but : l'aller et le retour, figés */
    const d = geo.portes[opts.curl.port], [x0, y0] = geo.toi;
    extra = `<polyline points="${x0},${y0} ${MUR - 34},${d.y - 9} ${CX - 28},${d.y - 9}" class="dks-aller"/><polyline points="${CX - 28},${d.y + 9} ${MUR - 34},${d.y + 9} ${x0},${y0 + 10}" class="dks-retour"/>`
      + tx(8, toiY + 78, "① la demande part", "hot petit b") + tx(8, toiY + 93, `vers la porte ${opts.curl.port}`, "hot petit") + tx(8, toiY + 112, "② la réponse revient", "okt petit b");
  }
  return { geo, svg: `<svg class="dks" data-geo="${esc(JSON.stringify(geo))}" viewBox="${seul ? `${MUR - 8} 0 ${W - MUR + 8}` : `0 0 ${W}`} ${H}" role="img" aria-label="${esc(opts.label || "L'ordinateur : les portes du mur, les conteneurs, les images et les volumes")}">${fond}${fonds}${seul ? "" : toi}${corps}${portes}${bloc}${extra}<g class="dks-anim"></g></svg>` };
}

/* curl : la demande part de toi, passe par la porte du mur, arrive au port du conteneur, et revient (ou s'écrase) */
function animerDocker(racine, t, filmRef) {
  const svg = racine.querySelector("svg.dks"), c = t.curl;
  if (!svg || !c || !svg.dataset.geo) return;
  const g = svg.querySelector(".dks-anim"), geo = JSON.parse(svg.dataset.geo), MUR = geo.mur, [x0, y0] = geo.toi, NS = "http://www.w3.org/2000/svg";
  const nouv = (n, a) => { const e = document.createElementNS(NS, n); Object.entries(a).forEach(([k, v]) => e.setAttribute(k, v)); g.appendChild(e); return e; };
  const ecrit = (x, yy, s, cl) => { const e = nouv("text", { x, y: yy, class: cl }); e.textContent = s; return e; };
  const d = geo.portes[c.port], cp = d ? geo.cports[d.vers + ":" + (c.cport || "")] || [d.x + 30, d.y] : null;
  const aller = d ? [[x0, y0], [MUR - 34, d.y - 9], [cp[0] - 28, cp[1] - 9]] : [[x0, y0], [MUR - 46, y0]];
  const retour = d && c.ok ? [[cp[0] - 28, cp[1] + 9], [MUR - 34, d.y + 9], [x0, y0 + 10]] : [];
  nouv("polyline", { points: aller.map((p) => p.join(",")).join(" "), class: "dks-aller" });
  { const e = ecrit(52, y0 - 46, "curl :" + c.port, "mono petit hot b"); e.setAttribute("text-anchor", "middle"); }
  const fin = () => {
    point.remove();
    const yb = Math.min(geo.H - 50, y0 + 74);
    if (d && c.ok) {
      nouv("polyline", { points: retour.map((p) => p.join(",")).join(" "), class: "dks-retour" });
      nouv("rect", { x: 6, y: yb, width: 146, height: 40, rx: 9, class: "dks-recu dks-apparait" });
      ecrit(14, yb + 16, c.statut ? `Réponse ${c.statut}` : "La réponse est revenue", "okt petit b");
      ecrit(14, yb + 31, `de « ${c.vers} »`, "petit");
    } else {
      const [xx, yy] = d ? [cp[0] - 30, cp[1]] : [MUR - 46, y0];
      nouv("path", { d: `M${xx - 10} ${yy - 10} l20 20 M${xx + 10} ${yy - 10} l-20 20`, class: "dks-croix" });
      nouv("rect", { x: 6, y: yb, width: 146, height: 40, rx: 9, class: "dks-refus dks-apparait" });
      ecrit(14, yb + 16, d ? "Pas de réponse :" : "Refusé :", "hot petit b");
      ecrit(14, yb + 31, d ? "rien n'écoute derrière" : `aucune porte ${c.port}`, "petit");
    }
  };
  const chemin = aller.concat(retour), L = [];
  let total = 0;
  for (let i = 1; i < chemin.length; i++) { const l = Math.hypot(chemin[i][0] - chemin[i - 1][0], chemin[i][1] - chemin[i - 1][1]); L.push(l); total += l; }
  const point = nouv("circle", { r: 7, class: "dks-point", cx: x0, cy: y0 });
  if (matchMedia("(prefers-reduced-motion:reduce)").matches) { fin(); return; }
  const duree = retour.length ? 2200 : 1100, t0 = performance.now(), nAller = aller.length - 1;
  const image = (tt) => {
    if (!svg.isConnected) return;
    const p = Math.min(1, (tt - t0) / duree);
    let reste = p * total, i = 0;
    while (i < L.length - 1 && reste > L[i]) { reste -= L[i]; i++; }
    const a = chemin[i], b = chemin[i + 1], f = Math.min(1, reste / L[i]);
    point.setAttribute("cx", a[0] + (b[0] - a[0]) * f); point.setAttribute("cy", a[1] + (b[1] - a[1]) * f);
    point.classList.toggle("retour", i >= nAller);
    if (p < 1) filmRef.id = requestAnimationFrame(image); else fin();
  };
  filmRef.id = requestAnimationFrame(image);
}

/* Docker : ton ordinateur, ses ports, les images (modèles figés) et les conteneurs (ce qui tourne) */
function htmlDocker(t) {
  const curl = t.curl;
  /* la construction : une ligne par instruction du Dockerfile, avec sa couche, sa taille et le cache */
  const B = t.build;
  const build = B ? `<div class="dk-build">
      <div class="dk-entete"><b>Construction de l'image ${esc(B.tag)}</b><span class="soft petit">${B.mo ? esc(B.mo) : ""}${B.secondes != null ? ` · ${String(B.secondes).replace(".", ",")} s` : ""}${B.ctx ? ` · dossier envoyé : ${esc(B.ctx)}` : ""}</span></div>
      <ol class="dk-couches">${B.couches.map((c, i) => `<li class="${c.meta ? "meta" : c.cache ? "cache" : "faite"} ${B.en_cours === i ? "focus" : ""}">
        <span class="dk-l">L${c.ligne}</span><code>${esc(c.texte.length > 70 ? c.texte.slice(0, 68) + "…" : c.texte)}</code>
        <span class="dk-quoi">${c.meta ? "réglage, pas de couche" : c.cache ? "CACHED" : `${esc(c.mo || "0 o")}${c.secondes >= 1 ? ` · ${Math.round(c.secondes)} s` : ""}`}</span>
        ${c.paquets && c.paquets.length && !c.cache ? `<span class="dk-paq">${c.paquets.map(esc).join(" · ")}</span>` : ""}</li>`).join("")}</ol>
      ${B.fs && B.fs.length ? `<p class="dk-fs"><span class="soft">Dans l'image :</span> ${B.fs.map((f) => `<code>${esc(f)}</code>`).join(" ")}${B.cmd ? ` <span class="soft">· au démarrage :</span> <code>${esc(B.cmd)}</code>` : ""}</p>` : ""}
    </div>` : "";
  const dossier = t.dossier ? `<div class="dk-dossier"><span class="soft petit">Le dossier :</span>${t.dossier.map((f) => `<span class="dk-fic ${f.neuf ? "neuf" : ""}">${esc(f.nom)}${f.taille ? ` <small>${esc(f.taille)}</small>` : ""}</span>`).join("")}</div>` : "";
  return `<div class="dk">${build}${dossier}
    <div class="dk-dessin">${svgDocker(t, { liste: t.liste }).svg}</div>
    ${curl ? `<p class="dk-curl ${curl.ok ? "ok" : "ko"}">${curl.ok ? "✓" : "✗"} curl ${esc(curl.url)} : ${curl.statut ? `statut ${curl.statut} de l'API « ${esc(curl.vers)} »` : curl.ok ? `réponse du conteneur « ${esc(curl.vers)} »` : curl.vers ? `le port mène à « ${esc(curl.vers)} », mais pas de réponse` : "personne ne répond"}</p>` : ""}
  </div>`;
}

/* Git : les trois zones (ton dossier → zone d'attente → dépôt), le graphe des commits, et le faux GitHub */
const ETATS_GIT = { non_suivi: ["non suivi", "Git le voit, mais ne le garde pas encore"], modifie: ["modifié", "changé depuis le dernier commit"], propre: ["enregistré", "identique au dernier commit"],
  supprime: ["supprimé", "effacé du dossier"], ignore: ["ignoré", "dans .gitignore : Git ne le regarde pas"], conflit: ["en conflit", "à régler à la main"], hors: ["", ""] };
function grapheGit(cs, tete, detache, opts = {}) {
  if (!cs.length) return '<p class="soft petit">Aucun commit pour l\'instant : la première photo viendra avec git commit.</p>';
  const H = 26, W = 18, voies = Math.max(...cs.map((c) => c.voie || 0)) + 1, N = cs.length, x0 = 12;
  const y = (c) => 14 + (N - 1 - c.x) * H, xv = (v) => x0 + v * W, par = Object.fromEntries(cs.map((c) => [c.h, c]));
  const col = (v) => `var(--g${(v || 0) % 8})`;
  let traits = "", points = "", textes = "";
  cs.forEach((c) => (c.parents || []).forEach((ph, k) => {
    const p = par[ph];
    if (!p) return;
    const v = k === 0 ? c.voie : p.voie, x1 = xv(c.voie), y1 = y(c), x2 = xv(p.voie), y2 = y(p);
    traits += x1 === x2 ? `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col(c.voie)}" stroke-width="2"/>`
      : `<path d="M${x1} ${y1} C ${x1} ${y1 + H * 0.6}, ${x2} ${y2 - H * 0.6}, ${x2} ${y2}" fill="none" stroke="${col(k === 0 ? c.voie : c.voie)}" stroke-width="2"/>`;
  }));
  const tx = xv(voies) + 6;
  cs.forEach((c) => {
    const ici = !opts.distant && c.h === opts.tete_h;
    points += `<circle cx="${xv(c.voie)}" cy="${y(c)}" r="${ici ? 6.5 : 5}" fill="${c.parents && c.parents.length > 1 ? "var(--card)" : col(c.voie)}" stroke="${col(c.voie)}" stroke-width="2.5"${c.neuf ? ' class="gt-neuf"' : ""}/>`;
    const etiq = (c.etiquettes || []).map((e) => {
      const tetei = !opts.distant && ((e === tete && !detache) || (e === "HEAD" && detache));
      return `<span class="gt-etiq ${e.includes("/") ? "loin" : ""} ${tetei ? "tete" : ""}">${tetei && e !== "HEAD" ? "HEAD → " : ""}${esc(e)}</span>`;
    }).concat((c.tags || []).map((g) => `<span class="gt-etiq tag">${esc(g)}</span>`)).join("");
    textes += `<div class="gt-ligne ${c.neuf ? "neuf" : ""} ${ici ? "ici" : ""}" style="top:${y(c) - 10}px;left:${tx}px"><code>${esc(c.h)}</code>${etiq}<span class="gt-msg">${esc(c.msg)}</span></div>`;
  });
  const haut = 14 + (N - 1) * H + 14;
  return `<div class="gt-graphe" style="height:${haut}px"><svg width="${tx}" height="${haut}" aria-hidden="true">${traits}${points}</svg>${textes}</div>`;
}
function htmlGit(t) {
  const att = Object.fromEntries(t.attente.map((d) => [d.nom, d]));
  const neufsPhoto = new Set(t.photo_neufs || []);
  const fic = (d) => `<span class="gt-fic ${d.etat} ${d.neuf ? "neuf" : ""}" title="${esc((ETATS_GIT[d.etat] || ["", ""])[1])}">${esc(d.nom)}${d.etat !== "propre" && d.etat !== "hors" ? ` <small>${esc((ETATS_GIT[d.etat] || [d.etat])[0])}</small>` : ""}</span>`;
  if (!t.depot) {
    return `<div class="gt" role="img" aria-label="Le dossier, pas encore un dépôt Git"><div class="gt-cadre">
      <div class="gt-entete"><b>${esc(t.cwd)}</b><span class="soft petit">pas encore un dépôt Git : git init le transforme</span></div>
      <div class="gt-zone seul"><div class="gt-sous">Le dossier</div><div class="gt-fics">${t.dossier.map(fic).join("") || '<span class="soft petit">vide</span>'}</div></div>
    </div>${htmlGithub(t)}</div>`;
  }
  const nb = t.commits.length;
  const bandeau = t.conflits.length ? `<p class="gt-alerte">Fusion en cours : conflit dans ${t.conflits.map(esc).join(", ")}. Garde la bonne version dans le fichier, enlève les marques &lt;&lt;&lt;&lt;&lt;&lt;&lt; ======= &gt;&gt;&gt;&gt;&gt;&gt;&gt;, puis git add et git commit.</p>`
    : t.fusion ? '<p class="gt-alerte">Fusion en cours : la terminer avec git commit.</p>' : "";
  const suivi = t.tete && t.suivis && t.suivis[t.tete] ? ` · reliée à ${esc(t.suivis[t.tete])}` : "";
  return `<div class="gt" role="img" aria-label="Les trois zones de Git et le graphe des commits">
    <div class="gt-cadre">
      <div class="gt-entete"><b>Dépôt ${esc(t.depot)}</b><span class="soft petit">${t.detache ? `HEAD détachée sur ${esc(t.tete_h)}` : `branche ${esc(t.tete || "main")}${suivi}`} · ${nb} commit${nb > 1 ? "s" : ""}</span></div>
      ${bandeau}
      <div class="gt-zones">
        <div class="gt-zone"><div class="gt-sous">Le dossier <span class="soft">ce qu'on modifie</span></div>
          <div class="gt-fics">${t.dossier.map(fic).join("") || '<span class="soft petit">vide</span>'}</div></div>
        <div class="gt-fleche" aria-hidden="true"><span>git add</span>→</div>
        <div class="gt-zone attente"><div class="gt-sous">Zone d'attente <span class="soft">le prochain commit</span></div>
          <div class="gt-fics">${t.attente.map((d) => `<span class="gt-fic pret ${d.neuf ? "neuf" : ""}">${esc(d.nom)} <small>${esc(d.quoi)}</small></span>`).join("") || `<span class="soft petit">${(t.sortis || []).length ? "vidée par le commit" : "vide"}</span>`}</div></div>
        <div class="gt-fleche" aria-hidden="true"><span>git commit</span>→</div>
        <div class="gt-zone depot"><div class="gt-sous">Dépôt <span class="soft">${nb ? `la photo de ${esc(t.tete_h)}` : "aucune photo"}</span></div>
          <div class="gt-fics">${t.photo.map((n) => `<span class="gt-fic photo ${neufsPhoto.has(n) ? "neuf" : ""}">${esc(n)}</span>`).join("") || '<span class="soft petit">vide</span>'}</div></div>
      </div>
      <div class="gt-sous gt-sous-g">Historique <span class="soft">le plus récent en haut</span></div>
      ${grapheGit(t.commits, t.tete, t.detache, { tete_h: t.tete_h })}
    </div>${htmlGithub(t)}</div>`;
}
/* Terminal : l'arbre de ton dossier personnel (où tu es, ce qui vient d'apparaître ou de changer), puis le tuyau de la dernière commande */
function htmlTerminal(t, o = {}) {
  const cwd = t.cwd || "", parties = cwd ? cwd.split("/") : [];
  const ancetres = (c) => c.split("/").slice(0, -1).map((_, i, a) => a.slice(0, i + 1).join("/"));
  /* on ouvre le chemin jusqu'à toi et les dossiers où quelque chose vient de changer ; les autres restent fermés (sauf si l'arbre est petit) */
  const ouverts = new Set(parties.map((_, i) => parties.slice(0, i + 1).join("/")));
  const effaces = (t.effaces || []).map((c) => ({ chemin: c, type: "x" }));
  [...t.elems.filter((e) => e.neuf || e.modifie), ...effaces].forEach((e) => ancetres(e.chemin).forEach((a) => ouverts.add(a)));
  const petit = t.elems.length <= 8;
  const tous = [...t.elems, ...effaces].sort((a, b) => { const x = a.chemin.split("/"), y = b.chemin.split("/"); for (let i = 0; i < Math.min(x.length, y.length); i++) if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1; return x.length - y.length; });
  const visible = (e) => petit || ancetres(e.chemin).every((a) => ouverts.has(a));
  const dedans = (c) => t.elems.filter((x) => x.chemin.startsWith(c + "/")).length;
  const lignes = [`<div class="tm-l tm-racine ${cwd === "" ? "ici" : ""}"><span class="tm-ic">${icone("home", "", 15)}</span><b>~</b><span class="soft petit">${MAISON_T}</span>${cwd === "" && !o.but ? '<span class="tm-ici">position actuelle</span>' : ""}</div>`];
  tous.filter(visible).forEach((e) => {
    const prof = e.chemin.split("/").length, nom = e.chemin.split("/").pop();
    if (e.type === "x") { lignes.push(`<div class="tm-l efface" style="--p:${prof}"><span class="tm-ic">${icone("file-text", "", 15)}</span><span class="tm-nom">${esc(nom)}</span><span class="tm-b eff">parti</span></div>`); return; }
    const ici = e.type === "d" && e.chemin === cwd, ferme = e.type === "d" && !petit && !ouverts.has(e.chemin) && dedans(e.chemin);
    const etat = e.neuf ? '<span class="tm-b neuf">nouveau</span>' : e.modifie ? '<span class="tm-b modif">modifié</span>' : "";
    const info = e.type === "f" ? `<span class="soft petit">${e.lignes} ligne${e.lignes > 1 ? "s" : ""}${e.exec ? " · exécutable" : ""}</span>` : ferme ? `<span class="soft petit">${dedans(e.chemin)} élément${dedans(e.chemin) > 1 ? "s" : ""}</span>` : "";
    lignes.push(`<div class="tm-l ${e.type === "d" ? "dossier" : "fichier"} ${ici ? "ici" : ""} ${ouverts.has(e.chemin) ? "chemin" : ""} ${e.neuf || e.modifie ? "flash" : ""}" style="--p:${prof}" title="${esc(e.type === "f" ? (e.apercu || "(vide)") : "dossier ~/" + e.chemin)}"><span class="tm-ic">${icone(e.type === "d" ? "folder" : e.exec ? "terminal" : "file-text", "", 15)}</span><span class="tm-nom">${esc(nom)}${e.type === "d" ? "/" : ""}</span>${info}${etat}${ici && !o.but ? '<span class="tm-ici">position actuelle</span>' : ""}</div>`);
  });
  const tuyau = (t.tuyau || []).length ? `<div class="tm-tuyau" aria-label="Le tuyau de la dernière commande">${t.tuyau.map((x, i) => `${i ? '<span class="tm-pipe" aria-hidden="true">|</span>' : ""}<div class="tm-et"><code>${esc(x.cmd)}</code><b>${x.lignes} ligne${x.lignes > 1 ? "s" : ""}</b>${x.apercu ? `<pre>${esc(x.apercu)}</pre>` : ""}</div>`).join("")}</div>` : "";
  const redir = t.redir ? `<p class="tm-redir">${esc(t.redir.mode)} ${esc(t.redir.fichier)} : ${t.redir.lignes} ligne${t.redir.lignes > 1 ? "s" : ""} ${t.redir.mode === ">>" ? "ajoutée" + (t.redir.lignes > 1 ? "s" : "") + " à la fin du fichier" : "écrite" + (t.redir.lignes > 1 ? "s" : "") + " dans le fichier (l'ancien contenu est remplacé)"}, rien à l'écran.</p>` : "";
  const vars = Object.keys(t.vars || {}).length && !o.but ? `<div class="tm-vars">${Object.entries(t.vars).map(([k, v]) => `<span><b>$${esc(k)}</b> = ${esc(v)}</span>`).join("")}</div>` : "";
  return `<div class="tm" role="img" aria-label="Le dossier personnel et ce que fait la commande">
    <div class="tm-cadre"><div class="tm-entete"><b>${o.but ? "Le dossier à la fin" : "Le dossier personnel"}</b><span class="soft petit">${o.but ? "" : `pwd : ${esc(t.cwd_affiche || MAISON_T)}`}</span></div>
      <div class="tm-arbre">${lignes.join("")}</div>${vars}</div></div>`.replace('<div class="tm-cadre">', `${tuyau}${redir}<div class="tm-cadre">`);
}
const MAISON_T = "/home/eleve";
/* Tests : une ligne par cas testé (vert ou rouge), « obtenu » contre « attendu » pour un échec, et les versions cassées attrapées */
function htmlTests(t, o = {}) {
  const faits = new Set(o.but ? t.tests.map((x) => x.fonction) : t.faits || []);
  const lignes = t.tests.map((x) => {
    const vu = faits.has(x.fonction), ici = !o.but && x.fonction === t.courant;
    const etat = !vu ? '<span class="ts-b att">pas encore</span>' : x.ok ? '<span class="ts-b ok">réussi</span>' : '<span class="ts-b ko">échoué</span>';
    const detail = vu && !x.ok ? (x.obtenu !== null ? `<div class="ts-cmp"><span><i>obtenu</i><code>${esc(x.obtenu)}</code></span><span class="ts-op">${esc(x.op === "==" ? "≠" : "n'est pas " + x.op)}</span><span><i>attendu</i><code>${esc(x.attendu)}</code></span></div>`
      : `<div class="ts-msg">${esc((x.message || "").split("\n")[0])}</div>`) : "";
    return `<div class="ts-l ${vu ? (x.ok ? "ok" : "ko") : "att"} ${ici ? "ici" : ""}"><span class="ts-ic">${vu ? (x.ok ? "✓" : "✗") : "·"}</span><span class="ts-nom"><code>${esc(x.fonction)}</code>${x.param ? `<span class="soft petit"> [${esc(x.param)}]</span>` : ""}</span>${etat}${detail}</div>`;
  });
  const vus = t.tests.filter((x) => faits.has(x.fonction)), ok = vus.filter((x) => x.ok).length;
  const mut = (t.mutants || []).length ? `<div class="ts-mut"><b>Versions cassées</b>${t.mutants.map((m) => `<span class="ts-m ${m.attrape ? "pris" : "libre"}">${m.attrape ? "attrapée" : "pas attrapée"} : ${esc(m.nom)}</span>`).join("")}</div>` : "";
  return `<div class="ts" role="img" aria-label="Le résultat de chaque test">
    <div class="ts-entete"><b>${o.but ? "À la fin" : "pytest"}</b><span class="ts-bilan ${vus.length - ok ? "ko" : "ok"}">${ok} réussi${ok > 1 ? "s" : ""}${vus.length - ok ? `, ${vus.length - ok} échoué${vus.length - ok > 1 ? "s" : ""}` : ""}${vus.length < t.tests.length ? ` · ${t.tests.length - vus.length} à venir` : ""}</span></div>
    <div class="ts-liste">${lignes.join("")}</div>${mut}</div>`;
}
function htmlGithub(t) {
  if (!t.github || !t.github.length) return "";
  return t.github.map((g) => `<div class="gt-cadre gt-gh"><div class="gt-entete"><b>GitHub · ${esc(g.nom)}</b><span class="soft petit">${Object.keys(g.branches).length ? `${Object.keys(g.branches).length} branche${Object.keys(g.branches).length > 1 ? "s" : ""} · ${g.commits.length} commit${g.commits.length > 1 ? "s" : ""}` : "dépôt vide, en attente du premier git push"}</span></div>
    ${g.commits.length ? grapheGit(g.commits.map((c, i) => ({ ...c, x: i, voie: 0 })), null, false, { distant: true }) : ""}</div>`).join("");
}

function htmlTamis(t) {
  if (t.t === "calcul") return `<div class="tab calcul"><table><caption>Toutes les cases en même temps</caption><tbody>${t.lignes.map((l) => `<tr><td>${esc(l[0])}</td><td class="soft">${esc(t.op)}</td><td>${esc(l[1])}</td><td class="soft">→</td><td class="${l[2] === "False" ? "" : "pris"}">${esc(l[2])}</td></tr>`).join("")}</tbody></table></div>`;
  if (t.t === "groupes") return `<p class="name soft">${esc(t.nom)}, rangé par ${esc(t.cle)} : ${esc(t.calcul)} de ${esc(t.col)}</p><div class="paquets">${t.groupes.map((g, i) => `<div class="paquet" style="--c:var(--g${i % 8})"><b>${esc(g[0])}</b><span class="vals">${g[1].map((x) => `<i class="${x === "NaN" ? "trou" : ""}">${esc(x)}</i>`).join("")}</span><span class="soft">→</span><strong>${esc(g[2])}</strong></div>`).join("")}</div>`;
  if (t.t === "spark") return htmlSpark(t);
  if (t.t === "sql") return htmlSql(t);
  if (t.t === "docker") return htmlDocker(t);
  if (t.t === "api") return htmlApi(t);
  if (t.t === "git") return htmlGit(t);
  if (t.t === "terminal") return htmlTerminal(t);
  if (t.t === "tests") return htmlTests(t);
  if (t.t === "jointure") {
    const cles = [...new Set([...t.gauche.rows.map((r) => r[t.gauche.cols.indexOf(t.cle)]), ...t.droite.rows.map((r) => r[t.droite.cols.indexOf(t.cle)])])];
    const tab = (x, titre) => { const c = x.cols.indexOf(t.cle); return `<div class="tab"><table><caption>${esc(titre)}</caption><thead><tr>${x.cols.map((n) => `<th>${esc(n)}</th>`).join("")}</tr></thead><tbody>${x.rows.map((r, i) => `<tr class="${x.trouve && !x.trouve[i] ? "seul" : ""}">${r.map((v, k) => `<td class="${v === "NaN" ? "trou" : ""}">${k === c ? `<span class="cle" style="--c:var(--g${cles.indexOf(v) % 8})">${esc(v)}</span>` : esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`; };
    const perdus = (x) => { const n = x.trouve.filter((v) => !v).length; return n ? `, ${n} sans correspondance` : ""; };
    return `<div class="jointure">${tab(t.gauche, t.gauche.nom + perdus(t.gauche))}${tab(t.droite, t.droite.nom + perdus(t.droite))}</div>${tab(t.res, `${t.res.nom} : ${t.res.rows.length} lignes`)}`;
  }
  if (t.t === "points") {
    const W = 460, rep = t.reperes.filter((r) => r[1] !== "écart-type"), tous = [...t.vals, ...rep.map((r) => r[2])], a = Math.min(...tous), b = Math.max(...tous), X = (v) => 24 + ((v - a) / (b - a || 1)) * (W - 48), vus = {};
    const sol = 120, f = (v) => String(+v.toFixed(2));
    const pts = t.vals.map((v) => { const c = Math.round(X(v) / 13); vus[c] = (vus[c] || 0) + 1; return `<circle cx="${c * 13}" cy="${sol - vus[c] * 13 + 4}" r="6" fill="var(--soft)"/>`; }).join("");
    const et = t.reperes.find((r) => r[1] === "écart-type"), m = t.reperes.find((r) => r[1] === "moyenne");
    const bande = et && m ? `<rect x="${Math.max(0, X(m[2] - et[2]))}" y="8" width="${Math.min(W, X(m[2] + et[2])) - Math.max(0, X(m[2] - et[2]))}" height="${sol - 8}" fill="var(--tint)"/>` : "";
    const traits = rep.map((r, i) => `<line x1="${X(r[2])}" x2="${X(r[2])}" y1="8" y2="${sol}" stroke="var(--g${i % 8})" stroke-width="3"/>`).join("");
    return `<p class="name soft">${esc(t.nom)} : un point par valeur de ${esc(t.col)}</p><svg viewBox="0 0 ${W} 142" style="width:100%" role="img" aria-label="Répartition de ${esc(t.col)}">${bande}<line x1="10" x2="${W - 10}" y1="${sol}" y2="${sol}" stroke="var(--line)"/>${pts}${traits}<text x="24" y="138" text-anchor="start">${f(a)}</text><text x="${W - 24}" y="138" text-anchor="end">${f(b)}</text></svg><p class="petit leg">${rep.map((r, i) => `<span style="color:var(--g${i % 8})">${esc(r[0])} = ${f(r[2])}</span>`).join("")}${et ? `<span class="fond">${esc(et[0])} = ${f(et[2])}${m ? " : zone colorée" : ""}</span>` : ""}</p>`;
  }
  if (t.t === "change") {
    const nv = t.cols.filter((c, i) => t.neuves[i]), conv = t.types.filter((x) => x[0] && x[0] !== x[1]).length, mod = t.nb - nv.length * t.n;
    const bilan = [nv.length ? `nouvelle colonne ${nv.join(", ")}` : "", mod ? `${mod} case${mod > 1 ? "s" : ""} changée${mod > 1 ? "s" : ""}` : "", conv ? `${conv} colonne${conv > 1 ? "s" : ""} d'un autre type` : ""].filter(Boolean).join(", ");
    return `<div class="tab change"><table><caption>${esc(t.nom)} : ${esc(bilan)}</caption><thead><tr><th></th>${t.cols.map((c, i) => `<th>${esc(c)}<small>${t.types[i][0] && t.types[i][0] !== t.types[i][1] ? `${t.types[i][0]} → <b>${t.types[i][1]}</b>` : t.types[i][1]}</small></th>`).join("")}</tr></thead><tbody>${t.rows.map((r, i) => `<tr><th>${esc(t.idx[i])}</th>${r.map((x) => `<td class="${x[2] ? "pris" : x[1] === "NaN" ? "trou" : ""}">${x[0] !== null ? `<s>${esc(x[0])}</s>` : ""}${esc(x[1])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${t.n > t.rows.length ? `<p class="soft petit">et ${t.n - t.rows.length} autre${t.n - t.rows.length > 1 ? "s lignes" : " ligne"}</p>` : ""}`;
  }
  const nl = t.lignes.filter(Boolean).length, nc = t.colonnes.filter(Boolean).length, toutesC = nc === t.colonnes.length;
  const bilan = t.masque ? `${nl} fois True sur ${t.n}`
    : [nl < t.n ? `${nl} ligne${nl > 1 ? "s" : ""} gardée${nl > 1 ? "s" : ""} sur ${t.n}` : "", toutesC ? "" : `${nc} colonne${nc > 1 ? "s" : ""} gardée${nc > 1 ? "s" : ""} sur ${t.colonnes.length}`].filter(Boolean).join(", ") || "tout est gardé";
  const pris = (i, c) => t.colonnes[c] && (t.masque || t.lignes[i]);
  return `<div class="tab tamis ${t.masque ? "question" : ""}"><table><caption>${esc(t.nom)} : ${bilan}</caption><thead><tr><th></th>${t.cols.map((c, i) => `<th class="${t.colonnes[i] ? "col" : ""}">${esc(c)}</th>`).join("")}${t.masque ? '<th class="col">réponse</th>' : ""}</tr></thead><tbody>${t.rows.map((r, i) => `<tr><th>${esc(t.idx[i])}</th>${r.map((x, c) => `<td class="${pris(i, c) ? (t.masque ? "" : "pris") : "laisse"}">${esc(x)}</td>`).join("")}${t.masque ? `<td class="${t.lignes[i] ? "pris" : "laisse"}">${t.masque[i]}</td>` : ""}</tr>`).join("")}</tbody></table></div>${t.n > t.rows.length ? `<p class="soft petit">et ${t.n - t.rows.length} autre${t.n - t.rows.length > 1 ? "s lignes" : " ligne"}</p>` : ""}`;
}

/* ---------- Réseaux de neurones & ML (100 % préservés) ---------- */
const coulPoids = (w) => (w < 0 ? "var(--g1)" : "var(--hot)"), epais = (w) => Math.min(8, 0.6 + Math.abs(w) * 1.5);
function schemaReseau(r, noms, cible) {
  if (!r.poids) return `<p class="name soft">couches : ${r.couches.join(" → ")} neurones</p>`;
  const W = 420, H = Math.max(120, Math.max(...r.couches) * 24 + 20), n = r.couches.length;
  const X = (c) => 90 + (c / (n - 1)) * (W - 170), Y = (c, i) => H / 2 + (i - (r.couches[c] - 1) / 2) * Math.min(44, (H - 20) / r.couches[c]);
  let h = "";
  r.poids.forEach((c, k) => c.forEach((l, i) => l.forEach((w, q) => { h += `<line x1="${X(k)}" y1="${Y(k, i)}" x2="${X(k + 1)}" y2="${Y(k + 1, q)}" stroke="${coulPoids(w)}" stroke-width="${epais(w)}" opacity=".75"/>`; })));
  r.couches.forEach((t, c) => { for (let i = 0; i < t; i++) h += `<circle cx="${X(c)}" cy="${Y(c, i)}" r="9" fill="var(--card)" stroke="var(--ink)" stroke-width="2.5"/>`; });
  noms.forEach((t, i) => { h += `<text x="${X(0) - 16}" y="${Y(0, i) + 5}" text-anchor="end" style="font-size:16px">${esc(t)}</text>`; });
  h += `<text x="${X(n - 1) + 15}" y="${Y(n - 1, 0) + 5}" style="font-size:16px">${esc(cible)}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}" style="width:100%" role="img" aria-label="Schéma du réseau">${h}</svg><p class="soft petit">trait épais = poids fort · <span style="color:var(--hot)">positif</span>, <span style="color:var(--g1)">négatif</span></p>`;
}
function sceneMelange(el, s, S, lignes) {
  const W = el.clientWidth || 320, H = 220, a = Math.min(...s.x, s.m1 ?? 1e9), b = Math.max(...s.x), n = 26, pas = (b - a) / n, X = (v) => 8 + ((v - a) / (b - a)) * (W - 16);
  const c = Array.from({ length: n }, () => [0, 0]);
  s.x.forEach((v, i) => { const k = Math.min(n - 1, Math.floor((v - a) / pas)), q = s.r ? s.r[i] : null; if (q === null) c[k][0]++; else { c[k][0] += q; c[k][1] += 1 - q; } });
  const cl = (v, m, p) => ((s.x.length * pas * p) / (s.s * Math.sqrt(2 * Math.PI))) * Math.exp(-((v - m) ** 2) / (2 * s.s ** 2));
  const haut = Math.max(...c.map((q) => q[0] + q[1])) * 1.25, Y = (v) => H - 30 - (Math.min(v, haut) / haut) * (H - 56);
  let h = `<line x1="8" x2="${W - 8}" y1="${H - 30}" y2="${H - 30}" stroke="var(--line)"/>`;
  c.forEach(([u, v], i) => {
    const x = X(a + i * pas) + 1, w = (W - 16) / n - 2;
    h += `<rect x="${x}" y="${Y(u)}" width="${w}" height="${H - 30 - Y(u)}" fill="${s.r ? "var(--g0)" : "var(--soft)"}" opacity=".6"/><rect x="${x}" y="${Y(u + v)}" width="${w}" height="${Y(u) - Y(u + v)}" fill="var(--g1)" opacity=".6"/>`;
  });
  reperes(a, b).forEach((v) => { h += `<text x="${X(v)}" y="${H - 12}" text-anchor="middle">${v}</text>`; });
  if (s.m1 !== undefined) [[s.m1, s.p, "--g0", "m1", 14], [s.m2, 1 - s.p, "--g1", "m2", 30]].forEach(([m, p, col, t, y]) => {
    h += `<polyline points="${Array.from({ length: 90 }, (_, i) => { const v = a + ((b - a) * i) / 89; return X(v) + "," + Y(cl(v, m, p)); }).join(" ")}" fill="none" stroke="var(${col})" stroke-width="3"/><line x1="${X(m)}" x2="${X(m)}" y1="${y + 4}" y2="${H - 30}" stroke="var(${col})" stroke-width="2" stroke-dasharray="5 4"/><text class="fl" x="${Math.max(34, Math.min(W - 34, X(m)))}" y="${y}" text-anchor="middle" style="fill:var(${col})">${t} = ${m.toFixed(1)}</text>`;
  });
  const lp = lignes.findIndex((l) => /^\s+p = /.test(l)) + 1, deb = S.find((q) => q.vars.m1 && q.vars.m2), fin = S.filter((q) => q.l === lp), tr = [...(deb ? [deb] : []), ...fin].map((q) => [Number(q.vars.m1.v), Number(q.vars.m2.v)]).filter((q) => q.every(Number.isFinite));
  let traj = "";
  if (tr.length > 1) {
    const h2 = 96, A = Math.min(...tr.flat()) - 1, B = Math.max(...tr.flat()) + 1, x2 = (i) => 30 + (i / Math.max(10, tr.length - 1)) * (W - 40), y2 = (v) => h2 - 8 - ((v - A) / (B - A)) * (h2 - 16);
    traj = `<p class="soft petit">Les deux moyennes, tour après tour</p><svg width="${W}" height="${h2}" role="img" aria-label="Évolution des moyennes">${reperes(A, B).map((v) => `<line x1="30" x2="${W}" y1="${y2(v)}" y2="${y2(v)}" stroke="var(--line)"/><text x="26" y="${y2(v) + 4}" text-anchor="end">${v}</text>`).join("")}${[0, 1].map((g) => `<polyline points="${tr.map((q, i) => x2(i) + "," + y2(q[g])).join(" ")}" fill="none" stroke="var(--g${g})" stroke-width="2.6"/>${tr.map((q, i) => `<circle cx="${x2(i)}" cy="${y2(q[g])}" r="2.8" fill="var(--g${g})"/>`).join("")}`).join("")}</svg>`;
  }
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Histogramme et deux groupes">${h}</svg><p class="name">${s.r ? '<span style="color:var(--g0)">groupe 1</span> · <span style="color:var(--g1)">groupe 2</span>' : `${s.x.length} valeurs`}${s.p !== undefined ? ` · p = <em>${s.p.toFixed(2)}</em>` : ""}</p>${traj}`;
}
const teinte = (v) => { const e = document.createElement("i"); e.style.color = `var(${v})`; document.body.append(e); const c = document.createElement("canvas").getContext("2d"); c.fillStyle = getComputedStyle(e).color; e.remove(); c.fillRect(0, 0, 1, 1); return c.getImageData(0, 0, 1, 1).data; };
function peindre(z, [nx, ny]) {
  const c = document.createElement("canvas"); c.width = nx; c.height = ny;
  const x = c.getContext("2d"), im = x.createImageData(nx, ny), un = teinte("--hot"), zero = teinte("--fill"), fond = teinte("--card");
  for (let i = 0; i < nx * ny; i++) {
    const p = parseInt(z.substr(i * 2, 2), 16) / 255, k = p > 0.5 ? un : zero, f = 0.1 + Math.abs(p - 0.5) * 0.9;
    for (let q = 0; q < 3; q++) im.data[i * 4 + q] = fond[q] * (1 - f) + k[q] * f;
    im.data[i * 4 + 3] = 255;
  }
  x.putImageData(im, 0, 0);
  return c.toDataURL();
}
function tableauGrille(g) {
  const v = g.v.flat(), a = Math.min(...v), b = Math.max(...v);
  return `<p class="soft petit">Note moyenne (validation croisée)</p><div class="tab grille"><table><thead><tr><th>${esc(g.noms[0])} ↓ ${esc(g.noms[1])} →</th>${g.b.map((x) => `<th>${esc(x)}</th>`).join("")}</tr></thead><tbody>${g.a.map((x, i) => `<tr><th>${esc(x)}</th>${g.b.map((y, k) => `<td class="${x === g.best[0] && y === g.best[1] ? "best" : ""}" style="--f:${Math.round(((g.v[i][k] - a) / (b - a || 1)) * 70)}%">${g.v[i][k].toFixed(2)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}
function rejouer(el, s, anime, garder) {
  const E = s.etapes, n = E.length - 1;
  el.innerHTML = `<div class="dess"></div><label class="rejeu"><span>Rejouer l'entraînement <output></output></span><input type="range" min="0" max="${n}" value="${n}"></label><div class="courbe"></div>`;
  const d = el.querySelector(".dess"), inp = el.querySelector("input"), out = el.querySelector("output"), c = el.querySelector(".courbe");
  const voir = (i) => {
    const e = E[i];
    e.image = e.image || peindre(e.zone, s.taille);
    sceneClasses(d, { ...s, image: e.image, etapes: null, arbre: e.arbre || (i === n ? s.arbre : null), reseau: e.reseau || s.reseau }, 1);
    inp.value = i; out.textContent = e.t;
    const W = 300, H = 62, m = Math.max(0.05, ...E.map((q) => Math.max(q.train, q.test || 0))), X = (k) => 4 + (k / n) * (W - 8), Y = (v) => H - 4 - (v / m) * (H - 8);
    const ligne = (q, col) => `<polyline points="${E.map((z, k) => X(k) + "," + Y(z[q])).join(" ")}" fill="none" stroke="${col}" stroke-width="2.5" vector-effect="non-scaling-stroke"/>`;
    let perte = "";
    if (s.loss) {
      const P = s.loss, mp = Math.max(...P), lx = (z) => 4 + (z / Math.max(1, P.length - 1)) * (W - 8), ly = (z) => H - 4 - (z / mp) * (H - 8), ou = Math.min(P.length, e.n) - 1;
      perte = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Courbe de loss"><polyline points="${P.map((z, q2) => lx(q2) + "," + ly(z)).join(" ")}" fill="none" stroke="var(--line)" stroke-width="3" vector-effect="non-scaling-stroke"/><polyline points="${P.slice(0, ou + 1).map((z, q2) => lx(q2) + "," + ly(z)).join(" ")}" fill="none" stroke="var(--hot)" stroke-width="3" vector-effect="non-scaling-stroke"/></svg><p class="name">loss <em>${P[ou].toFixed(3)}</em></p>`;
    }
    c.innerHTML = perte + `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Erreurs"><line x1="${X(i)}" x2="${X(i)}" y1="0" y2="${H}" stroke="var(--line)" stroke-width="2" vector-effect="non-scaling-stroke"/>${ligne("train", "var(--ink)")}${e.test != null ? ligne("test", "var(--hot)") : ""}</svg><p class="name">Erreurs : train ${Math.round(e.train * 100)} %${e.test != null ? ` · <em>test ${Math.round(e.test * 100)} %</em>` : ""}</p>`;
  };
  inp.oninput = () => { garder(0); voir(+inp.value); };
  if (!anime) { voir(n); return; }
  voir(0);
  let t0 = 0, vu = 0;
  const pas = (t) => { t0 = t0 || t; const i = Math.min(n, Math.floor((t - t0) / Math.max(120, 2600 / (n + 1)))); if (i !== vu) { vu = i; voir(i); } if (i < n) garder(requestAnimationFrame(pas)); };
  garder(requestAnimationFrame(pas));
}
function sceneClasses(el, s, av) {
  const duo = !!(s.reseau && s.reseau.poids) && (el.clientWidth || 0) > 520;
  const W = Math.round((el.clientWidth || 320) * (duo ? 0.56 : 1)) - (duo ? 24 : 0), H = 260, [x0, x1, y0, y1] = s.bornes;
  const X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 50), Y = (y) => H - 36 - ((y - y0) / (y1 - y0)) * (H - 54);
  let h = "";
  if (s.zone) h += `<image href="${(s.image = s.image || peindre(s.zone, s.taille))}" ${s.taille[0] > 50 ? 'style="image-rendering:pixelated"' : ""} x="46" y="18" width="${W - 50}" height="${H - 54}" preserveAspectRatio="none" opacity="${av}"/>`;
  h += `<line x1="46" x2="${W - 4}" y1="${H - 36}" y2="${H - 36}" stroke="var(--line)"/><line x1="46" x2="46" y1="18" y2="${H - 36}" stroke="var(--line)"/>`;
  reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 18}" text-anchor="middle">${v}</text>`; });
  reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
  h += `<text x="${W - 4}" y="${H - 4}" text-anchor="end">${esc(s.x)}</text><text x="46" y="12">${esc(s.y)}</text>`;
  if (s.reseau && s.reseau.traits) h += `<svg x="46" y="18" width="${W - 50}" height="${H - 54}" viewBox="46 18 ${W - 50} ${H - 54}">${s.reseau.traits.map(([a, b, c]) => {
    const loin = 50, n = Math.hypot(a, b) || 1, px = (-a * c) / n ** 2, py = (-b * c) / n ** 2, ux = -b / n, uy = a / n;
    return `<line x1="${X(px - loin * ux)}" y1="${Y(py - loin * uy)}" x2="${X(px + loin * ux)}" y2="${Y(py + loin * uy)}" stroke="var(--ink)" stroke-width="1.8" stroke-dasharray="7 4"/>`;
  }).join("")}</svg>`;
  const juge = s.juge, point = (p, test) => {
    const c = p[2] ? "var(--hot)" : "var(--fill)", o = juge ? (juge === (test ? "test" : "train") ? 1 : 0.22) : s.zone && test ? 0.3 : 1;
    return `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.2" fill="${test ? "var(--card)" : c}" stroke="${test ? c : "var(--card)"}" stroke-width="${test ? 2.2 : 0.8}" opacity="${o}"/>`;
  };
  h += s.train.map((p) => point(p, false)).join("") + s.test.map((p) => point(p, true)).join("");
  (s.formes || []).forEach((f) => {
    const c = f.c ? "var(--hot)" : "var(--ink)";
    h += `<svg x="46" y="18" width="${W - 50}" height="${H - 54}" viewBox="46 18 ${W - 50} ${H - 54}"><polygon points="${f.bord.map((p) => X(p[0]) + "," + Y(p[1])).join(" ")}" fill="none" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 4" opacity="${av}"/><circle cx="${X(f.centre[0])}" cy="${Y(f.centre[1])}" r="8" fill="var(--card)" stroke="${c}" stroke-width="4" opacity="${av}"/></svg>`;
  });
  const j = juge === "train" ? s.train : s.test;
  if (s.faux) s.faux.forEach((i) => { const a = X(j[i][0]), b = Y(j[i][1]); h += `<path d="M${a - 6} ${b - 6}L${a + 6} ${b + 6}M${a + 6} ${b - 6}L${a - 6} ${b + 6}" stroke="var(--ink)" stroke-width="2.2"/>`; });
  let info = `<em>● ${esc(s.cible)} = 1</em> · ● ${esc(s.cible)} = 0`;
  info += s.separe ? ` · ${s.train.length} train / ${s.test.length} test` : ` · ${s.train.length} lignes`;
  if (s.vide) info += " · modèle vide";
  if (s.modele) info += `<br>${esc(s.modele)}`;
  if (s.faux) info += ` · <em>× ${s.faux.length} erreur${s.faux.length > 1 ? "s" : ""}</em>`;
  if (s.erreur) info += ` · ${esc(s.erreur.nom)} <em>${s.erreur.v.toFixed(2)}</em>`;
  const frontiere = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Points et zones du modèle">${h}</svg><p class="name">${info}</p>`;
  const r = s.reseau, reglages = r && r.couches ? r.couches.slice(1).reduce((t, c, i) => t + c * r.couches[i] + c, 0) : 0;
  const archi = r ? `<div class="duo-head"><b>Architecture</b><span class="soft tabular">${reglages} réglages</span></div>${schemaReseau(r, [s.x, s.y], s.cible)}<p class="soft petit">${r.couches[0]} entrées → <b>${r.couches.slice(1, -1).join(" + ") || 0}</b> cachés → ${r.couches[r.couches.length - 1]} sortie</p>` : "";
  const corps = (duo
    ? `<div class="sc-duo"><div class="sc-main"><div class="duo-head"><b>Frontière de décision</b><span class="soft">${r.traits ? "1 trait = 1 neurone" : ""}</span></div>${frontiere}</div><div class="sc-side">${archi}</div></div>`
    : frontiere + (r ? schemaReseau(r, [s.x, s.y], s.cible) : ""))
    + (s.grille ? tableauGrille(s.grille) : "");
  if (!s.arbre) { el.innerHTML = corps; return; }
  el.innerHTML = `<div class="vue-tabs" role="tablist" aria-label="Vue du modèle">${[["arbre", "Arbre"], ["frontiere", "Frontière"]].map(([v, t2]) => `<button type="button" role="tab" data-vue="${v}" aria-selected="${vueClasses === v}">${t2}</button>`).join("")}</div>`
    + (vueClasses === "arbre" ? `<p class="name">${info}</p>` + dessinArbre(s.arbre, { cible: s.cible, classes: ["0", "1"] }) : corps);
  el.querySelectorAll(".vue-tabs button").forEach((b) => { b.onclick = () => { vueClasses = b.dataset.vue; sceneClasses(el, s, av); }; });
}
const reperes = (a, b) => { const d = (b - a) / 5, e = 10 ** Math.floor(Math.log10(d)), p = [1, 2, 5, 10].map((f) => f * e).find((f) => f >= d), r = []; for (let v = Math.ceil(a / p) * p; v <= b; v += p) r.push(+v.toPrecision(6)); return r; };
function dessinGroupes(el, s, e) {
  const W = el.clientWidth || 320, H = 260, coul = (g) => (g < 0 ? "var(--card)" : `var(--g${g % 8})`);
  const b = (i) => { const v = s.pts.map((p) => p[i]), a = Math.min(...v), z = Math.max(...v), m = (z - a) * 0.07; return [a - m, z + m]; };
  const [x0, x1] = b(0), [y0, y1] = b(1), X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 50), Y = (y) => H - 36 - ((y - y0) / (y1 - y0)) * (H - 54);
  let h = `<line x1="46" x2="${W - 4}" y1="${H - 36}" y2="${H - 36}" stroke="var(--line)"/><line x1="46" x2="46" y1="18" y2="${H - 36}" stroke="var(--line)"/>`;
  reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 18}" text-anchor="middle">${v}</text>`; });
  reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
  h += `<text x="${W - 4}" y="${H - 4}" text-anchor="end">${esc(s.x)}</text><text x="46" y="12">${esc(s.y)}</text>`;
  if (e && s.modele === "AffinityPropagation") s.pts.forEach((p, i) => { const c = e.c[e.g[i]]; if (c) h += `<line x1="${X(p[0])}" y1="${Y(p[1])}" x2="${X(c[0])}" y2="${Y(c[1])}" stroke="${coul(e.g[i])}" stroke-width="1" opacity=".35"/>`; });
  s.pts.forEach((p, i) => {
    const g = e ? e.g[i] : 0, seul = e && g === -1, a = X(p[0]), c = Y(p[1]);
    h += seul ? `<path d="M${a - 5} ${c - 5}L${a + 5} ${c + 5}M${a + 5} ${c - 5}L${a - 5} ${c + 5}" stroke="var(--ink)" stroke-width="2.2"/>`
      : `<circle cx="${a}" cy="${c}" r="4.2" fill="${e ? coul(g) : "var(--soft)"}" stroke="${e && g < 0 ? "var(--soft)" : "var(--card)"}" stroke-width="${e && g < 0 ? 1.5 : 0.8}"/>`;
  });
  if (e && e.ici) { const a = X(e.ici[0]), c = Y(e.ici[1]); h += `<ellipse cx="${a}" cy="${c}" rx="${X(x0 + s.eps) - X(x0)}" ry="${Y(y0) - Y(y0 + s.eps)}" fill="none" stroke="var(--ink)" stroke-width="2.2"/>`; }
  (e && s.moyens ? s.moyens : []).forEach((m) => { const a = X(m[0]), c = Y(m[1]); h += `<path d="M${a - 9} ${c}H${a + 9}M${a} ${c - 9}V${c + 9}" stroke="var(--ink)" stroke-width="3.5"/>`; });
  if (e) e.c.forEach((c, i) => {
    h += s.modele === "KMeans" ? `<circle cx="${X(c[0])}" cy="${Y(c[1])}" r="11" fill="${coul(i)}" stroke="var(--ink)" stroke-width="2.8"/><text x="${X(c[0])}" y="${Y(c[1]) + 4}" text-anchor="middle" class="num">${i}</text>`
      : `<circle cx="${X(c[0])}" cy="${Y(c[1])}" r="8.5" fill="${coul(i)}" stroke="var(--ink)" stroke-width="3"/>`;
  });
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Points et groupes">${h}</svg>`;
}
function sceneGroupes(el, s, anime, garder) {
  const E = s.etapes || [];
  if (!E.length) { el.innerHTML = '<div class="dess"></div><p class="name"></p>'; dessinGroupes(el.firstChild, s, null); el.lastChild.textContent = `${s.pts.length} points, sans groupe connu`; return; }
  const n = E.length - 1, fin = E[n], nb = new Set(fin.g.filter((g) => g >= 0)).size, seuls = fin.g.filter((g) => g === -1).length;
  el.innerHTML = `<div class="dess"></div><p class="name"><em>${nb} groupe${nb > 1 ? "s" : ""}</em>${seuls ? ` · ${seuls} isolé${seuls > 1 ? "s" : ""}` : ""}${s.erreur ? ` · silhouette <em>${s.erreur.v.toFixed(2)}</em>` : ""}</p><label class="rejeu">Rejouer la recherche<input type="range" min="0" max="${n}" value="${n}"></label><p class="name quand2"></p>`;
  const d = el.querySelector(".dess"), inp = el.querySelector("input"), q = el.querySelector(".quand2");
  const voir = (i) => { dessinGroupes(d, s, E[i]); inp.value = i; q.textContent = E[i].t; };
  inp.oninput = () => { garder(0); voir(+inp.value); };
  if (!anime || !n) { voir(n); return; }
  voir(0);
  let t0 = 0, vu = 0;
  const duree = Math.max(130, Math.min(750, 5200 / (n + 1)));
  const pas = (t) => { t0 = t0 || t; const i = Math.min(n, Math.floor((t - t0) / duree)); if (i !== vu) { vu = i; voir(i); } if (i < n) garder(requestAnimationFrame(pas)); };
  garder(requestAnimationFrame(pas));
}
function frise(el, n, voir, anime, garder, ms) {
  const inp = el.querySelector(".rejeu input"), aller = (i) => { inp.value = i; voir(i); };
  inp.oninput = () => { garder(0); voir(+inp.value); };
  if (!anime || !n) { aller(n); return; }
  aller(0);
  let t0 = 0, vu = 0;
  const pas = (t) => { t0 = t0 || t; const i = Math.min(n, Math.floor((t - t0) / ms)); if (i !== vu) { vu = i; aller(i); } if (i < n) garder(requestAnimationFrame(pas)); };
  garder(requestAnimationFrame(pas));
}
const htmlFrise = (titre, n) => `<label class="rejeu">${titre}<input type="range" min="0" max="${n}" value="${n}"></label><p class="name quand2"></p>`;
function sceneAnormal(el, s, garder) {
  const W = el.clientWidth || 320, H = 260, b = (i) => { const v = s.pts.map((p) => p[i]), a = Math.min(...v), z = Math.max(...v), m = (z - a) * 0.09; return [a - m, z + m]; };
  const [x0, x1] = b(0), [y0, y1] = b(1), X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 50), Y = (y) => H - 36 - ((y - y0) / (y1 - y0)) * (H - 54);
  const nb = s.scores.filter((q) => q > s.seuil).length;
  el.innerHTML = `<div class="dess"></div><p class="name"><em>${nb} point${nb > 1 ? "s" : ""} signalé${nb > 1 ? "s" : ""}</em> sur ${s.pts.length}</p>${htmlFrise("Examiner un point", s.cas.length - 1)}`;
  const d = el.querySelector(".dess"), q = el.querySelector(".quand2");
  const voir = (k) => {
    const c = s.cas[k], ici = s.pts[c.i];
    let h = `<line x1="46" x2="${W - 4}" y1="${H - 36}" y2="${H - 36}" stroke="var(--line)"/><line x1="46" x2="46" y1="18" y2="${H - 36}" stroke="var(--line)"/>`;
    reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 18}" text-anchor="middle">${v}</text>`; });
    reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
    s.pts.forEach((p, i) => { const g = s.scores[i] > s.seuil; h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${g ? Math.min(16, 5 + s.scores[i] * 1.4) : 3.5}" fill="${g ? "none" : "var(--fill)"}" stroke="${g ? "var(--hot)" : "var(--card)"}" stroke-width="${g ? 2 : 0.6}"/>`; if (g) h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="3.2" fill="var(--hot)"/>`; });
    c.v.forEach((v) => { const p = s.pts[v]; h += `<line x1="${X(ici[0])}" y1="${Y(ici[1])}" x2="${X(p[0])}" y2="${Y(p[1])}" stroke="var(--g1)" stroke-width="1.5"/><circle cx="${X(p[0])}" cy="${Y(p[1])}" r="3.8" fill="var(--g1)"/>`; });
    h += `<circle cx="${X(ici[0])}" cy="${Y(ici[1])}" r="5.5" fill="var(--ink)"/>`;
    d.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Scores d'anomalie">${h}</svg>`;
    q.innerHTML = `${esc(c.t)} · score <em>${s.scores[c.i].toFixed(1)}</em>`;
  };
  frise(el, 0, voir, false, garder, 0);
}
function sceneCarte(el, s, anime, garder) {
  const E = s.etapes, n = E.length - 1, W = el.clientWidth || 320, H = 260;
  const tout = E.flatMap((e) => e.p), b = (i) => { const v = tout.map((p) => p[i]), a = Math.min(...v), z = Math.max(...v), m = (z - a) * 0.05; return [a - m, z + m]; };
  const [x0, x1] = b(0), [y0, y1] = b(1), X = (x) => ((x - x0) / (x1 - x0)) * W, Y = (y) => H - ((y - y0) / (y1 - y0)) * H;
  const leg = s.noms ? `<p class="keys2">${esc(s.champ)} : ${s.noms.map((q, i) => `<span><i style="background:var(--g${i})"></i>${esc(q)}</span>`).join("")}</p>` : "";
  const parts = s.parts ? `<div class="barres">${s.parts.map((v, i) => `<div><span class="name">axe ${i + 1}</span><span class="piste"><span style="width:${v * 100}%"></span></span><span class="name">${Math.round(v * 100)} %</span></div>`).join("")}</div>` : "";
  el.innerHTML = `<div class="dess"></div><p class="name">${s.dim} colonnes → 2 axes${s.erreur ? ` · fiabilité <em>${s.erreur.v.toFixed(2)}</em>` : ""}</p>${leg}${n ? htmlFrise(s.modele === "PCA" ? "Tourner autour du nuage" : "Rejouer la construction", n) : ""}${parts}`;
  const d = el.querySelector(".dess"), q = el.querySelector(".quand2");
  const voir = (i) => {
    let h = `<rect width="${W}" height="${H}" rx="8" fill="var(--bg)"/>`;
    E[i].p.forEach((p, k) => { h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="3.8" fill="${s.coul ? `var(--g${s.coul[k]})` : "var(--fill)"}" stroke="var(--card)" stroke-width=".6"/>`; });
    const mis = [];
    if (s.fleches && i === n) s.fleches.forEach((f) => {
      const l = Math.min(W, H) * 0.36, a = X(0), c = Y(0), u = a + f.x * l, v = c - f.y * l;
      let ty = v + (f.y < 0 ? 14 : -4);
      while (mis.some((z) => Math.abs(z[0] - u) < 90 && Math.abs(z[1] - ty) < 14)) ty += 15;
      mis.push([u, ty]);
      h += `<line x1="${a}" y1="${c}" x2="${u}" y2="${v}" stroke="var(--ink)" stroke-width="2.2"/><circle cx="${u}" cy="${v}" r="3.5" fill="var(--ink)"/><text class="fl" x="${u + (f.x < 0 ? -7 : 7)}" y="${ty}" text-anchor="${f.x < 0 ? "end" : "start"}">${esc(f.nom)}</text>`;
    });
    d.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Carte en 2D">${h}</svg>`;
    if (q) q.textContent = E[i].t;
  };
  if (n) frise(el, n, voir, anime, garder, s.modele === "PCA" ? 190 : 330); else voir(0);
}
function sceneBarres(el, s) {
  const m = Math.max(0.001, ...s.lignes.map((l) => l.v));
  el.innerHTML = `<p class="soft petit">${esc(s.titre)}</p><div class="barres">${s.lignes.map((l) => `<div><span class="name">${esc(l.nom)}</span><span class="piste"><span style="width:${(Math.max(0, l.v) / m) * 100}%"></span></span><span class="name">${l.v.toFixed(3)}</span></div>`).join("")}</div>`;
}
function sceneEssaim(el, s) {
  const W = el.clientWidth || 320, g = 84, pas = 44, H = s.lignes.length * pas + 40;
  const v = s.lignes.flatMap((l) => l.pts.map((p) => p[0])), a = Math.min(0, ...v), b = Math.max(0, ...v), X = (x) => g + 8 + ((x - a) / (b - a || 1)) * (W - g - 20);
  let h = `<line x1="${X(0)}" x2="${X(0)}" y1="4" y2="${H - 34}" stroke="var(--ink)"/>`;
  s.lignes.forEach((l, i) => {
    const y = i * pas + 24, cases = {};
    h += `<line x1="${g}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--line)"/><text x="0" y="${y + 4}">${esc(l.nom)}</text>`;
    l.pts.forEach((p) => {
      const k = Math.round(X(p[0]) / 6), n = (cases[k] = (cases[k] || 0) + 1), d = Math.min(16, Math.ceil((n - 1) / 2) * 4) * (n % 2 ? 1 : -1);
      h += `<circle cx="${X(p[0])}" cy="${y + d}" r="3" fill="color-mix(in srgb,var(--hot) ${Math.round(p[1] * 100)}%,var(--fill))"/>`;
    });
  });
  h += `<text x="${g}" y="${H - 14}">← pousse vers 0</text><text x="${W - 2}" y="${H - 14}" text-anchor="end">pousse vers 1 →</text>`;
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Contributions SHAP">${h}</svg>`;
}
function sceneCascade(el, s) {
  const W = el.clientWidth || 320, g = 114, pas = 36, n = s.lignes.length, H = (n + 2) * pas + 24, L2 = [...s.lignes].reverse();
  let c = s.base; const pts = [c]; L2.forEach((l) => { c += l.v; pts.push(c); });
  const a = Math.min(0, ...pts), b = Math.max(0, ...pts), X = (x) => g + 22 + ((x - a) / (b - a || 1)) * (W - g - 70);
  const proba = (z) => 1 / (1 + Math.exp(-z)), pc = (z) => Math.round(proba(z) * 100) + " %";
  let h = `<line x1="${X(0)}" x2="${X(0)}" y1="0" y2="${H - 22}" stroke="var(--line)" stroke-width="2" stroke-dasharray="4 4"/>`;
  const rang = (i, t, d, f, txt, col) => {
    const y = i * pas + 4, x0 = Math.min(X(d), X(f)), w = Math.max(3, Math.abs(X(f) - X(d))), droite = f >= d;
    h += `<text x="0" y="${y + 17}">${esc(t)}</text><rect x="${x0}" y="${y}" width="${w}" height="24" rx="3" fill="${col}"/><text x="${droite ? x0 + w + 5 : x0 - 5}" y="${y + 16}" text-anchor="${droite ? "start" : "end"}">${txt}</text>`;
    if (i <= n) h += `<line x1="${X(f)}" x2="${X(f)}" y1="${y + 24}" y2="${y + pas}" stroke="var(--soft)"/>`;
  };
  rang(0, "départ", 0, s.base, s.base.toFixed(2), "var(--line)");
  L2.forEach((l, i) => rang(i + 1, `${l.nom} = ${l.val}`, pts[i], pts[i + 1], (l.v < 0 ? "−" : "+") + Math.abs(l.v).toFixed(2), l.v < 0 ? "var(--fill)" : "var(--hot)"));
  rang(n + 1, "arrivée", 0, s.total, s.total.toFixed(2), "var(--soft)");
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Explication SHAP">${h}</svg><p class="name">probabilité : ${pc(s.base)} → <em>${pc(s.total)}</em></p>`;
}
function scene(el, s, av) {
  const dessin = { barres: sceneBarres, essaim: sceneEssaim, cascade: sceneCascade, arbre: sceneArbre }[s.type];
  if (dessin) { dessin(el, s); return; }
  if (s.type === "classes") { sceneClasses(el, s, av); return; }
  const W = el.clientWidth || 320, H = 240, tous = [...s.train, ...s.test];
  const borne = (i) => { const v = tous.map((p) => p[i]), a = Math.min(...v), b = Math.max(...v), m = (b - a || 1) * 0.08; return [a - m, b + m]; };
  const [x0, x1] = borne(0), [y0, y1] = borne(1);
  const X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 54), Y = (y) => H - 36 - ((y - y0) / (y1 - y0)) * (H - 54);
  let h = `<line x1="46" x2="${W - 4}" y1="${H - 36}" y2="${H - 36}" stroke="var(--line)"/><line x1="46" x2="46" y1="18" y2="${H - 36}" stroke="var(--line)"/>`;
  reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 18}" text-anchor="middle">${v}</text>`; });
  reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
  h += `<text x="${W - 4}" y="${H - 4}" text-anchor="end">${esc(s.x)}</text><text x="46" y="12">${esc(s.y)}</text>`;
  const trait = (x, a, b) => `<line x1="${X(x)}" x2="${X(x)}" y1="${Y(a)}" y2="${Y(b)}" stroke="var(--hot)" stroke-width="2.2"/>`;
  let info = `● ${s.train.length} ${s.separe ? "train" : "lignes"}` + (s.separe ? ` · <em>○ ${s.test.length} test</em>` : "");
  if (s.droite) {
    const n = s.appris || s.train, mx = n.reduce((t, p) => t + p[0], 0) / n.length, a = av * s.droite[0], my = s.droite[0] * mx + s.droite[1], b = my - a * mx, f = (x) => a * x + b;
    h += `<svg x="46" y="18" width="${W - 50}" height="${H - 54}" viewBox="46 18 ${W - 50} ${H - 54}"><line x1="${X(x0)}" y1="${Y(f(x0))}" x2="${X(x1)}" y2="${Y(f(x1))}" stroke="var(--ink)" stroke-width="2.8"/></svg>`;
    if (!s.pred) n.forEach((p) => { h += trait(p[0], p[1], f(p[0])); });
    if (s.erreur && s.vrai) s.vrai.forEach((p, i) => { h += trait(p[0], p[1], s.pred[i][1]); });
    info += ` · ${esc(s.y)} = <em>${a.toFixed(2)}</em>×${esc(s.x)} ${b < 0 ? "−" : "+"} <em>${Math.abs(b).toFixed(1)}</em>`;
  } else if (s.vide) info += " · modèle vide";
  const pale = s.separe && !s.pred && s.droite ? 0.4 : 1;
  s.train.forEach((p) => { h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.5" fill="var(--fill)" opacity="${s.pred ? 0.3 : 1}"/>`; });
  s.test.forEach((p) => { h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.5" fill="var(--card)" stroke="var(--hot)" stroke-width="2.2" opacity="${pale}"/>`; });
  if (s.pred) { s.pred.forEach((p) => { h += `<rect x="${X(p[0]) - 4}" y="${Y(p[1]) - 4}" width="8" height="8" fill="var(--hot)"/>`; }); }
  if (s.erreur) info += ` · ${esc(s.erreur.nom)} <em>${s.erreur.v.toFixed(2)}</em>`;
  el.innerHTML = `<svg class="fit" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Points et modèle">${h}</svg><p class="name">${info}</p>`;
}

/* ---------- Étapes ---------- */
async function reussir(i) {
  if (etapes.includes(i) && !(i === 4 && aRevoir)) return;
  const p = await api("etape", { lecon: L.id, etape: i });
  etapes = p.etapes;
  if (i === 4) aRevoir = false;
  onglets();
}
let actif = 0;
function onglets() {
  const nb = (L.exercices || []).length, faits = nb ? Object.values(L.exos).filter((x) => x === "ok").length : 0;
  const parts = NOMS.map((n, i) => {
    const fait = etapes.includes(i);
    return `<button role="tab" id="tab${i}" class="${fait ? "fait" : ""}" aria-selected="${i === actif}"><span class="step-num">${fait ? "✓" : i + 1}</span><span>${n}</span></button>`;
  });
  if (nb) {
    const fait = faits === nb;
    parts.push(`<button role="tab" id="tab5" class="${fait ? "fait" : ""}" aria-selected="${actif === 5}"><span class="step-num">${fait ? "✓" : 6}</span><span>Exos <small>${faits}/${nb}</small></span></button>`);
  }
  $("tabs").innerHTML = parts.join('<span class="step-sep" aria-hidden="true"></span>');
  [...$("tabs").querySelectorAll("button")].forEach((b, i) => { b.onclick = () => { choisir(i); b.focus(); }; });
}
function choisir(i) {
  if (actifLecteur) actifLecteur.stop();
  actif = i; onglets();
  document.querySelectorAll("#v-lecon > .t").forEach((t, j) => { t.hidden = j !== i; });
}
const suite = (i) => `<button class="suite btn-pri">Passer à « ${NOMS[i]} » →</button>`;
const brancher = (el, i) => { const b = el.querySelector(".suite"); if (b) b.onclick = () => { choisir(i); }; };


async function etapeComprendre() {
  const d = L.dessin ? { ...L.dessin, ligneAjout: L.dessin.total ? L.code.split("\n").findIndex((l) => l.trim().startsWith(L.dessin.total + " = " + L.dessin.total)) + 1 : 0 } : null;
  editeurCockpit($("comprendre"), {
    id: "comprendre-code", lang: L.langage, code: L.code, codeOrigine: L.code, fichier: L.langage === "sql" ? "exemple.sql" : L.langage === "docker" ? fichierDocker(L, L.code) : L.langage === "git" || L.langage === "terminal" ? "commandes.sh" : L.langage === "pytest" ? "test_livraisons.py" : "exemple.py",
    but: L.but,
    objectif: L.objectif || (L.langage === "pytest" ? "Modifier la fonction ou ses tests : le tableau des tests et la sortie de pytest suivent en direct." : L.langage === "terminal" ? "Modifier les commandes : l'arbre du dossier, le tuyau et la sortie suivent en direct." : L.langage === "git" ? "Modifier les commandes : les trois zones, le graphe des commits et la sortie suivent en direct." : L.langage === "docker" ? "Modifier les commandes : le dessin de la machine et la sortie suivent en direct." : "Modifier le code ou les curseurs : le dessin et la mémoire suivent en direct."),
    direct: true, curseurs: L.curseurs || [], curseursAuto: !(L.curseurs && L.curseurs.length), notes: L.notes_curseur, dessin: d, explications: L.explications, plante: L.plante,
    attente: L.attente || "Python exécute le code…", btnLabel: "Exécuter", autorun: true,
    run: (code) => api("executer", { code, lecon: L.id }),
    fin: () => reussir(0).catch(() => {}),
    suivant: { label: "Deviner →", action: () => choisir(1) },
  });
}

function etapeDeviner() {
  let n = 0; const el = $("deviner");
  const montrer = () => {
    const q = L.deviner[n];
    el.innerHTML = `<div class="row" style="justify-content:space-between"><span class="badge badge-pri">Question ${n + 1} sur ${L.deviner.length}</span><span class="soft petit">${L.deviner.map((_, i) => (i === n ? "●" : "○")).join(" ")}</span></div>
      <h2>${esc(q.question)}</h2><p class="soft">${esc(q.avant)}</p>
      <div class="code-static">${q.ligne.includes("\n") ? q.ligne.split("\n").map((l) => `<div>${colorerLigne(l, L.langage === "docker" || L.langage === "git" || L.langage === "terminal" ? L.langage : L.langage === "sql")}</div>`).join("") : `<div class="on">${colorerLigne(q.ligne, L.langage === "docker" || L.langage === "git" || L.langage === "terminal" ? L.langage : L.langage === "sql")}</div>`}</div>
      <div class="row">${q.choix.map((c, i) => `<button class="choix" data-i="${i}" aria-pressed="false">${esc(c[0])}</button>`).join("")}</div>
      <p class="msg verdict-box" role="status"></p><div class="row apres"></div>`;
    el.querySelectorAll(".choix").forEach((b) => {
      b.onclick = () => {
        const i = +b.dataset.i, m = el.querySelector(".msg");
        el.querySelectorAll(".choix").forEach((c) => c.setAttribute("aria-pressed", c === b));
        m.textContent = q.choix[i][1]; m.className = "msg verdict-box " + (i === q.bon ? "oui" : "non");
        if (i !== q.bon) return;
        const a = el.querySelector(".apres");
        if (n < L.deviner.length - 1) { a.innerHTML = '<button class="go">Question suivante →</button>'; a.firstChild.onclick = () => { n++; montrer(); }; }
        else { a.innerHTML = suite(2); brancher(a, 2); reussir(1).catch(() => {}); }
      };
    });
  };
  montrer();
}

function etapeCompleter() {
  const c = L.completer, el = $("completer"); let i = 0;
  const largeur = (j) => Math.max(6, ...((c.trous[j] || {}).ok || [""]).map((o) => o.length)) + 3;
  el.innerHTML = `<div class="completer-grid"><div class="card stack"><h2>Remplis les trous</h2><p class="soft">${esc(c.consigne)}</p><div class="code-static">${c.code.split("\n").map((l) => `<div>${esc(l).replace(/___/g, () => { i++; return `<input class="blank" id="trou${i}" aria-label="Trou ${i}" autocomplete="off" autocapitalize="off" spellcheck="false" style="width:${largeur(i - 1)}ch">`; })}</div>`).join("")}</div><div class="row"><button class="btn-pri">Vérifier mes réponses</button></div><p class="msg verdict-box" role="status"></p><div class="row apres"></div></div>`
    + `<div class="poignee v" data-cle="completer" role="separator" tabindex="0" aria-orientation="vertical" aria-label="Largeur du code et du résultat" title="Glisser pour redimensionner · double-clic : taille d'origine"></div><div class="card stack resultat" hidden><div class="duo-head"><b>Résultat du code</b><span class="soft res-info"></span></div><div class="card console-strip"><span class="label">Sortie écran</span><pre class="out-slot">—</pre></div><div class="stage-slot stack res-dessin"></div></div></div>`;
  const champs = [...el.querySelectorAll(".blank")], b = el.querySelector(".btn-pri");
  brancherPoignees(el);
  champs.forEach((x) => x.addEventListener("keydown", (e) => { if (e.key === "Enter") b.click(); }));
  b.onclick = () => occupe(b, async () => {
    const m = el.querySelector(".msg"), v = champs.map((x) => x.value.trim());
    const faux = c.trous.findIndex((t, j) => !t.ok.includes(v[j]));
    if (faux >= 0) {
      const t = c.trous[faux], bon = t.ok.find((o) => o.toLowerCase() === v[faux].toLowerCase());
      m.className = "msg verdict-box non";
      m.textContent = bon ? `Presque ! Attention aux majuscules : pour Python, « ${v[faux]} » et « ${bon} » sont deux noms différents.` : t.indice;
      champs[faux].focus(); return;
    }
    let j = 0; const code = c.code.replace(/___/g, () => v[j++]);
    const r = await api("executer", { code, lecon: L.id });
    if (r.erreur) {
      m.className = "msg verdict-box non";
      m.textContent = `Les réponses sont les bonnes, mais ${r.sql ? "la base refuse la requête" : r.docker ? "Docker refuse une commande" : r.git ? "une commande est refusée" : "Python s'arrête"}${r.erreur.ligne ? " ligne " + r.erreur.ligne : ""} : ${r.erreur.fr}`;
      return;
    }
    montrerResultat(el, r, code);
    const aDroite = matchMedia("(min-width:960px)").matches;
    m.className = "msg verdict-box oui"; m.textContent = "✓ " + (aDroite ? c.bravo.replace(/\b(en |ci-)dessous\b/g, "à droite") : c.bravo);
    el.querySelector(".apres").innerHTML = suite(3); brancher(el, 3);
    el.querySelector(".apres").scrollIntoView({ block: "nearest" });
    await reussir(2);
  });
}

/* Compléter : le code juste est exécuté et son résultat (sortie + dessin final) s'affiche à côté */
function montrerResultat(el, r, code) {
  const box = el.querySelector(".resultat"), S = r.steps || [], lignes = code.split("\n");
  el.querySelector(".completer-grid").classList.add("avec-resultat");
  box.hidden = false;
  ecrireSortie(box.querySelector(".out-slot"), r.sortie ? r.sortie.replace(/\n$/, "") : "—");
  box.querySelector(".res-info").textContent = r.sql ? "requête exécutée" : `${S.length} ${r.docker || r.git ? "commande" : "étape"}${S.length > 1 ? "s" : ""} exécutée${S.length > 1 ? "s" : ""}`;
  const slot = box.querySelector(".res-dessin");
  if (!S.length) { slot.innerHTML = ""; return; }
  let k = S.length - 1;
  for (let j = S.length - 1; j >= 0; j--) if (S[j].scene != null || S[j].tamis) { k = j; break; }
  const neur = !r.sql && !r.docker && !r.git ? detecterNeurone(code) : null;
  peindreScene(slot, r, S[k], k ? S[k - 1] : null, neur ? { neurone: neur } : null, lignes, { id: 0 }, null);
}

function etapeReparer() {
  const el = $("reparer"); let n = 0;
  const montrer = () => editeurCockpit(el, {
    id: "reparer" + n, lang: L.langage, fichier: L.langage === "docker" ? fichierDocker(L, L.reparer[n].code, L.reparer[n].exercice) : L.langage === "git" || L.langage === "terminal" ? "commandes.sh" : undefined, titre: `Réparer ce code (${n + 1} sur ${L.reparer.length})`,
    consigne: L.reparer[n].consigne, code: L.reparer[n].code, cle: `ap-${L.id}-reparer-${n}`, btnLabel: "Vérifier", debut: "fin",
    run: (code) => api("corriger", { code, lecon: L.id, partie: "reparer", numero: n }),
    ok: async (a) => {
      if (n < L.reparer.length - 1) { a.innerHTML = '<button class="btn-pri">Code suivant →</button>'; a.firstChild.onclick = () => { n++; montrer(); }; }
      else { a.innerHTML = suite(4); brancher(a, 4); await reussir(3); }
    },
  });
  montrer();
}

function etapeEcrire() {
  const x = L.ecrire;
  setTimeout(() => { const b = $("ecrire").querySelector(".but-card"); if (b && L.but) schemaProjet($("ecrire"), L.but); }, 0);
  editeurCockpit($("ecrire"), {
    id: "ecrirecode", lang: L.langage, fichier: L.langage === "docker" ? fichierDocker(L, "", L.ecrire.exercice) : L.langage === "git" || L.langage === "terminal" ? "commandes.sh" : undefined, titre: x.titre || (aRevoir ? "Révision : le réécrire de mémoire" : "En autonomie, depuis une page vide"),
    consigne: x.consigne, indices: x.indices, code: x.code, objectifs: x.objectifs, cle: `ap-${L.id}-ecrire`, vide: aRevoir, btnLabel: "Vérifier", debut: "fin",
    dessin: x.suivre ? { suivre: x.suivre } : undefined,
    but: L.type === "projet" && L.but && !L.but.etapes.some((e) => e.exo != null) ? L.but : undefined,
    run: (code) => api("corriger", { code, lecon: L.id, partie: "ecrire", numero: 0 }),
    ok: async (a) => {
      await reussir(4);
      const s = aFaire(await api("parcours"), L.module);
      a.innerHTML = ((L.exercices || []).length ? '<button class="btn-pri" data-n="2">S\'entraîner (' + L.exercices.length + ' exos)</button>' : "") + (s ? `<button class="go" data-n="1">${s.a_revoir ? "Réviser" : "Suivant"} : ${tit(s.titre)}</button>` : "") + '<button data-n="0">Parcours</button>';
      a.querySelectorAll("button").forEach((b) => { b.onclick = () => (b.dataset.n === "2" ? choisir(5) : b.dataset.n === "1" ? lancerLecon(s) : aller("parcours")); });
    },
  });
}

let exo = 0;
function etapeExos() {
  const X = L.exercices || [];
  if (!X.length) { $("exos").innerHTML = ""; return; }
  const libre = X.findIndex((x, i) => L.exos[i] !== "ok");
  exo = libre < 0 ? 0 : libre;
  const but = L.type === "projet" && L.but && L.but.etapes.some((e) => e.exo != null) ? L.but : null;
  $("exos").innerHTML = (but ? htmlBut(but) : "") + '<div class="exos-bar" id="exoliste"></div><div id="exoun" class="cockpit-body"></div>';
  if (but) { brancherBut($("exos")); majButExos($("exos"), but); schemaProjet($("exos"), but); }
  ouvrirExo(exo);
}
function listeExos() {
  const X = L.exercices, niveaux = [...new Set(X.map((x) => x.niveau))];
  $("exoliste").innerHTML = `<div class="exos">${niveaux.map((v) => `<div class="exo-grp"><span class="soft">${esc(v)}</span><div class="row" style="gap:4px">${X.map((x, i) => (x.niveau === v ? `<button data-e="${i}" class="num ${L.exos[i] || ""}" aria-current="${i === exo}">${L.exos[i] === "ok" ? "✓ " : L.exos[i] === "vu" ? "• " : ""}${i + 1}</button>` : "")).join("")}</div></div>`).join("")}</div>${Object.values(L.exos).includes("vu") ? '<span class="badge badge-warn">Pointillés = solution vue</span>' : ""}`;
  $("exoliste").querySelectorAll("[data-e]").forEach((b) => { b.onclick = () => ouvrirExo(+b.dataset.e); });
}
function ouvrirExo(i) {
  const x = L.exercices[i], el = $("exoun"), dernier = i === L.exercices.length - 1;
  exo = i; listeExos();
  const noter = async (reussi) => { L.exos = await api("exo", { lecon: L.id, numero: i, reussi }); listeExos(); onglets(); if (L.but && $("exos").querySelector(".but-card")) majButExos($("exos"), L.but); if (L.type === "projet" && L.exercices.every((_, z) => L.exos[z] === "ok")) await reussir(4); };
  const solution = () => `<div class="card solution"><p><b>Une solution</b></p><pre class="brut">${esc(x.solution)}</pre><p class="soft petit">${esc(x.pourquoi)}</p></div>`;
  const suivant = (a) => { const b = a.querySelector(".exosuiv"); if (b) b.onclick = () => ouvrirExo(i + 1); };
  editeurCockpit(el, {
    id: "exocode", lang: x.langage || L.langage, fichier: x.fichier || ((x.langage || L.langage) === "docker" ? fichierDocker(L, x.code || "", x.exercice) : ["git", "terminal"].includes(x.langage || L.langage) ? "commandes.sh" : undefined), titre: `${x.n}. ${x.titre}`, consigne: x.consigne, indices: x.indice ? [x.indice] : null, code: x.code, cle: `ap-${L.id}-exo${i}`, btnLabel: "Vérifier", debut: "fin",
    run: (code) => api("corriger", { code, lecon: L.id, partie: "exos", numero: i }),
    ok: async (a) => {
      await noter(true);
      a.innerHTML = (dernier ? `<span class="badge badge-ok">Dernier exercice terminé ✓</span>` : '<button class="btn-pri exosuiv">Exercice suivant →</button>') + solution();
      suivant(a);
    },
    rate: (a, n) => {
      if (n < 2) return;
      a.innerHTML = '<button class="voir">Voir une solution</button>' + (dernier ? "" : '<button class="exosuiv">Passer au suivant</button>');
      suivant(a);
      a.querySelector(".voir").onclick = async () => { await noter(false); a.innerHTML = solution(); };
    },
  });
}

/* ---------- Écrans ---------- */
const aFaire = (p, module) => p.find((l) => l.a_revoir) || p.find((l) => l.a_son_tour && l.module === module) || p.find((l) => l.a_son_tour);
let debut = null;
/* ---------- Onglets : les leçons ouvertes, comme dans VS Code ---------- */
let ONGLETS = [];
try { ONGLETS = JSON.parse(localStorage.getItem("ap-onglets") || "[]").filter((x) => x && x.id); } catch (e) { ONGLETS = []; }
function garderOnglets() { try { localStorage.setItem("ap-onglets", JSON.stringify(ONGLETS)); } catch (e) { /* sans mémoire */ } }
function ajouterOnglet(l) {
  if (!ONGLETS.some((x) => x.id === l.id)) {
    ONGLETS.push({ id: l.id, titre: l.titre });
    while (ONGLETS.length > 6) ONGLETS.splice(ONGLETS.findIndex((x) => x.id !== l.id), 1);   // 6 au plus : le plus ancien s'en va
    garderOnglets();
  }
  rendreOnglets();
}
function fermerOnglet(id) {
  const i = ONGLETS.findIndex((x) => x.id === id);
  if (i < 0) return;
  ONGLETS.splice(i, 1);
  garderOnglets();
  const vue = location.hash.slice(1) || "parcours";
  if (vue === "lecon" && L && L.id === id) {
    const voisin = ONGLETS[Math.min(i, ONGLETS.length - 1)], x = voisin && parcoursCache.find((y) => y.id === voisin.id);
    if (x) lancerLecon(x); else aller("parcours");
  }
  rendreOnglets();
}
function rendreOnglets() {
  const vue = location.hash.slice(1) || "parcours", ici = vue === "lecon" ? (L ? L.id : debut && debut[0]) : null;
  $("onglets-lecons").innerHTML = ONGLETS.map((x) => `<button type="button" class="onglet onglet-lecon" data-onglet="${x.id}" title="${esc(x.titre)}"${x.id === ici ? ' aria-current="page"' : ""}>
      <span class="onglet-ico" aria-hidden="true">▤</span><span class="onglet-titre">${esc(x.titre)}</span>
      <span class="onglet-fermer" role="button" tabindex="0" data-fermer="${x.id}" aria-label="Fermer l'onglet ${esc(x.titre)}">×</span></button>`).join("");
  $("onglets-lecons").querySelectorAll("[data-onglet]").forEach((b) => {
    b.onclick = (e) => {
      if (e.target.closest("[data-fermer]")) { fermerOnglet(+b.dataset.onglet); return; }
      const x = parcoursCache.find((y) => y.id === +b.dataset.onglet);
      if (x) lancerLecon(x); else api("parcours").then((p) => { parcoursCache = p; const y = p.find((z) => z.id === +b.dataset.onglet); if (y) lancerLecon(y); });
    };
    b.onauxclick = (e) => { if (e.button === 1) { e.preventDefault(); fermerOnglet(+b.dataset.onglet); } };   // clic molette : ferme, comme dans un navigateur
  });
  $("onglets-lecons").querySelectorAll("[data-fermer]").forEach((x) => {
    x.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); fermerOnglet(+x.dataset.fermer); } };
  });
}

function lancerLecon(l) {
  ajouterOnglet(l);
  derniereLecon = l.id;
  retourParcours = true;
  etapeOuverte[l.module] = l.etape;
  L = null;
  debut = [l.id, l.a_revoir ? 4 : Math.max(0, [0, 1, 2, 3, 4].findIndex((i) => !l.etapes.includes(i)))];
  aller("lecon");
}
function majBadgeRevoir(p) {
  const nb = p.filter((l) => l.a_revoir).length;
  $("nav-revoir").textContent = nb;
  $("nav-revoir").hidden = !nb;
}
async function ouvrirLecon() {
  const p = await api("parcours");
  parcoursCache = p;
  majBadgeRevoir(p);
  if (!debut) { const s = aFaire(p); if (!s) { aller("parcours"); return; } lancerLecon(s); return; }
  const [n, etape] = debut, idx = p.findIndex((y) => y.id === n), x = p[idx];
  L = await api("lecon/" + n);
  etapes = x.etapes; aRevoir = x.a_revoir;
  const projet = L.type === "projet";
  $("titre").innerHTML = tit(L.titre);
  $("titre").title = L.titre;
  $("crumb").textContent = `${L.module}${x.groupe ? ` · ${x.groupe}` : ""}${L.etape ? ` · Étape ${x.etape_groupe || L.etape}` : ""} · ${x.sujet}`;
  $("crumb").title = $("crumb").textContent;
  const prevL = p.slice(0, idx).reverse().find((y) => y.existe);
  const nextL = p.slice(idx + 1).find((y) => y.existe);
  $("btn-prev-lecon").disabled = !prevL;
  $("btn-next-lecon").disabled = !nextL;
  $("btn-prev-lecon").onclick = () => prevL && lancerLecon(prevL);
  $("btn-next-lecon").onclick = () => nextL && lancerLecon(nextL);

  $("reperes").innerHTML = `<div class="repere-box"><b>En bref</b><span class="soft">${esc(L.intro)}</span></div><div class="repere-box"><b>Prérequis</b><span class="soft">${esc(L.deja)}</span></div><div class="repere-box"><b>Au programme</b><span class="soft">${esc(L.nouveau)}</span></div>`;
  $("reperes").hidden = true;
  $("btn-reperes").setAttribute("aria-expanded", "false");
  $("btn-tables").textContent = L.docker && L.docker.fichiers ? "Fichiers du projet ▾" : "Tables ▾";
  $("btn-tables").title = L.docker && L.docker.fichiers ? "Afficher les fichiers du projet" : "Afficher les tables SQL";
  if (L.docker && L.docker.fichiers) {
    $("btn-tables").hidden = false;
    $("tables-panel").innerHTML = `<p class="soft petit">Le dossier du projet, sur l'ordinateur : c'est lui que docker build envoie à Docker.</p><div class="dk-projet">${Object.entries(L.docker.fichiers).map(([n, f]) => `<div class="dk-pfic"><b>${esc(n)}</b>${f.genere ? '<p class="soft petit">fichier binaire : le modèle entraîné, enregistré avec joblib</p>' : `<pre class="code-static">${f.texte.split("\n").map((l) => (n === "Dockerfile" || n.endsWith(".py") ? colorerLigne(l, n === "Dockerfile" ? "docker" : false) : esc(l))).join("\n")}</pre>`}</div>`).join("")}</div>`;
    $("tables-panel").hidden = true;
  } else if (L.tables) {
    $("btn-tables").hidden = false;
    $("tables-panel").innerHTML = `<div class="jointure">${L.tables.map((t) => `<div class="tab"><table><caption><b>${esc(t.nom)}</b> · ${t.rows.length} lignes</caption><thead><tr>${t.cols.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${t.rows.map((r) => `<tr>${r.map((v) => `<td${v === "NULL" ? ' class="trou"' : ""}>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`).join("")}</div>`;
    $("tables-panel").hidden = true;
  } else { $("btn-tables").hidden = true; $("tables-panel").hidden = true; }

  $("tabs").parentElement.hidden = projet;
  const serie = projet && L.exercices.length;
  choisir(serie ? 5 : projet ? 4 : etape);
  if (!serie) etapeEcrire();
  etapeExos();
  if (projet) return;
  etapeDeviner(); etapeCompleter(); etapeReparer();
  await etapeComprendre();
}

const jour = (d) => new Date(d + "T12:00").toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" });
const MOD_COLORS = ["var(--g0)", "var(--g1)", "var(--g3)", "var(--g2)"];
/* Les icônes au trait de Lucide (licence ISC), une par module */
const ICONES = {
  "file-code": '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/><path d="M14 2v5a1 1 0 0 0 1 1h5"/><path d="M10 12.5 8 15l2 2.5"/><path d="m14 12.5 2 2.5-2 2.5"/>',
  "chart-scatter": '<circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/><circle cx="18.5" cy="5.5" r=".5" fill="currentColor"/><circle cx="11.5" cy="11.5" r=".5" fill="currentColor"/><circle cx="7.5" cy="16.5" r=".5" fill="currentColor"/><circle cx="17.5" cy="14.5" r=".5" fill="currentColor"/><path d="M3 3v16a2 2 0 0 0 2 2h16"/>',
  "network": '<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
  "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
  "zap": '<path d="M15.914 4a1.5 1.5 0 0 0-2.474-1.561l-9 9A1.5 1.5 0 0 0 5.5 14h4.002a.5.5 0 0 1 .471.666L8.086 20a1.5 1.5 0 0 0 2.475 1.56l9-9A1.5 1.5 0 0 0 18.5 10h-3.997a.5.5 0 0 1-.472-.667z"/>',
  "book-open": '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
  "sigma": '<path d="M18 7V5a1 1 0 0 0-1-1H6.5a.5.5 0 0 0-.4.8l4.5 6a2 2 0 0 1 0 2.4l-4.5 6a.5.5 0 0 0 .4.8H17a1 1 0 0 0 1-1v-2"/>',
  "brain": '<path d="M12 18V5"/><path d="M15 13a4.17 4.17 0 0 1-3-4 4.17 4.17 0 0 1-3 4"/><path d="M17.598 6.5A3 3 0 1 0 12 5a3 3 0 1 0-5.598 1.5"/><path d="M17.997 5.125a4 4 0 0 1 2.526 5.77"/><path d="M18 18a4 4 0 0 0 2-7.464"/><path d="M19.967 17.483A4 4 0 1 1 12 18a4 4 0 1 1-7.967-.517"/><path d="M6 18a4 4 0 0 1-2-7.464"/><path d="M6.003 5.125a4 4 0 0 0-2.526 5.77"/>',
  "sliders": '<path d="M10 5H3"/><path d="M12 19H3"/><path d="M14 3v4"/><path d="M16 17v4"/><path d="M21 12h-9"/><path d="M21 19h-5"/><path d="M21 5h-7"/><path d="M8 10v4"/><path d="M8 12H3"/>',
  "file-text": '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/><path d="M14 2v5a1 1 0 0 0 1 1h5"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
  "git-branch": '<path d="M15 6a9 9 0 0 0-9 9V3"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/>',
  "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
  "terminal": '<path d="m4 17 6-6-6-6"/><path d="M12 19h8"/>',
  "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
  "home": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  "folder": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
  "api": '<path d="M3 12h4l2.5-7 5 14 2.5-7h4"/>',
  "box": '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z"/><path d="M12 22V12"/><polyline points="3.29 7 12 12 20.71 7"/><path d="m7.5 4.27 9 5.15"/>',
  "table": '<path d="M12 3v18"/><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/>',
  "ruler": '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/><path d="m17.5 15.5 2-2"/>',
  "line-chart": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/>',
};
const icone = (n, c, t = 18) => `<svg aria-hidden="true" width="${t}" height="${t}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" style="flex:none;color:${c || "currentColor"}">${ICONES[n] || ""}</svg>`;
const MOD_INFO = {
  "Fondements Python pour la data": ["file-code", "var(--g0)", "Les bases du langage, puis pandas pour lire, nettoyer et résumer un tableau de livraisons."],
  "Machine learning": ["chart-scatter", "var(--g1)", "Prédire, classer, expliquer un modèle : on part des données de livraison, et chaque ligne de code montre ce qu'elle change."],
  "Réseaux de neurones": ["network", "var(--g3)", "Un neurone calculé à la main, puis des couches, l'entraînement, et Keras pour aller plus vite."],
  "Outils": ["wrench", "var(--g1)", "Git, Docker et FastAPI : les outils de tous les métiers de la data. Git peut se faire dès le début ; Docker et l'API servent le modèle de machine learning."],
  "Ingénierie de données": ["database", "var(--g2)", "SQL, modéliser un entrepôt, contrôler la qualité, choisir un format, écrire et orchestrer un pipeline ETL, puis PySpark pour les gros volumes."],
  "Ingénierie d'IA": ["brain", "var(--g3)", "Tokens, attention, prompts, RAG, agents, évaluation et production : construire des assistants avec un LLM, et prouver qu'ils marchent."],
};
/* Les outils du module « Outils » : chacun a sa page, et se débloque indépendamment des autres */
const GROUPE_INFO = {
  "Terminal": ["terminal", "Piloter l'ordinateur au clavier : se déplacer dans les dossiers, ranger ses fichiers, fouiller un CSV en une ligne, écrire de petits scripts. La base de Git, de Docker et des serveurs."],
  "Git": ["git-branch", "Enregistrer les versions du projet, revenir en arrière, essayer une idée dans une branche, travailler à plusieurs avec GitHub."],
  "Docker": ["box", "Emballer le programme et tout ce dont il a besoin, pour qu'il tourne pareil sur n'importe quel ordinateur ou serveur."],
  "pytest": ["check-circle", "Écrire des tests qui vérifient le code à chaque changement : ceux que GitHub Actions lancera tout seul après chaque push."],
  "FastAPI": ["api", "Écrire une API qui reçoit des questions et renvoie des réponses : la façon de servir le modèle aux autres programmes."],
};
/* Dans la page d'un outil, « Docker : écrire un Dockerfile » devient « Écrire un Dockerfile » */
const sansOutil = (titre, g) => { if (!g || !titre) return titre; const r = titre.replace(new RegExp(`^${g}\\s*:\\s*`), ""); return r.charAt(0).toUpperCase() + r.slice(1); };
const infoModule = (m, i) => MOD_INFO[m] || ["book-open", MOD_COLORS[i % 4], ""];
const etatLecon = (l) => l.a_revoir ? ["revoir", "À revoir"] : l.statut === "faite" ? ["faite", "Terminée"] : l.statut === "ouverte" ? (l.etapes.length ? ["encours", "En cours"] : ["afaire", "À faire"]) : l.statut === "verrouillee" ? ["verrou", "Verrouillée"] : ["avenir", "À venir"];
let observateurToc = null;
function renderParcoursListe(p) {
  const q = ($("recherche").value || "").trim().toLowerCase();
  const mods = [...new Set(p.map((l) => l.module))];
  if (!mods.includes(filtreModule)) {
    const reprise = p.find((l) => l.id === derniereLecon) || aFaire(p) || p.find((l) => l.statut === "ouverte") || p[0];
    filtreModule = reprise.module;
    filtreGroupe = reprise.groupe || null;
  }
  const groupes = [...new Set(p.filter((l) => l.module === filtreModule && l.groupe).map((l) => l.groupe))];
  if (groupes.length && !groupes.includes(filtreGroupe)) {
    const r = p.find((l) => l.id === derniereLecon && l.module === filtreModule) || p.find((l) => l.module === filtreModule && (l.a_revoir || l.a_son_tour)) || p.find((l) => l.module === filtreModule);
    filtreGroupe = r.groupe;
  }
  if (!groupes.length) filtreGroupe = null;
  /* à gauche : les modules, avec leur icône */
  $("modules-grid").innerHTML = mods.map((m, i) => {
    const ls = p.filter((l) => l.module === m), f = ls.filter((l) => l.faite).length, [ic, c] = infoModule(m, i);
    const ici = filtreModule === m && !q;
    const gs = [...new Set(ls.filter((l) => l.groupe).map((l) => l.groupe))];
    const sous = gs.length && ici ? `<div class="docs-groupes" role="group" aria-label="Les outils">${gs.map((g) => {
      const lg = ls.filter((l) => l.groupe === g), fg = lg.filter((l) => l.faite).length, [icg] = GROUPE_INFO[g] || ["book-open"];
      return `<button type="button" class="docs-groupe" data-g="${esc(g)}"${filtreGroupe === g ? ' aria-current="true"' : ""}>${icone(icg, "", 16)}<span class="nm">${esc(g)}</span><span class="n">${fg}/${lg.length}</span><span class="barre"><i style="width:${Math.round(fg / lg.length * 100)}%"></i></span></button>`;
    }).join("")}</div>` : "";
    return `<button type="button" class="docs-mod${gs.length ? " a-groupes" : ""}" data-m="${esc(m)}"${ici ? ' aria-current="true"' : ""}${gs.length ? ` aria-expanded="${ici}"` : ""}>${icone(ic, c)}<span class="nm">${esc(m)}</span><span class="n">${f}/${ls.length}</span></button>${sous}`;
  }).join("");
  if (typeof centrerActif === "function") centrerActif($("modules-grid"));
  $("modules-grid").querySelectorAll("button.docs-mod").forEach((b) => {
    b.onclick = () => { if (filtreModule !== b.dataset.m) filtreGroupe = null; filtreModule = b.dataset.m; $("recherche").value = ""; filtreStatut = "all"; renderParcoursListe(p); scrollTo(0, 0); };
  });
  $("modules-grid").querySelectorAll("button.docs-groupe").forEach((b) => {
    b.onclick = () => { filtreGroupe = b.dataset.g; $("recherche").value = ""; filtreStatut = "all"; renderParcoursListe(p); scrollTo(0, 0); };
  });
  const faits = p.filter((l) => l.faite).length, rev = p.filter((l) => l.a_revoir).length, exo = p.reduce((a, l) => a + (l.exercices_faits || 0), 0);
  $("docs-stats").innerHTML = `<span>${faits} leçon${faits > 1 ? "s" : ""} sur ${p.length} maîtrisée${faits > 1 ? "s" : ""}</span>${rev ? `<span class="warn">${rev} à revoir aujourd'hui</span>` : '<span>Rien à revoir aujourd\'hui</span>'}<span>${exo} exercice${exo > 1 ? "s" : ""} réussi${exo > 1 ? "s" : ""}</span>`;

  /* à droite : les filtres */
  const filtres = [["all", "Toutes"], ["revoir", `À revoir (${p.filter((l) => l.a_revoir && (q || l.module === filtreModule)).length})`], ["ouverte", "En cours"], ["faite", "Terminées"]];
  $("filtres").innerHTML = filtres.map(([id, lbl]) => `<button type="button" role="tab" data-f="${id}" aria-selected="${filtreStatut === id}">${lbl}</button>`).join("");
  $("filtres").querySelectorAll("button").forEach((b) => { b.onclick = () => { filtreStatut = b.dataset.f; renderParcoursListe(p); }; });

  /* au centre : la page du module */
  const iM = mods.indexOf(filtreModule), lsM = p.filter((l) => l.module === filtreModule && (!filtreGroupe || l.groupe === filtreGroupe)), [, cM, leadM] = infoModule(filtreModule, iM);
  const [icG, leadG] = filtreGroupe ? GROUPE_INFO[filtreGroupe] || ["book-open", ""] : [];
  const lead = filtreGroupe ? leadG : leadM;
  const etsM = [...new Set(lsM.map((l) => l.etape))];
  const rep = lsM.find((l) => l.a_revoir) || lsM.find((l) => l.a_son_tour) || lsM.find((l) => l.statut === "ouverte" && !l.faite);
  $("mod-tete").innerHTML = q
    ? `<div class="crumb">Recherche dans tous les modules</div><h1>« ${esc($("recherche").value.trim())} »</h1>`
    : `<div class="crumb">Parcours <span>/</span> ${filtreGroupe ? `${esc(filtreModule)} <span>/</span> ${esc(filtreGroupe)}` : `Module ${iM + 1} sur ${mods.length}`}</div><h1${filtreGroupe ? ' class="h1-outil"' : ""}>${filtreGroupe ? icone(icG, cM, 34) : ""}${esc(filtreGroupe || filtreModule)}</h1>
       ${lead ? `<p class="lead">${esc(lead)}</p>` : ""}
       <p class="meta">${lsM.length} leçons · ${etsM.filter(Boolean).length} étape${etsM.filter(Boolean).length > 1 ? "s" : ""} · ${filtreGroupe ? "se fait indépendamment des autres outils" : lsM[0] && lsM[0].conseil ? "conseillé après " + esc(lsM[0].conseil) : "point de départ idéal"}</p>
       ${rep ? `<div class="reprendre"><div><div class="k ${rep.a_revoir ? "warn" : ""}">${rep.a_revoir ? "À revoir aujourd'hui" : rep.etapes.length ? "En cours" : "Prochaine leçon"}</div><div class="reprendre-t">${tit(rep.titre)}</div><div class="soft petit">${esc(rep.sujet)}${rep.etape ? ` · étape ${rep.etape_groupe || rep.etape}` : ""}</div></div><button type="button" class="go" data-l="${rep.id}">${rep.a_revoir ? "Réviser maintenant" : rep.etapes.length ? "Continuer" : "Commencer"}</button></div>` : ""}`;

  const filtrer = (l) => {
    if (!q && l.module !== filtreModule) return false;
    if (!q && filtreGroupe && l.groupe !== filtreGroupe) return false;
    if (filtreStatut === "revoir" && !l.a_revoir) return false;
    if (filtreStatut === "ouverte" && !(l.statut === "ouverte" && l.etapes.length)) return false;
    if (filtreStatut === "faite" && l.statut !== "faite") return false;
    if (q && !(l.titre + " " + l.sujet + " " + l.module + " " + (l.etape_titre || "")).toLowerCase().includes(q)) return false;
    return true;
  };
  const ligne = (l, k) => {
    const [cls, txt] = etatLecon(l), info = (l.exercices ? ` · ${l.exercices_faits}/${l.exercices} exercices` : "") + (l.prochaine && !l.a_revoir && l.faite ? ` · à revoir ${jour(l.prochaine)}` : "");
    const appro = l.approfondissement ? ' <span class="badge badge-appro" title="Facultative : la suite du parcours ne l\'attend pas">Approfondissement</span>' : "";
    return `<li><button type="button" class="lecon-ligne ${cls}" data-l="${l.id}" data-id="${l.id}"${l.statut === "avenir" ? " disabled" : ""}><span class="num">${String(k + 1).padStart(2, "0")}</span><span class="tt"><b>${tit(l.titre)}</b>${appro}${l.pastille ? ` <span class="badge badge-conseil">${esc(l.pastille)}</span>` : ""}<span>${esc(l.sujet)}${info}</span></span><span class="st">${txt}</span></button></li>`;
  };
  const sections = [];
  mods.forEach((m) => {
    const ls = p.filter((l) => l.module === m && filtrer(l));
    [...new Set(ls.map((l) => l.etape))].forEach((e) => {
      const x = ls.filter((l) => l.etape === e), tous = p.filter((l) => l.module === m && l.etape === e);
      sections.push({ id: `etape-${mods.indexOf(m)}-${e}`, m, e: q ? e : x[0].etape_groupe || e, titre: sansOutil(x[0].etape_titre, q ? null : x[0].groupe), but: x[0].but, x, fait: tous.filter((l) => l.faite).length, total: tous.length });
    });
  });
  const vide = q ? `Aucune leçon ne parle de « ${esc(q)} ».` : `Aucune leçon ${{ revoir: "à revoir", ouverte: "en cours", faite: "terminée" }[filtreStatut] || ""} dans ce module pour l'instant.`;
  $("list").innerHTML = sections.map((s) => `<section class="etape" id="${s.id}"><div class="etape-tete"><h2>${q ? esc(s.m) + " · " : ""}${s.e ? `${s.e}. ` : ""}${esc(s.titre || "")}</h2><span class="soft petit">${s.fait} sur ${s.total}</span></div>${s.but ? `<p class="soft">${esc(s.but)}</p>` : ""}<ol class="lecons">${s.x.map(ligne).join("")}</ol></section>`).join("") || `<p class="soft vide">${vide}</p>`;
  document.querySelectorAll("#v-parcours [data-l]").forEach((b) => { b.onclick = () => { const l = p.find((x) => x.id === +b.dataset.l); if (l) lancerLecon(l); }; });

  /* le sommaire : les étapes du module, l'étape à l'écran soulignée */
  $("toc").innerHTML = q ? "" : sections.map((s) => `<li><a href="#parcours" data-toc="${s.id}"><span>${s.e ? s.e + ". " : ""}${esc(s.titre || "")}</span><span class="n">${s.fait}/${s.total}</span></a></li>`).join("");
  $("toc").querySelectorAll("a").forEach((a) => {
    a.onclick = (ev) => { ev.preventDefault(); const d = $(a.dataset.toc); if (d) d.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth", block: "start" }); };
  });
  if (observateurToc) observateurToc.disconnect();
  const marquer = (id) => $("toc").querySelectorAll("a").forEach((a) => a.classList.toggle("ici", a.dataset.toc === id));
  if (sections.length) marquer(sections[0].id);
  observateurToc = new IntersectionObserver((es) => { const v = es.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0]; if (v) marquer(v.target.id); }, { rootMargin: "-80px 0px -60% 0px" });
  $("list").querySelectorAll("section.etape").forEach((s) => observateurToc.observe(s));
}

/* Au retour d'une leçon : on redescend jusqu'à elle, et on la montre un instant */
function revenirALaLecon() {
  if (!retourParcours) return;
  retourParcours = false;
  const li = $("list").querySelector(`[data-id="${derniereLecon}"]`);
  if (!li) return;
  li.scrollIntoView({ block: "center" });
  li.classList.add("vient-de");
  setTimeout(() => li.classList.remove("vient-de"), 1600);
}
async function ouvrirParcours() {
  const p = await api("parcours");
  parcoursCache = p;
  majBadgeRevoir(p);
  renderParcoursListe(p);
  revenirALaLecon();
}

/* ---------- Bac à sable (Mon code) : même cockpit zéro scroll ! ---------- */
const SNIPS = {
  for: 'villes = ["Reims", "Lille", "Reims"]\nn = 0\nfor ville in villes:\n    if ville == "Reims":\n        n = n + 1\nprint(n)',
  neurone: 'from math import exp\n\ndistance = 0.8\ntrafic = 0.6\nvrai = 1\nw1 = 0.5\nw2 = -0.4\nb = 0.0\ntaux = 1.0\nfor tour in range(5):\n    somme = w1 * distance + w2 * trafic + b\n    sortie = 1 / (1 + exp(-somme))\n    erreur = sortie - vrai\n    w1 = w1 - taux * erreur * distance\n    w2 = w2 - taux * erreur * trafic\n    b = b - taux * erreur\nprint(sortie)',
  pandas: 'import pandas as pd\ndf = pd.read_csv("donnees/retards.csv")\nprint(df.head())',
  sql: 'SELECT c.ville, ROUND(AVG(l.retard), 1) AS retard_moyen\nFROM livraisons l\nJOIN clients c ON l.client_id = c.id\nGROUP BY c.ville\nORDER BY retard_moyen DESC;',
};
const libreEditor = editeurCockpit($("libre-mount"), {
  id: "libre", code: SNIPS.for, cle: "ap-libre", btnLabel: "Exécuter", debut: "fin", direct: true, curseursAuto: true,
  objectif: "Écrire ou coller le code : chaque ligne est tracée, expliquée et dessinée.",
  run: (code) => api("executer", { code }),
});
$("libre-clear").onclick = () => { libreEditor.ta.value = ""; libreEditor.ta.dispatchEvent(new Event("input")); libreEditor.ta.focus(); };
document.querySelectorAll("[data-snip]").forEach((b) => {
  b.onclick = () => {
    $("libre-mode").textContent = b.dataset.snip === "sql" ? "SQL DuckDB · clients, chauffeurs, livraisons" : "Python · SQL auto-détecté · données/";
    libreEditor.charger(SNIPS[b.dataset.snip]);
  };
});

/* ---------- Lexique : chaque notion expliquée, là où on la rencontre ---------- */
let LEX = [], lexMotifs = [], lexCode = {}, lexTheme = "tous";
/* les textes où l'on souligne les notions ; jamais le code, les boutons ni les champs */
const LEX_ZONES = "#reperes, .objectif-txt, .note-curseur, .mission-body, .exp-slot, #deviner h2, #deviner p, #completer p.soft, .verdict-box";
const LEX_SAUF = "code, pre, button, input, textarea, svg, dt, .lex, .badge, .code-static, .mono, kbd";
const echapperRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

async function chargerLexique() {
  try { LEX = await api("lexique"); } catch (e) { return; }
  lexMotifs = []; lexCode = {};
  LEX.forEach((f) => {
    f.variantes.forEach((v) => lexMotifs.push({ f, n: v.length,
      re: new RegExp(`(?<![\\p{L}\\p{N}_])${echapperRe(v)}(?![\\p{L}\\p{N}_])`, (f.sensible || []).includes(v) ? "u" : "iu") }));
    (f.code || []).forEach((c) => { (lexCode[c] = lexCode[c] || []).push(f); });
  });
  lexMotifs.sort((a, b) => b.n - a.n);
  lexObs.disconnect();
  document.querySelectorAll(LEX_ZONES).forEach(marquerLexique);
  lexObs.observe(document.body, { childList: true, subtree: true, characterData: true });
  if (location.hash === "#lexique") rendreLexique();
  if (parcoursCache && parcoursCache.length && typeof preparerIndex === "function") {
    preparerIndex(parcoursCache);
    const n = document.querySelector("#acc-chiffres b:nth-of-type(1)");
    if ($("acc-chiffres").innerHTML) $("acc-chiffres").innerHTML = $("acc-chiffres").innerHTML.replace(/<b>—<\/b>/, `<b>${LEX.length}</b>`);
  }
}

/* une notion marquée « seulement » (par exemple Docker) n'est soulignée que dans les leçons de ce langage :
   « image » ou « volume » ont un autre sens ailleurs */
const lexIci = (f) => !f.seulement || (L && L.langage === f.seulement && location.hash !== "#lexique");
/* souligne la première apparition de chaque notion dans une zone de texte */
function marquerLexique(zone) {
  if (!lexMotifs.length || !zone || !zone.isConnected) return;
  const vus = new Set([...zone.querySelectorAll(".lex")].map((s) => s.dataset.lex));
  vus.max = zone.matches("#reperes") ? 10 : 4;   // pas plus de quelques mots soulignés par texte : il doit rester lisible
  const marcheur = document.createTreeWalker(zone, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => (!n.nodeValue.trim() || n.parentElement.closest(LEX_SAUF) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
  const textes = [];
  while (marcheur.nextNode()) textes.push(marcheur.currentNode);
  textes.forEach((t) => decouperLexique(t, vus));
}
function decouperLexique(t, vus) {
  if (vus.size >= vus.max) return;
  let mieux = null;
  for (const m of lexMotifs) {
    /* une notion propre au langage déjà soulignée reste candidate : elle cache la fiche générale du même mot (merge) */
    if (!lexIci(m.f) || (vus.has(m.f.id) && !m.f.seulement)) continue;
    const x = m.re.exec(t.nodeValue);
    if (x && (!mieux || x.index < mieux.i || (x.index === mieux.i && x[0].length > mieux.n)
              || (x.index === mieux.i && x[0].length === mieux.n && m.f.seulement && !mieux.f.seulement))) mieux = { i: x.index, n: x[0].length, f: m.f };
  }
  if (!mieux) return;
  if (vus.has(mieux.f.id)) {                    // déjà soulignée dans ce texte : on passe ce mot
    decouperLexique(t.splitText(mieux.i + mieux.n), vus);
    return;
  }
  vus.add(mieux.f.id);
  const mot = t.splitText(mieux.i), reste = mot.splitText(mieux.n);
  const s = document.createElement("span");
  s.className = "lex"; s.dataset.lex = mieux.f.id; s.tabIndex = 0; s.textContent = mot.nodeValue;
  s.setAttribute("role", "button"); s.setAttribute("aria-label", `${mot.nodeValue} : voir la définition`);
  mot.replaceWith(s);
  decouperLexique(reste, vus);
}
const lexObs = new MutationObserver((muts) => {
  if (lexSurvole && !lexSurvole.isConnected) cacherBulle();   // le mot survolé a disparu avec son texte
  if (!lexMotifs.length) return;
  const zones = new Set();
  for (const m of muts) {
    const el = m.target.nodeType === 1 ? m.target : m.target.parentElement;
    if (!el || el.closest("#lex-bulle, #lex-modal, #lex-puce")) continue;
    const z = el.closest(LEX_ZONES);
    if (z) zones.add(z);
    m.addedNodes.forEach((n) => {
      if (n.nodeType !== 1) return;
      if (n.matches(LEX_ZONES)) zones.add(n);
      n.querySelectorAll(LEX_ZONES).forEach((x) => zones.add(x));
    });
  }
  if (!zones.size) return;
  lexObs.disconnect();
  zones.forEach(marquerLexique);
  lexObs.observe(document.body, { childList: true, subtree: true, characterData: true });
});

/* la bulle au survol */
let lexSurvole = null;
function montrerBulle(s) {
  lexSurvole = s;
  const f = LEX.find((x) => x.id === s.dataset.lex), b = $("lex-bulle");
  if (!f) return;
  b.innerHTML = `<b>${esc(f.terme)}</b><span>${esc(f.definition)}</span><em>Clique pour la fiche complète</em>`;
  b.hidden = false;
  const r = s.getBoundingClientRect(), h = b.offsetHeight, w = b.offsetWidth;
  b.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left)) + "px";
  b.style.top = (r.bottom + h + 10 > innerHeight ? r.top - h - 6 : r.bottom + 6) + "px";
}
function cacherBulle() { $("lex-bulle").hidden = true; lexSurvole = null; }
document.addEventListener("mouseover", (e) => { const s = e.target.closest?.(".lex"); if (s) montrerBulle(s); });
document.addEventListener("mouseout", (e) => { if (e.target.closest?.(".lex")) cacherBulle(); });
document.addEventListener("focusin", (e) => { if (e.target.classList?.contains("lex")) montrerBulle(e.target); });
document.addEventListener("focusout", (e) => { if (e.target.classList?.contains("lex")) cacherBulle(); });

/* la fiche complète */
function ouvrirFiche(id) {
  const f = LEX.find((x) => x.id === id);
  if (!f) return;
  cacherBulle(); cacherPuce();
  const nom = (i) => { const g = LEX.find((x) => x.id === i); return g ? g.terme : i; };
  const m = $("lex-modal");
  m.innerHTML = `<div class="card modal-box lex-fiche stack" role="dialog" aria-modal="true" aria-labelledby="lex-titre">
    <div class="lex-fiche-tete"><div><span class="badge">${esc(f.theme)}</span><h2 id="lex-titre">${esc(f.terme)}</h2></div><button type="button" class="icon-btn lex-fermer" aria-label="Fermer">✕</button></div>
    <section><h3>Définition</h3><p>${esc(f.definition)}</p></section>
    <section><h3>À quoi ça sert concrètement</h3><p>${esc(f.utilite)}</p></section>
    <section><h3>Exemple chiffré</h3><pre class="lex-exemple">${esc(f.exemple)}</pre></section>
    ${(f.confondre || []).length ? `<section><h3>À ne pas confondre</h3><ul class="lex-confondre">${f.confondre.map(([i, t]) => `<li><button type="button" class="lex-lien" data-voir="${esc(i)}">${esc(nom(i))}</button> ${esc(t)}</li>`).join("")}</ul></section>` : ""}
    ${(f.lecons || []).length ? `<section><h3>Où la voir dans l'appli</h3><div class="lex-lecons">${f.lecons.map((l) => `<button type="button" class="btn-soft btn-xs" data-lecon="${l.id}">${l.id} · ${esc(l.titre)}</button>`).join("")}</div></section>` : ""}
  </div>`;
  m.hidden = false;
  m.querySelector(".lex-fermer").onclick = fermerFiche;
  m.querySelectorAll("[data-voir]").forEach((b) => { b.onclick = () => ouvrirFiche(b.dataset.voir); });
  m.querySelectorAll("[data-lecon]").forEach((b) => {
    b.onclick = async () => {
      const p = parcoursCache.length ? parcoursCache : await api("parcours");
      const l = p.find((x) => x.id === +b.dataset.lecon);
      if (l) { fermerFiche(); lancerLecon(l); }
    };
  });
  m.querySelector(".lex-fermer").focus();
}
function fermerFiche() { $("lex-modal").hidden = true; }
document.addEventListener("click", (e) => { const s = e.target.closest?.(".lex"); if (s) { e.preventDefault(); ouvrirFiche(s.dataset.lex); } });
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { fermerFiche(); cacherPuce(); cacherBulle(); }
  if ((e.key === "Enter" || e.key === " ") && e.target.classList?.contains("lex")) { e.preventDefault(); ouvrirFiche(e.target.dataset.lex); }
});
$("lex-modal").addEventListener("click", (e) => { if (e.target === $("lex-modal")) fermerFiche(); });

/* dans le code : un clic sur un mot connu (Dropout, fit, StandardScaler…) propose sa fiche */
function motAutour(texte, i) {
  let a = i, b = i;
  while (a > 0 && /\w/.test(texte[a - 1])) a--;
  while (b < texte.length && /\w/.test(texte[b])) b++;
  return texte.slice(a, b);
}
function montrerPuce(f, x, y) {
  const p = $("lex-puce");
  p.innerHTML = `<button type="button">📖 ${esc(f.terme)} : la fiche</button>`;
  p.hidden = false;
  p.style.left = Math.min(innerWidth - p.offsetWidth - 8, x + 8) + "px";
  p.style.top = Math.min(innerHeight - 40, y + 14) + "px";
  p.firstChild.onclick = () => ouvrirFiche(f.id);
}
function cacherPuce() { $("lex-puce").hidden = true; }
document.addEventListener("click", (e) => {
  if (e.target.closest?.("#lex-puce")) return;
  cacherPuce();
  let mot = "";
  if (e.target.tagName === "TEXTAREA" && e.target.selectionStart === e.target.selectionEnd) mot = motAutour(e.target.value, e.target.selectionStart);
  else if (e.target.closest?.(".code-static") && e.target.tagName !== "INPUT") {
    const r = document.caretRangeFromPoint ? document.caretRangeFromPoint(e.clientX, e.clientY) : null;
    const pos = !r && document.caretPositionFromPoint ? document.caretPositionFromPoint(e.clientX, e.clientY) : null;
    const n = r ? r.startContainer : pos && pos.offsetNode, o = r ? r.startOffset : pos && pos.offset;
    if (n && n.nodeType === 3) mot = motAutour(n.nodeValue, o);
  }
  /* un même mot peut avoir une fiche propre au langage de la leçon (merge dans Git) et une fiche générale (merge de pandas) */
  const choix = (mot && lexCode[mot] || []).filter(lexIci);
  const f = choix.find((x) => x.seulement) || choix[0] || null;
  if (f) montrerPuce(f, e.clientX, e.clientY);
});
document.addEventListener("input", cacherPuce);

/* la page Lexique */
function rendreLexique() {
  const ORDRE = ["Python", "pandas", "Statistiques", "Machine learning", "Réseaux de neurones", "SQL et Spark", "Docker", "Git"];   // l'ordre du parcours
  const rang = (t) => (ORDRE.includes(t) ? ORDRE.indexOf(t) : 99);
  const themes = [...new Set(LEX.map((f) => f.theme))].sort((a, b) => rang(a) - rang(b) || a.localeCompare(b, "fr"));
  if (lexTheme !== "tous" && !themes.includes(lexTheme)) lexTheme = "tous";
  $("lex-themes").innerHTML = [["tous", "Toutes"], ...themes.map((t) => [t, t])].map(([id, lbl]) => `<button type="button" role="tab" data-t="${esc(id)}" aria-selected="${lexTheme === id}">${esc(lbl)}</button>`).join("");
  $("lex-themes").querySelectorAll("button").forEach((b) => { b.onclick = () => { lexTheme = b.dataset.t; rendreLexique(); }; });
  const q = $("lex-recherche").value.trim().toLowerCase();
  const liste = LEX.filter((f) => (lexTheme === "tous" || f.theme === lexTheme)
    && (!q || [f.terme, f.definition, ...f.variantes, ...(f.code || [])].some((t) => t.toLowerCase().includes(q))))
    .sort((a, b) => a.terme.localeCompare(b.terme, "fr"));
  $("lex-compte").textContent = `${liste.length} notion${liste.length > 1 ? "s" : ""}`;
  $("lex-liste").innerHTML = liste.length ? liste.map((f) => `<button type="button" class="lex-carte" data-voir="${esc(f.id)}"><span class="badge">${esc(f.theme)}</span><b>${esc(f.terme)}</b><span class="soft">${esc(f.definition)}</span></button>`).join("")
    : `<p class="soft">Aucune notion ne correspond. Essayer un autre mot.</p>`;
  $("lex-liste").querySelectorAll("[data-voir]").forEach((b) => { b.onclick = () => ouvrirFiche(b.dataset.voir); });
}
$("lex-recherche").addEventListener("input", rendreLexique);
addEventListener("hashchange", () => { cacherBulle(); cacherPuce(); fermerFiche(); });
addEventListener("scroll", () => { cacherBulle(); cacherPuce(); }, true);
chargerLexique();


/* ---------- Accueil : présentation, recherche (⌘K) et reprise ---------- */
const sansAccents = (s) => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
let accIndex = [], accSel = -1, accRes = [];
async function ouvrirAccueil() {
  const p = await api("parcours");
  parcoursCache = p;
  majBadgeRevoir(p);
  const mods = [...new Set(p.map((l) => l.module))];
  $("acc-nav").innerHTML = mods.map((m, i) => {
    const ls = p.filter((l) => l.module === m), f = ls.filter((l) => l.faite).length, [ic, c] = infoModule(m, i);
    return `<button type="button" class="docs-mod" data-m="${esc(m)}">${icone(ic, c)}<span class="nm">${esc(m)}</span><span class="n">${f}/${ls.length}</span></button>`;
  }).join("");
  $("acc-nav").querySelectorAll("[data-m]").forEach((b) => { b.onclick = () => { filtreModule = b.dataset.m; filtreGroupe = null; filtreStatut = "all"; $("recherche").value = ""; aller("parcours"); }; });
  const faits = p.filter((l) => l.faite).length, rev = p.filter((l) => l.a_revoir).length, exo = p.reduce((a, l) => a + (l.exercices_faits || 0), 0);
  $("acc-stats").innerHTML = `<span>${faits} leçon${faits > 1 ? "s" : ""} sur ${p.length} maîtrisée${faits > 1 ? "s" : ""}</span>${rev ? `<span class="warn">${rev} à revoir aujourd'hui</span>` : "<span>Rien à revoir aujourd'hui</span>"}<span>${exo} exercice${exo > 1 ? "s" : ""} réussi${exo > 1 ? "s" : ""}</span>`;
  $("acc-chiffres").innerHTML = `<span><b>${p.length}</b> leçons</span><span><b>${LEX.length || "—"}</b> notions au lexique</span><span><b>${mods.length}</b> modules</span><span>Mac, Windows, Linux</span>`;
  /* reprendre : d'abord les révisions, puis la dernière leçon ouverte, puis la suite */
  const rep = p.find((l) => l.a_revoir) || p.find((l) => l.id === derniereLecon && !l.faite && l.statut === "ouverte") || aFaire(p) || p.find((l) => l.statut === "ouverte" && !l.faite);
  const suite = p.find((l) => l.a_son_tour && l !== rep && !l.a_revoir);
  const ou = (l) => [l.module, l.groupe, sansOutil(l.etape_titre, l.groupe)].filter(Boolean).join(" · ");
  $("acc-reprendre").innerHTML = rep ? `<div class="reprendre acc-rep"><div><div class="k ${rep.a_revoir ? "warn" : ""}">${rep.a_revoir ? `Reprendre · ${rev} leçon${rev > 1 ? "s" : ""} à réviser aujourd'hui` : rep.etapes.length ? "Reprendre · en cours" : "Prochaine leçon"}</div><div class="reprendre-t">${tit(rep.titre)}</div><div class="soft petit">${esc(ou(rep))}</div></div>
      <div class="acc-rep-actions">${suite ? `<button type="button" class="lien" data-l="${suite.id}">Continuer : ${esc(suite.groupe || suite.module)}</button>` : ""}<button type="button" class="go" data-l="${rep.id}">${rep.a_revoir ? "Réviser maintenant" : rep.etapes.length ? "Continuer" : "Commencer"}</button></div></div>` : "";
  $("acc-reprendre").querySelectorAll("[data-l]").forEach((b) => { b.onclick = () => { const l = p.find((x) => x.id === +b.dataset.l); if (l) lancerLecon(l); }; });
  await preparerIndex(p);
}
async function preparerIndex(p) {
  if (typeof COURS !== "undefined" && !COURS) { try { COURS = await (await fetch("/static/contenus/cours.json")).json(); } catch (e) { /* sans cours */ } }
  if (typeof AIDE !== "undefined" && !AIDE) { try { AIDE = await (await fetch("/static/contenus/aide.json")).json(); } catch (e) { /* sans aide-mémoire */ } }
  accIndex = [];
  p.forEach((l) => accIndex.push({ type: "Leçons", titre: l.titre, ou: [l.module, l.groupe, sansOutil(l.etape_titre, l.groupe)].filter(Boolean).join(" · ") + (l.statut === "verrouillee" || l.statut === "avenir" ? " · verrouillée" : ""),
    mots: [l.titre, l.sujet, l.etape_titre, l.groupe].join(" "), ouvrir: () => {
      if (l.statut === "verrouillee" || l.statut === "avenir") { filtreModule = l.module; filtreGroupe = l.groupe || null; filtreStatut = "all"; $("recherche").value = ""; aller("parcours"); } else lancerLecon(l);
    } }));
  (LEX || []).forEach((f) => accIndex.push({ type: "Lexique", titre: f.terme, ou: f.definition, mots: [f.terme, ...(f.variantes || []), ...(f.code || [])].join(" "), ouvrir: () => ouvrirFiche(f.id) }));
  if (typeof COURS !== "undefined" && COURS) COURS.forEach((c) => accIndex.push({ type: "Cours", titre: c.titre, ou: c.groupe + (c.lead ? " · " + c.lead : ""), mots: [c.titre, c.groupe, c.lead].join(" "),
    ouvrir: () => { chapitreIci = c.id; memoire.ecrire("ap-cours", c.id); aller("cours"); } }));
  if (typeof AIDE !== "undefined" && AIDE) AIDE.forEach((f) => accIndex.push({ type: "Aide-mémoire", titre: f.titre, ou: f.groupe || "", mots: [f.titre, f.groupe, JSON.stringify(f.sections || f.blocs || "").slice(0, 4000)].join(" "),
    ouvrir: () => { ficheIci = f.id; memoire.ecrire("ap-aide", f.id); aller("aide"); } }));
  accIndex.forEach((x) => { x.t = sansAccents(x.titre); x.m = sansAccents(x.mots); });
}
function chercherAccueil() {
  const brut = $("acc-q").value, q = sansAccents(brut).trim(), boite = $("acc-res");
  if (!q) { boite.hidden = true; $("acc-q").setAttribute("aria-expanded", "false"); accRes = []; return; }
  const mots = q.split(/\s+/);
  const score = (x) => {
    if (!mots.every((w) => x.t.includes(w) || x.m.includes(w))) return 0;
    return (x.t === q ? 100 : 0) + (x.t.startsWith(q) ? 40 : 0) + (x.t.includes(q) ? 25 : 0) + mots.filter((w) => x.t.includes(w)).length * 5 + 1;
  };
  const ordre = ["Leçons", "Lexique", "Cours", "Aide-mémoire"];
  accRes = [];
  ordre.forEach((t) => {
    accIndex.filter((x) => x.type === t).map((x) => [score(x), x]).filter(([s]) => s).sort((a, b) => b[0] - a[0]).slice(0, t === "Leçons" ? 5 : 3).forEach(([, x]) => accRes.push(x));
  });
  accSel = accRes.length ? 0 : -1;
  rendreResultats(brut);
}
function rendreResultats(brut) {
  const boite = $("acc-res");
  if (!accRes.length) { boite.innerHTML = `<p class="acc-vide">Aucun résultat pour « ${esc(brut.trim())} ».</p>`; boite.hidden = false; $("acc-q").setAttribute("aria-expanded", "true"); return; }
  let h = "", t0 = "";
  accRes.forEach((x, i) => {
    if (x.type !== t0) { h += `<div class="acc-groupe" role="presentation">${esc(x.type)}</div>`; t0 = x.type; }
    h += `<button type="button" role="option" id="acc-r${i}" class="acc-item" data-i="${i}" aria-selected="${i === accSel}"><span class="acc-it">${esc(x.titre)}</span><span class="acc-ou">${esc(x.ou.length > 110 ? x.ou.slice(0, 108) + "…" : x.ou)}</span>${i === accSel ? '<span class="acc-entree" aria-hidden="true">Entrée ↵</span>' : ""}</button>`;
  });
  h += `<div class="acc-aide" aria-hidden="true"><span>↑ ↓ pour choisir</span><span>↵ pour ouvrir</span><span>Échap pour fermer</span></div>`;
  boite.innerHTML = h; boite.hidden = false;
  $("acc-q").setAttribute("aria-expanded", "true");
  if (accSel >= 0) $("acc-q").setAttribute("aria-activedescendant", "acc-r" + accSel); else $("acc-q").removeAttribute("aria-activedescendant");
  boite.querySelectorAll(".acc-item").forEach((b) => {
    b.onmousedown = (e) => e.preventDefault();
    b.onclick = () => ouvrirResultat(+b.dataset.i);
  });
}
function ouvrirResultat(i) {
  const x = accRes[i];
  if (!x) return;
  $("acc-res").hidden = true; $("acc-q").setAttribute("aria-expanded", "false");
  x.ouvrir();
}
$("acc-q").addEventListener("input", chercherAccueil);
$("acc-q").addEventListener("focus", () => { if ($("acc-q").value.trim()) chercherAccueil(); });
$("acc-q").addEventListener("blur", () => setTimeout(() => { $("acc-res").hidden = true; $("acc-q").setAttribute("aria-expanded", "false"); }, 120));
$("acc-q").addEventListener("keydown", (e) => {
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    if (!accRes.length) return;
    e.preventDefault();
    accSel = (accSel + (e.key === "ArrowDown" ? 1 : -1) + accRes.length) % accRes.length;
    rendreResultats($("acc-q").value);
    const el = $("acc-r" + accSel); if (el) el.scrollIntoView({ block: "nearest" });
  } else if (e.key === "Enter") { e.preventDefault(); if (accSel >= 0) ouvrirResultat(accSel); }
  else if (e.key === "Escape") { $("acc-q").value = ""; $("acc-res").hidden = true; $("acc-q").setAttribute("aria-expanded", "false"); }
});
if (!/Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent)) $("acc-kbd").textContent = "Ctrl K";
async function focusRecherche() {
  if (location.hash !== "#accueil") { location.hash = "accueil"; await new Promise((r) => setTimeout(r, 60)); }
  $("acc-q").focus(); $("acc-q").select();
}

/* ---------- Navigation & événements globaux ---------- */
const VUES = ["accueil", "parcours", "cours", "simulateurs", "aide", "lecon", "moncode", "lexique"];
function aller(v) { if (location.hash === "#" + v) montrerVue(); else location.hash = v; }
async function montrerVue() {
  if (actifLecteur) actifLecteur.stop();
  const h = location.hash.slice(1), v = VUES.includes(h) ? h : "accueil";
  VUES.forEach((x) => { $("v-" + x).hidden = x !== v; });
  document.querySelectorAll("#nav button[data-v], #btn-lexique").forEach((b) => (b.dataset.v === v ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current")));
  rendreOnglets();
  scrollTo(0, 0);
  if (v === "lexique") rendreLexique();
  if (v === "cours" && window.ouvrirCours) ouvrirCours();
  if (v === "simulateurs" && window.ouvrirSimulateurs) ouvrirSimulateurs();
  if (v === "aide" && window.ouvrirAide) ouvrirAide();
  try { if (v === "accueil") await ouvrirAccueil(); if (v === "parcours") await ouvrirParcours(); if (v === "lecon" && !L) await ouvrirLecon(); } catch (e) { if (e.message !== "api" && !(e instanceof TypeError)) throw e; }
}
document.querySelectorAll("#nav button[data-v], #btn-lexique").forEach((b) => { b.onclick = () => aller(b.dataset.v); });
$("crumb-back").onclick = () => aller("parcours");
addEventListener("hashchange", montrerVue);
$("recherche").addEventListener("input", () => parcoursCache.length && renderParcoursListe(parcoursCache));
$("btn-reperes").onclick = () => { const h = !$("reperes").hidden; $("reperes").hidden = h; $("btn-reperes").setAttribute("aria-expanded", String(!h)); };
$("btn-tables").onclick = () => { $("tables-panel").hidden = !$("tables-panel").hidden; };
$("btn-shortcuts").onclick = () => { $("modal-shortcuts").hidden = false; };
$("close-shortcuts").onclick = () => { $("modal-shortcuts").hidden = true; };
$("modal-shortcuts").onclick = (e) => { if (e.target === $("modal-shortcuts")) $("modal-shortcuts").hidden = true; };
addEventListener("keydown", (e) => {
  if ((e.metaKey || e.ctrlKey) && (e.key === "k" || e.key === "K")) { e.preventDefault(); focusRecherche(); return; }
  if (e.key === "Escape") { $("modal-shortcuts").hidden = true; $("reperes").hidden = true; $("tables-panel").hidden = true; return; }
  if (["TEXTAREA", "INPUT"].includes(e.target.tagName)) return;
  if (e.key === "?") $("modal-shortcuts").hidden = false;
  if (actifLecteur && (!actifLecteur.vivant || actifLecteur.vivant())) {
    if (e.key === "ArrowRight") actifLecteur.next();
    if (e.key === "ArrowLeft") actifLecteur.prev();
  }
});

montrerVue();
