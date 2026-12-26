// Seit 26.12.: Wichtelwald statt Adventskalender. Mit --entwurf nur nach _upload/profile-2612/.
// YouTube-Kanalbanner 2560x1440 (Toni 05.11.): großes Onni-Kalenderbild, Text im sicheren Bereich (Mitte 1546x423).
// node marketing/render-youtube-banner.js -> marketing/youtube-banner.jpg
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const b64 = (f) => fs.readFileSync(path.join(ROOT, f)).toString('base64');
const font = 'data:font/woff2;base64,' + b64('assets/fonts/fredoka-latin-600-normal.woff2');
const bild = 'data:image/jpeg;base64,' + b64('marketing/youtube-banner-wichtelwald.jpg');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
html,body{margin:0;width:2560px;height:1440px;overflow:hidden;font-family:Fredoka,sans-serif}
.bg{position:absolute;inset:0;background:radial-gradient(ellipse 1100px 900px at 62% 45%,#5b7196,#2b3d5e 55%,#17233c)}
.onni{position:absolute;left:1210px;top:-218px;width:759px;height:1360px;background:url(${bild}) center/100% 100% no-repeat;
-webkit-mask-image:linear-gradient(90deg,transparent,#000 22%,#000 78%,transparent),linear-gradient(180deg,#000 82%,transparent);-webkit-mask-composite:source-in;mask-composite:intersect}
.box{position:absolute;left:520px;top:50%;transform:translateY(-50%);width:760px;text-align:left;color:#fff}
h1{white-space:nowrap;font-size:92px;margin:0;line-height:1;text-shadow:0 6px 24px rgba(0,0,0,.8)}
p{white-space:nowrap;font-size:45px;margin:12px 0 0;color:#ffe9a8;text-shadow:0 4px 16px rgba(0,0,0,.85)}
.url{display:inline-block;background:#c62828;color:#fff;font-size:44px;padding:6px 36px;border-radius:999px;margin-top:16px}
.ki{position:absolute;right:40px;bottom:30px;color:rgba(255,255,255,.7);font-family:'Segoe UI',sans-serif;font-size:30px}
</style></head><body><div class="bg"></div><div class="onni"></div>
<div class="box"><h1>Onni der Wichtel</h1><p>Geschichten aus dem Wichtelwald</p><div class="url">wichtellos.de</div></div>
<div class="ki">Bild: KI-generiert</div></body></html>`;
(async () => {
  const br = await chromium.launch(); const pg = await br.newPage({ viewport: { width: 2560, height: 1440 } });
  await pg.setContent(html); await pg.evaluate(() => document.fonts.ready);
  const out = process.argv.includes('--entwurf') ? path.join(ROOT, '_upload/profile-2612/youtube-banner-entwurf.jpg') : path.join(__dirname, 'youtube-banner.jpg');
  await pg.screenshot({ path: out, type: 'jpeg', quality: 88 }); await br.close();
  console.log('fertig:', out, (fs.statSync(out).size / 1e6).toFixed(1), 'MB');
})();
