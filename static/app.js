"use strict";
const $ = (i) => document.getElementById(i);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => "&#" + c.charCodeAt(0) + ";");
const tit = (s) => esc(s).replace(/ ([?:!])/g, "\u00a0$1");
const NOMS = ["Comprendre", "Deviner", "Compléter", "Réparer", "Écrire"];
let L = null, etapes = [], aRevoir = false, parcoursCache = [];
let filtreModule = "all", filtreStatut = "all";
let actifLecteur = null;      // { prev, next, stop } pour les raccourcis clavier

async function api(chemin, corps) {
  let r;
  try {
    r = await fetch("/api/" + chemin, corps ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps) } : {});
  } catch (e) {
    $("panne").textContent = "L'application est arrêtée. Relance « bash lancer.sh » dans le terminal de VS Code, puis réessaie.";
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
  return d;
}

/* ---------- Thème clair / sombre ---------- */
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

/* ---------- Gouttière numérotée pour éditeurs ---------- */
function syncGutter(textarea, gutter, errorLine = null) {
  if (!gutter) return;
  const n = Math.max(1, textarea.value.split("\n").length);
  gutter.innerHTML = Array.from({ length: n }, (_, i) => `<div class="${errorLine === i + 1 ? "bad" : ""}">${i + 1}</div>`).join("");
  gutter.scrollTop = textarea.scrollTop;
}

/* ---------- Le lecteur pas à pas, utilisé partout ---------- */
function lecteur(el, code, trace, opt = {}) {
  const lignes = code.split("\n"), S = trace.steps, D = opt.dessin;
  let k = 0, playTimer = 0;
  const stopAuto = () => {
    if (playTimer) { clearInterval(playTimer); playTimer = 0; }
    const b = el.querySelector(".play");
    if (b) b.textContent = "▶ Auto";
  };
  const erreur = trace.erreur;
  const htmlErreur = erreur ? `<div class="card err" role="status"><h3>${trace.sql ? "La base refuse la requête" : "Python s'est arrêté"}${erreur.ligne ? " à la ligne " + erreur.ligne : ""}</h3><p style="margin:10px 0"><b>En français :</b> ${esc(erreur.fr)}</p>${erreur.brut ? `<p class="soft petit">${trace.sql ? "Ce que la base écrit" : "Ce que Python écrit"} :</p><pre class="brut">${esc(erreur.brut)}</pre>` : erreur.msg ? `<code>${esc(erreur.type)}: ${esc(erreur.msg)}</code>` : ""}</div>` : "";
  const htmlCode = (l, fin = l) => lignes.map((c, i) => `<div class="${i + 1 >= l && i + 1 <= fin ? "on" : ""} ${erreur && erreur.ligne === i + 1 ? "bad" : ""}"><i>${i + 1}</i>${esc(c) || " "}</div>`).join("");
  const tetes = {};
  S.forEach((s) => { if (/^\s*(for|while)\b/.test(lignes[s.l - 1] || "")) tetes[s.l] = (tetes[s.l] || 0) + 1; });
  const tete = +(Object.keys(tetes).find((l) => tetes[l] > 2) || 0);
  if (!S.length) {
    actifLecteur = null;
    el.innerHTML = `<div class="stack">${htmlErreur || '<div class="card">Il n\'y a aucune ligne à exécuter.</div>'}${erreur ? `<div class="card code-card"><div class="code">${htmlCode(0)}</div></div>` : ""}</div>`;
    return;
  }
  const split = opt.compact ? "" : "two";
  el.innerHTML = `<div class="stack">${htmlErreur}<div class="${split || "stack"}">
    <div class="stack" style="align-content:start">
      <div class="card code-card">
        <div class="editor-head"><span class="editor-title"><span class="dot"></span>${trace.sql ? "Ta requête" : "Ton code"}</span><span class="soft count"></span></div>
        <div class="code"></div>
        <div class="transport">
          <input type="range" class="scrub" min="0" max="${S.length - 1}" value="0" aria-label="Position dans l'exécution">
          <div class="transport-row">
            <div class="row" style="gap:6px">
              <button class="reset" title="Recommencer">↺</button>
              <button class="prev">← Reculer</button>
              <button class="play">▶ Auto</button>
              <button class="next go">Suivant →</button>
            </div>
            ${tete ? '<button class="tour">Tour suivant ↷</button>' : ""}
          </div>
        </div>
      </div>
      <div class="card exp-card" aria-live="polite">
        <div class="exp-head"><h2 class="fr" style="font-size:18px"></h2><span class="badge badge-pri line-badge"></span></div>
        <dl class="parts"></dl>
        <p class="sans sans-box"></p>
      </div>
    </div>
    <div class="card stack" style="align-content:start">
      <div class="row" style="justify-content:space-between"><h3>${trace.sql ? "Ce que la base fait" : "Ce qu'il fait"}</h3><span class="soft petit">Modifié surligné</span></div>
      <div class="viz stack" style="gap:12px"></div>
    </div>
  </div>${trace.trop ? '<p class="card">Seules les 600 premières étapes sont affichées.</p>' : ""}</div>`;
  const q = (s) => el.querySelector(s);

  function variable(nom, v, neuf, s) {
    const b = s.boucles.find((x) => x[0] === nom), cl = neuf ? "var neuf" : "var";
    if (v.items) {
      const et = D && D.liste === nom ? D.etiquettes : null;
      return `<div class="${cl}"><div class="name">${esc(nom)} <span class="soft">${esc(v.t)}</span></div><div class="cells">${v.items.map((x, i) => `<div class="cell ${x[0] === "{" ? "grand " : ""}${b && b[1] === i ? "on" : ""}"><b>${esc(x)}</b>${et ? esc(et[i]) : i}</div>`).join("") || '<span class="soft">vide</span>'}</div></div>`;
    }
    if (v.rows) {
      const taille = `${v.n} lignes` + (v.t === "tableau" ? ` × ${v.m} colonne${v.m > 1 ? "s" : ""}` : "");
      if (!neuf || (s.tamis && s.tamis.t === "jointure" && s.tamis.res.nom === nom) || (s.tamis && s.tamis.t === "change" && s.tamis.nom === nom && trace.lignes[s.l] && v.n === s.tamis.n)) return `<div class="${cl}"><div class="name">${esc(nom)} <span class="soft">${v.t}, ${taille}</span></div></div>`;
      return `<div class="${cl}"><div class="name">${esc(nom)} <span class="soft">${v.t}, ${taille}</span></div><div class="tab"><table><thead><tr><th></th>${v.cols.map((c, i) => `<th>${esc(c)}${v.types ? `<small>${v.types[i]}</small>` : ""}</th>`).join("")}</tr></thead><tbody>${v.rows.map((r, i) => `<tr><th>${esc(v.idx[i])}</th>${r.map((x) => `<td${x === "NaN" ? ' class="trou"' : ""}>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${v.n > v.rows.length ? `<p class="soft petit">et ${v.n - v.rows.length} autre${v.n - v.rows.length > 1 ? "s lignes" : " ligne"}</p>` : ""}</div>`;
    }
    if (v.etat) return `<div class="${cl}"><div class="name">${esc(nom)} = <em>${esc(v.v)}</em></div><p class="soft petit">${esc(v.etat)}</p></div>`;
    if (v.paires) {
      return `<div class="${cl}"><div class="name">${esc(nom)} <span class="soft">dictionnaire</span></div><div class="cells">${v.paires.map((p) => `<div class="cell"><b>${esc(p[1])}</b>${esc(p[0])}</div>`).join("") || '<span class="soft">vide</span>'}</div></div>`;
    }
    let h = `<div class="${cl}"><div class="name">${esc(nom)} = <em>${esc(v.v)}</em> <span class="soft">${esc(v.t)}</span></div>`;
    const liste = D && s.vars[D.liste] && s.vars[D.liste].items.map(Number);
    if (liste && nom === D.total) {
      const tout = liste.reduce((a, x) => a + x, 0);
      let somme = 0, morceaux = "";
      const faits = Number(v.v), b2 = s.boucles[0];
      const n = b2 ? b2[1] + (s.l === D.ligneAjout ? 1 : 0) : faits ? liste.length : 0;
      liste.slice(0, n).forEach((x, i) => { somme += x; if (x) morceaux += `<span class="${s.l === D.ligneAjout && i === n - 1 ? "new" : ""}" style="width:${(x / tout) * 100}%">${x}</span>`; });
      if (somme === faits) h += `<div class="bar">${morceaux}</div>`;
    }
    if (liste && nom === D.moyenne) h += `<div class="bar">${liste.map(() => `<span class="new" style="width:${100 / liste.length}%">${esc(v.v)}</span>`).join("")}</div>`;
    return h + "</div>";
  }

  let film = 0;
  function dessiner() {
    const s = S[k], p = k ? S[k - 1] : null;
    cancelAnimationFrame(film);
    const x = (opt.explications || {})[s.cle || s.l] || (trace.sql ? s : trace.lignes[s.l]) || { fr: "", morceaux: [] };
    q(".code").innerHTML = htmlCode(s.l, s.fin);
    q(".scrub").value = k;
    q(".line-badge").textContent = s.fin && s.fin !== s.l ? `Lignes ${s.l}–${s.fin}` : `Ligne ${s.l}`;
    const neuf = (n) => !p || p.fn !== s.fn || JSON.stringify(p.vars[n]) !== JSON.stringify(s.vars[n]);
    let noms = Object.keys(s.vars);
    if (s.scene != null || s.tamis || s.image != null) noms = [...noms.filter(neuf), ...noms.filter((n) => !neuf(n))];
    q(".viz").innerHTML = (s.fn ? `<p class="soft">Dans la fonction ${esc(s.fn)}</p>` : "")
      + (D && D.neurone ? '<div class="scene neu"></div>' : "") + (s.scene != null ? '<div class="scene"></div>' : "") + (s.image != null ? `<img class="graphe" alt="Ton graphique à cette étape" src="data:image/png;base64,${trace.images[s.image]}">` : "") + (s.tamis ? `<div class="scene">${htmlTamis(s.tamis)}</div>` : "") + (s.calc ? `<div class="calc">${esc(s.calc)}</div>` : "")
      + (noms.length ? `<div class="vars">${noms.map((n) => variable(n, s.vars[n], neuf(n), s)).join("")}</div>` : trace.sql ? "" : '<p class="soft">Aucune variable pour l\'instant.</p>')
      + (s.out ? `<div><p class="name soft">Écran</p><div class="ecran">${esc(s.out.replace(/\n$/, ""))}</div></div>` : "");
    if (s.tamis && s.tamis.genre === "fenetre") glisser(q(".scene"), s.tamis);
    if (D && D.neurone) dessinNeurone(q(".neu"), D.neurone, S, k);
    if (s.scene != null) {
      const sc = trace.scenes[s.scene], av = p && p.scene != null ? trace.scenes[p.scene] : null, el2 = q(".scene");
      const garder = (f) => { cancelAnimationFrame(film); film = f; };
      if (sc.type === "melange") sceneMelange(el2, sc, S.slice(0, k + 1), lignes);
      else if (sc.type === "anormal") sceneAnormal(el2, sc, garder);
      else if (sc.type === "carte") sceneCarte(el2, sc, !(av && av.type === "carte" && av.modele === sc.modele) && !matchMedia("(prefers-reduced-motion:reduce)").matches, garder);
      else if (sc.type === "groupes") {
        const bouge = sc.etapes && !(av && av.etapes && av.modele === sc.modele) && !matchMedia("(prefers-reduced-motion:reduce)").matches;
        sceneGroupes(el2, sc, bouge, (f) => { cancelAnimationFrame(film); film = f; });
      } else {
        const nouveau = (sc.droite && !(av && av.droite)) || (sc.zone && !(av && av.zone && av.modele === sc.modele));
        const bouge = nouveau && !matchMedia("(prefers-reduced-motion:reduce)").matches;
        if (sc.etapes && sc.etapes.length > 1) rejouer(el2, sc, bouge, (f) => { cancelAnimationFrame(film); film = f; });
        else if (bouge) {
          const t0 = performance.now();
          const pas = (t) => { const u = Math.min(1, Math.max(0, (t - t0) / 1600)); scene(el2, sc, 1 - (1 - u) ** 3); if (u < 1) film = requestAnimationFrame(pas); };
          scene(el2, sc, 0); film = requestAnimationFrame(pas);
        } else scene(el2, sc, 1);
      }
    }
    const large = q(".tab.change");
    if (large && s.tamis.neuves.some(Boolean)) large.scrollLeft = large.scrollWidth;
    q(".fr").textContent = s.note || x.fr;
    q(".parts").innerHTML = (x.morceaux || []).map((m) => `<dt>${esc(m[0])}</dt><dd>${esc(m[1])}</dd>`).join("");
    q(".sans").innerHTML = x.sans ? `<b>Si tu enlèves cette ligne :</b> ${esc(x.sans)}` : "";
    q(".count").textContent = `Étape ${k + 1} sur ${S.length}`;
    if (k === S.length - 1 && opt.fin && (!erreur || opt.plante)) opt.fin();
  }
  if (opt.depart) k = Math.max(0, S.findIndex((s) => s.l === opt.depart));
  const aller = (n) => { k = Math.max(0, Math.min(S.length - 1, n)); dessiner(); };
  q(".next").onclick = () => { stopAuto(); aller(k + 1); };
  q(".prev").onclick = () => { stopAuto(); aller(k - 1); };
  q(".reset").onclick = () => { stopAuto(); aller(0); };
  q(".scrub").oninput = (e) => { stopAuto(); aller(+e.target.value); };
  q(".play").onclick = () => {
    if (playTimer) { stopAuto(); return; }
    if (k >= S.length - 1) aller(0);
    q(".play").textContent = "⏸ Pause";
    playTimer = setInterval(() => {
      if (k < S.length - 1) aller(k + 1);
      else stopAuto();
    }, 950);
  };
  if (tete) q(".tour").onclick = () => { stopAuto(); const i = S.findIndex((s, n) => n > k && s.l === tete); aller(i < 0 ? S.length - 1 : i); };
  actifLecteur = { prev: () => { stopAuto(); aller(k - 1); }, next: () => { stopAuto(); aller(k + 1); }, stop: stopAuto };
  dessiner();
}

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

/* ---------- Spark : le plan noté, puis les partitions ---------- */
function htmlSpark(t) {
  const n = t.plan.length, fait = !!t.action;
  const plan = `<ol class="plan ${fait ? "fait" : ""}">${t.plan.map((p, i) => `<li class="${t.memoire && t.memoire[1] && i < t.memoire[0] ? "garde" : ""} ${!fait && i >= n - t.neufs ? "neuf" : ""}">${esc(p)}</li>`).join("")}${fait ? `<li class="go">${esc(t.action)}()</li>` : ""}</ol>`;
  const total = (b) => b.reduce((a, x) => a + x.length, 0);
  const boite = (b, i, cols, o) => {
    const garde = o.garde && o.garde[i], nb = garde ? garde.filter(Boolean).length : b.length;
    return `<div class="part" ${o.bord ? `style="--c:var(--g${i % 8})"` : ""}><p class="petit"><b>Partition ${i}</b> <span class="soft">${garde ? `${nb} sur ${b.length}` : `${nb} ligne${nb > 1 ? "s" : ""}`}</span></p>${b.length ? `<div class="tab"><table><thead><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${b.slice(0, 8).map((l, r) => `<tr${o.origine && o.origine[i][r] !== null ? ` class="venu" style="--c:var(--g${o.origine[i][r] % 8})"` : ""}>${l.map((x, k) => `<td class="${garde ? (garde[r] ? "pris" : "laisse") : t.neuves[k] && o.neuf ? "pris" : x === "null" ? "trou" : ""}">${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${b.length > 8 ? `<p class="soft petit">et ${b.length - 8} de plus</p>` : ""}` : '<p class="soft petit">vide</p>'}</div>`;
  };
  const zoneEl = (b, cols, o) => `<div class="parts-spark ${o.garde ? "tamis" : ""}">${b.map((x, i) => boite(x, i, cols, o)).join("")}</div>`;
  const etat = fait ? `<p class="petit"><b>${esc(t.action)} est une action :</b> ${t.memoire ? (t.memoire[1] ? "Spark repart du tableau gardé en mémoire, sans refaire les lignes en gris." : "Spark exécute tout le plan, et garde le résultat en mémoire au passage.") : "Spark exécute maintenant tout le plan."}</p>` : '<p class="petit"><b>Noté, pas encore calculé.</b> <span class="soft">Le dessin montre d\'avance ce que Spark obtiendrait.</span></p>';
  let corps;
  if (t.source) {
    const titre = (x) => `<p class="soft petit" style="margin-top:12px">${x}</p>`, n1 = t.source.length, bouge = t.shuffle;
    corps = titre(`Avant : ${n1} partition${n1 > 1 ? "s" : ""}, une couleur chacune`) + zoneEl(t.source, t.cols_source, { bord: true });
    if (t.droite) corps += titre(t.droite.copie ? `${esc(t.droite.nom)} est petit : Spark en donne une copie entière à chaque partition` : `${esc(t.droite.nom)}, l'autre tableau`) + zoneEl(t.droite.parts, t.droite.cols, {});
    if (t.groupe) corps += titre(`Shuffle : toutes les lignes d'une même valeur de ${esc(t.groupe.cle)} arrivent dans la même partition`) + zoneEl(t.groupe.parts, t.cols_source, { origine: t.groupe.origine }) + titre("Résultat : une ligne par groupe");
    else corps += titre(`Après : ${total(t.parts)} lignes. ${bouge ? "Elles ont changé de partition, c'est un shuffle." : t.droite ? "Aucune n'a changé de partition : pas de shuffle." : "Des partitions ont été réunies, sans tout redistribuer."}${t.origine ? " La couleur montre d'où vient chaque ligne." : ""}`);
    corps += zoneEl(t.parts, t.cols, { origine: t.origine });
  } else corps = zoneEl(t.parts, t.cols, { garde: t.garde, neuf: true });
  return `<p class="name soft">Le plan de ${esc(t.nom)}</p>${plan}${etat}<div class="${fait ? "" : "apercu"}">${corps}</div>`;
}

/* ---------- Tableaux : ce que la ligne garde, ou le calcul case par case ---------- */
function htmlTamis(t) {
  if (t.t === "calcul") return `<div class="tab calcul"><table><caption>Toutes les cases en même temps</caption><tbody>${t.lignes.map((l) => `<tr><td>${esc(l[0])}</td><td class="soft">${esc(t.op)}</td><td>${esc(l[1])}</td><td class="soft">→</td><td class="${l[2] === "False" ? "" : "pris"}">${esc(l[2])}</td></tr>`).join("")}</tbody></table></div>`;
  if (t.t === "groupes") return `<p class="name soft">${esc(t.nom)}, rangé par ${esc(t.cle)} : ${esc(t.calcul)} de ${esc(t.col)}</p><div class="paquets">${t.groupes.map((g, i) => `<div class="paquet" style="--c:var(--g${i % 8})"><b>${esc(g[0])}</b><span class="vals">${g[1].map((x) => `<i class="${x === "NaN" ? "trou" : ""}">${esc(x)}</i>`).join("")}</span><span class="soft">→</span><strong>${esc(g[2])}</strong></div>`).join("")}</div>`;
  if (t.t === "spark") return htmlSpark(t);
  if (t.t === "sql") return htmlSql(t);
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
    return `<p class="name soft">${esc(t.nom)} : un point par valeur de ${esc(t.col)}</p><svg viewBox="0 0 ${W} 142" style="width:100%" role="img" aria-label="Répartition de ${esc(t.col)}">${bande}<line x1="10" x2="${W - 10}" y1="${sol}" y2="${sol}" stroke="var(--line)"/>${pts}${traits}<text x="24" y="138" text-anchor="start">${f(a)}</text><text x="${W - 24}" y="138" text-anchor="end">${f(b)}</text></svg><p class="petit leg">${rep.map((r, i) => `<span style="color:var(--g${i % 8})">${esc(r[0])} = ${f(r[2])}</span>`).join("")}${et ? `<span class="fond">${esc(et[0])} = ${f(et[2])}${m ? " : zone colorée, de chaque côté de la moyenne" : ""}</span>` : ""}</p>`;
  }
  if (t.t === "change") {
    const nv = t.cols.filter((c, i) => t.neuves[i]), conv = t.types.filter((x) => x[0] && x[0] !== x[1]).length, mod = t.nb - nv.length * t.n;
    const bilan = [nv.length ? `nouvelle colonne ${nv.join(", ")}` : "", mod ? `${mod} case${mod > 1 ? "s" : ""} changée${mod > 1 ? "s" : ""}` : "", conv ? `${conv} colonne${conv > 1 ? "s" : ""} d'un autre type` : ""].filter(Boolean).join(", ");
    return `<div class="tab change"><table><caption>${esc(t.nom)} : ${esc(bilan)}</caption><thead><tr><th></th>${t.cols.map((c, i) => `<th>${esc(c)}<small>${t.types[i][0] && t.types[i][0] !== t.types[i][1] ? `${t.types[i][0]} → <b>${t.types[i][1]}</b>` : t.types[i][1]}</small></th>`).join("")}</tr></thead><tbody>${t.rows.map((r, i) => `<tr><th>${esc(t.idx[i])}</th>${r.map((x) => `<td class="${x[2] ? "pris" : x[1] === "NaN" ? "trou" : ""}">${x[0] !== null ? `<s>${esc(x[0])}</s>` : ""}${esc(x[1])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${t.n > t.rows.length ? `<p class="soft petit">et ${t.n - t.rows.length} autre${t.n - t.rows.length > 1 ? "s lignes" : " ligne"}</p>` : ""}`;
  }
  const nl = t.lignes.filter(Boolean).length, nc = t.colonnes.filter(Boolean).length, toutesC = nc === t.colonnes.length;
  const bilan = t.masque ? `La question est posée à chaque ligne : ${nl} fois True sur ${t.n}`
    : [nl < t.n ? `${nl} ligne${nl > 1 ? "s" : ""} gardée${nl > 1 ? "s" : ""} sur ${t.n}` : "", toutesC ? "" : `${nc} colonne${nc > 1 ? "s" : ""} gardée${nc > 1 ? "s" : ""} sur ${t.colonnes.length}`].filter(Boolean).join(", ") || "tout est gardé";
  const pris = (i, c) => t.colonnes[c] && (t.masque || t.lignes[i]);
  return `<div class="tab tamis ${t.masque ? "question" : ""}"><table><caption>${esc(t.nom)} : ${bilan}</caption><thead><tr><th></th>${t.cols.map((c, i) => `<th class="${t.colonnes[i] ? "col" : ""}">${esc(c)}</th>`).join("")}${t.masque ? '<th class="col">réponse</th>' : ""}</tr></thead><tbody>${t.rows.map((r, i) => `<tr><th>${esc(t.idx[i])}</th>${r.map((x, c) => `<td class="${pris(i, c) ? (t.masque ? "" : "pris") : "laisse"}">${esc(x)}</td>`).join("")}${t.masque ? `<td class="${t.lignes[i] ? "pris" : "laisse"}">${t.masque[i]}</td>` : ""}</tr>`).join("")}</tbody></table></div>${t.n > t.rows.length ? `<p class="soft petit">et ${t.n - t.rows.length} autre${t.n - t.rows.length > 1 ? "s lignes" : " ligne"}</p>` : ""}`;
}

/* ---------- Réseaux de neurones ---------- */
const coulPoids = (w) => (w < 0 ? "var(--g1)" : "var(--hot)"), epais = (w) => Math.min(8, 0.6 + Math.abs(w) * 1.5);
function schemaReseau(r, noms, cible) {
  if (!r.poids) return `<p class="name soft">couches : ${r.couches.join(" → ")} neurones</p>`;
  const W = 420, H = Math.max(120, Math.max(...r.couches) * 24 + 20), n = r.couches.length;
  const X = (c) => 90 + (c / (n - 1)) * (W - 170), Y = (c, i) => H / 2 + (i - (r.couches[c] - 1) / 2) * Math.min(44, (H - 20) / r.couches[c]);
  let h = "";
  r.poids.forEach((c, k) => c.forEach((l, i) => l.forEach((w, q) => { h += `<line x1="${X(k)}" y1="${Y(k, i)}" x2="${X(k + 1)}" y2="${Y(k + 1, q)}" stroke="${coulPoids(w)}" stroke-width="${epais(w)}" opacity=".75"/>`; })));
  r.couches.forEach((t, c) => { for (let i = 0; i < t; i++) h += `<circle cx="${X(c)}" cy="${Y(c, i)}" r="9" fill="var(--card)" stroke="var(--ink)" stroke-width="2.5"/>`; });
  noms.forEach((t, i) => { h += `<text x="${X(0) - 16}" y="${Y(0, i) + 4}" text-anchor="end">${esc(t)}</text>`; });
  h += `<text x="${X(n - 1) + 15}" y="${Y(n - 1, 0) + 4}">${esc(cible)}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}" style="width:100%" role="img" aria-label="Schéma du réseau">${h}</svg><p class="soft petit">un pointillé par neurone caché · trait épais = poids fort · <span style="color:var(--hot)">positif</span>, <span style="color:var(--g1)">négatif</span></p>`;
}
function dessinNeurone(el, d, S, k) {
  const v = (n) => { const x = S[k].vars[n]; return x && x.v !== undefined ? Number(x.v) : null; }, f = (z) => (z === null ? "?" : z.toFixed(2));
  const W = 440, H = 210, so = v(d.somme), o = v(d.sortie), cible = v(d.vrai), sx = (z) => 300 + ((Math.max(-5, Math.min(5, z)) + 5) / 10) * 120, sy = (p) => 150 - p * 100;
  let h = "";
  const brin = (y, w) => { if (w !== null) h += `<line x1="86" y1="${y}" x2="190" y2="100" stroke="${coulPoids(w)}" stroke-width="${epais(w * 1.5)}"/>`; };
  d.entrees.forEach(([x, w], i) => {
    const y = 40 + i * 70;
    brin(y, v(w));
    h += `<circle cx="66" cy="${y}" r="24" fill="var(--card)" stroke="var(--ink)" stroke-width="2.5"/><text x="66" y="${y + 5}" text-anchor="middle" class="gr">${f(v(x))}</text><text x="66" y="${y - 28}" text-anchor="middle">${esc(x)}</text><text class="fl" x="128" y="${y + (i ? 2 : 22)}" text-anchor="middle">${esc(w)} ${f(v(w))}</text>`;
  });
  h += `<circle cx="212" cy="100" r="30" fill="var(--card)" stroke="var(--ink)" stroke-width="2.5"/><text x="212" y="105" text-anchor="middle" class="gr">${f(so)}</text><text x="212" y="62" text-anchor="middle">somme</text><text x="212" y="150" text-anchor="middle">biais ${f(v(d.biais))}</text>`;
  h += `<line x1="242" y1="100" x2="288" y2="100" stroke="var(--ink)" stroke-width="2.5"/><line x1="300" x2="420" y1="150" y2="150" stroke="var(--line)"/><line x1="300" x2="420" y1="50" y2="50" stroke="var(--line)"/><text x="296" y="154" text-anchor="end">0</text><text x="296" y="54" text-anchor="end">1</text>`;
  h += `<polyline points="${Array.from({ length: 41 }, (_, i) => { const z = -5 + i / 4; return sx(z) + "," + sy(1 / (1 + Math.exp(-z))); }).join(" ")}" fill="none" stroke="var(--soft)" stroke-width="3"/>`;
  if (cible !== null) h += `<text x="424" y="${sy(cible) - 8}" text-anchor="end">réponse attendue</text><line x1="300" x2="420" y1="${sy(cible)}" y2="${sy(cible)}" stroke="var(--g1)" stroke-width="3"/>`;
  if (o !== null) { const z = Math.log(o / (1 - o)); h += `<line x1="${sx(z)}" x2="${sx(z)}" y1="${sy(o)}" y2="${sy(cible === null ? 0 : cible)}" stroke="var(--hot)" stroke-width="3"/><circle cx="${sx(z)}" cy="${sy(o)}" r="7" fill="var(--hot)"/><text x="360" y="184" text-anchor="middle" class="gr">sortie ${f(o)}</text>`; }
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" style="width:100%" role="img" aria-label="Un neurone">${h}</svg>`;
}
function sceneMelange(el, s, S, lignes) {
  const W = el.clientWidth || 320, H = 250, a = Math.min(...s.x, s.m1 ?? 1e9), b = Math.max(...s.x), n = 26, pas = (b - a) / n, X = (v) => 8 + ((v - a) / (b - a)) * (W - 16);
  const c = Array.from({ length: n }, () => [0, 0]);
  s.x.forEach((v, i) => { const k = Math.min(n - 1, Math.floor((v - a) / pas)), q = s.r ? s.r[i] : null; if (q === null) c[k][0]++; else { c[k][0] += q; c[k][1] += 1 - q; } });
  const cl = (v, m, p) => ((s.x.length * pas * p) / (s.s * Math.sqrt(2 * Math.PI))) * Math.exp(-((v - m) ** 2) / (2 * s.s ** 2));
  const haut = Math.max(...c.map((q) => q[0] + q[1])) * 1.25, Y = (v) => H - 34 - (Math.min(v, haut) / haut) * (H - 64);
  let h = `<line x1="8" x2="${W - 8}" y1="${H - 34}" y2="${H - 34}" stroke="var(--line)"/>`;
  c.forEach(([u, v], i) => {
    const x = X(a + i * pas) + 1, w = (W - 16) / n - 2;
    h += `<rect x="${x}" y="${Y(u)}" width="${w}" height="${H - 34 - Y(u)}" fill="${s.r ? "var(--g0)" : "var(--soft)"}" opacity=".6"/><rect x="${x}" y="${Y(u + v)}" width="${w}" height="${Y(u) - Y(u + v)}" fill="var(--g1)" opacity=".6"/>`;
  });
  reperes(a, b).forEach((v) => { h += `<text x="${X(v)}" y="${H - 14}" text-anchor="middle">${v}</text>`; });
  if (s.m1 !== undefined) [[s.m1, s.p, "--g0", "m1", 14], [s.m2, 1 - s.p, "--g1", "m2", 30]].forEach(([m, p, col, t, y]) => {
    h += `<polyline points="${Array.from({ length: 90 }, (_, i) => { const v = a + ((b - a) * i) / 89; return X(v) + "," + Y(cl(v, m, p)); }).join(" ")}" fill="none" stroke="var(${col})" stroke-width="3.5"/><line x1="${X(m)}" x2="${X(m)}" y1="${y + 4}" y2="${H - 34}" stroke="var(${col})" stroke-width="2" stroke-dasharray="5 4"/><text class="fl" x="${Math.max(34, Math.min(W - 34, X(m)))}" y="${y}" text-anchor="middle" style="fill:var(${col})">${t} = ${m.toFixed(1)}</text>`;
  });
  const lp = lignes.findIndex((l) => /^\s+p = /.test(l)) + 1, deb = S.find((q) => q.vars.m1 && q.vars.m2), fin = S.filter((q) => q.l === lp), tr = [...(deb ? [deb] : []), ...fin].map((q) => [Number(q.vars.m1.v), Number(q.vars.m2.v)]).filter((q) => q.every(Number.isFinite));
  let traj = "";
  if (tr.length > 1) {
    const h2 = 110, A = Math.min(...tr.flat()) - 1, B = Math.max(...tr.flat()) + 1, x2 = (i) => 30 + (i / Math.max(10, tr.length - 1)) * (W - 40), y2 = (v) => h2 - 8 - ((v - A) / (B - A)) * (h2 - 16);
    traj = `<p class="soft petit">Les deux moyennes, tour après tour</p><svg width="${W}" height="${h2}" role="img" aria-label="Évolution des moyennes">${reperes(A, B).map((v) => `<line x1="30" x2="${W}" y1="${y2(v)}" y2="${y2(v)}" stroke="var(--line)"/><text x="26" y="${y2(v) + 4}" text-anchor="end">${v}</text>`).join("")}${[0, 1].map((g) => `<polyline points="${tr.map((q, i) => x2(i) + "," + y2(q[g])).join(" ")}" fill="none" stroke="var(--g${g})" stroke-width="3"/>${tr.map((q, i) => `<circle cx="${x2(i)}" cy="${y2(q[g])}" r="3" fill="var(--g${g})"/>`).join("")}`).join("")}</svg>`;
  }
  el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Histogramme et deux groupes">${h}</svg><p class="name">${s.r ? '<span style="color:var(--g0)">groupe 1</span> · <span style="color:var(--g1)">groupe 2</span>' : `${s.x.length} valeurs, sans groupe connu`}${s.p !== undefined ? ` · p = <em>${s.p.toFixed(2)}</em>` : ""}</p>${traj}`;
}

/* ---------- Le dessin d'un modèle linéaire ---------- */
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
function questions(n, cible) {
  if (!n.q) return `<span class="feuille ${n.p > 0.5 ? "un" : ""}">${esc(cible)} = ${n.p > 0.5 ? 1 : 0}</span> <span class="soft">${Math.round(Math.max(n.p, 1 - n.p) * 100)} % de ${n.n}${n.suite ? ", et d'autres questions" : ""}</span>`;
  return `<b>${esc(n.q)} ?</b><ul><li><i>oui</i> ${questions(n.oui, cible)}</li><li><i>non</i> ${questions(n.non, cible)}</li></ul>`;
}
function tableauGrille(g) {
  const v = g.v.flat(), a = Math.min(...v), b = Math.max(...v);
  return `<p class="soft petit">Note moyenne de chaque combinaison (validation croisée)</p><div class="tab grille"><table><thead><tr><th>${esc(g.noms[0])} ↓ ${esc(g.noms[1])} →</th>${g.b.map((x) => `<th>${esc(x)}</th>`).join("")}</tr></thead><tbody>${g.a.map((x, i) => `<tr><th>${esc(x)}</th>${g.b.map((y, k) => `<td class="${x === g.best[0] && y === g.best[1] ? "best" : ""}" style="--f:${Math.round(((g.v[i][k] - a) / (b - a || 1)) * 70)}%">${g.v[i][k].toFixed(2)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}
function rejouer(el, s, anime, garder) {
  const E = s.etapes, n = E.length - 1;
  el.innerHTML = `<div class="dess"></div><label class="rejeu"><span>Rejouer l'entraînement <output></output></span><input type="range" min="0" max="${n}" value="${n}"></label><div class="courbe"></div>`;
  const d = el.querySelector(".dess"), inp = el.querySelector("input"), out = el.querySelector("output"), c = el.querySelector(".courbe");
  const voir = (i) => {
    const e = E[i];
    e.image = e.image || peindre(e.zone, s.taille);
    sceneClasses(d, { ...s, image: e.image, etapes: null, arbre: i === n ? s.arbre : null, reseau: e.reseau || s.reseau }, 1);
    inp.value = i; out.textContent = e.t;
    const W = 300, H = 70, m = Math.max(0.05, ...E.map((q) => Math.max(q.train, q.test || 0))), X = (k) => 4 + (k / n) * (W - 8), Y = (v) => H - 4 - (v / m) * (H - 10);
    const ligne = (q, col) => `<polyline points="${E.map((z, k) => X(k) + "," + Y(z[q])).join(" ")}" fill="none" stroke="${col}" stroke-width="2.5" vector-effect="non-scaling-stroke"/>`;
    let perte = "";
    if (s.loss) {
      const P = s.loss, mp = Math.max(...P), lx = (z) => 4 + (z / Math.max(1, P.length - 1)) * (W - 8), ly = (z) => H - 4 - (z / mp) * (H - 10), ou = Math.min(P.length, e.n) - 1;
      perte = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Courbe de loss"><polyline points="${P.map((z, q2) => lx(q2) + "," + ly(z)).join(" ")}" fill="none" stroke="var(--line)" stroke-width="3" vector-effect="non-scaling-stroke"/><polyline points="${P.slice(0, ou + 1).map((z, q2) => lx(q2) + "," + ly(z)).join(" ")}" fill="none" stroke="var(--hot)" stroke-width="3" vector-effect="non-scaling-stroke"/></svg><p class="name">loss <em>${P[ou].toFixed(3)}</em></p>`;
    }
    c.innerHTML = perte + `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Erreurs à chaque étape"><line x1="${X(i)}" x2="${X(i)}" y1="0" y2="${H}" stroke="var(--line)" stroke-width="2" vector-effect="non-scaling-stroke"/>${ligne("train", "var(--ink)")}${e.test != null ? ligne("test", "var(--hot)") : ""}</svg><p class="name">Erreurs : entraînement ${Math.round(e.train * 100)} %${e.test != null ? ` · <em>test ${Math.round(e.test * 100)} %</em>` : ""}</p>`;
  };
  inp.oninput = () => { garder(0); voir(+inp.value); };
  if (!anime) { voir(n); return; }
  voir(0);
  let t0 = 0, vu = 0;
  const pas = (t) => { t0 = t0 || t; const i = Math.min(n, Math.floor((t - t0) / Math.max(120, 2600 / (n + 1)))); if (i !== vu) { vu = i; voir(i); } if (i < n) garder(requestAnimationFrame(pas)); };
  garder(requestAnimationFrame(pas));
}
function sceneClasses(el, s, av) {
  const W = el.clientWidth || 320, H = 300, [x0, x1, y0, y1] = s.bornes;
  const X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 50), Y = (y) => H - 40 - ((y - y0) / (y1 - y0)) * (H - 60);
  let h = "";
  if (s.zone) h += `<image href="${(s.image = s.image || peindre(s.zone, s.taille))}" ${s.taille[0] > 50 ? 'style="image-rendering:pixelated"' : ""} x="46" y="20" width="${W - 50}" height="${H - 60}" preserveAspectRatio="none" opacity="${av}"/>`;
  h += `<line x1="46" x2="${W - 4}" y1="${H - 40}" y2="${H - 40}" stroke="var(--line)"/><line x1="46" x2="46" y1="20" y2="${H - 40}" stroke="var(--line)"/>`;
  reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 22}" text-anchor="middle">${v}</text>`; });
  reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
  h += `<text x="${W - 4}" y="${H - 5}" text-anchor="end">${esc(s.x)}</text><text x="46" y="13">${esc(s.y)}</text>`;
  if (s.reseau && s.reseau.traits) h += `<svg x="46" y="20" width="${W - 50}" height="${H - 60}" viewBox="46 20 ${W - 50} ${H - 60}">${s.reseau.traits.map(([a, b, c]) => {
    const loin = 50, n = Math.hypot(a, b) || 1, px = (-a * c) / n ** 2, py = (-b * c) / n ** 2, ux = -b / n, uy = a / n;
    return `<line x1="${X(px - loin * ux)}" y1="${Y(py - loin * uy)}" x2="${X(px + loin * ux)}" y2="${Y(py + loin * uy)}" stroke="var(--ink)" stroke-width="2" stroke-dasharray="8 5"/>`;
  }).join("")}</svg>`;
  const juge = s.juge, point = (p, test) => {
    const c = p[2] ? "var(--hot)" : "var(--fill)", o = juge ? (juge === (test ? "test" : "train") ? 1 : 0.22) : s.zone && test ? 0.3 : 1;
    return `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4.5" fill="${test ? "var(--card)" : c}" stroke="${test ? c : "var(--card)"}" stroke-width="${test ? 2.5 : 0.8}" opacity="${o}"/>`;
  };
  h += s.train.map((p) => point(p, false)).join("") + s.test.map((p) => point(p, true)).join("");
  (s.formes || []).forEach((f) => {
    const c = f.c ? "var(--hot)" : "var(--ink)";
    h += `<svg x="46" y="20" width="${W - 50}" height="${H - 60}" viewBox="46 20 ${W - 50} ${H - 60}"><polygon points="${f.bord.map((p) => X(p[0]) + "," + Y(p[1])).join(" ")}" fill="none" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 4" opacity="${av}"/><circle cx="${X(f.centre[0])}" cy="${Y(f.centre[1])}" r="8" fill="var(--card)" stroke="${c}" stroke-width="4" opacity="${av}"/></svg>`;
  });
  const j = juge === "train" ? s.train : s.test;
  if (s.faux) s.faux.forEach((i) => { const a = X(j[i][0]), b = Y(j[i][1]); h += `<path d="M${a - 7} ${b - 7}L${a + 7} ${b + 7}M${a + 7} ${b - 7}L${a - 7} ${b + 7}" stroke="var(--ink)" stroke-width="2.5"/>`; });
  let info = `<em>● ${esc(s.cible)} = 1</em> · ● ${esc(s.cible)} = 0`;
  info += s.separe ? `<br>${s.train.length} pour apprendre (pleins) · ${s.test.length} pour tester (cercles)` : `<br>${s.train.length} lignes`;
  if (s.vide) info += "<br>modèle vide : pas encore de frontière";
  if (s.modele) info += `<br>${esc(s.modele)}`;
  if (s.faux) info += `<br><em>× ${s.faux.length} erreur${s.faux.length > 1 ? "s" : ""}</em> sur ${j.length}`;
  if (s.erreur) info += ` · ${esc(s.erreur.nom)} <em>${s.erreur.v.toFixed(2)}</em>`;
  el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Points en deux couleurs et zones du modèle">${h}</svg><p class="name">${info}</p>`
    + (s.reseau ? schemaReseau(s.reseau, [s.x, s.y], s.cible) : "") + (s.grille ? tableauGrille(s.grille) : "") + (s.arbre ? `<div class="arbre">${questions(s.arbre, s.cible)}</div>` : "");
}
const reperes = (a, b) => { const d = (b - a) / 5, e = 10 ** Math.floor(Math.log10(d)), p = [1, 2, 5, 10].map((f) => f * e).find((f) => f >= d), r = []; for (let v = Math.ceil(a / p) * p; v <= b; v += p) r.push(+v.toPrecision(6)); return r; };

function dessinGroupes(el, s, e) {
  const W = el.clientWidth || 320, H = 300, coul = (g) => (g < 0 ? "var(--card)" : `var(--g${g % 8})`);
  const b = (i) => { const v = s.pts.map((p) => p[i]), a = Math.min(...v), z = Math.max(...v), m = (z - a) * 0.07; return [a - m, z + m]; };
  const [x0, x1] = b(0), [y0, y1] = b(1), X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 50), Y = (y) => H - 40 - ((y - y0) / (y1 - y0)) * (H - 60);
  let h = `<line x1="46" x2="${W - 4}" y1="${H - 40}" y2="${H - 40}" stroke="var(--line)"/><line x1="46" x2="46" y1="20" y2="${H - 40}" stroke="var(--line)"/>`;
  reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 22}" text-anchor="middle">${v}</text>`; });
  reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
  h += `<text x="${W - 4}" y="${H - 5}" text-anchor="end">${esc(s.x)}</text><text x="46" y="13">${esc(s.y)}</text>`;
  if (e && s.modele === "AffinityPropagation") s.pts.forEach((p, i) => { const c = e.c[e.g[i]]; if (c) h += `<line x1="${X(p[0])}" y1="${Y(p[1])}" x2="${X(c[0])}" y2="${Y(c[1])}" stroke="${coul(e.g[i])}" stroke-width="1" opacity=".35"/>`; });
  s.pts.forEach((p, i) => {
    const g = e ? e.g[i] : 0, seul = e && g === -1, a = X(p[0]), c = Y(p[1]);
    h += seul ? `<path d="M${a - 5} ${c - 5}L${a + 5} ${c + 5}M${a + 5} ${c - 5}L${a - 5} ${c + 5}" stroke="var(--ink)" stroke-width="2.2"/>`
      : `<circle cx="${a}" cy="${c}" r="4.5" fill="${e ? coul(g) : "var(--soft)"}" stroke="${e && g < 0 ? "var(--soft)" : "var(--card)"}" stroke-width="${e && g < 0 ? 1.5 : 0.8}"/>`;
  });
  if (e && e.ici) { const a = X(e.ici[0]), c = Y(e.ici[1]); h += `<ellipse cx="${a}" cy="${c}" rx="${X(x0 + s.eps) - X(x0)}" ry="${Y(y0) - Y(y0 + s.eps)}" fill="none" stroke="var(--ink)" stroke-width="2.5"/>`; }
  (e && s.moyens ? s.moyens : []).forEach((m) => { const a = X(m[0]), c = Y(m[1]); h += `<path d="M${a - 10} ${c}H${a + 10}M${a} ${c - 10}V${c + 10}" stroke="var(--ink)" stroke-width="4"/>`; });
  if (e) e.c.forEach((c, i) => {
    h += s.modele === "KMeans" ? `<circle cx="${X(c[0])}" cy="${Y(c[1])}" r="12" fill="${coul(i)}" stroke="var(--ink)" stroke-width="3"/><text x="${X(c[0])}" y="${Y(c[1]) + 5}" text-anchor="middle" class="num">${i}</text>`
      : `<circle cx="${X(c[0])}" cy="${Y(c[1])}" r="9" fill="${coul(i)}" stroke="var(--ink)" stroke-width="3.5"/>`;
  });
  el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Points et groupes">${h}</svg>`;
}
function sceneGroupes(el, s, anime, garder) {
  const E = s.etapes || [];
  if (!E.length) { el.innerHTML = '<div class="dess"></div><p class="name"></p>'; dessinGroupes(el.firstChild, s, null); el.lastChild.textContent = `${s.pts.length} points, sans groupe connu`; return; }
  const n = E.length - 1, fin = E[n], nb = new Set(fin.g.filter((g) => g >= 0)).size, seuls = fin.g.filter((g) => g === -1).length;
  const centre = { KMeans: "grand rond numéroté = centre, une moyenne", KMedoids: "point cerclé = médoïde, un vrai point" + (s.moyens ? " ; + = centre de K-means" : ""), AffinityPropagation: "point cerclé = chef élu, un vrai point", DBSCAN: `cercle = voisinage de ${s.eps} ; × = point isolé` }[s.modele] || "";
  el.innerHTML = `<div class="dess"></div><p class="name"><em>${nb} groupe${nb > 1 ? "s" : ""}</em>${seuls ? ` · ${seuls} point${seuls > 1 ? "s" : ""} isolé${seuls > 1 ? "s" : ""}` : ""}${s.erreur ? ` · silhouette <em>${s.erreur.v.toFixed(2)}</em>` : ""}<br><span class="soft">${esc(centre)}</span></p><label class="rejeu">Rejouer la recherche<input type="range" min="0" max="${n}" value="${n}"></label><p class="name quand2"></p>`;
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
  const W = el.clientWidth || 320, H = 300, b = (i) => { const v = s.pts.map((p) => p[i]), a = Math.min(...v), z = Math.max(...v), m = (z - a) * 0.09; return [a - m, z + m]; };
  const [x0, x1] = b(0), [y0, y1] = b(1), X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 50), Y = (y) => H - 40 - ((y - y0) / (y1 - y0)) * (H - 60);
  const nb = s.scores.filter((q) => q > s.seuil).length;
  el.innerHTML = `<div class="dess"></div><p class="name"><em>${nb} point${nb > 1 ? "s" : ""} signalé${nb > 1 ? "s" : ""}</em> sur ${s.pts.length}<br><span class="soft">grand rond = score élevé</span></p>${htmlFrise("Examiner un point", s.cas.length - 1)}`;
  const d = el.querySelector(".dess"), q = el.querySelector(".quand2");
  const voir = (k) => {
    const c = s.cas[k], ici = s.pts[c.i];
    let h = `<line x1="46" x2="${W - 4}" y1="${H - 40}" y2="${H - 40}" stroke="var(--line)"/><line x1="46" x2="46" y1="20" y2="${H - 40}" stroke="var(--line)"/>`;
    reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 22}" text-anchor="middle">${v}</text>`; });
    reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
    h += `<text x="${W - 4}" y="${H - 5}" text-anchor="end">${esc(s.x)}</text><text x="46" y="13">${esc(s.y)}</text>`;
    s.pts.forEach((p, i) => { const g = s.scores[i] > s.seuil; h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${g ? Math.min(17, 5 + s.scores[i] * 1.5) : 3.5}" fill="${g ? "none" : "var(--fill)"}" stroke="${g ? "var(--hot)" : "var(--card)"}" stroke-width="${g ? 2 : 0.6}"/>`; if (g) h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="3.5" fill="var(--hot)"/>`; });
    c.v.forEach((v) => { const p = s.pts[v]; h += `<line x1="${X(ici[0])}" y1="${Y(ici[1])}" x2="${X(p[0])}" y2="${Y(p[1])}" stroke="var(--g1)" stroke-width="1.6"/><circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4" fill="var(--g1)"/>`; });
    h += `<circle cx="${X(ici[0])}" cy="${Y(ici[1])}" r="6" fill="var(--ink)"/>`;
    d.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Points et scores d'anomalie">${h}</svg>`;
    q.innerHTML = `${esc(c.t)} : ${esc(s.x)} ${ici[0]}, ${esc(s.y)} ${ici[1]}<br>score <em>${s.scores[c.i].toFixed(1)}</em>, comparé à ses ${c.v.length} voisins`;
  };
  frise(el, 0, voir, false, garder, 0);
}
function sceneCarte(el, s, anime, garder) {
  const E = s.etapes, n = E.length - 1, W = el.clientWidth || 320, H = 310;
  const tout = E.flatMap((e) => e.p), b = (i) => { const v = tout.map((p) => p[i]), a = Math.min(...v), z = Math.max(...v), m = (z - a) * 0.05; return [a - m, z + m]; };
  const [x0, x1] = b(0), [y0, y1] = b(1), X = (x) => ((x - x0) / (x1 - x0)) * W, Y = (y) => H - ((y - y0) / (y1 - y0)) * H;
  const leg = s.noms ? `<p class="keys2">${esc(s.champ)} : ${s.noms.map((q, i) => `<span><i style="background:var(--g${i})"></i>${esc(q)}</span>`).join("")}<br><span class="soft">la méthode n'a pas vu ces couleurs</span></p>` : "";
  const parts = s.parts ? `<p class="soft petit">Information gardée par chaque axe</p><div class="barres">${s.parts.map((v, i) => `<div><span class="name">axe ${i + 1}</span><span class="piste"><span style="width:${v * 100}%"></span></span><span class="name">${Math.round(v * 100)} %</span></div>`).join("")}</div>` : "";
  el.innerHTML = `<div class="dess"></div><p class="name">${s.dim} colonnes ramenées à 2${s.erreur ? ` · fiabilité <em>${s.erreur.v.toFixed(2)}</em>` : ""}</p>${leg}${n ? htmlFrise(s.modele === "PCA" ? "Tourner autour du nuage" : "Rejouer la construction", n) : ""}${parts}`;
  const d = el.querySelector(".dess"), q = el.querySelector(".quand2");
  const voir = (i) => {
    let h = `<rect width="${W}" height="${H}" rx="8" fill="var(--bg)"/>`;
    E[i].p.forEach((p, k) => { h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="4" fill="${s.coul ? `var(--g${s.coul[k]})` : "var(--fill)"}" stroke="var(--card)" stroke-width=".6"/>`; });
    const mis = [];
    if (s.fleches && i === n) s.fleches.forEach((f) => {
      const l = Math.min(W, H) * 0.36, a = X(0), c = Y(0), u = a + f.x * l, v = c - f.y * l;
      let ty = v + (f.y < 0 ? 14 : -4);
      while (mis.some((z) => Math.abs(z[0] - u) < 90 && Math.abs(z[1] - ty) < 14)) ty += 15;
      mis.push([u, ty]);
      h += `<line x1="${a}" y1="${c}" x2="${u}" y2="${v}" stroke="var(--ink)" stroke-width="2.5"/><circle cx="${u}" cy="${v}" r="4" fill="var(--ink)"/><text class="fl" x="${u + (f.x < 0 ? -7 : 7)}" y="${ty}" text-anchor="${f.x < 0 ? "end" : "start"}">${esc(f.nom)}</text>`;
    });
    d.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Carte en deux dimensions">${h}</svg>`;
    if (q) q.textContent = E[i].t;
  };
  if (n) frise(el, n, voir, anime, garder, s.modele === "PCA" ? 190 : 330); else voir(0);
}
function sceneBarres(el, s) {
  const m = Math.max(0.001, ...s.lignes.map((l) => l.v));
  el.innerHTML = `<p class="soft petit">${esc(s.titre)}</p><div class="barres">${s.lignes.map((l) => `<div><span class="name">${esc(l.nom)}</span><span class="piste"><span style="width:${(Math.max(0, l.v) / m) * 100}%"></span></span><span class="name">${l.v.toFixed(3)}</span></div>`).join("")}</div>`;
}
function sceneEssaim(el, s) {
  const W = el.clientWidth || 320, g = 84, pas = 50, H = s.lignes.length * pas + 46;
  const v = s.lignes.flatMap((l) => l.pts.map((p) => p[0])), a = Math.min(0, ...v), b = Math.max(0, ...v), X = (x) => g + 8 + ((x - a) / (b - a || 1)) * (W - g - 20);
  let h = `<line x1="${X(0)}" x2="${X(0)}" y1="4" y2="${H - 40}" stroke="var(--ink)"/>`;
  s.lignes.forEach((l, i) => {
    const y = i * pas + 28, cases = {};
    h += `<line x1="${g}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--line)"/><text x="0" y="${y + 4}">${esc(l.nom)}</text>`;
    l.pts.forEach((p) => {
      const k = Math.round(X(p[0]) / 6), n = (cases[k] = (cases[k] || 0) + 1), d = Math.min(19, Math.ceil((n - 1) / 2) * 4.5) * (n % 2 ? 1 : -1);
      h += `<circle cx="${X(p[0])}" cy="${y + d}" r="3.2" fill="color-mix(in srgb,var(--hot) ${Math.round(p[1] * 100)}%,var(--fill))"/>`;
    });
  });
  h += `<text x="${g}" y="${H - 20}">← pousse vers 0</text><text x="${W - 2}" y="${H - 20}" text-anchor="end">pousse vers 1 →</text>`;
  el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Contributions SHAP de chaque ligne">${h}</svg><p class="name">un point = une ligne · <em>couleur vive</em> = valeur élevée</p>`;
}
function sceneCascade(el, s) {
  const W = el.clientWidth || 320, g = 118, pas = 40, n = s.lignes.length, H = (n + 2) * pas + 30, L2 = [...s.lignes].reverse();
  let c = s.base; const pts = [c]; L2.forEach((l) => { c += l.v; pts.push(c); });
  const a = Math.min(0, ...pts), b = Math.max(0, ...pts), X = (x) => g + 26 + ((x - a) / (b - a || 1)) * (W - g - 76);
  const proba = (z) => 1 / (1 + Math.exp(-z)), pc = (z) => Math.round(proba(z) * 100) + " %";
  let h = `<line x1="${X(0)}" x2="${X(0)}" y1="0" y2="${H - 26}" stroke="var(--line)" stroke-width="2" stroke-dasharray="4 4"/>`;
  const rang = (i, t, d, f, txt, col) => {
    const y = i * pas + 6, x0 = Math.min(X(d), X(f)), w = Math.max(3, Math.abs(X(f) - X(d))), droite = f >= d;
    h += `<text x="0" y="${y + 19}">${esc(t)}</text><rect x="${x0}" y="${y}" width="${w}" height="26" rx="3" fill="${col}"/><text x="${droite ? x0 + w + 5 : x0 - 5}" y="${y + 18}" text-anchor="${droite ? "start" : "end"}">${txt}</text>`;
    if (i <= n) h += `<line x1="${X(f)}" x2="${X(f)}" y1="${y + 26}" y2="${y + pas}" stroke="var(--soft)"/>`;
  };
  rang(0, "départ", 0, s.base, s.base.toFixed(2), "var(--line)");
  L2.forEach((l, i) => rang(i + 1, `${l.nom} = ${l.val}`, pts[i], pts[i + 1], (l.v < 0 ? "−" : "+") + Math.abs(l.v).toFixed(2), l.v < 0 ? "var(--fill)" : "var(--hot)"));
  rang(n + 1, "arrivée", 0, s.total, s.total.toFixed(2), "var(--soft)");
  h += `<text x="${X(0)}" y="${H - 8}" text-anchor="middle">0 = 50 %</text>`;
  el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Explication SHAP d'une ligne">${h}</svg><p class="name">probabilité : ${pc(s.base)} au départ, <em>${pc(s.total)}</em> à l'arrivée</p>`;
}

function scene(el, s, av) {
  const dessin = { barres: sceneBarres, essaim: sceneEssaim, cascade: sceneCascade }[s.type];
  if (dessin) { dessin(el, s); return; }
  if (s.type === "classes") { sceneClasses(el, s, av); return; }
  const W = el.clientWidth || 320, H = 270, tous = [...s.train, ...s.test];
  const borne = (i) => { const v = tous.map((p) => p[i]), a = Math.min(...v), b = Math.max(...v), m = (b - a || 1) * 0.08; return [a - m, b + m]; };
  const [x0, x1] = borne(0), [y0, y1] = borne(1);
  const X = (x) => 46 + ((x - x0) / (x1 - x0)) * (W - 56), Y = (y) => H - 40 - ((y - y0) / (y1 - y0)) * (H - 64);
  let h = `<line x1="46" x2="${W - 4}" y1="${H - 40}" y2="${H - 40}" stroke="var(--line)"/><line x1="46" x2="46" y1="20" y2="${H - 40}" stroke="var(--line)"/>`;
  reperes(x0, x1).forEach((v) => { h += `<text x="${X(v)}" y="${H - 22}" text-anchor="middle">${v}</text>`; });
  reperes(y0, y1).forEach((v) => { h += `<text x="40" y="${Y(v) + 4}" text-anchor="end">${v}</text>`; });
  h += `<text x="${W - 4}" y="${H - 5}" text-anchor="end">${esc(s.x)}</text><text x="46" y="13">${esc(s.y)}</text>`;
  const trait = (x, a, b) => `<line x1="${X(x)}" x2="${X(x)}" y1="${Y(a)}" y2="${Y(b)}" stroke="var(--hot)" stroke-width="2.5"/>`;
  let info = `● ${s.train.length} ${s.separe ? "pour apprendre" : "lignes"}` + (s.separe ? ` · <em>○ ${s.test.length} pour tester</em>` : "");
  if (s.droite) {
    const n = s.appris || s.train, mx = n.reduce((t, p) => t + p[0], 0) / n.length, a = av * s.droite[0], my = s.droite[0] * mx + s.droite[1], b = my - a * mx, f = (x) => a * x + b;
    h += `<svg x="46" y="20" width="${W - 50}" height="${H - 60}" viewBox="46 20 ${W - 50} ${H - 60}"><line x1="${X(x0)}" y1="${Y(f(x0))}" x2="${X(x1)}" y2="${Y(f(x1))}" stroke="var(--ink)" stroke-width="3"/></svg>`;
    if (!s.pred) n.forEach((p) => { h += trait(p[0], p[1], f(p[0])); });
    if (s.erreur && s.vrai) s.vrai.forEach((p, i) => { h += trait(p[0], p[1], s.pred[i][1]); });
    info += `<br>${esc(s.y)} = <em>${a.toFixed(2)}</em> × ${esc(s.x)} ${b < 0 ? "−" : "+"} <em>${Math.abs(b).toFixed(1)}</em>`;
  } else if (s.vide) info += "<br>modèle vide : pas encore de droite";
  const pale = s.separe && !s.pred && s.droite ? 0.4 : 1;
  s.train.forEach((p) => { h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="5" fill="var(--fill)" opacity="${s.pred ? 0.3 : 1}"/>`; });
  s.test.forEach((p) => { h += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="5" fill="var(--card)" stroke="var(--hot)" stroke-width="2.5" opacity="${pale}"/>`; });
  if (s.pred) { s.pred.forEach((p) => { h += `<rect x="${X(p[0]) - 4}" y="${Y(p[1]) - 4}" width="8" height="8" fill="var(--hot)"/>`; }); info += `<br><em>■ ${s.pred.length} prédictions</em>`; }
  if (s.erreur) info += ` · ${esc(s.erreur.nom)} <em>${s.erreur.v.toFixed(2)}</em>`;
  el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="Points et modèle">${h}</svg><p class="name">${info}</p>`;
}

/* ---------- Zones de code : Tab décale, Entrée garde le décalage, Ctrl+Entrée exécute ---------- */
function zone(t, cle, gutter, onRun) {
  try { const d = cle && localStorage.getItem(cle); if (d !== null && d !== "") t.value = d; } catch (e) { /* sans mémoire */ }
  syncGutter(t, gutter);
  t.addEventListener("input", () => {
    try { if (cle) localStorage.setItem(cle, t.value); } catch (e) { /* sans mémoire */ }
    syncGutter(t, gutter);
  });
  t.addEventListener("scroll", () => { if (gutter) gutter.scrollTop = t.scrollTop; });
  let sortir = false;
  t.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter" && onRun) { e.preventDefault(); onRun(); return; }
    if (e.key === "Escape") { sortir = true; return; }
    const mettre = (x) => { e.preventDefault(); t.setRangeText(x, t.selectionStart, t.selectionEnd, "end"); t.dispatchEvent(new Event("input")); };
    if (e.key === "Tab" && !e.shiftKey && !sortir) mettre("    ");
    if (e.key === "Enter" && !e.metaKey && !e.ctrlKey && !e.isComposing) {
      const l = t.value.slice(0, t.selectionStart).split("\n").pop();
      mettre("\n" + l.match(/^ */)[0] + (/:\s*$/.test(l) ? "    " : ""));
    }
    sortir = false;
  });
}
async function occupe(b, f) { const t = b.textContent; b.disabled = true; b.textContent = "Calcul en cours…"; const att = setTimeout(() => { b.textContent = "Encore quelques secondes…"; }, 3000); try { await f(); } catch (e) { if (e.message !== "api" && !(e instanceof TypeError)) throw e; } finally { clearTimeout(att); b.disabled = false; b.textContent = t; } }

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
    parts.push(`<button role="tab" id="tab5" class="${fait ? "fait" : ""}" aria-selected="${actif === 5}"><span class="step-num">${fait ? "✓" : 6}</span><span>S'entraîner <small class="soft">${faits}/${nb}</small></span></button>`);
  }
  $("tabs").innerHTML = parts.join('<span class="step-sep" aria-hidden="true"></span>');
  [...$("tabs").querySelectorAll("button")].forEach((b, i) => { b.onclick = () => { choisir(i); b.focus(); }; });
}
function choisir(i) {
  if (actifLecteur) actifLecteur.stop();
  actif = i; onglets();
  document.querySelectorAll(".t").forEach((t, j) => { t.hidden = j !== i; });
}
const suite = (i) => `<button class="suite go">Passer à « ${NOMS[i]} » →</button>`;
const brancher = (el, i) => { const b = el.querySelector(".suite"); if (b) b.onclick = () => { choisir(i); scrollTo(0, 0); }; };

const lu = (c, i) => (c.valeurs ? String(c.valeurs[+$("cur" + i).value]) : (+$("cur" + i).value).toFixed(c.decimales));
const motif = (c) => new RegExp((c.avant || c.nom + "=").replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "([\\d.]+)");
async function etapeComprendre() {
  const el = $("comprendre"), cs = L.curseurs || [];
  el.innerHTML = cs.map((c, i) => {
    const v = L.code.match(motif(c))[1];
    return `<label class="card sl" for="cur${i}"><span><b class="name">${esc(c.nom)}</b> <span class="soft">${esc(c.aide)}</span></span><output id="val${i}">${v}</output><input type="range" id="cur${i}" min="${c.valeurs ? 0 : c.min}" max="${c.valeurs ? c.valeurs.length - 1 : c.max}" step="${c.valeurs ? 1 : c.pas}" value="${c.valeurs ? c.valeurs.indexOf(+v) : v}"></label>`;
  }).join("") + `<div class="lect"><div class="card soft" role="status">${esc(L.attente || "Python exécute le code…")}</div></div>`;
  const d = L.dessin ? { ...L.dessin, ligneAjout: L.code.split("\n").findIndex((l) => l.trim().startsWith(L.dessin.total + " = " + L.dessin.total)) + 1 } : null;
  let tour = 0;
  const jouer = async (depart) => {
    const moi = ++tour, lecon = L;
    const code = cs.reduce((t, c, i) => t.replace(motif(c), (c.avant || c.nom + "=") + lu(c, i)), L.code);
    const t = await api("executer", { code });
    if (moi !== tour || lecon !== L) return;
    lecteur(el.querySelector(".lect"), code, t, { explications: L.explications, dessin: d, plante: L.plante, depart, fin: () => reussir(0).catch(() => {}) });
  };
  cs.forEach((c, i) => {
    $("cur" + i).oninput = () => { $("val" + i).textContent = lu(c, i); };
    $("cur" + i).onchange = () => jouer(c.ligne).catch(() => {});
  });
  await jouer(0);
}
function etapeDeviner() {
  let n = 0; const el = $("deviner");
  const montrer = () => {
    const q = L.deviner[n];
    el.innerHTML = `<div class="row" style="justify-content:space-between"><span class="badge badge-pri">Question ${n + 1} sur ${L.deviner.length}</span><span class="soft petit">${L.deviner.map((_, i) => (i === n ? "●" : "○")).join(" ")}</span></div>
      <h2>${esc(q.question)}</h2><p class="soft">${esc(q.avant)}</p>
      <div class="card code-card" style="background:var(--bg)"><div class="code">${q.ligne.includes("\n") ? `<pre class="brut" style="border:0;margin:0">${esc(q.ligne)}</pre>` : `<div class="on">${esc(q.ligne)}</div>`}</div></div>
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
  el.innerHTML = `<div class="card stack"><h2>Remplis les trous</h2><p class="soft">${esc(c.consigne)}</p><div class="card code-card" style="background:var(--bg)"><div class="code">${c.code.split("\n").map((l) => `<div>${esc(l).replace(/___/g, () => { i++; return `<input class="blank" id="trou${i}" aria-label="Trou ${i}" autocomplete="off" autocapitalize="off" spellcheck="false">`; })}</div>`).join("")}</div></div><div class="row"><button class="go">Vérifier mes réponses</button></div><p class="msg verdict-box" role="status"></p><div class="row apres"></div></div><div class="res"></div>`;
  const champs = [...el.querySelectorAll(".blank")], b = el.querySelector(".go");
  champs.forEach((x) => x.addEventListener("keydown", (e) => { if (e.key === "Enter") b.click(); }));
  b.onclick = () => occupe(b, async () => {
    const m = el.querySelector(".msg"), v = champs.map((x) => x.value.trim());
    const faux = c.trous.findIndex((t, j) => !t.ok.includes(v[j]));
    if (faux >= 0) { m.className = "msg verdict-box non"; m.textContent = c.trous[faux].indice; champs[faux].focus(); return; }
    let j = 0; const code = c.code.replace(/___/g, () => v[j++]);
    const t = await api("executer", { code });
    m.className = "msg verdict-box oui"; m.textContent = c.bravo;
    lecteur(el.querySelector(".res"), code, t);
    el.querySelector(".apres").innerHTML = suite(3); brancher(el, 3);
    await reussir(2);
  });
}

/* Split-pane éditeur : consigne + éditeur numéroté à gauche, verdict + lecteur à droite */
function editeur(el, cfg) {
  el.innerHTML = `<div class="workspace">
    <div class="stack" style="align-content:start">
      <div class="card stack">
        <div class="row" style="justify-content:space-between;align-items:flex-start">
          <h2>${esc(cfg.titre)}</h2>
          <span class="badge badge-pri">⌘ / Ctrl + ↵</span>
        </div>
        <p class="consigne soft">${esc(cfg.consigne)}</p>
        ${cfg.objectifs ? `<ul class="buts">${cfg.objectifs.map((o) => `<li data-o="${esc(o[0])}"><span class="coche" aria-hidden="true"></span><span><code>${esc(o[0])}</code> ${esc(o[1])}</span></li>`).join("")}</ul>` : ""}
      </div>
      <div class="card editor-card">
        <div class="editor-head">
          <span class="editor-title"><span class="dot"></span>${L.langage === "sql" ? "Requête SQL" : "Éditeur Python"}</span>
          ${cfg.code ? '<button type="button" class="remettre btn-soft">Réinitialiser</button>' : '<span class="soft petit">Tab = 4 espaces</span>'}
        </div>
        <div class="code-input-wrap">
          <div class="gutter" aria-hidden="true"></div>
          <textarea id="${cfg.id}" spellcheck="false" autocapitalize="off" aria-label="Ton code"></textarea>
        </div>
        <div class="editor-foot">
          <div class="row">
            <button class="go">Vérifier le code</button>
            ${cfg.indices ? '<button type="button" class="indice">Un indice</button>' : ""}
          </div>
          <span class="soft petit">Enregistré</span>
        </div>
      </div>
      <p class="aide card soft petit" role="status" hidden></p>
    </div>
    <div class="stack" style="align-content:start">
      <p class="msg verdict-box" role="status"></p>
      <div class="row apres"></div>
      <div class="res"><div class="card empty-res"><span class="empty-ico" aria-hidden="true">▶</span><div><b>Prêt à vérifier</b><p class="soft petit">Le verdict, les erreurs en français et le détail pas à pas s'afficheront ici.</p></div></div></div>
    </div>
  </div>`;
  const t = el.querySelector("textarea"), gutter = el.querySelector(".gutter"), b = el.querySelector(".go"), m = el.querySelector(".msg"), aide = el.querySelector(".aide");
  t.value = cfg.code || "";
  const exec = () => b.click();
  zone(t, cfg.cle, gutter, exec);
  if (cfg.vide) { t.value = ""; syncGutter(t, gutter); }
  if (cfg.code) el.querySelector(".remettre").onclick = () => { t.value = cfg.code; t.dispatchEvent(new Event("input")); };
  let n = 0, rates = 0;
  if (cfg.indices) el.querySelector(".indice").onclick = () => { aide.hidden = false; aide.textContent = cfg.indices[n]; n = Math.min(n + 1, cfg.indices.length - 1); };
  b.onclick = () => occupe(b, async () => {
    const code = t.value.replace(/\s+$/, "");
    if (!code) { m.className = "msg verdict-box non"; m.textContent = "Écris d'abord ton code."; t.focus(); return; }
    const r = await api("corriger", { code, lecon: L.id, partie: cfg.partie, numero: cfg.numero || 0 });
    m.className = "msg verdict-box " + (r.verdict.ok ? "oui" : "non"); m.textContent = (r.verdict.ok ? "✓ " : "") + r.verdict.t;
    syncGutter(t, gutter, r.erreur ? r.erreur.ligne : null);
    el.querySelectorAll(".buts li").forEach((x) => { const o = !!(r.objectifs || {})[x.dataset.o]; x.classList.toggle("ok", o); x.querySelector(".coche").textContent = o ? "✓" : ""; });
    el.querySelector(".apres").innerHTML = "";
    lecteur(el.querySelector(".res"), code, r, { compact: true });
    if (r.verdict.ok) await cfg.ok(el.querySelector(".apres"));
    else if (cfg.rate) cfg.rate(el.querySelector(".apres"), ++rates);
  });
}

function etapeReparer() {
  const el = $("reparer"); let n = 0;
  const montrer = () => editeur(el, {
    id: "reparer" + n, titre: `Répare ce code (${n + 1} sur ${L.reparer.length})`, consigne: L.reparer[n].consigne, code: L.reparer[n].code, partie: "reparer", numero: n, cle: `ap-${L.id}-reparer-${n}`,
    ok: async (a) => {
      if (n < L.reparer.length - 1) { a.innerHTML = '<button class="go">Code suivant →</button>'; a.firstChild.onclick = () => { n++; montrer(); }; }
      else { a.innerHTML = suite(4); brancher(a, 4); await reussir(3); }
    },
  });
  montrer();
}
function etapeEcrire() {
  const x = L.ecrire;
  editeur($("ecrire"), {
    id: "ecrirecode", titre: x.titre || (aRevoir ? "Révision : réécris-le de mémoire" : "À toi, depuis une page vide"), consigne: x.consigne, indices: x.indices, code: x.code, objectifs: x.objectifs, partie: "ecrire", cle: `ap-${L.id}-ecrire`, vide: aRevoir,
    ok: async (a) => {
      await reussir(4);
      const s = aFaire(await api("parcours"), L.module);
      a.innerHTML = ((L.exercices || []).length ? '<button class="go" data-n="2">S\'entraîner : ' + L.exercices.length + ' exercices</button>' : "") + (s ? `<button class="go" data-n="1">${s.a_revoir ? "Réviser" : "Suivant"} : ${tit(s.titre)}</button>` : "") + '<button data-n="0">Voir mon parcours</button>';
      a.querySelectorAll("button").forEach((b) => { b.onclick = () => (b.dataset.n === "2" ? (choisir(5), scrollTo(0, 0)) : b.dataset.n === "1" ? lancerLecon(s) : aller("parcours")); });
    },
  });
}

let exo = 0;
function etapeExos() {
  const X = L.exercices || [];
  if (!X.length) { $("exos").innerHTML = ""; return; }
  const libre = X.findIndex((x, i) => L.exos[i] !== "ok");
  exo = libre < 0 ? 0 : libre;
  $("exos").innerHTML = '<div class="card stack" id="exoliste" style="gap:10px"></div><div id="exoun" class="stack"></div>';
  ouvrirExo(exo);
}
function listeExos() {
  const X = L.exercices, niveaux = [...new Set(X.map((x) => x.niveau))];
  $("exoliste").innerHTML = `<div class="row" style="justify-content:space-between"><p class="soft petit">${L.type === "projet" ? "Réponds à toutes les questions pour terminer le projet." : "Du plus facile au plus difficile. Tu peux en sauter. Ils ne bloquent pas la suite."}</p>${Object.values(L.exos).includes("vu") ? '<span class="badge badge-warn">En pointillés : solution vue</span>' : ""}</div><div class="exos">${niveaux.map((v) => `<div><p class="soft petit">${esc(v)}</p><div class="row">${X.map((x, i) => (x.niveau === v ? `<button data-e="${i}" class="num ${L.exos[i] || ""}" aria-current="${i === exo}" aria-label="Exercice ${i + 1}${L.exos[i] === "ok" ? ", réussi" : L.exos[i] ? ", à refaire" : ""}">${L.exos[i] === "ok" ? "✓ " : L.exos[i] === "vu" ? "• " : ""}${i + 1}</button>` : "")).join("")}</div></div>`).join("")}</div>`;
  $("exoliste").querySelectorAll("[data-e]").forEach((b) => { b.onclick = () => ouvrirExo(+b.dataset.e); });
}
function ouvrirExo(i) {
  const x = L.exercices[i], el = $("exoun"), dernier = i === L.exercices.length - 1;
  exo = i; listeExos();
  const noter = async (reussi) => { L.exos = await api("exo", { lecon: L.id, numero: i, reussi }); listeExos(); onglets(); if (L.type === "projet" && L.exercices.every((_, z) => L.exos[z] === "ok")) await reussir(4); };
  const solution = () => `<div class="card solution"><p><b>Une solution</b></p><pre class="brut">${esc(x.solution)}</pre><p class="soft petit">${esc(x.pourquoi)}</p></div>`;
  const suivant = (a) => { const b = a.querySelector(".exosuiv"); if (b) b.onclick = () => { ouvrirExo(i + 1); $("exoliste").scrollIntoView({ behavior: "smooth" }); }; };
  editeur(el, {
    id: "exocode", titre: `${x.n}. ${x.titre}`, consigne: x.consigne, indices: x.indice ? [x.indice] : null, code: x.code, partie: "exos", numero: i, cle: `ap-${L.id}-exo${i}`,
    ok: async (a) => {
      await noter(true);
      a.innerHTML = solution() + (dernier ? `<p class="soft petit">C'était ${L.type === "projet" ? "la dernière question du projet" : "le dernier exercice de cette leçon"}.</p>` : '<button class="go exosuiv">Exercice suivant →</button>');
      suivant(a);
    },
    rate: (a, n) => {
      if (n < 2) return;
      a.innerHTML = '<button class="voir">Voir une solution</button>' + (dernier ? "" : '<button class="exosuiv">Passer au suivant</button>');
      suivant(a);
      a.querySelector(".voir").onclick = async () => { await noter(false); a.innerHTML = solution() + '<p class="soft petit">Lis-la, ferme-la en changeant d\'exercice, puis reviens l\'écrire sans regarder.</p>'; };
    },
  });
}

/* ---------- Écrans ---------- */
const aFaire = (p, module) => p.find((l) => l.a_revoir) || p.find((l) => l.a_son_tour && l.module === module) || p.find((l) => l.a_son_tour);
let debut = null;
function lancerLecon(l) {
  L = null;
  debut = [l.id, l.a_revoir ? 4 : Math.max(0, [0, 1, 2, 3, 4].findIndex((i) => !l.etapes.includes(i)))];
  aller("lecon");
}
function majBadgeRevoir(p) {
  const nb = p.filter((l) => l.a_revoir).length;
  const el = $("nav-revoir");
  el.textContent = nb;
  el.hidden = !nb;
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
  $("crumb").innerHTML = `<button type="button" class="btn-soft" id="crumb-back">← Parcours</button><span>/</span><span>${esc(L.module)}</span>${L.etape ? `<span>/</span><span>Étape ${L.etape}</span>` : ""}`;
  $("crumb-back").onclick = () => aller("parcours");
  const prevL = p.slice(0, idx).reverse().find((y) => y.existe);
  const nextL = p.slice(idx + 1).find((y) => y.existe);
  $("btn-prev-lecon").disabled = !prevL;
  $("btn-next-lecon").disabled = !nextL;
  $("btn-prev-lecon").onclick = () => prevL && lancerLecon(prevL);
  $("btn-next-lecon").onclick = () => nextL && lancerLecon(nextL);

  $("titre").innerHTML = tit(L.titre);
  $("intro").textContent = L.intro;
  $("lecon-badge").textContent = `${x.sujet} · Leçon ${L.numero}`;
  $("reperes").innerHTML = `<div class="repere-box"><b>Tu sais déjà</b><span class="soft">${esc(L.deja)}</span></div><div class="repere-box"><b>Tu vas apprendre</b><span class="soft">${esc(L.nouveau)}</span></div>`;
  const neuve = !etapes.length;          // une leçon jamais ouverte montre ses repères : ils la relient aux précédentes
  $("reperes").hidden = !neuve;
  $("btn-reperes").setAttribute("aria-expanded", String(neuve));
  if (L.tables) {
    $("btn-tables").hidden = false;
    $("tables-panel").innerHTML = `<div class="jointure">${L.tables.map((t) => `<div class="tab"><table><caption><b>${esc(t.nom)}</b> · ${t.rows.length} lignes</caption><thead><tr>${t.cols.map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${t.rows.map((r) => `<tr>${r.map((v) => `<td${v === "NULL" ? ' class="trou"' : ""}>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`).join("")}</div>`;
    $("tables-panel").hidden = true;
  } else {
    $("btn-tables").hidden = true;
    $("tables-panel").hidden = true;
  }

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
function renderParcoursListe(p, s) {
  const q = ($("recherche").value || "").trim().toLowerCase();
  const filtres = [
    ["all", "Toutes"],
    ["revoir", `À revoir (${p.filter((l) => l.a_revoir).length})`],
    ["ouverte", "En cours"],
    ["faite", "Terminées"],
  ];
  $("filtres").innerHTML = filtres.map(([id, lbl]) => `<button type="button" role="tab" data-f="${id}" aria-selected="${filtreStatut === id}">${lbl}</button>`).join("");
  $("filtres").querySelectorAll("button").forEach((b) => { b.onclick = () => { filtreStatut = b.dataset.f; renderParcoursListe(p, s); }; });

  const mods = [...new Set(p.map((l) => l.module))];
  $("modules-grid").innerHTML = mods.map((m, i) => {
    const ls = p.filter((l) => l.module === m), f = ls.filter((l) => l.faite).length, dis = ls.filter((l) => l.existe).length || 1;
    const rev = ls.filter((l) => l.a_revoir).length;
    return `<button type="button" class="mod-card ${filtreModule === m ? "active" : ""}" style="--c:${MOD_COLORS[i % 4]}" data-m="${esc(m)}">
      <div class="mod-top"><span class="mod-dot"></span><span class="soft petit">${f} / ${ls.length}${rev ? ` · <b style="color:var(--warn)">${rev} à revoir</b>` : ""}</span></div>
      <b>${esc(m)}</b>
      <span class="soft petit">${ls[0].conseil ? "Conseillé après " + esc(ls[0].conseil) : i === 0 ? "Point de départ idéal" : "Aucun prérequis"}</span>
      <div class="av"><span style="width:${(f / dis) * 100}%"></span></div>
    </button>`;
  }).join("");
  $("modules-grid").querySelectorAll("button").forEach((b) => { b.onclick = () => { filtreModule = filtreModule === b.dataset.m ? "all" : b.dataset.m; renderParcoursListe(p, s); }; });

  const filtrer = (l) => {
    if (filtreModule !== "all" && l.module !== filtreModule) return false;
    if (filtreStatut === "revoir" && !l.a_revoir) return false;
    if (filtreStatut === "ouverte" && l.statut !== "ouverte") return false;
    if (filtreStatut === "faite" && l.statut !== "faite") return false;
    if (q && !(l.titre + " " + l.sujet + " " + l.module + " " + (l.etape_titre || "")).toLowerCase().includes(q)) return false;
    return true;
  };
  const ligne = (l) => {
    const n = l.etapes.length, projet = l.sujet === "Mini-projet" || l.sujet === "Projet";
    const info = (n && n < 5 && !projet ? ` · ${n}/5 étapes` : "") + (l.exercices ? ` · ${l.exercices_faits}/${l.exercices} exos` : "") + (l.prochaine && !l.a_revoir ? ` · à revoir ${jour(l.prochaine)}` : "");
    const badge = l.a_revoir ? ' <span class="badge badge-warn">À revoir</span>' : "";
    const b = l.a_revoir ? `<button class="revoir-btn" data-l="${l.id}">Réviser</button>` : { faite: `<button data-l="${l.id}">Refaire</button>`, ouverte: `<button class="go" data-l="${l.id}">Ouvrir</button>`, verrouillee: `<button class="quand" data-l="${l.id}">Ouvrir quand même</button>`, avenir: '<span class="st soft">À venir</span>' }[l.statut];
    return `<li class="${l.statut}"><span class="rond">${l.statut === "faite" ? "✓" : l.numero}</span><div><b>${tit(l.titre)}</b>${badge}<br><span class="soft petit">${esc(l.sujet)}${info}${l.statut === "verrouillee" ? " · verrouillée" : ""}</span></div>${b}</li>`;
  };
  const html = mods.map((m, i) => {
    const ls = p.filter((l) => l.module === m && filtrer(l));
    if (!ls.length) return "";
    const allM = p.filter((l) => l.module === m), f = allM.filter((l) => l.faite).length;
    const ets = [...new Set(ls.map((l) => l.etape))], mien = allM.find((l) => l.a_son_tour);
    const ici = (ls.find((l) => s && l.id === s.id) || ls.find((l) => l.statut === "ouverte") || ls[0]).etape;
    const forceOpen = filtreStatut !== "all" || filtreModule !== "all" || q;
    return `<div class="mod-group">
      <div class="mod-group-head">
        <h2><span class="mod-dot" style="--c:${MOD_COLORS[i % 4]}"></span>${esc(m)}</h2>
        <div class="row"><span class="soft petit">${f} sur ${allM.length} faites</span>${mien && (!s || mien.id !== s.id) ? `<button class="btn-soft" data-l="${mien.id}">${mien.etapes.length ? "Continuer" : "Commencer"}</button>` : ""}</div>
      </div>
      ${ets.map((e) => {
        const x = ls.filter((l) => l.etape === e), o = `<ol class="liste">${x.map(ligne).join("")}</ol>`;
        return e ? `<details ${forceOpen || e === ici ? "open" : ""}><summary><b>Étape ${e} : ${esc(x[0].etape_titre)}</b><span class="soft">${x.filter((l) => l.faite).length} sur ${x.length}</span></summary><p class="soft petit">${esc(x[0].but)}</p>${o}</details>` : o;
      }).join("")}
    </div>`;
  }).filter(Boolean).join("");
  $("list").innerHTML = html || '<p class="soft petit" style="padding:28px;text-align:center">Aucune leçon ne correspond à ce filtre.</p>';
  document.querySelectorAll("[data-l]").forEach((b) => { b.onclick = () => { const l = p.find((x) => x.id === +b.dataset.l); lancerLecon(l); }; });
}

async function ouvrirParcours() {
  const p = await api("parcours"), s = aFaire(p);
  parcoursCache = p;
  majBadgeRevoir(p);
  const faits = p.filter((l) => l.faite).length, totalEx = p.filter((l) => l.existe).length;
  const revCount = p.filter((l) => l.a_revoir).length;
  const exoFaits = p.reduce((a, l) => a + (l.exercices_faits || 0), 0), exoTotal = p.reduce((a, l) => a + (l.exercices || 0), 0);
  const prochain = p.find((l) => !l.faite && l.existe && (l.sujet === "Mini-projet" || l.sujet === "Projet"));

  $("suite").innerHTML = s
    ? `<div class="hero-body">
        <div class="row"><span class="badge ${s.a_revoir ? "badge-warn" : "badge-pri"}">${s.a_revoir ? "● À revoir aujourd'hui" : s.etapes.length ? "● En cours" : "Ta prochaine leçon"}</span><span class="soft petit">${esc(s.module)}${s.etape ? ` · Étape ${s.etape}` : ""}</span></div>
        <h1>${tit(s.titre)}</h1>
        <p class="soft">${esc(s.sujet)}${s.etapes.length ? ` · ${s.etapes.length} étape${s.etapes.length > 1 ? "s" : ""} sur 5` : ""}</p>
      </div>
      <div class="hero-actions"><button class="go" id="continuer">${s.a_revoir ? "Réviser maintenant →" : s.etapes.length ? "Continuer →" : "Commencer →"}</button></div>`
    : '<div class="hero-body"><h1>Tu es à jour</h1><p class="soft">Tu as fini toutes les leçons ouvertes. Les suivantes arrivent.</p></div>';
  if (s) $("continuer").onclick = () => lancerLecon(s);

  $("kpis").innerHTML = `
    <div class="card kpi"><span class="kpi-label">Leçons maîtrisées</span><div class="kpi-val"><strong>${faits}</strong><span>/ ${totalEx}</span></div><div class="av"><span style="width:${(faits / Math.max(1, totalEx)) * 100}%"></span></div></div>
    <div class="card kpi"><span class="kpi-label">À revoir aujourd'hui</span><div class="kpi-val"><strong style="color:${revCount ? "var(--warn)" : "var(--ok)"}">${revCount}</strong><span>${revCount > 1 ? "leçons" : "leçon"}</span></div><span class="soft petit">${revCount ? "Révision espacée prête" : "Aucune révision en retard"}</span></div>
    <div class="card kpi"><span class="kpi-label">Exercices réussis</span><div class="kpi-val"><strong>${exoFaits}</strong><span>/ ${exoTotal}</span></div><div class="av" style="--c:var(--ok)"><span style="width:${(exoFaits / Math.max(1, exoTotal)) * 100}%"></span></div></div>
    <div class="card kpi"><span class="kpi-label">Prochain projet</span><b style="font-size:14px">${prochain ? tit(prochain.titre) : "Tous terminés ✓"}</b><span class="soft petit">${prochain ? esc(prochain.module) : ""}</span></div>`;

  renderParcoursListe(p, s);
}

/* ---------- Navigation & événements globaux ---------- */
const VUES = ["parcours", "lecon", "moncode"];
function aller(v) { if (location.hash === "#" + v) montrerVue(); else location.hash = v; }
async function montrerVue() {
  if (actifLecteur) actifLecteur.stop();
  const h = location.hash.slice(1), v = VUES.includes(h) ? h : "parcours";
  VUES.forEach((x) => { $("v-" + x).hidden = x !== v; });
  document.querySelectorAll("#nav button").forEach((b) => (b.dataset.v === v ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current")));
  scrollTo(0, 0);
  try { if (v === "parcours") await ouvrirParcours(); if (v === "lecon" && !L) await ouvrirLecon(); } catch (e) { if (e.message !== "api" && !(e instanceof TypeError)) throw e; }
}
document.querySelectorAll("#nav button").forEach((b) => { b.onclick = () => aller(b.dataset.v); });
addEventListener("hashchange", montrerVue);
$("recherche").addEventListener("input", () => parcoursCache.length && renderParcoursListe(parcoursCache, aFaire(parcoursCache)));

$("btn-reperes").onclick = () => {
  const h = !$("reperes").hidden;
  $("reperes").hidden = h;
  $("btn-reperes").setAttribute("aria-expanded", String(!h));
};
$("btn-tables").onclick = () => { $("tables-panel").hidden = !$("tables-panel").hidden; };
$("btn-shortcuts").onclick = () => { $("modal-shortcuts").hidden = false; };
$("close-shortcuts").onclick = () => { $("modal-shortcuts").hidden = true; };
$("modal-shortcuts").onclick = (e) => { if (e.target === $("modal-shortcuts")) $("modal-shortcuts").hidden = true; };

addEventListener("keydown", (e) => {
  if (e.key === "Escape") { $("modal-shortcuts").hidden = true; return; }
  if (["TEXTAREA", "INPUT"].includes(e.target.tagName)) return;
  if (e.key === "?") $("modal-shortcuts").hidden = false;
  if (!$("v-lecon").hidden && actif === 0 && actifLecteur) {
    if (e.key === "ArrowRight") actifLecteur.next();
    if (e.key === "ArrowLeft") actifLecteur.prev();
  }
});

/* ---------- Bac à sable (Mon code) ---------- */
const SNIPS = {
  for: 'villes = ["Reims", "Lille", "Reims"]\nn = 0\nfor ville in villes:\n    if ville == "Reims":\n        n = n + 1\nprint(n)',
  pandas: 'import pandas as pd\ndf = pd.read_csv("donnees/retards.csv")\nprint(df.head())',
  sql: 'SELECT c.ville, ROUND(AVG(l.retard), 1) AS retard_moyen\nFROM livraisons l\nJOIN clients c ON l.client_id = c.id\nGROUP BY c.ville\nORDER BY retard_moyen DESC;',
};
$("libre").value = SNIPS.for;
const runLibre = () => occupe($("librego"), async () => {
  const code = $("libre").value.replace(/\s+$/, "");
  const r = await api("executer", { code });
  syncGutter($("libre"), $("libre-gutter"), r.erreur ? r.erreur.ligne : null);
  lecteur($("libreres"), code, r, { compact: true });
});
zone($("libre"), "ap-libre", $("libre-gutter"), runLibre);
$("librego").onclick = runLibre;
$("libre-clear").onclick = () => { $("libre").value = ""; $("libre").dispatchEvent(new Event("input")); $("libre").focus(); };
document.querySelectorAll("[data-snip]").forEach((b) => {
  b.onclick = () => {
    $("libre").value = SNIPS[b.dataset.snip];
    $("libre").dispatchEvent(new Event("input"));
    $("libre-mode").textContent = b.dataset.snip === "sql" ? "SQL DuckDB · clients, chauffeurs, livraisons" : "Python · SQL auto-détecté";
  };
});

montrerVue();
