# Amazon-Produktkarten auf wichtellos.de (Marketing, 08.12.; Toni: „ja, wir können die Seiten alle bauen“)

Ziel: Auf allen Seiten mit Amazon-Ideen echte Produkte mit Bild und aktuellem Preis zeigen. Die meistgekauften stehen oben. Mehr Klicks, mehr Verkäufe bis Weihnachten.

Vorschau (Zubehör, erste 3 Abschnitte): http://127.0.0.1:8791/vorschau-zubehoer/
Bau-Skript der Vorschau als Vorlage: `marketing/vorschau-produktkarten.py` (Aufruf: `python vorschau-produktkarten.py <ausgabe.html>`)
Schnittstelle: `marketing/creators_api.py` (Zugangsdaten `marketing/creators-api.csv`, nie ausgeben, nie ins Git).

## Produktauswahl je Idee
- Suche mit dem vorhandenen Suchbegriff (`data-amazon` bzw. Begriff aus build.py), Sortierung = Amazon-Relevanz, `itemCount: 3`.
- Von diesen 3 das mit dem besten Verkaufsrang nehmen (`browseNodeInfo.websiteSalesRank.salesRank`, kleiner = öfter gekauft). Nicht mehr als 3 Treffer anschauen, sonst passt das Produkt nicht mehr zur Idee (getestet).
- Feste ASIN in build.py hat Vorrang (z. B. Wichteltür-Set B0DK3D8M31), wenn sie lieferbar ist.
- Kein Produkt doppelt auf einer Seite.

## Sortierung
- Innerhalb jedes Abschnitts nach Verkaufsrang, meistgekauftes oben.
- Toni: KEIN „Bestseller“-Etikett, keine Box „Am häufigsten gekauft“. Nur die Reihenfolge.

## Karte
- Produktbild (URL aus der Schnittstelle, nicht herunterladen und speichern), unsere Überschrift und unser Satz, kurzer Amazon-Produktname (max. 70 Zeichen), Preis, darunter „inkl. MwSt., Stand TT.MM.JJJJ, HH:MM*“, roter Knopf „Bei Amazon ansehen*“.
- Links mit `rel="sponsored nofollow noopener"`, Tag wichtellos-21 (kommt schon so aus der Schnittstelle).
- Wenn kein Preis/Bild: bisherige Textkarte mit Suchlink lassen.

## Amazon-Regeln (Pflicht)
- Preise höchstens 24 Stunden alt, sonst Preis weglassen. Deshalb tägliche Aktualisierung (Daten-JSON neu holen, Seiten neu bauen, veröffentlichen).
- Keine Sterne/Bewertungszahlen anzeigen (liefert die Schnittstelle nicht; abschreiben verboten).
- Hinweis „*Affiliate-Link“ wie bisher.

## Seiten (Reihenfolge nach Verkaufschance bis Weihnachten)
1. /wichtel-zubehoer/
2. /geschenke-fuer-frauen/, /geschenke-fuer-maenner/ (Suchspitze 10.–20.12.)
3. /wichtelgeschenke-unter-10-euro/ und die anderen Preisstufen
4. /lustige-wichtelgeschenke/, /geschenke-fuer-oma-und-opa/, /last-minute-wichtelgeschenke/
5. übrige Seiten mit Amazon-Ideen

## Ablauf (live seit 08.12.2026 abends, Toni „ja live“)
- Gebaut von Marketing: `tools/amazon_daten.py` (Preise → amazon-daten.json), `build.py` → `amazon_karten()`, CSS `.idea.pk`, JS blendet Preise > 24 Std. aus.
- Täglich 02:00 (Toni 08.12.): Windows-Aufgabe „WichtelLos Amazon-Preise“ → `tools/amazon_nacht.py` (frischer git worktree von origin/main, Preise holen, bauen, prüfen, nur amazon-daten.json + website/ pushen). Weckt aus Standby, holt verpasste Läufe beim Start nach.
- Protokoll: `G:\wichtellos-amazon-nacht.log` (jeden Morgen kurz prüfen: „Veröffentlicht“ oder „FEHLER“).
