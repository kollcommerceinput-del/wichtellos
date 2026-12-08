// Schneller TikTok-Clip (1080x1920): harte Schnitte mit leichtem Zoom, Sprecherstimme, Text oben, Schlussbild mit Text in der Mitte.
// node marketing/reel/render-tiktok-schnitt.js  -> adventskalender/tiktok-schnitt/tiktok-schnitt.mp4
// Konfiguration: adventskalender/tiktok-schnitt/clip.json  {bloecke:[{text, sprache, bilder:[...]}], schluss:{bild, text, dauer}}
// Stimme: ton-N.wav je Block (node marketing/reel/tts-gemini.js … erzeugt sie nicht – hier eigener Aufruf unten).
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..', '..');
const FFMPEG = process.env.FFMPEG || 'C:/Users/toens/AppData/Roaming/Python/Python314/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';
const DIR = path.join(__dirname, 'adventskalender', 'tiktok-schnitt');
const AK = path.join(__dirname, 'adventskalender');
const cfg = JSON.parse(fs.readFileSync(path.join(DIR, 'clip.json'), 'utf8'));
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const FPS = 30;

function wavDur(f) {
  const b = fs.readFileSync(f); let o = 12, rate = 0, block = 0;
  while (o < b.length - 8) { const id = b.toString('ascii', o, o + 4), sz = b.readUInt32LE(o + 4);
    if (id === 'fmt ') { rate = b.readUInt32LE(o + 12); block = b.readUInt16LE(o + 20); }
    if (id === 'data') return sz / (rate * block); o += 8 + sz + (sz % 2); }
}

async function tts(text, stil) {
  let kp = path.join(os.homedir(), '.gemini-api-key');
  if (fs.statSync(kp).isDirectory()) kp = path.join(kp, fs.readdirSync(kp)[0]);
  const r = await fetch('https://generativelanguage.googleapis.com/v1beta/interactions', {
    method: 'POST', headers: { 'x-goog-api-key': fs.readFileSync(kp, 'utf8').trim(), 'Content-Type': 'application/json' },
    body: JSON.stringify({ model: process.env.TTS_MODELL || 'gemini-3.8-flash-tts', input: [{ type: 'user_input', content: [{ type: 'text', text, annotations: [{ type: 'speech_metadata', style: stil }] }] }],
      response_format: { type: 'audio', mime_type: 'audio/wav' }, generation_config: { speech_config: [{ voice: cfg.stimme }] } }),
  });
  const j = await r.json(); if (!r.ok) throw new Error(JSON.stringify(j).slice(0, 300));
  return Buffer.from(j.steps.filter((s) => s.type === 'model_output').flatMap((s) => s.content).filter((c) => c.type === 'audio').pop().data, 'base64');
}

(async () => {
  const tmp = path.join(DIR, 'tmp'); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp, { recursive: true });
  // Stimme je Block (einmal erzeugen; NEU=1 erzwingt neu), auf 48 kHz stereo bringen
  for (const [i, bl] of cfg.bloecke.entries()) {
    const f = path.join(DIR, `ton-${i}.wav`);
    if (!fs.existsSync(f) || process.env.NEU) {
      fs.writeFileSync(path.join(tmp, 'raw.wav'), await tts(bl.sprache || bl.text, bl.stil || cfg.stil));
      execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-i', path.join(tmp, 'raw.wav'), '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', f]);
    }
    bl.ton = f; bl.dauer = wavDur(f);
  }
  // Zeitplan: Bilder eines Blocks teilen sich die Länge der Stimme (+ kleine Luft)
  const clips = []; let t = 0;
  const imSchluss = cfg.bloecke.filter((bl) => !bl.bilder.length); // Blöcke ohne Bilder laufen über dem Schlussbild
  cfg.bloecke.filter((bl) => bl.bilder.length).forEach((bl) => {
    const len = bl.dauer + (cfg.luft ?? 0.15);
    const per = len / bl.bilder.length;
    bl.start = t;
    bl.bilder.forEach((b) => { clips.push({ bild: b, d: per }); t += per; });
    bl.ende = t;
  });
  const schlussStart = t;
  imSchluss.forEach((bl) => { bl.start = schlussStart + 0.1; bl.ende = bl.start + bl.dauer; bl.ohneText = true; });
  const schlussD = Math.max(cfg.schluss.dauer, ...imSchluss.map((bl) => bl.dauer + 0.6));
  clips.push({ bild: cfg.schluss.bild, d: schlussD }); t += schlussD;
  const DUR = t;

  // Texte als PNG
  const page = (inner) => `<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
  *{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:Fredoka,sans-serif;text-align:center}
  .oben{position:absolute;left:60px;right:60px;top:230px;color:#fff;font-size:66px;line-height:1.18;text-shadow:0 4px 14px rgba(0,0,0,.9),0 0 4px #000}
  .mitte{position:absolute;left:90px;right:150px;top:1180px;background:rgba(255,248,240,.55);backdrop-filter:blur(2px);border-radius:44px;padding:44px 30px;color:#2b1b17}
  .mitte h1{font-size:110px;margin:0}.mitte p{font-size:58px;margin:14px 0 0;color:#6d5d57}
  .url{display:inline-block;background:#c62828;color:#fff;font-size:70px;padding:12px 48px;border-radius:999px;margin-top:22px}
  .ki{position:absolute;left:30px;top:40px;color:rgba(255,255,255,.75);font-family:'Segoe UI',sans-serif;font-size:28px}</style></head><body>${inner}</body></html>`;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const shot = async (n, inner) => { await p.setContent(page(inner)); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(tmp, n), omitBackground: true }); };
  for (const [i, bl] of cfg.bloecke.entries()) await shot(`t${i}.png`, `<div class="oben">${bl.text}</div>`);
  await shot('schluss.png', `<div class="mitte"><h1>${cfg.schluss.titel}</h1><p>${cfg.schluss.text}</p><div class="url">wichtellos.de</div></div>`);
  await shot('ki.png', '<div class="ki">KI-generiert</div>');
  await b.close();

  // Video: jedes Bild leicht hineingezoomt, harte Schnitte
  const inputs = [], fc = [];
  clips.forEach((c, i) => {
    const frames = Math.round(c.d * FPS);
    inputs.push('-i', path.join(AK, c.bild));
    fc.push(`[${i}:v]scale=1350:2400:force_original_aspect_ratio=increase,crop=1350:2400,zoompan=z='1+0.08*on/${frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${frames}:s=1080x1920:fps=${FPS},setsar=1,format=yuv420p[c${i}]`);
  });
  fc.push(`${clips.map((_, i) => `[c${i}]`).join('')}concat=n=${clips.length}:v=1:a=0[base]`);
  let cur = 'base', n = clips.length;
  const ov = (file, a, e) => { inputs.push('-loop', '1', '-framerate', String(FPS), '-t', (e - a).toFixed(2), '-i', path.join(tmp, file));
    fc.push(`[${n}:v]format=rgba,setpts=PTS-STARTPTS+${a.toFixed(2)}/TB[o${n}]`, `[${cur}][o${n}]overlay=0:0:eof_action=pass[v${n}]`); cur = `v${n}`; n++; };
  cfg.bloecke.forEach((bl, i) => { if (!bl.ohneText) ov(`t${i}.png`, bl.start, bl.ende); });
  ov('schluss.png', schlussStart + 0.15, DUR);
  ov('ki.png', 0, DUR);
  // Ton: Stimmen nacheinander
  const parts = [];
  cfg.bloecke.forEach((bl) => { inputs.push('-i', bl.ton); fc.push(`[${n}:a]adelay=${Math.round(bl.start * 1000)}:all=1[a${n}]`); parts.push(`[a${n}]`); n++; });
  fc.push(`${parts.join('')}amix=inputs=${parts.length}:normalize=0,apad,atrim=0:${DUR.toFixed(2)},loudnorm=I=-14:TP=-1.5:LRA=11[aout]`);
  const out = path.join(DIR, 'tiktok-schnitt.mp4');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', ...inputs, '-filter_complex', fc.join(';'), '-map', `[${cur}]`, '-map', '[aout]', '-t', DUR.toFixed(2),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`fertig: ${out} (${DUR.toFixed(1)} s, ${clips.length} Bilder)`);
})().catch((e) => { console.error(e.message); process.exit(1); });
