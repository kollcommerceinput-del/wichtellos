// probe.html → geschichten-probe.pdf + seite-N.png (wie ../probe/render.js); meldet, ob Text über die Seite läuft
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 794, height: 1123 } });
  await p.goto('file:///' + path.join(__dirname, 'probe.html').replace(/\\/g, '/'));
  await p.evaluate(() => document.fonts.ready);
  const ueber = await p.evaluate(() => [...document.querySelectorAll('section')].map(s => {
    const t = s.querySelector('.text'); if (!t) return 0;
    return Math.round(t.getBoundingClientRect().bottom - (s.getBoundingClientRect().bottom - 22 * 3.78));
  }));
  console.log('Überlauf je Seite (px, >0 = zu lang):', ueber.join(', '));
  await p.pdf({ path: path.join(__dirname, 'geschichten-probe.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
  const s = await p.$$('section');
  for (let i = 0; i < s.length; i++) await s[i].screenshot({ path: path.join(__dirname, `seite-${i + 1}.png`) });
  await b.close();
})();
