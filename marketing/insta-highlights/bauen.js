'use strict';
// Insta-Profilbild, Highlight-Cover und Story-Bilder mit gestricktem Onni.
// node bauen.js   (benutzt playwright-core und Schrift aus G:\video-bauen)
const fs = require('fs');
const path = require('path');
const { chromium } = require('G:/video-bauen/node_modules/playwright-core');

const HIER = __dirname;
const ONNI = 'G:/wichtellos/marketing/onni';
const schrift = 'data:font/woff2;base64,' + fs.readFileSync('G:/video-bauen/assets/fonts/fredoka-latin-600-normal.woff2').toString('base64');
const bild = (n) => 'data:image/png;base64,' + fs.readFileSync(path.join(ONNI, `sticker-${n}.png`)).toString('base64');

const GRUND = `@font-face{font-family:F;src:url(${schrift}) format('woff2');font-weight:600}
*{box-sizing:border-box}html,body{margin:0;overflow:hidden;font-family:F,'Segoe UI',sans-serif;color:#fff;text-align:center}
.bg{position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,#1c5a3c 0%,#123f2a 55%,#0a2a1b 100%)}
.ring{position:absolute;border-radius:50%;border:var(--r) solid #d9ad4f;background:radial-gradient(circle at 50% 40%,#22684a 0%,#174a33 70%);
 box-shadow:0 0 0 calc(var(--r)*.35) rgba(217,173,79,.25),0 20px 60px rgba(0,0,0,.35)}
.onni{position:absolute;object-fit:contain;filter:drop-shadow(0 12px 18px rgba(0,0,0,.35))}
.punkt{position:absolute;color:#e8c56d;opacity:.55}
h1{position:absolute;left:70px;right:70px;margin:0;font-weight:600;line-height:1.08;text-shadow:0 4px 18px rgba(0,0,0,.35)}
.unter{position:absolute;left:80px;right:80px;color:#f0cf7a;font-weight:600;line-height:1.2}
.ki{position:absolute;right:28px;font-size:24px;opacity:.55;font-family:'Segoe UI',sans-serif}`;

function ring(cx, cy, d, rand, pose, hoehe, dy = 0) {
  const h = hoehe || d * 0.86;
  return `<div class="ring" style="--r:${rand}px;left:${cx - d / 2}px;top:${cy - d / 2}px;width:${d}px;height:${d}px"></div>
  <img class="onni" data-mitte src="${bild(pose)}" style="left:${cx - h / 2}px;top:${cy - h / 2 + dy}px;width:${h}px;height:${h}px">`;
}
const sterne = (liste) => liste.map(([x, y, s]) => `<div class="punkt" style="left:${x}px;top:${y}px;font-size:${s}px">✦</div>`).join('');

const seiten = [];
// A) Profilbild
seiten.push({ datei: 'profil.jpg', b: 1080, h: 1080, html: `<div class="bg"></div>${ring(540, 540, 960, 22, 'winkt', 900, 10)}` });
// B) Highlight-Cover
const cover = [['geschenke', 'geschenk'], ['wichteln', 'jubel'], ['wichteltuer', 'psst'], ['zubehoer', 'lupe'], ['kalender', 'winkt'], ['ausmalen', 'herz']];
for (const [n, pose] of cover) seiten.push({ datei: `cover-${n}.jpg`, b: 1080, h: 1920, html: `<div class="bg"></div>${ring(540, 960, 880, 20, pose, 820, 8)}` });

// C) Storys: Text 300–720, Onni-Ring ~ 760–1110, Sticker-Platz 1150–1380 frei, ab 1440 frei
const stern = sterne([[80, 700, 34], [970, 660, 28], [150, 1040, 26], [900, 990, 36], [520, 1135, 0]]);
function story(datei, titel, unter, pose, gr = 104) {
  return { datei, b: 1080, h: 1920, html: `<div class="bg"></div>${stern}
  <h1 style="top:330px;font-size:${gr}px">${titel}</h1>
  ${unter ? `<div class="unter" style="top:${330 + (titel.split('<br>').length) * gr * 1.08 + 30}px;font-size:54px">${unter}</div>` : ''}
  ${ring(540, 900, 430, 12, pose, 410, 4)}
  <div class="ki" style="top:1400px">Mit KI erstellt</div>` };
}
// G1: echte Tassenmotive als Tassen + Onni daneben
const motiv = (n) => 'data:image/png;base64,' + fs.readFileSync(`G:/wichtellos/marketing/merch/onni-ohne-text/${n}-ohne-text.png`).toString('base64');
const tasse = (x, n, rand) => `<div style="position:absolute;left:${x}px;top:730px;width:260px;height:300px;background:linear-gradient(90deg,#e9e9e9,#fff 30%,#fff 70%,#e4e4e4);border-radius:14px 14px 34px 34px;border-top:14px solid ${rand};box-shadow:0 18px 40px rgba(0,0,0,.4)">
 <img src="${motiv(n)}" style="position:absolute;left:10px;top:12px;width:240px;height:262px;object-fit:contain"></div>
 <div style="position:absolute;left:${x + 248}px;top:765px;width:95px;height:150px;border:24px solid ${rand};border-left:none;border-radius:0 85px 85px 0"></div>`;
// T-Shirt als Form, Motiv auf der Brust
const shirt = (x, n) => `<svg style="position:absolute;left:${x}px;top:690px;filter:drop-shadow(0 18px 30px rgba(0,0,0,.4))" width="420" height="350" viewBox="0 0 420 350">
 <path d="M140 8 Q210 50 280 8 L340 28 L412 92 L362 150 L328 124 L328 342 L92 342 L92 124 L58 150 L8 92 L80 28 Z" fill="#fbfbf8" stroke="#ddd" stroke-width="2"/>
 <path d="M140 8 Q210 50 280 8" fill="none" stroke="#e2e2dc" stroke-width="10"/></svg>
 <img src="${motiv(n)}" style="position:absolute;left:${x + 120}px;top:768px;width:180px;height:200px;object-fit:contain">`;
seiten.push({ datei: 'story-g1.jpg', b: 1080, h: 1920, html: `<div class="bg"></div>${stern}
  <h1 style="top:330px;font-size:104px">Onnis<br>Tassen &amp; mehr</h1>
  <div class="unter" style="top:575px;font-size:54px">Gibt es nur bei uns</div>
  ${tasse(40, 'der-wichtel-wars', '#c62828')}${shirt(400, 'geheimer-wichtel')}
  <img class="onni" src="${bild('daumen')}" style="left:830px;top:800px;width:230px;height:250px">
  <div style="position:absolute;left:40px;right:40px;top:1036px;height:6px;border-radius:3px;background:#d9ad4f;opacity:.7"></div>
  <div class="ki" style="top:1400px">Mit KI erstellt</div>` });
seiten.push(story('story-g2.jpg', 'Wichtelgeschenke<br>bis 10 Euro', '59 Ideen für Kollegen', 'geschenk', 96));
seiten.push(story('story-g3.jpg', 'Spiele für<br>gemütliche Abende', 'Unsere Top 10', 'herz', 96));
seiten.push(story('story-g4.jpg', 'Lustige<br>Wichtelgeschenke', '30 Ideen zum Lachen', 'jubel', 96));
seiten.push(story('story-w1.jpg', 'Wichteln in<br>1 Minute auslosen', 'Kostenlos und ohne Anmeldung', 'winkt', 96));
seiten.push(story('story-w2.jpg', 'Wichtel-Lose<br>zum Ausdrucken', 'Für die Weihnachtsfeier', 'daumen', 96));
seiten.push(story('story-t2.jpg', 'Alles für<br>Onnis Streiche', '', 'lupe'));
// T1: drei Streiche, kein Link → Liste darf in die Mitte
const ideen = [['👣', 'Winzige Fußspuren aus Puderzucker vor der Tür'], ['🧦', 'Eine Sockengirlande quer durchs Wohnzimmer'], ['⛄', 'Die Klopapierrolle ist über Nacht ein Schneemann']];
seiten.push({ datei: 'story-t1.jpg', b: 1080, h: 1920, html: `<div class="bg"></div>
  <h1 style="top:300px;font-size:92px">3 Streiche für<br>die Wichteltür</h1>
  ${ring(540, 690, 270, 10, 'psst', 258, 3)}
  <div style="position:absolute;left:80px;right:80px;top:850px;display:flex;flex-direction:column;gap:24px;text-align:left">
  ${ideen.map(([e, t], i) => `<div style="display:flex;gap:28px;align-items:center;background:rgba(255,255,255,.08);border:2px solid rgba(217,173,79,.55);border-radius:28px;padding:20px 30px">
   <div style="flex:none;width:78px;height:78px;border-radius:50%;background:#d9ad4f;color:#123f2a;font-size:50px;line-height:80px;text-align:center">${i + 1}</div><div style="font-size:46px;line-height:1.18">${t}</div></div>`).join('')}
  </div>
  <div class="ki" style="top:1398px">Mit KI erstellt</div>` });

// Bestellfrist 20.12. (Marketing 07.12.)
const kalender = (x, y) => `<div style="position:absolute;left:${x}px;top:${y}px;width:300px;height:330px;border-radius:26px;background:#fbf7ee;box-shadow:0 18px 40px rgba(0,0,0,.45);overflow:hidden;color:#7a1f1f">
 <div style="height:92px;background:#c62828;color:#fff;font-size:50px;line-height:92px">Dezember</div>
 <div style="font-size:190px;line-height:220px">20</div>
 <div style="position:absolute;left:58px;top:-12px;width:22px;height:46px;border-radius:11px;background:#d9ad4f"></div><div style="position:absolute;right:58px;top:-12px;width:22px;height:46px;border-radius:11px;background:#d9ad4f"></div></div>`;
// Link-Sticker landet fest in der Bildmitte (y 880–1040) → Motiv oben bis max. 870, Mitte frei
const sternF = sterne([[70, 640, 30], [980, 610, 26], [120, 1120, 34], [930, 1160, 28], [500, 1260, 22], [260, 1330, 26], [820, 1320, 30]]);
const frist = (datei, h1, unter, motiv) => ({ datei, b: 1080, h: 1920, html: `<div class="bg"></div>${sternF}${h1}
  <div class="unter" style="top:${unter[0]}px;font-size:54px">${unter[1]}</div>${motiv}
  <div class="ki" style="top:1400px">Mit KI erstellt</div>` });
seiten.push(frist('frist-1.jpg', `<h1 style="top:300px;font-size:96px">Noch rechtzeitig<br>zu Weihnachten</h1>`, [520, 'Bestellbar bis 20. Dezember'],
  ring(540, 735, 260, 10, 'geschenk', 248, 3)));
seiten.push(frist('frist-2.jpg', `<h1 style="top:300px;font-size:110px">Nur noch 2 Tage</h1>`, [440, 'Bis 20.12. bestellen,<br>kommt zu Weihnachten'],
  `<div style="position:absolute;inset:0;transform-origin:110px 600px;transform:scale(.8)">${kalender(170, 600)}</div>${ring(700, 730, 270, 10, 'lupe', 256, 3)}`));
seiten.push(frist('frist-3.jpg', `<h1 style="top:300px;font-size:110px">Heute letzter Tag</h1>`, [440, 'Jetzt bestellen,<br>kommt zu Weihnachten'],
  `<div style="position:absolute;inset:0;transform-origin:540px 690px;transform:translateY(-105px) scale(.8)">${tasse(40, 'der-wichtel-wars', '#c62828')}${shirt(400, 'geheimer-wichtel')}
  <img class="onni" src="${bild('winkt')}" style="left:820px;top:790px;width:240px;height:260px">
  <div style="position:absolute;left:40px;right:40px;top:1036px;height:6px;border-radius:3px;background:#d9ad4f;opacity:.7"></div></div>`));
const nur = process.argv[2];
if (nur) seiten.splice(0, seiten.length, ...seiten.filter((x) => x.datei.startsWith(nur)));

(async () => {
  const exe = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find((p) => fs.existsSync(p));
  const br = await chromium.launch({ executablePath: exe, headless: true });
  for (const s of seiten) {
    const pg = await br.newPage({ viewport: { width: s.b, height: s.h } });
    await pg.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${GRUND}html,body{width:${s.b}px;height:${s.h}px}</style></head><body>${s.html}</body></html>`);
    await pg.evaluate(() => document.fonts.ready);
    // Onni nach sichtbarer Figur zentrieren (Sticker sind teils schief im Bildrahmen)
    await pg.evaluate(async () => {
      for (const im of document.querySelectorAll('img.onni[data-mitte]')) {
        await im.decode();
        const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
        const x = c.getContext('2d'); x.drawImage(im, 0, 0);
        const d = x.getImageData(0, 0, c.width, c.height).data;
        let l = c.width, r = 0, o = c.height, u = 0;
        for (let yy = 0; yy < c.height; yy++) for (let xx = 0; xx < c.width; xx++) if (d[(yy * c.width + xx) * 4 + 3] > 40) { if (xx < l) l = xx; if (xx > r) r = xx; if (yy < o) o = yy; if (yy > u) u = yy; }
        const k = im.clientWidth / c.width;
        im.style.transform = `translate(${((c.width / 2) - (l + r) / 2) * k}px,${((c.height / 2) - (o + u) / 2) * k}px)`;
      }
    });
    await pg.screenshot({ path: path.join(HIER, s.datei), type: 'jpeg', quality: 93 });
    await pg.close();
    console.log('✔', s.datei);
  }
  await br.close();
})().catch((e) => { console.error('✖', e.message); process.exit(1); });
