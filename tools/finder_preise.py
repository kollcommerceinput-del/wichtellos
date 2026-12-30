"""Nur die Preisspannen-Suchen des Geschenkefinders (ab 50 €) nachholen, ohne den 3-Stunden-Lauf (30.12.).
Aufruf: python tools/finder_preise.py [--alle]   ergänzt amazon-daten.json; ohne --alle nur fehlende Suchen."""
import json, sys, time
from amazon_daten import ROOT, DATEI, ca, schluessel, suchen
sys.path.insert(0, str(ROOT))
from finder_ideen import export
from finder_teuer import SPANNEN


def main():
    daten = json.loads(DATEI.read_text(encoding='utf-8'))
    keys = {}
    for e in export():
        if e[2] and not e[10] and 'gutschein' not in e[0].lower():
            for bis in e[12]:
                if bis in SPANNEN:
                    sp = f'{SPANNEN[bis]}-{bis if bis < 9999 else ""}'
                    keys[schluessel(e[2], sp)] = (e[2], sp)
    offen = [k for k in keys if '--alle' in sys.argv or k not in daten['suche']]
    print(len(keys), 'Suchen,', len(offen), 'offen', flush=True)
    tok, fehler, leer = ca.token(), 0, 0
    for n, k in enumerate(offen, 1):
        kand = suchen(tok, *keys[k])
        if kand is None:
            fehler += 1
        else:
            daten['suche'][k] = kand
            leer += not kand
        if n % 50 == 0 or n == len(offen):
            DATEI.write_text(json.dumps(daten, ensure_ascii=False, indent=0), encoding='utf-8')
            print(f'{n}/{len(offen)}, {fehler} Fehler, {leer} ohne Treffer', flush=True)
        time.sleep(1.1)


main()
