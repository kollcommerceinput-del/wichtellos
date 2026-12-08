// TikTok „Wichteln per WhatsApp“ mit Onni (1080x1920, ~12 s): 5 Bilder (Flow, Onni 3D, Wohnzimmer-Tisch), Sprecher (Gemini „puck“),
// Text springt passend zur Stimme ins Bild, Blasen WhatsApp / E-Mail / Link fliegen ein. Text von Toni freigegeben 06.11. Keine Musik.
// Kein echtes WhatsApp-Logo (Markenrecht): eigene grüne Sprechblase mit Schriftzug.
// node marketing/reel/render-tiktok-whatsapp.js   -> whatsapp-onni/tiktok-whatsapp.mp4   (NEU=1: Stimme neu erzeugen)
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execFileSync, spawnSync } = require('child_process');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..', '..');
const FFMPEG = process.env.FFMPEG || 'C:/Users/toens/AppData/Roaming/Python/Python314/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe';
const DIR = path.join(__dirname, 'whatsapp-onni');
const font = 'data:font/woff2;base64,' + fs.readFileSync(path.join(ROOT, 'assets/fonts/fredoka-latin-600-normal.woff2')).toString('base64');
const FPS = 30;
const STIMME = 'puck';
const STIL = 'Schnell und energiegeladen, wie ein Werbesprecher im Radio, flottes Tempo, kaum Pausen, begeistert, freundlich, auf Deutsch.';

const BLOECKE = [
  { datei: 'ton-1.wav', bild: '1-handy-tippen.jpg', sprache: 'Wichteln in der WhatsApp-Gruppe?', zeilen: ['Wichteln in der', 'WhatsApp-Gruppe?'] },
  { datei: 'ton-2.wav', bild: '2-lose.jpg', sprache: 'Namen rein – einmal tippen – ausgelost!', zeilen: ['Namen rein –', 'einmal tippen –', 'ausgelost!'] },
  { datei: 'ton-3.wav', bild: '3-handy-geschenk.jpg', sprache: 'Jeder bekommt seinen geheimen Link – per WhatsApp, E-Mail oder einfach als Link.',
    zeilen: ['Jeder bekommt seinen', 'geheimen Link!'], blasen: true },
  { datei: 'ton-4.wav', bild: '4-geheim.jpg', sprache: 'Und keiner sieht, wen die anderen gezogen haben!', zeilen: ['Und keiner sieht,', 'wen die anderen', 'gezogen haben! 🤫'] },
  { datei: 'ton-5.wav', bild: '5-geschenk-winken.jpg', sprache: 'Kostenlos und ohne Anmeldung: wichtellos.de', zeilen: ['Kostenlos &', 'ohne Anmeldung', '#URL#'] },
];
const NACHLAUF = 1.3;

function wavDur(f) {
  const b = fs.readFileSync(f); let o = 12, rate = 0, block = 0;
  while (o < b.length - 8) { const id = b.toString('ascii', o, o + 4), sz = b.readUInt32LE(o + 4);
    if (id === 'fmt ') { rate = b.readUInt32LE(o + 12); block = b.readUInt16LE(o + 20); }
    if (id === 'data') return sz / (rate * block); o += 8 + sz + (sz % 2); }
}

async function tts(text) {
  let kp = path.join(os.homedir(), '.gemini-api-key');
  if (fs.statSync(kp).isDirectory()) kp = path.join(kp, fs.readdirSync(kp)[0]);
  const r = await fetch('https://generativelanguage.googleapis.com/v1beta/interactions', {
    method: 'POST', headers: { 'x-goog-api-key': fs.readFileSync(kp, 'utf8').trim(), 'Content-Type': 'application/json' },
    body: JSON.stringify({ model: 'gemini-3.8-flash-tts', input: [{ type: 'user_input', content: [{ type: 'text', text, annotations: [{ type: 'speech_metadata', style: STIL }] }] }],
      response_format: { type: 'audio', mime_type: 'audio/wav' }, generation_config: { speech_config: [{ voice: STIMME }] } }),
  });
  const j = await r.json(); if (!r.ok) throw new Error(JSON.stringify(j).slice(0, 300));
  return Buffer.from(j.steps.filter((s) => s.type === 'model_output').flatMap((s) => s.content).filter((c) => c.type === 'audio').pop().data, 'base64');
}

// Pausen der Stimme (für Zeilen- und Blasen-Zeitpunkte)
function pausen(wav, dauer) {
  const r = spawnSync(FFMPEG, ['-i', wav, '-af', 'silencedetect=noise=-32dB:d=0.08', '-f', 'null', '-'], { encoding: 'utf8' });
  return [...r.stderr.matchAll(/silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+) \| silence_duration: ([\d.]+)/g)]
    .map((m) => ({ a: +m[1], e: +m[2], d: +m[3] })).filter((p) => p.a > 0.2 && p.e < dauer - 0.2);
}
function zeilenStarts(wav, dauer, zeilen) {
  const st = pausen(wav, dauer), n = zeilen.length - 1;
  if (st.length >= n) return [0, ...st.sort((x, y) => y.d - x.d).slice(0, n).map((p) => p.e - 0.05).sort((x, y) => x - y)];
  const len = zeilen.map((z) => (z === '#URL#' ? 14 : z.length)), sum = len.reduce((x, y) => x + y, 0);
  let acc = 0; return len.map((l) => { const s = (acc / sum) * dauer; acc += l; return s; });
}

(async () => {
  const tmp = path.join(DIR, 'tmp'); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp, { recursive: true });
  let t = 0.15;
  for (const bl of BLOECKE) {
    const f = path.join(DIR, bl.datei);
    if (!fs.existsSync(f) || process.env.NEU) {
      console.log('Stimme (Gemini):', bl.sprache);
      fs.writeFileSync(path.join(tmp, 'raw.wav'), await tts(bl.sprache));
      execFileSync(FFMPEG, ['-y', '-loglevel', 'error', '-i', path.join(tmp, 'raw.wav'), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
        '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', f]);
    }
    bl.ton = f; bl.dauer = wavDur(f); bl.start = t;
    if (bl.blasen) {
      // Zeilen in der ersten Hälfte, Blasen nacheinander im zweiten Teil („per WhatsApp, E-Mail oder … Link“)
      const p = pausen(f, bl.dauer).sort((x, y) => x.a - y.a);
      const nachLink = p.length ? p[0].e : bl.dauer * 0.38;
      bl.starts = [0, Math.min(0.55, nachLink * 0.5)].map((s) => s + t);
      const rest = bl.dauer - nachLink;
      bl.blasenStarts = [nachLink + 0.05, nachLink + rest * 0.33, nachLink + rest * 0.66].map((s) => s + t);
    } else bl.starts = zeilenStarts(f, bl.dauer, bl.zeilen).map((s) => s + t);
    t += bl.dauer + 0.15; bl.ende = t;
  }
  const DUR = t + NACHLAUF;
  BLOECKE[BLOECKE.length - 1].ende = DUR;

  const zeit = BLOECKE.map((bl) => ({ start: bl.start, ende: bl.ende, starts: bl.starts, zeilen: bl.zeilen, blasen: bl.blasenStarts || null }));
  const bubble = '<svg viewBox="0 0 24 24" width="62" height="62"><path fill="#fff" d="M12 3C6.5 3 2 6.8 2 11.5c0 2.4 1.2 4.6 3.1 6.1L4 21l4.2-2c1.2.4 2.5.6 3.8.6 5.5 0 10-3.8 10-8.5S17.5 3 12 3z"/></svg>';
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>@font-face{font-family:Fredoka;src:url(${font}) format('woff2');font-weight:600}
  *{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:Fredoka,'Segoe UI Emoji',sans-serif;text-align:center;overflow:hidden}
  .blk{position:absolute;left:50px;right:50px;top:200px;display:none}
  .z{display:block;color:#fff;font-size:88px;line-height:1.12;margin-bottom:14px;text-shadow:0 5px 16px rgba(0,0,0,.9),0 0 5px #000;opacity:0}
  .url{display:inline-block!important;background:#c62828;color:#fff;font-size:92px;padding:14px 56px;border-radius:999px;margin-top:26px;text-shadow:none;box-shadow:0 10px 30px rgba(0,0,0,.45)}
  .bl{position:absolute;left:0;right:0;display:flex;justify-content:center;opacity:0}
  .pill{display:inline-flex;align-items:center;gap:22px;padding:22px 48px 22px 34px;border-radius:999px;font-size:70px;color:#fff;box-shadow:0 12px 34px rgba(0,0,0,.5)}
  .pill .ic{display:inline-flex;width:92px;height:92px;border-radius:50%;align-items:center;justify-content:center;font-size:58px;background:rgba(255,255,255,.18)}
  .wa{background:#25d366}.em{background:#1e6fd9}.li{background:#c62828}
  .ki{position:absolute;left:30px;top:40px;color:rgba(255,255,255,.75);font-family:'Segoe UI',sans-serif;font-size:28px}</style></head><body>
  ${zeit.map((b, i) => `<div class="blk" id="b${i}">${b.zeilen.map((z, j) => `<div class="z${z === '#URL#' ? ' url' : ''}" id="z${i}-${j}">${z === '#URL#' ? 'wichtellos.de' : z}</div>`).join('')}</div>`).join('')}
  <div class="bl" id="p0" style="top:880px"><div class="pill wa"><span class="ic">${bubble}</span>WhatsApp</div></div>
  <div class="bl" id="p1" style="top:1080px"><div class="pill em"><span class="ic">✉️</span>E-Mail</div></div>
  <div class="bl" id="p2" style="top:1280px"><div class="pill li"><span class="ic">🔗</span>Link</div></div>
  <div class="ki">Bilder: KI-generiert</div>
  <script>
  const ZEIT=${JSON.stringify(zeit)};
  const pop=(dt)=>{ if(dt<0) return null; const p=Math.min(dt/0.22,1); const s=p<0.7?0.55+0.6*(p/0.7):1.15-0.15*((p-0.7)/0.3); return {o:Math.min(1,dt/0.08), s, y:(1-p)*60}; };
  window.zeige=(t)=>{
    ZEIT.forEach((b,i)=>{ const el=document.getElementById('b'+i); const an=t>=b.start-0.02&&t<b.ende; el.style.display=an?'block':'none';
      if(an) b.zeilen.forEach((z,j)=>{ const e=document.getElementById('z'+i+'-'+j); const p=pop(t-b.starts[j]);
        if(!p){e.style.opacity=0;return;} e.style.opacity=p.o; e.style.transform='translateY('+p.y+'px) scale('+p.s+')'; });
      if(b.blasen) b.blasen.forEach((s,k)=>{ const e=document.getElementById('p'+k); const p=an?pop(t-s):null;
        if(!p){e.style.opacity=0;return;} const x=(1-Math.min((t-s)/0.22,1))*(k%2?-500:500);
        e.style.opacity=p.o; e.style.transform='translateX('+x+'px) scale('+p.s+') rotate('+(k%2?-3:3)+'deg)'; }); });
  };
  </script></body></html>`;
  const br = await chromium.launch(); const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.setContent(html); await pg.evaluate(() => document.fonts.ready);
  const frames = Math.round(DUR * FPS);
  for (let i = 0; i < frames; i++) {
    await pg.evaluate((tt) => window.zeige(tt), i / FPS);
    await pg.screenshot({ path: path.join(tmp, `ov_${String(i).padStart(4, '0')}.png`), omitBackground: true });
  }
  await br.close();

  // Bilder: je Block ein Bild mit leichtem Zoom, harte Schnitte
  const inputs = [], fc = [];
  BLOECKE.forEach((bl, i) => {
    const d = (i === 0 ? bl.ende : bl.ende - bl.start), fr = Math.round(d * FPS);
    inputs.push('-i', path.join(DIR, bl.bild));
    fc.push(`[${i}:v]scale=1350:2400:force_original_aspect_ratio=increase,crop=1350:2400,zoompan=z='1+0.1*on/${fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${fr}:s=1080x1920:fps=${FPS},setsar=1,format=yuv420p[c${i}]`);
  });
  let n = BLOECKE.length;
  fc.push(`${BLOECKE.map((_, i) => `[c${i}]`).join('')}concat=n=${n}:v=1:a=0[base]`);
  inputs.push('-framerate', String(FPS), '-i', path.join(tmp, 'ov_%04d.png'));
  fc.push(`[${n}:v]format=rgba[ov]`, `[base][ov]overlay=0:0:eof_action=pass,format=yuv420p[vout]`); n++;
  const parts = [];
  BLOECKE.forEach((bl) => { inputs.push('-i', bl.ton); fc.push(`[${n}:a]adelay=${Math.round(bl.start * 1000)}:all=1[a${n}]`); parts.push(`[a${n}]`); n++; });
  fc.push(`${parts.join('')}amix=inputs=${parts.length}:normalize=0,apad,atrim=0:${DUR.toFixed(2)},loudnorm=I=-14:TP=-1.5:LRA=11[aout]`);
  const out = path.join(DIR, 'tiktok-whatsapp.mp4');
  execFileSync(FFMPEG, ['-y', '-loglevel', 'error', ...inputs, '-filter_complex', fc.join(';'), '-map', '[vout]', '-map', '[aout]', '-t', DUR.toFixed(2),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`fertig: ${out} (${DUR.toFixed(1)} s)`);
})().catch((e) => { console.error(e.message); process.exit(1); });
