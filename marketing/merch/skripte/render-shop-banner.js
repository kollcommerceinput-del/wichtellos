// Spreadshop-Teaser 1400x400 (max 400 KB): Tassen mit unseren Motiven links/rechts, Mitte frei für Überschrift + Knopf (Toni 08.11.)
// node marketing/merch/skripte/render-shop-banner.js -> marketing/merch/shop/teaser-tassen.jpg
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..', '..', '..');
const T = (n) => 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, '..', 'tassen', `tasse-${n}.png`)).toString('base64');
const lights = fs.readFileSync(path.join(ROOT, 'grafik', 'lichterkette.svg'), 'utf8');
const tasse = (n, x, y, h, rot = 0, flip = false) => `
<div class="mug" style="left:${x}px;top:${y}px;height:${h}px;width:${h * 0.82}px;transform:rotate(${rot}deg)${flip ? ' scaleX(-1)' : ''}">
  <div class="henkel" style="width:${h * 0.3}px;height:${h * 0.5}px;border-width:${h * 0.075}px;right:${-h * 0.24}px;top:${h * 0.2}px"></div>
  <div class="body"><img src="${T(n)}" style="${flip ? 'transform:scaleX(-1);' : ''}"></div>
</div>`;
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;width:1400px;height:400px;overflow:hidden;position:relative;
background:radial-gradient(ellipse at 50% 120%,#efe0cc 0,#f6efe6 60%)}
.lights{position:absolute;top:-6px;left:0;right:0;display:flex;opacity:.9}.lights svg{width:25%;height:auto}
.mug{position:absolute;filter:drop-shadow(0 14px 16px rgba(60,35,20,.28))}
.body{position:absolute;inset:0;background:linear-gradient(90deg,#e9e4df 0,#fff 22%,#fff 70%,#ebe6e1 100%);border-radius:10px 10px 18px 18px;
display:flex;align-items:center;justify-content:center;padding:12%}
.body img{max-width:100%;max-height:100%}
.henkel{position:absolute;border-style:solid;border-color:#f1ece7;border-radius:0 50% 50% 0;border-left:0}
.regal{position:absolute;height:14px;background:#7a4e33;border-radius:4px;box-shadow:0 6px 10px rgba(60,35,20,.25)}
.stern{position:absolute;color:#f2b705;font-size:26px}
.punkt{position:absolute;width:7px;height:7px;border-radius:50%;background:#f2b705;opacity:.7}
.tanne{position:absolute;width:0;height:0;border-left:solid transparent;border-right:solid transparent;border-bottom:solid #1D3B2C}
</style></head><body>
<div class="lights">${lights}${lights}${lights}${lights}</div>
<!-- links -->
<div class="regal" style="left:118px;top:338px;width:330px"></div>
${tasse('14', 140, 170, 168)}
${tasse('15', 312, 212, 126)}
<div class="tanne" style="left:70px;top:258px;border-left-width:28px;border-right-width:28px;border-bottom-width:82px"></div>
<!-- rechts -->
<div class="regal" style="left:952px;top:338px;width:330px"></div>
${tasse('17', 966, 212, 126, 0, true)}
${tasse('18', 1110, 170, 168, 0, true)}
<div class="tanne" style="left:1300px;top:258px;border-left-width:28px;border-right-width:28px;border-bottom-width:82px"></div>
<span class="stern" style="left:470px;top:150px">★</span><span class="stern" style="left:905px;top:120px">★</span>
<span class="punkt" style="left:520px;top:300px"></span><span class="punkt" style="left:870px;top:280px"></span>
<span class="punkt" style="left:60px;top:150px"></span><span class="punkt" style="left:1340px;top:170px"></span>
</body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1400, height: 400 } });
  await p.setContent(html); await p.waitForTimeout(300);
  const out = path.join(__dirname, '..', 'shop', 'teaser-tassen.jpg');
  await p.screenshot({ path: out, type: 'jpeg', quality: 86 }); await b.close();
  console.log(out, Math.round(fs.statSync(out).size / 1024) + ' KB');
})();
