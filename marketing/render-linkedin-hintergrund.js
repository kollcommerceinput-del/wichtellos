// LinkedIn-Hintergrundbild (1584x396) mit dem 3D-Wichtel -> marketing/linkedin-hintergrund.png
// Hintergrund: Werkstatt-Standbild (KI, ohne Gemini-Zeichen), links Text auf abgedunkeltem Verlauf.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const bg = 'data:image/jpeg;base64,' + fs.readFileSync(path.join(__dirname, 'reel', 'wichtel3d', 'stills', 'werkstatt.jpg')).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');

const html = `<!doctype html><html lang="de"><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
*{box-sizing:border-box}
body{margin:0;width:1584px;height:396px;overflow:hidden;position:relative;font-family:'Segoe UI',system-ui,sans-serif;color:#fff}
.bgblur{position:absolute;inset:-40px;width:calc(100% + 80px);height:calc(100% + 80px);object-fit:cover;filter:blur(18px) brightness(.55)}
.bg{position:absolute;left:470px;top:-100px;width:1200px;height:auto;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 18%)}
.shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(30,14,8,.88) 0%,rgba(30,14,8,.75) 40%,rgba(30,14,8,.15) 58%,rgba(30,14,8,0) 66%)}
.stripe{position:absolute;top:0;left:0;right:0;height:10px;background:repeating-linear-gradient(90deg,#c62828 0 120px,#f2b705 120px 160px,#1f6f4a 160px 280px,#f2b705 280px 320px)}
.text{position:absolute;left:410px;top:0;bottom:0;width:720px;display:flex;flex-direction:column;justify-content:center}
h1{font-family:Fredoka,sans-serif;font-weight:600;font-size:50px;line-height:1.05;white-space:nowrap;margin:0;text-shadow:0 4px 24px rgba(0,0,0,.5)}
.line{width:100px;height:6px;border-radius:3px;background:#f2b705;margin:16px 0}
p{font-size:22px;line-height:1.5;margin:0;opacity:.95;white-space:nowrap}
.url{margin-top:20px;align-self:flex-start;background:#c62828;font-family:Fredoka,sans-serif;font-size:30px;padding:9px 30px;border-radius:999px;box-shadow:0 14px 40px rgba(0,0,0,.4)}
</style></head><body>
<img class="bgblur" src="${bg}"><img class="bg" src="${bg}"><div class="shade"></div><div class="stripe"></div>
<div class="text"><h1>Wichteln online auslosen 🎁</h1><div class="line"></div>
<p>Kostenlos · ohne Anmeldung · per WhatsApp<br>Geschenkideen · Wichtelspiele · Selbermachen</p>
<div class="url">wichtellos.de</div></div>
</body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1584, height: 396 } });
  await p.setContent(html);
  await p.evaluate(() => document.fonts.ready);
  const out = path.join(__dirname, 'linkedin-hintergrund.png');
  await p.screenshot({ path: out });
  await b.close();
  console.log('fertig:', out);
})();
