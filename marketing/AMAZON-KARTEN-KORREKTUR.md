# Amazon-Produktkarten: falsche Produkte (Prüfung Marketing 08.12.2026)

Prüfung: alle 883 Karten im Build, Kartenname gegen Amazon-Titel. Ursache: Suchbegriff liefert ein anderes Produkt als der Kartenname.
Lösung: feste ASIN eintragen (Vorrang vor Suche, siehe AMAZON-PRODUKTKARTEN.md) bzw. Begriff tauschen. Ersatz-ASINs per Creators API am 08.12. geprüft (lieferbar, Preis = Stand 08.12.).

## Dringend (peinlich / unpassend für 45+)
| Seite | Karte | zeigt jetzt | Ersatz |
|---|---|---|---|
| wichtelgeschenke-mit-buchstaben (M) | Malbuch für Erwachsene | Buch „Fick dich!“ (3742301268) | 3985852715 Cozy Christmas Malbuch, 7,99 € |
| wichtelgeschenke-unter-20-euro + unter-30-euro | Kochbuch | „Nazi Goreng“ (3742308785) | 3758900174 Sallys Weihnachtsbäckerei, 18,97 € |

## Falsches Produkt
| Seite | Karte | zeigt jetzt | Ersatz |
|---|---|---|---|
| gesellschaftsspiele-verschenken | Just One | Beat That (B08DVD1BQY) | B0F4F5Q3CB Asmodee Just One, 17,99 € |
| gesellschaftsspiele-verschenken | Die Insel der Mookies | Verflixt Verzaubert (B0GG9WSCNC) | B0GD1GZKHD Kosmos Die Insel der Mookies, 8,99 € |
| gesellschaftsspiele-verschenken | Noch mal! | nur Zusatzblöcke (B079WYQQZF) | B0BSFRWZV8 Noch mal! DeLuxe, 20,56 € |
| wichtelgeschenke-mit-buchstaben (Y) | Yeti-Mütze | Abtropfmatte (B0G1L8KWSL) | Karte umbenennen: „Yankee-Candle-Duftkerze“ (Suche „Yankee Candle Duftkerze klein“, max 15) |
| wichtelgeschenke-mit-buchstaben (Z) | Zimtsterne | Johannisbeer-Törtchen (B00DUOVW00) | B0099KL8GW Lambertz Zimtsterne, 7,89 € |
| wichtelgeschenke-mit-buchstaben (X) | XXL-Socken | Kompressionsstrümpfe (B0FWC8W5GH) | B081V3SNCB Weihnachts-Kuschelsocken, 9,89 € |
| wichteln-wuerfeln-regeln | Fertiges Wichtel-Würfelspiel | Packesel Reisespiel (B002KLSSKG) | B0FXGBJ1SL Wichtel Würfelspiel, 8,98 € |
| wichtelgeschenke-selber-machen | Origami-Papier | Alcohol-Ink-Buch (3745906101) | B0C5H62GP5 Origami-Papier 15x15, 8,99 € |
| wichtel-zubehoer | Wichtel aus Plüsch | rosa Stoffpuppe (B0FVF6WJ93) | B0DHD9CHJB Trudi Plüsch-Elfe, 14,99 € |
| wichtel-zubehoer + wichteltuer | Wichteltür zum Bemalen | LED-Weihnachtsdorf (B0FH6JKCBM) | kein Rohling gefunden: Karte in „Wichteltür aus Holz“ ändern, B0DSSJQDS2, 8,99 € |

## Schwach, wenn Zeit ist
- lustige-wichtelgeschenke, schrottwichteln, kinder, buchstaben: „Gummihuhn“ = Hundespielzeug (Kerbl B000ZGSUFG, Nobby B000LXU7UE). Text sagt nicht „Hundespielzeug“, Kunden merken es erst auf Amazon.
- wichtelgeschenke-selber-machen: „Scrapbooking-Set“ = nur Kleberoller; „Schneekugel selber machen“ = nur Glitzer.
- wichtel-zubehoer: „Wichtelbett“ = Puppenhaus-Sofa.
- adventskalender-befuellen: „Mini-Puzzles“ = HABA Stapelspiel.

Danach: Build, live-check. Marketing prüft nach mit `python -I marketing/pruef_produktkarten.py website` (listet Karten ohne Wortübereinstimmung; viele Treffer sind harmlose Synonyme).
