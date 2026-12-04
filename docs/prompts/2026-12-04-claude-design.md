# Prompt dla Claude Design: zmiany po pierwszych prawdziwych wynikach (2026-12-04)

Do wklejenia w projekt Transit Index Design System. Źródła prawdy po stronie danych: `docs/03-metrics-spec.md`, `docs/adr/0008-dimension-corrections.md`. Po zmianach: ponowny import do `design/`.

```text
Aktualizujemy Transit Index Design System pod prawdziwe dane pierwszej edycji. Nie zmieniaj tożsamości wizualnej, tokenów kolorów prędkości (--speed-1..5, --speed-nodata) ani tonu (bez superlatyw, każda liczba z flagą jakości, przecinek dziesiętny, minus "−"). Dane w przykładach zostają zastępcze i oznaczone jako "dane zastępcze".

1. MODEL: indeks ma SZEŚĆ wymiarów, bez jednej oceny miasta i bez sumowania:
   Prędkość (km/h, więcej = lepiej), Obciążenie szczytu (% dłużej w szczycie niż poza nim, mniej = lepiej),
   Punktualność (% przyjazdów o czasie, tylko linie kursujące rzadziej niż co 10 min),
   Regularność (min: o ile dłużej czekasz, niż obiecuje rozkład; linie częste),
   Oferta (% mieszkańców w promieniu 400 m od przystanku z co najmniej 6 odjazdami/h według rozkładu),
   Przewidywalność (o ile dłużej jedziesz w 1 na 7 przejazdów; może mieć status "w przygotowaniu").
   Zaproponuj polskie i angielskie nazwy oraz krótkie podpisy "co to znaczy dla pasażera" (D14). Nie projektuj wykresu radarowego ani niczego, co wygląda jak ocena łączna.

2. RANKING (landing sekcja 03 i strona rankingu): przełącznik sześciu wymiarów (Tabs), paski w kolorze tuszu, przy każdym mieście status (ranked / limited z adnotacją / excluded z powodem), n dni, przedział niepewności i oznaczenie "nierozróżnialne" dla miast o nakładających się przedziałach. Kierunek "mniej = lepiej" musi być czytelny bez legendy.

3. POPRAWKI TREŚCI LANDINGU (copy.js, PL i EN), bo obecne teksty są niezgodne z metodą:
   - hero: nie "Prędkość ... w 12 miastach", tylko jakość funkcjonowania (sześć wymiarów) w 16 miastach; liczba w hero = mediana prędkości (dane zastępcze);
   - sekcja "Liczba": zamiast "−22% wolniej niż 10% najszybszych przejazdów" kara szczytu: "o X% dłużej trwa przejazd w szczycie popołudniowym niż poza nim, na tych samych odcinkach"; drugi wariant: "korki kosztują miasto N dodatkowych pojazdów w szczycie";
   - nagłówek rankingu: "Miasta według wymiaru: <wymiar>", nie "według zmierzonej prędkości";
   - notka rankingu: godziny 6:00–22:00 (nie 6:00–20:00); ważone pojazdo-kilometrami, nie pasażerami;
   - "Uczciwie": pozycje co 60 s (nie 10–30 s); odcinek z próbą "ok" to co najmniej 10 przejazdów z co najmniej 5 dni, "mała próba" od 3 (nie 30); zamiast "Spowolnienie liczymy względem szybkich przejazdów": "Szczyt porównujemy z tymi samymi odcinkami poza szczytem; rozkład pokazujemy obok". Dodaj punkt: "Oferta to rozkład, nie wykonanie kursów".

4. STRONA MIASTA, nowe bloki:
   a) "Tydzień jak plan lekcji": siatka 5 kolumn (pon–pt) × 16 wierszy (06:00–21:00), każda komórka to pasek-lekcja z liczbą (np. "−13%") i odcieniem: jaśniej = jak poza szczytem, ciemniej = wolniej. Komórka z małą próbą szrafowana. Potrzebna NOWA sekwencyjna skala tokenów dla "straty" (np. --loss-1..5, jedna barwa, kontrast w obu motywach), osobna od --speed-* (te kodują tylko prędkość). Wersja mobilna bez przewijania poziomego. Wersja do udostępniania jako kafel social (templates/social-card).
   b) "Ile kosztują korki": pojazdogodziny stracone dziennie i równoważnik floty (Stat).
   c) "Najwolniejsze ulice": lista ulic z prędkością i n; wyróżnione odcinki "tu szybciej pójdziesz pieszo / pojedziesz rowerem" z adnotacją, że prędkość zawiera postoje na przystankach.
   d) "Gdzie linie tracą czas": dla wybranej linii wykres przyrostu opóźnienia wzdłuż trasy z zaznaczonymi odcinkami, gdzie rośnie najszybciej. Narracja: gdzie miasto zabiera czas, nie ocena przewoźnika.
   e) Mapa: odtwarzanie dnia godzina po godzinie (06–21) suwakiem i przyciskiem play; przy prefers-reduced-motion tylko suwak.
   f) W1 w klasach rozstawu przystanków (krótkie, średnie, długie odcinki): mała tabelka obok prędkości miasta.

5. STOPKA / "O projekcie": zdanie "Niezależność od pracodawców. Projekt nie używa danych, narzędzi ani materiałów żadnego pracodawcy autorów i jest z nimi wyraźnie oddzielony." oraz atrybucje: operatorzy per miasto, OpenStreetMap (ODbL), siatka ludności (źródło do uzupełnienia).

6. STATUS EDYCJI: baner "Edycja pilotażowa 2026, okno 1 września – 18 grudnia 2026; ranking po przeglądzie operatorów" i wariant strony bez rankingu (tylko mapy, strony miast, metodyka), bo ranking publikujemy później.

Zwróć listę zmienionych plików i nowych komponentów oraz nowych tokenów z wartościami w obu motywach.
```
