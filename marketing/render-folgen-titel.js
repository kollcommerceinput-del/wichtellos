// Titelbilder für die Adventskalender-Folgen (29.11., Toni: „Titelbilder immer mit Zahlen – später 24 verteilt“):
//   marketing/social/advent/titel-NN.jpg  1080x1920  große Türchen-Zahl + Folgentitel oben im 3:4-Ausschnitt
//   (Insta/TikTok schneiden die Rasteransicht auf 3:4 = y 240–1680 zu → Zahl und Titel liegen darin).
//   Verwendung: Reel-/TikTok-/YouTube-Titelbild und Story im Highlight „Advent“.
// Hintergrund: erstes Szenenbild aus „G:/Video bauen Projekte/Folge NN – …/projekt.json“ (oder 3. Argument: eigenes Bild).
// Aufruf: node marketing/render-folgen-titel.js [von] [bis]      z. B. node marketing/render-folgen-titel.js 1 2
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');

// Titel aus den Projektordnern „Folge NN – …“ von Video-Bauen
const PROJ = 'G:/Video bauen Projekte';
const ordner = (n) => fs.readdirSync(PROJ).find((x) => x.startsWith(`Folge ${String(n).padStart(2, '0')} – `) && !/TikTok/.test(x));
const titel = (n) => (ordner(n) || '').replace(/^Folge \d+ – /, '');
// Titelbild je Folge (29.11. ausgesucht: erste Szene, deren Text zum Titel passt; 1/19/24 von Hand)
const TITELBILD = {"1": "eingefuegt-20261110163429.jpg", "2": "eingefuegt-20261111130644.jpg", "3": "eingefuegt-20261112161529.jpg", "4": "bild-05.jpg", "5": "bild-06.jpg", "6": "bild-05.jpg", "7": "bild-16.jpg", "8": "bild-14.jpg", "9": "bild-16.jpg", "10": "bild-04.jpg", "11": "bild-06.jpg", "12": "bild-04.jpg", "13": "bild-03.jpg", "14": "bild-03.jpg", "15": "bild-04.jpg", "16": "bild-03.jpg", "17": "bild-15.jpg", "18": "bild-03.jpg", "19": "bild-08.jpg", "20": "bild-03.jpg", "21": "bild-04.jpg", "22": "bild-03.jpg", "23": "bild-06.jpg", "24": "bild-11.jpg"};
// Sonst: erstes Szenenbild aus projekt.json (ohne eingebrannten Text – die Website-Poster haben schon Schrift)
const erstesBild = (n) => {
  const d = ordner(n); if (!d) return null;
  if (TITELBILD[n]) return path.join(PROJ, d, TITELBILD[n]);
  const pj = path.join(PROJ, d, 'projekt.json'); if (!fs.existsSync(pj)) return null;
  const sz = (JSON.parse(fs.readFileSync(pj, 'utf8')).szenen || []).find((x) => /\.(jpe?g|png|webp)$/i.test(x.medien || ''));
  return sz ? path.join(PROJ, d, sz.medien) : null;
};

const html = (n, t, bild) => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Fredoka,sans-serif;text-align:center;color:#fff;
  background:url(${bild}) center / cover no-repeat}
.oben{position:absolute;top:0;left:0;right:0;height:900px;background:linear-gradient(rgba(20,12,8,.7),rgba(20,12,8,.45) 65%,rgba(20,12,8,0))}
.tuer{position:absolute;top:290px;left:50%;transform:translateX(-50%);width:300px;height:300px;border-radius:50%;background:#c62828;
  border:12px solid #ffd76a;box-shadow:0 10px 30px rgba(0,0,0,.45);font-size:${n > 9 ? 170 : 190}px;line-height:300px;font-weight:600}
.klein{position:absolute;top:240px;left:0;right:0;font-size:40px;letter-spacing:2px;color:#ffd76a;text-shadow:0 2px 8px rgba(0,0,0,.7)}
h1{position:absolute;top:640px;left:50px;right:50px;margin:0;font-size:76px;line-height:1.08;font-weight:600;text-shadow:0 4px 14px rgba(0,0,0,.7)}
</style></head><body><div class="oben"></div><div class="klein">ONNIS ADVENTSKALENDER</div>
<div class="tuer">${n}</div><h1>${t}</h1></body></html>`;

(async () => {
  const von = +(process.argv[2] || 1), bis = +(process.argv[3] || von);
  const out = path.join(__dirname, 'social', 'advent');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (let n = von; n <= bis; n++) {
    const nn = String(n).padStart(2, '0');
    const f = process.argv[4] || erstesBild(n);
    if (!f || !fs.existsSync(f)) { console.log(`Folge ${nn}: kein Bild (${f})`); continue; }
    const typ = f.endsWith('.webp') ? 'webp' : f.endsWith('.png') ? 'png' : 'jpeg';
    await p.setContent(html(n, titel(n), `data:image/${typ};base64,` + fs.readFileSync(f).toString('base64')), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(out, `titel-${nn}.jpg`), type: 'jpeg', quality: 90 });
    console.log(`titel-${nn}.jpg – ${titel(n)}`);
  }
  await b.close();
})();
