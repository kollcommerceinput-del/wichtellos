import sys, re, time, json, html
sys.path.insert(0, r'G:\wichtellos\marketing')
import creators_api as ca
SRC = r'G:\wichtellos\website\wichtel-zubehoer\index.html'
OUT = sys.argv[1]
s = open(SRC, encoding='utf-8').read()
a = s.find('<h2 id="tuer-haus">'); b = s.find('<h2 id="themen-sets">')
teil = s[a:b]
tok = ca.token()
def suche(begriff):
    kopf = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "x-marketplace": ca.MARKT}
    d = {"marketplace": ca.MARKT, "partnerTag": ca.TAG, "resources": ca.RESSOURCEN+["browseNodeInfo.websiteSalesRank"], "keywords": begriff, "itemCount": 3}
    code, r = ca.post(ca.BASIS + "searchItems", d, kopf)
    if code != 200: return None
    best=None
    for it in (r.get("searchResult") or {}).get("items", []):
        img = it.get("images", {}).get("primary", {}).get("medium", {}).get("url")
        preis = None
        for l in it.get("offersV2", {}).get("listings", []):
            preis = l.get("price", {}).get("money", {}).get("displayAmount", preis)
        rang = (it.get("browseNodeInfo", {}).get("websiteSalesRank") or {}).get("salesRank") or 10**9
        if img and preis and it.get("asin") not in genutzt and (best is None or rang < best["rang"]):
            best = dict(img=img, preis=preis, rang=rang, url=it.get("detailPageURL"), titel=it.get("itemInfo", {}).get("title", {}).get("displayValue", ""))
    if best: genutzt.add(best['url'].split('/dp/')[1][:10])
    return best
stand = time.strftime('%d.%m.%Y, %H:%M')
log = []
karten = []
genutzt = set()
def karte(m):
    blk = m.group(0)
    h3 = re.search(r'<h3>(.*?)</h3>', blk).group(1)
    p = re.search(r'<p>(.*?)</p>', blk).group(1)
    begr = re.search(r'data-amazon="([^"]+)"', blk)
    asin = re.search(r'/dp/(B0\w+)', blk)
    begriff = html.unescape(begr.group(1)) if begr else html.unescape(h3)
    r = suche(begriff); time.sleep(1.1)
    log.append((h3, r and r['rang']))
    if not r: return blk
    t = html.escape(r['titel'][:70] + ('…' if len(r['titel']) > 70 else ''))
    karten.append((r['rang'], h3, r))
    badge = ''
    return f'''<!--rang:{r['rang']}--><div class="idea pk">{badge}
  <a class="pk-bild" href="{r['url']}" rel="sponsored nofollow noopener" target="_blank"><img src="{r['img']}" alt="{t}" loading="lazy"></a>
  <h3>{h3}</h3>
  <p>{p}</p>
  <p class="pk-titel">{t}</p>
  <p class="pk-preis">{r['preis']}<span>inkl. MwSt., Stand {stand}*</span></p>
  <a class="pk-knopf" href="{r['url']}" rel="sponsored nofollow noopener" target="_blank">Bei Amazon ansehen*</a>
</div>'''
neu = re.sub(r'<div class="idea">.*?\n</div>', karte, teil, flags=re.S)
def sortiere(m):
    teile = re.findall(r'(?:<!--rang:\d+-->)?<div class="idea[ "].*?\n</div>', m.group(1), flags=re.S)
    def rang(t):
        x = re.match(r'<!--rang:(\d+)-->', t)
        return int(x.group(1)) if x else 10**10
    return '<div class="idea-grid">\n' + '\n'.join(sorted(teile, key=rang)) + '\n</div>\n'
neu = re.sub(r'<div class="idea-grid">\n(.*?)\n</div>\n(?=\s*(<h2|$))', sortiere, neu, flags=re.S)
top = sorted(karten, key=lambda k: k[0])[:4]
box = ('<h2 id="bestseller">Am häufigsten gekauft</h2><p>Gut bewertet und oft gekauft: die beliebtesten Teile aus dieser Liste.</p><div class="idea-grid">'
  + ''.join(f'<div class="idea pk"><span class="pk-top">Bestseller</span><a class="pk-bild" href="{r["url"]}" rel="sponsored nofollow noopener" target="_blank"><img src="{r["img"]}" alt="" loading="lazy"></a><h3>{h}</h3><p class="pk-preis">{r["preis"]}<span>inkl. MwSt., Stand {stand}*</span></p><a class="pk-knopf" href="{r["url"]}" rel="sponsored nofollow noopener" target="_blank">Bei Amazon ansehen*</a></div>' for _, h, r in top)
  + '</div>\n')

css = '''<style>
.idea.pk{display:flex;flex-direction:column}
.pk-bild{display:flex;align-items:center;justify-content:center;background:#fff;border-radius:12px;height:170px;margin-bottom:.6rem}
.pk-bild img{max-height:150px;max-width:90%;object-fit:contain}
.pk-titel{font-size:.8rem;color:#6b6b6b;margin:.2rem 0}
.pk-preis{font-size:1.35rem;font-weight:700;color:#c62828;margin:.3rem 0 .6rem}
.pk-preis span{display:block;font-size:.7rem;font-weight:400;color:#777}
.pk-knopf{margin-top:auto;display:block;text-align:center;background:#c62828;color:#fff!important;border-radius:999px;padding:.55rem 1rem;text-decoration:none;font-weight:600}
.pk-top{align-self:flex-start;background:#1D3B2C;color:#fff;font-size:.72rem;font-weight:700;padding:.15rem .55rem;border-radius:999px;margin-bottom:.4rem}
.pk-hinweis{background:#fff7d6;border:2px dashed #e0b400;padding:.6rem 1rem;border-radius:10px;font-size:.9rem}
</style>'''
hinweis = '<p class="pk-hinweis"><b>VORSCHAU (nicht online):</b> In den ersten drei Abschnitten stehen die meistgekauften Produkte jeweils oben (sortiert nach Amazon-Verkaufsrang, ohne Hinweis auf der Seite). Der Rest der Seite ist unverändert.</p>'
s2 = s[:a] + hinweis + neu + s[b:]
s2 = s2.replace('</head>', css + '</head>')
open(OUT, 'w', encoding='utf-8').write(s2)
print(json.dumps(log, ensure_ascii=False))
