"""Baut die statische Seite WichtelLos in den Ordner, der als erstes Argument übergeben wird."""
import json
import os
import re
import shutil
import sys
from html import escape as esc
from urllib.parse import quote, urlencode
from pathlib import Path

SRC = Path(__file__).parent
sys.path.insert(0, str(SRC))
from gifts import AGE_LABELS, BUDGETS, CAT_LABELS, DIY, IDEAS  # noqa: E402
OUT = Path(sys.argv[1])
# Aussehen der ganzen Seite: 'wald' (ganzjährig, Toni 28.12.) oder 'weihnachten' (Lichterkette, Tannen, Schnee)
AUSSEHEN = 'wald'
# Waldbild auf der Startseite, Menü „Onni & Kinder“, neue /onni/-Seite (Toni ja, 28.12.): geht mit dem Aussehen mit
WALD_TEXTE = AUSSEHEN == 'wald'
DOMAIN = 'https://wichtellos.de'  # bei anderer Domain hier ändern und neu bauen
# IONOS-SSL am 30.10.2026 gekündigt (96 €/Jahr): bis HTTPS wieder steht, nicht auf https umleiten
FORCE_HTTPS = False
TODAY = '2026-10-31'
NEU_AM = dict.fromkeys(['/was-schenke-ich/', '/geschenk-zum-60-geburtstag/', '/geschenk-zum-50-geburtstag/', '/geschenk-fuer-oma-zum-geburtstag/'], '2026-12-28') | {'/paeckchen-verschicken/': '2026-12-30', '/alle-seiten/': '2026-12-30'}  # Sitemap-Datum neuer Seiten

GIFT_BUDGETS = [5, 10, 15, 20, 30]
# Amazon-Partner-ID – nur hier ändern; landet beim Bauen in allen Links und in site.js
AMAZON_TAG = 'wichtellos-21'
INDEXNOW_KEY = '1ad0ea986d461d98be992b90c6be2615'  # öffentlich (liegt als /<key>.txt auf der Seite), kein Geheimnis
PUBLISHED = '2026-10-30'

ORG = {'@type': 'Organization', 'name': 'KOLL Commerce UG (haftungsbeschränkt)', 'url': DOMAIN + '/',
       'logo': DOMAIN + '/apple-touch-icon.png', 'email': 'wichtellos@mailbox.org',
       'sameAs': ['https://www.instagram.com/wichtellos/', 'https://www.pinterest.com/wichtellos/',
                  'https://www.tiktok.com/@wichtellos', 'https://www.youtube.com/@WichtelLos',
                  'https://whatsapp.com/channel/0029VbEUIyQ2v1Ivl9hGmF2Z', 'https://www.facebook.com/profile.php?id=61596539466842',
                  'https://open.spotify.com/show/4SlLvid9eFpSNhi5XHzcTE', 'https://wichtellos.myspreadshop.de',
                  'https://ko-fi.com/wichtellos', 'https://x.com/WichtelLos']}


def ld(*objs):
    return ''.join(f'\n<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in objs)


def crumbs(path, name):
    # sichtbare Brotkrumen + BreadcrumbList/Article für Unterseiten
    html = f'<nav class="crumbs" aria-label="Brotkrumen"><a href="/">Startseite</a> › <span>{esc(name)}</span></nav>'
    trail = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Startseite', 'item': DOMAIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': name, 'item': DOMAIN + path}]}
    return html, trail


def article_ld(path, title, desc):
    return {'@context': 'https://schema.org', '@type': 'Article', 'headline': title, 'description': desc,
            'image': DOMAIN + '/og-image.png', 'inLanguage': 'de-DE', 'mainEntityOfPage': DOMAIN + path,
            'datePublished': PUBLISHED, 'dateModified': TODAY, 'author': ORG, 'publisher': ORG}


def head(title, desc, path, extra='', noindex=False):
    url = DOMAIN + path
    slug = path.strip('/')
    og = f'/og/{slug}.png' if slug and (SRC / 'og' / f'{slug}.png').exists() else '/og-image.png'
    robots = '<meta name="robots" content="noindex">\n' if noindex else ''
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="WichtelLos">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#c62828">
<meta name="msvalidate.01" content="17BAEEA0B1BBFF97909DD4B13DE0C9D7">
<meta name="p:domain_verify" content="1d84f7ff53bf1ac6ce44bb91577542e9"/>
<meta name="business-profile-verification" content="BZcwBh4oLGAaPzVoFOH0I76ZFs4a5yg17b_M7F-LQh4">
<meta name="verification" content="1b3d44aa7b1afafc944017ae0319ee36">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-96.png" type="image/png" sizes="96x96">
<link rel="manifest" href="/site.webmanifest">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/fredoka-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">{extra}'''


HEADER = '''<header class="top"><div class="bar">
  <a class="logo" href="/"><img src="/favicon.svg" alt="" width="26" height="26"><span>Wichtel<b>Los</b></span></a>
  <nav aria-label="Hauptmenü">
    <button type="button" class="nav-dd nav-hi" aria-expanded="false" aria-controls="dd-ideen"><span class="nav-l">🎁 Geschenkideen ▾</span><span class="nav-k"><i>🎁</i>Ideen</span></button>
    <button type="button" class="nav-dd" aria-expanded="false" aria-controls="dd-budget"><span class="nav-l">💶 Nach Budget ▾</span><span class="nav-k"><i>💶</i>Budget</span></button>
    <button type="button" class="nav-dd" aria-expanded="false" aria-controls="dd-wichteln"><span class="nav-l">🎲 Wichteln ▾</span><span class="nav-k"><i>🎲</i>Wichteln</span></button>
    <button type="button" class="nav-dd" aria-expanded="false" aria-controls="dd-advent"><span class="nav-l">🚪 Advent &amp; Kinder ▾</span><span class="nav-k"><i>🚪</i>Advent</span></button>
    <button type="button" class="nav-shop shop-dd-btn" aria-expanded="false" aria-controls="shop-panel"><span class="nav-l">🛒 Direkt shoppen</span><span class="nav-k"><i>🛒</i>Shoppen</span></button>
  </nav>
  <!--ASK--><button type="button" class="search-btn" aria-label="Suche öffnen" aria-expanded="false" aria-controls="search-panel" title="Suchen">
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>
  </button>
</div>
<div id="search-panel" class="search-panel" hidden>
  <div class="search-inner" role="search">
    <label for="search-q" class="sr-only">Suche auf WichtelLos</label>
    <input id="search-q" type="search" autocomplete="off" placeholder="Suchen: z. B. Büro, Kinder, 10 €, Socken …"
      role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="search-list">
    <button type="button" class="search-close" aria-label="Suche schließen">✕</button>
    <ul id="search-list" class="search-list" role="listbox" aria-label="Suchtreffer"></ul>
    <p class="search-empty" hidden>Nichts gefunden – probier ein anderes Wort, den <a href="/geschenke-generator/">Geschenkfinder</a> oder <a href="https://chatgpt.com/b/wichtellos-de" rel="noopener" target="_blank">frag Onni in ChatGPT</a>.</p>
  </div>
</div></header>'''

FOOTER = '''<footer>
  <p class="kofi"><a class="kofi-btn" href="https://ko-fi.com/wichtellos" rel="noopener" target="_blank">💛 WichtelLos unterstützen</a><br><span class="kofi-sub">Freiwillig – hilft, WichtelLos kostenlos zu halten.</span></p>
  <nav class="footer-groups" aria-label="Alle Seiten">
    <details class="fgroup"><summary>Wichteln organisieren</summary><ul><li><a href="/">Wichteln auslosen</a></li><li><a href="/wichteln-per-whatsapp/">Wichteln per WhatsApp</a></li><li><a href="/wichteln-einladung-vorlage/">Einladung zum Aushängen</a></li><li><a href="/wunschzettel/">Wunschzettel</a></li><li><a href="/wichtelgruss/">Wichtelgruß verschicken</a></li><li><a href="/paeckchen-verschicken/">Päckchen verschicken</a></li><li><a href="/wichtelgedichte/">Wichtelgedichte</a></li></ul></details>
    <details class="fgroup"><summary>Geschenkideen</summary><ul><li><a href="/onnis-favoriten/">Onnis Favoriten</a></li><li><a href="/geschenke-generator/">Geschenke-Generator</a></li><li><a href="/was-schenke-ich/">Was schenke ich wem?</a></li><li><a href="/geschenk-zum-50-geburtstag/">Zum 50. Geburtstag</a></li><li><a href="/geschenk-zum-60-geburtstag/">Zum 60. Geburtstag</a></li><li><a href="/geschenk-fuer-oma-zum-geburtstag/">Oma zum Geburtstag</a></li><li><a href="/wichtelgeschenke-unter-10-euro/">Wichtelgeschenke</a></li><li><a href="/wichtelgeschenke-mit-buchstaben/">Geschenke von A bis Z</a></li><li><a href="/lustige-wichtelgeschenke/">Lustige Wichtelgeschenke</a></li><li><a href="/last-minute-wichtelgeschenke/">Last-Minute-Geschenke</a></li><li><a href="/wichtelgeschenke-fuer-kollegen/">Für Kollegen</a></li><li><a href="/geschenke-fuer-oma-und-opa/">Für Oma &amp; Opa</a></li><li><a href="/wichtelgeschenke-fuer-teenager/">Für Teenager</a></li><li><a href="/geschenke-fuer-erzieherin/">Für Erzieherinnen</a></li><li><a href="/gesellschaftsspiele-verschenken/">Gesellschaftsspiele</a></li><li><a href="/wichtelgeschenke-fuer-kinder/">Für Kinder</a></li><li><a href="/wichtelgeschenke-selber-machen/">Selbst gemacht</a></li><li><a href="/geschenke-fuer-maenner/">Für Männer</a></li><li><a href="/geschenke-fuer-frauen/">Für Frauen</a></li><li><a href="/rubbellos/">Rubbellos verschicken</a></li><li><a href="/wichtel-tassen/">Wichtel-Tassen</a></li><li><a href="/kuscheldecke-verschenken/">Kuscheldecken</a></li></ul></details>
    <details class="fgroup"><summary>Spiele &amp; Anlässe</summary><ul><li><a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a></li><li><a href="/schrottwichteln/">Schrottwichteln</a></li><li><a href="/julklapp/">Julklapp</a></li><li><a href="/wichteln-im-buero/">Wichteln im Büro</a></li><li><a href="/wichteln-schule-kita/">Schule &amp; Kita</a></li><li><a href="/weihnachtsfeier-ideen/">Weihnachtsfeier-Ideen</a></li><li><a href="/woher-kommt-wichteln/">Woher kommt Wichteln?</a></li><li><a href="/wie-funktioniert-wichteln/">Wie funktioniert Wichteln?</a></li><li><a href="/wichtel-generator-vergleich/">Wichtel-Generatoren im Vergleich</a></li><li><a href="/was-ist-ein-wichtel/">Was ist ein Wichtel?</a></li><li><a href="/wichteln-varianten/">Wichtel-Varianten</a></li><li><a href="/wichteln-zu-dritt/">Wichteln zu dritt</a></li><li><a href="/wichteln-per-post/">Wichteln per Post</a></li><li><a href="/geburtstagswichteln/">Geburtstagswichteln</a></li></ul></details>
    <details class="fgroup"><summary>Kinder &amp; Advent</summary><ul><li><a href="/wichteltuer/">Wichteltür</a></li><li><a href="/onni-adventskalender/">Onnis Adventskalender</a></li><li><a href="/wichtel-ausmalbilder/">Ausmalbilder</a></li><li><a href="/wichtel-ausmalbuch/">Ausmalbuch</a></li><li><a href="/wichtel-zubehoer/">Wichtel-Zubehör</a></li><li><a href="/wichteltuer-selber-bauen/">Wichteltür selber bauen</a></li><li><a href="/wichtel-abschied/">Wichtel-Abschied</a></li><li><a href="/plaetzchen-backen-mit-kindern/">Plätzchen backen</a></li><li><a href="/adventskalender-ideen/">Adventskalender-Ideen</a></li><li><a href="/adventskalender-befuellen/">Adventskalender befüllen</a></li><li><a href="/nikolaus-geschenke/">Nikolaus-Geschenke</a></li></ul></details>
  </nav>
  <p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
  <p class="social">Folge uns: <!--SOCIAL--></p>
  <p class="legal">© 2026 WichtelLos · Powered by KOLL Commerce · <a href="/impressum/">Impressum</a> · <a href="/datenschutz/">Datenschutz</a> · <a href="/widerruf/">Widerruf</a></p>
</footer>'''

# Eigene schlichte Symbole (inline-SVG, currentColor, nichts von fremden Servern) – Toni 06.11.
_SV = '<svg class="ico" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
ICONS = {
    'instagram': _SV + '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor" stroke="none"/></svg>',
    'pinterest': _SV + '<circle cx="12" cy="12" r="9.5"/><path d="M11 20.5l1.6-7"/><path d="M9.6 13.3c-1-1.6-.4-4.4 2.2-5.1 2.8-.8 5 1 4.4 3.8-.5 2.3-2.6 3.3-4.2 2.4"/></svg>',
    'tiktok': _SV + '<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.6 2.4 4.6 5 4.8"/></svg>',
    'youtube': _SV + '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10 9.3l5 2.7-5 2.7z" fill="currentColor"/></svg>',
    'whatsapp': _SV + '<path d="M4 20l1.3-3.8A8.5 8.5 0 1 1 8 19z"/></svg>',
    'mail': _SV + '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/></svg>',
    'spotify': _SV + '<circle cx="12" cy="12" r="9.5"/><path d="M7 9.5c3.5-1 7-.6 10 1"/><path d="M7.8 12.6c2.8-.7 5.6-.4 8 .9"/><path d="M8.6 15.5c2-.5 4-.3 5.8.6"/></svg>',
    'facebook': _SV + '<circle cx="12" cy="12" r="9.5"/><path d="M13.2 21.4V13.5h2.6l.4-3h-3V8.8c0-.9.3-1.5 1.5-1.5h1.6V4.6a20 20 0 0 0-2.3-.1c-2.3 0-3.9 1.4-3.9 4v2h-2.6v3h2.6v7.9"/></svg>',
    'x': _SV + '<path d="M4 4l16 16"/><path d="M20 4L4 20"/></svg>',
    'link': _SV + '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>',
}
SOCIAL = [('instagram', 'Instagram', 'https://www.instagram.com/wichtellos/'),
          ('pinterest', 'Pinterest', 'https://www.pinterest.com/wichtellos/'),
          ('facebook', 'Facebook', 'https://www.facebook.com/profile.php?id=61596539466842'),
          ('tiktok', 'TikTok', 'https://www.tiktok.com/@wichtellos'),
          ('youtube', 'YouTube', 'https://www.youtube.com/@WichtelLos'),
          ('spotify', 'Spotify', 'https://open.spotify.com/show/4SlLvid9eFpSNhi5XHzcTE'),
          ('whatsapp', 'WhatsApp', 'https://whatsapp.com/channel/0029VbEUIyQ2v1Ivl9hGmF2Z'),
          ('x', 'X', 'https://x.com/WichtelLos')]


def social_links(nur=None):
    return '\n    '.join(f'<a class="soc" href="{u}" rel="noopener" target="_blank">{ICONS[k]}<span>{n}</span></a>'
                           for k, n, u in SOCIAL if not nur or k in nur)


FOOTER = FOOTER.replace('<!--SOCIAL-->', social_links())

# Unterstützen-Zeile unter Gratis-Downloads (einmal pro Seite, dezent – Toni 03.11.)
KOFI_LINE = ('<p class="kofi-line">Gefällt dir das? <a class="kofi-btn" href="https://ko-fi.com/wichtellos" rel="noopener" target="_blank">'
             '💛 WichtelLos unterstützen</a><br><span class="kofi-sub">Freiwillig – hilft, WichtelLos kostenlos zu halten.</span></p>')

CTA = '''<div class="cta-box">
  <div class="cta-text"><img class="mascot-small" src="/fotos/onni/sticker-winkt-128.webp" alt="" width="512" height="512" loading="lazy"><p>Noch nicht ausgelost? Wichtelgruppe in 1 Minute erstellen – kostenlos und ohne Anmeldung.</p></div>
  <a class="btn-primary" href="/">Jetzt auslosen</a>
</div>'''


# Amazon-Prämien (Toni 13.11.): feste Prämie pro Anmeldung – nur auf Seiten für Erwachsene, nie auf Onni-/Kinderseiten (Amazon-Regel + UWG)
_TAGQ = f'?tag={AMAZON_TAG}' if AMAZON_TAG else ''
PRIME_BOX = (f'<aside class="praemie praemie-prime"><p class="praemie-k">Anzeige</p><p><b>📦 Das Wichtelgeschenk muss schnell da sein?</b> '
             f'Mit Prime ist der Versand bei vielen Artikeln kostenlos und oft schon am nächsten Tag da. Praktisch, wenn die Feier näher rückt.</p>'
             f'<p><a class="btn-secondary" href="https://www.amazon.de/prime{_TAGQ}" rel="sponsored nofollow noopener" target="_blank">Prime 30 Tage kostenlos testen*</a></p></aside>')
AUDIBLE_BOX = (f'<aside class="praemie praemie-audible" data-zeit-von="2026-11-01" data-zeit-bis="2026-12-17"><p class="praemie-k">Für Eltern · Anzeige</p>'
               f'<p><b>🎧 Eure Kinder haben nicht genug von Geschichten?</b> Bei Audible gibt es tausende Kinderhörbücher zum Einschlafen. '
               f'Aktion bis 17.12.: 3 Monate für 0,99 €, danach 8,99 €/Monat, jederzeit kündbar.</p>'
               f'<p><a class="btn-secondary" href="https://www.amazon.de/hz/audible/arya/mlp{_TAGQ}" rel="sponsored nofollow noopener" target="_blank">Audible-Angebot ansehen*</a></p></aside>')
# Kästen je Seite (vor dem Seitenende eingefügt)
PRAEMIE_SEITEN = {
    '/wichtelgeschenke-unter-5-euro/': PRIME_BOX, '/wichtelgeschenke-unter-10-euro/': PRIME_BOX, '/wichtelgeschenke-unter-15-euro/': PRIME_BOX,
    '/wichtelgeschenke-unter-20-euro/': PRIME_BOX, '/wichtelgeschenke-unter-30-euro/': PRIME_BOX,
    '/geschenke-fuer-maenner/': PRIME_BOX, '/geschenke-fuer-frauen/': PRIME_BOX, '/geschenkfinder/': PRIME_BOX,
    '/wichtelgeschenke-fuer-kinder/': AUDIBLE_BOX, '/nikolaus-geschenke/': AUDIBLE_BOX, '/adventskalender-befuellen/': AUDIBLE_BOX,
    '/adventskalender-ideen/': AUDIBLE_BOX, '/wichteltuer/': AUDIBLE_BOX,
}
# Black-Friday-Woche bei Amazon 19.–30.11.2026 (offiziell); Banner ab 16.11. auf allen Seiten außer Onni-/Kinderseiten und Rechtlichem
BF_BANNER = ''  # Aktion vorbei (30.12.2026 ausgebaut); im November 2027 mit neuen Terminen wieder füllen, siehe Git-Verlauf
# Hinweis-Kasten auf die Spiele-Seite (Toni 19.11.) – eigene Seite, keine Werbung; nie auf KINDER_OHNE_AMAZON-Seiten
# Ko-fi-Videogruß von Onni (Toni 14.12. „ja mach“): erst live, wenn die Kundenberatung „Gruß ist online“ meldet.
# Vorschau: GRUSS_LIVE=1 python build.py _upload/vorschau. Nie auf KINDER_OHNE_AMAZON-Seiten.
GRUSS_LIVE = True  # Toni 14.12. ok, Ko-fi online 18:30; nach Bestellschluss 20.12. wieder False
GRUSS_URL = 'https://ko-fi.com/c/ad04cdf88f'
GRUSS_KASTEN = ('<aside class="gruss-kasten"><p class="gruss-titel"><b>Onni grüßt dich persönlich ❤️</b></p>'
                '<p>Persönlicher Videogruß mit Namen und eigenem Wunschtext, zum Geburtstag oder einfach so.</p>'
                f'<p><a class="kofi-btn" href="{GRUSS_URL}" rel="noopener" target="_blank">💌 Gruß bestellen</a></p></aside>')


SPIELE_HINWEIS = ('<aside class="praemie spiele-hinweis"><p><b>🎲 Auf der Suche nach Gesellschaftsspielen?</b> '
                  'Unsere Top 10 für den Spieleabend – dazu Spiele für Kinder, Jugendliche und Erwachsene.</p>'
                  '<p><a class="btn-secondary" href="/gesellschaftsspiele-verschenken/">Zu den Top 10 →</a></p></aside>\n')
SPIELE_HINWEIS_SEITEN = {'/wichtelgeschenke-fuer-kinder/', '/nikolaus-geschenke/', '/adventskalender-befuellen/', '/geschenke-fuer-oma-und-opa/',
                         '/wichtelgeschenke-fuer-teenager/', '/lustige-wichtelgeschenke/', '/last-minute-wichtelgeschenke/', '/weihnachtsfeier-ideen/'}
BF_OHNE = {'/onni-adventskalender/', '/wichtel-abschied/', '/wichtel-ausmalbilder/', '/was-ist-ein-wichtel/', '/black-friday-wichtelgeschenke/', '/impressum/', '/datenschutz/', '/widerruf/', '/teilen/', '/onni/', '/onni-verschenken/'}

# Wichtel-Posen in grafik/: Datei -> (Breite, Höhe) fürs img-Tag
POSES = {'winkt': (132, 152), 'geschenk': (120, 152), 'lupe': (132, 152), 'wuerfel': (132, 152), 'schlaeft': (152, 162)}


def pose_img(pose, cls='page-mascot'):
    w, h = POSES[pose]
    return f'<img class="{cls}" src="/grafik/wichtel-{pose}.svg" alt="" width="{w}" height="{h}">'


# Fotos in fotos/ (Unsplash-Lizenz, selbst gehostet -> keine Anfrage an Unsplash beim Seitenaufruf)
def photo(name, sizes, alt, author, url, cls='photo'):
    (w1, h1), (w2, h2) = sizes
    return (f'<figure class="{cls}"><img src="/fotos/{name}-{w2}.webp" srcset="/fotos/{name}-{w1}.webp {w1}w, /fotos/{name}-{w2}.webp {w2}w" '
            f'sizes="(max-width: 720px) 100vw, 680px" width="{w2}" height="{h2}" alt="{esc(alt)}" loading="lazy" decoding="async">'
            f'<figcaption>Foto: <a href="{url}" rel="nofollow noopener" target="_blank">{esc(author)} / Unsplash</a></figcaption></figure>')


# 3D-Plüsch-Wichtel (KI-generiert mit Google Gemini/Flow, Standbilder aus marketing/reel/wichtel3d/), Hochformat 2:3
def ai_photo(name, alt, sizes=((480, 720), (800, 1200)), cls='photo photo-ai'):
    (w1, h1), (w2, h2) = sizes
    return (f'<figure class="{cls}"><img src="/fotos/{name}-{w2}.webp" srcset="/fotos/{name}-{w1}.webp {w1}w, /fotos/{name}-{w2}.webp {w2}w" '
            f'sizes="' + ('(max-width: 600px) 150px, 220px' if 'photo-ai' in cls else '(max-width: 720px) 100vw, 680px') + f'" width="{w2}" height="{h2}" alt="{esc(alt)}" loading="{'eager' if 'photo-ai' in cls else 'lazy'}" decoding="async">'
            f'<figcaption>Bild: KI-generiert</figcaption></figure>')


# Erklärvideo mit 3D-Wichtel (marketing/reel/reel-wichtel3d.mp4, fürs Web 540x960 ~2 MB): lädt erst nach Klick (site.js, data-video)
VIDEO = {'src': '/fotos/wichtel3d-video.mp4', 'poster': '/fotos/wichtel3d-video-poster.webp', 'dauer': 'PT26S', 'datum': '2026-11-02T08:00:00+01:00'}


def video_block(v=None):
    # v: dict mit src/poster/label/alt/caption; ohne v = Erklärvideo der Startseite. Video lädt erst beim Klick (data-video, site.js), kein YouTube.
    v = v or {**VIDEO, 'label': 'Wichteln in 25 Sekunden erklärt', 'alt': 'Plüsch-Wichtel hält einen Umschlag – Wichteln? Ganz simpel.',
              'caption': 'So geht’s in 25 Sekunden · KI-generiert'}
    # 16.11.: echtes <video preload="none"> statt Bild + Nachladen – Google fand sonst kein Video („Kein Video indexiert“);
    # preload="none" lädt weiterhin erst beim Abspielen (keine Daten vorher), eigener Play-Knopf darüber (site.js [data-play])
    quer = v.get('quer')
    return (f'<figure class="video-wichtel{" video-quer" if quer else ""}"><div class="vw">'
            f'<video src="{v['src']}" poster="{v['poster']}" preload="none" playsinline width="{1280 if quer else 540}" height="{720 if quer else 960}" title="{esc(v['label'])}"></video>'
            f'<button type="button" class="play" data-play aria-label="Video abspielen: {v['label']}">▶</button></div>'
            f'<figcaption>{v['caption']}</figcaption></figure>')


# Erklärvideos (Toni 08.11.): direkt bei uns statt YouTube-Einbettung – Besucher bleiben auf der Seite, keine Daten an Google
VIDEO_ERKLAERT = {'src': '/fotos/video-wichteln-erklaert.mp4', 'poster': '/fotos/video-wichteln-erklaert-poster.webp',
                  'dauer': 'PT1M55S', 'datum': '2026-11-08T12:00:00+01:00',
                  'beschreibung': 'Was ist Wichteln, woher kommt der Brauch und wie funktioniert die Auslosung? Einfach erklärt in 2 Minuten.',
                  'label': 'Was ist Wichteln? Woher kommt der Brauch?', 'alt': 'Plüsch-Wichtel in einer Werkstatt, darüber die Frage „Was ist Wichteln?“',
                  'caption': 'Was ist Wichteln? Einfach erklärt in 2 Minuten · Bilder und Stimme KI-generiert'}
VIDEO_KINDER = {'src': '/fotos/video-wichtel-kinder.mp4', 'poster': '/fotos/video-wichtel-kinder-poster.webp',
                'dauer': 'PT2M41S', 'datum': '2026-11-08T12:00:00+01:00',
                'beschreibung': 'Wer sind die Wichtel, wie sehen sie aus und warum sieht man sie nie? Für Kinder erklärt mit Onni.',
                'label': 'Was ist ein Wichtel? Für Kinder erklärt', 'alt': 'Kleiner Plüsch-Wichtel Onni neben einem Tannenzapfen im Schnee',
                'caption': 'Was ist ein Wichtel? Für Kinder erklärt (2:42) · Bilder und Stimme KI-generiert'}

# 16.11. (SEO Punkt 5): Kurzvideos direkt auf den passenden Seiten, mit VideoObject (page() ergänzt das Schema automatisch)
VIDEO_TUER = {'src': '/fotos/video-wichteltuer-brauch.mp4', 'poster': '/fotos/video-wichteltuer-brauch-poster.webp',
              'dauer': 'PT1M6S', 'datum': '2026-11-16T00:30:00+01:00',
              'label': 'Was ist eine Wichteltür? Der Brauch aus Dänemark erklärt',
              'beschreibung': 'Eine winzige Tür über der Fußleiste – dahinter wohnt ein Wichtel. Nisse, Tomte und Nissedør: der Wichteltür-Brauch in einer Minute erklärt.',
              'alt': 'Kleine rote Wichteltür mit Kranz an einer weißen Wand, davor ein Brief',
              'caption': 'Der Wichteltür-Brauch in 1 Minute · Bilder und Stimme KI-generiert'}
VIDEO_ORGA = {'src': '/fotos/video-wichteln-organisieren.mp4', 'poster': '/fotos/video-wichteln-organisieren-poster.webp',
              'dauer': 'PT18S', 'datum': '2026-11-16T00:30:00+01:00',
              'label': 'Wichteln per WhatsApp organisieren – in 1 Minute ausgelost',
              'beschreibung': 'Namen eintragen, mit einem Klick auslosen, jeder bekommt seinen geheimen Wichtel-Link per WhatsApp oder E-Mail – kostenlos und ohne Anmeldung.',
              'alt': 'Handy mit WhatsApp-Nachricht „Hier ist dein geheimer Wichtel-Link“',
              'caption': 'So geht’s in 18 Sekunden · Bilder und Stimme KI-generiert'}
# 22.11. (Toni): langes Erklärvideo „Wichtel & Julklapp – die ganze Geschichte“ (YouTube BpF3rtKspqw) auch direkt bei uns, mit Kapiteln + Text
VIDEO_GESCHICHTE = {'src': '/fotos/video-wichtel-julklapp-geschichte.mp4', 'poster': '/fotos/video-wichtel-julklapp-geschichte-poster.webp',
                    'dauer': 'PT3M14S', 'datum': '2026-11-21T19:00:00+01:00', 'quer': True,
                    'label': 'Wichtel & Julklapp – die ganze Geschichte (Woher kommt das Wichteln?)',
                    'beschreibung': 'Woher kommt das Wichteln? Vom altdeutschen „Wicht“ über die Wichtelmänner der Brüder Grimm, die Heinzelmännchen und den Nisse bis zum Julklapp, der als Scherz begann – in 3 Minuten erklärt.',
                    'alt': 'Titelbild: Wichtel · Julklapp · Wichteln – über tausend Jahre Geschichte',
                    'seite': '/woher-kommt-wichteln/',
                    'caption': 'Wichtel &amp; Julklapp – die ganze Geschichte (3:14) · Bilder und Stimme KI-generiert · '
                               '<a href="https://youtu.be/BpF3rtKspqw" target="_blank" rel="noopener">auch auf YouTube</a>',
                    'kapitel': [(0, 'Wichtel, Julklapp, Wichteln – was heißt „Wicht“?'), (13, 'Wichtel in Märchen und Sagen'),
                                (27, 'Die Wichtelmänner und die Heinzelmännchen'), (51, 'Nisse und Tomte im Norden'),
                                (73, 'Der älteste Nisse und der Julbock'), (87, 'Was heißt Julklapp?'), (100, 'Julklapp war ein Scherz'),
                                (123, 'So wichteln wir heute'), (135, 'Wichteln weltweit'), (149, 'Die Wichteltür aus Dänemark'),
                                (163, 'Warum zieht sich einer selbst?'), (177, 'Online auslosen')]}
VIDEOS = [VIDEO_ERKLAERT, VIDEO_KINDER, VIDEO_TUER, VIDEO_ORGA, VIDEO_GESCHICHTE]
VIDEO_EINBAU = {'/wichteltuer/': VIDEO_TUER}  # WhatsApp-Seite: VIDEO_ORGA direkt in whatsapp_page() (ersetzt dort das 3D-Video)



def video_kapitel(v):
    """Kapitel-Liste unter einem Video; Klick springt an die Stelle (site.js [data-zeit])."""
    li = ''.join(f'<li><button type="button" data-zeit="{t}"><span>{t // 60}:{t % 60:02d}</span> {esc(n)}</button></li>' for t, n in v['kapitel'])
    return f'<ol class="video-kapitel" aria-label="Kapitel im Video">{li}</ol>'


GESCHICHTE_TEXT = """<p>Wichtel. Julklapp. Wichteln. Drei Wörter – eine Geschichte, die über tausend Jahre alt ist. „Wicht“ hieß im Altdeutschen einfach: Lebewesen. Ein Wichtel ist also ein kleines Wesen.</p>
<p>In Märchen und Sagen sind Wichtel klein und leben in Gruppen – in Höhlen, unter der Erde oder in versteckten Ecken unserer Häuser. Sie helfen den Menschen heimlich bei der Arbeit. Aber: Werden sie entdeckt, verschwinden sie.</p>
<p>Die Brüder Grimm erzählen davon im Märchen „Die Wichtelmänner“: Nachts nähen kleine Wichtel für einen armen Schuster die schönsten Schuhe. Als die Schusterfrau ihnen zum Dank Kleider näht, tanzen sie vor Freude – und kommen nie wieder. In Köln erzählt man dasselbe von den Heinzelmännchen: Sie erledigten nachts die Arbeit der Bürger – bis man sie beobachtete. Seitdem sind sie fort.</p>
<p>Im Norden heißt der Wichtel Nisse – in Dänemark und Norwegen. In Schweden heißt er Tomte. Der Name Nisse kommt von Niels, der dänischen Form von Nikolaus. Der Nisse wohnt auf dem Hof, beschützt die Tiere und trägt eine rote Mütze. Wer ihn gut behandelt, hat Glück. Wer nicht, dem spielt er Streiche. Zu Weihnachten bekommt er eine Schüssel Grütze. Schon 1555 malte der schwedische Bischof Olaus Magnus den ältesten bekannten Nisse.</p>
<p>Und die Geschenke? Die brachte in Skandinavien früher nicht der Weihnachtsmann, sondern der Julbock: ein Ziegenbock, heute meist aus Stroh.</p>
<p>Jetzt wird es lustig: Julklapp. „Jul“ heißt Weihnachten, „klapp“ kommt von klopfen. Am Weihnachtsmorgen klopfte es an Tür oder Fenster – und sofort flog ein gut verpacktes Päckchen herein. Wer geworfen hatte? Niemand sah es. Angefangen hat das als Scherz: Die Jugendlichen im Dorf schlichen herum, klopften an und warfen ein Scherzgeschenk hinein – ein Holzscheit oder eine Strohfigur, dazu ein Zettel mit einem frechen Vers. Erwischen lassen durfte man sich nicht! Ein Scherzgeschenk, heimlich verschenkt – das ist der Urahn vom <a href="/schrottwichteln/">Schrottwichteln</a>.</p>
<p>Aus Julklapp und Wichtel wurde das Wichteln, wie wir es kennen: Jeder zieht heimlich einen Namen und beschenkt genau diese Person. Keiner weiß, von wem was kommt – wie bei den Wichteln. Heute wichteln Familien, Schulklassen, Vereine und Kollegen. In Österreich sagt man Engerl-Bengerl, auf Englisch Secret Santa, in Spanien „amigo invisible“ – der unsichtbare Freund.</p>
<p>Aus Dänemark kam ein neuer Brauch zu uns: die <a href="/wichteltuer/">Wichteltür</a>, auf Dänisch „Nissedør“. Eine winzige Tür über der Fußleiste. Abends legen Kinder etwas davor, morgens ist eine Überraschung da. Den Wichtel sehen sie nie – das gehört zum Spiel.</p>
<p>Übrigens: Wer mit Zetteln wichtelt, kennt das Problem – einer zieht sich selbst. Bei mehr als vier Leuten passiert das in rund 63 Prozent der Fälle mindestens einmal. Darum losen heute viele online aus, zum Beispiel kostenlos hier auf <a href="/">wichtellos.de</a> – ohne Anmeldung, jeder bekommt seinen geheimen Link.</p>
<p>Wichtel, Julklapp, Wichteln: Am Ende geht es immer um dasselbe – heimlich jemandem eine Freude machen.</p>
<p class="quelle">Quellen: Wikipedia „Wichtel“, „Wichteln“, „Nisse“, „Julbock“, „Heinzelmännchen“; schwedische Wikipedia „Julklapp“.</p>"""

def video_schema(body, extra):
    """VideoObject für jedes bekannte Video, das im Seiteninhalt steckt (nicht doppelt, wenn schon vorhanden)."""
    for v in VIDEOS:
        if f'src="{v["src"]}"' in body and DOMAIN + v['src'] not in extra:
            extra += ld({'@context': 'https://schema.org', '@type': 'VideoObject', 'name': v['label'], 'description': v['beschreibung'],
                         'thumbnailUrl': DOMAIN + v['poster'], 'contentUrl': DOMAIN + v['src'], 'uploadDate': v['datum'],
                         'duration': v['dauer'],
                         **({'hasPart': [{'@type': 'Clip', 'name': n, 'startOffset': t,
                                          'endOffset': (v['kapitel'][i + 1][0] if i + 1 < len(v['kapitel']) else int(v['dauer'][2:].split('M')[0]) * 60 + int(v['dauer'].split('M')[1].rstrip('S'))),
                                          'url': f"{DOMAIN}{v.get('seite', '')}#t={t}"} for i, (t, n) in enumerate(v['kapitel'])]} if v.get('kapitel') else {})})
    return extra


# Erklärungen in zwei Fassungen (Toni 08.11.): für Große (Wichteln) und für kleine Kinder (Wichtel, zum Vorlesen).
# Kindertext folgt dem Kindervideo – keine Sagen/Heinzelmännchen. Video-Links nur auf eigene Seiten, kein YouTube.
ERKL_GROSS = ('Wichteln ist ein Geschenke-Brauch in der Adventszeit: Jeder in der Gruppe zieht per Los einen Namen und beschenkt genau '
              'diese Person – heimlich und meist mit einem kleinen Geschenk zu einem vorher vereinbarten Budget. Wer wen beschenkt, bleibt '
              'bis zur Bescherung geheim. Den Namen hat der Brauch von den Wichteln: kleinen Hausgeistern, die heimlich Gutes tun und nie '
              'gesehen werden wollen. Ein Vorläufer ist der Julklapp aus Schweden und Norddeutschland.')
ERKL_KIND = ('Ein Wichtel ist ganz klein – nur so groß wie eine Kaffeetasse. Er trägt eine rote Zipfelmütze, die ihm fast über die Augen '
             'rutscht, und mag es kuschelig warm. Wichtel wohnen heimlich bei uns Menschen, manche sogar hinter einer winzigen Tür. Nachts, '
             'wenn alle schlafen, räumen sie auf, flicken Socken und bringen Glück – und manchmal machen sie ein bisschen Quatsch. Gesehen '
             'hat noch nie jemand einen. Denn das ist das größte Geheimnis der Wichtel: Sie wollen nie gesehen werden!')
LINK_GROSS = '<a href="/woher-kommt-wichteln/">▶ Das ganze Video: Wichtel &amp; Julklapp – die Geschichte (3 Min.)</a>'
LINK_KIND = '<a href="/onni-adventskalender/#was-ist-ein-wichtel">▶ Video für Kinder: Was ist ein Wichtel? (2:42)</a>'


def erkl_box(art, titel=None, link=True):
    """Kasten „Was ist Wichteln?“ (art='gross') bzw. „Was ist ein Wichtel?“ (art='kind', zum Vorlesen)."""
    if art == 'gross':
        t, x, l = titel or 'Was ist Wichteln?', ERKL_GROSS, LINK_GROSS
    else:
        t, x, l = titel or 'Was ist ein Wichtel? – zum Vorlesen', ERKL_KIND, LINK_KIND
    return (f'<aside class="erkl erkl-{art}"><h3>{esc(t)}</h3>\n<p>{esc(x)}</p>'
            + (f'\n<p class="erkl-link">{l}</p>' if link else '') + '</aside>')


def video_ld():
    return {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': 'Wichteln online auslosen – so geht’s in 25 Sekunden',
            'description': 'Namen eintragen, auslosen, jeder bekommt seinen geheimen Link per WhatsApp, E-Mail oder SMS – Geheimnis lüften und beschenken. Kostenlos, ohne Anmeldung.',
            'thumbnailUrl': DOMAIN + VIDEO['poster'], 'contentUrl': DOMAIN + VIDEO['src'], 'uploadDate': VIDEO['datum'], 'duration': VIDEO['dauer']}


SEARCH = []  # Suchindex: (Pfad, Titel, Beschreibung, Stichworte) – schreibt extras() nach /suche.json


# Zusatzinhalt für dünne Seiten (16.11., Seiten-Check: 330–500 Wörter) – Abschnitt + sichtbare Fragen + FAQPage, vor </article>
MEHR_INHALT = {
    '/schrottwichteln/': ('''<h2>Tipps für gelungenes Schrottwichteln</h2>
<ul>
  <li><b>Regel vorher klären:</b> Nur Dinge, die man schon zu Hause hat – oder darf auch etwas vom Flohmarkt für höchstens 2–3 Euro dabei sein?</li>
  <li><b>Lustig ja, eklig nein:</b> Nichts Kaputtes, Verdorbenes oder Benutztes wie alte Socken. Kitsch, Werbegeschenke und Fehlkäufe sind perfekt.</li>
  <li><b>Verpackung gehört zum Witz:</b> Je schöner das Päckchen, desto größer das Lachen beim Auspacken.</li>
  <li><b>Eine Geschichte dazu erzählen:</b> „Diese Vase hat meine Tante 2009 im Urlaub gekauft …“ – das macht aus Schrott einen Schatz.</li>
  <li><b>Was übrig bleibt:</b> Nicht wegwerfen, sondern in eine Tauschkiste legen oder spenden.</li>
</ul>
<h2>Schrottwichteln oder normales Wichteln?</h2>
<p>Beim normalen Wichteln kauft jeder ein neues Geschenk für eine bestimmte Person, die vorher ausgelost wird. Beim Schrottwichteln bringt jeder etwas mit, das er loswerden möchte, und erst der Würfel entscheidet, wer am Ende was bekommt. Es kostet also nichts, sorgt für viel Gelächter und ist nebenbei nachhaltig – ideal für Teams, in denen nicht jeder Geld ausgeben möchte.</p>
''', [
        ('Was ist Schrottwichteln?', 'Eine lustige Wichtel-Variante: Jeder bringt ein verpacktes Geschenk mit, das er zu Hause nicht mehr braucht – Kitsch, Fehlkäufe oder Werbegeschenke. Reihum wird gewürfelt und getauscht, bis jeder ein Päckchen hat.'),
        ('Was darf man beim Schrottwichteln verschenken?', 'Alles, was noch funktioniert und sauber ist, aber zu Hause nur herumsteht: alte Deko, doppelte Bücher, Werbegeschenke, ungeliebte Tassen. Tabu sind kaputte, verdorbene oder benutzte Dinge.'),
        ('Wie viel darf ein Schrottwichtel-Geschenk kosten?', 'Am besten gar nichts – das ist ja der Witz. Manche Gruppen erlauben einen Flohmarkt-Fund für 2 bis 3 Euro. Sprecht das vorher ab.'),
        ('Wie läuft Schrottwichteln mit Würfeln ab?', 'Alle Päckchen liegen in der Mitte. In Runde 1 darf sich jeder, der eine 6 würfelt, ein Geschenk nehmen. In Runde 2 läuft ein Timer, und je nach Zahl wird weitergegeben, getauscht oder geklaut. Die genauen Regeln findest du bei Wichteln mit Würfeln.'),
        ('Wie heißt Schrottwichteln noch?', 'Je nach Region auch Ramschwichteln oder Schrottgeschenke-Tausch. Im Englischen ist das Spiel als White Elephant bekannt.'),
    ]),
    '/wichteln-einladung-vorlage/': ('''<h2>Was in eine Wichtel-Einladung gehört</h2>
<ul>
  <li><b>Datum und Ort der Bescherung</b> – zum Beispiel bei der Weihnachtsfeier.</li>
  <li><b>Budget</b> – im Büro sind 10 Euro üblich, in der Familie oft 20 bis 30 Euro.</li>
  <li><b>Anmeldeschluss</b> – etwa eine Woche vor dem Auslosen.</li>
  <li><b>Wie ausgelost wird</b> – zum Beispiel online mit geheimem Link für jeden.</li>
  <li><b>Besondere Regeln</b> – etwa Schrottwichteln, Würfeln oder Buchstaben-Wichteln.</li>
</ul>
<h2>Einladung per WhatsApp oder E-Mail – Text zum Kopieren</h2>
<blockquote><p>🎁 <b>Wir wichteln!</b> Bescherung am [Datum] bei [Ort], Budget [Betrag] Euro. Wer mitmachen will, meldet sich bis [Datum] bei mir. Danach lose ich online aus – jeder bekommt einen geheimen Link aufs Handy und sieht nur, wen er selbst beschenkt. 🤫</p></blockquote>
<p>Wenn alle Namen da sind: <a href="/">Wichtelgruppe auslosen</a> und die Links verschicken. Wie das per WhatsApp geht, steht unter <a href="/wichteln-per-whatsapp/">Wichteln per WhatsApp</a>.</p>
''', [
        ('Wann sollte man zum Wichteln einladen?', 'Etwa 3 bis 5 Wochen vor der Bescherung. Dann bleibt Zeit für die Anmeldung, und nach dem Auslosen haben alle noch 2 bis 4 Wochen, um ein Geschenk zu besorgen.'),
        ('Wie formuliere ich eine Einladung zum Wichteln im Büro?', 'Kurz und locker: Datum der Bescherung, Budget, Anmeldeschluss und wie ausgelost wird. Ein Satz mit Augenzwinkern hilft – und der Hinweis, dass Mitmachen freiwillig ist.'),
        ('Kann ich die Einladung per WhatsApp verschicken?', 'Ja. Oben steht ein Text zum Kopieren. Für das Schwarze Brett oder die Kaffeeküche gibt es die Vorlage zum Ausdrucken mit Teilnehmerliste.'),
        ('Muss jeder beim Wichteln mitmachen?', 'Nein, Wichteln sollte immer freiwillig sein – gerade im Büro. Wer nicht mitmachen möchte, ist bei der Bescherung trotzdem herzlich willkommen.'),
    ]),
    '/wunschzettel/': ('''<h2>Was auf einen guten Wunschzettel gehört</h2>
<ul>
  <li><b>Hobbys und Vorlieben:</b> „liest gern Krimis“, „trinkt viel Tee“, „mag alles mit Katzen“.</li>
  <li><b>Lieblingsfarbe oder Stil</b> – praktisch bei Tassen, Schals oder Deko.</li>
  <li><b>Größen</b> bei Socken, Mützen oder Handschuhen.</li>
  <li><b>No-Gos</b> im Feld „Bitte nicht …“: Allergien, kein Alkohol, keine Deko.</li>
</ul>
<h2>Wunschzettel oder Tipp beim Auslosen?</h2>
<p>Beides geht: Beim <a href="/">Auslosen</a> kann der Organisator zu jeder Person einen kurzen <b>💡 Tipp</b> eintragen – den sieht nur, wer diese Person zieht. Der Wunschzettel hier ist für alle, die lieber selbst aufschreiben, was sie sich wünschen, und ihn in die Gruppe schicken.</p>
''', [
        ('Wie funktioniert der Wichtel-Wunschzettel?', 'Du trägst deinen Namen und bis zu 5 Wünsche ein und schickst den Wunschzettel als Link, zum Beispiel per WhatsApp in eure Wichtelgruppe. Wer dich gezogen hat, öffnet den Link und weiß Bescheid.'),
        ('Werden meine Wünsche gespeichert?', 'Nein. Die Wünsche stecken nur im Link selbst, im Teil nach dem #-Zeichen – der wird nie an unseren Server geschickt und nirgends gespeichert.'),
        ('Ist ein Wunschzettel beim Wichteln nicht unfair?', 'Im Gegenteil: Er verhindert Fehlkäufe. Am besten schreibst du Ideen statt konkreter Produkte, dann bleibt trotzdem eine Überraschung.'),
        ('Kostet der Wunschzettel etwas?', 'Nein, er ist kostenlos und braucht keine Anmeldung – weder für dich noch für deinen Wichtel.'),
    ]),
    '/rubbellos/': ('''<h2>Wann ein Rubbellos besonders gut passt</h2>
<ul>
  <li><b>Erlebnisse verschenken:</b> Kino, Konzert oder Ausflug lassen sich schlecht einpacken – als Rubbellos werden sie zur Überraschung.</li>
  <li><b>Aus der Ferne:</b> Für Familie oder Freunde, die weit weg wohnen – der Link kommt sofort an.</li>
  <li><b>Last Minute:</b> In zwei Minuten erstellt, auch wenn das eigentliche Geschenk erst später kommt.</li>
  <li><b>Zum Wichteln:</b> Als Gutschein für ein gemeinsames Frühstück oder „Ich übernehme deinen Abwasch“.</li>
</ul>
''', [
        ('Wie funktioniert ein Rubbellos per WhatsApp?', 'Du trägst ein, was unter der Rubbelschicht stehen soll, erstellst den Link und schickst ihn per WhatsApp, E-Mail oder einer anderen App. Die beschenkte Person öffnet den Link und rubbelt das Geschenk mit dem Finger frei.'),
        ('Sieht man das Geschenk schon in der Nachricht?', 'Nein. Der Text, den du verschickst, verrät das Geschenk nicht – erst beim Freirubbeln wird es sichtbar.'),
        ('Kostet das Rubbellos etwas?', 'Nein, das Rubbellos ist kostenlos und braucht keine Anmeldung.'),
        ('Wird mein Geschenk gespeichert?', 'Nein. Der Inhalt steckt nur im Link selbst und wird nirgends gespeichert.'),
    ]),
}


def mehr_inhalt(path, body, extra):
    if path not in MEHR_INHALT:
        return body, extra
    blk, fq = MEHR_INHALT[path]
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in fq)
    ld_ = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in fq]}
    i = body.rfind('</article>')
    block = f'{blk}<h2 id="fragen">Häufige Fragen</h2>\n{faq}\n'
    body = body[:i] + block + body[i:] if i >= 0 else body + block
    return body, extra + ld(ld_)


# Amazon-Bestsellerliste (Toni 26.12.: „das ganze Jahr über Geld sammeln“): Knopf auf /links/ + Zeile nach den Karten der
# Geschenke-Ratgeber. Nur der Name der Amazon-Liste, weiter KEIN „Bestseller“-Etikett an Produkten. Nie auf Kinder-/Onni-Seiten.
BESTSELLER_URL = f'https://www.amazon.de/gp/bestsellers?tag={AMAZON_TAG}'
BESTSELLER_SEITEN = {f'/{p}/' for p in (
    'adventskalender-befuellen', 'adventskalender-ideen', 'black-friday-wichtelgeschenke', 'geschenke-fuer-erzieherin',
    'geschenke-fuer-frauen', 'geschenke-fuer-maenner', 'geschenke-fuer-oma-und-opa', 'gesellschaftsspiele-verschenken',
    'kuscheldecke-verschenken', 'last-minute-wichtelgeschenke', 'lustige-wichtelgeschenke', 'nikolaus-geschenke',
    'wichtelgeschenke-fuer-kollegen', 'wichtelgeschenke-fuer-teenager', 'wichtelgeschenke-mit-buchstaben',
    'wichtelgeschenke-unter-5-euro', 'wichtelgeschenke-unter-10-euro', 'wichtelgeschenke-unter-15-euro',
    'wichtelgeschenke-unter-20-euro', 'wichtelgeschenke-unter-30-euro')}


def mit_bestseller(path, body):
    """Zeile direkt über den Partner-Hinweis nach der letzten Produktkarte (sonst über den letzten Hinweis)."""
    if path not in BESTSELLER_SEITEN:
        return body
    i = body.find('<p class="disclosure">', max(body.rfind('class="idea'), 0))
    i = i if i >= 0 else body.rfind('<p class="disclosure">')
    if i < 0:
        raise SystemExit(f'Bestseller-Zeile: kein Partner-Hinweis auf {path}')
    zeile = (f'<p class="bf-cta">Noch nichts gefunden? <a href="{esc(BESTSELLER_URL)}" rel="sponsored nofollow noopener" '
             f'target="_blank"><strong>Schau in die aktuellen Amazon-Bestseller*</strong></a></p>\n')
    return body[:i] + zeile + body[i:]


def page(path, title, desc, body, extra='', noindex=False, crumb=None, mascot=None, playful=False, body_class=''):
    body, extra = mehr_inhalt(path, body, extra)
    if path in ONNI_REIHE_SEITEN and 'onni-reihe' not in body and '</article>' in body:  # Onni-Tassen vor dem Seitenende (10.12.)
        i = body.rfind('</article>')
        body = body[:i] + onni_reihe('ratgeber-' + path.strip('/')) + '\n' + body[i:]
    if path in VIDEO_EINBAU and VIDEO_EINBAU[path]['src'] not in body:  # Video direkt unter die Einleitung
        m = re.search(r'<p class="lead">.*?</p>', body, re.S)
        if m:
            body = body[:m.end()] + '\n' + video_block(VIDEO_EINBAU[path]) + body[m.end():]
    extra = video_schema(body, extra)
    if not noindex:
        SEARCH.append({'u': path, 't': title.split(' | ')[0], 'd': desc, 'k': ' '.join(re.sub(r'<[^>]+>', '', h) for h in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', body, re.S))})
    # Bild + Einleitung als Einheit (09.11., Toni: „Onni und daneben leerer Raum“): am Desktop Text mittig neben dem Bild,
    # am Handy bleibt das Bild rechts im Text (CSS .intro)
    body = re.sub(r'(<figure class="photo photo-ai(?: hochkant)?">.*?</figure>)\s*(<p class="lead">.*?</p>)', r'<div class="intro">\1\2</div>', body, count=1, flags=re.S)
    if mascot and 'photo-ai' not in body:  # 3D-Bild ersetzt den gezeichneten Wichtel
        body = body.replace('<article>\n<h1>', f'<article>\n{pose_img(mascot)}\n<h1>', 1)
    body = mit_bestseller(path, body)
    if path in PRAEMIE_SEITEN:
        i = body.rfind('<div class="cta-box">')  # vor dem Auslosen-Kasten, sonst vor dem Seitenende
        i = i if i >= 0 else body.rfind('</article>')
        body = body[:i] + PRAEMIE_SEITEN[path] + body[i:] if i >= 0 else body + PRAEMIE_SEITEN[path]
    if path in SPIELE_HINWEIS_SEITEN:  # Toni 19.11.: „Auf der Suche nach Gesellschaftsspielen?“ → Top 10
        i = body.find('<h2 id="fragen">')
        i = i if i >= 0 else body.rfind('<div class="cta-box">')
        i = i if i >= 0 else body.rfind('</article>')
        body = body[:i] + SPIELE_HINWEIS + body[i:] if i >= 0 else body + SPIELE_HINWEIS
    if not noindex and path not in BF_OHNE and 'bf-banner' not in body:
        body = body.replace('<h1>', BF_BANNER + '<h1>', 1)
    if crumb:
        nav, trail = crumbs(path, crumb)
        body = nav + '\n' + body
        extra += ld(trail, article_ld(path, title, desc))
    html = f'''<!doctype html>
<html lang="de">
<head>
{head(title, desc, path, extra, noindex)}
</head>
<body{(' class="' + ' '.join(c for c in ('verspielt' if playful else '', body_class) if c) + '"') if (playful or body_class) else ''}>
{(HEADER_KIND if path in KINDER_OHNE_ASK else HEADER_ELTERN) if path in KINDER_OHNE_AMAZON else HEADER}
<main>
{body}
</main>
{FOOTER}
<script src="/assets/site.js"></script>
</body>
</html>
'''
    target = OUT / path.strip('/') / 'index.html' if path != '/' else OUT / 'index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(asset_v(html), encoding='utf-8')


def style_css():
    css = (SRC / 'assets' / 'style.css').read_text(encoding='utf-8')
    if AUSSEHEN == 'wald':
        css += '\n' + (SRC / 'assets' / 'aussehen-wald.css').read_text(encoding='utf-8')
    if WALD_TEXTE:
        css += '\n' + (SRC / 'assets' / 'startbild-wald.css').read_text(encoding='utf-8')
    return css


def asset_v(html):
    """Versionsnummer an /assets/*.css|js (13.11.: Browser hielt alte style.css bis zu 10 Min.) – Hash des Quelltexts."""
    import hashlib
    def rep(m):
        f = SRC / 'assets' / m.group(1)
        inhalt = style_css().encode() if f.name == 'style.css' else f.read_bytes() if f.exists() else b''
        v = hashlib.md5(inhalt).hexdigest()[:8] if inhalt else ''
        return f'/assets/{m.group(1)}?v={v}"' if v else m.group(0)
    return re.sub(r'/assets/([\w.-]+\.(?:css|js))"', rep, html)


def amazon_url(query, max_eur=None):
    # max_eur (16.11.): Amazon-Preisfilter „bis X €“ (rh=p_36:-Cent) – nur Filter, auf unserer Seite steht kein Preis
    params = {'k': query, **({'rh': f'p_36:-{max_eur * 100}'} if max_eur else {}), **({'tag': AMAZON_TAG} if AMAZON_TAG else {})}
    return 'https://www.amazon.de/s?' + urlencode(params)


def amazon_link(query, label='Ideen bei Amazon ansehen*', max_eur=None):
    href = amazon_url(query, max_eur)
    mx = f' data-max="{max_eur}"' if max_eur else ''
    return f'<a href="{esc(href)}" data-amazon="{esc(query)}"{mx} rel="sponsored nofollow noopener" target="_blank">{esc(label)}</a>'



# „Direkt shoppen“ (Toni 17.11.: „man muss zu viel klicken“): Knopf im Kopf öffnet Feld mit Direktsprüngen –
# Amazon-Suche mit Partner-ID (Werbung) + eigene Spreadshop-Produkte. Auf Kinderseiten (KINDER_OHNE_AMAZON) nur der eigene Shop.
KINDER_OHNE_AMAZON = {'/onni-adventskalender/', '/wichtel-abschied/', '/wichtel-ausmalbilder/', '/was-ist-ein-wichtel/', '/onni/', '/onni-verschenken/'}
_SHOP_EIGEN = [  # Spreadshop-Neuheiten 17.11. (Produkttyp 4914 Weihnachtspulli, 5058 Schürze, 5060 Kissen) – Motiv mit Wunschnamen
    ('🎄', 'Weihnachtspulli mit Namen', 'https://wichtellos.myspreadshop.de/mein+wichtel+heisst+wunschname+weiss-A3286f96983df2110?sellable=rnth9dlkuya8-4914'),
    ('🍪', 'Weihnachts-Schürze', 'https://wichtellos.myspreadshop.de/mein+wichtel+heisst+mit+wunschnamen-A3286f9698f7fcc89?sellable=rnth9dot0689-5058'),
    ('🛋️', 'Weihnachts-Kissen', 'https://wichtellos.myspreadshop.de/mein+wichtel+heisst+mit+wunschnamen-A3286f9698f7fcc89?sellable=rnth9dot0689-5060'),
]


def shop_panel(mit_amazon=True):
    a = lambda href, txt, extra='': (f'<a class="sp-btn" href="{esc(href)}" rel="sponsored nofollow noopener" target="_blank"{extra}>{txt}* →</a>')
    amz = ''
    if mit_amazon:
        amz = ('<div class="sp-gruppe"><p class="sp-k">Bei Amazon <span>· Werbung*</span></p>'
               + a(amazon_url('kleine geschenke', 10), '🎁 Kleine Geschenke bis 10 €')
               + a(amazon_url('geschenkideen', 20), '🎁 Geschenkideen bis 20 €')
               + a(amazon_url('lustige geschenke'), '😂 Lustige Geschenke')
               + '</div>')
    eigen = ('<div class="sp-gruppe"><p class="sp-k">Unser Wichtel-Shop</p>'
             + '<a class="sp-btn sp-eigen" href="/wichtel-tassen/">☕ Onnis Tassen, Shirts &amp; Teddys →</a>'
             + '<a class="sp-btn sp-eigen" href="https://wichtellos.myspreadshop.de" rel="noopener" target="_blank">🛍️ Direkt zum Onni-Shop →</a></div>')
    fuss = ('<p class="sp-fuss">* Amazon-Partnerlinks: Kaufst du dort, bekommen wir eine kleine Provision – für dich ändert sich nichts. '
            '<a href="/geschenke-generator/">Lieber erst stöbern? Zum Geschenkfinder</a></p>' if mit_amazon else '')
    return (f'<div id="shop-panel" class="shop-panel" hidden><div class="shop-inner">{amz}{eigen}{fuss}'
            '<button type="button" class="shop-close" aria-label="Schließen">✕</button></div></div>')



# Aufklapp-Menüs im Kopf (Toni 19.11.: „wie Direkt shoppen, bei allen“) – je Feld zwei Spalten, nur eigene Seiten (keine Werbung)
MENUE = [
    ('dd-ideen', [  # 30.12. gekürzt (Toni: „das ist doch zu viel“), der Rest steht auf /alle-seiten/
        [('🎁', 'Onnis Geschenkefinder', '/geschenke-generator/'), ('❓', 'Was schenke ich wem?', '/was-schenke-ich/'),
         ('🎂', 'Zum 50. Geburtstag', '/geschenk-zum-50-geburtstag/'), ('🎂', 'Zum 60. Geburtstag', '/geschenk-zum-60-geburtstag/'),
         ('👵', 'Oma zum Geburtstag', '/geschenk-fuer-oma-zum-geburtstag/')],
        [('👔', 'Geschenke für Männer', '/geschenke-fuer-maenner/'), ('💐', 'Geschenke für Frauen', '/geschenke-fuer-frauen/'),
         ('👴', 'Geschenke für Oma & Opa', '/geschenke-fuer-oma-und-opa/'), ('🎯', 'Gesellschaftsspiele: Top 10', '/gesellschaftsspiele-verschenken/'),
         ('📋', 'Alle Seiten', '/alle-seiten/')]]),
    ('dd-budget', [
        [('💶', 'Wichtelgeschenke unter 5 €', '/wichtelgeschenke-unter-5-euro/'), ('💶', 'Wichtelgeschenke unter 10 €', '/wichtelgeschenke-unter-10-euro/'),
         ('💶', 'Wichtelgeschenke unter 15 €', '/wichtelgeschenke-unter-15-euro/')],
        [('💶', 'Wichtelgeschenke unter 20 €', '/wichtelgeschenke-unter-20-euro/'), ('💶', 'Wichtelgeschenke unter 30 €', '/wichtelgeschenke-unter-30-euro/')]]),
    ('dd-wichteln', [
        [('🎁', 'Jetzt kostenlos auslosen', '/'), ('❓', 'Wie funktioniert Wichteln?', '/wie-funktioniert-wichteln/'),
         ('🎲', 'Wichteln mit Würfeln', '/wichteln-wuerfeln-regeln/'), ('🗑️', 'Schrottwichteln', '/schrottwichteln/'),
         ('🃏', 'Wichtel-Varianten', '/wichteln-varianten/'), ('🚪', 'Julklapp: Brauch & Regeln', '/julklapp/')],
        [('💼', 'Wichteln im Büro', '/wichteln-im-buero/'), ('🏫', 'Schule & Kita', '/wichteln-schule-kita/'),
         ('💬', 'Wichteln per WhatsApp', '/wichteln-per-whatsapp/'), ('📝', 'Wunschzettel', '/wunschzettel/')]]),
    ('dd-advent', [
        [('🚪', 'Wichteltür & 24 Streiche', '/wichteltuer/'), ('🔨', 'Wichteltür selber bauen', '/wichteltuer-selber-bauen/'),
         ('✨', 'Wichtel-Zubehör', '/wichtel-zubehoer/'), ('🌙', 'Onnis Adventskalender', '/onni-adventskalender/'),
         ('🖍️', 'Wichtel-Ausmalbilder', '/wichtel-ausmalbilder/'), ('👋', 'Wichtel-Abschied', '/wichtel-abschied/')],
        [('📅', 'Adventskalender-Ideen', '/adventskalender-ideen/'), ('🎒', 'Adventskalender befüllen', '/adventskalender-befuellen/'),
         ('🥾', 'Nikolaus-Geschenke', '/nikolaus-geschenke/'), ('🍪', 'Plätzchen backen mit Kindern', '/plaetzchen-backen-mit-kindern/')]]),
]


# Fuß (Toni 30.12.: „so viele Seiten unten, das ist doch zu viel“): nur die wichtigsten Links, die ganze Liste aus FOOTER steht auf /alle-seiten/
_FN = re.search(r'<nav class="footer-groups".*?</nav>', FOOTER, re.S).group(0)
ALLE_SEITEN = re.findall(r'<summary>(.*?)</summary>(<ul>.*?</ul>)', _FN, re.S)
FUSS_LINKS = [('Wichteln auslosen', '/'), ('Onnis Geschenkefinder', '/geschenke-generator/'), ('Was schenke ich wem?', '/was-schenke-ich/'),
              ('Päckchen verschicken', '/paeckchen-verschicken/'), ('Onnis Geschichten', '/onni-adventskalender/'),
              ('Onnis Tassen', '/wichtel-tassen/'), ('Alle Seiten', '/alle-seiten/')]
FOOTER = FOOTER.replace(_FN, '<nav class="fuss-links" aria-label="Wichtige Seiten">' + ''.join(f'<a href="{h}">{esc(t)}</a>' for t, h in FUSS_LINKS) + '</nav>')


def alle_seiten_page():
    teile = '\n'.join(f'<h2>{t}</h2>\n{ul}' for t, ul in ALLE_SEITEN)
    page('/alle-seiten/', 'Alle Seiten von WichtelLos im Überblick', 'Alle Seiten auf einen Blick: Wichteln auslosen, Geschenkideen, Spiele, Wichteltür und Onnis Geschichten.',
         f'<article class="alle-seiten">\n<h1>Alle Seiten</h1>\n{teile}\n</article>', crumb='Alle Seiten')


def menue_panels():
    out = []
    for pid, spalten in MENUE:
        grp = ''.join('<div class="sp-gruppe">' + ''.join(f'<a class="sp-btn" href="{h}">{i} {esc(t)}</a>' for i, t, h in sp) + '</div>' for sp in spalten)
        out.append(f'<div id="{pid}" class="shop-panel dd-panel" hidden><div class="shop-inner">{grp}'
                   '<button type="button" class="shop-close" aria-label="Schließen">✕</button></div></div>')
    return ''.join(out)


# ChatGPT-Knopf neben der Lupe (Toni 13.12.: „besser oben neben der Lupe“), nicht auf Kinderseiten
# OnniGPT (13.12., Toni): Knopf öffnet erst ein Fenster wie die Lupe; Handy zeigt „OnniGPT“ unter 💬.
# Ohne JavaScript bleibt es ein normaler Link zu ChatGPT.
ASK_BTN = ('<a class="ask-btn" href="https://chatgpt.com/b/wichtellos-de" rel="noopener" target="_blank" '
           'aria-controls="ask-panel" aria-expanded="false" title="Frag OnniGPT – Onnis Assistent in ChatGPT">'
           '<i aria-hidden="true">💬</i><span class="ask-l">Frag OnniGPT</span><span class="ask-k" aria-hidden="true">OnniGPT</span></a>')
ASK_PANEL = '''<div id="ask-panel" class="search-panel ask-panel" hidden>
  <div class="search-inner ask-inner" role="dialog" aria-label="Frag OnniGPT">
    <button type="button" class="search-close ask-close" aria-label="Schließen">✕</button>
    <p class="ask-h">💬 Frag OnniGPT 🎄</p>
    <p>Onnis Assistent in ChatGPT beantwortet deine Fragen rund ums Wichteln: Auslosen, Regeln und Geschenkideen.</p>
    <p class="ask-bsp-t">Zum Beispiel:</p>
    <ul class="ask-bsp"><li>„Was schenke ich beim Wichteln für 10 €?“</li><li>„Wie funktioniert Schrottwichteln?“</li><li>„Ein Geschenk für einen Kollegen, den ich kaum kenne?“</li></ul>
    <a class="ask-go" href="https://chatgpt.com/b/wichtellos-de" rel="noopener" target="_blank">Jetzt OnniGPT fragen →</a>
    <p class="ask-hint">Öffnet sich in ChatGPT. Lieber selbst stöbern? → <a href="/geschenke-generator/">Onnis Geschenkefinder</a></p>
  </div>
</div>'''
if WALD_TEXTE:  # ganzjährig: Onni zuerst, Advent nur noch als zweite Spalte
    _OG = '<img class="nav-onni" src="/fotos/onni/onni-gesicht.webp" alt="" width="26" height="26">'  # statt Pilz (Toni 30.12.)
    HEADER = HEADER.replace('🚪 Advent &amp; Kinder ▾', _OG + ' Onni &amp; Kinder ▾').replace('<i>🚪</i>Advent<', f'<i>{_OG}</i>Geschichten<')
    FOOTER = FOOTER.replace('<summary>Kinder &amp; Advent</summary>', '<summary>Onni &amp; Kinder</summary>')
    MENUE = [(pid, sp) if pid != 'dd-advent' else (pid, [
        [('📖', 'Onnis 24 Geschichten', '/onni-adventskalender/'), ('📦', 'Päckchen verschicken', '/paeckchen-verschicken/'),
         ('🖍️', 'Wichtel-Ausmalbilder', '/wichtel-ausmalbilder/'), ('📕', 'Wichtel-Ausmalbuch', '/wichtel-ausmalbuch/')],
        [('🚪', 'Wichteltür & 24 Streiche', '/wichteltuer/'), ('🔨', 'Wichteltür selber bauen', '/wichteltuer-selber-bauen/'),
         ('✨', 'Wichtel-Zubehör', '/wichtel-zubehoer/')]]) for pid, sp in MENUE]
HEADER_KIND = HEADER.replace('<!--ASK-->', '').replace('</div></header>', '</div>' + menue_panels() + shop_panel(False) + '</header>')
# Onni-Elternseiten (Toni 13.12.): OnniGPT-Knopf ja, Amazon weiter nein. Nur echte Kinderseiten ganz ohne Knopf.
KINDER_OHNE_ASK = {'/wichtel-ausmalbilder/'}  # Adventskalender seit 13.12. mit Knopf (Toni: „nichts mit Kindern am Hut“)
HEADER_ELTERN = HEADER.replace('<!--ASK-->', ASK_BTN).replace('</div></header>', '</div>' + ASK_PANEL + menue_panels() + shop_panel(False) + '</header>')
HEADER = HEADER.replace('<!--ASK-->', ASK_BTN).replace('</div></header>', '</div>' + ASK_PANEL + menue_panels() + shop_panel(True) + '</header>')

def product_links(q, asin=None):
    # Direktlink aufs Produkt + Suchlink als Rückfallebene, falls es mal ausverkauft ist
    if not asin:
        return amazon_link(q, 'Bei Amazon ansehen*')
    href = f'https://www.amazon.de/dp/{asin}' + (f'?tag={AMAZON_TAG}' if AMAZON_TAG else '')
    return (f'<a href="{esc(href)}" rel="sponsored nofollow noopener" target="_blank">Bei Amazon ansehen*</a>'
            f' <span class="alt-link">{amazon_link(q, "weitere Modelle*")}</span>')


# ---------- Amazon-Produktkarten (Marketing 08.12., Plan marketing/AMAZON-PRODUKTKARTEN.md) ----------
# Daten: tools/amazon_daten.py → amazon-daten.json (nur Produktdaten aus der Creators API, keine Zugangsdaten).
# Jede Ideen-Karte mit Amazon-Link bekommt Produktbild, Preis mit Stand und Direktlink; je Abschnitt stehen die
# meistgekauften (Verkaufsrang) oben – ohne „Bestseller“-Etikett (Toni). Preise > 24 Std. blendet site.js aus.
AMAZON_DATEN = Path(os.environ.get('AMAZON_DATEN') or SRC / 'amazon-daten.json')  # Vorschau darf eigene Daten nehmen
# 13.12. Muster (Toni): je Karte 2 Alternativen (günstiger/hochwertiger per Preisvergleich) – erst auf diesen Seiten
ALT_SEITEN = {'/wichtelgeschenke-unter-10-euro/'}
_IDEA_KARTE = re.compile(r'<div class="idea">\n(.*?)\n</div>', re.S)
_JEDE_KARTE = re.compile(r'\n?(?:<!--r:(\d+)-->)?<div class="idea[^"]*"[^>]*>\n.*?\n</div>', re.S)


def _karten_sortieren(s):
    """Innerhalb jedes .idea-grid die Amazon-Karten nach Verkaufsrang ordnen; andere Karten behalten ihren Platz."""
    starts = [m.end() for m in re.finditer(r'<div class="idea-grid"[^>]*>\n', s)]
    for start in reversed(starts):
        pos, karten = start, []
        while (m := _JEDE_KARTE.match(s, pos)):
            karten.append((m.group(1), m.group(0).lstrip('\n')))
            pos = m.end()
        if len(karten) < 2:
            continue
        amz = sorted((k for k in karten if k[0]), key=lambda k: int(k[0]))
        it = iter(amz)
        neu = [next(it) if k[0] else k for k in karten]
        s = s[:start] + '\n'.join(k[1] for k in neu) + s[pos:]
    return s


def _berlin(t):
    """UTC → deutsche Zeit ohne tzdata (fehlt unter Windows): MEZ, Sommerzeit letzter So. März bis letzter So. Okt. 01:00 UTC."""
    from datetime import datetime, timedelta, timezone
    def letzter_so(j, m):
        d = datetime(j, m + 1, 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    t = t.astimezone(timezone.utc)
    sommer = letzter_so(t.year, 3) <= t < letzter_so(t.year, 10)
    return t + timedelta(hours=2 if sommer else 1)


def _pk_alternativen(p, alts, ohne_preis):
    """Zeile „Alternativen:“ mit 2 Mini-Produkten; Etikett nur per Preisvergleich mit dem Hauptprodukt."""
    if not alts:
        return ''
    alts = sorted(alts, key=lambda k: k.get('betrag') or 0)
    teile = []
    for k in alts:
        et = ''
        if k.get('betrag') and p.get('betrag'):
            et = 'günstiger' if k['betrag'] < p['betrag'] else 'hochwertiger' if k['betrag'] > p['betrag'] else ''
        kurz = k['titel'][:60] + ('…' if len(k['titel']) > 60 else '')
        preis = '' if ohne_preis else f'<b>{esc(k["preis"])}</b>'
        teile.append(f'<a class="pk-alt-p" href="{esc(k["url"])}" rel="sponsored nofollow noopener" target="_blank" title="{esc(kurz)}">'
                     f'<img src="{esc(k["img"])}" alt="{esc(kurz)}" width="48" height="48" loading="lazy" decoding="async" referrerpolicy="no-referrer">'
                     f'<span>{preis}{f"<small>{et}</small>" if et else ""}</span></a>')
    return f'  <p class="pk-alt"><span class="pk-alt-k">Alternativen:</span>{"".join(teile)}</p>\n'


def amazon_karten():
    if not AMAZON_DATEN.exists():
        print('amazon-daten.json fehlt – Ideen-Karten bleiben ohne Produkte')
        return
    from datetime import datetime, timedelta, timezone
    from html import unescape
    d = json.loads(AMAZON_DATEN.read_text(encoding='utf-8'))
    zeit = datetime.fromisoformat(d['stand'])
    alter = datetime.now(timezone.utc) - zeit
    # 13.12. (Toni „ok ja“): Website-Änderungen müssen nicht mehr auf den Amazon-Lauf warten. 24–72 Std. alte Daten:
    # Karten mit Bild + Link, aber OHNE Preis (Regel: Preis höchstens 24 Std. alt). Älter als 72 Std.: keine Produkte.
    if alter > timedelta(hours=72):
        print('!!! amazon-daten.json ist älter als 72 Std. – erst tools/amazon_daten.py laufen lassen. Karten ohne Produkte.')
        return
    ohne_preis = alter > timedelta(hours=24)
    if ohne_preis:
        print('Hinweis: amazon-daten.json ist älter als 24 Std. – Produktkarten ohne Preis.')
    stand = _berlin(zeit).strftime('%d.%m.%Y, %H:%M')
    anzahl = 0
    fest_datei = SRC / 'amazon-fest.json'  # Suchbegriff → feste ASIN, wenn die Suche Falsches liefert (Marketing 08.12.)
    fest_q = json.loads(fest_datei.read_text(encoding='utf-8')) if fest_datei.exists() else {}
    for f in OUT.rglob('index.html'):
        pfad = '/' + f.parent.relative_to(OUT).as_posix() + '/' if f.parent != OUT else '/'
        if pfad in KINDER_OHNE_AMAZON:
            continue
        s = f.read_text(encoding='utf-8')
        genutzt = set()

        def karte(m):
            nonlocal anzahl
            b = m.group(1)
            dp = re.search(r'amazon\.de/dp/(\w{10})', b)
            q = re.search(r'data-amazon="([^"]+)"(?: data-max="(\d+)")?', b)
            kand = [d['asin'][dp.group(1)]] if dp and dp.group(1) in d['asin'] else []
            if q:
                fq = fest_q.get(unescape(q.group(1)))
                if fq and fq in d['asin'] and not kand and not (q.group(2) and (d['asin'][fq]['betrag'] or 0) > int(q.group(2))):
                    kand = [d['asin'][fq]]
                else:
                    fq = None
                kand += d['suche'].get(f'{unescape(q.group(1))}|{q.group(2) or ""}', [])
            p = next((k for k in kand if k['asin'] not in genutzt), None)
            if not p:
                return m.group(0)
            genutzt.add(p['asin'])
            alts = []
            if pfad in ALT_SEITEN:
                for k in kand:
                    if k['asin'] != p['asin'] and k['asin'] not in genutzt and k['asin'] not in {x['asin'] for x in alts}:
                        alts.append(k)
                    if len(alts) == 2:
                        break
            anzahl += 1
            text = '\n'.join(z for z in b.split('\n') if 'amazon.de' not in z)
            alt = (f' <span class="alt-link">{amazon_link(unescape(q.group(1)), "weitere Modelle*", int(q.group(2)) if q.group(2) else None)}</span>'
                   if q else '')
            kurz = p['titel'][:70] + ('…' if len(p['titel']) > 70 else '')
            a = f'href="{esc(p["url"])}" rel="sponsored nofollow noopener" target="_blank"'
            fest = f' data-asin="{p["asin"]}"' if (dp and p['asin'] == dp.group(1)) or (q and p['asin'] == fq) else ''  # feste ASIN merken (amazon_daten.py)
            return (f'<!--r:{p["rang"]}--><div class="idea pk"{fest}>\n'
                    f'  <a class="pk-bild" {a}><img src="{esc(p["img"])}" alt="{esc(kurz)}" width="500" height="500" loading="lazy" decoding="async" referrerpolicy="no-referrer"></a>\n'
                    f'{text}\n'
                    f'  <p class="pk-titel">{esc(kurz)}</p>\n'
                    + ('' if ohne_preis else f'  <p class="pk-preis" data-stand="{esc(d["stand"])}">{esc(p["preis"])} <span>inkl. MwSt., Stand {stand}*</span></p>\n') +
                    f'  <a class="pk-knopf" {a}>Bei Amazon ansehen*</a>{alt}\n'
                    + _pk_alternativen(p, alts, ohne_preis) +
                    f'</div>')

        neu = _karten_sortieren(_IDEA_KARTE.sub(karte, s))
        if pfad in ALT_SEITEN:  # Überschrift „– mit über N Produkten zur Auswahl“ (Toni 13.12.), N wird jedes Mal neu gezählt
            n_pr = neu.count('<div class="idea pk"') + neu.count('class="pk-alt-p"')
            if n_pr >= 100:
                neu = neu.replace('</h1>', f' – mit über {n_pr // 10 * 10} Produkten zur Auswahl</h1>', 1)
        if neu != s:
            f.write_text(neu, encoding='utf-8')
    print(f'Amazon-Produktkarten: {anzahl} Karten mit Produkt (Stand {stand})')

# ---------- Geschenkseiten ----------

GIFTS = {
    5: dict(
        title='Wichtelgeschenke unter 5 Euro: 12 kleine Ideen mit Wirkung',
        desc='Wichtelgeschenke unter 5 Euro: 12 Ideen zum Naschen, Wohlfühlen und für den Schreibtisch – perfekt für Büro, Schule und kleine Budgets.',
        intro='5 Euro sind knapp – aber gerade dann zählt die Idee mehr als der Preis. Diese Kleinigkeiten passen ins Budget und sorgen trotzdem für ein Lächeln, ob im Büro, in der Schulklasse oder im Verein.',
        groups=[
            ('Zum Naschen', [
                ('Kakao am Stiel', 'In heiße Milch rühren, fertig – das perfekte Mini-Geschenk für kalte Tage.', 'Kakao am Stiel'),
                ('Glückskekse', 'Mit Spruch zum Vorlesen – sorgt bei der Bescherung gleich für Gesprächsstoff.', 'Glückskekse'),
                ('Retro-Süßigkeiten', 'Brausepulver, Lakritz und Co. wecken Kindheitserinnerungen.', 'Retro Süßigkeiten Mix'),
                ('Glühweingewürz', 'Ein Beutel Gewürzmischung macht aus Rotwein oder Saft ein Wintergetränk.', 'Glühweingewürz'),
            ]),
            ('Zum Wohlfühlen', [
                ('Badekugel', 'Duftet, sprudelt und macht aus jedem Bad einen kleinen Wellness-Abend.', 'Badekugel'),
                ('Lippenpflege', 'Klein, nützlich und im Winter garantiert in Gebrauch.', 'Lippenpflege Geschenk'),
                ('Handcreme im Mini-Format', 'Passt in jede Tasche – ideal gegen trockene Winterhände.', 'Handcreme mini'),
                ('Duft-Teelichter', 'Ein paar Teelichter mit Winterduft machen es sofort gemütlich.', 'Duftteelichter'),
            ]),
            ('Für den Schreibtisch', [
                ('Mini-Notizblock mit Spruch', 'Ein witziger Spruch macht ihn zum Hingucker im Büro.', 'Notizblock lustig Spruch'),
                ('Washi-Tape', 'Bunte Klebebänder zum Basteln, Verpacken und Verzieren.', 'Washi Tape Weihnachten'),
                ('Lustiger Kugelschreiber', 'Mit Figur, Licht oder Spruch – benutzt wird er jeden Tag.', 'lustiger Kugelschreiber'),
                ('Kresse-Anzuchtset', 'Ein bisschen Grün für die Fensterbank – wächst in wenigen Tagen.', 'Kresse Anzuchtset'),
            ]),
        ],
        tips=[
            'Kombiniere zwei Kleinigkeiten: Kakao am Stiel plus Glückskeks wirkt wie ein kleines Set.',
            'Selbst gemacht zählt doppelt: Plätzchen oder gebrannte Mandeln im Glas kosten wenig und kommen gut an.',
            'Bei kleinen Budgets macht die Verpackung viel aus – Packpapier, Schleife und ein Tannenzweig genügen.',
        ],
    ),
    10: dict(
        title='Wichtelgeschenke unter 10 Euro: 12 Ideen, auch für Kollegen',
        desc='Wichtelgeschenke unter 10 Euro: 12 Ideen, die fast immer passen – auch für Kollegen, die du kaum kennst. Mit Tipps fürs Büro-Wichteln.',
        intro='10 Euro sind das Klassiker-Budget beim Wichteln – vor allem unter Arbeitskollegen. Hier findest du Wichtelgeschenke bis 10 Euro, die für fast jeden passen: unisex, auch wenn du die beschenkte Person kaum kennst, und ein paar ausgefallene Ideen für mehr Lacher.',
        groups=[
            ('Passt für fast jeden', [
                ('Kuschelsocken', 'Warm, weich und immer gern gesehen – gibt es in vielen lustigen Mustern.', 'Kuschelsocken'),
                ('Tasse mit Spruch', 'Ein witziger Spruch sorgt jeden Morgen beim Kaffee für ein Grinsen.', 'Tasse mit Spruch'),
                ('Schönes Notizbuch', 'Für Ideen, Listen oder To-dos – kann wirklich jeder gebrauchen.', 'Notizbuch A5'),
                ('Duftkerze', 'Mit Zimt- oder Tannenduft bringt sie Weihnachtsstimmung nach Hause.', 'Duftkerze Winter'),
            ]),
            ('Für Genießer', [
                ('Gourmet-Schokolade', 'Eine besondere Sorte statt der Standardtafel – etwa mit Chili oder Meersalz.', 'Gourmet Schokolade Geschenk'),
                ('Gewürzmischung', 'Für alle, die gern kochen: ausgefallene Gewürze bringen Abwechslung in die Küche.', 'Gewürzmischung Geschenk'),
                ('Wintertee-Auswahl', 'Verschiedene Sorten zum Probieren – perfekt für gemütliche Abende.', 'Tee Geschenkset Winter'),
                ('Trinkschokolade', 'Heiße Schokolade in besonderen Sorten wärmt an kalten Tagen.', 'Trinkschokolade Geschenk'),
            ]),
            ('Wichtelgeschenke für Kollegen bis 10 Euro', [
                ('Mini-Pflanze', 'Eine Sukkulente oder ein kleiner Kaktus braucht kaum Pflege und verschönert jeden Schreibtisch.', 'Sukkulenten Set'),
                ('Handwärmer', 'Wiederverwendbar – gegen kalte Finger im Büro oder auf dem Weihnachtsmarkt.', 'Handwärmer wiederverwendbar'),
                ('Knobelspiel', 'Ein kleines Geduldsspiel für kurze Pausen zwischendurch.', 'Knobelspiel Holz'),
                ('Kartenspiel', 'Kleine Party- oder Kartenspiele sorgen für Spaß beim nächsten Treffen.', 'Kartenspiel Party'),
            ]),
        ],
        tips=[
            'Kennst du die Person kaum? Wähle etwas zum Genießen oder Wohlfühlen – damit liegst du selten daneben.',
            'Vermeide sehr Persönliches wie Parfüm oder Kleidung in bestimmten Größen.',
            'Im Büro besonders beliebt: Dinge, die man direkt am Arbeitsplatz nutzen kann.',
        ],
    ),
    15: dict(
        title='Wichtelgeschenke unter 15 Euro: 12 Ideen mit Spielraum',
        desc='Wichtelgeschenke unter 15 Euro: 12 Ideen für gemütliche Abende, Knobelfans und Genießer – Geschenke, die länger Freude machen.',
        intro='Mit 15 Euro hast du schon etwas mehr Spielraum – genug für ein Geschenk, das nicht nur kurz Freude macht, sondern auch nach Weihnachten noch benutzt wird.',
        groups=[
            ('Für gemütliche Abende', [
                ('Thermobecher', 'Hält Tee und Kaffee lange warm – für den Weg zur Arbeit oder den Winterspaziergang.', 'Thermobecher'),
                ('Lichterkette mit Batterie', 'Für Fensterbank, Glas oder Regal – ganz ohne Steckdose.', 'Lichterkette Batterie'),
                ('Wärmflasche mit Bezug', 'Ein Klassiker, der im Winter jeden Abend zum Einsatz kommt.', 'Wärmflasche mit Bezug'),
                ('Tee-Geschenkset', 'Mehrere Sorten in einer schönen Box – ideal zum Ausprobieren.', 'Tee Set Geschenk'),
            ]),
            ('Für Spieler und Knobler', [
                ('Puzzle', '500 oder 1000 Teile mit schönem Motiv – genau richtig für die Feiertage.', 'Puzzle 1000 Teile'),
                ('Zauberwürfel', 'Der Knobel-Klassiker, an dem man sich wunderbar die Zähne ausbeißen kann.', 'Zauberwürfel'),
                ('Partyspiel', 'Ein schnelles Karten- oder Quizspiel für den nächsten Spieleabend.', 'Partyspiel Karten'),
            ]),
            ('Für Genießer', [
                ('Gewürz-Set', 'Mehrere Gewürze in einer Box – für Hobbyköchinnen und -köche.', 'Gewürz Set Geschenk'),
                ('Trüffelsalz', 'Eine Prise macht Pasta, Ei oder Pommes zu etwas Besonderem.', 'Trüffelsalz'),
                ('Backmischung im Glas', 'Kekse oder Brownies – nur noch Butter und Ei dazu.', 'Backmischung im Glas'),
            ]),
            ('Praktisch', [
                ('Handyhalterung', 'Für Schreibtisch oder Küche – braucht fast jeder.', 'Handyhalterung Schreibtisch'),
                ('Kräuter-Anzuchtset', 'Basilikum, Petersilie und Co. selbst ziehen – Freude bis in den Frühling.', 'Anzuchtset Kräuter'),
            ]),
        ],
        tips=[
            'Preise schwanken in der Vorweihnachtszeit – achte beim Kauf auf das vereinbarte Budget.',
            'Ein Geschenk, das man benutzt, bleibt länger in Erinnerung als reine Deko.',
            'Unsicher? Etwas für gemütliche Winterabende passt fast immer.',
        ],
    ),
    20: dict(
        title='Wichtelgeschenke unter 20 Euro: 12 Ideen für Familie',
        desc='Wichtelgeschenke unter 20 Euro: 12 Ideen von Kuscheldecke bis Escape-Spiel – für Familie, Freunde und alle, die etwas Besonderes suchen.',
        intro='20 Euro sind ein beliebtes Budget im Freundeskreis und in der Familie. Damit findest du schon ein richtig schönes Geschenk – ob gemütlich, zum Spielen oder zum Genießen.',
        groups=[
            ('Gemütlich', [
                ('Kuscheldecke', 'Weich, warm und im Winter dauernd im Einsatz – der Wichtel-Klassiker.', 'Kuscheldecke'),
                ('Duftkerzen-Set', 'Mehrere Düfte für verschiedene Stimmungen.', 'Duftkerzen Set Geschenk'),
                ('Schlafmaske aus Seide', 'Für alle, die am Wochenende gern ausschlafen.', 'Schlafmaske Seide'),
            ]),
            ('Spiele und Rätsel', [
                ('Escape-Spiel für zu Hause', 'Ein Rätselabend wie im Escape Room – für 1 bis 4 Personen.', 'Escape Room Spiel'),
                ('Quizspiel', 'Wissen, Schätzen, Lachen – passt für Familie und Freunde.', 'Quizspiel Erwachsene'),
                ('Reisespiel', 'Die kleine Version eines Klassikers für unterwegs.', 'Reisespiel'),
            ]),
            ('Genuss', [
                ('Cocktail-Set', 'Shaker, Messbecher und Rezepte – für Hobby-Barkeeper.', 'Cocktail Set'),
                ('Kochbuch', 'Zu einem Lieblingsthema, etwa Pasta, Backen oder vegetarisch.', 'Kochbuch Geschenk'),
                ('Feinkost-Box', 'Kleine Leckereien zum Probieren in einer schönen Box.', 'Feinkost Geschenkbox'),
            ]),
            ('Praktische Technik', [
                ('Kopfhörer mit Kabel', 'Als Ersatz oder für unterwegs kann man sie immer gebrauchen.', 'In Ear Kopfhörer Kabel'),
                ('Kleine Powerbank', 'Lädt das Handy, wenn der Akku unterwegs schlappmacht.', 'Powerbank klein'),
                ('Leselampe zum Anklemmen', 'Für Leseratten – einfach ans Buch klemmen.', 'Leselampe Buch Klemme'),
            ]),
        ],
        tips=[
            'In der Familie darf es persönlicher sein: Denk an Hobbys und Lieblingsthemen.',
            'Spiele sind ideal, wenn ihr euch über die Feiertage seht – dann wird gleich gemeinsam ausprobiert.',
            'Bei Technik auf den passenden Anschluss achten (USB-C oder Lightning).',
        ],
    ),
    30: dict(
        title='Wichtelgeschenke unter 30 Euro: 12 Ideen mit Wow-Effekt',
        desc='Wichtelgeschenke unter 30 Euro: 12 Ideen vom Krimidinner über Bluetooth-Lautsprecher bis Pizzastein – für Familie und gute Freunde.',
        intro='Mit 30 Euro wird aus dem Wichtelgeschenk ein richtiges Geschenk. Ideal für die Familie und gute Freunde, bei denen du weißt, was ihnen gefällt.',
        groups=[
            ('Für Spieleabende', [
                ('Brettspiel', 'Ein Familien- oder Strategiespiel für lange Winterabende.', 'Brettspiel Familie'),
                ('Escape-Room-Box', 'Mehrere Rätsel in einer Box – für einen ganzen Abend Spannung.', 'Escape Room Spiel Box'),
                ('Krimidinner für zu Hause', 'Alle schlüpfen in eine Rolle und lösen beim Essen einen Mordfall.', 'Krimidinner Spiel'),
            ]),
            ('Technik und Gadgets', [
                ('Kleiner Bluetooth-Lautsprecher', 'Musik für Küche, Bad oder unterwegs.', 'Bluetooth Lautsprecher klein'),
                ('Powerbank mit viel Kapazität', 'Reicht für mehrere Handy-Ladungen – ideal für Reisen.', 'Powerbank'),
                ('LED-Tischlampe', 'Dimmbares Licht für Schreibtisch oder Nachttisch.', 'LED Tischlampe dimmbar'),
            ]),
            ('Genuss', [
                ('Gin-Tasting-Set (ab 18)', 'Mehrere kleine Flaschen zum Probieren – nur für Erwachsene.', 'Gin Tasting Set'),
                ('Pizzastein', 'Für knusprige Pizza aus dem eigenen Ofen.', 'Pizzastein'),
                ('Kaffee-Probierset', 'Verschiedene Röstungen für Kaffeefans.', 'Kaffee Probierset'),
            ]),
            ('Gemütlich', [
                ('Decke mit Ärmeln', 'Warm wie eine Decke, praktisch wie ein Pullover.', 'Decke mit Ärmeln'),
                ('Bonsai-Starterset', 'Ein neues Hobby für Geduldige.', 'Bonsai Starterset'),
                ('Wellness-Set', 'Badezusatz, Peeling und Co. für einen Abend Auszeit.', 'Wellness Set Geschenk'),
            ]),
        ],
        tips=[
            'Bei 30 Euro lohnt sich ein Blick auf Hobbys – ein passendes Geschenk wirkt viel persönlicher.',
            'Alkohol nur, wenn du sicher weißt, dass die Person ihn trinkt (und volljährig ist).',
            'Ein Erlebnis zu zweit, etwa ein Spieleabend, ist oft wertvoller als ein weiteres Ding.',
        ],
    ),
}


def shop_card(data=False):
    """Karte „aus unserem Shop“ (Toni 09.11.: eigene Produkte = mehr Marge) – kein Werbe-Sternchen, Link auf /wichtel-tassen/."""
    attrs = (' data-ages="teen adult" data-budget="20" data-cats="lustig" data-office="1" '
             'data-search="wichtel tasse t-shirt shirt teddy spruch lustig shop buero kollegen"') if data else ''
    return f'''<div class="idea idea-shop"{attrs}>
  <p class="shop-badge">☕ Aus unserem Shop</p>
  <img src="/fotos/merch/shop/31-3283492984258d6f.webp" alt="Wichtel-Tasse „Wichtel-Champion“ mit dem WichtelLos-Wichtel" width="400" height="400" loading="lazy" decoding="async">
  <h3>Wichtel-Tasse mit Spruch</h3>
  <p>14 lustige Motive – auch als T-Shirt oder Teddy.</p>
  <a href="/wichtel-tassen/">Alle Motive ansehen</a>
</div>'''


# Ausbau der Budget-Seiten (16.11., Search Console + Konkurrenz-Check: vorne stehen Listen mit 25–30 Ideen, Zahl im Titel,
# keine Jahreszahl, kein FAQ). Zu den handverlesenen 12 kommen alle passenden Ideen aus gifts.py (Preisstufe, ohne „ab 18“,
# ohne Dubletten), nach Kategorie gegliedert, + Inhaltsverzeichnis + FAQ (sichtbar + FAQPage). Erst 10 €, Rest nach Toni-OK.
GIFT_AUSBAU = {5, 10, 15, 20, 30}  # 16.11. Toni: „ja super“ → alle fünf
# Preisstufe der Zusatz-Ideen: „unter 10“ schließt alles darunter ein; ab 15 € nur die obere Hälfte, sonst wiederholen sich die Seiten
GIFT_BAND = {5: (0, 5), 10: (0, 10), 15: (6, 15), 20: (11, 20), 30: (16, 30)}
GIFT_JAHR = 2026
GIFT_AUSBAU_TEXT = {
    5: dict(
        title='Wichtelgeschenke unter 5 Euro: {n} Ideen, die nicht billig wirken',
        desc='{n} Wichtelgeschenke unter 5 Euro, über die sich trotzdem jeder freut: Naschereien, Gemütliches, kleine Spaßmacher – für Büro, Schule und Verein. Auch last minute.',
        faq=[
            ('Was kann man zum Wichteln für 5 Euro verschenken?', 'Kakao am Stiel, Glückskekse, Duft-Teelichter, Handcreme oder ein witziger Notizblock – kleine Dinge, die trotzdem Freude machen. Oben findest du alle Ideen nach Themen sortiert.'),
            ('Ist ein Budget von 5 Euro nicht zu wenig?', 'Nein. Gerade in Schulklassen, Vereinen oder großen Teams ist 5 Euro beliebt, weil es für alle machbar ist. Bei kleinem Budget zählt die Idee mehr als der Preis.'),
            ('Wie wirkt ein 5-Euro-Geschenk wertvoller?', 'Kombiniere zwei Kleinigkeiten zu einem kleinen Set und verpacke sie liebevoll – mit Packpapier, Schleife und einem Tannenzweig wirkt auch ein kleines Geschenk besonders.'),
            ('Kann man für 5 Euro auch etwas selber machen?', 'Ja, selbst Gemachtes kommt oft am besten an: Plätzchen oder gebrannte Mandeln im Glas, Badesalz oder eine bemalte Tasse. Anleitungen findest du bei den selbst gemachten Wichtelgeschenken.'),
            ('Wie lost man aus, wer wen beschenkt?', 'Am einfachsten online: Namen eintragen, auslosen und jedem seinen geheimen Link per WhatsApp oder E-Mail schicken. Bei WichtelLos geht das kostenlos und ohne Anmeldung.'),
        ],
    ),
    15: dict(
        title='{n} Wichtelgeschenke unter 15 Euro ({j}): Ideen mit Spielraum',
        desc='{n} Wichtelgeschenke unter 15 Euro: Gemütliches, Spiele, Genuss und Praktisches – Geschenke, die auch nach Weihnachten noch Freude machen.',
        faq=[
            ('Was kann man zum Wichteln für 15 Euro verschenken?', 'Für 15 Euro passen ein Thermobecher, eine Lichterkette, ein Puzzle, ein Tee-Set oder ein kleines Partyspiel. Oben findest du alle Ideen nach Themen sortiert.'),
            ('Ist 15 Euro ein gutes Wichtel-Budget?', 'Ja, 15 Euro sind ein guter Mittelweg: genug für ein Geschenk, das man wirklich benutzt, und trotzdem für alle bezahlbar – im Freundeskreis genauso wie im Team.'),
            ('Was schenkt man Kollegen für 15 Euro?', 'Etwas, das man im Alltag nutzt: einen Thermobecher für den Arbeitsweg, eine Handyhalterung für den Schreibtisch oder ein Tee-Set für die Pause. Persönliches wie Parfüm lieber weglassen.'),
            ('Wie lost man aus, wer wen beschenkt?', 'Am einfachsten online: Namen eintragen, auslosen und jedem seinen geheimen Link per WhatsApp oder E-Mail schicken. Bei WichtelLos geht das kostenlos und ohne Anmeldung.'),
        ],
    ),
    20: dict(
        title='{n} Wichtelgeschenke unter 20 Euro ({j}): für Familie & Freunde',
        desc='{n} Wichtelgeschenke unter 20 Euro: von Kuscheldecke bis Escape-Spiel – für Familie, Freunde und alle, die etwas Besonderes suchen.',
        faq=[
            ('Was kann man zum Wichteln für 20 Euro verschenken?', 'Für 20 Euro passen eine Kuscheldecke, ein Escape-Spiel für zu Hause, ein Quizspiel, eine Feinkost-Box oder eine kleine Powerbank. Oben findest du alle Ideen nach Themen sortiert.'),
            ('Für wen passt ein Budget von 20 Euro?', 'Vor allem für Familie und Freundeskreis. Wer sich gut kennt, kann bei 20 Euro schon gezielt auf Hobbys und Lieblingsthemen eingehen.'),
            ('Welche Wichtelgeschenke für 20 Euro machen am meisten Spaß?', 'Spiele, wenn ihr euch über die Feiertage seht – dann wird das Geschenk gleich gemeinsam ausprobiert. Gemütliches wie eine Kuscheldecke ist der sichere Klassiker.'),
            ('Wie lost man aus, wer wen beschenkt?', 'Am einfachsten online: Namen eintragen, auslosen und jedem seinen geheimen Link per WhatsApp oder E-Mail schicken. Bei WichtelLos geht das kostenlos und ohne Anmeldung.'),
        ],
    ),
    30: dict(
        title='{n} Wichtelgeschenke unter 30 Euro ({j}): Ideen mit Wow-Effekt',
        desc='{n} Wichtelgeschenke unter 30 Euro mit Wow-Effekt: vom Krimidinner über den Bluetooth-Lautsprecher bis zum Pizzastein. Für Familie und Freunde – jetzt noch rechtzeitig bestellen.',
        faq=[
            ('Was kann man zum Wichteln für 30 Euro verschenken?', 'Für 30 Euro passen ein Brettspiel, ein Krimidinner für zu Hause, ein kleiner Bluetooth-Lautsprecher, ein Pizzastein oder ein Wellness-Set. Oben findest du alle Ideen nach Themen sortiert.'),
            ('Für wen passt ein Wichtel-Budget von 30 Euro?', 'Für die Familie und gute Freunde, bei denen du weißt, was ihnen gefällt. Bei 30 Euro lohnt sich ein Blick auf Hobbys – das macht das Geschenk persönlich.'),
            # 20.11.: Google „wichtelgeschenk 30 euro frauen“ (Platz 17), „30 euro unisex“ (12)
            ('Was schenkt man einer Frau zum Wichteln für 30 Euro?', 'Zum Beispiel ein Wellness-Set, ein Duftkerzen-Set, eine Schlafmaske aus Seide, eine Decke mit Ärmeln oder ein Makramee-Set zum Selbermachen. Noch mehr Ideen stehen bei den Geschenken für Frauen.'),
            ('Was schenkt man einem Mann zum Wichteln für 30 Euro?', 'Zum Beispiel einen Pizzastein, einen kleinen Bluetooth-Lautsprecher, ein Kaffee-Probierset oder eine LED-Tischlampe. Noch mehr Ideen stehen bei den Geschenken für Männer.'),
            ('Welches Wichtelgeschenk für 30 Euro passt für alle (unisex)?', 'Wenn du nicht weißt, wen du ziehst: ein Brettspiel, ein Krimidinner oder eine Escape-Room-Box für zu Hause, ein Kaffee-Probierset oder eine Kuscheldecke. Das passt für Frauen und Männer gleichermaßen.'),
            ('Darf man beim Wichteln für 30 Euro Alkohol verschenken?', 'Nur, wenn du sicher weißt, dass die Person Alkohol trinkt und volljährig ist. Für alle anderen ist ein Kaffee-Probierset oder Feinkost die bessere Wahl.'),
            ('Wie lost man aus, wer wen beschenkt?', 'Am einfachsten online: Namen eintragen, auslosen und jedem seinen geheimen Link per WhatsApp oder E-Mail schicken. Bei WichtelLos geht das kostenlos und ohne Anmeldung.'),
        ],
    ),
    10: dict(
        # 22.11.: Google findet die Seite v. a. für „wichtelgeschenke für (arbeits)kollegen bis 10 euro“ (Pos. 16–24), „10 euro unisex“, „ausgefallene … 10 euro“
        title='{n} Wichtelgeschenke bis 10 Euro ({j}): für Kollegen & unisex',
        desc='{n} Wichtelgeschenke bis 10 Euro für Arbeitskollegen, Familie und Freunde: unisex, ausgefallen oder zum Naschen – sortiert nach Thema, mit Tipps fürs Büro-Wichteln.',
        faq=[
            ('Was kann man zum Wichteln für 10 Euro verschenken?', 'Für 10 Euro passen besondere Schokolade oder Tee, Kuschelsocken, eine Duftkerze, ein Notizbuch oder ein kleines Spiel. Oben findest du alle Ideen nach Themen sortiert – vom Naschen bis zum Basteln.'),
            ('Was schenkt man Kollegen zum Wichteln für 10 Euro?', 'Etwas Neutrales, das fast jedem gefällt: Leckereien, Tee, eine Tasse mit Spruch, eine Mini-Pflanze oder etwas für den Schreibtisch. Besser nicht: Parfüm, Kleidung in bestimmten Größen oder sehr persönliche Dinge.'),
            ('Welches Wichtelgeschenk bis 10 Euro passt für alle (unisex)?', 'Wenn du nicht weißt, wen du ziehst: besondere Schokolade oder Tee, Kuschelsocken, eine Tasse mit Spruch, eine Mini-Pflanze, Handwärmer oder ein kleines Kartenspiel. Das passt für Frauen und Männer gleichermaßen.'),
            ('Was sind ausgefallene Wichtelgeschenke bis 10 Euro?', 'Zum Beispiel ein Knobelspiel aus Holz, ein Kresse-Anzuchtset, eine Gewürzmischung mit lustigem Namen oder ein Partyspiel für die nächste Feier. Noch mehr Ideen zum Lachen stehen bei den lustigen Wichtelgeschenken.'),
            ('Sind 10 Euro ein gutes Budget fürs Wichteln?', 'Ja, im Büro sind 10 Euro das häufigste Budget. Es ist für alle machbar und reicht für ein Geschenk, das wirklich Freude macht. Wichtig ist nur, dass sich alle vorher auf denselben Betrag einigen.'),
            ('Wie verpacke ich ein Wichtelgeschenk für 10 Euro schön?', 'Packpapier, eine Schleife und ein Tannenzweig genügen. Auf das Päckchen kommt nur der Name der beschenkten Person – so bleibt geheim, wer der Wichtel war.'),
            ('Wie lost man aus, wer wen beschenkt?', 'Am einfachsten online: Namen eintragen, auslosen und jedem seinen geheimen Link per WhatsApp oder E-Mail schicken. Bei WichtelLos geht das kostenlos und ohne Anmeldung.'),
        ],
    ),
}
GIFT_KAT_REIHE = ['naschen', 'gemuetlich', 'spiele', 'lustig', 'kreativ', 'technik']


def gift_extra_ideas(budget, schon):
    """Ideen aus gifts.py in der Preisstufe der Seite, ohne Alkohol und ohne Dubletten zu den handverlesenen."""
    lo, hi = GIFT_BAND[budget]
    gesehen = {norm(n) for n in schon}
    out = []
    for i in IDEAS:
        if not (lo <= i['budget'] <= hi) or '(ab 18)' in i['name'] or norm(i['name']) in gesehen:
            continue
        gesehen.add(norm(i['name']))
        out.append(i)
    return out


def gift_page(budget):
    g = GIFTS[budget]
    path = f'/wichtelgeschenke-unter-{budget}-euro/'
    if budget in GIFT_AUSBAU:
        return gift_page_ausbau(budget)
    chips = '\n'.join(
        f'<a href="/wichtelgeschenke-unter-{b}-euro/"{" aria-current=\"page\"" if b == budget else ""}>unter {b} €</a>'
        for b in GIFT_BUDGETS)
    sections = []
    for name, ideas in g['groups']:
        cards = '\n'.join(f'''<div class="idea">
  <h3>{esc(title)}</h3>
  <p>{esc(text)}</p>
  {amazon_link(query)}
</div>''' for title, text, query in ideas)
        if budget >= 20 and not sections:  # eigener Shop (Toni 09.11.) – Tasse passt ab 20 €
            teile = cards.split('\n<div class="idea">')
            cards = '\n<div class="idea">'.join(teile[:2]) + '\n' + shop_card() + ''.join('\n<div class="idea">' + t for t in teile[2:])
        sections.append(f'<h2>{esc(name)}</h2>\n<div class="idea-grid">\n{cards}\n</div>')
    tips = '\n'.join(f'<li>{esc(t)}</li>' for t in g['tips'])
    body = f'''<article>
<h1>Wichtelgeschenke unter {budget} Euro</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel mit roter Zipfelmütze hält ein Geschenk mit roter Schleife vor dem Weihnachtsbaum')}
<p class="lead">{esc(g['intro'])}</p>
<div class="chips">
{chips}
</div>
{BF_BANNER}
<p class="hint">Lieber nach Alter und Interessen filtern? <a href="/geschenke-generator/?budget={budget}">Zum Geschenkfinder →</a> · Lieber 24 kleine Freuden? <a href="/adventskalender-ideen/">Adventskalender-Ideen →</a></p>
{CTA}
{chr(10).join(sections)}
<h2>Tipps für Wichtelgeschenke unter {budget} Euro</h2>
<ul>
{tips}
</ul>
{'<p>Wichtelt ihr im Team? Budget, Regeln und Ablauf findest du unter <a href="/wichteln-im-buero/">Wichteln im Büro</a>.</p>' if budget <= 15 else ''}
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
{CTA}
</article>'''
    page(path, g['title'], g['desc'], body, crumb=f'Wichtelgeschenke unter {budget} Euro')


# 09.12. (Marketing): Google „wichtelgeschenke für kollegen bis 5 euro“ 101 Impr. Platz 12, „wichtelgeschenk 5 euro“ Platz 15
KOLLEGEN_5 = """<h2 id="kollegen">Wichtelgeschenke für Kollegen bis 5 Euro</h2>
<p>Im Büro ist das Budget oft klein, und das Geschenk soll trotzdem für jeden passen. Gut kommen Dinge an, die man auf den Schreibtisch stellt oder in der Pause genießt: Nervennahrung wie Schokolade oder Glückskekse, ein Tee oder Kaffee mit besonderem Geschmack, Kuschelsocken, ein Anti-Stress-Ball oder ein kleines Kartenspiel. Neutral bleiben ist dabei sicherer als ein Witz, den nicht alle verstehen. Mehr Ideen für das Team stehen bei den <a href="/wichtelgeschenke-fuer-kollegen/">Wichtelgeschenken für Kollegen</a>.</p>"""


def gift_page_ausbau(budget):
    """Budget-Seite mit allen passenden Ideen (siehe GIFT_AUSBAU)."""
    g, t = GIFTS[budget], GIFT_AUSBAU_TEXT[budget]
    path = f'/wichtelgeschenke-unter-{budget}-euro/'
    hand = [i for _, ideas in g['groups'] for i in ideas]
    extra = gift_extra_ideas(budget, [n for n, _, _ in hand])
    n = len(hand) + len(extra)
    chips = '\n'.join(
        f'<a href="/wichtelgeschenke-unter-{b}-euro/"{" aria-current=\"page\"" if b == budget else ""}>unter {b} €</a>'
        for b in GIFT_BUDGETS)
    abschnitte = []  # (id, Überschrift, Karten-HTML)
    for k, (name, ideas) in enumerate(g['groups']):
        cards = '\n'.join(f'''<div class="idea">
  <h3>{esc(ti)}</h3>
  <p>{esc(tx)}</p>
  {amazon_link(q, max_eur=budget)}
</div>''' for ti, tx, q in ideas)
        if budget >= 20 and k == 0:  # eigener Shop (Toni 09.11.) – Tasse passt ab 20 €
            teile = cards.split('\n<div class="idea">')
            cards = '\n<div class="idea">'.join(teile[:2]) + '\n' + shop_card() + ''.join('\n<div class="idea">' + x for x in teile[2:])
        abschnitte.append((f'tipp-{k + 1}', name, cards, name.replace(f' bis {budget} Euro', '')))
    nur_kind = lambda i: set(i['ages']) <= {'k1', 'k2'}  # reine Kinder-Ideen bekommen einen eigenen Abschnitt
    rest = []  # Kategorien (und Kinder-Ideen) mit weniger als 3 Ideen landen gesammelt unter „Weitere Ideen“
    kinder = [i for i in extra if nur_kind(i)]
    if len(kinder) < 3:
        rest, kinder = list(kinder), []
    for cat in GIFT_KAT_REIHE:
        ideen = [i for i in extra if i['cats'][0] == cat and not nur_kind(i)]
        if len(ideen) >= 3:
            abschnitte.append((f'mehr-{cat}', f'Mehr Ideen bis {budget} €: {CAT_LABELS[cat]}', '\n'.join(idea_card(i, max_eur=budget) for i in ideen), CAT_LABELS[cat]))
        else:
            rest += ideen
    if rest:
        abschnitte.append(('mehr-weitere', f'Weitere Ideen bis {budget} €', '\n'.join(idea_card(i, max_eur=budget) for i in rest), 'Weitere Ideen'))
    if kinder:
        abschnitte.append(('fuer-kinder', f'Wichtelgeschenke für Kinder bis {budget} €',
                           '\n'.join(idea_card(i, max_eur=budget) for i in kinder), 'Für Kinder'))
    # (id, Überschrift, Karten, kurzer Name fürs Inhaltsverzeichnis) – doppelte Kurznamen bekommen „Mehr: “
    gesehen = set()
    for n_, (a, h, c, kurz) in enumerate(abschnitte):
        if kurz in gesehen:
            abschnitte[n_] = (a, h, c, f'Mehr: {kurz}')
        gesehen.add(kurz)
    inhalt = '\n'.join(f'  <li><a href="#{a}">{esc(kurz)}</a></li>' for a, _, _, kurz in abschnitte)
    sections = '\n'.join(f'<h2 id="{a}">{esc(h)}</h2>\n<div class="idea-grid">\n{c}\n</div>' for a, h, c, _ in abschnitte)
    tips = '\n'.join(f'<li>{esc(x)}</li>' for x in g['tips'])
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in t['faq'])
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]}
    body = f'''<article>
<h1>{n} Wichtelgeschenke unter {budget} Euro</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel mit roter Zipfelmütze hält ein Geschenk mit roter Schleife vor dem Weihnachtsbaum')}
<p class="lead">{esc(g['intro'])} Insgesamt {n} Ideen – zuerst unsere Lieblinge, darunter alles weitere nach Themen sortiert.</p>
<p class="hint">Stand: November {GIFT_JAHR}</p>
<div class="chips">
{chips}
</div>
{BF_BANNER}
<nav class="toc" aria-label="Inhalt"><p><b>Inhalt</b></p><ul>
{inhalt}
  <li><a href="#tipps">Tipps</a> · <a href="#fragen">Häufige Fragen</a></li>
</ul></nav>
<p class="hint">Lieber nach Alter und Interessen filtern? <a href="/geschenke-generator/?budget={budget}">Zum Geschenkfinder →</a> · Lieber 24 kleine Freuden? <a href="/adventskalender-ideen/">Adventskalender-Ideen →</a></p>
{CTA}
{sections}
<h2 id="tipps">Tipps für Wichtelgeschenke unter {budget} Euro</h2>
<ul>
{tips}
</ul>
{KOLLEGEN_5 if budget == 5 else ''}
{'<p>Wichtelt ihr im Team? Budget, Regeln und Ablauf findest du unter <a href="/wichteln-im-buero/">Wichteln im Büro</a>.</p>' if budget <= 15 else ''}
<h2 id="fragen">Häufige Fragen</h2>
{faq}
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
{CTA}
</article>'''
    page(path, t['title'].format(n=n, j=GIFT_JAHR), t['desc'].format(n=n), body,
         crumb=f'Wichtelgeschenke unter {budget} Euro', extra=ld(faq_ld))


# ---------- Buchstaben-Wichteln A–Z (16.11., Search Console: „wichtelgeschenk mit h für 5 euro“, „mit m“, „mit f für 15 euro“
# – 71 Impr., 4 Klicks bei Platz 9 ohne eigene Seite) ----------
# je Buchstabe (Name, bis €) – Name ist zugleich die Amazon-Suche; nichts mit Alkohol, keine Markennamen
BUCHSTABEN = {
    'A': [('Anti-Stress-Ball', 5), ('Apfelchips', 5), ('Aquarellkasten', 10), ('Armband aus Perlen', 10), ('Adventskalender', 15)],
    'B': [('Badekugel', 5), ('Bilderbuch', 10), ('Bienenwachstücher', 15), ('Backmischung im Glas', 15), ('Brettspiel', 30)],
    'C': [('Chili-Schokolade', 5), ('Cappuccino-Pulver mit Geschmack', 5), ('Comic', 10), ('Chips in besonderen Sorten', 5), ('Cocktail-Set alkoholfrei', 20)],
    'D': [('Duftkerze', 10), ('Duschgel-Set', 10), ('Diamond Painting', 10), ('Dominospiel', 10), ('Decke mit Ärmeln', 30)],
    'E': [('Edelsteine zum Sammeln', 10), ('Eiskratzer mit Handschuh', 10), ('Espressotassen', 15), ('Experimentierkasten', 15), ('Escape-Spiel für zu Hause', 20)],
    'F': [('Flaschenöffner mit Spruch', 5), ('Fleecesocken', 5), ('Fingerpuppen', 10), ('Fotoalbum', 15), ('Feinkost-Box', 20)],
    'G': [('Glückskekse', 5), ('Glühweingewürz', 5), ('Gummibärchen-Großpackung', 5), ('Gewürzmischung', 10), ('Gesellschaftsspiel', 20)],
    'H': [('Handcreme', 5), ('Haargummis aus Samt', 5), ('Honig aus der Region', 10), ('Handwärmer', 10), ('Häkelset für Anfänger', 15)],
    'I': [('Ingwertee', 5), ('Igel-Kuscheltier', 10), ('Ideenbuch zum Ausfüllen', 10), ('Insektenhotel', 15), ('Isolierbecher', 15)],
    'J': [('Jo-Jo', 5), ('Jasmintee', 5), ('Jonglierbälle', 10), ('Jutebeutel mit Spruch', 10), ('Jahreskalender', 15)],
    'K': [('Kakao am Stiel', 5), ('Kuschelsocken', 10), ('Kartenspiel', 10), ('Knobelspiel', 10), ('Kräuter-Anzuchtset', 15)],
    'L': [('Lakritz-Mischung', 5), ('Lebkuchen', 5), ('Lippenpflege', 5), ('Lustige Socken', 10), ('Lichterkette mit Batterie', 15)],
    'M': [('Marmelade', 5), ('Magnete mit Spruch', 5), ('Mini-Pflanze', 10), ('Malbuch für Erwachsene', 10), ('Mütze', 15)],
    'N': [('Nagellack', 5), ('Nudeln in lustiger Form', 5), ('Notizbuch', 10), ('Nussmischung', 10), ('Nackenkissen', 20)],
    'O': [('Origami-Papier', 5), ('Orangen-Schokolade', 5), ('Ohrenwärmer', 10), ('Ofenhandschuh', 10), ('Olivenöl', 15)],
    'P': [('Pfefferminztee', 5), ('Pflanzensamen', 5), ('Popcorn-Set', 10), ('Puzzle', 15), ('Partyspiel', 15)],
    'Q': [('Quietsche-Gummihuhn', 5), ('Quittengelee', 5), ('Quartett-Kartenspiel', 5), ('Quizbuch', 10), ('Quizspiel', 20)],
    'R': [('Retro-Süßigkeiten', 5), ('Radiergummis in lustigen Formen', 5), ('Raclette-Gewürz', 5), ('Rätselbuch', 10), ('Raumduft', 10)],
    'S': [('Socken', 5), ('Seifenblasen', 5), ('Schokolade', 5), ('Sukkulente', 10), ('Schlafmaske', 15)],
    'T': [('Teelichter mit Duft', 5), ('Tasse mit Spruch', 10), ('Trinkschokolade', 10), ('Thermobecher', 15), ('Tee-Geschenkset', 15)],
    'U': [('Untersetzer aus Holz', 10), ('USB-Stick', 10), ('USB-Lichterkette', 10), ('Uhr für den Schreibtisch', 15), ('Umhängetasche', 20)],
    'V': [('Vintage-Postkarten', 5), ('Vanille-Duftkerze', 10), ('Vase klein', 10), ('Vorratsdose', 10), ('Vogelfutterhaus', 15)],
    'W': [('Washi-Tape', 5), ('Wollsocken', 10), ('Wintertee', 10), ('Würfelspiel', 10), ('Wärmflasche mit Bezug', 15)],
    'X': [('X-Mas-Socken', 10), ('XXL-Socken', 10), ('XXL-Schokolade', 10), ('XXL-Tasse', 15), ('Xylophon für Kinder', 15)],
    'Y': [('Yoga-Tee', 5), ('Yo-Yo', 5), ('Yoga-Block', 10), ('Yogamatte', 20), ('Yeti-Mütze', 15)],
    'Z': [('Zuckerstangen', 5), ('Zimtsterne', 10), ('Zauberwürfel', 10), ('Zettelbox', 10), ('Zirbenkissen', 20)],
}
BUCHSTABEN_FAQ = [
    ('Was ist Buchstaben-Wichteln?', 'Eine Wichtel-Variante mit Zusatzregel: Das Geschenk muss mit einem bestimmten Buchstaben anfangen – meist mit dem Anfangsbuchstaben des Vornamens der beschenkten Person, oder jeder bekommt einen Buchstaben ausgelost. Wer Anna zieht, sucht also etwas mit A.'),
    ('Was schenkt man mit H für 5 Euro?', 'Zum Beispiel Handcreme, Haargummis aus Samt oder ein kleines Glas Honig. Etwas mehr Budget? Dann Handwärmer oder ein Häkelset für Anfänger.'),
    ('Was schenkt man mit M für 5 Euro?', 'Marmelade, Magnete mit Spruch oder ein kleines Malheft. Mit 10 Euro passen auch eine Mini-Pflanze oder ein Malbuch für Erwachsene.'),
    ('Was schenkt man mit H für 15 Euro?', 'Ein Häkelset für Anfänger, dazu passt ein Glas Honig aus der Region. Auch Handwärmer mit Handcreme ergeben zusammen ein schönes H-Päckchen.'),
    ('Was schenkt man mit S für 5 Euro?', 'Socken, Seifenblasen oder Schokolade – S ist einer der einfachsten Buchstaben. Mit 10 bis 15 Euro passen auch eine Sukkulente oder eine Schlafmaske.'),
    ('Welche Buchstaben sind schwierig?', 'Q, X und Y. Hier helfen Quizspiel oder Quittengelee, X-Mas- und XXL-Ideen sowie Yoga-Tee oder Yo-Yo. Viele Gruppen lassen schwierige Buchstaben auch einfach weg.'),
    ('Darf man beim Buchstaben-Wichteln ein Wortspiel nutzen?', 'Ja, das macht oft den meisten Spaß: „Kuschelsocken“ statt „Socken“ für K oder „XXL-Tasse“ für X. Hauptsache, die Gruppe hat vorher abgesprochen, dass das zählt.'),
    ('Wie lost man aus, wer wen beschenkt?', 'Am einfachsten online: Namen eintragen, auslosen und jedem seinen geheimen Link per WhatsApp oder E-Mail schicken. Bei WichtelLos geht das kostenlos und ohne Anmeldung.'),
]


def buchstaben_page():
    path = '/wichtelgeschenke-mit-buchstaben/'
    n = sum(len(v) for v in BUCHSTABEN.values())
    nav = ' '.join(f'<a href="#buchstabe-{L.lower()}">{L}</a>' for L in BUCHSTABEN)
    teile = []
    for L, ideen in BUCHSTABEN.items():
        karten = '\n'.join(f'''<div class="idea">
  <h3>{esc(name)}</h3>
  <p class="tags">bis {b} €</p>
  {amazon_link(name, max_eur=b)}
</div>''' for name, b in ideen)
        teile.append(f'<h2 id="buchstabe-{L.lower()}">Wichtelgeschenke mit {L}</h2>\n<div class="idea-grid">\n{karten}\n</div>')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in BUCHSTABEN_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in BUCHSTABEN_FAQ]}
    # 20.11.: Google sucht „wichtelgeschenk mit h für 5 euro“ (41×), „mit m 5 euro“, „mit h für 15 euro“ → Übersicht je Budget
    budget_teile = []
    for eur in (5, 10, 15):
        zeilen = '\n'.join(f'  <li><a href="#buchstabe-{L.lower()}"><b>{L}</b></a>: {esc(", ".join(nm for nm, b in ideen if b == eur))}</li>'
                           for L, ideen in BUCHSTABEN.items() if any(b == eur for _, b in ideen))
        budget_teile.append(f'<h3 id="budget-{eur}">Buchstaben-Wichteln für {eur} Euro</h3>\n<ul class="buchstaben-budget">\n{zeilen}\n</ul>')
    budget_html = '\n'.join(budget_teile)
    buchst = ''.join(BUCHSTABEN)
    body = f'''<article>
<h1>Wichtelgeschenke mit Buchstaben: {n} Ideen von A bis Z</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel mit roter Zipfelmütze hält ein Geschenk mit roter Schleife vor dem Weihnachtsbaum')}
<p class="lead">Beim Buchstaben-Wichteln muss das Geschenk mit einem bestimmten Buchstaben anfangen – meist mit dem Anfangsbuchstaben der beschenkten Person. Hier findest du zu jedem Buchstaben von A bis Z fünf Ideen, mit Budget von 5 bis 30 Euro – auch für Q, X und Y.</p>
<p class="hint">Stand: November {GIFT_JAHR}</p>
<div class="chips buchstaben-nav">
{nav}
</div>
<div class="buchstabe-los no-print">
  <button type="button" class="btn-secondary" id="buchstabe-ziehen">🎲 Zufälligen Buchstaben ziehen</button>
  <span id="buchstabe-ergebnis" aria-live="polite"></span>
</div>
{BF_BANNER}
<h2>So funktioniert Buchstaben-Wichteln</h2>
<ol>
  <li><b>Auslosen, wer wen beschenkt</b> – online geht das in einer Minute, jeder bekommt seinen geheimen Link.</li>
  <li><b>Buchstaben festlegen:</b> entweder der Anfangsbuchstabe des Vornamens der beschenkten Person – oder jeder zieht einen Buchstaben (Knopf oben).</li>
  <li><b>Budget absprechen</b>, zum Beispiel 5 oder 10 Euro.</li>
  <li><b>Geschenk suchen,</b> das mit dem Buchstaben anfängt – Wortspiele sind ausdrücklich erlaubt.</li>
  <li><b>Bei der Bescherung</b> darf jeder raten, warum das Geschenk zum Buchstaben passt.</li>
</ol>
{CTA}
<h2 id="nach-budget">Nach Budget: von A bis Z für 5, 10 und 15 Euro</h2>
<p>Ihr habt ein festes Budget? Hier stehen alle Ideen nach Preis sortiert – Buchstabe antippen, dann kommst du zu den Karten mit Link.</p>
<p class="chips"><a class="chip" href="#budget-5">5 Euro</a> <a class="chip" href="#budget-10">10 Euro</a> <a class="chip" href="#budget-15">15 Euro</a></p>
{budget_html}
{chr(10).join(teile)}
<p>Mehr Ideen nach Budget: <a href="/wichtelgeschenke-unter-5-euro/">unter 5 Euro</a> · <a href="/wichtelgeschenke-unter-10-euro/">unter 10 Euro</a> · <a href="/wichtelgeschenke-unter-15-euro/">unter 15 Euro</a> · weitere Spielarten unter <a href="/wichteln-varianten/">Wichteln-Varianten</a>.</p>
<h2 id="fragen">Häufige Fragen</h2>
{faq}
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
{CTA}
</article>
<script>
(() => {{
  const b = document.getElementById('buchstabe-ziehen'), out = document.getElementById('buchstabe-ergebnis'), L = '{buchst}';
  b.addEventListener('click', () => {{
    const x = L[Math.floor(Math.random() * L.length)];
    out.innerHTML = 'Dein Buchstabe: <b>' + x + '</b> – <a href="#buchstabe-' + x.toLowerCase() + '">Ideen ansehen</a>';
  }});
}})();
</script>'''
    page(path, f'Wichtelgeschenke mit Buchstaben: {n} Ideen von A bis Z – auch Q, X & Y',
         'Buchstaben-Wichteln: Zu jedem Buchstaben von A bis Z fünf Wichtelgeschenke für 5 bis 30 Euro – auch für Q, X und Y. Mit Regeln und Buchstaben-Los.',
         body, crumb='Wichtelgeschenke mit Buchstaben', extra=ld(faq_ld))


# ---------- Geschenkfinder, Kinder, Selbst gemacht ----------

def norm(text):
    # muss zu norm() in assets/finder.js passen
    text = text.lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        text = text.replace(a, b)
    return text


def tag_line(idea):
    ages = 'Für alle Altersgruppen' if len(idea['ages']) == 4 else ' · '.join(AGE_LABELS[a] for a in idea['ages'])
    office = ' · fürs Büro' if idea['office'] else ''
    return f"{ages} · bis {idea['budget']} €{office}"


def idea_card(idea, data=False, max_eur=None):
    attrs = ''
    if data:
        # Alter bewusst nicht im Suchtext: „tee“ fände sonst alle Teenager-Ideen; Alter filtern die Chips
        search = norm(' '.join([idea['name'], idea['text'], idea['query'], *(CAT_LABELS[c] for c in idea['cats'])]))
        attrs = (f' data-ages="{" ".join(idea["ages"])}" data-budget="{idea["budget"]}" data-cats="{" ".join(idea["cats"])}"'
                 f' data-office="{1 if idea["office"] else 0}" data-search="{esc(search)}"')
    return f'''<div class="idea"{attrs}>
  <h3>{esc(idea['name'])}</h3>
  <p>{esc(idea['text'])}</p>
  <p class="tags">{esc(tag_line(idea))}</p>
  {amazon_link(idea['query'], max_eur=max_eur)}
</div>'''


CAT_ICONS = {'naschen': '🍪', 'gemuetlich': '☕', 'spiele': '🎲', 'kreativ': '✂️', 'technik': '🎧', 'lustig': '😄'}


def chip_ico(field, v):
    return f'<span class="ico" aria-hidden="true">{CAT_ICONS[v]}</span>' if field == 'mag' and v in CAT_ICONS else ''


def chip_group(label, field, options, with_all=True):
    chips = [f'<button type="button" class="chip" data-f="{field}" data-v="" aria-pressed="true">Alle</button>'] if with_all else []
    chips += [f'<button type="button" class="chip" data-f="{field}" data-v="{v}" aria-pressed="false">{chip_ico(field, v)}{esc(t)}</button>'
              for v, t in options]
    return (f'<div class="f-group" role="group" aria-label="{esc(label)}"><span class="f-label">{esc(label)}</span>'
            f'{"".join(chips)}</div>')


def finder_page():
    who = list(AGE_LABELS.items()) + [('office', 'Kollegen')]
    karten = [idea_card(i, data=True) for i in IDEAS]
    karten.insert(2, shop_card(data=True))  # eigener Shop (Toni 09.11.)
    cards = '\n'.join(karten)
    body = f'''<article>
<h1>Geschenkfinder fürs Wichteln</h1>
<p class="lead">{len(IDEAS)} Geschenkideen für Kinder, Teenager, Erwachsene und Kollegen – filtere nach Alter, Budget und dem, was die beschenkte Person mag.</p>
<div class="card finder">
  <label class="f-search">Wonach suchst du?
    <input id="f-q" type="search" placeholder="z. B. Tee, Basteln, Socken" autocomplete="off">
  </label>
  <details class="f-more" id="f-more">
    <summary><span class="f-sum">⚙️ Filter: Für wen · Budget · Mag gern</span><span id="f-active" class="f-active"></span></summary>
  {chip_group('Für wen?', 'fuer', who)}
  {chip_group('Budget', 'budget', [(str(b), f'bis {b} €') for b in BUDGETS])}
  {chip_group('Mag gern', 'mag', list(CAT_LABELS.items()), with_all=False)}
    <p class="f-show"><button type="button" id="f-show" class="btn-primary">Ideen ansehen</button></p>
  </details>
  <p class="f-foot"><span id="f-count" aria-live="polite">{len(IDEAS)} Ideen</span> · <button type="button" id="f-reset" class="link-btn">Filter zurücksetzen</button></p>
</div>
<p id="f-amazon-box" class="f-amazon" hidden>Nicht das Richtige dabei? <a id="f-amazon" href="{esc(amazon_url('Wichtelgeschenk'))}" rel="sponsored nofollow noopener" target="_blank">Bei Amazon suchen*</a></p>
<h2 class="sr-only">Alle Geschenkideen</h2>
<div id="f-results" class="idea-grid" tabindex="-1">
{cards}
</div>
<p class="hint">Bei Geschenken für Kinder bitte die Altersangabe auf der Verpackung beachten, zum Beispiel wegen verschluckbarer Kleinteile.</p>
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
<section class="personen-box">
<h2>Ausführliche Ratgeber nach Person</h2>
{personen_chips()}
</section>
{CTA}
</article>'''
    page('/geschenkfinder/', f'Geschenkfinder fürs Wichteln: {len(IDEAS)} Ideen nach Alter & Budget',
         'Wichtelgeschenke finden: nach Alter (Kind, Teenager, Erwachsene, Kollegen), Budget von 5 bis 30 Euro und Interessen filtern – mit über 100 Ideen.',
         body, extra='\n<script src="/assets/finder.js" defer></script>', crumb='Geschenkfinder', mascot='lupe')


def kids_page():
    def fits(idea, age):
        # Kinder: nur Kinder-Ideen und solche für alle Altersgruppen; Teenager: alles mit Teenager
        return age in idea['ages'] and (age == 'teen' or 'adult' not in idea['ages'] or len(idea['ages']) == 4)

    shown, sections = set(), []
    for age, title in (('k1', 'Für Kinder von 3 bis 7 Jahren'), ('k2', 'Für Kinder von 8 bis 12 Jahren'), ('teen', 'Für Teenager')):
        picks = [i for i in IDEAS if fits(i, age) and i['name'] not in shown][:12]
        shown.update(i['name'] for i in picks)
        cards = '\n'.join(idea_card(i) for i in picks)
        sections.append(f'''<h2>{esc(title)}</h2>
<div class="idea-grid">
{cards}
</div>
<p><a class="more-link" href="/geschenke-generator/?fuer={age}">Alle Ideen für {esc(AGE_LABELS[age])} im Geschenkfinder →</a></p>''')
    body = f'''<article>
<h1>Wichtelgeschenke für Kinder und Teenager</h1>
{ai_photo('wichtel3d-kinder', 'Plüsch-Wichtel sitzt zwischen Holzspielzeug: Schaukelpferd, Bauklötze, Eisenbahn und Teddy')}
<p class="lead">Ob Kindergarten, Schulklasse, Sportverein oder Familie: Hier findest du Wichtelgeschenke, die zum Alter passen – von Seifenblasen für die Kleinen bis zum Escape-Spiel für Teenager.</p>
{CTA}
{chr(10).join(sections)}
<h2>Tipps fürs Wichteln mit Kindern</h2>
<ul>
  <li>Auf die Altersangabe auf der Verpackung achten – Spielzeug mit Kleinteilen ist nichts für die Kleinsten.</li>
  <li>In Schule und Kindergarten sind 3 bis 5 Euro üblich. Am besten legt die Gruppe das Budget vorher gemeinsam fest. Ablauf, Elternbrief und Lose ohne Handy: <a href="/wichteln-schule-kita/">Wichteln in Schule und Kita</a>.</li>
  <li>Zu Hause im Advent: Ideen und 24 Streiche für die <a href="/wichteltuer/">Wichteltür</a>.</li>
  <li>Bei Süßigkeiten an Allergien und Unverträglichkeiten denken.</li>
  <li>Kinder freuen sich oft mehr über etwas zum Spielen oder Basteln als über reine Deko.</li>
</ul>
<p>Zum Ausmalen: <a href="/wichtel-ausmalbilder/">Wichtel-Ausmalbilder zum Ausdrucken</a> – kostenlos als PDF.</p>
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
</article>'''
    page('/wichtelgeschenke-fuer-kinder/', 'Wichtelgeschenke für Kinder: Ideen von 3 bis 12 & für Teens',
         'Wichtelgeschenke für Kinder und Teenager: passende Ideen für Kindergarten, Schule und Verein – sortiert nach Alter, mit Tipps zu Budget und Sicherheit.',
         body, crumb='Wichtelgeschenke für Kinder', mascot='geschenk', playful=True)


def diy_page():
    blocks = []
    for title, intro, material, steps, note, links in DIY:
        mats = '\n'.join(f'<li>{esc(m)}</li>' for m in material)
        stp = '\n'.join(f'<li>{esc(x)}</li>' for x in steps)
        note_html = f'<p class="hint">💡 {esc(note)}</p>' if note else ''
        link_html = ' · '.join(amazon_link(q, f'{t}*') for t, q in links)
        blocks.append(f'''<section class="card diy">
<h2>{esc(title)}</h2>
<p>{esc(intro)}</p>
<h3>Das brauchst du</h3>
<ul>
{mats}
</ul>
<h3>So geht's</h3>
<ol>
{stp}
</ol>
{note_html}
<p class="diy-links">Material: {link_html}</p>
</section>''')
    sets = [i for i in IDEAS if 'kreativ' in i['cats'] and ('teen' in i['ages'] or 'adult' in i['ages'])]
    cards = '\n'.join(idea_card(i) for i in sets)
    body = f'''<article>
<h1>Wichtelgeschenke selber machen</h1>
{ai_photo('wichtel3d-basteln', 'Plüsch-Wichtel bastelt mit buntem Papier, Bändern und Keksgläsern')}
<p class="lead">Selbst gemachte Geschenke sind persönlich, günstig und kommen fast immer gut an. Diese {len(DIY)} Ideen gelingen auch ohne Bastel-Talent – die meisten in unter einer Stunde.</p>
{CTA}
{chr(10).join(blocks)}
<h2>Bastelsets für gemütliche Abende</h2>
<p>Lieber Zeit verschenken als selbst basteln? Diese Sets sorgen für entspannte Winterabende – zum Selbermachen für die beschenkte Person.</p>
<div class="idea-grid">
{cards}
</div>
<p><a class="more-link" href="/geschenke-generator/?mag=kreativ">Alle Bastel- und Kreativ-Ideen im Geschenkfinder →</a></p>
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
</article>'''
    page('/wichtelgeschenke-selber-machen/', f'Wichtelgeschenke selber machen: {len(DIY)} Ideen mit Anleitung',
         'Wichtelgeschenke selber machen: Backmischung im Glas, Badesalz, gebrannte Mandeln und mehr – einfache Anleitungen plus Bastelsets für gemütliche Abende.',
         body, crumb='Wichtelgeschenke selber machen')


# ---------- Spiele ----------

# Fragen zur Würfel-Seite (09.11., aus den Suchbegriffen bei Google/Bing) – sichtbar + FAQPage, wortgleich
WUERFEL_FAQ = [
    ('Wie funktioniert Wichteln mit Würfeln?', 'Jeder bringt ein verpacktes Geschenk mit. In Runde 1 wird reihum gewürfelt: Wer eine 6 hat, nimmt sich ein Geschenk aus der Mitte. In Runde 2 läuft ein Timer, und jede Zahl bedeutet etwas anderes – weitergeben, tauschen oder klauen. Wenn der Timer klingelt, behält jeder, was er gerade hat.'),
    ('Muss man beim Würfelwichteln vorher Partner auslosen?', 'Nein. Beim Wichteln mit Würfeln braucht niemand einen Partner: Jeder kauft ein Geschenk für das vereinbarte Budget, und der Würfel entscheidet, wer es am Ende bekommt. Wer lieber gezielt eine bestimmte Person beschenken will, lost vorher online aus.'),
    ('Wie lange dauert Wichteln mit Würfeln?', 'Meist 20 bis 30 Minuten: Runde 1 dauert je nach Gruppe 5 bis 10 Minuten, für Runde 2 stellt ihr den Timer auf 10 bis 15 Minuten. Mit Kindern reichen 5 Minuten.'),
    ('Ab wie vielen Personen macht Würfelwichteln Spaß?', 'Ab etwa 4 Personen, am schönsten mit 6 bis 20. Bei mehr als 12 Personen spielt ihr mit zwei Würfeln, die auf gegenüberliegenden Seiten starten.'),
    ('Was passiert, wenn jemand am Ende kein Geschenk hat?', 'Das kann vorkommen, weil in Runde 2 geklaut wird. Damit niemand leer ausgeht: Wer beim Klingeln mehrere Geschenke hat, gibt die übrigen an alle ohne Geschenk ab – welches, entscheidet er selbst oder der Würfel.'),
    ('Was tun, wenn kein Würfel da ist?', 'Ihr könnt direkt auf dieser Seite würfeln: Der Würfel zeigt die Zahl und die passende Regel an, und der Timer klingelt, wenn die Zeit um ist. Ein Handy für die ganze Runde reicht.'),
    ('Welches Budget passt zum Würfelwichteln?', 'Meist 5 bis 15 Euro. Wichtig ist, dass alle Geschenke ungefähr gleich viel wert sind – sonst ist der Frust groß, wenn das teure Päckchen geklaut wird.'),
]

DICE_FACES = ['⚀', '⚁', '⚂', '⚃', '⚄', '⚅']
DICE_RULES = [
    'Gib ein Geschenk an deinen <b>linken</b> Nachbarn.',
    'Gib ein Geschenk an deinen <b>rechten</b> Nachbarn.',
    '<b>Alle</b> geben ein Geschenk eine Person nach links weiter.',
    '<b>Tausche</b> ein Geschenk mit einer Person deiner Wahl.',
    '<b>Nimm dir</b> ein Geschenk von einer beliebigen Person.',
    'Glück gehabt – du darfst <b>noch einmal</b> würfeln.',
]


def dice_page():
    rows = '\n'.join(f'  <tr><td class="num"><span class="face" aria-hidden="true">{DICE_FACES[i]}</span>{i + 1}</td><td>{r}</td></tr>'
                     for i, r in enumerate(DICE_RULES))
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in WUERFEL_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in WUERFEL_FAQ]}
    body = f'''<article>
<h1>Wichteln mit Würfeln: Regeln, Ablauf und Varianten</h1>
{ai_photo('wichtel3d-wuerfel', 'Plüsch-Wichtel mit roter Zipfelmütze hält einen großen Holzwürfel')}
<p class="lead">Beim Würfelwichteln entscheidet der Würfel, wer am Ende welches Geschenk mit nach Hause nimmt. Das sorgt für Spannung, Gelächter und so manchen Tausch in letzter Sekunde – perfekt für Weihnachtsfeiern mit Kollegen, Freunden oder der Familie.</p>
<p class="no-print dice-jump"><a class="btn-primary" href="#wuerfeln">🎲 Würfel &amp; Timer öffnen</a> <button type="button" class="btn-secondary" data-print="karte">🖨️ Spielplan ausdrucken</button></p>

<h2>Was ihr braucht</h2>
<ul>
  <li>Ein verpacktes Geschenk pro Person – vorher ein Budget absprechen, z. B. 10 oder 15 Euro.</li>
  <li>Einen Würfel (bei mehr als 12 Personen besser zwei) – oder einfach <a href="#wuerfeln">hier auf der Seite würfeln</a>.</li>
  <li>Einen Timer – der ist hier auch gleich dabei.</li>
  <li>Lieber ganz ohne Vorbereitung? Es gibt auch <a href="#idee-fertiges-wichtel-wuerfelspiel">fertige Wichtel-Würfelspiele</a> mit Karten.</li>
  <li>Einen Tisch oder Stuhlkreis, an dem alle sitzen.</li>
</ul>
<p class="tip no-print">💡 <b>Ihr wollt lieber gezielt beschenken statt würfeln?</b> Dann lost vorher aus, wer wen beschenkt – <a href="/">Namen online auslosen</a>, kostenlos und ohne Anmeldung.</p>

<section class="dice-card" id="spielplan" aria-labelledby="sp-h">
<h2 id="sp-h">Spielplan: Wichteln mit Würfeln</h2>
<h3>Runde 1: Geschenke verteilen</h3>
<p>Alle Geschenke liegen in der Mitte. Reihum wird gewürfelt. Wer eine <b>6</b> würfelt, nimmt sich ein Geschenk aus der Mitte. Es wird so lange weitergewürfelt, bis die Mitte leer ist. Manche haben dann zwei Geschenke, andere gar keins – das ist Absicht.</p>
<h3>Runde 2: Tauschen mit Timer (10–15 Minuten)</h3>
<table class="rules" id="dice-rules">
{rows}
</table>
<p>Hast du gerade kein Geschenk und würfelst eine 1, 2 oder 4, passiert nichts – der Würfel geht weiter.</p>
<h3>Ende</h3>
<p>Wenn der Timer klingelt, ist Schluss: Jeder behält, was er gerade in der Hand hat. Wer mehrere Geschenke hat, gibt die übrigen an alle ohne Geschenk ab. Dann packen alle gleichzeitig aus.</p>
<p class="dice-card-fuss">Würfel &amp; Timer online: wichtellos.de/wichteln-wuerfeln-regeln</p>
</section>
<p class="no-print"><button type="button" class="btn-secondary" data-print="karte">🖨️ Spielplan ausdrucken (1 Seite)</button></p>

<section class="dice-tool no-print" id="wuerfeln" aria-labelledby="dt-h" hidden>
<h2 id="dt-h">🎲 Würfel &amp; Timer – kein Würfel nötig</h2>
<p>Legt das Handy in die Mitte: Antippen würfelt, darunter steht die passende Regel.</p>
<div class="dt-runde" role="group" aria-label="Runde wählen">
  <button type="button" class="dt-r" data-runde="1" aria-pressed="true">Runde 1: Verteilen</button>
  <button type="button" class="dt-r" data-runde="2" aria-pressed="false">Runde 2: Tauschen</button>
</div>
<button type="button" class="dt-wuerfel" id="dt-wuerfel" aria-label="Würfeln"><span class="dt-face" id="dt-face" aria-hidden="true">⚄</span><span class="dt-tipp">Tippen zum Würfeln</span></button>
<p class="dt-regel" id="dt-regel" aria-live="polite">Runde 1: Wer eine 6 würfelt, nimmt sich ein Geschenk aus der Mitte.</p>
<div class="dt-timer">
  <div class="dt-zeit" id="dt-zeit">10:00</div>
  <div class="dt-min" role="group" aria-label="Spielzeit">
    <button type="button" data-min="5" aria-pressed="false">5 Min</button><button type="button" data-min="10" aria-pressed="true">10 Min</button><button type="button" data-min="15" aria-pressed="false">15 Min</button>
  </div>
  <div class="dt-btns">
    <button type="button" class="btn-primary" id="dt-start">▶ Timer starten</button>
    <button type="button" class="btn-secondary" id="dt-reset">↺ Zurück</button>
  </div>
  <p class="dt-ende" id="dt-ende" aria-live="assertive" hidden>⏰ Zeit ist um! Jeder behält, was er hat – auspacken!</p>
</div>
<p class="hint">Der Bildschirm bleibt an, solange der Timer läuft. Am Ende klingelt es – Ton am Handy anlassen.</p>
</section>

<h2>Varianten</h2>
<ul>
  <li><b>Ohne Auspacken:</b> Die Geschenke bleiben bis zum Schluss verpackt. So weiß niemand, ob sich ein Tausch lohnt – das ist die beliebteste Variante.</li>
  <li><b>Mit Auspacken:</b> Wer in Runde 1 ein Geschenk bekommt, packt es sofort aus. In Runde 2 wird dann gezielt um die beliebtesten Geschenke gewürfelt.</li>
  <li><b>Mit zwei Würfeln:</b> Für große Gruppen ab etwa 12 Personen. Die Würfel starten auf gegenüberliegenden Seiten – so kommt jeder öfter dran.</li>
  <li><b>Mit Kindern:</b> Timer auf 5 Minuten, und die 5 („Nimm dir ein Geschenk“) wird zu „Alle geben nach rechts“ – so gibt es keine Tränen.</li>
  <li><b>Mit Aktionskarten:</b> Bei einer 6 zieht man zusätzlich eine Karte: „Tausche mit dem Jüngsten“, „Alle mit Brille geben weiter“, „Sing ein Weihnachtslied, dann darfst du tauschen“.</li>
  <li><b>Online per Video-Call:</b> Jeder hat sein Päckchen vor der Kamera, eine Person würfelt hier auf der Seite für alle. Wer am Ende welches Päckchen bekommt, schickt ihr per Post – mehr dazu unter <a href="/wichteln-per-post/">Wichteln per Post</a>.</li>
  <li><b>Schrottwichteln:</b> Statt gekaufter Geschenke bringt jeder etwas Kurioses von zu Hause mit. Mehr dazu unter <a href="/schrottwichteln/">Schrottwichteln</a>.</li>
  <li><b>Im Büro:</b> Wie ihr das Wichteln im Team organisiert – Budget, Regeln, Homeoffice –, steht unter <a href="/wichteln-im-buero/">Wichteln im Büro</a>.</li>
</ul>

<h2>Tipps für eine gelungene Runde</h2>
<ul>
  <li>Unterschiedliche Verpackungsgrößen machen das Spiel spannender – ein kleines Päckchen kann das beste Geschenk sein.</li>
  <li>Den Spielplan vorher einmal laut vorlesen oder ausgedruckt auf den Tisch legen.</li>
  <li>Alle Geschenke sollten ungefähr gleich viel wert sein – sonst ist der Frust groß, wenn das teure Päckchen geklaut wird.</li>
</ul>

<h2>Häufige Fragen zum Würfelwichteln</h2>
{faq}
{supplies_block([('Fertiges Wichtel-Würfelspiel', 'Mit Karten und Würfel – auspacken und loslegen, ohne Vorbereitung.', 'Wichtel Würfelspiel')] + SUPPLIES)}
<div class="cta-box">
  <p>Lieber klassisch wichteln, ohne Würfel? Die Namen lassen sich online in einer Minute auslosen.</p>
  <a class="btn-primary" href="/">Wichteln auslosen</a>
</div>
</article>'''
    # Titel 09.11. neu (Google: Platz 1,5 für „wichteln würfeln“, aber 0 Klicks) – Nutzen + Ausdrucken nach vorn
    # 16.11.: trotz Titel 09.11. weiter Platz 1,5 und 0 Klicks (Snippet beantwortet die Frage) → Klickgrund, den kein Snippet ersetzt
    # 20.11.: „wichteln mit würfeln anleitung“ Google Platz 3,1, 0 Klicks → „Anleitung“ in den Titel
    page('/wichteln-wuerfeln-regeln/', 'Wichteln mit Würfeln: Anleitung & Regeln + Online-Würfel',
         'Würfelwichteln ohne Würfel? Hier würfeln, Timer starten, Regel 1–6 wird angezeigt – plus Ablauf in 2 Runden, 5 Varianten und Spielplan zum Ausdrucken.', body,
         crumb='Wichteln mit Würfeln', mascot='wuerfel', extra=ld(faq_ld))


SCRAP_IDEAS = [
    ('Kitsch und Deko', ['Porzellanfigur aus der Vitrine', 'Schneekugel mit Ortsnamen', 'Bilderrahmen mit Musterfoto',
                          'Plastikblumen im Topf', 'Duftbäumchen fürs Auto', 'Kerze in Tierform']),
    ('Aus der Werbegeschenk-Kiste', ['Kugelschreiber mit Firmenlogo', 'Schlüsselband von der Messe', 'Tasse vom Autohaus',
                                       'Antistressball in Glühbirnenform', 'Kalender vom letzten Jahr', 'Flaschenöffner mit Werbeaufdruck']),
    ('Retro', ['Musikkassette', 'VHS-Kassette', 'CD mit Schlagern', 'Altes Handy-Ladekabel',
               'Sammelalbum mit fehlenden Bildern', 'Briefpapier-Set']),
    ('Küche', ['Einzelne Fondue-Gabel', 'Eierbecher mit Gesicht', 'Frischhaltedose ohne Deckel',
               'Gehäkelte Topflappen', 'Salzstreuer ohne Pfefferstreuer', 'Eierschneider']),
]


def scrap_page():
    lists = '\n'.join(
        f'<h3>{esc(cat)}</h3>\n<ul class="list-cols">\n' + '\n'.join(f'<li>{esc(i)}</li>' for i in items) + '\n</ul>'
        for cat, items in SCRAP_IDEAS)
    buy = [('Scherzartikel', 'Scherzartikel'), ('Quietschendes Gummihuhn', 'Gummihuhn quietschend'),
           ('Lustige Socken', 'lustige Socken'), ('Furzkissen', 'Furzkissen')]
    buy_cards = '\n'.join(f'''<div class="idea">
  <h3>{esc(t)}</h3>
  {amazon_link(q)}
</div>''' for t, q in buy)
    body = f'''<article>
<h1>Schrottwichteln: Regeln und 24 lustige Ideen</h1>
{ai_photo('wichtel3d-schrott', 'Plüsch-Wichtel sitzt grinsend auf einem Berg kurioser Schrottgeschenke mit Teekanne, Quietscheente und Lavalampe')}
<p class="lead">Beim Schrottwichteln wird nichts gekauft: Jeder bringt etwas mit, das zu Hause herumliegt und niemand mehr braucht – je kurioser, desto besser. Das kostet nichts, schont die Umwelt und sorgt garantiert für Lacher.</p>

<h2>Die Regeln</h2>
<ul>
  <li><b>Budget: 0 Euro.</b> Das Geschenk stammt aus dem eigenen Haushalt.</li>
  <li><b>Kein Müll:</b> Nichts Kaputtes, Verschmutztes oder Ekliges, keine abgelaufenen Lebensmittel.</li>
  <li><b>Nichts Wertvolles:</b> Erbstücke und echte Wertgegenstände bleiben zu Hause.</li>
  <li><b>Gut verpacken:</b> Damit niemand vorher errät, was drin ist.</li>
  <li><b>Verteilt wird</b> per Würfelspiel oder per Los – Tauschen ausdrücklich erlaubt.</li>
</ul>

<h2>So läuft es ab</h2>
<p>Am beliebtesten ist Schrottwichteln mit Würfeln: Erst werden die Päckchen verteilt, dann mit Timer getauscht. Die genauen Regeln findest du unter <a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a>. Alternativ lost ihr einfach aus, wer wem ein Päckchen schenkt. Mehr Tipps fürs Team: <a href="/wichteln-im-buero/">Wichteln im Büro</a>.</p>
{CTA}

<h2>24 Ideen fürs Schrottwichteln</h2>
{lists}


<h2>Nichts Passendes zu Hause?</h2>
<p>Dann tut es auch ein günstiger Scherzartikel – Hauptsache, alle lachen.</p>
<div class="idea-grid">
{buy_cards}
</div>
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
<p>Und für den Sieger der Runde: die Tasse „Ich habe beim Schrottwichteln gewonnen.“ – bei unseren <a href="/wichtel-tassen/">Wichtel-Tassen</a>.</p>
</article>'''
    # 09.12. (Marketing): Google „schrottwichteln regeln lustig“ Platz 3,1 aber 0 Klicks → „lustige Regeln“ nach vorn
    page('/schrottwichteln/', 'Schrottwichteln: lustige Regeln & 24 Ideen (Ablauf mit Würfel)',
         'Schrottwichteln mit lustigen Regeln: Ablauf mit Würfel, Tauschen und Klauen, dazu 24 Ideen aus Kitsch, Werbegeschenken und Retro-Fundstücken. Kostenlos und nachhaltig.', body,
         crumb='Schrottwichteln', mascot='wuerfel')


def office_page():
    n_office = sum(1 for i in IDEAS if i['office'])
    body = f'''<article>
<h1>Wichteln im Büro: Regeln, Budget und Ablauf</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel mit roter Zipfelmütze hält ein Geschenk mit roter Schleife vor dem Weihnachtsbaum')}
<p class="lead">Büro-Wichteln ist der Klassiker vor Weihnachten: Jeder im Team beschenkt eine Kollegin oder einen Kollegen, ausgelost per Los. Mit ein paar klaren Regeln wird es für alle entspannt – auch für die, die sich kaum kennen oder im Homeoffice arbeiten.</p>

<h2>In 4 Schritten zum Büro-Wichteln</h2>
<ol>
  <li><b>Budget festlegen:</b> Im Büro sind 10 Euro üblich, manchmal 5 oder 15 Euro. Wichtig ist, dass es für alle gleich ist und niemand unter Druck gerät.</li>
  <li><b>Datum festlegen:</b> Meist die Weihnachtsfeier oder der letzte Arbeitstag vor den Feiertagen. Zum Einsammeln der Namen eignet sich unsere <a href="/wichteln-einladung-vorlage/">Einladung mit Teilnehmerliste zum Aushängen</a>.</li>
  <li><b>Online auslosen:</b> Namen eintragen, auf Wunsch Paare ausschließen (zum Beispiel Teamleitung und Stellvertretung) und jedem seinen geheimen Link schicken – per WhatsApp, Teams-Chat oder E-Mail.</li>
  <li><b>Bescherung:</b> Geschenke einsammeln und gemeinsam auspacken – oder per Würfelspiel verteilen.</li>
</ol>
{CTA}

<h2>Die wichtigsten Regeln</h2>
<ul>
  <li><b>Freiwillig:</b> Wer nicht mitmachen möchte, muss nicht – und muss es auch nicht begründen.</li>
  <li><b>Neutral bleiben:</b> Nichts Anzügliches, nichts Politisches, keine Witze auf Kosten anderer.</li>
  <li><b>Lieber unpersönlich als peinlich:</b> Wer die beschenkte Person kaum kennt, liegt mit Naschereien, etwas für den Schreibtisch oder Gemütlichem fast immer richtig.</li>
  <li><b>Budget einhalten:</b> Deutlich teurere Geschenke setzen die anderen unter Druck.</li>
  <li><b>Alkohol nur, wenn es passt:</b> Im Zweifel lieber alkoholfrei – nicht jeder trinkt.</li>
</ul>

<h2>Wichteln im Homeoffice oder mit verteiltem Team</h2>
<p>Bei WichtelLos muss niemand vor Ort sein: Jeder öffnet seinen Link auf dem eigenen Handy oder Rechner. Die Geschenke schickt ihr per Post an die Privatadresse oder ins Büro und packt sie gemeinsam im Videocall aus. Tipp: Ein Budget inklusive Versand vereinbaren.</p>

<h2>Spiel-Varianten fürs Team</h2>
<ul>
  <li><a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a>: Päckchen werden erwürfelt und getauscht – perfekt für die Weihnachtsfeier.</li>
  <li><a href="/schrottwichteln/">Schrottwichteln</a>: Jeder bringt etwas Kurioses von zu Hause mit – kostet nichts und sorgt für Lacher.</li>
  <li><b>Klassisch:</b> Jeder zieht per Los genau eine Person und besorgt ein Geschenk im vereinbarten Budget.</li>
</ul>

{supplies_block()}

<h2>Ideen für die Weihnachtsfeier</h2>
<p>Vom Weihnachtsmarkt mit Wichtel-Twist bis zur Online-Feier: <a href="/weihnachtsfeier-ideen/">10 Weihnachtsfeier-Ideen fürs Team</a>. Für die Karte zum Geschenk gibt es <a href="/wichtelgedichte/">kurze Wichtelgedichte</a>.</p>

<h2>Geschenkideen für Kollegen</h2>
<p><a class="more-link" href="/wichtelgeschenke-fuer-kollegen/">28 Wichtelgeschenke für Kollegen: Schreibtisch, Kaffeepause, lustig &amp; neutral →</a></p>
<p>Im Geschenkfinder findest du {n_office} bürotaugliche Ideen: <a class="more-link" href="/geschenke-generator/?fuer=office">Alle Ideen für Kollegen ansehen →</a></p>
<p>Nach Budget: <a href="/wichtelgeschenke-unter-5-euro/">unter 5 Euro</a> · <a href="/wichtelgeschenke-unter-10-euro/">unter 10 Euro</a> · <a href="/wichtelgeschenke-unter-15-euro/">unter 15 Euro</a> · <a href="/wichtelgeschenke-unter-20-euro/">unter 20 Euro</a></p>
<p>Mit Augenzwinkern: <a href="/wichtel-tassen/">Wichtel-Tassen mit Spruch</a> – vom „Wichtel-Champion“ bis „Bester Wichtel der Abteilung“.</p>
</article>'''
    page('/wichteln-im-buero/', 'Wichteln im Büro: Regeln, Budget & Ablauf fürs Team',
         'Büro-Wichteln organisieren: übliches Budget, faire Regeln, Ablauf im Homeoffice, Spiel-Varianten und Ideen für Kollegen – mit kostenloser Online-Auslosung.', body,
         crumb='Wichteln im Büro', mascot='geschenk')


def school_page():
    body = f'''<article>
<h1>Wichteln in der Schulklasse und Kita: so klappt's</h1>
{ai_photo('wichtel3d-los', 'Plüsch-Wichtel zieht ein Los aus einer alten Holzkiste')}
<p class="lead">Wichteln mit Kindern macht riesig Spaß – wenn das Auslosen fair ist und keiner leer ausgeht. Hier findest du den Ablauf für Klasse, Kita und Verein, ein faires Budget, einen Elternbrief zum Kopieren und Wichtel-Lose, für die kein Kind ein Handy braucht.</p>

<h2>Wichteln erklären – für jedes Alter</h2>
<div class="erkl-paar">
{erkl_box('kind', 'Für Kita und Grundschule: Was ist ein Wichtel?')}
{erkl_box('gross', 'Für ältere Schüler: Was ist Wichteln?')}
</div>

<h2>Ablauf in 5 Schritten</h2>
<ol>
  <li><b>Eltern informieren:</b> Kurz per Elternbrief oder in der Eltern-WhatsApp-Gruppe Budget und Datum ankündigen (Vorlage unten).</li>
  <li><b>Namen eintragen:</b> Alle Kinder <a href="/">bei WichtelLos eintragen</a>. Geschwister in derselben Gruppe kannst du unter „Ausschlüsse“ trennen.</li>
  <li><b>Auslosen und Lose drucken:</b> Nach dem Auslosen auf „Lose anzeigen und drucken“ tippen und <b>„Ohne Handy – für Kinder“</b> wählen. Außen steht der Name des Kindes, innen, wen es beschenkt.</li>
  <li><b>Lose verteilen:</b> Ausschneiden, falten, zukleben und jedem Kind sein eigenes Los geben – das Öffnen ist der schönste Moment. Wer das Los verliert, bekommt es einfach neu ausgedruckt.</li>
  <li><b>Bescherung:</b> Geschenke an einem festen Tag mitbringen, im Sitzkreis verteilen und gemeinsam auspacken.</li>
</ol>
{CTA}

<h2>Lose ohne Handy – der Unterschied</h2>
<p>Ältere Schüler und Erwachsene scannen bei WichtelLos einen QR-Code oder bekommen einen Link aufs Handy. Für Kita und Grundschule gibt es die Druck-Variante <b>„Ohne Handy“</b>: Der Name des Wichtel-Partners steht direkt innen auf dem Los, auf Wunsch mit einem Tipp wie „malt gern“. So zieht jedes Kind sein eigenes Los wie früher aus dem Hut – nur dass niemand sich selbst erwischt und Geschwister nicht zusammen landen.</p>
<p>Tipp: dickeres Papier nehmen oder das Los zweimal falten, dann scheint der Name nicht durch.</p>

<h2>Welches Budget ist fair?</h2>
<ul>
  <li><b>Kita und Grundschule:</b> 3 bis 5 Euro. So können alle Familien mitmachen.</li>
  <li><b>Weiterführende Schule:</b> 5 bis 10 Euro.</li>
  <li><b>Selbst gemacht zählt doppelt:</b> Gebasteltes, Gebackenes oder ein selbst bemalter Stein sind willkommen. Ideen: <a href="/wichtelgeschenke-selber-machen/">Wichtelgeschenke selber machen</a>.</li>
  <li><b>Für Familien, die sich das Geschenk nicht leisten können:</b> Am besten still ein paar Ersatzgeschenke aus der Klassenkasse bereithalten.</li>
</ul>
<p>Passende Ideen nach Alter: <a href="/wichtelgeschenke-fuer-kinder/">Wichtelgeschenke für Kinder</a> · <a href="/wichtelgeschenke-unter-5-euro/">unter 5 Euro</a></p>

<h2>Elternbrief zum Kopieren</h2>
<blockquote class="letter">
<p>Liebe Eltern,</p>
<p>in der Adventszeit wollen wir in der Klasse wichteln: Jedes Kind beschenkt ein anderes Kind, das es per Los zieht. Das Los bringt Ihr Kind am [Datum] mit nach Hause – bitte erst zu Hause gemeinsam öffnen und das Geheimnis nicht verraten.</p>
<p>Das Geschenk sollte höchstens [3–5] Euro kosten, gern auch selbst gebastelt oder gebacken. Bitte bringen Sie es bis zum [Datum] eingepackt und mit dem Namen des beschenkten Kindes in die Schule mit.</p>
<p>Wenn Ihr Kind nicht mitmachen kann oder möchte, geben Sie uns bitte bis zum [Datum] kurz Bescheid.</p>
<p>Vielen Dank und eine schöne Adventszeit!</p>
</blockquote>
<p class="hint">Allergien im Blick behalten: Bei Süßigkeiten bitte vorher in der Elterngruppe nachfragen.</p>

<h2>Spiele für die Bescherung</h2>
<ul>
  <li><a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a>: Bei Kindern den Timer auf etwa 5 Minuten kürzen, damit niemand ungeduldig wird.</li>
  <li><b>Wichtel-Raten:</b> Jedes Kind darf dreimal raten, von wem sein Geschenk ist.</li>
</ul>
<p>Zum Einsammeln der Anmeldungen im Lehrerzimmer oder Verein: <a href="/wichteln-einladung-vorlage/">Einladung mit Teilnehmerliste zum Aushängen</a>. Für die Wartezeit bis zur Bescherung: <a href="/wichtel-ausmalbilder/">Wichtel-Ausmalbilder</a> zum Ausdrucken.</p>
</article>'''
    page('/wichteln-schule-kita/', 'Wichteln in Schulklasse & Kita: Ablauf, Budget, Lose',
         'Wichteln mit Kindern in Klasse, Kita und Verein: Ablauf, faires Budget, Elternbrief zum Kopieren und Wichtel-Lose zum Ausdrucken ohne Handy – kostenlos.', body,
         crumb='Wichteln in Schule und Kita', mascot='geschenk', playful=True)


WA_FAQ = [
    ('Kann ich die Links einfach in unsere WhatsApp-Gruppe posten?', 'Bitte nicht: Jeder Link verrät, wen die jeweilige Person beschenkt. In die Gruppe gehört nur die Ankündigung – die Links schickst du einzeln im privaten Chat.'),
    ('Brauchen alle WhatsApp?', 'Nein. Für jede Person gibt es auch „E-Mail“ und „Link kopieren“, etwa für Signal, Telegram, Teams oder SMS. Für Kinder ohne Handy kannst du Lose ausdrucken.'),
    ('Sieht der Organisator, wer wen gezogen hat?', 'Nein. Nach dem Auslosen siehst du nur die Links, nicht wer wen gezogen hat – das zeigt erst der jeweilige Link. Machst du selbst mit, öffne nur deinen eigenen Link – dann bleibt es auch für dich eine Überraschung.'),
    ('Was mache ich, wenn jemand seinen Link verliert?', 'Öffne WichtelLos auf dem Gerät, auf dem du ausgelost hast, und tippe auf „Letzte Auslosung wieder anzeigen“. Dort schickst du den Link einfach noch einmal.'),
    ('Kostet das etwas oder braucht man ein Konto?', 'Nein. WichtelLos ist kostenlos, niemand muss sich anmelden oder eine Nummer hinterlegen.'),
]


# 10 Schritte als Bilder (Toni 01.11.: Karussell auch auf der Seite) – Folien 2–11 aus marketing/social/whatsapp/ (render-social.js, Set „whatsapp“),
# fürs Web 480x600 nach fotos/whatsapp/schritt-NN.webp. Texte = Alt-Texte, gleich wie auf den Folien.
WA_SCHRITTE = [
    ('wichtellos.de öffnen', 'Am Handy oder Computer – ohne App, ohne Anmeldung.'),
    ('Gruppe benennen', 'Zum Beispiel „Familie 2026“ oder „Büro-Weihnachten“.'),
    ('Budget & Datum', 'Wie viel darf das Geschenk kosten, wann ist Bescherung?'),
    ('Namen eintragen', 'Alle, die mitmachen – ab 3 Personen.'),
    ('Tipp hinterlegen', 'Optional: „mag Tee“ – nur der Wichtel sieht es.'),
    ('Paare ausschließen', 'Optional: Wer sich nicht gegenseitig ziehen soll.'),
    ('Jetzt auslosen', 'Ein Tipp – jeder bekommt seinen eigenen geheimen Link.'),
    ('Per WhatsApp senden', 'Neben jedem Namen auf „WhatsApp“ tippen, Kontakt wählen – fertig.'),
    ('Nur privat schicken', 'Nicht alle Links in den Gruppenchat – sonst ist die Überraschung weg.'),
    ('Geheimnis lüften', 'Link antippen, sehen, wen man beschenkt – mit Geschenkideen.'),
]


def wa_karussell():
    folien = '\n'.join(f'<li><img src="/fotos/whatsapp/schritt-{i:02d}.webp" width="480" height="600" loading="lazy" decoding="async" '
                       f'alt="Schritt {i}: {esc(t)} – {esc(x)}"></li>' for i, (t, x) in enumerate(WA_SCHRITTE, 1))
    return f'''<figure class="karussell" aria-label="Wichteln per WhatsApp in 10 Schritten">
<div class="k-wrap"><button type="button" class="k-prev" aria-label="Vorheriger Schritt">‹</button>
<ul class="k-list" tabindex="0">
{folien}
</ul>
<button type="button" class="k-next" aria-label="Nächster Schritt">›</button></div>
<figcaption>Wischen oder Pfeile: alle 10 Schritte als Bilder</figcaption>
</figure>'''


def whatsapp_page():
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in WA_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in WA_FAQ]}
    body = f'''<article>
<h1>Wichteln per WhatsApp: Namen online ziehen und Links verschicken</h1>
{ai_photo('wichtel3d-los', 'Plüsch-Wichtel zieht ein Los aus einer alten Holzkiste')}
<p class="lead">Keine Zettel, kein Treffen: Mit WichtelLos lost du eure Wichtelgruppe online aus und schickst jedem seinen geheimen Link per WhatsApp. Jeder sieht nur, wen er selbst beschenkt – auch der Organisator nicht, wenn er mitmacht.</p>

<h2>So geht's in 4 Schritten</h2>
{video_block(VIDEO_ORGA)}
<ol>
  <li><b>Gruppe anlegen:</b> <a href="/">Auf der Startseite</a> Gruppennamen, Budget und auf Wunsch das Datum der Bescherung eintragen.</li>
  <li><b>Namen eintragen:</b> Alle Teilnehmer eintragen. Paare, die sich nicht gegenseitig ziehen sollen, schließt du unter „Ausschlüsse“ aus.</li>
  <li><b>Auslosen:</b> Auf „Jetzt auslosen“ tippen. Für jede Person entsteht ein eigener geheimer Link.</li>
  <li><b>Per WhatsApp verschicken:</b> Neben jedem Namen auf „WhatsApp“ tippen und den passenden Kontakt wählen. Die Nachricht ist schon fertig: „Hallo …! Hier ist dein geheimer Wichtel-Link …“.</li>
</ol>
{CTA}

<h2>Alle 10 Schritte zum Durchwischen</h2>
<p>Vom Öffnen der Seite bis zum Geheimnis-Lüften – zum Nachmachen oder zum Weiterschicken an alle, die die Wichtelrunde organisieren.</p>
{wa_karussell()}

<h2>Wichtig: Links nicht in die Gruppe posten</h2>
<p>Jeder Link verrät, wen <b>diese</b> Person beschenkt. Postest du alle Links in den Gruppenchat, kann jeder jeden öffnen – und die Überraschung ist dahin. So klappt es:</p>
<ul>
  <li><b>In die WhatsApp-Gruppe:</b> nur die Ankündigung, also Budget, Datum und „Eure Links kommen gleich privat“.</li>
  <li><b>Im Einzelchat:</b> jeder bekommt nur seinen eigenen Link.</li>
  <li><b>Machst du selbst mit:</b> Öffne nur deinen eigenen Link.</li>
</ul>

<h2>Ohne WhatsApp geht's auch</h2>
<p>Für jede Person gibt es zusätzlich „E-Mail“ und „Link kopieren“ – praktisch für Teams-Chat, Signal oder SMS. Für die Weihnachtsfeier oder Kinder ohne Handy kannst du <b>Wichtel-Lose zum Ausdrucken</b> erstellen, mehr unter <a href="/wichteln-schule-kita/">Wichteln in Schule und Kita</a>.</p>

<h2>Wichteln auf Distanz</h2>
<p>Familie in verschiedenen Städten oder Team im Homeoffice? Auslosen per WhatsApp, Geschenke per Post schicken und gemeinsam im Videocall auspacken. Tipp: das Budget inklusive Versand vereinbaren. Mehr fürs Team unter <a href="/wichteln-im-buero/">Wichteln im Büro</a>.</p>

<h2>Was steht im Link?</h2>
<p>Die Zuteilung steckt codiert im Link selbst. Sie wird nicht auf unserem Server gespeichert, und es gibt kein Konto. Deshalb gilt: Wer einen Link hat, kann ihn öffnen – also wirklich nur an die richtige Person schicken.</p>

<h2>Häufige Fragen</h2>
{faq}

<h2>Und jetzt: das passende Geschenk</h2>
<p>Ideen nach Budget: <a href="/wichtelgeschenke-unter-5-euro/">unter 5 Euro</a> · <a href="/wichtelgeschenke-unter-10-euro/">unter 10 Euro</a> · <a href="/wichtelgeschenke-unter-20-euro/">unter 20 Euro</a> – oder im <a href="/geschenke-generator/">Geschenkfinder</a> nach Alter und Interessen filtern.</p>
</article>'''
    # 16.11.: Platz 8 (Google) bei 0 Klicks → konkreter Nutzen + „ohne App“ in den Titel
    page('/wichteln-per-whatsapp/', 'Wichteln per WhatsApp: in 1 Minute auslosen – ohne App, gratis',
         'Namen eintragen, auslosen, jedem seinen geheimen Link per WhatsApp schicken – bis 100 Personen, ohne App und ohne Anmeldung. Anleitung mit Bildern in 4 Schritten.', body,
         extra=ld(faq_ld), crumb='Wichteln per WhatsApp', mascot='winkt')


SUPPLIES = [
    ('„Von deinem Wichtel“-Anhänger', 'Damit das Geschenk anonym bleibt.', 'Geschenkanhänger Wichtel Weihnachten'),
    ('Großer Schaumstoff-Würfel', 'Für Würfelwichteln – gut sichtbar für alle.', 'Schaumstoffwürfel groß', 'B0BZSS2PKR'),
    ('Wichtelmützen', 'Zipfelmützen für die Bescherung, gibt es im Set.', 'Wichtelmütze Set Erwachsene'),
    ('Geschenktüten aus Kraftpapier', 'Schnell verpackt, alle Päckchen sehen gleich aus.', 'Geschenktüten Kraftpapier Weihnachten', 'B0B6BRP5KP'),
]


# Seite des geheimen Links: Verpacken + anonym bleiben (Kaufabsicht ist dort am höchsten)
WRAP = [
    ('„Von deinem Wichtel“-Anhänger', 'Damit keiner errät, von wem das Geschenk kommt.', 'Geschenkanhänger Wichtel Weihnachten'),
    ('Geschenktüten aus Kraftpapier', 'Schnell verpackt – und alle Päckchen sehen gleich aus.', 'Geschenktüten Kraftpapier Weihnachten', 'B0B6BRP5KP'),
    ('Weihnachtliches Geschenkpapier', 'Eine Rolle reicht für alle Geschenke bis Weihnachten.', 'Geschenkpapier Weihnachten Rolle'),
    ('Geschenkband & Schleifen', 'Der letzte Schliff – auch für schief gepackte Päckchen.', 'Geschenkband Weihnachten Schleifen Set'),
]

# Wichtelgruß: Kleinigkeiten, die zum Gruß passen
GRUSS_SHOP = [
    ('Mini-Weihnachtskarten', 'Den Gruß auch auf Papier – für ans Geschenk oder an den Schreibtisch.', 'Mini Weihnachtskarten Set'),
    ('Schoko-Weihnachtsmann', 'Die kleinste Wichtel-Überraschung: einfach heimlich hinlegen.', 'Schoko Weihnachtsmann klein'),
    ('Wichtel-Sticker', 'Für Umschläge, Tüten und kleine Botschaften.', 'Sticker Wichtel Weihnachten'),
    ('Adventskalender-Tütchen', 'Für Rätsel-Hinweise in Etappen: Tütchen mit Zahlen.', 'Adventskalender Tüten Zahlen Kraftpapier'),
]


def supplies_block(items=None, title='Das brauchst du noch für die Bescherung', note=True):
    cards = '\n'.join(f'''<div class="idea">
  <h3>{esc(t)}</h3>
  <p>{esc(x)}</p>
  {product_links(*r)}
</div>''' for t, x, *r in (items or SUPPLIES))
    disc = '\n<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>' if note else ''
    return f'''<h2>{esc(title)}</h2>
<div class="idea-grid">
{cards}
</div>{disc}'''


DOOR_PLAN = [
    ('Einzug', 'Die Tür steht plötzlich an der Fußleiste. Davor: ein Begrüßungsbrief und winzige Fußspuren aus Puderzucker.'),
    ('Frühstücksgruß', 'Auf jedem Teller liegt ein Gummibärchen – in Reih und Glied.'),
    ('Sockengirlande', 'Der Wichtel hat Socken quer durchs Wohnzimmer aufgehängt.'),
    ('Kuscheltier-Picknick', 'Alle Kuscheltiere sitzen im Kreis und teilen sich Kekskrümel.'),
    ('Schneemann-Rolle', 'Eine Klopapierrolle ist über Nacht zum Schneemann geworden.'),
    ('Nikolaus', 'Die Stiefel sind geputzt – und daneben liegt ein Mini-Brief vom Wichtel.'),
    ('Stau im Flur', 'Alle Spielzeugautos stehen hintereinander im Stau, mit Wichtel als Verkehrspolizist.'),
    ('Schnee-Engel', 'Auf einem Teller mit Mehl ist ein winziger Schnee-Engel zu sehen.'),
    ('Mützen-Tag', 'Alle Zahnbürsten tragen Mini-Mützen aus Bastelfilz.'),
    ('Ups!', 'Bilder hängen schief, daneben ein Zettel: „Ups! War keine Absicht.“'),
    ('Rätselpost', 'Der Wichtel schickt ein kleines Rätsel, das zu einer Süßigkeit führt.'),
    ('Werkstatt', 'Bausteine sind zu einer Mini-Werkstatt vor der Tür geworden.'),
    ('Bunte Milch', 'Die Milch ist plötzlich grün – ein Tropfen Lebensmittelfarbe reicht.'),
    ('Mini-Tannenbaum', 'Vor der Wichteltür steht ein geschmückter Mini-Baum.'),
    ('Schuh-Chaos', 'Alle Schuhe stehen paarweise vertauscht.'),
    ('Waschtag', 'Eine Mini-Wäscheleine mit winzigen Kleidern hängt vor der Tür.'),
    ('Bastelwunsch', 'Der Wichtel bittet um einen gemalten Stern für sein Zimmer.'),
    ('Schaumbad', 'Der Wichtel badet im Spülbecken – in Mini-Marshmallows.'),
    ('Lesestunde', 'Bücher sind zum Turm gestapelt, oben sitzt der Wichtel und liest.'),
    ('Backstube', 'Vor der Tür liegen Mini-Plätzchen, überall sind Krümel.'),
    ('Laser-Labyrinth', 'Wollfäden sind kreuz und quer im Türrahmen gespannt – wer kommt durch?'),
    ('Wunschzettel', 'Der Wichtel hat einen Wunschzettel für sich selbst geschrieben.'),
    ('Koffer packen', 'Ein Mini-Koffer steht vor der Tür – der Abschied naht.'),
    ('Abschied', 'Die Tür ist verschlossen. Zurück bleiben ein Abschiedsbrief und eine kleine Überraschung.'),
]

DOOR_SHOP = [
    ('Wichteltür-Set', 'Tür mit Zubehör wie Leiter, Briefkasten und Fußmatte.', 'Wichteltür Set', 'B0DK3D8M31'),
    ('Wichtel-Figur', 'Der Bewohner selbst – meist mit Zipfelmütze und Bart.', 'Wichtel Figur Wichteltür', 'B0BLKHPYQV'),
    ('Mini-Zubehör', 'Möbel, Werkzeug und Lebensmittel im Puppenhaus-Format.', 'Wichtel Zubehör Miniatur'),
    ('Wichtel-Briefpapier', 'Winzige Briefe und Umschläge für die Wichtel-Post.', 'Wichtel Briefpapier Mini'),
    ('Mini-Lichterkette', 'Batteriebetrieben, für die Wichteltür bei Nacht.', 'Mini Lichterkette Batterie warmweiß', 'B0BLYQGD2Z'),
    ('Buch mit Wichtel-Streichen', 'Noch mehr Ideen für die 24 Tage.', 'Wichtel Streiche Buch'),
    ('Wichteltür zum Bemalen', 'Holztür-Rohling zum Selbstgestalten – ein schönes Bastelprojekt mit Kindern.', 'Wichteltür Holz zum Bemalen'),
    ('Mini-Leiter aus Holz', 'Damit der Wichtel aufs Regal und in den Weihnachtsbaum kommt.', 'Wichtel Leiter Miniatur Holz'),
    ('Bastelfilz & Deko-Moos', 'Für Mini-Mützen, Fußmatte und den Vorgarten vor der Tür.', 'Bastelfilz Set Deko Moos'),
]

# Zubehör für die Ausmalbilder-Seite (nur Amazon-Suchen, keine Preise/Fotos – PartnerNet-Regeln)
MAL_SHOP = [
    ('Dicke Buntstifte', 'Liegen gut in Kinderhänden und brechen nicht so schnell ab.', 'dicke Buntstifte Kinder'),
    ('Wachsmalstifte', 'Kräftige Farben schon für die Kleinsten in der Kita.', 'Wachsmalstifte Kinder'),
    ('Glitzer- und Gelstifte', 'Für Onnis Mütze und den Schnee im Winterwald.', 'Glitzerstifte Kinder'),
    ('Laminierfolien', 'Machen Türschilder und Urkunde für die Wichteltür haltbar.', 'Laminierfolien A4'),
    ('Kinderschere', 'Zum Ausschneiden der Wichtelbriefe und Türschilder.', 'Kinderschere abgerundet'),
    ('Weihnachts-Sticker', 'Für Briefe, Lose und Wichtelgeschenke.', 'Weihnachtssticker Kinder'),
]



# Onni = der WichtelLos-Wichtel (Name gewählt 02.11., finnisch „Glück“). Wichtelnamen für den Generator auf /wichteltuer/,
# Bedeutungen selbst formuliert (keine fremden Texte übernehmen)
WICHTEL_NAMEN = {
    'm': [('Onni', 'finnisch für „Glück“ – bringt Losglück ins Haus'), ('Pelle', 'der Tüftler, repariert heimlich kaputtes Spielzeug'),
          ('Nisse', 'der klassische Hauswichtel aus Skandinavien'), ('Finn', 'der Abenteurer, immer unterwegs'),
          ('Knut', 'der Mutige, hat vor nichts Angst – außer vor Staubsaugern'), ('Lasse', 'der Fröhliche, pfeift beim Aufräumen'),
          ('Bo', 'der Kleine, der am liebsten zu Hause bleibt'), ('Ole', 'der Spaßvogel mit den besten Streichen'),
          ('Sven', 'der Neugierige, steckt seine Nase überall hinein'), ('Tomte', 'der Hüter, passt nachts auf das Haus auf'),
          ('Jonte', 'der Friedliche, schlichtet jeden Streit'), ('Rune', 'der Rätselfreund, versteckt gern Botschaften'),
          ('Mats', 'der Krümelsammler, findet jeden Keks'), ('Frode', 'der Kluge, hat schon alle Bücher gelesen'),
          ('Kalle', 'das Schlitzohr, immer einen Trick im Ärmel'), ('Bjarne', 'der Bärenstarke mit dem weichsten Herz'),
          ('Vidar', 'der Waldwichtel, riecht nach Tannennadeln'), ('Emil', 'der Lausbub, der nie stillsitzt')],
    'w': [('Lumi', 'finnisch für „Schnee“ – liebt den Winter'), ('Svea', 'die Stolze, trägt ihre Mütze besonders hoch'),
          ('Ronja', 'die Wilde, klettert auf jeden Schrank'), ('Maja', 'die Sonnige, macht jeden Tag ein bisschen heller'),
          ('Freja', 'die Liebevolle, kümmert sich um alle'), ('Liv', 'die Lebensfrohe, tanzt durchs Wohnzimmer'),
          ('Ida', 'die Fleißige, bastelt die ganze Nacht'), ('Greta', 'die Schatzsammlerin, hortet glänzende Knöpfe'),
          ('Elin', 'die Leuchtende mit dem warmen Herz'), ('Alva', 'die Elfenhafte, tanzt im Mondlicht'),
          ('Tilda', 'die Tapfere, beschützt die Kleinsten'), ('Smilla', 'die Lächelnde, steckt alle mit guter Laune an'),
          ('Wilma', 'die Willensstarke, gibt nie auf'), ('Saga', 'die Geschichtenerzählerin'),
          ('Linnea', 'die Blümchenfreundin, pflegt die Zimmerpflanzen'), ('Pippa', 'die Quirlige, immer in Bewegung'),
          ('Merle', 'die Singende, trällert leise in der Nacht'), ('Fine', 'die Feine, deckt den Puppentisch')],
}

AUSMAL = [('geschenk', 'Onni mit Geschenk', 'Onni winkt und hält ein Geschenk mit großer Schleife'),
          ('baum', 'Onni schmückt den Baum', 'Der kleine Onni steht auf einer Leiter vor einem großen Weihnachtsbaum mit Geschenken'),
          ('laterne', 'Onni im Winterwald', 'Onni läuft mit einer Laterne durch den verschneiten Wald, im Hintergrund ein Haus'),
          ('kekse', 'Onni backt Plätzchen', 'Onni rollt Teig aus, auf dem Tisch Stern- und Herzplätzchen und eine Keksdose'),
          ('los', 'Onni zieht ein Los', 'Onni zieht einen Brief aus einer großen Strickmütze, um ihn herum Sterne'),
          ('tuer', 'Onni an der Wichteltür', 'Onni schaut aus einer kleinen Wichteltür in der Fußleiste, davor Fußspuren')]

STICKER = [('winkt', 'winkt'), ('geschenk', 'mit Geschenk'), ('psst', 'Psst, geheim!'), ('daumen', 'Daumen hoch'),
           ('herz', 'mit Herz'), ('schlaeft', 'schläft'), ('jubel', 'jubelt'), ('lupe', 'mit Lupe')]

DRUCK_TUER = [('tuer-begruessung', 'Begrüßungsbrief (30. November)'), ('tuer-abschied', 'Abschiedsbrief (24. Dezember)'),
              ('tuer-urkunde', 'Wichtel-Urkunde'), ('tuer-schilder', '6 Türschilder zum Ausschneiden')]


def onni_img(name, alt='', size=96, cls='onni-img'):
    # bis 128 px Anzeige die kleine Datei (UX-Analyse Nr. 9: 512er Sticker wurden in 46–72 px gezeigt)
    datei = f'sticker-{name}-128.webp' if size <= 128 else f'sticker-{name}.webp'
    return f'<img class="{cls}" src="/fotos/onni/{datei}" width="{size}" height="{size}" alt="{esc(alt)}" loading="lazy" decoding="async">'


def druck_card(n, t, h, alt):
    return (f'<figure class="ausmal"><a href="/fotos/onni/{n}.pdf" target="_blank" rel="noopener">'
            f'<img src="/fotos/onni/{n}-480.webp" width="480" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>'
            f'<figcaption><b>{esc(t)}</b><a class="btn-secondary" href="/fotos/onni/{n}.pdf" target="_blank" rel="noopener">🖨️ PDF drucken</a></figcaption></figure>')


AUSMALBUCH_VORSCHAU = [('cover', 'Cover: „24 Wichtelgeschichten“, Hier wohnt …'), ('inhalt', 'Inhaltsverzeichnis mit Kästchen zum Abhaken'),
                       ('t09', 'Türchen 9: ____, der Baumeister'), ('t22', 'Türchen 22: ____ und der Kakao-Bart')]


def ausmalbuch_page():
    # 22.11. (Toni): Mitmach-Ausmalbuch zu Onnis Adventskalender – 27 Seiten, ohne Namen „Onni“ (Kind setzt seinen Wichtelnamen ein),
    # vor dem Advent komplett als PDF. Quelle: marketing/onni-buch/probe/bau.py → render.js → fotos/onni/wichtel-ausmalbuch.pdf
    pdf = '/fotos/onni/wichtel-ausmalbuch.pdf'
    karten = '\n'.join(f'<figure class="ausmal"><a href="{pdf}" target="_blank" rel="noopener"><img src="/fotos/onni/ausmalbuch-{n}-480.webp" '
                       f'width="480" height="679" alt="Vorschau Ausmalbuch: {esc(t)}" loading="lazy" decoding="async"></a>'
                       f'<figcaption>{esc(t)}</figcaption></figure>' for n, t in AUSMALBUCH_VORSCHAU)
    body = f"""<article>
<h1>Wichtel-Ausmalbuch: 24 Wichtelgeschichten zum Ausmalen</h1>
<p class="lead">Ein ganzes Ausmalbuch für den Advent – kostenlos als PDF zum Ausdrucken: Cover, Inhaltsverzeichnis und für jedes Türchen vom 1. bis 24. Dezember eine Ausmalseite. Das Besondere: Euer Kind gibt dem Wichtel selbst einen Namen und schreibt ihn überall in die Lücken – so wird es sein eigenes Wichtelbuch.</p>
<p><a class="btn-primary" href="{pdf}" target="_blank" rel="noopener">🖨️ Ausmalbuch als PDF (28 Seiten, A4)</a></p>

<h2>So sieht das Buch aus</h2>
<div class="ausmal-grid">
{karten}
</div>

<h2>So funktioniert das Mitmach-Buch</h2>
<ol>
  <li><b>Ausdrucken:</b> alle 28 Seiten auf normalem A4-Papier – oder jeden Tag eine Seite.</li>
  <li><b>Namen geben:</b> Auf Seite 3 steht der Wichtel zum Ausmalen und darunter „Mein Wichtel heißt: ____“. Diesen Namen schreibt euer Kind in alle Lücken, auf dem Cover an die Wichteltür und ins Inhaltsverzeichnis.</li>
  <li><b>Jeden Tag ein Türchen:</b> Zu jeder Seite gibt es die passende Geschichte – als kurzes Video und als Gute-Nacht-Podcast in <a href="/onni-adventskalender/">Onnis Adventskalender</a>. Hören, ausmalen, im Inhaltsverzeichnis einen Haken setzen.</li>
  <li><b>Sammeln:</b> Links ist auf jeder Seite ein Rand mit Lochmarken. Lochen, ein rotes Band durchziehen oder in einen Schnellhefter – an Heiligabend ist das Buch fertig.</li>
  <li><b>Verschenken:</b> Die letzte Seite „Frohe Weihnachten!“ hat Platz für „Für“ und „Von“ – ausmalen, heraustrennen und an Heiligabend verschenken.</li>
</ol>
<p class="hint">Tipp: Die Bilder haben dicke Linien und viel Platz – gut für Wachsmalstifte und kleine Hände. Noch kein Name für den Wichtel? Der <a href="/wichteltuer/#wichtelname">Wichtelnamen-Generator</a> hilft.</p>

<h2>Mehr zum Ausmalen und Basteln</h2>
<p><a href="/wichtel-ausmalbilder/">6 einzelne Wichtel-Ausmalbilder und WhatsApp-Sticker</a> · <a href="/wichteltuer/">Wichteltür mit 24 Streichen</a> · <a href="/wichteltuer-selber-bauen/">Wichteltür selber bauen</a> · <a href="/wunschzettel/">Wunschzettel zum Ausdrucken</a></p>
<p class="hint">Das Ausmalbuch ist für zu Hause, Kita und Schule kostenlos. Die Bilder wurden mit Hilfe von KI erstellt.</p>
</article>"""
    page('/wichtel-ausmalbuch/', 'Wichtel-Ausmalbuch kostenlos: 24 Wichtelgeschichten als PDF zum Ausmalen',
         'Kostenloses Wichtel-Ausmalbuch für den Advent: 28 Seiten als PDF, für jedes Türchen vom 1. bis 24. Dezember eine Ausmalseite plus Weihnachtsbild zum Verschenken – zum Mitmachen mit eigenem Wichtelnamen.', body,
         crumb='Wichtel-Ausmalbuch', playful=True)


def ausmal_page():
    mal_shop = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p>{esc(x)}</p>\n  {product_links(*r)}\n</div>'
                         for t, x, *r in MAL_SHOP)
    cards = '\n'.join(druck_card(f'ausmal-{n}', t, 643, f'Ausmalbild: {alt}') for n, t, alt in AUSMAL)
    buch_karten = '\n'.join(f'<figure class="ausmal"><a href="/wichtel-ausmalbuch/"><img src="/fotos/onni/ausmalbuch-{n}-480.webp" '
                             f'width="480" height="679" alt="Wichtel-Bild zum Ausdrucken aus dem Ausmalbuch: {esc(t)}" loading="lazy" decoding="async"></a>'
                             f'<figcaption>{esc(t)}</figcaption></figure>' for n, t in AUSMALBUCH_VORSCHAU if n != 'inhalt')
    sticker = '\n'.join(f'<a class="sticker" href="/fotos/onni/sticker-{n}.webp" download="onni-{n}.webp">{onni_img(n, f"Onni-Sticker: {t}", 160)}<span>{esc(t)}</span></a>' for n, t in STICKER)
    body = f"""<article>
<h1>Wichtel-Ausmalbilder und Wichtel-Bilder zum Ausdrucken</h1>
<figure class="photo photo-ai onni-portrait">{onni_img('winkt', 'Onni, der Wichtel von WichtelLos, winkt', 220, '')}<figcaption>Das ist Onni · KI-generiert</figcaption></figure>
<p class="lead">Das ist Onni, der Wichtel von WichtelLos – sein Name heißt auf Finnisch „Glück“. Hier gibt es 6 Ausmalbilder mit Onni zum kostenlosen Ausdrucken: für die Adventszeit zu Hause, die Wichteltür, die Kita oder die Grundschule. Oben auf jedem Blatt ist Platz für den Namen eures Wichtels.</p>
<p><a class="btn-primary" href="/fotos/onni/ausmalbilder-alle.pdf" target="_blank" rel="noopener">🖨️ Alle 6 Ausmalbilder als PDF</a></p>
<p class="hint">Neu: das <a href="/wichtel-ausmalbuch/">Wichtel-Ausmalbuch</a> mit einer Seite für jedes Türchen bis Heiligabend.</p>
{KOFI_LINE}

<h2>Die Ausmalbilder</h2>
<div class="ausmal-grid">
{cards}
</div>
<p class="hint">Tipp: Am besten auf normalem Druckerpapier in DIN A4 drucken. Die Linien sind extra dick – gut für Wachsmalstifte und kleine Hände.
Noch keinen Namen für euren Wichtel? Der <a href="/wichteltuer/#wichtelname">Wichtelnamen-Generator</a> hilft.</p>

<h2 id="ausmalbuch">Noch mehr Wichtel-Bilder zum Ausdrucken: das Ausmalbuch</h2>
<p>Zusätzlich zu den 6 Einzelbildern gibt es das kostenlose <a href="/wichtel-ausmalbuch/">Wichtel-Ausmalbuch</a> mit 24 weiteren Ausmalbildern, eins für jedes Türchen vom 1. bis 24. Dezember. Euer Kind gibt dem Wichtel dort selbst einen Namen.</p>
<div class="ausmal-grid">
{buch_karten}
</div>
<p><a class="btn-secondary" href="/wichtel-ausmalbuch/">📖 Zum Ausmalbuch mit 24 Bildern</a></p>

<h2 id="sticker">Onni als WhatsApp-Sticker</h2>
<p>Für eure Wichtelgruppe: 8 Sticker mit Onni – zum Verschicken, wenn ausgelost ist, wenn das Geschenk ankommt oder einfach so.</p>
<div class="sticker-grid">
{sticker}
</div>
<p><a class="btn-secondary" href="/fotos/onni/onni-sticker.zip" download>⬇️ Alle 8 Sticker herunterladen (ZIP)</a></p>
<h3>So kommen die Sticker in WhatsApp</h3>
<ol>
  <li><b>Sticker speichern:</b> Antippen und speichern – oder alle als ZIP laden und entpacken.</li>
  <li><b>In WhatsApp:</b> Chat öffnen, auf das Sticker-Symbol tippen und „Sticker erstellen“ bzw. „+“ wählen (iPhone, WhatsApp Web und Desktop; auf Android je nach Version).</li>
  <li><b>Bild auswählen:</b> Onni aussuchen, fertig – der Sticker liegt jetzt bei deinen Stickern.</li>
</ol>
<p class="hint">Klappt „Sticker erstellen“ bei dir noch nicht, schick Onni einfach als Bild – der Hintergrund ist durchsichtig.</p>

<h2>Für die Mal-Ecke</h2>
<p>Damit Onni schön bunt wird: Dicke Buntstifte oder Wachsmalstifte für die Kleinen, Glitzerstifte für Sterne und Mütze. Für die Wichteltür die Bilder laminieren – dann halten sie bis Weihnachten. (Bewusst keine Werbelinks auf dieser Kinderseite.)</p>

<h2>Und jetzt: wichteln!</h2>
<p>Für Familie, Klasse oder Kita: Namen eintragen, auslosen, jeder bekommt seinen geheimen Link. Für Kinder ohne Handy gibt es Lose zum Ausdrucken, bei denen der Name innen steht.</p>
{CTA}
<p>Mehr für Kinder: <a href="/wichteltuer/">Wichteltür mit 24 Streichen</a> · <a href="/wichtel-zubehoer/">Wichtel-Zubehör</a> · <a href="/wichteln-schule-kita/">Wichteln in Schule und Kita</a> · <a href="/wichtelgeschenke-fuer-kinder/">Wichtelgeschenke für Kinder</a></p>
<p class="hint">Ausmalbilder und Sticker sind für zu Hause, Kita und Schule kostenlos. Sie wurden mit Hilfe von KI erstellt.</p>
</article>"""
    # 20.11.: Bing 233 Aufrufe/Woche, Platz 6, 1 Klick → „kostenlos“ + „sofort ausdrucken“ nach vorn
    # 09.12. (Marketing): Google „wichtel bilder zum ausdrucken“ 423 Impr. Platz 3,4 aber 1 Klick; Bing Seite 2,8K Impr. CTR 0,7 %
    page('/wichtel-ausmalbilder/', 'Wichtel-Ausmalbilder & Bilder zum Ausdrucken: 30 Vorlagen gratis',
         'Wichtel-Bilder zum Ausdrucken und Ausmalen: 6 Einzelvorlagen und das Ausmalbuch mit 24 Bildern als PDF. Kostenlos, ohne Anmeldung. Plus WhatsApp-Sticker.', body,
         crumb='Wichtel-Ausmalbilder', playful=True)


def namegen_html():
    return ('<div class="namegen card" data-namegen>\n'
            '  <p>Jeder Wichtel braucht einen Namen! Tippe auf einen Knopf – der Generator schlägt einen skandinavischen Wichtelnamen mit Bedeutung vor und setzt ihn gleich in den Begrüßungsbrief unten ein.</p>\n'
            '  <div class="row2 namegen-btns">\n'
            '    <button type="button" class="btn-secondary" data-g="m">👦 Wichteljunge</button>\n'
            '    <button type="button" class="btn-secondary" data-g="w">👧 Wichtelmädchen</button>\n'
            '    <button type="button" class="btn-secondary" data-g="x">🎲 Egal</button>\n'
            '  </div>\n'
            '  <p class="ng-out" aria-live="polite"><b class="ng-name">Onni</b><span class="ng-mean">finnisch für „Glück“ – so heißt der Wichtel von WichtelLos</span></p>\n'
            f'  <script type="application/json">{json.dumps(WICHTEL_NAMEN, ensure_ascii=False)}</script>\n'
            '</div>')


# /wichtel-zubehoer/ (Toni 02.11.: „alles, was wir als Zubehör finden – auch über 30 €“). Nur Amazon-Suchlinks (Rückfall
# product_links), keine Preise/Amazon-Fotos (PartnerNet-Regeln). Kategorie, Einleitung, [(Titel, Text, Suchbegriff[, ASIN])]
ZUBEHOER = [
    ('Tür & Haus', 'Das Herzstück: Hier wohnt der Wichtel.', [
        ('Wichteltür-Set', 'Tür mit Leiter, Briefkasten und Fußmatte – fertig zum Aufstellen.', 'Wichteltür Set', 'B0DK3D8M31'),
        ('Wichteltür mit Licht', 'Mit kleinen LEDs im Fenster, leuchtet abends.', 'Wichteltür mit Beleuchtung'),
        ('Wichteltür zum Bemalen', 'Holz-Rohling zum Selbstgestalten mit den Kindern.', 'Wichteltür Holz zum Bemalen'),
        ('Wichtelfenster', 'Ein Mini-Fenster mit Gardine für die Wand daneben.', 'Wichtel Fenster Miniatur'),
        ('Wichtelhaus', 'Ein ganzes Häuschen statt nur einer Tür – für Regal oder Fensterbank.', 'Wichtelhaus Holz'),
        ('Wichteltreppe', 'Kleine Stufen hoch zur Tür an der Fußleiste.', 'Wichtel Treppe Miniatur'),
    ]),
    ('Möbel & Einrichtung', 'Damit es der Wichtel gemütlich hat.', [
        ('Wichtelbett', 'Mit Kissen und Decke – für den Wichtel, der morgens verschlafen hat.', 'Wichtel Bett Miniatur'),
        ('Wichtelküche', 'Herd, Töpfe und Geschirr im Puppenhaus-Format.', 'Wichtel Küche Miniatur'),
        ('Wichtel-Werkstatt', 'Werkbank und Werkzeug für die Geschenke-Produktion.', 'Wichtel Werkstatt Miniatur'),
        ('Tisch & Stühle', 'Für das Frühstück mit Krümel-Keksen.', 'Wichtel Tisch Stühle Miniatur'),
        ('Mini-Weihnachtsbaum', 'Ein eigener kleiner Baum mit Kugeln.', 'Miniatur Weihnachtsbaum Wichtel'),
        ('Mini-Lebensmittel', 'Brötchen, Plätzchen, Milchflasche – alles winzig.', 'Miniatur Lebensmittel Wichtel'),
    ]),
    ('Licht & Deko', 'Für die Abendstimmung vor der Tür.', [
        ('Mini-Lichterkette', 'Batteriebetrieben und warmweiß.', 'Mini Lichterkette Batterie warmweiß', 'B0BLYQGD2Z'),
        ('Mini-Laterne', 'Eine kleine LED-Laterne neben der Tür.', 'Miniatur Laterne LED Wichtel'),
        ('Kunstschnee', 'Für den verschneiten Vorgarten.', 'Kunstschnee Deko'),
        ('Wichtel-Fußmatte & Zaun', 'Der Eingangsbereich im Kleinformat.', 'Wichtel Zaun Fußmatte Miniatur'),
        ('Mini-Schlitten', 'Für die Ausfahrt am Nikolaustag.', 'Miniatur Schlitten Holz'),
        ('Deko-Moos & Tannenzweige', 'Damit der Vorgarten lebendig aussieht.', 'Deko Moos Tannenzweige künstlich'),
    ]),
    # 13.11. (Toni, Begriffe bei Amazon geprüft)
    ('Themen-Sets: Baustelle, Backstube & Co.', 'Fertige Sets für eine ganze Szene – oder ein Bausatz für lange Bastelabende.', [
        ('Wichtel-Baustelle', 'Mini-Werkzeug, Pylonen und Schubkarre – der Wichtel baut gerade an seiner Tür.', 'Wichteltür Zubehör Baustelle'),
        ('Wichtel-Backstube', 'Nudelholz, Mehlsack und Ausstechformen – für den Tag, an dem der Wichtel Plätzchen backt.', 'Wichtel Backstube Zubehör'),
        ('Miniatur-Ziegelsteine', 'Echte kleine Backsteine für Mauer, Weg oder Kamin vor der Tür.', 'Miniatur Ziegelsteine Modellbau'),
        ('Wichtel-Adventskalender mit Zubehör', '24 kleine Teile – die Wichtelwelt wächst jeden Tag.', 'Wichteltür Adventskalender Zubehör'),
        ('Puppenhaus-Möbel aus Holz', 'Schränke, Betten und Tische im großen Set – für eine richtige Wichtelwohnung.', 'Puppenhaus Möbel Set Holz'),
        ('3D-Holzpuzzle Miniaturhaus', 'Ein Book Nook zum Zusammenstecken – leuchtet im Bücherregal.', 'Book Nook 3D Holzpuzzle'),
        ('Miniaturhaus-Bausatz', 'Detailreiche Mini-Zimmer zum Selbstbauen, z. B. von Rolife – stundenlanger Bastelspaß.', 'Rolife DIY Miniature House'),
        ('Feenhaus für den Garten', 'Wetterfest und mit Solarlicht – der Wichtel wohnt im Beet.', 'Feenhaus Garten Solar'),
    ]),
    ('Post & Briefe', 'Für die Wichtel-Post zwischen Kindern und Wichtel.', [
        ('Wichtel-Briefkasten', 'Ein Mini-Briefkasten an der Tür.', 'Wichtel Briefkasten Miniatur'),
        ('Wichtel-Briefpapier', 'Winzige Briefe und Umschläge.', 'Wichtel Briefpapier Mini'),
        ('Mini-Stempel', 'Ein Wichtel-Stempel für die Antwortbriefe.', 'Wichtel Stempel'),
        ('Lupe', 'Damit die Kinder die winzige Schrift lesen können.', 'Lupe Kinder'),
    ]),
    ('Figuren & Plüsch', 'Der Bewohner selbst – und seine Freunde.', [
        ('Wichtel-Figur', 'Klassisch mit Zipfelmütze und Bart.', 'Wichtel Figur Wichteltür', 'B0BLKHPYQV'),
        ('Wichtel aus Plüsch', 'Zum Kuscheln für die Kleinen.', 'Wichtel Plüsch Kuscheltier'),
        ('Große Wichtel-Figur', 'Ein großer Wichtel als Deko für Flur oder Fensterbank.', 'Wichtel groß Deko stehend'),
        ('Wichtel-Familie', 'Mehrere Figuren – falls der Wichtel Besuch bekommt.', 'Wichtel Figuren Set'),
    ]),
    ('Bücher & Ideen', 'Für Eltern, denen die Streiche ausgehen.', [
        ('Buch mit Wichtel-Streichen', 'Noch mehr Ideen für die 24 Tage.', 'Wichtel Streiche Buch'),
        ('Bilderbuch über Wichtel', 'Zum Vorlesen am ersten Dezember.', 'Wichtel Bilderbuch Kinder'),
        ('Wichtel-Adventskalender', 'Fertige Streiche und Briefe für jeden Tag.', 'Wichtel Adventskalender Streiche'),
    ]),
    ('Basteln & Selbermachen', 'Für alle, die lieber selbst bauen.', [
        ('Bastelfilz', 'Für Mini-Mützen, Fußmatte und Decken.', 'Bastelfilz Set'),
        ('Mini-Leiter aus Holz', 'Damit der Wichtel aufs Regal kommt.', 'Wichtel Leiter Miniatur Holz'),
        ('Holzperlen & Pfeifenputzer', 'Für eigene kleine Wichtel.', 'Holzperlen Pfeifenputzer Basteln'),
        ('Puppenhaus-Werkzeug', 'Mini-Hammer, Säge und Pinsel.', 'Miniatur Werkzeug Puppenhaus'),
    ]),
    ('Für die große Wichtelwelt', 'Wenn es etwas mehr sein darf – oft über 30 €, aber jahrelang im Einsatz.', [
        ('Großes Wichtelhaus mit Licht', 'Mehrere Räume, Beleuchtung und Möbel in einem.', 'Wichtelhaus groß beleuchtet'),
        ('Komplettset Wichtelwelt', 'Tür, Möbel, Deko und Zubehör als großes Set.', 'Wichteltür Set groß Zubehör komplett'),
        ('Leuchtendes Wichteldorf', 'Mehrere Häuschen mit LED für die Fensterbank.', 'Wichteldorf LED Weihnachtsdorf'),
        ('Wichtel-Puppenhaus', 'Ein ganzes Puppenhaus im Wichtel-Stil.', 'Wichtel Puppenhaus Holz'),
        ('Wichtel-Kostüm für Kinder', 'Mütze, Bart und Weste – für den eigenen Auftritt.', 'Wichtel Kostüm Kinder'),
    ]),
]


# Adventskalender-Ideen (/adventskalender-ideen/, 03.11.): (Überschrift, Onni-Sticker, Einleitung, Ideen)
ADVENT = [
    ('Für Kollegen und das Büro', 'daumen', 'Neutral, für jeden Geschmack und mit Platz auf dem Schreibtisch.', [
        ('Tee-Adventskalender', '24 Sorten für die Teepause – der Klassiker fürs Büro.', 'Tee Adventskalender'),
        ('Kaffee-Adventskalender', 'Jeden Morgen eine andere Röstung oder Kapsel.', 'Kaffee Adventskalender'),
        ('Rätsel-Adventskalender', '24 Knobelaufgaben – gut für die Mittagspause im Team.', 'Rätsel Adventskalender Erwachsene'),
        ('Escape-Room-Adventskalender', 'Jeden Tag ein Rätsel, am 24. ist der Fall gelöst.', 'Escape Room Adventskalender'),
        ('Socken-Adventskalender', 'Verrückte Socken für 12 oder 24 Tage – sorgt für Gesprächsstoff.', 'Socken Adventskalender'),
        ('Mini-Pflanzen-Adventskalender', 'Samen und Töpfchen – im Frühling wächst die Erinnerung.', 'Adventskalender Samen Pflanzen'),
    ]),
    ('Für Genießer', 'geschenk', 'Süß, würzig oder heiß – für alle, die gern naschen und kochen.', [
        ('Schokoladen-Adventskalender', 'Mal Pralinen, mal Tafeln: mehr als die Billig-Schoko vom Discounter.', 'Schokolade Adventskalender Premium'),
        ('Gewürz-Adventskalender', '24 Gewürze mit Rezeptideen – für Hobbyköche.', 'Gewürz Adventskalender'),
        ('Fruchtgummi-Adventskalender', 'Bunt, vegan oder sauer – je nach Vorliebe.', 'Fruchtgummi Adventskalender'),
        ('Kakao-Adventskalender', 'Jeden Tag eine andere heiße Schokolade.', 'Trinkschokolade Adventskalender'),
        ('Popcorn- oder Snack-Adventskalender', 'Für Filmabende im Dezember.', 'Snack Adventskalender'),
    ]),
    ('Für Erwachsene und Partner', 'herz', 'Ein bisschen persönlicher – für Freundin, Freund oder die beste Freundin.', [
        ('Beauty-Adventskalender', 'Pflege, Masken und Make-up in Probiergröße.', 'Beauty Adventskalender'),
        ('Puzzle-Adventskalender', 'Jeden Tag ein Teil-Beutel, am Ende ein ganzes Motiv.', 'Puzzle Adventskalender Erwachsene'),
        ('Krimi-Adventskalender', 'Ein Buch mit 24 Kapiteln – jeden Abend ein Stück weiter.', 'Krimi Adventskalender Buch'),
        ('Wellness-Adventskalender', 'Badesalz, Kerzen, Tee – 24 kleine Auszeiten.', 'Wellness Adventskalender'),
        ('Schmuck-Adventskalender', 'Ohrringe, Ketten, Anhänger – oft mit Organizer.', 'Schmuck Adventskalender'),
    ]),
    ('Für Kinder', 'jubel', 'Spielen, forschen und basteln statt nur Schokolade.', [
        ('Bausteine-Adventskalender', 'Jeden Tag eine kleine Figur oder ein Bausatz – am Ende eine ganze Szene.', 'Bausteine Adventskalender Kinder'),
        ('Spielfiguren-Adventskalender', 'Bauernhof, Ritter, Einhorn: zum Weiterspielen nach Weihnachten.', 'Spielfiguren Adventskalender Kinder'),
        ('Experimente-Adventskalender', '24 kleine Versuche für Forscher ab 8.', 'Experimente Adventskalender Kinder'),
        ('Bastel-Adventskalender', 'Jeden Tag ein Bastelprojekt – gut für kalte Nachmittage.', 'Bastel Adventskalender Kinder'),
        ('Adventskalender-Buch', 'Eine Geschichte in 24 Kapiteln zum Vorlesen.', 'Adventskalender Buch Kinder vorlesen'),
        ('Wichtel-Adventskalender', 'Passend zur Wichteltür: Mini-Möbel und Zubehör hinter jedem Türchen.', 'Wichtel Adventskalender Miniatur'),
    ]),
    ('Zum Selbstbefüllen', 'lupe', 'Am persönlichsten: Du entscheidest, was hinter jedem Türchen steckt. Füllideen, Gutscheine und Bastelanleitungen: Adventskalender befüllen.', [
        ('Holz-Adventskalender zum Befüllen', 'Hält viele Jahre – jedes Jahr neu befüllen.', 'Adventskalender Holz zum Befüllen'),
        ('Kraftpapier-Tüten mit Zahlen', 'Günstig, schnell gepackt, an einer Schnur aufgehängt.', 'Adventskalender Tüten Kraftpapier Zahlen'),
        ('Stoffsäckchen', 'Wiederverwendbar und sieht an Zweig oder Leiter schön aus.', 'Adventskalender Stoffsäckchen'),
        ('Adventskalender-Boxen', 'Kleine Schachteln zum Stapeln oder als Häuserzeile.', 'Adventskalender Boxen zum Befüllen'),
        ('Zahlen-Sticker 1–24', 'Für Tüten, Gläser oder Umschläge.', 'Adventskalender Zahlen Sticker'),
        ('Kleine Füllideen', 'Mini-Süßes, Anhänger, Radiergummis – passend für 24 Türchen.', 'Adventskalender Füllung Kleinigkeiten'),
    ]),
]


def advent_page():
    secs, n = [], 0
    for title, st, intro, items in ADVENT:
        n += len(items)
        cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p>{esc(x)}</p>\n  {product_links(*r)}\n</div>' for t, x, *r in items)
        secs.append(f'<h2 class="h-onni">{onni_img(st, "", 56, "h-onni-img")}{esc(title)}</h2>\n<p>{esc(intro)}</p>\n<div class="idea-grid">\n{cards}\n</div>')
    jump = ' · '.join(f'<a href="#ak-{i}">{esc(t)}</a>' for i, (t, *_r) in enumerate(ADVENT))
    secs = [s.replace('<h2 class="h-onni">', f'<h2 class="h-onni" id="ak-{i}">', 1) for i, s in enumerate(secs)]
    secs = [x.replace('Bastelanleitungen: Adventskalender befüllen.', 'Bastelanleitungen: <a href="/adventskalender-befuellen/">Adventskalender befüllen</a>.') for x in secs]
    body = f"""<article>
<h1>Adventskalender-Ideen: {n} Kalender für Kollegen, Erwachsene & Kinder</h1>
{ai_photo('wichtel3d-basteln', 'Plüsch-Wichtel bastelt mit buntem Papier, Bändern und Keksgläsern')}
<p class="lead">Ein Adventskalender macht 24 Tage lang Freude – viel länger als jedes andere Geschenk. Hier findest du {n} Ideen: fertige Kalender fürs Büro, für Genießer, Erwachsene und Kinder, dazu alles, um einen Adventskalender selbst zu befüllen. Wichtig: bis Ende November bestellen, damit er am 1. Dezember hängt.</p>
<p class="chips-line">Direkt zu: {jump}</p>

{chr(10).join(secs)}

<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>

<h2 id="adventskalender-wichteln">Idee: Adventskalender-Wichteln</h2>
<p>Statt eines großen Geschenks zur Bescherung beschenkt ihr euch den ganzen Dezember: Jeder zieht einen Namen und füllt für diese Person einen kleinen Kalender – zum Beispiel 24 Kleinigkeiten für zusammen 15–20 €. Für Büros reichen auch 5 Türchen für die Arbeitstage einer Woche.</p>
<ul>
  <li><b>Früh auslosen:</b> Bis Mitte November, damit genug Zeit zum Sammeln und Packen bleibt.</li>
  <li><b>Budget festlegen:</b> Gesamtbetrag statt pro Türchen – das macht es leichter.</li>
  <li><b>Wunschzettel nutzen:</b> Mit dem <a href="/wunschzettel/">Wichtel-Wunschzettel</a> weiß jeder, was ankommt.</li>
  <li><b>Gemeinsam übergeben:</b> Am 30. November oder beim ersten Treffen im Dezember.</li>
</ul>
{CTA}
<p>Mehr Ideen: <a href="/wichtelgeschenke-unter-10-euro/">Wichtelgeschenke unter 10 €</a> · <a href="/wichtelgeschenke-selber-machen/">Geschenke selber machen</a> · <a href="/wichteltuer/">Wichteltür für Kinder</a> · <a href="/geschenke-generator/">Geschenkfinder</a></p>
</article>"""
    page('/adventskalender-ideen/', f'Adventskalender-Ideen: {n} Kalender für Kollegen & Kinder',
         f'Adventskalender-Ideen 2026: {n} Kalender für Kollegen, Genießer, Erwachsene und Kinder – plus Kalender zum Selbstbefüllen und Tipps fürs Wichteln.',
         body, crumb='Adventskalender-Ideen', playful=True)


def idea_sections(groups, prefix):
    """Abschnitte mit Onni-Sticker an der Überschrift + Sprungleiste (wie Adventskalender-Ideen)."""
    secs, n = [], 0
    for i, (title, st, intro, items) in enumerate(groups):
        n += len(items)
        cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p>{esc(x)}</p>\n  {product_links(*r)}\n</div>' for t, x, *r in items)
        secs.append(f'<h2 class="h-onni" id="{prefix}-{i}">{onni_img(st, "", 56, "h-onni-img")}{esc(title)}</h2>\n<p>{esc(intro)}</p>\n<div class="idea-grid">\n{cards}\n</div>')
    jump = ' · '.join(f'<a href="#{prefix}-{i}">{esc(t)}</a>' for i, (t, *_r) in enumerate(groups))
    return '\n\n'.join(secs), jump, n


DISC_SEARCH = '<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>'


# Kleine Geschenke für Männer (20.11.) – Namen aus gifts.py (Text, Amazon-Suche und Budget kommen von dort)
MAENNER_KLEIN = ['Retro-Süßigkeiten', 'Lustiger Kugelschreiber', 'Stirnlampe', 'Gewürzmischung', 'Lustige Socken',
                 'Bierglas mit Spruch', 'Knobelspiel', 'Gourmet-Schokolade', 'Handyhalterung', 'Trüffelsalz',
                 'Whisky-Steine mit Glas', 'Zauberwürfel']
MAENNER_FAQ = [
    ('Was sind gute kleine Geschenke für Männer?', 'Dinge, die im Alltag benutzt werden: eine Stirnlampe, eine Handyhalterung fürs Auto, Trüffelsalz oder eine besondere Gewürzmischung, gute Schokolade oder ein kniffliges Knobelspiel. Oben findest du 12 kleine Geschenke bis 15 Euro.'),
    ('Welche günstigen Geschenke für Männer gibt es unter 10 Euro?', 'Zum Beispiel Retro-Süßigkeiten, ein lustiger Kugelschreiber, lustige Socken, ein Bierglas mit Spruch, eine Gewürzmischung oder eine Stirnlampe. Mehr Ideen nach Budget gibt es bei den Wichtelgeschenken unter 10 Euro.'),
    ('Was schenkt man einem Mann, der alles hat?', 'Etwas zum Verbrauchen oder Erleben: ein Kaffee- oder Hot-Sauce-Probierset, Feinkost, ein Escape-Spiel für zu Hause oder ein gemeinsamer Ausflug als Gutschein. Verbrauchsgeschenke stehen nicht herum, und Erlebnisse bleiben in Erinnerung.'),
    ('Was schenkt man einem Mann zum Wichteln?', 'Beim Wichteln passt etwas Kleines mit Witz oder Nutzen: Gewürze, besondere Schokolade, lustige Socken oder ein kleines Technik-Helferlein. Wichtig ist, dass alle vorher dasselbe Budget vereinbaren.'),
]


def themen_pages():
    from themen import AK_FUELLEN, AK_GUTSCHEINE, AK_BASTELN, MAENNER, FRAUEN
    # Adventskalender befüllen (Google Trends: Höhepunkt Mitte–Ende November)
    secs, jump, n = idea_sections(AK_FUELLEN, 'akf')
    gut = '\n'.join(f'<li>{esc(g)}</li>' for g in AK_GUTSCHEINE)
    bast = []
    for title, intro, material, steps, note, links in AK_BASTELN:
        mats = ''.join(f'<li>{esc(m)}</li>' for m in material)
        stp = ''.join(f'<li>{esc(x)}</li>' for x in steps)
        lnk = ' · '.join(amazon_link(q, f'{t}*') for t, q in links)
        bast.append(f'''<section class="card diy">
<h3>{esc(title)}</h3>
<p>{esc(intro)}</p>
<p><b>Das brauchst du:</b></p>
<ul>{mats}</ul>
<p><b>So geht's:</b></p>
<ol>{stp}</ol>
<p class="hint">💡 {esc(note)}</p>
<p class="diy-links">Material: {lnk}</p>
</section>''')
    bast = '\n'.join(bast)
    body = f"""<article>
<h1>Adventskalender befüllen: {n} Ideen für Kinder, Erwachsene & Kollegen</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel mit roter Zipfelmütze hält ein Geschenk mit roter Schleife vor dem Weihnachtsbaum')}
<p class="lead">24 Türchen wollen gefüllt werden – und zwar nicht nur mit Schokolade. Hier findest du {n} Füllideen für Kinder, Erwachsene und Kollegen, dazu {len(AK_GUTSCHEINE)} Gutschein-Ideen, die nichts kosten, und das passende Zubehör. Unser Tipp: Mische Kleinigkeiten, Süßes und Gutscheine – so bleibt es bis zum 24. spannend.</p>
<p class="chips-line">Direkt zu: {jump} · <a href="#akf-basteln">Kalender selber basteln</a> · <a href="#akf-gutscheine">Gutscheine</a></p>

{secs}

<h2 id="akf-basteln">Adventskalender selber basteln: {len(AK_BASTELN)} Anleitungen</h2>
<p>Noch keinen Kalender? Diese Varianten gehen schnell und günstig – das Material bekommst du bei Amazon.</p>
{bast}

<h2 id="akf-gutscheine">Gutscheine: Türchen, die nichts kosten</h2>
<p>Schreib sie auf kleine Zettel und rolle sie zusammen – gerade bei Partnern und Familie oft die schönsten Türchen:</p>
<ul class="cols2">
{gut}
</ul>

{DISC_SEARCH}

<h2>So klappt das Befüllen</h2>
<ul>
  <li><b>Budget pro Kalender festlegen</b>, nicht pro Türchen: 24 Füllungen für 20–30 € sind gut machbar, wenn sich Kleinigkeiten, Süßes und Gutscheine abwechseln.</li>
  <li><b>Höhepunkte einplanen:</b> Am 6. (Nikolaus) und am 24. etwas Besonderes, dazwischen Kleinigkeiten.</li>
  <li><b>Früh anfangen:</b> Bis Ende November packen, dann hängt der Kalender rechtzeitig.</li>
  <li><b>Fertig statt selbst gefüllt?</b> Bei den <a href="/adventskalender-ideen/">Adventskalender-Ideen</a> findest du 28 fertige Kalender.</li>
</ul>
<p>Im Team oder in der Familie: Beim <a href="/adventskalender-ideen/#adventskalender-wichteln">Adventskalender-Wichteln</a> lost ihr aus, wer für wen einen Kalender füllt.</p>
{CTA}
</article>"""
    page('/adventskalender-befuellen/', f'Adventskalender befüllen: {n} Ideen für Kinder & Erwachsene',
         f'Adventskalender befüllen: {n} Füllideen für Kinder, Erwachsene und Kollegen, {len(AK_GUTSCHEINE)} Gutschein-Ideen, die nichts kosten, und {len(AK_BASTELN)} Anleitungen zum Selberbasteln.',
         body, crumb='Adventskalender befüllen', playful=True)

    for path, data, who, pron, photo, alt, lead in (
        ('/geschenke-fuer-maenner/', MAENNER, 'Männer', 'ihn', 'wichtel3d-lupe',
         'Plüsch-Wichtel betrachtet ein kleines Geschenk durch eine große Lupe',
         'Socken, Duschgel, Krawatte? Muss nicht sein. Hier findest du {n} Geschenkideen für Männer, die wirklich benutzt werden – vom Grillgewürz über kleine Technik-Helfer bis zum Multitool. Für Partner, Vater, Bruder, Freund oder Kollegen, vieles schon unter 20 €.'),
        ('/geschenke-fuer-frauen/', FRAUEN, 'Frauen', 'sie', 'wichtel3d-feder',
         'Plüsch-Wichtel schreibt mit einer Feder auf eine Pergamentrolle',
         'Mehr als Parfum und Pralinen: Hier findest du {n} Geschenkideen für Frauen – zum Entspannen, Genießen, Kreativsein und Kuscheln. Für Partnerin, Mutter, Schwester, Freundin oder Kollegin, vieles schon unter 20 €.')):
        slug = path.strip('/')
        secs, jump, n = idea_sections(data, slug[:3] + slug[-3:])
        # 20.11.: Google „kleine geschenke für männer“ (Platz 47), „günstige geschenke für männer“ (20) → eigener Abschnitt + Fragen
        klein, extra_ld, faq_m = '', '', ''
        if who == 'Männer':
            from gifts import IDEAS
            by = {i['name']: i for i in IDEAS}
            kl = [by[x] for x in MAENNER_KLEIN]
            n += len(kl)
            cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(i["name"])}</h3>\n  <p class="tags">bis {i["budget"]} €</p>\n  <p>{esc(i["text"])}</p>\n  {amazon_link(i["query"], max_eur=i["budget"])}\n</div>' for i in kl)
            klein = f'<h2 id="klein">Kleine Geschenke für Männer: günstig, bis 15 Euro</h2>\n<p>Zum Wichteln, für den Adventskalender oder als Mitbringsel – kleine Geschenke, die Männer wirklich benutzen:</p>\n<div class="idea-grid">\n{cards}\n</div>'
            jump = '<a href="#klein">Kleine Geschenke</a> · ' + jump
            faq_m = '<h2 id="fragen">Häufige Fragen</h2>\n' + '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in MAENNER_FAQ)
            extra_ld = ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in MAENNER_FAQ]})
        body = f"""<article>
<h1>Geschenke für {who}: {n} Ideen, die wirklich ankommen</h1>
{ai_photo(photo, alt)}
<p class="lead">{esc(lead.format(n=n))}</p>
<p class="chips-line">Direkt zu: {jump}</p>
<p class="hint">Lieber nach Budget und Alter filtern? <a href="/geschenke-generator/">Zum Geschenkfinder mit über 100 Ideen →</a></p>

{klein}

{secs}

{DISC_SEARCH}

<h2>So findest du das passende Geschenk für {pron}</h2>
<ul>
  <li><b>Vom Alltag ausgehen:</b> Was nutzt {pron} jeden Tag – und was davon nervt gerade? Eine bessere Thermoflasche, eine wärmere Decke oder ein funktionierendes Ladekabel sind oft willkommener als ein Deko-Artikel.</li>
  <li><b>Hobby statt Allerweltsgeschenk:</b> Lieber eine Kleinigkeit fürs Hobby als ein teures Standardgeschenk.</li>
  <li><b>Nachfragen erlaubt:</b> Mit unserem <a href="/wunschzettel/">Wunschzettel als Link</a> sammelt ihr Wünsche, ohne dass die Überraschung verloren geht.</li>
</ul>
<p>Wichtelt ihr? Dann helfen die Budgetseiten: <a href="/wichtelgeschenke-unter-10-euro/">unter 10 €</a> · <a href="/wichtelgeschenke-unter-20-euro/">unter 20 €</a> · <a href="/wichtelgeschenke-unter-30-euro/">unter 30 €</a></p>
{faq_m}
{CTA}
</article>"""
        page(path, f'Geschenke für {who}: {n} Ideen, die wirklich ankommen',
             f'Geschenke für {who}: {n} Ideen zu Weihnachten und Geburtstag – Genuss, Wellness, Technik, Kreatives und Gemütliches. Für Partner, Familie, Freunde und Kollegen.',
             body, crumb=f'Geschenke für {who}', playful=True, extra=extra_ld)

    # Nikolaus (05.11.): Werbung aus Onnis Adventskalender (Posts 1.–5.12. verlinken hierher)
    from themen import NIKOLAUS
    secs, jump, n = idea_sections(NIKOLAUS, 'nik')
    body = f"""<article>
<h1>Nikolaus-Geschenke: {n} Ideen für den Stiefel</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel mit roter Zipfelmütze hält ein Geschenk mit roter Schleife vor dem Weihnachtsbaum')}
<p class="lead">Am Abend des 5. Dezember werden die Stiefel geputzt und vor die Tür gestellt – und am Morgen des 6. Dezember liegt etwas darin. Hier findest du {n} Nikolaus-Geschenke, die in den Stiefel passen: für Kinder, für Erwachsene und für Kollegen im Büro, dazu den passenden Stiefel.</p>
<p class="chips-line">Direkt zu: {jump}</p>
<p class="hint">Mehr Ideen nach Budget und Alter: <a href="/geschenke-generator/">Zum Geschenkfinder mit über 100 Ideen →</a></p>

{secs}

{DISC_SEARCH}

<h2>So wird der Nikolaustag schön</h2>
<ul>
  <li><b>Wenig, aber liebevoll:</b> Ein Schoko-Nikolaus, Mandarinen, Nüsse und eine Kleinigkeit reichen. Das große Geschenk kommt an Weihnachten.</li>
  <li><b>Stiefel am Vorabend putzen:</b> Für Kinder gehört das Putzen am 5. Dezember dazu – dann ist die Freude am Morgen umso größer.</li>
  <li><b>Im Büro:</b> Ein kleiner Schoko-Nikolaus auf jedem Schreibtisch ist eine schöne Geste – oder ihr lost aus und <a href="/wichteln-im-buero/">wichtelt im Büro</a>.</li>
  <li><b>Wichteltür zu Hause?</b> Dann kann auch der Wichtel einen Nikolausgruß dalassen – Ideen findest du bei der <a href="/wichteltuer/">Wichteltür</a> und in <a href="/onni-adventskalender/">Onnis Adventskalender</a>.</li>
</ul>
<p>Noch mehr Advent: <a href="/adventskalender-befuellen/">Adventskalender befüllen</a> · <a href="/adventskalender-ideen/">fertige Adventskalender</a> · <a href="/wichtelgeschenke-fuer-kinder/">Wichtelgeschenke für Kinder</a></p>
{CTA}
</article>"""
    page('/nikolaus-geschenke/', f'Nikolaus-Geschenke: {n} Ideen für den Stiefel',
         f'Nikolaus-Geschenke: {n} Ideen für den Stiefel – für Kinder, Erwachsene und Kollegen, dazu Nikolausstiefel zum Befüllen. Kleine Geschenke zum 6. Dezember.',
         body, crumb='Nikolaus-Geschenke', playful=True)


    # Black Friday (Toni 07.11.): 27.11.2026, Cyber Monday 30.11. – Kasten auf der Seite des geheimen Links verlinkt hierher
    from themen import BLACKFRIDAY
    secs, jump, n = idea_sections(BLACKFRIDAY, 'bf')
    deals = 'https://www.amazon.de/deals' + (f'?tag={AMAZON_TAG}' if AMAZON_TAG else '')
    body = f"""<article>
<h1>Black Friday 2026: Wichtelgeschenke im Angebot</h1>
{ai_photo('wichtel3d-geschenk-tisch', 'Plüsch-Wichtel Onni winkt neben einem kleinen Geschenk mit roter Schleife')}
<p class="lead">Wer ohnehin Wichtelgeschenke kaufen muss, kann am Black Friday sparen: Viele Kleinigkeiten, Spiele, Decken und Technik sind in diesen Tagen reduziert. Hier findest du {n} Ideen, die zum Wichteln passen – mit einem Klick zu den aktuellen Angeboten bei Amazon.</p>
<p class="tip">📅 <b>Die Black-Friday-Woche bei Amazon läuft vom 19. bis 30. November 2026.</b> Der Black Friday selbst ist am Freitag, 27. November, der Cyber Monday am 30. November.</p>
<p class="bf-cta"><a class="btn-primary big" href="{esc(deals)}" rel="sponsored nofollow noopener" target="_blank">🏷️ Alle aktuellen Angebote bei Amazon*</a></p>
{PRIME_BOX}
<p class="chips-line">Direkt zu: {jump}</p>

{secs}

{DISC_SEARCH}

{AUDIBLE_BOX}
<h2>So sparst du am Black Friday wirklich</h2>
<ul>
  <li><b>Erst das Budget, dann das Angebot:</b> Ein Schnäppchen über dem Wichtel-Budget ist kein Schnäppchen. Legt das Budget vorher fest – beim <a href="/">Auslosen</a> könnt ihr es gleich mit eintragen.</li>
  <li><b>Streichpreise prüfen:</b> Nicht jeder durchgestrichene Preis ist ein echter Rabatt. Vergleiche kurz, was das Produkt sonst kostet.</li>
  <li><b>Lieferzeit im Blick:</b> Bestell rechtzeitig vor der Bescherung – gerade in der Black-Friday-Woche kann es länger dauern.</li>
  <li><b>Gleich mit erledigen:</b> Geschenkpapier, Anhänger und den <a href="/adventskalender-befuellen/">Adventskalender</a> kannst du direkt mitbestellen.</li>
</ul>
<p>Noch nicht ausgelost, wer wen beschenkt? <a href="/">Jetzt kostenlos auslosen →</a> · Mehr Ideen: <a href="/geschenke-generator/">Geschenkfinder</a> · <a href="/wichtelgeschenke-unter-10-euro/">unter 10 €</a> · <a href="/geschenke-generator/">Geschenke-Generator</a></p>
{CTA}
</article>"""
    page('/black-friday-wichtelgeschenke/', 'Black Friday 2026: Wichtelgeschenke im Angebot',
         f'Black Friday 2026 (27.11.) & Cyber Monday: {n} Wichtelgeschenke, die jetzt oft reduziert sind – Kleinigkeiten unter 10 €, Gemütliches, Technik, Spiele.',
         body, crumb='Black Friday', playful=True)


# /plaetzchen-backen-mit-kindern/ (Toni 13.11.: Keks-Rezept + Amazon-Küchenzubehör; Seite für Eltern, Begriffe bei Amazon geprüft)
BACK_ZUTATEN = ['250 g Mehl', '125 g kalte Butter', '100 g Zucker', '1 Ei', '1 Päckchen Vanillezucker', '1 TL Zimt', '1 Prise Salz']
BACK_SCHRITTE = [
    ('Kneten', 'Alle Zutaten in eine Schüssel geben und zu einem glatten Teig verkneten – erst mit den Knethaken, dann kurz mit den Händen.'),
    ('Kühlen', 'Den Teig zur Kugel formen, in Folie wickeln und 30 Minuten in den Kühlschrank legen. Dann klebt er nicht.'),
    ('Ausrollen', 'Auf etwas Mehl etwa 4 mm dick ausrollen. Mit Abstandsringen am Teigroller wird er überall gleich dick.'),
    ('Ausstechen', 'Sterne, Herzen, Tannen oder Wichtel ausstechen und mit Abstand aufs Blech mit Backpapier legen. Reste wieder zusammenkneten.'),
    ('Backen', 'Bei 180 °C Ober-/Unterhitze (160 °C Umluft) 8–10 Minuten backen, bis die Ränder leicht goldbraun sind.'),
    ('Verzieren', 'Auf dem Gitter ganz abkühlen lassen, dann mit Zuckerguss und Streuseln verzieren.'),
]
BACK_ZUBEHOER = [
    ('Ausstechen & Ausrollen', 'Damit die Plätzchen gleichmäßig werden – und Kinder gut mithelfen können.', [
        ('Ausstecher-Set Weihnachten', 'Sterne, Tannen, Herzen und Schneemänner in einem Set.', 'Ausstecher Set Weihnachten'),
        ('Wichtel-Ausstecher', 'Zipfelmütze und Bart – daraus werden Wichtel-Kekse.', 'Wichtel Ausstecher'),
        ('Teigroller mit Abstandsringen', 'Der Teig wird überall gleich dick, die Plätzchen backen gleichmäßig.', 'Teigroller mit Abstandsringen'),
        ('Plätzchenstempel', 'Muster in den Teig drücken – geht auch mit kleinen Händen.', 'Plätzchenstempel'),
    ]),
    ('Backen & Abkühlen', 'Für sauberes Backen ohne Ankleben.', [
        ('Silikon-Backmatte', 'Wiederverwendbar statt Backpapier – nichts klebt an.', 'Silikon Backmatte'),
        ('Abkühlgitter', 'Damit die Plätzchen von unten nicht weich werden.', 'Abkühlgitter Kuchengitter'),
        ('Digitale Küchenwaage', 'Für genaue Mengen – Kinder lesen gern selbst ab.', 'Küchenwaage digital'),
        ('Handrührgerät', 'Mit Knethaken ist der Teig in zwei Minuten fertig.', 'Handrührgerät'),
    ]),
    ('Verzieren', 'Der schönste Teil für Kinder.', [
        ('Zuckerguss-Stifte', 'Wie Filzstifte – zum Malen direkt auf den Keks.', 'Zuckerguss Stifte'),
        ('Bunte Streusel', 'Weihnachtliche Streusel für Sterne und Tannen.', 'Zuckerstreusel bunt Weihnachten'),
        ('Spritzbeutel mit Tüllen', 'Für feine Linien, Bärte und Mützen-Bommel.', 'Spritzbeutel Set Tüllen'),
        ('Kokosraspeln', 'Werden zum weißen Wichtelbart.', 'Kokosraspeln'),
    ]),
    ('Für kleine Bäcker & zum Verschenken', 'Damit es richtig nach Weihnachtsbäckerei aussieht.', [
        ('Kinder-Backset mit Schürze', 'Schürze und Kochmütze in Kindergröße.', 'Kinder Backset Schürze'),
        ('Plätzchendosen', 'Zum Aufbewahren – oder gefüllt als Geschenk.', 'Plätzchendose Weihnachten'),
    ]),
]
# 14.11. Toni: weitere einfache Rezepte (recherchiert, Mengen/Zeiten an den Originalseiten geprüft; Schritte in eigenen Worten, Quelle verlinkt)
MEHR_REZEPTE = [
    ('Kekse aus nur 3 Zutaten', 'ohne Ei', 'ca. 60 Kekse · 175 °C Ober-/Unterhitze · 10–12 Min. · 30 Min. kühlen',
     ['220 g Weizenmehl', '110 g Zucker', '150 g kalte Butter in kleinen Stücken'],
     'Alles zu einem Teig verkneten (ist er zu krümelig, hilft 1 TL eiskaltes Wasser), zu zwei Kugeln formen und kalt stellen. Dann ausrollen, ausstechen und backen.',
     'Backen macht glücklich (Kathrin Runge)', 'https://www.backenmachtgluecklich.de/rezepte/einfache-kekse-aus-3-zutaten.html'),
    ('Haferflockenkekse', 'ohne Ausrollen', 'ca. 50 Kekse · 200 °C Ober-/Unterhitze · 10–12 Min.',
     ['200 g weiche Butter', '200 g Zucker', '1 Päckchen Vanillezucker', '1 Ei', '250 g Haferflocken', '100 g Mehl', '1 Päckchen Backpulver'],
     'Butter und Zucker verrühren, Vanillezucker und Ei dazu, dann Haferflocken, Mehl und Backpulver unterrühren. Mit zwei Teelöffeln kleine Häufchen mit Abstand aufs Blech setzen – ideal für Kinder, die noch nicht ausstechen mögen.',
     'Chefkoch (ines_m)', 'https://www.chefkoch.de/rezepte/928771198155245/Haferflockenkekse.html'),
    ('Klassische Butterkekse', 'zum Ausstechen', 'ca. 60 Stück · 180 °C (Umluft 160 °C) · 8–10 Min. · 1–2 Std. kühlen',
     ['150 g kalte Butter', '70 g Puderzucker', '1 Päckchen Bourbon-Vanillezucker', '1 Prise Salz', '1 Eigelb (Größe M)', '240 g Mehl'],
     'Butter mit Puderzucker, Vanillezucker, Salz und Eigelb kurz verkneten, dann das Mehl einarbeiten. Gut kühlen, 4 mm dick ausrollen, ausstechen und backen, bis sie zartbraun sind.',
     'essen & trinken', 'https://www.essen-und-trinken.de/rezepte/butterkekse-12094788.html'),
    ('Einfache Lebkuchen-Plätzchen', 'mit Honig', 'ca. 60 Stück · 180 °C Ober-/Unterhitze · 10–15 Min. · 1 Std. kühlen',
     ['110 g Butter', '80 g brauner Zucker', '170 g Honig', '400 g Weizenmehl', '½ TL Natron', '1½ TL Backpulver', '1 EL Lebkuchengewürz', '1 mittelgroßes Ei'],
     'Butter, Zucker und Honig im Topf erwärmen, bis sich der Zucker löst (das macht ein Erwachsener), etwas abkühlen lassen. Mit den trockenen Zutaten und dem Ei verkneten, kühlen, dünn ausrollen und ausstechen.',
     'Backen macht glücklich (Kathrin Runge)', 'https://www.backenmachtgluecklich.de/rezepte/einfache-lebkuchen-plaetzchen-zum-ausstechen.html'),
]


def plaetzchen_page():
    secs, n = [], 0
    for title, intro, items in BACK_ZUBEHOER:
        n += len(items)
        cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p>{esc(x)}</p>\n  {product_links(*r)}\n</div>' for t, x, *r in items)
        secs.append(f'<h3>{esc(title)}</h3>\n<p>{esc(intro)}</p>\n<div class="idea-grid">\n{cards}\n</div>')
    sections = '\n\n'.join(secs)
    zutaten = '\n'.join(f'  <li>{esc(z)}</li>' for z in BACK_ZUTATEN)
    schritte = '\n'.join(f'  <li id="schritt-{i}"><b>{esc(t)}:</b> {esc(x)}</li>' for i, (t, x) in enumerate(BACK_SCHRITTE, 1))
    mehr = '\n'.join(
        f'<h3>{esc(n)} <small>({esc(art)})</small></h3>\n<p><b>{esc(fakt)}</b></p>\n<ul>\n'
        + '\n'.join(f'  <li>{esc(z)}</li>' for z in zut)
        + f'\n</ul>\n<p>{esc(kurz)}</p>\n<p class="tip">Originalrezept mit allen Schritten: <a href="{url}" rel="noopener" target="_blank">{esc(quelle)}</a></p>'
        for n, art, fakt, zut, kurz, quelle, url in MEHR_REZEPTE)
    rezept_ld = {'@context': 'https://schema.org', '@type': 'Recipe', 'name': 'Einfache Butterplätzchen mit Zimt',
                 'description': 'Einfaches Plätzchen-Rezept zum Backen mit Kindern: Butterplätzchen mit Zimt zum Ausstechen und Verzieren.',
                 'recipeYield': 'ca. 40 Plätzchen', 'prepTime': 'PT20M', 'cookTime': 'PT10M', 'totalTime': 'PT60M',
                 'recipeCategory': 'Plätzchen', 'recipeCuisine': 'Deutsch', 'keywords': 'Plätzchen, Ausstechplätzchen, Backen mit Kindern, Weihnachten',
                 'recipeIngredient': BACK_ZUTATEN,
                 'author': ORG,
                 'recipeInstructions': [{'@type': 'HowToStep', 'name': t, 'text': x, 'url': f'{DOMAIN}/plaetzchen-backen-mit-kindern/#schritt-{i}'}
                                        for i, (t, x) in enumerate(BACK_SCHRITTE, 1)],
                 'image': f'{DOMAIN}/fotos/wichtel3d-backstube-800.webp'}
    body = f"""<article>
<h1>Plätzchen backen mit Kindern: einfaches Rezept &amp; Wichtel-Kekse</h1>
{ai_photo('wichtel3d-backstube', 'Plüsch-Wichtel mit Nudelholz am Backtisch, davor ein Blech mit ausgestochenen Plätzchen, Ausstechformen und Streuseln', cls='photo photo-ai hochkant')}
<p class="lead">Butter, Zucker und Zimt – so duftet die Weihnachtsbäckerei. Dieses Rezept für einfache Butterplätzchen gelingt auch mit kleinen Bäckern: kneten, ausstechen, verzieren. Dazu gibt es Wichtel-Kekse mit Zipfelmütze und Tipps, was Kinder schon selbst machen können.</p>

<h2>Rezept: einfache Butterplätzchen mit Zimt</h2>
<p><b>Für etwa 40 Plätzchen · Zubereitung 20 Minuten · Kühlen 30 Minuten · Backen 8–10 Minuten</b></p>
<h3>Zutaten</h3>
<ul>
{zutaten}
</ul>
<h3>So geht's</h3>
<ol>
{schritte}
</ol>
<p class="tip">💡 Der Teig lässt sich gut am Vortag vorbereiten – eingewickelt hält er im Kühlschrank 2 Tage.</p>

<h2>Noch mehr einfache Keksrezepte</h2>
<p>Vier bewährte Rezepte mit wenigen Zutaten – Mengen, Temperatur und Zeiten wie im Original, dort stehen auch alle Schritte ausführlich.</p>
{mehr}

<h2>Wichtel-Kekse: so wird aus dem Plätzchen ein Wichtel</h2>
<ol>
  <li>Dreiecke oder Wichtel-Formen ausstechen und wie oben backen.</li>
  <li>Die Spitze mit rotem Zuckerguss bestreichen – das ist die Zipfelmütze.</li>
  <li>Darunter einen Streifen weißen Zuckerguss und Kokosraspeln aufstreuen – das ist der Bart.</li>
  <li>Dazwischen einen kleinen Punkt als Nase setzen. Fertig ist der Wichtel.</li>
</ol>
<p>Wohnt bei euch ein Wichtel? Dann legt ihm abends einen kleinen Krümel vor die <a href="/wichteltuer/">Wichteltür</a> – Wichtel essen nämlich nur Krümel. Wie das bei Onni aussieht, hört ihr in <a href="/onni-adventskalender/">Onnis Adventskalender</a>.</p>

<h2>Backen mit Kindern: 5 Tipps</h2>
<ul>
  <li><b>Kinder können:</b> Zutaten abwiegen, kneten, ausstechen, verzieren – und natürlich probieren.</li>
  <li><b>Das machen die Großen:</b> Ofen, heißes Blech und Messer.</li>
  <li><b>Kühler Teig</b> klebt weniger – zwischendurch ruhig wieder kurz kalt stellen.</li>
  <li><b>Einfache Formen</b> wie Sterne und Herzen klappen besser als feine Figuren.</li>
  <li><b>Zum Verschenken:</b> Plätzchen in einer Dose sind ein schönes <a href="/wichtelgeschenke-selber-machen/">selbst gemachtes Wichtelgeschenk</a>.</li>
</ul>

<h2>Zubehör für die Weihnachtsbäckerei</h2>
{sections}

<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
{CTA}
</article>"""
    page('/plaetzchen-backen-mit-kindern/', 'Plätzchen backen mit Kindern: einfaches Rezept & Wichtel-Kekse',
         'Einfaches Plätzchen-Rezept zum Backen mit Kindern: Butterplätzchen mit Zimt, Wichtel-Kekse mit Zipfelmütze, Tipps und Zubehör für die Weihnachtsbäckerei.',
         body, extra=ld(rezept_ld), crumb='Plätzchen backen mit Kindern', playful=True)


# /onnis-favoriten/ (Toni 26.12., Plan aus der ChatGPT-Beratung): dauerhafte Seite, Ziel für Bio + Storys. Adresse bleibt,
# Produkte + Einleitung (FAVORITEN_INTRO) je Jahreszeit tauschen; höchstens 9 bis 12 Produkte. Keine Google-Seite (kein SEO-Ausbau).
# (Titel, Onni-Satz, warum es praktisch ist, Amazon-Suchbegriff, Höchstpreis) – Bild + Preis setzt amazon_karten() ein.
FAVORITEN_INTRO = 'Pssst, ich habe mich für euch umgesehen! Das hier sind meine {n} Lieblinge für gemütliche Wintertage.'
FAVORITEN = [
    ('Gemütlichkeit für Zuhause', [
        ('Flauschige Kuscheldecke', 'Darunter findet mich so schnell keiner.', 'Groß genug für den ganzen Abend auf dem Sofa.', 'Fleecedecke kuschelig', None),
        ('Wärmflasche mit Bezug', 'Warme Füße, warmer Bauch, gute Laune.', 'Füllen, einkuscheln, fertig. Ganz ohne Strom.', 'Wärmflasche mit Bezug', None),
        ('Leselampe fürs Buch', 'Nur noch eine Seite. Na gut, zwei.', 'Wird ans Buch geklemmt und stört neben dir niemanden.', 'Leselampe Buch Klemme', None),
        ('Thermobecher', 'Der Kakao bleibt warm, bis ich zu Hause bin.', 'Für unterwegs und für lange Lesestunden.', 'Thermobecher to go', None),
    ]),
    ('Praktische Alltagshelfer', [
        ('Vorratsdose mit Deckel', 'Für die letzten Kekse. Falls welche übrig bleiben.', 'Hält Reste und Gebäck frisch.', 'Vorratsdose', 10),
        ('Beschriftungsgerät', 'Jetzt steht überall drauf, was drin ist. Auch auf meiner Kekskiste.', 'So findest du alle Kisten sofort wieder.', 'Etikettendrucker Handgerät', 30),
        ('Klebestreifen ohne Bohren', 'Zack, hängt! Und kein Loch in der Wand.', 'Für Bilder und Haken.', 'tesa Powerstrips', None),
        ('Lupe mit Licht', 'Damit finde ich sogar den kleinsten Krümel.', 'Für Beipackzettel, Rezepte und Handarbeit.', 'Leselupe LED', 30),
    ]),
    ('Kleine Geschenkefreuden', [
        ('Tee für ruhige Abende', 'Ich halte die Tasse mit beiden Fäustlingen fest.', 'Ein schönes kleines Mitbringsel.', 'Tee Geschenkset Winter', 10),
        ('Handcreme', 'Vom Schneeschippen werden die Hände ganz rau.', 'Klein genug für die Handtasche.', 'Handcreme', 5),
        ('Handwärmer', 'Für alle, die keine Fäustlinge wie ich haben.', 'Klein genug für die Jackentasche.', 'Handwärmer wiederverwendbar', None),
        ('Futterhaus fürs Fenster', 'Psst, nicht bewegen! Da sitzt ein Vogel.', 'So siehst du die Vögel ganz nah, direkt von drinnen.', 'Vogelfutterhaus Fenster Saugnapf', 20),
    ]),
]


def favoriten_page():
    n = sum(len(x) for _, x in FAVORITEN)
    teile = []
    for titel, items in FAVORITEN:
        cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p style="display:block;overflow:visible">„{esc(o)}“<br>{esc(w)}</p>\n  {amazon_link(q, "Bei Amazon ansehen*", mx)}\n</div>'
                          for t, o, w, q, mx in items)
        teile.append(f'<h2>{esc(titel)}</h2>\n<div class="idea-grid">\n{cards}\n</div>')
    sections = '\n\n'.join(teile)
    body = f"""<article>
<h1>Onnis Favoriten</h1>
<p style="text-align:center"><img src="/fotos/onni-finder/onni-daumen.webp" alt="Wichtel Onni mit roter Mütze hält den Daumen hoch" width="200" height="200" decoding="async"></p>
<p class="lead">{esc(FAVORITEN_INTRO.format(n=n))}</p>
<p class="hint"><b>Werbung:</b> Links mit * führen zu Amazon. Kaufst du dort ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich.</p>

{sections}

<p class="bf-cta">Noch etwas anderes auf dem Zettel? <a href="{esc(BESTSELLER_URL)}" rel="sponsored nofollow noopener" target="_blank"><strong>Zu den Amazon-Bestsellern*</strong></a></p>
<p class="disclosure">* Werbelinks. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
</article>"""
    page('/onnis-favoriten/', 'Onnis Favoriten: schöne Fundstücke für Zuhause',
         f'{n} schöne Dinge, ausgesucht von Wichtel Onni: Gemütliches für Zuhause, praktische Alltagshelfer und kleine Geschenke, die Freude machen.',
         body, crumb='Onnis Favoriten', playful=True)


# /kuscheldecke-verschenken/ (Toni 13.11.: „Kekse und Kuscheldecke sind Onnis Liebling“; Begriffe bei Amazon geprüft)
DECKEN = [
    ('Die Klassiker fürs Sofa', 'Weich, warm und groß genug zum Einkuscheln.', [
        ('Flanell-Kuscheldecke', 'Leicht, flauschig und günstig – der Allrounder fürs Sofa.', 'Kuscheldecke Flanell'),
        ('Sherpa-Decke', 'Innen wie ein Teddyfell, außen glatt – besonders warm.', 'Sherpa Decke'),
        ('Grobstrick-Decke', 'Dicke Maschen, sieht auf dem Sofa toll aus.', 'Strickdecke grob'),
        ('Kuscheldecke mit Weihnachtsmotiv', 'Sterne, Tannen oder Rentiere – passt genau in den Advent.', 'Kuscheldecke Weihnachten'),
    ]),
    ('Zum Anziehen', 'Für alle, die beim Fernsehen nicht ständig die Decke hochziehen wollen.', [
        ('Decke mit Ärmeln', 'Die Hände bleiben frei für Tee, Buch und Fernbedienung.', 'Decke mit Ärmeln'),
        ('Tragbare Decke als Hoodie', 'Ein riesiger, weicher Kapuzenpulli – der Lacher bei jeder Bescherung.', 'Tragbare Decke Hoodie'),
    ]),
    ('Für Kinder', 'Kuschelig für Vorlesestunde und Mittagsschlaf.', [
        ('Kinder-Kuscheldecke', 'Kleiner, leicht und in fröhlichen Farben.', 'Kinder Kuscheldecke'),
        ('Kapuzendecke', 'Mit Kapuze und Ärmeln – Kinder lieben es, sich darin einzumummeln.', 'Kapuzendecke Kinder Tier'),
        ('Kuscheldecke mit Namen', 'Personalisiert mit dem Namen – ein Geschenk, das bleibt.', 'Kuscheldecke personalisiert Name'),
    ]),
    ('Wenn es etwas mehr sein darf', 'Für Frostbeulen und alle, die richtig gut schlafen wollen.', [
        ('Heizdecke', 'Wärmt auf Knopfdruck – mit Abschaltautomatik.', 'Heizdecke'),
        ('Gewichtsdecke', 'Schwer und beruhigend – viele schlafen damit besser.', 'Gewichtsdecke'),
    ]),
    ('Fürs ganze Kuschel-Set', 'Zusammen mit der Decke wird daraus ein ganzer gemütlicher Abend.', [
        ('Kuschelsocken', 'Warme Füße gehören dazu.', 'Kuschelsocken'),
        ('Wärmflasche mit Strickbezug', 'Sieht schön aus und wärmt von innen.', 'Wärmflasche Strickbezug'),
    ]),
]


def decken_page():
    secs, n = [], 0
    for title, intro, items in DECKEN:
        n += len(items)
        cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p>{esc(x)}</p>\n  {product_links(*r)}\n</div>' for t, x, *r in items)
        secs.append(f'<h2>{esc(title)}</h2>\n<p>{esc(intro)}</p>\n<div class="idea-grid">\n{cards}\n</div>')
    sections = '\n\n'.join(secs)
    body = f"""<article>
<h1>Kuscheldecke verschenken: die gemütlichsten Decken für Winterabende</h1>
{ai_photo('wichtel3d-kuscheldecke', 'Plüsch-Wichtel in eine rot-grüne Strickdecke mit Rentiermuster gekuschelt, im Sessel vor dem Kaminfeuer', cls='photo photo-ai hochkant')}
<p class="lead">Eine Kuscheldecke ist eines der Geschenke, die wirklich benutzt werden – jeden Abend, den ganzen Winter. Hier findest du {n} Ideen: vom flauschigen Klassiker übers Sofa bis zur Decke mit Ärmeln, dazu Tipps zu Material und Größe.</p>
<p>Auch unser Wichtel Onni liebt zwei Dinge: Kekse und eine warme Decke. Das passende Rezept gibt es beim <a href="/plaetzchen-backen-mit-kindern/">Plätzchen backen mit Kindern</a> – zusammen mit einer Decke ein perfektes Wichtelgeschenk.</p>

<h2>Worauf achten? Kurz erklärt</h2>
<ul>
  <li><b>Material:</b> Flanell und Fleece sind leicht, günstig und schnell trocken. Sherpa ist dicker und wärmer. Baumwolle und Strick sind atmungsaktiver, aber schwerer.</li>
  <li><b>Größe:</b> Für eine Person auf dem Sofa reichen etwa 150 × 200 cm. Für zwei lieber 220 × 240 cm.</li>
  <li><b>Pflege:</b> Am praktischsten sind Decken, die in die Waschmaschine dürfen – das Etikett verrät die Temperatur.</li>
  <li><b>Als Wichtelgeschenk:</b> Einfache Flanelldecken passen oft schon ins Budget von 15–20 €. Schön verpackt mit Schleife – oder zusammengerollt mit Kuschelsocken.</li>
</ul>

{sections}

<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
<p>Mehr gemütliche Ideen: <a href="/wichtelgeschenke-unter-20-euro/">Wichtelgeschenke unter 20 €</a> · <a href="/geschenke-fuer-frauen/">Geschenke für Frauen</a> · <a href="/geschenke-fuer-maenner/">Geschenke für Männer</a></p>
{CTA}
</article>"""
    page('/kuscheldecke-verschenken/', 'Kuscheldecke verschenken: die gemütlichsten Decken für Winterabende',
         f'Kuscheldecke als Geschenk: {n} Ideen von Flanell und Sherpa bis Decke mit Ärmeln, Kinder-Kuscheldecke und Heizdecke – mit Tipps zu Material und Größe.',
         body, crumb='Kuscheldecke verschenken', playful=True)


# /wichteltuer-selber-bauen/ (Toni 13.11.: Werkzeug & Material, Einsteiger/Profi; Begriffe bei Amazon geprüft)
WERKZEUG = [
    ('Für Einsteiger: das reicht für die erste Tür', 'Mit diesen Werkzeugen klappt die erste Wichteltür an einem Nachmittag.', [
        ('Japansäge', 'Zieht statt zu drücken – schneidet dünne Leisten sauber und gerade.', 'Japansäge Feinschnitt'),
        ('Gehrungslade mit Säge', 'Für gerade und 45-Grad-Schnitte, z. B. am Türrahmen.', 'Gehrungslade mit Säge'),
        ('Cutter mit Schneidematte', 'Für Pappe, Balsaholz und Filz – die Matte schont den Tisch.', 'Cuttermesser Schneidematte Set'),
        ('Schleifschwämme', 'Kanten brechen und glätten, damit sich niemand einen Splitter holt.', 'Schleifschwamm Set'),
        ('Nadelfeilen', 'Feine Feilen für Fenster, Rundungen und kleine Kerben.', 'Nadelfeilen Set'),
        ('Holzleim', 'Hält Leisten und Eisstiele dauerhaft zusammen.', 'Holzleim schnell'),
        ('Mini-Schraubzwingen', 'Halten die Teile fest, bis der Leim trocken ist.', 'Mini Schraubzwingen Set'),
        ('Handbohrer', 'Kleine Löcher für Türknauf und Scharniere – ganz ohne Strom.', 'Drillbohrer Handbohrer'),
    ]),
    ('Malen & Gestalten', 'Damit aus Holz eine richtige Wichteltür wird.', [
        ('Feines Pinsel-Set', 'Dünne Spitzen für Fenstersprossen, Holzmaserung und Schrift.', 'Pinsel Set fein Acryl'),
        ('Acrylfarben', 'Deckend, schnell trocken, gut abwaschbar vom Pinsel.', 'Acrylfarben Set'),
        ('Acryl-Klarlack', 'Schützt die bemalte Tür – sie hält viele Jahre.', 'Acryl Klarlack'),
        ('Modellier-Werkzeug', 'Kleine Spachtel und Formhölzer für Masse und Ton.', 'Modellierwerkzeug Set'),
        ('Modelliermasse', 'Lufttrocknend – für Mini-Brote, Pilze oder Wichtelschuhe.', 'Modelliermasse lufttrocknend'),
        ('Nadelfilz-Set', 'Filzwolle und Nadeln für Teppich, Kissen oder einen eigenen Wichtel.', 'Nadelfilz Set Einsteiger'),
    ]),
    ('Material', 'Holz, Beschläge und Deko im Puppenhaus-Format.', [
        ('Dünne Holzplatten', 'Sperrholz oder Balsa in 2 mm – für Tür, Rahmen und Möbel.', 'Balsaholz Platten'),
        ('Holzleisten', 'Für Türrahmen, Zaun und Treppenstufen.', 'Holzleisten Modellbau'),
        ('Eisstiele aus Holz', 'Günstig und vielseitig: Bretter, Zaun, Leiter, Schlitten.', 'Eisstiele Holz'),
        ('Mini-Scharniere', 'Damit die Tür wirklich aufgeht.', 'Miniatur Scharniere'),
        ('Mini-Türknauf', 'Der kleine Knauf macht die Tür erst echt.', 'Miniatur Türknauf Puppenhaus'),
        ('Miniatur-Ziegelsteine', 'Für Mauer, Weg oder Kamin neben der Tür.', 'Miniatur Ziegelsteine Modellbau'),
        ('Gras, Moos & Streu', 'Aus dem Modellbau – für einen echten kleinen Vorgarten.', 'Diorama Zubehör Grasstreu Moos'),
        ('Ablösbare Klebestreifen', 'Die Tür hält an der Fußleiste – ohne Bohren, ohne Spuren.', 'tesa Powerstrips'),
    ]),
    ('Für Profis: wenn es genauer werden soll', 'Für alle, die nach der ersten Tür ein ganzes Wichtelhaus bauen wollen.', [
        ('Pinzetten-Set', 'Winzige Teile greifen und genau platzieren.', 'Pinzetten Set Modellbau'),
        ('Modellbau-Werkzeugset', 'Seitenschneider, Feilen und Messer in einem Set.', 'Modellbau Werkzeug Set'),
        ('Akku-Heißklebestift', 'Klebt in Sekunden, z. B. der Bosch Gluey – handlich wie ein Stift.', 'Bosch Gluey Heißklebestift'),
        ('Brandmal-Set', 'Holzschilder beschriften und Muster in die Tür brennen.', 'Brandmalerei Set'),
        ('Multifunktionswerkzeug', 'Fräsen, schleifen, bohren, polieren – etwa ein Dremel.', 'Dremel Multifunktionswerkzeug'),
        ('Mini-Tischkreissäge', 'Schneidet Leisten millimetergenau, z. B. von Proxxon.', 'Proxxon Tischkreissäge'),
    ]),
]
SELBERBAU_SCHRITTE = [
    ('Zuschneiden', 'Die Tür etwa 7,5 cm breit und 15 cm hoch – ungefähr so groß wie ein Handy – aus 2–3 mm dünnem Holz sägen, dazu schmale Leisten für den Rahmen.'),
    ('Schleifen', 'Alle Kanten glätten – wichtig, wenn Kinder die Tür anfassen.'),
    ('Bemalen', 'Grundfarbe auftragen, trocknen lassen, dann Fenster, Maserung und Name aufmalen.'),
    ('Beschläge', 'Mini-Scharniere und Türknauf mit Handbohrer und Leim anbringen.'),
    ('Dekorieren', 'Fußmatte, Laterne, Moos oder Ziegelweg davor – fertig ist der Eingang.'),
    ('Befestigen', 'Mit ablösbaren Klebestreifen an die Fußleiste – ohne Bohren und ohne Spuren.'),
]


def selberbau_page():
    secs, n = [], 0
    for title, intro, items in WERKZEUG:
        n += len(items)
        cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p>{esc(x)}</p>\n  {product_links(*r)}\n</div>' for t, x, *r in items)
        secs.append(f'<h2>{esc(title)}</h2>\n<p>{esc(intro)}</p>\n<div class="idea-grid">\n{cards}\n</div>')
    sections = '\n\n'.join(secs)
    schritte = '\n'.join(f'  <li><b>{esc(t)}:</b> {esc(x)}</li>' for t, x in SELBERBAU_SCHRITTE)
    body = f"""<article>
<h1>Wichteltür selber bauen: Werkzeug, Material &amp; Anleitung</h1>
{ai_photo('wichtel-tuer-selbstgebaut', 'Selbst gebaute weiße Wichteltür aus Holz mit Rahmen, Scharnieren und kleinem Knauf an der Fußleiste', cls='photo photo-ai hochkant')}
<p class="lead">Eine eigene Wichteltür ist schneller gebaut, als man denkt: ein Nachmittag, ein paar Holzleisten, Farbe – fertig. Hier findest du die Anleitung in 6 Schritten und {n} Ideen für Werkzeug und Material, sortiert für Einsteiger und Profis.</p>
<p>Lieber fertig kaufen? Komplette Türen, Möbel und Deko gibt es beim <a href="/wichtel-zubehoer/">Wichtel-Zubehör</a>. Was der Wichtel dann 24 Tage lang anstellt, steht bei der <a href="/wichteltuer/">Wichteltür mit 24 Streichen</a>.</p>

<h2>Anleitung: Wichteltür in 6 Schritten</h2>
<ol>
{schritte}
</ol>
<p class="tip">💡 <b>Mit Kindern bauen:</b> Sägen und Bohren übernehmen die Großen – Schleifen, Bemalen und Dekorieren schaffen schon Kindergartenkinder.</p>

{sections}

<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
<p class="hint">Sicherheit: Säge, Cutter und Heißkleber gehören in Erwachsenenhand. Miniaturen sind oft verschluckbar – bei Kindern unter 3 Jahren außer Reichweite aufstellen.</p>
{CTA}
</article>"""
    page('/wichteltuer-selber-bauen/', 'Wichteltür selber bauen: Werkzeug, Material & Anleitung',
         f'Wichteltür selber bauen in 6 Schritten: {n} Ideen für Werkzeug und Material – Japansäge, Pinsel, Mini-Scharniere, Holz – für Einsteiger und Profis.',
         body, crumb='Wichteltür selber bauen', playful=True)


# 20.11.: Google Platz 12,6 für „wichtel zubehör“ (75 Aufrufe/Woche, 0 Klicks) → Inhaltsverzeichnis + Fragen (sichtbar + FAQPage)
ZUBEHOER_FAQ = [
    ('Was braucht man für eine Wichteltür?', 'Eine kleine Tür für die Fußleiste reicht für den Anfang. Schön wird es mit ein paar Extras: Fußmatte, Laterne oder Lichterkette, ein Briefkasten für die Wichtel-Post und ein kleines Möbelstück wie Bank oder Bett.'),
    ('Wann stellt man die Wichteltür auf?', 'Meist am Abend vor dem 1. Dezember, damit die Kinder sie morgens entdecken. Manche Familien lassen den Wichtel schon zum 1. Advent einziehen.'),
    ('Welche Größe hat Wichtel-Zubehör?', 'Das meiste Zubehör ist im Puppenhaus-Format, oft im Maßstab 1:12. Eine Wichteltür ist etwa so groß wie ein Handy. Achte beim Kauf darauf, dass Tür und Möbel zueinander passen.'),
    ('Wo bringt man die Wichteltür an?', 'An der Fußleiste oder unten an der Wand, zum Beispiel in Flur, Wohnzimmer oder Kinderzimmer. Mit ablösbaren Klebestreifen hält sie ohne Bohren und lässt sich nach Weihnachten spurlos abnehmen.'),
    ('Wo kauft man Wichtelzubehör?', 'Am größten ist die Auswahl online, zum Beispiel bei Amazon: Dort gibt es Türen, Mini-Möbel, Licht und ganze Themen-Sets im Puppenhaus-Format. Im Advent haben auch Drogerien, Bastelläden und Möbelhäuser kleine Wichtel-Sets. Wer lieber selbst baut, findet Holz, Farbe und Beschläge im Baumarkt.'),
    ('Ist Wichtel-Zubehör für kleine Kinder geeignet?', 'Miniaturen sind oft verschluckbar. Bei Kindern unter 3 Jahren gehört das Zubehör deshalb außer Reichweite, zum Beispiel auf ein Regal statt auf den Boden.'),
]


def zubehoer_anker(title):
    t = title.split(':')[0].lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        t = t.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def zubehoer_page():
    secs = []
    n = 0
    for title, intro, items in ZUBEHOER:
        n += len(items)
        cards = '\n'.join(f'<div class="idea">\n  <h3>{esc(t)}</h3>\n  <p>{esc(x)}</p>\n  {product_links(*r)}\n</div>'
                          for t, x, *r in items)
        secs.append(f'<h2 id="{zubehoer_anker(title)}">{esc(title)}</h2>\n<p>{esc(intro)}</p>\n<div class="idea-grid">\n{cards}\n</div>')
    sections = '\n\n'.join(secs)
    inhalt = '\n'.join(f'  <li><a href="#{zubehoer_anker(t)}">{esc(t.split(":")[0])}</a></li>' for t, *_ in ZUBEHOER)
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in ZUBEHOER_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in ZUBEHOER_FAQ]}
    body = f"""<article>
<h1>Wichtel-Zubehör: {n} Ideen für Wichteltür und Wichtelhaus</h1>
{ai_photo('wichtel3d-tuer', 'Kleine rote Wichteltür in der Fußleiste, aus der ein Plüsch-Wichtel herausschaut')}
<p class="lead">Von der kleinen Tür bis zum leuchtenden Wichteldorf: Hier findest du {n} Ideen für Wichtel-Zubehör (auch Wichtelzubehör geschrieben): Möbel, Licht, Wichtel-Post, Figuren, Bücher und Bastelmaterial. Alles im Puppenhaus-Format, vieles unter 10 €, manches für die ganz große Wichtelwelt.</p>
<p>Noch keinen Plan für die 24 Tage? Den gibt es mit Begrüßungsbrief und Wichtelnamen-Generator auf der Seite <a href="/wichteltuer/">Wichteltür: 24 Streiche</a>. Ausmalbilder und Türschilder zum Ausdrucken findest du bei den <a href="/wichtel-ausmalbilder/">Wichtel-Ausmalbildern</a>. Lieber selbst bauen? Werkzeug, Material und Anleitung gibt es unter <a href="/wichteltuer-selber-bauen/">Wichteltür selber bauen</a>.</p>
<nav class="toc" aria-label="Inhalt"><p><b>Inhalt</b></p><ul>
{inhalt}
  <li><a href="#fragen">Häufige Fragen</a></li>
</ul></nav>

{sections}

<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
<p class="hint">Sicherheit geht vor: Miniaturen sind oft verschluckbar – bei Kindern unter 3 Jahren außer Reichweite aufstellen.</p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}

<h2>Und für die Großen: wichteln!</h2>
<p>Während der Wichtel bei den Kindern Quatsch macht, können die Erwachsenen selbst wichteln: Namen eintragen, auslosen, jeder bekommt seinen geheimen Link – kostenlos und ohne Anmeldung.</p>
{CTA}
</article>"""
    page('/wichtel-zubehoer/', f'Wichtel-Zubehör für die Wichteltür: {n} Ideen, viele unter 10 €',
         f'Neues für die Wichteltür bis Heiligabend: Mini-Möbel, Licht, Wichtel-Post, Essen und Deko. {n} Ideen mit aktuellen Preisen, viele unter 10 Euro.',
         body, crumb='Wichtel-Zubehör', playful=True, extra=ld(faq_ld))


# Eigener Spreadshop (08.11., Toni): wichtellos.myspreadshop.de – Kunde kauft bei sprd.net AG, wir bekommen eine Gutschrift.
# Link = /<Artikel-Pfad>-A<Design-ID>?sellable=<Motiv-ID>-<Produkt>: 31 = Tasse, 6 = Männer T-Shirt (1470 = große Tasse 440 ml).
# Motiv-Bilder fotos/merch/tasse-NN.webp (alt); Produktfotos fotos/merch/shop/ über tools/shop_fotos.py.
SHOP_URL = 'https://wichtellos.myspreadshop.de'
TASSEN = [
    ('Für Gewinner und Glückspilze', [
        (14, 'Wichtel-Champion', 'Für alle, die beim Wichteln jedes Jahr das beste Geschenk erwischen.', 'wichtel-champion-A3283492984258d6f', 'rnj98sqoic1b'),
        (15, 'Wichtel-Legende', 'Seit Jahren dabei, nie ein schlechtes Geschenk gemacht – das verdient eine Tasse.', 'wichtel-legende-A328349280dcff4ac', 'rnj98putdygc'),
        (16, 'Wichtel des Jahres', 'Die Auszeichnung für den Wichtel, der sich am meisten Mühe gegeben hat.', 'wichtel+des+jahres-A32834927c1313192', 'rnj98p9k1t3m'),
        (17, 'Wichtel-König', 'Für den König der Bescherung – mit Mütze statt Krone.', 'wichtel-koenig-A328349292c6c5471', 'rnj98s2c9hf5'),
        (18, 'Wichtel-Königin', 'Für die Königin der Bescherung – mit Mütze statt Krone.', 'wichtel-koenigin-A3283492929305c32', 'rnj98s1fygqa'),
        (21, 'Wichtel-Glückspilz', 'Für alle, die beim Ziehen immer Glück haben.', 'wichtel-glueckspilz-A32834927e9882040', 'rnj98pkqzoe8'),
        (20, 'Wichtel-Trophäe', 'Der Pokal für den Schreibtisch – nur mit Henkel und Kaffee drin.', 'wichtel-trophaee-A3283492907d648e8', 'rnj98rs6tc6g'),
        (19, 'Wichtel-Beute', 'Ehrlich gesagt: Das hier ist die Beute. Und sie ist gut.', 'wichtel-beute-A32834927e7188788', 'rnj98pk2nqfc'),
    ]),
    ('Mit Augenzwinkern', [
        (13, 'Lieber Wichtel, nächstes Jahr bitte einfach Bargeld.', 'Ein Wunsch, den jeder kennt – mit einem Lächeln überreicht.', 'lieber+wichtel+naechstes+jahr+bitte+bargeld-A32834927e6d65860', 'rnj98pk02rmo'),
        (12, 'Ich hab dich lieb. Aber nur, weil ich dich gezogen hab.', 'Für den Menschen, den du beim Wichteln gezogen hast.', 'ich+hab+dich+lieb+weil+ich+dich+gezogen+hab-A3283492924350818', 'rnj98s02721k'),
        (1, 'Ich wurde gewichtelt. Mehr gab’s nicht.', 'Das ehrlichste Wichtelgeschenk: Es sagt, was es ist.', 'ich+wurde+gewichtelt+mehr+gabs+nicht-A32823df501e96a7d', 'rngd3p4excal'),
    ]),
    ('Fürs Büro und fürs Schrottwichteln', [
        (3, 'Bester Wichtel der Abteilung', 'Für Kolleginnen und Kollegen, die beim Büro-Wichteln alles geben.', 'bester+wichtel+der+abteilung-A328249a9cb4e7a0a', 'rnghny0w22oa'),
        (7, 'Ich habe beim Schrottwichteln gewonnen.', 'Endlich ein Schrottwichtel-Gewinn, den man wirklich benutzt.', 'ich+habe+beim+schrottwichteln+gewonnen-A328249ab06ea6efc', 'rngho0ggl8n0'),
        (8, 'Achtung: Schrottwichtel-Geschenk', 'Umtausch ausgeschlossen – passt zu jeder Schrottwichtel-Runde.', 'achtung+schrottwichtel-geschenk-A328249aae6426153', 'rngho07ee6ab'),
    ]),
]


def onni_laden(kampagne, ueberschrift='h2'):
    """„Onni zum Verschenken“: Onni-Produkte wie im Online-Shop – Reiter (nur CSS), je 11 Produkte + Kachel zum Shop."""
    from onni_shop import MOTIVE, PRODUKTE, REITER
    utm = f'utm_source=wichtellos&amp;utm_medium=website&amp;utm_campaign={kampagne}'
    def karte(code):
        m, pt = code.split('-')
        name, pfad, sid = MOTIVE[m]
        typ, preis, farbe = PRODUKTE[pt]
        url = f'{SHOP_URL}/{pfad}?sellable={sid}-{pt}' + (f'&amp;appearance={farbe}' if farbe else '') + '&amp;' + utm
        return (f'<a class="ol-p" href="{url}" target="_blank" rel="noopener"><span class="ol-bild">'
                f'<img src="/fotos/onni-shop/{sid}-{pt}.webp" alt="{esc(typ)} „{esc(name)}“ aus dem WichtelLos-Shop" width="400" height="400" loading="lazy" decoding="async">'
                f'<span class="ol-neu">Neu</span></span><span class="ol-info"><b>{esc(name)}</b><span>{esc(typ)}</span>'
                f'<span class="ol-preis">{preis}<small> inkl. MwSt., zzgl. Versand</small></span><span class="ol-an">Ansehen im Shop →</span></span></a>')
    shop = (f'<a class="ol-p ol-shop" href="{SHOP_URL}/?{utm}" target="_blank" rel="noopener"><span class="ol-shop-i" aria-hidden="true">🎁</span>'
            f'<b>Alle Onni-Geschenke</b><span>Tassen, Taschen, Shirts und Hoodies im WichtelLos-Shop</span><span class="ol-an">Zum Shop →</span></a>')
    radios = ''.join(f'<input type="radio" name="ol-r-{kampagne}" id="ol-{kampagne}-{k}" class="ol-radio ol-r-{k}"{" checked" if i == 0 else ""}>'
                     for i, (k, _, _) in enumerate(REITER))
    tabs = ''.join(f'<label for="ol-{kampagne}-{k}" class="ol-tab ol-t-{k}">{esc(t)}</label>' for k, t, _ in REITER)
    grids = ''.join(f'<div class="ol-grid ol-g-{k}">{"".join(karte(c) for c in codes)}{shop}</div>' for k, _, codes in REITER)
    held = MOTIVE['herz'][2]
    return f'''<section class="onni-laden" id="onni-laden" aria-label="Onni zum Verschenken">
<div class="ol-hero"><div class="ol-hero-text"><{ueberschrift}>Onni zum Verschenken</{ueberschrift}>
<p>Der kleine Wichtel aus dem Wichtelwald, auf Tassen, Taschen und Shirts. Für alle, die Onni jeden Tag sehen wollen.</p>
<a class="ol-cta" href="{SHOP_URL}/?{utm}" target="_blank" rel="noopener">Alle Onni-Geschenke ansehen →</a></div>
<img src="/fotos/onni-shop/{held}-31.webp" alt="Tasse „Onni mit Herz“ aus dem WichtelLos-Shop" width="400" height="400" loading="lazy" decoding="async"></div>
<p class="ol-vorteile"><span>🖨️ Erst nach deiner Bestellung bedruckt</span><span>✨ Neue Onni-Motive</span></p>
{radios}<div class="ol-tabs" role="group" aria-label="Produktart">{tabs}</div>{grids}
<p class="ol-hinweis">Bestellung, Bezahlung und Versand laufen über Spreadshirt (sprd.net AG). Preise Stand 10.12.2026, aktuelle Preise, Lieferzeit und Rückgabe stehen im Shop.</p>
</section>'''


ONNI_REIHE_SEITEN = {'/geschenke-fuer-oma-und-opa/', '/geschenke-fuer-frauen/', '/wichtelgeschenke-fuer-kollegen/',
                     '/nikolaus-geschenke/', '/wichtelgeschenke-unter-30-euro/'}


def onni_reihe(kampagne):
    """Kurze Reihe auf Ratgeber-Seiten: 3 Onni-Tassen + Kachel zum Onni-Laden (Toni 10.12.)."""
    from onni_shop import MOTIVE, PRODUKTE
    utm = f'utm_source=wichtellos&amp;utm_medium=website&amp;utm_campaign={kampagne}'
    typ, preis, _ = PRODUKTE['31']
    karten = ''.join(
        f'<a class="ol-p" href="{SHOP_URL}/{pfad}?sellable={sid}-31&amp;{utm}" target="_blank" rel="noopener"><span class="ol-bild">'
        f'<img src="/fotos/onni-shop/{sid}-31.webp" alt="{typ} „{esc(name)}“ aus dem WichtelLos-Shop" width="400" height="400" loading="lazy" decoding="async"></span>'
        f'<span class="ol-info"><b>{esc(name)}</b><span>{typ}</span><span class="ol-preis">{preis}<small> inkl. MwSt., zzgl. Versand</small></span>'
        f'<span class="ol-an">Ansehen im Shop →</span></span></a>'
        for name, pfad, sid in (MOTIVE['herz'], MOTIVE['keks'], MOTIVE['ulla']))
    return (f'<section class="onni-reihe"><h2>🎁 Von Onni: Tassen aus unserem Shop</h2>'
            f'<p>Der kleine Wichtel aus Onnis Adventskalender als Geschenk, auf Tasse, Beutel oder Shirt.</p>'
            f'<div class="ol-grid ol-reihe">{karten}<a class="ol-p ol-shop" href="/wichtel-tassen/#onni-laden"><span class="ol-shop-i" aria-hidden="true">🎁</span>'
            f'<b>Alle Onni-Geschenke</b><span>Tassen, Taschen, Shirts und Hoodies</span><span class="ol-an">Ansehen →</span></a></div></section>')


def shop_link(slug, mid, produkt, design=None):
    # 12.11.: Spreadshop braucht die Design-ID im Pfad (/<name>-A<Design-ID>?sellable=…), ohne sie kommt 404
    if design and not slug.endswith(f'-A{design}'):
        slug = f'{slug}-A{design}'
    return f'{SHOP_URL}/{slug}?sellable={mid}-{produkt}'


# Reiter der Shop-Seite (Toni 09.11.): je Produktart alle Sprüche als echtes Produktfoto (Daten: shop_daten.py,
# erzeugt von tools/shop_fotos.py). Preise = Shop-Preise 09.11. – bei Preisänderung im Spreadshop hier anpassen.
SHOP_REITER = [('31', '☕', 'Tasse', '19,99 €'), ('1470', '☕', 'Große Tasse', '24,99 €'), ('6', '👕', 'T-Shirt', '29,99 €'),
               ('20', '🧥', 'Hoodie', '49,99 €'), ('897', '🧸', 'Teddy', '29,99 €')]


def tassen_page():
    from shop_daten import SHOP_PRODUKTE
    n = len({k for items in SHOP_PRODUKTE.values() for k, *_ in items})
    # 09.11. Umbau 2 (Toni: „so billig“): grüner Einstieg mit 3 Produktfotos, Reiter mit Preis, Sprüche nach TASSEN-Gruppen,
    # kein Preis je Kachel. Gruppen-Zuordnung über die Design-ID im TASSEN-Artikelpfad (-A<ID>); Rest = „Rund um den Wichtel“.
    gruppen = [(titel.replace(' und fürs ', ' &amp; '), {re.search(r'-A([0-9a-f]{16})$', z[3]).group(1) for z in zeilen})
               for titel, zeilen in TASSEN]
    # 12.11. Umbau 3 (Toni): nach Spruch statt nach Produkt – je Spruch EINE Karte (Bild = Tasse, sonst erstes Produkt),
    # darunter ein Knopf je vorhandenem Produkt mit seinem eigenen Shop-Link. Themen-Überschriften je nur einmal.
    # Gleicher Spruch mit zwei Design-Fassungen (rot-grün auf Tasse/Teddy, normal auf Shirt/Hoodie) = eine Karte.
    ZU_GEWINNERN = {'Wichtel-Gewinner', 'Offizieller Wichtel-Gewinner'}  # Toni 12.11.: ins Thema „Für Gewinner und Glückspilze“
    sprueche = {}
    for pt, sym, lbl, preis in SHOP_REITER:
        for did, pfad, sid, name in SHOP_PRODUKTE.get(pt, []):
            sprueche.setdefault(name, []).append((pt, lbl, preis, did, pfad, sid))
    def thema(name, eintraege):
        if name in ZU_GEWINNERN:
            return gruppen[0][0]
        for titel, ids in gruppen:
            if any(e[3] in ids for e in eintraege):
                return titel
        return 'Rund um den Wichtel'
    # 12.11. Umbau 4 (Toni): Auswahl in 2 Schritten. Alles steht im HTML (SEO), JS schaltet nur um (assets/site.js „ms-wahl“).
    # Schritt 1: Themen-Knöpfe + Spruch-Kacheln (Bild = Tasse, sonst Shirt); bei „Alle“ erst die 8 Favoriten, Rest per „+N weitere“.
    # Schritt 2: je Spruch ein Bereich mit allen Produkten (Bild, Name, Preis, „Ansehen →“); nur der gewählte ist sichtbar.
    FAVORITEN = ['Wichtel-Champion', 'Wichtel-Gewinner', 'Lieber Wichtel, nächstes Jahr bitte Bargeld',
                 'Ich hab dich lieb – weil ich dich gezogen hab', 'Bester Wichtel der Abteilung', 'Achtung: Schrottwichtel-Geschenk',
                 'Ich habe einen Wichtel zu Hause', 'Ich liebe Wichtel – mit Herz']
    START = 'Wichtel-Champion'
    themen = [g[0] for g in gruppen] + ['Rund um den Wichtel']
    sid_slug = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')).strip('-')
    reihe = [n_ for t in themen for n_, e in sprueche.items() if thema(n_, e) == t]
    reihe = [x for x in FAVORITEN if x in reihe] + [x for x in reihe if x not in FAVORITEN]
    themen_kn = ''.join(f'<button type="button" class="ms-thema" data-thema="{"alle" if t is None else sid_slug(t)}" aria-pressed="{"true" if t is None else "false"}">'
                        f'{"Alle" if t is None else t}</button>' for t in [None] + themen)
    kacheln = []
    for name in reihe:
        e = sprueche[name]
        pt, lbl, preis, did, pfad, sid = e[0]
        kacheln.append(f'<button type="button" class="ms-kachel{"" if name in FAVORITEN else " ms-rest"}" data-spruch="{sid_slug(name)}" '
                       f'data-thema="{sid_slug(thema(name, e))}" aria-pressed="{"true" if name == START else "false"}" aria-controls="msp-{sid_slug(name)}">'
                       f'<img src="/fotos/merch/shop/{pt}-{did}.webp" alt="{esc(lbl)} „{esc(name)}“ mit dem WichtelLos-Wichtel" width="400" height="400" loading="lazy" decoding="async">'
                       f'<span>{esc(name)}</span></button>')
    rest = len(reihe) - len([x for x in FAVORITEN if x in reihe])
    kacheln.append(f'<button type="button" class="ms-kachel ms-mehr-k" aria-expanded="false"><b>+{rest}</b><span>weitere Sprüche</span></button>')
    panels = []
    for name in reihe:
        e = sprueche[name]
        karten = ''.join(
            f'<a class="ms-pcard" href="{esc(shop_link(pfad, sid, pt, did))}" target="_blank" rel="noopener">'
            + f'<span class="ms-bild"><img src="/fotos/merch/shop/{pt}-{did}.webp" alt="{esc(lbl)} „{esc(name)}“ mit dem WichtelLos-Wichtel" '
            f'width="400" height="400" loading="lazy" decoding="async"></span><span class="ms-name">{esc(lbl)}</span>'
            f'<span class="ms-preis">{preis}</span>'
            + ('<span class="ms-etikett">Passt ins 20-€-Budget</span>' if pt == '31' else '')
            + '<span class="ms-an">Ansehen →</span></a>'
            for pt, lbl, preis, did, pfad, sid in e)
        panels.append(f'<div class="ms-panel" id="msp-{sid_slug(name)}" data-spruch="{sid_slug(name)}" role="region" aria-label="{esc(name)}"'
                      f'{"" if name == START else " hidden"}><p class="ms-gewaehlt">„{esc(name)}“ gibt es als:</p><div class="ms-pgrid">{karten}</div></div>')
    produkte_html = (f'<section class="ms-wahl" id="ms-wahl" aria-label="Wichtelgeschenk mit Spruch auswählen">'
                     f'<h3 class="ms-schritt">1. Spruch aussuchen</h3><div class="ms-themen" role="group" aria-label="Thema">{themen_kn}</div>'
                     f'<div class="ms-sprueche">{"".join(kacheln)}</div>'
                     f'<h3 class="ms-schritt">2. Produkt wählen</h3>{"".join(panels)}</section>')
    n = len(sprueche)  # 21 Sprüche (rot-grün und normal = ein Spruch)
    hero = ''.join(f'<img src="/fotos/merch/shop/{f}.webp" alt="{a}" width="400" height="400">'
                   for f, a in (('897-32834927e9882040', 'Teddy mit Weihnachtsmütze und Shirt „Wichtel-Glückspilz“ aus dem WichtelLos-Shop'),
                                ('31-3283492984258d6f', 'Wichtel-Tasse „Wichtel-Champion“ aus dem WichtelLos-Shop'),
                                ('6-3283492929305c32', 'T-Shirt „Wichtel-Königin“ aus dem WichtelLos-Shop')))
    body = f"""<article>
{onni_laden('tassen-seite', 'h1')}
<section class="ms-hero">
<div class="ms-hero-text">
<h2>Wichtelgeschenke mit Spruch</h2>
<p>Tassen, Shirts, Hoodies und Teddys mit unserem Wichtel. {n} Sprüche vom „Wichtel-Champion“ bis „Nächstes Jahr bitte Bargeld“.</p>
<p class="ms-hero-kn"><a class="ms-hk-rot" href="#ms-wahl">{n} Sprüche ansehen ↓</a> <a class="ms-hk-rand" href="{SHOP_URL}/" target="_blank" rel="noopener">Direkt zum Shop →</a></p>
<p class="ms-hero-klein">Im Shop auch Pullis, Taschen, Kappen und Kinder-Shirts</p>
</div>
<div class="ms-hero-bilder">{hero}</div>
</section>

{produkte_html}
<a class="ms-alle" href="{SHOP_URL}/" target="_blank" rel="noopener"><span class="ms-mehr-i" aria-hidden="true">🎁</span><span><b>Und noch viel mehr im WichtelLos-Shop</b><br>Pullis, Taschen, Kappen, Kinder-Shirts … alle Produkte ansehen →</span></a>
<p class="hint">Bestellung, Bezahlung und Versand laufen über Spreadshirt (sprd.net AG). Jedes Stück wird erst nach deiner Bestellung bedruckt. Preise, Lieferzeit und Rückgabe stehen im Shop. Mit jedem Kauf unterstützt du WichtelLos.</p>

<h2>Welche Tasse passt zu wem?</h2>
<ul>
  <li><b>Büro-Wichteln:</b> „Bester Wichtel der Abteilung“ oder „Wichtel-Champion“ – beides passt auch, wenn du die Person kaum kennst. Mehr Tipps fürs Team: <a href="/wichteln-im-buero/">Wichteln im Büro</a>.</li>
  <li><b>Schrottwichteln:</b> „Achtung: Schrottwichtel-Geschenk“ ist das einzige Schrottgeschenk, das wirklich benutzt wird. Regeln und Ideen: <a href="/schrottwichteln/">Schrottwichteln</a>.</li>
  <li><b>Familie und Freunde:</b> „Ich hab dich lieb. Aber nur, weil ich dich gezogen hab.“ – frech, aber mit Herz.</li>
  <li><b>Budget:</b> Eine Tasse passt gut in ein Wichtel-Budget von 20 €. Weitere Ideen: <a href="/wichtelgeschenke-unter-20-euro/">Wichtelgeschenke unter 20 €</a>.</li>
</ul>

<h2>Noch nicht ausgelost?</h2>
<p>Erst die Namen, dann die Tasse: Namen eintragen, auslosen, jeder bekommt seinen geheimen Link – kostenlos und ohne Anmeldung.</p>
{CTA}
</article>"""
    page('/wichtel-tassen/', 'Wichtel-Tassen mit Spruch: lustige Wichtelgeschenke & Shirts',
         f'Wichtel-Tassen mit Spruch: {n} lustige Motive – Wichtel-Champion, Schrottwichtel-Geschenk, Bargeld-Wunsch. Auch als T-Shirt, Hoodie und Teddy.',
         body, crumb='Wichtel-Tassen', playful=True)


# Onnis Adventskalender (05.11., Toni): 24 Video-Geschichten ab 1.12. – Seite vorab live, damit Google sie bis Dezember kennt.
# Videos/Texte: marketing/reel/adventskalender/folge-NN/, Geschichten im Content-Projekt. Neue Folge = Titel hier eintragen.
ONNI_FOLGEN = ['Onni zieht ein', 'Onni und das Kuscheltier', 'Onni und der Keks', 'Onnis Waschtag', 'Onni im Sockenkorb', 'Onni und der Nikolaus', 'Ein Lied für Onni', 'Onni und der Spiegel-Wichtel',
               'Onni, der Baumeister', 'Onni und die Mandarinen-Gesichter', 'Onni und das Licht im Kühlschrank', 'Onni und der Nordstern', 'Onni und das Lichterfest', 'Onni im Schuhchaos',
               'Onni und der Wunschzettel', 'Onni hat Schnupfen', 'Onni und die Klopapier-Girlande', 'Onni hält sein Versprechen',
               'Onni und die Mehlwolke', 'Onni packt ein Geschenk ein', 'Eine Feder von Ulla', 'Onni und der Kakao-Bart',
               'Onni sagt allen Gute Nacht', 'Onni fliegt nach Hause']
# YouTube-Links je Folge (Tag: URL), sobald der Kanal steht – Knopf „Auf YouTube ansehen“ erscheint dann automatisch
ONNI_YT = {}
# Türchen, die schon vor ihrem Tag offen sind (Toni 22.11.: Folge 1 als Kostprobe zum Anlocken)
ONNI_VORSCHAU = {1}
# „Für die Großen“ unter dem Video – getrennt von der Geschichte, je nach Tag ein anderes Ziel (Toni 05.11.)
ONNI_GROSS = [(5, '/nikolaus-geschenke/', 'Nikolaus-Geschenke für den Stiefel'),
              (19, '/geschenke-generator/', 'Geschenkideen für Weihnachten und zum Wichteln'),
              (24, '/wichtelgeschenke-unter-10-euro/', 'Schnelle Wichtelgeschenke unter 10 €')]
ONNI_REIHE = [17, 3, 22, 9, 1, 14, 6, 20, 11, 24, 4, 15, 8, 19, 2, 12, 23, 7, 16, 5, 21, 10, 18, 13]
ONNI_SHOP = [
    ('Nikolausstiefel zum Befüllen', 'Aus Filz oder Stoff – am 5. Dezember putzen und vor die Tür stellen.', 'Nikolausstiefel zum Befüllen'),
    ('Wichteltür-Set', 'Damit Onni bei euch einziehen kann: Tür mit Leiter, Briefkasten und Fußmatte.', 'Wichteltür Set', 'B0DK3D8M31'),
    ('Adventskalender zum Befüllen', 'Hält viele Jahre – jedes Jahr neu gefüllt.', 'Adventskalender Holz zum Befüllen'),
    ('Wichtel-Bücher zum Vorlesen', 'Noch mehr Wichtel-Geschichten für die Abende im Advent.', 'Wichtel Buch Kinder Weihnachten'),
]


AK_URL = 'https://wichtellos.de/onni-adventskalender/'
AK_SHARE = f'Onnis Adventskalender: 24 Geschichten vom Wichtel Onni, jeden Tag ein neues Türchen 🎄 {AK_URL}'


def share_row(text, betreff):
    """WhatsApp / E-Mail / Teilen-Knöpfe als reine Links (Toni 06.11.). 'Link teilen' nutzt navigator.share bzw. kopiert (site.js)."""
    wa = 'https://wa.me/?text=' + quote(text, safe='')
    mail = 'mailto:?subject=' + quote(betreff, safe='') + '&body=' + quote(text, safe='')
    return (f'<div class="share-row"><a class="sh-wa" href="{wa}" target="_blank" rel="noopener">{ICONS["whatsapp"]}Per WhatsApp schicken</a>'
            f'<a class="sh-mail" href="{mail}">{ICONS["mail"]}Per E-Mail schicken</a>'
            f'<button type="button" class="sh-copy" data-text="{esc(text)}">{ICONS["link"]}<span>Link teilen</span></button></div>')


def onni_kalender_page():
    doors = []
    for tag in range(1, 25):
        n = f'{tag:02d}'
        has = tag <= len(ONNI_FOLGEN) and (SRC / 'fotos' / 'onni' / f'folge-{n}.mp4').exists()
        titel = ONNI_FOLGEN[tag - 1] if has else ''
        href, label = next((h, l) for bis, h, l in ONNI_GROSS if tag <= bis)
        attrs = f' data-src="/fotos/onni/folge-{n}.mp4" data-poster="/fotos/onni/folge-{n}-poster.webp" data-titel="{esc(titel)}"' if has else ''
        yt = f' data-yt="{esc(ONNI_YT[tag])}"' if tag in ONNI_YT else ''
        if has and tag in ONNI_VORSCHAU:
            yt += ' data-vorschau="1"'
        doors.append(f'<button type="button" class="ak-door" id="tag-{tag}" data-tag="{tag}"{attrs}{yt} data-gross="{href}" data-gross-text="{esc(label)}">'
                     f'<span class="ak-num">{tag}</span><span class="ak-info">{tag}. Dezember</span></button>')
    # Türchen durcheinander wie bei einem echten Adventskalender (Toni 05.11.) – feste Reihenfolge, damit sie sich nicht ändert
    doors = '\n'.join(doors[t - 1] for t in ONNI_REIHE)
    body = f'''<article>
<h1>Onnis Adventskalender: 24 Geschichten vom Wichtel Onni</h1>
{ai_photo('wichtel3d-onni-kekse', 'Plüsch-Wichtel Onni steht unter dem Weihnachtsbaum neben einem Teddy vor einem Teller mit riesigen Keksen')}
<p class="lead">Onni ist der kleine Wichtel, der hinter der Wichteltür wohnt. Jede Nacht im Advent erlebt er ein kleines Abenteuer: Er wäscht seine Wäsche in einer Teetasse, findet Kekse so groß wie Wagenräder und schreibt jeden Abend einen Brief. <b>Ab dem 1. Dezember öffnet sich hier jeden Tag ein Türchen mit einer neuen Geschichte als kurzes Video</b> – kostenlos und ohne Anmeldung.</p>
<p class="tip">🎧 <b>Onni zum Hören:</b> Ab dem 1. Dezember gibt es jede Geschichte zusätzlich als Gute-Nacht-Geschichte zum Hören (ca. 6 Minuten) – zum Einschlafen und für unterwegs, für Kleine und Große. <b>Folge 1 könnt ihr schon jetzt hören:</b> <a href="https://open.spotify.com/show/4SlLvid9eFpSNhi5XHzcTE" rel="noopener" target="_blank">auf Spotify</a> oder <a href="https://music.amazon.de/podcasts/cad99cfb-d856-4dfc-ac25-3b03c2c006ab" rel="noopener" target="_blank">bei Amazon Music</a> (beide kostenlos, auch auf dem iPhone).</p>

<div class="ak-gratis">
<h2>🎁 Folge 1 gratis zum Mitnehmen</h2>
<p>Schon vor dem 1. Dezember zum Reinschnuppern: <b>„Onni zieht ein“</b> als kurzes Video und als Gute-Nacht-Geschichte zum Hören – zum Herunterladen, für unterwegs oder für den Kreativ-Tonie und die Yoto-Box. Türchen 1 im Kalender unten ist schon offen.</p>
<p class="ak-gratis-knoepfe"><a class="btn-primary" href="/fotos/onni/folge-01.mp4" download="Onni-Folge-01-Onni-zieht-ein.mp4">⬇️ Video herunterladen (MP4)</a>
<a class="btn-primary" href="/fotos/onni/onni-folge-01.mp3" download="Onni-Folge-01-Onni-zieht-ein.mp3">🎧 Hörfassung herunterladen (MP3, 6 Min.)</a></p>
<p><b>Mehr hören?</b> Abonniert Onni – dann verpasst ihr ab 1. Dezember kein Türchen:</p>
<p class="ak-folgen-knoepfe"><a class="btn-secondary" href="https://whatsapp.com/channel/0029VbEUIyQ2v1Ivl9hGmF2Z" rel="noopener" target="_blank">{ICONS["whatsapp"]} WhatsApp-Kanal folgen</a>
<a class="btn-secondary" href="https://open.spotify.com/show/4SlLvid9eFpSNhi5XHzcTE" rel="noopener" target="_blank">{ICONS["spotify"]} Auf Spotify folgen</a>
<a class="btn-secondary" href="https://www.youtube.com/@WichtelLos?sub_confirmation=1" rel="noopener" target="_blank">{ICONS["youtube"]} YouTube abonnieren</a>
<a class="btn-secondary" href="https://www.instagram.com/wichtellos/" rel="noopener" target="_blank">{ICONS["instagram"]} Instagram folgen</a></p>
<p class="hint">Video und Stimmen sind mit Hilfe von KI erstellt. Für zu Hause, Kita und Schule kostenlos.</p>
</div>
<p class="tip">📅 Pünktlich wie ein Türchen: Jedes Video erscheint genau an seinem Tag um Mitternacht, Folge 24 an Heiligabend.</p>

<div class="ak-gratis" id="ausdrucken">
<h2>🖨️ Neu: Geschichten zum Ausdrucken und Mitmachen</h2>
<p>Die Geschichten gibt es jetzt auch zum Ausdrucken – als <b>Mitmach-Heft</b>: Statt „Onni“ steht im Text eine Lücke. Dort schreibt ihr den Namen <b>eures eigenen Wichtels</b> hinein – dann ist es seine Geschichte! Zu jedem Türchen gibt es eine Seite zum Vorlesen und ein Bild zum Ausmalen, mit Lochrand für den Ordner.</p>
<p class="ak-gratis-knoepfe"><a class="btn-primary" href="/fotos/onni/wichtel-geschichten-1-7.pdf" target="_blank" rel="noopener">🖨️ Türchen 1–7 herunterladen (PDF, 15 Seiten)</a>
<a class="btn-primary" href="/fotos/onni/wichtel-geschichten-8-14.pdf" target="_blank" rel="noopener">🖨️ Türchen 8–14 herunterladen (PDF, 15 Seiten)</a>
<a class="btn-primary" href="/fotos/onni/wichtel-geschichten-15-21.pdf" target="_blank" rel="noopener">🖨️ Türchen 15–21 herunterladen (PDF, 15 Seiten)</a>
<a class="btn-primary" href="/fotos/onni/wichtel-geschichten-22-24.pdf" target="_blank" rel="noopener">🖨️ Türchen 22–24 herunterladen (PDF, 8 Seiten)</a></p>
<p>🕯️ <b>Alle vier Hefte sind da:</b> Mit Türchen 22 bis 24 ist das Mitmach-Buch komplett. Viel Freude beim Vorlesen und Ausmalen!</p>
<p class="hint">Text und Bilder sind mit Hilfe von KI erstellt. Für zu Hause, Kita und Schule kostenlos.</p>
</div>

<details class="ak-folgen"><summary class="btn-primary">🔔 Keine Folge verpassen</summary>
<p>Folge Onni – dann bekommst du jede neue Geschichte mit:</p>
<p class="ak-folgen-knoepfe"><a class="btn-secondary" href="https://whatsapp.com/channel/0029VbEUIyQ2v1Ivl9hGmF2Z" rel="noopener" target="_blank">{ICONS["whatsapp"]} WhatsApp-Kanal folgen</a>
<a class="btn-secondary" href="https://www.instagram.com/wichtellos/" rel="noopener" target="_blank">{ICONS["instagram"]} Instagram folgen</a>
<a class="btn-secondary" href="https://www.tiktok.com/@wichtellos" rel="noopener" target="_blank">{ICONS["tiktok"]} TikTok folgen</a>
<a class="btn-secondary" href="https://www.youtube.com/@WichtelLos?sub_confirmation=1" rel="noopener" target="_blank">{ICONS["youtube"]} YouTube abonnieren</a>
<a class="btn-secondary" href="https://open.spotify.com/show/4SlLvid9eFpSNhi5XHzcTE" rel="noopener" target="_blank">{ICONS["spotify"]} Auf Spotify folgen</a>
<a class="btn-secondary" href="https://music.amazon.de/podcasts/cad99cfb-d856-4dfc-ac25-3b03c2c006ab" rel="noopener" target="_blank">🎧 Bei Amazon Music folgen</a></p>
</details>

<h2 id="kalender">Die 24 Türchen</h2>
<p>Jedes Türchen öffnet sich um Mitternacht an seinem Tag. Tippe auf ein offenes Türchen, dann startet die Geschichte.</p>
<div class="ak-grid" data-ak-jahr="2026">
{doors}
</div>
<p class="ak-msg" role="status" aria-live="polite"></p>
<section class="ak-player" id="ak-player" hidden>
  <h3 class="ak-titel"></h3>
  <video controls playsinline preload="none" width="540" height="960"></video>
  <p class="ak-links"></p>
  <div class="share-row ak-share"></div>
</section>
<h3>Onnis Adventskalender weiterschicken</h3>
<p>Kennst du jemanden, der sich über Onni freut? <b>🎁 <a href="/onni-verschenken/">Onni verschenken</a></b> – mit fertigem Text, der Empfänger wählt nur noch seinen Lieblingsplatz (Browser, Spotify, YouTube, Tonie …). Oder direkt weiterschicken:</p>
{share_row(AK_SHARE, 'Onnis Adventskalender 🎄')}
<p class="follow-row">Folge Onni, dann verpasst du keine Folge:<br>
    {social_links()}</p>

<h2 id="was-ist-ein-wichtel">Was ist eigentlich ein Wichtel?</h2>
<p>Hier erfährst du, wie ein Wichtel aussieht, wo er wohnt und was er nachts macht, wenn alle schlafen.</p>
{video_block(VIDEO_KINDER)}
{erkl_box('kind', link=False)}
<p class="erkl-gross-link">Mehr dazu: <a href="/woher-kommt-wichteln/">Wichtel &amp; Julklapp – Video und Geschichte (3 Min.)</a></p>

<h2 id="so-gehts">So funktioniert Onnis Adventskalender</h2>
<ul>
  <li><b>Jeden Abend eine Folge:</b> etwa anderthalb Minuten, mit Bildern, Erzählstimme und kleinen Geräuschen – genau richtig vor dem Schlafengehen.</li>
  <li><b>Ruhiges Ende:</b> Jede Geschichte endet mit Onnis „Gute Nacht. Bis morgen.“ – keine Spannung, die wach hält.</li>
  <li><b>Passt zur Wichteltür:</b> Onni wohnt hinter der Wichteltür – die Geschichten erzählen, was er nachts erlebt.</li>
</ul>

<h2 id="vorbereiten">Damit Onni auch bei euch einziehen kann</h2>
<p>Onni wohnt hinter einer kleinen Tür – damit könnt ihr euch schon vor dem 1. Dezember ausrüsten:</p>
<ul>
  <li><a href="/wichteltuer/">Wichteltür</a> – so stellt ihr Onnis Tür bei euch auf</li>
  <li><a href="/wichtel-zubehoer/">Wichtel-Zubehör</a> – Möbel, Lichterkette und Kleinigkeiten für seine Tür</li>
  <li><a href="/wichtel-ausmalbuch/">Ausmalbuch zu allen 24 Türchen</a> – für jede Folge eine Ausmalseite, kostenlos als PDF</li>
  <li><a href="/wichtel-ausmalbilder/">Ausmalbilder und Sticker mit Onni</a> – zum Ausmalen während der Folge</li>
  <li><a href="/wichteltuer/#wichtelname">Wichtelname-Generator</a> – falls euer eigener Wichtel einen Namen bekommen soll</li>
  <li><a href="/wichtel-abschied/">Wichtel-Abschied</a> – Abschiedsbrief und Ideen, wenn Onni an Heiligabend nach Hause zieht</li>
</ul>
<div class="briefe-box briefe-onni">
  <a href="/wichteltuer/#briefe"><img src="/fotos/onni/onni-briefe-24-480.webp" width="480" height="679" alt="Titelseite „24 Briefe von Onni“ mit dem Wichtel Onni, der ein Geschenk hochhält" loading="lazy" decoding="async"></a>
  <div>
    <h3>📬 Noch mehr Geschichten von Onni – für euer Zuhause</h3>
    <p><b>24 Briefe von Onni zum Ausdrucken:</b> Jeden Morgen liegt ein neuer Brief vor der Wichteltür – kleine Geschichten, die Onni selbst schreibt.</p>
    <p>Und ab 1. Dezember erzählt Onni hier jeden Abend eine neue Geschichte als Video.</p>
    <p><a class="btn-primary" href="/fotos/onni/onni-briefe-24.pdf" target="_blank" rel="noopener">🖨️ 24 Briefe kostenlos herunterladen (PDF)</a></p>
  </div>
</div>

<h2>Du suchst noch Geschenke?</h2>
<p class="hint">Hier geht's direkt zu den Ideen: <a href="/nikolaus-geschenke/">Nikolaus-Geschenke</a> · <a href="/adventskalender-befuellen/">Adventskalender befüllen</a> · <a href="/wichtelgeschenke-fuer-kinder/">Geschenke für Kinder</a> · <a href="/geschenke-generator/">Geschenkfinder mit über 100 Ideen</a></p>
<p class="hint">Geschichten, Bilder und Erzählstimme sind mit Hilfe von KI entstanden.</p>
</article>'''
    page('/onni-adventskalender/', 'Onnis Adventskalender: 24 Geschichten vom Wichtel Onni',
         'Onnis Adventskalender: Ab 1. Dezember jeden Tag ein Türchen mit einer kurzen Wichtel-Geschichte als Video – kostenlos, ohne Anmeldung, passend zur Wichteltür.',
         body, crumb='Onnis Adventskalender', playful=True)


def door_page():
    plan = '\n'.join(f'<li><b>{i}. Dezember – {esc(t)}:</b> {esc(x)}</li>' for i, (t, x) in enumerate(DOOR_PLAN, 1))
    shop = '\n'.join(f'''<div class="idea">
  <h3>{esc(t)}</h3>
  <p>{esc(x)}</p>
  {product_links(*r)}
</div>''' for t, x, *r in DOOR_SHOP)
    body = f'''<article>
<h1>Wichteltür: Ideen, 24 Streiche und Zubehör</h1>
{ai_photo('wichtel3d-tuer', 'Kleine rote Wichteltür in der Fußleiste, aus der ein Plüsch-Wichtel herausschaut, davor Mehl-Fußspuren')}
<p class="lead">Ab dem 1. Dezember zieht ein Wichtel ein: Eine kleine Tür an der Fußleiste, jede Nacht ein neuer Streich – und am Morgen große Augen. Hier findest du, wie du die Wichteltür startest, einen fertigen Plan für alle 24 Tage, einen Begrüßungsbrief und das passende Zubehör.</p>
<nav class="chips jump no-print" aria-label="Auf dieser Seite">
  <a href="#briefe">📬 24 Briefe (PDF)</a>
  <a href="#vorlagen">🖨️ Druckvorlagen</a>
  <a href="#wichtelname">🏷️ Wichtelname</a>
  <a href="#streiche">😜 24 Streiche</a>
  <a href="#zubehoer">🛒 Zubehör</a>
</nav>

<h2>Was ist eine Wichteltür?</h2>
<p>Die Wichteltür ist ein Adventsbrauch aus Skandinavien, der bei uns seit einigen Jahren immer beliebter wird. Eine Miniatur-Tür wird an die Wand oder Fußleiste gestellt – dahinter wohnt im Advent ein Wichtel. Er bleibt unsichtbar, schreibt Briefe, stellt nachts kleinen Unfug an und verabschiedet sich an Heiligabend wieder. Mit dem <a href="/">Wichteln unter Erwachsenen</a> hat das wenig zu tun, aber beides lebt vom selben Zauber: Jemand tut heimlich etwas Schönes.</p>
{erkl_box('kind')}

<h2>So startest du</h2>
<ol>
  <li><b>Platz wählen:</b> Eine ruhige Ecke an der Fußleiste, gut sichtbar für die Kinder, aber nicht im Weg.</li>
  <li><b>Einzug vorbereiten:</b> Am Abend des 30. November die Tür aufstellen, Fußspuren aus Puderzucker streuen und den Begrüßungsbrief davorlegen.</li>
  <li><b>Regeln erzählen:</b> Viele Familien erzählen, dass der Wichtel nur nachts aktiv ist und seine Tür nicht geöffnet werden darf – so bleibt das Geheimnis gewahrt.</li>
  <li><b>Jeden Abend 5 Minuten:</b> Mit dem Plan unten musst du nicht täglich neu überlegen.</li>
</ol>

<h2 id="wichtelname">Wie heißt dein Wichtel?</h2>
{namegen_html()}

<h2>Der Begrüßungsbrief</h2>
<blockquote class="letter">
<p>Hallo, ihr Lieben!</p>
<p>Ich bin <span class="letter-name">[Name]</span>, euer Wichtel. Ich bin heute Nacht bei euch eingezogen, weil es hier so gemütlich ist. Bis Weihnachten wohne ich hinter meiner kleinen Tür. Ihr werdet mich nie sehen, aber ihr werdet merken, dass ich da bin – ich habe nämlich viel Quatsch im Kopf!</p>
<p>Wenn ihr mir schreiben wollt, legt einen Brief vor meine Tür. Ich antworte, so oft ich kann.</p>
<p>Euer Wichtel 🧡</p>
</blockquote>
<p class="hint">Tipp: Mit winziger Schrift oder am Computer in kleiner Schrift schreiben, auf ein kleines Stück Papier – das wirkt echt. Weitere Reime findest du bei den <a href="/wichtelgedichte/">Wichtelgedichten</a>.</p>

<h2 id="briefe">24 Briefe von Onni: jeden Tag Wichtelpost</h2>
<div class="briefe-box">
  <a href="/fotos/onni/onni-briefe-24.pdf" target="_blank" rel="noopener"><img src="/fotos/onni/onni-briefe-24-480.webp" width="480" height="679" alt="Titelseite „24 Briefe von Onni“ mit dem Wichtel Onni, der ein Geschenk hochhält" loading="lazy" decoding="async"></a>
  <div>
    <p>Vom 1. bis 24. Dezember findet euer Kind jeden Morgen einen Brief von Onni vor der Wichteltür: Er zieht ein, vertauscht Socken, probiert einen Keks, feiert Nikolaus und Lucia, schickt Rätsel und Geheimbotschaften – und verabschiedet sich an Heiligabend.</p>
    <ul>
      <li><b>24 Briefe</b> in A5, je 2 pro A4-Seite – mit Platz für den Namen eures Kindes</li>
      <li><b>„Liebe Eltern“</b> mit Onnis Steckbrief zum Ausfüllen (Spitzname, Lieblingskekse …)</li>
      <li><b>Vorbereitungsliste</b>: was ihr am Abend vorher hinlegt – an manchen Tagen gar nichts</li>
      <li><b>Bonus</b>: 5 Türschilder wie „Hier wohnt Onni“ und „Psst! Onni schläft“</li>
    </ul>
    <p><a class="btn-primary" href="/fotos/onni/onni-briefe-24.pdf" target="_blank" rel="noopener">🖨️ Alle 24 Briefe als PDF – kostenlos</a></p>
    <p class="hint">16 Seiten A4, für den privaten Gebrauch. Grafiken mit KI-Unterstützung erstellt.</p>
    <p>Noch mehr von Onni: Ab 1. Dezember erzählt er jeden Abend eine neue Geschichte im <a href="/onni-adventskalender/">Onni-Adventskalender →</a></p>
  </div>
</div>
{KOFI_LINE}

<h2 id="vorlagen">Druckvorlagen für die Wichteltür</h2>
<p>Fertig zum Ausdrucken – mit Onni, unserem Wichtel. Den Namen eures Wichtels tragt ihr selbst ein. Die Briefe sind klein (4 pro Seite), damit sie nach echter Wichtelpost aussehen.</p>
<div class="ausmal-grid druck-grid">
{"".join(druck_card(n, t, 679, f"Vorschau: {t}") for n, t in DRUCK_TUER)}
</div>
<p>Zum Ausmalen gibt es außerdem <a href="/wichtel-ausmalbilder/">6 Wichtel-Ausmalbilder</a> – eines davon mit Onni an der Wichteltür.</p>

<h2 id="streiche">24 Wichtel-Streiche: der Plan für den Advent</h2>
<p>Für jeden Tag eine Idee – vom Einzug am 1. Dezember bis zum <a href="/wichtel-abschied/">Abschied an Heiligabend</a>. Die meisten dauern abends nur 5 Minuten.</p>
<p><button type="button" class="btn-secondary" data-print>🖨️ Plan drucken</button></p>
<details class="plan-details print-open">
<summary>📋 Alle 24 Streiche anzeigen</summary>
<ol class="door-plan">
{plan}
</ol>
</details>
<p class="hint">Sicherheit geht vor: Bei kleinen Kindern keine verschluckbaren Kleinteile verwenden, Fäden nicht in Stolperhöhe spannen und Lebensmittelfarbe nur tropfenweise nehmen.</p>

<h2 id="zubehoer">Zubehör für die Wichteltür</h2>
<div class="idea-grid">
{shop}
</div>
<p><b>Noch mehr Ideen:</b> Möbel, Licht, Wichtel-Post bis zum leuchtenden Wichteldorf findest du beim <a href="/wichtel-zubehoer/">Wichtel-Zubehör</a>. Fertige Kalender für Kinder und Erwachsene: <a href="/adventskalender-ideen/">Adventskalender-Ideen</a>.</p>
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>

<h2>Und für die Großen: Wichteln in der Familie</h2>
<p>Während der Wichtel bei den Kindern Quatsch macht, können die Erwachsenen selbst wichteln: Namen eintragen, auslosen, jeder bekommt seinen geheimen Link – kostenlos und ohne Anmeldung.</p>
{CTA}
<p>Passende Geschenke für Kinder: <a href="/wichtelgeschenke-fuer-kinder/">Wichtelgeschenke für Kinder</a> · In Kita und Schule: <a href="/wichteln-schule-kita/">Wichteln in Schule und Kita</a></p>
</article>'''
    page('/wichteltuer/', 'Wichteltür: Ideen, 24 Streiche & Zubehör für den Advent',
         'Wichteltür für Kinder: So startest du, Begrüßungsbrief zum Abschreiben, ein fertiger Plan mit 24 Wichtel-Streichen für den Advent und das passende Zubehör.', body,
         crumb='Wichteltür', mascot='geschenk', playful=True)


# Vergleichsseite (20.11., Toni „2–6“): Bing 3 Monate „wichtel-o-mat“ 1.200 Aufrufe Platz 7, 0 Klicks; dazu „wichtelator“,
# „wichtel omat“, „wichtelomat alternative“. Nur Fakten von den Seiten der Anbieter (abgerufen 20.11.2026:
# wichtel-o-mat.de Startseite, /pages/howto, /pages/faq, /pages/privacy; wichtelator.de Startseite (FAQ), /privacy, /imprint).
# Sachlich bleiben (vergleichende Werbung § 6 UWG): nichts abwerten, nichts raten; vor jeder Saison neu prüfen.
VERGLEICH_STAND = '20. November 2026'
VERGLEICH = [  # (Merkmal, WichtelLos, Wichtel-o-mat, Wichtelator)
    ('Konto für den Organisator', 'Nein', 'Ja – Name und E-Mail-Adresse, Login mit Kennwort', 'Zum Erstellen einer Gruppe führt die Seite zur Registrierung'),
    ('E-Mail-Adressen der Teilnehmer', 'Nicht nötig', 'Ja, jeder mit eigener E-Mail-Adresse', 'Nicht nötig für Gäste'),
    ('So kommt das Los an', 'Eigener geheimer Link – per WhatsApp, E-Mail oder als QR-Code auf Papier', 'Per E-Mail mit persönlichem Link', 'Persönlicher Login-Link, z. B. per WhatsApp, E-Mail oder Telegram'),
    ('Ausschlüsse (z. B. Paare)', 'Ja', 'Ja, eine Ausnahme pro Person', 'Ja, jeder kann „Sperren“ setzen'),
    ('Wünsche', 'Tipp pro Person beim Auslosen + Wunschzettel als Link', 'Wunschzettel', 'Wunschlisten in der Gruppe'),
    ('Lose zum Ausdrucken', 'Ja, mit QR-Code oder Namen (für Kinder ohne Handy)', 'Nicht angegeben', 'Nicht angegeben'),
    ('Wo die Daten liegen', 'Nur im Link und im eigenen Browser, kein Server-Speicher', 'Beim Anbieter, Löschung laut FAQ nach Ablauf der Aktion', 'Beim Anbieter (Gruppe mit Login)'),
    ('Kosten', 'Kostenlos', 'Kostenlos', 'Kostenlos'),
    ('Werbung / Messung laut Datenschutzerklärung', 'Amazon-Partnerlinks, keine Cookies, kein Tracking', 'Google-Werbung, Google Analytics', 'Amazon-Partnerlinks, Reichweitenmessung mit Matomo ohne Cookies'),
]
VERGLEICH_FAQ = [
    ('Gibt es eine Alternative zum Wichtel-o-mat ohne Anmeldung?', 'Ja. Bei WichtelLos braucht weder der Organisator noch die Teilnehmer ein Konto oder eine E-Mail-Adresse. Namen eintragen, auslosen, jeder bekommt seinen eigenen geheimen Link.'),
    ('Welcher Wichtel-Generator braucht keine E-Mail-Adressen?', 'WichtelLos braucht gar keine E-Mail-Adressen, beim Wichtelator brauchen Gäste laut Anbieter keine. Beim Wichtel-o-mat gibt jeder Teilnehmer eine E-Mail-Adresse an, weil das Los per E-Mail verschickt wird.'),
    ('Ist der Wichtel-o-mat kostenlos?', 'Laut Anbieter ja, er ist kostenlos. Er finanziert sich nach eigenen Angaben über Werbung. Dasselbe gilt für WichtelLos und den Wichtelator: alle drei kosten nichts.'),
    ('Wann passt ein Dienst mit Konto besser?', 'Wenn ihr alles an einem Ort verwalten wollt – etwa Wunschlisten, die alle in der Gruppe pflegen, oder Lose per E-Mail. Wer dagegen schnell und ohne Daten auslosen möchte, ist mit einem Link-Generator wie WichtelLos schneller.'),
    ('Kann ich mit WichtelLos auch ohne Handy wichteln?', 'Ja. Nach dem Auslosen druckt ihr Wichtel-Lose aus: außen der Name, innen ein QR-Code oder – für Kinder ohne Handy – direkt der Name der Person, die beschenkt wird.'),
]


def vergleich_page():
    kopf = '<tr><th>Merkmal</th><th>WichtelLos</th><th>Wichtel-o-mat</th><th>Wichtelator</th></tr>'
    zeilen = '\n'.join(f'<tr><th scope="row">{esc(m)}</th><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>' for m, a, b, c in VERGLEICH)
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in VERGLEICH_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in VERGLEICH_FAQ]}
    body = f'''<article>
<h1>Wichtel-Generatoren im Vergleich: Wichtel-o-mat, Wichtelator &amp; WichtelLos</h1>
<p class="lead">Ihr sucht den Wichtel-o-mat oder eine Alternative? Alle drei bekannten deutschen Wichtel-Generatoren sind kostenlos – sie unterscheiden sich aber darin, ob ihr euch anmelden müsst, ob E-Mail-Adressen nötig sind und wie das Los bei jedem ankommt. Hier der Vergleich auf einen Blick.</p>
<p class="hint">Angaben laut den Websites der Anbieter, Stand: {VERGLEICH_STAND}. WichtelLos ist unser eigenes Angebot – wir haben keine Verbindung zu den anderen Diensten. Die Namen sind Marken ihrer Inhaber.</p>

<h2 id="tabelle">Der Vergleich</h2>
<p class="hint">Auf dem Handy die Tabelle zur Seite wischen.</p>
<div class="vergleich-wrap"><table class="vergleich">
<thead>{kopf}</thead>
<tbody>
{zeilen}
</tbody>
</table></div>

<h2>Welcher Wichtel-Generator passt zu euch?</h2>
<ul>
  <li><b>Schnell und ohne Daten:</b> Ihr wollt in einer Minute auslosen, ohne Konto und ohne E-Mail-Adressen zu sammeln – zum Beispiel in einer WhatsApp-Gruppe. Dann passt <a href="/">WichtelLos</a>.</li>
  <li><b>Alles per E-Mail:</b> Alle in der Gruppe nutzen E-Mail, und der Organisator möchte ein Konto mit Übersicht. Dann passt ein Dienst wie der Wichtel-o-mat.</li>
  <li><b>Gruppe mit Wunschlisten:</b> Ihr wollt Wunschlisten gemeinsam in einer Gruppe pflegen. Das bietet der Wichtelator.</li>
  <li><b>Schule, Kita, Verein:</b> Nicht jeder hat ein Handy? Bei WichtelLos gibt es <a href="/wichteln-schule-kita/">Lose zum Ausdrucken</a> – auch mit dem Namen im Klartext für Kinder.</li>
</ul>

<h2>So funktioniert WichtelLos</h2>
<ol>
  <li>Namen eintragen, auf Wunsch Budget, Datum, Ausschlüsse und einen 💡 Tipp pro Person.</li>
  <li>Auslosen – jede Person bekommt einen eigenen geheimen Link.</li>
  <li>Links per WhatsApp, E-Mail oder als QR-Code-Los verschicken. Jeder sieht nur, wen er selbst beschenkt – auch der Organisator nicht.</li>
</ol>
<p>Die Zuteilung steckt codiert im Link selbst und wird nicht auf einem Server gespeichert. Mehr dazu in den <a href="/#so-gehts">Fragen auf der Startseite</a>.</p>
{CTA}

<h2 id="fragen">Häufige Fragen</h2>
{faq}
</article>'''
    # 09.12. (Marketing): Google „wichtelator“ 236 Impr. Platz 7,2 / 0 Klicks → Wichtelator nach vorn
    page('/wichtel-generator-vergleich/', 'Wichtelator, Wichtel-o-mat oder WichtelLos? Wichtel-Generatoren im Vergleich',
         'Wichtelator, Wichtel-o-mat oder WichtelLos? Alle kostenlos, aber mit oder ohne Anmeldung, E-Mail oder Link? Der sachliche Vergleich der Wichtel-Generatoren auf einen Blick (2026).',
         body, crumb='Wichtel-Generatoren im Vergleich', mascot='lupe', extra=ld(faq_ld))


# Weihnachtsfeier (20.11. ausgebaut, Toni „DAS WAS GESUCHT WIRD MÜSSEN WIR abdecken“): Google 28 Tage ~230 Aufrufe für
# „ideen für weihnachtsfeier“, „weihnachtsparty ideen“, „teamevent“, „organisieren“, „gestalten“ – Platz 24–55 mit nur 10 Ideen.
# (id, Überschrift, Einleitung, [(Titel, Text-HTML)])
PARTY_IDEEN = [
    ('unterwegs', 'Unterwegs: raus aus dem Büro', 'Ein bisschen frische Luft, dann gemeinsam essen – der Klassiker, der fast immer funktioniert.', [
        ('Weihnachtsmarkt mit Wichtel-Twist', 'Ihr lost vorher aus, wer wen „bewichtelt“ – auf dem Markt spendiert jeder seinem Wichtel einen Punsch, eine Bratwurst oder gebrannte Mandeln. Kostet wenig, bringt alle ins Gespräch.'),
        ('Fackel- oder Laternenwanderung', 'Eine kurze Runde durch Park oder Wald, unterwegs heißer Punsch aus der Thermoskanne. Ideal für Teams, die sonst nur am Schreibtisch sitzen.'),
        ('Stadtführung im Advent', 'Viele Städte bieten Nachtwächter-, Laternen- oder Weihnachtsführungen an – oft mit Abschluss auf dem Weihnachtsmarkt.'),
        ('Eisstockschießen oder Schlittschuhlaufen', 'Wintersport light, den auch Ungeübte schaffen. Danach geht es zum Aufwärmen ins Restaurant.'),
        ('Weihnachtsbaum selbst schlagen', 'Auf einer Weihnachtsbaum-Plantage sucht das Team gemeinsam einen Baum fürs Büro aus – oft mit Feuerschale und Punsch vor Ort.'),
    ]),
    ('teamevent', 'Teamevents: zusammen etwas schaffen', 'Hier steht das Miteinander im Mittelpunkt – gut für Teams, die sich besser kennenlernen sollen.', [
        ('Escape-Room', 'Rätseln im Team, meist 4 bis 6 Personen pro Raum. Größere Gruppen spielen in mehreren Räumen gegeneinander.'),
        ('Krimidinner', 'Essen und Mitraten – jeder bekommt eine Rolle. Gibt es als Event im Restaurant oder als Spiel-Set für zu Hause und das Büro.'),
        ('Kochkurs oder Weihnachtsmenü kochen', 'Gemeinsam ein Menü kochen und danach an einer langen Tafel essen. Viele Kochschulen bieten Kurse speziell für Firmen an.'),
        ('Plätzchen backen', 'Teig vorbereiten, ausstechen, verzieren – in der Büroküche oder einer gemieteten Küche. Die Plätzchen nimmt jeder mit nach Hause. Rezepte: <a href="/plaetzchen-backen-mit-kindern/">Plätzchen backen</a>.'),
        ('Workshop: Kränze, Kerzen oder Glas', 'Adventskränze binden, Kerzen ziehen oder Christbaumkugeln bemalen. Am Ende hat jeder ein selbst gemachtes Andenken.'),
        ('Bowling, Kegeln oder Minigolf', 'Unkompliziert, für jedes Alter, und die Bahn lässt sich oft auch kurzfristig reservieren.'),
        ('Lasertag oder Bubble-Soccer', 'Für sportliche Teams, die sich austoben wollen. Danach gemeinsam essen gehen.'),
    ]),
    ('buero', 'Im Büro: wenig Aufwand, viel Stimmung', 'Kein Restaurant nötig: Mit Essen, Musik und einem guten Programmpunkt wird auch das Büro zur Weihnachtsfeier.', [
        ('Wichteln mit Würfeln', 'Alle bringen ein verpacktes Geschenk mit, dann wird gewürfelt, getauscht und geklaut. Regeln, Online-Würfel und Timer: <a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a>.'),
        ('Klassisch wichteln', 'Ein paar Wochen vorher <a href="/">online auslosen</a>, auf der Feier packen alle aus. Budget und Regeln fürs Team: <a href="/wichteln-im-buero/">Wichteln im Büro</a>.'),
        ('Schrottwichteln', 'Jeder bringt etwas mit, das zu Hause nur herumsteht – das sorgt garantiert für Lacher. Ideen: <a href="/schrottwichteln/">Schrottwichteln</a>.'),
        ('Weihnachts-Quiz', 'Fragen zu Weihnachtsbräuchen, Filmen und Liedern – und ein paar über die Firma. In Teams spielen, kleiner Preis für die Sieger.'),
        ('Ugly-Christmas-Sweater-Tag', 'Alle kommen im schrägsten Weihnachtspulli, am Ende wird der schönste gekürt. Kostet nichts und ergibt die besten Fotos.'),
        ('Buffet zum Mitbringen', 'Jeder bringt etwas mit – am besten mit einer Liste, damit es nicht nur Nudelsalat gibt. Dazu Kinderpunsch und Glühwein.'),
        ('Fotoecke', 'Eine Ecke mit Weihnachtsdeko, Mützen und Rentier-Haarreifen: Die Bilder hängen danach noch lange in der Teeküche.'),
    ]),
    ('online', 'Online: für Teams im Homeoffice', 'Auch wenn nicht alle an einem Ort sind, kann es eine richtige Feier werden.', [
        ('Wichteln per Post', 'Online auslosen, Geschenke per Post verschicken und gemeinsam im Videocall auspacken. So geht\'s: <a href="/wichteln-per-post/">Wichteln per Post</a>.'),
        ('Online-Quiz oder Bingo', 'Ein Weihnachts-Quiz oder Bingo im Videocall, Fragen per geteiltem Bildschirm.'),
        ('Gemeinsam backen oder kochen per Video', 'Alle bekommen vorher die Zutatenliste und backen oder kochen gleichzeitig vor der Kamera.'),
        ('Virtuelles Krimidinner oder Escape-Game', 'Viele Anbieter haben Fassungen für den Videocall – mit Rollen und Rätseln für alle.'),
    ]),
    ('klein', 'Kleines Budget: schöne Ideen für wenig Geld', 'Eine gute Feier muss nicht teuer sein.', [
        ('Wichteln mit 5-Euro-Grenze', 'Kleine Geschenke, großer Spaß. Ideen: <a href="/wichtelgeschenke-unter-5-euro/">Wichtelgeschenke unter 5 Euro</a>.'),
        ('Spieleabend im Büro', 'Gesellschaftsspiele mitbringen, Snacks dazu – fertig. Tipps: <a href="/gesellschaftsspiele-verschenken/">Gesellschaftsspiele</a>.'),
        ('Punsch und Plätzchen am Nachmittag', 'Statt Abendessen eine Stunde früher Schluss, Kinderpunsch, Plätzchen und Weihnachtsmusik.'),
    ]),
]

PARTY_ABLAUF = [
    ('6–8 Wochen vorher', 'Budget klären, Termin per Umfrage finden, Ort oder Event buchen – im Dezember sind Restaurants und Escape-Rooms schnell voll.'),
    ('4 Wochen vorher', 'Einladung verschicken, Anmeldungen sammeln, nach Essenswünschen und Allergien fragen. Vorlage: <a href="/wichteln-einladung-vorlage/">Einladung zum Aushängen</a>.'),
    ('2–3 Wochen vorher', 'Wichteln <a href="/">online auslosen</a>, damit alle genug Zeit für ein Geschenk haben.'),
    ('1 Woche vorher', 'Programm festlegen, Deko und Musik besorgen, Anfahrt und Heimweg klären.'),
    ('Am Tag selbst', 'Zeitplan locker halten: ankommen, essen, ein Programmpunkt, dann Zeit zum Reden.'),
]

PARTY_FAQ = [
    ('Was kann man auf einer Weihnachtsfeier machen?', 'Beliebt sind gemeinsames Essen mit einem Programmpunkt: Wichteln, ein Weihnachts-Quiz, Escape-Room, Krimidinner, Kochkurs oder ein Besuch auf dem Weihnachtsmarkt. Wichtig ist, dass die Idee zum Team passt und auch Zeit zum Reden bleibt.'),
    ('Wie organisiert man eine Weihnachtsfeier?', 'Etwa 6 bis 8 Wochen vorher Budget und Termin klären und den Ort buchen, 4 Wochen vorher einladen, 2 bis 3 Wochen vorher das Wichteln auslosen und in der letzten Woche Programm, Deko und Musik festlegen.'),
    ('Wann sollte man eine Weihnachtsfeier planen?', 'Am besten schon im Oktober oder Anfang November. Im Dezember sind Restaurants, Kochschulen und Escape-Rooms an den Wochenenden und Freitagen oft ausgebucht.'),
    ('Was ist ein gutes Teamevent zu Weihnachten?', 'Gut funktionieren Aktivitäten, bei denen alle mitmachen können: Escape-Room, Kochkurs, Plätzchen backen, ein Kranz-Workshop oder Eisstockschießen. Für Teams im Homeoffice eignen sich ein Online-Quiz oder Wichteln per Post mit gemeinsamem Auspacken im Videocall.'),
    ('Wie gestaltet man eine Weihnachtsfeier im Büro?', 'Mit wenig Aufwand: Essen bestellen oder ein Buffet zum Mitbringen, Weihnachtsmusik, etwas Deko und ein Höhepunkt wie Wichteln mit Würfeln, Schrottwichteln oder ein Weihnachts-Quiz.'),
    ('Wie viel darf eine Weihnachtsfeier pro Mitarbeiter kosten?', 'Für Betriebsveranstaltungen gilt in Deutschland ein steuerlicher Freibetrag von 110 Euro pro Person und Veranstaltung, für bis zu zwei Veranstaltungen im Jahr. Was darüber hinausgeht, kann lohnsteuerpflichtig werden – im Zweifel fragt die Firma ihre Steuerberatung.'),
]


def party_page():
    n = sum(len(x[3]) for x in PARTY_IDEEN)
    secs, nr = [], 0
    for a, h, intro, items in PARTY_IDEEN:
        lis = '\n'.join(f'  <li><b>{esc(t)}:</b> {x}</li>' for t, x in items)
        secs.append(f'<h2 id="{a}">{esc(h)}</h2>\n<p>{esc(intro)}</p>\n<ol start="{nr + 1}">\n{lis}\n</ol>')
        nr += len(items)
    sections = '\n\n'.join(secs)
    inhalt = '\n'.join(f'  <li><a href="#{a}">{esc(h.split(":")[0])}</a></li>' for a, h, _, _ in PARTY_IDEEN)
    ablauf = '\n'.join(f'  <li><b>{esc(t)}:</b> {x}</li>' for t, x in PARTY_ABLAUF)
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in PARTY_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in PARTY_FAQ]}
    body = f'''<article>
<h1>Weihnachtsfeier-Ideen: {n} Ideen fürs Team – vom Teamevent bis zur Büro-Feier</h1>
{ai_photo('wichtel3d-feier', 'Drei Plüsch-Wichtel feiern an einem festlichen Tisch mit Kerzen, Keksen und Kakao')}
<p class="lead">Ob kleines Team oder ganze Abteilung: Eine gute Weihnachtsfeier braucht keinen großen Aufwand – aber eine Idee, die zu euch passt. Hier sind {n} Ideen für draußen, drinnen, im Büro und online, dazu ein Zeitplan zum Organisieren und Tipps für kleines Budget.</p>
<nav class="toc" aria-label="Inhalt"><p><b>Inhalt</b></p><ul>
{inhalt}
  <li><a href="#organisieren">Weihnachtsfeier organisieren</a> · <a href="#fragen">Häufige Fragen</a></li>
</ul></nav>

{sections}
{CTA}
{supplies_block()}

<h2 id="organisieren">Weihnachtsfeier organisieren: der Zeitplan</h2>
<ol>
{ablauf}
</ol>

<h2>Tipps, damit sich alle wohlfühlen</h2>
<ul>
  <li><b>Für alle passend:</b> Alkoholfreie Getränke und vegetarisches Essen einplanen, auf Barrierefreiheit achten.</li>
  <li><b>Budget klären:</b> Vorher sagen, was die Firma übernimmt und was jeder selbst zahlt – zum Beispiel das Wichtelgeschenk.</li>
  <li><b>Nicht zu viel Programm:</b> Ein Höhepunkt reicht, der Rest ist Zeit zum Reden.</li>
  <li><b>Heimweg mitdenken:</b> Bahnverbindungen oder Taxi-Gutscheine einplanen, wenn es spät wird.</li>
  <li><b>Freiwillig bleibt freiwillig:</b> Wer nicht mitkommen kann oder will, muss sich nicht rechtfertigen.</li>
</ul>
<p>Für die Geschenk-Karte: <a href="/wichtelgedichte/">Wichtelgedichte</a> · Geschenkideen fürs Team: <a href="/wichtelgeschenke-fuer-kollegen/">Wichtelgeschenke für Kollegen</a></p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
</article>'''
    page('/weihnachtsfeier-ideen/', f'Weihnachtsfeier-Ideen: {n} Ideen & Teamevents fürs Team (2026)',
         f'{n} Ideen für die Weihnachtsfeier: Teamevents wie Escape-Room und Kochkurs, Büro-Feier mit Wichteln, Online-Feier fürs Homeoffice – plus Zeitplan zum Organisieren.', body,
         crumb='Weihnachtsfeier-Ideen', mascot='winkt', extra=ld(faq_ld))


POEMS = [
    ('Für alle', 'Ein Wichtel kam auf leisen Sohlen,\nhat sich hier rein- und rausgestohlen.\nEr ließ dir dies Geschenk zurück\nund wünscht dir ganz viel Weihnachtsglück.'),
    ('Für alle', 'Wer mich gebracht hat, bleibt geheim,\ndrum schick ich nur den kleinen Reim:\nPack aus, freu dich und rate weiter –\ndein Wichtel grinst und bleibt ganz heiter.'),
    ('Für Kollegen', 'Montagmorgen, Stapel hoch,\nder Drucker streikt mal wieder doch –\nda kommt ein Wichtel, leis und sacht,\nund hat dir dieses mitgebracht.'),
    ('Für Kollegen', 'Zwischen Meeting, Mail und Kaffee\ndacht ich heimlich nur an dich.\nHier ein kleines Wichtelpäckchen –\nwer es war? Das sag ich nicht.'),
    ('Für die Familie', 'Die ganze Sippe sitzt beisammen,\nder Baum, der glänzt, die Kerzen flammen.\nUnd einer hier – du rätst es kaum –\nhat dir gewichtelt unterm Baum.'),
    ('Für Kinder', 'Ich bin ein Wichtel, klitzeklein,\nund pack dir was Besonderes ein.\nWer ich bin? Das bleibt geheim –\nich schick dir nur den Wichtelreim.'),
    ('Für Kinder', 'Rate, rate, wer ich bin!\nHalt dein Ohr ans Päckchen hin.\nHörst du es kichern, leis und fein?\nDas muss dein Wichtel sein!'),
    ('Fürs Schrottwichteln', 'Ich fand es tief im Keller drin,\nes hat zwar keinen tiefern Sinn,\ndoch eins ist sicher, glaub es mir:\nJetzt ist es deins – und nicht mehr hier!'),
    ('Fürs Schrottwichteln', 'Es staubte jahrelang im Schrank,\njetzt bist du dran – hab vielen Dank!\nBehalt es gut, verschenk es weiter,\ndas Wichteln macht das Leben heiter.'),
]


def poems_page():
    cards = '\n'.join(f'<figure class="poem"><figcaption>{esc(k)}</figcaption><p>{esc(t).replace(chr(10), "<br>")}</p></figure>' for k, t in POEMS)
    body = f'''<article>
<h1>Wichtelgedichte: kurze Reime für die Geschenk-Karte</h1>
{ai_photo('wichtel3d-feder', 'Plüsch-Wichtel schreibt mit einer Feder auf eine Pergamentrolle')}
<p class="lead">Ein kleiner Reim macht aus jedem Wichtelgeschenk etwas Besonderes – und verrät trotzdem nicht, von wem es kommt. Hier findest du kurze Wichtelgedichte für Kollegen, Familie, Kinder und Schrottwichteln, dazu einen Generator für einen persönlichen Reim.</p>

<h2>Persönlichen Wichtel-Reim erstellen</h2>
<div class="card poem-gen">
  <div class="row2">
    <label>Name<input id="pg-name" maxlength="30" placeholder="z. B. Anna"></label>
    <label>Mag gern …<input id="pg-like" maxlength="30" placeholder="z. B. Kaffee"></label>
  </div>
  <p id="pg-out" class="poem-out"></p>
  <div class="row2">
    <button type="button" id="pg-next" class="btn-secondary">🔄 Anderer Reim</button>
    <button type="button" id="pg-copy" class="btn-primary">📋 Reim kopieren</button>
  </div>
  <p class="hint">Alles passiert nur in deinem Browser – nichts wird gespeichert.</p>
</div>

<h2>Fertige Wichtelgedichte</h2>
<div class="poems">
{cards}
</div>
{CTA}

<h2>Tipps für die Wichtel-Karte</h2>
<ul>
  <li><b>Nicht mit Namen unterschreiben</b> – „Dein Wichtel“ reicht. Wer mag, gibt einen kleinen Hinweis zum Raten.</li>
  <li><b>Handschrift verstellen</b> oder den Reim ausdrucken, sonst ist das Geheimnis schnell gelüftet.</li>
  <li><b>Zum Geschenk passend:</b> Beim <a href="/schrottwichteln/">Schrottwichteln</a> darf es frech sein, bei Kollegen lieber freundlich und neutral.</li>
</ul>
<p>Lieber digital? <a href="/wichtelgruss/">Wichtelgruß mit Onni per WhatsApp verschicken →</a></p>
<p>Noch kein Geschenk? <a href="/geschenke-generator/">Im Geschenkfinder nach Alter und Budget suchen →</a></p>
</article>
<script>
(() => {{
  const T = [
    (n, x) => `Für ${{n}}, denn ${{x}} ist dein Ding,\\nein Päckchen, das ich heimlich bring.\\nWer ich bin? Das bleibt geheim –\\ndein Wichtel schickt dir diesen Reim.`,
    (n, x) => `Hallo ${{n}}! Ich weiß Bescheid:\\n${{x[0].toUpperCase() + x.slice(1)}} macht dir Freude jederzeit.\\nDrum hab ich gesucht und auch gefunden –\\nviel Spaß damit in frohen Stunden!`,
    (n, x) => `Ho, ho, ho, ${{n}}, schau mal her:\\nein Wichtelpäckchen, gar nicht schwer.\\nUnd weil du ${{x}} so gerne hast,\\nhoff ich, dass es zu dir passt.`,
  ];
  let i = 0;
  const $ = (s) => document.querySelector(s);
  const render = () => {{
    const n = $('#pg-name').value.trim() || 'Anna', x0 = $('#pg-like').value.trim() || 'Kaffee', x = x0[0].toUpperCase() + x0.slice(1);
    $('#pg-out').textContent = T[i % T.length](n, x);
  }};
  $('#pg-name').addEventListener('input', render);
  $('#pg-like').addEventListener('input', render);
  $('#pg-next').addEventListener('click', () => {{ i++; render(); }});
  $('#pg-copy').addEventListener('click', async () => {{
    try {{ await navigator.clipboard.writeText($('#pg-out').textContent); $('#pg-copy').textContent = '✅ Kopiert'; }}
    catch {{ $('#pg-copy').textContent = 'Bitte markieren und kopieren'; }}
    setTimeout(() => {{ $('#pg-copy').textContent = '📋 Reim kopieren'; }}, 2000);
  }});
  render();
}})();
</script>'''
    page('/wichtelgedichte/', 'Wichtelgedichte: kurze Reime für die Wichtel-Karte',
         'Kurze Wichtelgedichte für die Geschenk-Karte: Reime für Kollegen, Familie, Kinder und Schrottwichteln – plus Generator für deinen persönlichen Wichtel-Reim.', body,
         crumb='Wichtelgedichte', mascot='geschenk', playful=True)


# Wichtelgruß: Anlass (Überschrift, Vorschlagstext, Unterschrift, Onni-Sticker)
GRUSS = [
    {'h': 'Ich hab dich gezogen!', 't': 'Psst … du bist mein Wichtel-Los. Freu dich schon mal – mehr wird nicht verraten!', 'v': 'Dein Wichtel', 's': 'psst'},
    {'h': 'Dein Wichtel denkt an dich', 't': 'Ich weiß schon ziemlich genau, was dir gefallen könnte. Bald ist es so weit!', 'v': 'Dein Wichtel', 's': 'winkt'},
    {'h': 'Ich bin auf der Suche …', 't': 'Was magst du gerade besonders gern? Verrate es einfach ganz nebenbei – ich höre heimlich zu.', 'v': 'Dein Wichtel', 's': 'lupe'},
    {'h': 'Dein Geschenk ist unterwegs', 't': 'Nicht schütteln, nicht spicken – nur noch ein bisschen Geduld!', 'v': 'Dein Wichtel', 's': 'geschenk'},
    {'h': 'Nur noch ein paar Mal schlafen', 't': 'Dann ist Bescherung. Ich bin schon ganz aufgeregt!', 'v': 'Dein Wichtel', 's': 'schlaeft'},
    {'h': 'Rate mal, wer ich bin!', 't': 'Hinweis Nr. 1: Ich sitze gar nicht so weit weg von dir. Mehr verrate ich (noch) nicht …', 'v': 'Dein Wichtel', 's': 'lupe'},
    {'h': 'Danke, lieber Wichtel!', 't': 'Mein Geschenk hat mich riesig gefreut. Du hast genau ins Schwarze getroffen!', 'v': '', 's': 'herz'},
    {'h': 'Ausgelost – es geht los!', 't': 'Jeder hat seinen geheimen Link bekommen. Viel Spaß beim Suchen, Basteln und Verpacken!', 'v': 'Eure Wichtel-Orga', 's': 'jubel'},
    {'h': 'Frohe Weihnachten!', 't': 'Schöne Feiertage, gemütliche Stunden und ganz viel Plätzchen wünscht', 'v': 'Dein Wichtel', 's': 'daumen'},
]


def gruss_page():
    data = json.dumps(GRUSS, ensure_ascii=False).replace('</', '<\\/')
    body = f'''<article>
<h1>Wichtelgruß: digitale Karte mit Onni verschicken</h1>
<p id="gr-received" class="tip" hidden>🎁 <b>Du hast einen Wichtelgruß bekommen!</b> Wer ihn geschickt hat? Das bleibt vielleicht ein Geheimnis … Unten kannst du gleich einen Gruß zurückschicken.</p>
<p class="lead">Ein kleiner Gruß vom Wichtel macht die Wartezeit bis zur Bescherung spannender: Anlass wählen, Text anpassen – und die Karte als Bild oder Link per WhatsApp verschicken. Kostenlos, ohne Anmeldung, nichts wird gespeichert.</p>

<div class="card gruss" data-gruss>
  <script type="application/json">{data}</script>
  <div class="gr-preview"><canvas id="gr-canvas" width="1080" height="1350" role="img" aria-label="Vorschau der Wichtel-Karte"></canvas>
    <button type="button" id="gr-share-top" class="btn-primary gr-share-top">📤 Als Bild teilen</button></div>
  <div class="gr-form">
    <h2>1. Anlass wählen</h2>
    <div id="gr-occ" class="gr-occs"></div>
    <h2>2. Text anpassen</h2>
    <label>Für (optional)<input id="gr-a" maxlength="30" placeholder="z. B. Anna"></label>
    <label>Dein Gruß<textarea id="gr-t" maxlength="180" rows="3"></textarea></label>
    <label>Unterschrift<input id="gr-v" maxlength="30" placeholder="z. B. Dein Wichtel"></label>
    <p class="gr-label">Farbe</p>
    <div id="gr-theme" class="gr-themes"></div>
    <h2>3. Verschicken</h2>
    <p><button type="button" id="gr-share" class="btn-primary big">📤 Als Bild teilen</button></p>
    <div class="row2">
      <button type="button" id="gr-wa" class="btn-secondary">💬 Als Link per WhatsApp</button>
      <button type="button" id="gr-copy" class="btn-secondary">🔗 Link kopieren</button>
    </div>
    <p><button type="button" id="gr-save" class="btn-secondary">💾 Bild speichern</button></p>
    <p class="hint">Die Karte entsteht nur in deinem Browser. Beim Link steckt der Text im Teil nach „#“ – er wird nie an unseren Server geschickt. Onni-Bilder: KI-generiert.</p>
  </div>
  <div id="gr-bar" class="gr-bar" aria-label="Karte verschicken">
    <button type="button" id="gr-bar-share" class="btn-primary">📤 Als Bild teilen</button>
    <button type="button" id="gr-bar-wa" class="btn-secondary">💬 Link per WhatsApp</button>
  </div>
</div>

<h2>Noch ein Geschenk dazu?</h2>
<p>Zum Gruß gehört irgendwann auch das Päckchen: <a href="/wichtelgeschenke-unter-5-euro/">Ideen unter 5 €</a> · <a href="/wichtelgeschenke-unter-10-euro/">unter 10 €</a> · <a href="/wichtelgeschenke-unter-20-euro/">unter 20 €</a> · <a href="/geschenke-generator/">Geschenkfinder mit über 100 Ideen</a></p>
{supplies_block(GRUSS_SHOP, 'Kleine Grüße zum Anfassen')}

<h2>Wann passt ein Wichtelgruß?</h2>
<ul>
  <li><b>Direkt nach dem Auslosen:</b> „Ich hab dich gezogen!“ – ohne Namen unterschrieben, sorgt das für Rätselspaß.</li>
  <li><b>In der Wartezeit:</b> Ein „Dein Wichtel denkt an dich“ zwischendurch hält die Spannung hoch – besonders beim Büro-Wichteln über mehrere Wochen.</li>
  <li><b>Für Tipps:</b> „Ich bin auf der Suche …“ lädt ein, ganz nebenbei einen Wunsch fallen zu lassen.</li>
  <li><b>Zum Raten:</b> „Rate mal, wer ich bin!“ – schick bis zur Bescherung jede Woche einen neuen Hinweis (Hinweis Nr. 1, 2, 3 …).</li>
  <li><b>Nach der Bescherung:</b> „Danke, lieber Wichtel!“ – mit eigenem Namen unterschrieben, an die ganze Gruppe oder den Wichtel direkt.</li>
</ul>
<p class="hint">Tipp: Damit dein Name geheim bleibt, schick den Gruß über jemand anderen – oder bitte die Person, die ausgelost hat, ihn weiterzuleiten. Als Link verschickt verrät die Karte nichts über dich.</p>

<h2>Noch nicht ausgelost?</h2>
{CTA}
<p>Wünsche sammeln: <a href="/wunschzettel/">Wunschzettel als Link</a> · Für die Karte zum Geschenk: <a href="/wichtelgedichte/">Wichtelgedichte</a> · Onni als <a href="/wichtel-ausmalbilder/#sticker">WhatsApp-Sticker</a> · Alles zum <a href="/wichteln-per-whatsapp/">Wichteln per WhatsApp</a></p>
</article>
<script src="/assets/gruss.js" defer></script>'''
    page('/wichtelgruss/', 'Wichtelgruß: digitale Wichtel-Karte per WhatsApp verschicken',
         'Digitaler Wichtelgruß mit Onni: Anlass wählen, Text anpassen und die Wichtel-Karte als Bild oder Link per WhatsApp verschicken – kostenlos, ohne Anmeldung.', body,
         crumb='Wichtelgruß', playful=True)


def gen_chips(label, key, options):
    chips = ''.join(f'<button type="button" class="chip" data-v="{v}" aria-pressed="false">{esc(t)}</button>' for v, t in options)
    return (f'<div class="f-group g-chips" data-k="{key}" role="group" aria-label="{esc(label)}"><span class="f-label">{esc(label)} '
            f'<span class="hint">(nichts gewählt = egal)</span></span>{chips}</div>')


def generator_page():
    """Geschenke-Generator fürs ganze Jahr (Toni 06.11.): 3 Fragen → 3 Geschenk-Lose zum Freirubbeln."""
    from geschenke import ALLE_IDEEN, ANLAESSE, ANL_HART, BUDGETS as G_BUDGETS, MAG, WER
    from hobbys import HOBBYS, BAUSTEINE
    # Ideen als eigene Datei (08.11.: mit ~1.900 handgeschriebenen Ideen wäre das HTML 440 KB) – generator.js lädt sie nach.
    # Im HTML bleiben nur Anlässe/Interessen (für die Auswahl). ?v= = Prüfsumme, damit Browser nach Änderungen neu laden.
    import hashlib
    daten = json.dumps({'ideen': ALLE_IDEEN, 'hart': ANL_HART, 'hobbys': HOBBYS, 'bausteine': BAUSTEINE}, ensure_ascii=False, separators=(',', ':'))
    (OUT / 'geschenke-daten.json').write_text(daten, encoding='utf-8')
    daten_url = '/geschenke-daten.json?v=' + hashlib.md5(daten.encode('utf-8')).hexdigest()[:8]
    data = json.dumps({'anlaesse': ANLAESSE, 'mag': MAG, 'src': daten_url}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    # Zahl wie im Browser: handverlesene + Hobby × Baustein, doppelte Namen nur einmal
    namen = {i['n'] for i in ALLE_IDEEN}
    for h in HOBBYS:
        for b in BAUSTEINE.get(h[3], BAUSTEINE['a']):
            namen.add(b[0].replace('{L}', h[0]).replace('{K}', h[1]))
    n = len(namen)
    n_rund = f'über {n // 100 * 100:,}'.replace(',', '.')
    anl_links = ''.join(f'<a href="/geschenke-generator/?anlass={k}">{e} {esc(t)}</a>' for k, t, e in ANLAESSE)  # als Chips (UX Nr. 15, 12.11.)
    anl_opts = ''.join(f'<option value="{k}">{e} {esc(t)}</option>' for k, t, e in ANLAESSE)
    hobby_opts = ''.join(f'<option value="{esc(h[0])}">' for h in sorted(HOBBYS, key=lambda h: h[0].lower())) + ''.join(f'<option value="{esc(t)}">' for _, t in MAG)
    hobby_bsp = ' · '.join(f'<a href="/geschenke-generator/?hobby={quote(h)}">{esc(h)}</a>' for h in
                           ['Angeln', 'Kaffee', 'Harry Potter', 'Yoga', 'Grillen', 'Gaming', 'Katzen', 'Fußball', 'Stricken', 'Camping', 'Lego', 'Wein'])
    body = f'''<article>
<h1>Geschenke-Generator: Geschenkidee in 3 Klicks – für jeden Anlass</h1>
{ai_photo('wichtel3d-geschenk-tisch', 'Plüsch-Wichtel Onni winkt neben einem kleinen Geschenk mit roter Schleife')}
<p class="lead"><b>Onni bringt dir Geschenkideen!</b> Keine Idee für Geburtstag, Jahrestag, Taufe, Ruhestand oder Weihnachten? Wähle Anlass, Person, Budget und Hobby – und zieh drei <b>Geschenk-Lose zum Freirubbeln</b>. {n_rund.capitalize()} Geschenkideen zu {len(HOBBYS)} Hobbys und {len(ANLAESSE)} Anlässen – ohne Anmeldung, ohne KI und ohne dass etwas gespeichert wird.</p>
<p class="tip">🎲 <b>Suchst du den Wichtel-Generator zum Auslosen?</b> Der ist hier: <a href="/">Wichteln online auslosen – wer beschenkt wen?</a></p>
<div class="card generator" data-generator>
<script type="application/json">{data}</script>
<div class="f-group g-sel"><label class="f-label" for="g-anlass">Welcher Anlass?</label>
  <select id="g-anlass"><option value="">Egal / anderer Anlass</option>{anl_opts}</select></div>
{gen_chips('Für wen?', 'fuer', WER)}
{gen_chips('Budget', 'budget', [(str(b), f'bis {b} €') for b in G_BUDGETS])}
<div class="f-group g-sel"><label class="f-label" for="g-hobby">Was mag die Person? <span class="hint">(Hobby tippen oder aus der Liste wählen)</span></label>
  <input id="g-hobby" list="g-hobby-liste" maxlength="40" autocomplete="off" placeholder="z. B. Angeln, Kaffee, Harry Potter, Yoga …">
  <datalist id="g-hobby-liste">{hobby_opts}</datalist>
  <details class="g-bereiche"><summary>Oder einen Bereich wählen ({len(MAG)})</summary>
  {gen_chips('Bereich', 'mag', MAG)}</details></div>
<div class="g-start">
  <button type="button" id="g-los" class="g-weg-btn g-weg-rubbel"><b>🎟️ Als Rubbellose ziehen</b><span>3 Lose zum Freirubbeln – macht Spaß</span></button>
  <button type="button" id="g-direkt" class="g-weg-btn g-weg-direkt"><b>💡 Ideen direkt zeigen</b><span>3 Ideen sofort sehen, ohne Rubbeln</span></button>
</div>
<section id="g-ergebnis" hidden>
  <h2 id="g-titel">Deine Geschenk-Lose</h2>
  <p id="g-hinweis" class="hint" hidden></p>
  <div id="g-lose" class="glose"></div>
  <p class="g-unter"><button type="button" id="g-alle" class="btn-secondary">✨ Alle aufdecken</button> <button type="button" id="g-nochmal" class="btn-secondary">🎲 3 neue Ideen ziehen</button></p>
  <p class="f-label">Ideen weiterschicken – z. B. an Geschwister, die mitschenken:</p>
  <div id="g-teilen">{share_row('', 'Geschenkideen')}</div>
</section>
<section id="g-merk" class="g-merk-box" hidden>
  <h2>♥ Deine Merkliste</h2>
  <p class="hint">Bleibt nur auf diesem Gerät gespeichert.</p>
  <ul id="g-merk-liste"></ul>
  <p><a id="g-merk-wa" class="btn-secondary" target="_blank" rel="noopener">{ICONS["whatsapp"]} Merkliste per WhatsApp schicken</a></p>
</section>
</div>
<p class="tip">⏰ <b>Zu spät für die Lieferung?</b> Verschenk die Idee als <a href="/rubbellos/">Rubbellos per WhatsApp</a> – die beschenkte Person rubbelt frei, was sie bekommt, und das Geschenk kommt hinterher.</p>

<h2>So funktioniert der Geschenke-Generator</h2>
<ol>
  <li><b>Anlass, Person, Budget und Hobby wählen</b> – alles freiwillig. Je weniger du wählst, desto bunter die Lose. Das Hobby kannst du auch frei eintippen – auch wenn es nicht in der Liste steht.</li>
  <li><b>3 Lose ziehen und freirubbeln</b> – mit dem Finger oder der Maus. Wer keine Lust aufs Rubbeln hat, tippt auf „Ideen direkt zeigen“.</li>
  <li><b>Nicht das Richtige?</b> 🎲 tauscht nur dieses eine Los. Gute Ideen kommen mit ♡ auf die Merkliste.</li>
  <li><b>Teilen:</b> Schick die Ideen per WhatsApp an alle, die mitschenken – oder verschenk eine Idee direkt als Rubbellos.</li>
</ol>
<h2>Was ist anders als bei anderen Geschenke-Generatoren?</h2>
<ul>
  <li><b>Keine KI, nichts erfunden:</b> Du musst niemanden beschreiben. Die Ideen stammen aus unserer Liste – passend zu Hobby, Person und Budget sortiert, das Budget wird nie überschritten.</li>
  <li><b>Nichts wird gespeichert:</b> Die Auswahl passiert in deinem Browser. Die Merkliste bleibt auf deinem Gerät.</li>
  <li><b>Für jeden Anlass:</b><div class="chips">{anl_links}</div></li>
  <li><b>Für jedes Hobby:</b> {hobby_bsp} …</li>
</ul>
<p>Zum Wichteln gibt es außerdem den <a href="/geschenke-generator/">Wichtel-Geschenkfinder</a> mit Filtern nach Alter und Budget und die Seiten <a href="/geschenke-fuer-maenner/">Geschenke für Männer</a> und <a href="/geschenke-fuer-frauen/">Geschenke für Frauen</a>.</p>
<p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
</article>'''
    page('/geschenke-generator/', 'Geschenke-Generator: Idee in 3 Klicks für jeden Anlass',
         f'Geschenkideen per Zufall: Anlass, Person, Budget und Hobby wählen, 3 Lose freirubbeln – {n_rund} Ideen für Geburtstag, Weihnachten & mehr. Kostenlos.',
         body, extra='\n<script src="/assets/rubbel.js" defer></script>\n<script src="/assets/generator.js" defer></script>',
         crumb='Geschenke-Generator')


RUBBEL_ANLAESSE = [('Geburtstag', 'Alles Gute zum Geburtstag!', '🎂'), ('Weihnachten', 'Frohe Weihnachten!', '🎄'),
                   ('Valentinstag', 'Für dich, mein Schatz', '❤️'), ('Muttertag', 'Für die beste Mama', '💐'),
                   ('Vatertag', 'Für den besten Papa', '🍺'), ('Ostern', 'Frohe Ostern!', '🐣'),
                   ('Hochzeit', 'Alles Liebe zur Hochzeit!', '💍'), ('Jahrestag', 'Auf uns!', '🥂'),
                   ('Danke', 'Danke für alles!', '🙏'), ('Wichteln', 'Dein Wichtel hat etwas für dich!', '🎁'),
                   ('Einfach so', 'Eine kleine Überraschung', '🎟️')]


def rubbellos_page():
    """Rubbellos verschicken (Toni 06.11.): Geschenk geheim hinter Rubbelschicht, Link #r=… (nur im #, nichts gespeichert)."""
    data = json.dumps(RUBBEL_ANLAESSE, ensure_ascii=False).replace('</', '<\\/')
    farben = ''.join(f'<button type="button" class="chip rl-f" data-farbe="{i}" aria-pressed="{str(i == 0).lower()}"><span class="rl-punkt rlp-{c}" aria-hidden="true"></span>{t}</button>'
                     for i, (c, t) in enumerate([('rot', 'Rot'), ('tanne', 'Tanne'), ('nacht', 'Nachtblau'), ('rosa', 'Rosa')]))
    body = f'''<article>
<div data-rubbellos>
<script type="application/json">{data}</script>
<section id="rl-empfang" hidden>
  <h2 class="sr-only">Ein Rubbellos für dich</h2>
  <p class="tip">🎟️ <b>Jemand hat dir ein Rubbellos geschickt!</b> Rubbel das goldene Feld mit dem Finger frei.</p>
  <div id="rl-gross"></div>
  <div id="rl-danach" hidden>
    <p><a class="btn-primary" href="/rubbellos/">🎟️ Selbst ein Rubbellos verschicken</a></p>
    <p class="hint">Noch auf der Suche nach einem Geschenk? Der <a href="/geschenke-generator/">Geschenke-Generator</a> zieht dir 3 Ideen.</p>
  </div>
</section>
<section id="rl-machen">
<h1>Rubbellos verschicken: Geschenk zum Freirubbeln per WhatsApp</h1>
<p id="rl-kaputt" class="tip" hidden>Dieser Rubbellos-Link ist unvollständig – vielleicht wurde er beim Kopieren abgeschnitten. Frag nach dem ganzen Link oder mach unten selbst eins.</p>
{ai_photo('wichtel3d-handy', 'Plüsch-Wichtel Onni winkt neben einem Smartphone, auf dem ein Geschenk-Symbol leuchtet')}
<p class="lead"><b>Onni überbringt dein Geschenk – als Rubbellos.</b> Kinokarten, ein Ausflug, ein Abendessen oder „Ich koche heute“: Verpack dein Geschenk als <b>digitales Rubbellos</b>. Die beschenkte Person rubbelt am Handy frei, was sie bekommt. Kostenlos, ohne Anmeldung – nichts wird gespeichert.</p>
<div class="card rl-form">
  <label>Anlass <select id="rl-anlass"></select></label>
  <label>Überschrift <input id="rl-titel-in" maxlength="50"></label>
  <label>Das Geschenk – steht unter der Rubbelschicht <input id="rl-geschenk" maxlength="60" placeholder="z. B. 🎬 Kino mit mir am Samstag!" required></label>
  <p id="rl-fehler" class="hint" hidden>Bitte schreib, was unter der Rubbelschicht stehen soll.</p>
  <label>Nachricht (optional) <textarea id="rl-text" maxlength="200" rows="2" placeholder="z. B. Ich freu mich schon auf unseren Abend."></textarea></label>
  <label>Von (optional) <input id="rl-von" maxlength="30" placeholder="z. B. Deine Lena"></label>
  <div class="f-group" role="group" aria-label="Farbe"><span class="f-label">Farbe</span>{farben}</div>
  <p class="f-label">Vorschau (aufgedeckt):</p>
  <div id="rl-vorschau"></div>
  <p><button type="button" id="rl-erstellen" class="btn-primary">🎟️ Rubbellos-Link erstellen</button></p>
  <div id="rl-ergebnis" hidden>
    <p class="f-label">Fertig! So verschickst du dein Rubbellos – der Text verrät das Geschenk nicht:</p>
    <div class="share-row"><a id="rl-wa" class="sh-wa" target="_blank" rel="noopener">{ICONS["whatsapp"]}Per WhatsApp schicken</a><a id="rl-mail" class="sh-mail">{ICONS["mail"]}Per E-Mail schicken</a><button type="button" id="rl-share" class="sh-copy" data-text="">{ICONS["link"]}<span>Link teilen</span></button></div>
    <label>Link <input id="rl-link" readonly onclick="this.select()"></label>
    <p class="hint"><a id="rl-test" target="_blank" rel="noopener">Selbst ausprobieren →</a> (öffnet die Ansicht der beschenkten Person)</p>
  </div>
</div>
<h2>So funktioniert das Rubbellos</h2>
<ol>
  <li><b>Anlass wählen und Geschenk eintragen</b> – das steht später unter der goldenen Rubbelschicht.</li>
  <li><b>Link erstellen</b> und per WhatsApp, E-Mail oder einer anderen App verschicken.</li>
  <li><b>Freirubbeln:</b> Die beschenkte Person öffnet den Link und rubbelt mit dem Finger frei – mit Konfetti.</li>
</ol>
<h2>Ideen für Rubbellose</h2>
<ul>
  <li><b>Erlebnisse:</b> Kino, Konzert, Zoo, Freizeitpark, Wellness-Tag</li>
  <li><b>Gutscheine von dir:</b> „Ich koche dein Lieblingsessen“, „Einmal Auto putzen“, „Ein Tag ohne Abwasch“</li>
  <li><b>Reisen und Ausflüge:</b> „Wir fahren ans Meer!“ – perfekt zum Verkünden</li>
  <li><b>Last Minute:</b> Das Geschenk kommt erst später? Das Rubbellos ist heute schon da.</li>
</ul>
<p>Noch keine Idee? Der <a href="/geschenke-generator/">Geschenke-Generator</a> zieht dir 3 Geschenk-Lose – für jeden Anlass.</p>
<h2>Was passiert mit meinen Daten?</h2>
<p>Nichts. Text und Geschenk stecken nur im Link nach dem #-Zeichen. Dieser Teil wird nie an unseren Server geschickt – das Rubbellos entsteht im Browser. Wer den Link hat, kann das Rubbellos öffnen, also verschick ihn nur an die richtige Person.</p>
</section>
</div>
</article>'''
    page('/rubbellos/', 'Rubbellos verschicken: Geschenk zum Freirubbeln per WhatsApp',
         'Digitales Rubbellos erstellen: Geschenk oder Gutschein eintragen, per WhatsApp verschicken – die beschenkte Person rubbelt am Handy frei. Kostenlos.',
         body, extra='\n<script src="/assets/rubbel.js" defer></script>\n<script src="/assets/rubbellos.js" defer></script>',
         crumb='Rubbellos')


def wunsch_page():
    body = f'''<article>
<h1>Wunschzettel fürs Wichteln online erstellen</h1>
<div id="wz-show" class="card wz-show" hidden>
  <p class="wz-kicker">📝 Psst, nur für deinen Wichtel …</p>
  <h2 id="wz-s-name"></h2>
  <p id="wz-s-group" class="hint"></p>
  <ol id="wz-s-list" class="wz-s-list"></ol>
  <p id="wz-s-x" class="tip" hidden></p>
  <p class="disclosure">* Werbelinks: Kaufst du darüber ein, bekommen wir eine kleine Provision. Für dich bleibt der Preis gleich – und WichtelLos bleibt kostenlos. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
  <p class="onni-says"><img src="/fotos/onni/sticker-lupe-128.webp" width="64" height="64" alt=""><span><b>Onni</b> meint: Ein Wunsch ist eine Idee, kein Muss – eine kleine Überraschung darf es immer sein.</span></p>
  <p><a class="btn-secondary" href="/wunschzettel/">✍️ Eigenen Wunschzettel schreiben</a></p>
</div>
<p class="lead">Du weißt nicht, was du dir wünschen sollst – und dein Wichtel erst recht nicht? Schreib bis zu 5 Wünsche auf und schick den Wunschzettel als Link in eure Wichtelgruppe. Dein Wichtel liest heimlich mit, und keiner muss raten. Kostenlos, ohne Anmeldung.</p>

<div class="card wunsch" data-wunsch>
  <div class="row2">
    <label>Dein Name<input id="wz-n" maxlength="30" placeholder="z. B. Anna"></label>
    <label>Wichtelgruppe (optional)<input id="wz-g" maxlength="40" placeholder="z. B. Büro 2026"></label>
  </div>
  <p class="gr-label">Deine Wünsche</p>
  <div id="wz-list" class="wz-list"></div>
  <label>Bitte nicht … (optional)<input id="wz-x" maxlength="80" placeholder="z. B. Süßigkeiten, Duftkerzen"></label>
  <p id="wz-err" class="error" role="alert" hidden>Bitte trag mindestens einen Wunsch ein.</p>
  <p><button type="button" id="wz-wa" class="btn-primary big">💬 Per WhatsApp in die Gruppe schicken</button></p>
  <div class="row2">
    <button type="button" id="wz-copy" class="btn-secondary">📋 Text + Link kopieren</button>
    <button type="button" id="wz-view" class="btn-secondary">👀 Vorschau ansehen</button>
  </div>
  <p><button type="button" id="wz-more" class="btn-secondary big" hidden>📤 Andere App …</button></p>
  <p class="hint">Die Wünsche stecken nur im Link (im Teil nach „#“) – sie werden nie an unseren Server geschickt und nirgends gespeichert.</p>
</div>

<h2>So klappt’s mit dem Wunschzettel</h2>
<ul>
  <li><b>Lieber Ideen als Produkte:</b> „Krimi aus Schweden“ oder „etwas für die Teepause“ lässt deinem Wichtel Spielraum – und die Überraschung bleibt.</li>
  <li><b>Ans Budget denken:</b> Bei <a href="/wichtelgeschenke-unter-10-euro/">10 €</a> passt kein Kopfhörer – kleine Wünsche machen es allen leichter.</li>
  <li><b>Größen dazuschreiben:</b> Bei Socken, Mützen oder Handschuhen spart das den Umtausch.</li>
  <li><b>„Bitte nicht“ nutzen:</b> Allergien, kein Alkohol, keine Deko – ein Satz verhindert Fehlkäufe.</li>
</ul>
<p>Noch keine Idee, was du dir wünschen sollst? Stöbere im <a href="/geschenke-generator/">Geschenkfinder</a>. Mit WichtelLos kann jeder Teilnehmer beim Auslosen auch einen kurzen „💡 Tipp“ bekommen – der steckt direkt im geheimen Link.</p>
{CTA}
<p>Passend dazu: <a href="/wichtelgruss/">Wichtelgruß mit Onni verschicken</a> · <a href="/wichtelgedichte/">Wichtelgedichte</a> · <a href="/wichteln-per-whatsapp/">Wichteln per WhatsApp</a></p>
</article>
<script src="/assets/wunsch.js" defer></script>'''
    # 20.11.: „wunschzettel whatsapp“ Google Platz 3,8, 0 Klicks → Suchwörter nach vorn
    page('/wunschzettel/', 'Wunschzettel per WhatsApp schicken – Wichtel-Wunschzettel online',
         'Wichtel-Wunschzettel online schreiben: bis zu 5 Wünsche plus „Bitte nicht“, als Link in die WhatsApp-Gruppe – kostenlos, ohne Anmeldung, nichts gespeichert.', body,
         crumb='Wunschzettel', playful=True)


def wissen_pages():
    """Wissens-Seiten aus wissen.py (08.11.): Anleitung, Was ist ein Wichtel, Varianten, kleine Gruppen, per Post."""
    from wissen import WISSEN
    for w in WISSEN:
        b = w['body']
        b = b.replace('<!--CTA-->', CTA).replace('<!--VIDEO_ERKLAERT-->', video_block(VIDEO_ERKLAERT))
        b = b.replace('<!--VIDEO_KINDER-->', video_block(VIDEO_KINDER)).replace('<!--ERKL_KIND-->', erkl_box('kind', link=False))
        lds = []
        if w.get('schritte'):
            b = b.replace('<!--SCHRITTE-->', '<ol class="schritte">' + ''.join(f'<li><b>{esc(t)}:</b> {esc(x)}</li>' for t, x in w['schritte']) + '</ol>')
            lds.append({'@context': 'https://schema.org', '@type': 'HowTo', 'name': w['h1'], 'description': w['desc'],
                        'step': [{'@type': 'HowToStep', 'position': n + 1, 'name': t, 'text': x} for n, (t, x) in enumerate(w['schritte'])]})
        faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in w['faq'])
        lds.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in w['faq']]})
        body = f'''<article>
<h1>{esc(w['h1'])}</h1>
{ai_photo(*w['photo'])}
<p class="lead">{esc(w['lead'])}</p>
{b}

<h2>Häufige Fragen</h2>
{faq}
</article>'''
        page(w['path'], w['title'], w['desc'], body, extra=ld(*lds), crumb=w['crumb'], mascot=w['mascot'])


def history_page():
    body = f'''<article>
<h1>Woher kommt Wichteln? Wichtel, Julklapp und Secret Santa</h1>
{ai_photo('wichtel3d-lupe', 'Plüsch-Wichtel betrachtet ein kleines Geschenk durch eine große Lupe')}
<p class="lead">Jeder zieht einen Namen, beschenkt diese Person heimlich – und erst bei der Bescherung wird geraten, wer wen hatte. Wichteln kennt man in Deutschland in fast jedem Büro und jeder Familie. Aber woher kommt der Brauch, und warum heißt er so?</p>
<h2>Die ganze Geschichte im Video (3 Min.)</h2>
{video_block(VIDEO_GESCHICHTE)}
{video_kapitel(VIDEO_GESCHICHTE)}
<details class="video-text"><summary>Den Text zum Video lesen</summary>
{GESCHICHTE_TEXT}
</details>

<h2>Der Name: kleine Helfer aus dem Volksglauben</h2>
<p>Wichtel sind im alten Volksglauben kleine, meist unsichtbare Hausgeister. Sie erledigen nachts heimlich Arbeiten oder bringen Glück – und wollen dabei nicht gesehen werden. Genau das ist der Kern des Wichtelns: Jemand tut dir etwas Gutes, und du weißt nicht, wer es war. Verwandte Figuren sind die Heinzelmännchen aus Köln und der skandinavische Nisse oder Tomte, der bis heute zu Weihnachten gehört – und der als <a href="/wichteltuer/">Wichtel hinter der Wichteltür</a> auch bei uns im Advent einzieht.</p>
{erkl_box('kind', 'Für Kinder erklärt: Was ist ein Wichtel?')}

<h2>Der Vorläufer: Julklapp</h2>
<p>Julklapp ist ein alter Weihnachtsbrauch aus Skandinavien und Norddeutschland. „Jul“ steht für das Weihnachtsfest, „klapp“ für das Klopfen an der Tür: Ein Geschenk wurde heimlich ins Haus geworfen, oft mehrfach verpackt, und der Schenkende verschwand, bevor jemand öffnete. Der Beschenkte musste raten, von wem es kam. Im Norden sagen manche bis heute „Julklapp“, wenn sie Wichteln meinen. Mehr dazu: <a href="/julklapp/">Julklapp – Brauch, Regeln &amp; Ablauf</a>.</p>

<h2>Wichteln in anderen Ländern</h2>
<ul>
  <li><b>Secret Santa</b> heißt das Spiel in englischsprachigen Ländern – „geheimer Weihnachtsmann“.</li>
  <li><b>Engerl-Bengerl</b> sagt man vor allem in Bayern und Österreich: Wer gezogen hat, ist das „Engerl“ für sein „Bengerl“.</li>
  <li><b>White Elephant</b> oder Yankee Swap ist die amerikanische Spielart, bei der Geschenke getauscht und „geklaut“ werden – ähnlich wie <a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a>.</li>
</ul>

<h2>Wichteln heute</h2>
<p>Aus dem Brauch ist ein fester Teil der Adventszeit geworden: im Büro, in der Familie, im Verein und in der <a href="/wichteln-schule-kita/">Schulklasse</a>. Statt Zettel aus dem Hut lost man heute oft online aus – so zieht niemand sich selbst, und auch wer nicht vor Ort ist, kann mitmachen. Beliebte Varianten sind <a href="/schrottwichteln/">Schrottwichteln</a> mit kuriosen Fundstücken und das Würfelspiel auf der <a href="/weihnachtsfeier-ideen/">Weihnachtsfeier</a>.</p>
{CTA}
<p>Passende Reime für die Karte: <a href="/wichtelgedichte/">Wichtelgedichte</a> · Ideen fürs Geschenk: <a href="/geschenke-generator/">Geschenkfinder</a></p>
</article>'''
    body = body.replace('<p>Passende Reime für die Karte:', '<p>Mehr Wichtel-Wissen: <a href="/was-ist-ein-wichtel/">Was ist ein Wichtel?</a> · '
                        '<a href="/wie-funktioniert-wichteln/">Wie funktioniert Wichteln?</a> · <a href="/wichteln-varianten/">12 Wichtel-Varianten</a></p>\n<p>Passende Reime für die Karte:', 1)
    page('/woher-kommt-wichteln/', 'Woher kommt Wichteln? Julklapp, Secret Santa & Co.',
         'Woher kommt der Brauch des Wichtelns? Wichtel im Volksglauben, der Julklapp aus Skandinavien und Norddeutschland, Secret Santa und Engerl-Bengerl kurz erklärt.', body,
         crumb='Woher kommt Wichteln?', mascot='lupe')


def invite_page():
    qr = (SRC / 'grafik' / 'qr-wichtellos.svg').read_text(encoding='utf-8').strip()
    qr = qr.replace('<svg ', '<svg class="poster-qr" aria-hidden="true" ', 1)
    lines = '\n'.join('<li><span></span></li>' for _ in range(20))
    body = f'''<article>
<div class="no-print">
<h1>Wichteln Einladung: Vorlage zum Aushängen</h1>
<p class="lead">Aushang mit Teilnehmerliste für Büro, Lehrerzimmer, Verein oder Treppenhaus: ausdrucken, Datum und Budget eintragen, aufhängen – wer mitmachen will, schreibt sich ein. Ausgelost wird danach in 1 Minute online.</p>
<p><button type="button" class="btn-primary" onclick="window.print()">🖨️ Vorlage drucken</button></p>
</div>

<div class="poster">
  <img class="poster-mascot" src="/grafik/wichtel-geschenk.svg" alt="" width="120" height="152">
  <p class="poster-kicker">Achtung, Wichtel-Alarm! 🎁</p>
  <h2 class="poster-title">Wir wichteln!</h2>
  <div class="poster-fields">
    <p>Bescherung am: <span></span></p>
    <p>Budget: <span class="short"></span> €</p>
    <p>Eintragen bis: <span></span></p>
  </div>
  <p class="poster-sub">Wer macht mit? Einfach Namen eintragen:</p>
  <ol class="poster-list">
{lines}
  </ol>
  <div class="poster-foot">
    {qr}
    <p><b>Ausgelost wird online mit wichtellos.de</b><br>Jeder bekommt seinen geheimen Link aufs Handy. Wer sich drückt, bekommt Schrott. 😉</p>
  </div>
</div>

<div class="no-print">
<h2>So geht's</h2>
<ol>
  <li><b>Drucken</b> und Datum, Budget sowie den Anmeldeschluss eintragen.</li>
  <li><b>Aufhängen</b> – in der Kaffeeküche, im Lehrerzimmer oder am Schwarzen Brett.</li>
  <li><b>Namen abtippen</b> und auf <a href="/">wichtellos.de</a> auslosen. Jeder bekommt seinen geheimen Link per WhatsApp – oder ihr druckt <b>Wichtel-Lose mit QR-Code</b> zum Verteilen.</li>
</ol>
{CTA}
<p>Mehr Tipps fürs Team: <a href="/wichteln-im-buero/">Wichteln im Büro</a> · Spielideen: <a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a> und <a href="/schrottwichteln/">Schrottwichteln</a></p>
</div>
</article>'''
    page('/wichteln-einladung-vorlage/', 'Wichteln Einladung: Vorlage zum Aushängen (kostenlos)',
         'Kostenlose Wichteln-Einladung zum Ausdrucken: Aushang mit Teilnehmerliste für Büro, Schule und Verein. Danach in 1 Minute online auslosen.', body,
         crumb='Einladung zum Aushängen', body_class='poster-page')


SHARE_TEXT = ('Wichteln wir dieses Jahr? 🎄\nKostenlos auslosen, jeder bekommt seinen geheimen Link '
              'per WhatsApp, E-Mail oder zum Kopieren 🎁')


def share_page():
    """Kurze Adresse /teilen/ für Status, Posts und Aushänge: Weiterleiten mit fertigem Text (keine Daten, nicht in der Sitemap)."""
    full = f'{SHARE_TEXT}\n{DOMAIN}/'
    wa = 'https://wa.me/?text=' + quote(full, safe='')
    mail = 'mailto:?subject=' + quote('Wichteln wir dieses Jahr? 🎄', safe='') + '&body=' + quote(full, safe='')
    preview = esc(full).replace('\n', '<br>')
    body = f'''<article>
<h1>WichtelLos weiterleiten 📲</h1>
<p class="lead">Danke fürs Weitersagen! Die Nachricht ist schon fertig – du wählst nur noch aus, an wen sie geht.</p>
<div class="card">
  <p class="tip">{preview}</p>
  <p><a class="btn-primary big" href="{esc(wa)}">💬 Per WhatsApp weiterleiten</a></p>
  <div class="row2">
    <a class="btn-secondary" href="{esc(mail)}">✉️ Per E-Mail</a>
    <button type="button" class="btn-secondary" id="share-copy">🔗 Link kopieren</button>
  </div>
  <p><button type="button" class="btn-secondary big" id="share-more" hidden>📤 Andere App …</button></p>
</div>
<p>Selbst eine Gruppe auslosen? <a href="/">Zur Wichtel-Auslosung</a></p>
</article>
<script>
(() => {{
  const url = '{DOMAIN}/';
  const copyBtn = document.getElementById('share-copy');
  copyBtn.addEventListener('click', async () => {{
    try {{ await navigator.clipboard.writeText(url); }} catch {{
      const ta = document.createElement('textarea'); ta.value = url; document.body.append(ta); ta.select();
      try {{ document.execCommand('copy'); }} catch {{ /* nichts */ }} ta.remove();
    }}
    copyBtn.textContent = '✓ Kopiert'; setTimeout(() => {{ copyBtn.textContent = '🔗 Link kopieren'; }}, 1800);
  }});
  const more = document.getElementById('share-more');
  if (navigator.share) {{
    more.hidden = false;
    more.addEventListener('click', () => navigator.share({{ title: 'WichtelLos', text: {json.dumps(SHARE_TEXT, ensure_ascii=False)}, url }}).catch(() => {{}}));
  }}
}})();
</script>'''
    page('/teilen/', 'WichtelLos weiterleiten', 'Wichteln online auslosen – kostenlos und ohne Anmeldung. Hier mit einem Tipp an Freunde und Kollegen weiterleiten.',
         body, noindex=True, mascot='winkt')


# ---------- Onni verschenken (Toni 28.11.): Absender wählt Text → Empfänger wählt nur noch seinen Kanal ----------

ONNI_GESCHENK_URL = f'{DOMAIN}/onni/'
ONNI_GESCHENK_TEXTE = [  # Texte von Toni 28.11.
    ('oma', '👵 Für Oma & Opa (an Eltern und Enkel)',
     'Schaut mal, wen ich für euch entdeckt habe! 🎄✨ Das ist der kleine Wichtel Onni. Im Advent gibt es jeden Abend eine kostenlose '
     'kleine Geschichte von ihm – als Video und zum Anhören vor dem Schlafengehen. Ich dachte, das wäre eine schöne Überraschung für die Kleinen! 🥰'),
    ('freunde', '👨‍👩‍👧 Für Freunde & Familie',
     'Kleiner Advents-Tipp für euch 🦉❄️ Der kleine Wichtel Onni bringt 24 kostenlose Gute-Nacht-Geschichten und Videos mit! '
     'Perfekt zum Einkuscheln am Abend. Schaut mal rein:'),
    ('kurz', '⚡ Ganz kurz & knackig',
     'Ein kleines Adventsgeschenk für euch! 🎁✨ Jeden Abend öffnet sich ein kostenloses Türchen mit dem kleinen Wichtel Onni – '
     'zum Anschauen & Anhören:'),
]
ONNI_KANAELE = [  # (Symbol, Titel, Untertitel, Link)
    ('📺', 'Direkt hier ansehen', 'Im Browser, ohne App und ohne Anmeldung', '/onni-adventskalender/'),
    ('whatsapp', 'WhatsApp-Kanal', 'Jede neue Folge aufs Handy', 'https://whatsapp.com/channel/0029VbEUIyQ2v1Ivl9hGmF2Z'),
    ('spotify', 'Spotify', 'Gute-Nacht-Geschichte zum Hören', 'https://open.spotify.com/show/4SlLvid9eFpSNhi5XHzcTE'),
    ('🎧', 'Amazon Music', 'Gute-Nacht-Geschichte zum Hören', 'https://music.amazon.de/podcasts/cad99cfb-d856-4dfc-ac25-3b03c2c006ab'),
    ('youtube', 'YouTube', 'Alle Videos abonnieren', 'https://www.youtube.com/@WichtelLos?sub_confirmation=1'),
    ('instagram', 'Instagram', 'Onni folgen', 'https://www.instagram.com/wichtellos/'),
    ('tiktok', 'TikTok', 'Onni folgen', 'https://www.tiktok.com/@wichtellos'),
    ('⬇️', 'Für Tonie & Yoto', 'Folge 1 als MP3 herunterladen', '/fotos/onni/onni-folge-01.mp3'),
    ('🔔', 'Jeden Abend erinnern', 'Termin in den Handy-Kalender', '/onni-erinnerung.ics'),
]
ONNI_GESCHENK_CSS = '''<style>
.og-kanaele{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:16px 0}
.og-kanal{display:flex;align-items:center;gap:12px;padding:14px 16px;border:2px solid #e6dccd;border-radius:14px;background:#fff;color:inherit;text-decoration:none}
.og-kanal:hover,.og-kanal:focus{border-color:var(--primary)}
.og-kanal .og-sym{font-size:1.7rem;width:2rem;text-align:center;flex:none}
.og-kanal .og-sym svg{width:1.8rem;height:1.8rem}
.og-kanal b{display:block;font-size:1.05rem}.og-kanal small{color:#6b5f52}
.og-kanal.og-erst{border-color:var(--primary);background:#fff7f5}
.og-texte label{display:block;border:2px solid #e6dccd;border-radius:14px;padding:12px 14px;margin:10px 0;background:#fff;cursor:pointer}
.og-texte input{width:auto;display:inline-block;margin:0 8px 0 0;vertical-align:middle}.og-texte label:has(input:checked){border-color:var(--primary);background:#fff7f5}
.og-texte .og-txt{display:block;margin-top:6px;font-size:.95rem;color:#4a4036}
</style>'''


def onni_wald_page():
    """/onni/ ganzjährig (28.12.): gleiche Kanäle wie im Advent, ohne Termin-Erinnerung und ohne Weihnachts-Texte."""
    neu = {'WhatsApp-Kanal': 'Neues von Onni aufs Handy', 'Spotify': 'Onnis Geschichten zum Hören', 'Amazon Music': 'Onnis Geschichten zum Hören',
           'Direkt hier ansehen': 'Alle 24 Geschichten, ohne App und ohne Anmeldung'}
    return [(s, t, neu.get(t, st), u) for s, t, st, u in ONNI_KANAELE if not u.endswith('.ics')], f'''<h1>🍄 Onni besucht dich aus dem Wichtelwald</h1>
{ai_photo('onni-schreibt', 'Onni sitzt im Wald auf einem Pilz und schreibt in sein kleines Buch')}
<p class="lead">Das ist <b>Onni</b>, ein kleiner Wichtel aus dem Wichtelwald. Im Dezember ist er hinter einer Wichteltür eingezogen und hat 24 Abenteuer erlebt. Du kannst sie alle ansehen und anhören, so oft du magst. <b>Kostenlos und ohne Anmeldung.</b></p>
<p>Den Adventskalender gibt es nächstes Jahr wieder. Bis dahin meldet sich Onni immer wieder aus dem Wichtelwald. Dranbleiben lohnt sich! 💚</p>
<h2>Wo möchtest du Onni sehen oder hören?</h2>'''


def onni_geschenk_page():
    """/onni/ = Empfänger-Seite: kurze Adresse aus der Verschenk-Nachricht, nur Kanal wählen (noindex, keine Werbung)."""
    def sym(s):
        return ICONS[s] if s in ICONS else s
    kanaele, kopf = onni_wald_page() if WALD_TEXTE else (ONNI_KANAELE, None)
    karten = '\n'.join(
        f'<a class="og-kanal{" og-erst" if i == 0 else ""}" href="{esc(u)}"'
        + ('' if u.startswith('/') else ' target="_blank" rel="noopener"')
        + (' download' if u.endswith('.mp3') else '')
        + f'><span class="og-sym">{sym(s)}</span><span><b>{esc(t)}</b><small>{esc(st)}</small></span></a>'
        for i, (s, t, st, u) in enumerate(kanaele))
    body = f'''{ONNI_GESCHENK_CSS}<article>
<h1>🎁 Ein kleines Adventsgeschenk für dich</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel mit roter Mütze hält ein kleines Geschenk mit roter Schleife vor dem Weihnachtsbaum')}
<p class="lead">Das ist <b>Onni</b>, ein kleiner Wichtel aus dem verschneiten Wichtelwald. Im Advent zieht er hinter einer Wichteltür ein und erlebt jeden Abend ein neues Abenteuer – als kurzes Video und als Gute-Nacht-Geschichte zum Hören. <b>Kostenlos und ohne Anmeldung.</b></p>
<h2>Wo möchtest du Onni sehen oder hören?</h2>
<p>Tipp einfach auf deinen Lieblingsplatz:</p>
<div class="og-kanaele">
{karten}
</div>
<p class="tip">🎄 Du kennst noch jemanden, der sich über Onni freut? <a href="/onni-verschenken/">Onni weiterverschenken →</a></p>
<p class="hint">Video und Stimmen sind mit Hilfe von KI erstellt. Für zu Hause, Kita und Schule kostenlos.</p>
</article>'''
    if WALD_TEXTE:
        body = re.sub(r'<h1>.*?<h2>.*?</h2>', lambda m: kopf, body, count=1, flags=re.S).replace('🎄 Du kennst', '🍄 Du kennst')
        page('/onni/', 'Onni aus dem Wichtelwald: 24 Geschichten kostenlos',
             'Der kleine Wichtel Onni hat 24 Abenteuer erlebt. Alle kostenlos zum Ansehen und Anhören. Wähle einfach, wo du Onni sehen oder hören möchtest.',
             body, noindex=True)
        return
    page('/onni/', 'Ein Adventsgeschenk für dich: Onnis Adventskalender',
         'Der kleine Wichtel Onni erlebt im Advent jeden Abend ein neues Abenteuer – kostenlos als Video und Gute-Nacht-Geschichte. Wähle einfach, wo du Onni sehen oder hören möchtest.',
         body, noindex=True)


def onni_verschenken_page():
    """/onni-verschenken/ = Absender-Seite: Text wählen, per WhatsApp/E-Mail/Teilen verschicken. Link führt auf /onni/."""
    wahl = '\n'.join(
        f'<label><input type="radio" name="og-text" value="{k}"{" checked" if i == 0 else ""}><b>{esc(t)}</b>'
        f'<span class="og-txt">{esc(txt)}<br>👉 {ONNI_GESCHENK_URL}</span></label>'
        for i, (k, t, txt) in enumerate(ONNI_GESCHENK_TEXTE))
    texte = {k: f'{txt}\n👉 {ONNI_GESCHENK_URL}' for k, _, txt in ONNI_GESCHENK_TEXTE}
    body = f'''{ONNI_GESCHENK_CSS}<article>
<h1>🎁 Onni verschenken</h1>
{ai_photo('wichtel3d-umschlag', 'Plüsch-Wichtel mit roter Mütze hält einen Briefumschlag mit rotem Siegel in einer gemütlichen Werkstatt')}
<p class="lead">Onnis Adventskalender ist kostenlos – und ein schönes kleines Geschenk für Kinder, Enkel, Nichten, Neffen und Lieblingsmenschen. Such dir einen Text aus und schick ihn weiter. <b>Der Empfänger tippt auf den Link und wählt nur noch aus, wo er Onni sehen oder hören möchte</b>: direkt im Browser, Spotify, Amazon Music, YouTube, Instagram, TikTok oder als MP3 für Tonie und Yoto.</p>
<h2>1. Text aussuchen</h2>
<div class="og-texte">
{wahl}
</div>
<h2>2. Verschicken</h2>
<div class="share-row">
<a class="sh-wa" id="og-wa" href="#" target="_blank" rel="noopener">{ICONS["whatsapp"]}Per WhatsApp schicken</a>
<a class="sh-mail" id="og-mail" href="#">{ICONS["mail"]}Per E-Mail schicken</a>
<button type="button" id="og-copy">{ICONS["link"]}<span>Text kopieren</span></button>
<button type="button" id="og-share" hidden>📤 <span>Andere App …</span></button>
</div>
<p>So sieht es beim Empfänger aus: <a href="/onni/">wichtellos.de/onni</a></p>
</article>
<script>
(() => {{
  const T = {json.dumps(texte, ensure_ascii=False)};
  const wa = document.getElementById('og-wa'), mail = document.getElementById('og-mail');
  const copy = document.getElementById('og-copy'), more = document.getElementById('og-share');
  const text = () => T[(document.querySelector('input[name="og-text"]:checked') || {{}}).value || 'oma'];
  const upd = () => {{
    wa.href = 'https://wa.me/?text=' + encodeURIComponent(text());
    mail.href = 'mailto:?subject=' + encodeURIComponent('Ein kleines Adventsgeschenk für euch 🎁') + '&body=' + encodeURIComponent(text());
  }};
  document.querySelectorAll('input[name="og-text"]').forEach(r => r.addEventListener('change', upd));
  upd();
  copy.addEventListener('click', async () => {{
    try {{ await navigator.clipboard.writeText(text()); }} catch {{
      const ta = document.createElement('textarea'); ta.value = text(); document.body.append(ta); ta.select();
      try {{ document.execCommand('copy'); }} catch {{ /* nichts */ }} ta.remove();
    }}
    copy.querySelector('span').textContent = '✓ Kopiert';
    setTimeout(() => {{ copy.querySelector('span').textContent = 'Text kopieren'; }}, 1800);
  }});
  if (navigator.share) {{
    more.hidden = false;
    more.addEventListener('click', () => navigator.share({{ text: text() }}).catch(() => {{}}));
  }}
}})();
</script>'''
    page('/onni-verschenken/', 'Onni verschenken: Adventskalender kostenlos weiterschicken',
         'Onnis Adventskalender kostenlos verschenken: Text aussuchen und per WhatsApp oder E-Mail an Kinder, Enkel und Freunde schicken. Der Empfänger wählt nur noch, wo er Onni sehen oder hören möchte.',
         body)


# ---------- Rechtliches (Entwürfe) ----------

COMPANY = ('KOLL Commerce UG (haftungsbeschränkt)<br>Leuchtenfabrik · Haus A, 1. Etage<br>'
           'Edisonstraße 63<br>12459 Berlin<br>Deutschland')


def legal_pages():
    impressum = f"""<article>
<h1>Impressum</h1>
<h2>Angaben gemäß § 5 DDG</h2>
<p>{COMPANY}</p>
<p>Vertreten durch den Geschäftsführer: Antonio Koll</p>
<h2>Kontakt</h2>
<p>E-Mail: <a href="mailto:wichtellos@mailbox.org">wichtellos@mailbox.org</a><br>Telefon: +49 151 29522767</p>
<h2>Registereintrag</h2>
<p>Amtsgericht Charlottenburg, HRB 277995 B</p>
<h2>Umsatzsteuer-ID</h2>
<p>Umsatzsteuer-Identifikationsnummer gemäß § 27a UStG: DE457547328</p>
<h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
<p>Antonio Koll, Anschrift wie oben</p>
<h2>Hinweis zu Werbelinks</h2>
<p>Diese Website enthält Affiliate-Links, die mit einem Sternchen (*) gekennzeichnet sind. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
</article>"""
    page('/impressum/', 'Impressum | WichtelLos', 'Impressum von WichtelLos.', impressum)

    widerruf = """<article>
<h1>Widerrufsbelehrung</h1>
<p><strong>Widerrufsbelehrung für digitale Inhalte (persönlicher Videogruß von Onni)</strong></p>
<h2>Widerrufsrecht</h2>
<p>Sie haben das Recht, binnen vierzehn Tagen ohne Angabe von Gründen diesen Vertrag zu widerrufen. Die Widerrufsfrist beträgt vierzehn Tage ab dem Tag des Vertragsabschlusses.</p>
<p>Um Ihr Widerrufsrecht auszuüben, müssen Sie uns (KOLL Commerce UG (haftungsbeschränkt), Edisonstraße 63, 12459 Berlin, Telefon +49 151 29522767, E-Mail <a href="mailto:wichtellos@mailbox.org">wichtellos@mailbox.org</a>) mittels einer eindeutigen Erklärung (z. B. ein mit der Post versandter Brief oder eine E-Mail) über Ihren Entschluss, diesen Vertrag zu widerrufen, informieren. Sie können dafür das unten stehende Muster-Widerrufsformular verwenden, das jedoch nicht vorgeschrieben ist.</p>
<p>Zur Wahrung der Widerrufsfrist reicht es aus, dass Sie die Mitteilung über die Ausübung des Widerrufsrechts vor Ablauf der Widerrufsfrist absenden.</p>
<h2>Folgen des Widerrufs</h2>
<p>Wenn Sie diesen Vertrag widerrufen, haben wir Ihnen alle Zahlungen, die wir von Ihnen erhalten haben, unverzüglich und spätestens binnen vierzehn Tagen ab dem Tag zurückzuzahlen, an dem die Mitteilung über Ihren Widerruf dieses Vertrags bei uns eingegangen ist. Für diese Rückzahlung verwenden wir dasselbe Zahlungsmittel, das Sie bei der ursprünglichen Transaktion eingesetzt haben, es sei denn, mit Ihnen wurde ausdrücklich etwas anderes vereinbart; in keinem Fall werden Ihnen wegen dieser Rückzahlung Entgelte berechnet.</p>
<h2>Vorzeitiges Erlöschen des Widerrufsrechts</h2>
<p>Ihr Widerrufsrecht erlischt vorzeitig, wenn wir mit der Erstellung des Videogrußes begonnen haben, nachdem Sie ausdrücklich zugestimmt haben, dass wir vor Ablauf der Widerrufsfrist beginnen, Sie Ihre Kenntnis davon bestätigt haben, dass Sie durch Ihre Zustimmung mit Beginn der Vertragserfüllung Ihr Widerrufsrecht verlieren, und wir Ihnen eine Bestätigung des Vertrags zur Verfügung gestellt haben.</p>
<h2>Muster-Widerrufsformular</h2>
<p>(Wenn Sie den Vertrag widerrufen wollen, dann füllen Sie bitte dieses Formular aus und senden Sie es zurück.)</p>
<p>An KOLL Commerce UG (haftungsbeschränkt), Edisonstraße 63, 12459 Berlin, E-Mail <a href="mailto:wichtellos@mailbox.org">wichtellos@mailbox.org</a>:</p>
<p>Hiermit widerrufe(n) ich/wir (*) den von mir/uns (*) abgeschlossenen Vertrag über die Bereitstellung der folgenden digitalen Inhalte: ______<br>Bestellt am (*) / erhalten am (*): ______<br>Name des/der Verbraucher(s): ______<br>Anschrift des/der Verbraucher(s): ______<br>Unterschrift des/der Verbraucher(s) (nur bei Mitteilung auf Papier): ______<br>Datum: ______<br>(*) Unzutreffendes streichen.</p>
</article>"""
    page('/widerruf/', 'Widerrufsbelehrung | WichtelLos', 'Widerrufsbelehrung für den persönlichen Videogruß von Onni (digitale Inhalte).', widerruf)

    datenschutz = f"""<article>
<h1>Datenschutzerklärung</h1>
<h2>1. Verantwortlicher</h2>
<p>{COMPANY}<br>E-Mail: <a href="mailto:wichtellos@mailbox.org">wichtellos@mailbox.org</a></p>

<h2>2. Das Wichtigste in Kürze</h2>
<p>Wir verarbeiten so wenig Daten wie möglich. Es gibt kein Benutzerkonto, keine Analyse- oder Tracking-Werkzeuge und wir setzen keine Cookies.</p>

<h2>3. Hosting und Server-Protokolle</h2>
<p>Diese Website wird über GitHub Pages bereitgestellt, einen Dienst der GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA. Beim Aufruf einer Seite verarbeitet GitHub technisch notwendige Daten, insbesondere die IP-Adresse, aufgerufene Seite, Zeitpunkt des Zugriffs und Browserangaben, um die Website sicher und stabil auszuliefern und Angriffe abzuwehren. Wir selbst erhalten diese Daten nicht. Wie lange GitHub diese Server-Protokolle speichert, legt GitHub fest; darauf haben wir keinen Einfluss. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt in der sicheren und zuverlässigen Bereitstellung der Website.</p>
<p>Dabei können Daten in die USA übermittelt werden. GitHub ist nach dem EU-US Data Privacy Framework zertifiziert (Angemessenheitsbeschluss der EU-Kommission, Art. 45 DSGVO); ergänzend verwendet GitHub Standardvertragsklauseln. Näheres in der Datenschutzerklärung von GitHub: <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">docs.github.com</a>.</p>
<p>Die Domain wird bei der IONOS SE, Elgendorfer Str. 57, 56410 Montabaur, verwaltet (Namensauflösung, DNS).</p>

<h2>4. Die Wichtel-Auslosung</h2>
<p>Namen, Tipps zu einzelnen Personen, Gruppenname, Budget, Datum und Nachricht, die du in das Formular einträgst, werden ausschließlich in deinem Browser verarbeitet. Die Zuteilung wird codiert in den persönlichen Links gespeichert, und zwar im Teil nach dem #-Zeichen. Diesen Teil überträgt der Browser beim Aufruf nicht an unseren Server – wir erhalten von den Namen und Zuteilungen keine Kenntnis.</p>
<p>Genauso funktionieren der Wichtelgruß (/wichtelgruss/), das Päckchen (/paeckchen-verschicken/), der Wunschzettel (/wunschzettel/) und das Rubbellos (/rubbellos/): Texte, Namen und Wünsche stecken nur im Link nach dem #-Zeichen, die Grußkarte als Bild entsteht in deinem Browser. Auch die Kalenderdatei zur Bescherung erzeugt dein Browser selbst. Nichts davon wird an uns übertragen oder bei uns gespeichert.</p>
<p>Wenn du Links per WhatsApp oder E-Mail verschickst, gelten dafür die Datenschutzbestimmungen des jeweiligen Dienstes.</p>

<h2>5. Speicherung im Browser (Local Storage)</h2>
<p>Damit dein Entwurf und die zuletzt erzeugten Links nicht verloren gehen, werden sie im Local Storage deines Browsers gespeichert. Dasselbe gilt für die Merkliste im Geschenke-Generator (/geschenke-generator/) und auf der Startseite für Onnis Wichtelwald (gefundene Kekse, Geräusche an oder aus, schon einmal da gewesen). Diese Daten bleiben auf deinem Gerät und werden nicht an uns übertragen. Du kannst sie jederzeit über die Einstellungen deines Browsers löschen. Die Speicherung ist für die von dir gewünschte Funktion erforderlich (§ 25 Abs. 2 Nr. 2 TDDDG).</p>

<h2>6. Werbelinks zu Amazon, Links zu Ko-fi und zu unserem Shop</h2>
<p>Mit Sternchen (*) gekennzeichnete Links führen zu Amazon.de. Auf unserer Website werden dabei keine Cookies gesetzt. Erst wenn du einen solchen Link anklickst, verarbeitet Amazon (Amazon Europe Core S.à r.l., Luxemburg) Daten, unter anderem mithilfe von Cookies, um eine Provision zuordnen zu können. Näheres findest du in der Datenschutzerklärung von Amazon.</p>
<p>Der Knopf „WichtelLos unterstützen“ ist ein einfacher Link zu Ko-fi (Ko-fi Labs Limited, Vereinigtes Königreich). Auf unserer Website wird dabei nichts von Ko-fi geladen. Erst wenn du den Link anklickst und dort bezahlst, verarbeiten Ko-fi und der gewählte Zahlungsdienst (z. B. PayPal) deine Daten nach ihren eigenen Datenschutzerklärungen.</p>
<p>Die Links auf der Seite „Wichtel-Tassen“ (/wichtel-tassen/) führen zu unserem Shop bei Spreadshirt (wichtellos.myspreadshop.de). Auch das sind einfache Links: Auf unserer Website wird nichts von Spreadshirt geladen. Erst wenn du einen Link anklickst, gilt die Datenschutzerklärung von Spreadshirt. Bestellst du dort, ist die sprd.net AG (Leipzig) dein Vertragspartner und verarbeitet deine Bestelldaten; wir erhalten keine Daten von dir.</p>

<h2>7. Bestellungen über Ko-fi (persönlicher Videogruß)</h2>
<p>Wenn du bei uns über Ko-fi einen persönlichen Videogruß bestellst, verarbeiten wir die Angaben aus deiner Bestellung: deinen Namen und deine E-Mail-Adresse (übermittelt von Ko-fi), den Vornamen des Empfängers, die Anrede und deinen Wunschtext. Zweck ist die Erstellung und Lieferung des Videos (Art. 6 Abs. 1 lit. b DSGVO). Ko-fi Labs Limited (Vereinigtes Königreich) betreibt die Bestellseite, die Zahlung läuft über PayPal oder Stripe; es gelten zusätzlich deren Datenschutzhinweise. Für die Sprachausgabe übermitteln wir Vorname und Wunschtext an einen KI-Dienst von Google (Google Ireland Limited). Wunschtext und Video löschen wir spätestens 60 Tage nach der Lieferung; Rechnungsdaten bewahren wir wegen gesetzlicher Pflichten bis zu 10 Jahre auf.</p>

<h2>8. Links zu Instagram, Pinterest, TikTok, YouTube, Spotify und Amazon Music</h2>
<p>Im Fußbereich und auf der Seite „Onnis Adventskalender“ verlinken wir auf unsere Profile bei Instagram, Pinterest, Facebook, TikTok, YouTube, Spotify, WhatsApp und X sowie auf unseren Podcast bei Amazon Music, außerdem auf unseren Assistenten „Onni“ in ChatGPT (OpenAI). Das sind einfache Links: Auf unserer Website werden keine Inhalte, Skripte oder Schaltflächen dieser Dienste geladen, und es werden keine Daten an sie übertragen. Erst wenn du einen Link anklickst, gelten die Datenschutzbestimmungen des jeweiligen Anbieters.</p>

<h2>9. Kontakt per E-Mail</h2>
<p>Wenn du uns per E-Mail schreibst, verarbeiten wir deine Angaben, um deine Anfrage zu beantworten (Art. 6 Abs. 1 lit. b bzw. f DSGVO). Die Daten werden gelöscht, sobald sie dafür nicht mehr benötigt werden.</p>

<h2>10. Deine Rechte</h2>
<p>Du hast das Recht auf Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch (Art. 21). Außerdem kannst du dich bei einer Datenschutz-Aufsichtsbehörde beschweren (Art. 77 DSGVO). Für uns zuständig ist die Berliner Beauftragte für Datenschutz und Informationsfreiheit, Alt-Moabit 59–61, 10555 Berlin, <a href="https://www.datenschutz-berlin.de/" rel="noopener">datenschutz-berlin.de</a>.</p>
<p>Stand: Dezember 2026</p>
</article>"""
    page('/datenschutz/', 'Datenschutzerklärung | WichtelLos', 'Datenschutzerklärung von WichtelLos.', datenschutz)


BUDGET_LINKS = ', '.join(f'<a href="/wichtelgeschenke-unter-{b}-euro/">{b}</a>' for b in GIFT_BUDGETS[:-1]) + \
    f' und <a href="/wichtelgeschenke-unter-{GIFT_BUDGETS[-1]}-euro/">{GIFT_BUDGETS[-1]}</a>'

# Sichtbare FAQ und FAQPage-Daten kommen aus dieser einen Liste (Antworten dürfen Links enthalten)
FAQ = [
    ('Was ist Wichteln?', ERKL_GROSS + ' Beliebt im Büro, in der Familie, im Freundeskreis und in der Schule. ' + LINK_GROSS
     + ' · Für Kinder: <a href="/onni-adventskalender/#was-ist-ein-wichtel">Was ist ein Wichtel? (Video, 2:42)</a>'
     + ' · Regeln Schritt für Schritt: <a href="/wie-funktioniert-wichteln/">Wie funktioniert Wichteln?</a>'),
    ('Woher kommt das Wichteln?', 'Das Wort kommt von „Wicht“ – im Altdeutschen einfach ein kleines Wesen. Wichtel sind Hausgeister aus Sagen und Märchen, die heimlich Gutes tun und nie gesehen werden wollen; in Dänemark heißen sie Nisse – nach Niels, der dänischen Form von Nikolaus –, in Schweden Tomte. Daraus entstand der Brauch, sich in der Adventszeit gegenseitig heimlich zu beschenken. Mehr dazu: <a href="/woher-kommt-wichteln/">Woher kommt Wichteln?</a> · <a href="/was-ist-ein-wichtel/">Was ist ein Wichtel?</a>'),
    ('Was ist ein Wichtelgenerator?', 'Ein Wichtelgenerator (auch Wichtel-Generator oder Losgenerator) lost automatisch aus, wer wen beschenkt – zufällig, fair und ohne Zettelziehen. WichtelLos ist so ein Wichtelgenerator: kostenlos, ohne Anmeldung und mit geheimem Link für jede Person.'),
    ('Wichteln, Julklapp, Secret Santa – was ist der Unterschied?', 'Keiner: Es sind verschiedene Namen für dasselbe Spiel. Julklapp sagt man vor allem in Norddeutschland und Skandinavien, Secret Santa ist der englische Name. Auslosen könnt ihr alle Varianten hier. Mehr zur Geschichte: <a href="/woher-kommt-wichteln/">Woher kommt Wichteln?</a>'),
    ('Wie läuft Wichteln ab?', 'In 5 Schritten: 1. Gruppe zusammenstellen. 2. Budget und Termin für die Bescherung festlegen. 3. Auslosen, wer wen beschenkt – zum Beispiel hier online. 4. Geschenk besorgen, verpacken und mit dem Namen des Beschenkten beschriften. 5. Bescherung: Alle Geschenke werden gemeinsam übergeben und ausgepackt. Ob ihr danach verratet, wer wessen Wichtel war, entscheidet ihr.'),
    ('Welche Regeln gelten beim Wichteln?', 'Die wichtigsten: Jeder beschenkt genau eine Person. Niemand verrät vorher, wen er gezogen hat. Alle halten sich an das vereinbarte Budget. Und das Geschenk sollte zur Person passen – im Zweifel lieber etwas Kleines zum Naschen oder Wohlfühlen als einen Scherzartikel. Lustige Spiel-Varianten sind <a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a> und <a href="/schrottwichteln/">Schrottwichteln</a>.'),
    ('Wie funktioniert Wichteln online?', 'Namen eintragen, auslosen, fertig. Jede Person bekommt einen eigenen Link. Wer ihn öffnet, sieht nur, wen er selbst beschenkt.'),
    ('Muss ich mich anmelden?', 'Nein. Weder du noch die anderen brauchen ein Konto oder eine E-Mail-Adresse.'),
    ('Was unterscheidet WichtelLos von Wichtel-o-mat oder Wichtelator?', 'Alle drei sind kostenlos. Bei WichtelLos braucht aber niemand ein Konto oder eine E-Mail-Adresse: Jeder bekommt einfach seinen eigenen geheimen Link, und nichts wird auf einem Server gespeichert. Den ausführlichen Vergleich findest du unter <a href="/wichtel-generator-vergleich/">Wichtel-Generatoren im Vergleich</a>.'),
    ('Gibt es eine Wichtel-App?', 'Ihr braucht keine App: WichtelLos läuft direkt im Browser, auf jedem Handy, Tablet und Computer. Wer möchte, legt sich die Seite als Lesezeichen oder auf den Startbildschirm.'),
    ('Kann ich Onni auch in ChatGPT fragen?', 'Ja. Onni hat einen eigenen Assistenten in ChatGPT. Er beantwortet Fragen zum Wichteln, zum Auslosen und zu Geschenkideen: <a href="https://chatgpt.com/b/wichtellos-de" rel="noopener">chatgpt.com/b/wichtellos-de</a>'),
    ('Wie viele Personen können mitmachen?', 'Ab 3 und bis zu 100 Personen – vom kleinen Freundeskreis bis zum großen Team oder Verein.'),
    ('Sieht der Organisator, wer wen zieht?', 'Nein. Nach dem Auslosen siehst du nur die Links, nicht wer wen gezogen hat – das zeigt erst der jeweilige Link. Tipp: Wer selbst mitmacht, öffnet einfach nur den eigenen Link – dann bleibt es auch für ihn eine Überraschung.'),
    ('Werden unsere Namen gespeichert?', 'Nicht auf unserem Server. Die Zuteilung steckt codiert im Link selbst, im Teil nach dem #-Zeichen – den schickt der Browser nicht an den Server. Damit nichts verloren geht, merkt sich nur dein eigener Browser deinen Entwurf und die zuletzt erzeugten Links.'),
    ('Kann ich Wünsche oder Tipps für den Wichtel hinterlegen?', 'Ja. Tippe neben einem Namen auf „💡 Tipp“ und notiere z. B. „mag Tee, liebt Katzen“. Den Tipp sieht nur, wer diese Person zieht – zusammen mit passenden Geschenkideen. Auch Tipps stecken nur im Link und landen nicht auf unserem Server.'),
    ('Kann ich die Wichtel-Lose ausdrucken?', 'Ja. Nach dem Auslosen auf „Lose anzeigen und drucken“ tippen: Jede Person bekommt ein Los mit ihrem Namen außen und einem QR-Code innen. Ausschneiden, falten, verteilen – wer seinen Code scannt, sieht, wen er beschenkt. Die QR-Codes entstehen direkt in deinem Browser. Für Kinder ohne Handy gibt es Lose mit dem Namen innen, mehr unter <a href="/wichteln-schule-kita/">Wichteln in Schule und Kita</a>.'),
    ('Können Paare ausgeschlossen werden?', 'Ja. Unter „Ausschlüsse“ legst du fest, wer wen nicht ziehen darf – in beide Richtungen.'),
    ('Geht Wichteln auch mit 3 Personen oder einer ungeraden Anzahl?', 'Ja. Ab 3 Personen funktioniert es, und die Anzahl muss nicht gerade sein: Es wird nicht paarweise getauscht, sondern jeder beschenkt einfach eine andere Person. Bei 5 Personen gibt es also 5 Geschenke. Niemand zieht sich selbst – darauf achtet die Auslosung automatisch.'),
    ('Kann ich jemanden nachträglich hinzufügen?', 'Ja: Person ergänzen, neu auslosen und allen die neuen Links schicken. Die alten Links funktionieren weiter und zeigen die alte Auslosung – deshalb wirklich allen die neuen Links schicken.'),
    ('Was passiert, wenn jemand seinen Link verliert?', 'Öffne WichtelLos auf dem Gerät, auf dem du ausgelost hast, und tippe auf „Letzte Auslosung wieder anzeigen“. Dort kannst du den Link erneut verschicken.'),
    ('Wann sollte man auslosen?', 'Am besten 2 bis 4 Wochen vor der Bescherung. Dann bleibt genug Zeit, ein passendes Geschenk zu finden oder zu bestellen. Für Wichteln Anfang Dezember also spätestens Mitte November auslosen.'),
    ('Wie viel sollte ein Wichtelgeschenk kosten?', f'Häufig sind es 5 bis 20 Euro, im Büro meist 10 Euro. Wichtig ist, dass sich alle vorher auf ein Budget einigen. Ideen findest du bei unseren Wichtelgeschenken unter {BUDGET_LINKS} Euro.'),
    ('Funktioniert das auch für Wichteln im Büro oder per Videocall?', 'Ja. Die Links funktionieren auf jedem Handy und Computer, niemand muss vor Ort sein. Ideal auch für Teams im Homeoffice. Tipps zu Budget, Regeln und Ablauf findest du unter <a href="/wichteln-im-buero/">Wichteln im Büro</a>.'),
    ('Kann man auch wichteln, ohne sich zu treffen?', 'Ja. Ihr lost online aus, jeder schickt sein Geschenk per Post direkt an die Person, die er gezogen hat, und beim Auspacken seid ihr per Videocall verbunden. Wichtig: Adressen vorher austauschen und den Versand rechtzeitig planen – Anfang Dezember ist die Post voll. Ist beim Auslosen ein Datum eingetragen, kann jeder den Termin von der Seite seines geheimen Links direkt in den Kalender übernehmen.'),
    ('Wie bleibt geheim, wer wessen Wichtel ist?', 'Online ausgelost sieht jeder nur, wen er selbst beschenkt. Auf das Geschenk kommt nur der Name des Beschenkten, nicht der eigene. Lass es von jemand anderem abgeben oder leg es unbemerkt zu den anderen. Und die Karte schreibst du am besten am Computer oder mit verstellter Schrift – Reime dafür gibt es bei den <a href="/wichtelgedichte/">Wichtelgedichten</a>.'),
    ('Funktioniert WichtelLos auch in Österreich und der Schweiz?', 'Ja, überall, wo Deutsch gesprochen wird – egal ob ihr Wichteln, Engerl-Bengerl oder Julklapp sagt. Das Budget kannst du in Euro oder Franken eintragen, zum Beispiel „20 CHF“. Die Geschenkideen führen zu Amazon.de, das nach Österreich und bei vielen Artikeln auch in die Schweiz liefert.'),
    ('Ist WichtelLos wirklich kostenlos?', 'Ja, komplett. Wir finanzieren uns über Werbelinks zu Geschenkideen. Für dich ändert sich am Preis nichts.'),
]

# Diese Fragen sind sofort sichtbar, alle anderen unter „Alle Fragen anzeigen“ (Toni 04.11.: Startseite kürzer).
# Im FAQPage-Schema stehen weiter alle Fragen – der Text ist auch zugeklappt auf der Seite (wortgleich).
FAQ_TOP = ['Was ist Wichteln?', 'Wie läuft Wichteln ab?', 'Wie funktioniert Wichteln online?', 'Muss ich mich anmelden?',
           'Werden unsere Namen gespeichert?', 'Können Paare ausgeschlossen werden?', 'Kann ich die Wichtel-Lose ausdrucken?',
           'Was passiert, wenn jemand seinen Link verliert?']

HOW_TO = [
    ('✏️', 'Ausfüllen', 'Gruppe, Teilnehmer und auf Wunsch Ausschlüsse eintragen (Schritt 1 bis 3 oben).'),
    ('🎲', 'Auslosen', 'Ein Klick auf „Jetzt auslosen“, und jeder bekommt einen eigenen geheimen Link.'),
    ('📲', 'Links verschicken', 'Per WhatsApp, E-Mail oder kopieren. Jeder sieht nur, wen er selbst beschenkt.'),
]


# Geschenkideen nach Person (Toni 19.11.: Reichweite – Startseite, geheimer Link, Geschenkfinder verlinken die Ratgeber)
PERSONEN = [('👔', 'Männer', '/geschenke-fuer-maenner/'), ('💐', 'Frauen', '/geschenke-fuer-frauen/'),
            ('💼', 'Kollegen', '/wichtelgeschenke-fuer-kollegen/'), ('👵', 'Oma & Opa', '/geschenke-fuer-oma-und-opa/'),
            ('🎧', 'Teenager', '/wichtelgeschenke-fuer-teenager/'), ('🧸', 'Kinder', '/wichtelgeschenke-fuer-kinder/'),
            ('🍎', 'Erzieherin', '/geschenke-fuer-erzieherin/'), ('🎯', 'Spiele', '/gesellschaftsspiele-verschenken/'),
            ('😂', 'Lustig', '/lustige-wichtelgeschenke/'), ('⏰', 'Last Minute', '/last-minute-wichtelgeschenke/')]


def personen_chips():
    return '<nav class="personen" aria-label="Geschenkideen nach Person">' + ''.join(
        f'<a class="chip" href="{h}">{i} {esc(t)}</a>' for i, t, h in PERSONEN) + '</nav>'


def faq_html():
    steps = '\n'.join(f'      <li data-i="{i}"><b>{esc(h)}</b> – {esc(x)}</li>' for i, h, x in HOW_TO)
    assert all(any(q == t for q, _ in FAQ) for t in FAQ_TOP), 'FAQ_TOP passt nicht zu FAQ'
    item = lambda q, a: f'      <details><summary>{esc(q)}</summary>\n        <p>{a}</p></details>'
    top = sorted((x for x in FAQ if x[0] in FAQ_TOP), key=lambda x: FAQ_TOP.index(x[0]))
    rest = [x for x in FAQ if x[0] not in FAQ_TOP]
    items = '\n'.join(item(q, a) for q, a in top) + (
        f'\n      <details class="faq-more"><summary>Alle Fragen anzeigen ({len(rest)} weitere)</summary>\n'
        + '\n'.join(item(q, a) for q, a in rest) + '\n      </details>' if rest else '')
    return f'''    <section class="how" id="so-gehts">
      <h2>So funktioniert's</h2>
      {video_block()}
      <ol>
{steps}
      </ol>
    </section>

    <section class="zufall" id="zufallsgenerator">
      <h2>Wichtel-Zufallsgenerator: Namen online ziehen</h2>
      <p>WichtelLos ersetzt Zettel und Mütze: Ihr tragt die Namen ein, der Zufallsgenerator lost aus, wer wen beschenkt – fair und in einer Sekunde. Niemand zieht sich selbst, Paare könnt ihr ausschließen, und jede Person bekommt ihr Los als eigenen Link.</p>
      <ul>
        <li><b>Wichteln online auslosen</b> – ohne Anmeldung und ohne die E-Mail-Adressen der anderen.</li>
        <li><b>Lose online ziehen</b> – jeder öffnet seinen Link und sieht nur, wen er selbst beschenkt.</li>
        <li><b>Keine App nötig</b> – läuft im Browser auf jedem Handy, Tablet und Computer.</li>
        <li><b>Für die WhatsApp-Gruppe</b> – Links einzeln verschicken, so geht's: <a href="/wichteln-per-whatsapp/">Wichteln per WhatsApp</a>.</li>
        <li><b>Ohne Handy</b> – Wichtel-Lose mit QR-Code oder mit Namen zum Ausdrucken, ideal für <a href="/wichteln-schule-kita/">Schule und Kita</a>.</li>
      </ul>
    </section>

    {GRUSS_KASTEN if GRUSS_LIVE else ''}
    <section class="personen-box">
      <h2>🎁 Geschenkideen für jeden</h2>
      <p class="hint">Ausgelost – und jetzt? Ideen für jede Person in eurer Wichtelrunde:</p>
      {personen_chips()}
    </section>

    <section class="faq">
      <h2>Häufige Fragen</h2>
{items}
    </section>'''


def tool_page():
    # Schema-Text = sichtbarer Text ohne HTML-Tags, wörtlich
    faq = {
        '@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}}
            for q, a in FAQ]}
    app = {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'WichtelLos', 'url': DOMAIN + '/',
           'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Alle',
           'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}, 'publisher': ORG}
    site = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'WichtelLos', 'url': DOMAIN + '/',
            'inLanguage': 'de-DE', 'publisher': ORG}
    extra = ld(app, faq, site, video_ld())
    html = (SRC / 'tool.html').read_text(encoding='utf-8')
    if WALD_TEXTE:  # Onni vor seinem Baumhaus statt Winterwerkstatt; Handy bekommt einen eigenen Ausschnitt
        html, n = re.subn(r'<img class="hero-bg"[^>]*>', '<picture><source media="(max-width: 720px)" srcset="/fotos/start-wald-handy-800.webp" width="800" height="595">'
                          '<img class="hero-bg" src="/fotos/start-wald-1600.webp" width="1600" height="800" alt="" fetchpriority="high" decoding="async"></picture>', html)
        # seit 30.12. steht oben der Wichtelwald (assets/besuch.*), kein Startbild mehr
    # 16.11.: Startseite bei Google Ø Platz 49 – „Wichtelgenerator“ nach vorn (Bing: Platz 1–2 mit demselben Inhalt)
    html = html.replace('<!--HEAD-->', head('Wichtelgenerator: Wichteln online auslosen – kostenlos',
                                             'Kostenloser Wichtelgenerator: in 1 Minute auslosen, geheime Links per WhatsApp, Tipps für den Wichtel und Lose mit QR-Code zum Ausdrucken. Ohne Anmeldung.',
                                             '/', extra + '\n<link rel="stylesheet" href="/assets/besuch.css">'))
    gift = (SRC / 'grafik' / 'wichtel-geschenk.svg').read_text(encoding='utf-8').strip()
    gift = gift.replace('<svg ', '<svg class="mascot-reveal" aria-hidden="true" width="120" height="152" ', 1)
    html = html.replace('<!--WICHTEL-GESCHENK-->', gift)
    html = html.replace('<!--ONNI-LADEN-->', onni_laden('startseite'))
    html = html.replace('<!--PERSONEN-->', '<p class="f-label" style="margin-top:14px">Ideen nach Person:</p>' + personen_chips())
    html = html.replace('<!--VERPACKEN-->', supplies_block(WRAP, 'Schön verpacken – und geheim bleiben 🎀', note=False))
    html = html.replace('<!--HEADER-->', HEADER).replace('<!--FOOTER-->', FOOTER).replace('<!--FAQ-->', faq_html())
    (OUT / 'index.html').write_text(asset_v(html), encoding='utf-8')


def extras():
    page('/404/', 'Seite nicht gefunden | WichtelLos', 'Diese Seite gibt es nicht.',
         pose_img('schlaeft', 'mascot-reveal') + '<h1>Seite nicht gefunden 😕</h1><p>Diese Seite gibt es leider nicht – Onni, unser Wichtel, hat sie wohl versteckt.</p><p><a class="btn-primary" href="/">Zur Wichtel-Auslosung</a></p>',
         noindex=True)
    shutil.move(OUT / '404' / 'index.html', OUT / '404.html')
    (OUT / '404').rmdir()
    urls = ['/'] + [f'/wichtelgeschenke-unter-{b}-euro/' for b in GIFT_BUDGETS] + ['/wichtelgeschenke-fuer-kinder/', '/wichtelgeschenke-selber-machen/', '/wichteln-wuerfeln-regeln/', '/schrottwichteln/', '/wichteln-im-buero/', '/wichteln-per-whatsapp/', '/wichteln-schule-kita/', '/weihnachtsfeier-ideen/', '/wichtelgedichte/', '/woher-kommt-wichteln/', '/wie-funktioniert-wichteln/', '/was-ist-ein-wichtel/', '/wichteln-varianten/', '/wichteln-zu-dritt/', '/wichteln-per-post/', '/wichteltuer/', '/wichteln-einladung-vorlage/', '/wichtel-ausmalbilder/', '/wichtel-zubehoer/', '/wichtelgruss/', '/wunschzettel/', '/adventskalender-ideen/', '/adventskalender-befuellen/', '/geschenke-fuer-maenner/', '/geschenke-fuer-frauen/', '/onni-adventskalender/', '/nikolaus-geschenke/', '/geschenke-generator/', '/rubbellos/', '/black-friday-wichtelgeschenke/', '/wichtel-tassen/', '/wichteltuer-selber-bauen/', '/plaetzchen-backen-mit-kindern/', '/onnis-favoriten/', '/kuscheldecke-verschenken/', '/wichtelgeschenke-mit-buchstaben/', '/lustige-wichtelgeschenke/', '/last-minute-wichtelgeschenke/', '/wichtelgeschenke-fuer-kollegen/', '/geschenke-fuer-oma-und-opa/', '/wichtelgeschenke-fuer-teenager/', '/gesellschaftsspiele-verschenken/', '/geschenke-fuer-erzieherin/', '/julklapp/', '/wichtel-abschied/', '/wichtel-generator-vergleich/', '/geburtstagswichteln/', '/wichtel-ausmalbuch/', '/onni-verschenken/', '/was-schenke-ich/', '/geschenk-zum-60-geburtstag/', '/geschenk-zum-50-geburtstag/', '/geschenk-fuer-oma-zum-geburtstag/', '/paeckchen-verschicken/', '/alle-seiten/']
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{DOMAIN}{u}</loc><lastmod>{NEU_AM.get(u, TODAY)}</lastmod></url>\n' for u in urls) + ''.join(
        f'  <url><loc>{DOMAIN}{u}</loc><lastmod>{TODAY}</lastmod><priority>0.1</priority></url>\n'
        for u in ('/impressum/', '/datenschutz/', '/widerruf/')) + '</urlset>\n'  # Rechtstexte indexierbar (Toni 03.11., Gemini fand sie nicht)
    (OUT / 'sitemap.xml').write_text(sitemap, encoding='utf-8')
    # Kalender-Erinnerung Onnis Adventskalender (Toni 07.11.): 24× täglich 18:30 Uhr deutsche Zeit (Dezember = UTC+1)
    CRLF = chr(13) + chr(10)
    ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//WichtelLos//Onni//DE', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'BEGIN:VEVENT',
           'UID:onni-adventskalender-2026@wichtellos.de', 'DTSTAMP:20261107T120000Z', 'DTSTART:20261201T173000Z', 'DURATION:PT15M',
           'RRULE:FREQ=DAILY;COUNT=24', 'SUMMARY:🎄 Onnis Adventskalender: neues Türchen',
           'DESCRIPTION:Heute wartet eine neue Wichtel-Geschichte auf euch: https://wichtellos.de/onni-adventskalender/',
           'URL:https://wichtellos.de/onni-adventskalender/',
           'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Onnis Adventskalender: neues Türchen', 'TRIGGER:PT0M', 'END:VALARM',
           'END:VEVENT', 'END:VCALENDAR']
    (OUT / 'onni-erinnerung.ics').write_bytes((CRLF.join(ics) + CRLF).encode('utf-8'))
    produkt_feed()
    # Suchindex (läuft komplett im Browser, keine externen Dienste)
    from gifts import IDEAS, CAT_LABELS, AGE_LABELS
    idx = [{'u': '/', 't': 'Wichteln online auslosen', 'd': 'Kostenloser Wichtelgenerator: Namen eintragen, auslosen, geheime Links per WhatsApp – ohne Anmeldung.', 'k': 'Wichtelgenerator Julklapp Secret Santa Lose drucken Ausschlüsse Tipp', 'g': 's'}]
    idx += [dict(e, g='s') for e in SEARCH if e['u'] not in ('/', '/teilen/')]
    idx += [{'u': '/geschenke-generator/?q=' + quote(i['name']), 't': i['name'], 'd': i['text'],
             'k': f"bis {i['budget']} € " + ' '.join(CAT_LABELS[c] for c in i['cats']) + ' ' + ' '.join(AGE_LABELS[a] for a in i['ages']) + (' Büro Kollegen' if i['office'] else ''),
             'g': 'i'} for i in IDEAS]
    (OUT / 'suche.json').write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    # /llms.txt (Vorschlag llmstxt.org): kurze Beschreibung für KI-Assistenten, Seiten aus der Sitemap (03.11., Toni)
    info = {e['u']: e for e in SEARCH}
    lines = ['# WichtelLos', '',
             '> WichtelLos (wichtellos.de) ist ein kostenloses Online-Tool zum Wichteln auslosen (Wichtelgenerator, Julklapp, '
             'Secret Santa) – ohne Anmeldung, ohne App, ohne Server. Namen eintragen, auslosen, jeder bekommt einen geheimen '
             'Link (z. B. per WhatsApp). Dazu Ratgeber: Wichtelgeschenke nach Budget, Geschenkfinder, Spielregeln, Vorlagen '
             'zum Ausdrucken. Sprache: Deutsch (Deutschland, Österreich, Schweiz).', '',
             'Betreiber: KOLL Commerce UG (haftungsbeschränkt), Berlin. Maskottchen: Onni, der Wichtel.',
             'Die Auslosung läuft komplett im Browser; die Zuteilung steckt nur im Link und wird nicht gespeichert. '
             'Ratgeber-Seiten enthalten Amazon-Partnerlinks (gekennzeichnet).', '',
             '## Tool', '', f'- [Wichteln online auslosen]({DOMAIN}/): kostenloser Wichtelgenerator mit geheimen Links, '
             'Ausschlüssen, Tipps pro Person, Losen zum Ausdrucken (auch ohne Handy für Kinder)', '', '## Seiten', '']
    lines += [f"- [{info[u]['t']}]({DOMAIN}{u}): {info[u]['d']}" for u in urls if u in info]
    lines += ['', '## Social', '', '- Instagram: https://www.instagram.com/wichtellos/',
              '- Pinterest: https://www.pinterest.com/wichtellos/', '- TikTok: https://www.tiktok.com/@wichtellos', '- YouTube: https://www.youtube.com/@WichtelLos', '- WhatsApp-Kanal: https://whatsapp.com/channel/0029VbEUIyQ2v1Ivl9hGmF2Z', '']
    (OUT / 'llms.txt').write_text('\n'.join(lines), encoding='utf-8')
    # IONOS liefert http und www sonst parallel aus (Duplicate Content) – www immer weg, http nur mit FORCE_HTTPS
    host = DOMAIN.split('://')[1]
    rules = ('RewriteCond %{HTTPS} !=on [OR]\n'
             'RewriteCond %{HTTP_HOST} ^www\\. [NC]\n'
             f'RewriteRule ^ {DOMAIN}%{{REQUEST_URI}} [R=301,L]\n') if FORCE_HTTPS else (
             'RewriteCond %{HTTP_HOST} ^www\\. [NC]\n'
             f'RewriteRule ^ http://{host}%{{REQUEST_URI}} [R=301,L]\n')
    (OUT / '.htaccess').write_text('ErrorDocument 404 /404.html\n\nRewriteEngine On\n' + rules, encoding='utf-8')
    (OUT / f'{INDEXNOW_KEY}.txt').write_text(INDEXNOW_KEY, encoding='utf-8')
    manifest = {'name': 'WichtelLos – Wichteln online auslosen', 'short_name': 'WichtelLos', 'lang': 'de',
                'start_url': '/', 'display': 'standalone', 'background_color': '#fff8f0', 'theme_color': '#c62828',
                'icons': [{'src': '/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                          {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}
    (OUT / 'site.webmanifest').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n', encoding='utf-8')


# /lustige-wichtelgeschenke/ (Toni 18.11.: mehr Amazon-Klicks; Suchbegriffe am 18.11. bei Amazon geprüft)
LUSTIG_FAQ = [
    ('Was ist ein gutes lustiges Wichtelgeschenk?', 'Eines, über das alle lachen – auch die beschenkte Person. Am besten funktionieren Dinge, die man danach wirklich benutzt: ein Spiel, Socken mit Spruch oder ein Gadget für den Schreibtisch.'),
    ('Was ist ein lustiges Wichtelgeschenk für Kollegen?', 'Bürotaugliches wie ein Mini-Basketball für den Monitor, ein Bullshit-Buzzer oder ein Notizblock mit frechem Spruch. Peinliches oder Anzügliches lieber weglassen – im Team weiß man nie, wer was zieht.'),
    ('Wo ist die Grenze beim lustigen Wichteln?', 'Lustig ja, verletzend nein: keine Witze über Aussehen, Gewicht oder Alter, nichts Ekliges oder Kaputtes. Alkohol und Trinkspiele nur, wenn alle erwachsen sind und das passt.'),
    ('Was ist der Unterschied zum Schrottwichteln?', 'Beim Schrottwichteln verschenkt man Dinge, die man zu Hause nicht mehr braucht – meist ohne Geld auszugeben. Lustige Wichtelgeschenke sind neu gekauft und sollen Freude machen.'),
]


def lustig_page():
    from themen import LUSTIG
    path = '/lustige-wichtelgeschenke/'
    secs, jump, n = idea_sections(LUSTIG, 'lus')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in LUSTIG_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in LUSTIG_FAQ]}
    eigen = ''.join(f'<a class="btn-secondary" href="{esc(h)}" rel="noopener" target="_blank">{i} {t} →</a> ' for i, t, h in _SHOP_EIGEN)
    body = f"""<article>
<h1>Lustige Wichtelgeschenke: {n} Ideen zum Lachen</h1>
{ai_photo('wichtel3d-schrott', 'Plüsch-Wichtel sitzt grinsend auf einem Berg kurioser Geschenke mit Teekanne, Quietscheente und Lavalampe')}
<p class="lead">Ein Wichtelgeschenk, über das die ganze Runde lacht, bleibt am längsten in Erinnerung. Hier findest du {n} lustige Wichtelgeschenke – fürs Büro, für kleines Budget bis 10 €, für etwas mehr bis 20 €, Spiele für den Abend und einen Extra-Teil nur für Erwachsene.</p>
<p class="hint">Stand: November {GIFT_JAHR}</p>
{PRIME_BOX}
<p class="chips-line">Direkt zu: {jump} · <a href="#lus-shop">Aus unserem Shop</a> · <a href="#fragen">Fragen</a></p>

{secs}

<h2 id="lus-shop">Aus unserem Wichtel-Shop</h2>
<p>Lustige Sprüche mit Onni, unserem Wichtel – auf Tasse, Pulli, Schürze und Kissen. Beim Pulli und bei der Schürze steht euer Wichtelname drauf.</p>
<div class="idea-grid">
{shop_card()}
</div>
<p class="shop-eigen-links">{eigen}</p>

{DISC_SEARCH}

<h2>Lustig ja, peinlich nein: 4 Regeln</h2>
<ul>
  <li><b>Für alle lustig:</b> Das Geschenk sollte auch die beschenkte Person zum Lachen bringen – nicht nur den Rest der Runde.</li>
  <li><b>Benutzbar schlägt Staubfänger:</b> Ein Spiel oder Socken mit Spruch werden benutzt, ein reiner Gag landet oft im Müll.</li>
  <li><b>Budget einhalten:</b> Legt es vorher fest – beim <a href="/">Auslosen</a> könnt ihr es gleich mit eintragen.</li>
  <li><b>Ab 18 nur unter Erwachsenen:</b> Trinkspiele und Alkohol nie bei Wichtelrunden mit Kindern oder Jugendlichen.</li>
</ul>
<p>Noch mehr Ideen: <a href="/schrottwichteln/">Schrottwichteln</a> · <a href="/wichtelgeschenke-unter-5-euro/">unter 5 €</a> · <a href="/wichtelgeschenke-unter-10-euro/">unter 10 €</a> · <a href="/wichtelgeschenke-unter-20-euro/">unter 20 €</a> · <a href="/wichtelgeschenke-mit-buchstaben/">von A bis Z</a> · <a href="/wichteln-im-buero/">Wichteln im Büro</a></p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    page(path, f'Lustige Wichtelgeschenke: {n} Ideen zum Lachen (bis 10 & 20 €)',
         f'{n} lustige Wichtelgeschenke: fürs Büro, bis 10 € und bis 20 €, Spiele zum Lachen und Ideen ab 18 – mit Regeln, damit es für alle lustig bleibt.',
         body, crumb='Lustige Wichtelgeschenke', playful=True, extra=ld(faq_ld))


# /last-minute-wichtelgeschenke/ (Toni 19.11.: „mach“ – Suche steigt ab Anfang Dezember; Suchbegriffe 19.11. bei Amazon geprüft)
LASTMINUTE_FAQ = [
    ('Bis wann muss ich bestellen, damit es vor Weihnachten ankommt?', 'Eine feste Frist gibt es nicht. Bei Amazon siehst du das Lieferdatum für deine Postleitzahl direkt beim Artikel; mit Prime sind viele Kleinigkeiten bis kurz vor Heiligabend am nächsten Tag da. Die Paketdienste nehmen Pakete für Heiligabend bis etwa 21. Dezember an. Danach bleiben Geschenke zum Ausdrucken oder selbst gemacht.'),
    ('Was schenke ich, wenn das Wichteln schon morgen ist?', 'Am sichersten ist alles, was heute noch fertig wird: ein Gutschein zum Ausdrucken, ein selbst gemachtes Gutscheinheft oder eine Backmischung im Glas. Mit Prime kommen viele Kleinigkeiten außerdem schon am nächsten Tag.'),
    ('Kommt eine Amazon-Bestellung bis morgen an?', 'Bei vielen Artikeln ja – mit Prime oft schon am nächsten Tag. Das genaue Lieferdatum steht beim Artikel direkt über dem Warenkorb-Knopf. Darauf achten, bevor du bestellst.'),
    ('Ist ein Gutschein als Wichtelgeschenk unpersönlich?', 'Nicht, wenn du ihn nett verpackst: in ein Glas mit Süßigkeiten, mit einem Reim auf der Karte oder als Rubbellos per WhatsApp. Dann ist er eine kleine Überraschung statt Notlösung.'),
    ('Wir haben noch gar nicht ausgelost – geht das noch?', 'Ja, in einer Minute: Namen eintragen, auslosen und jedem seinen geheimen Link per WhatsApp schicken. Kostenlos und ohne Anmeldung.'),
]


def lastminute_page():
    from themen import LASTMINUTE
    path = '/last-minute-wichtelgeschenke/'
    secs, jump, n = idea_sections(LASTMINUTE, 'lm')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in LASTMINUTE_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in LASTMINUTE_FAQ]}
    body = f"""<article>
<h1>Last-Minute-Wichtelgeschenke: {n} Ideen für heute &amp; morgen</h1>
{ai_photo('wichtel3d-geschenk', 'Plüsch-Wichtel hält ein Geschenk mit roter Schleife vor einem leuchtenden Weihnachtsbaum')}
<p class="lead">Morgen ist Wichteln und du hast noch nichts? Kein Problem. Hier findest du {n} Last-Minute-Wichtelgeschenke: zum Ausdrucken für heute, mit Prime oft schon morgen da – und Ideen, die du in zehn Minuten selbst machst.</p>
<p class="hint">Stand: Dezember {GIFT_JAHR}</p>
<div class="lm-frist"><p><b>Kommt es noch vor Weihnachten an?</b><br>Bei Amazon steht das Lieferdatum für deine Postleitzahl direkt beim Artikel, über dem Knopf „In den Einkaufswagen“. Steht dort ein Tag vor dem 24. Dezember, passt es. Die Paketdienste nehmen Pakete für Heiligabend nur bis etwa 19. Dezember (Hermes) bzw. 21. Dezember (DHL, DPD, GLS) an. Wer später dran ist: Unten findest du Ideen, die ganz ohne Versand auskommen.</p>
<p>Noch gar keine Idee? <a href="/geschenke-generator/"><b>Onnis Geschenkefinder</b></a> sucht dir in einer Minute etwas Passendes – mit Bild und Preis.</p></div>
{GRUSS_KASTEN if GRUSS_LIVE else ''}
<p class="chips-line">Direkt zu: <a href="#lm-sofort">Ohne Bestellen</a> · {jump} · <a href="#fragen">Fragen</a></p>

<h2 id="lm-sofort">Ganz ohne Bestellen: in fünf Minuten fertig</h2>
<ul>
  <li><b>Geschenk als Rubbellos:</b> Schreib deine Überraschung auf ein Rubbellos und schick es per WhatsApp – <a href="/rubbellos/">hier kostenlos erstellen</a>.</li>
  <li><b>Wichtelgruß mit Reim:</b> Ein paar Zeilen auf der Karte machen jede Kleinigkeit persönlich – <a href="/wichtelgedichte/">kurze Wichtelgedichte</a>.</li>
  <li><b>Selbst gemacht:</b> Gutscheinheft, Plätzchen im Glas oder ein Foto im Rahmen – <a href="/wichtelgeschenke-selber-machen/">Anleitungen ansehen</a>.</li>
</ul>
{PRIME_BOX}

{secs}

{DISC_SEARCH}

<h2>So klappt es auf den letzten Drücker</h2>
<ul>
  <li><b>Lieferdatum prüfen:</b> Bei Amazon steht es beim Artikel direkt über dem Warenkorb-Knopf.</li>
  <li><b>Hübsch verpacken:</b> Ein Glas, eine Schleife und ein Anhänger mit Reim – dann sieht niemand, wie spät es war.</li>
  <li><b>Budget einhalten:</b> Lieber eine kleine, passende Idee als ein teures Notgeschenk. Mehr Ideen: <a href="/wichtelgeschenke-unter-10-euro/">unter 10 €</a> · <a href="/wichtelgeschenke-unter-20-euro/">unter 20 €</a> · <a href="/lustige-wichtelgeschenke/">lustige Wichtelgeschenke</a>.</li>
  <li><b>Noch nicht ausgelost?</b> Das geht in einer Minute – <a href="/">jetzt Wichteln auslosen</a>.</li>
</ul>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    page(path, f'Last-Minute-Wichtelgeschenke: {n} Ideen für heute & morgen',
         f'Last-Minute-Wichtelgeschenke für die Tage vor Weihnachten: {n} Ideen zum Ausdrucken, mit Prime oft morgen da oder in 10 Minuten selbst gemacht. Plus: So siehst du, ob es noch rechtzeitig ankommt.',
         body, crumb='Last-Minute-Wichtelgeschenke', playful=True, extra=ld(faq_ld))


# /wichtelgeschenke-fuer-kollegen/ (Toni 19.11.: „mach“ – /wichteln-im-buero/ erklärt nur Regeln; Suchbegriffe 19.11. bei Amazon geprüft)
KOLLEGEN_FAQ = [
    ('Was schenkt man Kollegen beim Wichteln?', 'Am besten etwas, das im Büro benutzt wird: ein Tassenwärmer, ein Kaffee-Probierset oder ein Organizer für den Schreibtisch. Wer die Person kaum kennt, liegt mit Kuschelsocken, Schokolade oder einer Duftkerze richtig.'),
    ('Wie viel gibt man beim Wichteln unter Kollegen aus?', 'Meist 5 bis 15 Euro. Wichtig ist, dass alle denselben Betrag kennen – legt ihn beim Auslosen fest, dann fühlt sich niemand über- oder unterbeschenkt.'),
    ('Ist ein lustiges Geschenk im Büro okay?', 'Ja, solange alle mitlachen können: Meeting-Bingo oder ein Bullshit-Buzzer sind harmlos. Witze über Aussehen, Alter oder Gewicht und alles Anzügliche gehören nicht ins Büro.'),
    ('Wie lost man im Team aus, wenn alle im Homeoffice sind?', 'Online in einer Minute: Namen eintragen, auslosen und jedem seinen geheimen Link schicken – per WhatsApp, Teams oder Mail. Kostenlos und ohne Anmeldung.'),
]


def kollegen_page():
    from themen import KOLLEGEN
    path = '/wichtelgeschenke-fuer-kollegen/'
    secs, jump, n = idea_sections(KOLLEGEN, 'kol')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in KOLLEGEN_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in KOLLEGEN_FAQ]}
    body = f"""<article>
<h1>Wichtelgeschenke für Kollegen: {n} Ideen fürs Büro</h1>
{ai_photo('wichtel3d-feier', 'Drei Plüsch-Wichtel feiern an einem Tisch mit Kakao, Kerzen und Keksen, einer hält ein Geschenk')}
<p class="lead">Wichteln im Büro, und du hast eine Kollegin gezogen, die du kaum kennst? Hier findest du {n} Wichtelgeschenke für Kollegen: für den Schreibtisch, für die Kaffeepause, zum Lachen im Team – und neutrale Ideen, mit denen du nie danebenliegst.</p>
<p class="hint">Stand: November {GIFT_JAHR}</p>
{PRIME_BOX}
<p class="chips-line">Direkt zu: {jump} · <a href="#fragen">Fragen</a></p>

{secs}

{DISC_SEARCH}

<h2>4 Regeln fürs Wichteln unter Kollegen</h2>
<ul>
  <li><b>Budget festlegen:</b> Meist 5 bis 15 € – beim <a href="/">Auslosen</a> könnt ihr es gleich mit eintragen.</li>
  <li><b>Lieber nützlich als peinlich:</b> Im Team weiß man nie, wer wen zieht. Nichts Anzügliches, keine Witze über Aussehen oder Alter.</li>
  <li><b>An Allergien denken:</b> Bei Essbarem auf Nüsse, Laktose oder vegane Kolleginnen achten – im Zweifel lieber etwas für den Schreibtisch.</li>
  <li><b>Wunschzettel hilft:</b> Mit einem <a href="/wunschzettel/">Wunschzettel</a> oder einem kurzen Tipp beim Auslosen trifft jeder besser.</li>
</ul>
<p>Mehr fürs Büro: <a href="/wichteln-im-buero/">Wichteln im Büro: Regeln &amp; Ablauf</a> · <a href="/lustige-wichtelgeschenke/">lustige Wichtelgeschenke</a> · <a href="/schrottwichteln/">Schrottwichteln</a> · <a href="/wichtelgeschenke-unter-10-euro/">unter 10 €</a> · <a href="/last-minute-wichtelgeschenke/">Last-Minute-Ideen</a></p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    page(path, f'Wichtelgeschenke für Kollegen: {n} Ideen fürs Büro (bis 15 €)',
         f'Wichtelgeschenke für Kollegen: {n} Ideen für Schreibtisch, Kaffeepause und Team – lustig oder neutral, mit Regeln fürs Wichteln im Büro.',
         body, crumb='Wichtelgeschenke für Kollegen', playful=True, extra=ld(faq_ld))


# /geschenke-fuer-oma-und-opa/ (Toni 19.11.: „mach“ – Familienwichteln; Suchbegriffe 19.11. bei Amazon geprüft)
OMAOPA_FAQ = [
    ('Was schenkt man Oma und Opa beim Wichteln?', 'Am meisten freuen sich Großeltern über Dinge mit Familienbezug: ein Fotoalbum mit Bildern der Enkel, ein „Oma, erzähl mal“-Buch oder ein Familienplaner. Dazu passen Gemütliches wie eine Decke mit Ärmeln oder warme Hausschuhe.'),
    ('Was schenkt man Großeltern, die schon alles haben?', 'Zeit und Erinnerungen: einen Gutschein für einen gemeinsamen Ausflug, ein Fotoalbum oder ein Rätselbuch mit großer Schrift. Auch Verbrauchbares wie Tee, Honig oder Pralinen kommt immer gut an.'),
    ('Können Kinder für Oma und Opa wichteln?', 'Ja, mit unserem Umschalter „Ohne Handy – für Kinder“ druckt ihr Lose aus, auf denen der Name steht. Ein selbst gemaltes Bild oder Plätzchen sind dann das schönste Geschenk.'),
    ('Wie lost man in der Familie aus, wenn Oma kein Smartphone hat?', 'Druckt die Lose aus: Name außen, Partner innen – ganz ohne Handy. Alle anderen bekommen ihren geheimen Link per WhatsApp.'),
]


def omaopa_page():
    from themen import OMAOPA
    path = '/geschenke-fuer-oma-und-opa/'
    secs, jump, n = idea_sections(OMAOPA, 'oo')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in OMAOPA_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in OMAOPA_FAQ]}
    body = f"""<article>
<h1>Geschenke für Oma &amp; Opa: {n} Ideen zum Wichteln</h1>
{ai_photo('wichtel3d-kuscheldecke', 'Plüsch-Wichtel liegt gemütlich unter einer Kuscheldecke')}
<p class="lead">Beim Familienwichteln Oma oder Opa gezogen? Hier findest du {n} Geschenke für Großeltern: zum Aufwärmen, für Erinnerungen an die Familie, für Garten und Vogelfreunde, zum Rätseln und zum Genießen.</p>
<p class="hint">Stand: November {GIFT_JAHR}</p>
<p class="chips-line">Direkt zu: {jump} · <a href="#fragen">Fragen</a></p>

{secs}

{DISC_SEARCH}

<h2>Das Persönlichste kostet nichts</h2>
<ul>
  <li><b>Zeit schenken:</b> Ein Gutschein für einen Ausflug, ein Kinonachmittag oder gemeinsames Plätzchenbacken.</li>
  <li><b>Von den Enkeln:</b> Ein selbst gemaltes Bild, gebastelte Sterne oder <a href="/plaetzchen-backen-mit-kindern/">Plätzchen</a> in einer schönen Dose.</li>
  <li><b>Mit Reim:</b> Ein paar Zeilen auf der Karte machen jedes Geschenk persönlich – <a href="/wichtelgedichte/">kurze Wichtelgedichte</a>.</li>
</ul>
<p>Mehr Ideen: <a href="/wichtelgeschenke-selber-machen/">selbst gemacht</a> · <a href="/kuscheldecke-verschenken/">Kuscheldecken</a> · <a href="/geschenke-fuer-frauen/">für Frauen</a> · <a href="/geschenke-fuer-maenner/">für Männer</a> · <a href="/last-minute-wichtelgeschenke/">Last-Minute-Ideen</a></p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    page(path, f'Geschenke für Oma & Opa: {n} Ideen, die wirklich Freude machen',
         f'Geschenke für Oma & Opa: {n} Ideen zum Wichteln – gemütlich, mit Familienfotos, für Garten und Rätselfreunde. Plus Tipps für Großeltern, die schon alles haben.',
         body, crumb='Geschenke für Oma & Opa', playful=True, extra=ld(faq_ld))


# /wichtelgeschenke-fuer-teenager/ (Toni 19.11.: „mach“ – für Eltern/Verwandte, nie „ab 18“; Suchbegriffe 19.11. bei Amazon geprüft)
TEENS_FAQ = [
    ('Was schenkt man Teenagern beim Wichteln?', 'Dinge, die zum Alltag passen: ein Mini-Lautsprecher, LED-Streifen fürs Zimmer, ein Kartenspiel für den Spieleabend oder Sticker für Laptop und Trinkflasche. Im Zweifel lieber etwas Nützliches als etwas „Süßes“ – Teenager wollen ernst genommen werden.'),
    ('Wie viel gibt man beim Wichteln für Jugendliche aus?', 'In der Klasse meist 5 bis 10 Euro, in der Familie oft 15 bis 25 Euro. Legt das Budget vorher fest – beim Auslosen könnt ihr es gleich eintragen.'),
    ('Was schenkt man, wenn man den Teenager kaum kennt?', 'Neutrale Ideen kommen fast immer an: Kuschelsocken, eine Powerbank, ein Kartenspiel oder eine Fleecedecke. Noch besser: Beim Auslosen einen kurzen Tipp abfragen.'),
    ('Wie lost eine Schulklasse online aus?', 'Namen eintragen, auslosen, jedem seinen geheimen Link schicken – kostenlos, ohne Anmeldung und ohne App. Ohne Handys geht es mit ausgedruckten Losen.'),
]


def teens_page():
    from themen import TEENS
    path = '/wichtelgeschenke-fuer-teenager/'
    secs, jump, n = idea_sections(TEENS, 'tn')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in TEENS_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in TEENS_FAQ]}
    body = f"""<article>
<h1>Wichtelgeschenke für Teenager: {n} Ideen für Mädchen und Jungen</h1>
{ai_photo('wichtel3d-handy', 'Plüsch-Wichtel schaut auf ein Smartphone')}
<p class="lead">Beim Familienwichteln den Neffen gezogen oder in der Klasse die Banknachbarin? Hier findest du {n} Wichtelgeschenke für Teenager: Technik, Gemütliches fürs Zimmer, Spiele mit Freunden, Style und Kreatives.</p>
<p class="hint">Stand: November {GIFT_JAHR}</p>
<p class="chips-line">Direkt zu: {jump} · <a href="#fragen">Fragen</a></p>

{secs}

{DISC_SEARCH}

<h2 id="maedchen">Wichtelgeschenke für Mädchen (13, 14, 15 Jahre)</h2>
<p>Bei Mädchen zwischen 13 und 15 kommen Dinge für das eigene Zimmer und für die Schule besonders gut an: LED-Streifen oder eine Lichterkette mit Fotoklammern für die Fotowand, Scrunchies, eine Kosmetiktasche für die Klassenfahrt, ein Bullet Journal mit Washi-Tape oder ein Sticker-Set für Laptop und Trinkflasche. Wer eine Sofortbildkamera hat, freut sich über Instax-Mini-Film.</p>

<h2 id="jungen">Wichtelgeschenke für Jungen (13 bis 16 Jahre)</h2>
<p>Für Jungen zwischen 13 und 16 passen Technik und Spiele: ein Mini-Bluetooth-Lautsprecher, eine kleine Powerbank für den Schultag, eine Handyhalterung fürs Bett, ein Speed Cube zum Knobeln oder ein Kartenspiel wie Exploding Kittens für den Abend mit Freunden. Eine Beanie-Mütze oder lustige Socken mit Motiv gehen immer.</p>

<h2 id="budget">Teenager-Wichtelgeschenke bis 5 und bis 10 Euro</h2>
<p>Für die Klasse reicht oft ein kleines Budget. <b>Um 5 Euro:</b> Scrunchies oder eine kleine Nascherei. <b>Bis 10 Euro:</b> ein Sticker-Set, Washi-Tape, Kartenspiele wie UNO Flip oder Halt mal kurz, ein Skizzenbuch oder Fineliner. Preise schwanken, bitte beim Kauf kurz prüfen. Mehr kleine Ideen gibt es bei den <a href="/wichtelgeschenke-unter-5-euro/">Wichtelgeschenken unter 5 Euro</a> und <a href="/wichtelgeschenke-unter-10-euro/">unter 10 Euro</a>.</p>

<h2>3 Tipps für Geschenke an Jugendliche</h2>
<ul>
  <li><b>Nicht zu kindlich:</b> Lieber Lautsprecher als Plüschtier – Teenager wollen ernst genommen werden.</li>
  <li><b>Tipp abfragen:</b> Beim <a href="/">Auslosen</a> kann jeder einen kurzen Wunsch angeben, oder ihr nutzt einen <a href="/wunschzettel/">Wunschzettel</a>.</li>
  <li><b>In der Klasse:</b> Budget klein halten und für alle gleich – mehr dazu unter <a href="/wichteln-schule-kita/">Wichteln in Schule &amp; Kita</a>.</li>
</ul>
<p>Mehr Ideen: <a href="/wichtelgeschenke-unter-10-euro/">unter 10 €</a> · <a href="/wichtelgeschenke-unter-20-euro/">unter 20 €</a> · <a href="/lustige-wichtelgeschenke/">lustige Wichtelgeschenke</a> · <a href="/last-minute-wichtelgeschenke/">Last-Minute-Ideen</a></p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    # 09.12. (Marketing): Google „wichtelgeschenk mädchen 13/14 jahre“, „junge 13 bis 16 jahre“ Platz 7 bis 9 → Mädchen/Jungen + Alter in Titel und H2
    page(path, f'Wichtelgeschenke für Teenager: {n} Ideen, die wirklich ankommen (13–17)',
         f'{n} Wichtelgeschenke für Mädchen und Jungen von 13 bis 17, die nicht peinlich sind: Technik, Zimmer-Deko, Spiele. Viele unter 10 € – und jetzt noch schnell bestellt.',
         body, crumb='Wichtelgeschenke für Teenager', playful=True, extra=ld(faq_ld))


# /gesellschaftsspiele-verschenken/ (Toni 19.11.: recherchierte Top 10 + nach Alter; Hinweis-Kasten SPIELE_HINWEIS auf Familien-/Kinderseiten)
SPIELE_FAQ = [
    ('Welche Gesellschaftsspiele sind gerade beliebt?', 'Bei Amazon gehören derzeit Kartenspiele wie Flip 7, UNO, Skip-Bo und Phase 10 zu den meistverkauften Spielen, dazu Dito! – das Spiel des Jahres 2026. Unsere Top 10 oben stammt aus diesen Bestsellern (Stand: 19. November 2026).'),
    ('Welches Spiel eignet sich für die ganze Familie?', 'Spiele mit kurzen Regeln und schnellen Runden: Dobble, UNO, Kniffel oder Geistesblitz. Dabei haben Kinder oft genauso gute Chancen wie die Großen.'),
    ('Welches Gesellschaftsspiel passt als Wichtelgeschenk?', 'Kartenspiele sind ideal: klein, günstig und sofort spielbar – zum Beispiel Flip 7, Skip-Bo oder Halt mal kurz. Dann kann die Runde direkt nach der Bescherung losspielen.'),
    ('Was ist das Spiel des Jahres 2026?', '„Dito!“ von Martin Ang. Kinderspiel des Jahres 2026 wurde „Die Insel der Mookies“. 2025 gewannen „Bomb Busters“ und „Topp die Torte!“ (Kinderspiel).'),
]


def spiele_page():
    from themen import SPIELE
    path = '/gesellschaftsspiele-verschenken/'
    top_t, top_st, top_i, top_items = SPIELE[0]
    groups = [(top_t, top_st, top_i, [(f'{k}. {t}', *r) for k, (t, *r) in enumerate(top_items, 1)])] + SPIELE[1:]
    secs, jump, n = idea_sections(groups, 'sp')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in SPIELE_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in SPIELE_FAQ]}
    body = f"""<article>
<h1>Gesellschaftsspiele verschenken: Top 10 für den Spieleabend</h1>
{ai_photo('wichtel3d-wuerfel', 'Plüsch-Wichtel mit roter Zipfelmütze hält einen großen Holzwürfel')}
<p class="lead">Ein Spiel ist das perfekte Wichtelgeschenk: Es wird ausgepackt und sofort gemeinsam gespielt. Hier sind unsere Top 10 für den Spieleabend – ausgewählt aus den aktuellen Bestsellern und dem Spiel des Jahres –, dazu {n - 10} weitere Ideen für Kinder, Jugendliche und Erwachsene.</p>
<p class="hint">Stand: 19. November {GIFT_JAHR} · Quellen: Amazon-Bestseller „Spiele“, Spiel des Jahres e.&nbsp;V.</p>
<p class="chips-line">Direkt zu: {jump} · <a href="#fragen">Fragen</a></p>

{secs}

{DISC_SEARCH}

<h2>Spiele für den Wichtelabend</h2>
<p>Wer nicht nur Spiele verschenken, sondern auch beim Wichteln spielen will: <a href="/wichteln-wuerfeln-regeln/">Wichteln mit Würfeln</a> (mit Online-Würfel und Timer), <a href="/schrottwichteln/">Schrottwichteln</a> und <a href="/wichteln-varianten/">12 weitere Wichtel-Varianten</a>.</p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    page(path, f'Gesellschaftsspiele verschenken: Top 10 für den Spieleabend ({GIFT_JAHR})',
         f'Gesellschaftsspiele verschenken: Unsere Top 10 aus den Bestsellern und dem Spiel des Jahres – plus Spiele für Kinder, Jugendliche und Erwachsene.',
         body, crumb='Gesellschaftsspiele verschenken', playful=True, extra=ld(faq_ld))


# /geschenke-fuer-erzieherin/ (Toni 19.11.: „ja“ – für Eltern, ganzjährig: Weihnachten, Abschied, Dankeschön; Suchbegriffe 19.11. geprüft)
ERZIEHER_FAQ = [
    ('Was schenkt man einer Erzieherin zu Weihnachten?', 'Am besten etwas Kleines mit persönlichem Gruß: eine Tasse, eine Duftkerze oder Tee. Noch schöner wird es mit einem selbst gemalten Bild des Kindes dazu.'),
    ('Was schenkt man zum Abschied aus der Kita?', 'Ein Abschiedsbuch, in dem jedes Kind eine Seite gestaltet, ist der Klassiker. Viele Gruppen legen zusammen und schenken dazu einen Gutschein oder etwas für den Garten.'),
    ('Wie viel gibt man für ein Geschenk an Erzieher oder Lehrer aus?', 'Einzeln meist nur wenige Euro – wichtiger ist die Geste. Als Gruppe legen viele Eltern 2 bis 5 Euro pro Kind zusammen. An öffentlichen Schulen und Kitas gelten teils Regeln für Geschenke; im Zweifel kurz bei der Leitung nachfragen.'),
    ('Was schenken Kinder ihrer Lehrerin zum Schuljahresende?', 'Etwas Selbstgemachtes kommt am besten an: ein Bild, eine Karte mit Danke oder gebackene Plätzchen. Dazu passt eine Kleinigkeit wie Belohnungssticker oder ein Notizbuch.'),
]


def erzieher_page():
    from themen import ERZIEHER
    path = '/geschenke-fuer-erzieherin/'
    secs, jump, n = idea_sections(ERZIEHER, 'erz')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in ERZIEHER_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in ERZIEHER_FAQ]}
    body = f"""<article>
<h1>Geschenke für Erzieherinnen &amp; Lehrerinnen: {n} Ideen</h1>
{ai_photo('wichtel3d-kinder', 'Plüsch-Wichtel zwischen Holzspielzeug: Schaukelpferd, Bauklötze, Eisenbahn und Teddy')}
<p class="lead">Danke sagen an die Menschen, die jeden Tag mit unseren Kindern lernen, spielen und trösten: Hier findest du {n} Geschenkideen für Erzieherinnen, Erzieher und Lehrkräfte – zu Weihnachten, zum Abschied aus der Kita oder zum Ende des Schuljahres.</p>
<p class="hint">Stand: November {GIFT_JAHR}</p>
<p class="chips-line">Direkt zu: {jump} · <a href="#fragen">Fragen</a></p>

{secs}

{DISC_SEARCH}

<h2>Das Schönste machen die Kinder selbst</h2>
<ul>
  <li><b>Ein Bild oder eine Karte:</b> Selbst gemalt und mit ein paar Worten – darüber freut sich jede Erzieherin am meisten.</li>
  <li><b>Plätzchen in der Dose:</b> Gemeinsam gebacken und hübsch verpackt – <a href="/plaetzchen-backen-mit-kindern/">einfaches Rezept</a>.</li>
  <li><b>Ein kleiner Reim:</b> Für die Karte gibt es <a href="/wichtelgedichte/">kurze Gedichte</a>.</li>
</ul>
<p>Wichtelt ihr in der Kita oder Klasse? <a href="/wichteln-schule-kita/">Wichteln in Schule &amp; Kita</a> · <a href="/wichtelgeschenke-fuer-kinder/">Wichtelgeschenke für Kinder</a> · <a href="/wichtelgeschenke-selber-machen/">selbst gemacht</a></p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    page(path, f'Geschenke für Erzieherinnen & Lehrerinnen: {n} Ideen für Weihnachten & Abschied',
         f'Geschenke für Erzieherinnen, Erzieher und Lehrkräfte: {n} Ideen zu Weihnachten, zum Kita-Abschied und Schuljahresende – plus Selbstgemachtes von den Kindern.',
         body, crumb='Geschenke für Erzieherinnen', playful=True, extra=ld(faq_ld))


# /julklapp/ (Toni 19.11.: „danach suchen Leute auch“) – Fakten 19.11. geprüft: Wort = „Weihnachtsklopfen“, schwedisch seit 1741 belegt,
# im 19. Jh. in bürgerlichen Haushalten verbreitet (Nordiska museet), „Julklapp-Werfen“ in Anklam/Pommern (Adler 1930 via Pommerscher Greif).
JULKLAPP_FAQ = [
    ('Was ist Julklapp?', 'Ein alter Weihnachtsbrauch aus Skandinavien und Norddeutschland: Ein Geschenk wird heimlich an die Tür gebracht, man klopft, wirft es hinein und verschwindet. Der Beschenkte soll raten, von wem es kommt. Heute sagen viele im Norden „Julklapp“, wenn sie Wichteln meinen.'),
    ('Was bedeutet das Wort Julklapp?', '„Jul“ ist das skandinavische Wort für Weihnachten, „klapp“ steht für das Klopfen an der Tür – zusammen also etwa „Weihnachtsklopfen“. Im Schwedischen ist das Wort seit 1741 belegt.'),
    ('Was ist der Unterschied zwischen Julklapp und Wichteln?', 'Im Grunde keiner mehr: Bei beiden beschenkt man eine ausgeloste Person, ohne sich zu verraten. Beim klassischen Julklapp gehört das Rätseln dazu – das Geschenk ist oft mehrfach verpackt und mit einem Vers versehen.'),
    ('Wie lost man Julklapp aus?', 'Wie beim Wichteln: Namen eintragen, auslosen und jedem seinen geheimen Link schicken – kostenlos und ohne Anmeldung. Ohne Handy geht es mit ausgedruckten Losen.'),
]


def julklapp_page():
    path = '/julklapp/'
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in JULKLAPP_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in JULKLAPP_FAQ]}
    body = f"""<article>
<h1>Julklapp: Was ist das? Brauch, Regeln &amp; Ablauf</h1>
{ai_photo('wichtel3d-tuer', 'Plüsch-Wichtel vor einer kleinen Holztür mit Weihnachtskranz')}
<p class="lead">Klopf, klopf – und schon liegt ein Päckchen vor der Tür, aber niemand ist zu sehen: Das ist Julklapp. Der alte Brauch aus Skandinavien und Norddeutschland ist der Vorläufer des heutigen Wichtelns. Hier erfährst du, woher er kommt, wie er früher ablief und wie ihr Julklapp heute spielt.</p>
<p class="chips-line">Direkt zu: <a href="#herkunft">Herkunft</a> · <a href="#regeln">So geht Julklapp heute</a> · <a href="#unterschied">Julklapp oder Wichteln?</a> · <a href="#fragen">Fragen</a></p>

<h2 id="herkunft">Woher kommt Julklapp?</h2>
<p>„Jul“ ist das skandinavische Wort für Weihnachten, „klapp“ steht für das Klopfen an der Tür – Julklapp heißt also etwa <b>Weihnachtsklopfen</b>. Im Schwedischen ist das Wort seit 1741 belegt.</p>
<p>Der Brauch ging so: Am Heiligabend schlich man zum Haus von Freunden oder Nachbarn, klopfte an die Tür, warf ein Päckchen hinein – und lief davon, bevor jemand öffnete. Oft war das Geschenk ein Scherz: ein Holzscheit oder eine geschnitzte Puppe, mehrfach eingewickelt. Im 19. Jahrhundert wurde Julklapp in bürgerlichen Familien beliebt.</p>
<p>Auch an der deutschen Ostseeküste, etwa in Pommern, war das „Julklapp-Werfen“ verbreitet. Im Norden sagen manche bis heute „Julklapp“, wenn sie Wichteln meinen. Mehr zur Geschichte: <a href="/woher-kommt-wichteln/">Woher kommt Wichteln?</a></p>

<h2 id="regeln">So geht Julklapp heute</h2>
<ol>
  <li><b>Auslosen:</b> Jede Person zieht heimlich einen Namen – online in einer Minute, <a href="/">kostenlos und ohne Anmeldung</a>.</li>
  <li><b>Budget festlegen:</b> Meist 5 bis 20 Euro – damit sich niemand über- oder unterbeschenkt fühlt.</li>
  <li><b>Mehrfach verpacken:</b> Typisch für Julklapp: Päckchen im Päckchen im Päckchen. Je mehr Lagen, desto größer der Spaß beim Auspacken.</li>
  <li><b>Einen Vers dazulegen:</b> Ein kleiner Reim mit Hinweis auf das Geschenk – ohne den eigenen Namen. Ideen: <a href="/wichtelgedichte/">kurze Wichtelgedichte</a>.</li>
  <li><b>Klopfen und verschwinden:</b> Wer mag, macht es wie früher: anklopfen, Päckchen vor die Tür legen, weglaufen. Bei der Feier landen alle Geschenke einfach in der Mitte.</li>
  <li><b>Raten:</b> Beim Auspacken rät der Beschenkte, wer sein Julklapp war. Erst dann wird aufgelöst – oder nie.</li>
</ol>

<h2 id="unterschied">Julklapp oder Wichteln – was ist der Unterschied?</h2>
<div class="vergleich-wrap"><table class="rules">
<thead><tr><th></th><th>Julklapp</th><th>Wichteln</th></tr></thead>
<tbody>
<tr><td>Herkunft</td><td>Skandinavien, Norddeutschland</td><td>Ganz Deutschland, Österreich, Schweiz</td></tr>
<tr><td>Wer schenkt wem?</td><td>Ausgelost, geheim</td><td>Ausgelost, geheim</td></tr>
<tr><td>Typisch</td><td>Klopfen, mehrfach verpacken, Vers</td><td>Budget, Wunschzettel, Bescherung in der Runde</td></tr>
<tr><td>Heute</td><td colspan="2">Praktisch dasselbe – im Norden heißt es oft Julklapp</td></tr>
</tbody>
</table></div>
<p>Weitere Spielarten wie Schrottwichteln oder Wichteln mit Würfeln: <a href="/wichteln-varianten/">12 Wichtel-Varianten</a>.</p>

{supplies_block(WRAP, 'Zum Verpacken: Päckchen im Päckchen 🎀', note=False)}

<h2>Geschenkideen für den Julklapp</h2>
{personen_chips()}

{DISC_SEARCH}

<h2 id="fragen">Häufige Fragen</h2>
{faq}
{CTA}
</article>"""
    page(path, 'Julklapp: Was ist das? Brauch, Regeln & Ablauf – online auslosen',
         'Was ist Julklapp? Der Weihnachtsbrauch aus Skandinavien und Norddeutschland erklärt: Herkunft, Regeln für heute, Unterschied zum Wichteln – und kostenlos online auslosen.',
         body, crumb='Julklapp', playful=True, extra=ld(faq_ld))


# /wichtel-abschied/ (Toni 20.11.: „mach mal“, Plan 19.11. „Onnis Abschied“) – Onni-Seite: keine Amazon-/BF-Werbung (KINDER_OHNE_AMAZON).
# Erzählt nichts aus Folge 24 (noch nicht geschrieben). Video „Onni sagt Tschüss“ erst nach Abnahme von Text + Bildern einbauen.
ABSCHIED_IDEEN = [
    ('Der Koffer steht bereit', 'Zwei, drei Tage vorher steht ein Mini-Koffer vor der Tür. So wissen die Kinder: Der Abschied kommt – und niemand wird überrascht.'),
    ('Eine Krümelspur zum Fenster', 'Ein paar Kekskrümel führen von der Wichteltür bis zum Fenster: Hier ist der Wichtel in der Nacht hinausgelaufen.'),
    ('„Bin nächstes Jahr wieder da!“', 'Ein kleines Schild an der Tür. Es tröstet und macht schon Vorfreude auf den nächsten Advent.'),
    ('Eine Urkunde für die Kinder', 'Der Wichtel ernennt die Kinder zu offiziellen Wichtel-Freunden – die Vorlage gibt es oben zum Ausdrucken.'),
    ('Ein kleines Abschiedsgeschenk', 'Ein bemalter Stein mit Herz, ein Mini-Brief oder ein Bild vom Wichtel – etwas, das bleibt.'),
    ('Ein letzter Brief an den Wichtel', 'Die Kinder schreiben oder malen am Abend vorher einen Brief. Am Morgen ist er weg – der Wichtel hat ihn mitgenommen.'),
    ('Die Tür ist zu', 'Vor der Tür hängt ein Schild „Geschlossen“ oder „Psst! Hier schläft ein Wichtel“. Die Türschilder findest du bei den Vorlagen der Wichteltür.'),
    ('Ein Erinnerungsfoto', 'Ein Foto der geschmückten Wichteltür – vielleicht der Anfang eines kleinen Wichtel-Albums, Jahr für Jahr.'),
]
ABSCHIED_FAQ = [
    ('Wann verabschiedet sich der Wichtel?', 'Meistens an Heiligabend, nach dem letzten Brief. Manche Familien lassen ihn noch bis Silvester oder bis zum 6. Januar bleiben. Wichtig ist nur, dass der Abschied ein paar Tage vorher angekündigt wird.'),
    ('Was schreibt man in einen Wichtel-Abschiedsbrief?', 'Ein Dank für die schöne Zeit, eine Erinnerung an etwas Lustiges aus dem Advent, ein Hinweis auf ein kleines Abschiedsgeschenk – und das Versprechen, im nächsten Jahr wiederzukommen.'),
    ('Kommt der Wichtel nächstes Jahr wieder?', 'Das entscheidet ihr. Die meisten Wichtel kommen Ende November oder am 1. Dezember zurück – oft mit einem Begrüßungsbrief, der an das letzte Jahr erinnert.'),
    ('Was tun, wenn das Kind den Wichtel vermisst?', 'Den Kummer ernst nehmen und vom Wiedersehen erzählen. Manche Wichtel schicken im Sommer eine Postkarte – das hilft beim Warten.'),
]


def abschied_page():
    path = '/wichtel-abschied/'
    ideen = '\n'.join(f'  <li><b>{esc(t)}:</b> {esc(x)}</li>' for t, x in ABSCHIED_IDEEN)
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in ABSCHIED_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in ABSCHIED_FAQ]}
    druck = ''.join(druck_card(n, t, 679, f'Vorschau: {t}') for n, t in DRUCK_TUER if n in ('tuer-abschied', 'tuer-urkunde'))
    body = f"""<article>
<h1>Wichtel-Abschied: Abschiedsbrief, Ideen &amp; was nach Weihnachten mit der Wichteltür passiert</h1>
<figure class="photo photo-ai onni-portrait">{onni_img('winkt', 'Onni, der Wichtel von WichtelLos, winkt zum Abschied', 220, '')}<figcaption>Onni winkt · KI-generiert</figcaption></figure>
<p class="lead">Wenn Heiligabend kommt, packt der Wichtel seinen Koffer. Für viele Kinder ist das der traurigste Moment der Adventszeit. Hier findest du Onnis Abschiedsbrief zum Vorlesen und Ausdrucken, Ideen für den letzten Wichtel-Tag und Tipps, wenn beim Abschied Tränen fließen.</p>
<p class="chips-line">Direkt zu: <a href="#wann">Wann geht der Wichtel?</a> · <a href="#brief">Abschiedsbrief</a> · <a href="#ideen">8 Ideen</a> · <a href="#traurig">Wenn das Kind traurig ist</a> · <a href="#danach">Nach Weihnachten</a> · <a href="#fragen">Fragen</a></p>

<h2 id="wann">Wann geht der Wichtel?</h2>
<p>Meistens an <b>Heiligabend</b>, nach dem letzten Brief. Manche Familien lassen ihn noch bis Silvester oder bis zum 6. Januar bleiben. Wichtig ist nur, dass der Abschied angekündigt wird – zum Beispiel ein paar Tage vorher mit einem Mini-Koffer vor der Tür. So kommt er nicht plötzlich, und die Kinder können sich noch verabschieden.</p>

<h2 id="brief">Onnis Abschiedsbrief zum Vorlesen</h2>
<blockquote class="letter">
<p><b>Frohe Weihnachten!</b></p>
<p>Heute ist Heiligabend – und für mich wird es Zeit, nach Hause zu ziehen. Ich hatte so eine schöne Zeit bei euch!</p>
<p>Danke für eure Briefe, die Kekse und dass ihr meine Tür nie aufgemacht habt. Ich habe euch ein kleines Abschiedsgeschenk dagelassen.</p>
<p>Nächstes Jahr komme ich wieder. Versprochen!</p>
<p>Euer Onni</p>
</blockquote>
<p>Zum Ausdrucken gibt es den Brief als kleine Wichtelpost (4 pro Seite) – den Namen eures Wichtels tragt ihr selbst ein. Dazu passt die Wichtel-Urkunde für die Kinder:</p>
<div class="ausmal-grid druck-grid">
{druck}
</div>
<p class="hint">🌙 Onnis letzte Geschichte im Advent erscheint an Heiligabend im <a href="/onni-adventskalender/">Onni-Adventskalender</a>.</p>

<h2 id="ideen">8 Ideen für den letzten Wichtel-Tag</h2>
<ol>
{ideen}
</ol>

<h2 id="traurig">Wenn das Kind traurig ist</h2>
<ul>
  <li><b>Ernst nehmen:</b> Traurig sein ist in Ordnung. Sätze wie „Ist doch nicht schlimm“ helfen selten – besser: „Du hast Onni richtig lieb gewonnen, oder?“</li>
  <li><b>Vom Wiedersehen erzählen:</b> Der Wichtel kommt im nächsten Advent wieder. Ein Kalender, auf dem die Kinder die Monate abstreichen, macht das greifbar.</li>
  <li><b>Etwas bleibt da:</b> Der Abschiedsbrief, die Urkunde oder ein Foto der Tür kommen in eine Erinnerungskiste.</li>
  <li><b>Post im Sommer:</b> Manche Wichtel schicken mitten im Jahr eine Postkarte aus ihrem Zuhause – eine schöne Überraschung beim Warten.</li>
</ul>

<h2 id="danach">Was passiert nach Weihnachten mit der Wichteltür?</h2>
<p>Dafür gibt es keine feste Regel – jede Familie macht es ein bisschen anders:</p>
<ul>
  <li><b>Abbauen und einpacken:</b> Tür, Möbel und Briefe kommen in eine „Wichtel-Kiste“ und warten dort auf den nächsten Advent.</li>
  <li><b>Die Tür bleibt, der Wichtel schläft:</b> Ein Schild „Psst! Hier schläft ein Wichtel“ – und die Tür darf das ganze Jahr bleiben.</li>
  <li><b>Neu bauen:</b> Im nächsten Jahr eine eigene Tür basteln – Anleitung: <a href="/wichteltuer-selber-bauen/">Wichteltür selber bauen</a>.</li>
</ul>
<p>Alles über den Brauch, den Begrüßungsbrief, die Türschilder und 24 Streiche für den Advent: <a href="/wichteltuer/">Wichteltür</a>.</p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}

<h2>Und für die Großen: Wichteln in der Familie</h2>
<p>Ihr wollt selbst wichteln – zu Weihnachten, mit Kollegen oder im neuen Jahr? Namen eintragen, auslosen, jeder bekommt seinen geheimen Link – kostenlos und ohne Anmeldung.</p>
{CTA}
</article>"""
    page(path, 'Wichtel-Abschied: Abschiedsbrief, Ideen & Tipps für Eltern',
         'Wenn der Wichtel an Heiligabend geht: Abschiedsbrief zum Vorlesen und Ausdrucken, 8 Ideen für den letzten Wichtel-Tag, Tipps, wenn Kinder traurig sind, und was mit der Wichteltür passiert.',
         body, crumb='Wichtel-Abschied', playful=True, extra=ld(faq_ld))


# /links/ = „Link in Bio“ für Instagram, TikTok, YouTube, Pinterest (Toni 18.11.: Leute von Social Media zu Kaufseiten).
# noindex, nicht in Sitemap/Fuß. Oben LINKS_AKTUELL = Seiten zu den aktuellen Videos (bei neuen Reels hier ergänzen).
# Die 4 Haupt-Knöpfe ganz oben (Toni 06.12.: „wir brauchen Geld“ – ein Wegweiser statt vieler Links)
LINKS_HAUPT = [
    ('📦', 'Päckchen mit Gruß verschicken, kostenlos', '/paeckchen-verschicken/'),
    ('🎄', 'Alle Türchen kostenlos ansehen', '/onni-adventskalender/'),
    ('☕', 'Onnis Tassen & Geschenke (Shop)', 'https://wichtellos.myspreadshop.de'),
    *([('💌', 'Persönlicher Brief von Onni (Video-Gruß)', GRUSS_URL)] if GRUSS_LIVE else []),
    ('🎁', 'Onnis Geschenkideen bei Amazon*', 'https://www.amazon.de/shop/wichtellos'),
    ('❤️', 'Onnis Favoriten: schöne Fundstücke', '/onnis-favoriten/'),
    ('🔥', 'Das kaufen gerade viele: Amazon-Bestseller*', BESTSELLER_URL),
    ('💛', 'Onni unterstützen (Ko-fi)', 'https://ko-fi.com/wichtellos'),
]
LINKS_AKTUELL = [
    ('📲', 'WhatsApp-Kanal: keine Folge verpassen', 'https://whatsapp.com/channel/0029VbEUIyQ2v1Ivl9hGmF2Z'),
    ('👵', 'Geschenke für Oma & Opa', '/geschenke-fuer-oma-und-opa/'),
    ('😂', 'Lustige Wichtelgeschenke', '/lustige-wichtelgeschenke/'),
    ('🔤', 'Wichteln mit Buchstaben', '/wichtelgeschenke-mit-buchstaben/'),
    ('🗑️', 'Schrottwichteln: Regeln & Ideen', '/schrottwichteln/'),
]
LINKS_FEST = [
    ('🎲', 'Wichteln auslosen – kostenlos', '/'),
    ('💶', 'Wichtelgeschenke unter 10 €', '/wichtelgeschenke-unter-10-euro/'),
    ('🎁', 'Onnis Geschenkefinder', '/geschenke-generator/'),
    ('💼', 'Wichteln im Büro', '/wichteln-im-buero/'),
    ('🚪', 'Wichteltür & 24 Streiche', '/wichteltuer/'),
    ('☕', 'Unser Shop: Tassen, Pullis & mehr', '/wichtel-tassen/'),
    ('💬', 'Fragen zum Wichteln? Frag Onni in ChatGPT', 'https://chatgpt.com/b/wichtellos-de'),
]


def links_page():
    ext = lambda h: ' rel="noopener"' if h.startswith('http') else ''
    btn = lambda i, t, h: f'<a class="lb-btn" href="{esc(h)}"{ext(h)}><span class="lb-ico" aria-hidden="true">{i}</span><span class="lb-txt">{esc(t)}</span></a>'
    def hbtn(i, t, h):
        rel = ' rel="sponsored nofollow noopener"' if 'amazon.' in h else (' rel="noopener"' if h.startswith('http') else '')
        return f'<a class="lb-btn lb-haupt" href="{esc(h)}"{rel}><span class="lb-ico" aria-hidden="true">{i}</span><span class="lb-txt">{esc(t)}</span></a>'
    haupt = '\n'.join(hbtn(*x) for x in LINKS_HAUPT)
    akt = '\n'.join(btn(*x) for x in LINKS_AKTUELL)
    fest = '\n'.join(btn(*x) for x in LINKS_FEST)
    kopf = paeckchen_szene() or f"""<div class="lb-kopf">
{onni_img('winkt', 'Onni, der WichtelLos-Wichtel, winkt', 128, 'links-onni')}
<div class="lb-blase">
<h1>Hallo, ich bin Onni! 👋</h1>
<p>Schön, dass du hier bist!</p>
</div>
</div>"""
    body = f"""<article class="links-seite">
{kopf}
<div class="lb-liste">
{haupt}
</div>
<p class="disclosure">* Werbelink: Bestellt ihr darüber, kostet es euch keinen Cent mehr – aber Onni bekommt eine kleine Unterstützung 💛 Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
<h2>👉 Außerdem …</h2>
<div class="lb-liste lb-hell">
{akt}
</div>
<h2>Außerdem beliebt</h2>
<div class="lb-liste lb-hell">
{fest}
</div>
<p class="social">Folge uns: {social_links()}</p>
</article>"""
    page('/links/', 'WichtelLos – alle Links', 'Alle Links von WichtelLos: Geschenkideen aus den Videos, Wichteln auslosen, Wichteltür und Shop.',
         body, noindex=True, extra=PK_CSS if 'pk-daten' in kopf else '')

# 3D-Päckchen (Toni 30.12.: „wir müssen uns abheben vom Rest“, online nach „ja mach“): assets/paeckchen.css|js, ohne Bibliothek.
# Oben auf /links/: 6 Päckchen je Anlass, darin Ideen aus berater-ideen.txt mit Produkt aus amazon-daten.json; jeden Tag liegt ein anderes zuerst drin.
PK_CSS = '\n<link rel="stylesheet" href="/assets/paeckchen.css">'
PK_RAUS = ('ab 18', 'Massageöl')  # Onni ist auch für Kinder da
PK_ANLAESSE = [
    ('geb', 'Geburtstag', [('oma', 'Oma'), ('mama', 'Mama'), ('opa', 'Opa'), ('frau', 'Freundin'), ('mann', 'Freund'), ('k1', 'Kind')]),
    ('danke', 'Danke', [('nach', 'Nachbarn'), ('kol', 'Kollegin'), ('lehr', 'Lehrerin'), ('mama', 'Mama'), ('oma', 'Oma'), ('papa', 'Papa')]),
    ('bess', 'Gute Besserung', [('oma', 'Oma'), ('frau', 'Freundin'), ('opa', 'Opa'), ('mama', 'Mama'), ('kol', 'Kollegin'), ('k2', 'Kind')]),
]


def pk_bild(name):
    return f'<img class="onni" id="pk-onni" src="/fotos/onni-finder/{name}.webp" width="226" height="226" alt="Wichtel Onni mit roter Mütze">'


def paeckchen_szene():
    """Szene mit 6 Päckchen für /links/; '' wenn keine frischen Amazon-Daten (höchstens 72 Std.) da sind, dann bleibt der alte Kopf."""
    from datetime import datetime, timedelta, timezone
    import berater_ideen as bi
    if not AMAZON_DATEN.exists():
        return ''
    d = json.loads(AMAZON_DATEN.read_text(encoding='utf-8'))
    zeit = datetime.fromisoformat(d['stand'])
    if datetime.now(timezone.utc) - zeit > timedelta(hours=72):
        return ''
    ideen = [(i, bi.produkt(d, i)) for i in bi.ideen() if not any(r in i['n'] for r in PK_RAUS)]
    ideen = [(i, p) for i, p in ideen if p]
    aus = []
    for a, an, wer in PK_ANLAESSE:
        liste, start = [], set()
        for w, wn in wer:
            t = [x for x in ideen if w in x[0]['w'] and a in x[0]['a']]
            if not t:
                print('!!! 3D-Päckchen: keine Produkte für', an, wn, '– /links/ bekommt den alten Kopf')
                return ''
            t.sort(key=lambda x: (x[0]['n'] in start, len(x[0]['a']) + len(x[0]['w'])))  # jedes Päckchen beginnt mit etwas anderem
            start.add(t[0][0]['n'])
            liste.append({'n': wn, 'g': [{'n': i['n'], 't': i['t'], 'url': p['url'], 'img': p['img'], 'preis': p['preis']} for i, p in t[:8]]})
        aus.append({'k': a, 'n': an, 'wer': liste})
    print('3D-Päckchen:', sum(len(w['g']) for a in aus for w in a['wer']), 'Geschenke')
    js = json.dumps({'stand': d['stand'], 'text': _berlin(zeit).strftime('%d.%m.%Y, %H:%M'), 'anlaesse': aus}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return f"""<div class="pk">
<div class="wald" id="pk-wald">
<div class="hinten"></div><div class="boden"></div>
<div class="oben"><h1>Mach ein Geschenk auf!</h1><div class="anlass" id="pk-anlass" role="group" aria-label="Anlass"></div></div>
<div class="licht"></div>
<div class="buehne" id="pk-buehne" aria-hidden="true"></div>
<div id="pk-tasten"></div>
{pk_bild('onni-hallo')}
<p class="onnisagt" id="pk-sagt">Tipp auf ein Päckchen! Jeden Tag ist was anderes drin.</p>
<div id="pk-karte" aria-live="polite"></div>
</div>
<script type="application/json" id="pk-daten">{js}</script>
<script src="/assets/paeckchen.js" defer></script>
</div>
<h2>Mehr von Onni</h2>"""


PAECKCHEN_FAQ = [
    ('Kostet das Verschicken etwas?', 'Nein. Das Päckchen ist kostenlos, ohne Anmeldung und ohne App.'),
    ('Kann jemand anderes meinen Gruß lesen?', 'Nur, wer den Link hat. Namen und Text stecken im Link selbst, wir speichern sie nicht.'),
    ('Geht das auch ohne WhatsApp?', 'Ja. Tipp auf „Link kopieren“ und füge den Link ein, wo du magst, zum Beispiel in eine E-Mail oder SMS.'),
    ('Ist da ein echtes Geschenk drin?', 'Nein, im Päckchen steckt dein Gruß. Wenn du etwas zum Auspacken suchst, hilft dir Onni auf der Seite <a href="/was-schenke-ich/">Was schenke ich wem?</a>'),
]


def paeckchen_page():
    path = '/paeckchen-verschicken/'
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{a}</p>' for q, a in PAECKCHEN_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a.replace('href="/', f'href="{DOMAIN}/')}} for q, a in PAECKCHEN_FAQ]}
    body = f"""<article>
<div class="pk">
<div class="wald klein" id="pk-wald">
<div class="hinten"></div><div class="boden"></div>
<div class="oben"><h1 id="pk-titel">Verschick ein Päckchen!</h1></div>
<div class="licht"></div>
<div class="buehne" id="pk-buehne" aria-hidden="true"></div>
<div class="anh" id="pk-anh"></div>
{pk_bild('onni-hallo')}
<div id="pk-drin" aria-live="polite"></div>
</div>
<noscript><p>Zum Verschicken und Aufmachen braucht das Päckchen JavaScript.</p></noscript>
<form class="form" id="pk-form">
<div class="zwei">
<div><label for="pk-fuer">Für wen?</label><input id="pk-fuer" maxlength="24" placeholder="Oma" autocomplete="off"></div>
<div><label for="pk-von">Von wem?</label><input id="pk-von" maxlength="24" placeholder="dein Name" autocomplete="off"></div>
</div>
<fieldset><legend>Wozu?</legend><div class="wahl" id="pk-wozu"></div></fieldset>
<fieldset><legend>Welches Papier?</legend><div class="wahl farbe" id="pk-farbe"></div></fieldset>
<label for="pk-text">Das steht drin</label>
<textarea id="pk-text" maxlength="220"></textarea>
<button class="neu" type="button" id="pk-neu">Anderer Spruch von Onni</button>
<a class="los" id="pk-wa" href="https://wa.me/" target="_blank" rel="noopener">Per WhatsApp verschicken</a>
<button class="los hell" type="button" id="pk-probe">Erst selbst aufmachen</button>
<button class="los hell" type="button" id="pk-kopie">Link kopieren</button>
<p class="klein2">Kostenlos und ohne Anmeldung. Namen und Text stecken nur im Link, wir speichern sie nicht.</p>
</form>
<div class="danach" id="pk-danach" hidden>
<a class="los" id="pk-selbst" href="{path}">Selbst ein Päckchen verschicken</a>
<a class="los hell" href="/links/">Ein echtes Geschenk aussuchen</a>
</div>
</div>
<div id="pk-info">
<h2>Virtuelles Geschenk zum Auspacken</h2>
<p>Schreib einen Gruß, such das Papier aus und schick den Link. Wer ihn öffnet, tippt auf das Päckchen, der Deckel fliegt weg und dein Gruß kommt heraus. Das geht zum neuen Jahr, zum Geburtstag, als Danke, als Gute Besserung oder einfach so.</p>
<h2 id="fragen">Häufige Fragen</h2>
{faq}
</div>
</article>
<script src="/assets/paeckchen.js" defer></script>"""
    page(path, 'Virtuelles Geschenk verschicken: Päckchen zum Auspacken, kostenlos',
         'Schick jemandem ein Päckchen zum Aufmachen: Gruß schreiben, Papier aussuchen, per WhatsApp verschicken. Kostenlos und ohne Anmeldung.',
         body, extra=PK_CSS + ld(faq_ld))
    # Vorschau in WhatsApp: spricht die Person an, die das Päckchen bekommt
    f = OUT / path.strip('/') / 'index.html'
    html = f.read_text(encoding='utf-8')
    html = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Ein Päckchen für dich!', html)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\1Tipp drauf und mach es auf.', html)
    html = html.replace('/og-image.png">', '/og/paeckchen-verschicken.jpg">', 1)  # jpg: als png zu groß für WhatsApp
    f.write_text(html, encoding='utf-8')


# ---------- Onnis Geschenkefinder (Toni 10.12.: „soll live gehn“) ----------
# Läuft auf der alten Generator-Adresse (Rankings behalten). /geschenkfinder/ und /finder-vorschau-q7m/ leiten weiter.
# Eigene Dateien assets/onni-finder.css|js, Ideen in finder_ideen.py → /geschenke-generator/ideen.json.
FINDER_TEST_PFAD = '/geschenke-generator/'
# Eigene Tracking-ID nur für den Finder (Toni 10.12., im PartnerNet anlegen) – leer = AMAZON_TAG. So zeigt das PartnerNet, was der Finder verdient.
FINDER_TAG = 'wichtellosfinder-21'
FINDER_MEDIEN = '/fotos/onni-finder/'  # Tonis Bilder/Videos (Rohdateien: marketing/finder-konzept/onni-medien/roh/)
# Schlüssel: (Bild, Video oder '', Schleife?, Platzhalter-Bild, Dateiname für den Platzhalter-Hinweis)
FINDER_MEDIA = {
    'hallo': ('onni-hallo.webp', 'onni-hallo.mp4', True, '/fotos/onni/sticker-winkt.webp', 'Begrüßung, Onni winkt'),
    'gruebelt': ('onni-gruebelt.webp', '', False, '', 'Onni grübelt'),
    'daumen': ('onni-daumen.webp', '', False, '/fotos/onni/sticker-daumen.webp', 'Daumen hoch'),
    'auspacken': ('onni-auspacken.webp', 'onni-auspacken.mp4', False, '/fotos/onni/sticker-geschenk.webp', 'Auspacken'),
    'geheimtipp': ('onni-geheimtipp.webp', '', False, '/fotos/onni/sticker-psst.webp', 'Geheimtipp, Psst'),
    'schulterzucken': ('onni-schulterzucken.webp', '', False, '', 'Nichts gefunden, Schulterzucken'),
    'sack0': ('onni-sack-leer.webp', '', False, '', 'Geschenkesack leer'),
    'sack1': ('onni-sack-halb.webp', '', False, '', 'Geschenkesack halb voll'),
    'sack2': ('onni-sack-voll.webp', '', False, '', 'Geschenkesack voll'),
}
# (Schlüssel, Karte, Emoji, Name im „weil“, „für …“, Mehrzahl?, passende Daten-Schlüssel, Onnis Satz) – keine Gedankenstriche (Toni 10.12.)
FINDER_PERSONEN = [
    ('oma', 'Oma', '👵', 'Oma', 'Oma', 0, 'oma', 'Omas sind die Besten! Meine strickt mir jedes Jahr einen neuen Schal.'),
    ('opa', 'Opa', '👴', 'Opa', 'Opa', 0, 'opa', 'Opas haben immer eine Geschichte parat. Da finden wir was Schönes.'),
    ('mama', 'Mama', '👩', 'Mama', 'Mama', 0, 'mama', 'Für Mama gebe ich mir besonders viel Mühe.'),
    ('papa', 'Papa', '👨', 'Papa', 'Papa', 0, 'papa', 'Papas sagen immer, sie brauchen nichts. Stimmt aber nie.'),
    ('partnerin', 'Partnerin', '💕', 'deine Partnerin', 'deine Partnerin', 0, 'partner frau', 'Für dein Herzblatt? Da wird mir ganz warm unter der Mütze.'),
    ('partner', 'Partner', '💙', 'dein Partner', 'deinen Partner', 0, 'partner mann', 'Für dein Herzblatt? Da wird mir ganz warm unter der Mütze.'),
    ('freundin', 'Freundin', '🌸', 'deine Freundin', 'deine Freundin', 0, 'freund frau', 'Gute Freundinnen verdienen gute Geschenke. Los geht es!'),
    ('freund', 'Freund', '🤝', 'dein Freund', 'deinen Freund', 0, 'freund mann', 'Gute Freunde verdienen gute Geschenke. Los geht es!'),
    ('kollegin', 'Kollegin', '💼', 'deine Kollegin', 'deine Kollegin', 0, 'kollege', 'Fürs Büro also. Nicht zu persönlich, aber mit Herz.'),
    ('kollege', 'Kollege', '🗂️', 'dein Kollege', 'deinen Kollegen', 0, 'kollege', 'Fürs Büro also. Nicht zu persönlich, aber mit Herz.'),
    ('teen', 'Teenager', '🎧', 'dein Teenager', 'deinen Teenager', 0, 'teen', 'Teenager sind schwierig? Keine Sorge, ich kenne ein paar Tricks.'),
    ('kind', 'Kind', '🧸', 'das Kind', 'das Kind', 0, 'kind', 'Für ein Kind! Darin bin ich als Wichtel echter Profi.'),
    ('paar', 'Paar', '💑', 'die beiden', 'die beiden', 1, 'paar', 'Gleich zwei auf einmal, das wird ein Doppelpack Freude.'),
    ('wichtel', 'Wichtel-Partner', '🎁', 'dein Wichtel', 'deinen Wichtel', 0, 'frau mann freund kollege', 'Ein Wichtelgeschenk! Mein Lieblingsthema.'),
    ('gastgeber', 'Gastgeber', '🕯️', 'die Gastgeber', 'die Gastgeber', 1, 'frau mann paar mama papa oma opa freund kollege', 'Ein Mitbringsel? Kleine Dinge machen oft die größte Freude.'),
]
# Interesse → (Einzahl, Mehrzahl) für „Weil Oma gern liest …“
FINDER_MAG_SATZ = {
    'genuss': ('gern genießt', 'gern genießen'), 'gemuetlich': ('es gern gemütlich hat', 'es gern gemütlich haben'),
    'kreativ': ('gern kreativ ist', 'gern kreativ sind'), 'technik': ('Technik liebt', 'Technik lieben'),
    'draussen': ('gern draußen ist', 'gern draußen sind'), 'garten': ('gern im Garten werkelt', 'gern im Garten werkeln'),
    'lesen': ('gern liest', 'gern lesen'), 'spiele': ('gern spielt und rätselt', 'gern spielen und rätseln'),
    'lustig': ('gern lacht', 'gern lachen'), 'beauty': ('sich gern verwöhnen lässt', 'sich gern verwöhnen lassen'),
    'erlebnis': ('gern etwas erlebt', 'gern etwas erleben'), 'reisen': ('gern verreist', 'gern verreisen'),
    'gaming': ('gern zockt', 'gern zocken'), 'kaffee': ('Kaffee oder Tee liebt', 'Kaffee oder Tee lieben'),
    'kochen': ('gern kocht und backt', 'gern kochen und backen'), 'musik': ('Musik liebt', 'Musik lieben'),
    'fitness': ('gern Sport macht', 'gern Sport machen'), 'fan': ('für Fußball schwärmt', 'für Fußball schwärmen'),
    'tiere': ('Tiere liebt', 'Tiere lieben'), 'heimwerken': ('gern heimwerkt', 'gern heimwerken'),
    'foto': ('gern fotografiert', 'gern fotografieren'), 'mode': ('Mode und Schmuck mag', 'Mode und Schmuck mögen'),
    'fahrzeug': ('gern mit Auto, Motorrad oder Rad unterwegs ist', 'gern mit Auto, Motorrad oder Rad unterwegs sind'),
    'buero': ('viel am Schreibtisch sitzt', 'viel am Schreibtisch sitzen'),
    # Zusatz-Interessen (finder_ideen.EXTRA_MAG, 10.12.)
    'tv': ('gern Filme und Serien schaut', 'gern Filme und Serien schauen'), 'pc': ('viel am Computer sitzt', 'viel am Computer sitzen'),
    'handy': ('das Handy immer dabei hat', 'das Handy immer dabei haben'), 'suess': ('gern nascht', 'gern naschen'),
    'grillen': ('gern grillt', 'gern grillen'), 'wein': ('gern mal anstößt', 'gern mal anstoßen'),
    'deko': ('es zu Hause schön haben mag', 'es zu Hause schön haben mögen'), 'schlaf': ('gern entspannt', 'gern entspannen'),
    'yoga': ('Ruhe und Yoga mag', 'Ruhe und Yoga mögen'), 'camping': ('gern zeltet und wandert', 'gern zelten und wandern'),
    'sterne': ('gern in den Sternenhimmel schaut', 'gern in den Sternenhimmel schauen'),
}
FINDER_ARTEN = [
    ('nuetzlich', '🛠️', 'Nützlich', 'es nützlich sein soll'), ('lustig', '😂', 'Lustig', 'es lustig sein soll'),
    ('erlebnis', '🎟️', 'Erlebnis', 'ein Erlebnis mehr zählt als ein Ding'), ('selbst', '✂️', 'Selbst gemacht', 'Selbstgemachtes von Herzen kommt'),
    ('schnell', '⏰', 'Muss schnell gehen', 'es schnell gehen muss'),
]
FINDER_FAQ = [
    ('Wie findet Onni passende Geschenke?', 'Du beantwortest drei kurze Fragen: für wen, Anlass und Budget, und was die Person mag. '
     'Onni sucht dann aus über 1.600 handverlesenen Ideen die heraus, die wirklich passen, und sagt dir zu jeder, warum.'),
    ('Kostet der Geschenkefinder etwas?', 'Nein. Der Geschenkefinder ist kostenlos und ohne Anmeldung. Deine Antworten bleiben in deinem Browser.'),
    ('Wie aktuell sind die Preise?', 'Die Preise kommen einmal am Tag von Amazon und können sich ändern. Unter jedem Preis steht, von wann er ist. Es gilt der Preis bei Amazon.'),
    ('Was ist Onnis Geschenkesack?', 'Tippe bei einer Idee auf das Herz, dann landet sie in Onnis Sack. Den Sack kannst du als Link teilen, '
     'zum Beispiel mit Geschwistern: Wer schenkt was?'),
    ('Verdient WichtelLos an den Links?', 'Ja. Die Amazon-Knöpfe sind Werbung (Affiliate-Links). Kaufst du darüber, bekommen wir eine kleine Provision. '
     'Für dich ändert sich der Preis nicht. Damit bleibt die Wichtel-Auslosung kostenlos.'),
]


def weiterleitung(alt, neu):
    """GitHub Pages kann kein 301: kleine Seite mit canonical + meta refresh; Parameter (?…) und #… werden mitgenommen."""
    ordner = OUT / alt.strip('/')
    ordner.mkdir(parents=True, exist_ok=True)
    (ordner / 'index.html').write_text(f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Weitergeleitet – WichtelLos</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{DOMAIN}{neu}">
<meta http-equiv="refresh" content="0; url={neu}">
<script>location.replace('{neu}' + location.search + location.hash)</script></head>
<body><p>Diese Seite ist umgezogen: <a href="{neu}">weiter zu Onnis Geschenkefinder</a>.</p></body></html>''', encoding='utf-8')


def _finder_produkt(ad, q, bis):
    """Erstes passendes Amazon-Produkt (Bild + Preis) zur Suche; Produktname muss ein Suchwort enthalten."""
    from finder_teuer import SPANNEN, FALSCH, PFLICHT
    mx = str(bis) if bis < 9999 else ''
    treffer = ad['suche'].get(f'{q}|{mx}', []) or ad['suche'].get(q + '|', [])
    von = SPANNEN.get(bis, 0)
    if von:  # große Budgets (30.12.): Produkt muss in der Preisspanne liegen, Zubehör und Ersatzteile raus
        treffer = [x for x in ad['suche'].get(f'{q}|{von}-{mx}', []) + treffer
                   if von <= (x.get('betrag') or 0) <= bis and not FALSCH.search(x['titel'])
                   and re.search(PFLICHT.get(q, ''), x['titel'], re.I)]
    treffer = [x for x in treffer if x.get('img') and x.get('preis')]
    woerter = [w[:max(4, len(w) - 2)] for w in re.findall(r'\w{4,}', q.lower())]
    treffer = [x for x in treffer if any(w in x['titel'].lower() for w in woerter)]
    if not treffer:
        return None
    x = treffer[0]
    url = re.sub(r'([?&]tag=)[^&]+', r'\g<1>' + (FINDER_TAG or AMAZON_TAG), x['url'])
    pr = {'url': url, 'img': x['img'], 'preis': x['preis'], 'betrag': x['betrag'], 'titel': x['titel']}
    if x.get('rabatt'):
        pr.update(rabatt=x['rabatt'], statt=x['statt'], statt_art=x.get('statt_art', 'Statt:'))
    return pr


def _onni_finder():
    """Onni-Produkte aus dem eigenen Shop für die Karte „Von Onni“ im Geschenkefinder (Toni 10.12.)."""
    from onni_shop import MOTIVE, PRODUKTE
    utm = 'utm_source=wichtellos&utm_medium=website&utm_campaign=geschenkefinder'
    out = []
    for pt, kinder in (('31', 0), ('814', 1)):
        typ, preis, farbe = PRODUKTE[pt]
        for name, pfad, sid in MOTIVE.values():
            out.append([name, typ, preis, float(preis.split()[0].replace(',', '.')), f'/fotos/onni-shop/{sid}-{pt}.webp',
                        f'{SHOP_URL}/{pfad}?sellable={sid}-{pt}' + (f'&appearance={farbe}' if farbe else '') + '&' + utm, kinder])
    return out


def produkt_feed():
    """Produktliste für ChatGPT (Business Hub → Produkte → „Gehostete URL“, Toni 11.12.): /produkte.csv.
    Quelle = Onni-Laden (onni_shop.py, Preise dort pflegen!). Fotos = JPG-Kopien in fotos/onni-shop/.
    ChatGPT holt die Datei selbst; spätestens alle 14 Tage muss sie neu erzeugt werden (jeder Build reicht)."""
    import csv, io
    from onni_shop import MOTIVE, PRODUKTE
    # url muss auf der bestätigten Domain liegen (ChatGPT lehnt myspreadshop.de ab) → Onni-Laden auf /wichtel-tassen/,
    # dort sind alle 28 Produkte (über die 4 Reiter); gekauft wird von dort im Spreadshop.
    art = {  # Produkttyp: (Kategorie, Zusatz zur Beschreibung, Geschlecht, Altersgruppe)
        '31': ('Home & Garden > Kitchen & Dining > Tableware > Drinkware > Mugs', 'Weiße Keramiktasse, spülmaschinenfest.', '', 'adult'),
        '268': ('Home & Garden > Kitchen & Dining > Tableware > Drinkware > Mugs', 'Keramiktasse mit farbigem Henkel und Innenseite.', '', 'adult'),
        '56': ('Apparel & Accessories > Handbags, Wallets & Cases > Handbags', 'Stoffbeutel aus Baumwolle in Weiß.', 'unisex', 'adult'),
        '813': ('Apparel & Accessories > Clothing > Shirts & Tops', 'Bio-T-Shirt für Frauen in Weiß.', 'female', 'adult'),
        '812': ('Apparel & Accessories > Clothing > Shirts & Tops', 'Bio-T-Shirt für Männer in Weiß.', 'male', 'adult'),
        '814': ('Apparel & Accessories > Clothing > Shirts & Tops', 'Bio-T-Shirt für Kinder in Weiß.', 'unisex', 'kids'),
        '654': ('Apparel & Accessories > Clothing > Activewear > Sweatshirts', 'Bio-Hoodie für Kinder in Weiß.', 'unisex', 'kids'),
    }
    felder = ['item_id', 'title', 'description', 'url', 'brand', 'seller_name', 'seller_url', 'image_url', 'availability',
              'price', 'condition', 'product_category', 'color', 'gender', 'age_group', 'target_countries', 'store_country']
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(felder)
    # Pinterest-Katalog (Marketing 14.12., Toni „mach“): gleiche Produkte, Pinterest-Spaltennamen → /pinterest-produkte.csv
    pbuf = io.StringIO()
    pw = csv.writer(pbuf, lineterminator='\n')
    pw.writerow(['id', 'title', 'description', 'link', 'image_link', 'price', 'availability', 'condition',
                 'google_product_category', 'brand', 'gender', 'age_group', 'color'])
    for m, (name, pfad, sid) in MOTIVE.items():
        for pt, (typ, preis, farbe) in PRODUKTE.items():
            if not (SRC / 'fotos' / 'onni-shop' / f'{sid}-{pt}.jpg').exists():
                continue
            kat, zusatz, geschlecht, alter = art[pt]
            betrag = preis.split()[0].replace(',', '.')
            w.writerow([
                f'onni-{m}-{pt}', f'{typ} „{name}“ – Onni, der kleine Wichtel von WichtelLos',
                f'{typ} mit dem Motiv „{name}“: Onni ist der kleine Wichtel aus den WichtelLos-Geschichten auf Instagram, '
                f'TikTok und YouTube. {zusatz} Schönes Geschenk zum Wichteln, für Wichtel-Fans und für die Weihnachtszeit. '
                'Gedruckt und verschickt von Spreadshirt.',
                f'https://wichtellos.de/wichtel-tassen/?produkt=onni-{m}-{pt}#onni-laden',
                'WichtelLos', 'Spreadshirt (sprd.net AG)', SHOP_URL + '/',
                f'https://wichtellos.de/fotos/onni-shop/{sid}-{pt}.jpg', 'in_stock', f'{betrag} EUR', 'new', kat,
                'Weiß' if farbe == '1' or pt == '31' else '', geschlecht, alter, '["DE"]', 'DE'])
            pw.writerow([
                f'onni-{m}-{pt}', f'{typ} „{name}“ – Onni, der kleine Wichtel',
                f'{typ} mit dem Motiv „{name}“: Onni ist der kleine Wichtel aus den WichtelLos-Gute-Nacht-Geschichten. '
                f'{zusatz} Schönes Geschenk zum Wichteln und für die Weihnachtszeit. Gedruckt und verschickt von Spreadshirt.',
                f'https://wichtellos.de/wichtel-tassen/?produkt=onni-{m}-{pt}#onni-laden',
                f'https://wichtellos.de/fotos/onni-shop/{sid}-{pt}.jpg', f'{betrag} EUR', 'in stock', 'new', kat,
                'WichtelLos', geschlecht or 'unisex', alter, 'Weiß' if farbe == '1' or pt == '31' else ''])
    (OUT / 'produkte.csv').write_text(buf.getvalue(), encoding='utf-8')
    (OUT / 'pinterest-produkte.csv').write_text(pbuf.getvalue(), encoding='utf-8')


def finder_neu_page():
    from finder_ideen import export as finder_export, STUFEN, GOENN, FINDER_MAG
    from finder_teuer import SPANNEN
    from geschenke import ANLAESSE, ANL_HART
    import hashlib
    roh = finder_export()
    # Bild + Preis aus der Creators API (amazon-daten.json, nachts 02:00), bis 72 Std. alt (13.12.); den Preis zeigt das JS nur bis 24 Std.
    from datetime import datetime, timedelta, timezone
    stand_iso, stand_text, n_prod = '', '', 0
    if AMAZON_DATEN.exists():
        ad = json.loads(AMAZON_DATEN.read_text(encoding='utf-8'))
        zeit = datetime.fromisoformat(ad['stand'])
        if datetime.now(timezone.utc) - zeit <= timedelta(hours=72):
            stand_iso, stand_text = ad['stand'], _berlin(zeit).strftime('%d.%m.%Y, %H:%M')
            for e in roh:
                if e[10] or re.search(r'gutschein|erlebnis', e[0].lower()):
                    continue
                prs = {b: p for b in e[12] if b in SPANNEN and (p := _finder_produkt(ad, e[2], b))}
                e[11] = prs.get(e[4]) if e[4] in SPANNEN else _finder_produkt(ad, e[2], e[4])
                if prs:
                    e.append(prs)
                n_prod += bool(prs or e[11])
    print(f'Geschenkefinder: {len(roh)} Ideen, {n_prod} mit Produktbild/Preis')
    # Hobby-Ideen (10.12.: 425 Hobbys × Vorlagen wie im alten Generator) – Ideen entstehen im Browser,
    # Produkte dazu kommen aus hobby-produkte.json (wird erst bei einem Hobby-Treffer geladen)
    from hobbys import HOBBYS, BAUSTEINE
    hob_pr = {}
    if stand_iso:
        for h in HOBBYS:
            for b in BAUSTEINE.get(h[3], BAUSTEINE['a']):
                q = b[2].replace('{L}', h[0])
                if q not in hob_pr:
                    pr = _finder_produkt(ad, q, b[3])
                    if pr:
                        hob_pr[q] = pr
    hob_daten = json.dumps(hob_pr, ensure_ascii=False, separators=(',', ':'))
    print(f'Geschenkefinder: {len(HOBBYS)} Hobbys, {len(hob_pr)} Hobby-Suchen mit Produktbild/Preis')
    daten = json.dumps(roh, ensure_ascii=False, separators=(',', ':'))
    ordner = OUT / FINDER_TEST_PFAD.strip('/')
    ordner.mkdir(parents=True, exist_ok=True)
    (ordner / 'ideen.json').write_text(daten, encoding='utf-8')
    (ordner / 'hobby-produkte.json').write_text(hob_daten, encoding='utf-8')
    n_ideen = len(json.loads(daten))
    cfg = {
        'src': FINDER_TEST_PFAD + 'ideen.json?v=' + hashlib.md5(daten.encode('utf-8')).hexdigest()[:8],
        'hobbys': HOBBYS, 'bausteine': BAUSTEINE,
        'hobbySrc': FINDER_TEST_PFAD + 'hobby-produkte.json?v=' + hashlib.md5(hob_daten.encode('utf-8')).hexdigest()[:8],
        'tag': FINDER_TAG or AMAZON_TAG, 'stufen': STUFEN, 'spannen': SPANNEN, 'hart': ANL_HART,
        'anlaesse': ANLAESSE, 'mag': FINDER_MAG, 'magSatz': FINDER_MAG_SATZ, 'arten': FINDER_ARTEN,
        'personen': FINDER_PERSONEN,
        'onni': _onni_finder(),
        'media': {k: {'bild': FINDER_MEDIEN + b, 'video': (FINDER_MEDIEN + v) if v else '', 'loop': loop, 'ph': ph, 'name': name}
                  for k, (b, v, loop, ph, name) in FINDER_MEDIA.items()},
        'tiktok': 'https://www.tiktok.com/@wichtellos',
        'stand': stand_iso, 'standText': stand_text,
    }
    cfg_json = json.dumps(cfg, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    goenn = ''.join(f'<li><a href="{esc(u)}?tag={FINDER_TAG or AMAZON_TAG}" rel="sponsored nofollow noopener" target="_blank"><span>{e}</span>'
                    f'<b>{esc(t)}</b><small>{esc(d)}</small></a></li>' for e, t, d, u in GOENN)
    faq = '\n'.join(f'<details class="of-faq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in FINDER_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FINDER_FAQ]}
    body = f'''<article class="of-seite">
<h1>Onnis Geschenkefinder</h1>
<p class="lead">Drei kurze Fragen, dann packt Onni passende Geschenke aus.</p>
<div id="of" class="of" data-finder>
<script type="application/json">{cfg_json}</script>
<div class="of-onni" id="of-onni">
  <button type="button" class="of-onni-figur" id="of-figur" aria-label="Onni antippen"></button>
  <p class="of-blase" id="of-blase" aria-live="polite">Hallo, ich bin Onni! Für wen suchst du?</p>
</div>
<div class="of-tabs" role="tablist" aria-label="Suchart wählen">
  <button type="button" role="tab" data-modus="schritt" aria-selected="true">🧭 Mit Onni</button>
  <button type="button" role="tab" data-modus="direkt" aria-selected="false">🔎 Stichwort</button>
</div>
<div class="of-kopf">
  <div class="of-fortschritt" id="of-fortschritt" aria-hidden="true"><i></i><i></i><i></i></div>
  <button type="button" class="of-sack-knopf" id="of-sack-knopf" aria-label="Onnis Geschenkesack öffnen">🎒 Sack <b id="of-sack-zahl">0</b></button>
</div>
<section id="of-frage" class="of-frage"><p class="of-laden">Onni sortiert seine Ideen …</p></section>
<section id="of-auspacken" class="of-auspacken" hidden></section>
<section id="of-ergebnis" class="of-ergebnis" hidden></section>
<section id="of-sack" class="of-sack" hidden></section>
<noscript><p>Der Geschenkefinder braucht JavaScript. Alternativ: <a href="/geschenke-generator/">Geschenke-Generator</a>.</p></noscript>
</div>
<section class="of-goenn" aria-labelledby="of-goenn-h">
  <h2 id="of-goenn-h">☕ Und du? Gönn dir selbst was</h2>
  <p>Nach dem Geschenke-Suchen hast du dir eine Pause verdient. Diese Angebote kannst du selbst kostenlos testen:</p>
  <ul class="of-goenn-liste">{goenn}</ul>
  <p class="of-werbung">Anzeige · Affiliate-Links. Es gelten die Bedingungen von Amazon.</p>
</section>
<h2>So funktioniert Onnis Geschenkefinder</h2>
<p>Onni kennt {n_ideen // 100 * 100:,} handverlesene Geschenkideen für alle Anlässe, von „bis 5 €“ bis „über 500 €“. Er zeigt dir nur Ideen, die zu deinen Antworten passen, und erklärt jede in einem Satz. Passt etwas nicht, sag es ihm: zu teuer, hat sie schon oder zu langweilig. Dann werden die nächsten Vorschläge besser.</p>
<h2>Häufige Fragen</h2>
{faq}
<p class="of-werbung">Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
</article>
<script src="/assets/onni-finder.js" defer></script>'''.replace('1,600', '1.600')
    page(FINDER_TEST_PFAD, 'Geschenke-Generator: Onnis Geschenkefinder mit Bild & Preis', 'Geschenkideen für Oma, Papa, Kollegen & Co.: Für wen, welcher Anlass, welches Budget – Onni zeigt passende Ideen mit Bild und aktuellem Preis. Über 1.700 Ideen, kostenlos, ohne Anmeldung.',
         body, extra='<link rel="stylesheet" href="/assets/onni-finder.css">\n' + ld(faq_ld), crumb='Geschenke-Generator')


# /was-schenke-ich/ (Toni 28.12.: „was schenke ich wem zu welchem Anlass“, online nach „mach weiter“) – Ideen in berater-ideen.txt
BERATER_FAQ = [
    ('Was schenkt man, wenn jemand schon alles hat?', 'Etwas, das sich verbraucht oder Erinnerungen weckt: besonderer Honig, ein Buch zum Ausfüllen wie „Oma, erzähl mal“ oder gemeinsame Zeit. Das braucht keinen Platz im Schrank.'),
    ('Wie viel gibt man für ein Geschenk aus?', 'Eine feste Regel gibt es nicht. Für ein kleines Dankeschön reichen oft bis zu 10 Euro. Zum Geburtstag richtet es sich danach, wie nah ihr euch steht. Mehrere können auch zusammenlegen.'),
    ('Was ist ein schönes kleines Dankeschön?', 'Etwas zum Genießen, zum Beispiel Handcreme, Honig oder ein Tütchen Blumensamen. Eine Karte mit zwei eigenen Sätzen macht es persönlich.'),
    ('Kostet Onnis Geschenk-Berater etwas?', 'Nein. Er ist kostenlos und braucht keine Anmeldung. Kaufst du über einen Link bei Amazon, bekommen wir eine kleine Provision, für dich bleibt der Preis gleich.'),
]


def berater_page():
    import hashlib
    from datetime import datetime, timedelta, timezone
    import berater_ideen as bi
    path = '/was-schenke-ich/'
    ideen, stand, text, ad = bi.ideen(), '', '', None
    if AMAZON_DATEN.exists():
        d = json.loads(AMAZON_DATEN.read_text(encoding='utf-8'))
        zeit = datetime.fromisoformat(d['stand'])
        if datetime.now(timezone.utc) - zeit <= timedelta(hours=72):
            ad, stand, text = d, d['stand'], _berlin(zeit).strftime('%d.%m.%Y, %H:%M')
    n = 0
    for i in ideen:
        p = bi.produkt(ad, i) if ad else None
        if p:
            n += 1
            kurz = p['titel'][:70] + ('…' if len(p['titel']) > 70 else '')
            i['p'] = {'url': p['url'], 'img': p['img'], 'preis': p['preis'], 'titel': kurz}
    print(f'Geschenk-Berater: {len(ideen)} Ideen, {n} mit Produktbild')
    daten = json.dumps({'tag': AMAZON_TAG, 'wer': bi.WER, 'anl': bi.ANL, 'gueltig': bi.GUELTIG, 'budgets': bi.BUDGETS,
                        'stand': stand, 'text': text, 'ideen': ideen}, ensure_ascii=False, separators=(',', ':'))
    ordner = OUT / path.strip('/')
    ordner.mkdir(parents=True, exist_ok=True)
    (ordner / 'daten.json').write_text(daten, encoding='utf-8')
    ver = hashlib.md5(daten.encode('utf-8')).hexdigest()[:8]
    js_v, css_v = (hashlib.md5((SRC / 'assets' / f).read_bytes()).hexdigest()[:8] for f in ('berater.js', 'berater.css'))
    # feste Beispiele als Text (auch ohne JavaScript und für Suchmaschinen), je Anlass drei Ideen
    beispiele = [('oma', 'geb', 20, 'Geburtstagsgeschenk für Oma'), ('mama', 'mutt', 30, 'Geschenk zum Muttertag'),
                 ('papa', 'vat', 30, 'Geschenk zum Vatertag'), ('nach', 'danke', 10, 'Kleines Dankeschön für Nachbarn'),
                 ('frau', 'bess', 20, 'Gute Besserung für die Freundin'), ('k1', 'schule', 20, 'Geschenk zur Einschulung'),
                 ('kol', 'rente', 30, 'Geschenk zum Ruhestand für Kollegen'), ('k2', 'ost', 10, 'Kleines Ostergeschenk für Kinder')]
    bloecke = []
    for w, a, b, titel in beispiele:
        t = sorted((i for i in ideen if w in i['w'] and a in i['a'] and i['b'] <= b),
                   key=lambda i: (b - i['b']) + (len(i['a']) + len(i['w'])) * .8)[:3]
        li = ''.join(f'<li><b>{esc(i["n"])}:</b> {esc(i["t"])}</li>' for i in t)
        bloecke.append(f'<h3>{esc(titel)}, bis {b} €</h3>\n<ul>{li}</ul>\n<p><a class="more-link" href="#{w}-{a}-{b}">Alle passenden Ideen zeigen →</a></p>')
    faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in BERATER_FAQ)
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in BERATER_FAQ]}
    body = f"""<article>
<h1>Was schenke ich wem?</h1>
<p class="lead">Sag Onni, für wen es ist, was gefeiert wird und wie viel es kosten darf. Er hat {len(ideen)} Ideen für das ganze Jahr, vom kleinen Dankeschön bis zum runden Geburtstag.</p>
<div class="gb" data-berater="{path}daten.json?v={ver}">
<p id="gb-fehler" hidden>Onnis Ideen konnten nicht geladen werden. Bitte lade die Seite neu.</p>
<noscript><p>Der Berater braucht JavaScript. Ein paar Ideen stehen weiter unten.</p></noscript>
<section><h2>Für wen?</h2><div class="gb-wahl" id="gb-wer"></div></section>
<section id="gb-s2" hidden><h2 id="gb-h2" tabindex="-1">Welcher Anlass?</h2><div class="gb-wahl" id="gb-anl"></div></section>
<section id="gb-s3" hidden><h2 id="gb-h3" tabindex="-1">Wie viel darf es kosten?</h2><div class="gb-wahl" id="gb-bud"></div></section>
<section id="gb-s4" hidden><h2 id="gb-titel" tabindex="-1"></h2>
<p class="gb-werbung"><b>Werbung:</b> Die Knöpfe mit * führen zu Amazon. Kaufst du dort etwas, bekommen wir eine kleine Provision, für dich bleibt der Preis gleich. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p>
<div class="gb-liste" id="gb-liste"></div>
<button class="gb-mehr" id="gb-mehr" type="button">Zeig mir andere Ideen</button></section>
</div>

<h2>Beliebte Anlässe</h2>
{chr(10).join(bloecke)}

<h2>Noch nichts dabei?</h2>
<p>Im <a href="/geschenke-generator/">Geschenkefinder</a> kannst du auch nach Hobbys und Stichworten suchen. Mehr zum Stöbern: <a href="/geschenke-fuer-oma-und-opa/">für Oma und Opa</a>, <a href="/geschenke-fuer-frauen/">für Frauen</a>, <a href="/geschenke-fuer-maenner/">für Männer</a> und <a href="/geschenke-fuer-erzieherin/">für Erzieherinnen</a>.</p>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
</article>
<script src="/assets/berater.js?v={js_v}" defer></script>"""
    page(path, 'Was schenke ich wem? Geschenkideen nach Person und Anlass',
         f'Was schenke ich Oma, Papa, der Kollegin oder dem Patenkind? Person, Anlass und Budget antippen: {len(ideen)} Geschenkideen für das ganze Jahr, kostenlos.',
         body, crumb='Was schenke ich wem?', extra='<link rel="stylesheet" href="/assets/berater.css?v=' + css_v + '">\n' + ld(faq_ld))


# Geburtstags-Seiten (Toni 28.12., Texte in geburtstag_ideen.py). Live seit 28.12. (Toni „ok mach weiter“).
# Vorschau: GEBURTSTAG_VORSCHAU=1 python build.py _upload/vorschau
GEBURTSTAG_LIVE = True
GEBURTSTAG_AN = GEBURTSTAG_LIVE or os.environ.get('GEBURTSTAG_VORSCHAU') == '1'


def geburtstag_pages():
    from geburtstag_ideen import SEITEN
    for s in SEITEN:
        secs, jump, n = idea_sections(s['gruppen'], s['prefix'])
        faq = '\n'.join(f'<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>' for q, a in s['faq'])
        faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in s['faq']]}
        li = lambda l: '<ul>' + ''.join(f'<li><b>{esc(a)}</b> {esc(b)}</li>' for a, b in l) + '</ul>'
        andere = ' · '.join(f'<a href="{x["path"]}">{esc(x["kurz"])}</a>' for x in SEITEN if x is not s)
        body = f"""<article>
<h1>{esc(s['title'].format(n=n))}</h1>
{ai_photo(s['bild'], s['alt'])}
<p class="lead">{esc(s['lead'].format(n=n))}</p>
<p class="chips-line">Direkt zu: {jump} · <a href="#{s['prefix']}-geld">Geld verschenken</a> · <a href="#{s['prefix']}-selbst">Selbst gemacht</a> · <a href="#{s['prefix']}-karte">Sprüche</a></p>

{secs}

{DISC_SEARCH}

<div class="cta-box"><p>Noch unsicher? Onni sucht nach Person, Anlass und Budget.</p><a class="btn btn-primary" href="/was-schenke-ich/#{s['berater']}">Zum Geschenk-Berater</a></div>

<h2 id="{s['prefix']}-geld">Geld schön verschenken</h2>
{li(s['geld'])}
<h2 id="{s['prefix']}-selbst">Selbst gemacht</h2>
{li(s['selbst'])}
<h2 id="{s['prefix']}-karte">Sprüche für die Karte</h2>
<ul>{''.join(f'<li>{esc(x)}</li>' for x in s['sprueche'])}</ul>

<h2 id="fragen">Häufige Fragen</h2>
{faq}
<p>Mehr Ideen: {andere} · <a href="/was-schenke-ich/">Was schenke ich wem?</a></p>
</article>"""
        page(s['path'], s['title'].format(n=n), s['desc'].format(n=n), body, crumb=s['kurz'], extra=ld(faq_ld))


def main():
    # Nur den Inhalt löschen, nicht den Ordner selbst: Läuft ein Testserver in website/, ist der Ordner gesperrt –
    # rmtree brach dann mittendrin ab und ein halb leerer Stand wurde gepusht (03.11.)
    if OUT.exists():
        for p in OUT.iterdir():
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    (OUT / 'assets').mkdir(parents=True)
    for f in ('style.css', 'finder.js', 'qrcode.js', 'gruss.js', 'wunsch.js', 'rubbel.js', 'generator.js', 'rubbellos.js',
              'onni-finder.css', 'onni-finder.js', 'berater.css', 'berater.js', 'paeckchen.css', 'paeckchen.js', 'besuch.css', 'besuch.js'):  # onni-finder.* = Testseite Geschenkefinder (10.12.)
        shutil.copy(SRC / 'assets' / f, OUT / 'assets' / f)
    (OUT / 'assets' / 'style.css').write_text(style_css(), encoding='utf-8')
    site_js = (SRC / 'assets' / 'site.js').read_text(encoding='utf-8')
    site_js = site_js.replace("const AMAZON_TAG = '';", f"const AMAZON_TAG = '{AMAZON_TAG}';")
    (OUT / 'assets' / 'site.js').write_text(site_js, encoding='utf-8')
    shutil.copytree(SRC / 'grafik', OUT / 'grafik')
    shutil.copytree(SRC / 'og', OUT / 'og')
    shutil.copytree(SRC / 'fotos', OUT / 'fotos')
    shutil.copytree(SRC / 'assets' / 'fonts', OUT / 'assets' / 'fonts')
    for f in ('favicon.svg', 'favicon.ico', 'favicon-48.png', 'favicon-96.png', 'icon-192.png', 'icon-512.png',
              'wichtel.svg', 'og-image.png', 'apple-touch-icon.png'):
        if (SRC / f).exists():
            shutil.copy(SRC / f, OUT / f)
    tool_page()
    for b in GIFT_BUDGETS:
        gift_page(b)
    buchstaben_page()
    weiterleitung('/geschenkfinder/', '/geschenke-generator/')  # alter Wichtel-Finder (10.12.)
    kids_page()
    diy_page()
    dice_page()
    scrap_page()
    office_page()
    whatsapp_page()
    school_page()
    party_page()
    vergleich_page()
    poems_page()
    gruss_page()
    wunsch_page()
    # generator_page()  # 10.12.: ersetzt durch Onnis Geschenkefinder (finder_neu_page)
    rubbellos_page()
    history_page()
    wissen_pages()
    door_page()
    onni_kalender_page()
    ausmal_page()
    ausmalbuch_page()
    zubehoer_page()
    selberbau_page()
    plaetzchen_page()
    decken_page()
    tassen_page()
    advent_page()
    themen_pages()
    lustig_page()
    lastminute_page()
    kollegen_page()
    omaopa_page()
    teens_page()
    spiele_page()
    erzieher_page()
    julklapp_page()
    abschied_page()
    links_page()
    paeckchen_page()
    alle_seiten_page()
    favoriten_page()
    invite_page()
    share_page()
    onni_geschenk_page()
    onni_verschenken_page()
    finder_neu_page()  # Onnis Geschenkefinder, live seit 10.12.
    berater_page()
    if GEBURTSTAG_AN:
        geburtstag_pages()
    weiterleitung('/finder-vorschau-q7m/', '/geschenke-generator/')
    legal_pages()
    extras()
    amazon_karten()
    print('Fertig:', sorted(str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file()))
    # Schutz: Dateien, die Git ignoriert, gehen nie live (02.11.: Sticker-ZIP fehlte wegen *.zip in .gitignore)
    import subprocess
    files = [p.as_posix() for p in OUT.rglob('*') if p.is_file()]
    # -z + Bytes: unter Windows würde text=True die Zeilenenden zu \r\n machen und nichts mehr passen
    ign = subprocess.run(['git', 'check-ignore', '-z', '--stdin'], input='\0'.join(files).encode(),
                         capture_output=True).stdout.decode().split('\0')
    ign = [f for f in ign if f]
    if ign:
        print('\n!!! ACHTUNG: Diese Dateien ignoriert Git – sie gehen NICHT live (.gitignore anpassen):')
        for f in ign:
            print('   ', f)


if __name__ == '__main__':
    main()
