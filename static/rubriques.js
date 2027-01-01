"use strict";
/* Les rubriques de lecture : Cours, Simulateurs, Aide-mémoire.
   Même mise en page que le parcours : une liste à gauche, la page au centre, un sommaire à droite.
   Utilise $, esc, tit, icone, aller, lancerLecon et parcoursCache, définis dans app.js. */

const memoire = {
  lire(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  ecrire(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* sans mémoire */ } },
};
const douxScroll = () => (matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth");
const tex = (t, bloc) => {
  try { return window.katex ? katex.renderToString(t, { displayMode: !!bloc, throwOnError: false, strict: false }) : esc(t); } catch (e) { return esc(t); }
};
/* Un texte avec des formules entre $…$ dans la phrase */
const texte = (s) => String(s).split(/(\$[^$]+\$)/).map((x) => (x.startsWith("$") && x.endsWith("$") && x.length > 2 ? tex(x.slice(1, -1)) : esc(x))).join("");
async function ouvrirLeconParId(id) {
  let p = parcoursCache;
  if (!p || !p.length) { p = await api("parcours"); parcoursCache = p; }
  const l = p.find((x) => x.id === id);
  if (l) lancerLecon(l);
}
/* Un sommaire qui suit la lecture : la section à l'écran est soulignée */
const sommaires = {};
function suivreSommaire(nom, toc, sections) {
  if (sommaires[nom]) sommaires[nom].disconnect();
  const marquer = (id) => toc.querySelectorAll("a[data-cible]").forEach((a) => a.classList.toggle("ici", a.dataset.cible === id));
  if (sections[0]) marquer(sections[0].id);
  sommaires[nom] = new IntersectionObserver((es) => {
    const v = es.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
    if (v) marquer(v.target.id);
  }, { rootMargin: "-80px 0px -60% 0px" });
  sections.forEach((s) => sommaires[nom].observe(s));
  toc.querySelectorAll("a[data-cible]").forEach((a) => {
    a.onclick = (ev) => { ev.preventDefault(); const s = document.getElementById(a.dataset.cible); if (s) s.scrollIntoView({ behavior: douxScroll(), block: "start" }); };
  });
}
/* Sur téléphone la liste devient une rangée qui défile : on y amène l'élément ouvert */
const centrerActif = (nav) => { const a = nav.querySelector('[aria-current="true"]'); if (a && nav.scrollWidth > nav.clientWidth) nav.scrollLeft = a.offsetLeft - (nav.clientWidth - a.offsetWidth) / 2; };
const listeGauche = (groupes, actif, attr) => groupes.map(([g, items]) => `<div class="docs-label">${esc(g)}</div>` + items.map((x) =>
  `<button type="button" class="docs-mod" ${attr}="${esc(x.id)}"${x.id === actif ? ' aria-current="true"' : ""}>${x.ico ? icone(x.ico, x.c) : ""}<span class="nm">${esc(x.titre)}</span>${x.n ? `<span class="n">${esc(x.n)}</span>` : ""}</button>`).join("")).join("");

/* ------------------------------------------------------------------ les schémas des cours */
const C = { ink: "var(--ink)", soft: "var(--soft)", line: "var(--line)", g1: "var(--g1)", hot: "var(--hot)", g3: "var(--g3)", g2: "var(--g2)" };
const gauss = (x, m, s) => Math.exp(-((x - m) ** 2) / (2 * s * s));
function courbe(f, x0, x1, X, Y, pas = 120) {
  let d = "";
  for (let i = 0; i <= pas; i++) { const x = x0 + ((x1 - x0) * i) / pas; d += (i ? "L" : "M") + X(x).toFixed(1) + " " + Y(f(x)).toFixed(1); }
  return d;
}
const svgFig = (w, h, label, corps) => `<svg role="img" aria-label="${esc(label)}" viewBox="0 0 ${w} ${h}" width="100%" class="fig-svg">${corps}</svg>`;
const txt = (x, y, s, c = C.soft, a = "middle", t = 13) => `<text x="${x}" y="${y}" text-anchor="${a}" font-size="${t}" fill="${c}" font-family="var(--sans)">${esc(s)}</text>`;
const FIGURES = {
  "cloche-ic": () => {
    const X = (x) => 40 + ((x + 3.2) / 6.4) * 640, Y = (y) => 170 - y * 140;
    const zone = courbe((x) => gauss(x, 0, 1), -1.96, 1.96, X, Y) + `L${X(1.96)} 170 L${X(-1.96)} 170 Z`;
    return svgFig(720, 205, "Courbe en cloche ; la zone centrale de 95 % va de 10,1 à 14,7 minutes autour de 12,4",
      `<path d="${zone}" fill="${C.g1}" fill-opacity=".15"/><path d="${courbe((x) => gauss(x, 0, 1), -3.2, 3.2, X, Y)}" fill="none" stroke="${C.ink}" stroke-width="2"/>
      <line x1="${X(-1.96)}" y1="170" x2="${X(-1.96)}" y2="${Y(gauss(1.96, 0, 1))}" stroke="${C.g1}" stroke-width="2"/><line x1="${X(1.96)}" y1="170" x2="${X(1.96)}" y2="${Y(gauss(1.96, 0, 1))}" stroke="${C.g1}" stroke-width="2"/>
      <line x1="${X(0)}" y1="170" x2="${X(0)}" y2="30" stroke="${C.hot}" stroke-dasharray="4 4" stroke-width="1.5"/><line x1="30" y1="170" x2="690" y2="170" stroke="${C.line}" stroke-width="1.5"/>
      ${txt(X(0), 195, "x̄ = 12,4", C.hot)}${txt(X(-1.96), 195, "10,1", C.g1)}${txt(X(1.96), 195, "14,7", C.g1)}${txt(X(0), 115, "95 % des cas", C.g1, "middle", 14)}`);
  },
  "cloche-689599": () => {
    const X = (x) => 40 + ((x + 3.4) / 6.8) * 640, Y = (y) => 170 - y * 140, f = (x) => gauss(x, 0, 1);
    const bande = (a, b, o) => `<path d="${courbe(f, a, b, X, Y)}L${X(b)} 170 L${X(a)} 170 Z" fill="${C.g1}" fill-opacity="${o}"/>`;
    return svgFig(720, 210, "Loi normale : 68 % à un écart-type, 95 % à deux, 99,7 % à trois",
      bande(-3, 3, ".08") + bande(-2, 2, ".12") + bande(-1, 1, ".18") + `<path d="${courbe(f, -3.4, 3.4, X, Y)}" fill="none" stroke="${C.ink}" stroke-width="2"/><line x1="30" y1="170" x2="690" y2="170" stroke="${C.line}" stroke-width="1.5"/>` +
      [-3, -2, -1, 0, 1, 2, 3].map((k) => txt(X(k), 192, k ? (k > 0 ? "+" : "−") + Math.abs(k) + "σ" : "μ")).join("") + txt(X(0), 120, "68 %", C.g1, "middle", 14) + txt(X(1.5), 150, "95 %", C.g1) + txt(X(2.5), 162, "99,7 %", C.g1, "middle", 11));
  },
  "tcl": () => {
    const panneau = (k, n) => {
      const ox = 20 + k * 236, B = 22, K = 30, base = []; for (let i = 0; i < K; i++) base.push(Math.exp(-i / 5));
      const s0 = base.reduce((a, b) => a + b); let d = base.map((v) => v / s0); const b0 = d.slice();
      for (let r = 1; r < n; r++) { const o = new Array(d.length + K - 1).fill(0); for (let a = 0; a < d.length; a++) for (let b = 0; b < K; b++) o[a + b] += d[a] * b0[b]; d = o; }
      const bins = new Array(B).fill(0); d.forEach((p, s) => { bins[Math.min(B - 1, Math.floor(((s + 0.5) / (n * K)) * B))] += p; });
      const m = Math.max(...bins), w = 200 / B;
      return bins.map((p, i) => `<rect x="${(ox + i * w).toFixed(1)}" y="${(150 - (p / m) * 120).toFixed(1)}" width="${(w - 1.5).toFixed(1)}" height="${((p / m) * 120).toFixed(1)}" fill="${C.g1}" rx="1"/>`).join("") +
        `<line x1="${ox}" y1="150" x2="${ox + 200}" y2="150" stroke="${C.line}"/>` + txt(ox + 100, 175, n === 1 ? "les retards" : `moyennes de ${n}`, C.ink);
    };
    return svgFig(720, 185, "Trois histogrammes : les retards très asymétriques, leurs moyennes par 5, puis par 30, qui forment une cloche", panneau(0, 1) + panneau(1, 5) + panneau(2, 30));
  },
  "pvalue": () => {
    const X = (x) => 40 + ((x + 3.6) / 7.2) * 640, Y = (y) => 160 - y * 130, f = (x) => gauss(x, 0, 1), t = 2.2;
    const queue = (a, b) => `<path d="${courbe(f, a, b, X, Y, 40)}L${X(b)} 160 L${X(a)} 160 Z" fill="${C.hot}" fill-opacity=".3"/>`;
    return svgFig(720, 200, "Loi du test sous H0 ; les deux queues au-delà de la valeur observée forment la p-value",
      queue(t, 3.6) + queue(-3.6, -t) + `<path d="${courbe(f, -3.6, 3.6, X, Y)}" fill="none" stroke="${C.ink}" stroke-width="2"/><line x1="30" y1="160" x2="690" y2="160" stroke="${C.line}" stroke-width="1.5"/>
      <line x1="${X(t)}" y1="160" x2="${X(t)}" y2="50" stroke="${C.hot}" stroke-width="2"/>` + txt(X(t), 42, "écart observé", C.hot) + txt(X(3), 140, "p/2", C.hot) + txt(X(-3), 140, "p/2", C.hot) + txt(X(0), 185, "les écarts possibles si H₀ est vraie"));
  },
  "regression": () => {
    const pts = [[30, 9], [55, 14], [70, 13], [90, 20], [110, 19], [130, 27], [150, 25], [175, 33], [190, 31], [210, 38]];
    const X = (x) => 50 + x * 2.9, Y = (y) => 180 - y * 4, a = 4.2, b = 0.16;
    return svgFig(720, 210, "Nuage de points distance et retard, avec la droite de régression et les résidus en pointillés",
      `<line x1="40" y1="180" x2="700" y2="180" stroke="${C.line}"/><line x1="50" y1="20" x2="50" y2="185" stroke="${C.line}"/>` +
      pts.map(([x, y]) => `<line x1="${X(x)}" y1="${Y(y)}" x2="${X(x)}" y2="${Y(a + b * x)}" stroke="${C.hot}" stroke-dasharray="3 3"/><circle cx="${X(x)}" cy="${Y(y)}" r="5" fill="${C.g3}"/>`).join("") +
      `<line x1="${X(10)}" y1="${Y(a + b * 10)}" x2="${X(220)}" y2="${Y(a + b * 220)}" stroke="${C.g1}" stroke-width="2.5"/>` + txt(375, 204, "distance (km)") + txt(16, 100, "retard", C.soft, "middle", 12));
  },
  "vecteurs": () => svgFig(720, 210, "Deux vecteurs perpendiculaires partant de l'origine, et leur longueur",
    `<defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="${C.g1}"/></marker><marker id="fl2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="${C.g3}"/></marker></defs>
    <line x1="200" y1="180" x2="560" y2="180" stroke="${C.line}"/><line x1="240" y1="200" x2="240" y2="20" stroke="${C.line}"/>
    <line x1="240" y1="180" x2="420" y2="80" stroke="${C.g1}" stroke-width="2.5" marker-end="url(#fl)"/><line x1="240" y1="180" x2="290" y2="90" stroke="${C.g3}" stroke-width="2.5" marker-end="url(#fl2)"/>` +
    txt(440, 76, "x = (3, 2)", C.g1, "start") + txt(296, 84, "w = (−1, 1,5)", C.g3, "start") + txt(470, 140, "‖x‖ = √(3² + 2²) ≈ 3,6", C.soft, "start") + txt(470, 162, "w · x = −3 + 3 = 0 : perpendiculaires", C.soft, "start")),
  "derivee": () => {
    const f = (x) => 0.08 * (x - 6) ** 2 + 1, X = (x) => 60 + x * 50, Y = (y) => 190 - y * 40, x0 = 3, p = 0.16 * (x0 - 6);
    return svgFig(720, 210, "Une courbe en creux et sa tangente au point x = 3, de pente négative",
      `<line x1="40" y1="190" x2="700" y2="190" stroke="${C.line}"/><path d="${courbe(f, 0, 12.5, X, Y)}" fill="none" stroke="${C.ink}" stroke-width="2"/>
      <line x1="${X(x0 - 2.2)}" y1="${Y(f(x0) - 2.2 * p)}" x2="${X(x0 + 2.2)}" y2="${Y(f(x0) + 2.2 * p)}" stroke="${C.hot}" stroke-width="2"/><circle cx="${X(x0)}" cy="${Y(f(x0))}" r="6" fill="${C.hot}"/>
      <circle cx="${X(6)}" cy="${Y(1)}" r="5" fill="${C.g1}"/>` + txt(X(x0) + 16, Y(f(x0)) - 14, "pente = −0,48", C.hot, "start") + txt(X(6), Y(1) + 24, "minimum : pente nulle", C.g1));
  },
  "descente": () => {
    const f = (x) => 0.07 * x * x, X = (x) => 360 + x * 30, Y = (y) => 185 - y * 20;
    const pas = (x0, eta, n) => { const o = []; let x = x0; for (let i = 0; i < n; i++) { o.push(x); x = x - eta * 0.14 * x; } return o; };
    const bon = pas(-10, 2.2, 7), trop = pas(10.5, 13, 5);
    const trace = (v, c) => v.map((x, i) => `<circle cx="${X(x)}" cy="${Y(f(x))}" r="5" fill="${c}"/>${i ? `<line x1="${X(v[i - 1])}" y1="${Y(f(v[i - 1]))}" x2="${X(x)}" y2="${Y(f(x))}" stroke="${c}" stroke-width="1.5" stroke-dasharray="4 3"/>` : ""}`).join("");
    return svgFig(720, 210, "Une erreur en forme de cuvette ; un bon taux descend vers le fond, un taux trop grand rebondit d'un bord à l'autre",
      `<path d="${courbe(f, -11.5, 11.5, X, Y)}" fill="none" stroke="${C.ink}" stroke-width="2"/>${trace(bon, "var(--g1)")}${trace(trop, "var(--hot)")}` + txt(120, 30, "bon taux : on descend", C.g1, "start") + txt(600, 30, "trop grand : ça rebondit", C.hot, "end"));
  },
  "biais-variance": () => {
    const X = (x) => 60 + x * 60, Y = (y) => 185 - y * 32, b = (x) => 4.6 * Math.exp(-x / 2.2) + 0.2, v = (x) => 0.12 * Math.exp(x / 3), t = (x) => b(x) + v(x) + 0.4;
    return svgFig(720, 210, "Le biais baisse et la variance monte avec la complexité ; l'erreur totale forme un U",
      `<line x1="50" y1="185" x2="700" y2="185" stroke="${C.line}"/><path d="${courbe(b, 0.2, 10.6, X, Y)}" fill="none" stroke="${C.g3}" stroke-width="2"/><path d="${courbe(v, 0.2, 10.6, X, Y)}" fill="none" stroke="${C.g2}" stroke-width="2"/><path d="${courbe(t, 0.2, 10.6, X, Y)}" fill="none" stroke="${C.ink}" stroke-width="2.5"/>
      <line x1="${X(4.6)}" y1="185" x2="${X(4.6)}" y2="${Y(t(4.6))}" stroke="${C.g1}" stroke-dasharray="4 4"/>` + txt(X(1), Y(b(1)) - 10, "biais²", C.g3, "start") + txt(X(9.8), Y(v(9.8)) + 20, "variance", C.g2, "end") + txt(X(8.6), Y(t(8.6)) - 10, "erreur totale", C.ink) + txt(X(4.6), 203, "le bon niveau", C.g1) + txt(670, 203, "complexité →", C.soft, "end"));
  },
  "surapprentissage": () => {
    const X = (x) => 60 + x * 60, Y = (y) => 185 - y * 32, tr = (x) => 4.4 * Math.exp(-x / 2.6) + 0.15, te = (x) => 4.4 * Math.exp(-x / 2.6) + 0.55 + 0.05 * x * x;
    return svgFig(720, 210, "L'erreur d'entraînement baisse toujours ; l'erreur de test remonte quand le modèle apprend par cœur",
      `<line x1="50" y1="185" x2="700" y2="185" stroke="${C.line}"/><path d="${courbe(tr, 0.2, 10.6, X, Y)}" fill="none" stroke="${C.g1}" stroke-width="2.5"/><path d="${courbe(te, 0.2, 9.4, X, Y)}" fill="none" stroke="${C.hot}" stroke-width="2.5"/>` +
      txt(X(9.6), Y(tr(9.6)) - 10, "entraînement", C.g1, "end") + txt(X(9), Y(te(9)) - 10, "test", C.hot, "end") + txt(X(1.2), 203, "trop simple", C.soft) + txt(X(4.3), 203, "le bon", C.ink) + txt(X(8.6), 203, "par cœur", C.soft));
  },
  "roc": () => {
    const X = (x) => 230 + x * 260, Y = (y) => 190 - y * 170, r = (x) => 1 - (1 - x) ** 3.2;
    return svgFig(720, 210, "Courbe ROC d'un bon modèle, au-dessus de la diagonale du hasard, avec son aire sous la courbe",
      `<path d="${courbe(r, 0, 1, X, Y)}L${X(1)} ${Y(0)} L${X(0)} ${Y(0)} Z" fill="${C.g1}" fill-opacity=".12"/><rect x="${X(0)}" y="${Y(1)}" width="260" height="170" fill="none" stroke="${C.line}"/>
      <line x1="${X(0)}" y1="${Y(0)}" x2="${X(1)}" y2="${Y(1)}" stroke="${C.soft}" stroke-dasharray="4 4"/><path d="${courbe(r, 0, 1, X, Y)}" fill="none" stroke="${C.g1}" stroke-width="2.5"/>` +
      txt(X(0.6), Y(0.45), "AUC ≈ 0,86", C.g1) + txt(X(0.72), Y(0.62), "hasard", C.soft, "start", 12) + txt(X(0.5), 207, "taux de fausses alertes") + `<text x="${X(0) - 14}" y="${Y(0.5)}" text-anchor="middle" font-size="13" fill="${C.soft}" transform="rotate(-90 ${X(0) - 14} ${Y(0.5)})">rappel</text>`);
  },
  "sigmoide": () => {
    const X = (z) => 60 + ((z + 6) / 12) * 600, Y = (p) => 175 - p * 145, sig = (z) => 1 / (1 + Math.exp(-z));
    const zero = [-5, -4.1, -3.3, -2.6, -1.9, -1.2, -0.4, 0.9], un = [-0.9, 0.4, 1.1, 1.8, 2.5, 3.2, 4.1, 5.1];
    return svgFig(720, 215, "Courbe en S de la sigmoïde, de 0 à 1 ; le seuil de 0,5 coupe là où le score vaut 0",
      `<line x1="60" y1="${Y(0)}" x2="660" y2="${Y(0)}" stroke="${C.line}"/><line x1="60" y1="${Y(1)}" x2="660" y2="${Y(1)}" stroke="${C.line}" stroke-dasharray="2 4"/>` +
      `<line x1="60" y1="${Y(0.5)}" x2="660" y2="${Y(0.5)}" stroke="${C.soft}" stroke-dasharray="5 4"/><line x1="${X(0)}" y1="${Y(0)}" x2="${X(0)}" y2="${Y(1)}" stroke="${C.soft}" stroke-dasharray="5 4"/>` +
      `<path d="${courbe(sig, -6, 6, X, Y, 140)}" fill="none" stroke="${C.ink}" stroke-width="2.5"/>` +
      zero.map((z) => `<circle cx="${X(z)}" cy="${Y(0)}" r="6" fill="${C.g1}"/>`).join("") + un.map((z) => `<circle cx="${X(z)}" cy="${Y(1)}" r="6" fill="${C.hot}"/>`).join("") +
      txt(668, Y(0.5) + 4, "seuil 0,5", C.soft, "start", 12) + txt(54, Y(0) + 4, "0", C.soft, "end", 12) + txt(54, Y(1) + 4, "1", C.soft, "end", 12) +
      txt(80, Y(0) - 12, "à l'heure (y = 0)", C.g1, "start", 12) + txt(640, Y(1) + 22, "en retard (y = 1)", C.hot, "end", 12) + txt(360, 205, "score z = β₀ + β₁x₁ + …") + txt(X(0) + 10, Y(0.12), "z = 0", C.soft, "start", 12));
  },
  "chemin-coefs": () => {
    const b = [3, -2, 1.5, 0.8, -0.5], cols = [C.g1, C.hot, C.g3, C.g2, C.ink];
    const panneau = (x0, titre, f) => {
      const X = (la) => x0 + ((la + 2) / 4) * 290, Y = (v) => 110 - v * 26;
      return `<line x1="${x0}" y1="${Y(0)}" x2="${x0 + 290}" y2="${Y(0)}" stroke="${C.line}"/>` + txt(x0 + 145, 22, titre, C.ink, "middle", 14) +
        b.map((bj, j) => `<path d="${courbe((la) => f(bj, 10 ** la), -2, 2, X, Y, 90)}" fill="none" stroke="${cols[j]}" stroke-width="2"/>`).join("") +
        txt(x0, 205, "α = 0,01", C.soft, "start", 12) + txt(x0 + 145, 205, "α →", C.soft, "middle", 12) + txt(x0 + 290, 205, "α = 100", C.soft, "end", 12);
    };
    return svgFig(720, 215, "Coefficients en fonction de alpha : Ridge les rétrécit doucement, Lasso les met à zéro un par un",
      panneau(30, "Ridge", (bj, a) => bj / (1 + 0.4 * a)) + panneau(400, "Lasso", (bj, a) => Math.sign(bj) * Math.max(0, Math.abs(bj) - 0.04 * a)));
  },
  "arbre": () => {
    const boite = (x, y, t, c = C.ink, fond = "var(--card)") => `<rect x="${x - 66}" y="${y - 15}" width="132" height="30" rx="7" fill="${fond}" stroke="${c}"/>` + txt(x, y + 4.5, t, c, "middle", 12);
    const trait = (x1, y1, x2, y2, t) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${C.line}" stroke-width="1.5"/>` + txt((x1 + x2) / 2 + (x2 < x1 ? -12 : 12), (y1 + y2) / 2, t, C.soft, x2 < x1 ? "end" : "start", 11);
    const r = hasard(12), pts = Array.from({ length: 46 }, () => [r() * 250, r() * 15]);
    const X = (d) => 420 + (d / 250) * 270, Y = (a) => 190 - (a / 15) * 165, panne = (d, a) => d > 120 && a > 8;
    const points = pts.map(([d, a]) => { const p = panne(d, a) ? r() < 0.8 : r() < 0.12; return `<circle cx="${X(d).toFixed(1)}" cy="${Y(a).toFixed(1)}" r="4.5" fill="${p ? C.hot : C.g1}"/>`; }).join("");
    return svgFig(720, 215, "Un arbre de deux questions, distance puis âge du camion, et le découpage du plan qu'il produit",
      trait(175, 45, 85, 98, "non") + trait(175, 45, 270, 98, "oui") + trait(270, 128, 200, 168, "oui") + trait(270, 128, 345, 168, "non") +
      boite(175, 30, "distance > 120 km ?") + boite(80, 113, "OK (90 %)", C.g1) + boite(270, 113, "âge > 8 ans ?") + boite(200, 183, "PANNE (70 %)", C.hot) + boite(345, 183, "OK (75 %)", C.g1) +
      `<rect x="${X(120)}" y="${Y(15)}" width="${X(250) - X(120)}" height="${Y(8) - Y(15)}" fill="${C.hot}" fill-opacity=".12"/><rect x="420" y="25" width="270" height="165" fill="none" stroke="${C.line}"/>` +
      `<line x1="${X(120)}" y1="25" x2="${X(120)}" y2="190" stroke="${C.ink}" stroke-width="1.5"/><line x1="${X(120)}" y1="${Y(8)}" x2="690" y2="${Y(8)}" stroke="${C.ink}" stroke-width="1.5"/>` +
      points + txt(555, 208, "distance (km)") + txt(412, 108, "âge", C.soft, "end", 12));
  },
  "foret": () => {
    const petitArbre = (x, vote, c, n) => {
      const n1 = [x, 40], n2 = [x - 45, 85], n3 = [x + 45, 85], f = [[x - 70, 125], [x - 20, 125], [x + 20, 125], [x + 70, 125]];
      const l = (a, b) => `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${C.line}" stroke-width="1.5"/>`;
      return l(n1, n2) + l(n1, n3) + l(n2, f[0]) + l(n2, f[1]) + l(n3, f[2]) + l(n3, f[3]) + [n1, n2, n3].map((q) => `<circle cx="${q[0]}" cy="${q[1]}" r="8" fill="var(--card)" stroke="${C.ink}" stroke-width="1.5"/>`).join("") +
        f.map((q, i) => `<rect x="${q[0] - 7}" y="${q[1] - 7}" width="14" height="14" rx="3" fill="${i === n ? c : C.line}"/>`).join("") + txt(x, 18, "arbre " + (x === 120 ? 1 : x === 360 ? 2 : 3) + " · son échantillon", C.soft, "middle", 12) +
        `<line x1="${x}" y1="140" x2="${(x + 360) / 2}" y2="170" stroke="${c}" stroke-width="1.5" stroke-dasharray="4 3"/>` + txt(x < 360 ? x - 12 : x + 12, 157, vote, c, x < 360 ? "end" : "start", 12);
    };
    return svgFig(720, 215, "Trois arbres votent panne, panne et à l'heure ; la forêt répond panne, deux voix contre une",
      petitArbre(120, "panne", C.hot, 1) + petitArbre(360, "panne", C.hot, 3) + petitArbre(600, "à l'heure", C.g1, 0) +
      `<rect x="250" y="176" width="220" height="32" rx="8" fill="${C.hot}" fill-opacity=".14" stroke="${C.hot}"/>` + txt(360, 197, "Vote : panne (2 contre 1)", C.ink, "middle", 13));
  },
  "boosting": () => {
    const r = hasard(5), xs = Array.from({ length: 34 }, (_, i) => (i + 0.5) * (10 / 34)), ys = xs.map((x) => 3 + 1.6 * Math.sin(0.9 * x) + 0.25 * x + 0.35 * normal(r));
    const souches = [], f0 = ys.reduce((a, b) => a + b, 0) / ys.length, F = (x, m) => souches.slice(0, m).reduce((s, h) => s + 0.3 * (x <= h.s ? h.g : h.d), f0);
    for (let m = 0; m < 50; m++) {
      const res = xs.map((x, i) => ys[i] - F(x, m)); let best = null;
      for (let k = 1; k < xs.length; k++) { const s = (xs[k - 1] + xs[k]) / 2, g = res.slice(0, k), d = res.slice(k), mg = g.reduce((a, b) => a + b, 0) / g.length, md = d.reduce((a, b) => a + b, 0) / d.length;
        const e = g.reduce((a, v) => a + (v - mg) ** 2, 0) + d.reduce((a, v) => a + (v - md) ** 2, 0); if (!best || e < best.e) best = { e, s, g: mg, d: md }; }
      souches.push(best);
    }
    const panneau = (x0, m) => {
      const X = (x) => x0 + (x / 10) * 210, Y = (y) => 185 - ((y - 0.5) / 6.5) * 155;
      let d = ""; for (let i = 0; i <= 200; i++) { const x = (i / 200) * 10; d += (i ? "L" : "M") + X(x).toFixed(1) + " " + Y(F(x, m)).toFixed(1); }
      return `<rect x="${x0}" y="25" width="210" height="165" fill="none" stroke="${C.line}"/>` + xs.map((x, i) => `<circle cx="${X(x).toFixed(1)}" cy="${Y(ys[i]).toFixed(1)}" r="3.5" fill="${C.g1}"/>`).join("") +
        `<path d="${d}" fill="none" stroke="${C.hot}" stroke-width="2.5"/>` + txt(x0 + 105, 18, `après ${m} arbre${m > 1 ? "s" : ""}`, C.ink, "middle", 13);
    };
    return svgFig(720, 205, "Le modèle de boosting après 1, 5 et 50 petits arbres : il passe d'une marche à une courbe qui suit les points",
      panneau(15, 1) + panneau(255, 5) + panneau(495, 50));
  },
  "knn": () => {
    const pts = [[2.1, 6.8, 0], [3.0, 7.9, 0], [1.4, 5.2, 0], [2.6, 4.3, 0], [3.8, 6.1, 0], [1.9, 2.7, 0], [3.3, 2.0, 0], [5.0, 8.4, 0], [5.6, 6.9, 0], [4.6, 3.6, 1],
      [6.0, 4.9, 1], [6.9, 4.1, 1], [5.9, 3.3, 1], [7.4, 5.8, 1], [8.1, 3.2, 1], [7.0, 2.2, 1], [8.6, 6.6, 1], [6.4, 6.2, 0], [8.9, 4.6, 1], [4.4, 1.6, 1], [7.9, 8.0, 0], [2.6, 8.9, 0]];
    const q = [5.8, 4.6], X = (x) => 130 + x * 46, Y = (y) => 200 - y * 19;
    const d = pts.map((p) => Math.hypot(p[0] - q[0], p[1] - q[1])), ordre = d.map((v, i) => i).sort((a, b) => d[a] - d[b]), voisins = new Set(ordre.slice(0, 5)), R = (d[ordre[4]] + d[ordre[5]]) / 2;
    return svgFig(720, 215, "Un point à classer entouré de ses cinq plus proches voisins, dont quatre en retard",
      `<ellipse cx="${X(q[0])}" cy="${Y(q[1])}" rx="${R * 46}" ry="${R * 19}" fill="${C.hot}" fill-opacity=".07" stroke="${C.hot}" stroke-dasharray="5 4"/>` +
      ordre.slice(0, 5).map((i) => `<line x1="${X(q[0])}" y1="${Y(q[1])}" x2="${X(pts[i][0])}" y2="${Y(pts[i][1])}" stroke="${C.line}"/>`).join("") +
      pts.map((p, i) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${voisins.has(i) ? 7 : 5.5}" fill="${p[2] ? C.hot : C.g1}"${voisins.has(i) ? ` stroke="${C.ink}" stroke-width="1.5"` : ""}/>`).join("") +
      `<rect x="${X(q[0]) - 8}" y="${Y(q[1]) - 8}" width="16" height="16" transform="rotate(45 ${X(q[0])} ${Y(q[1])})" fill="${C.ink}"/>` +
      txt(120, 30, "à l'heure", C.g1, "end", 12) + txt(620, 30, "en retard", C.hot, "start", 12) + txt(360, 212, "k = 5 : 4 voisins en retard, 1 à l'heure → « retard »", C.ink, "middle", 13));
  },
  "naive-bayes": () => {
    const X = (x) => 50 + (x / 24) * 620, Y = (y) => 180 - y * 150, fo = (x) => gauss(x, 8, 3), fa = (x) => gauss(x, 15, 3), x0 = 12.5;
    return svgFig(720, 215, "Deux courbes, une par classe, pour le poids du colis ; à 12,5 kg, on compare leurs hauteurs multipliées par la fréquence de chaque classe",
      `<line x1="50" y1="180" x2="670" y2="180" stroke="${C.line}"/>` +
      `<path d="${courbe(fo, 0, 24, X, Y, 140)}" fill="${C.g1}" fill-opacity=".1" stroke="${C.g1}" stroke-width="2"/><path d="${courbe(fa, 0, 24, X, Y, 140)}" fill="${C.hot}" fill-opacity=".1" stroke="${C.hot}" stroke-width="2"/>` +
      `<line x1="${X(x0)}" y1="184" x2="${X(x0)}" y2="22" stroke="${C.ink}" stroke-dasharray="4 4"/><circle cx="${X(x0)}" cy="${Y(fo(x0))}" r="5" fill="${C.g1}"/><circle cx="${X(x0)}" cy="${Y(fa(x0))}" r="5" fill="${C.hot}"/>` +
      txt(X(8), Y(1) - 8, "P(poids | intact)", C.g1, "middle", 12) + txt(X(15), Y(1) - 8, "P(poids | abîmé)", C.hot, "middle", 12) + txt(X(x0), 198, "colis observé : 12,5 kg", C.ink, "middle", 12) +
      [0, 6, 24].map((v) => txt(X(v), 198, v + " kg")).join(""));
  },
  "svm-marge": () => {
    const X = (x) => 140 + x * 44, Y = (y) => 200 - y * 18;
    const A = [[1, 2], [2, 1], [1.5, 4], [3, 2.5], [0.8, 6], [4, 4], [2, 6], [5, 1.5], [3.5, 0.5]], B = [[6, 6], [7, 5], [8, 7], [9, 4.5], [6.5, 8.5], [4.5, 7.5], [9, 8], [7.5, 9], [8.5, 3.5]];
    const sv = (p) => Math.abs(p[0] + p[1] - 8) < 0.01 || Math.abs(p[0] + p[1] - 12) < 0.01;
    const droite = (c, style, l = 1.5) => { const x1 = Math.max(0, c - 10), x2 = Math.min(10, c); return `<line x1="${X(x1)}" y1="${Y(c - x1)}" x2="${X(x2)}" y2="${Y(c - x2)}" stroke="${C.ink}" stroke-width="${l}"${style ? ` stroke-dasharray="${style}"` : ""}/>`; };
    return svgFig(720, 215, "Deux classes séparées par une droite ; la marge est la bande entre les deux pointillés, bordée par les vecteurs de support",
      `<polygon points="${X(0)},${Y(8)} ${X(8)},${Y(0)} ${X(10)},${Y(0)} ${X(10)},${Y(2)} ${X(2)},${Y(10)} ${X(0)},${Y(10)}" fill="${C.g2}" fill-opacity=".12"/>` +
      droite(8, "6 5") + droite(12, "6 5") + droite(10, "", 2.5) +
      A.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6" fill="${C.g1}"/>` + (sv(p) ? `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="11" fill="none" stroke="${C.ink}" stroke-width="1.5"/>` : "")).join("") +
      B.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6" fill="${C.hot}"/>` + (sv(p) ? `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="11" fill="none" stroke="${C.ink}" stroke-width="1.5"/>` : "")).join("") +
      txt(X(10) + 14, Y(0.5), "frontière", C.ink, "start", 12) + txt(X(8.6) + 14, Y(3.4) - 54, "marge", C.g2, "start", 12) + txt(X(0) - 12, Y(0.5), "○ vecteurs de support", C.soft, "end", 12));
  },
  "kmeans": () => {
    const r = hasard(3), groupes = [[2.5, 7], [7, 7.2], [4.8, 2.6]], cols = [C.g1, C.hot, C.g3];
    const X = (x) => 40 + x * 40, Y = (y) => 195 - y * 18;
    const pts = groupes.flatMap(([cx, cy], g) => Array.from({ length: 22 }, () => [cx + 0.9 * normal(r), cy + 0.9 * normal(r), g]));
    const centres = groupes.map((_, g) => { const m = pts.filter((p) => p[2] === g); return [m.reduce((a, p) => a + p[0], 0) / m.length, m.reduce((a, p) => a + p[1], 0) / m.length]; });
    const inert = [100, 56, 21, 17, 14.5, 12.8, 11.6], EX = (k) => 515 + (k - 1) * 30, EY = (v) => 190 - (v / 100) * 150;
    return svgFig(720, 215, "Trois groupes de points et leurs centres ; à droite, la courbe du coude marque k = 3",
      pts.map((p) => `<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="4.5" fill="${cols[p[2]]}" fill-opacity=".85"/>`).join("") +
      centres.map((c, g) => `<rect x="${X(c[0]) - 8}" y="${Y(c[1]) - 8}" width="16" height="16" rx="3" fill="${cols[g]}" stroke="var(--card)" stroke-width="2.5"/>`).join("") +
      `<line x1="505" y1="190" x2="710" y2="190" stroke="${C.line}"/><path d="${inert.map((v, i) => (i ? "L" : "M") + EX(i + 1) + " " + EY(v).toFixed(1)).join("")}" fill="none" stroke="${C.ink}" stroke-width="2"/>` +
      inert.map((v, i) => `<circle cx="${EX(i + 1)}" cy="${EY(v).toFixed(1)}" r="${i === 2 ? 6 : 3.5}" fill="${i === 2 ? C.hot : C.ink}"/>`).join("") +
      [1, 3, 5, 7].map((k) => txt(EX(k), 206, "k=" + k, C.soft, "middle", 11)).join("") + txt(610, 28, "inertie selon k", C.ink, "middle", 12) + txt(EX(3) + 10, EY(21) - 10, "le coude", C.hot, "start", 12));
  },
  "acp": () => {
    const r = hasard(8), a = Math.PI / 6, X = (x) => 330 + x * 27, Y = (y) => 108 - y * 27;
    const pts = Array.from({ length: 70 }, () => { const t = 2.2 * normal(r), s = 0.8 * normal(r); return [t * Math.cos(a) - s * Math.sin(a), t * Math.sin(a) + s * Math.cos(a)]; });
    const fl = (dx, dy, c, l) => `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(dx)}" y2="${Y(dy)}" stroke="${c}" stroke-width="3" marker-end="url(#fl-${l})"/>`;
    const tete = (id, c) => `<marker id="fl-${id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${c}"/></marker>`;
    return svgFig(720, 215, "Un nuage allongé et ses deux composantes principales : la première suit l'allongement, la deuxième lui est perpendiculaire",
      `<defs>${tete("1", "var(--hot)")}${tete("2", "var(--g3)")}</defs>` + pts.map((p) => `<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="4" fill="${C.g1}" fill-opacity=".7"/>`).join("") +
      fl(4.4 * Math.cos(a), 4.4 * Math.sin(a), C.hot, "1") + fl(-1.6 * Math.sin(a), 1.6 * Math.cos(a), C.g3, "2") +
      txt(X(4.4 * Math.cos(a)) + 10, Y(4.4 * Math.sin(a)), "1re composante · 88 %", C.hot, "start", 13) + txt(X(-1.6 * Math.sin(a)) - 8, Y(1.6 * Math.cos(a)) - 6, "2e · 12 %", C.g3, "end", 13));
  },
  "dbscan": () => {
    const r = hasard(21), eps = 0.8, minPts = 4, pts = [];
    for (let i = 0; i < 34; i++) { const t = Math.PI * (i / 33); pts.push([3 + 2.6 * Math.cos(t) + 0.22 * normal(r), 2.5 + 2.6 * Math.sin(t) + 0.22 * normal(r)]); }
    for (let i = 0; i < 22; i++) pts.push([9.3 + 0.5 * normal(r), 3 + 0.5 * normal(r)]);
    [[6.6, 5.4], [7.2, 0.7], [0.4, 0.6], [11.6, 5.8], [5.3, 0.4], [11.8, 1]].forEach((p) => pts.push(p));
    const voisins = pts.map((p) => pts.map((q, j) => (Math.hypot(p[0] - q[0], p[1] - q[1]) <= eps ? j : -1)).filter((j) => j >= 0));
    const coeur = voisins.map((v) => v.length >= minPts), lab = pts.map(() => -1); let g = 0;
    pts.forEach((_, i) => { if (!coeur[i] || lab[i] >= 0) return; const pile = [i]; lab[i] = g; while (pile.length) { const k = pile.pop(); if (!coeur[k]) continue; voisins[k].forEach((j) => { if (lab[j] < 0) { lab[j] = g; pile.push(j); } }); } g++; });
    const cols = [C.g1, C.hot, C.g3, C.g2], X = (x) => 40 + x * 53, Y = (y) => 195 - y * 30, ex = pts.findIndex((_, i) => coeur[i]);
    return svgFig(720, 215, "Deux groupes trouvés par DBSCAN, un en arc et un rond, et quelques points de bruit isolés",
      `<ellipse cx="${X(pts[ex][0])}" cy="${Y(pts[ex][1])}" rx="${eps * 53}" ry="${eps * 30}" fill="none" stroke="${C.ink}" stroke-dasharray="4 3"/>` +
      pts.map((p, i) => lab[i] < 0 ? `<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="4.5" fill="${C.line}" stroke="${C.soft}"/>` : coeur[i] ? `<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="4.5" fill="${cols[lab[i] % 4]}"/>` : `<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="4.5" fill="var(--card)" stroke="${cols[lab[i] % 4]}" stroke-width="2"/>`).join("") +
      txt(X(pts[ex][0]) + eps * 53 + 6, Y(pts[ex][1]) - 14, "ε", C.ink, "start", 14) + txt(700, 210, "● cœur   ○ bord   ● gris : bruit", C.soft, "end", 12));
  },
  "neurone": () => {
    const ent = [["x₁", "w₁ = 0,8", 45], ["x₂", "w₂ = −0,4", 105], ["x₃", "w₃ = 0,3", 165]];
    return svgFig(720, 215, "Trois entrées multipliées par leurs poids, additionnées avec le biais, puis passées dans l'activation",
      ent.map(([x, w, y]) => `<line x1="122" y1="${y}" x2="318" y2="105" stroke="${C.line}" stroke-width="2"/><circle cx="100" cy="${y}" r="22" fill="var(--card)" stroke="${C.g1}" stroke-width="2"/>` + txt(100, y + 5, x, C.ink, "middle", 15) + txt(215, (y + 105) / 2 - 6, w, C.soft, "middle", 12)).join("") +
      `<circle cx="345" cy="105" r="30" fill="var(--card)" stroke="${C.ink}" stroke-width="2"/>` + txt(345, 112, "Σ", C.ink, "middle", 22) + txt(345, 158, "z = Σ wⱼxⱼ + b", C.soft, "middle", 12) +
      `<line x1="375" y1="105" x2="450" y2="105" stroke="${C.ink}" stroke-width="2"/><rect x="450" y="78" width="80" height="54" rx="10" fill="var(--card)" stroke="${C.hot}" stroke-width="2"/>` +
      `<path d="${courbe((z) => 1 / (1 + Math.exp(-z)), -5, 5, (z) => 462 + (z + 5) * 5.6, (p) => 122 - p * 34, 40)}" fill="none" stroke="${C.hot}" stroke-width="2"/>` + txt(490, 158, "activation φ", C.soft, "middle", 12) +
      `<line x1="530" y1="105" x2="610" y2="105" stroke="${C.ink}" stroke-width="2"/><circle cx="632" cy="105" r="22" fill="${C.hot}" fill-opacity=".15" stroke="${C.hot}" stroke-width="2"/>` + txt(632, 111, "a", C.ink, "middle", 16) + txt(632, 158, "sortie", C.soft, "middle", 12) + txt(345, 30, "+ biais b", C.soft, "middle", 12));
  },
  "reseau": () => {
    const couches = [3, 4, 4, 1], xs = [90, 270, 450, 630], pos = couches.map((n, c) => Array.from({ length: n }, (_, i) => [xs[c], 100 + (i - (n - 1) / 2) * 42]));
    let liens = ""; for (let c = 0; c < 3; c++) pos[c].forEach((a) => pos[c + 1].forEach((b) => (liens += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${C.line}" stroke-width="1.2"/>`)));
    const noms = ["entrées", "couche cachée 1", "couche cachée 2", "sortie"];
    return svgFig(720, 250, "Un réseau de quatre couches ; la propagation avant va de gauche à droite, la rétropropagation revient de droite à gauche",
      `<defs><marker id="fl-av" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--g1)"/></marker><marker id="fl-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--hot)"/></marker></defs>` +
      liens + pos.map((col, c) => col.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="13" fill="var(--card)" stroke="${c === 3 ? C.hot : c === 0 ? C.g1 : C.ink}" stroke-width="2"/>`).join("")).join("") +
      noms.map((n, c) => txt(xs[c], 18, n, C.soft, "middle", 12)).join("") +
      `<line x1="120" y1="200" x2="600" y2="200" stroke="${C.g1}" stroke-width="2" marker-end="url(#fl-av)"/>` + txt(360, 194, "propagation avant : la prédiction", C.g1, "middle", 12) +
      `<line x1="600" y1="222" x2="120" y2="222" stroke="${C.hot}" stroke-width="2" stroke-dasharray="6 4" marker-end="url(#fl-ar)"/>` + txt(360, 242, "rétropropagation : le gradient de l'erreur", C.hot, "middle", 12));
  },
  "kaplan-meier": () => {
    const groupes = [{ nom: "camions récents", c: C.g1, ev: [5, 9, 12, 15, 18, 21], ce: [7, 10, 14, 16, 19, 20, 22, 24, 24, 24, 24, 24] },
      { nom: "camions anciens", c: C.hot, ev: [2, 3, 4, 6, 7, 8, 10, 11, 13, 15, 17], ce: [5, 9, 12, 16, 24, 24, 24] }];
    const X = (t) => 60 + (t / 24) * 620, Y = (s) => 185 - s * 160;
    const trace = (g) => {
      const obs = [...g.ev.map((t) => [t, 1]), ...g.ce.map((t) => [t, 0])].sort((a, b) => a[0] - b[0] || b[1] - a[1]);
      let n = obs.length, S = 1, d = `M${X(0)} ${Y(1)}`, marques = "";
      for (const [t, e] of obs) { if (e) { d += `L${X(t)} ${Y(S)}`; S *= 1 - 1 / n; d += `L${X(t)} ${Y(S)}`; } else marques += `<line x1="${X(t)}" y1="${Y(S) - 6}" x2="${X(t)}" y2="${Y(S) + 6}" stroke="${g.c}" stroke-width="2"/>`; n--; }
      return { d: d + `L${X(24)} ${Y(S)}`, marques, S };
    };
    const tr = groupes.map(trace);
    return svgFig(720, 215, "Deux courbes de survie en escalier ; les camions anciens tombent en panne plus tôt",
      `<line x1="60" y1="185" x2="680" y2="185" stroke="${C.line}"/><line x1="60" y1="25" x2="60" y2="185" stroke="${C.line}"/>` +
      tr.map((t, i) => `<path d="${t.d}" fill="none" stroke="${groupes[i].c}" stroke-width="2.5"/>${t.marques}`).join("") +
      [0, 6, 12, 18, 24].map((t) => txt(X(t), 203, t + " mois")).join("") + txt(54, Y(1) + 4, "1", C.soft, "end", 12) + txt(54, Y(0.5) + 4, "0,5", C.soft, "end", 12) +
      groupes.map((g, i) => `<line x1="520" y1="${30 + i * 18}" x2="545" y2="${30 + i * 18}" stroke="${g.c}" stroke-width="2.5"/>` + txt(552, 34 + i * 18, g.nom, g.c, "start", 12)).join("") + txt(70, 22, "part encore en service S(t)", C.soft, "start", 12));
  },
  "tokens": () => {
    const t = ["▁le", "▁colis", "▁sur", "g", "el", "é", "▁est", "▁ar", "r", "iv", "é", "▁en", "▁retard", "▁à", "▁tagnon", "."], cols = [C.g1, C.hot, C.g3, C.g2];
    let x = 20, y = 50, morceaux = "";
    t.forEach((m, i) => { const w = 14 + m.length * 10.5; if (x + w > 700) { x = 20; y += 52; } morceaux += `<rect x="${x}" y="${y}" width="${w}" height="34" rx="7" fill="${cols[i % 4]}" fill-opacity=".16" stroke="${cols[i % 4]}"/>` + `<text x="${x + w / 2}" y="${y + 22}" text-anchor="middle" font-size="15" fill="${C.ink}" font-family="var(--mono)">${esc(m)}</text>` + txt(x + w / 2, y + 48, String(i + 1), C.soft, "middle", 10); x += w + 8; });
    return svgFig(720, y + 70, "La phrase « Le colis surgelé est arrivé en retard à Tagnon. » découpée en 16 tokens", txt(20, 26, "« Le colis surgelé est arrivé en retard à Tagnon. » : 9 mots, 16 tokens", C.ink, "start", 14) + morceaux);
  },
  "attention": () => {
    const m = ["le", "colis", "est", "abîmé"], p = [[0.21, 0.29, 0.22, 0.29], [0.04, 0.13, 0.06, 0.77], [0.21, 0.29, 0.22, 0.29], [0.05, 0.76, 0.06, 0.13]];
    const X0 = 250, Y0 = 40, S = 40;
    let cases = "";
    p.forEach((l, i) => l.forEach((v, j) => { cases += `<rect x="${X0 + j * S * 1.6}" y="${Y0 + i * S}" width="${S * 1.6 - 3}" height="${S - 3}" rx="4" fill="${C.hot}" fill-opacity="${(0.08 + v * 0.9).toFixed(2)}"/>` + txt(X0 + j * S * 1.6 + S * 0.8, Y0 + i * S + 24, virgule(v, 2), v > 0.5 ? "var(--card)" : C.ink, "middle", 13); }));
    return svgFig(720, 225, "Carte de chaleur des poids d'attention : la ligne de « abîmé » met 0,76 sur « colis »",
      cases + m.map((w, i) => txt(X0 - 12, Y0 + i * S + 24, w, C.ink, "end", 13) + txt(X0 + i * S * 1.6 + S * 0.8, Y0 - 10, w, C.soft, "middle", 13)).join("") +
      txt(X0 - 12, Y0 - 10, "regarde →", C.soft, "end", 11) + txt(X0 + 2 * S * 1.6, Y0 + 4 * S + 24, "chaque ligne fait 1 : c'est la softmax", C.soft, "middle", 12));
  },
  "embeddings-carte": () => {
    const pts = [["abîmé", -0.435, 0.33, 1], ["écrasé", -0.285, 0.422, -1], ["carton", -0.075, 0.448, -1], ["colis", -0.006, 0.363, 1], ["frigo", 0.173, 0.368, 1], ["dépôt", 0.354, 0.224, 1],
      ["livraison", 0.276, 0.014, 1], ["camion", 0.524, 0.02, 1], ["chauffeur", 0.446, -0.134, 1], ["retard", 0.264, -0.474, 1], ["attente", 0.165, -0.506, -1], ["bouchon", 0.544, -0.46, 1],
      ["facture", -0.757, -0.429, 1], ["client", -0.512, -0.345, 1], ["réclamation", -0.598, -0.36, -1]];
    const X = (a) => 360 + a * 380, Y = (b) => 120 - b * 170;
    const groupe = (m) => ["abîmé", "écrasé"].includes(m) ? C.hot : ["client", "facture", "réclamation"].includes(m) ? C.g2 : ["retard", "attente", "bouchon"].includes(m) ? C.g3 : C.g1;
    return svgFig(720, 225, "Les mots placés sur une carte selon leur vecteur : les dégâts, l'argent, le retard et le transport forment des groupes",
      pts.map(([m, a, b, d]) => `<circle cx="${X(a).toFixed(1)}" cy="${Y(b).toFixed(1)}" r="5" fill="${groupe(m)}"/>` + txt(X(a) + 9 * d, Y(b) + 4, m, groupe(m), d > 0 ? "start" : "end", 12)).join(""));
  },
  "rag-schema": () => {
    const boite = (x, y, w, t, c) => `<rect x="${x}" y="${y}" width="${w}" height="40" rx="8" fill="var(--card)" stroke="${c}" stroke-width="1.5"/>` + txt(x + w / 2, y + 25, t, C.ink, "middle", 12);
    const fl = (x1, y1, x2, y2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${C.soft}" stroke-width="1.5" marker-end="url(#fl-rag)"/>`;
    return svgFig(720, 225, "Le schéma du RAG : indexation des documents, puis recherche et génération à chaque question",
      `<defs><marker id="fl-rag" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--soft)"/></marker></defs>` +
      txt(20, 22, "Une fois : l'indexation", C.g1, "start", 13) + boite(20, 34, 120, "documents", C.g1) + fl(140, 54, 180, 54) + boite(180, 34, 130, "découper", C.g1) + fl(310, 54, 350, 54) + boite(350, 34, 150, "vecteurs (embeddings)", C.g1) + fl(500, 54, 540, 54) + boite(540, 34, 160, "base vectorielle", C.g1) +
      txt(20, 122, "À chaque question : la réponse", C.hot, "start", 13) + boite(20, 134, 95, "question", C.hot) + fl(115, 154, 145, 154) + boite(145, 134, 150, "chercher k passages", C.hot) + fl(295, 154, 325, 154) + boite(325, 134, 200, "prompt : consigne + contexte", C.hot) + fl(525, 154, 555, 154) + boite(555, 134, 145, "LLM → réponse [1]", C.hot) +
      `<path d="M620 74 L620 104 L220 104 L220 130" fill="none" stroke="${C.soft}" stroke-dasharray="4 4" marker-end="url(#fl-rag)"/>` + txt(420, 98, "on cherche dans la base", C.soft, "middle", 11));
  },
  "agent-boucle": () => {
    const boite = (x, y, w, t, c) => `<rect x="${x}" y="${y}" width="${w}" height="44" rx="10" fill="var(--card)" stroke="${c}" stroke-width="1.8"/>` + txt(x + w / 2, y + 27, t, C.ink, "middle", 13);
    const fl = (d, c = C.soft) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="1.8" marker-end="url(#fl-ag)"/>`;
    return svgFig(720, 225, "La boucle d'un agent : question, le modèle choisit un outil, le programme l'exécute, le résultat revient au modèle, jusqu'à la réponse",
      `<defs><marker id="fl-ag" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--soft)"/></marker></defs>` +
      boite(20, 90, 110, "question", C.ink) + fl("M130 112 L195 112") + boite(200, 90, 150, "le modèle décide", C.hot) + fl("M350 100 L470 50") + boite(475, 26, 200, "le code exécute l'outil", C.g1) +
      fl("M575 70 C 575 150, 420 160, 330 136") + txt(600, 112, "résultat ou erreur", C.g1, "start", 12) + fl("M350 124 L470 182") + boite(475, 162, 200, "réponse finale", C.g3) +
      txt(410, 70, "un outil ?", C.soft, "middle", 12) + txt(395, 175, "plus d'outil", C.soft, "middle", 12) + txt(275, 76, "tours ≤ 5", C.hot, "middle", 12));
  },
  "evaluation": () => {
    const v = [["Sans RAG", 0, C.soft], ["RAG, version A", 7, C.g1], ["RAG, version B", 8, C.hot]], X = (n) => 200 + (n / 8) * 460;
    return svgFig(720, 185, "Bonnes réponses sur 8 : 0 sans RAG, 7 avec la version A, 8 avec la version B",
      v.map(([n, k, c], i) => txt(190, 52 + i * 50, n, C.ink, "end", 13) + `<rect x="200" y="${32 + i * 50}" width="${Math.max(2, X(k) - 200)}" height="30" rx="5" fill="${c}" fill-opacity=".8"/>` + txt(X(k) + 10, 52 + i * 50, `${k} / 8`, C.ink, "start", 13)).join("") +
      `<line x1="200" y1="25" x2="200" y2="175" stroke="${C.line}"/>`);
  },
  "lora": () => {
    return svgFig(720, 210, "Le schéma de LoRA : une grande matrice W gelée, plus le produit de deux matrices fines B et A, seules entraînées",
      `<rect x="40" y="30" width="150" height="150" rx="6" fill="${C.line}" fill-opacity=".5" stroke="${C.soft}"/>` + txt(115, 110, "W", C.ink, "middle", 26) + txt(115, 200, "gelée · d × k", C.soft, "middle", 12) +
      txt(222, 115, "+", C.ink, "middle", 30) + `<rect x="255" y="30" width="26" height="150" rx="4" fill="${C.hot}" fill-opacity=".75"/>` + txt(268, 200, "B · d × r", C.hot, "middle", 12) +
      txt(300, 115, "×", C.ink, "middle", 24) + `<rect x="320" y="92" width="150" height="26" rx="4" fill="${C.g1}" fill-opacity=".75"/>` + txt(395, 140, "A · r × k", C.g1, "middle", 12) +
      txt(500, 115, "=", C.ink, "middle", 26) + `<rect x="530" y="30" width="150" height="150" rx="6" fill="${C.hot}" fill-opacity=".14" stroke="${C.hot}"/>` + txt(605, 110, "W′", C.ink, "middle", 26) + txt(605, 200, "le modèle ajusté", C.soft, "middle", 12) +
      txt(360, 22, "seules B et A sont entraînées : r est petit (4 à 16)", C.soft, "middle", 12));
  },
  "cout-cache": () => {
    const X = (r) => 70 + r * 600, Y = (e) => 180 - (e / 14) * 150, cout = (r) => 500 * 30 * (1 - r) * 0.0009;
    return svgFig(720, 215, "Le coût mensuel baisse en ligne droite quand la part de questions servies par le cache augmente : 13,50 euros sans cache, 5,40 euros avec 60 % de cache",
      `<line x1="70" y1="180" x2="680" y2="180" stroke="${C.line}"/><line x1="70" y1="25" x2="70" y2="180" stroke="${C.line}"/>` +
      `<path d="M${X(0)} ${Y(cout(0))} L${X(0.9)} ${Y(cout(0.9))}" stroke="${C.hot}" stroke-width="2.5"/>` + `<circle cx="${X(0.6)}" cy="${Y(cout(0.6))}" r="6" fill="${C.hot}"/>` +
      txt(X(0.6) + 10, Y(cout(0.6)) - 10, "60 % de cache : 5,40 € par mois", C.ink, "start", 12) + txt(X(0) + 8, Y(cout(0)) - 8, "sans cache : 13,50 €", C.ink, "start", 12) +
      [0, 0.3, 0.6, 0.9].map((r) => txt(X(r), 200, Math.round(r * 100) + " %")).join("") + txt(375, 213, "part des questions servies par le cache", C.soft, "middle", 11) + txt(62, 30, "€", C.soft, "end", 12));
  },
};

/* ------------------------------------------------------------------ Cours */
let COURS = null;
let chapitreIci = memoire.lire("ap-cours", "regression");
const groupesDe = (liste) => [...new Set(liste.map((c) => c.groupe))].map((g) => [g, liste.filter((c) => c.groupe === g)]);
const ICO_GROUPE = { "Statistiques": ["sigma", "var(--g1)"], "Maths pour le ML": ["ruler", "var(--g3)"], "Théorie du ML": ["brain", "var(--g2)"] };
async function ouvrirCours() {
  if (!COURS) {
    try { COURS = await (await fetch("/static/contenus/cours.json")).json(); } catch (e) { $("cours-page").innerHTML = '<p class="soft">Les cours n\'ont pas pu être chargés. Relancer l\'application.</p>'; return; }
  }
  if (!COURS.some((c) => c.id === chapitreIci)) chapitreIci = COURS[0].id;
  if (!parcoursCache || !parcoursCache.length) { try { parcoursCache = await api("parcours"); } catch (e) { /* les liens garderont leur numéro */ } }
  rendreCours();
}
function rendreCours() {
  const c = COURS.find((x) => x.id === chapitreIci), groupe = COURS.filter((x) => x.groupe === c.groupe), k = groupe.indexOf(c);
  const numero = (x) => COURS.filter((y) => y.groupe === x.groupe).indexOf(x) + 1;
  $("cours-nav").innerHTML = listeGauche(groupesDe(COURS).map(([g, l]) => [g, l.map((x) => ({ id: x.id, titre: (x.groupe === "Statistiques" ? numero(x) + ". " : "") + x.titre }))]), c.id, "data-chap");
  centrerActif($("cours-nav"));
  $("cours-nav").querySelectorAll("[data-chap]").forEach((b) => { b.onclick = () => { chapitreIci = b.dataset.chap; memoire.ecrire("ap-cours", chapitreIci); rendreCours(); scrollTo(0, 0); }; });
  const bloc = (b) => {
    if (b[0] === "p") return `<p>${texte(b[1])}</p>`;
    if (b[0] === "f") return `<div class="formule">${tex(b[1], true)}</div>${b[2] ? `<p class="formule-legende">${texte(b[2])}</p>` : ""}`;
    if (b[0] === "fig") return `<figure class="fig">${FIGURES[b[1]] ? FIGURES[b[1]]() : ""}${b[2] ? `<figcaption>${texte(b[2])}</figcaption>` : ""}</figure>`;
    if (b[0] === "retenir") return `<ol class="retenir">${b[1].map((x) => `<li>${texte(x)}</li>`).join("")}</ol>`;
    if (b[0] === "code") return `<pre class="code-static">${b[1].split("\n").map((l) => colorerLigne(l, false)).join("\n")}</pre>`;
    if (b[0] === "attention") return `<p class="attention"><b>Attention</b> ${texte(b[1])}</p>`;
    if (b[0] === "reglages") return `<div class="reglages" role="table" aria-label="Les réglages qui comptent"><div role="row" class="reg-tete"><span role="columnheader">Réglage</span><span role="columnheader">Ce qu'il fait</span><span role="columnheader">Conseil</span></div>${b[1].map(([n, e, c]) => `<div role="row"><span role="cell">${/\s/.test(n) && !/[=(]/.test(n) ? `<b>${esc(n)}</b>` : `<code>${esc(n)}</code>`}</span><span role="cell">${texte(e)}</span><span role="cell">${texte(c)}</span></div>`).join("")}</div>`;
    if (b[0] === "choisir") return `<div class="choisir"><div><b class="plus">Forces</b><ul>${b[1].map((x) => `<li>${texte(x)}</li>`).join("")}</ul></div><div><b class="moins">Faiblesses</b><ul>${b[2].map((x) => `<li>${texte(x)}</li>`).join("")}</ul></div></div><p class="quand"><b>Quand le choisir</b> ${texte(b[3])}</p>`;
    if (b[0] === "questions") return `<div class="questions">${b[1].map(([q, r]) => `<details><summary><span>${texte(q)}</span></summary><p>${texte(r)}</p></details>`).join("")}<button type="button" class="sim-btn tout-deplier">Tout déplier</button></div>`;
    return "";
  };
  const precedent = COURS[COURS.indexOf(c) - 1], suivant = COURS[COURS.indexOf(c) + 1];
  $("cours-page").innerHTML = `<div class="crumb">Cours <span>/</span> ${esc(c.groupe)} <span>/</span> Chapitre ${k + 1} · ${c.duree} min de lecture</div>
    <h1>${tit(c.titre)}</h1><p class="lead">${texte(c.lead)}</p>
    ${c.sections.map((s, i) => `<section class="cours-section" id="cours-s${i}"><h2>${esc(s[0])}</h2>${s[1].map(bloc).join("")}</section>`).join("")}
    <nav class="cours-suite" aria-label="Chapitres voisins">${precedent ? `<button type="button" class="btn-soft" data-chap="${precedent.id}">← ${esc(precedent.titre)}</button>` : "<span></span>"}${suivant ? `<button type="button" class="btn-soft" data-chap="${suivant.id}">${esc(suivant.titre)} →</button>` : ""}</nav>`;
  $("cours-page").querySelectorAll(".tout-deplier").forEach((b) => {
    const qs = [...b.parentNode.querySelectorAll("details")], maj = () => { b.textContent = qs.every((d) => d.open) ? "Tout replier" : "Tout déplier"; };
    b.onclick = () => { const ouvrir = !qs.every((d) => d.open); qs.forEach((d) => (d.open = ouvrir)); maj(); };
    qs.forEach((d) => d.addEventListener("toggle", maj));
  });
  $("cours-page").querySelectorAll(".cours-suite [data-chap]").forEach((b) => { b.onclick = () => { chapitreIci = b.dataset.chap; memoire.ecrire("ap-cours", chapitreIci); rendreCours(); scrollTo(0, 0); }; });
  const simu = c.simulateur && SIMULATEURS.find((s) => s.id === c.simulateur);
  const lecons = (c.lecons || []).map((id) => (parcoursCache || []).find((l) => l.id === id) || { id, titre: "Leçon " + id });
  const notes = memoire.lire("ap-notes-cours", {});
  $("cours-toc").innerHTML = `<div class="docs-label">Dans ce chapitre</div><ul class="toc">${c.sections.map((s, i) => `<li><a href="#cours" data-cible="cours-s${i}"><span>${esc(s[0])}</span></a></li>`).join("")}</ul>
    ${simu || lecons.length || c.voir.length ? '<div class="docs-label">Pour aller plus loin</div><div class="toc-liens">' : ""}
    ${simu ? `<a href="#simulateurs" data-simu="${simu.id}"><small>Simulateur</small>${esc(simu.titre)}</a>` : ""}
    ${lecons.map((l) => `<a href="#lecon" data-lecon="${l.id}"><small>Leçon</small>${tit(l.titre)}</a>`).join("")}
    ${c.voir.map((v) => COURS.find((x) => x.id === v)).filter(Boolean).map((x) => `<a href="#cours" data-chap="${x.id}"><small>Cours</small>${esc(x.titre)}</a>`).join("")}
    ${simu || lecons.length || c.voir.length ? "</div>" : ""}
    <label class="docs-label" for="cours-notes">Mes notes</label><textarea id="cours-notes" class="notes" rows="6" placeholder="Points à retenir…">${esc(notes[c.id] || "")}</textarea><span class="soft petit toc-cache">Gardées sur cet ordinateur.</span>`;
  $("cours-notes").oninput = (e) => { const n = memoire.lire("ap-notes-cours", {}); n[c.id] = e.target.value; memoire.ecrire("ap-notes-cours", n); };
  $("cours-toc").querySelectorAll("[data-simu]").forEach((a) => { a.onclick = (e) => { e.preventDefault(); simuIci = a.dataset.simu; memoire.ecrire("ap-simu", simuIci); aller("simulateurs"); }; });
  $("cours-toc").querySelectorAll("[data-lecon]").forEach((a) => { a.onclick = (e) => { e.preventDefault(); ouvrirLeconParId(+a.dataset.lecon); }; });
  $("cours-toc").querySelectorAll("[data-chap]").forEach((a) => { a.onclick = (e) => { e.preventDefault(); chapitreIci = a.dataset.chap; memoire.ecrire("ap-cours", chapitreIci); rendreCours(); scrollTo(0, 0); }; });
  suivreSommaire("cours", $("cours-toc"), [...$("cours-page").querySelectorAll(".cours-section")]);
}

/* ------------------------------------------------------------------ Simulateurs */
/* Chaque simulateur : des réglages (curseurs, boutons à choix), un calcul qui redessine la figure,
   les chiffres qui comptent et une phrase « ce que tu vois ». Tout est calculé ici, sans serveur. */
const hasard = (graine) => () => { graine = (graine + 0x6D2B79F5) | 0; let t = Math.imul(graine ^ (graine >>> 15), 1 | graine); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const normal = (r) => { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); };
const virgule = (x, d = 1) => Number(x).toFixed(d).replace(".", ",").replace("-", "−");
const phi = (z) => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), d = 0.3989423 * Math.exp((-z * z) / 2); const p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return z > 0 ? 1 - p : p; };
const pc = (x) => virgule(100 * x, 0) + " %";
const ligne = (x1, y1, x2, y2, c, l = 1.5, tirets = "") => `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${c}" stroke-width="${l}"${tirets ? ` stroke-dasharray="${tirets}"` : ""}/>`;
const point = (x, y, r, c, plein = true) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" ${plein ? `fill="${c}"` : `fill="var(--card)" stroke="${c}" stroke-width="2"`}/>`;
const COULEURS_GROUPES = [C.g1, C.hot, C.g3, C.g2, "var(--g4)", "var(--g5)"];

/* Un polynôme ajusté par moindres carrés, sur la base de Tchebychev (bien plus stable que x, x², x³…) */
function ajusterPolynome(xs, ys, deg) {
  const base = (x) => { const T = [1, x]; for (let k = 2; k <= deg; k++) T.push(2 * x * T[k - 1] - T[k - 2]); return T.slice(0, deg + 1); };
  const m = deg + 1, A = Array.from({ length: m }, () => new Array(m + 1).fill(0));
  xs.forEach((x, i) => { const b = base(x); for (let a = 0; a < m; a++) { for (let c = 0; c < m; c++) A[a][c] += b[a] * b[c]; A[a][m] += b[a] * ys[i]; } });
  for (let a = 0; a < m; a++) A[a][a] += 1e-9;
  for (let c = 0; c < m; c++) {
    let piv = c; for (let r = c + 1; r < m; r++) if (Math.abs(A[r][c]) > Math.abs(A[piv][c])) piv = r;
    [A[c], A[piv]] = [A[piv], A[c]];
    for (let r = 0; r < m; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k <= m; k++) A[r][k] -= f * A[c][k]; }
  }
  const w = A.map((r, i) => r[m] / r[i]);
  return (x) => base(x).reduce((s, b, i) => s + b * w[i], 0);
}

const SIMULATEURS = [
  {
    id: "tcl", groupe: "Statistiques", titre: "Le théorème central limite", cours: "tcl",
    lead: "Quelle que soit la forme des retards, la moyenne de plusieurs retards finit par suivre une courbe en cloche. Augmente le nombre de livraisons par moyenne et regarde la forme changer.",
    params: [
      { k: "n", type: "range", label: "Livraisons par moyenne", min: 1, max: 30, step: 1, val: 1, fmt: (v) => v },
      { k: "loi", type: "seg", label: "Forme des retards", val: "uni", options: [["uni", "Uniformes"], ["asy", "Surtout courts"], ["deux", "Deux pics"]] },
    ],
    essayer: ["Choisir « Surtout courts » et monter jusqu'à 10 : la bosse se redresse.", "Passer de 4 à 16 livraisons : la cloche devient deux fois plus étroite.", "Avec « Deux pics », il faut un peu plus de livraisons, mais la cloche arrive quand même."],
    calc(p) {
      const K = 30, base = [];
      for (let k = 0; k < K; k++) base.push(p.loi === "uni" ? 1 : p.loi === "asy" ? Math.exp(-k / 6) : gauss(k, 5, 2.5) + gauss(k, 24, 2.5));
      const s0 = base.reduce((a, b) => a + b, 0); base.forEach((v, k) => (base[k] = v / s0));
      let d = base.slice();
      for (let i = 1; i < p.n; i++) { const r = new Array(d.length + K - 1).fill(0); for (let a = 0; a < d.length; a++) for (let b = 0; b < K; b++) r[a + b] += d[a] * base[b]; d = r; }
      const B = K, bins = new Array(B).fill(0);
      d.forEach((q, s) => { bins[Math.min(B - 1, Math.floor((((s / p.n) + 0.5) / K) * B))] += q; });
      const moy = base.reduce((a, q, k) => a + q * (k + 0.5), 0), sd = Math.sqrt(base.reduce((a, q, k) => a + q * (k + 0.5 - moy) ** 2, 0) / p.n);
      const w = K / B, dens = (x) => (gauss(x, moy, sd) / (sd * Math.sqrt(2 * Math.PI))) * w;
      const max = Math.max(...bins, dens(moy)), X = (x) => 30 + (x / K) * 660, Y = (y) => 230 - (y / max) * 200;
      const barres = bins.map((q, i) => `<rect x="${(X(i * w) + 1).toFixed(1)}" y="${Y(q).toFixed(1)}" width="${(X(w) - X(0) - 2).toFixed(1)}" height="${(230 - Y(q)).toFixed(1)}" rx="2" fill="${C.g1}" fill-opacity=".75"/>`).join("");
      const cloche = p.n > 1 ? `<path d="${courbe(dens, 0, K, X, Y, 160)}" fill="none" stroke="${C.hot}" stroke-width="2" stroke-dasharray="5 4"/>` : "";
      const forme = p.n === 1 ? { uni: "plate", asy: "penchée à gauche", deux: "à deux bosses" }[p.loi] : p.n < (p.loi === "deux" ? 8 : 5) ? "en train de s'arrondir" : "une cloche";
      return {
        svg: svgFig(720, 262, `Histogramme des moyennes de ${p.n} retards : forme ${forme}`, `${barres}${cloche}${ligne(30, 230, 690, 230, C.line)}${[0, 10, 20, 30].map((t) => txt(X(t), 252, t + " min")).join("")}`),
        legende: p.n > 1 ? "Barres : les moyennes obtenues. Pointillés : la cloche que prédit le théorème." : "Avec une seule livraison, on voit la forme des retards eux-mêmes.",
        chiffres: [["Forme", forme, false], ["Écart-type de la moyenne", virgule(sd) + " min"], ["Règle", "σ / √n"]],
        vois: p.n === 1 ? "Une seule livraison par moyenne : c'est la forme des retards bruts, pas encore une cloche." : `Chaque barre compte des moyennes de ${p.n} retards. Plus n grandit, plus elles se serrent autour de ${virgule(moy)} min et plus la forme ressemble à la cloche en pointillés.`,
      };
    },
  },
  {
    id: "ic", groupe: "Statistiques", titre: "L'intervalle de confiance", cours: "ic",
    lead: "Le vrai retard moyen vaut 12 minutes, mais on ne le connaît pas. Chaque ligne est un échantillon de livraisons et son intervalle. Combien attrapent la vraie valeur ?",
    params: [
      { k: "n", type: "range", label: "Livraisons par échantillon", min: 5, max: 200, step: 5, val: 40, fmt: (v) => v },
      { k: "niv", type: "seg", label: "Niveau de confiance", val: "95", options: [["90", "90 %"], ["95", "95 %"], ["99", "99 %"]] },
      { k: "tirer", type: "bouton", label: "Nouveaux échantillons" },
    ],
    essayer: ["Cliquer plusieurs fois sur « Nouveaux échantillons » : environ 1 intervalle sur 20 rate μ à 95 %.", "Passer à 99 % : les intervalles s'allongent, ils ratent moins souvent.", "Multiplier n par 4 : les intervalles deviennent deux fois plus courts."],
    agir(k, p, e) { e.graine = (e.graine || 1) + 1; },
    calc(p, e) {
      const r = hasard(1000 + (e.graine || 1)), mu = 12, sigma = 7.4, N = 25, z = { 90: 1.645, 95: 1.96, 99: 2.576 }[p.niv], df = p.n - 1;
      const t = z + (z ** 3 + z) / (4 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df * df);
      const ech = Array.from({ length: N }, () => { const xs = Array.from({ length: p.n }, () => mu + sigma * normal(r)); const m = xs.reduce((a, b) => a + b, 0) / p.n; const s = Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / df); const h = (t * s) / Math.sqrt(p.n); return { m, bas: m - h, haut: m + h }; });
      const ok = ech.filter((x) => x.bas <= mu && mu <= x.haut).length, larg = ech.reduce((a, x) => a + x.haut - x.bas, 0) / N;
      const X = (x) => 30 + (Math.max(0, Math.min(24, x)) / 24) * 660, Y = (i) => 20 + i * 9.4;
      const lignes = ech.map((x, i) => { const c = x.bas <= mu && mu <= x.haut ? C.g1 : C.hot; return ligne(X(x.bas), Y(i), X(x.haut), Y(i), c, 3) + point(X(x.m), Y(i), 3, c); }).join("");
      return {
        svg: svgFig(720, 282, `${ok} intervalles sur ${N} contiennent le vrai retard moyen`, `${ligne(X(mu), 10, X(mu), 252, C.ink, 1.5, "4 4")}${txt(X(mu), 274, "μ = 12 min", C.ink)}${lignes}${ligne(30, 252, 690, 252, C.line)}${[0, 6, 18, 24].map((v) => txt(X(v), 274, v + " min")).join("")}`),
        legende: "Bleu : l'intervalle contient μ. Rose : il le rate.",
        chiffres: [["Contiennent μ", `${ok} / ${N}`], ["Attendu", virgule((N * p.niv) / 100, 1).replace(",0", "") + ` / ${N}`], ["Largeur moyenne", virgule(larg) + " min"]],
        vois: `${ok} intervalles sur ${N} attrapent la vraie valeur. « ${p.niv} % » ne parle pas d'un intervalle en particulier : c'est la part des intervalles qui réussissent quand on recommence souvent.`,
      };
    },
  },
  {
    id: "pvalue", groupe: "Statistiques", titre: "Ce que veut dire une p-value", cours: "tests",
    lead: "Deux dépôts, deux retards moyens. Si en vérité ils étaient pareils, à quel point l'écart observé serait-il surprenant ? C'est exactement ce que mesure la p-value.",
    params: [
      { k: "d", type: "range", label: "Écart observé entre les dépôts", min: 0, max: 6, step: 0.1, val: 2, fmt: (v) => virgule(v) + " min" },
      { k: "n", type: "range", label: "Livraisons par dépôt", min: 10, max: 300, step: 10, val: 40, fmt: (v) => v },
    ],
    essayer: ["Garder un écart de 2 min et passer de 40 à 300 livraisons : le même écart devient significatif.", "Chercher l'écart qui donne p ≈ 0,05 avec 40 livraisons.", "Un petit écart avec beaucoup de données peut être significatif sans compter vraiment pour le métier."],
    calc(p) {
      const sigma = 7.4, se = sigma * Math.sqrt(2 / p.n), z = p.d / se, pv = 2 * (1 - phi(z)), L = Math.max(4 * se, p.d * 1.25, 1);
      const X = (x) => 360 + (x / L) * 320, Y = (y) => 220 - y * 185, f = (x) => gauss(x, 0, se);
      const queue = (a, b) => `<path d="${courbe(f, a, b, X, Y, 60)}L${X(b)} 220 L${X(a)} 220 Z" fill="${C.hot}" fill-opacity=".25"/>`;
      const zones = p.d > 0 ? queue(p.d, L) + queue(-L, -p.d) : "";
      const affP = pv < 0.001 ? "< 0,001" : virgule(pv, 3);
      return {
        svg: svgFig(720, 262, `Si les dépôts étaient pareils, les écarts suivraient cette cloche ; la zone rose vaut ${affP}`, `${zones}<path d="${courbe(f, -L, L, X, Y, 160)}" fill="none" stroke="${C.ink}" stroke-width="2"/>${ligne(40, 220, 680, 220, C.line)}${p.d > 0 ? ligne(X(p.d), 220, X(p.d), 30, C.hot, 2) + ligne(X(-p.d), 220, X(-p.d), 30, C.hot, 1.5, "4 4") + txt(X(p.d), 24, "écart observé", C.hot) : ""}${txt(X(0), 244, "0")}${txt(X(-L) + 20, 244, "−" + virgule(L) + " min", C.soft, "start")}${txt(X(L) - 20, 244, virgule(L) + " min", C.soft, "end")}`),
        legende: "La cloche : les écarts qu'on obtiendrait par hasard si les deux dépôts étaient identiques. Zone rose : les écarts au moins aussi grands que celui observé.",
        chiffres: [["Écart en écarts-types", "z = " + virgule(z, 2)], ["p-value", affP], ["Au seuil de 5 %", pv < 0.05 ? "significatif" : "peut venir du hasard", false]],
        vois: pv < 0.05 ? `Si les dépôts étaient pareils, un écart d'au moins ${virgule(p.d)} min n'arriverait que ${pv < 0.001 ? "moins d'une fois sur mille" : "dans " + pc(pv) + " des cas"}. C'est assez rare pour douter qu'ils soient pareils.` : `Un écart de ${virgule(p.d)} min arriverait dans ${pc(pv)} des cas par simple hasard. On ne peut pas conclure qu'un dépôt est plus lent.`,
      };
    },
  },
  {
    id: "gradient", groupe: "Maths pour le ML", titre: "Le taux d'apprentissage", cours: "descente",
    lead: "La descente de gradient cherche le poids qui rend l'erreur la plus petite (ici, w = 3). Changer la taille des pas et regarder si elle y arrive, lentement, en rebondissant, ou pas du tout.",
    params: [
      { k: "eta", type: "range", label: "Taux d'apprentissage η", min: 0.02, max: 1.1, step: 0.01, val: 0.1, fmt: (v) => virgule(v, 2) },
      { k: "w0", type: "range", label: "Poids de départ", min: -2, max: 8, step: 0.5, val: -1, fmt: (v) => virgule(v) },
    ],
    essayer: ["η = 0,02 : chaque pas est minuscule, 12 pas ne suffisent pas.", "Entre 0,5 et 1 : les pas sautent de l'autre côté mais se rapprochent.", "Au-delà de 1 : chaque pas éloigne, l'erreur explose."],
    calc(p) {
      const L = (w) => (w - 3) ** 2 + 1, ws = [p.w0];
      for (let i = 0; i < 12; i++) ws.push(ws[i] - p.eta * 2 * (ws[i] - 3));
      const X = (w) => 30 + ((w + 3) / 12) * 440, Y = (y) => 235 - (Math.min(y, 40) / 40) * 210, dans = (w) => w >= -3 && w <= 9;
      let chemin = "";
      for (let i = 0; i < ws.length; i++) { if (!dans(ws[i])) break; if (i && dans(ws[i - 1])) chemin += ligne(X(ws[i - 1]), Y(L(ws[i - 1])), X(ws[i]), Y(L(ws[i])), C.hot, 1.2, "3 3"); chemin += point(X(ws[i]), Y(L(ws[i])), i ? 4 : 5.5, i ? C.hot : C.ink, i > 0); }
      const errs = ws.map(L), emax = Math.max(...errs.slice(0, 13).map((e) => Math.min(e, 1e6)));
      const BX = (i) => 510 + i * 15.5, BY = (e) => 235 - (Math.min(e, emax) / emax) * 190;
      const barres = errs.map((e, i) => `<rect x="${BX(i).toFixed(1)}" y="${BY(e).toFixed(1)}" width="11" height="${(235 - BY(e)).toFixed(1)}" rx="2" fill="${C.g1}" fill-opacity=".8"/>`).join("");
      const f = Math.abs(1 - 2 * p.eta), fin = ws[12];
      const etat = p.eta > 1.005 ? "diverge" : Math.abs(p.eta - 1) < 0.005 ? "rebondit sans fin" : p.eta > 0.5 ? "rebondit, puis converge" : p.eta < 0.06 ? "trop lent" : "descend vers le minimum";
      return {
        svg: svgFig(720, 262, `Descente de gradient avec η = ${virgule(p.eta, 2)} : ${etat}`, `<path d="${courbe(L, -3, 9, X, Y, 140)}" fill="none" stroke="${C.ink}" stroke-width="2"/>${ligne(X(3), 235, X(3), 30, C.line, 1, "3 3")}${txt(X(3), 254, "minimum w = 3")}${chemin}${ligne(30, 235, 470, 235, C.line)}${barres}${ligne(505, 235, 712, 235, C.line)}${txt(611, 254, "erreur à chaque pas")}${txt(611, 28, "", C.soft)}`),
        legende: "À gauche : la courbe de l'erreur et les pas (le point noir est le départ). À droite : l'erreur après chaque pas.",
        chiffres: [["Poids après 12 pas", Math.abs(fin) > 1e4 ? "très loin" : virgule(fin, 2)], ["Erreur", Math.abs(fin) > 1e4 ? "énorme" : virgule(L(fin), 2)], ["Comportement", etat, false]],
        vois: p.eta > 1.005 ? `Chaque pas multiplie la distance au minimum par ${virgule(f, 2)} : on s'en éloigne de plus en plus.` : p.eta > 0.5 ? `Les pas sautent par-dessus le minimum, mais la distance est multipliée par ${virgule(f, 2)} à chaque pas : ça finit par se poser.` : p.eta < 0.06 ? "Les pas sont si petits qu'après 12 pas on est encore loin. Il faudrait des centaines de pas." : `Chaque pas réduit la distance au minimum : elle est multipliée par ${virgule(f, 2)}.`,
      };
    },
  },
  {
    id: "surapprentissage", groupe: "Théorie du ML", titre: "Le sur-apprentissage", cours: "surapprentissage",
    lead: "Un modèle trop simple rate la forme des données. Un modèle trop souple apprend aussi le bruit. Monter la complexité du modèle et comparer l'erreur sur les données d'entraînement et sur des données nouvelles.",
    params: [
      { k: "deg", type: "range", label: "Complexité (degré du polynôme)", min: 1, max: 12, step: 1, val: 3, fmt: (v) => v },
      { k: "nb", type: "seg", label: "Données d'entraînement", val: "15", options: [["15", "15 points"], ["60", "60 points"]] },
    ],
    essayer: ["Degré 1 : une droite, l'erreur est grande partout (sous-apprentissage).", "Degré 12 avec 15 points : la courbe passe par tous les points mais l'erreur test s'envole.", "Passer à 60 points : le même degré 12 se calme. Plus de données, moins de par-cœur."],
    calc(p, e) {
      const cle = p.nb;
      if (e.cle !== cle) {
        const r = hasard(7 + +p.nb), vrai = (x) => Math.sin(Math.PI * (x + 1)), tire = (n, regulier) => Array.from({ length: n }, (_, i) => { const x = regulier ? -1 + (2 * (i + 0.2 + 0.6 * r())) / n : r() * 1.9 - 0.95; return [x, vrai(x) + 0.3 * normal(r)]; });
        e.cle = cle; e.train = tire(+p.nb, true); e.test = tire(200, false); e.vrai = vrai;
        e.courbes = Array.from({ length: 12 }, (_, i) => { const f = ajusterPolynome(e.train.map((q) => q[0]), e.train.map((q) => q[1]), i + 1); const rmse = (d) => Math.sqrt(d.reduce((a, q) => a + (f(q[0]) - q[1]) ** 2, 0) / d.length); return { f, tr: rmse(e.train), te: rmse(e.test) }; });
      }
      const c = e.courbes[p.deg - 1], best = e.courbes.reduce((b, x, i) => (x.te < e.courbes[b].te ? i : b), 0) + 1;
      const X = (x) => 30 + ((x + 1) / 2) * 440, Y = (y) => 135 - (Math.max(-2.4, Math.min(2.4, y)) / 2.4) * 105;
      const pts = e.train.map((q) => point(X(q[0]), Y(q[1]), 3.5, C.ink)).join("");
      const EM = 0.9, BX = (d) => 515 + ((d - 1) / 11) * 190, BY = (v) => 235 - (Math.min(v, EM) / EM) * 200;
      const trace = (k, col) => e.courbes.map((x, i) => (i ? "L" : "M") + BX(i + 1).toFixed(1) + " " + BY(x[k]).toFixed(1)).join("");
      const ref = e.courbes[best - 1].te, diag = p.deg < best && c.te > ref * 1.15 ? "trop simple" : p.deg > best && c.te > ref * 1.5 ? "apprend par cœur" : p.deg > best + 2 && c.te > ref * 1.1 ? "commence à coller au bruit" : "bon équilibre";
      return {
        svg: svgFig(720, 262, `Polynôme de degré ${p.deg} : erreur entraînement ${virgule(c.tr, 2)}, erreur test ${virgule(c.te, 2)}`,
          `<path d="${courbe(e.vrai, -1, 1, X, Y, 100)}" fill="none" stroke="${C.line}" stroke-width="2" stroke-dasharray="5 4"/><path d="${courbe(c.f, -1, 1, X, Y, 220)}" fill="none" stroke="${C.hot}" stroke-width="2.5"/>${pts}${ligne(30, 240, 470, 240, C.line)}
          <path d="${trace("tr")}" fill="none" stroke="${C.g1}" stroke-width="2"/><path d="${trace("te")}" fill="none" stroke="${C.hot}" stroke-width="2"/>${ligne(BX(p.deg), 30, BX(p.deg), 235, C.ink, 1, "3 3")}${ligne(510, 235, 710, 235, C.line)}
          ${txt(612, 254, "erreur selon le degré")}${txt(520, 24, "entraînement", C.g1, "start", 12)}${txt(705, 24, "test", C.hot, "end", 12)}`),
        legende: "À gauche : les points d'entraînement, la vraie tendance (pointillés) et le modèle (rose). À droite : les deux erreurs pour chaque degré.",
        chiffres: [["Erreur entraînement", virgule(c.tr, 2)], ["Erreur test", virgule(c.te, 2)], ["Diagnostic", diag, false]],
        vois: diag === "trop simple" ? "Le modèle est trop raide pour suivre la vague : il se trompe autant sur les données connues que sur les nouvelles." : diag === "apprend par cœur" ? `L'erreur d'entraînement est petite mais l'erreur test s'envole : le modèle a appris le bruit des ${p.nb} points, pas la tendance.` : diag === "commence à coller au bruit" ? "L'erreur d'entraînement baisse encore, mais l'erreur test remonte : le modèle commence à suivre le bruit." : `Les deux erreurs sont proches : le modèle suit la tendance sans coller au bruit. Le meilleur degré ici est ${best}.`,
      };
    },
  },
  {
    id: "seuil", groupe: "Théorie du ML", titre: "Le seuil de classification", cours: "metriques",
    lead: "Le modèle donne à chaque livraison un score de risque d'avarie. Au-dessus du seuil, on lance une alerte. Déplacer le seuil et regarder ce qu'on gagne et ce qu'on perd.",
    params: [
      { k: "s", type: "range", label: "Seuil d'alerte", min: 0.05, max: 0.95, step: 0.01, val: 0.5, fmt: (v) => virgule(v, 2) },
      { k: "part", type: "seg", label: "Part d'avaries", val: "10", options: [["50", "50 %"], ["10", "10 %"], ["2", "2 %"]] },
    ],
    essayer: ["Baisser le seuil : on trouve presque toutes les avaries, mais les fausses alertes explosent.", "Passer à 2 % d'avaries avec le même seuil : la précision s'effondre alors que le rappel ne bouge pas.", "Chercher le seuil qui donne le meilleur F1."],
    calc(p) {
      const N = 1000, Na = (N * p.part) / 100, Nn = N - Na, mA = 0.65, sA = 0.15, mN = 0.3, sN = 0.13;
      const vp = Na * (1 - phi((p.s - mA) / sA)), fp = Nn * (1 - phi((p.s - mN) / sN)), fn = Na - vp;
      const prec = vp + fp > 0 ? vp / (vp + fp) : 0, rap = vp / Na, f1 = prec + rap > 0 ? (2 * prec * rap) / (prec + rap) : 0;
      const X = (x) => 30 + x * 420, Y = (y) => 225 - y * 185, fA = (x) => gauss(x, mA, sA), fN = (x) => gauss(x, mN, sN);
      const aire = (f, a, b, c) => `<path d="${courbe(f, a, b, X, Y, 60)}L${X(b)} 225 L${X(a)} 225 Z" fill="${c}" fill-opacity=".22"/>`;
      const RX = (x) => 520 + x * 180, RY = (y) => 215 - y * 180;
      let roc = ""; for (let i = 0; i <= 60; i++) { const s = 1 - i / 60; roc += (i ? "L" : "M") + RX(1 - phi((s - mN) / sN)).toFixed(1) + " " + RY(1 - phi((s - mA) / sA)).toFixed(1); }
      const n0 = (x) => Math.round(x).toLocaleString("fr-FR");
      return {
        svg: svgFig(720, 262, `Seuil ${virgule(p.s, 2)} : ${n0(vp)} avaries trouvées, ${n0(fn)} manquées, ${n0(fp)} fausses alertes`,
          `${aire(fN, p.s, 1, C.hot)}${aire(fA, 0, p.s, C.g2)}<path d="${courbe(fN, 0, 1, X, Y)}" fill="none" stroke="${C.g1}" stroke-width="2"/><path d="${courbe(fA, 0, 1, X, Y)}" fill="none" stroke="${C.hot}" stroke-width="2"/>
          ${ligne(X(p.s), 225, X(p.s), 22, C.ink, 2)}${txt(X(p.s), 16, "seuil", C.ink)}${ligne(30, 225, 450, 225, C.line)}${txt(X(0.3), 246, "livraisons normales", C.g1)}${txt(X(0.72), 246, "avaries", C.hot)}
          <rect x="520" y="35" width="180" height="180" fill="none" stroke="${C.line}"/>${ligne(520, 215, 700, 35, C.line, 1, "4 4")}<path d="${roc}" fill="none" stroke="${C.g1}" stroke-width="2"/>${point(RX(fp / Nn), RY(rap), 5.5, C.hot)}${txt(610, 246, "courbe ROC")}${txt(520, 26, "rappel ↑", C.soft, "start", 11)}`),
        legende: "Chaque courbe est à sa propre échelle. Rose clair : les fausses alertes. Orange clair : les avaries manquées. Le point sur la courbe ROC, c'est le seuil.",
        chiffres: [["Avaries trouvées", `${n0(vp)} / ${n0(Na)}`], ["Fausses alertes", n0(fp)], ["Précision", pc(prec)], ["Rappel", pc(rap)], ["F1", virgule(f1, 2)]],
        vois: `Sur 1 000 livraisons, ${n0(vp + fp)} alertes : ${n0(vp)} vraies avaries et ${n0(fp)} fausses alertes. Quand le modèle crie « avarie », il a raison ${pc(prec)} du temps, et il trouve ${pc(rap)} des avaries.`,
      };
    },
  },
  {
    id: "knn", groupe: "Machine learning", titre: "Les k plus proches voisins", cours: "knn",
    lead: "Chaque zone colorée montre ce que k-NN prédirait pour une nouvelle livraison placée là. Changer le nombre de voisins et regarder la frontière se lisser, et l'exactitude sur des données nouvelles évoluer.",
    params: [
      { k: "k", type: "range", label: "Nombre de voisins k", min: 1, max: 41, step: 2, val: 1, fmt: (v) => v },
      { k: "poids", type: "seg", label: "Vote", val: "uniforme", options: [["uniforme", "Une voix chacun"], ["distance", "Pondéré par la distance"]] },
    ],
    essayer: ["k = 1 : la frontière fait des îlots autour de chaque point, et l'entraînement est parfait à 100 %.", "Monter jusqu'à 15 : la frontière se lisse et l'exactitude test grimpe.", "k = 41 : la frontière devient trop raide et l'exactitude test redescend."],
    calc(p, e) {
      if (!e.train) {
        const r = hasard(31), tire = (n) => Array.from({ length: n }, () => { const x = r() * 10, y = r() * 10, vrai = y > 5 + 2.2 * Math.sin(x * 0.7) ? 1 : 0; return [x, y, r() < 0.15 ? 1 - vrai : vrai]; });
        e.train = tire(70); e.test = tire(300);
        e.predire = (x, y, k, poids) => { const d = e.train.map((q) => [Math.hypot(q[0] - x, q[1] - y), q[2]]).sort((a, b) => a[0] - b[0]).slice(0, k); let s1 = 0, s0 = 0; d.forEach(([di, c]) => { const w = poids === "distance" ? 1 / (di + 1e-6) : 1; if (c) s1 += w; else s0 += w; }); return s1 > s0 ? 1 : 0; };
        e.courbes = {};
      }
      const exact = (data, k) => data.filter((q) => e.predire(q[0], q[1], k, p.poids) === q[2]).length / data.length;
      if (!e.courbes[p.poids]) e.courbes[p.poids] = Array.from({ length: 21 }, (_, i) => ({ k: 1 + 2 * i, tr: exact(e.train, 1 + 2 * i), te: exact(e.test, 1 + 2 * i) }));
      const c = e.courbes[p.poids][(p.k - 1) / 2], best = e.courbes[p.poids].reduce((b, x) => (x.te > b.te ? x : b));
      const X = (x) => 20 + x * 44, Y = (y) => 240 - y * 22.5, N = 50;
      let zones = ""; for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const x = (i + 0.5) * (10 / N), y = (j + 0.5) * (10 / N); zones += `<rect x="${(X(i * 10 / N)).toFixed(1)}" y="${(Y((j + 1) * 10 / N)).toFixed(1)}" width="8.9" height="4.6" shape-rendering="crispEdges" fill="${e.predire(x, y, p.k, p.poids) ? C.hot : C.g1}" fill-opacity=".17"/>`; }
      const pts = e.train.map((q) => `<circle cx="${X(q[0]).toFixed(1)}" cy="${Y(q[1]).toFixed(1)}" r="4" fill="${q[2] ? C.hot : C.g1}" stroke="var(--card)" stroke-width="1"/>`).join("");
      const CX = (k) => 500 + ((k - 1) / 40) * 200, CY = (a) => 230 - ((a - 0.5) / 0.5) * 190, trace = (key) => e.courbes[p.poids].map((x, i) => (i ? "L" : "M") + CX(x.k).toFixed(1) + " " + CY(x[key]).toFixed(1)).join("");
      const diag = p.k <= 3 ? "colle au bruit" : c.te >= best.te - 0.02 ? "bon équilibre" : p.k > best.k ? "trop lisse" : "encore un peu nerveux";
      return {
        svg: svgFig(720, 262, `k-NN avec k = ${p.k} : exactitude ${pc(c.tr)} à l'entraînement, ${pc(c.te)} en test`,
          `${zones}${pts}<rect x="20" y="15" width="440" height="225" fill="none" stroke="${C.line}"/><path d="${trace("tr")}" fill="none" stroke="${C.g1}" stroke-width="2"/><path d="${trace("te")}" fill="none" stroke="${C.hot}" stroke-width="2"/>${ligne(CX(p.k), 30, CX(p.k), 230, C.ink, 1, "3 3")}${ligne(495, 230, 705, 230, C.line)}${txt(600, 252, "exactitude selon k")}${txt(505, 24, "entraînement", C.g1, "start", 12)}${txt(700, 24, "test", C.hot, "end", 12)}`),
        legende: "À gauche : les livraisons d'entraînement (rose : en retard) et la prédiction pour chaque zone. À droite : l'exactitude pour chaque valeur de k.",
        chiffres: [["Exactitude entraînement", pc(c.tr)], ["Exactitude test", pc(c.te)], ["Meilleur k ici", best.k], ["Diagnostic", diag, false]],
        vois: p.k <= 3 ? "Avec si peu de voisins, chaque point, même mal étiqueté, crée son propre îlot : parfait sur l'entraînement, moins bon sur des données nouvelles." : diag === "trop lisse" ? `Avec ${p.k} voisins, chaque vote mélange des points trop éloignés : la frontière ne suit plus la vague et l'exactitude test baisse.` : `Avec ${p.k} voisins, les erreurs isolées sont noyées dans le vote : la frontière suit la vague sans coller au bruit.`,
      };
    },
  },
  {
    id: "svm", groupe: "Machine learning", titre: "La marge d'un SVM", cours: "svm",
    lead: "Le SVM cherche la frontière avec la plus large marge. C fixe le prix d'un point mal placé : le changer et regarde la marge s'élargir ou se resserrer, et les vecteurs de support changer.",
    params: [
      { k: "logC", type: "range", label: "Prix d'une erreur C", min: -2, max: 2, step: 0.25, val: 0, fmt: (v) => { const c = 10 ** v; return c < 1 ? virgule(c, 2) : virgule(c, c < 10 ? 1 : 0); } },
      { k: "donnees", type: "seg", label: "Données", val: "melange", options: [["separe", "Bien séparées"], ["melange", "Qui se chevauchent"]] },
    ],
    essayer: ["C = 0,01 : la marge est très large, beaucoup de points sont dedans et deviennent vecteurs de support.", "C = 100 : la marge se resserre pour mal placer le moins de points possible.", "Avec des données bien séparées, au-delà d'une certaine valeur de C, plus rien ne bouge."],
    calc(p, e) {
      if (e.cle !== p.donnees) {
        const r = hasard(p.donnees === "separe" ? 17 : 23), ecart = p.donnees === "separe" ? 1.9 : 0.7;
        e.cle = p.donnees; e.pts = [];
        for (let i = 0; i < 26; i++) e.pts.push([5 - ecart + 1.1 * normal(r), 5 - ecart + 1.1 * normal(r), -1], [5 + ecart + 1.1 * normal(r), 5 + ecart + 1.1 * normal(r), 1]);
        e.pts = e.pts.map(([x, y, c]) => [Math.max(0.2, Math.min(9.8, x)), Math.max(0.2, Math.min(9.8, y)), c]);
      }
      const C0 = 10 ** p.logC, xs = e.pts.map(([x, y]) => [x - 5, y - 5, 1]), ys = e.pts.map((q) => q[2]), al = new Array(xs.length).fill(0), w = [0, 0, 0];
      for (let ep = 0; ep < 400; ep++) xs.forEach((x, i) => {
        const g = ys[i] * (w[0] * x[0] + w[1] * x[1] + w[2] * x[2]) - 1, q = x[0] * x[0] + x[1] * x[1] + 1, nv = Math.min(Math.max(al[i] - g / q, 0), C0), d = (nv - al[i]) * ys[i];
        if (d) { w[0] += d * x[0]; w[1] += d * x[1]; w[2] += d * x[2]; al[i] = nv; }
      });
      const f = (x, y) => w[0] * (x - 5) + w[1] * (y - 5) + w[2], nw = Math.hypot(w[0], w[1]), marge = 2 / nw;
      const sv = al.map((a) => a > 1e-6), nsv = sv.filter(Boolean).length, err = e.pts.filter((q) => Math.sign(f(q[0], q[1])) !== q[2]).length;
      const X = (x) => 140 + x * 44, Y = (y) => 240 - y * 22.5;
      const droite = (niv, style, l) => { const pts = []; for (const x of [0, 10]) { const y = (niv - w[2] - w[0] * (x - 5)) / w[1] + 5; pts.push([x, y]); } for (const y of [0, 10]) { const x = (niv - w[2] - w[1] * (y - 5)) / w[0] + 5; pts.push([x, y]); } const ok = pts.filter(([x, y]) => x >= -1e-9 && x <= 10 + 1e-9 && y >= -1e-9 && y <= 10 + 1e-9); if (ok.length < 2) return ""; return ligne(X(ok[0][0]), Y(ok[0][1]), X(ok[1][0]), Y(ok[1][1]), C.ink, l, style); };
      const points = e.pts.map((q, i) => `<circle cx="${X(q[0]).toFixed(1)}" cy="${Y(q[1]).toFixed(1)}" r="5" fill="${q[2] > 0 ? C.hot : C.g1}"/>` + (sv[i] ? `<circle cx="${X(q[0]).toFixed(1)}" cy="${Y(q[1]).toFixed(1)}" r="9.5" fill="none" stroke="${C.ink}" stroke-width="1.4"/>` : "")).join("");
      const Cs = C0 < 1 ? virgule(C0, 2) : virgule(C0, C0 < 10 ? 1 : 0);
      return {
        svg: svgFig(720, 262, `SVM linéaire avec C = ${Cs} : marge de ${virgule(marge, 2)}, ${nsv} vecteurs de support, ${err} points mal classés`,
          `<clipPath id="cadre-svm"><rect x="140" y="15" width="440" height="225"/></clipPath><g clip-path="url(#cadre-svm)">${droite(1, "6 5", 1.5)}${droite(-1, "6 5", 1.5)}${droite(0, "", 2.5)}</g>${points}<rect x="140" y="15" width="440" height="225" fill="none" stroke="${C.line}"/>${txt(130, 30, "classe −1", C.g1, "end", 12)}${txt(590, 30, "classe +1", C.hot, "start", 12)}${txt(360, 256, "trait plein : la frontière · pointillés : les bords de la marge · cerclés : vecteurs de support", C.soft, "middle", 12)}`),
        legende: "Le SVM linéaire est calculé ici pour de vrai (descente par coordonnées sur le problème dual), à chaque mouvement du curseur.",
        chiffres: [["Largeur de la marge", virgule(marge, 2)], ["Vecteurs de support", `${nsv} / ${e.pts.length}`], ["Points mal classés", err]],
        vois: C0 <= 0.1 ? `Une erreur coûte peu : le SVM préfère une marge large (${virgule(marge, 2)}), quitte à y laisser entrer beaucoup de points. Ce sont tous des vecteurs de support.` : C0 >= 10 ? `Une erreur coûte cher : la marge se resserre (${virgule(marge, 2)}) pour mal placer le moins de points possible. Seuls ${nsv} points fixent la frontière.` : `Compromis : une marge de ${virgule(marge, 2)} et ${err} point${err > 1 ? "s" : ""} du mauvais côté. Les ${nsv} points cerclés fixent seuls la frontière.`,
      };
    },
  },
  {
    id: "kmeans", groupe: "Machine learning", titre: "K-means pas à pas", cours: "kmeans",
    lead: "K-means place k centres, donne chaque client au centre le plus proche, puis déplace chaque centre au milieu de ses clients. Avancer étape par étape et regarder les groupes se former.",
    params: [
      { k: "k", type: "range", label: "Nombre de groupes k", min: 2, max: 6, step: 1, val: 3, fmt: (v) => v },
      { k: "pas", type: "bouton", label: "Une étape", principal: true },
      { k: "fin", type: "bouton", label: "Jusqu'au bout" },
      { k: "nouveau", type: "bouton", label: "Autres centres de départ" },
    ],
    essayer: ["Avancer une étape à la fois : les centres bougent beaucoup au début, puis presque plus.", "Essayer k = 2 et k = 5 sur ces données : l'inertie baisse toujours, mais les groupes ont-ils encore un sens ?", "Changer les centres de départ : avec k = 3 on retombe toujours sur les mêmes groupes ; avec k = 5, le résultat et l'inertie changent d'un essai à l'autre."],
    agir(k, p, e) {
      if (k === "nouveau") { e.depart = (e.depart || 0) + 1; e.k = null; return; }
      const tours = k === "fin" ? 50 : 1;
      for (let t = 0; t < tours && !e.stable; t++) {
        const avant = e.affect.join();
        e.affect = e.pts.map((q) => e.centres.reduce((b, c, i) => ((q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2 < (q[0] - e.centres[b][0]) ** 2 + (q[1] - e.centres[b][1]) ** 2 ? i : b), 0));
        e.traces.push(e.centres.map((c) => c.slice()));
        e.centres = e.centres.map((c, i) => { const m = e.pts.filter((_, j) => e.affect[j] === i); return m.length ? [m.reduce((a, q) => a + q[0], 0) / m.length, m.reduce((a, q) => a + q[1], 0) / m.length] : c; });
        e.etape++; if (avant === e.affect.join()) e.stable = true;
      }
    },
    calc(p, e) {
      if (!e.pts) { const r = hasard(41); e.pts = [[2.5, 7.5], [7.2, 7], [5, 2.6]].flatMap(([cx, cy]) => Array.from({ length: 30 }, () => [cx + 0.9 * normal(r), cy + 0.9 * normal(r)].map((v) => Math.max(0.3, Math.min(9.7, v))))); }
      if (e.k !== p.k) { const r = hasard(97 + ((e.depart || 0) + 6) * 13); e.k = p.k; const pris = new Set(); while (pris.size < p.k) pris.add(Math.floor(r() * e.pts.length)); e.centres = [...pris].map((j) => e.pts[j].slice()); e.affect = e.pts.map(() => -1); e.traces = []; e.etape = 0; e.stable = false; }
      const X = (x) => 120 + (x / 10) * 480, Y = (y) => 250 - (y / 10) * 235;
      const pts = e.pts.map((q, j) => point(X(q[0]), Y(q[1]), 4, e.affect[j] < 0 ? C.soft : COULEURS_GROUPES[e.affect[j]])).join("");
      const traces = e.traces.map((cs, t) => cs.map((c, i) => { const s = (e.traces[t + 1] || e.centres)[i]; return ligne(X(c[0]), Y(c[1]), X(s[0]), Y(s[1]), COULEURS_GROUPES[i], 1.5, "3 3"); }).join("")).join("");
      const centres = e.centres.map((c, i) => `<rect x="${(X(c[0]) - 8).toFixed(1)}" y="${(Y(c[1]) - 8).toFixed(1)}" width="16" height="16" rx="3" fill="${COULEURS_GROUPES[i]}" stroke="var(--card)" stroke-width="2.5"/>`).join("");
      const inertie = e.affect[0] < 0 ? null : e.pts.reduce((a, q, j) => a + (q[0] - e.centres[e.affect[j]][0]) ** 2 + (q[1] - e.centres[e.affect[j]][1]) ** 2, 0);
      return {
        svg: svgFig(720, 262, `K-means avec k = ${p.k}, étape ${e.etape}${e.stable ? ", groupes stables" : ""}`, `<rect x="120" y="15" width="480" height="235" fill="none" stroke="${C.line}"/>${traces}${pts}${centres}`),
        legende: "Les ronds sont les clients, les carrés sont les centres. Les pointillés montrent le chemin de chaque centre.",
        chiffres: [["Étape", e.etape], ["Inertie", inertie === null ? "—" : virgule(inertie, 0)], ["État", e.stable ? "stable" : e.etape ? "en cours" : "pas commencé", false]],
        vois: e.etape === 0 ? `Les ${p.k} centres partent de clients tirés au hasard. Cliquer sur « Une étape » : chaque client rejoindra le centre le plus proche.` : e.stable ? `Plus aucun client ne change de groupe : K-means s'arrête après ${e.etape} étapes. L'inertie mesure la distance totale entre les clients et leur centre.` : `Étape ${e.etape} : les clients ont rejoint le centre le plus proche, puis chaque centre est allé au milieu de son groupe.`,
      };
    },
  },
  {
    id: "attention", groupe: "IA générative", titre: "L'attention", cours: "transformers",
    lead: "Chaque ligne dit comment un mot répartit son attention entre les mots de la phrase. Choisir un mot, puis changer la netteté des scores : c'est l'effet de la division par √d et de la taille des vecteurs.",
    params: [
      { k: "mot", type: "seg", label: "Le mot qui regarde", val: "3", options: [["0", "le"], ["1", "colis"], ["2", "est"], ["3", "abîmé"]] },
      { k: "nettete", type: "range", label: "Netteté des scores", min: 0.2, max: 4, step: 0.1, val: 1, fmt: (v) => "× " + virgule(v) },
    ],
    essayer: ["Choisir « abîmé » : il regarde surtout « colis », le nom qu'il qualifie.", "Monter la netteté à 4 : presque tout le poids va sur un seul mot. C'est ce qui arriverait sans la division par √d.", "Baisse-la à 0,2 : chaque mot regarde tous les autres à peu près autant, il ne distingue plus rien."],
    calc(p) {
      const mots = ["le", "colis", "est", "abîmé"], Q = [[0.2, 0.2], [0.4, 2.0], [0.2, 0.2], [2.0, 0.4]], K = [[0.2, 0.0], [2.0, 0.4], [0.2, 0.2], [0.4, 2.0]];
      const P = Q.map((q) => { const s = K.map((k) => (p.nettete * (q[0] * k[0] + q[1] * k[1])) / Math.SQRT2), m = Math.max(...s), e = s.map((x) => Math.exp(x - m)), t = e.reduce((a, b) => a + b, 0); return e.map((x) => x / t); });
      const i = +p.mot, ligneP = P[i], j = ligneP.indexOf(Math.max(...ligneP));
      const X0 = 90, Y0 = 50, S = 42;
      let cases = "";
      P.forEach((l, a) => l.forEach((v, b) => { cases += `<rect x="${X0 + b * S * 1.5}" y="${Y0 + a * S}" width="${S * 1.5 - 3}" height="${S - 3}" rx="4" fill="${C.hot}" fill-opacity="${(0.06 + v * 0.9).toFixed(2)}"${a === i ? ` stroke="${C.ink}" stroke-width="2"` : ""}/>` + txt(X0 + b * S * 1.5 + S * 0.75, Y0 + a * S + 25, virgule(v, 2), v > 0.55 ? "var(--card)" : C.ink, "middle", 12); }));
      const labels = mots.map((w, a) => txt(X0 - 10, Y0 + a * S + 25, w, a === i ? C.ink : C.soft, "end", 13) + txt(X0 + a * S * 1.5 + S * 0.75, Y0 - 12, w, C.soft, "middle", 12)).join("");
      const BX = 440, barres = ligneP.map((v, b) => txt(BX + 60, 72 + b * 40, mots[b], C.ink, "end", 13) + `<rect x="${BX + 70}" y="${56 + b * 40}" width="${(v * 190).toFixed(1)}" height="24" rx="4" fill="${b === j ? C.hot : C.g1}" fill-opacity=".8"/>` + txt(BX + 76 + v * 190, 73 + b * 40, pc(v), C.ink, "start", 12)).join("");
      return {
        svg: svgFig(720, 262, `Poids d'attention du mot « ${mots[i]} » : il regarde surtout « ${mots[j]} » (${pc(ligneP[j])})`, cases + labels + txt(BX + 165, 28, `l'attention de « ${mots[i]} »`, C.ink, "middle", 13) + barres),
        legende: "À gauche, tous les poids : une ligne par mot qui regarde. À droite, la ligne du mot choisi.",
        chiffres: [["Regarder surtout", mots[j], false], ["Avec un poids de", pc(ligneP[j])], ["Somme de la ligne", virgule(ligneP.reduce((a, b) => a + b, 0), 2)]],
        vois: p.nettete >= 3 ? `Avec des scores très nets, « ${mots[i]} » met ${pc(ligneP[j])} de son attention sur un seul mot : la softmax devient presque un « tout ou rien », et l'entraînement apprend mal. C'est pour l'éviter qu'on divise par √d.` : p.nettete <= 0.4 ? `Avec des scores écrasés, « ${mots[i]} » regarde tous les mots presque autant : l'attention ne sert plus à relier les mots.` : `« ${mots[i]} » répartit son attention, avec ${pc(ligneP[j])} sur « ${mots[j]} ». Chaque ligne fait toujours 100 % : c'est la softmax.`,
      };
    },
  },
  {
    id: "temperature", groupe: "IA générative", titre: "La température et le top-p", cours: "transformers",
    lead: "Après « le camion », le modèle hésite entre plusieurs mots. La température change les écarts entre leurs probabilités ; le top-p écarte les mots les moins probables. Tirer 50 fois pour voir ce que le modèle écrirait.",
    params: [
      { k: "contexte", type: "seg", label: "Mot précédent", val: "camion", options: [["camion", "le camion…"], ["chauffeur", "le chauffeur…"], ["colis", "le colis…"]] },
      { k: "T", type: "range", label: "Température", min: 0.1, max: 3, step: 0.1, val: 1, fmt: (v) => virgule(v) },
      { k: "topp", type: "range", label: "Top-p", min: 0.3, max: 1, step: 0.05, val: 1, fmt: (v) => virgule(v, 2) },
      { k: "tirer", type: "bouton", label: "Tirer 50 fois", principal: true },
    ],
    essayer: ["Température 0,1 : un seul mot reste possible, la réponse ne varie plus.", "Température 3 : les mots rares deviennent presque aussi probables que les fréquents.", "Top-p 0,6 avec température 2 : on garde de la variété, mais les mots les plus improbables sont écartés."],
    agir(k, p, e) { e.graine = (e.graine || 0) + 1; },
    calc(p, e) {
      const L = { camion: { arrive: 3.197, part: 2.099, tombe: 2.099, pendant: 1.0, porte: 1.0 }, chauffeur: { livre: 2.792, "prévient": 2.386, garde: 1.0, prend: 1.0, "relève": 1.0 }, colis: { "à": 2.792, "abîmé": 2.609, au: 2.386, est: 1.0, pour: 1.0 } }[p.contexte];
      const mots = Object.keys(L), z = mots.map((m) => L[m] / p.T), mx = Math.max(...z), ex = z.map((x) => Math.exp(x - mx)), s = ex.reduce((a, b) => a + b, 0), pr = ex.map((x) => x / s);
      let cumul = 0; const garde = pr.map((q) => { const g = cumul < p.topp - 1e-9; cumul += q; return g; });
      const sg = pr.reduce((a, q, i) => a + (garde[i] ? q : 0), 0), pf = pr.map((q, i) => (garde[i] ? q / sg : 0));
      const comptes = mots.map(() => 0);
      if (e.graine) { const r = hasard(500 + e.graine); for (let t = 0; t < 50; t++) { let u = r(), i = 0; while (i < pf.length - 1 && u > pf[i]) { u -= pf[i]; i++; } comptes[i]++; } }
      const ent = -pf.reduce((a, q) => a + (q > 0 ? q * Math.log2(q) : 0), 0);
      const barres = mots.map((m, i) => txt(150, 54 + i * 40, m, garde[i] ? C.ink : C.soft, "end", 14) + `<rect x="160" y="${36 + i * 40}" width="${(pf[i] * 440 + (garde[i] ? 0 : pr[i] * 440)).toFixed(1)}" height="26" rx="4" fill="${garde[i] ? C.hot : C.line}" fill-opacity="${garde[i] ? 0.8 : 0.9}"/>` + txt(168 + (garde[i] ? pf[i] : pr[i]) * 440, 54 + i * 40, garde[i] ? pc(pf[i]) : "écarté", garde[i] ? C.ink : C.soft, "start", 12) + (e.graine ? txt(700, 54 + i * 40, comptes[i] + " / 50", C.g1, "end", 13) : "")).join("");
      return {
        svg: svgFig(720, 245, `Probabilités du mot suivant après « le ${p.contexte} » avec une température de ${virgule(p.T)} et un top-p de ${virgule(p.topp, 2)}`, txt(20, 22, `le ${p.contexte} …`, C.ink, "start", 14) + (e.graine ? txt(700, 22, "tirages", C.g1, "end", 12) : "") + barres),
        legende: "Les barres roses : les probabilités utilisées pour tirer le mot suivant. En gris : les mots écartés par le top-p.",
        chiffres: [["Mot le plus probable", `${mots[0]} (${pc(pf[0])})`, false], ["Mots gardés", garde.filter(Boolean).length + " / 5"], ["Incertitude (entropie)", virgule(ent, 2) + " bit"]],
        vois: p.T <= 0.3 ? `À température ${virgule(p.T)}, « ${mots[0]} » prend ${pc(pf[0])} : le modèle écrit presque toujours la même chose. Idéal pour extraire ou coder.` : p.T >= 2 ? `À température ${virgule(p.T)}, les probabilités s'aplatissent : le modèle devient créatif, mais il choisit plus souvent des mots peu adaptés.` : `À température ${virgule(p.T)}, « ${mots[0]} » reste favori avec ${pc(pf[0])}, mais les autres mots gardent leur chance : c'est le réglage habituel d'un assistant.`,
      };
    },
  },
  {
    id: "recherche", groupe: "IA générative", titre: "La recherche dans un RAG", cours: "rag",
    lead: "Les procédures sont découpées en morceaux, puis classées selon leur ressemblance avec la question. Changer la taille des morceaux et le nombre k de passages gardés : le bon passage est-il parmi ceux qu'on donnera au modèle ?",
    params: [
      { k: "q", type: "seg", label: "Question", val: "0", options: [["0", "retard"], ["1", "réserves"], ["2", "surgelés"], ["4", "Tagnon"], ["6", "parking"]] },
      { k: "taille", type: "range", label: "Taille maximale d'un morceau", min: 10, max: 60, step: 5, val: 30, fmt: (v) => v + " mots" },
      { k: "k", type: "range", label: "Passages gardés k", min: 1, max: 6, step: 1, val: 3, fmt: (v) => v },
    ],
    essayer: ["Question « Tagnon » : le bon passage arrive premier, même avec k = 1.", "Monter la taille à 60 : les morceaux deviennent des procédures entières, et le contexte envoyé grossit.", "Question « parking » : aucun passage ne contient la réponse. Le modèle doit pouvoir dire « je ne sais pas »."],
    calc(p, e) {
      if (!IA_DEMO) return { svg: svgFig(720, 60, "Chargement", txt(360, 35, "Chargement des procédures…")), legende: "", chiffres: [], vois: "" };
      const vides = new Set("le la les l un une des de du d et ou a à au aux en dans par pour sur avec sans est sont ce cet cette ces se sa son ses qui que qu il elle ils on y ne pas plus chaque tout tous être combien comment quelle quel quels quelles faut".split(" "));
      const norm = (t) => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
      const motsDe = (t) => (norm(t).match(/[a-z0-9]+/g) || []).filter((m) => !vides.has(m) && m.length > 1).map((m) => m.replace(/s$/, ""));
      const morceaux = [];
      Object.entries(IA_DEMO.procedures).forEach(([nom, texte]) => {
        const phrases = texte.replace(/^#.*\n/, "").trim().split(/(?<=[.!?])\s+/).filter(Boolean); let cour = [];
        phrases.forEach((ph) => { if (cour.length && (cour.join(" ") + " " + ph).split(/\s+/).length > p.taille) { morceaux.push({ nom, texte: cour.join(" ") }); cour = []; } cour.push(ph); });
        if (cour.length) morceaux.push({ nom, texte: cour.join(" ") });
      });
      const docs = morceaux.map((m) => motsDe(m.texte)), N = docs.length, df = {};
      docs.forEach((d) => new Set(d).forEach((m) => (df[m] = (df[m] || 0) + 1)));
      const idf = (m) => Math.log((N + 1) / ((df[m] || 0) + 1)) + 1;
      const vect = (d) => { const c = {}; d.forEach((m) => (c[m] = (c[m] || 0) + 1)); const v = {}; let n = 0; Object.entries(c).forEach(([m, k]) => { v[m] = (1 + Math.log(k)) * idf(m); n += v[m] ** 2; }); n = Math.sqrt(n) || 1; Object.keys(v).forEach((m) => (v[m] /= n)); return v; };
      const cas = IA_DEMO.questions[+p.q], vq = vect(motsDe(cas.question));
      const classes = morceaux.map((m, i) => { const v = vect(docs[i]); return { ...m, score: Object.keys(vq).reduce((a, w) => a + vq[w] * (v[w] || 0), 0), bon: m.texte.includes(cas.attendu) }; }).sort((a, b) => b.score - a.score);
      const rang = classes.findIndex((c) => c.bon), trouve = rang >= 0 && rang < p.k, montres = classes.slice(0, 7), mx = Math.max(classes[0].score, 0.01);
      const mots = classes.slice(0, p.k).reduce((a, c) => a + c.texte.split(/\s+/).length, 0);
      const lignes = montres.map((c, i) => {
        const y = 34 + i * 30, garde = i < p.k;
        return `<rect x="150" y="${y}" width="${Math.max(2, (c.score / mx) * 140).toFixed(1)}" height="20" rx="3" fill="${garde ? C.hot : C.line}" fill-opacity="${garde ? 0.8 : 1}"/>` + txt(140, y + 15, c.nom, garde ? C.ink : C.soft, "end", 12) +
          txt(300, y + 15, (c.bon ? "✓ " : "") + (c.texte.length > 62 ? c.texte.slice(0, 61) + "…" : c.texte), c.bon ? C.g1 : garde ? C.ink : C.soft, "start", 12);
      }).join("");
      return {
        svg: svgFig(720, 250, `Les morceaux les plus proches de la question ; le bon passage est ${rang < 0 ? "absent" : "au rang " + (rang + 1)}`, txt(20, 20, "« " + cas.question + " »", C.ink, "start", 13) + lignes + ligne(147, 30, 147, 30 + montres.length * 30, C.line)),
        legende: `En rose, les ${p.k} morceaux donnés au modèle. ✓ marque le morceau qui contient la réponse. Ici, la recherche compare les mots (TF-IDF) ; un vrai RAG compare des embeddings.`,
        chiffres: [["Morceaux dans la base", N], ["Bon passage", rang < 0 ? "absent des documents" : trouve ? `trouvé (rang ${rang + 1})` : `raté (rang ${rang + 1})`, false], ["Contexte envoyé", `≈ ${Math.round(mots * 1.5)} tokens`]],
        vois: rang < 0 ? "Aucun morceau ne contient la réponse : quel que soit k, le modèle ne peut pas répondre juste. Sa consigne doit lui permettre de dire « je ne sais pas »." : trouve ? `Le bon passage est au rang ${rang + 1}, parmi les ${p.k} donnés au modèle : il pourra répondre et citer sa source.` : `Le bon passage est au rang ${rang + 1}, mais on n'en garde que ${p.k} : le modèle ne le verra pas. Augmente k, ou change la taille des morceaux.`,
      };
    },
  },
  {
    id: "agent", groupe: "IA générative", titre: "La boucle d'un agent", cours: "agents",
    lead: "Un vrai déroulé de l'agent SQL de la leçon 611, tour par tour. Avancer pas à pas : ce que le modèle demande, ce que la base répond, et comment il se corrige après une erreur.",
    params: [
      { k: "q", type: "seg", label: "Question", val: "0", options: [["0", "retard par ville"], ["1", "livraisons en retard"], ["2", "météo à Paris"]] },
      { k: "pas", type: "bouton", label: "Étape suivante", principal: true },
      { k: "debut", type: "bouton", label: "Recommencer" },
    ],
    essayer: ["« retard par ville » : la première requête est fausse, l'agent lit l'erreur et écrit une jointure.", "« livraisons en retard » : une requête juste du premier coup, donc seulement 2 appels au modèle.", "« météo à Paris » : aucun outil ne convient, l'agent le dit au lieu d'inventer."],
    agir(k, p, e) { e.pas = e.pas || {}; e.pas[p.q] = k === "debut" ? 1 : Math.min((e.pas[p.q] || 1) + 1, IA_DEMO ? IA_DEMO.traces[+p.q].etapes.length : 1); },
    calc(p, e) {
      if (!IA_DEMO) return { svg: svgFig(720, 60, "Chargement", txt(360, 35, "Chargement des déroulés…")), legende: "", chiffres: [], vois: "" };
      e.pas = e.pas || {};
      const tr = IA_DEMO.traces[+p.q], n = e.pas[p.q] || 1, vues = tr.etapes.slice(0, n);
      const titres = { question: ["Question", C.ink], outil: ["Le modèle demande l'outil executer_sql", C.hot], resultat: ["La base répond", C.g1], final: ["Réponse finale", C.g3] };
      const coupe = (t, k) => (t.length > k ? t.slice(0, k - 1) + "…" : t);
      const cartes = vues.map((et, i) => {
        const y = 14 + i * 56, [titre, c] = titres[et.qui], erreur = et.qui === "resultat" && et.erreur;
        return `<rect x="20" y="${y}" width="680" height="48" rx="8" fill="${erreur ? C.hot : c}" fill-opacity=".08" stroke="${erreur ? C.hot : c}"/>` + txt(34, y + 18, (erreur ? "Erreur : " : "") + titre + (et.jetons ? ` · ${et.jetons} jetons` : ""), erreur ? C.hot : c, "start", 12) +
          `<text x="34" y="${y + 37}" font-size="12.5" fill="${C.ink}" font-family="${et.qui === "outil" || et.qui === "resultat" ? "var(--mono)" : "var(--sans)"}">${esc(coupe(et.texte, et.qui === "outil" || et.qui === "resultat" ? 84 : 100))}</text>`;
      }).join("");
      const appels = vues.filter((x) => x.qui === "outil" || x.qui === "final").length, cout = vues.reduce((a, x) => a + (x.cout || 0), 0), fini = n >= tr.etapes.length;
      const dern = vues[vues.length - 1];
      return {
        svg: svgFig(720, Math.max(80, 20 + vues.length * 56), `Déroulé de l'agent, étape ${n} sur ${tr.etapes.length}`, cartes),
        legende: "Chaque carte est un message de l'historique. Le modèle relit tout l'historique à chaque tour.",
        chiffres: [["Étape", `${n} / ${tr.etapes.length}`], ["Appels au modèle", appels], ["Coût (prix fictifs)", virgule(cout * 1000, 3) + " m€"], ["État", fini ? "terminé" : "en cours", false]],
        vois: dern.qui === "question" ? "La conversation commence par la question. Cliquer sur « Étape suivante » : le modèle va décider s'il a besoin d'un outil." : dern.qui === "outil" ? "Le modèle n'exécute rien : il demande au programme de lancer cette requête. Le code peut vérifier qu'elle est en lecture seule avant de l'exécuter." : dern.qui === "resultat" ? (dern.erreur ? "La base renvoie une erreur. Elle est ajoutée à l'historique comme un résultat normal : au prochain tour, le modèle la lira et corrigera sa requête." : "Le résultat est ajouté à l'historique. Au prochain tour, le modèle s'en sert pour écrire sa réponse.") : `L'agent a fini en ${appels} appel${appels > 1 ? "s" : ""} au modèle. Chaque tour coûte : c'est pourquoi on limite le nombre de tours.`,
      };
    },
  },
];
let IA_DEMO = null;
let simuIci = memoire.lire("ap-simu", "tcl");
const reglages = {}, etats = {};
async function ouvrirSimulateurs() {
  if (!IA_DEMO) { try { IA_DEMO = await (await fetch("/static/contenus/ia_demo.json")).json(); } catch (e) { /* les simulateurs d'IA l'indiqueront */ } }
  if (!SIMULATEURS.some((s) => s.id === simuIci)) simuIci = SIMULATEURS[0].id;
  if (!COURS) { try { COURS = await (await fetch("/static/contenus/cours.json")).json(); } catch (e) { /* liens vers les cours absents */ } }
  if (!parcoursCache || !parcoursCache.length) { try { parcoursCache = await api("parcours"); } catch (e) { /* liens gardent leur numéro */ } }
  rendreSimulateur();
}
function rendreSimulateur() {
  const s = SIMULATEURS.find((x) => x.id === simuIci);
  const p = (reglages[s.id] = reglages[s.id] || Object.fromEntries(s.params.filter((q) => q.type !== "bouton").map((q) => [q.k, q.val])));
  const e = (etats[s.id] = etats[s.id] || {});
  $("simu-nav").innerHTML = listeGauche(groupesDe(SIMULATEURS), s.id, "data-simu");
  centrerActif($("simu-nav"));
  $("simu-nav").querySelectorAll("[data-simu]").forEach((b) => { b.onclick = () => { simuIci = b.dataset.simu; memoire.ecrire("ap-simu", simuIci); rendreSimulateur(); scrollTo(0, 0); }; });
  const ctrl = s.params.map((q) => {
    if (q.type === "range") return `<div class="champ"><label for="sp-${q.k}">${esc(q.label)} : <b id="sv-${q.k}">${esc(q.fmt(p[q.k]))}</b></label><input id="sp-${q.k}" type="range" min="${q.min}" max="${q.max}" step="${q.step}" value="${p[q.k]}"></div>`;
    if (q.type === "seg") return `<div><span class="etiq" id="se-${q.k}">${esc(q.label)}</span><div class="seg" role="group" aria-labelledby="se-${q.k}">${q.options.map(([v, l]) => `<button type="button" data-seg="${q.k}" data-v="${v}" aria-pressed="${p[q.k] === v}">${esc(l)}</button>`).join("")}</div></div>`;
    return `<button type="button" class="sim-btn${q.principal ? " principal" : ""}" data-agir="${q.k}">${esc(q.label)}</button>`;
  }).join("");
  const cours = s.cours && COURS ? COURS.find((c) => c.id === s.cours) : null;
  $("simu-page").innerHTML = `<div class="crumb">Simulateurs <span>/</span> ${esc(s.groupe)}</div><h1>${esc(s.titre)}</h1><p class="lead">${esc(s.lead)}</p>
    <div class="sim"><div class="sim-ctrl">${ctrl}</div><div class="sim-fig" id="simu-fig"></div><p class="sim-legende" id="simu-legende"></p><div class="chiffres" id="simu-chiffres" aria-live="polite" aria-atomic="true"></div></div>`;
  const ids = [...new Set([...(s.lecons || []), ...((cours && cours.lecons) || [])])];
  const lecons = ids.map((id) => (parcoursCache || []).find((l) => l.id === id) || { id, titre: "Leçon " + id });
  $("simu-toc").innerHTML = `<div class="docs-label">Ce qu'on voit</div><p class="simu-vois" id="simu-vois"></p>
    <div class="docs-label">À essayer</div><ul class="essayer">${s.essayer.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
    ${cours || lecons.length ? `<div class="docs-label">Pour aller plus loin</div><div class="toc-liens">${cours ? `<a href="#cours" data-chap="${cours.id}"><small>Cours</small>${esc(cours.titre)}</a>` : ""}${lecons.map((l) => `<a href="#lecon" data-lecon="${l.id}"><small>Leçon</small>${tit(l.titre)}</a>`).join("")}</div>` : ""}`;
  $("simu-toc").querySelectorAll("[data-chap]").forEach((a) => { a.onclick = (ev) => { ev.preventDefault(); chapitreIci = a.dataset.chap; memoire.ecrire("ap-cours", chapitreIci); aller("cours"); }; });
  $("simu-toc").querySelectorAll("[data-lecon]").forEach((a) => { a.onclick = (ev) => { ev.preventDefault(); ouvrirLeconParId(+a.dataset.lecon); }; });
  const maj = () => {
    const r = s.calc(p, e);
    $("simu-fig").innerHTML = r.svg; $("simu-legende").textContent = r.legende;
    $("simu-chiffres").innerHTML = r.chiffres.map(([l, v, nombre]) => `<div><small>${esc(l)}</small><b${nombre === false ? "" : ' class="mono"'}>${esc(v)}</b></div>`).join("");
    $("simu-vois").textContent = r.vois;
  };
  s.params.forEach((q) => {
    if (q.type === "range") $("sp-" + q.k).addEventListener("input", (ev) => { p[q.k] = +ev.target.value; $("sv-" + q.k).textContent = q.fmt(p[q.k]); maj(); });
  });
  $("simu-page").querySelectorAll("[data-seg]").forEach((b) => { b.onclick = () => { p[b.dataset.seg] = b.dataset.v; $("simu-page").querySelectorAll(`[data-seg="${b.dataset.seg}"]`).forEach((x) => x.setAttribute("aria-pressed", x === b)); maj(); }; });
  $("simu-page").querySelectorAll("[data-agir]").forEach((b) => { b.onclick = () => { s.agir(b.dataset.agir, p, e); maj(); }; });
  maj();
}

/* ------------------------------------------------------------------ Aide-mémoire */
let AIDE = null;
let ficheIci = memoire.lire("ap-aide", "pandas");
async function ouvrirAide() {
  if (!AIDE) {
    try { AIDE = await (await fetch("/static/contenus/aide.json")).json(); } catch (e) { $("aide-page").innerHTML = '<p class="soft">Les aide-mémoire n\'ont pas pu être chargés. Relancer l\'application.</p>'; return; }
  }
  if (!COURS) { try { COURS = await (await fetch("/static/contenus/cours.json")).json(); } catch (e) { /* lien vers le cours absent */ } }
  if (!AIDE.some((f) => f.id === ficheIci)) ficheIci = AIDE[0].id;
  rendreAide();
}
function rendreAide() {
  const f = AIDE.find((x) => x.id === ficheIci);
  $("aide-nav").innerHTML = listeGauche(groupesDe(AIDE), f.id, "data-fiche");
  centrerActif($("aide-nav"));
  $("aide-nav").querySelectorAll("[data-fiche]").forEach((b) => { b.onclick = () => { ficheIci = b.dataset.fiche; memoire.ecrire("ap-aide", ficheIci); rendreAide(); scrollTo(0, 0); }; });
  const aDuCode = f.blocs.some((b) => b.genre === "code");
  const cours = f.cours && COURS ? COURS.find((c) => c.id === f.cours) : null;
  const terme = (b, t) => (b.genre === "tex" ? `<dt class="tex">${tex(t)}</dt>` : b.genre === "texte" ? `<dt class="txt">${esc(t)}</dt>` : `<dt><code>${esc(t)}</code></dt>`);
  $("aide-page").innerHTML = `<div class="aide-tete"><div><div class="crumb">Aide-mémoire <span>/</span> ${esc(f.groupe)} <span>·</span> tient sur une page A4</div><h1>${esc(f.titre)}</h1><p class="lead">${esc(f.lead)}</p></div>
      <div class="aide-actions">${aDuCode ? '<button type="button" class="sim-btn" id="aide-copier">Copier le code</button>' : ""}<button type="button" class="sim-btn principal" id="aide-imprimer">Imprimer la page</button></div></div>
    <div class="fiches">${f.blocs.map((b) => `<section class="fiche"><h2 style="color:var(--${b.couleur})">${esc(b.titre)}</h2><dl>${b.lignes.map(([t, s]) => terme(b, t) + `<dd>${esc(s)}</dd>`).join("")}</dl></section>`).join("")}</div>
    <div class="pieges"><b>Pièges fréquents</b>${f.pieges.map((p) => `<span>${esc(p)}</span>`).join("")}</div>
    ${cours ? `<p class="aide-cours">Pour comprendre d'où ça vient : <a href="#cours" data-chap="${cours.id}">le cours « ${esc(cours.titre)} »</a></p>` : ""}
    <p class="soft petit" id="aide-etat" aria-live="polite"></p>`;
  const lien = $("aide-page").querySelector("[data-chap]");
  if (lien) lien.onclick = (ev) => { ev.preventDefault(); chapitreIci = lien.dataset.chap; memoire.ecrire("ap-cours", chapitreIci); aller("cours"); };
  $("aide-imprimer").onclick = () => window.print();
  if (aDuCode) $("aide-copier").onclick = async () => {
    const code = f.blocs.filter((b) => b.genre === "code").map((b) => `# ${b.titre}\n` + b.lignes.map(([t, s]) => `${t}  # ${s}`).join("\n")).join("\n\n");
    let ok = false;
    try { await navigator.clipboard.writeText(code); ok = true; } catch (e) {
      const zone = document.createElement("textarea"); zone.value = code; zone.style.position = "fixed"; zone.style.opacity = "0"; document.body.appendChild(zone); zone.select();
      try { ok = document.execCommand("copy"); } catch (e2) { ok = false; } zone.remove();
    }
    $("aide-copier").textContent = ok ? "Copié" : "Copie refusée"; $("aide-etat").textContent = ok ? "Le code de la fiche est dans le presse-papiers, avec une explication en commentaire sur chaque ligne." : "Le navigateur a refusé la copie. Sélectionner le code à la main.";
    setTimeout(() => { if ($("aide-copier")) $("aide-copier").textContent = "Copier le code"; }, 1800);
  };
}

/* Si la page s'ouvre directement sur une de ces rubriques, app.js l'a montrée avant que ce fichier soit chargé */
if (["cours", "simulateurs", "aide"].includes(location.hash.slice(1))) montrerVue();
