"""Amazon-Produktdaten für die Produktkarten holen (Marketing, 08.12.).

Liest aus dem fertigen Build (website/) alle Amazon-Ideen-Karten (Suchbegriff data-amazon, ggf. data-max, oder feste ASIN),
fragt die Creators API ab und schreibt amazon-daten.json (nur Produktdaten, KEINE Zugangsdaten).
Ablauf täglich:  python tools/amazon_daten.py website  →  python build.py website  →  prüfen  →  commit + push
Plan/Regeln: marketing/AMAZON-PRODUKTKARTEN.md
"""
import json, re, sys, time, html
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'marketing'))
import creators_api as ca  # noqa: E402

DATEI = ROOT / 'amazon-daten.json'
RES = ['itemInfo.title', 'images.primary.large', 'offersV2.listings.price', 'browseNodeInfo.websiteSalesRank']
KARTE = re.compile(r'<div class="idea(?: [^"]*)?"[^>]*>\n(.*?)\n</div>', re.S)  # nicht „idea-grid“; auch schon angereicherte Karten (data-amazon bleibt im „weitere Modelle“-Link)


def schluessel(q, mx):
    return f'{q}|{mx or ""}'


def sammeln(web):
    such, asins = {}, set()
    for f in Path(web).rglob('index.html'):
        for m in KARTE.finditer(f.read_text(encoding='utf-8')):
            b = m.group(1)
            q = re.search(r'data-amazon="([^"]+)"(?: data-max="(\d+)")?', b)
            if q:
                such[schluessel(html.unescape(q.group(1)), q.group(2))] = (html.unescape(q.group(1)), q.group(2))
            kopf = m.group(0)[:m.group(0).index('>') + 1]
            if 'idea pk' in kopf:
                # schon angereicherte Karte: /dp/-Links zeigen das gefundene Produkt, feste ASIN steht in data-asin
                f = re.search(r'data-asin="(\w{10})"', kopf)
                if f:
                    asins.add(f.group(1))
                continue
            d = re.search(r'amazon\.de/dp/(\w{10})', b)
            if d:
                asins.add(d.group(1))
    return such, asins


def produkt(it):
    img = it.get('images', {}).get('primary', {}).get('large', {}).get('url')
    preis = betrag = None
    for l in it.get('offersV2', {}).get('listings', []):
        m = l.get('price', {}).get('money', {})
        preis, betrag = m.get('displayAmount', preis), m.get('amount', betrag)
    if not (img and preis):
        return None
    return {'asin': it.get('asin'), 'url': it.get('detailPageURL'), 'img': img, 'preis': preis, 'betrag': betrag,
            'rang': (it.get('browseNodeInfo', {}).get('websiteSalesRank') or {}).get('salesRank') or 10 ** 9,
            'titel': it.get('itemInfo', {}).get('title', {}).get('displayValue', '')}


def main():
    web = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'website')
    ziel = Path(sys.argv[2]) if len(sys.argv) > 2 else DATEI  # amazon_nacht.py schreibt in seine Arbeitskopie
    such, asins = sammeln(web)
    fest = ROOT / 'amazon-fest.json'  # feste ASINs je Suchbegriff (Marketing 08.12.)
    if fest.exists():
        asins |= {v for k, v in json.loads(fest.read_text(encoding='utf-8')).items() if not k.startswith('_')}
    print(f'{len(such)} Suchbegriffe, {len(asins)} feste ASINs')
    tok, tok_zeit = ca.token(), time.time()
    kopf = lambda: {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json', 'x-marketplace': ca.MARKT}
    daten = {'stand': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'suche': {}, 'asin': {}}
    fehler = 0
    for i, (k, (q, mx)) in enumerate(sorted(such.items()), 1):
        if time.time() - tok_zeit > 3000:
            tok, tok_zeit = ca.token(), time.time()
        d = {'marketplace': ca.MARKT, 'partnerTag': ca.TAG, 'resources': RES, 'keywords': q, 'itemCount': 3}
        if mx:
            d['maxPrice'] = int(mx) * 100
        code, r = ca.post(ca.BASIS + 'searchItems', d, kopf())
        if code != 200:
            fehler += 1
        else:
            kand = [p for p in map(produkt, (r.get('searchResult') or {}).get('items', [])) if p]
            if mx:
                kand = [p for p in kand if p['betrag'] is None or p['betrag'] <= int(mx)]
            # Relevanz behalten (nur Top 3), darunter nach Verkaufsrang
            daten['suche'][k] = sorted(kand, key=lambda p: p['rang'])
        if i % 50 == 0:
            print(f'  {i}/{len(such)}')
        time.sleep(1.1)
    for i in range(0, len(asins), 10):
        code, r = ca.post(ca.BASIS + 'getItems', {'marketplace': ca.MARKT, 'partnerTag': ca.TAG, 'resources': RES,
                                                   'itemIds': sorted(asins)[i:i + 10], 'itemIdType': 'ASIN'}, kopf())
        if code == 200:
            for it in (r.get('itemsResult') or {}).get('items', []):
                p = produkt(it)
                if p:
                    daten['asin'][p['asin']] = p
        time.sleep(1.1)
    if fehler > len(such) * 0.2:
        sys.exit(f'Abbruch: {fehler} Fehler bei {len(such)} Abfragen – alte Datei bleibt.')
    ziel.write_text(json.dumps(daten, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'gespeichert: {ziel}, {len(daten["suche"])} Suchen, {len(daten["asin"])} ASINs, {fehler} Fehler')


if __name__ == '__main__':
    main()
