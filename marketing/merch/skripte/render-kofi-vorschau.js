// Ko-fi-Shop-Vorschaubild 2:1 (1200x600), gleiche Bausteine wie teaser-onni-a3.jpg
// node marketing/merch/skripte/render-kofi-vorschau.js -> marketing/merch/shop/kofi-vorschau.jpg
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..', '..', '..');
const H = path.join(__dirname, '..', 'shop', 'handy');
const img = (n) => 'data:image/png;base64,' + fs.readFileSync(path.join(H, n + '-klein.png')).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets', 'fonts', 'fredoka-latin-600-normal.woff2')).toString('base64');

// fester Zufall, damit Schnee bei jedem Lauf gleich ist
let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
let schnee = '';
for (let i = 0; i < 190; i++) {
  const d = 1.5 + r() * 3.5;
  schnee += `<i style="left:${r() * 1200}px;top:${r() * 560}px;width:${d}px;height:${d}px;opacity:${0.35 + r() * 0.6}"></i>`;
}
let lichter = '';
for (let i = 0; i < 36; i++) {
  const d = 8 + r() * 14;
  lichter += `<b style="left:${r() * 1200}px;top:${545 + r() * 45}px;width:${d}px;height:${d}px;opacity:${0.35 + r() * 0.5}"></b>`;
}

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:F;src:url(${font})}
*{box-sizing:border-box}body{margin:0;width:1200px;height:600px;overflow:hidden;position:relative;
background:linear-gradient(180deg,#253245 0%,#3a475a 30%,#55657a 65%,#788598 100%)}
.glow{position:absolute;left:350px;top:-120px;width:500px;height:360px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.16),rgba(255,255,255,0))}
i{position:absolute;border-radius:50%;background:#fff}
b{position:absolute;border-radius:50%;background:#f2c46b;filter:blur(2px)}
.txt{position:absolute;left:0;right:0;top:60px;text-align:center;font-family:F;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.35)}
.h{font-size:64px;line-height:1.05}.s{margin-top:18px;font-size:32px;line-height:1.3}
.p{position:absolute;filter:drop-shadow(0 10px 14px rgba(10,15,30,.35))}
</style></head><body>
<div class="glow"></div>${schnee}${lichter}
<div class="txt"><div class="h">Onnis Wichtelkiste</div><div class="s">Ausmalbilder, Briefe und Sticker<br>zum Ausdrucken, kostenlos</div></div>
<img class="p" src="${img('onni-ulla')}" style="left:880px;top:230px;width:300px">
<img class="p" src="${img('onni-keks')}" style="left:50px;top:200px;height:370px">
<img class="p" src="${img('onni-herz')}" style="left:200px;top:215px;height:360px">
</body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 600 } });
  await p.setContent(html); await p.waitForTimeout(500);
  const out = path.join(__dirname, '..', 'shop', 'kofi-vorschau.jpg');
  await p.screenshot({ path: out, type: 'jpeg', quality: 86 });
  await b.close();
  console.log(out, fs.statSync(out).size);
})();
