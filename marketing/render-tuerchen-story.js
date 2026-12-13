// Morgen-Story „Neues Türchen ist da“ (Toni 13.12.): Titelblatt + eine Zeile, 1080×1920.
// Aufruf: node marketing/render-tuerchen-story.js 14 20
// Quelle: G:\Video bauen Projekte\Titelblatt Entwurf\titelblatt-NN-A.jpg
// Ziel:   _upload/stories/tuerchen-story-NN.jpg (git-ignoriert)
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const QUELLE = 'G:/Video bauen Projekte/Titelblatt Entwurf';
const ZIEL = path.join(ROOT, '_upload', 'stories');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const ZEILE = 'Neues Türchen ist da 🎄<br>Was erlebt Onni heute?';

(async () => {
  const [von, bis] = process.argv.slice(2).map(Number);
  fs.mkdirSync(ZIEL, { recursive: true });
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (let n = von; n <= bis; n++) {
    const nn = String(n).padStart(2, '0');
    const f = path.join(QUELLE, `titelblatt-${nn}-A.jpg`);
    if (!fs.existsSync(f)) { console.log('fehlt:', f); continue; }
    const bild = 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
    await pg.setContent(`<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:F;src:url('${font}') format('woff2');font-weight:600}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden}
body{background:url('${bild}') center/cover}
.z{position:absolute;left:90px;right:90px;top:1585px;padding:26px 30px;border-radius:40px;
background:rgba(178,34,52,.92);color:#fff;font:600 58px/1.25 F,'Segoe UI Emoji',sans-serif;text-align:center}
</style><div class="z">${ZEILE}</div>`);
    await pg.evaluate(() => document.fonts.ready);
    const out = path.join(ZIEL, `tuerchen-story-${nn}.jpg`);
    await pg.screenshot({ path: out, type: 'jpeg', quality: 90 });
    console.log(out);
  }
  await b.close();
})();
