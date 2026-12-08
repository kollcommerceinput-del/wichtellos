// „Ab 1. Dezember geht's los“ aus Tonis neuen Onni-Kulissen (Toni 10.11.): Wald → Wichtelhaus → Ulla → Stadt → Haus → Wohnzimmer → Wichteltür,
// Schluss: folgen, wichtellos.de, Like, kommentieren. Zwei Fassungen: langsam (~30 s) und schnell (~13 s).
// node marketing/reel/render-video-ab-dezember-kulissen.js langsam|schnell  -> onni-neu/teaser/<fassung>/bild.mp4 (stumm)
// Stimme danach: node marketing/reel/stimme-reel.js onni-neu/teaser/<fassung>/stimme.json
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const R = path.join(__dirname, '..', '..');
const K = path.join(__dirname, 'onni-neu', 'kulissen');
const FFMPEG = process.env.FFMPEG || 'C:/Users/toens/AppData/Roaming/Python/Python314/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';
const b64 = (f, t) => `data:${t};base64,` + fs.readFileSync(f).toString('base64');
const font = b64(path.join(R, 'assets/fonts/fredoka-latin-600-normal.woff2'), 'font/woff2');
// Bild per Teil des Dateinamens finden (Umlaute in den Namen aus dem ZIP)
const alle = ['innen', 'draussen'].flatMap((d) => fs.readdirSync(path.join(K, d)).map((f) => path.join(K, d, f)));
const B = (s) => { const f = alle.find((x) => x.includes(s)); if (!f) throw new Error('Bild fehlt: ' + s); return f; };

const WALD = B('Waldrand'), LICHTER = B('Eingangst'), WHAUS = B('Wichtel_Haus_von'), HUETTE = B('tte_innen'), ULLA = B('Ulla'),
  TAL = B('28af26d4'), STADT = B('ee802834'), HAUS1 = B('8bfd417e'), HAUS = B('37051446'), HAUSTUER = B('98fa5b4f'), FENSTER = B('Fensterbank'),
  FLUR = B('Flur'), WOHNZ = B('Wohnzimmer'), KUECHE = B('che_61d8'), WASCH = B('schekammer'), TUER = B('Weihnachtsbaum_f8d3'),
  TUERNAH = B('Tag_9c80'), ZIMMER = B('Wichtel_Wohnung'), BRIEF = B('mit_Brief'), NACHT = B('nachts_geschlossen');
const SPIEGEL = path.join(K, 'szenen', 'flur-spiegel-onni.jpg'); // Onni vor dem Flur-Spiegel (freigestellt eingesetzt)

const FASSUNG = process.argv[2] || 'langsam';
const T1 = 'Tief im verschneiten Wichtelwald …', T2 = '… wohnt ein kleiner Wichtel 🌲', T3 = 'Bald geht er auf große Reise …',
  T4 = '… zu euch nach Hause! 🏠', T5 = 'Ab 1. Dezember geht’s los! 🎄', T6 = 'Jeden Tag eine neue Wichtel-Geschichte ✨';
// Bilder mit Text, dann die Schlusskarte
const LANG = [[WALD, T1], [LICHTER, T1], [WHAUS, T2], [HUETTE, T2], [ULLA, T3], [TAL, T3], [STADT, T4], [HAUS1, T4], [HAUS, T4],
  [HAUSTUER, T4], [FENSTER, T5], [FLUR, T5], [SPIEGEL, T5], [WOHNZ, T5], [KUECHE, T5], [WASCH, T6], [TUER, T6], [ZIMMER, T6], [BRIEF, T6], [NACHT, T6]];
const SCHNELL = [[WALD, T5], [WHAUS, T5], [HUETTE, T5], [ULLA, T5], [STADT, T5], [HAUS, T5], [HAUSTUER, T5], [FLUR, T5], [SPIEGEL, T5],
  [WOHNZ, T6], [KUECHE, T6], [WASCH, T6], [TUER, T6], [ZIMMER, T6], [BRIEF, T6], [NACHT, T6]];
// [Bild, Text, Dauer s]
const SZENEN = FASSUNG === 'schnell' ? [...SCHNELL.map(([b, t]) => [b, t, 0.6]), [TUERNAH, null, 5.4]]
  : [...LANG.map(([b, t]) => [b, t, 1.5]), [TUERNAH, null, 8.0]];

const CSS = `@font-face{font-family:F;src:url(${font})}
body{margin:0;width:1080px;height:1920px;overflow:hidden;position:relative;font-family:F,'Segoe UI Emoji',sans-serif}
.voll{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.t{position:absolute;left:50px;right:50px;top:200px;text-align:center}
.t span{display:inline-block;background:rgba(255,255,255,.95);color:#c62828;font-size:76px;line-height:1.12;padding:20px 40px;border-radius:36px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.karte{position:absolute;left:80px;right:80px;top:330px;background:rgba(255,248,240,.96);border-radius:44px;padding:44px 40px;text-align:center;color:#2b1b17;font-size:62px;line-height:1.2;box-shadow:0 20px 50px rgba(0,0,0,.35)}
.karte .gross{font-size:84px;color:#c62828}
.karte b{display:block;color:#fff;background:#c62828;border-radius:999px;font-size:92px;padding:10px 0;margin:26px 0}
.karte .klein{font-size:52px;margin-top:10px}
.ki{position:absolute;right:28px;bottom:36px;color:rgba(255,255,255,.85);font:26px 'Segoe UI';text-shadow:0 0 4px #000}`;

(async () => {
  const D = path.join(__dirname, 'onni-neu', 'teaser', FASSUNG), tmp = path.join(D, 'tmp');
  fs.mkdirSync(tmp, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const teile = [];
  for (const [i, [bild, txt, d]] of SZENEN.entries()) {
    const inner = `<img class="voll" src="${b64(bild, 'image/jpeg')}">` + (txt ? `<div class="t"><span>${txt}</span></div>`
      : `<div class="karte"><div class="gross">Ab 1. Dezember 🎄</div><div>Folgt uns & schaut vorbei auf</div><b>wichtellos.de</b><div class="klein">Wir freuen uns über jedes ❤️<br>– schreibt uns gern! 💬</div></div>`);
    await p.setContent(`<html><head><style>${CSS}</style></head><body>${inner}<div class="ki">Bilder: KI-generiert</div></body></html>`);
    await p.waitForTimeout(250);
    const png = path.join(tmp, `s${i}.png`);
    await p.screenshot({ path: png });
    const n = Math.round(d * 30), mp4 = path.join(tmp, `s${i}.mp4`);
    const z = FASSUNG === 'schnell' ? 0.08 : 0.06;
    execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-loop', '1', '-i', png, '-vf',
      `scale=2160:3840,zoompan=z='1+${z}*on/${n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${n}:s=1080x1920:fps=30,format=yuv420p`,
      '-frames:v', String(n), '-c:v', 'libx264', '-crf', '19', mp4]);
    teile.push(mp4);
  }
  await b.close();
  fs.writeFileSync(path.join(tmp, 'liste.txt'), teile.map((f) => `file '${f.replace(/\\/g, '/')}'`).join('\n'));
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'liste.txt'), '-c', 'copy', path.join(D, 'bild.mp4')]);
  fs.rmSync(tmp, { recursive: true, force: true });
  let t = 0; console.log(SZENEN.map(([, x, d]) => { const s = `${t.toFixed(1)}s ${x || 'KARTE'}`; t += d; return s; }).join('\n'));
  console.log(path.join(D, 'bild.mp4'), t.toFixed(1) + ' s');
})();
