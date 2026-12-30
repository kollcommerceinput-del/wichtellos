// 3D-Päckchen: /links/ (Geschenke aufmachen) und /paeckchen-verschicken/ (Gruß im Link, Inhalt steht nur nach dem #). Ohne Bibliothek.
(() => {
const $ = (i) => document.getElementById('pk-' + i);
const wald = $('wald');
if (!wald) return;
const BILD = '/fotos/onni-finder/';
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; };
const ruhig = matchMedia('(prefers-reduced-motion:reduce)').matches;
// Papier: Grundfarbe, Band, Muster
const PAPIER = [
  ['#e9c9c4', '#a3262a', 'radial-gradient(circle at 50% 50%,#fff 3px,#0000 3.6px)'],
  ['#4f7f8c', '#f4e3b5', 'repeating-linear-gradient(45deg,#ffffff2e 0 5px,#0000 5px 15.6px)', '22px 22px'],
  ['#e8b13a', '#7a2f1d', 'radial-gradient(circle at 25% 25%,#fff8 3px,#0000 3.6px),radial-gradient(circle at 75% 75%,#fff8 3px,#0000 3.6px)'],
  ['#f3ead7', '#3f7350', 'linear-gradient(90deg,#3f735040 2px,#0000 2px),linear-gradient(#3f735040 2px,#0000 2px)', '18px 18px'],
  ['#b7432f', '#f3dca6', 'radial-gradient(circle at 50% 50%,#f3dca6 2.4px,#0000 3px)', '18px 18px'],
  ['#8a9fc4', '#fff6e2', 'repeating-linear-gradient(90deg,#ffffff38 0 5px,#0000 5px 11px)', '22px 22px'],
];
const PLATZ = [['19%', '45%', .84, -26, 82, 66], ['50%', '43.5%', .84, 18, 74, 86], ['81%', '45%', .84, 32, 84, 60],
               ['19%', '66%', 1, 24, 80, 80], ['50%', '64.5%', 1, -22, 90, 62], ['81%', '66%', 1, -34, 76, 84]];
function flaeche(b, h, tr, dunkel, oben) {
  const f = el('div', 'f' + (oben ? ' top' : ''));
  f.style.cssText = `width:${b}px;height:${h}px;left:${-b / 2}px;top:${-h / 2}px;transform:${tr};--dunkel:${dunkel}`;
  return f;
}
function quader(b, h, y, ohneDeckel) {
  const q = el('div', 'q');
  const m = `translateY(${y - h / 2}px) `;
  q.append(flaeche(b, h, m + `translateZ(${b / 2}px)`, 0), flaeche(b, h, m + `rotateY(90deg) translateZ(${b / 2}px)`, .26),
           flaeche(b, h, m + `rotateY(-90deg) translateZ(${b / 2}px)`, .14), flaeche(b, h, m + `rotateY(180deg) translateZ(${b / 2}px)`, .3));
  if (!ohneDeckel) q.append(flaeche(b, b, `translateY(${y - h}px) rotateX(90deg)`, -0, true));
  else {
    const i = el('div', 'innen');
    i.style.cssText = `width:${b - 4}px;height:${b - 4}px;left:${2 - b / 2}px;top:${2 - b / 2}px;transform:translateY(${y - h + 2}px) rotateX(90deg)`;
    q.append(i);
  }
  return q;
}
function paeckchen(i) {
  const [x, y, s, d, b, h] = PLATZ[i], [p, band, m, mg] = PAPIER[i];
  const pl = el('div', 'platz warte');
  pl.style.cssText = `--x:${x};--y:${y};--s:${s};--d:${d}deg;--p:${p};--b:${band};--m:${m};${mg ? `--mg:${mg};` : ''}--w:${i * .83}s`;
  const dr = el('div', 'dreh');
  const dk = el('div', 'q deckel');
  dk.append(quader(b + 8, 18, -h + 6));
  const o = -h - 12;
  [[-34, 20, 's'], [2, 20, 's s2'], [-34, 110, 's'], [2, 110, 's s2']].forEach(([l, w, c]) => {
    const t = el('div', c);
    t.style.cssText = `left:${l}px;top:${o - 24}px;transform-origin:${-l}px 24px;transform:rotateY(${w}deg)`;
    dk.append(t);
  });
  const kn = el('div', 'kn');
  kn.style.cssText = `left:-7px;top:${o - 10}px;transform:translateZ(5px)`;
  dk.append(kn);
  dr.append(quader(b, h, 0, true), dk);
  pl.append(el('div', 'schatten'), dr);
  return pl;
}

// Szene ganz ins Bild holen, falls schon gescrollt wurde
const ansehen = () => { const r = wald.getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight + 40) wald.scrollIntoView({ block: 'start', behavior: ruhig ? 'auto' : 'smooth' }); };
if ($('daten')) aufmachen(); else verschicken();

function aufmachen() {
const D = JSON.parse($('daten').textContent);
const frisch = Date.now() - Date.parse(D.stand) < 864e5; // Preis höchstens 24 Std. zeigen
const TAG = Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5); // jeden Tag liegt etwas anderes zuerst drin
let anlass = D.anlaesse[0].k, jetzt = null, nr = 0;

function aufbau() {
  $('anlass').replaceChildren(...D.anlaesse.map((a) => {
    const b = el('button', '', a.n);
    b.type = 'button';
    b.setAttribute('aria-pressed', a.k === anlass);
    b.onclick = () => { anlass = a.k; aufbau(); };
    return b;
  }));
  const wer = D.anlaesse.find((a) => a.k === anlass).wer;
  $('buehne').replaceChildren(...wer.map((w, i) => paeckchen(i)));
  $('tasten').replaceChildren(...wer.map((w, i) => {
    const t = el('button', 'taste');
    t.type = 'button';
    t.style.cssText = `--x:${PLATZ[i][0]};--y:${PLATZ[i][1]}`;
    t.setAttribute('aria-label', 'Geschenk aufmachen: ' + w.n);
    t.append(el('span', 'schild', w.n));
    t.onclick = () => auf(i);
    return t;
  }));
}
function auf(i) {
  jetzt = i; nr = TAG;
  const pl = $('buehne').children[i], W = wald.clientWidth, H = wald.clientHeight;
  pl.style.setProperty('--x0', PLATZ[i][0].replace('%', '') / 100 * W + 'px');
  pl.style.setProperty('--y0', PLATZ[i][1].replace('%', '') / 100 * H + 'px');
  pl.style.setProperty('--mx', W * .53 + 'px');
  wald.style.setProperty('--my', Math.max(512, Math.min(H - 118, 580, innerHeight - 118)) + 'px');
  pl.classList.add('auf');
  wald.classList.add('offen');
  vorladen(i, TAG);
  $('onni').src = BILD + 'onni-daumen.webp';
  ansehen();
  setTimeout(karte, ruhig ? 0 : 520);
}
// Bilder kurz vorher laden, damit die Karte nicht leer aufgeht
function vorladen(i, n) {
  const g = D.anlaesse.find((a) => a.k === anlass).wer[i].g;
  [n, n + 1].forEach((x) => { const im = new Image(); im.referrerPolicy = 'no-referrer'; im.src = g[x % g.length].img; });
}
function karte() {
  if (jetzt === null) return;
  const w = D.anlaesse.find((a) => a.k === anlass).wer[jetzt], g = w.g[nr % w.g.length];
  const k = el('article', 'k');
  const link = (c, t) => { const a = el('a', c, t); a.href = g.url; a.target = '_blank'; a.rel = 'sponsored nofollow noopener'; return a; };
  const f = link('bild'), im = el('img');
  im.referrerPolicy = 'no-referrer'; im.alt = g.n; im.src = g.img;
  f.append(im); f.tabIndex = -1;
  k.append(f, el('h2', '', g.n), el('p', 'satz', '„' + g.t + '“'));
  if (frisch) k.append(el('p', 'preis', g.preis), el('p', 'stand', `inkl. MwSt., Stand ${D.text}, Preis kann sich ändern`));
  k.append(link('kauf', 'Bei Amazon ansehen*'), el('p', 'werb', '* Werbelink. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.'));
  const n = el('div', 'nav'), a = el('button', '', 'Noch eins!'), z = el('button', '', 'Zurück');
  a.type = z.type = 'button';
  a.onclick = () => { nr++; vorladen(jetzt, nr); karte(); };
  z.onclick = zu;
  n.append(z, a);
  $('karte').replaceChildren(k, n);
}
function zu() {
  const i = jetzt;
  jetzt = null;
  $('karte').replaceChildren();
  wald.classList.remove('offen');
  $('buehne').children[i].classList.remove('auf');
  $('onni').src = BILD + 'onni-hallo.webp';
  $('sagt').textContent = 'Und wer kommt als Nächstes dran?';
  $('tasten').children[i].focus({ preventScroll: true });
}
addEventListener('keydown', (e) => { if (e.key === 'Escape' && jetzt !== null) zu(); });
// Wischen oder Maus bewegen dreht die Päckchen
if (!ruhig) {
  let ziel = 0, ist = 0, lauf = 0;
  const schritt = () => { ist += (ziel - ist) * .12; wald.style.setProperty('--ry', ist.toFixed(2)); lauf = Math.abs(ziel - ist) > .05 ? requestAnimationFrame(schritt) : 0; };
  wald.addEventListener('pointermove', (e) => { const r = wald.getBoundingClientRect(); ziel = ((e.clientX - r.left) / r.width - .5) * 44; if (!lauf) lauf = requestAnimationFrame(schritt); });
}
aufbau();
new Image().src = BILD + 'onni-daumen.webp';
setTimeout(() => D.anlaesse[0].wer.forEach((w, i) => vorladen(i, TAG)), 600);
}

function verschicken() {
const GRUSS = [
  ['neu', 'Neues Jahr', 'Frohes neues Jahr', ['Im Päckchen ist ein ganzes neues Jahr. Ich hab es geschüttelt: Es klingt nach Lachen!', 'Ich hab dir Glück eingepackt. Es war ganz zappelig und wollte schon vorher raus.', 'Lauter neue Tage, alle noch ohne Flecken. Nur auf einem ist ein Kekskrümel. Das war ich.']],
  ['geb', 'Geburtstag', 'Alles Gute zum Geburtstag', ['Ich hab dir eine Umarmung eingepackt. Sie ist klein, aber sie hält lange.', 'Ein Jahr mehr heißt: ein Stück Kuchen mehr. So rechnen wir im Wichtelwald.', 'Ulla hat für dich gesungen. Ich hab schnell den Deckel draufgemacht, damit nichts rausfällt.']],
  ['danke', 'Danke', 'Danke', ['Da drin ist ein großes Danke. Ich musste mich auf den Deckel setzen, damit er zugeht.', 'Du hast etwas Gutes gemacht. Ich hab es genau gesehen, trotz Mütze.']],
  ['bess', 'Gute Besserung', 'Gute Besserung', ['Ein Löffel Waldhonig, eine Decke und ganz viel Ruhe. Ulla passt auf, dass keiner stört.', 'Ich hab dir warmen Tee eingepackt. Na ja, den Dampf davon. Der Rest ist unterwegs ausgelaufen.']],
  ['so', 'Einfach so', 'Einfach so', ['Kein Geburtstag, kein Feiertag. Ich wollte nur, dass du heute ein Päckchen bekommst.', 'Da hat jemand an dich gedacht. Ich weiß auch, wer. Steht ja drauf.']],
];
const jetztT = new Date(), NEUJAHR = (jetztT.getMonth() === 11 && jetztT.getDate() > 27) || (jetztT.getMonth() === 0 && jetztT.getDate() < 11);
const LISTE = GRUSS.filter((g) => g[0] !== 'neu' || NEUJAHR);
const st = { f: '', v: '', a: LISTE[0][0], s: 0, p: 4, x: '' };
const gr = (a) => GRUSS.find((g) => g[0] === a) || GRUSS[4];
// Größe und Platz des einen großen Päckchens
function stell(x, y, s) {
  PLATZ[0] = [x, y, s, -28, 92, 78]; const P = PAPIER[0]; PAPIER[0] = PAPIER_ALLE[st.p];
  const k = paeckchen(0); PAPIER[0] = P; $('buehne').replaceChildren(k); return k;
}
const PAPIER_ALLE = PAPIER.slice();
function schild() { $('anh').replaceChildren('Für ' + (st.f.trim() || 'dich')); if (st.v.trim()) $('anh').append(el('small', '', 'von ' + st.v.trim())); }
const adresse = () => location.origin + location.pathname + '#' + new URLSearchParams({ f: st.f.trim(), v: st.v.trim(), a: st.a, p: st.p, x: st.x.trim() });
function link() {
  const n = st.f.trim();
  $('wa').href = 'https://wa.me/?text=' + encodeURIComponent((n ? n + ', hier' : 'Hier') + ' ist ein Päckchen für dich! 🎁 Tipp drauf und mach es auf:\n' + adresse());
}
function knoepfe(ziel, liste, wahl, tun) {
  $(ziel).replaceChildren(...liste.map(([k, n, stil]) => {
    const b = el('button', '', stil ? '' : n); b.type = 'button'; b.setAttribute('aria-pressed', k === wahl);
    if (stil) { b.style.cssText = stil; b.setAttribute('aria-label', n); }
    b.onclick = () => { tun(k); bau(); }; return b;
  }));
}
function spruch() { const t = gr(st.a)[3]; st.x = t[st.s % t.length]; $('text').value = st.x; }
function bau() {
  knoepfe('wozu', LISTE.map((g) => [g[0], g[1]]), st.a, (k) => { st.a = k; st.s = 0; spruch(); });
  knoepfe('farbe', PAPIER_ALLE.map((p, i) => [i, 'Papier ' + (i + 1), `--p:${p[0]};--b:${p[1]}`]), st.p, (k) => { st.p = k; });
  stell('63%', '66%', 1.25); schild(); $('anh').style.top = '236px'; link();
}
function empfang(probe) {
  wald.classList.remove('klein'); wald.classList.add('gross');
  $('form').hidden = true; $('info').hidden = true; $('titel').textContent = 'Du hast Post!';
  const H = wald.clientHeight, W = wald.clientWidth, k = stell('50%', '56%', 2);
  schild(); $('anh').style.top = H * .56 + 30 + 'px';
  const t = el('button', 'tipp'); t.type = 'button'; t.setAttribute('aria-label', 'Päckchen aufmachen');
  const s = el('p', 'onnisagt', 'Tipp auf das Päckchen!'); wald.append(s, t);
  t.onclick = () => {
    t.remove(); s.remove(); $('anh').hidden = true;
    k.style.setProperty('--x0', W / 2 + 'px'); k.style.setProperty('--y0', H * .56 + 'px'); k.style.setProperty('--mx', W * .58 + 'px');
    wald.style.setProperty('--my', H - 110 + 'px'); k.style.setProperty('--s', 1.35); k.classList.add('auf'); wald.classList.add('offen'); $('onni').src = BILD + 'onni-daumen.webp';
    setTimeout(() => {
      const c = el('article', 'gruss'), n = st.f.trim(), h = gr(st.a)[2];
      c.append(el('h2', '', n ? `${h}, ${n}!` : h + '!'), el('p', '', st.x));
      c.append(el('p', 'von', st.v.trim() ? `Von ${st.v.trim()}, gebracht von Onni` : 'Gebracht von Onni'));
      $('drin').append(c); $('danach').hidden = false;
      if (probe) { $('selbst').textContent = 'Zurück zum Verschicken'; $('selbst').onclick = (e) => { e.preventDefault(); zurueck(); }; }
    }, ruhig ? 0 : 560);
  };
}
function zurueck() {
  wald.className = 'wald klein'; $('drin').replaceChildren(); $('danach').hidden = true; $('form').hidden = false; $('info').hidden = false; $('anh').hidden = false;
  $('titel').textContent = 'Verschick ein Päckchen!'; $('onni').src = BILD + 'onni-hallo.webp'; bau(); $('wa').focus();
}
for (const [i, k] of [['fuer', 'f'], ['von', 'v'], ['text', 'x']]) $(i).addEventListener('input', () => { st[k] = $(i).value; schild(); link(); });
$('neu').onclick = () => { st.s++; spruch(); link(); };
$('form').onsubmit = (e) => e.preventDefault();
$('probe').onclick = () => { empfang(true); wald.scrollIntoView({ block: 'start' }); };
$('kopie').onclick = async () => { let ok = true; try { await navigator.clipboard.writeText(adresse()); } catch { ok = false; } $('kopie').textContent = ok ? 'Link ist kopiert' : 'Kopieren ging nicht, bitte WhatsApp nehmen'; setTimeout(() => { $('kopie').textContent = 'Link kopieren'; }, 3000); };
addEventListener('hashchange', () => location.reload());
const h = new URLSearchParams(location.hash.slice(1));
if (h.get('x')) {
  st.f = (h.get('f') || '').slice(0, 24); st.v = (h.get('v') || '').slice(0, 24); st.a = gr(h.get('a'))[0];
  st.p = PAPIER_ALLE[+h.get('p')] ? +h.get('p') : 4; st.x = h.get('x').slice(0, 220);
  empfang(false);
} else { spruch(); bau(); }
}
})();
