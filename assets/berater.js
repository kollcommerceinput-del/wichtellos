// /was-schenke-ich/: Person, Anlass, Budget → Ideen mit Produkt (daten.json aus build.py berater_page). Alles im Browser.
(async () => {
  'use strict';
  const box = document.querySelector('[data-berater]');
  if (!box) return;
  const $ = (i) => document.getElementById('gb-' + i);
  let D;
  try { D = await (await fetch(box.dataset.berater)).json(); } catch { $('fehler').hidden = false; return; }
  const st = { w: '', a: '', b: 0, s: 0 };
  let offen = '';
  const FRISCH = D.stand && Date.now() - Date.parse(D.stand) < 864e5; // Preis höchstens 24 Std. zeigen
  const name = (l, k) => l.find((x) => x[0] === k)[1];
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; };
  const suche = (i) => 'https://www.amazon.de/s?' + new URLSearchParams({ k: i.q, rh: 'p_36:-' + i.b * 100, tag: D.tag });
  const hin = (i, fokus) => {
    $(i).scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    if (fokus) $(i).focus({ preventScroll: true });
  };
  const knoepfe = (ziel, liste, wahl, tun) => {
    $(ziel).replaceChildren(...liste.map(([k, n, e]) => {
      const b = el('button');
      b.type = 'button';
      if (e) { const s = el('span', '', e); s.setAttribute('aria-hidden', 'true'); b.append(s); }
      b.append(n);
      b.dataset.k = k;
      b.setAttribute('aria-pressed', String(k === wahl));
      b.addEventListener('click', () => {
        if (k === wahl && $(ziel).classList.contains('zu')) { offen = ziel; zeig(); return; }
        offen = '';
        tun(k);
      });
      return b;
    }));
    $(ziel).classList.toggle('zu', !!wahl && offen !== ziel);
  };
  // passende Ideen: mit Produktbild zuerst, dann nah am Budget und möglichst genau auf Person/Anlass
  const treffer = () => D.ideen.filter((i) => i.w.includes(st.w) && i.a.includes(st.a) && i.b <= st.b)
    .map((i, n) => [i, (st.b - i.b) + (i.a.length + i.w.length) * 0.8 + n * 0.001 + (i.p ? 0 : 1000)])
    .sort((x, y) => x[1] - y[1]).map((x) => x[0]);
  const karte = (i) => {
    const k = el('article', 'gb-karte');
    const a = el('a', 'gb-knopf', i.p ? 'Bei Amazon ansehen*' : 'Bei Amazon suchen*');
    a.href = i.p ? i.p.url : suche(i);
    a.target = '_blank';
    a.rel = 'sponsored nofollow noopener';
    a.setAttribute('aria-label', i.n + ' bei Amazon ansehen, Werbelink');
    if (i.p) {
      const f = a.cloneNode();
      f.className = 'gb-foto';
      f.tabIndex = -1;
      f.setAttribute('aria-hidden', 'true');
      const b = el('img');
      b.referrerPolicy = 'no-referrer';
      b.loading = 'lazy';
      b.alt = '';
      b.src = i.p.img;
      f.append(b);
      k.append(f);
    }
    k.append(el('h3', '', i.n), el('p', '', i.t));
    if (i.p) {
      k.append(el('p', 'gb-titel', i.p.titel));
      if (FRISCH && i.p.preis) k.append(el('p', 'gb-preis', i.p.preis), el('p', 'gb-stand', 'inkl. MwSt., Stand ' + D.text + ', Preis kann sich ändern'));
    }
    k.append(a);
    return k;
  };
  function zeig() {
    knoepfe('wer', D.wer, st.w, (k) => { st.w = k; if (!D.gueltig[k].includes(st.a)) st.a = ''; st.s = 0; zeig(); hin(st.a && st.b ? 'titel' : 'h2'); });
    $('s2').hidden = !st.w;
    if (st.w) knoepfe('anl', D.gueltig[st.w].map((k) => D.anl.find((x) => x[0] === k)), st.a, (k) => { st.a = k; st.s = 0; zeig(); hin(st.b ? 'titel' : 'h3'); });
    $('s3').hidden = !st.a;
    knoepfe('bud', D.budgets.map((b) => [b, 'bis ' + b + ' €']), st.b, (k) => { st.b = k; st.s = 0; zeig(); hin('titel', true); });
    $('s4').hidden = !(st.a && st.b);
    if (!st.a || !st.b) return;
    $('titel').textContent = `${name(D.wer, st.w)}, ${name(D.anl, st.a)}, bis ${st.b} €`;
    const t = treffer();
    const sechs = t.length <= 6 ? t : Array.from({ length: 6 }, (_, n) => t[(st.s + n) % t.length]);
    $('liste').replaceChildren(...sechs.map(karte));
    $('mehr').hidden = t.length <= 6;
    history.replaceState(null, '', '#' + [st.w, st.a, st.b].join('-'));
  }
  const ausLink = () => {
    const h = location.hash.slice(1).split('-');
    if (!(D.gueltig[h[0]] || []).includes(h[1]) || !D.budgets.includes(+h[2])) return false;
    Object.assign(st, { w: h[0], a: h[1], b: +h[2], s: 0 });
    offen = '';
    return true;
  };
  $('mehr').addEventListener('click', () => { st.s = (st.s + 6) % treffer().length; zeig(); hin('titel', true); });
  addEventListener('hashchange', () => { if (ausLink()) { zeig(); hin('titel', true); } });
  const direkt = ausLink();
  zeig();
  if (direkt) hin('titel');
})();
