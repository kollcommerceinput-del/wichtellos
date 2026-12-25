"""Amazon Creators API (amazon.de) – Produktsuche fuer Storefront-Listen.

Zugangsdaten: marketing/creators-api.csv (git-ignoriert, nie ausgeben).
Aufruf:
  python creators_api.py test
  python creators_api.py suche "Wichtelgeschenk unter 10 Euro" [anzahl]
  python creators_api.py asin B0XXXXXXX B0YYYYYYY
"""
import csv, json, sys, time, urllib.request, urllib.error
from pathlib import Path

CSV = Path(__file__).with_name("creators-api.csv")
TAG = "wichtellos-21"
MARKT = "www.amazon.de"
BASIS = "https://creatorsapi.amazon/catalog/v1/"
TOKEN_URLS = ["https://api.amazon.co.uk/auth/o2/token", "https://api.amazon.com/auth/o2/token"]
RESSOURCEN = ["itemInfo.title", "images.primary.medium", "offersV2.listings.price",
              "offersV2.listings.availability"]


def zugang():
    with CSV.open(encoding="utf-8-sig") as f:
        z = next(csv.DictReader(f))
    return z["Credential Id"].strip(), z["Secret"].strip()


def post(url, daten, kopf):
    """Kurzer Netz-Aussetzer (24. + 25.12.: Lauf abgebrochen) wird bis zu 10x wiederholt, zusammen rund 7 Minuten."""
    for versuch in range(10):
        try:
            return _post(url, daten, kopf)
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if versuch == 9:
                raise
            time.sleep(min(60, 5 * 2 ** versuch))


def _post(url, daten, kopf):
    req = urllib.request.Request(url, json.dumps(daten).encode(), kopf, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        text = e.read().decode(errors="replace")
        try:
            return e.code, json.loads(text)
        except ValueError:
            return e.code, {"roh": text[:500]}


def token():
    cid, sec = zugang()
    body = {"grant_type": "client_credentials", "client_id": cid,
            "client_secret": sec, "scope": "creatorsapi::default"}
    fehler = []
    for url in TOKEN_URLS:
        code, antwort = post(url, body, {"Content-Type": "application/json"})
        if code == 200 and "access_token" in antwort:
            return antwort["access_token"]
        fehler.append(f"{url}: {code} {antwort.get('error', '')} {antwort.get('error_description', '')}")
    sys.exit("Token fehlgeschlagen:\n" + "\n".join(fehler))


def api(pfad, daten):
    kopf = {"Authorization": f"Bearer {token()}", "Content-Type": "application/json",
            "x-marketplace": MARKT}
    daten = {"marketplace": MARKT, "partnerTag": TAG, "resources": RESSOURCEN, **daten}
    return post(BASIS + pfad, daten, kopf)


def zeigen(code, antwort):
    if code != 200:
        print("Fehler", code, json.dumps(antwort, ensure_ascii=False)[:800])
        return
    res = antwort.get("searchResult") or antwort.get("itemsResult") or antwort
    for it in res.get("items", []):
        titel = it.get("itemInfo", {}).get("title", {}).get("displayValue", "?")
        preis = "?"
        for l in it.get("offersV2", {}).get("listings", []):
            preis = l.get("price", {}).get("money", {}).get("displayAmount", preis)
        print(f"{it.get('asin')} | {preis} | {titel[:90]}\n   {it.get('detailPageURL', '')}")


if __name__ == "__main__":
    befehl = sys.argv[1] if len(sys.argv) > 1 else "test"
    if befehl == "test":
        token()
        print("Token ok")
        zeigen(*api("searchItems", {"keywords": "Wichtelgeschenk", "itemCount": 3}))
    elif befehl == "suche":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        zeigen(*api("searchItems", {"keywords": sys.argv[2], "itemCount": n}))
    elif befehl == "asin":
        zeigen(*api("getItems", {"itemIds": sys.argv[2:], "itemIdType": "ASIN"}))
