(() => {
  'use strict';
  // Partner-ID setzt build.py beim Bauen ein (AMAZON_TAG dort) – hier leer lassen
  const AMAZON_TAG = 'wichtellos-21';

  // „Link teilen“: Handy-Teilen-Menü (navigator.share), sonst in die Zwischenablage kopieren
  document.addEventListener('click', (e) => {
    const b = e.target.closest('.sh-copy');
    if (!b) return;
    const text = b.dataset.text;
    const label = b.querySelector('span');
    if (navigator.share) { navigator.share({ text }).catch(() => {}); return; }
    (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => {
      label.textContent = '✓ Kopiert';
      setTimeout(() => { label.textContent = 'Link teilen'; }, 2000);
    }).catch(() => { label.textContent = text.split(' ').pop(); });
  });

  window.amazonUrl = (query, max) => {
    const url = new URL('https://www.amazon.de/s');
    url.searchParams.set('k', query);
    if (max) url.searchParams.set('rh', `p_36:-${max * 100}`); // Preisfilter „bis X €“ (Budget-Seiten, 16.11.)
    if (AMAZON_TAG) url.searchParams.set('tag', AMAZON_TAG);
    return url.toString();
  };

  document.querySelectorAll('a[data-amazon]').forEach((a) => {
    a.href = window.amazonUrl(a.dataset.amazon, +a.dataset.max || 0);
    a.target = '_blank';
    a.rel = 'sponsored nofollow noopener';
  });

  // data-print="karte": nur den Spielplan drucken (Würfel-Seite), sonst die ganze Seite
  document.querySelectorAll('[data-print]').forEach((b) => b.addEventListener('click', () => {
    const nurKarte = b.dataset.print === 'karte';
    if (nurKarte) document.body.classList.add('print-karte');
    window.print();
    if (nurKarte) setTimeout(() => document.body.classList.remove('print-karte'), 500);
  }));

  // Würfel & Timer (/wichteln-wuerfeln-regeln/, 09.11.): Regeln kommen aus der Spielplan-Tabelle
  const dt = document.getElementById('wuerfeln');
  if (dt) {
    dt.hidden = false;
    const FACES = ['⚀', '⚁', '⚂', '⚃', '⚄', '⚅'];
    const regeln = [...document.querySelectorAll('#dice-rules tr td:last-child')].map((td) => td.innerHTML);
    const face = document.getElementById('dt-face'), regel = document.getElementById('dt-regel');
    const wBtn = document.getElementById('dt-wuerfel');
    let runde = 1, rollt = false;
    const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
    dt.querySelectorAll('.dt-r').forEach((b) => b.addEventListener('click', () => {
      runde = +b.dataset.runde;
      dt.querySelectorAll('.dt-r').forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      regel.innerHTML = runde === 1 ? 'Runde 1: Wer eine 6 würfelt, nimmt sich ein Geschenk aus der Mitte.'
        : 'Runde 2: Timer starten und reihum würfeln – hier erscheint die Regel zur Zahl.';
    }));
    const zufall = () => { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % 6; };
    wBtn.addEventListener('click', () => {
      if (rollt) return;
      rollt = true;
      const n = zufall();
      let i = 0;
      const schritte = ruhig ? 0 : 8;
      wBtn.classList.add('rollt');
      const tick = () => {
        if (i < schritte) { face.textContent = FACES[(n + i * 5 + 3) % 6]; i++; setTimeout(tick, 60 + i * 12); return; }
        face.textContent = FACES[n];
        wBtn.classList.remove('rollt');
        wBtn.setAttribute('aria-label', `Gewürfelt: ${n + 1}. Nochmal würfeln`);
        const z = `<b class="dt-zahl">${n + 1}</b> `;
        regel.innerHTML = runde === 1
          ? z + (n === 5 ? '🎁 Nimm dir ein Geschenk aus der Mitte!' : 'Kein Glück – der Würfel geht weiter.')
          : z + (regeln[n] || '');
        if (navigator.vibrate) navigator.vibrate(30);
        rollt = false;
      };
      tick();
    });

    // Timer mit Ton (WebAudio, keine Datei) und Wake Lock, damit das Handy nicht ausgeht
    const zeitEl = document.getElementById('dt-zeit'), start = document.getElementById('dt-start');
    const ende = document.getElementById('dt-ende');
    let dauer = 600, rest = 600, laeuft = null, ziel = 0, lock = null, ctx = null;
    const zeig = () => { const s = Math.max(0, Math.ceil(rest)); zeitEl.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
    const halten = async (an) => {
      try {
        if (an && 'wakeLock' in navigator) lock = await navigator.wakeLock.request('screen');
        else if (!an && lock) { await lock.release(); lock = null; }
      } catch (e) { /* nicht schlimm */ }
    };
    const klingeln = () => {
      try {
        ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
        [0, 0.35, 0.7, 1.4, 1.75, 2.1].forEach((t) => {
          const o = ctx.createOscillator(), g = ctx.createGain();
          o.frequency.value = 880; o.type = 'triangle';
          g.gain.setValueAtTime(0.0001, ctx.currentTime + t);
          g.gain.exponentialRampToValueAtTime(0.4, ctx.currentTime + t + 0.02);
          g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + t + 0.3);
          o.connect(g).connect(ctx.destination); o.start(ctx.currentTime + t); o.stop(ctx.currentTime + t + 0.32);
        });
      } catch (e) { /* ohne Ton */ }
      if (navigator.vibrate) navigator.vibrate([300, 150, 300, 150, 600]);
    };
    const stopp = () => { clearInterval(laeuft); laeuft = null; start.textContent = '▶ Weiter'; halten(false); };
    start.addEventListener('click', () => {
      if (laeuft) { stopp(); return; }
      if (rest <= 0) rest = dauer;
      // Ton schon beim Antippen freischalten (iPhone spielt sonst später nichts ab)
      try { ctx = ctx || new (window.AudioContext || window.webkitAudioContext)(); ctx.resume(); } catch (e) { /* egal */ }
      ende.hidden = true; zeitEl.classList.remove('aus');
      ziel = Date.now() + rest * 1000;
      start.textContent = '⏸ Pause';
      halten(true);
      laeuft = setInterval(() => {
        rest = (ziel - Date.now()) / 1000;
        zeig();
        if (rest <= 0) { stopp(); start.textContent = '▶ Timer starten'; ende.hidden = false; zeitEl.classList.add('aus'); klingeln(); }
      }, 250);
    });
    document.getElementById('dt-reset').addEventListener('click', () => {
      stopp(); start.textContent = '▶ Timer starten'; rest = dauer; ende.hidden = true; zeitEl.classList.remove('aus'); zeig();
    });
    dt.querySelectorAll('.dt-min button').forEach((b) => b.addEventListener('click', () => {
      dauer = +b.dataset.min * 60;
      dt.querySelectorAll('.dt-min button').forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      if (!laeuft) { rest = dauer; ende.hidden = true; zeitEl.classList.remove('aus'); start.textContent = '▶ Timer starten'; zeig(); }
    }));
    document.addEventListener('visibilitychange', () => { if (laeuft && document.visibilityState === 'visible') halten(true); });
  }
  // Zugeklappte Bereiche (z. B. 24-Tage-Plan) beim Drucken aufklappen
  window.addEventListener('beforeprint', () => document.querySelectorAll('details.print-open').forEach((d) => { d.open = true; }));

  // Wichtelnamen-Generator (/wichteltuer/): Namen stehen als JSON im Block, setzt den Namen auch in den Begrüßungsbrief
  const ng = document.querySelector('[data-namegen]');
  if (ng) {
    const data = JSON.parse(ng.querySelector('script[type="application/json"]').textContent);
    let last = 'Onni';
    ng.querySelectorAll('button[data-g]').forEach((b) => b.addEventListener('click', () => {
      const pool = b.dataset.g === 'x' ? data.m.concat(data.w) : data[b.dataset.g];
      let pick;
      do { pick = pool[Math.floor(Math.random() * pool.length)]; } while (pick[0] === last && pool.length > 1);
      last = pick[0];
      ng.querySelector('.ng-name').textContent = pick[0];
      ng.querySelector('.ng-mean').textContent = pick[1];
      document.querySelectorAll('.letter-name').forEach((e) => { e.textContent = pick[0]; });
    }));
  }

  // Footer: am Handy aufklappbare Gruppen, ab 700 px alle offen
  const fq = matchMedia('(min-width: 700px)');
  const fsync = () => document.querySelectorAll('details.fgroup').forEach((d) => { d.open = fq.matches; });
  fsync();
  if (fq.addEventListener) fq.addEventListener('change', fsync);

  // Suche: Index /suche.json wird erst beim Öffnen geladen, alles läuft im Browser
  // Aufklapp-Felder im Kopf (17.11. „Direkt shoppen“, 19.11. alle Menüpunkte): immer nur eins offen,
  // Klick daneben oder Esc schließt, Öffnen schließt auch die Suche
  const ddBtns = [...document.querySelectorAll('.top nav button[aria-controls]')]
    .map((b) => [b, document.getElementById(b.getAttribute('aria-controls'))]).filter(([, p]) => p);
  const ddZu = () => ddBtns.forEach(([b, p]) => { p.hidden = true; b.setAttribute('aria-expanded', 'false'); });
  ddBtns.forEach(([btn, pan]) => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const auf = pan.hidden;
      ddZu();
      const sp = document.getElementById('search-panel');
      if (sp && !sp.hidden) { sp.hidden = true; const sb = document.querySelector('.search-btn'); if (sb) sb.setAttribute('aria-expanded', 'false'); }
      pan.hidden = !auf; btn.setAttribute('aria-expanded', String(auf));
    });
    const x = pan.querySelector('.shop-close');
    if (x) x.addEventListener('click', () => { ddZu(); btn.focus(); });
  });
  document.addEventListener('click', (e) => { if (!ddBtns.some(([, p]) => !p.hidden && p.contains(e.target))) ddZu(); });
  document.addEventListener('keydown', (e) => {
    const offen = ddBtns.find(([, p]) => !p.hidden);
    if (e.key === 'Escape' && offen) { ddZu(); offen[0].focus(); }
  });
  // OnniGPT (13.12.): Knopf öffnet erst ein Erklär-Fenster wie die Lupe, darin der Link zu ChatGPT
  const aBtn = document.querySelector('.ask-btn');
  const aPanel = document.getElementById('ask-panel');
  if (aBtn && aPanel) {
    const aZu = (fokus) => { if (aPanel.hidden) return; aPanel.hidden = true; aBtn.setAttribute('aria-expanded', 'false'); if (fokus) aBtn.focus(); };
    aBtn.addEventListener('click', (e) => {
      e.preventDefault(); e.stopPropagation();
      if (!aPanel.hidden) { aZu(true); return; }
      ddZu();
      const sp = document.getElementById('search-panel');
      if (sp && !sp.hidden) { sp.hidden = true; const sb = document.querySelector('.search-btn'); if (sb) sb.setAttribute('aria-expanded', 'false'); }
      aPanel.hidden = false; aBtn.setAttribute('aria-expanded', 'true');
      const go = aPanel.querySelector('.ask-go'); if (go) go.focus();
    });
    aPanel.querySelector('.ask-close').addEventListener('click', () => aZu(true));
    document.addEventListener('click', (e) => { if (!aPanel.contains(e.target) && e.target !== aBtn) aZu(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') aZu(true); });
    // Suche oder Menü öffnen schließt das OnniGPT-Fenster
    document.querySelectorAll('.search-btn, .top nav button[aria-controls]').forEach((b) => b.addEventListener('click', () => aZu(false)));
  }
  const sBtn = document.querySelector('.search-btn');
  const sPanel = document.getElementById('search-panel');
  if (sBtn && sPanel) {
    const q = document.getElementById('search-q');
    const list = document.getElementById('search-list');
    const empty = sPanel.querySelector('.search-empty');
    let idx = null, hits = [], cur = -1;
    const norm = (t) => String(t).toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss')
      .normalize('NFD').replace(/\p{M}/gu, '');
    const load = () => idx || fetch('/suche.json').then((r) => r.json()).then((d) => {
      idx = d.map((e) => Object.assign(e, { nt: norm(e.t), nall: norm(e.t + ' ' + e.d + ' ' + e.k) }));
      return idx;
    });
    const open = () => {
      sPanel.hidden = false; sBtn.setAttribute('aria-expanded', 'true'); q.focus(); q.select();
      Promise.resolve(load()).then(run).catch(() => {});
    };
    const close = () => {
      sPanel.hidden = true; sBtn.setAttribute('aria-expanded', 'false'); q.setAttribute('aria-expanded', 'false'); sBtn.focus();
    };
    const mark = (i) => {
      cur = i;
      list.querySelectorAll('[role=option]').forEach((li, k) => li.setAttribute('aria-selected', String(k === i)));
      const el = list.children[i];
      if (el) { q.setAttribute('aria-activedescendant', el.id); el.scrollIntoView({ block: 'nearest' }); }
      else q.removeAttribute('aria-activedescendant');
    };
    const run = () => {
      if (!idx) return;
      const words = norm(q.value).split(/[\s,]+/).filter((w) => w.length > 1 || /\d/.test(w));
      list.innerHTML = ''; cur = -1; hits = []; q.removeAttribute('aria-activedescendant');
      if (!words.length) { empty.hidden = true; q.setAttribute('aria-expanded', 'false'); return; }
      hits = idx.map((e) => {
        if (!words.every((w) => e.nall.includes(w))) return null;
        let sc = e.g === 's' ? 3 : 0;
        words.forEach((w) => { if (e.nt.includes(w)) sc += 5; if (e.nt.startsWith(w)) sc += 3; });
        return [sc, e];
      }).filter(Boolean).sort((a, b) => b[0] - a[0]).slice(0, 8).map((h) => h[1]);
      hits.forEach((e, i) => {
        const li = document.createElement('li');
        li.id = 'sr-' + i; li.setAttribute('role', 'option'); li.setAttribute('aria-selected', 'false');
        const a = document.createElement('a'); a.href = e.u; a.tabIndex = -1;
        const b = document.createElement('b'); b.textContent = e.t;
        const tag = document.createElement('span'); tag.className = 'sr-tag'; tag.textContent = e.g === 'i' ? 'Geschenkidee' : 'Seite';
        const d = document.createElement('small'); d.textContent = e.d.length > 110 ? e.d.slice(0, 108) + '…' : e.d;
        a.append(b, tag, d); li.append(a); list.append(li);
      });
      empty.hidden = hits.length > 0;
      q.setAttribute('aria-expanded', hits.length > 0 ? 'true' : 'false');
    };
    sBtn.addEventListener('click', () => (sPanel.hidden ? open() : close()));
    sPanel.querySelector('.search-close').addEventListener('click', close);
    q.addEventListener('input', run);
    q.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowDown') { ev.preventDefault(); if (hits.length) mark((cur + 1) % hits.length); }
      else if (ev.key === 'ArrowUp') { ev.preventDefault(); if (hits.length) mark(cur <= 0 ? hits.length - 1 : cur - 1); }
      else if (ev.key === 'Enter') { const h = hits[cur >= 0 ? cur : 0]; if (h) { ev.preventDefault(); location.href = h.u; } }
      else if (ev.key === 'Escape') { ev.preventDefault(); close(); }
    });
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape' && !sPanel.hidden) close();
      const tag = document.activeElement ? document.activeElement.tagName : '';
      if (ev.key === '/' && sPanel.hidden && !/INPUT|TEXTAREA|SELECT/.test(tag)) { ev.preventDefault(); open(); }
    });
    document.addEventListener('click', (ev) => {
      if (!sPanel.hidden && !sPanel.contains(ev.target) && !sBtn.contains(ev.target)) close();
    });
  }

  // Erklärvideo: erst nach Klick laden (kein Datenverbrauch vorher)
  // 16.11.: echtes <video preload="none"> + eigener Play-Knopf (Google erkennt das Video, Daten erst beim Abspielen)
  document.querySelectorAll('.video-wichtel [data-play]').forEach((b) => b.addEventListener('click', () => {
    const v = b.parentNode.querySelector('video');
    v.controls = true;
    b.remove();
    v.play().catch(() => {});
    v.focus();
  }));

  // 22.11.: Kapitel unter dem Video – springt an die Stelle und spielt ab
  document.querySelectorAll('.video-kapitel [data-zeit]').forEach((b) => b.addEventListener('click', () => {
    const fig = b.closest('.video-kapitel').previousElementSibling;
    const v = fig && fig.querySelector('video'); if (!v) return;
    const p = fig.querySelector('[data-play]'); if (p) p.remove();
    const t = +b.dataset.zeit; v.controls = true;
    if (v.readyState >= 1) v.currentTime = t;
    else v.addEventListener('loadedmetadata', () => { v.currentTime = t; }, { once: true });
    v.play().catch(() => {});
    fig.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }));

  document.querySelectorAll('[data-video]').forEach((b) => b.addEventListener('click', () => {
    const v = document.createElement('video');
    v.src = b.dataset.video;
    v.poster = b.querySelector('img').src;
    v.controls = true;
    v.playsInline = true;
    v.width = 540;
    v.height = 960;
    b.replaceWith(v);
    v.play().catch(() => {});
    v.focus();
  }));

  // Shop-Seite (/wichtel-tassen/) Umbau 4 (12.11.): Spruch wählen → Produkte wechseln; Themen filtern; „+N weitere“; Adresse #spruch merkt die Wahl
  const msWahl = document.querySelector('.ms-wahl');
  if (msWahl) {
    const kacheln = [...msWahl.querySelectorAll('.ms-kachel[data-spruch]')];
    const mehrK = msWahl.querySelector('.ms-mehr-k');
    const themen = [...msWahl.querySelectorAll('.ms-thema')];
    let thema = 'alle', offen = false;
    const zeigeKacheln = () => {
      kacheln.forEach((k) => {
        k.hidden = thema === 'alle' ? (!offen && k.classList.contains('ms-rest') && k.getAttribute('aria-pressed') !== 'true') : k.dataset.thema !== thema;
      });
      mehrK.hidden = thema !== 'alle' || offen;
    };
    const waehle = (k, merken) => {
      kacheln.forEach((x) => x.setAttribute('aria-pressed', x === k ? 'true' : 'false'));
      msWahl.querySelectorAll('.ms-panel').forEach((p) => { p.hidden = p.dataset.spruch !== k.dataset.spruch; });
      if (merken) history.replaceState(null, '', '#' + k.dataset.spruch);
    };
    kacheln.forEach((k) => k.addEventListener('click', () => waehle(k, true)));
    mehrK.addEventListener('click', () => { offen = true; mehrK.setAttribute('aria-expanded', 'true'); zeigeKacheln(); });
    themen.forEach((b) => b.addEventListener('click', () => {
      thema = b.dataset.thema;
      themen.forEach((x) => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      zeigeKacheln();
    }));
    const start = kacheln.find((k) => '#' + k.dataset.spruch === location.hash);
    if (start) { offen = start.classList.contains('ms-rest'); waehle(start, false); }
    zeigeKacheln();
  }

  // Shop-Seite (/wichtel-tassen/): Reiter je Produktart, Adresse #tasse/#t-shirt … merkt die Wahl
  const msTabs = [...document.querySelectorAll('.ms-tab')];
  if (msTabs.length) {
    const slug = (b) => b.firstChild.textContent.trim().toLowerCase().replace(/ß/g, 'ss').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    const waehle = (b, merken) => {
      msTabs.forEach((x) => {
        const an = x === b;
        x.setAttribute('aria-selected', an ? 'true' : 'false');
        document.getElementById('ms-' + x.dataset.ms).hidden = !an;
      });
      if (merken) history.replaceState(null, '', '#' + slug(b));
    };
    msTabs.forEach((b) => b.addEventListener('click', () => waehle(b, true)));
    const start = msTabs.find((b) => '#' + slug(b) === location.hash);
    if (start) waehle(start, false);
  }

  // Karussell (10 Schritte WhatsApp): Pfeile scrollen um eine Folie, an den Enden ausgegraut
  document.querySelectorAll('.karussell').forEach((k) => {
    const list = k.querySelector('.k-list'), prev = k.querySelector('.k-prev'), next = k.querySelector('.k-next');
    const step = () => (list.querySelector('li')?.offsetWidth || 240) + 12;
    const upd = () => { prev.disabled = list.scrollLeft < 5; next.disabled = list.scrollLeft + list.clientWidth > list.scrollWidth - 5; };
    // Ziel über die Foliennummer, damit schnelle Klicks nicht im laufenden Scrollen hängen bleiben
    let ziel = 0;
    const geh = (d) => { const s = step(), max = list.scrollWidth - list.clientWidth;
      ziel = Math.max(0, Math.min(max, (Math.round(Math.max(ziel, 0) / s) + d) * s)); list.scrollTo({ left: ziel }); };
    prev.addEventListener('click', () => geh(-1));
    next.addEventListener('click', () => geh(1));
    list.addEventListener('scrollend', () => { ziel = list.scrollLeft; });
    list.addEventListener('touchstart', () => { ziel = list.scrollLeft; }, { passive: true });
    list.addEventListener('scroll', upd, { passive: true });
    list.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') { e.preventDefault(); next.click(); } if (e.key === 'ArrowLeft') { e.preventDefault(); prev.click(); } });
    upd();
  });

  // Handy (Toni 09.11.): lange Ideen-Listen erst gekürzt (12 Stück), Knopf „Alle N Ideen zeigen“ + Hinweis auf Finder/Generator.
  // Nur Darstellung – alle Ideen stehen im HTML (Google). Der Geschenkfinder (#f-results) blättert selbst (finder.js).
  if (matchMedia('(max-width: 600px)').matches) {
    document.querySelectorAll('.idea-grid:not(#f-results)').forEach((grid) => {
      const karten = [...grid.children].filter((c) => c.classList.contains('idea'));
      if (karten.length <= 14) return;
      karten.slice(12).forEach((k) => k.classList.add('mehr-zu'));
      const box = document.createElement('div');
      box.className = 'mehr-box';
      box.innerHTML = `<button type="button" class="btn-secondary">Alle ${karten.length} Ideen zeigen</button>` +
        (location.pathname.startsWith('/geschenk') ? '' : '<p class="hint">Noch mehr Auswahl: <a href="/geschenke-generator/">🎁 Onnis Geschenkefinder</a></p>');
      box.querySelector('button').addEventListener('click', (e) => {
        karten.forEach((k) => k.classList.remove('mehr-zu'));
        e.currentTarget.remove();
      });
      grid.after(box);
    });
  }

  // Elemente nur in einem Zeitraum zeigen (z. B. Black Friday): data-zeit-von / data-zeit-bis = JJJJ-MM-TT, beide Tage einschließlich
  const heuteIso = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Berlin' }).format(new Date());
  document.querySelectorAll('[data-zeit-von]').forEach((el) => {
    el.hidden = !(heuteIso >= el.dataset.zeitVon && heuteIso <= el.dataset.zeitBis);
  });

  // Startseite: Kasten „Onnis Adventskalender“ – vor dem 1.12. „Noch N× schlafen“, 1.–24.12. heutiges Türchen, danach weg
  const teaser = document.querySelector('.ak-teaser');
  if (teaser) {
    const jahr = +teaser.dataset.akJahr;
    const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Berlin', year: 'numeric', month: '2-digit', day: '2-digit' })
      .formatToParts(new Date()).filter((x) => x.type !== 'literal').map((x) => [x.type, +x.value]));
    const tage = Date.UTC(jahr, 11, 1) / 864e5 - Date.UTC(p.year, p.month - 1, p.day) / 864e5;
    const count = teaser.querySelector('.ak-t-count');
    if (tage > 0) count.textContent = tage === 1 ? 'Morgen geht’s los!' : `Noch ${tage}× schlafen`;
    else if (tage > -24) {
      const n = 1 - tage;
      count.textContent = `Heute: Türchen ${n}`;
      teaser.href = `/onni-adventskalender/#tag-${n}`;
    } else teaser.hidden = true;
  }

  // Onnis Adventskalender: Türchen N öffnet sich am N. Dezember um 0 Uhr (deutsche Zeit). Video lädt erst beim Klick.
  const grid = document.querySelector('.ak-grid');
  if (grid) {
    const jahr = +grid.dataset.akJahr;
    const parts = (d) => Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Berlin', year: 'numeric', month: '2-digit', day: '2-digit' })
      .formatToParts(d).filter((p) => p.type !== 'literal').map((p) => [p.type, +p.value]));
    let heute = parts(new Date());
    // Nur lokal zum Testen: ?datum=2026-12-05
    const test = /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && new URLSearchParams(location.search).get('datum');
    if (test) { const [y, m, d] = test.split('-').map(Number); heute = { year: y, month: m, day: d }; }
    const tagHeute = Date.UTC(heute.year, heute.month - 1, heute.day) / 864e5;
    const player = document.getElementById('ak-player');
    const msg = document.querySelector('.ak-msg');
    const vid = player.querySelector('video');
    const offen = (n) => tagHeute >= Date.UTC(jahr, 11, n) / 864e5;
    const zeige = (b, scroll) => {
      grid.querySelectorAll('.ak-door.aktiv').forEach((x) => x.classList.remove('aktiv'));
      b.classList.add('aktiv');
      player.querySelector('.ak-titel').textContent = `Türchen ${b.dataset.tag}: ${b.dataset.titel}`;
      vid.poster = b.dataset.poster;
      vid.src = b.dataset.src;
      const yt = b.dataset.yt ? `<a href="${b.dataset.yt}" rel="noopener" target="_blank">▶ Auf YouTube ansehen</a> · ` : '';
      player.querySelector('.ak-links').innerHTML = `${yt}<span class="ak-gross">Für die Großen: <a href="${b.dataset.gross}">${b.dataset.grossText} →</a></span>`;
      // Teilen-Knöpfe für genau dieses Türchen (Vorlage = allgemeine Reihe unter dem Kalender, gleiche Symbole)
      const vorlage = document.querySelector('.share-row:not(.ak-share)');
      const box = player.querySelector('.ak-share');
      if (vorlage && box) {
        const text = `Onnis Adventskalender, Türchen ${b.dataset.tag}: ${b.dataset.titel} 🎄 ${location.origin}/onni-adventskalender/#tag-${b.dataset.tag}`;
        box.innerHTML = vorlage.innerHTML;
        box.querySelector('.sh-wa').href = `https://wa.me/?text=${encodeURIComponent(text)}`;
        box.querySelector('.sh-mail').href = `mailto:?subject=${encodeURIComponent(`Onni, Türchen ${b.dataset.tag} 🎄`)}&body=${encodeURIComponent(text)}`;
        box.querySelector('.sh-copy').dataset.text = text;
      }
      player.hidden = false;
      msg.textContent = '';
      history.replaceState(null, '', `#tag-${b.dataset.tag}`);
      if (scroll) player.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
    grid.querySelectorAll('.ak-door').forEach((b) => {
      const n = +b.dataset.tag;
      const info = b.querySelector('.ak-info');
      if (!offen(n) && !b.dataset.vorschau) {
        const rest = Date.UTC(jahr, 11, n) / 864e5 - tagHeute;
        b.classList.add('zu');
        info.textContent = rest === 1 ? 'Morgen!' : `Noch ${rest}× schlafen`;
        b.setAttribute('aria-label', `Türchen ${n} – öffnet sich am ${n}. Dezember`);
        b.addEventListener('click', () => {
          b.classList.remove('wackel'); void b.offsetWidth; b.classList.add('wackel');
          msg.textContent = `Psst … Türchen ${n} öffnet sich erst am ${n}. Dezember.`;
        });
      } else if (b.dataset.src) {
        b.classList.add('auf');
        b.style.backgroundImage = `url("${b.dataset.poster}")`;
        info.textContent = !offen(n) ? 'Schon offen: Kostprobe' : b.dataset.titel;
        b.setAttribute('aria-label', `Türchen ${n}: ${b.dataset.titel} – Video ansehen`);
        b.addEventListener('click', () => { zeige(b, true); vid.play().catch(() => {}); });
      } else {
        b.classList.add('bald');
        info.textContent = 'Kommt gleich';
        b.addEventListener('click', () => { msg.textContent = `Türchen ${n} wird gerade noch gepackt – schau bald wieder vorbei.`; });
      }
    });
    const m = location.hash.match(/^#tag-(\d+)$/);
    const ziel = m && document.getElementById(`tag-${m[1]}`);
    if (ziel && ziel.classList.contains('auf')) zeige(ziel, true);
  }
  // Geschenkidee einzeln teilen (Toni 13.11.): Knopf oben rechts in jeder Ideen-Karte mit Amazon-Link.
  // Geteilt wird unsere Seite mit Sprungmarke #idee-…, nicht der Amazon-Link; Ziel-Karte leuchtet beim Öffnen kurz auf.
  const slug = (t) => 'idee-' + t.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss')
    .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 50);
  const ideeKnoepfe = (wurzel) => wurzel.querySelectorAll('.idea').forEach((k) => {
    const h = k.querySelector('h3');
    if (!h || k.querySelector('.idee-teilen') || !k.querySelector('a[rel~="sponsored"]')) return;
    if (!k.id) { let id = slug(h.textContent), n = 2; while (document.getElementById(id)) id = slug(h.textContent) + '-' + n++; k.id = id; }
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'idee-teilen'; b.textContent = '📤 Teilen';
    b.setAttribute('aria-label', `Geschenkidee „${h.textContent.trim()}“ teilen`);
    k.appendChild(b);
  });
  ideeKnoepfe(document);
  document.querySelectorAll('.idea-grid').forEach((g) => new MutationObserver(() => ideeKnoepfe(g)).observe(g, { childList: true }));
  document.addEventListener('click', (e) => {
    const b = e.target.closest('.idee-teilen');
    if (!b) return;
    e.preventDefault(); e.stopPropagation();
    const k = b.closest('.idea'), titel = k.querySelector('h3').textContent.trim(), p = k.querySelector('p');
    const url = location.origin + location.pathname + '#' + k.id;
    const text = `🎁 Geschenkidee: ${titel}${p ? ' – ' + p.textContent.trim() : ''}\n${url}`;
    if (navigator.share) { navigator.share({ text }).catch(() => {}); return; }
    (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => {
      b.textContent = '✓ Kopiert'; setTimeout(() => { b.textContent = '📤 Teilen'; }, 2000);
    }).catch(() => { location.hash = k.id; b.textContent = 'Link oben kopieren'; });
  }, true);
  const ideeZiel = location.hash.startsWith('#idee-') && document.getElementById(location.hash.slice(1));
  if (ideeZiel) { ideeZiel.scrollIntoView({ block: 'center' }); ideeZiel.classList.add('idee-ziel'); }
})();

// Amazon-Preise höchstens 24 Std. zeigen (Amazon-Regel): ist der Stand älter, Preis samt Stand-Zeile ausblenden.
(function () {
  document.querySelectorAll('.pk-preis[data-stand]').forEach(function (p) {
    var t = Date.parse(p.getAttribute('data-stand'));
    if (!t || Date.now() - t > 24 * 3600 * 1000) {
      var k = p.closest('.pk');  // auch die Preise der Alternativen (13.12.)
      if (k) k.querySelectorAll('.pk-alt b').forEach(function (b) { b.remove(); });
      p.remove();
    }
  });
})();
