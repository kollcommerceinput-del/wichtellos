import re, sys, json, html
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
W = Path(sys.argv[1])
def toks(s):
    s = s.lower().replace('ä','a').replace('ö','o').replace('ü','u').replace('ß','ss')
    return [t for t in re.findall(r'[a-z0-9]{4,}', s)]
alle=[]
for f in sorted(W.glob('*/index.html')) + [W/'index.html']:
    t=f.read_text(encoding='utf-8')
    for m in re.finditer(r'<!--r:(\d+)--><div class="idea pk"[^>]*>(.*?)</div>', t, re.S):
        b=m.group(2)
        g=lambda p:(re.search(p,b,re.S) or [None,''])[1]
        name=html.unescape(re.sub(r'^\d+\.\s*','',g(r'<h3>(.*?)</h3>')))
        titel=html.unescape(g(r'class="pk-titel">(.*?)</p>'))
        tt=' '.join(toks(titel))
        nt=toks(re.sub(r'\(.*?\)','',name))
        # Treffer: Namenswort (oder sein 5er-Anfang) kommt im Titel vor
        hit=[w for w in nt if w in tt or (len(w)>=6 and w[:5] in tt) or (len(w)>=8 and w[-6:] in tt)]
        alle.append((f.parent.name, name, titel, g(r'/dp/([A-Z0-9]{10})'), bool(hit) or not nt))
fl=[a for a in alle if not a[4]]
print(len(alle),'Karten,',len(fl),'ohne Wort-Treffer')
for a in fl: print(f"{a[0][:28]:28} | {a[1][:38]:38} | {a[2][:75]} | {a[3]}")
