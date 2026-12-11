// LinkedIn-Profilbild „AK“ (800x800, rund beschnitten von LinkedIn) -> marketing/linkedin-profilbild-ak.png
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
body{margin:0;width:800px;height:800px;overflow:hidden;background:radial-gradient(circle at 35% 30%,#d93a3a 0%,#c62828 45%,#9e1d1d 100%);display:flex;align-items:center;justify-content:center;position:relative}
.ak{font-family:Fredoka,sans-serif;font-weight:600;font-size:330px;color:#fff;letter-spacing:-6px;line-height:1;margin-top:-20px;text-shadow:0 8px 30px rgba(0,0,0,.25)}
.line{position:absolute;left:50%;top:560px;width:150px;height:16px;margin-left:-75px;border-radius:8px;background:#f2b705}
</style></head><body><div class="ak">AK</div><div class="line"></div></body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 800, height: 800 } });
  await p.setContent(html);
  await p.evaluate(() => document.fonts.ready);
  const out = path.join(__dirname, 'linkedin-profilbild-ak.png');
  await p.screenshot({ path: out });
  await b.close();
  console.log('fertig:', out);
})();
