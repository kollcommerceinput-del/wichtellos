# Probe „Onni-Geschichten zum Ausdrucken“ (Toni 01.12.): je Türchen Geschichtenseite + Ausmalseite, A4 mit Lochrand.
# Text 1:1 aus marketing/podcast/folge-NN/sprecherfassung.md (nur Sprecher-Kürzel und Geräusch-Hinweise entfernt).
# Aufruf: python bau.py 2  → probe.html ; danach node render.js
import html
import re
import sys
from pathlib import Path

HIER = Path(__file__).parent
ROOT = HIER.parents[2]
TITEL = ['Onni zieht ein', 'Onni und das Kuscheltier', 'Onni und der Keks', 'Onnis Waschtag', 'Onni im Sockenkorb',
         'Onni und der Nikolaus', 'Ein Lied für Onni', 'Onni und der Spiegel-Wichtel', 'Onni, der Baumeister',
         'Onni und die Mandarinen-Gesichter', 'Onni und das Licht im Kühlschrank', 'Onni und der Nordstern',
         'Onni und das Lichterfest', 'Onni im Schuhchaos', 'Onni und der Wunschzettel', 'Onni hat Schnupfen',
         'Onni und die Klopapier-Girlande', 'Onni hält sein Versprechen', 'Onni und die Mehlwolke',
         'Onni packt ein Geschenk ein', 'Eine Feder von Ulla', 'Onni und der Kakao-Bart', 'Onni sagt allen Gute Nacht',
         'Onni fliegt nach Hause']

CSS = '''@font-face{font-family:Fredoka;src:url(../../../assets/fonts/fredoka-latin-600-normal.woff2)}
@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#111}
.s{width:210mm;height:297mm;padding:14mm 16mm 16mm 28mm;position:relative;page-break-after:always;display:flex;flex-direction:column;overflow:hidden}
.loch{position:absolute;left:8mm;width:6mm;height:6mm;border:.4mm dashed #999;border-radius:50%}.l1{top:90mm}.l2{top:170mm}
.rand{position:absolute;left:19mm;top:10mm;bottom:10mm;border-left:.3mm dotted #bbb}
.kopf{display:flex;align-items:center;gap:6mm;font-family:Fredoka,sans-serif;margin-bottom:5mm}
.nr{font-size:16mm;width:24mm;height:24mm;border:.8mm solid #111;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none}
.kopf small{font-size:5mm;color:#555}.kopf h1{font-size:9mm;margin:1mm 0 0;line-height:1.1}
.text{font-family:Georgia,"Times New Roman",serif;font-size:4.05mm;line-height:1.5;text-align:left;hyphens:auto}
.text p{margin:0 0 2.2mm}.text p.o{padding-left:5mm;font-style:italic}
.text p.ende{margin-top:4mm;font-family:Fredoka,sans-serif;font-style:normal;font-size:4.6mm;padding-left:0}
.bild img{display:block;margin:4mm auto 0;width:100%;height:215mm;object-fit:contain}
.bild .satz{margin:4mm 0 0;font-family:Fredoka,sans-serif;font-size:5.2mm;text-align:center}
.fuss{position:absolute;bottom:6mm;left:28mm;right:16mm;display:flex;justify-content:space-between;align-items:center;font-family:Fredoka,sans-serif;font-size:3.2mm;color:#777}
.fuss .fr{display:flex;align-items:center;gap:3mm;font-size:4mm;color:#333}.fuss img{width:10mm;height:10mm}'''

LOCH = '<div class="rand"></div><div class="loch l1"></div><div class="loch l2"></div>'


def text_absaetze(nr):
    roh = (ROOT / 'marketing' / 'podcast' / f'folge-{nr:02d}' / 'sprecherfassung.md').read_text(encoding='utf-8')
    teil = roh.split('## Geschichte', 1)[1]
    out = []
    for z in teil.splitlines():
        z = z.strip()
        if not z or z.startswith('['):
            continue
        m = re.match(r'^([EO]):\s*(.*)$', z)
        if not m:
            continue
        wer, satz = m.groups()
        if wer == 'E' and satz.lower().startswith('türchen'):
            continue  # Titelzeile steht schon im Kopf
        out.append((wer, satz))
    return out


def fuss(seite):
    return (f'<div class="fuss"><span>Text mit Hilfe von KI erstellt · Alle Folgen zum Hören: <b>wichtellos.de</b></span>'
            f'<span class="fr">{seite}<img src="../probe/qr-onni.svg" alt=""></span></div>')


def kopf(nr):
    return (f'<div class="kopf"><div class="nr">{nr}</div><div><small>Türchen {nr}</small>'
            f'<h1>{html.escape(TITEL[nr - 1])}</h1></div></div>')


def geschichte(nr):
    abs_ = text_absaetze(nr)
    ps = []
    for wer, satz in abs_:
        s = html.escape(satz)
        if wer == 'O':
            ps.append(f'<p class="o">„{s}“</p>')
        elif satz.startswith('Dann schlief Onni ein'):
            ps.append(f'<p class="ende">{s} 🌙</p>')
        else:
            ps.append(f'<p>{s}</p>')
    # Text auf zwei Seiten verteilen: Seite 1 hat den Kopf, darum etwas weniger Text (ca. 45 %)
    ges = sum(len(s) for _, s in abs_)
    lauf, cut = 0, len(ps)
    for i, (_, s) in enumerate(abs_):
        lauf += len(s)
        if lauf > ges * 0.47:
            cut = i + 1
            break
    s1 = f'<section class="s">{LOCH}{kopf(nr)}<div class="text">{"".join(ps[:cut])}</div>{fuss("1/2")}</section>'
    s2 = f'<section class="s">{LOCH}<div class="text">{"".join(ps[cut:])}</div>{fuss("2/2")}</section>'
    return s1 + s2


def ausmal(nr):
    return (f'<section class="s bild">{LOCH}{kopf(nr)}<img src="../probe/ausmal-{nr:02d}-druck.png" alt="">'
            f'<p class="satz">Male das Bild aus!</p>{fuss("")}</section>')


QUELLE = ROOT / 'marketing' / 'reel' / 'onni-neu' / 'Onnis-Adventskalender-Folgen-01-24.md'
TITEL_BUCH = list(TITEL)
TITEL_BUCH[3] = 'Waschtag bei Onni'  # wie Ausmalbuch (Toni 22.11.: kein „____s Waschtag“)


def luecke(t):
    # Mitmach-Buch (Toni 01.12.): überall Namenslücke statt „Onni“ – die Eltern setzen den Namen ihres Wichtels ein
    t = html.escape(t)
    t = re.sub(r'Onnis\b', '<span class="luecke"></span>s', t)
    return t.replace('Onni', '<span class="luecke"></span>')


# Türchen 8: Spiegel-Pointe „INNO“ passt nur zu Onni – im Heft schreiben die Kinder den Namen ihres Wichtels rückwärts (§R§ = Rückwärts-Lücke)
HEFT_ERSATZ = {8: [
    ('Im Zwillingsfenster stand: INNO!', 'Im Zwillingsfenster stand sein Name, aber verkehrt herum: §R§!'),
    ('„Inno?“, kicherte er.', '„§R§?“, kicherte er.'),
    ('„Hallo, ich bin INNO!', '„Hallo, ich bin §R§!'),
]}
HEFT_TIPP = {8: '✏️ Tipp: In die gestrichelten Lücken schreibt ihr den Namen eures Wichtels rückwärts, wie im Spiegel!'}


ENDFASSUNG = HIER / 'endfassung'  # Endfassungen aus dem gerenderten Video (Video-Bauen 19.12.), haben Vorrang


def kurztext(nr):
    ef = ENDFASSUNG / f'geschichte-{nr:02d}.txt'
    if ef.exists():
        teil = ef.read_text(encoding='utf-8')
    else:
        roh = QUELLE.read_text(encoding='utf-8')
        teil = re.split(r'^## Folge ', roh, flags=re.M)[nr].split('\n', 1)[1]
    for a, b in HEFT_ERSATZ.get(nr, []):
        assert a in teil, a
        teil = teil.replace(a, b)
    return [z.strip() for z in teil.split('\n\n') if z.strip()]


def mitmach(nr):
    k = (f'<div class="kopf"><div class="nr">{nr}</div><div><small>Türchen {nr}</small>'
         f'<h1>{luecke(TITEL_BUCH[nr - 1])}</h1></div></div>')
    txt = ''.join(f'<p>{luecke(a)}</p>' for a in kurztext(nr)).replace('§R§', '<span class="luecke rueck"></span>')
    if nr in HEFT_TIPP:
        txt += f'<p class="tipp">{html.escape(HEFT_TIPP[nr])}</p>'
    absaetze = kurztext(nr)
    if sum(len(a) for a in absaetze) > 2000:  # langer Text (Türchen 24): auf zwei Textseiten verteilen
        ges, lauf, cut = sum(len(a) for a in absaetze), 0, len(absaetze)
        for i, a in enumerate(absaetze):
            lauf += len(a)
            if lauf > ges * 0.47:
                cut = i + 1
                break
        t1 = ''.join(f'<p>{luecke(a)}</p>' for a in absaetze[:cut])
        t2 = ''.join(f'<p>{luecke(a)}</p>' for a in absaetze[cut:])
        s1 = (f'<section class="s mm">{LOCH}{k}<div class="text">{t1}</div>{fuss("1/2")}</section>'
              f'<section class="s mm">{LOCH}<div class="text">{t2}</div>{fuss("2/2")}</section>')
    else:
        eng = ' eng' if sum(len(a) for a in absaetze) > 1500 else ''  # knapp zu lang: etwas kleinere Schrift
        s1 = f'<section class="s mm{eng}">{LOCH}{k}<div class="text">{txt}</div>{fuss("")}</section>'
    s2 = (f'<section class="s bild">{LOCH}{k}<img src="../probe/ausmal-{nr:02d}-druck.png" alt="">'
          f'<p class="satz">Male das Bild aus!</p>{fuss("")}</section>')
    return s1 + s2


CSS += '''.luecke{display:inline-block;width:20mm;border-bottom:.45mm solid #111;margin:0 .8mm;vertical-align:-.6mm}
.kopf h1 .luecke{width:30mm}.luecke.rueck{width:26mm;border-bottom-style:dashed}.mm .text p.tipp{margin-top:4mm;font-family:Fredoka,sans-serif;font-size:4.2mm;color:#333}.mm .text{font-size:4.25mm;line-height:1.5}.mm .text p{margin:0 0 2.1mm}
.mm.eng .text{font-size:3.9mm;line-height:1.38}.mm.eng .text p{margin:0 0 1.7mm}'''

def titelblatt(von, bis):
    return (f'<section class="s titel">{LOCH}<p class="t1">Wichtel-Geschichten zum Mitmachen</p>'
            f'<h1>Türchen {von} bis {bis}</h1><img src="../probe/ausmal-cover-druck.png" alt="">'
            f'<p class="name">Unser Wichtel heißt: <span class="luecke"></span></p>'
            f'<p class="tipp">Tipp: Den Namen eures Wichtels in jede Lücke schreiben – dann ist es seine Geschichte!</p>'
            f'{fuss("")}</section>')


CSS += '''.titel{align-items:center;text-align:center;font-family:Fredoka,sans-serif}.titel .t1{font-size:7mm;margin:4mm 0 0}
.titel h1{font-size:14mm;margin:2mm 0 4mm}.titel>img{width:100%;height:165mm;object-fit:contain;margin-top:-6mm}
.titel .name{font-size:8mm;margin:6mm 0 2mm}.titel .name .luecke{width:70mm}.titel .tipp{font-size:4.5mm;color:#444;margin:0}'''

if __name__ == '__main__' and len(sys.argv) > 3 and sys.argv[1] == 'woche':
    von, bis = int(sys.argv[2]), int(sys.argv[3])
    body = titelblatt(von, bis) + ''.join(mitmach(n) for n in range(von, bis + 1))
    doc = (f'<!doctype html><html lang="de"><head><meta charset="utf-8"><style>{CSS}</style></head>'
           f'<body>{body}</body></html>')
    (HIER / 'probe.html').write_text(doc, encoding='utf-8')
    print('Wochenheft Türchen', von, 'bis', bis)
    sys.exit()

if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] == 'mitmach':
    nr = int(sys.argv[1])
    doc = (f'<!doctype html><html lang="de"><head><meta charset="utf-8"><style>{CSS}</style></head>'
           f'<body>{mitmach(nr)}</body></html>')
    (HIER / 'probe.html').write_text(doc, encoding='utf-8')
    print('Mitmach-Probe Türchen', nr)
    sys.exit()

if __name__ == '__main__':
    nr = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    doc = (f'<!doctype html><html lang="de"><head><meta charset="utf-8"><style>{CSS}</style></head>'
           f'<body>{geschichte(nr)}{ausmal(nr)}</body></html>')
    (HIER / 'probe.html').write_text(doc, encoding='utf-8')
    print('probe.html geschrieben, Türchen', nr, '–', len(text_absaetze(nr)), 'Absätze')
