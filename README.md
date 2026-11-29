# gabiknits-www

Strona aplikacji Gabi Knits (docelowo https://gabiknits.app), publikowana przez GitHub Pages.
Statyczna: bez skryptów, analityki i zewnętrznych zasobów. Kod aplikacji jest w osobnym, prywatnym repozytorium.

Strony główne (`index.html` i `pl|cs|de|nb|da|sv/index.html`) składa `python3 generuj.py`: teksty w siedmiu
językach są w `teksty.py`, układ i ręcznie rysowane ikony SVG w `generuj.py`, wygląd w `assets/site.css`
(jasny i ciemny motyw, od 360 do 1440 px). Zrzuty aplikacji leżą w `assets/shots/pl/` i `assets/shots/en/` - pozostałe języki biorą angielskie (od 2026-11-29; eink, phone, tablet,
step1–3 .png); brakujące zastępują szkice z `assets/shots/_szkic/`, więc po dodaniu zrzutów wystarczy
ponownie uruchomić generator. Polityka prywatności (`privacy/`, `xx/privacy/`) i regulamin (`terms/`, `xx/terms/`) są pisane ręcznie
(`assets/doc.css`) - generator podmienia w nich tylko przełącznik języków i odnośniki hreflang.
Generator zapisuje też `sitemap.xml` (wszystkie strony poza oznaczonymi `noindex`) i `robots.txt` - mapa jest zgłoszona
w Google Search Console (usługa domeny gabiknits.app, weryfikacja rekordem TXT w DNS).

Krój Prata - licencja SIL Open Font License, `assets/Prata-OFL.txt`.
