"""Große Geschenke für „Onnis Geschenkefinder“ (Toni 30.12.: bei „mehr als 500“ kamen Geschenke unter 20 €).

Ab 50 € gelten feste Preisspannen (SPANNEN): Eine Idee erscheint nur in Spannen, die hier oder über ihr „bis €“ hinterlegt sind,
und das gezeigte Amazon-Produkt muss selbst in der Spanne liegen. Der Preis wird nie gelockert, höchstens das Interesse.
"""
# Obergrenze → Untergrenze in € (bis 30 € und „bis 50 €“ bleiben „bis …“); 9999 = „über 500 €“
import re

SPANNEN = {100: 50, 200: 100, 500: 200, 9999: 500}

# Produktnamen, die kein eigenständiges Geschenk sind (Zubehör, Ersatzteile, Gebrauchtes)
FALSCH = re.compile(r'ersatzteil|ersatzakku|schutzhülle|abdeckung für|refurbished|generalüberholt|gebraucht|zubehörset für', re.I)

# Amazon-Suche → dieses Wort muss im Produktnamen stehen (sonst Idee lieber ohne Produktbild zeigen)
PFLICHT = {
    'Objektiv Systemkamera': r'^(?!.*kamera \+)(?!.*kompakte).*objektiv', 'Werkbank Schraubstock': r'werkbank|arbeitsbank',
    'Küchenmaschine mit Kochfunktion': r'koch|cook|thermo', 'Boxspringbett 180x200': r'boxspring',
}

ER = 'frau mann freund partner'
ERW = 'frau mann partner mama papa oma opa freund kollege'
KIND = 'kind'
XL, L, M = 9999, 500, 200

# (Name, Text, Amazon-Suche, wer, Spannen, mag, anlass, art)
TEUER = [
    # Kinder
    ('Elektroauto zum Selbstfahren', 'Einsteigen, losfahren, strahlen. Eltern können per Fernbedienung mitlenken.', 'Kinder Elektroauto 12V Fernbedienung', KIND, (L,), 'fahrzeug draussen lustig', 'geb weih', 'lustig'),
    ('Spielturm mit Rutsche und Schaukel', 'Der eigene Spielplatz im Garten, für viele Sommer.', 'Spielturm Garten Rutsche Schaukel Holz', KIND, (L, XL), 'draussen garten erlebnis', 'geb ost', 'erlebnis'),
    ('Großes Gartentrampolin', 'Hüpfen, bis die Backen rot sind, mit Netz zur Sicherheit.', 'Gartentrampolin 305 cm Sicherheitsnetz', 'kind teen', (L, XL), 'draussen fitness lustig garten', 'geb ost', 'erlebnis'),
    ('Spielhaus für den Garten', 'Ein eigenes kleines Haus zum Verstecken und Kochen spielen.', 'Kinderspielhaus Garten Holz', KIND, (L, XL), 'draussen garten kreativ', 'geb ost', 'erlebnis'),
    ('Abenteuerbett mit Rutsche', 'Schlafen wie in einer Höhle und morgens rutschend aufstehen.', 'Hochbett mit Rutsche Kinder', KIND, (L, XL), 'schlaf gemuetlich deko', 'geb weih', 'erlebnis'),
    ('Mitwachsender Schreibtisch', 'Wächst vom ersten Schultag bis zum Abschluss mit.', 'Kinderschreibtisch höhenverstellbar', 'kind teen', (M, L), 'buero kreativ', 'geb weih schule komm', 'nuetzlich'),
    ('Kinderfahrrad', 'Leicht und sicher, für die ersten großen Runden.', 'Kinderfahrrad 20 Zoll', KIND, (M, L), 'fahrzeug draussen fitness', 'geb ost schule komm', 'erlebnis'),
    ('Pedal-Gokart', 'Mit Muskelkraft um die Kurve, macht auch Papa Spaß.', 'Pedal Gokart Kinder', KIND, (M, L, XL), 'fahrzeug draussen lustig', 'geb ost', 'lustig'),
    ('Modelleisenbahn als Startset', 'Zug, Schienen und Steuerung, der Beginn einer großen Leidenschaft.', 'Modelleisenbahn Startset digital H0', 'kind papa opa mann teen', (L,), 'spiele technik kreativ', 'geb weih', 'erlebnis'),
    ('LEGO-Sammlerset für Große', 'Tausende Steine und am Ende ein Prachtstück fürs Regal.', 'LEGO Icons', 'teen mann frau partner papa freund', (L, XL), 'spiele kreativ deko', 'geb weih', 'erlebnis'),
    ('LEGO-Technic-Großmodell', 'Mit echten Funktionen, hier wird tagelang getüftelt.', 'LEGO Technic', 'teen kind mann papa partner', (L, XL), 'spiele technik fahrzeug', 'geb weih', 'erlebnis'),
    ('Kinder-Klettergerüst fürs Zimmer', 'Klettern und Rutschen, auch wenn es draußen regnet.', 'Kletterdreieck Set Rutsche Indoor', KIND, (M, L), 'fitness lustig', 'geb weih', 'erlebnis'),
    ('Großes Puppenhaus', 'Mit Möbeln und mehreren Etagen, für endlose Geschichten.', 'Puppenhaus Holz groß mit Möbeln', KIND, (M,), 'kreativ spiele deko', 'geb weih', 'erlebnis'),
    ('Kinderküche mit viel Zubehör', 'Hier wird den ganzen Tag gekocht, gebacken und serviert.', 'Kinderküche Holz mit Zubehör', KIND, (M,), 'kochen kreativ', 'geb weih', 'erlebnis'),
    # Zocken, Technik, Musik
    ('Aktuelle Spielkonsole', 'Der Wunsch ganz oben auf der Liste, für gemeinsame Spielabende.', 'PlayStation 5 Konsole', 'kind teen mann frau partner freund papa', (L, XL), 'gaming tv technik', 'geb weih komm abschl', 'lustig'),
    ('Nintendo-Konsole für die ganze Familie', 'Karten, Rennen, Tanzen, alle spielen mit.', 'Nintendo Switch Konsole', 'kind teen paar mama papa frau partner', (L,), 'gaming lustig', 'geb weih komm', 'lustig'),
    ('Gaming-Laptop', 'Zocken am Schreibtisch oder auf dem Sofa, ein Gerät für alles.', 'Gaming Laptop', 'teen mann frau partner freund', (XL,), 'gaming pc technik', 'geb weih abschl', 'nuetzlich'),
    ('Spieleautomat für zu Hause', 'Die Klassiker aus der Spielhalle, mitten im Wohnzimmer.', 'Arcade Automat', 'mann partner papa teen freund paar', (L, XL), 'gaming lustig', 'geb weih', 'lustig'),
    ('3D-Drucker', 'Aus einer Idee wird über Nacht ein echter Gegenstand.', '3D Drucker', 'teen mann partner papa frau freund', (L, XL), 'technik kreativ heimwerken', 'geb weih abschl', 'erlebnis'),
    ('Großes Tablet', 'Zeichnen, Lernen und Filme schauen auf einem schönen großen Bildschirm.', 'Apple iPad Air', 'teen kind ' + ERW, (XL,), 'technik kreativ tv handy', 'geb weih abschl komm schule', 'nuetzlich'),
    ('Premium-Smartwatch', 'Gesundheit, Sport und Nachrichten am Handgelenk.', 'Apple Watch', ERW + ' teen', (L, XL), 'technik fitness handy', 'geb weih abschl', 'nuetzlich'),
    ('Spitzen-Kopfhörer', 'Stille auf Knopfdruck und Klang wie im Konzertsaal.', 'Kopfhörer Noise Cancelling Premium Over Ear', ERW + ' teen', (L,), 'technik musik reisen', 'geb weih abschl', 'nuetzlich'),
    ('E-Piano mit 88 Tasten', 'Klingt wie ein echtes Klavier, geübt wird mit Kopfhörern.', 'Digitalpiano 88 Tasten Hammermechanik', ERW + ' teen kind', (L, XL), 'musik kreativ', 'geb weih komm', 'erlebnis'),
    ('Saxofon', 'Für alle, die schon immer eins spielen wollten.', 'Saxophon Alto Set', ER + ' papa opa teen', (L, XL), 'musik', 'geb weih', 'erlebnis'),
    ('Plattenspieler für Kenner', 'Musik mit allen Sinnen, ganz ohne Eile.', 'Plattenspieler HiFi', ERW + ' paar', (L, XL), 'musik gemuetlich', 'geb weih jahr rente', 'erlebnis'),
    ('Großer Partylautsprecher', 'Bringt jede Gartenparty zum Tanzen.', 'Partylautsprecher Bluetooth', ER + ' teen papa', (M, L, XL), 'musik lustig', 'geb weih abschl', 'lustig'),
    ('Ultrabreiter Monitor', 'Platz für alles, zum Arbeiten und zum Spielen.', 'Ultrawide Monitor 34 Zoll', ER + ' papa kollege teen', (L, XL), 'pc buero gaming', 'geb weih', 'nuetzlich'),
    ('Kinosessel mit Verstellung', 'Füße hoch, Getränk in den Halter, Film ab.', 'Kinosessel elektrisch verstellbar', ERW + ' paar', (L, XL), 'tv gemuetlich', 'geb weih einzug', 'nuetzlich'),
    # Zuhause, Küche, Genuss
    ('Großes Smart-TV', 'Filmabende und Fußball in riesig und gestochen scharf.', 'Fernseher 55 Zoll 4K Smart TV', ERW + ' paar', (L, XL), 'tv technik fan gemuetlich', 'geb weih einzug hoch', 'nuetzlich'),
    ('Strandkorb für den Garten', 'Urlaubsgefühl, sobald man sich hineinsetzt.', 'Strandkorb', 'oma opa mama papa paar', (L, XL), 'garten draussen gemuetlich', 'geb rente hoch mutt vat jahr', 'erlebnis'),
    ('Hollywoodschaukel', 'Sanft schaukeln, Kaffee trinken, den Garten genießen.', 'Hollywoodschaukel 3 Sitzer', 'oma opa mama papa paar', (M, L, XL), 'garten draussen gemuetlich', 'geb rente mutt hoch jahr', 'erlebnis'),
    ('Hängesessel für drinnen und draußen', 'Ein Lieblingsplatz zum Lesen und Träumen.', 'Hängesessel mit Gestell', ERW + ' paar teen', (M, L), 'gemuetlich lesen garten yoga', 'geb weih mutt einzug', 'erlebnis'),
    ('Gartenhaus', 'Platz für Räder, Werkzeug und kleine Fluchten.', 'Gartenhaus Holz', 'mama papa oma opa paar', (L, XL), 'garten heimwerken', 'geb einzug rente', 'nuetzlich'),
    ('Pavillon für die Terrasse', 'Schattige Sommertage und lange Abende im Freien.', 'Pavillon Metall 3x4 m', 'mama papa oma opa paar', (L, XL), 'garten draussen', 'geb hoch einzug rente', 'nuetzlich'),
    ('Boxspringbett', 'Schlafen wie im Lieblingshotel, jede Nacht.', 'Boxspringbett 180x200', ERW + ' paar', (L, XL), 'schlaf gemuetlich', 'geb weih einzug hoch', 'nuetzlich'),
    ('Bücherwand', 'Endlich hat jedes Buch seinen Platz.', 'Bücherregal groß Wandregal', ERW + ' paar', (M, L), 'lesen deko', 'geb weih einzug', 'nuetzlich'),
    ('Lesesessel aus echtem Leder', 'Wird mit jedem gelesenen Buch noch schöner.', 'Ledersessel Echtleder', ERW, (L, XL), 'lesen gemuetlich deko', 'geb weih rente einzug', 'nuetzlich'),
    ('Kronleuchter oder große Hängeleuchte', 'Das Schmuckstück über dem Esstisch.', 'Hängeleuchte Esstisch Design', ERW + ' paar', (M, L, XL), 'deko', 'einzug hoch geb', 'nuetzlich'),
    ('Kaffeevollautomat mit Milchsystem', 'Cappuccino auf Knopfdruck, ganz ohne Barista-Kurs.', 'Kaffeevollautomat Milchsystem', ERW + ' paar', (L, XL), 'kaffee genuss kochen', 'geb weih einzug hoch jubi', 'nuetzlich'),
    ('Espressomühle', 'Frisch gemahlen schmeckt der Kaffee doppelt so gut.', 'Espressomühle', ERW + ' paar', (M, L), 'kaffee genuss', 'geb weih', 'nuetzlich'),
    ('Topfset fürs Leben', 'Schwere Töpfe, die auch die Enkel noch benutzen.', 'Topfset Edelstahl Induktion hochwertig', ERW + ' paar', (M, L, XL), 'kochen genuss', 'geb weih hoch einzug', 'nuetzlich'),
    ('Keramikgrill', 'Grillen, räuchern und Brot backen in einem Ei.', 'Keramikgrill Kamado', ER + ' papa opa paar', (L, XL), 'grillen draussen kochen genuss', 'geb vat einzug', 'erlebnis'),
    ('Eismaschine mit Kompressor', 'Eigenes Eis in 30 Minuten, die Lieblingssorte gibt es jeden Tag.', 'Eismaschine mit Kompressor', ERW + ' paar', (M, L), 'suess kochen genuss', 'geb weih mutt', 'lustig'),
    ('Popcornmaschine wie im Kino', 'Der Duft allein lockt alle vor den Fernseher.', 'Popcornmaschine Kino', ER + ' papa mama teen paar', (100, M), 'suess tv lustig', 'geb weih', 'lustig'),
    ('Barschrank', 'Ein eleganter Platz für gute Tropfen und schöne Gläser.', 'Barschrank Vintage', 'mann papa opa partner paar', (M, L), 'wein deko', 'geb weih einzug', 'nuetzlich'),
    # Schmuck und Wohlfühlen
    ('Diamant-Ohrstecker', 'Klein, funkelnd und für immer.', 'Diamant Ohrstecker Gold 585', 'frau mama oma partner', (L, XL), 'mode', 'geb weih val mutt jahr hoch', 'nuetzlich'),
    ('Perlenkette', 'Zeitlos schön, von der Hochzeit bis zum Sonntagskaffee.', 'Perlenkette echte Perlen Damen', 'frau mama oma partner', (M, L, XL), 'mode', 'geb weih mutt jahr hoch', 'nuetzlich'),
    ('Goldarmband', 'Ein feines Schmuckstück, das bleibt.', 'Armband Gold 585 Damen', 'frau mama oma partner', (L, XL), 'mode', 'geb weih val mutt jahr', 'nuetzlich'),
    ('Haarentfernung mit Lichtimpulsen', 'Weiche Haut ohne ständiges Rasieren.', 'IPL Haarentfernungsgerät', 'frau partner', (M, L), 'beauty', 'geb weih', 'nuetzlich'),
    ('LED-Maske fürs Gesicht', 'Zwanzig Minuten Ruhe, wie im Kosmetikstudio.', 'LED Gesichtsmaske Lichttherapie', 'frau mama partner', (M, L), 'beauty', 'geb weih mutt', 'nuetzlich'),
    ('Sauna für den Garten', 'Wellness, wann immer es draußen kalt ist.', 'Fasssauna Garten', 'paar mama papa oma opa partner', (XL,), 'beauty garten yoga gemuetlich', 'geb hoch rente jahr', 'erlebnis'),
    ('Klangschalen-Set', 'Warme Töne, die sofort ruhig machen.', 'Klangschale Set tibetisch groß', ERW, (100, M), 'yoga musik', 'geb weih mutt', 'erlebnis'),
    ('Massageliege', 'Wohlfühlmassagen im eigenen Wohnzimmer.', 'Massageliege klappbar', ER + ' mama papa paar', (100, M, L), 'beauty yoga', 'geb weih jahr val', 'erlebnis'),
    # Sport, Draußen, Reisen
    ('Tischtennisplatte', 'Für spannende Turniere mit der ganzen Familie.', 'Tischtennisplatte Outdoor', 'papa mama teen kind paar mann partner kollege', (L, XL), 'spiele fitness draussen lustig', 'geb weih ost vat', 'erlebnis'),
    ('Billardtisch', 'Der eigene Salon, für lange Abende mit Freunden.', 'Billardtisch', 'mann papa partner freund paar teen opa', (L, XL), 'spiele lustig', 'geb weih vat', 'erlebnis'),
    ('Fußballtor für den Garten', 'Jeden Tag Anstoß, direkt vor der Haustür.', 'Fußballtor Garten groß', 'kind teen', (100, M, L), 'fan fitness draussen', 'geb ost weih', 'erlebnis'),
    ('Stand-up-Paddle-Board', 'Übers Wasser gleiten und die Sonne genießen.', 'SUP Board Set aufblasbar', ER + ' teen mama papa paar', (M, L, XL), 'draussen fitness reisen', 'geb abschl', 'erlebnis'),
    ('Heimtrainer', 'Radeln bei jedem Wetter, mit Blick auf den Fernseher.', 'Heimtrainer Ergometer', ERW, (M, L, XL), 'fitness', 'geb weih rente', 'nuetzlich'),
    ('Crosstrainer', 'Gelenkschonend fit bleiben, bequem zu Hause.', 'Crosstrainer', ERW, (L, XL), 'fitness', 'geb weih', 'nuetzlich'),
    ('Kraftstation', 'Das eigene Fitnessstudio, ohne Warten und ohne Beitrag.', 'Kraftstation Multigym', 'mann partner teen freund papa', (L, XL), 'fitness', 'geb weih', 'nuetzlich'),
    ('E-Klapprad', 'Passt in den Kofferraum und fährt überall mit.', 'E-Bike klappbar 20 Zoll', ERW + ' paar', (XL,), 'fahrzeug draussen reisen camping', 'geb rente', 'erlebnis'),
    ('Dreirad für Erwachsene', 'Sicher unterwegs mit viel Platz für den Einkauf.', 'Dreirad Erwachsene', 'oma opa mama', (L,), 'fahrzeug draussen fitness', 'geb rente', 'nuetzlich'),
    ('Dachbox fürs Auto', 'Mehr Platz für den Familienurlaub.', 'Dachbox', 'papa mama paar mann opa', (M, L, XL), 'reisen fahrzeug camping', 'geb vat', 'nuetzlich'),
    ('Großes Familienzelt', 'Mit Wohnraum und Schlafkabinen, für Urlaub mit allen.', 'Familienzelt 6 Personen', 'papa mama paar', (M, L, XL), 'camping draussen reisen', 'geb ost', 'erlebnis'),
    ('Hochwertiges Fernglas', 'Vögel, Berge und Schiffe, zum Greifen nah.', 'Fernglas 8x42 hochwertig ED Glas', ERW, (L, XL), 'draussen tiere reisen sterne', 'geb weih rente', 'erlebnis'),
    ('Edles Kofferset', 'Für alle, die gern und oft verreisen.', 'Kofferset Aluminium', ERW + ' paar', (L, XL), 'reisen mode', 'geb hoch rente abschl', 'nuetzlich'),
    # Tiere, Heimwerken, Kreativ, Foto
    ('Selbstreinigende Katzentoilette', 'Nie wieder schaufeln, die Katze bemerkt es kaum.', 'selbstreinigende Katzentoilette', ERW, (L, XL), 'tiere technik', 'geb weih', 'nuetzlich'),
    ('Katzenlaufrad', 'Austoben auch an Regentagen.', 'Katzenlaufrad', ERW + ' teen', (M, L), 'tiere', 'geb weih', 'lustig'),
    ('Hunde-Fahrradanhänger', 'So kommt der beste Freund auf jede Tour mit.', 'Hundeanhänger Fahrrad', ERW, (100, M, L), 'tiere fahrzeug draussen', 'geb weih', 'nuetzlich'),
    ('Großes Aquarium mit Unterschrank', 'Eine ruhige Unterwasserwelt mitten im Wohnzimmer.', 'Aquarium mit Unterschrank', ERW + ' teen', (L, XL), 'tiere deko', 'geb weih', 'erlebnis'),
    ('Bestückter Werkstattwagen', 'Jedes Werkzeug griffbereit in der passenden Schublade.', 'Werkstattwagen bestückt', 'mann papa opa partner', (L, XL), 'heimwerken fahrzeug', 'geb weih vat', 'nuetzlich'),
    ('Tischkreissäge', 'Für saubere Schnitte bei großen Projekten.', 'Tischkreissäge', 'mann papa opa partner', (M, L, XL), 'heimwerken', 'geb weih vat', 'nuetzlich'),
    ('Lasergravierer', 'Namen und Bilder in Holz und Leder brennen.', 'Lasergravierer', 'mann frau papa partner teen freund', (L, XL), 'kreativ heimwerken technik', 'geb weih', 'erlebnis'),
    ('Computer-Nähmaschine', 'Hunderte Stiche, automatischer Einfädler, nähen ohne Frust.', 'Nähmaschine computergesteuert', 'frau mama oma partner', (L, XL), 'kreativ mode', 'geb weih mutt', 'nuetzlich'),
    ('Kamera für bessere Fotos', 'Mit Wechselobjektiv, für Bilder zum Einrahmen.', 'Systemkamera mit Objektiv', ERW + ' teen', (XL,), 'foto reisen technik', 'geb weih abschl rente', 'erlebnis'),
    ('Kamera-Drohne', 'Der Urlaub aus der Vogelperspektive.', 'DJI Drohne', 'mann partner teen papa freund frau', (L, XL), 'foto technik draussen reisen', 'geb weih abschl', 'erlebnis'),
]

# Vorhandene Ideen, die es auch in weiteren Spannen gibt (Name → alle Spannen; ohne Eintrag gilt nur das „bis €“ der Idee)
BAENDER = {
    'Fernseher': (L, XL), 'Kaffeevollautomat': (L, XL), 'Siebträgermaschine': (M, L, XL), 'Gasgrill': (L, XL), 'Tablet': (M, L),
    'Saugroboter': (M, L, XL), 'Akku-Staubsauger': (M, L), 'Küchenmaschine': (100, M, L, XL), 'Pizzaofen für den Garten': (M, L),
    'Ohrensessel': (M, L), 'Spielkonsole': (L,), 'Digitalpiano für Einsteiger': (M, L), 'Schneideplotter': (M, L),
    'Heißluftfritteuse': (100, M, L), 'Smartwatch': (100, M), 'E-Reader': (M, L), 'Soundbar für den Fernseher': (100, M),
    'Kopfhörer mit Geräuschunterdrückung': (100, M), 'Teleskop für Einsteiger': (100, M), 'Fernglas': (100, M), 'Reisekoffer': (100, M),
    'Armbanduhr': (100, M, L), 'Ledertasche': (100, M), 'Hochbeet': (100, M), 'Luftreiniger': (100, M), 'Mini-Beamer': (100, M),
    'Beamer fürs Heimkino': (M, L), 'Zweiter Monitor': (100, M), 'Japanisches Messerset': (100, M, L), 'Küchenmaschine mit Kochfunktion': (L, XL),
    'Weinkühlschrank (ab 18)': (M, L, XL), 'Relaxsessel mit Aufstehhilfe': (L, XL), 'Elektrischer Kamin': (M, L), 'Riesen-Sitzsack': (100, M),
    'Grafiktablett mit Display': (M, L), 'Stickmaschine': (L, XL), 'Akku-Rasenmäher': (M, L), 'Mähroboter': (L, XL),
    'Gewächshaus für den Garten': (M, L, XL), 'Gartenlounge-Set': (L, XL), 'E-Reader mit Stift': (L, XL), 'Tischkicker': (M, L, XL),
    'Elektronischer Dartautomat': (100, M), 'Air-Hockey-Tisch': (M, L), 'Karaoke-Maschine': (100, M), 'Aufblasbarer Whirlpool': (L, XL),
    'Multistyler für die Haare': (100, L), 'Koffer-Set in drei Größen': (M, L), 'Action-Kamera': (M, L), 'Gaming-Monitor': (M, L, XL),
    'Gaming-PC': (XL,), 'VR-Brille': (L, XL), 'Rennlenkrad mit Pedalen': (M, L, XL), 'Westerngitarre': (100, M, L),
    'Kompakte Stereoanlage': (M, L), 'E-Drum-Set': (M, L, XL), 'E-Gitarren-Set': (100, M), 'Klappbares Laufband': (M, L, XL),
    'Rudergerät': (M, L, XL), 'Verstellbare Hanteln': (M, L), 'GPS-Sportuhr': (M, L, XL), 'Futterautomat mit Kamera': (100, M),
    'Orthopädisches Hundebett': (100, M), 'Großer Kratzbaum': (100, M, L), 'Aquarium-Komplettset': (100, M), 'Akku-Werkzeug-Kombiset': (M, L, XL),
    'Kappsäge': (M, L, XL), 'Objektiv für die Kamera': (M, L, XL), 'Lederhandtasche einer Marke': (M, L, XL), 'Goldkette': (L, XL),
    'Lederjacke': (M, L), 'Automatikuhr': (M, L, XL), 'E-Scooter': (L, XL), 'Fahrradträger für die Anhängerkupplung': (M, L, XL),
    'Motorradhelm': (M, L), 'Navigationsgerät fürs Auto': (100, M, L), 'Höhenverstellbarer Schreibtisch': (M, L, XL),
    'Ergonomischer Bürostuhl': (M, L, XL), 'Laptop': (L, XL), 'Smartphone der Mittelklasse': (L,), 'Netzwerkfestplatte': (L,),
    'Designer-Stehlampe': (100, M, L), 'Großer Teppich': (100, M, L), 'Leinwandbild fürs Wohnzimmer': (100, M), 'Matratzen-Topper': (100, M),
    'Daunenbettdecke': (100, M, L), 'Neue Matratze': (M, L, XL), 'Kühlbox mit Strom': (M, L, XL), 'Tragbare Powerstation': (M, L, XL),
    'Aufblasbares Kajak': (M, L, XL), 'Teleskop mit Nachführung': (L, XL), 'Soundbar mit Raumklang': (M, L, XL), 'TV-Lowboard': (100, M, L),
    'Kugelgrill': (100, M, L), 'Smoker-Grill': (M, L, XL), 'Kamera-Drohne für Einsteiger': (M, L), 'Großes LEGO-Set': (100, M),
    'Gaming-Stuhl': (100, M, L), 'Plattenspieler': (100, M), 'Nähmaschine': (100, M), 'Akku-Rasentrimmer': (100, M),
    'Hochdruckreiniger': (100, M, L), 'Brotbackautomat': (100, M), 'Eismaschine': (M,), 'Zelt für zwei': (100, M), 'Fotodrucker': (100, M),
    'Aluminium-Handgepäckkoffer': (M, L, XL), 'Drucker mit Scanner': (100, M), 'Bierzapfanlage für zu Hause (ab 18)': (M, L),
    'Einfaches Tablet für Senioren': (M, L), 'Töpferscheibe': (M, L), 'Werkbank': (M, L), 'Kaffeemühle mit Kegelmahlwerk': (100, M),
}


# Zu persönlich fürs Büro: Kollegin und Kollege bekommen diese Ideen nicht
NICHT_KOLLEGE = {'Boxspringbett', 'Neue Matratze', 'Matratzen-Topper', 'Daunenbettdecke', 'Infrarotkabine für zu Hause',
                 'Selbstreinigende Katzentoilette', 'Topfset fürs Leben', 'Kinosessel mit Verstellung', 'Kronleuchter oder große Hängeleuchte'}


def baender(name, bis):
    """Preisspannen einer Idee (Obergrenzen). Kleine Ideen (bis 50 €) haben genau ihre Stufe."""
    return list(BAENDER.get(name, (bis,)))
