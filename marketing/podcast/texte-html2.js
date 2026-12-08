// node texte-html2.js 14,15 ausgabe.html  -> Lese-Seite für Sprecherfassungen
const fs=require("fs");const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;");
const N=process.argv[2].split(",").map(Number), out=process.argv[3];
let h=`<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Podcast Texte</title><style>body{font-family:Segoe UI,sans-serif;max-width:820px;margin:20px auto;padding:0 16px;background:#fffaf2;color:#222;line-height:1.55}h1{color:#8a1c1c}h2{margin-top:40px;border-top:3px solid #c9a227;padding-top:14px;color:#8a1c1c}.E{margin:8px 0}.O{margin:8px 0 8px 28px;color:#7a3e00;font-weight:600}.U{margin:8px 0 8px 28px;color:#245b7a;font-weight:600}.G{margin:4px 0 4px 28px;color:#888;font-size:.9em;font-style:italic}.ab{background:#f3eadb;padding:10px 14px;border-radius:8px;font-size:.92em;white-space:pre-wrap}</style></head><body><h1>Podcast Langfassungen Türchen ${N.join(", ")}</h1><p>E = Erzähler, <b style="color:#7a3e00">Onni</b>, <b style="color:#245b7a">Ulla</b>, grau = Geräusch.</p>`;
for(const n of N){const t=fs.readFileSync(`folge-${n}/sprecherfassung.md`,"utf8");const q=(t.match(/„(.*?)“/)||[])[1]||"";
 const teile=t.split(/\n## /);const gi=teile.findIndex(x=>x.startsWith("Geschichte"));
 h+=`<h2>Türchen ${n}: ${esc(q)}</h2><p style="color:#777;font-size:.85em">${esc(t.split("\n")[0].replace(/^# /,""))}</p>`;
 for(const z of teile[gi].split("\n").slice(1).filter(x=>x.trim())){
  if(z.startsWith("["))h+=`<div class="G">${esc(z)}</div>`;
  else{const m=z.match(/^([A-Z]+)( \([^)]*\))?: (.*)$/);if(!m){h+=`<div class="E">${esc(z)}</div>`;continue;}
   const r=m[1][0];const name=r==="O"?"Onni":r==="U"?"Ulla":"";h+=`<div class="${r==="O"||r==="U"?r:"E"}">${name?name+(m[2]||"")+": ":""}${esc(m[3])}</div>`;}}
 const rest=teile.slice(gi+1).join("\n## ");if(rest.trim())h+=`<div class="ab">${esc("## "+rest)}</div>`;}
fs.writeFileSync(out,h+"</body></html>");console.log("ok");
