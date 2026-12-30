// Onnis Geschenkefinder, TESTSEITE (Toni 10.12.). Vier Fragen (für wen, Anlass + Budget, Interessen, Art) → Onni packt drei Ideen aus,
// jede mit einem „Weil …“-Satz. Alles im Browser; der Geschenkesack liegt nur im localStorage bzw. im Link nach „#sack=“.
// Daten: <Testordner>/ideen.json = [Name, Text, Suche, wer, bis €, mag, anlass, art, saison, prov, shop-url] (finder_ideen.export).
(async () => {
  'use strict';
  const box = document.querySelector('[data-finder]');
  if (!box) return;
  const C = JSON.parse(box.querySelector('script[type="application/json"]').textContent);
  const $ = (s) => box.querySelector(s);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const RUHIG = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ANL = Object.fromEntries(C.anlaesse.map((a) => [a[0], a]));
  const HART = new Set(C.hart);
  const MAGN = Object.fromEntries(C.mag);
  const ART = Object.fromEntries(C.arten.map((a) => [a[0], a]));
  const PERS = Object.fromEntries(C.personen.map((p) => [p[0], p]));
  // Ab 50 € feste Preisspannen (30.12.: bei „darf mehr kosten“ kamen Geschenke unter 20 €): Obergrenze → Untergrenze
  const AB = (b) => C.spannen[b] || 0;
  const euro = (b) => (b >= 9999 ? `über ${AB(b)} €` : AB(b) ? `${AB(b)} bis ${b} €` : `bis ${b} €`);

  // ---------- Onni-Bilder/-Videos (fehlt eine Datei: gestrichelter Platzhalter mit Namen) ----------
  const media = (key) => {
    const m = C.media[key] || { bild: '', video: '', ph: '', name: key };
    const fig = document.createElement('figure');
    fig.className = 'of-media';
    const platzhalter = () => {
      fig.classList.add('of-ph');
      fig.innerHTML = (m.ph ? `<img src="${esc(m.ph)}" alt="">` : '<span class="of-ph-emoji" aria-hidden="true">🎁</span>')
        + `<span class="of-ph-text">Platzhalter: ${esc(m.name)}</span>`;
    };
    if (m.video && !RUHIG) {
      const v = document.createElement('video');
      Object.assign(v, { muted: true, autoplay: true, playsInline: true, loop: !!m.loop, poster: m.bild });
      v.setAttribute('aria-hidden', 'true');
      v.addEventListener('error', platzhalter);
      v.src = m.video;
      fig.append(v);
    } else if (m.bild) {
      const img = new Image();
      img.alt = '';
      img.addEventListener('error', platzhalter);
      img.src = m.bild;
      fig.append(img);
    } else platzhalter();
    return fig;
  };
  const figur = $('#of-figur');
  const zeigeOnni = (key) => { figur.replaceChildren(media(key)); };
  const sag = (text) => { $('#of-blase').textContent = text; };
  const wackel = (el) => { if (RUHIG) return; el.classList.remove('of-wackeln'); void el.offsetWidth; el.classList.add('of-wackeln'); };
  const SPRUECHE = ['Hihi, das kitzelt!', 'Ich habe schon eine Idee im Sack …', 'Psst, ich verrate nichts.', 'Geschenke suchen ist mein Lieblingsjob!'];
  figur.addEventListener('click', () => { wackel(figur); sag(SPRUECHE[Math.floor(Math.random() * SPRUECHE.length)]); });
  zeigeOnni('hallo');

  // ---------- Daten laden ----------
  let IDEEN;
  try {
    IDEEN = (await (await fetch(C.src)).json()).map(([n, t, q, w, b, m, a, r, s, p, u, pr, bd, prs]) => ({
      n, t, q, w: w.split(' '), b, m: m ? m.split(' ') : [], a: a ? a.split(' ') : [], r: r ? r.split(' ') : [], s, p, u, pr,
      bd: bd || [b], prs: prs || {} }));
  } catch {
    $('#of-frage').innerHTML = '<p>Onnis Ideen konnten nicht geladen werden. Bitte lade die Seite neu.</p>';
    return;
  }
  // ---------- Hobbys (425 wie im alten Generator): Ideen aus Vorlagen, Produkte werden nachgeladen ----------
  const ALLE_PERS = ['mann', 'frau', 'freund', 'teen', 'kollege', 'papa', 'partner', 'mama', 'kind', 'opa', 'oma', 'paar'];
  let HOBPR = null, hobLaden = null;
  const hobbyProdukte = () => hobLaden || (hobLaden = fetch(C.hobbySrc).then((r) => r.json()).then((d) => { HOBPR = d; }).catch(() => { HOBPR = {}; }));
  const HOB = [];
  for (const [L, K, mag, typ, fl] of C.hobbys) {
    for (const [n, t, q, b, kindOk] of C.bausteine[typ] || C.bausteine.a) {
      const w = ALLE_PERS.filter((x) => !(x === 'kind' && !(fl === 'k' && kindOk)) && !(fl === '18' && ['teen', 'kollege'].includes(x)));
      const i = { n: n.replace(/\{L\}/g, L).replace(/\{K\}/g, K), t: t.replace(/\{L\}/g, L).replace(/\{K\}/g, K), q: q.replace(/\{L\}/g, L),
        w, b, bd: [b], prs: {}, m: [mag], a: [], r: [], s: '', p: 1, u: '', hob: L.toLowerCase() };
      Object.defineProperty(i, 'pr', { get() { return HOBPR && HOBPR[this.q]; } });
      HOB.push(i);
    }
  }
  const NACH_NAME = new Map([...HOB, ...IDEEN].map((i) => [i.n, i]));
  // Hobby im Suchtext? „Angeln“, „angelt“, „Papa geht gern angeln“, „Modellbahn“ …
  const HOB_NAMEN = [...new Set(C.hobbys.map((h) => h[0].toLowerCase()))];
  const findeHobbys = (text) => {
    const t = text.toLowerCase();
    const woerter = t.split(/[^\p{L}\d]+/u).filter((w) => w.length >= 3);
    // Verb-Endungen weg: angeln/angelt → angel, stricken/strickt → strick, backen/backt → back
    const stamm = (w) => w.replace(/(en|er|st|t|e|n)$/, '');
    return HOB_NAMEN.filter((h) => (h.includes(' ') || h.includes('-')) ? t.includes(h)
      : woerter.some((w) => w === h || (stamm(h).length >= 4 && stamm(w) === stamm(h))));
  };
  let suchHobbys = [];

  // ---------- Zustand ----------
  const heute = new Date(), mon = heute.getMonth() + 1, tag = heute.getDate();
  const anlassVorschlag = () => {
    if (mon === 12 && tag <= 24) return 'weih';
    if (mon === 11) return 'weih';
    if (mon === 2 && tag <= 14) return 'val';
    if (mon === 3 || (mon === 4 && tag <= 20)) return 'ost';
    if (mon === 5 && tag <= 12) return 'mutt';
    return 'geb';
  };
  const st = { p: null, anlass: anlassVorschlag(), budget: 0, mag: new Set(), art: new Set(), q: '' };
  let modus = 'schritt';  // 'schritt' = geführte Fragen, 'direkt' = alle Filter + Suchfeld (Toni 10.12.)
  let schritt = 0, maxB = 0, gezeigt = [];
  const gesperrt = new Set(), gesehen = new Set(), langweilig = new Set();

  const sektionen = ['#of-frage', '#of-auspacken', '#of-ergebnis', '#of-sack'];
  const zeige = (sel) => {
    sektionen.forEach((s) => { $(s).hidden = s !== sel; });
    const goenn = document.querySelector('.of-goenn'); if (goenn) goenn.hidden = sel !== '#of-ergebnis';  // keine Werbung während der Fragen
    $('#of-fortschritt').style.visibility = sel === '#of-frage' ? '' : 'hidden';
  };
  const fokus = (sel) => { const h = $(sel + ' h2'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } };
  const nachOben = () => { const r = box.getBoundingClientRect(); if (r.top < 0) box.scrollIntoView({ behavior: RUHIG ? 'auto' : 'smooth' }); };

  // ---------- Fragen ----------
  const karte = (v, emoji, text, an, breit) =>
    `<button type="button" class="of-karte${breit ? ' of-breit' : ''}" data-v="${esc(v)}" aria-pressed="${an}">${emoji ? `<span aria-hidden="true">${emoji}</span>` : ''}${esc(text)}</button>`;
  const chip = (v, text, an) => `<button type="button" class="of-chip" data-v="${esc(v)}" aria-pressed="${an}">${esc(text)}</button>`;
  const fuerName = () => (st.p ? st.p[4] : 'die Person');
  const mehrzahl = () => !!(st.p && st.p[5]);
  let alleAnlaesse = false;

  // Häufige Anlässe je Jahreszeit (30.12.): Weihnachten nur von Oktober bis 24.12., Valentin im Winter, Mutter- und Vatertag im Frühling
  const HAEUFIG = ['geb', 'danke', ...(mon >= 10 && !(mon === 12 && tag > 24) ? ['weih', 'wicht', 'niko'] : []), ...(mon <= 2 || (mon === 12 && tag > 24) ? ['val'] : []),
    ...(mon >= 3 && mon <= 6 ? ['mutt', 'vat'] : []), ...C.anlaesse.map((a) => a[0]).filter((a) => ['bess', 'gast', 'hoch', 'einzug', 'ruhe'].includes(a))];
  // Interessen: erst die zwölf typischen je Person, der Rest hinter „mehr“ (30.12.: 35 auf einmal waren zu viel)
  const MAG_FUER = {
    frau: 'gemuetlich garten lesen kochen kaffee kreativ beauty deko lustig spiele reisen suess', mann: 'technik grillen heimwerken kaffee lustig spiele draussen fahrzeug fan musik tv suess',
    oma: 'garten gemuetlich lesen kochen kaffee kreativ spiele tiere suess deko schlaf reisen', opa: 'garten heimwerken lesen kaffee spiele draussen tiere fan technik grillen suess reisen',
    kollege: 'kaffee buero lustig suess garten kochen reisen technik lesen fitness gemuetlich spiele', teen: 'gaming musik handy lustig kreativ mode fitness tv technik suess spiele fan',
    kind: 'spiele kreativ tiere lesen draussen musik lustig fan technik sterne kochen gaming', paar: 'kochen gemuetlich spiele reisen deko kaffee tv garten camping erlebnis grillen genuss' };
  const MAG_GRUPPE = { oma: 'oma', mama: 'frau', partnerin: 'frau', freundin: 'frau', opa: 'opa', papa: 'mann', partner: 'mann', freund: 'mann', kollegin: 'kollege', kollege: 'kollege', teen: 'teen', kind: 'kind', paar: 'paar', gastgeber: 'paar' };
  let alleMag = false;
  const magListe = () => {
    const typisch = MAG_FUER[MAG_GRUPPE[st.p?.[0]] || 'kollege'].split(' ');
    return alleMag ? C.mag : [...C.mag.filter(([k]) => typisch.includes(k) || st.mag.has(k))].sort((a, b) => (typisch.indexOf(a[0]) + 99) % 99 - (typisch.indexOf(b[0]) + 99) % 99);
  };
  const direkt = () => {
    const opt = (v, t, an) => `<option value="${esc(v)}"${an ? ' selected' : ''}>${esc(t)}</option>`;
    $('#of-frage').innerHTML = '<h2>Direkt suchen</h2>'
      + `<label class="of-feld"><b>Stichwort oder Wunsch</b><input type="search" id="of-q" value="${esc(st.q)}" placeholder="z. B. Oma backt gerne, Angeln, Modellbahn" autocomplete="off" enterkeyhint="search" list="of-hobbyliste"></label>`
      + `<datalist id="of-hobbyliste">${[...new Set(C.hobbys.map((h) => h[0]))].sort((a, b) => a.localeCompare(b, 'de')).map((h) => `<option value="${esc(h)}">`).join('')}</datalist>`
      + '<div class="of-felder">'
      + `<label class="of-feld"><b>Für wen?</b><select data-sel="p">${opt('', 'Alle', !st.p)}${C.personen.map((p) => opt(p[0], p[1], st.p && st.p[0] === p[0])).join('')}</select></label>`
      + `<label class="of-feld"><b>Anlass</b><select data-sel="anlass">${opt('', 'Egal', !st.anlass)}${C.anlaesse.map((a) => opt(a[0], a[1], st.anlass === a[0])).join('')}</select></label>`
      + `<label class="of-feld"><b>Budget</b><select data-sel="budget">${opt('', 'Egal', !st.budget)}${C.stufen.map((b) => opt(b, euro(b), st.budget === b)).join('')}</select></label>`
      + '</div><h3>Interessen <span class="of-klein">(mehrere möglich)</span></h3>'
      + `<div class="of-chips" data-k="mag" data-multi>${C.mag.map(([k, t]) => chip(k, t, st.mag.has(k))).join('')}</div>`
      + '<button type="button" class="of-btn of-btn-rot" data-los>🎁 Ideen zeigen</button>'
      + '<div class="of-unten"><button type="button" class="of-link" data-reset>Alle Filter zurücksetzen</button><span></span></div>';
    zeige('#of-frage');
  };
  const frage = () => {
    if (modus === 'direkt') { direkt(); return; }
    const f = $('#of-frage');
    let h = '';
    if (schritt === 0) {
      h = `<h2>Für wen suchst du etwas?</h2><div class="of-karten" data-k="p">${C.personen.map((p) => karte(p[0], p[2], p[1], st.p && st.p[0] === p[0])).join('')}</div>`;
    } else if (schritt === 1) {
      const liste = alleAnlaesse ? C.anlaesse.map((a) => a[0]) : [...new Set([st.anlass, ...HAEUFIG])].filter((a) => ANL[a]);
      h = `<h2>Zu welchem Anlass?</h2><div class="of-chips" data-k="anlass">${liste.map((a) => chip(a, `${ANL[a][2]} ${ANL[a][1]}`, st.anlass === a)).join('')}`
        + `${alleAnlaesse ? '' : '<button type="button" class="of-link" data-mehr>mehr Anlässe …</button>'}</div>`
        + `<h3>Wie viel darf es kosten?</h3><div class="of-karten" data-k="budget">`
        + C.stufen.map((b) => (b >= 9999 ? karte(b, '💎', euro(b), st.budget === b, true) : karte(b, '', euro(b), st.budget === b))).join('')
        + '</div>';
    } else {
      h = `<h2>Was ${mehrzahl() ? 'mögen' : 'mag'} ${esc(st.p ? st.p[3] : 'die Person')}? <span class="of-klein">(mehrere möglich)</span></h2>`
        + `<div class="of-chips" data-k="mag" data-multi>${magListe().map(([k, t]) => chip(k, t, st.mag.has(k))).join('')}`
        + `${alleMag ? '' : '<button type="button" class="of-link" data-mehrmag>mehr Interessen …</button>'}</div>`
        + '<button type="button" class="of-btn of-btn-rot" data-los>🎁 Onni, pack aus!</button>';
    }
    const weiter = schritt === 1 ? '<button type="button" class="of-btn of-btn-rot" data-weiter>Weiter</button>' : '';
    h += weiter + `<div class="of-unten">${schritt > 0 ? '<button type="button" class="of-link" data-zurueck>← Zurück</button>' : '<span></span>'}`
      + (schritt < 2 ? '<button type="button" class="of-link" data-ueberspringen>Überspringen →</button>' : '<span class="of-klein">Jede Frage kann man überspringen.</span>') + '</div>';
    f.innerHTML = h;
    $('#of-fortschritt').querySelectorAll('i').forEach((i, n) => i.classList.toggle('an', n <= schritt));
    zeige('#of-frage');
  };
  const gehe = (n) => {
    schritt = Math.max(0, Math.min(2, n));
    if (schritt === 2) sag(`Fast geschafft! Erzähl mir ein bisschen über ${fuerName()}.`);
    if (schritt === 1 && !st.p) sag('Kein Problem, dann suche ich für alle. Zu welchem Anlass?');
    zeigeOnni(schritt === 0 ? 'hallo' : 'gruebelt');
    frage(); nachOben(); fokus('#of-frage');
  };
  $('#of-frage').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.hasAttribute('data-mehr')) { alleAnlaesse = true; frage(); return; }
    if (b.hasAttribute('data-mehrmag')) { alleMag = true; frage(); return; }
    if (b.hasAttribute('data-weiter') || b.hasAttribute('data-ueberspringen')) { gehe(schritt + 1); return; }
    if (b.hasAttribute('data-zurueck')) { gehe(schritt - 1); return; }
    if (b.hasAttribute('data-los')) { if (modus === 'direkt') st.q = $('#of-q').value.trim(); auspacken(); return; }
    if (b.hasAttribute('data-reset')) { Object.assign(st, { p: null, anlass: '', budget: 0, q: '' }); st.mag.clear(); st.art.clear(); frage(); return; }
    const grp = b.closest('[data-k]');
    if (!grp || !b.dataset.v) return;
    const k = grp.dataset.k, v = b.dataset.v;
    if (k === 'p') {
      st.p = PERS[v]; alleMag = false;
      if (v === 'wichtel') st.anlass = 'wicht';
      if (v === 'gastgeber') st.anlass = 'gast';
      sag(st.p[7]); zeigeOnni('daumen'); wackel(figur);
      setTimeout(() => gehe(1), RUHIG ? 0 : 450);
      frage();
      return;
    }
    if (grp.hasAttribute('data-multi')) {
      const set = st[k];
      set.has(v) ? set.delete(v) : set.add(v);
    } else if (k === 'budget') st.budget = st.budget === +v ? 0 : +v;
    else st[k] = st[k] === v ? '' : v;
    grp.querySelectorAll('button[data-v]').forEach((x) => x.setAttribute('aria-pressed',
      String(grp.hasAttribute('data-multi') ? st[k].has(x.dataset.v) : String(st[k]) === x.dataset.v)));
  });

  $('#of-frage').addEventListener('change', (e) => {
    const k = e.target.dataset.sel;
    if (!k) return;
    const v = e.target.value;
    if (k === 'p') st.p = v ? PERS[v] : null;
    else if (k === 'budget') st.budget = +v || 0;
    else st.anlass = v;
  });
  $('#of-frage').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.target.id === 'of-q') { e.preventDefault(); st.q = e.target.value.trim(); auspacken(); }
  });
  box.querySelectorAll('[data-modus]').forEach((t) => t.addEventListener('click', () => {
    modus = t.dataset.modus;
    box.querySelectorAll('[data-modus]').forEach((x) => x.setAttribute('aria-selected', String(x === t)));
    $('#of-fortschritt').hidden = modus === 'direkt';
    if (modus === 'schritt') st.q = '';
    if (modus === 'direkt') sag('Du weißt schon, was du suchst? Tipp es einfach ein, zum Beispiel „Oma backt gerne“.');
    else sag('Drei Fragen, dann packe ich aus.');
    gehe(modus === 'direkt' ? schritt : 0);
  }));

  // ---------- Suchtext (Direkt-Modus): Personen erkennen, Wortstämme vergleichen ----------
  const WER_WORT = { oma: 'oma', omi: 'oma', großmutter: 'oma', opa: 'opa', opi: 'opa', großvater: 'opa', mama: 'mama', mutter: 'mama', mutti: 'mama',
    papa: 'papa', vater: 'papa', papi: 'papa', freundin: 'freundin', freund: 'freund', kollegin: 'kollegin', kollege: 'kollege', chef: 'kollege',
    chefin: 'kollegin', teenager: 'teen', teenie: 'teen', jugendliche: 'teen', kind: 'kind', kinder: 'kind', sohn: 'kind', tochter: 'kind',
    enkel: 'kind', enkelin: 'kind', enkelkind: 'kind', partnerin: 'partnerin', partner: 'partner', ehefrau: 'partnerin', ehemann: 'partner',
    frau: 'partnerin', mann: 'partner', paar: 'paar', eltern: 'paar', gastgeber: 'gastgeber', gastgeberin: 'gastgeber', wichtel: 'wichtel' };
  const STOPP = new Set(['gern', 'gerne', 'sehr', 'viel', 'mag', 'mögen', 'liebt', 'lieben', 'für', 'und', 'oder', 'die', 'der', 'das', 'den', 'dem',
    'ein', 'eine', 'einen', 'meine', 'mein', 'meinen', 'meiner', 'hat', 'ist', 'macht', 'gut', 'etwas', 'was', 'mit', 'zum', 'zur', 'ich', 'suche',
    'geschenk', 'geschenke', 'geschenkidee', 'idee', 'ideen', 'neue', 'neuen', 'tolle', 'schönes', 'schöne', 'bis', 'euro', 'unter', 'auch', 'immer']);
  // Wort → Interesse (Verben und typische Hobbys); übrige Wörter werden im Namen/Suchbegriff der Ideen gesucht
  const WORT_MAG = { liest: 'lesen', lesen: 'lesen', leseratte: 'lesen', bücher: 'lesen', buch: 'lesen', backt: 'kochen', backen: 'kochen',
    kocht: 'kochen', kochen: 'kochen', strickt: 'kreativ', stricken: 'kreativ', häkelt: 'kreativ', näht: 'kreativ', malt: 'kreativ', bastelt: 'kreativ',
    basteln: 'kreativ', töpfert: 'kreativ', gärtnert: 'garten', garten: 'garten', pflanzen: 'garten', wandert: 'camping', wandern: 'camping',
    zeltet: 'camping', camping: 'camping', zockt: 'gaming', zocken: 'gaming', gamer: 'gaming', konsole: 'gaming', videospiele: 'gaming',
    singt: 'musik', musik: 'musik', reist: 'reisen', verreist: 'reisen', reisen: 'reisen', urlaub: 'reisen', fotografiert: 'foto',
    joggt: 'fitness', läuft: 'fitness', sport: 'fitness', fitness: 'fitness', grillt: 'grillen', grillen: 'grillen', nascht: 'suess',
    schokolade: 'suess', süßes: 'suess', schaut: 'tv', fernsehen: 'tv', filme: 'tv', serien: 'tv', fußball: 'fan', fussball: 'fan',
    radelt: 'fahrzeug', fahrrad: 'fahrzeug', auto: 'fahrzeug', motorrad: 'fahrzeug', kaffee: 'kaffee', tee: 'kaffee', wein: 'wein', bier: 'wein',
    katze: 'tiere', katzen: 'tiere', hund: 'tiere', hunde: 'tiere', tiere: 'tiere', pferde: 'tiere', heimwerker: 'heimwerken', werkelt: 'heimwerken',
    computer: 'pc', handy: 'handy', yoga: 'yoga', sterne: 'sterne', weltall: 'sterne', wellness: 'beauty', schminkt: 'beauty', rätselt: 'spiele',
    rätsel: 'spiele', spielt: 'spiele', spiele: 'spiele', puzzelt: 'spiele', schmuck: 'mode', mode: 'mode', technik: 'technik', deko: 'deko',
    schläft: 'schlaf', gemütlich: 'gemuetlich', lustig: 'lustig', humor: 'lustig', angeln: 'draussen', angelt: 'draussen', angler: 'draussen' };
  // Verben genauer als ihr Interesse: „backt“ soll Backen zeigen, nicht irgendwas aus Kochen & Backen
  const BONUS = { backt: 'back', backen: 'back', kocht: 'koch', strickt: 'strick', häkelt: 'häkel', näht: 'näh', töpfert: 'töpfer', grillt: 'grill',
    liest: 'buch', wandert: 'wander', zeltet: 'zelt', joggt: 'lauf', läuft: 'lauf', radelt: 'fahrrad', schaut: 'film', fotografiert: 'kamera',
    angelt: 'angel', tee: 'tee', kaffee: 'kaffee', katze: 'katze', katzen: 'katze', hund: 'hund', hunde: 'hund', fußball: 'fußball', fussball: 'fußball' };
  // Wortanfang statt irgendwo im Wort: „angel“ soll nicht „Haarspangen“ treffen
  const wortAnfang = (txt, w) => new RegExp(`(^|[^\\p{L}])${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`, 'iu').test(txt);
  let suchStaemme = [], suchMag = new Set(), suchBonus = [];
  const sucheVorbereiten = () => {
    suchStaemme = []; suchMag = new Set(); suchBonus = []; suchHobbys = [];
    if (!st.q) return;
    suchHobbys = findeHobbys(st.q);
    if (suchHobbys.length && !HOBPR) hobbyProdukte();
    for (const w of st.q.toLowerCase().split(/[^\p{L}\d]+/u)) {
      if (w.length < 3 || STOPP.has(w)) continue;
      if (WER_WORT[w]) { if (!st.p && PERS[WER_WORT[w]]) st.p = PERS[WER_WORT[w]]; continue; }
      if (BONUS[w]) suchBonus.push(BONUS[w]);
      if (WORT_MAG[w]) { suchMag.add(WORT_MAG[w]); continue; }
      const stamm = w.length > 5 ? w.slice(0, w.length - 1) : w;
      // Steht das Wort direkt in genug Ideen (z. B. „Angeln“), nach dem Wort suchen statt nach dem ganzen Interesse
      if (IDEEN.filter((i) => wortAnfang(`${i.n} ${i.q}`, stamm)).length >= 2) { suchStaemme.push(stamm); suchBonus.push(stamm); continue; }
      const mag = C.mag.find(([, t]) => t.toLowerCase().split(/[^\p{L}]+/u).some((x) => x.startsWith(stamm)));
      if (mag) suchMag.add(mag[0]); else suchStaemme.push(stamm);
    }
  };
  const suchTreffer = (i) => {
    if (!suchStaemme.length && !suchMag.size) return 0;
    const txt = `${i.n} ${i.q}`.toLowerCase();
    return i.m.filter((m) => suchMag.has(m)).length * 2 + suchStaemme.filter((w) => wortAnfang(txt, w)).length * 2;
  };

  // ---------- Auswahl der Ideen ----------
  const SPEZIAL = new Set(['gaming', 'musik', 'fan', 'heimwerken', 'foto', 'fahrzeug', 'pc', 'yoga', 'sterne', 'fitness']);
  const KINDLICH = ['kind', 'teen', 'kollege'];
  const deckel = () => (maxB && (!st.budget || maxB < st.budget) ? maxB : st.budget);  // gewähltes Budget, nach „zu teuer“ eine Stufe tiefer
  // In welcher Preisspanne wird die Idee gerade gezeigt?
  const stufe = (i) => { const d = deckel(); return AB(d) && i.bd?.includes(d) ? d : i.b; };
  // locker: 0 = alles passt, 1 = Anlass darf abweichen (nur große Budgets). Der Preis wird NIE gelockert.
  const passend = (locker = 0) => {
    const bud = deckel();
    const P = st.p ? st.p[6].split(' ') : null;
    const winterOk = ['weih', 'niko', 'wicht'].includes(st.anlass) || mon >= 11 || (mon === 1 && tag <= 6);
    const hob = suchHobbys.length ? HOB.filter((i) => suchHobbys.includes(i.hob)) : [];
    return [...hob, ...IDEEN].filter((i) => {
      if (gesperrt.has(i.n)) return false;
      if (P && !P.some((x) => i.w.includes(x))) return false;
      if (AB(bud) ? !i.bd.includes(bud) || i.u : bud && i.b > bud) return false;
      if (!locker && st.anlass && HART.has(st.anlass) && !i.a.includes(st.anlass)) return false;
      if (i.s === 'winter' && !winterOk) return false;
      if (i.s === 'ostern' && st.anlass !== 'ost') return false;
      if (/ab 18/i.test(i.n) && P && P.some((x) => KINDLICH.includes(x))) return false;
      if (st.art.has('schnell') && i.u) return false; // Shop-Druck dauert, „muss schnell gehen“ = nur Amazon
      if (i.hob) return true;  // Hobby-Ideen passen zum gesuchten Hobby
      if ((suchStaemme.length || suchMag.size) && !suchTreffer(i)) return false;
      return true;
    });
  };
  const punkte = (i) => {
    let s = 0;
    if (st.anlass && i.a.includes(st.anlass)) s += 3;
    const mag = i.m.filter((m) => st.mag.has(m)).length;
    s += Math.min(mag, 2) * 4;
    if (st.mag.size && !mag) s -= 5;
    // Fremdes Spezial-Hobby (z. B. Klavier-Socken oder Gamer-Tasse bei „Lustig“): nur zeigen, wenn es auch angetippt wurde
    if (!st.q) s -= 6 * i.m.filter((m) => SPEZIAL.has(m) && !st.mag.has(m)).length;
    const art = i.r.filter((r) => st.art.has(r)).length;
    s += Math.min(art, 2) * 3;
    if (st.art.size && !art) s -= 2;
    const d = abstand(i);  // Preisklasse: 0 = genau die gewählte, 1 = eine darunter … (Toni 10.12.: bei 500 € keine Stirnlampe)
    if (d !== null) s += [8, 4, 0][d] ?? -6;
    if (i.m.some((m) => langweilig.has(m))) s -= 3;
    s += suchTreffer(i) * 5;
    if (i.hob || suchHobbys.some((h) => `${i.n} ${i.q}`.toLowerCase().includes(h.replace(/(en|n)$/, '')))) s += 7;  // genau das Hobby zuerst
    if (suchBonus.length) { const txt = `${i.n} ${i.q}`.toLowerCase(); s += suchBonus.filter((w) => txt.includes(w)).length * 6; }
    if (produkt(i)) s += 1.5;  // mit Bild und Preis lieber zeigen
    return s + i.p * 0.15 + Math.random() * 1.5;
  };
  const stufeVon = (b) => C.stufen.findIndex((x) => b <= x);
  const abstand = (i) => (deckel() ? C.stufen.indexOf(deckel()) - stufeVon(stufe(i)) : null);
  let hinweis = '';  // ehrlicher Satz, wenn zum Hobby in dieser Preisklasse zu wenig da ist
  const waehle = (anzahl, ohne) => {
    let pool = passend().filter((i) => !ohne.has(i.n));
    if (AB(deckel()) && pool.length < anzahl) pool = [...pool, ...passend(1).filter((i) => !ohne.has(i.n) && !pool.includes(i))];
    for (const weit of [1, 2]) {  // „bis 20/30/50 €“: keine 5-Euro-Kleinigkeiten, solange genug in der Nähe des Budgets da ist
      if (AB(deckel()) || deckel() < 20) break;
      const nah = pool.filter((i) => abstand(i) <= weit && (!st.mag.size || i.m.some((m) => st.mag.has(m))));
      if (nah.length >= anzahl * 2) { pool = nah; break; }
    }
    // Dasselbe Amazon-Produkt nie zweimal nebeneinander (z. B. zwei Kaffeevollautomat-Ideen)
    const einmal = (liste) => {
      const da = new Set([...ohne].map((n) => produkt(NACH_NAME.get(n) || {})?.url).filter(Boolean));
      return liste.filter((i) => { const u = produkt(i)?.url; if (!u) return true; if (da.has(u)) return false; da.add(u); return true; });
    };
    if (einmal(pool.filter((i) => !gesehen.has(i.n))).length < anzahl) gesehen.clear();
    pool = pool.filter((i) => !gesehen.has(i.n)).map((i) => [punkte(i), i]).sort((x, y) => y[0] - x[0]).map((x) => x[1]);
    pool = einmal(pool);
    const out = [], themen = new Set();
    const vielfalt = !suchBonus.length && !suchStaemme.length && !suchHobbys.length;  // bei Stichwort-Suche lieber genau als bunt
    // Interesse angetippt (30.12.): nur passende Ideen, nichts fast Gleiches; vorher kam nur eine Idee je Thema (Oma + Garten = zwei Schals)
    const worte = (i) => i.n.toLowerCase().split(/[^\p{L}]+/u).filter((w) => w.length > 4).map((w) => w.slice(0, 6));
    if (st.mag.size && vielfalt) {
      for (const i of pool) {
        if (out.length >= anzahl) break;
        if (i.m.some((m) => st.mag.has(m)) && !out.some((o) => worte(o).some((w) => worte(i).includes(w)))) out.push(i);
      }
    }
    for (const i of pool) { if (out.length >= anzahl || !vielfalt || st.mag.size) break; if (!themen.has(i.m[0] || i.n)) { out.push(i); themen.add(i.m[0] || i.n); } }
    for (const i of pool) { if (out.length >= anzahl) break; if (!out.includes(i)) out.push(i); }
    out.forEach((i) => gesehen.add(i.n));
    if (anzahl > 1) {
      const treffer = st.mag.size ? out.filter((i) => i.m.some((m) => st.mag.has(m))).length : out.length;
      const was = [...st.mag].map((m) => MAGN[m]).join(', ');
      hinweis = !deckel() || treffer === out.length ? ''
        : treffer ? `Zu „${was}“ habe ich ${euro(deckel())} nur ${treffer === 1 ? 'eine Idee' : treffer + ' Ideen'}. Die anderen passen auch gut ins Budget.`
          : `Zu „${was}“ habe ich ${euro(deckel())} leider nichts. Diese Ideen passen aber ins Budget.`;
    }
    return out;
  };

  // ---------- „Weil …“ ----------
  const weil = (i) => {
    const teile = [];
    const mag = i.m.find((m) => (st.mag.has(m) || suchMag.has(m)) && C.magSatz[m]);
    if (mag && st.p) teile.push(`${st.p[3]} ${C.magSatz[mag][mehrzahl() ? 1 : 0]}`);
    const art = i.r.find((r) => st.art.has(r));
    if (art) teile.push(ART[art][3]);
    if (st.anlass && i.a.includes(st.anlass) && !teile.length) teile.push(`es gut zu ${ANL[st.anlass][1].split(',')[0]} passt`);
    if (deckel() && !AB(deckel()) && !produkt(i)) teile.push(`es höchstens ${deckel()} € kostet`);
    if (!teile.length) return '';
    const satz = teile.length > 1 ? `${teile.slice(0, -1).join(', ')} und ${teile[teile.length - 1]}` : teile[0];
    return `💚 Weil ${satz}.`;
  };

  // ---------- Amazon-Produkt aus der Schnittstelle (Bild + Preis, höchstens 24 Std. alt) ----------
  const STAND_OK = C.stand && Date.now() - Date.parse(C.stand) < 24 * 3600 * 1000;
  const produkt = (i) => {
    if (!STAND_OK || !i.prs) return null;
    if (AB(stufe(i))) return i.prs[stufe(i)] || null;  // Produkt liegt selbst in der Preisspanne (build.py)
    if (!i.pr) return null;
    const max = deckel() && deckel() < 9999 ? deckel() : Infinity;
    return i.pr.betrag && i.pr.betrag <= max ? i.pr : (Number.isFinite(max) ? null : i.pr);
  };

  // ---------- Links ----------
  const amazon = (i) => {
    const u = new URL('https://www.amazon.de/s');
    u.searchParams.set('k', i.q || i.n);
    const s = i.bd ? stufe(i) : deckel();
    const [von, bis] = AB(s) ? [AB(s), s] : [0, deckel()];
    if (von || (bis && bis < 9999)) u.searchParams.set('rh', `p_36:${von ? von * 100 : ''}-${bis && bis < 9999 ? bis * 100 : ''}`);
    if (C.tag) u.searchParams.set('tag', C.tag);
    return u.toString();
  };
  const knopf = (i) => {
    if (i.u) return `<a class="of-btn of-amazon" href="${esc(i.u)}" target="_blank" rel="noopener">Im WichtelLos-Shop ansehen</a><p class="of-werbung">Unser eigener Shop</p>`;
    const pr = produkt(i);
    if (pr) {
      return `<p class="of-produktname">${esc(pr.titel.length > 70 ? pr.titel.slice(0, 68) + ' …' : pr.titel)}</p>`
        + `<p class="of-preis"><b>${esc(pr.preis)}</b>`
        + `${pr.rabatt ? ` <s>${esc((pr.statt_art || 'Statt:').replace(/:$/, ''))} ${esc(pr.statt)}</s>` : ''}`
        + ` <small>inkl. MwSt., zzgl. Versand, Stand ${esc(C.standText)}*</small></p>`
        + `<a class="of-btn of-amazon" href="${esc(pr.url)}" target="_blank" rel="sponsored nofollow noopener">Bei Amazon ansehen* →</a>`
        + `<p class="of-werbung"><a href="${esc(amazon(i))}" target="_blank" rel="sponsored nofollow noopener">Weitere Modelle ansehen*</a></p>`;
    }
    return `<p class="of-preis"><b>${esc(euro(stufe(i)))}</b> <small>Aktuellen Preis bei Amazon prüfen</small></p>`
      + `<a class="of-btn of-amazon" href="${esc(amazon(i))}" target="_blank" rel="sponsored nofollow noopener">Bei Amazon ansehen* →</a>`;
  };
  const suchLink = () => {
    const teile = [st.q || [...st.mag].map((m) => MAGN[m]).slice(0, 2).join(' ') || '', st.p ? `Geschenk für ${st.p[1]}` : 'Geschenkidee',
      st.anlass && ['weih', 'wicht', 'geb', 'val', 'mutt', 'vat', 'ost', 'niko'].includes(st.anlass) ? ANL[st.anlass][1] : ''];
    return amazon({ q: teile.filter(Boolean).join(' ') });
  };

  // ---------- Geschenkesack ----------
  const KEY = 'of-sack';
  const ladeSack = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };
  let sack = ladeSack();
  const speichereSack = () => {
    try { localStorage.setItem(KEY, JSON.stringify(sack)); } catch { /* privates Fenster: Sack lebt nur bis zum Neuladen */ }
    $('#of-sack-zahl').textContent = sack.length;
    const k = $('#of-sack-knopf'); k.classList.remove('of-hupf'); void k.offsetWidth; if (!RUHIG) k.classList.add('of-hupf');
  };
  const imSack = (n) => sack.some((s) => s.n === n);
  const herz = (i) => `<button type="button" class="of-herz" data-herz="${esc(i.n)}" aria-pressed="${imSack(i.n)}" aria-label="${esc(i.n)} in Onnis Sack legen">${imSack(i.n) ? '❤️' : '🤍'}</button>`;

  // ---------- Ergebnis ----------
  const bildHtml = (i) => {
    const pr = !i.u && produkt(i);
    return pr ? `<a class="of-bild" href="${esc(pr.url)}" target="_blank" rel="sponsored nofollow noopener" tabindex="-1" aria-hidden="true">`
      + `<img src="${esc(pr.img)}" alt="" loading="lazy" referrerpolicy="no-referrer"></a>${pr.rabatt ? `<span class="of-rabatt-ecke">−${pr.rabatt} %</span>` : ''}` : '';
  };
  const ideeHtml = (i, neu) => `<article class="of-idee${neu ? ' of-neu' : ''}${!i.u && produkt(i) ? ' mit-bild' : ''}" data-n="${esc(i.n)}">${bildHtml(i)}${herz(i)}
    <h3>${esc(i.n)}</h3><p>${esc(i.t)}</p>${weil(i) ? `<p class="of-weil">${esc(weil(i))}</p>` : ''}${knopf(i)}
    <details class="of-passt"><summary>Passt nicht?</summary><div class="of-chips">
      <button type="button" class="of-chip" data-nein="teuer">💸 zu teuer</button>
      <button type="button" class="of-chip" data-nein="schon">📦 gibt es schon</button>
      <button type="button" class="of-chip" data-nein="langweilig">😴 zu langweilig</button></div></details></article>`;
  const zusammenfassung = () => [st.p ? `für ${st.p[4]}` : '', st.anlass ? ANL[st.anlass][1].split(',')[0] : '', st.budget ? euro(st.budget) : '']
    .filter(Boolean).join(', ');

  const ergebnis = (neu = true) => {
    const e = $('#of-ergebnis');
    if (!gezeigt.length) {
      zeigeOnni('schulterzucken');
      sag('Hm, dazu ist mein Sack leer.');
      e.innerHTML = '<div class="of-leer"><h2>Dazu habe ich nichts gefunden</h2>'
        + `<p>Versuch es mit einem höheren Budget, weniger Interessen oder einem anderen Stichwort.</p></div>`
        + '<div class="of-reihe"><button type="button" class="of-btn of-btn-hell" data-aendern>✏️ Antworten ändern</button></div>'
        + `<div class="of-mehr"><a class="of-btn of-btn-rot" href="${esc(suchLink())}" target="_blank" rel="sponsored nofollow noopener">Passende Ideen bei Amazon suchen* →</a></div>`;
      e.querySelector('.of-leer').prepend(media('schulterzucken'));
      zeige('#of-ergebnis'); fokus('#of-ergebnis');
      return;
    }
    zeigeOnni('daumen');
    sag(`${zusammenfassung() ? zusammenfassung().replace(/^./, (c) => c.toUpperCase()) + '. ' : ''}Das hier würde ich nehmen:`);
    const tippGut = passend().filter((i) => (i.r.includes('erlebnis') || i.m.includes('erlebnis')) && !gezeigt.includes(i));
    const geheim = tippGut.length ? tippGut[Math.floor(Math.random() * tippGut.length)] : null;
    e.innerHTML = `<h2>${gezeigt.length} Ideen ${st.p ? 'für ' + esc(st.p[4]) : 'für dich'}</h2>`
      + (hinweis ? `<p class="of-hinweis">${esc(hinweis)}</p>` : '')
      + '<p class="of-transparenz">Als Amazon-Partner verdienen wir an qualifizierten Verkäufen. Für dich bleibt der Preis gleich. Links mit * führen zu Amazon.</p>'
      + `<div class="of-ideen">${gezeigt.map((i) => ideeHtml(i, neu)).join('')}</div>`
      + onniKarte()
      + '<div class="of-reihe"><button type="button" class="of-btn of-btn-hell" data-mischen>🎲 Neue Ideen zeigen</button>'
      + '<button type="button" class="of-btn of-btn-hell" data-aendern>✏️ Antworten ändern</button>'
      + '<button type="button" class="of-btn of-btn-hell" data-teilen>🔗 Link zu diesen Ideen</button></div>'
      + `<div class="of-mehr"><p><b>Noch mehr Auswahl?</b> Onni hat deine Angaben in eine passende Amazon-Suche übersetzt.</p>`
      + `<a class="of-btn of-btn-rot" href="${esc(suchLink())}" target="_blank" rel="sponsored nofollow noopener">Alle passenden Ideen bei Amazon ansehen* →</a></div>`
      + (geheim ? `<div class="of-tipp" data-n="${esc(geheim.n)}"><div><h3>✨ Onnis Geheimtipp</h3><p><b>${esc(geheim.n)}</b>. ${esc(geheim.t)} `
        + `Damit rechnet ${esc(st.p ? st.p[3] : 'keiner')} bestimmt nicht!</p>${knopf(geheim)}</div></div>` : '')
      + `<div class="of-abschied"><p>Fertig mit Geschenken? Dann lost eure Wichtelrunde bei mir aus: <a href="/">Wichteln kostenlos auslosen</a>. `
      + `Und meine Abenteuer gibt es auf <a href="${esc(C.tiktok)}" target="_blank" rel="noopener">TikTok</a>. Dein Onni</p></div>`;
    if (geheim) e.querySelector('.of-tipp').prepend(media('geheimtipp'));
    zeige('#of-ergebnis'); nachOben(); fokus('#of-ergebnis');
  };

  // ---------- „Von Onni“: ein Produkt aus dem eigenen Shop unter den Ideen (Toni 10.12.) ----------
  const onniKarte = () => {
    const grenze = st.budget && st.budget < 9999 ? st.budget : 1e9;
    const kind = st.p && ['kind'].includes(st.p[0]);
    const wahl = (C.onni || []).filter((o) => o[3] <= grenze && (kind ? true : !o[6]));
    if (!wahl.length) return '';
    const vorn = kind ? wahl.filter((o) => o[6]) : wahl;
    const [n, typ, preis, , img, url] = (vorn.length ? vorn : wahl)[Math.floor(Math.random() * (vorn.length || wahl.length))];
    return `<a class="of-vononni" href="${esc(url)}" target="_blank" rel="noopener"><img src="${esc(img)}" alt="${esc(typ)} „${esc(n)}“" width="400" height="400" loading="lazy">`
      + `<span><span class="of-vo-etikett">${AB(deckel()) ? '🎁 Kleine Beigabe von Onni' : '🎁 Von Onni'}</span><b>${esc(n)}, ${esc(typ)}</b>`
      + `<span>Aus unserem eigenen WichtelLos-Shop. Mit Onni aus dem Adventskalender.</span>`
      + `<span class="of-vo-preis">${esc(preis)} <small>inkl. MwSt., zzgl. Versand</small></span>`
      + `<span class="of-vo-knopf">Im Onni-Shop ansehen →</span></span></a>`;
  };

  const ANZAHL = 6;
  const auspacken = async () => {
    maxB = 0;
    sucheVorbereiten();
    if (suchHobbys.length) await hobbyProdukte();
    gezeigt = waehle(ANZAHL, new Set());
    if (RUHIG || !gezeigt.length) { ergebnis(); return; }
    const a = $('#of-auspacken');
    a.innerHTML = '<p>Onni packt aus …</p>';
    a.prepend(media('auspacken'));
    sag('Moment, ich wühle in meinem Sack …');
    zeige('#of-auspacken'); nachOben();
    setTimeout(() => ergebnis(), 1600);
  };

  $('#of-ergebnis').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.hasAttribute('data-mischen')) { gezeigt = waehle(ANZAHL, new Set()); ergebnis(); return; }
    if (b.hasAttribute('data-aendern')) { gehe(modus === 'direkt' ? schritt : 0); return; }
    if (b.dataset.herz) { herzKlick(b); return; }
    const grund = b.dataset.nein;
    if (!grund) return;
    const karteEl = b.closest('.of-idee');
    const i = NACH_NAME.get(karteEl.dataset.n);
    if (grund === 'schon') { gesperrt.add(i.n); sag('Alles klar, die streiche ich.'); }
    if (grund === 'teuer') {
      maxB = C.stufen.filter((s) => s < stufe(i)).pop() || 5;
      sag(`Verstanden, ab jetzt ${euro(maxB)}.`);
    }
    if (grund === 'langweilig') { gesperrt.add(i.n); if (i.m[0]) langweilig.add(i.m[0]); sag('Langweilig? Dann wird es jetzt spannender!'); }
    const ersatz = waehle(1, new Set(gezeigt.map((x) => x.n)))[0];
    const pos = gezeigt.indexOf(i);
    if (ersatz) {
      gezeigt[pos] = ersatz;
      const tmp = document.createElement('div');
      tmp.innerHTML = ideeHtml(ersatz, true);
      karteEl.replaceWith(tmp.firstElementChild);
    } else {
      gezeigt.splice(pos, 1);
      karteEl.remove();
      if (!gezeigt.length) ergebnis();
    }
    wackel(figur);
  });

  const herzKlick = (b) => {
    const i = NACH_NAME.get(b.dataset.herz);
    if (!i) return;
    if (imSack(i.n)) sack = sack.filter((s) => s.n !== i.n);
    else {
      sack.push({ n: i.n, f: st.p ? st.p[1] : '', b: deckel() || 0 });
      sag(`${i.n} ist in meinem Sack!`);
    }
    speichereSack();
    box.querySelectorAll(`[data-herz="${CSS.escape(i.n)}"]`).forEach((x) => { x.outerHTML = herz(i); });
  };

  // ---------- Sack-Ansicht ----------
  const b64 = (s) => btoa(unescape(encodeURIComponent(s))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  const unb64 = (s) => decodeURIComponent(escape(atob(s.replace(/-/g, '+').replace(/_/g, '/'))));
  const sackLink = (liste) => `${location.origin}${location.pathname}#sack=${b64(JSON.stringify(liste.map((s) => [s.n, s.f, s.b])))}`;
  let vorher = '#of-frage', geteilt = null;

  const sackZeigen = () => {
    const liste = geteilt || sack;
    const stand = liste.length >= 6 ? 'sack2' : liste.length ? 'sack1' : 'sack0';
    const s = $('#of-sack');
    const zeilen = liste.map((x) => {
      const i = NACH_NAME.get(x.n);
      if (!i) return '';
      const info = [x.f ? `für ${x.f}` : '', x.b ? euro(x.b) : ''].filter(Boolean).join(' · ');
      const link = i.u ? `<a class="of-btn of-btn-hell" href="${esc(i.u)}" target="_blank" rel="noopener">Im Shop</a>`
        : `<a class="of-btn of-btn-hell" href="${esc(amazon(i))}" target="_blank" rel="sponsored nofollow noopener">Amazon*</a>`;
      return `<li><b>${esc(i.n)}</b>${info ? `<small>${esc(info)}</small>` : ''}${link}`
        + (geteilt ? '' : `<button type="button" class="of-btn of-btn-hell" data-raus="${esc(i.n)}" aria-label="${esc(i.n)} aus dem Sack nehmen">✕</button>`) + '</li>';
    }).join('');
    s.innerHTML = `<h2>${geteilt ? 'Ein geteilter Geschenkesack' : 'Onnis Geschenkesack'}</h2>`
      + (liste.length ? `<ul>${zeilen}</ul>` : '<p>Noch leer. Tippe bei einer Idee auf das 🤍, dann lege ich sie hier hinein.</p>')
      + (geteilt
        ? '<p class="of-klein">Diese Liste hat dir jemand geschickt.</p><div class="of-reihe"><button type="button" class="of-btn of-btn-rot" data-uebernehmen>❤️ In meinen Sack übernehmen</button></div>'
        : (liste.length ? '<div class="of-reihe"><button type="button" class="of-btn of-btn-rot" data-whatsapp>📲 Per WhatsApp teilen</button>'
          + '<button type="button" class="of-btn of-btn-hell" data-kopieren>🔗 Link kopieren</button></div>'
          + '<p class="of-klein">Die Liste steckt nur im Link, bei uns wird nichts gespeichert.</p>' : ''))
      + '<p class="of-werbung">* Werbung · Affiliate-Links</p>'
      + '<div class="of-reihe"><button type="button" class="of-btn of-btn-hell" data-schliessen>← Zurück zu den Ideen</button></div>';
    s.querySelector('h2').prepend(media(stand));
    zeige('#of-sack'); nachOben(); fokus('#of-sack');
  };
  $('#of-sack-knopf').addEventListener('click', () => {
    const offen = sektionen.find((x) => !$(x).hidden);
    if (offen === '#of-sack') { zeige(vorher); return; }
    vorher = offen === '#of-auspacken' ? '#of-ergebnis' : offen;
    sackZeigen();
  });
  $('#of-sack').addEventListener('click', async (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.raus) { sack = sack.filter((s) => s.n !== b.dataset.raus); speichereSack(); sackZeigen(); return; }
    if (b.hasAttribute('data-schliessen')) {
      if (geteilt) { geteilt = null; history.replaceState(null, '', location.pathname); gehe(0); return; }
      zeige(vorher === '#of-ergebnis' && !gezeigt.length ? '#of-frage' : vorher);
      return;
    }
    if (b.hasAttribute('data-uebernehmen')) {
      for (const x of geteilt) if (!imSack(x.n)) sack.push(x);
      geteilt = null; history.replaceState(null, '', location.pathname); speichereSack(); sackZeigen(); return;
    }
    const link = sackLink(sack);
    if (b.hasAttribute('data-whatsapp')) {
      window.open('https://wa.me/?text=' + encodeURIComponent(`Wer schenkt was? Hier ist mein Geschenkesack von Onni: ${link}`), '_blank', 'noopener');
      return;
    }
    if (b.hasAttribute('data-kopieren')) {
      try { await navigator.clipboard.writeText(link); b.textContent = '✅ Link kopiert'; } catch {
        const f = document.createElement('input');
        Object.assign(f, { readOnly: true, value: link, className: 'of-chip' });
        f.setAttribute('aria-label', 'Link zum Kopieren');
        b.after(f); f.select();
      }
    }
  });

  // ---------- Direktlinks (?fuer=oma&budget=30&anlass=weih&mag=lesen,kochen&q=…) für Pins, Storys, Ratgeber ----------
  const ergebnisLink = () => {
    const u = new URL(location.pathname, location.origin);
    if (st.p) u.searchParams.set('fuer', st.p[0]);
    if (st.anlass) u.searchParams.set('anlass', st.anlass);
    if (st.budget) u.searchParams.set('budget', st.budget);
    if (st.mag.size) u.searchParams.set('mag', [...st.mag].join(','));
    if (st.art.size) u.searchParams.set('art', [...st.art].join(','));
    if (st.q) u.searchParams.set('q', st.q);
    return u.toString();
  };
  const ausAdresse = () => {
    const a = new URLSearchParams(location.search);
    if (![...a.keys()].some((k) => ['fuer', 'anlass', 'budget', 'mag', 'art', 'q', 'hobby'].includes(k))) return false;
    // alte Links (Geschenkfinder: k1/k2/teen/adult/office, Generator: ?hobby=) weiter gültig
    const fuer = { k1: 'kind', k2: 'kind', office: 'kollege' }[a.get('fuer')] || a.get('fuer');
    if (PERS[fuer]) st.p = PERS[fuer];
    if (ANL[a.get('anlass')]) st.anlass = a.get('anlass');
    const bud = C.stufen.find((x) => x >= +a.get('budget'));
    if (+a.get('budget') && bud) st.budget = bud;
    if (a.get('hobby') && !a.get('q')) a.set('q', a.get('hobby'));
    (a.get('mag') || '').split(',').filter((m) => MAGN[m]).forEach((m) => st.mag.add(m));
    (a.get('art') || '').split(',').filter((r) => ART[r]).forEach((r) => st.art.add(r));
    st.q = (a.get('q') || '').slice(0, 80);
    if (st.q) { modus = 'direkt'; box.querySelectorAll('[data-modus]').forEach((x) => x.setAttribute('aria-selected', String(x.dataset.modus === 'direkt'))); }
    return true;
  };
  box.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-teilen]');
    if (!b) return;
    const link = ergebnisLink();
    try { await navigator.clipboard.writeText(link); b.textContent = '✅ Link kopiert'; } catch {
      const f = document.createElement('input');
      Object.assign(f, { readOnly: true, value: link, className: 'of-chip' });
      b.after(f); f.select();
    }
  });

  // ---------- Start ----------
  $('#of-sack-zahl').textContent = sack.length;
  const m = location.hash.match(/^#sack=([\w-]+)/);
  if (m) {
    try {
      geteilt = JSON.parse(unb64(m[1])).filter((x) => Array.isArray(x) && NACH_NAME.has(x[0])).map(([n, f, b]) => ({ n, f: String(f || ''), b: +b || 0 }));
    } catch { geteilt = null; }
  }
  if (geteilt) { sag('Schau mal, jemand hat dir meinen Geschenkesack geschickt!'); vorher = '#of-frage'; frage(); sackZeigen(); }
  else if (ausAdresse()) { frage(); sucheVorbereiten(); if (suchHobbys.length) await hobbyProdukte(); gezeigt = waehle(ANZAHL, new Set()); ergebnis(false); }
  else frage();
})();
