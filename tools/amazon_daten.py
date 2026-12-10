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
RES = ['itemInfo.title', 'images.primary.large', 'offersV2.listings.price', 'browseNodeInfo.websiteSalesRank',
       'offersV2.listings.availability', 'offersV2.listings.isBuyBoxWinner', 'offersV2.listings.dealDetails']  # 10.12.: lieferbar + Rabatt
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
    # 10.12.: Angebot für alle nehmen (Buy-Box zuerst, nie „nur für Prime“); vorher wurde das LETZTE Angebot genommen
    ls = [l for l in it.get('offersV2', {}).get('listings', []) if (l.get('dealDetails') or {}).get('accessType') != 'PRIME_EXCLUSIVE']
    ls.sort(key=lambda l: not l.get('isBuyBoxWinner'))
    l = next((x for x in ls if (x.get('price') or {}).get('money', {}).get('displayAmount')), None)
    if not (img and l):
        return None
    pr = l['price']
    m = pr['money']
    verf = (l.get('availability') or {}).get('type')
    if verf and verf != 'IN_STOCK':
        return None  # ausverkauft/vorbestellbar: heute nicht zeigen; morgen wird neu abgefragt (Toni 10.12.: ausblenden, nicht löschen)
    d = {'asin': it.get('asin'), 'url': it.get('detailPageURL'), 'img': img, 'preis': m['displayAmount'], 'betrag': m.get('amount'),
         'rang': (it.get('browseNodeInfo', {}).get('websiteSalesRank') or {}).get('salesRank') or 10 ** 9,
         'titel': it.get('itemInfo', {}).get('title', {}).get('displayValue', '')}
    sv, basis = pr.get('savings') or {}, pr.get('savingBasis') or {}
    if sv.get('percentage') and sv['percentage'] >= 5 and (basis.get('money') or {}).get('displayAmount'):
        d.update(rabatt=sv['percentage'], statt=basis['money']['displayAmount'], statt_art=basis.get('savingBasisTypeLabel', 'Statt:'))
    return d


def main():
    web = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'website')
    ziel = Path(sys.argv[2]) if len(sys.argv) > 2 else DATEI  # amazon_nacht.py schreibt in seine Arbeitskopie
    such, asins = sammeln(web)
    # Onnis Geschenkefinder (10.12.): alle Ideen mit Suchbegriff, Höchstpreis = „bis … €“ der Idee
    for ij in Path(web).glob('*/ideen.json'):
        for e in json.loads(ij.read_text(encoding='utf-8')):
            if e[2] and not e[10]:
                mx = str(e[4]) if e[4] < 9999 else None
                such.setdefault(schluessel(e[2], mx), (e[2], mx))
    fest = ROOT / 'amazon-fest.json'  # feste ASINs je Suchbegriff (Marketing 08.12.)
    if fest.exists():
        asins |= {v for k, v in json.loads(fest.read_text(encoding='utf-8')).items() if not k.startswith('_')}
    # Hobby-Ideen des Geschenkefinders (425 Hobbys × Vorlagen) – laufen ZULETZT und zählen nicht zum Abbruch:
    # wird das Tageskontingent knapp, fehlen nur Hobby-Bilder, die Ratgeber-Karten bleiben vollständig.
    sys.path.insert(0, str(ROOT))
    from hobbys import HOBBYS, BAUSTEINE
    hobby = {}
    for h in HOBBYS:
        for b in BAUSTEINE.get(h[3], BAUSTEINE['a']):
            q = b[2].replace('{L}', h[0])
            k = schluessel(q, str(b[3]))
            if k not in such:
                hobby.setdefault(k, (q, str(b[3])))
    print(f'{len(such)} Suchbegriffe, {len(hobby)} Hobby-Suchen, {len(asins)} feste ASINs')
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
    hf = hf_folge = 0
    for i, (k, (q, mx)) in enumerate(sorted(hobby.items()), 1):
        if time.time() - tok_zeit > 3000:
            tok, tok_zeit = ca.token(), time.time()
        code, r = ca.post(ca.BASIS + 'searchItems', {'marketplace': ca.MARKT, 'partnerTag': ca.TAG, 'resources': RES, 'keywords': q,
                                                      'itemCount': 3, 'maxPrice': int(mx) * 100}, kopf())
        if code != 200:
            hf += 1
            hf_folge += 1
            if hf_folge >= 25:
                print(f'  Hobby-Suchen nach {i} abgebrochen (25 Fehler in Folge, Code {code})')
                break
        else:
            hf_folge = 0
            kand = [p for p in map(produkt, (r.get('searchResult') or {}).get('items', [])) if p]
            daten['suche'][k] = sorted([p for p in kand if p['betrag'] is None or p['betrag'] <= int(mx)], key=lambda p: p['rang'])
        if i % 200 == 0:
            print(f'  Hobby {i}/{len(hobby)}')
        time.sleep(1.1)
    print(f'Hobby-Suchen: {hf} Fehler')
    if fehler > len(such) * 0.2:
        sys.exit(f'Abbruch: {fehler} Fehler bei {len(such)} Abfragen – alte Datei bleibt.')
    ziel.write_text(json.dumps(daten, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'gespeichert: {ziel}, {len(daten["suche"])} Suchen, {len(daten["asin"])} ASINs, {fehler} Fehler')


if __name__ == '__main__':
    main()
