#!/usr/bin/env python3
"""Generator stron głównych Gabi Knits w siedmiu językach.

Teksty są w `teksty.py` (słownik T), układ w funkcji page(), wygląd w assets/site.css.
Zrzuty aplikacji: assets/shots/<język>/*.png; brakujące zastępuje szkic z assets/shots/_szkic/.
Uruchomienie: `python3 generuj.py` nadpisuje index.html (angielski, w korzeniu) i pl/, cs/, de/, nb/, da/, sv/index.html.
Polityka prywatności (privacy/, xx/privacy/) i regulamin (terms/, xx/terms/) są pisane ręcznie -
generator podmienia w nich tylko przełącznik języków i odnośniki hreflang.
Na końcu zapisuje sitemap.xml (wszystkie strony bez „noindex”) i robots.txt - dla Google Search Console.
"""
import hashlib
import re
import struct
import sys
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True          # bez __pycache__ w repozytorium strony
from teksty import T                    # teksty strony w siedmiu językach

ROOT = Path(__file__).parent
# Czeski od 2026-10-25, zaraz po polskim.
LANGS = ["en", "pl", "cs", "de", "nb", "da", "sv"]
NAMES = {"en": "EN", "pl": "PL", "cs": "CS", "de": "DE", "nb": "NO", "da": "DA", "sv": "SV"}
COMPANY = "ŁUKASZ DOMAŃSKI IT ONE STUDIO"
EMAIL = "contact@gabiknits.app"
FACEBOOK = "https://www.facebook.com/gabiknits"  # strona aplikacji na Facebooku (założona 2026-11-05; link w stopce od 2026-11-06)
INSTAGRAM = "https://www.instagram.com/gabiknits.app/"  # profil @gabiknits.app (założony 2026-11-16; link w stopce od 2026-11-30)

# Cennik ukryty do startu w sklepie (decyzja 2026-10-08: strategia cenowa nie wychodzi przed premierą).
# Teksty sekcji zostają w słowniku T; True przywraca sekcję „Cena” i odnośnik w nagłówku.
# Od 2026-11-13 (aplikacja w Google Play) cennik widoczny.
SHOW_PRICE = True

# Aplikacja w sklepie (decyzja 2026-10-09). Przed startem: „Wkrótce w Google Play” na górze i blok
# kontaktu na dole. Po starcie (True): na górze i na dole przycisk do sklepu, a blok na dole zachęca
# do pobrania. UWAGA: wtedy Google wymaga oficjalnej odznaki „Get it on Google Play” (wytyczne marki)
# zamiast naszej - podmienić play_badge() na oficjalny plik odznaki w każdym języku.
# Od 2026-11-13 aplikacja jest w Google Play: oficjalne odznaki z play.google.com/intl/en_us/badges
# (assets/badges/google-play-<język>.png, przycięte do ramki odznaki) - store_badge().
LAUNCHED = True
# Wersja arkusza w adresie (2026-11-13): przeglądarka trzymała stary site.css (max-age 600) przy nowym HTML-u
# i odznaki się rozjechały - po każdej zmianie arkusza adres się zmienia.
CSS_VER = hashlib.md5((Path(__file__).parent / "assets" / "site.css").read_bytes()).hexdigest()[:8]
PLAY_URL = "https://play.google.com/store/apps/details?id=app.gabiknits"

# Skąd przyszła instalacja (2026-10-27): parametr referrer z UTM - Play Console pokazuje go w raportach
# pozyskiwania (źródło i kampania), na stronie bez skryptów i ciasteczek. Kampania = wersja językowa
# strony, żeby było widać, który język przyprowadza instalacje. Wartość referrer musi być zakodowana (%3D, %26).
def play_url(lang):
    return f"{PLAY_URL}&referrer=utm_source%3Dgabiknits.app%26utm_medium%3Dwebsite%26utm_campaign%3D{lang}"

# Podpis przycisku menu na wąskim ekranie (jedyny tekst spoza T - jedno słowo na język).
MENU = {"en": "Menu", "pl": "Menu", "cs": "Menu", "de": "Menü", "nb": "Meny", "da": "Menu", "sv": "Meny"}

# Flagi do wyboru języka - rysowane w SVG w treści strony (bez zewnętrznych plików).
# Angielski: flaga Wielkiej Brytanii. Identyfikator przycięcia zależy od miejsca użycia
# (przełącznik stoi na stronie kilka razy, a id w dokumencie musi być jedyny).
FLAGS = {
    "en": '<svg viewBox="0 0 60 30"><clipPath id="uk{k}"><path d="M0 0v30h60V0z"/></clipPath><g clip-path="url(#uk{k})">'
          '<path d="M0 0v30h60V0z" fill="#012169"/><path d="M0 0l60 30m0-30L0 30" stroke="#fff" stroke-width="6"/>'
          '<path d="M0 0l60 30m0-30L0 30" stroke="#C8102E" stroke-width="2.4"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/>'
          '<path d="M30 0v30M0 15h60" stroke="#C8102E" stroke-width="6"/></g></svg>',
    "pl": '<svg viewBox="0 0 16 10"><path d="M0 0h16v5H0z" fill="#fff"/><path d="M0 5h16v5H0z" fill="#DC143C"/></svg>',
    # Czechy: biały pas u góry, czerwony u dołu, niebieski trójkąt od drzewca do środka.
    "cs": '<svg viewBox="0 0 6 4"><path d="M0 0h6v2H0z" fill="#fff"/><path d="M0 2h6v2H0z" fill="#D7141A"/><path d="M0 0l3 2-3 2z" fill="#11457E"/></svg>',
    "de": '<svg viewBox="0 0 5 3"><path d="M0 0h5v1H0z" fill="#000"/><path d="M0 1h5v1H0z" fill="#DD0000"/><path d="M0 2h5v1H0z" fill="#FFCE00"/></svg>',
    "nb": '<svg viewBox="0 0 22 16"><path d="M0 0h22v16H0z" fill="#BA0C2F"/><path d="M6 0h4v16H6zM0 6h22v4H0z" fill="#fff"/>'
          '<path d="M7 0h2v16H7zM0 7h22v2H0z" fill="#00205B"/></svg>',
    "da": '<svg viewBox="0 0 37 28"><path d="M0 0h37v28H0z" fill="#C8102E"/><path d="M12 0h4v28h-4zM0 12h37v4H0z" fill="#fff"/></svg>',
    "sv": '<svg viewBox="0 0 16 10"><path d="M0 0h16v10H0z" fill="#006AA7"/><path d="M5 0h2v10H5zM0 4h16v2H0z" fill="#FECC00"/></svg>',
}


def lang_nav(lang, href, label="Language", key=""):
    """Przełącznik języków z flagami; [href] - adres strony w danym języku względem bieżącej."""
    items = []
    for l in LANGS:
        flag = FLAGS[l].replace("{k}", key)
        inner = f'<span class="flag" aria-hidden="true">{flag}</span><span>{NAMES[l]}</span>'
        if l == lang:
            items.append(f'<span class="cur" lang="{l}" aria-current="page">{inner}</span>')
        else:
            items.append(f'<a href="{href(l)}" hreflang="{l}" lang="{l}">{inner}</a>')
    return f'<nav class="lang" aria-label="{label}">' + "".join(items) + "</nav>"


# Ikony - rysowane ręcznie na siatce 24×24, kreska 1,75 px, zaokrąglone końce (styl jak w aplikacji:
# hierarchię niesie kreska, nie kolor). Kolor bierze z currentColor.
ICONS = {
    "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2.2"/><path d="M3.8 7.2l8.2 6 8.2-6"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2.2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5M12 14.5v2"/>',
    # filary: znajduje schemat / rząd zawsze na widoku / na każdym ekranie (do 2026-10-24 „stworzona dla e-inku”)
    "find": '<path d="M3.5 3.5h9v9h-9zM3.5 8h9M8 3.5v9"/><circle cx="16" cy="16" r="3.8"/><path d="M18.8 18.8l2.2 2.2"/>',
    "row": '<rect x="3.5" y="4" width="17" height="16" rx="2"/><path d="M3.5 9.5h17M3.5 14.5h17"/>'
           '<path d="M2 9.5h20v5H2z" fill="currentColor" fill-opacity=".2" stroke-width="2"/>',
    "tablet": '<rect x="5" y="2.5" width="14" height="19" rx="2.2"/><path d="M5 17h14M10.5 19.3h3"/>',
    "bookmark": '<path d="M7.2 3.5h9.6c.7 0 1.2.5 1.2 1.2V20.5l-6-4-6 4V4.7c0-.7.5-1.2 1.2-1.2z"/><path d="M9.5 8.5h5"/>',
    # e-ink: gruba ramka zamiast koloru / bez animacji / duże przyciski i numery / sprawdzona na BOOX
    "frame": '<path d="M4 4.5h16M4 19.5h16"/><rect x="2.5" y="9" width="19" height="6" rx="1" stroke-width="2.75"/>',
    "still": '<circle cx="12" cy="12" r="8.5"/><path d="M10 9v6M14 9v6"/>',
    "tabletcheck": '<rect x="5" y="2.5" width="14" height="19" rx="2.2"/><path d="M5 17h14M9.2 10.2l2 2 3.8-3.8"/>',
    "buttons": '<rect x="3" y="13" width="7.5" height="7" rx="2"/><rect x="13.5" y="13" width="7.5" height="7" rx="2"/>'
               '<path d="M8 16.5H5.5M7 15l-1.5 1.5L7 18M16 16.5h2.5M17 15l1.5 1.5L17 18M12 3.5v6M9.5 7l2.5 2.5L14.5 7"/>',
    # funkcje (kolejność jak feats w T)
    "sequence": '<rect x="2.5" y="8.5" width="6" height="7" rx="1.5"/><rect x="15.5" y="8.5" width="6" height="7" rx="1.5"/>'
                '<path d="M9.5 12h5M12.6 10l2 2-2 2"/>',
    "cat": '<path d="M5 10.5V4.5l4 3.2h6l4-3.2v6a7 7 0 0 1-14 0z"/><path d="M9.5 12.2v.6M14.5 12.2v.6M10.8 15.3l1.2.8 1.2-.8"/>',
    "layers": '<path d="M12 3.5l8.5 4.5-8.5 4.5L3.5 8z"/><path d="M3.5 12l8.5 4.5 8.5-4.5M3.5 16l8.5 4.5 8.5-4.5"/>',
    "key": '<rect x="3.5" y="4.5" width="4" height="4" rx=".8"/><rect x="3.5" y="10" width="4" height="4" rx=".8"/>'
           '<rect x="3.5" y="15.5" width="4" height="4" rx=".8"/><path d="M10.5 6.5h10M10.5 12h8M10.5 17.5h9"/>',
    "follow": '<path d="M3 12h18M12 2.8v5M9.6 5.2L12 2.8l2.4 2.4M12 21.2v-5M9.6 18.8l2.4 2.4 2.4-2.4"/>',
    # rysowanie po wzorze (2026-11-05): skośne pióro i kreska, którą narysowało
    "pen": '<path d="M14.8 4.6l4.6 4.6L9.2 19.4l-5.4.8.8-5.4z"/><path d="M12.8 6.6l4.6 4.6"/><path d="M13.5 20.2h7"/>',
    "clock": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4.2l2.8 1.8M9.5 2.8h5"/>',
    # filiżanka z parą - „Postaw kawę” (pas pod kontaktem i stopka)
    "coffee": '<path d="M4 9.5h12v4.5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M16 11h1.5a2.5 2.5 0 0 1 0 5H16M8 3.5c-.7.9-.7 1.9 0 2.8M12 3.5c-.7.9-.7 1.9 0 2.8"/>',
    # liczniki (2026-10-29): kreski piątkami / łapa / cykl / chowany widżet
    "tally": '<path d="M5.5 5v14M9.5 5v14M13.5 5v14M17.5 5v14M3 16.5L20 7.5"/>',
    "paw": '<ellipse cx="6" cy="10" rx="2" ry="2.6"/><ellipse cx="10" cy="6.2" rx="2" ry="2.6"/><ellipse cx="14.6" cy="6.6" rx="2" ry="2.6"/>'
           '<ellipse cx="18.4" cy="10.6" rx="1.9" ry="2.4"/><path d="M7.5 17c0-3 2-5.2 4.6-5.2s4.6 2.2 4.6 5.2c0 2.2-2 2.9-3.2 3.5-.9.5-2 .5-2.9 0-1.2-.6-3.1-1.3-3.1-3.5z"/>',
    "cycle": '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M19.8 3.5v4h-4"/><path d="M9 12h6M12 9v6"/>',
    "widget": '<rect x="3.5" y="4" width="17" height="16" rx="2.5"/><path d="M3.5 9h17M15 6.5l1.5 1 1.5-1"/><path d="M7 13h6M7 16.5h4"/>',
    # pasek rządka (2026-12-02): kropla koloru / gotowe zestawy / lupa / projekt z własnym paskiem
    "drop": '<path d="M12 3.5c3.4 4 5.6 7 5.6 10a5.6 5.6 0 0 1-11.2 0c0-3 2.2-6 5.6-10z"/><path d="M9.2 14a2.9 2.9 0 0 0 2.8 2.8"/>',
    "presets": '<rect x="3" y="4.5" width="8" height="5.5" rx="1.6"/><rect x="13" y="4.5" width="8" height="5.5" rx="1.6" stroke-width="2.6"/>'
               '<rect x="3" y="14" width="8" height="5.5" rx="1.6"/><rect x="13" y="14" width="8" height="5.5" rx="1.6"/>',
    "lens": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.3 15.3L20.5 20.5M7.3 10.5h6.4"/>',
    "folder": '<path d="M3.5 6.6c0-.8.7-1.5 1.5-1.5h4.2l2 2.2H19c.8 0 1.5.7 1.5 1.5v9.1c0 .8-.7 1.5-1.5 1.5H5c-.8 0-1.5-.7-1.5-1.5z"/>'
              '<rect x="7" y="11.6" width="10" height="3.4" rx=".8"/>',
    "chev": '<path d="M7 10l5 5 5-5"/>',
    # stopka (2026-12-02): Facebook i Instagram ikonami zamiast nazw - kreską jak reszta ikon strony
    "facebook": '<rect x="3.5" y="3.5" width="17" height="17" rx="4.5"/><path d="M15.2 7.6h-1.6c-1.3 0-2.1.8-2.1 2.2v10.7M9.4 12.6h5.3"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="3.9"/><circle cx="16.9" cy="7.1" r=".9" fill="currentColor" stroke="none"/>',
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.5 3.5 5.3 3.5 8.5s-1.1 6-3.5 8.5c-2.4-2.5-3.5-5.3-3.5-8.5s1.1-6 3.5-8.5z"/>',
}
# Od 2026-10-29 cztery filary - liczniki na trzecim miejscu (prośba użytkownika: jedna z głównych funkcji).
PILLAR_ICONS = ["find", "row", "tally", "tablet"]
# Punkty karty Liczniki w „Co potrafi” (od 2026-12-02, wcześniej osobna sekcja), w kolejności ctr_points z T.
CTR_ICONS = ["paw", "tally", "cycle", "widget"]
# Nowość 1.72 - pasek rządka, w kolejności rb_points z T: kolor, obramowanie i zestawy, powiększenie, projekt.
RB_ICONS = ["drop", "presets", "lens", "folder"]
EINK_ICONS = ["frame", "still", "buttons", "tabletcheck"]
# Funkcje: jedna ikona na kartę, w kolejności feats z T (sekwencja, legenda, kilka schematów, rząd na środku,
# licznik czasu, prowadzony pierwszy projekt z kotem Gabi, postęp zapisuje się sam, języki).
# Zmiana kolejności tekstów → tu też.
FEAT_ICONS = ["pen", "key", "layers", "follow", "clock", "cat", "bookmark", "globe"]  # od 2026-11-05 rysowanie zamiast sekwencji (ta jest w „Zrobiona przy drutach”)
# „Czym się różni” (2026-11-05), w kolejności diffs z T: jedno dotknięcie, e-ink, sekwencja, rządek na środku.
# Sekcja tylko w językach z kluczem "diffs".
DIFF_ICONS = ["find", "frame", "sequence", "follow"]


def icon(name, cls="ico"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def play_badge(text, cls="", href=None):
    """Odznaka „Wkrótce w Google Play” w stylu odznaki sklepu - własny znak (zaokrąglony trójkąt
    w kolorach marki), nie oficjalny znak Google Play. Część przed „Google Play” idzie małym pismem."""
    pre, sep, _ = text.partition("Google Play")
    words = (f'<span class="small">{escape(pre.strip())}</span><span class="big">Google Play</span>'
             if sep else f'<span class="big">{escape(text)}</span>')
    mark = ('<svg class="mark" viewBox="0 0 32 32" aria-hidden="true">'
            '<path d="M9 5.6c0-1.6 1.7-2.5 3-1.7l15.2 10.4c1.2.8 1.2 2.6 0 3.4L12 28.1c-1.3.9-3-.1-3-1.7z" fill="#E9846A"/>'
            '<path d="M13.2 12.5l3.6 3.5-3.6 3.5M17.6 12.5l3.6 3.5-3.6 3.5" fill="none" stroke="#FBF7F2" stroke-width="1.75" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>')
    c = f"store {cls}".strip()
    if href:
        return f'<a class="{c} link" href="{href}" aria-label="{escape(text)}">{mark}<span class="words">{words}</span></a>'
    return f'<div class="{c}" role="img" aria-label="{escape(text)}">{mark}<span class="words">{words}</span></div>'


def store_badge(lang, text, cls=""):
    """Oficjalna odznaka Google Play w danym języku (2026-11-13) - plik bez zmian poza przycięciem
    przezroczystych marginesów (angielska miała je szersze niż reszta). Wytyczne marki Google: odznaki
    nie przerysowujemy ani nie przebarwiamy, prowadzi wprost do karty w sklepie. Tekst - etykieta dla
    czytników ekranu (sam obrazek ma napis w języku strony)."""
    up = "" if lang == "en" else "../"
    path = f"assets/badges/google-play-{lang}.png"
    w, h = shot_size(path, None)
    ver = hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]
    c = f"play-badge {cls}".strip()
    return (f'<a class="{c}" href="{play_url(lang)}">'
            f'<img src="{up}{path}?v={ver}" width="{w}" height="{h}" alt="{escape(text)}"></a>')


def ios_soon(lang, t, cls=""):
    """Oficjalna odznaka „Pobierz z App Store” w języku strony (tools.applemediaservices.com, plik bez zmian),
    wyszarzona, bez linku, nad nią „Niedługo w” (prośba użytkownika 2026-11-13; najpierw był własny znak
    z przerywaną ramką - użytkownik chciał prawdziwą odznakę). Uwaga: wytyczne Apple przewidują odznakę
    dla aplikacji dostępnej w App Store i bez zmian koloru - świadoma decyzja użytkownika. Po wejściu do
    App Store: zdjąć wyszarzenie i napis, dodać link z UTM."""
    up = "" if lang == "en" else "../"
    path = f"assets/badges/app-store-{lang}.svg"
    svg = (ROOT / path).read_text(encoding="utf-8")
    w, h = (float(x) for x in re.search(r'<svg[^>]*\swidth="([\d.]+)"\s+height="([\d.]+)"', svg).groups())
    ver = hashlib.md5(svg.encode()).hexdigest()[:8]
    c = f"ios-soon {cls}".strip()
    return (f'<span class="{c}" role="img" aria-label="{escape(t["ios_soon"])}">'
            f'<span class="label" aria-hidden="true">{escape(t["ios_soon_label"])}</span>'
            f'<img src="{up}{path}?v={ver}" width="{round(w * 3)}" height="{round(h * 3)}" alt=""></span>')


def store_badges(lang, t, cls=""):
    """Wiersz odznak: Google Play (link) + „Niedługo w App Store” (bez linku)."""
    return f'<div class="badges">{store_badge(lang, t["get_badge"], cls)}{ios_soon(lang, t, cls)}</div>'


# --- Zrzuty: prawdziwe PNG z assets/shots/<lang>/, a do czasu ich powstania szkice SVG z _szkic/
SKETCH = {"eink": (900, 1200), "phone": (540, 1170), "tablet": (1280, 800), "counters": (540, 1170), "counters-zoom": (760, 716),
          "rowbar": (640, 1266), "rowbar-zoom": (760, 904),
          "step1": (540, 1170), "step2": (540, 1170), "step3": (540, 1170), "menu": (540, 1170)}


# Zrzuty w języku strony tylko po polsku i angielsku (2026-11-29, decyzja: „zrzuty tylko w języku polskim i angielski jako
# fallback do pozostałych języków”) - czeska, niemiecka, norweska, duńska i szwedzka strona pokazują angielskie.
SHOT_LANGS = ("pl", "en")


def shot(lang, name):
    """Ścieżka zrzutu względem korzenia strony: PNG po polsku albo po angielsku (pozostałe języki), inaczej szkic."""
    png = f"assets/shots/{lang if lang in SHOT_LANGS else 'en'}/{name}.png"
    return png if (ROOT / png).exists() else f"assets/shots/_szkic/{name}.svg"


def shot_size(path, name):
    """Szerokość i wysokość do atrybutów <img> (proporcje rezerwują miejsce przed wczytaniem)."""
    if path.endswith(".png"):
        with open(ROOT / path, "rb") as f:
            head = f.read(24)
        return struct.unpack(">II", head[16:24])
    return SKETCH[name]


def img(t, lang, up, name, lazy=True):
    path = shot(lang, name)
    w, h = shot_size(path, name)
    extra = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    # Znacznik wersji z zawartości pliku (2026-10-29): nowy zrzut pod tą samą nazwą przeglądarka pobiera od razu,
    # zamiast pokazywać stary z pamięci podręcznej.
    ver = hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]
    return f'<img src="{up}{path}?v={ver}" width="{w}" height="{h}" alt="{escape(t["alt"][name])}"{extra}>'


def text(s):
    """Tekst do treści strony: escape + „e-ink” w jednym kawałku (bez łamania na „E-” / „Ink”
    w nagłówkach; dotyczy też odmian: e-inku, E-Ink-Tablets)."""
    return re.sub(r"(?i)\be-ink[\w-]*", lambda m: f'<span class="nw">{m.group(0)}</span>', escape(s))


def device(kind, inner):
    """Ramka urządzenia z CSS: e-ink (grafit, szerszy dolny margines jak BOOX), telefon, tablet."""
    return f'<div class="device {kind}"><div class="screen">{inner}</div></div>'


def home(lang):
    return "" if lang == "en" else f"{lang}/"


def page(lang):
    t = T[lang]
    up = "" if lang == "en" else "../"          # do korzenia strony
    e = text                                    # tekst w treści; w atrybutach samo escape()
    alts = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="https://gabiknits.app/{home(l)}">' for l in LANGS
    ) + '\n<link rel="alternate" hreflang="x-default" href="https://gabiknits.app/">'
    href = lambda l: f"{up}{home(l)}"
    # Kolejność w menu jak sekcje na stronie: od 2026-10-24 e-ink po funkcjach (wcześniej pierwszy) -
    # stronę otwierają telefon i tablet, e-ink to atut dla tych, którzy go mają.
    # Liczniki (2026-10-29) zaraz po „Jak to działa” - jedna z głównych funkcji; od 2026-12-02 w tym miejscu
    # nowość (pasek rządka), a liczniki są rozwijaną kartą w „Co potrafi”.
    ids = ["how", "rowbar", "features", "eink", "faq", "contact"]
    nav = list(t["nav"])
    labels = nav[1:2] + [t["rb_nav"]] + nav[2:3] + nav[0:1] + nav[3:]
    if SHOW_PRICE:
        ids.insert(3, "price")
        labels.insert(3, t["price_title"])
    links = "".join(f'<a href="#{i}">{e(n)}</a>' for i, n in zip(ids, labels))
    privacy = f'{up}{home(lang)}privacy/'
    terms = f'{up}{home(lang)}terms/'
    # „Postaw kawę” (2026-10-22): mały odnośnik tylko w stopce strony głównej, w językach, które mają
    # klucz "tip" i stronę xx/tip/. Nigdy w polityce prywatności ani regulaminie - te strony otwiera
    # aplikacja, a Google Play zdejmuje aplikacje prowadzące do płatności poza sklepem (AnkiDroid 2026).
    # Po uwadze użytkownika (sam odnośnik w stopce był niewidoczny): także pas z filiżanką pod blokiem
    # kontaktu, na samym końcu strony - z dala od góry strony i od pobierania aplikacji.
    tip_url = f"{up}{home(lang)}tip/"
    tip = (f' · <a class="foot-tip" href="{tip_url}">{icon("coffee")}<span>{e(t["tip"])}</span></a>'
           if "tip" in t else "")
    tipband = (f'<section class="sec tipband"><div class="wrap"><div class="tip-card">'
               f'<span class="badge-ico">{icon("coffee")}</span>'
               f'<div class="tip-text"><h2>{e(t["tip_title"])}</h2><p>{e(t["tip_text"])}</p></div>'
               f'<a class="tip-go" href="{tip_url}">{icon("coffee")}<span>{e(t["tip"])}</span></a>'
               f'</div></div></section>\n' if "tip" in t else "")

    trust = "".join(f"<li>{icon('check')}<span>{e(x)}</span></li>" for x in t["hero_trust"])
    pillars = "".join(
        f'<div class="pillar"><span class="badge-ico">{icon(PILLAR_ICONS[k])}</span>'
        f"<div><h3>{e(a)}</h3><p>{e(b)}</p></div></div>"
        for k, (a, b) in enumerate(t["pillars"])
    )
    epoints = "".join(
        f'<li><span class="sq">{icon(EINK_ICONS[k])}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>'
        for k, (a, b) in enumerate(t["eink_points"])
    )
    steps = "".join(
        f'<li class="step"><div class="tile">{device("phone", img(t, lang, up, f"step{k}"))}</div>'
        f'<div class="step-text"><span class="n" aria-hidden="true">{k}</span><h3>{e(a)}</h3><p>{e(b)}</p></div></li>'
        for k, (a, b) in enumerate(t["steps"], 1)
    )
    cpoints = "".join(
        f'<li><span class="badge-ico">{icon(CTR_ICONS[k])}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>'
        for k, (a, b) in enumerate(t["ctr_points"])
    )
    rpoints = "".join(
        f'<li><span class="badge-ico">{icon(RB_ICONS[k])}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>'
        for k, (a, b) in enumerate(t["rb_points"])
    )
    feats = "".join(
        f'<li class="card"><span class="badge-ico">{icon(FEAT_ICONS[k])}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>'
        for k, (a, b) in enumerate(t["feats"])
    )
    # Liczniki jako pierwsza, szeroka karta „Co potrafi” (2026-12-02, prośba: „Liczniki dać więcej i wtedy rozsunie
    # się ta sekcja z opisem Liczników”): bez skryptów - <details>; „Więcej” rozsuwa kartę w dół i pokazuje dawną
    # sekcję Liczniki (tytuł, wstęp, punkty, telefon z powiększonym widżetem). id="counters" dla starych odnośników.
    ca, cb = t["ctr_card"]
    ctr_card = (
        f'<li class="card wide more" id="counters"><details>'
        f'<summary><span class="badge-ico">{icon("tally")}</span>'
        f'<span class="more-head"><h3>{e(ca)}</h3><p>{e(cb)}</p></span>'
        f'<span class="more-btn"><span class="o">{e(t["more"])}</span><span class="c">{e(t["less"])}</span>{icon("chev")}</span></summary>'
        f'<div class="more-body">'
        f'<header class="more-intro"><h3>{e(t["ctr_title"])}</h3><p>{e(t["ctr_lead"])}</p></header>'
        f'<div class="ctr-body">'
        f'<div class="ctr-stage">{device("phone", img(t, lang, up, "counters"))}'
        f'<figure class="ctr-zoom">{img(t, lang, up, "counters-zoom")}<figcaption>{e(t["ctr_zoomcap"])}</figcaption></figure></div>'
        f'<ul class="cpoints">{cpoints}</ul>'
        f'</div></div></details></li>'
    )
    # Sekcja „Czym się różni” (2026-11-05) zaraz po filarach - wygląd kart z „Co potrafi” (klasa features:
    # tło i kreski). Języki bez kluczy diff_* jej nie mają (na razie tylko polski).
    diff = ""
    if "diffs" in t:
        dcards = "".join(
            f'<li class="card"><span class="badge-ico">{icon(DIFF_ICONS[k])}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>'
            for k, (a, b) in enumerate(t["diffs"])
        )
        diff = (f'<section id="diff" class="sec features diff"><div class="wrap">\n'
                f'  <header class="sec-head center"><h2>{e(t["diff_title"])}</h2><p class="lead">{e(t["diff_lead"])}</p></header>\n'
                f'  <ul class="cards">{dcards}</ul>\n'
                f'</div></section>\n\n')
    plans = ""
    for k, (name, price, per, trial) in enumerate(t["plans"]):
        # Wyróżniony plan roczny = przedostatni: przy trzech planach (z miesięcznym) drugi, przy dwóch
        # (rok i na zawsze - po polsku od 2026-11-05, bez miesięcznego od 2026-10-17) pierwszy.
        best = k == len(t["plans"]) - 2
        plans += (
            f'<div class="plan{" best" if best else ""}">'
            + (f'<span class="tag">{e(t["best"])}</span>' if best else "")
            + f'<h3 class="name">{e(name)}</h3><div class="price">{e(price)}</div>'
            + f'<div class="per">{e(per)}</div>'
            + f'<div class="trial">{icon("check")}<span>{t["trial_yes"] if trial else e(t["trial_no"])}</span></div></div>'
        )
    # Film z Gabi (Veo, 8 s) - zapętlony, bez dźwięku. Przy „ograniczaniu ruchu” w systemie zostaje
    # sam kadr (CSS ukrywa film). Bez skryptów, więc film wczytuje się razem ze stroną (2,4 MB).
    film = (f'<div class="cta-film">'
            f'<video class="motion" src="{up}assets/media/gabi.mp4" poster="{up}assets/media/gabi.jpg" '
            f'autoplay muted loop playsinline preload="auto" width="960" height="540" aria-hidden="true"></video>'
            f'<img class="still" src="{up}assets/media/gabi.jpg" width="960" height="540" alt="{escape(t["video_alt"])}" loading="lazy" decoding="async">'
            f'</div>')
    if LAUNCHED:
        side = (f'<h2>{e(t["get_title"])}</h2><p>{e(t["get_text"])}</p>'
                f'{store_badges(lang, t, "on-dark")}'
                f'<p class="cta-small">{e(t["get_contact"])} <a class="mail-link" href="mailto:{EMAIL}">{EMAIL}</a></p>')
    else:
        side = (f'<h2>{e(t["cta_title"])}</h2><p>{e(t["cta_text"])}</p>'
                f'<a class="mail" href="mailto:{EMAIL}">{icon("mail")}<span>{EMAIL}</span></a>')
    cta = (f'<section id="contact" class="sec cta"><div class="wrap"><div class="cta-card">'
           f'{film}<div class="cta-main">{side}</div></div></div></section>')
    price = (
        f"""<section id="price" class="sec pricing"><div class="wrap">
  <header class="sec-head center"><h2>{e(t["price_title"])}</h2></header>
  <div class="plans{" two" if len(t["plans"]) == 2 else ""}">{plans}</div>
  <p class="note">{e(t["price_note"])}</p>
</div></section>

"""
        if SHOW_PRICE else ""
    )
    ppoints = "".join(f"<li>{icon('check')}<span>{e(p)}</span></li>" for p in t["priv_points"])
    faq = "".join(
        f'<details><summary><span>{e(q)}</span><i aria-hidden="true"></i></summary><p>{e(a)}</p></details>'
        for q, a in t["faq"]
    )
    sh = t["shots"]
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(t["title"])}</title>
<meta name="description" content="{escape(t["desc"])}">
<meta name="theme-color" content="#FBF7F2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#121820" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" href="{up}favicon.png">
<link rel="preload" href="{up}assets/prata.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css?v={CSS_VER}">
{alts}
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{href(lang)}"><img src="{up}assets/logo.png" alt="" width="44" height="44">Gabi Knits</a>
  <nav class="nav" aria-label="{escape(MENU[lang])}">{links}</nav>
  <div class="langs-top">{lang_nav(lang, href, key="t")}</div>
  <details class="menu">
    <summary>{icon("menu")}<span>{e(MENU[lang])}</span></summary>
    <div class="menu-panel">
      <nav class="menu-links" aria-label="{escape(MENU[lang])}">{links}</nav>
      {lang_nav(lang, href, key="m")}
    </div>
  </details>
</div></header>
<main>
<section class="hero"><div class="wrap">
  <div class="hero-text">
    <p class="eyebrow">{e(t["hero_eyebrow"])}</p>
    <h1>{e(t["hero_title"])}</h1>
    <p class="hero-lead">{e(t["hero_text"])}</p>
    {store_badges(lang, t) if LAUNCHED else play_badge(t["soon"])}
    <ul class="trust">{trust}</ul>
  </div>
  <div class="stage">
    {device("tablet", img(t, lang, up, "tablet", lazy=False))}
    {device("phone", img(t, lang, up, "phone", lazy=False))}
  </div>
</div></section>

<section class="pillars-sec"><div class="wrap"><div class="pillars">{pillars}</div></div></section>

{diff}<section id="how" class="sec how"><div class="wrap">
  <header class="sec-head center"><h2>{e(t["how_title"])}</h2><p class="lead">{e(t["how_lead"])}</p></header>
  <ol class="steps">{steps}</ol>
</div></section>

<section id="rowbar" class="sec news"><div class="wrap">
  <header class="sec-head center"><p class="eyebrow">{e(t["rb_eyebrow"])}</p><h2>{e(t["rb_title"])}</h2><p class="lead">{e(t["rb_lead"])}</p></header>
  <div class="ctr-body">
    <div class="ctr-stage rb">
      {device("phone", img(t, lang, up, "rowbar"))}
      <figure class="ctr-zoom">{img(t, lang, up, "rowbar-zoom")}<figcaption>{e(t["rb_zoomcap"])}</figcaption></figure>
    </div>
    <ul class="cpoints">{rpoints}</ul>
  </div>
</div></section>

<section id="features" class="sec features"><div class="wrap">
  <header class="sec-head center"><h2>{e(t["feat_title"])}</h2><p class="lead">{e(t["feat_lead"])}</p></header>
  <div class="feat-body">
    <div class="feat-shot">{device("phone", img(t, lang, up, "menu"))}</div>
    <ul class="cards">{ctr_card}{feats}</ul>
  </div>
</div></section>

<section id="eink" class="sec eink"><div class="wrap">
  <div class="eink-shot">{device("eink", img(t, lang, up, "eink"))}</div>
  <div class="eink-text">
    <p class="eyebrow">{e(t["eink_eyebrow"])}</p>
    <h2>{e(t["eink_title"])}</h2>
    <p class="lead">{e(t["eink_text"])}</p>
    <ul class="epoints">{epoints}</ul>
  </div>
</div></section>

<section class="sec devices"><div class="wrap">
  <header class="sec-head center"><h2>{e(t["devices_title"])}</h2><p class="lead">{e(t["devices_lead"])}</p></header>
  <div class="trio">
    <figure class="d-phone">{device("phone", img(t, lang, up, "step3"))}<figcaption>{e(sh[1])}</figcaption></figure>
    <figure class="d-tablet">{device("tablet", img(t, lang, up, "tablet"))}<figcaption>{e(sh[2])}</figcaption></figure>
    <figure class="d-eink">{device("eink", img(t, lang, up, "eink"))}<figcaption>{e(sh[0])}</figcaption></figure>
  </div>
</div></section>

{price}<section class="sec privacy"><div class="wrap">
  <div class="priv-card">
    <div class="priv-main">
      <span class="badge-ico big">{icon("lock")}</span>
      <h2>{e(t["priv_title"])}</h2>
      <p>{e(t["priv_text"])}</p>
      <a class="more" href="{privacy}">{e(t["priv_link"])}{icon("arrow")}</a>
    </div>
    <ul class="priv-points">{ppoints}</ul>
  </div>
</div></section>

<section id="faq" class="sec faq"><div class="wrap">
  <header class="sec-head"><h2>{e(t["faq_title"])}</h2></header>
  <div class="faq-list">{faq}</div>
</div></section>

{cta}
{tipband}</main>
<footer class="foot"><div class="wrap">
  <div class="foot-row">
    <a class="brand" href="{href(lang)}"><img src="{up}assets/logo.png" alt="" width="36" height="36" loading="lazy">Gabi Knits</a>
    {lang_nav(lang, href, key="f")}
  </div>
  <div class="foot-row small">
    <span>{e(COMPANY)} · <span class="nw">{e(t["vat"])}</span></span>
    <span><a href="{privacy}">{e(t["privacy"])}</a> · <a href="{terms}">{e(t["terms"])}</a>{tip} · <a href="mailto:{EMAIL}">{EMAIL}</a><span class="social"><a href="{FACEBOOK}" rel="me" aria-label="Facebook" title="Facebook">{icon("facebook")}</a><a href="{INSTAGRAM}" rel="me" aria-label="Instagram" title="Instagram">{icon("instagram")}</a></span></span>
  </div>
</div></footer>
</body>
</html>
"""


for lang in LANGS:
    out = ROOT / home(lang) / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(lang), encoding="utf-8")
    print("zapisano", out.relative_to(ROOT))

# Polityka prywatności i regulamin (2026-10-17) są pisane ręcznie - generator podmienia w nich tylko przełącznik języków
# i (od 2026-10-25, przy dodaniu czeskiego) listę <link rel="alternate" hreflang> w nagłówku, żeby nowy język
# w LANGS nie wymagał ręcznej poprawki czternastu plików.
for doc in ("privacy", "terms"):
    for lang in LANGS:
        path = ROOT / home(lang) / doc / "index.html"
        up = "../" if lang == "en" else "../../"
        text = path.read_text(encoding="utf-8")
        nav = lang_nav(lang, lambda l: f"{up}{home(l)}{doc}/")
        text, n = re.subn(r'<nav class="lang"[^>]*>.*?</nav>', lambda _: nav, text, count=1, flags=re.S)
        assert n == 1, path
        alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{up}{home(l)}{doc}/">\n' for l in LANGS)
        text, n = re.subn(r'(?:<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n)+', lambda _: alts, text, count=1)
        assert n == 1, path
        path.write_text(text, encoding="utf-8")
        print("przełącznik języków:", path.relative_to(ROOT))

# Mapa witryny i robots.txt dla Google Search Console (2026-10-27): wszystkie strony index.html z repozytorium
# poza oznaczonymi „noindex” (strona testerek), więc nowa strona albo język trafiają do mapy same.
SITE = "https://gabiknits.app/"
pages = []
for path in sorted(ROOT.rglob("index.html")):
    rel = path.relative_to(ROOT)
    if rel.parts[0].startswith(".") or "noindex" in path.read_text(encoding="utf-8"):
        continue
    pages.append(SITE + ("" if rel.parent == Path(".") else rel.parent.as_posix() + "/"))
pages.sort(key=lambda u: (u.count("/"), u))
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc></url>\n" for u in pages) + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
print(f"mapa witryny: {len(pages)} stron, robots.txt")
