// Spreadshop-Teaser „ruhig“ (Toni 08.11.): nur Lichterkette, Logo-Wichtel außen, Tannen, Schnee – Mitte frei für Text.
// Spreadshop zeigt den Teaser mit opacity .5 über #F6EFE6 → danach `python marketing/merch/skripte/gegen-schleier.py` (Farben vorab verstärken).
// node marketing/merch/skripte/render-shop-banner-ruhig.js -> marketing/merch/shop/teaser-ruhig-roh.png
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..', '..', '..');
const svg = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
const lights = svg('grafik/lichterkette.svg'), wichtel = svg('wichtel.svg');
const tanne = (x, h, c) => `<div class="tanne" style="left:${x}px;bottom:34px;border-left-width:${h * 0.36}px;border-right-width:${h * 0.36}px;border-bottom:${h}px solid ${c}"></div>`;
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;width:1400px;height:400px;overflow:hidden;position:relative;background:#F6EFE6}
.lights{position:absolute;top:-4px;left:0;right:0;display:flex}.lights svg{width:25%;height:auto}
.w{position:absolute;bottom:40px;width:118px}.w svg{width:100%;height:auto;display:block}
.tanne{position:absolute;width:0;height:0;border-left:solid transparent;border-right:solid transparent}
.schnee{position:absolute;left:-40px;right:-40px;bottom:-30px;height:80px;background:#fff;border-radius:50%}
.stern{position:absolute;color:#f2b705;font-size:30px}
.punkt{position:absolute;width:8px;height:8px;border-radius:50%;background:#f2b705}
</style></head><body>
<div class="lights">${lights}${lights}${lights}${lights}</div>
${tanne(120, 120, '#1D3B2C')}${tanne(330, 80, '#1f6f4a')}${tanne(1000, 80, '#1f6f4a')}${tanne(1190, 120, '#1D3B2C')}
<div class="w" style="left:200px">${wichtel}</div>
<div class="w" style="left:1080px;transform:scaleX(-1)">${wichtel}</div>
<div class="schnee"></div>
<span class="stern" style="left:430px;top:120px">★</span><span class="stern" style="left:950px;top:150px">★</span>
<span class="stern" style="left:160px;top:110px;font-size:22px">★</span><span class="stern" style="left:1230px;top:100px;font-size:22px">★</span>
<span class="punkt" style="left:470px;top:250px"></span><span class="punkt" style="left:900px;top:240px"></span>
<span class="punkt" style="left:290px;top:150px"></span><span class="punkt" style="left:1120px;top:140px"></span>
</body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1400, height: 400 } });
  await p.setContent(html);
  const out = path.join(__dirname, '..', 'shop', 'teaser-ruhig-roh.png');
  await p.screenshot({ path: out }); await b.close(); console.log(out);
})();
