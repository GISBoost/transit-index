# ADR-0009: Serwis Astro: komponenty z `design/` jako wyspy React (M5)

Status: **podgląd lokalny, do akceptacji autora** (decyzja o wyspach React z 2026-09-30; liczby z pomiaru 2026-12-06 na danych testowych). Uzupełnia ADR-0001 (build step) i `docs/06` §2 pkt 8. Numer 0009, bo 0008 zajmuje korekta wymiarów (prompt M5 z 09-30 zakładał 0008).

## Decyzja

1. `site/` (Astro 7, React 19) **importuje** komponenty z `design/components/*.jsx` przez alias `@design` i nie trzyma ich kopii. `react` i `react-dom` są aliasowane do `site/node_modules` (w `design/` nie ma własnego `node_modules`).
2. Komponenty prezentacyjne (`Logo`, `Stat`, `LineBullet`, `SpeedLegend`) renderują się **po stronie serwera do HTML, bez hydracji**. Hydrowane są tylko: przełącznik motywu (`IconButton`) i mapa (`client:only`, tylko na `/mapa/`). Koszt: komponenty z efektami `hover` w JS (np. `Button`) nie reagowałyby po stronie klienta, więc przyciski-linki są zwykłymi `<a class="chip">` ze stylem z tokenów.
3. Tokeny CSS z `design/tokens/{colors,typography,spacing,base}.css`; **`design/tokens/fonts.css` jest pomijany** (ładuje Google Fonts z CDN). Fonty hostowane u siebie z pakietów OFL (`@fontsource/hanken-grotesk`, `@fontsource/archivo-narrow`, `@fontsource-variable/material-symbols-sharp`); test buildu wyklucza hosty zewnętrzne.
4. Układ stron (klasy `.hdr`, `.col`, `.sec`, `.kicker`, `.h1`…) przeniesiony z `ui_kits/landing/index.html` do `site/src/styles/global.css`, bez zmiany proporcji.
5. MapLibre 6 + PMTiles; worker ładowany przez `maplibre-gl-worker.mjs?url` (bez tego bundler kończy się „Worker failed to load”). Dotyk: obszar trafienia odcinka ±10 px (linie mają 1–4 px).
6. Dane: `scripts/site_prepare.py` kopiuje pliki wydania do `site/public/data/<edycja>/` (poza gitem) i generuje `site/src/generated/site.json` z `config/*.yaml` (klasy prędkości, pasma, bramka, parametry metody, budżet z `config/site.yaml`). Strona nie ma własnych liczb. `placeholder: true` w danych przerywa przygotowanie (flaga `--allow-placeholder` tylko lokalnie; workflow jej nie używa).

## Pomiar budżetu JS (zadanie 1 z promptu M5)

Chromium (Playwright), emulacja telefonu 390×844, CDP: 150 ms RTT, 1,6 Mbit/s, CPU ×4. Pojedynczy przebieg; to przybliżenie, **nie Lighthouse**. Dane testowe (2 miasta z obliczeniami).

| strona | JS gzip | JS brotli | LCP | CLS | TBT (przybliżenie) |
|---|---|---|---|---|---|
| `/` bez animacji (M5) | 68,9 kB | 59,7 kB | 0,8–0,9 s | 0,023 | 40–80 ms |
| `/` z animacją „podróż” (M6, GSAP + ScrollTrigger w osobnym kawałku ładowanym po pierwszym renderze) | 115,7 kB (69 + 46,7) | 101,9 kB | 0,9 s | 0,023 | 60–70 ms |
| `/miasto/lodz/` | 68,9 kB | 59,7 kB | 0,7 s | 0,003 | 70 ms |
| `/mapa/` | 377,9 kB | 314,6 kB | 0,7 s | 0,002 (po zarezerwowaniu wysokości wyspy; wcześniej 0,24) | 160–280 ms |

Rozbicie `/`: `react-dom/client` 65,6 kB gzip, `react` 3,0 kB, przełącznik motywu 1,3 kB, reszta < 1 kB. Własnego kodu poza przełącznikiem praktycznie nie ma, bo strony są statyczne.

**Propozycja limitu: zostaje 100 kB gzip dla strony rankingu bez mapy** (zmierzone 69 kB, zapas 31 kB), **plus 120 kB łącznie po doładowaniu animacji** (116 kB; kawałek GSAP ma 46,7 kB i jest ładowany po pierwszym renderze, a przy `prefers-reduced-motion` skrypt nie tworzy żadnych tweenów). Bez animacji 100 kB wystarcza. Rezerwa: alias Preact obniżyłby `/` o ok. 55 kB, ale zmienia środowisko komponentów z `design/` (nie testowane). Zmiany w `docs/06` §8 nie wprowadzam; `config/site.yaml` ma `enforce: false` (test ostrzega, nie blokuje). Strona z mapą (378 kB) łamie ideę „MapLibre po interakcji” z `docs/06` §4: ładuje się od razu, bo mapa jest treścią strony; na stronach miast mapy nie ma.

Inne rozmiary: `dist/` 12 MB na danych testowych (kafle 5 MB, fonty ikon 3,5 MB: `material-symbols-sharp` „full”). Czcionka ikon to największy pojedynczy plik poza kaflami; wariant z podziałem na użyte ikony wymaga zmiany w `design/` (Icon.jsx ładuje czcionkę ligaturową), więc zgłaszam to autorowi, nie zmieniam.

## Odstępstwa od promptu 09-30 (uzasadnione)

- Commity na `main`, bez gałęzi i PR (reguła repo i autora: bez gałęzi, bez pusha).
- Lighthouse nie został uruchomiony; zamiast niego proxy w Playwright/CDP (wyżej) i axe-core (WCAG 2 A/AA, dzień i noc, wszystkie trasy: bez naruszeń).
- Rozmiary tekstu: prompt wymaga ≥ 14 px, a tokeny designu mają 11 px (`Tag`), 12–13 px (kickery, nagłówki tabel, `.flag`) i 10 px (podpis „by GISBoost” w `Logo`). Test zawodzi poniżej 12 px i raportuje liczbę węzłów między 12 a 14 px; podpis `Logo` jest wyjęty z testu. To decyzja designu, nie kodu: zmiana wraca przez Claude Design.
