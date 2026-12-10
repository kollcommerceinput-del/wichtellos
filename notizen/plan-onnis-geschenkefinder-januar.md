# Plan: „Onnis Geschenkefinder“ (Umbau im Januar 2027, vor Valentinstag)

Toni 10.12.2026: Hauptsache, Leute kaufen über Amazon – egal was (auch Technik, Hörbücher), ganzjährig, schön verpackt.
Entscheidung 10.12.: **kein Umbau vor Weihnachten** (Hochsaison, Risiko für Google/Menü). Bis Weihnachten nur Kasten
„Onni hilft dir beim Geschenk“ auf der Ergebnis-Seite der Auslosung → bestehender Generator.

## Ausgangslage (Stand 10.12.)
- /geschenke-generator/: >5.500 Ideen, 25 Anlässe, 12 Personen, 24 Hobbys, 3 Rubbel-Lose; Budget nur bis 100 €.
- /geschenkfinder/: 112 Wichtel-Ideen mit Filtern (Wichtel-lastig).
- Menü hat zwei fast gleiche Knöpfe („Geschenkideen“, „Geschenke-Generator“).
- Prime-/Audible-Kästen nur als Werbekästen (Audible bis 17.12.).

## Umbau
1. Generator + Geschenkfinder → ein Werkzeug „Onnis Geschenkefinder“, Onni als Gastgeber; ein Menüknopf;
   alte Adressen leiten weiter (Pages: Weiterleitungsseite mit canonical + meta refresh).
2. Budget-Stufen bis 200 €, bis 500 €, „darf mehr kosten“ + Technik-Ideen (Kopfhörer, Kaffeevollautomat,
   Saugroboter, E-Reader, Smartwatch, Tablet, Heißluftfritteuse, Fernseher). Nur Amazon-Suchlinks, keine Preise.
3. Probeabos (Audible, Prime, Kindle Unlimited) als eigener Bereich „Gönn dir selbst was“ – NICHT als Geschenkidee
   (Geschenk-Abos lösen keine Probeabo-Prämie aus; Prämie nur über die Aktionsseite).
4. Onni „packt“ 3 Ideen aus (Animation wie Rubbellos); Startseite + Ergebnis-Seite verlinken darauf.
5. Ganzjährig: Anlass je nach Datum oben (Valentinstag, Ostern, Muttertag …).

## Vorher im PartnerNet prüfen (Vergütungskatalog)
- Provisions-Obergrenze je Artikel (angeblich 10 €, nicht für Bücher/Musik/DVD/Spielzeug) und Satz für Elektronik.
- Bringen Amazon-Gutscheine Provision? Welche Probeabo-Aktionsseiten zählen (Link-Ziel genau so verwenden).

## Stand 10.12. abends
- Testseite /finder-vorschau-q7m/ lokal fertig (assets/onni-finder.js|css, finder_ideen.py, build.py `finder_test_page`), getestet Handy+PC. Noch NICHT gepusht (Toni fragen).
- Bilder/Videos (9 Motive, Video bei hallo + auspacken): Toni hat sie an video-bauen-84 abgegeben (Auftrag 10.12.). Ablage
  marketing/finder-konzept/onni-medien/roh/ → PC wandelt in webp/mp4 nach website/fotos/onni-finder/ (Namen siehe FINDER_MEDIA in build.py).

## LIVE seit 10.12.2026 ~20:30 (Toni: „soll live gehn und keine test seite sein“)
- Adresse /geschenke-generator/ (alte Rankings behalten), Titel „Geschenke-Generator: Onnis Geschenkefinder mit Bild & Preis“.
- Alter Generator (generator_page) wird nicht mehr gebaut; /geschenkfinder/ + /finder-vorschau-q7m/ = Weiterleitungsseiten
  (`weiterleitung()` in build.py, Parameter bleiben). Alte Parameter fuer=k1/k2/office, budget=15, hobby=… rechnet onni-finder.js um.
- Tracking-ID wichtellosfinder-21 (FINDER_TAG). Nächtliche Abfrage holt alle Finder-Ideen (lieferbar, Rabatt/UVP), Lauf ~70 Min.
- Search Console 10.12. 20:36 beantragt.
- Offen: 3 Modelle pro Idee (nur Top-Ideen), Kinder-Altersgruppen, aussortieren; Familien-Planer + Einstiegsseiten im Januar.
