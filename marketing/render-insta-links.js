// Instagram-Story „Noch mehr von Onni“ (06.12.): Story-Bild mit freiem Platz für den Link-Sticker → https://wichtellos.de/links/
//   marketing/social/advent/story-links.jpg   1080x1920
// Business Suite setzt den Link-Sticker bei ≈46 % Höhe in die Mitte (nicht verschiebbar) → Mitte frei lassen.
// Hintergrund: bild-07 aus „Onni Neuigkeit Morgen-Streich“ (Video-Bauen). Aufruf: node marketing/render-insta-links.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const BG = 'G:/Video bauen Projekte/Onni Neuigkeit Morgen-Streich/bild-07.jpg';
const img = (f) => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');

const story = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Fredoka,sans-serif;text-align:center;color:#fff;
  background:url(${img(BG)}) center / cover no-repeat}
.oben{position:absolute;top:0;left:0;right:0;height:700px;background:linear-gradient(rgba(20,12,8,.8),rgba(20,12,8,.5) 70%,rgba(20,12,8,0))}
h1{position:absolute;top:130px;left:40px;right:40px;margin:0;font-size:100px;line-height:1.05;font-weight:600;text-shadow:0 4px 14px rgba(0,0,0,.6)}
.sub{position:absolute;top:400px;left:40px;right:40px;font-size:54px;line-height:1.25;text-shadow:0 3px 10px rgba(0,0,0,.7)}
.sub b{color:#ffd76a;font-weight:600}
.pfeil{position:absolute;top:590px;left:0;right:0;font-size:80px}
.ki{position:absolute;bottom:28px;right:34px;font-size:26px;opacity:.85;text-shadow:0 2px 6px rgba(0,0,0,.8)}
</style></head><body><div class="oben"></div>
<h1>Noch mehr<br>von Onni 🎄</h1>
<div class="sub">Alle Türchen <b>gratis</b>,<br>Wichtel-Tassen &amp; Geschenkideen</div>
<div class="pfeil">👇</div>
<div class="ki">Mit KI erstellt</div>
</body></html>`;

(async () => {
  const out = path.join(__dirname, 'social', 'advent');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(story, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, 'story-links.jpg'), type: 'jpeg', quality: 90 });
  await b.close();
  console.log('story-links.jpg');
})();
