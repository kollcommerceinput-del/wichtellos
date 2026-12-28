"""Onnis Geschenk-Berater /was-schenke-ich/ (Toni 28.12.: „was schenke ich wem zu welchem Anlass“, „mach weiter“).
Ideen stehen in berater-ideen.txt (Budget|wer|anlass|Name|Amazon-Suche|Onni-Satz). Hier: Kürzel, Personen, Anlässe, Aussortiertes.
Genutzt von build.py (berater_page) und tools/amazon_daten.py (Wochensuche)."""
import re
from pathlib import Path

K={'W':'frau mama oma','M':'mann papa opa','E':'frau mama oma mann papa opa','X':'frau mama oma mann papa opa kol nach','K':'k1 k2','S':'geb danke mutt vat absch'}
WER=[('frau','Frau oder Freundin','🌷'),('mann','Mann oder Freund','🧢'),('mama','Mama','💐'),('papa','Papa','🔧'),('oma','Oma','🧶'),('opa','Opa','🎩'),('paar','Paar oder Familie','💞'),('babyk','Baby','🍼'),('k1','Kind, 3 bis 6','🧸'),('k2','Kind, 7 bis 11','🚲'),('teen','Teenager','🎧'),('kol','Kollegin oder Kollege','☕'),('lehr','Lehrerin, Erzieher','🍎'),('nach','Nachbarn','🏡')]
ANL=[('geb','Geburtstag','🎂'),('danke','Danke','🙏'),('bess','Gute Besserung','🩹'),('val','Valentinstag','❤️'),('ost','Ostern','🐣'),('mutt','Muttertag','💐'),('vat','Vatertag','👔'),('komm','Kommunion, Konfirmation','🕯️'),('hoch','Hochzeit','💍'),('baby','Geburt','👶'),('taufe','Taufe','🕊️'),('schule','Einschulung','🎒'),('einzug','Einzug','🏠'),('rente','Ruhestand','🌴'),('absch','Abschied','👋')]
G=lambda s:s.split()
GUELTIG={'frau':G('geb danke bess val ost einzug rente absch'),'mann':G('geb danke bess val ost einzug rente absch'),'mama':G('geb mutt danke bess ost einzug rente'),'papa':G('geb vat danke bess ost einzug rente'),'oma':G('geb mutt danke bess ost rente'),'opa':G('geb vat danke bess ost rente'),'paar':G('hoch einzug danke ost'),'babyk':G('baby taufe geb'),'k1':G('geb schule ost bess'),'k2':G('geb komm ost bess'),'teen':G('geb komm ost bess'),'kol':G('geb danke absch rente bess ost'),'lehr':G('danke absch'),'nach':G('danke einzug geb bess ost')}
BUDGETS = [10, 20, 30, 50]
# Von Hand geprüft und unpassend (28.12.): diese Produkte nie im Berater zeigen
WEG = set("""B0FLJSP8QR B0CS4M2V1C B0GWT347WY B087MQ4DLX B0DX1XTF1V B0CWLLWZT2 B0BQ3SBRBK B0D7HSW3WN B0H23FK271 B0H2Z3KMMV B0G5FCXKT6 B0GZ3QD3NT B07L1832TZ B0CYSSYLMW B0GCN6JZD1 B0G4RCJYM5 B0H6PSCY3R B0G7F6KV75 B07958XSQG B0DPW6QWCD B0CCV8XS38 B0CTH64J9V B0GTPZQKKY B0GC2GHP3T B07V57ZBW2 B08SLNW4M2""".split())
_SAISON = re.compile(r'weihnacht|nikolaus|advent|xmas|christmas', re.I)
_LEER = {'geschenk', 'geschenke', 'schön', 'danke'}


def ideen():
    auf = lambda s: sorted({x for t in s.split() for x in K.get(t, t).split()})
    aus = []
    for z in (Path(__file__).parent / 'berater-ideen.txt').read_text(encoding='utf-8').splitlines():
        if z.strip() and z[0] != '#':
            b, w, a, n, q, t = z.split('|')
            aus.append(dict(b=int(b), w=auf(w), a=auf(a), n=n, q=q, t=t))
    return aus


def produkt(ad, i):
    """Erstes passendes Produkt: Titel muss ein Suchwort enthalten, nichts Weihnachtliches, nichts Aussortiertes."""
    worte = [w[:max(4, len(w) - 2)] for w in re.findall(r'\w{4,}', i['q'].lower()) if w not in _LEER]
    for p in ad['suche'].get(f"{i['q']}|{i['b']}", []):
        if (p.get('img') and p.get('preis') and p['asin'] not in WEG and not _SAISON.search(p['titel'])
                and any(w in p['titel'].lower() for w in worte)):
            return p
    return None
