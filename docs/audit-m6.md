# Audyt M6: wydajność, dostępność, i18n (podgląd lokalny, 2026-12-06)

Zakres: serwis `site/` na danych testowych (próba Actions, Łódź i Poznań, okno 02–28.11), serwowany lokalnie (`astro preview`), Chromium 1255 headless. **Nie jest to audyt produkcyjny**: bez CDN, bez podkładu OSM, bez Firefoxa i Safari, jedno uruchomienie na stronę.

## Lighthouse (mobile, domyślne symulowane ograniczenie)

| strona | Performance | Accessibility | Best practices | SEO | LCP | TBT | CLS |
|---|---|---|---|---|---|---|---|
| `/` (PL) | 100 | 100 | 100 | 63 | 0,8 s | 60 ms | 0,006 |
| `/en/` | 86 | 100 | 96 → 100 po poprawce favicony | 63 | 0,9 s | 550 ms | 0,002 |
| `/miasto/lodz/` | 100 | 100 | 100 | 63 | 0,8 s | 0 ms | 0,004 |
| `/mapa/` | **76** | 100 | 100 | 63 | 0,9 s | **1 200 ms** | 0,003 |

- **SEO 63 to zamierzone `noindex`** (`<meta name="robots">` przy edycji `draft`): wydanie testowe nie ma być indeksowane. Po zamrożeniu `ti-1.0` znika samo (`site.preliminary`).
- **Mapa: TBT 1,2 s i TTI 7,3 s** na symulowanym telefonie. Przyczyna: MapLibre i dekodowanie kafli w głównym wątku, 378 kB JS. Strona jest używalna (LCP 0,9 s), ale ten wynik jest poniżej celu; kandydaci: wcześniejsze ładowanie kafli, mniejsze kafle (po zmierzeniu na Actions), `maxzoom` kafli. Nie optymalizowano.
- `/en/` TBT 550 ms vs `/` 60 ms: rozrzut pomiaru (animacja „podróż” buduje SVG po pierwszym renderze); jedno uruchomienie, bez wniosków.
- Błąd znaleziony przez audyt: favicona na stronach EN wskazywała `/en/favicon.svg` (404). Poprawione, jest test „brak błędów w konsoli i odpowiedzi ≥ 400” dla obu języków.

## Dostępność

- axe-core (WCAG 2 A i AA), dzień i noc, wszystkie trasy PL oraz `/en/`, `/en/mapa/`, miasto EN, metodyka EN: **0 naruszeń**.
- Lighthouse Accessibility 100 na wszystkich. Znalezione i poprawione: etykieta linku przełącznika języka nie zawierała widocznego tekstu („EN”).
- Nawigacja klawiaturą po mapie: MapLibre ma domyślną obsługę strzałek i `+`/`−` po sfokusowaniu mapy; **nie sprawdzono ręcznie**. Alternatywa bez WebGL: „Widok tabelaryczny” (przetestowany).
- Kontrast: tokeny designu (karty kolorów w `design/guidelines/` sprawdzają na żywo); axe color-contrast bez naruszeń w obu motywach na stronach statycznych. Kolory klas prędkości na mapie nie były mierzone osobno w tym audycie.
- Cele dotykowe ≥ 44 px i brak przewijania poziomego: testy w 360×740, 390×844, 768×1024 (PL i EN).

## Animacja „podróż” (`design/ui_kits/landing/journey.js`, bez zmian)

Ładowana po pierwszym renderze, tylko na stronie głównej. Animowane są wyłącznie `stroke-dashoffset` i `opacity` (test). `prefers-reduced-motion`: GSAP w ogóle nie jest pobierany, kompozycja jest narysowana statycznie (test). JS strony głównej: 70 kB gzip przed animacją, 117 kB z nią (ADR-0009, propozycja limitu 100 + 120 kB).

## i18n

PL domyślnie (adresy bez zmian), EN pod `/en/…` z `hreflang`, `canonical` i przełącznikiem języka w nagłówku; liczby przez wspólną funkcję (przecinek w PL, kropka w EN, `−` jako minus). Test: każda strona PL ma bliźniaka EN. **Tłumaczenie robocze (Claude), do przeglądu autora**; nazwy wymiarów po angielsku są tymczasowe do czasu D14 (Speed, Peak-hour load, Predictability, Punctuality, Regularity, Service). Teksty konfiguracji źródeł (`license_note`, `obligations`) zostają po polsku (oznaczone na stronach EN).

## Obrazy OG

`site/scripts/og.mjs`: 1200×630 na miasto i domyślny (nazwa, prędkość, status, flaga „dane testowe”), z tokenów i fontów designu; kafelki są generowane przy `npm run build`. Odstępstwo od `docs/06` §6 (skrypt Pythona): Node, bo potrzebny jest silnik przeglądarki do fontów; ten sam Chromium co testy. Obejrzany jeden obraz (Łódź).
