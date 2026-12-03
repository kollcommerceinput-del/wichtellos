// Story 03.12.: „Onni kommt jetzt um 18 Uhr – erst ausmalen, dann schauen“ (Grund: Wichtel-Ausmalbuch)
// Hintergrund: bild-06.jpg aus Projekt „Werbung 18 Uhr“ (Buch-Cover auf Rot). Ausgabe: marketing/social/advent/story-18uhr-buch.jpg
// Aufruf: node marketing/render-story-18uhr-buch.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const BG = 'G:/Video bauen Projekte/Werbung 18 Uhr/bild-06.jpg';
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Fredoka,'Segoe UI Emoji',sans-serif;color:#fff;text-align:center;
  background:url(${img(BG)}) center/cover no-repeat}
h1{position:absolute;top:80px;left:30px;right:30px;margin:0;font-size:96px;line-height:1.05;font-weight:600;text-shadow:0 4px 14px rgba(0,0,0,.45)}
h1 b{color:#ffd76a}
.sub{position:absolute;top:300px;left:40px;right:40px;font-size:50px;line-height:1.2;text-shadow:0 3px 10px rgba(0,0,0,.5)}
.unten{position:absolute;top:1775px;left:30px;right:30px;font-size:52px;line-height:1.15;text-shadow:0 3px 10px rgba(0,0,0,.5)}
.unten b{color:#ffd76a}
.ki{position:absolute;right:24px;bottom:14px;font:22px sans-serif;opacity:.8}
</style></head><body>
<h1>Onni kommt jetzt<br>um <b>18 Uhr</b> 🕕</h1>
<div class="sub">Erst die Türchen-Seite ausmalen,<br>dann Onnis Geschichte schauen 🖍️</div>
<div class="unten">Mit eurem Wichtelnamen – <b>gratis</b> auf wichtellos.de</div>
<div class="ki">Mit KI erstellt</div>
</body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(html, { waitUntil: 'load' });
  await p.waitForTimeout(500);
  const out = path.join(__dirname, 'social/advent/story-18uhr-buch.jpg');
  await p.screenshot({ path: out, type: 'jpeg', quality: 90 });
  await b.close();
  console.log(out);
})();
