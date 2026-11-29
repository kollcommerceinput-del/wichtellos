// Instagram-Highlight „Advent“ (29.11.):
//   marketing/social/advent/story-advent.jpg     1080x1920  Titel-Story mit Platz für den Link-Sticker in der Mitte
//                                                (Business Suite setzt ihn bei ≈46 % Höhe) → /onni-adventskalender/
//   marketing/social/highlights-onni/cover-advent-a.png  Onni „psst“ auf blauem Kreis (Stil wie die anderen Titelbilder)
//   marketing/social/highlights-onni/cover-advent-b.png  Kerze aus dem 1.-Advent-Video im Kreis
// Hintergrundbilder: Projekt „TikTok Onni 1. Advent“ (Video-Bauen). Aufruf: node marketing/render-insta-advent.js
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const SRC = 'G:/Video bauen Projekte/TikTok Onni 1. Advent';
const img = (f, t = 'jpeg') => `data:image/${t};base64,` + fs.readFileSync(f).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const BLAU = '#2b4c7e';

const story = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Fredoka,sans-serif;text-align:center;color:#fff;
  background:url(${img(path.join(SRC, 'bild-01.jpg'))}) center / cover no-repeat}
.oben{position:absolute;top:0;left:0;right:0;height:620px;background:linear-gradient(rgba(20,12,8,.78),rgba(20,12,8,.45) 70%,rgba(20,12,8,0))}
h1{position:absolute;top:120px;left:40px;right:40px;margin:0;font-size:92px;line-height:1.05;font-weight:600;text-shadow:0 4px 14px rgba(0,0,0,.6)}
.sub{position:absolute;top:360px;left:40px;right:40px;font-size:52px;line-height:1.25;text-shadow:0 3px 10px rgba(0,0,0,.7)}
.sub b{color:#ffd76a;font-weight:600}
</style></head><body><div class="oben"></div>
<h1>Onnis<br>Adventskalender 🎄</h1>
<div class="sub">Jeden Tag eine neue Folge –<br><b>gratis</b> zum Anschauen &amp; Anhören</div>
</body></html>`;

const coverA = `<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;width:1080px;height:1080px;background:${BLAU};display:flex;align-items:center;justify-content:center;overflow:hidden}
body::before{content:'';position:absolute;width:860px;height:860px;border-radius:50%;background:#fff8f0}
img{position:relative;width:760px;filter:drop-shadow(0 16px 20px rgba(0,0,0,.25))}
</style></head><body><img src="${img(path.join(__dirname, 'onni', 'sticker-psst.png'), 'png')}"></body></html>`;

const coverB = `<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;width:1080px;height:1080px;background:${BLAU};display:flex;align-items:center;justify-content:center;overflow:hidden}
div{width:860px;height:860px;border-radius:50%;background:url(${img(path.join(SRC, 'bild-05.jpg'))}) 20% 66% / 150% auto no-repeat}
</style></head><body><div></div></body></html>`;

(async () => {
  const outS = path.join(__dirname, 'social', 'advent');
  const outC = path.join(__dirname, 'social', 'highlights-onni');
  fs.mkdirSync(outS, { recursive: true });
  const b = await chromium.launch();
  let p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(story, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(outS, 'story-advent.jpg'), type: 'jpeg', quality: 90 });
  p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  for (const [name, html] of [['a', coverA], ['b', coverB]]) {
    await p.setContent(html, { waitUntil: 'load' });
    await p.screenshot({ path: path.join(outC, `cover-advent-${name}.png`) });
  }
  await b.close();
  console.log('Story + 2 Titelbilder');
})();
