# Onni-Produkte aus dem Spreadshop für den „Onni-Laden“ auf wichtellos.de (Toni 10.12.: „wie ein Online-Shop“).
# Nur die Original-Onnis (gezeichnete Motive vom 05.12. kommen laut Plan aus dem Shop) und nur helle Produkte.
# Fotos: fotos/onni-shop/<Sellable>.webp (aus dem eigenen Shop über Edge geholt, 10.12.). Preise Stand 10.12.2026 (live geprüft 11.12.2026).
MOTIVE = {  # Kürzel: (Name, Artikelpfad mit Design-ID, Sellable-Kennung, neu?)
    'herz': ('Onni mit Herz', 'onni+mit+herz-A32acacbae3a796d8', 'rqpyt1x2qimw'),
    'keks': ('Onni mit Keks', 'onni+mit+keks-A32acac9a403a09db', 'rqpyr9iqp2aj'),
    'steht': ('Onni steht', 'onni+steht-A32ac2568cf2ada76', 'rqoi2eaq6mpi'),
    'ulla': ('Onni fliegt mit Ulla', 'onni+fliegt+mit+ulla-A32ac1e72860083fc', 'rqofcppcn0u4'),
}
PRODUKTE = {  # Produkttyp: (Name, Preis, Farbe im Link erzwingen: 1 = Weiß)
    '31': ('Tasse', '19,99 €', ''),
    '268': ('Tasse zweifarbig', '24,99 €', ''),
    '56': ('Stoffbeutel', '14,99 €', '1'),
    '813': ('Frauen Bio-T-Shirt', '29,99 €', '1'),
    '812': ('Männer Bio-T-Shirt', '29,99 €', '1'),
    '814': ('Kinder Bio-T-Shirt', '24,99 €', '1'),
    '654': ('Kinder Bio-Hoodie', '39,99 €', '1'),
}
# Reiter: je 11 Produkte + 1 Kachel „Zum Shop“ (Toni 10.12.: „12 pro Seite oder 11 und eine Kachel zum Shop“)
REITER = [
    ('alle', '🎁 Beliebt', ['herz-31', 'ulla-31', 'herz-813', 'keks-56', 'keks-31', 'steht-812', 'herz-654', 'steht-31', 'ulla-813', 'keks-814', 'herz-268']),
    ('tassen', '☕ Tassen & Taschen', ['herz-31', 'keks-31', 'steht-31', 'ulla-31', 'herz-268', 'keks-268', 'steht-268', 'ulla-268', 'herz-56', 'keks-56', 'ulla-56']),
    ('shirts', '👕 Shirts', ['herz-813', 'keks-813', 'steht-813', 'ulla-813', 'herz-812', 'keks-812', 'steht-812', 'ulla-812', 'herz-814', 'keks-814', 'ulla-814']),
    ('kinder', '🧒 Für Kinder', ['herz-814', 'keks-814', 'steht-814', 'ulla-814', 'herz-654', 'keks-654', 'steht-654', 'ulla-654', 'herz-31', 'keks-31', 'steht-56']),
]
