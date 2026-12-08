// Reel „Onni kommt ins Haus“ (Toni 08.11.): Tonis Veo-Clip (Onni läuft durch den Schnee zur Haustür) + schnelle Standbilder
// aus den Folgen (Wasserhahn, Stiefel, Teddy, Brief vor der Wichteltür) + Schlusskarte „Folgen“. 1080x1920, schnell geschnitten (TikTok).
// Ton: nur der Originalton des Veo-Clips (blendet aus), keine Musik/Stimme/Geräusche (Toni entscheidet). Nie selbst veröffentlichen.
// node marketing/reel/render-reel-schnee.js [clip.mp4] -> adventskalender/folgen/reel-schnee.mp4
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..', '..');
const FFMPEG = process.env.FFMPEG || 'C:/Users/toens/AppData/Roaming/Python/Python314/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';
const AK = path.join(__dirname, 'adventskalender');
const OUT = path.join(AK, 'folgen');
const CLIP = process.argv[2] || 'F:/Download/Plüschfigur_läuft_durch_Schnee_90d2cc84_1080p.mp4';
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const FPS = 30;
const CLIP_TEMPO = 1.25;             // Clip etwas schneller (7,85 s -> ~6,3 s)
const CLIP_TEXT = [                  // Texte über dem Clip: [von s, bis s (im beschleunigten Clip), HTML]
  [0, 3.2, '<div class="top"><div class="big">Wer schleicht da<br>nachts zu<br>eurem Haus? 👀</div></div>'],
  [3.2, 9, '<div class="top">… und dann<br>ist er drin 😳</div>'],
];
// Standbilder: [Bild, Dauer s, HTML]
const BILDER = [
  ['folge-04/b03-wasserhahn.jpg', 1.3, '<div class="tag">Küche ✔</div>'],
  ['folge-06/b12-stiefel.jpg', 1.3, '<div class="tag">Schuhe ✔</div>'],
  ['folge-02/b04-teddy.jpg', 1.3, '<div class="tag">Teddy ✔</div>'],
  ['folge-07/b12-brief-tuer.jpg', 2.4, '<div class="top"><div class="big">Am Morgen lag<br>DAS vor der Tür ✉️</div></div>'],
  ['folge-07/b12-brief-tuer.jpg', 3.0, '<div class="end"><h1>Was steht drin?</h1><p>Ab 1. Dezember jeden Tag<br>eine neue Wichtel-Geschichte</p><div class="knopf">+ Folgen</div><div class="handle">@wichtellos</div></div>'],
];

const html = (inner) => `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:Fredoka,'Segoe UI Emoji',sans-serif;text-align:center}
.top{position:absolute;left:50px;right:50px;top:190px;color:#fff;font-size:92px;line-height:1.12;text-shadow:0 4px 18px rgba(0,0,0,.9),0 0 4px #000}
.top .big{font-size:112px;color:#f2b705;line-height:1.08}
.tag{position:absolute;left:0;right:0;top:260px;margin:auto;width:max-content;background:#c62828;color:#fff;font-size:104px;padding:22px 60px;border-radius:40px;box-shadow:0 10px 30px rgba(0,0,0,.45)}
.end{position:absolute;left:70px;right:70px;top:430px;background:rgba(255,248,240,.96);border-radius:44px;padding:56px 40px;color:#2b1b17}
.end h1{font-size:116px;line-height:1.05;margin:0;color:#c62828}.end p{font-size:62px;line-height:1.2;margin:24px 0 0}
.knopf{display:inline-block;background:#c62828;color:#fff;font-size:88px;padding:18px 70px;border-radius:999px;margin-top:40px}
.handle{font-size:68px;color:#6d5d57;margin-top:24px}
.ki{position:absolute;right:30px;bottom:40px;color:rgba(255,255,255,.75);font-family:'Segoe UI',sans-serif;font-size:28px}
</style></head><body>${inner}</body></html>`;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const tmp = path.join(OUT, 'tmp-schnee');
  fs.rmSync(tmp, { recursive: true, force: true });
  fs.mkdirSync(tmp);
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  const shot = async (inner, f) => { await pg.setContent(html(inner + '<div class="ki">Bilder: KI-generiert</div>')); await pg.evaluate(() => document.fonts.ready); await pg.screenshot({ path: f, omitBackground: true }); };
  for (const [k, [, , inner]] of CLIP_TEXT.entries()) await shot(inner, path.join(tmp, `c${k}.png`));
  for (const [k, [, , inner]] of BILDER.entries()) await shot(inner, path.join(tmp, `b${k}.png`));
  await br.close();

  // 1) Clip: beschleunigen, Texte zeitlich einblenden, Ton beschleunigen + ausblenden
  const clipLen = 7.85 / CLIP_TEMPO;
  const ci = ['-i', CLIP], cf = [`[0:v]setpts=PTS/${CLIP_TEMPO},scale=1080:1920,fps=${FPS},setsar=1[c0]`];
  CLIP_TEXT.forEach(([von, bis], k) => {
    ci.push('-loop', '1', '-i', path.join(tmp, `c${k}.png`));
    cf.push(`[c${k}][${k + 1}:v]overlay=0:0:enable='between(t,${von},${bis})':shortest=1[c${k + 1}]`);
  });
  cf.push(`[c${CLIP_TEXT.length}]trim=duration=${clipLen.toFixed(2)},format=yuv420p[cv]`);
  cf.push(`[0:a]atempo=${CLIP_TEMPO},afade=t=out:st=${(clipLen - 0.8).toFixed(2)}:d=0.8,aresample=48000[ca]`);
  const clipOut = path.join(tmp, 'clip.mp4');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', ...ci, '-filter_complex', cf.join(';'), '-map', '[cv]', '-map', '[ca]', '-t', clipLen.toFixed(2),
    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-r', String(FPS), '-c:a', 'aac', '-b:a', '160k', clipOut]);

  // 2) Standbilder mit leichtem Zoom
  const bi = [], bf = [];
  let bl = 0;
  BILDER.forEach(([bild, d], k) => {
    bl += d;
    const n = Math.round(d * FPS);
    bi.push('-loop', '1', '-t', String(d), '-i', path.join(AK, bild), '-loop', '1', '-t', String(d), '-i', path.join(tmp, `b${k}.png`));
    bf.push(`[${2 * k}:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,` +
      `zoompan=z='1.02+0.1*on/${n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${n}:s=1080x1920:fps=${FPS},setsar=1[z${k}]`);
    bf.push(`[z${k}][${2 * k + 1}:v]overlay=0:0:shortest=1,trim=duration=${d},setpts=PTS-STARTPTS[v${k}]`);
  });
  bf.push(`${BILDER.map((_, k) => `[v${k}]`).join('')}concat=n=${BILDER.length}:v=1:a=0,format=yuv420p[bv]`);
  bi.push('-f', 'lavfi', '-t', bl.toFixed(2), '-i', 'anullsrc=r=48000:cl=stereo');
  const bilderOut = path.join(tmp, 'bilder.mp4');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', ...bi, '-filter_complex', bf.join(';'), '-map', '[bv]', '-map', `${2 * BILDER.length}:a`, '-t', bl.toFixed(2),
    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-r', String(FPS), '-c:a', 'aac', '-b:a', '160k', bilderOut]);

  // 3) zusammensetzen
  const out = path.join(OUT, 'reel-schnee.mp4');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-i', clipOut, '-i', bilderOut, '-filter_complex', '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]',
    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out]);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`fertig: ${out} (${(clipLen + bl).toFixed(1)} s, ${Math.round(fs.statSync(out).size / 1024)} KB)`);
})().catch((e) => { console.error(e.message); process.exit(1); });
