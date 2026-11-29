// Insta-/FB-Story „Keine Folge verpassen“ → WhatsApp-Kanal (29.11.)
//   marketing/social/advent/story-whatsapp.jpg  1080x1920, Mitte frei für den Link-Sticker (Business Suite ≈46 % Höhe)
// Hintergrund: Bild 5 „Fertig gepackt“ aus Projekt „TikTok Onni packt schon mal“ (Video-Bauen), ohne Tageszahl.
// Aufruf: node marketing/render-story-whatsapp.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const BG = 'G:/Video bauen Projekte/TikTok Onni packt schon mal/bild-05.jpg';
const img = f => 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Fredoka,sans-serif;text-align:center;color:#fff;
  background:url(${img(BG)}) center / cover no-repeat}
.oben{position:absolute;top:0;left:0;right:0;height:820px;background:linear-gradient(rgba(20,12,8,.82),rgba(20,12,8,.6) 75%,rgba(20,12,8,0))}
h1{position:absolute;top:130px;left:40px;right:40px;margin:0;font-size:96px;line-height:1.05;font-weight:600;text-shadow:0 4px 14px rgba(0,0,0,.6)}
.sub{position:absolute;top:370px;left:40px;right:40px;font-size:54px;line-height:1.25;text-shadow:0 3px 10px rgba(0,0,0,.7)}
.sub b{color:#ffd76a;font-weight:600}
.wa{position:absolute;top:560px;left:60px;right:60px;display:flex;align-items:center;justify-content:center;gap:26px;
  font-size:50px;line-height:1.2;text-align:left;text-shadow:0 3px 10px rgba(0,0,0,.8)}
.wa svg{width:130px;height:130px;flex:none;filter:drop-shadow(0 6px 14px rgba(0,0,0,.5))}
.ki{position:absolute;right:28px;bottom:24px;font-size:26px;opacity:.85;text-shadow:0 2px 6px rgba(0,0,0,.8)}
</style></head><body><div class="oben"></div>
<h1>Keine Folge<br>verpassen! 🔔</h1>
<div class="sub">Alle Folgen von Onni<br><b>gratis</b> zum Anschauen &amp; Anhören</div>
<div class="wa"><svg viewBox="0 0 48 48" aria-hidden="true">
<path d="M24 4a20 20 0 0 0-17.2 30.2L4 44l10.1-2.7A20 20 0 1 0 24 4z" fill="#fff"/>
<path d="M24 7.5a16.5 16.5 0 0 0-14 25.2l-1.9 6.9 7.1-1.9A16.5 16.5 0 1 0 24 7.5z" fill="#25D366"/>
<g transform="translate(12.5 12.5) scale(0.96)" fill="#fff"><path d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"/></g>
</svg><span>Auf <b style="color:#ffd76a">wichtellos.de</b> findet<br>ihr unseren WhatsApp-Kanal</span></div>
<div class="ki">Mit KI erstellt</div>
</body></html>`;

(async () => {
  const out = path.join(__dirname, 'social', 'advent');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, 'story-whatsapp.jpg'), type: 'jpeg', quality: 90 });
  await b.close();
  console.log('story-whatsapp.jpg');
})();
