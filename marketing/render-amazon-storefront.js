// Amazon-Storefront (09.12.): Profilbild 1000x1000 + Titelbild 2400x800, Onni mit Geschenk auf Dunkelgrün.
// node marketing/render-amazon-storefront.js -> marketing/amazon-storefront/
const fs = require('fs'); const path = require('path'); const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..'); const OUT = path.join(__dirname, 'amazon-storefront');
fs.mkdirSync(OUT, { recursive: true });
const b64 = (f) => fs.readFileSync(path.join(ROOT, f)).toString('base64');
const font = 'data:font/woff2;base64,' + b64('assets/fonts/fredoka-latin-600-normal.woff2');
const onni = 'data:image/png;base64,' + b64('marketing/merch/onni-druck/final/onni-geschenk.png');
const css = `@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
html,body{margin:0;overflow:hidden;font-family:Fredoka,sans-serif;background:radial-gradient(circle at 50% 45%,#2d6a4f,#1b4332 70%)}`;
const profil = `<!doctype html><html><head><meta charset="utf-8"><style>${css}
body{width:1000px;height:1000px;position:relative}
img{position:absolute;left:50%;top:30px;height:1150px;transform:translateX(-50%)}
.f{position:absolute;left:0;right:0;bottom:0;height:110px;background:linear-gradient(rgba(27,67,50,0),#1b4332 70%)}
</style></head><body><img src="${onni}"><div class="f"></div></body></html>`;
const banner = `<!doctype html><html><head><meta charset="utf-8"><style>${css}
body{width:2400px;height:800px;position:relative;background:radial-gradient(ellipse at 62% 50%,#2d6a4f,#1b4332 65%)}
.box{position:absolute;left:330px;top:50%;transform:translateY(-50%);color:#fff;width:1250px}
h1{font-size:108px;margin:0;line-height:1.05;white-space:nowrap}
p{font-size:52px;margin:24px 0 0;color:#ffe9a8}
img{position:absolute;left:1620px;top:30px;height:1000px}
.st{position:absolute;color:#ffe9a8;opacity:.5;font-size:40px}
</style></head><body>
<span class="st" style="left:180px;top:120px">✦</span><span class="st" style="left:1380px;top:90px">✦</span><span class="st" style="left:2150px;top:160px">✦</span><span class="st" style="left:260px;top:640px">✦</span><span class="st" style="left:2250px;top:600px">✦</span>
<div class="box"><h1>Onnis Wichtel-Lieblinge</h1><p>Geschenke, Tassen mit Witz, Streiche, Filme und Bücher</p></div>
<img src="${onni}"></body></html>`;
(async () => {
  const br = await chromium.launch();
  for (const [name, html, w, h] of [['profilbild.jpg', profil, 1000, 1000], ['titelbild.jpg', banner, 2400, 800]]) {
    const pg = await br.newPage({ viewport: { width: w, height: h } });
    await pg.setContent(html); await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(OUT, name), type: 'jpeg', quality: 90 }); await pg.close();
  }
  await br.close(); console.log('fertig:', OUT);
})();
