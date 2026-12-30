"""Amazon-Produktdaten für die Produktkarten holen (Marketing, 08.12.).

Liest aus dem fertigen Build (website/) alle Amazon-Ideen-Karten (Suchbegriff data-amazon, ggf. data-max, oder feste ASIN),
fragt die Creators API ab und schreibt amazon-daten.json (nur Produktdaten, KEINE Zugangsdaten).
Ablauf täglich:  python tools/amazon_daten.py website  →  python build.py website  →  prüfen  →  commit + push
Plan/Regeln: marketing/AMAZON-PRODUKTKARTEN.md

Zwei Arten (wichtellos 13.12., Toni „ok ja“ – der volle Lauf dauerte 3 Std.):
  python tools/amazon_daten.py WEB ZIEL            → VOLL: alle Suchen neu (~6.400 Abfragen, ~3 Std.), 1× pro Woche
  python tools/amazon_daten.py WEB ZIEL --preise   → PREISE: nur die Produkte, die auf der Website stehen, gebündelt zu je 10
                                                     (getItems, ~500 Abfragen, ~15 Min.); braucht eine vorhandene ZIEL-Datei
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


def genutzte_asins(web):
    """Alle ASINs, die im fertigen Build wirklich zu sehen sind (Karten, Geschenkefinder-JSON)."""
    a = set()
    for f in list(Path(web).rglob('*.html')) + list(Path(web).rglob('*.json')):
        t = f.read_text(encoding='utf-8', errors='ignore')
        a |= set(re.findall(r'amazon\.de/dp/(\w{10})', t)) | set(re.findall(r'data-asin="(\w{10})"', t))
    return a


def nur_preise(web, ziel):
    """Schnell-Lauf: Preise/Lieferbarkeit der genutzten Produkte frisch holen. Listen behalten NUR frisch geprüfte Produkte,
    damit nie ein alter Preis mit neuem Stand erscheint; ausverkaufte fallen weg (Karte ohne Produkt bis zur nächsten Wochensuche)."""
    alt = json.loads(ziel.read_text(encoding='utf-8'))
    asins = genutzte_asins(web) | set(alt.get('asin', {}))
    fest = ROOT / 'amazon-fest.json'
    if fest.exists():
        asins |= {v for k, v in json.loads(fest.read_text(encoding='utf-8')).items() if not k.startswith('_')}
    print(f'{len(asins)} genutzte ASINs, {(len(asins) + 9) // 10} Abfragen')
    tok, tok_zeit = ca.token(), time.time()
    neu, fehler, liste = {}, 0, sorted(asins)
    for i in range(0, len(liste), 10):
        if time.time() - tok_zeit > 3000:
            tok, tok_zeit = ca.token(), time.time()
        kopf = {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json', 'x-marketplace': ca.MARKT}
        code, r = ca.post(ca.BASIS + 'getItems', {'marketplace': ca.MARKT, 'partnerTag': ca.TAG, 'resources': RES,
                                                   'itemIds': liste[i:i + 10], 'itemIdType': 'ASIN'}, kopf)
        if code != 200:
            fehler += 1
        else:
            for it in (r.get('itemsResult') or {}).get('items', []):
                p = produkt(it)
                if p:
                    neu[p['asin']] = p
        if (i // 10) % 100 == 99:
            print(f'  {i + 10}/{len(liste)}')
        time.sleep(1.1)
    abfragen = (len(liste) + 9) // 10
    if fehler > abfragen * 0.2:
        sys.exit(f'Abbruch: {fehler} Fehler bei {abfragen} Abfragen – alte Datei bleibt.')
    daten = {'stand': datetime.now(timezone.utc).isoformat(timespec='seconds'),
             'suche_stand': alt.get('suche_stand') or alt['stand'], 'suche': {}, 'asin': {}}
    for k, v in alt['suche'].items():
        daten['suche'][k] = [dict(neu[p['asin']], rang=neu[p['asin']]['rang']) for p in v if p['asin'] in neu]
    daten['asin'] = {a: neu[a] for a in alt.get('asin', {}) if a in neu}
    for a in asins:  # feste ASINs aus amazon-fest.json, die noch nicht drin waren
        if a in neu and a not in daten['asin'] and not any(a == p['asin'] for v in daten['suche'].values() for p in v):
            daten['asin'][a] = neu[a]
    # Nachfüllen (Marketing 18.12., Toni: „muss automatischer laufen“): nur die Suchen neu, die heute ein Produkt verloren haben
    # (ausverkauft/weg), statt 3 Std. alles. Höchstens 1.500 Suchen (~30 Min.), Rest beim nächsten Mal/Wochensuche.
    # 30.12.: zuerst Suchen, die gar kein Produkt mehr haben (sonst fehlt dort Bild und Preis)
    luecken = [k for k, v in alt['suche'].items() if len(daten['suche'].get(k, [])) < len(v)]
    luecken = sorted(luecken, key=lambda k: bool(daten['suche'].get(k)))[:1500]
    nf = nf_fehler = 0
    for k in luecken:
        if time.time() - tok_zeit > 3000:
            tok, tok_zeit = ca.token(), time.time()
        q, _, mx = k.rpartition('|')
        kand = suchen(tok, q, mx or None)
        if kand is None:
            nf_fehler += 1
            if nf_fehler >= 25:
                print('  Nachfüllen abgebrochen (25 Fehler)')
                break
            continue
        if len(kand) >= len(daten['suche'].get(k, [])):
            daten['suche'][k] = kand
            nf += 1
        time.sleep(1.1)
    ziel.write_text(json.dumps(daten, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'gespeichert (Preise): {ziel}, {len(neu)} Produkte frisch, {len(liste) - len(neu)} weg/ausverkauft, {fehler} Fehler, '
          f'nachgefüllt {nf} von {len(luecken)} Suchen')


def spanne(mx):
    """„50“ → (0, 50), „200-500“ → (200, 500), „500-“ → (500, None), leer → (0, None). Preisspannen seit 30.12. (Geschenkefinder)."""
    von, strich, bis = (mx or '').rpartition('-')
    return (int(von or 0), int(bis) if bis else None)


def suchen(tok, q, mx):
    """Eine Suche: Top 3 (Preisspanne: Top 5), nur lieferbar, Preisgrenzen, sortiert nach Verkaufsrang. None bei Fehler."""
    mn, mx = spanne(mx)
    d = {'marketplace': ca.MARKT, 'partnerTag': ca.TAG, 'resources': RES, 'keywords': q, 'itemCount': 5 if mn else 3}
    if mx:
        d['maxPrice'] = mx * 100
    if mn:
        d['minPrice'] = mn * 100
    code, r = ca.post(ca.BASIS + 'searchItems', d, {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json',
                                                     'x-marketplace': ca.MARKT})
    if code != 200:
        return None
    kand = [p for p in map(produkt, (r.get('searchResult') or {}).get('items', [])) if p]
    if mx:
        kand = [p for p in kand if p['betrag'] is None or p['betrag'] <= mx]
    if mn:
        kand = [p for p in kand if p['betrag'] and p['betrag'] >= mn]
    return sorted(kand, key=lambda p: p['rang'])


def main():
    web = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'website')
    ziel = Path(sys.argv[2]) if len(sys.argv) > 2 else DATEI  # amazon_nacht.py schreibt in seine Arbeitskopie
    if '--preise' in sys.argv:
        return nur_preise(web, ziel)
    such, asins = sammeln(web)
    sys.path.insert(0, str(ROOT))
    from finder_teuer import SPANNEN
    # Onnis Geschenkefinder (10.12.): alle Ideen mit Suchbegriff, Höchstpreis = „bis … €“ der Idee
    for ij in Path(web).glob('*/ideen.json'):
        for e in json.loads(ij.read_text(encoding='utf-8')):
            if e[2] and not e[10]:
                for bis in (e[12] if len(e) > 12 else []):  # große Budgets: eigene Suche je Preisspanne (30.12.)
                    if bis in SPANNEN:
                        sp = f'{SPANNEN[bis]}-{bis if bis < 9999 else ""}'
                        such.setdefault(schluessel(e[2], sp), (e[2], sp))
                if e[4] in SPANNEN and len(e) > 12:
                    continue
                mx = str(e[4]) if e[4] < 9999 else None
                such.setdefault(schluessel(e[2], mx), (e[2], mx))
    sys.path.insert(0, str(ROOT))
    from berater_ideen import ideen as berater_ideen  # /was-schenke-ich/ (28.12.)
    for i in berater_ideen():
        such.setdefault(schluessel(i['q'], str(i['b'])), (i['q'], str(i['b'])))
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
    jetzt = datetime.now(timezone.utc).isoformat(timespec='seconds')
    daten = {'stand': jetzt, 'suche_stand': jetzt, 'suche': {}, 'asin': {}}
    fehler = 0
    for i, (k, (q, mx)) in enumerate(sorted(such.items()), 1):
        if time.time() - tok_zeit > 3000:
            tok, tok_zeit = ca.token(), time.time()
        kand = suchen(tok, q, mx)  # Relevanz behalten (nur Top 3), darunter nach Verkaufsrang
        if kand is None:
            fehler += 1
        else:
            daten['suche'][k] = kand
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
