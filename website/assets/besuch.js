/* Zu Besuch bei Onni: EIN WebGL-Bild je Ort mit Tiefe (Umsehen), Licht flackert, Dinge antippen. */
(() => {
const FOLGEN=["Onni zieht ein", "Onni und das Kuscheltier", "Onni und der Keks", "Onnis Waschtag", "Onni im Sockenkorb", "Onni und der Nikolaus", "Ein Lied für Onni", "Onni und der Spiegel-Wichtel", "Onni, der Baumeister", "Onni und die Mandarinen-Gesichter", "Onni und das Licht im Kühlschrank", "Onni und der Nordstern", "Onni und das Lichterfest", "Onni im Schuhchaos", "Onni und der Wunschzettel", "Onni hat Schnupfen", "Onni und die Klopapier-Girlande", "Onni hält sein Versprechen", "Onni und die Mehlwolke", "Onni packt ein Geschenk ein", "Eine Feder von Ulla", "Onni und der Kakao-Bart", "Onni sagt allen Gute Nacht", "Onni fliegt nach Hause"];
if (!document.querySelector('#ow-buehne')) return;
let zusehen = false;
const $ = (s) => document.querySelector(s), B = $('#ow-buehne'), RUHIG = matchMedia('(prefers-reduced-motion:reduce)').matches;
const zufall = (a) => a[Math.floor(Math.random() * a.length)], h = new Date().getHours();
const tag = Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5);
const lies = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } }, merke = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* privat */ } };
const GRUSS = h < 5 ? 'Psst, es ist mitten in der Nacht!' : h < 11 ? 'Guten Morgen!' : h < 17 ? 'Schön, dass du da bist!' : h < 22 ? 'Guten Abend!' : 'Du bist ja noch wach!';
// Jeden Tag erzählt Onni etwas anderes (Grund zum Wiederkommen)
const HEUTE = ['Komm rein. Pass auf den Teller auf, da liegt noch ein halber Keks.', 'Heute früh war mein Schnürsenkel weg. Dabei habe ich gar keine Schnürsenkel.', 'Ulla hat ans Fenster geklopft. Sie wollte nur sehen, ob ich schon wach bin. War ich nicht.',
  'Ich habe heute Holz gestapelt. Es sah kurz sehr ordentlich aus.', 'Draußen ist es so still, dass man den Schnee fallen hört. Fast.', 'Ich habe meine Mütze gesucht. Eine ganze Stunde. Sie war auf meinem Kopf.',
  'Der Kakao ist fertig. Der Bart leider auch, der war nämlich drin.', 'Heute habe ich die Treppe gezählt. Beim Runtergehen sind es genauso viele Stufen.', 'Ulla sagt, bald kommt Wind. Ich halte schon mal die Tür fest.',
  'Eine Maus hat mir Guten Tag gesagt. Glaube ich. Sie hatte den Mund voll Krümel.', 'Ich wollte heute gar nichts machen. Das hat richtig gut geklappt.', 'Meine Laterne flackert. Sie freut sich bestimmt, dass du da bist.',
  'Ich habe einen Brief zweimal gelesen, so schön war er.', 'Heute habe ich einen Schneeball aufgehoben. Für später. Jetzt ist der Tisch nass.'][tag % 14];
// t: Tiefe (Formen auf 10x16-Raster, hell = nah), l: Lichter x,y,Radius,Stärke
const ORTE = {
  wald: { innen: 0, t: 'wald', l: [[.35, .71, .13, .5], [.42, .70, .1, .35], [.59, .455, .1, .3], [.6, .74, .09, .3]], schnee: 1, sag: () => (lies('of-besuch', 0) ? 'Du bist wieder da! Klopf an, die Tür ist nur angelehnt.' : 'Hier wohnt Onni. Klopf an!'),
    p: [['tuer', .54, .7, 'Anklopfen'], ['ulla', .78, .27, 'Ulla besuchen'], ['post', .8, .83, 'Briefkasten']] },
  stube: { innen: 1, t: 'raum', l: [[.65, .67, .2, .8], [.84, .57, .12, .4], [.29, .53, .1, .35], [.33, .42, .1, .35], [.73, .23, .1, .3]], funken: [.66, .68], sag: () => `${GRUSS} ${HEUTE}`,
    figur: { x: .5, y: .955, h: .28 }, sack: { x: .83, y: .97, h: .155 },
    p: [['kamin', .72, .6, 'Holz nachlegen'], ['regal', .45, .42, 'Geschichten'], ['treppe', .88, .44, 'Nach oben'], ['tisch', .22, .75, 'Vom Keks naschen'], ['fenster', .14, .335, 'Rausschauen']], zurueck: 'wald' },
  lesen: { innen: 1, t: 'raum', l: [[.2, .63, .13, .6], [.16, .45, .14, .5], [.74, .32, .1, .4]], sag: () => 'Das hier ist mein Buch. Da stehen alle meine Abenteuer drin. Welches magst du sehen?',
    p: [['buch', .46, .61, 'Buch aufschlagen'], ['sackl', .24, .5, 'Was ist im Sack?']], zurueck: 'stube' },
  schlafen: { innen: 1, t: 'raum', l: [[.905, .6, .24, .8]], sag: () => (h >= 20 || h < 6 ? 'Ich lieg schon. Machst du die Kerze aus?' : 'Nur kurz die Füße hochlegen. Das ist kein Schlafen, das ist Nachdenken.'),
    p: [['kerze', .9, .56, 'Kerze auspusten'], ['schuhe', .68, .83, 'Onnis Schuhe']], zurueck: 'stube' },
  ulla: { innen: 0, t: 'ulla', l: [[.35, .095, .16, .5]], schnee: 1, sag: () => 'Hu hu! Ich bin Ulla. Von hier oben sehe ich den ganzen Wichtelwald.',
    p: [['streicheln', .6, .38, 'Ulla streicheln'], ['stern', .27, .21, 'Stern antippen'], ['mitfliegen', .5, .56, '🪶 Mitfliegen']], zurueck: 'wald' },
  flug: { innen: 0, t: 'flug', wackel: 2.6, l: [[.51, .195, .2, .6], [.25, .62, .16, .3], [.75, .63, .16, .3]], schnee: 7, sag: () => 'Halt deine Mütze fest! Unter uns wohnen all die anderen Wichtel.', wer: 'Onni',
    p: [['sternflug', .51, .3, 'Zum Nordstern winken'], ['weiter', .5, .8, 'Über den Wichtelwald']], zurueck: 'ulla' },
  oben: { innen: 0, t: 'oben', wackel: 1.6, l: [[.5, .84, .1, .7], [.7, .76, .1, .6], [.32, .78, .1, .5], [.42, .68, .1, .5], [.73, .135, .16, .3]], schnee: 3, sag: () => 'Hu hu! In jedem Baum brennt ein Licht. Wo wollen wir landen?', wer: 'Ulla',
    p: [['dorf', .68, .6, 'Bei den Wichteln landen'], ['heim', .5, .77, 'Bei Onnis Baum landen']], zurueck: 'ulla' },
  dorf: { innen: 0, t: 'dorf', l: [[.5, .29, .3, .35], [.12, .46, .13, .6], [.88, .46, .13, .6], [.5, .41, .2, .3]], schnee: 1, sag: () => 'Schaut mal, wen ich mitgebracht habe! Sag Hallo, sie freuen sich so.', wer: 'Onni',
    p: [['winken', .52, .57, 'Allen winken'], ['andenken', .2, .72, '☕ Andenken'], ['zeigen', .7, .79, '💌 Freunden zeigen']], zurueck: 'wald' } };
const KEKS = [['wald', .3, .86], ['stube', .43, .60], ['schlafen', .2, .62], ['ulla', .3, .47], ['lesen', .9, .8], ['wald', .7, .3], ['stube', .68, .93]][tag % 7];

// ---------- WebGL ----------
const cv = $('#ow-bild'), gl = cv.getContext('webgl', { alpha: false, antialias: false });
const VS = 'attribute vec2 a;varying vec2 p;void main(){p=vec2(a.x,1.-a.y);gl_Position=vec4(a*2.-1.,0,1);}';
const FS = `precision highp float;varying vec2 p;uniform sampler2D b,d;uniform vec4 s;uniform vec2 m;uniform float t,dunkel;uniform vec4 l[5];uniform float glut;
void main(){vec2 u=s.xy+p*s.zw;vec2 v=u;for(int i=0;i<4;i++){float z=texture2D(d,v).r;v=u+(z-.35)*m;}
vec3 c=texture2D(b,clamp(v,.001,.999)).rgb;float w=0.;for(int i=0;i<5;i++){vec2 q=(v-l[i].xy)*vec2(.558,1.);float f=.5+.5*sin(t*(5.+float(i)*1.7)+sin(t*(8.3+float(i)))*2.);w+=l[i].w*exp(-dot(q,q)/(l[i].z*l[i].z*.35))*(f*.5-.08+(i==0?glut:0.));}
float warm=clamp((c.r-c.b)*2.2,0.,1.);c*=1.+w*(.35+warm);vec3 n=c*vec3(.2,.27,.46);c=mix(c,n,dunkel);
vec2 r=p-.5;c*=1.-dot(r,r)*.55;gl_FragColor=vec4(c,1);}`;
const U = {}, tex = {}; let prog;
if (gl) {
  const sh = (t, q) => { const s = gl.createShader(t); gl.shaderSource(s, q); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(prog, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(prog, 'a'), 2, gl.FLOAT, false, 0, 0);
  for (const n of ['b', 'd', 's', 'm', 't', 'dunkel', 'l', 'glut']) U[n] = gl.getUniformLocation(prog, n);
  gl.uniform1i(U.b, 0); gl.uniform1i(U.d, 1);
}
const textur = (q) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, q); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return t; };
const T = {}; const tiefe = {
  wald: (x) => { boden(x, .58, .95); vieleck(x, 150, [[.42, 0], [.95, 0], [.8, .5], [.95, .8], [.1, .8], [.4, .5]]); vieleck(x, 175, [[.45, .29], [.92, .29], [.9, .36], [.48, .36]]); vieleck(x, 185, [[.28, .82], [.33, .62], [.55, .55], [.8, .66], [.88, .82]]); },
  ulla: (x) => { boden(x, .7, .8); vieleck(x, 150, [[.18, .5], [.5, .46], [1, .45], [1, .62], [.2, .56]]); x.fillStyle = 'rgb(185,185,185)'; x.beginPath(); x.ellipse(62, 82, 24, 38, -.45, 0, 7); x.fill(); },
  flug: (x) => { x.fillStyle = '#0c0c0c'; x.fillRect(0, 0, 100, 180); vieleck(x, 80, [[0, .52], [1, .52], [1, 1], [0, 1]]); vieleck(x, 215, [[0, .64], [.38, .74], [.4, .62], [.47, .53], [.5, .53], [.58, .64], [.62, .74], [1, .67], [1, .84], [.66, .89], [.78, 1], [.17, 1], [.34, .89], [0, .85]]); },
  oben: (x) => { boden(x, .2, .85); vieleck(x, 250, [[0, .98], [.55, .93], [1, .88], [1, 1], [0, 1]]); },
  dorf: (x) => { boden(x, .46, .8); vieleck(x, 150, [[0, 0], [.2, 0], [.26, .5], [0, .55]]); vieleck(x, 150, [[1, 0], [.82, 0], [.74, .5], [1, .55]]); vieleck(x, 225, [[.36, .53], [.6, .66], [.64, .82], [.4, .83], [.33, .7]]); },
  raum: (x) => { const g = x.createRadialGradient(52, 82, 8, 52, 90, 108); g.addColorStop(0, '#222'); g.addColorStop(.45, '#666'); g.addColorStop(1, '#f2f2f2'); x.fillStyle = g; x.fillRect(0, 0, 100, 180); } };
const vieleck = (x, g, p) => { x.fillStyle = `rgb(${g},${g},${g})`; x.beginPath(); p.forEach(([a, b]) => x.lineTo(a * 100, b * 180)); x.fill(); };
const boden = (x, y, bis) => { x.fillStyle = '#1c1c1c'; x.fillRect(0, 0, 100, 180); const g = x.createLinearGradient(0, y * 180, 0, 180), q = Math.round(bis * 255); g.addColorStop(0, '#333'); g.addColorStop(1, `rgb(${q},${q},${q})`); x.fillStyle = g; x.fillRect(0, y * 180, 100, 180); };
const lade = (n) => (T[n] ??= new Promise((ok, no) => { const i = new Image(); i.onerror = no; i.onload = () => {
  const roh = document.createElement('canvas'), c = document.createElement('canvas'); roh.width = c.width = 100; roh.height = c.height = 180; tiefe[ORTE[n].t](roh.getContext('2d')); const x = c.getContext('2d'); x.filter = 'blur(5px)'; x.drawImage(roh, 0, 0);
  if (gl) tex[n] = [textur(i), textur(c)]; ok(x.getImageData(0, 0, 100, 180).data); }; i.src = `/fotos/besuch/${n}.webp`; }));

// ---------- Blick ----------
let ort = null, daten = null, zoom = 1, fokus = [.5, .5], zielZoom = 1, dunkel = 0, zDunkel = 0, glut = 0, W = 1, H = 1, t0 = performance.now();
let schaerfe = Math.min(devicePixelRatio || 1, 1.6), langsam = 0; const maus = { x: 0, y: 0, zx: 0, zy: 0 }; let schwenk = 0, zSchwenk = 0, zug = null, sicht = [0, 0, 1, 1], dabei = [];
const masse = () => { B.style.width = Math.min(B.parentElement.clientWidth, Math.round((B.clientHeight - 70) * .56)) + 'px'; W = B.clientWidth; H = B.clientHeight - 70; const r = schaerfe; for (const c of [cv, $('#ow-luft')]) { c.width = W * r; c.height = H * r; } gl?.viewport(0, 0, cv.width, cv.height); };
addEventListener('resize', masse); masse();
const rechne = () => { const v = W / H, b = .558; let w = 1, hh = 1; if (v < b) w = v / b; else hh = b / v; w /= zoom * 1.07; hh /= zoom * 1.07;
  const mx = .5 + schwenk * (1 - w) / 2, my = .5; let cx = mx, cy = my; if (zoom > 1) { const k = 1 - 1 / zoom; cx += (fokus[0] - cx) * k * 1.1; cy += (fokus[1] - cy) * k * 1.1; }
  cx = Math.max(w / 2, Math.min(1 - w / 2, cx)); cy = Math.max(hh / 2, Math.min(1 - hh / 2, cy)); sicht = [cx - w / 2, cy - hh / 2, w, hh]; };
const tief = (x, y) => (daten ? daten[(Math.min(179, y * 180 | 0) * 100 + Math.min(99, x * 100 | 0)) * 4] / 255 : .5);
const wo = (x, y, z = tief(x, y)) => [(x - (z - .35) * maus.x - sicht[0]) / sicht[2] * W, (y - (z - .35) * maus.y - sicht[1]) / sicht[3] * H];
B.addEventListener('pointermove', (e) => { const r = B.getBoundingClientRect(); if (zug) { const d = e.clientX - zug[0]; if (Math.abs(d) > 6) zug[2] = 1; zSchwenk = Math.max(-1, Math.min(1, zug[1] - d / W * 2.4)); maus.zx = -d / W * .16; } else if (e.pointerType === 'mouse') { const k = (e.clientX - r.left) / W - .5; maus.zx = k * .075; maus.zy = ((e.clientY - r.top) / H - .5) * .035; zSchwenk = k * 1.6; } });
B.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse') zug = [e.clientX, zSchwenk, 0]; }); addEventListener('pointerup', () => { zug = null; }); addEventListener('pointercancel', () => { zug = null; });
if (typeof DeviceOrientationEvent !== 'undefined' && !DeviceOrientationEvent.requestPermission) addEventListener('deviceorientation', (e) => { if (e.gamma === null || zug) return; maus.zx = Math.max(-.04, Math.min(.04, e.gamma / 700)); });

// ---------- Schnee, Funken, Krümel ----------
const lu = $('#ow-luft').getContext('2d'), schnee = Array.from({ length: RUHIG ? 0 : 70 }, () => ({ x: Math.random(), y: Math.random(), z: .3 + Math.random() })); let teile = [];
const streu = (x, y, n, farbe, kraft = 1, zeichen) => { for (let i = 0; i < n; i++) teile.push({ x, y, vx: (Math.random() - .5) * .006 * kraft, vy: -Math.random() * .008 * kraft, a: 1, farbe, zeichen, r: 1 + Math.random() * 2.5 }); };
const luft = (o) => { const c = lu.canvas, r = c.width / W; lu.setTransform(r, 0, 0, r, 0, 0); lu.clearRect(0, 0, W, H);
  if (o.schnee) { lu.fillStyle = '#fff'; for (const s of schnee) { s.y += .0011 * s.z * (o.schnee || 1); if (o.schnee > 5) s.x += (s.x - .5) * .004 * s.z; s.x += Math.sin(t0 / 900 + s.z * 9) * .0004; if (s.y > 1 || s.x < -1 || s.x > 2) { s.y = -.02; s.x = Math.random(); } lu.globalAlpha = .25 + s.z * .4; lu.beginPath(); lu.arc(((s.x - maus.x * s.z * 2 + 2) % 1) * W, s.y * H, s.z * 2.4, 0, 7); lu.fill(); } }
  if (o.funken && !RUHIG && Math.random() < .12 + glut) teile.push({ x: o.funken[0] + (Math.random() - .5) * .08, y: o.funken[1], vx: (Math.random() - .5) * .001, vy: -.0015 - Math.random() * .002, a: 1, farbe: '#ffb347', r: 1 + Math.random() * 1.4, leicht: 1 });
  teile = teile.filter((p) => p.a > 0); for (const p of teile) { p.x += p.vx; p.y += p.vy; if (!p.leicht) p.vy += .00028; p.a -= .014; const [x, y] = wo(p.x, p.y, .5); lu.globalAlpha = Math.max(0, p.a); if (p.zeichen) { lu.font = '20px sans-serif'; lu.fillText(p.zeichen, x, y); } else { lu.fillStyle = p.farbe; lu.beginPath(); lu.arc(x, y, p.r, 0, 7); lu.fill(); } } lu.globalAlpha = 1; };

let letzte = 0;
const bild = (z) => { requestAnimationFrame(bild); if (!ort || !zusehen || document.hidden || $('#ow-buch').classList.contains('auf') || z - letzte < 15) return; if (z - letzte > 45 && z - letzte < 400) { if (++langsam > 25 && schaerfe > .55) { schaerfe *= .75; langsam = 0; masse(); } } else langsam = Math.max(0, langsam - .5); letzte = z; t0 = z; const o = ORTE[ort], s = z / 1000;
  const eigen = RUHIG ? 0 : Math.sin(s * .5) * .008 * (o.wackel || 1); maus.x += (maus.zx + eigen - maus.x) * .07; maus.y += (maus.zy + eigen * .4 - maus.y) * .07; schwenk += (zSchwenk - schwenk) * .1; zoom += (zielZoom - zoom) * .09; dunkel += (zDunkel - dunkel) * .06; glut *= .992; if (!zug) maus.zx *= .995; rechne();
  if (gl && tex[ort]) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex[ort][0]); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tex[ort][1]); gl.uniform4fv(U.s, sicht); gl.uniform2f(U.m, maus.x, maus.y); gl.uniform1f(U.t, RUHIG ? 0 : s); gl.uniform1f(U.dunkel, dunkel); gl.uniform1f(U.glut, glut); gl.uniform4fv(U.l, Array.from({ length: 5 }, (_, i) => o.l[i] || [0, 0, 1, 0]).flat()); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
  for (const d of dabei) { let [x, y] = wo(d.x, d.y, d.z); if (d.h) { const hh = d.h / sicht[3] * H; d.el.style.height = hh + 'px'; const b = d.el.offsetWidth; x = Math.max(b * .5 + 4, Math.min(W - b * .5 - 4, x)); d.el.style.transform = `translate(${x - b / 2}px,${y - hh}px)`; } else { const b = d.el.offsetWidth; x = Math.max(b / 2 + 6, Math.min(W - b / 2 - 6, x)); d.el.style.transform = `translate(${x - b / 2}px,${y - 20}px)`; } }
  luft(o); };

// ---------- Geräusche (selbst erzeugt, keine Musik) ----------
let ac = null, an = lies('ow-ton', 1), wind = null; $('#ow-ton').textContent = an ? '🔊' : '🔇';
const start = () => { if (!an) return null; ac ??= new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; };
const rausch = (d) => { const b = ac.createBuffer(1, ac.sampleRate * d, ac.sampleRate), q = b.getChannelData(0); for (let i = 0; i < q.length; i++) q[i] = Math.random() * 2 - 1; const s = ac.createBufferSource(); s.buffer = b; return s; };
const stoss = (wann, f, d, laut, q = 1) => { const s = rausch(d), g = ac.createGain(), k = ac.createBiquadFilter(); k.type = 'bandpass'; k.frequency.value = f; k.Q.value = q; g.gain.setValueAtTime(laut, wann); g.gain.exponentialRampToValueAtTime(.001, wann + d); s.connect(k).connect(g).connect(ac.destination); s.start(wann); };
const klopf = () => { if (!start()) return; for (let i = 0; i < 3; i++) { stoss(ac.currentTime + .03 + i * .24, 190, .12, 1.6, 2); stoss(ac.currentTime + .03 + i * .24, 700, .05, .5); } };
const hu = () => { if (!start()) return; [[0, .22], [.36, .6]].forEach(([w, d]) => { const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + w; o.frequency.setValueAtTime(330, t); o.frequency.linearRampToValueAtTime(290, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.22, t + .07); g.gain.linearRampToValueAtTime(0, t + d); o.connect(g).connect(ac.destination); o.start(t); o.stop(t + d); }); };
const wehen = () => { if (!start()) return; const s = rausch(3), g = ac.createGain(), k = ac.createBiquadFilter(), t = ac.currentTime; k.type = 'bandpass'; k.Q.value = .8; k.frequency.setValueAtTime(250, t); k.frequency.linearRampToValueAtTime(700, t + 1.2); k.frequency.linearRampToValueAtTime(220, t + 3); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.35, t + .8); g.gain.linearRampToValueAtTime(0, t + 3); s.connect(k).connect(g).connect(ac.destination); s.start(); };
const knack = () => { if (an && ac && zusehen && ORTE[ort]?.funken && !document.hidden) stoss(ac.currentTime, 1400 + Math.random() * 2200, .03 + Math.random() * .04, .12 + Math.random() * .2 + glut * .3, 3); setTimeout(knack, 120 + Math.random() * 600); }; knack();
$('#ow-ton').onclick = () => { an = an ? 0 : 1; merke('ow-ton', an); $('#ow-ton').textContent = an ? '🔊' : '🔇'; if (an) start(); };

// ---------- Onni ----------
let blaseT; const sag = (t, wer = 'Onni') => { const b = $('#ow-blase'); b.classList.add('weg'); clearTimeout(blaseT); blaseT = setTimeout(() => { b.innerHTML = `<small>${wer}</small>`; b.append(t); b.classList.remove('weg'); blaseT = setTimeout(() => b.classList.add('weg'), 5000 + t.length * 60); }, 220); };
let figur = null, poseT; const pose = (n, ms = 3800) => { if (!figur) return; const i = figur.querySelector('img'); clearTimeout(poseT); i.src = `/fotos/besuch/onni-${n}.webp`; figur.classList.toggle('atmet', n !== 'hallo'); figur.classList.remove('huepf'); void figur.offsetWidth; if (!RUHIG) figur.classList.add('huepf'); if (n !== 'hallo') poseT = setTimeout(() => pose('hallo'), ms); };
const keksZahl = () => { const k = lies('ow-kekse', []); $('#ow-kekse').textContent = k.includes(tag) ? `🍪 ${k.length} in der Dose` : k.length ? `🍪 ${k.length} · Keks suchen` : '🍪 Keks suchen'; };
const stelle = (el, x, y, h2, z) => { $('#ow-punkte').append(el); dabei.push({ el, x, y, h: h2, z }); setTimeout(() => el.classList.add('da'), 350); };
const richte = (n) => { ort = n; const o = ORTE[n]; $('#ow-punkte').replaceChildren(); dabei = []; figur = null; teile = []; dunkel = zDunkel = 0; $('#ow-hinter').style.backgroundImage = `url(/fotos/besuch/${n}.webp)`; $('#ow-zurueck').hidden = !o.zurueck; $('#ow-zurueck').textContent = { wald: '← Nach draußen', stube: '← In die Stube', ulla: '← Zu Ulla' }[o.zurueck];
  if (!gl) $('#ow-start').src = `/fotos/besuch/${n}.webp`;
  if (o.sack) { const b = document.createElement('button'); b.className = 'figur'; b.setAttribute('aria-label', 'Onnis Geschenkesack'); b.innerHTML = '<img src="/fotos/besuch/sack.webp" alt="">'; b.onclick = () => tu('sack'); stelle(b, o.sack.x, o.sack.y, o.sack.h, .85); const p = document.createElement('button'); p.className = 'punkt'; p.innerHTML = '<span>🎁 Geschenke</span>'; p.onclick = () => tu('sack'); stelle(p, o.sack.x, o.sack.y - .165, 0, .85); }
  if (o.figur) { figur = document.createElement('button'); figur.className = 'figur'; figur.setAttribute('aria-label', 'Onni antippen'); figur.innerHTML = '<img src="/fotos/besuch/onni-hallo.webp" alt="Onni winkt">'; figur.onclick = () => tu('onni'); stelle(figur, o.figur.x, o.figur.y, o.figur.h, .8); }
  for (const [k, x, y, text] of o.p) { const b = document.createElement('button'); b.className = 'punkt'; b.innerHTML = `<i></i><span>${text}</span>`; b.onclick = () => tu(k); stelle(b, x, y); }
  if (KEKS[0] === n && !lies('ow-kekse', []).includes(tag)) { const k = document.createElement('button'); k.id = 'ow-keks'; k.textContent = '🍪'; k.setAttribute('aria-label', 'Keks'); k.onclick = () => { merke('ow-kekse', [...lies('ow-kekse', []), tag]); dabei = dabei.filter((d) => d.el !== k); k.remove(); streu(KEKS[1], KEKS[2], 26, '#d9a05b', 1.4); keksZahl(); sag('Da ist er ja! Den hab ich den ganzen Tag gesucht. Morgen verstecke ich einen neuen.'); pose('daumen'); }; stelle(k, KEKS[1], KEKS[2]); }
  $('#ow-blase').classList.toggle('tief', n === 'ulla'); keksZahl(); sag(o.sag(), o.wer || (n === 'ulla' ? 'Ulla' : n === 'wald' ? 'Im Wichtelwald' : 'Onni')); };
let unterwegs = 0;
const geh = async (n, x = .5, y = .5) => { if (unterwegs) return; unterwegs = 1; fokus = [x, y]; zielZoom = RUHIG ? 1 : 2.6; $('#ow-punkte').querySelectorAll('.da').forEach((e) => e.classList.remove('da')); const l = lade(n); await new Promise((r) => setTimeout(r, 480)); $('#ow-schwarz').style.opacity = 1; [daten] = [await l, await new Promise((r) => setTimeout(r, 430))]; fokus = [.5, .5]; zoom = RUHIG ? 1 : 1.35; zielZoom = 1; schwenk = zSchwenk = 0; richte(n); $('#ow-schwarz').style.opacity = 0; unterwegs = 0; };
$('#ow-zurueck').onclick = () => geh(ORTE[ort].zurueck);

// ---------- Buch ----------
const buch = (html) => { $('#ow-seite').innerHTML = `<button class="zu" aria-label="Schließen">✕</button>${html}`; $('#ow-buch').classList.add('auf'); $('#ow-seite .zu').onclick = zu; $('#ow-seite .zu').focus(); }, zu = () => { $('#ow-seite').replaceChildren(); $('#ow-buch').classList.remove('auf'); };
$('#ow-buch').onclick = (e) => { if (e.target.id === 'ow-buch') zu(); }; addEventListener('keydown', (e) => { if (e.key === 'Escape') zu(); });
const folge = (i) => { const n = String(i + 1).padStart(2, '0'); buch(`<h2>${FOLGEN[i]}</h2><video controls playsinline autoplay poster="/fotos/onni/folge-${n}-poster.webp" src="/fotos/onni/folge-${n}.mp4"></video><button class="k" data-n>Noch eine Geschichte</button><button class="k h" data-a>Alle 24 Geschichten</button>`); $('[data-n]').onclick = () => folge((i + 1) % 24); $('[data-a]').onclick = alle; };
const alle = () => { buch('<h2>Onnis Geschichten aus dem Wichtelwald</h2><div id="ow-liste"></div>'); FOLGEN.forEach((f, i) => { const b = document.createElement('button'); b.textContent = `${i + 1}. ${f}`; b.onclick = () => folge(i); $('#ow-liste').append(b); }); };

const TEILEN = 'Ich war gerade bei Onni im Wichtelwald. Klopf auch mal an: https://wichtellos.de/';
const zeig = async () => { if (navigator.share) { try { await navigator.share({ text: TEILEN }); return; } catch (e) { if (e.name === 'AbortError') return; } } open('https://wa.me/?text=' + encodeURIComponent(TEILEN), '_blank', 'noopener'); };
// [Zahl der Kekse, Name, Datei] – Ausmalbilder liegen schon auf der Website
const LOHN = [[3, 'Ausmalbild „Kekse“', 'ausmal-kekse'], [7, 'Ausmalbild „Laterne“', 'ausmal-laterne'], [14, 'Ausmalbild „Baum“', 'ausmal-baum']];
const dose = () => { const n = lies('ow-kekse', []).length, heute = lies('ow-kekse', []).includes(tag); buch(`<h2>Onnis Keksdose</h2><p class="ow-dose">${'🍪'.repeat(Math.min(n, 21)) || 'Noch leer.'}</p><p>${heute ? 'Den Keks von heute hast du schon gefunden. Morgen versteckt Onni einen neuen.' : 'Onni hat heute wieder einen Keks versteckt. Schau dich draußen, drinnen und bei Ulla um.'}</p>${LOHN.map(([z, t, d]) => (n >= z ? `<a class="k" href="/fotos/onni/${d}.pdf" target="_blank" rel="noopener">🎁 ${t}</a>` : `<p class="ow-zu">🔒 Ab ${z} Keksen: ${t}</p>`)).join('')}`); };
$('#ow-kekse').onclick = dose;

const WEM = [['oma', '👵 Oma'], ['opa', '👴 Opa'], ['mama', '💐 Mama'], ['papa', '🔧 Papa'], ['freundin', '🤗 Freundin'], ['kind', '🧸 Kind']];
// Eigene Produkte (Spreadshop), keine Amazon-Links im Wichtelwald
const TASSEN = [['Onni fliegt mit Ulla', 'onni+fliegt+mit+ulla-A32ac1e72860083fc', 'rqofcppcn0u4-31'], ['Onni mit Herz', 'onni+mit+herz-A32acacbae3a796d8', 'rqpyt1x2qimw-31'], ['Onni mit Keks', 'onni+mit+keks-A32acac9a403a09db', 'rqpyr9iqp2aj-31'], ['Onni steht', 'onni+steht-A32ac2568cf2ada76', 'rqoi2eaq6mpi-31']];
const tassen = (text = 'Aus diesen Tassen schmeckt der Kakao gleich doppelt so gut. Sagt Onni. Und der muss es wissen.') => buch(`<h2>Onni für zu Hause</h2><p>${text}</p><div class="ow-tassen">${TASSEN.map(([t, d, a]) => `<a href="https://wichtellos.myspreadshop.de/${d}?sellable=${a}&utm_source=wichtellos&utm_medium=website&utm_campaign=wichtelwald" target="_blank" rel="noopener"><img src="/fotos/onni-shop/${a}.webp" alt="Tasse ${t}" width="400" height="400"><b>${t}</b></a>`).join('')}</div><p class="ow-klein">Unser eigener Shop. Tippe auf eine Tasse, dort steht auch der Preis.</p>`);

// ---------- Was passiert beim Antippen ----------
let klopfen = 0, holz = 0, tipp = 0;
const TUN = {
  tuer: () => { klopf(); if (!klopfen) { klopfen = 1; sag('Klopf, klopf, klopf! Drinnen raschelt es. „Herein, die Tür klemmt nur ein bisschen!“', 'Onni von drinnen'); merke('of-besuch', 1); setTimeout(() => geh('stube', .56, .71), 1700); } else geh('stube', .56, .71); },
  ulla: () => { hu(); geh('ulla', .78, .27); },
  post: () => buch('<h2>Onnis Briefkasten</h2><p>Ulla fliegt heute noch! Pack ein Päckchen und schick es jemandem, den du magst.</p><a class="k" href="/paeckchen-verschicken/">📦 Päckchen verschicken</a>'),
  kamin: () => { holz++; glut = 1.3; start(); streu(.66, .68, 24, '#ffb347', .9); sag(holz % 3 ? zufall(['Ah, das wärmt die Nasenspitze!', 'Knistert schön, oder? Gleich dampft der Kakao.', 'Noch ein Scheit, dann kommt Ulla ans Fenster und wärmt sich die Federn.']) : 'Halt, halt! Sonst schmilzt mir der Schnee vom Dach.'); pose(holz % 3 ? 'daumen' : 'schulterzucken'); },
  regal: () => geh('lesen', .45, .42), treppe: () => geh('schlafen', .88, .4), fenster: () => { hu(); geh('ulla', .14, .335); },
  tisch: () => { streu(.24, .77, 18, '#d9a05b', .8); sag(zufall(['Krümel zählen nicht. Hab ich gerade beschlossen.', 'Hey! Na gut, wir teilen. Du die Krümel, ich den Keks.', 'Psst. Ulla denkt, ich hätte nur einen gegessen.'])); pose('geheimtipp'); },
  sack: () => { pose('gruebelt'); buch('<h2>Onnis Geschenkesack</h2><p>Suchst du etwas für jemanden, den du magst? Für wen soll es sein? Dann wühle ich gleich los.</p><div class="ow-wer">' + WEM.map(([k, t]) => `<a href="/geschenke-generator/?fuer=${k}">${t}</a>`).join('') + '</div><a class="k h" href="/geschenke-generator/">Jemand anderes</a><button class="k" data-t>☕ Onnis eigene Tassen ansehen</button>'); $('[data-t]').onclick = () => tassen(); },
  onni: () => { tipp++; const s = ['Hihi, das kitzelt!', 'Meine Mütze sitzt genau richtig. Ich sehe nämlich mit der Nase.', 'Ulla sagt, ich soll dich schön grüßen.', 'Weißt du, was unter der Mütze ist? Noch ein Keks.', 'Klopf ruhig jeden Tag an. Ich verstecke immer einen neuen Keks.']; sag(s[(tipp - 1) % s.length]); pose(['daumen', 'gruebelt', 'hallo', 'geheimtipp', 'daumen'][(tipp - 1) % 5]); },
  buch: () => folge(tag % 24), sackl: () => sag('Da sind all die Briefe drin, die mir die Leute geschickt haben. Die lese ich im Wichtelwald, einen nach dem anderen.'),
  kerze: () => { if (zDunkel) { zDunkel = 0; sag('Huch, wieder hell! Ich war gerade bei einem Traum mit Keksen.'); } else { zDunkel = 1; streu(.9, .56, 14, '#cfd6e6', .5); sag('Pfffft. Gute Nacht! Schau, wie schön dunkel es ist. Bis morgen.'); } $('#ow-punkte').querySelectorAll('.punkt span')[0].textContent = zDunkel ? 'Kerze anzünden' : 'Kerze auspusten'; },
  schuhe: () => sag(zufall(['Der linke drückt. Oder ist das der rechte?', 'Darin bin ich schon über das ganze Dach gelaufen. Nur einmal bin ich gerutscht.'])),
  streicheln: () => { hu(); streu(.6, .36, 8, '#fff', 1, '🤍'); sag(zufall(['Hu hu! Da hinter dem Flügel, genau da.', 'Weiche Federn sind das halbe Leben. Die andere Hälfte ist Fliegen.', 'Onni sagt, er wird beim Fliegen nicht schwindelig. Er hält aber immer die Mütze fest.']), 'Ulla'); },
  stern: () => { streu(.35, .1, 34, '#fff7d0', 1.3); sag('Das ist der Nordstern. Wer sich verfliegt, schaut hoch. Wünsch dir was!', 'Ulla'); },
  mitfliegen: () => { hu(); sag('Steig auf! Onni sitzt schon vorn.', 'Ulla'); setTimeout(() => { wehen(); geh('flug', .5, .4); }, 900); },
  sternflug: () => { streu(.51, .19, 40, '#fff7d0', 1.6); sag('Er hat zurückgeblinkt! Hast du das gesehen?'); }, weiter: () => { wehen(); geh('oben', .5, .6); },
  dorf: () => { wehen(); geh('dorf', .7, .76); }, heim: () => { wehen(); geh('wald', .5, .84); },
  winken: () => { for (const [x, y] of [[.1, .62], [.28, .62], [.75, .62], [.9, .64], [.55, .6]]) streu(x, y, 5, '#fff', 1.1, zufall(['❤️', '👋', '✨'])); sag(zufall(['Alle winken zurück! Der ganz hinten hat gerade gehüpft.', 'Hörst du das? Sie rufen: Komm bald wieder!', 'Der da links wollte eigentlich nur kurz Holz holen. Jetzt bleibt er.'])); },
  andenken: () => tassen('So ein Flug mit Ulla vergisst man nicht. Die anderen Wichtel haben ihn für dich auf eine Tasse gemalt.'), zeigen: zeig, feder: () => { streu(.62, .58, 50, '#fff', 1); sag('Hoppla! Das war der Schnee vom Ast. Onni stand hoffentlich nicht darunter.', 'Ulla'); } };
const tu = (k) => { if (unterwegs || zug?.[2]) return; TUN[k](); };

// Start erst, wenn der Wald zu sehen ist (geheime Links zeigen eine andere Ansicht)
let los = 0; new IntersectionObserver(([e]) => { zusehen = e.isIntersecting; if (!zusehen || los) return; los = 1; masse(); lade('wald').then((d) => { daten = d; zoom = RUHIG ? 1 : 1.5; fokus = [.56, .7]; richte('wald'); requestAnimationFrame(bild); setTimeout(() => ['stube', 'ulla'].forEach(lade), 900); }); }).observe(B);
})();
