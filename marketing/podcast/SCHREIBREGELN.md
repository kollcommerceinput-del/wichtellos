# Onnis Adventskalender – Podcast: Schreib- und Ton-Regeln (Toni 11.11., nach Hörproben)

## Stimmen (abgenommen)
- Erzähler: **Charon** – natürlich, warm, normales Hörbuch-Tempo
- Onni: **Fenrir** – lebhaft, freundlich, wie ein junger Erwachsener, **keine Babysprache**
- Ulla (Schneeeule): **Gacrux** – reife, ruhige Frauenstimme
- Weitere Figuren: neue Stimme mit Toni abstimmen, bevor produziert wird

## Text
- **Keine Lautmalerei** („knister, knack“, „knirsch“, „Pfiiiu“, „Plopp“, „Uhuu“, „Wusch“, „Schnupper“, „Kritzel“, „Uaaah“, „Mhhh“).
  Stattdessen erzählen, was passiert („Im Ofen knisterte leise das Feuer“, „Unter seinen Schuhen knirschte der Schnee“) –
  das echte Geräusch läuft gleichzeitig im Hintergrund.
- **Nicht verniedlichen**: für Kinder ab ca. 4, aber keine Babysprache, keine Mitmach-Kleinkind-Sätze.
- **Onni kennt nicht alles (Toni 25.11.):** Menschen-Dinge beschreibt er liebevoll statt sie zu benennen („eine komische weiße, weiche Rolle“ statt Klopapier); der Erzähler löst höchstens am Ende auf. Solche verniedlichenden Beschreibungen sind erwünscht (Zuhörer meist weiblich). Titel bleiben unverändert.
- **Wörtliche Rede getrennt nach Sprecher** (Erzähler / Onni / Ulla …), Redebegleitsätze wie „fragte sie“ weglassen,
  wenn die Stimme schon zeigt, wer spricht.
- Format für die Produktion: jede Zeile `E:` / `O:` / `U:` + Text; Geräusche als Hinweis in eckigen Klammern,
  z. B. `[Geräusch: Kaminfeuer leise, läuft weiter]`.
- Länge: Ziel 5–7 Minuten (≈ 650–850 Wörter bei normalem Tempo – nach der ersten fertigen Folge nachmessen).
- Webadresse im Sprechtext: „wichtellos Punkt de“. Ruhiges Ende zum Einschlafen.
- **Intro aller Folgen – NIE NEU SPRECHEN (Toni 04.12.):** Teil 0 = Rolle `EE` „Hallo, schön, dass du da bist … Wichtel-Geschichten …“,
  Teil 1 = `OI` „… pssst, es geht los!“. Die KI-Stimme sagt bei neuer Aufnahme „**Dichtel**-Geschichten“ → `ton-0.wav` ist IMMER eine Kopie
  von `G:\Video bauen Projekte\Podcast mit Bildern\intro-wichtel-neu.wav` (ton-0.wav.txt unverändert lassen, sonst wird neu gesprochen).
  Neue Folge: ton-0/ton-1 (+ .txt) aus folge-09 kopieren, nur dieses Stück tauschen, nichts neu aufnehmen.
  Am 04.12. in folge-01-v2 … folge-16 getauscht (alte Dateien im Papierkorb).
- **Kein Outro der Frauenstimme mehr** (Toni 16.11.).
- **Fester Schluss jeder Folge (Toni 16.11.):** Onni flüstert „Gute Nacht. Bis morgen.“, dann E: „Dann schlief Onni ein.“ –
  immer, auch wenn vorher keine Bett-Szene steht.
- Weiter gilt: keine Werbung im Kindertext, keine gefährlichen Streiche, nie „Taschentuch“ (→ „weißes Tuch“), Onni „läuft“, tapst nie.

## Ton (PC)
- `marketing/podcast/podcast-szene.js <ordner>/szene.json` – Rollen, Teile, Geräusche; Stimmen werden gecacht.
- Geräusch-Lautstärke: Standard aus `marketing/podcast/pegel.json` (dB-Wert im Bauplan weglassen = Standard).
  Abgenommen: kamin +1, wind −10, Wind ganz leise hinten −18, schnuppern/tuer-knarren/schnee-schritte −6.
- Keine Musik. Glöckchen am Anfang/Ende ok.
