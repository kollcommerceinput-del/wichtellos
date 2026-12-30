// Geschenkefinder: jede Person × Preisstufe × (ohne Hobby + jedes Hobby der Person). Kein Vorschlag darf außerhalb der Preisspanne liegen.
// Aufruf: node tests/finder-budget.js [http://127.0.0.1:8766] [--kurz]
const { chromium } = require('playwright');
(async () => {
  const basis = process.argv[2]?.startsWith('http') ? process.argv[2] : 'http://127.0.0.1:8766';
  const kurz = process.argv.includes('--kurz');
  const AB = { 100: 50, 200: 100, 500: 200, 9999: 500 };
  const br = await chromium.launch(); const c = await br.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
  if (basis.includes('127.0.0.1')) {  // lokal ohne Server: Dateien direkt aus website/ (der kleine Python-Server fällt bei parallelen Läufen um)
    const fs = require('fs'), path = require('path'), W = path.join(__dirname, '..', 'website'), merk = {};
    const ART = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css', json: 'application/json' };
    await c.route('**/*', (r) => {
      const u = new URL(r.request().url());
      if (u.origin !== basis || /\.(webp|png|jpg|mp4|woff2|svg)$/.test(u.pathname)) return r.abort();
      const f = path.join(W, u.pathname.endsWith('/') ? u.pathname + 'index.html' : u.pathname);
      if (!(f in merk)) merk[f] = fs.existsSync(f) ? fs.readFileSync(f) : null;
      return merk[f] ? r.fulfill({ body: merk[f], contentType: ART[f.split('.').pop()] || 'text/plain' }) : r.fulfill({ status: 404, body: '' });
    });
  } else await c.route(/amazon\.|\.(webp|mp4)/, (r) => r.abort());
  const p = await c.newPage(); const js = []; p.on('pageerror', (e) => js.push(e.message));
  await p.goto(basis + '/geschenke-generator/');
  const cfg = JSON.parse(await p.locator('[data-finder] script').first().textContent());
  let n = 0, karten = 0, mitPreis = 0, hinweise = 0; const fehler = [];
  const mags = kurz ? ['', 'garten', 'technik'] : ['', ...cfg.mag.map((m) => m[0])];
  const [ti, tn] = (process.argv.find((a) => /^\d+\/\d+$/.test(a)) || '1/1').split('/').map(Number);  // z. B. 2/5: nur jede 5. Person, für parallele Läufe
  for (const per of cfg.personen.filter((_, i) => i % tn === ti - 1)) for (const b of [50, 100, 200, 500, 9999]) for (const m of mags) {
    // Ohne Neuladen über „Stichwort“ einstellen, so passen alle Hobbys in etwa eine Minute (4 parallele Läufe)
    const [r, h] = await p.evaluate(async ([w, bud, mag]) => {
      const q = (x) => document.querySelector(x), warte = async (f) => { for (let i = 0; i < 200 && !f(); i++) await new Promise((o) => setTimeout(o, 5)); };
      if (q('#of-frage').hidden || !q('#of-frage [data-reset]')) q('[data-modus="direkt"]').click();
      await warte(() => q('#of-frage [data-reset]')); q('[data-reset]').click();
      for (const [k, v] of [['p', w], ['anlass', 'geb'], ['budget', String(bud)]]) { const s = q(`[data-sel="${k}"]`); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }
      if (mag) q(`#of-frage [data-k="mag"] [data-v="${mag}"]`).click();
      q('#of-ergebnis').innerHTML = ''; q('#of-frage [data-los]').click();
      await warte(() => q('#of-ergebnis .of-idee, #of-ergebnis .of-leer'));
      return [[...document.querySelectorAll('#of-ergebnis .of-idee')].map((x) => [x.dataset.n, x.querySelector('.of-preis')?.innerText || '', x.querySelector('.of-amazon')?.href || '']),
        document.querySelectorAll('.of-hinweis').length];
    }, [per[0], b, m]);
    hinweise += h; n++; karten += r.length;
    const wo = `${per[0]}/${b}/${m || '-'}`;
    if (r.length < 6) fehler.push(`${wo}: nur ${r.length} Ideen`);
    const urls = r.map((x) => x[2]).filter((u) => u.includes('/dp/')); if (new Set(urls).size < urls.length) fehler.push(`${wo}: gleiches Produkt doppelt`);
    for (const [name, preis, url] of r) {
      const z = preis.match(/^([\d.]+),(\d\d)\s*€/);
      if (z) { mitPreis++; const w = +(z[1].replace(/\./g, '') + '.' + z[2]); if (w > b || w < (AB[b] || 0)) fehler.push(`${wo}: ${name} kostet ${w}`); }
      else if (AB[b] && !decodeURIComponent(url).includes(`p_36:${AB[b] * 100}-`)) fehler.push(`${wo}: ${name} ohne Untergrenze ${url} | ${preis}`);
    }
  }
  console.log(`${n} Anfragen, ${karten} Karten, ${mitPreis} mit Preis, ${hinweise} mit Hinweis, ${js.length} JS-Fehler, ${fehler.length} Fehler`);
  console.log([...new Set(js)].join('\n'), fehler.slice(0, 40).join('\n'));
  await br.close(); process.exit(fehler.length || js.length ? 1 : 0);
})();
