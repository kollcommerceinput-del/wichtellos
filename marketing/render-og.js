// Erzeugt Vorschaubilder (1200x630) je Ratgeberseite nach og/<slug>.png – build.py nimmt sie automatisch als og:image
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const OUT = path.join(ROOT, 'og');
const svg = (f) => fs.readFileSync(path.join(ROOT, 'grafik', f), 'utf8');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');

// [Slug = Pfad ohne Schrägstriche, Pose, Titel, Untertitel]
const PAGES = [
  ['wichtelgeschenke-unter-5-euro', 'wichtel-geschenk.svg', 'Wichtelgeschenke unter 5 €', '23 kleine Ideen mit großer Wirkung'],
  ['wichtelgeschenke-unter-10-euro', 'wichtel-geschenk.svg', 'Wichtelgeschenke unter 10 €', '59 Ideen – auch für Kollegen'],
  ['wichtelgeschenke-unter-15-euro', 'wichtel-geschenk.svg', 'Wichtelgeschenke unter 15 €', '58 Ideen mit etwas mehr Spielraum'],
  ['wichtelgeschenke-unter-20-euro', 'wichtel-geschenk.svg', 'Wichtelgeschenke unter 20 €', '40 Ideen für Familie & Freunde'],
  ['wichtelgeschenke-unter-30-euro', 'wichtel-geschenk.svg', 'Wichtelgeschenke unter 30 €', '33 Ideen mit Wow-Effekt'],
  ['wichtelgeschenke-mit-buchstaben', 'wichtel-geschenk.svg', 'Wichtelgeschenke von A bis Z', 'Buchstaben-Wichteln: 130 Ideen, auch für Q, X & Y'],
  ['geschenkfinder', 'wichtel-lupe.svg', 'Geschenkfinder fürs Wichteln', 'Über 100 Ideen nach Alter, Budget & Interessen'],
  ['wichtelgeschenke-fuer-kinder', 'wichtel-winkt.svg', 'Wichtelgeschenke für Kinder', 'Ideen von 3 bis 12 Jahren und für Teens'],
  ['wichtelgeschenke-selber-machen', 'wichtel-geschenk.svg', 'Wichtelgeschenke selber machen', 'Einfache DIY-Ideen mit Anleitung'],
  ['wichteln-wuerfeln-regeln', 'wichtel-wuerfel.svg', 'Wichteln mit Würfeln', 'Regeln, Ablauf & Varianten'],
  ['schrottwichteln', 'wichtel-wuerfel.svg', 'Schrottwichteln', 'Regeln & 24 lustige Ideen'],
  ['wichteln-einladung-vorlage', 'wichtel-geschenk.svg', 'Einladung zum Aushängen', 'Wir wichteln! Vorlage mit Teilnehmerliste'],
  ['wichteln-im-buero', 'wichtel-winkt.svg', 'Wichteln im Büro', 'Regeln, Budget & Ablauf fürs Team'],
  ['wichteln-per-whatsapp', 'wichtel-winkt.svg', 'Wichteln per WhatsApp', 'Namen online ziehen, Links privat verschicken'],
  ['wichteln-schule-kita', 'wichtel-geschenk.svg', 'Wichteln in Schule & Kita', 'Ablauf, Elternbrief & Lose ohne Handy'],
  ['wichtel-generator-vergleich', 'wichtel-lupe.svg', 'Wichtel-Generatoren im Vergleich', 'Wichtel-o-mat, Wichtelator & WichtelLos'],
  ['weihnachtsfeier-ideen', 'wichtel-winkt.svg', 'Weihnachtsfeier-Ideen', '26 Ideen fürs Team – vom Teamevent bis online'],
  ['wichtelgedichte', 'wichtel-geschenk.svg', 'Wichtelgedichte', 'Kurze Reime für die Geschenk-Karte'],
  ['woher-kommt-wichteln', 'wichtel-lupe.svg', 'Woher kommt Wichteln?', 'Wichtel, Julklapp & Secret Santa'],
  ['wie-funktioniert-wichteln', 'onni/sticker-winkt.png', 'Wie funktioniert Wichteln?', 'Regeln & Anleitung in 6 Schritten'],
  ['was-ist-ein-wichtel', 'onni/sticker-lupe.png', 'Was ist ein Wichtel?', 'Aussehen, Herkunft & Bedeutung'],
  ['wichteln-varianten', 'onni/sticker-jubel.png', 'Wichteln-Varianten', '12 Spielarten für mehr Spaß'],
  ['geburtstagswichteln', 'onni/sticker-geschenk.png', 'Geburtstagswichteln', 'Geburtstage im Team fair verteilen'],
  ['wichteln-zu-dritt', 'onni/sticker-geschenk.png', 'Wichteln zu dritt', 'Oder zu zweit – so bleibt es spannend'],
  ['wichteln-per-post', 'onni/sticker-psst.png', 'Wichteln per Post', 'Fern-Wichteln ohne Treffen – so geht’s'],
  ['wichteltuer', 'wichtel-geschenk.svg', 'Wichteltür', 'Ideen, 24 Streiche & Zubehör für den Advent'],
  ['wichtel-ausmalbilder', 'onni/sticker-winkt.png', 'Wichtel-Ausmalbilder', '6 Motive mit Onni – kostenlos als PDF'],
  ['wichtel-ausmalbuch', 'onni/sticker-winkt.png', 'Wichtel-Ausmalbuch', '24 Türchen zum Ausmalen – kostenlos als PDF'],
  ['wichtelgruss', 'onni/sticker-psst.png', 'Wichtelgruß verschicken', 'Digitale Karte mit Onni – per WhatsApp'],
  ['wunschzettel', 'onni/sticker-lupe.png', 'Wunschzettel fürs Wichteln', 'Bis zu 5 Wünsche – als Link per WhatsApp'],
  ['adventskalender-ideen', 'onni/sticker-geschenk.png', 'Adventskalender-Ideen', '28 Kalender für Kollegen, Erwachsene & Kinder'],
  ['adventskalender-befuellen', 'onni/sticker-lupe.png', 'Adventskalender befüllen', 'Füllideen, Gutscheine & Bastelanleitungen'],
  ['geschenke-fuer-maenner', 'onni/sticker-daumen.png', 'Geschenke für Männer', 'Ideen, die wirklich ankommen'],
  ['geschenke-fuer-frauen', 'onni/sticker-herz.png', 'Geschenke für Frauen', 'Ideen, die wirklich ankommen'],
  ['onni-adventskalender', 'onni/sticker-winkt.png', 'Onnis Adventskalender', '24 Wichtel-Geschichten – ab 1. Dezember'],
  ['nikolaus-geschenke', 'onni/sticker-geschenk.png', 'Nikolaus-Geschenke', '21 Ideen für den Stiefel'],
  ['wichtel-zubehoer', 'onni/sticker-geschenk.png', 'Wichtel-Zubehör', 'Tür, Möbel, Licht & Wichtel-Post – 38 Ideen'],
  ['geschenke-generator', 'onni/sticker-geschenk.png', 'Geschenke-Generator', '3 Fragen, 3 Ideen zum Freirubbeln – für jeden Anlass'],
  ['was-schenke-ich', 'onni/sticker-geschenk.png', 'Was schenke ich wem?', 'Person, Anlass, Budget: 149 Ideen fürs ganze Jahr'],
  ['geschenk-zum-60-geburtstag', 'onni/sticker-herz.png', 'Geschenk zum 60. Geburtstag', '21 Ideen für Frau und Mann'],
  ['geschenk-zum-50-geburtstag', 'onni/sticker-jubel.png', 'Geschenk zum 50. Geburtstag', '21 Ideen, die wirklich passen'],
  ['geschenk-fuer-oma-zum-geburtstag', 'onni/sticker-winkt.png', 'Geschenk für Oma', '18 Ideen zum Geburtstag, von den Enkeln'],
  ['rubbellos', 'onni/sticker-psst.png', 'Geschenk als Rubbellos', 'Überraschung per WhatsApp zum Freirubbeln'],
  ['black-friday-wichtelgeschenke', 'onni/sticker-geschenk.png', 'Black Friday 2026', 'Wichtelgeschenke im Angebot – 36 Ideen'],
  ['wichtel-tassen', 'merch/tassen/tasse-14.png', 'Wichtel-Tassen', 'Lustige Sprüche für die Bescherung'],
  ['wichteltuer-selber-bauen', 'onni/sticker-daumen.png', 'Wichteltür selber bauen', 'Werkzeug, Material & Anleitung – 28 Ideen'],
  ['plaetzchen-backen-mit-kindern', 'onni/sticker-herz.png', 'Plätzchen backen mit Kindern', 'Einfaches Rezept, Wichtel-Kekse & Zubehör'],
  ['onnis-favoriten', 'onni/sticker-daumen.png', 'Onnis Favoriten', 'Schöne Fundstücke für Zuhause'],
  ['kuscheldecke-verschenken', 'onni/sticker-schlaeft.png', 'Kuscheldecke verschenken', 'Die gemütlichsten Decken – 13 Ideen'],
  ['lustige-wichtelgeschenke', 'onni/sticker-jubel.png', 'Lustige Wichtelgeschenke', '30 Ideen zum Lachen – auch fürs Büro'],
  ['last-minute-wichtelgeschenke', 'onni/sticker-geschenk.png', 'Last-Minute-Wichtelgeschenke', '27 Ideen für heute & morgen'],
  ['wichtelgeschenke-fuer-kollegen', 'onni/sticker-daumen.png', 'Wichtelgeschenke für Kollegen', '28 Ideen fürs Büro – nützlich & lustig'],
  ['geschenke-fuer-oma-und-opa', 'onni/sticker-herz.png', 'Geschenke für Oma & Opa', '28 Ideen – gemütlich & mit Familienfotos'],
  ['wichtelgeschenke-fuer-teenager', 'onni/sticker-jubel.png', 'Wichtelgeschenke für Teenager', '26 Ideen für 13- bis 17-Jährige'],
  ['gesellschaftsspiele-verschenken', 'onni/sticker-jubel.png', 'Gesellschaftsspiele verschenken', 'Top 10 für den Spieleabend + Ideen nach Alter'],
  ['geschenke-fuer-erzieherin', 'onni/sticker-herz.png', 'Geschenke für Erzieherinnen', '19 Ideen für Weihnachten & Abschied'],
  ['julklapp', 'onni/sticker-psst.png', 'Julklapp', 'Brauch, Regeln & Ablauf – online auslosen'],
  ['wichtel-abschied', 'onni/sticker-winkt.png', 'Wichtel-Abschied', 'Abschiedsbrief, Ideen & Tipps für Eltern'],
];

const html = ([, pose, title, sub]) => `<!doctype html><html lang="de"><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
*{box-sizing:border-box}
body{margin:0;width:1200px;height:630px;background:#fff8f0;color:#2b1b17;font-family:'Segoe UI',system-ui,sans-serif;position:relative;overflow:hidden}
.stripe{position:absolute;top:0;left:0;right:0;height:22px;background:repeating-linear-gradient(90deg,#c62828 0 120px,#f2b705 120px 160px,#1f6f4a 160px 280px,#f2b705 280px 320px)}
.lights{position:absolute;top:22px;left:0;right:0;display:flex}.lights svg{width:50%;height:auto;display:block}
.pose{position:absolute;left:70px;top:150px;width:300px;height:340px;display:flex;align-items:center;justify-content:center}
.pose svg{height:340px;width:auto}
.txt{position:absolute;left:420px;right:70px;top:150px;height:340px;display:flex;flex-direction:column;justify-content:center}
h1{font-family:Fredoka,sans-serif;font-weight:600;font-size:76px;line-height:1.05;margin:0}
.line{width:130px;height:8px;border-radius:4px;background:#f2b705;margin:26px 0}
p{font-size:38px;line-height:1.25;margin:0;color:#6d5d57}
.foot{position:absolute;bottom:0;left:0;right:0;height:86px;background:#c62828;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 70px}
.url{font-family:Fredoka,sans-serif;font-size:44px}
.tag{font-size:26px;opacity:.92}
</style></head><body>
<div class="stripe"></div><div class="lights">${svg('lichterkette.svg')}${svg('lichterkette.svg')}</div>
<div class="pose">${pose.endsWith('.png') ? `<img style="height:340px;width:auto" src="data:image/png;base64,${fs.readFileSync(path.join(__dirname, pose)).toString('base64')}">` : svg(pose)}</div>
<div class="txt"><h1>${title}</h1><div class="line"></div><p>${sub}</p></div>
<div class="foot"><span class="url">wichtellos.de</span><span class="tag">Wichteln online auslosen · kostenlos</span></div>
</body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  const nur = process.argv.slice(2);
  for (const pg of PAGES.filter((x) => !nur.length || nur.includes(x[0]))) {
    await p.setContent(html(pg));
    await p.evaluate(() => document.fonts.ready);
    const fits = await p.evaluate(() => { const t = document.querySelector('.txt'); return t.scrollHeight <= t.clientHeight + 1; });
    if (!fits) console.warn('Text zu lang:', pg[0]);
    await p.screenshot({ path: path.join(OUT, `${pg[0]}.png`) });
  }
  await b.close();
  console.log(PAGES.length + ' Vorschaubilder in og/');
})();
