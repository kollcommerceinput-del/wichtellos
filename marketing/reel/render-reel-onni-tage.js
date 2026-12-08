// Reel „Onnis Adventskalender“ (1080x1920, ~14 s, ohne Ton): 6 Bilder aus Folge 4+5 à ~2,3 s mit leichtem Zoom, Text oben, Abspann.
// node marketing/reel/render-reel-onni-tage.js  -> adventskalender/reel-tage/reel-onni-tage.mp4
// Keine Musik (Toni wählt in der App), Geräusche aus sounds-pixabay/ (Toni 05.11.). Bilder KI (Flow) – beim Posten „Mit KI erstellt“.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..', '..');
const FFMPEG = process.env.FFMPEG || 'C:/Users/toens/AppData/Roaming/Python/Python314/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';
const AK = path.join(__dirname, 'adventskalender');
const OUT = path.join(AK, 'reel-tage');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const FPS = 30, D = 2.3, END = 3.2;

const SZENEN = [
  ['folge-04/b04-schaum.jpg', 'Onni ist eingezogen …'],
  ['folge-04/b06-ringelsocke.jpg', '… wäscht seine Wäsche in der Teetasse'],
  ['folge-05/b04-kekse.jpg', '… findet Kekse, so groß wie Wagenräder'],
  ['folge-05/b07-schlitten.jpg', '… und zieht einen davon nach Hause'],
  ['folge-05/b08-schreiben.jpg', 'Jeden Abend eine Geschichte'],
  ['folge-05/b09-gutenacht.jpg', null],
];

const html = (inner) => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:Fredoka,sans-serif;text-align:center}
.top{position:absolute;left:60px;right:60px;top:170px;color:#fff;font-size:76px;line-height:1.15;text-shadow:0 4px 18px rgba(0,0,0,.85),0 0 4px #000}
.end{position:absolute;left:70px;right:70px;top:560px;background:rgba(255,248,240,.95);border-radius:44px;padding:50px 40px;color:#2b1b17}
.end h1{font-size:92px;line-height:1.05;margin:0}.end p{font-family:'Segoe UI',sans-serif;font-size:52px;color:#6d5d57;margin:20px 0 0}
.url{display:inline-block;background:#c62828;color:#fff;font-size:76px;padding:14px 52px;border-radius:999px;margin-top:30px}
.ki{position:absolute;right:30px;bottom:40px;color:rgba(255,255,255,.75);font-family:'Segoe UI',sans-serif;font-size:28px}
</style></head><body>${inner}</body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const tmp = path.join(OUT, 'tmp');
  fs.rmSync(tmp, { recursive: true, force: true });
  fs.mkdirSync(tmp);
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  const overlays = [];
  for (const [i, [, text]] of SZENEN.entries()) {
    const inner = text ? `<div class="top">${text}</div>`
      : `<div class="end"><h1>Onnis Adventskalender</h1><p>Ab 1. Dezember – jeden Abend eine Geschichte</p><div class="url">wichtellos.de</div></div>`;
    await pg.setContent(html(inner + '<div class="ki">Bilder: KI-generiert</div>'));
    const f = path.join(tmp, `o${i}.png`);
    await pg.screenshot({ path: f, omitBackground: true });
    overlays.push(f);
  }
  await br.close();

  const inputs = [], fc = [];
  SZENEN.forEach(([bild], i) => {
    const d = i === SZENEN.length - 1 ? END : D, n = Math.round(d * FPS);
    inputs.push('-loop', '1', '-t', String(d), '-i', path.join(AK, bild), '-loop', '1', '-t', String(d), '-i', overlays[i]);
    // Bild auf 1080x1920 zuschneiden, langsam von 1.0 auf 1.08 zoomen
    fc.push(`[${2 * i}:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,` +
      `zoompan=z='1+0.08*on/${n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${n}:s=1080x1920:fps=${FPS},setsar=1[b${i}]`);
    fc.push(`[b${i}][${2 * i + 1}:v]overlay=0:0:shortest=1,trim=duration=${d},setpts=PTS-STARTPTS[v${i}]`);
  });
  const total = D * (SZENEN.length - 1) + END;
  fc.push(`${SZENEN.map((_, i) => `[v${i}]`).join('')}concat=n=${SZENEN.length}:v=1:a=0,format=yuv420p[vout]`);
  // Geräusche aus sounds-pixabay/ (nicht im Git): [datei, szene, plus s, dauer s, dB, aus s]
  const TON = [
    ['blubbern1', 0, 0.1, 1.0, -6], ['blubbern2', 0, 0.9, 1.3, -6], ['plopp', 0, 1.7, 0.6, -4],
    ['tropfen-leine', 1, 0, 2.3, -6],
    ['tapsen2', 2, 0, 2.2, -2, 2], ['kamin', 2, 0, 4.6, -16],
    ['anstrengung', 3, 0.3, 0.7, -4], ['anstrengung', 3, 0.95, 0.7, -4], ['anstrengung', 3, 1.6, 0.7, -4],
    ['bleistift', 4, 0, 2.3, -6],
    ['keks', 5, 0.2, 1.2, -4], ['spannung', 5, 1.0, 2.2, -12],
  ];
  const SND = path.join(__dirname, 'sounds-pixabay');
  const amix = [];
  TON.forEach(([datei, sz, plus, dauer, db, aus], j) => {
    const k = 2 * SZENEN.length + j, start = sz * D + plus, fd = Math.min(0.3, dauer / 3);
    inputs.push('-stream_loop', '-1', '-ss', String(aus || 0), '-i', path.join(SND, datei + '.mp3'));
    fc.push(`[${k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:${dauer},asetpts=PTS-STARTPTS,volume=${db}dB,` +
      `afade=t=in:d=${fd},afade=t=out:st=${(dauer - fd).toFixed(2)}:d=${fd},adelay=${Math.round(start * 1000)}:all=1[t${j}]`);
    amix.push(`[t${j}]`);
  });
  fc.push(`${amix.join('')}amix=inputs=${amix.length}:normalize=0,apad,atrim=0:${total.toFixed(2)},loudnorm=I=-18:TP=-2:LRA=11[aout]`);
  const out = path.join(OUT, 'reel-onni-tage.mp4');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', ...inputs, '-filter_complex', fc.join(';'), '-map', '[vout]', '-map', '[aout]',
    '-t', total.toFixed(2), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-r', String(FPS), '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`fertig: ${out} (${total.toFixed(1)} s)`);
})();
