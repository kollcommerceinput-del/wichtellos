"""Daten für „Onnis Geschenkefinder“ (Testseite, Toni 10.12.).

Grundlage: alle Ideen des Geschenke-Generators (geschenke.ALLE_IDEEN, schon ohne doppelte Namen, enthält die 112
Wichtel-Ideen aus gifts.py). Hier kommen dazu:
  - doppelte Amazon-Suchen raus,
  - je Idee: Geschenk-Art (art), Saison (s), vermutete Amazon-Kategorie (k) mit Provisionssatz (p, nur zum Gleichstand-Sortieren),
  - neue Ideen für höhere Budgets (200 €, 500 €, „über 500 €“) und „selbst gemacht“-Ideen.
Die Hobby-Kombinationen (hobbys.py) kommen bewusst NICHT in den Finder: Qualität vor Menge, jede Idee braucht ein echtes „weil“.

Textregel Toni 10.12.: keine Gedankenstriche, stattdessen Kommas (export() ersetzt „ – “ automatisch).
Provisionssätze: Toni 10.12., „nicht offiziell“, nur Gleichstand-Entscheider, nie wichtiger als die Passung.
"""
import re
from geschenke import ALLE_IDEEN, ANLAESSE, MAG
from finder_teuer import TEUER, NICHT_KOLLEGE, baender

# Budget-Stufen des Finders; 9999 = „über 500 €“
STUFEN = [5, 10, 20, 30, 50, 100, 200, 500, 9999]

ER = 'frau mann freund partner'
ALLE_ERW = 'frau mann partner mama papa oma opa freund kollege'

# (Name, Text, Amazon-Suche, wer, bis €, mag, anlass, art)
NEU = [
    # Technik & Haushalt für größere Budgets
    ('Kopfhörer mit Geräuschunterdrückung', 'Ruhe auf Knopfdruck, ob im Zug, im Büro oder auf dem Sofa.', 'Noise Cancelling Kopfhörer Over Ear', ER + ' teen papa mama', 200, 'technik musik reisen', 'geb weih abschl', 'nuetzlich'),
    ('Kabellose Ohrhörer', 'Klein, leicht und immer dabei, beim Sport oder unterwegs.', 'Bluetooth In Ear Kopfhörer', ER + ' teen kollege', 100, 'technik musik fitness', 'geb weih abschl', 'nuetzlich'),
    ('Bluetooth-Lautsprecher', 'Musik überall hin mitnehmen, auch in den Garten.', 'Bluetooth Lautsprecher wasserdicht', ER + ' teen papa', 100, 'technik musik draussen', 'geb weih abschl', 'nuetzlich'),
    ('Soundbar für den Fernseher', 'Endlich versteht man im Film wieder jedes Wort.', 'Soundbar Fernseher', 'mann papa opa partner paar', 200, 'technik musik gemuetlich', 'geb weih einzug vat', 'nuetzlich'),
    ('Fernseher', 'Ein großer Bildschirm für Filmabende und Fußball.', 'Smart TV 55 Zoll', 'paar mann papa opa partner', 9999, 'technik gemuetlich fan', 'weih einzug hoch', 'nuetzlich'),
    ('Tablet', 'Zum Lesen, Videotelefonieren und Fotos anschauen.', 'Tablet 10 Zoll', ALLE_ERW + ' teen', 500, 'technik lesen', 'geb weih abschl', 'nuetzlich'),
    ('Einfaches Tablet für Senioren', 'Große Symbole, Videoanrufe mit den Enkeln, ohne Technik-Frust.', 'Tablet Senioren einfach', 'oma opa', 200, 'technik', 'geb weih', 'nuetzlich'),
    ('E-Reader', 'Hunderte Bücher in der Handtasche, mit Licht zum Lesen im Bett.', 'E-Reader Beleuchtung', ALLE_ERW + ' teen', 200, 'lesen technik reisen', 'geb weih mutt', 'nuetzlich'),
    ('Smartwatch', 'Schritte, Puls und Nachrichten immer am Handgelenk.', 'Smartwatch', ER + ' teen papa mama', 200, 'technik fitness', 'geb weih abschl', 'nuetzlich'),
    ('Fitness-Armband', 'Zählt Schritte und Schlaf, motiviert jeden Tag ein bisschen.', 'Fitness Tracker Armband', ALLE_ERW + ' teen', 100, 'fitness technik', 'geb weih', 'nuetzlich'),
    ('Smarter Lautsprecher mit Display', 'Wecker, Radio, Rezepte und Videoanrufe in einem.', 'smarter Lautsprecher Display', ALLE_ERW, 200, 'technik musik kochen', 'geb weih einzug', 'nuetzlich'),
    ('Heißluftfritteuse', 'Knusprige Pommes und Gemüse, mit wenig Fett und ohne Vorheizen.', 'Heißluftfritteuse', ALLE_ERW + ' paar', 200, 'kochen genuss', 'geb weih einzug mutt', 'nuetzlich'),
    ('Kaffeevollautomat', 'Frisch gemahlener Kaffee auf Knopfdruck, jeden Morgen.', 'Kaffeevollautomat', ALLE_ERW + ' paar', 9999, 'kaffee genuss', 'geb weih einzug hoch', 'nuetzlich'),
    ('Siebträgermaschine', 'Für alle, die ihren Cappuccino wie im Café lieben.', 'Siebträgermaschine', 'mann frau partner papa paar', 500, 'kaffee genuss', 'geb weih einzug', 'nuetzlich'),
    ('Kapselmaschine mit Milchaufschäumer', 'Schnell ein Latte Macchiato, ganz ohne Aufwand.', 'Kapselmaschine Milchaufschäumer', ALLE_ERW + ' paar', 200, 'kaffee', 'geb weih einzug mutt', 'nuetzlich'),
    ('Elektrischer Milchaufschäumer', 'Cremiger Milchschaum wie im Café, auch für Kakao.', 'Milchaufschäumer elektrisch', ALLE_ERW + ' teen', 50, 'kaffee', 'geb weih mutt wicht', 'nuetzlich'),
    ('Saugroboter', 'Saugt, während man selbst auf dem Sofa sitzt.', 'Saugroboter', 'paar mama papa oma opa partner', 500, 'technik', 'weih einzug', 'nuetzlich'),
    ('Akku-Staubsauger', 'Leicht, ohne Kabel und schnell zur Hand.', 'Akku Staubsauger', 'paar mama papa oma opa', 500, 'technik', 'weih einzug', 'nuetzlich'),
    ('Küchenmaschine', 'Rührt, knetet und schlägt, Backen wird zum Kinderspiel.', 'Küchenmaschine Knethaken', 'mama oma frau partner paar', 500, 'kochen', 'geb weih hoch einzug mutt', 'nuetzlich'),
    ('Brotbackautomat', 'Morgens duftet es nach frischem Brot.', 'Brotbackautomat', 'mama papa oma opa paar', 200, 'kochen genuss', 'geb weih einzug', 'nuetzlich'),
    ('Eismaschine', 'Eigenes Eis in allen Sorten, auch für Sommerfeste.', 'Eismaschine Kompressor', 'paar mama papa', 200, 'kochen genuss', 'geb einzug mutt vat', 'lustig'),
    ('Wassersprudler', 'Sprudel aus der Leitung, keine Kisten mehr schleppen.', 'Wassersprudler', ALLE_ERW + ' paar', 100, 'kochen', 'geb weih einzug', 'nuetzlich'),
    ('Pizzaofen für den Garten', 'Steinofen-Pizza in 90 Sekunden, für echte Pizza-Fans.', 'Pizzaofen Outdoor', 'mann papa partner paar', 500, 'kochen draussen genuss', 'geb vat einzug', 'erlebnis'),
    ('Gasgrill', 'Schnell heiß und ohne Kohle, perfekt für Grillabende.', 'Gasgrill', 'mann papa opa partner paar', 9999, 'draussen genuss kochen', 'geb vat einzug', 'nuetzlich'),
    ('Heizdecke', 'Kuschelig warm auf dem Sofa, an kalten Abenden ein Traum.', 'Heizdecke kuschelig', ALLE_ERW + ' paar', 100, 'gemuetlich', 'geb weih mutt', 'nuetzlich'),
    ('Massagekissen mit Wärme', 'Lockert Nacken und Rücken nach einem langen Tag.', 'Shiatsu Massagekissen Wärme', ALLE_ERW, 100, 'beauty gemuetlich', 'geb weih mutt vat', 'nuetzlich'),
    ('Massagepistole', 'Lockert verspannte Muskeln nach dem Sport.', 'Massagepistole', ER + ' papa teen', 100, 'fitness beauty', 'geb weih', 'nuetzlich'),
    ('Elektrische Zahnbürste', 'Für ein Zahnarzt-sauberes Gefühl, jeden Tag.', 'elektrische Zahnbürste', ALLE_ERW + ' teen', 100, 'beauty', 'geb weih', 'nuetzlich'),
    ('Haartrockner mit Ionen-Technik', 'Trocknet schnell und lässt die Haare glänzen.', 'Haartrockner Ionen', 'frau mama partner teen', 100, 'beauty', 'geb weih mutt', 'nuetzlich'),
    ('Warmluftbürste', 'Föhnen und stylen in einem Schritt.', 'Warmluftbürste', 'frau mama partner teen', 200, 'beauty mode', 'geb weih mutt', 'nuetzlich'),
    ('Ohrensessel', 'Der neue Lieblingsplatz zum Lesen und Ausruhen.', 'Ohrensessel', 'oma opa mama papa paar', 500, 'gemuetlich lesen', 'geb weih rente einzug', 'nuetzlich'),
    ('Bettwäsche aus Satin', 'Weich, glatt und kühl, wie im Hotel.', 'Satin Bettwäsche', ALLE_ERW + ' paar', 100, 'gemuetlich', 'geb weih einzug hoch', 'nuetzlich'),
    ('Leselampe zum Hinstellen', 'Helles, warmes Licht genau dort, wo gelesen wird.', 'Stehlampe Leselampe dimmbar', ALLE_ERW, 100, 'lesen gemuetlich', 'geb weih rente', 'nuetzlich'),
    ('Seniorenhandy mit großen Tasten', 'Einfach zu bedienen, mit Notruftaste.', 'Seniorenhandy große Tasten', 'oma opa', 100, 'technik', 'geb weih', 'nuetzlich'),
    ('Fernglas', 'Für Vögel im Garten, Wanderungen und Ausflüge.', 'Fernglas 10x42', ALLE_ERW + ' teen', 200, 'draussen reisen tiere', 'geb weih rente', 'erlebnis'),
    ('Teleskop für Einsteiger', 'Mond und Planeten vom eigenen Balkon aus.', 'Teleskop Einsteiger', ER + ' teen papa opa kind', 200, 'draussen technik', 'geb weih', 'erlebnis'),
    ('Kinder-Mikroskop', 'Die Welt im Kleinen entdecken, mit Präparaten zum Start.', 'Mikroskop Kinder', 'kind', 100, 'technik kreativ', 'geb weih ost', 'erlebnis'),
    ('Hörspielbox für Kinder', 'Figur draufstellen, Geschichte hören, ganz ohne Bildschirm.', 'Hörspielbox Kinder Figuren', 'kind', 100, 'musik lesen', 'geb weih ost', 'nuetzlich'),
    ('Kinder-Smartwatch', 'Mit Wecker, Spielen und Schrittzähler, ohne Internet.', 'Kinder Smartwatch', 'kind', 100, 'technik', 'geb weih schule', 'lustig'),
    ('Großes LEGO-Set', 'Stundenlanges Bauen und am Ende ein echtes Schaustück.', 'LEGO großes Set', 'kind teen mann partner', 200, 'spiele kreativ', 'geb weih', 'lustig'),
    ('Gaming-Headset', 'Klarer Sound und Mikrofon fürs Zocken mit Freunden.', 'Gaming Headset', 'teen mann partner freund kind', 100, 'gaming technik', 'geb weih', 'nuetzlich'),
    ('Gaming-Stuhl', 'Bequem sitzen bei langen Spielabenden.', 'Gaming Stuhl', 'teen mann partner', 200, 'gaming', 'geb weih', 'nuetzlich'),
    ('Spielkonsole', 'Der große Wunsch vieler Gamer, für alleine oder zu zweit.', 'Spielkonsole', 'teen kind mann partner', 500, 'gaming', 'geb weih', 'lustig'),
    ('Plattenspieler', 'Schallplatten hören wie früher, mit modernem Anschluss.', 'Plattenspieler Bluetooth', ALLE_ERW + ' teen paar', 200, 'musik gemuetlich', 'geb weih jahr', 'erlebnis'),
    ('Digitalpiano für Einsteiger', 'Endlich Klavier lernen, mit Kopfhörer-Anschluss.', 'Digitalpiano Einsteiger', ALLE_ERW + ' teen kind', 500, 'musik kreativ', 'geb weih', 'erlebnis'),
    ('E-Gitarren-Set', 'Gitarre, Verstärker und Kabel, einfach einstöpseln und loslegen.', 'E-Gitarre Set Einsteiger', 'teen mann partner', 200, 'musik', 'geb weih', 'lustig'),
    ('Nähmaschine', 'Für eigene Kissen, Kleider und Reparaturen.', 'Nähmaschine Anfänger', 'frau mama oma teen', 200, 'kreativ', 'geb weih mutt', 'nuetzlich'),
    ('Schneideplotter', 'Schneidet Aufkleber und Bügelbilder nach eigenen Ideen.', 'Schneideplotter', 'frau mama teen', 500, 'kreativ', 'geb weih', 'nuetzlich'),
    ('Akkuschrauber-Set', 'Bohren und Schrauben ohne Kabel, mit Bit-Sortiment.', 'Akkuschrauber Set', 'mann papa opa partner frau', 100, 'heimwerken', 'geb weih vat einzug', 'nuetzlich'),
    ('Werkzeugkoffer', 'Alles Wichtige an einem Ort, für die erste eigene Wohnung.', 'Werkzeugkoffer bestückt', ALLE_ERW + ' teen', 100, 'heimwerken', 'geb weih einzug vat', 'nuetzlich'),
    ('Hochbeet', 'Gärtnern ohne Bücken, für Kräuter, Salat und Erdbeeren.', 'Hochbeet', 'oma opa mama papa paar', 200, 'garten', 'geb mutt vat rente einzug', 'nuetzlich'),
    ('Akku-Rasentrimmer', 'Kanten schneiden ohne Kabelsalat.', 'Akku Rasentrimmer', 'papa opa mann paar', 200, 'garten heimwerken', 'geb vat', 'nuetzlich'),
    ('Reisekoffer', 'Leicht, stabil und bereit für den nächsten Urlaub.', 'Hartschalenkoffer', ALLE_ERW + ' teen paar', 200, 'reisen', 'geb weih hoch abschl rente', 'nuetzlich'),
    ('Wanderrucksack', 'Bequem auf langen Touren, mit Regenhülle.', 'Wanderrucksack', ALLE_ERW + ' teen', 100, 'draussen reisen', 'geb weih', 'nuetzlich'),
    ('Armbanduhr', 'Ein Geschenk, das jeden Tag getragen wird.', 'Armbanduhr', ER + ' mama papa teen', 200, 'mode', 'geb weih abschl jubi rente', 'nuetzlich'),
    ('Ledertasche', 'Schön und robust, wird mit den Jahren noch schöner.', 'Ledertasche', 'frau mama partner oma', 200, 'mode', 'geb weih mutt', 'nuetzlich'),
    ('Kaschmirschal', 'Weich, warm und edel, für viele Winter.', 'Kaschmir Schal', ALLE_ERW, 100, 'mode gemuetlich', 'geb weih mutt', 'nuetzlich'),
    ('Silberkette mit Anhänger', 'Ein schönes Schmuckstück für jeden Tag.', 'Silberkette Anhänger', 'frau mama partner oma teen', 100, 'mode', 'geb weih val mutt jahr', 'nuetzlich'),
    ('Systemkamera', 'Für Fotos, die man sich an die Wand hängen möchte.', 'Systemkamera Kit', ER + ' teen papa', 9999, 'foto technik reisen', 'geb weih abschl', 'erlebnis'),
    ('Kamera-Drohne für Einsteiger', 'Fotos und Videos von oben, leicht zu steuern.', 'Drohne Kamera Einsteiger', 'mann partner teen papa', 500, 'foto technik draussen', 'geb weih', 'lustig'),
    ('E-Bike-Zubehör-Set', 'Schloss, Licht und Tasche für sichere Touren.', 'E-Bike Zubehör Set', ALLE_ERW, 100, 'fahrzeug draussen', 'geb weih vat', 'nuetzlich'),
    ('Fahrradhelm mit Licht', 'Sicher unterwegs, auch wenn es früh dunkel wird.', 'Fahrradhelm mit Licht', ALLE_ERW + ' teen kind', 100, 'fahrzeug fitness', 'geb weih schule', 'nuetzlich'),
    ('Dashcam fürs Auto', 'Filmt die Fahrt, für mehr Sicherheit im Straßenverkehr.', 'Dashcam', 'mann papa partner opa', 100, 'fahrzeug technik', 'geb weih fuehr vat', 'nuetzlich'),
    ('Luftreiniger', 'Frische Luft im Schlafzimmer, gut für Allergiker.', 'Luftreiniger HEPA', ALLE_ERW + ' paar', 200, 'technik gemuetlich', 'weih einzug', 'nuetzlich'),
    # Zusatz-Interessen (Toni 10.12.: Fernsehen, PC, Videospiele … „so groß wie möglich“)
    ('Streaming-Stick für den Fernseher', 'Macht jeden Fernseher zum Smart TV, Serien und Filme auf Knopfdruck.', 'Streaming Stick 4K', ALLE_ERW + ' teen paar', 100, 'tv technik', 'geb weih einzug', 'nuetzlich'),
    ('Beamer fürs Heimkino', 'Kinoabend an der Wohnzimmerwand, mit Popcorn ein echtes Erlebnis.', 'Beamer Heimkino', ER + ' teen papa paar', 500, 'tv technik', 'geb weih einzug', 'erlebnis'),
    ('Mini-Beamer', 'Klein, leicht und schnell aufgebaut, Filme auch im Kinderzimmer oder Garten.', 'Mini Beamer', ALLE_ERW + ' teen paar', 200, 'tv technik', 'geb weih', 'erlebnis'),
    ('Kinoabend-Box', 'Popcorn, Snacks und Knabbereien für den perfekten Filmabend.', 'Kinoabend Geschenkbox Popcorn', ALLE_ERW + ' teen paar', 30, 'tv suess', 'geb weih wicht danke', 'lustig'),
    ('Filmklassiker-Box', 'Die großen Lieblingsfilme gesammelt, für viele gemütliche Abende.', 'Filmklassiker Box Blu-ray', ALLE_ERW + ' paar', 50, 'tv gemuetlich', 'geb weih vat mutt', 'nuetzlich'),
    ('Serien-Komplettbox', 'Die Lieblingsserie von der ersten bis zur letzten Folge.', 'Serie Komplettbox', ALLE_ERW + ' teen', 100, 'tv', 'geb weih', 'nuetzlich'),
    ('Kopfhörer zum Fernsehen', 'Endlich laut genug hören, ohne dass der Rest der Familie mithört.', 'TV Kopfhörer kabellos Senioren', 'oma opa mama papa', 100, 'tv technik', 'geb weih', 'nuetzlich'),
    ('Fernbedienung mit großen Tasten', 'Leicht zu bedienen, kein Suchen nach den richtigen Knöpfen mehr.', 'Universalfernbedienung große Tasten', 'oma opa', 30, 'tv technik', 'geb weih', 'nuetzlich'),
    ('TV-Kissen mit Taschen', 'Fernbedienung, Snacks und Brille immer griffbereit auf dem Sofa.', 'Sofa Organizer Fernbedienung', ALLE_ERW + ' teen', 20, 'tv gemuetlich', 'geb weih wicht', 'lustig'),
    ('Ergonomische Maus', 'Schont das Handgelenk bei langen Tagen am Rechner.', 'ergonomische Maus kabellos', ALLE_ERW + ' teen', 50, 'pc buero', 'geb weih', 'nuetzlich'),
    ('Mechanische Tastatur', 'Fühlt sich beim Tippen einfach besser an, auch zum Zocken.', 'mechanische Tastatur', ER + ' teen kollege', 100, 'pc gaming', 'geb weih', 'nuetzlich'),
    ('Zweiter Monitor', 'Doppelt so viel Platz auf dem Bildschirm, im Homeoffice ein Traum.', 'Monitor 27 Zoll', ER + ' teen papa mama', 500, 'pc buero technik', 'geb weih', 'nuetzlich'),
    ('Webcam in HD', 'Scharfes Bild bei Videoanrufen mit Familie und Kollegen.', 'Webcam Full HD Mikrofon', ALLE_ERW + ' teen', 50, 'pc buero', 'geb weih', 'nuetzlich'),
    ('Externe SSD-Festplatte', 'Schnell, klein und sicher für alle Fotos und Dateien.', 'externe SSD 1TB', ALLE_ERW + ' teen', 100, 'pc technik foto', 'geb weih abschl', 'nuetzlich'),
    ('USB-Stick in lustiger Form', 'Speicher für Fotos und Dateien, mit einem Lächeln.', 'USB Stick lustig', ALLE_ERW + ' teen kind', 20, 'pc lustig', 'geb weih wicht', 'lustig'),
    ('Laptop-Rucksack', 'Gepolstertes Fach für den Laptop, bequem auf dem Weg zur Arbeit.', 'Laptop Rucksack', ALLE_ERW + ' teen', 100, 'pc buero reisen', 'geb weih schule abschl', 'nuetzlich'),
    ('Großes Mauspad für den Schreibtisch', 'Platz für Maus und Tastatur, sieht dazu richtig ordentlich aus.', 'XXL Mauspad', ALLE_ERW + ' teen', 20, 'pc gaming buero', 'geb weih wicht', 'nuetzlich'),
    ('Videospiel-Gutschein', 'Das Wunschspiel sucht man sich selbst aus, passt für jede Konsole.', 'Gaming Guthaben Geschenkkarte', 'teen kind mann partner freund', 50, 'gaming', 'geb weih ost', 'schnell'),
    ('Ladestation für Controller', 'Nie mehr leere Controller mitten im Spiel.', 'Controller Ladestation', 'teen kind mann partner', 30, 'gaming', 'geb weih wicht', 'nuetzlich'),
    ('Zusätzlicher Controller', 'Damit man endlich zu zweit spielen kann.', 'Controller kabellos', 'teen kind mann partner freund', 100, 'gaming', 'geb weih', 'lustig'),
    ('Gaming-Lampe mit Farbwechsel', 'Taucht das Zimmer in Gamer-Licht, passend zur Musik.', 'Gaming Lampe RGB', 'teen kind mann partner', 50, 'gaming deko', 'geb weih', 'lustig'),
    ('Handy-Hülle mit Kartenfach', 'Schützt das Handy und hat Platz für Karten.', 'Handyhülle Kartenfach', ALLE_ERW + ' teen', 20, 'handy mode', 'geb weih wicht', 'nuetzlich'),
    ('Ladestation für Handy und Uhr', 'Alles auf einmal laden, ohne Kabelsalat auf dem Nachttisch.', 'Ladestation 3 in 1', ALLE_ERW + ' teen', 50, 'handy technik', 'geb weih', 'nuetzlich'),
    ('Handy-Gimbal', 'Wackelfreie Videos vom Urlaub und von Familienfesten.', 'Gimbal Smartphone', ER + ' teen papa mama', 100, 'handy foto', 'geb weih', 'nuetzlich'),
    ('Sternenhimmel-Projektor', 'Zaubert Sterne an die Decke, zum Einschlafen und Träumen.', 'Sternenhimmel Projektor', ALLE_ERW + ' teen kind paar', 50, 'sterne schlaf deko', 'geb weih wicht', 'lustig'),
    ('Sternbilder-Buch', 'Welche Sterne sieht man heute Nacht? Mit drehbarer Sternkarte.', 'Sternbilder Buch Sternkarte', ALLE_ERW + ' teen kind', 20, 'sterne lesen', 'geb weih', 'nuetzlich'),
    ('Klangschale', 'Ein Ton, und der Kopf wird ruhig.', 'Klangschale Set', ALLE_ERW, 50, 'yoga', 'geb weih mutt', 'nuetzlich'),
    ('Gewichtsdecke', 'Fühlt sich an wie eine Umarmung, hilft beim Einschlafen.', 'Gewichtsdecke', ALLE_ERW + ' teen', 100, 'schlaf gemuetlich', 'geb weih', 'nuetzlich'),
    ('Tageslichtwecker', 'Weckt sanft mit Licht wie bei Sonnenaufgang.', 'Lichtwecker Sonnenaufgang', ALLE_ERW + ' teen', 100, 'schlaf technik', 'geb weih', 'nuetzlich'),
    ('Räucherbox für den Grill', 'Rauchiges Aroma aus jedem Grill, mit Holzchips.', 'Räucherbox Grill Holzchips', 'mann papa opa partner freund', 30, 'grillen', 'geb vat weih', 'nuetzlich'),
    ('Grill-Thermometer mit App', 'Das Steak wird genau richtig, das Handy sagt Bescheid.', 'Grillthermometer Bluetooth', 'mann papa opa partner freund', 50, 'grillen handy', 'geb vat weih', 'nuetzlich'),
    ('Grillschürze mit Spruch', 'Für den Grillmeister, der alles im Griff hat.', 'Grillschürze lustig', 'mann papa opa partner', 20, 'grillen lustig', 'geb vat wicht', 'lustig'),
    ('Pralinen selbst machen', 'Set mit Formen und Anleitung für eigene Pralinen.', 'Pralinen selber machen Set', ALLE_ERW + ' teen', 30, 'suess kochen kreativ', 'geb weih mutt val', 'selbst'),
    ('Süßigkeiten aus aller Welt', 'Eine Box voller Naschereien, die es hier sonst nicht gibt.', 'Süßigkeiten aus aller Welt Box', ALLE_ERW + ' teen kind', 30, 'suess lustig', 'geb weih wicht ost', 'lustig'),
    ('Gin-Tasting-Set (ab 18)', 'Mehrere kleine Flaschen zum Probieren, mit Tonic.', 'Gin Tasting Set', 'frau mann partner mama papa freund', 50, 'wein genuss', 'geb weih vat', 'erlebnis'),
    ('Cocktail-Shaker-Set (ab 18)', 'Shaker, Messbecher und Rezepte für die eigene Bar.', 'Cocktail Shaker Set', 'frau mann partner freund paar', 50, 'wein genuss', 'geb weih einzug', 'lustig'),
    ('Zelt für zwei', 'Leicht aufzubauen, für Festival, Garten oder Wochenendtour.', 'Zelt 2 Personen', ER + ' teen paar', 200, 'camping draussen', 'geb weih', 'erlebnis'),
    # Höhere Budgets je Interesse (Toni 10.12.: bei „bis 500 €“ keine Stirnlampe)
    ('Kaffeemühle mit Kegelmahlwerk', 'Frisch gemahlen schmeckt jeder Kaffee besser, fein einstellbar.', 'Kaffeemühle elektrisch Kegelmahlwerk', ALLE_ERW + ' paar', 200, 'kaffee genuss', 'geb weih einzug', 'nuetzlich'),
    ('Sous-Vide-Garer', 'Fleisch und Gemüse auf den Punkt gegart, wie im Restaurant.', 'Sous Vide Stick', ALLE_ERW + ' paar', 200, 'kochen genuss', 'geb weih einzug', 'nuetzlich'),
    ('Japanisches Messerset', 'Scharfe Klingen, die das Kochen zum Vergnügen machen.', 'Japanisches Messerset Damast', ALLE_ERW + ' paar', 500, 'kochen', 'geb weih einzug hoch', 'nuetzlich'),
    ('Küchenmaschine mit Kochfunktion', 'Rührt, kocht und dünstet, fast wie ein zweiter Koch.', 'Küchenmaschine mit Kochfunktion', ALLE_ERW + ' paar', 9999, 'kochen technik', 'geb weih hoch einzug mutt', 'nuetzlich'),
    ('Softeismaschine', 'Cremiges Softeis zu Hause, ein Spaß für die ganze Familie.', 'Softeismaschine', ALLE_ERW + ' paar', 200, 'suess kochen', 'geb einzug mutt vat', 'lustig'),
    ('Schokoladenbrunnen', 'Obst eintauchen, naschen, lachen, das Highlight jeder Feier.', 'Schokoladenbrunnen', ALLE_ERW + ' paar teen', 100, 'suess lustig', 'geb weih einzug', 'lustig'),
    ('Weinkühlschrank (ab 18)', 'Jede Flasche immer genau richtig temperiert.', 'Weinkühlschrank', 'frau mann partner mama papa paar', 500, 'wein genuss', 'geb weih einzug hoch', 'nuetzlich'),
    ('Bierzapfanlage für zu Hause (ab 18)', 'Frisch gezapftes Bier auf der Terrasse, wie in der Kneipe.', 'Bierzapfanlage', 'mann papa opa partner freund paar', 500, 'wein grillen', 'geb vat einzug', 'lustig'),
    ('Champagner in Geschenkbox (ab 18)', 'Für ganz besondere Momente zum Anstoßen.', 'Champagner Geschenkbox', 'frau mann partner mama papa paar', 200, 'wein genuss', 'geb weih hoch jahr jubi', 'nuetzlich'),
    ('Relaxsessel mit Aufstehhilfe', 'Bequem zurücklehnen und auf Knopfdruck leicht wieder aufstehen.', 'Relaxsessel Aufstehhilfe elektrisch', 'oma opa', 9999, 'gemuetlich schlaf', 'geb weih rente', 'nuetzlich'),
    ('Elektrischer Kamin', 'Flackerndes Kaminfeuer und wohlige Wärme, ganz ohne Holz.', 'Elektrokamin', ALLE_ERW + ' paar', 500, 'gemuetlich deko', 'weih einzug', 'nuetzlich'),
    ('Riesen-Sitzsack', 'Der gemütlichste Platz zum Fernsehen, Lesen und Zocken.', 'Sitzsack XXL', ALLE_ERW + ' teen kind paar', 200, 'gemuetlich tv gaming', 'geb weih einzug', 'lustig'),
    ('Töpferscheibe', 'Eigene Schalen und Becher formen, Entspannung pur.', 'Töpferscheibe elektrisch', 'frau mama oma teen partner', 200, 'kreativ', 'geb weih mutt', 'erlebnis'),
    ('Grafiktablett mit Display', 'Direkt auf dem Bildschirm zeichnen, wie auf Papier.', 'Grafiktablett mit Display', 'teen frau mann partner', 500, 'kreativ pc technik', 'geb weih abschl', 'nuetzlich'),
    ('Stickmaschine', 'Namen und Motive auf Kissen, Handtücher und Shirts sticken.', 'Stickmaschine', 'frau mama oma', 500, 'kreativ', 'geb weih mutt', 'nuetzlich'),
    ('Akku-Rasenmäher', 'Leise, ohne Kabel und ohne Benzin den Rasen mähen.', 'Akku Rasenmäher', 'papa opa mama oma paar mann', 500, 'garten', 'geb vat mutt einzug', 'nuetzlich'),
    ('Mähroboter', 'Der Rasen mäht sich von selbst, man selbst genießt den Garten.', 'Mähroboter', 'papa opa mama oma paar mann', 9999, 'garten technik', 'geb vat mutt einzug rente', 'nuetzlich'),
    ('Gewächshaus für den Garten', 'Tomaten, Gurken und Kräuter schon im Frühjahr.', 'Gewächshaus Garten', 'oma opa mama papa paar', 500, 'garten', 'geb mutt vat rente', 'nuetzlich'),
    ('Gartenlounge-Set', 'Gemütliche Sommerabende draußen mit Familie und Freunden.', 'Gartenlounge Set', 'paar mama papa oma opa', 9999, 'garten draussen gemuetlich', 'geb mutt vat einzug hoch', 'nuetzlich'),
    ('Hochdruckreiniger', 'Terrasse, Auto und Fahrrad im Handumdrehen sauber.', 'Hochdruckreiniger', 'mann papa opa paar', 200, 'garten heimwerken fahrzeug', 'geb vat einzug', 'nuetzlich'),
    ('E-Reader mit Stift', 'Bücher lesen und Notizen direkt hineinschreiben.', 'E-Reader mit Stift', ALLE_ERW + ' teen', 500, 'lesen technik buero', 'geb weih abschl', 'nuetzlich'),
    ('Bücherregal aus Massivholz', 'Ein schöner Platz für die Lieblingsbücher.', 'Bücherregal Massivholz', ALLE_ERW + ' paar', 200, 'lesen deko', 'geb weih einzug', 'nuetzlich'),
    ('Tischkicker', 'Spannende Duelle für Familie, Freunde und Büro.', 'Tischkicker', ALLE_ERW + ' teen kind paar', 500, 'spiele lustig fan', 'geb weih', 'lustig'),
    ('Elektronischer Dartautomat', 'Zählt automatisch, für Spieleabende mit Freunden.', 'Dartautomat elektronisch', ALLE_ERW + ' teen paar', 200, 'spiele lustig', 'geb weih vat', 'lustig'),
    ('Air-Hockey-Tisch', 'Schnelle Spiele mit viel Gelächter.', 'Air Hockey Tisch', 'teen kind mann partner paar papa', 500, 'spiele lustig', 'geb weih', 'lustig'),
    ('Karaoke-Maschine', 'Zwei Mikrofone, Lautsprecher und Lichter, die Party kann kommen.', 'Karaoke Maschine 2 Mikrofone', ALLE_ERW + ' teen kind paar', 200, 'musik lustig', 'geb weih', 'lustig'),
    ('Aufblasbarer Whirlpool', 'Sprudelndes Wellness-Gefühl im eigenen Garten.', 'aufblasbarer Whirlpool', 'paar mama papa partner frau mann', 500, 'beauty erlebnis draussen', 'geb mutt vat einzug hoch', 'erlebnis'),
    ('Massagesessel', 'Rücken, Nacken und Beine verwöhnen, jeden Abend.', 'Massagesessel', 'mama papa oma opa paar partner', 9999, 'beauty gemuetlich schlaf', 'geb weih rente', 'nuetzlich'),
    ('Multistyler für die Haare', 'Föhnen, Locken und Glätten mit einem Gerät.', 'Multistyler Haare Warmluft', 'frau mama partner teen', 500, 'beauty mode', 'geb weih mutt', 'nuetzlich'),
    ('Erlebnisgutschein Wellness-Wochenende', 'Zwei Tage Ruhe, Sauna und Verwöhnen zu zweit.', 'Erlebnisgutschein Wellness Wochenende', 'paar mama papa partner frau mann oma opa', 500, 'erlebnis beauty reisen', 'geb weih hoch jahr mutt', 'erlebnis'),
    ('Erlebnisgutschein Kurzurlaub', 'Ein paar Tage raus, das Ziel sucht man sich selbst aus.', 'Gutschein Kurzurlaub Hotel', 'paar mama papa partner oma opa', 200, 'erlebnis reisen', 'geb weih hoch jahr rente', 'erlebnis'),
    ('Erlebnisgutschein Fallschirmsprung', 'Ein Sprung, den man nie vergisst.', 'Erlebnisgutschein Fallschirmsprung', 'mann frau partner freund teen', 500, 'erlebnis', 'geb weih abschl', 'erlebnis'),
    ('Erlebnisgutschein Ballonfahrt', 'Über den Wolken schweben, ein Erlebnis fürs Leben.', 'Erlebnisgutschein Ballonfahrt', ALLE_ERW + ' paar', 500, 'erlebnis reisen draussen', 'geb weih hoch jahr rente jubi', 'erlebnis'),
    ('Koffer-Set in drei Größen', 'Für Wochenendtrip und großen Urlaub, ineinander verstaubar.', 'Koffer Set 3 teilig Hartschale', ALLE_ERW + ' paar', 500, 'reisen', 'geb weih hoch rente abschl', 'nuetzlich'),
    ('Aluminium-Handgepäckkoffer', 'Robust, edel und passt in jedes Flugzeug-Gepäckfach.', 'Aluminium Koffer Handgepäck', ALLE_ERW + ' teen', 500, 'reisen mode', 'geb weih abschl rente', 'nuetzlich'),
    ('Action-Kamera', 'Unterwasser, beim Skifahren oder auf dem Rad, alles in 4K.', 'Action Cam 4K wasserdicht', ER + ' teen papa', 500, 'reisen foto fitness', 'geb weih abschl', 'erlebnis'),
    ('Gaming-Monitor', 'Flüssige Bilder und schnelle Reaktion für jedes Spiel.', 'Gaming Monitor 144Hz', 'teen mann partner freund', 500, 'gaming pc', 'geb weih', 'nuetzlich'),
    ('Gaming-PC', 'Der große Traum jedes PC-Spielers.', 'Gaming PC', 'teen mann partner', 9999, 'gaming pc technik', 'geb weih abschl', 'lustig'),
    ('VR-Brille', 'Mitten im Spiel stehen statt nur davor.', 'VR Brille', 'teen mann partner freund papa', 500, 'gaming technik', 'geb weih', 'erlebnis'),
    ('Rennlenkrad mit Pedalen', 'Echtes Rennfeeling für Konsole und PC.', 'Lenkrad Pedale PS5 PC', 'teen mann partner papa', 500, 'gaming fahrzeug', 'geb weih', 'lustig'),
    ('Westerngitarre', 'Am Lagerfeuer oder auf dem Sofa, das Lieblingslied selbst spielen.', 'Westerngitarre Set', ALLE_ERW + ' teen', 200, 'musik kreativ', 'geb weih', 'erlebnis'),
    ('Kompakte Stereoanlage', 'Radio, CD und Bluetooth in einem schönen Gerät.', 'Kompaktanlage CD Bluetooth DAB', ALLE_ERW + ' paar', 500, 'musik technik', 'geb weih einzug rente', 'nuetzlich'),
    ('E-Drum-Set', 'Schlagzeug spielen mit Kopfhörern, die Nachbarn bleiben entspannt.', 'E-Drum Set Einsteiger', 'teen mann partner kind', 500, 'musik', 'geb weih', 'lustig'),
    ('Klappbares Laufband', 'Laufen bei jedem Wetter, passt danach unters Sofa.', 'Laufband klappbar', ALLE_ERW + ' teen', 500, 'fitness', 'geb weih', 'nuetzlich'),
    ('Rudergerät', 'Trainiert den ganzen Körper, schonend für die Gelenke.', 'Rudergerät', ALLE_ERW + ' teen', 500, 'fitness', 'geb weih', 'nuetzlich'),
    ('Verstellbare Hanteln', 'Ein Paar Hanteln, viele Gewichte, platzsparend.', 'verstellbare Hanteln Set', 'mann frau partner teen freund', 200, 'fitness', 'geb weih', 'nuetzlich'),
    ('GPS-Sportuhr', 'Strecke, Tempo und Puls beim Laufen und Radeln.', 'GPS Sportuhr', ER + ' teen papa mama', 500, 'fitness technik handy', 'geb weih', 'nuetzlich'),
    ('Original-Trikot des Lieblingsvereins', 'Mit Namen und Nummer, für jedes Spiel.', 'Fußball Trikot Original', 'mann papa opa partner teen kind freund', 200, 'fan mode', 'geb weih vat', 'nuetzlich'),
    ('Futterautomat mit Kamera', 'Haustier füttern und sehen, auch von unterwegs.', 'Futterautomat Kamera', ALLE_ERW + ' teen', 200, 'tiere technik handy', 'geb weih', 'nuetzlich'),
    ('Orthopädisches Hundebett', 'Ein Lieblingsplatz, der die Gelenke schont.', 'orthopädisches Hundebett', ALLE_ERW + ' teen', 200, 'tiere', 'geb weih', 'nuetzlich'),
    ('Großer Kratzbaum', 'Klettern, schlafen, kratzen, das Katzenparadies.', 'Kratzbaum groß', ALLE_ERW + ' teen kind', 200, 'tiere', 'geb weih einzug', 'nuetzlich'),
    ('Aquarium-Komplettset', 'Eine kleine Unterwasserwelt im Wohnzimmer.', 'Aquarium Komplettset', ALLE_ERW + ' teen kind', 200, 'tiere deko', 'geb weih', 'erlebnis'),
    ('Akku-Werkzeug-Kombiset', 'Bohrschrauber, Säge und Schleifer mit einem Akku.', 'Akku Werkzeug Set Kombi', 'mann papa opa partner frau', 500, 'heimwerken', 'geb weih vat einzug', 'nuetzlich'),
    ('Kappsäge', 'Präzise Schnitte für Leisten, Bretter und Bastelprojekte.', 'Kappsäge Zugfunktion', 'mann papa opa partner', 500, 'heimwerken', 'geb weih vat', 'nuetzlich'),
    ('Werkbank', 'Ein fester Platz zum Werkeln, mit Schraubstock.', 'Werkbank Schraubstock', 'mann papa opa partner', 200, 'heimwerken', 'geb weih vat einzug', 'nuetzlich'),
    ('Fotodrucker', 'Lieblingsfotos vom Handy direkt in Fotoqualität drucken.', 'Fotodrucker Smartphone', ALLE_ERW + ' teen', 200, 'foto handy', 'geb weih', 'nuetzlich'),
    ('Objektiv für die Kamera', 'Neue Blickwinkel für noch schönere Fotos.', 'Objektiv Systemkamera', ER + ' papa teen', 500, 'foto', 'geb weih', 'nuetzlich'),
    ('Lederhandtasche einer Marke', 'Ein Klassiker, der jedes Outfit schöner macht.', 'Leder Handtasche Damen', 'frau mama partner oma', 500, 'mode', 'geb weih mutt jahr', 'nuetzlich'),
    ('Goldkette', 'Ein Schmuckstück für ein Leben lang.', 'Goldkette 585', 'frau mama partner oma', 9999, 'mode', 'geb weih mutt jahr hoch', 'nuetzlich'),
    ('Lederjacke', 'Zeitlos, warm und mit jedem Jahr schöner.', 'Lederjacke', ER + ' teen', 500, 'mode fahrzeug', 'geb weih', 'nuetzlich'),
    ('Automatikuhr', 'Eine besondere Uhr für besondere Anlässe.', 'Automatikuhr', ER + ' mama papa opa', 9999, 'mode', 'geb weih abschl jubi rente hoch', 'nuetzlich'),
    ('E-Bike', 'Mühelos Rad fahren, auch den Berg hinauf.', 'E-Bike', ALLE_ERW + ' paar', 9999, 'fahrzeug fitness draussen', 'geb weih rente', 'nuetzlich'),
    ('E-Scooter', 'Schnell und leise durch die Stadt.', 'E-Scooter Straßenzulassung', 'teen mann frau partner freund', 500, 'fahrzeug technik', 'geb weih abschl', 'lustig'),
    ('Fahrradträger für die Anhängerkupplung', 'Räder einfach mitnehmen, in den Urlaub oder zum Ausflug.', 'Fahrradträger Anhängerkupplung', 'paar mama papa mann partner', 500, 'fahrzeug reisen', 'geb weih vat', 'nuetzlich'),
    ('Motorradhelm', 'Sicherheit und Stil für jede Tour.', 'Motorradhelm', 'mann frau partner teen', 500, 'fahrzeug', 'geb weih fuehr', 'nuetzlich'),
    ('Navigationsgerät fürs Auto', 'Immer den richtigen Weg, mit Stauinfos.', 'Navigationsgerät Auto', ALLE_ERW, 200, 'fahrzeug technik', 'geb weih fuehr rente', 'nuetzlich'),
    ('Höhenverstellbarer Schreibtisch', 'Abwechselnd sitzen und stehen, der Rücken sagt Danke.', 'Schreibtisch höhenverstellbar elektrisch', ALLE_ERW + ' teen', 500, 'buero pc', 'geb weih', 'nuetzlich'),
    ('Ergonomischer Bürostuhl', 'Bequem sitzen, auch an langen Arbeitstagen.', 'Bürostuhl ergonomisch', ALLE_ERW + ' teen', 500, 'buero pc', 'geb weih', 'nuetzlich'),
    ('Laptop', 'Für Schule, Studium, Arbeit und Videoanrufe.', 'Laptop', ALLE_ERW + ' teen', 9999, 'pc technik buero', 'geb weih abschl schule', 'nuetzlich'),
    ('Drucker mit Scanner', 'Drucken, scannen und kopieren, auch vom Handy aus.', 'Multifunktionsdrucker WLAN', ALLE_ERW + ' teen', 200, 'pc buero', 'geb weih einzug schule', 'nuetzlich'),
    ('Netzwerkfestplatte', 'Alle Fotos der Familie sicher an einem Ort.', 'NAS Netzwerkspeicher', 'mann papa partner', 500, 'pc technik foto', 'geb weih', 'nuetzlich'),
    ('Smartphone der Mittelklasse', 'Gute Kamera, großer Akku, alles was man braucht.', 'Smartphone', ALLE_ERW + ' teen', 500, 'handy technik', 'geb weih abschl', 'nuetzlich'),
    ('Spitzen-Smartphone', 'Die beste Kamera und das schnellste Handy.', 'Smartphone Flaggschiff', ALLE_ERW + ' teen', 9999, 'handy technik foto', 'geb weih abschl', 'nuetzlich'),
    ('Designer-Stehlampe', 'Ein echter Hingucker, der das Zimmer warm erleuchtet.', 'Designer Stehlampe', ALLE_ERW + ' paar', 200, 'deko gemuetlich', 'geb weih einzug', 'nuetzlich'),
    ('Großer Teppich', 'Macht jedes Zimmer gemütlicher und wärmer.', 'Teppich Wohnzimmer', ALLE_ERW + ' paar', 200, 'deko gemuetlich', 'weih einzug', 'nuetzlich'),
    ('Große Wanduhr', 'Ein Blickfang an der Wohnzimmerwand.', 'Wanduhr groß modern', ALLE_ERW + ' paar', 200, 'deko', 'einzug weih geb', 'nuetzlich'),
    ('Leinwandbild fürs Wohnzimmer', 'Kunst an der Wand, die zur Einrichtung passt.', 'Leinwandbild groß', ALLE_ERW + ' paar', 200, 'deko', 'einzug weih geb hoch', 'nuetzlich'),
    ('Matratzen-Topper', 'Schläft sich wie im Hotelbett.', 'Matratzen Topper', ALLE_ERW + ' paar', 200, 'schlaf gemuetlich', 'weih einzug geb', 'nuetzlich'),
    ('Daunenbettdecke', 'Leicht, warm und unglaublich kuschelig.', 'Daunenbettdecke', ALLE_ERW + ' paar', 200, 'schlaf gemuetlich', 'weih einzug geb hoch', 'nuetzlich'),
    ('Neue Matratze', 'Erholt aufwachen, jeden Morgen.', 'Matratze 7 Zonen', ALLE_ERW + ' paar teen', 500, 'schlaf', 'weih einzug', 'nuetzlich'),
    ('Meditationskissen mit Matte', 'Ein fester Platz für Ruhe und Atmen.', 'Meditationskissen Set', ALLE_ERW, 100, 'yoga', 'geb weih mutt', 'nuetzlich'),
    ('Yogamatte aus Kork', 'Rutschfest, natürlich und angenehm warm.', 'Yogamatte Kork', ALLE_ERW + ' teen', 100, 'yoga fitness', 'geb weih mutt', 'nuetzlich'),
    ('Aerial-Yoga-Tuch', 'Yoga in der Luft, für Mutige und Neugierige.', 'Aerial Yoga Tuch Set', 'frau mama partner teen freund', 200, 'yoga fitness', 'geb weih', 'erlebnis'),
    ('Infrarotkabine für zu Hause', 'Wohltuende Wärme nach einem langen Tag.', 'Infrarotkabine', ALLE_ERW + ' paar', 9999, 'yoga beauty schlaf', 'geb weih rente', 'erlebnis'),
    ('Kühlbox mit Strom', 'Kühlt im Auto und auf dem Campingplatz.', 'Kühlbox elektrisch Kompressor', 'paar mama papa mann partner', 500, 'camping reisen', 'geb vat', 'nuetzlich'),
    ('Tragbare Powerstation', 'Strom für Kühlbox, Licht und Handy, mitten in der Natur.', 'Powerstation tragbar', ER + ' papa', 500, 'camping technik handy', 'geb weih vat', 'nuetzlich'),
    ('Aufblasbares Kajak', 'Aufs Wasser, wann immer man will, passt in den Kofferraum.', 'aufblasbares Kajak', ER + ' teen papa paar', 500, 'camping draussen fitness', 'geb vat', 'erlebnis'),
    ('Dachzelt', 'Übernachten mit Aussicht, überall wo das Auto steht.', 'Dachzelt', ER + ' paar', 9999, 'camping reisen fahrzeug', 'geb', 'erlebnis'),
    ('Teleskop mit Nachführung', 'Findet Planeten und Galaxien von selbst.', 'Teleskop GoTo', ER + ' papa opa teen', 500, 'sterne technik', 'geb weih rente', 'erlebnis'),
    ('Großes Astro-Fernglas', 'Mond, Sternhaufen und Kometen in beeindruckender Klarheit.', 'Fernglas Astronomie 15x70', ER + ' papa opa teen', 200, 'sterne draussen', 'geb weih', 'erlebnis'),
    ('Großes Spiegelteleskop', 'Für echte Sternengucker, die tief ins All schauen wollen.', 'Dobson Teleskop', ER + ' papa opa', 9999, 'sterne technik', 'geb weih rente', 'erlebnis'),
    ('Soundbar mit Raumklang', 'Kinoklang, der den ganzen Raum füllt.', 'Soundbar Dolby Atmos', ALLE_ERW + ' paar', 500, 'tv musik technik', 'geb weih einzug', 'nuetzlich'),
    ('4K-Beamer', 'Riesiges, scharfes Bild für echtes Kino zu Hause.', '4K Beamer', ER + ' papa paar', 9999, 'tv technik', 'geb weih einzug', 'erlebnis'),
    ('TV-Lowboard', 'Ordnung unterm Fernseher und Platz für alles.', 'TV Lowboard', ALLE_ERW + ' paar', 200, 'tv deko', 'einzug weih', 'nuetzlich'),
    ('Kugelgrill', 'Der Klassiker für saftiges Grillgut mit Deckel.', 'Kugelgrill', ER + ' papa opa paar', 200, 'grillen draussen', 'geb vat einzug', 'nuetzlich'),
    ('Smoker-Grill', 'Langsam geräuchert, zart wie im Barbecue-Restaurant.', 'Smoker Grill', ER + ' papa opa', 500, 'grillen draussen', 'geb vat', 'erlebnis'),
    ('Plancha-Grillplatte', 'Fisch, Gemüse und Steak auf der heißen Platte.', 'Plancha Grillplatte', ER + ' papa paar', 200, 'grillen kochen', 'geb vat', 'nuetzlich'),
    # Selbst gemacht: Zubehör von Amazon, das Geschenk macht man selbst
    ('Backmischung im Glas', 'Zutaten für Kekse schichtweise ins Glas, mit Rezept-Anhänger. Sieht toll aus und schmeckt doppelt.', 'Bügelglas 1 Liter Set', ALLE_ERW + ' teen', 10, 'kochen genuss', 'weih wicht niko geb danke gast lehrer', 'selbst'),
    ('Selbstgebackene Plätzchen in der Keksdose', 'Lieblingsplätzchen backen und in einer hübschen Dose verschenken.', 'Keksdose Weihnachten', ALLE_ERW + ' teen', 10, 'kochen genuss', 'weih wicht niko danke lehrer', 'selbst'),
    ('Fotobuch mit gemeinsamen Erinnerungen', 'Die schönsten Fotos einkleben und mit kleinen Sprüchen beschriften.', 'Fotoalbum zum Einkleben', 'oma opa mama papa partner paar freund', 30, 'gemuetlich kreativ', 'geb weih mutt vat jahr hoch', 'selbst'),
    ('Gutscheinheft selbst gestalten', 'Gutscheine für Zeit zusammen: Kochen, Vorlesen, Ausflug. Kostet wenig, bedeutet viel.', 'Gutscheinkarten blanko', ALLE_ERW + ' paar', 5, 'erlebnis', 'geb weih mutt vat val jahr', 'selbst'),
    ('Glas voller guter Gründe', 'Kleine Zettel mit Gründen, warum du die Person magst, gerollt in einem Glas.', 'Glas mit Korken Röllchen Zettel', 'partner oma opa mama papa freund', 10, 'gemuetlich', 'geb val mutt vat jahr weih', 'selbst'),
    ('Selbst gemachte Badekugeln', 'Duftende Badekugeln aus wenigen Zutaten, hübsch verpackt.', 'Badekugeln selber machen Set', 'frau mama oma freund teen partner', 20, 'beauty kreativ', 'geb weih mutt wicht', 'selbst'),
    ('Selbst gegossene Kerzen', 'Eigene Kerzen in Lieblingsfarben, im Glas oder als Stumpen.', 'Kerzen gießen Set', ALLE_ERW + ' teen', 20, 'kreativ gemuetlich', 'geb weih wicht danke', 'selbst'),
    ('Selbst gemachte Seife', 'Seife mit Duft und Blüten, schön verpackt ein echter Hingucker.', 'Seife selber machen Set', 'frau mama oma freund teen', 20, 'beauty kreativ', 'geb weih mutt danke', 'selbst'),
    ('Eingekochte Marmelade', 'Lieblingsmarmelade einkochen und mit hübschem Etikett verschenken.', 'Marmeladengläser Set Etiketten', ALLE_ERW, 10, 'kochen genuss', 'weih danke gast lehrer mutt', 'selbst'),
    ('Kräutersalz im Gewürzglas', 'Getrocknete Kräuter mit Salz mischen, fertig ist das Mitbringsel.', 'Gewürzgläser Set Etiketten', ALLE_ERW, 10, 'kochen', 'weih danke gast einzug', 'selbst'),
    ('Gestrickter Schal', 'Mit Herz gestrickt, wärmt doppelt. Das Set bringt alles mit.', 'Strickset Schal Anfänger', ALLE_ERW + ' teen kind', 30, 'kreativ gemuetlich', 'geb weih', 'selbst'),
    ('Foto-Collage im Bilderrahmen', 'Lieblingsfotos zusammen in einem großen Rahmen.', 'Bilderrahmen Collage mehrere Fotos', 'oma opa mama papa partner paar', 30, 'gemuetlich kreativ', 'geb weih mutt vat jahr', 'selbst'),
    ('Bemalte Tasse', 'Mit Porzellanstiften selbst bemalt, im Backofen eingebrannt.', 'Porzellanstifte Set', ALLE_ERW + ' teen kind', 10, 'kreativ', 'geb weih mutt vat lehrer', 'selbst'),
]

# Gönn dir selbst was (Toni 10.12.): eigene Probeabos des Besuchers, nur über die offiziellen Aktionsseiten
GOENN = [
    ('📦', 'Prime kostenlos testen', 'Schneller Versand und Filme, praktisch, wenn ein Geschenk schnell da sein soll.', 'https://www.amazon.de/primegratistesten'),
    ('🎧', 'Audible kostenlos testen', 'Hörbücher für Spaziergang, Küche und Sofa.', 'https://www.amazon.de/dp/B00NTQ6K7E'),
    ('📚', 'Kindle Unlimited testen', 'Viele E-Books zum Ausprobieren, auch auf dem Handy.', 'https://www.amazon.de/kindleunlimited'),
    ('🎵', 'Music Unlimited testen', 'Lieblingsmusik ohne Werbung, auch für gemütliche Abende.', 'https://www.amazon.de/AmazonMusicUnlimited'),
]


# Zusatz-Interessen nur im Finder (Toni 10.12.: „Entertainment TV, PC, Video spielen … so groß wie möglich“).
# (Schlüssel, Name, Regel auf Name + Amazon-Suche). Ideen aus NEU tragen die Schlüssel direkt.
EXTRA_MAG = [
    ('tv', 'Filme, Serien & TV', r'\bfilm(?!e für)|serie\b|serien|\bkino|fernseh|\btv\b|streaming|popcorn|beamer|soundbar|blu-ray|\bdvd'),
    ('pc', 'Computer & PC', r'\bpc\b|computer|laptop|notebook|tastatur|\bmaus\b|mauspad|monitor|webcam|festplatte|\bssd\b|\busb'),
    ('handy', 'Handy & Smartphone', r'handy|smartphone|powerbank|ladegerät|ladekabel|selfie|kabelloses laden'),
    ('suess', 'Schokolade & Süßes', r'schoko|praline|bonbon|\bkeks|plätzchen|lebkuchen|fruchtgummi|marzipan|süßigkeit|nasch'),
    ('grillen', 'Grillen & BBQ', r'grill|\bbbq|smoker|marshmallow'),
    ('wein', 'Wein, Bier & Drinks (ab 18)', r'\bwein|\bbier\b|craft.beer|\bgin\b|whisky|likör|\brum\b|\bsekt|cocktail|prosecco'),
    ('deko', 'Wohnen & Deko', r'deko|\bvase|kerze|bilderrahmen|lichterkette|raumduft|windlicht|poster'),
    ('schlaf', 'Schlafen & Entspannen', r'schlaf|kopfkissen|bettwäsche|nackenkissen|wärmflasche|gewichtsdecke'),
    ('yoga', 'Yoga & Achtsamkeit', r'yoga|meditation|achtsam|klangschale'),
    ('camping', 'Camping & Wandern', r'camping|\bzelt\b|schlafsack|wander|kompass|stirnlampe'),
    ('sterne', 'Sterne & Weltall', r'\bstern|teleskop|planet|\bmond|weltall|astronaut|rakete'),
]
_EXTRA_RE = [(k, re.compile(r)) for k, _, r in EXTRA_MAG]
# Liste für den Finder: Gaming heißt hier „Gaming & Videospiele“ (Toni: „Video spielen“)
FINDER_MAG = [(k, 'Gaming & Videospiele' if k == 'gaming' else t) for k, t in MAG] + [(k, t) for k, t, _ in EXTRA_MAG]


def _rate(n, q, m):
    """Vermutete Amazon-Kategorie → (Kürzel, Provision in %). Nur für Gleichstand, Toni-Zahlen 10.12."""
    s = (n + ' ' + q).lower()
    if re.search(r'gutschein|geschenkkarte', s):
        return 'gutschein', 0
    if re.search(r'spielkonsole|konsole|videospiel|controller', s) or ('gaming' in m and re.search(r'spiel', s)):
        return 'games', 1
    if re.search(r'kopfhörer|ohrhörer|lautsprecher|smartwatch|tablet|e-reader|handy|powerbank|fitness-armband|fitness tracker|dashcam', s):
        return 'elektronik', 2.5
    if re.search(r'saugroboter|staubsauger|kaffeevollautomat|küchenmaschine|kühlschrank|waschmaschine', s):
        return 'grossgeraete', 2.5
    if re.search(r'schokolade|praline|bohnen|honig|gewürz|marmelade|salz|sauce|soße|pasta|nudel|keks|lebkuchen|mandel|bonbon|snack|nüsse|olivenöl|tee-|teeset|tee set|kaffee geschenk|wein|bier|likör|gin', s) and 'glas' not in s:
        return 'lebensmittel', 1
    if 'mode' in m and re.search(r'kette|schmuck|armband|ohrring|anhänger', s):
        return 'schmuck', 5
    if 'mode' in m or re.search(r'socken|schal|mütze|handschuh|pullover|pulli|jacke|hausschuhe|pantoffel|uhr\b|armbanduhr|tasche|shirt|schuhe', s):
        return 'mode', 6
    if set(m) & {'garten', 'heimwerken', 'kochen', 'lesen', 'gemuetlich'} or re.search(r'buch|tasse|kanne|decke|kissen|kerze|lampe|pflanze|werkzeug|backform|pfanne|messer|bettwäsche|sessel', s):
        return 'wohnen', 5
    if set(m) & {'beauty', 'fitness'}:
        return 'beauty-sport', 4
    return 'sonstiges', 3


def _art(i):
    """Geschenk-Art, vorsichtig vergeben (lieber leer als falsch)."""
    if i.get('art'):
        return [i['art']]
    s = (i['n'] + ' ' + i.get('q', '')).lower()
    out = []
    if 'lustig' in i['m']:
        out.append('lustig')
    if 'erlebnis' in i['m'] or re.search(r'gutschein|kurs|ticket|erlebnis|workshop', s):
        out.append('erlebnis')
    if set(i['m']) & {'technik', 'kochen', 'garten', 'heimwerken', 'buero', 'fahrzeug', 'reisen'} or re.search(
            r'lampe|decke|hausschuhe|pantoffel|thermo|flasche|organizer|halter|tasche|schirm|handschuh|messer|kanne|ladegerät|powerbank|wärm', s):
        out.append('nuetzlich')
    if re.search(r'gutschein', s):
        out.append('schnell')
    return out


def _saison(i):
    s = (i['n'] + ' ' + i.get('q', '')).lower()
    if re.search(r'weihnacht|advent|glühwein|lebkuchen|christbaum|nikolaus|winter|schnee|plätzchen|spekulatius|baumschmuck|wichtel|xmas|rentier', s) \
            or (i['a'] and set(i['a']) <= {'weih', 'niko', 'wicht'}):
        return 'winter'
    if re.search(r'oster|hasen?\b', s) and set(i['a']) <= {'ost', 'geb'}:
        return 'ostern'
    return ''


def ideen():
    out, gesehen = [], set()
    roh = [  # NEU zuerst: bei gleicher Amazon-Suche gewinnt die neue Fassung mit Geschenk-Art
        dict(n=n, t=t, q=q, w=sorted(set(w.split())), b=b, m=m.split(), a=sorted(set(a.split())), art=art)
        for n, t, q, w, b, m, a, art in NEU] + [
        dict(n=n, t=t, q=q, w=sorted(set(w.split())), b=bd[0], bd=list(bd), m=m.split(), a=sorted(set(a.split())), art=art)
        for n, t, q, w, bd, m, a, art in TEUER] + [dict(i) for i in ALLE_IDEEN]
    namen = set()  # gleicher Name nur einmal (30.12.), sonst stünden zwei gleiche Karten nebeneinander
    for i in roh:
        key = re.sub(r'\W+', ' ', (i.get('q') or i['n']).lower()).strip()
        if key in gesehen or i['n'].lower() in namen:  # doppelte Amazon-Suche oder doppelter Name
            continue
        gesehen.add(key)
        namen.add(i['n'].lower())
        if i['n'] in NICHT_KOLLEGE:
            i['w'] = [w for w in i['w'] if w != 'kollege']
        txt = (i['n'] + ' ' + (i.get('q') or '')).lower()
        i['m'] = list(i['m']) + [k for k, r in _EXTRA_RE if k not in i['m'] and r.search(txt)]
        for k, weg in (('sterne', 'wanderstöcke'), ('camping', 'spielzelt'), ('camping', 'kamera-rucksack')):
            if k in i['m'] and weg in txt:
                i['m'].remove(k)  # Fehltreffer der Wortregeln
        if 'wein' in i['m'] and not re.search(r'ab 18|glas|gläser|zubehör|korken|kühler|steine|shaker', txt):
            i['m'].remove('wein')  # Getränk ohne „(ab 18)“ im Namen: lieber nicht unter Drinks
        k, p = _rate(i['n'], i.get('q', ''), i['m'])
        d = dict(n=i['n'], t=i['t'], q=i.get('q', ''), w=i['w'], b=i['b'], m=i['m'], a=i['a'], r=_art(i), s=_saison(i), k=k, p=p,
                 bd=i.get('bd') or baender(i['n'], i['b']))
        if i.get('u'):
            d['u'] = i['u']
        out.append(d)
    return out


def ohne_striche(s):
    """Toni 10.12.: keine Gedankenstriche, stattdessen Kommas."""
    return re.sub(r'\s+[–—]\s+', ', ', s).replace('–', '-')


def export():
    """Kompakte Liste für den Browser: [Name, Text, Suche, wer, bis €, mag, anlass, art, saison, prov, shop-url,
    Produkt (setzt build.py), Preisspannen]."""
    return [[ohne_striche(i['n']), ohne_striche(i['t']), i['q'], ' '.join(i['w']), i['b'], ' '.join(i['m']), ' '.join(i['a']),
             ' '.join(i['r']), i['s'], i['p'], i.get('u', ''), None, i['bd']] for i in ideen()]


if __name__ == '__main__':
    import collections
    alle = ideen()
    print(len(alle), 'Ideen')
    print('Budgets', sorted(collections.Counter(i['b'] for i in alle).items()))
    print('Art', collections.Counter(a for i in alle for a in i['r'] or ['-']))
    print('Kategorie', collections.Counter(i['k'] for i in alle))
    print('Saison', collections.Counter(i['s'] or '-' for i in alle))
    print('Teen', sum('teen' in i['w'] for i in alle), 'bis 5 €', sum(i['b'] <= 5 for i in alle))
