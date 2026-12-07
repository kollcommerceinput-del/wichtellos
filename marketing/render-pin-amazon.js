// Pinterest-Pins (1000x1500) für Amazon-Geschenklisten (07.12.): Szenenbild aus den Onni-Videos als ganzer Hintergrund,
// Überschrift oben im dunklen Bereich (nie mittig auf Onni), keine Produktfotos/Preise. Texte ohne Gedankenstriche (Toni 07.12.).
// Aufruf: node marketing/render-pin-amazon.js "Titel" "Unterzeile" [szenenbild.jpg] [datei-name] [bild-versatz-y 0..1]
//   → marketing/pins-amazon/<datei-name>.png
// Standard-Bild: Folge 13 bild-09 (Onni mit Laterne neben Teddy und Geschenken unterm Baum).
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');

const [titel = 'Wichtelgeschenke unter 10 Euro', unterzeile = 'Kleine Ideen, große Freude', bildArg, nameArg, versatzArg] = process.argv.slice(2);
const bild = bildArg || 'G:/Video bauen Projekte/Folge 13 – Onni und das Lichterfest/bild-09.jpg';
const versatz = versatzArg != null ? Number(versatzArg) : 0.7; // senkrechte Bildlage (object-position), 1 = unten
const name = nameArg || titel.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss')
  .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

const mime = /\.png$/i.test(bild) ? 'image/png' : 'image/jpeg';
const bildData = `data:${mime};base64,` + fs.readFileSync(bild).toString('base64');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

const html = `<!doctype html><html lang="de"><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
*{box-sizing:border-box}
body{margin:0;width:1000px;height:1500px;overflow:hidden;position:relative;text-align:center;color:#fff;font-family:Fredoka,sans-serif;background:#120c09}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% ${versatz * 100}%}
.oben{position:absolute;top:0;left:0;right:0;height:640px;background:linear-gradient(rgba(14,9,6,.88),rgba(14,9,6,.6) 60%,rgba(14,9,6,0))}
.unten{position:absolute;bottom:0;left:0;right:0;height:260px;background:linear-gradient(rgba(14,9,6,0),rgba(14,9,6,.85))}
.kopf{position:absolute;top:80px;left:50px;right:50px}
h1{font-weight:600;font-size:100px;line-height:1.02;margin:0;text-shadow:0 4px 16px rgba(0,0,0,.6)}
.line{width:170px;height:9px;border-radius:5px;background:#f2b705;margin:30px auto 24px}
p{font-size:48px;line-height:1.25;margin:0;color:#ffe7b0;text-shadow:0 3px 10px rgba(0,0,0,.7)}
.fuss{position:absolute;bottom:46px;left:0;right:0;font-size:52px;text-shadow:0 3px 10px rgba(0,0,0,.7)}
</style></head><body>
<img class="bg" src="${bildData}"><div class="oben"></div><div class="unten"></div>
<div class="kopf"><h1>${esc(titel)}</h1><div class="line"></div><p>${esc(unterzeile)}</p></div>
<div class="fuss">wichtellos.de</div>
</body></html>`;

(async () => {
  const out = path.join(__dirname, 'pins-amazon');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1000, height: 1500 } });
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  const f = path.join(out, name + '.png');
  await p.screenshot({ path: f });
  await b.close();
  console.log(f);
})();
