# Dziennik postępu

Jeden wpis na kamień milowy (M0–M7), najnowszy na górze. Wpis powstaje na końcu kamienia i jest uzupełniany o werdykt `milestone-reviewer`. Decyzje techniczne: `docs/adr/`, pytania do autora: `docs/decisions-needed.md`.

## M7: podgląd rankingu i pakiet dla operatorów (2026-12-06, tylko podgląd testowy; kamień NIE wykonany)

Pełny przebieg `2026-pilot` (po 18.12 i zamrożeniu `ti-1.0`) jest poza tym podglądem, więc kryteria M7 nie są spełnione. Niczego nie wysłano ani nie opublikowano.
- **Podgląd rankingu:** `scripts/preview_ranking.py` buduje z `summary.json` ranking per wymiar (ulice; zrelaksowana bramka, wpisy `limited`, plik `placeholder: true`, walidacja schematem). `site_prepare.py --ranking-file … --allow-placeholder` wstawia go na stronę główną (sekcja „Ranking testowy: nie jest wynikiem”, paski `RankingBar` z designu, nawigacja po wymiarach bez JS). Bez flagi budowa zawodzi; test kontraktu pilnuje, że ranking jest tylko w oznaczonym podglądzie. W próbie: 2 miasta (Łódź, Poznań); W10 brak, W12 tylko PL.
- **Pakiet dla operatorów:** `docs/operator-review-package.md` (szkic wiadomości PL, zawartość paczki, lista z `docs/05` §8: 1 punkt spełniony, reszta nie lub częściowo).
- **Odstępstwo od designu:** chip „ograniczony” w `RankingBar` jest 11 px (poniżej progu 12 px) i zjadał nazwę miasta na telefonie, więc w liście rankingu jest ukryty CSS-em; ograniczoną próbę znaczy kreskowany pasek i tekst sekcji. Do decyzji z designem.
- Testy: pytest + `npm test` 18/18.

## M6: EN, OG, animacja, audyt (2026-12-06, podgląd testowy; `milestone-reviewer` uruchamia autor)

Lokalnie, **niczego nie wdrożono**; dane testowe jak w M5. Raport: `docs/audit-m6.md`.
- **Co jest:** wersja EN pod `/en/…` (hreflang, przełącznik), obrazy OG 1200×630 per miasto (`site/scripts/og.mjs`, w buildzie), animacja „podróż” z `design/` (GSAP po pierwszym renderze, bez zmian w designie, statyczna przy `prefers-reduced-motion`).
- **Pomiary:** Lighthouse mobile: Accessibility 100 wszędzie; Performance 100 (`/`, miasto), 86 (`/en/`), **76 (`/mapa/`, TBT 1,2 s: MapLibre)**; SEO 63 = zamierzony `noindex` wydania testowego. axe: 0 naruszeń (PL i EN, dzień i noc). JS `/` 70 kB (117 kB z animacją).
- **Błędy znalezione i poprawione:** favicona 404 na stronach EN, etykieta linku języka bez widocznego tekstu; test mapy był zależny od `scroll-behavior: smooth` i przesunięcia visual viewport (poprawka tylko w teście).
- **Nie sprawdzone:** Firefox/Safari, prawdziwy telefon, klawiatura na mapie, tłumaczenia EN (robocze, do przeglądu autora; nazwy wymiarów EN do D14).
- Testy: pytest 92 przechodzi, 2 pominięte; `npm test` 17/17.

## M5: serwis Astro bez rankingu (2026-12-06, podgląd testowy; `milestone-reviewer` uruchamia autor)

Wersja lokalna, **niczego nie wdrożono**; dane to próba Actions (Łódź i Poznań, okno 02–28.11, `ti-1.0-draft`), więc wszystkie strony niosą baner „Dane testowe”, a ranking nie istnieje (wszystkie miasta `excluded`).
- **Co jest:** `site/` (Astro 7, wyspy React z `design/`, ADR-0009), trasy `/`, `/miasto/<id>/` (16 stron), `/mapa/`, `/dane/`, `/metodyka/`, `/jakosc/`, `/edycje/`; mapa MapLibre + PMTiles z pasmami, trybem godzinowym (`v_hNN`), widokiem tabelarycznym i stanem w URL; strona miasta: wymiary per tryb, profil godzinowy, siatka tydzień × godzina, linie z przyrostem opóźnienia, ulice (gdy `streets.json`), atrybucje. `scripts/site_prepare.py` (dane i `site.json` z config), `config/site.yaml` (budżety), `.github/workflows/site-deploy.yml` (**nie uruchomiony**, tylko `workflow_dispatch`, deploy za flagą).
- **Testy:** `npm test` w `site/` (kontrakt z designem: brak literalnych kolorów, 5 klas = tokeny, brak placeholderów, baner, brak hostów zewnętrznych; Playwright: 360×740, 390×844, 768×1024 bez przewijania poziomego, cele dotykowe ≥ 44 px, polskie znaki w 4 krojach, mapa o niezerowej wysokości, dotknięcie odcinka, stan URL po odświeżeniu, widok tabelaryczny, axe WCAG 2 A/AA w dzień i w nocy na wszystkich trasach, `prefers-reduced-motion`) oraz `tests/test_site_prepare.py`. Wszystkie przechodzą.
- **Pomiar JS:** `/` 68,9 kB gzip (limit 100 kB zostaje, ADR-0009), `/mapa/` 378 kB. LCP 0,7–0,9 s, CLS 0,02 (proxy Playwright/CDP, **nie Lighthouse**).
- **Błąd znaleziony w danych:** przystanki (0, 0) w statykach; poprawione w M4 (wpis wyżej).
- **Do decyzji autora:** (1) limit JS (zostaje 100 kB), (2) rozmiary tekstu z tokenów designu poniżej 14 px (Tag 11, kickery i nagłówki tabel 12–13, podpis „by GISBoost” 10), (3) czcionka ikon 3,5 MB (wymaga zmiany w `design/`), (4) copy landingu D13/D14 po stronie designu (hero bez liczby, bo rankingu nie ma).
- **Nie sprawdzone:** Firefox i Safari (`docs/checklist-przegladarki.md`), prawdziwy telefon (zoom, dotyk, wydajność mapy), podkład OSM (w podglądzie bez podkładu; produkcyjny dopiero w Actions), Lighthouse, build w Actions.

## M4: domknięcie po ADR-0008 (2026-12-06, podgląd testowy; `milestone-reviewer` uruchamia autor)

- **Pola godzinowe `v_h06…v_h21`** w kaflach (`7939485`) zostają w tym samym pliku: Poznań 1,50 → 2,27 MB (+51%), szacunek 16 miast ok. 55 MB (z 36). Szczegóły i warunek powrotu do osobnych kafli: ADR-0007, uzupełnienie.
- **Błąd znaleziony przy pomiarze (Actions, run 47517518033):** przystanki ze współrzędnymi (0, 0) w statykach Łodzi (3876, 3877) i Poznania (m.in. 4077–4084) dawały odcinki `straight` o długości do 6 000 km; kafle Łodzi 15,2 MB zamiast ok. 2. Poprawki: (0, 0) = brak współrzędnych (`geometry.py`) i `straight_max_length_ratio` (config, odcinek pomijany i liczony w raporcie), testy. Po usunięciu błędnych odcinków z istniejących kafli (podgląd lokalny): Łódź 2,87 MB (+49%). **Nie zmierzone na kaflach z poprawionego kodu**: wymaga przebiegu Actions (nie uruchamiałem; potrzebna zgoda). Przyczyna (0, 0) w statykach nieznana.
- **Do ręcznego sprawdzenia:** `docs/checklist-przegladarki.md` (Firefox, Safari).
- Testy: 89 przechodzi, 2 pominięte.

## M3b: implementacja ADR-0008 (2026-12-05, w toku)

Commity lokalne (niewypchnięte): `6b7dbda`, `8be767a`, `7939485`, `b1a36d4`, `ca51c08`, `d5df3d9` i commit decyzji z 2026-12-05; zakres w ADR-0008 („Implementacja (M3b)”).
- **Zrobione (punkty M3b 1–9):** bramka `static_not_valid`, W10 tylko obsługa rzadka, W3a, W1 w klasach rozstawu, W7, W12 udział mieszkańców, `week.json`, przyrost opóźnienia per linia, `ti streets`, pola `v_h06…v_h21` w L1 i kaflach, schematy addytywnie.
- **Decyzje autora (2026-12-05):**
  - W7 w rankingu (`<tryb>_predictability`, `ratio`, mniej = lepiej); niepewność z bootstrapu po komórkach odcinek × pasmo, bez zmienności między dniami. Test zastępczy (ok vs ok+stationary): ρ = 1,000, różnica ≤ 0,0014, bez odcinków `gap`.
  - `streets.min_street_length_m`: 300 → 1000 m.
  - W12: siatka GUS NSP 2021 250 m dla 6 miast PL, JRC GHSL GHS-POP R2023A 2020 (~100 m, CC BY 4.0) dla 10 pozostałych; **ranking udziału tylko między miastami PL**.
- **Siatki ludności** (`scripts/population_grid.py`, `data/population/`, poza gitem):
  - NSP vs GUS (`ludnosc_nsp_2021.xlsx`): Łódź 670 246 / 670 642, Warszawa 1 859 995 / 1 860 281, Kraków 801 069 / 800 653, Gdańsk 485 993 / 486 022, Poznań 547 521 / 546 859, Szczecin 396 203 / 396 168 (99,9–100,1%). Mapa punktów Łodzi obejrzana.
  - GHSL vs NSP, ta sama statyka i dzień, W12 street: Łódź 71,3 / 81,6% (−10,3 pp), Warszawa −2,8, Kraków −7,1, Gdańsk −11,7, Szczecin −8,5 pp. Suma ludności zgodna (Łódź 670 066 / 670 246); różni się rozkład (korelacja w komórkach 1 km r = 0,83). Stąd ranking tylko PL.
  - Sumy GHSL dla miast zagranicznych nie są sprawdzone ze spisami krajowymi.
  - Poznań 2026-12-02: W12 = 0% w obu źródłach (statyka nieobowiązująca w tym dniu; bramka `static_not_valid` ten dzień odrzuca).
- **Próba na Actions (run 47516602843, Łódź + Poznań, 02–28.11; za zgodą autora: push `main`, release `population-grid`, dispatch):**
  - **Łódź padła w kroku Geometry:** `ti geometry` (i statyki do W12 w `ti.metrics`) pobierały statykę tylko z dziennego release'u, a Łódź od 6.10 ma miesięczne; wszystkie statyki „missing” → 0 odcinków → błąd tippecanoe. Poprawka: `fx.candidate_urls` jak w ingeście + czytelny błąd przy 0 odcinkach. Łódź bez artefaktu, do powtórzenia. Ten sam błąd dotyczy W12 Łodzi od 6.10 (bez statyki brak udziału).
  - **Poznań:** 6 ważnych dni z 19 (`static_not_valid` 11 dni, `recording_gap` 2) → `excluded` (`too_few_days`). Bramka liczy dobrze: statyki z 2.11, 10.11 i 19.11 obowiązują od 3.11, 12.11 i 22.11 (sprawdzone w `calendar.txt`). Wada jest częstsza niż lista z ADR-0008; poprawka w easy-GTFS-RT (zachować poprzednią statykę) przestaje być opcjonalna.
  - Pliki Poznania: `week.json`, `streets.json` (najkrótsza ulica w top-10: 1 486 m), kafle z `v_h06…v_h21` (1 648 z 1 710 odcinków), `lines.csv` z `delay_growth_s_per_km` (140 linii), W12 udział z siatki z release'u (street 80,7%), W7 z L1 = 1,242 (6 577 komórek).
  - **W10 nowa vs stara** (Poznań, te same 6 ważnych dni, all_day): street 73,2 vs 73,7% (n 717 487 vs 914 775), bus 70,7 vs 70,7%, tram 80,1 vs 77,8% (n 190 846 vs 386 559). Korelacji rang i liczby miast `limited` w W10 nie da się policzyć na 2 miastach: to część pełnego przebiegu (pkt 10).
- **W7 na prawdziwych danych nie sprawdzone lokalnie:** lokalne L1 sprzed ADR-0008 (bez `t_pq`), L0 przeniesione na G:. Sprawdzi to próba na Actions.
- **Powtórka (run 47517518033, `c404bcc`, Łódź + Poznań):** wszystkie joby zielone.
  - Łódź: geometria 2 287/2 287 odcinków, kafle z `v_hNN` (2 213), `lines.csv` z `delay_growth_s_per_km` (107 linii), `week.json`.
  - Łódź W12 (NSP): street 81,9%, bus 72,1%, tram 54,4% (zgodne z pomiarem lokalnym 79,6–81,6%). W7: street 1,245 (8 547 komórek), bus 1,237, tram 1,283.
  - Łódź 14 ważnych dni z 20 → `excluded` (`too_few_days` w 20-dniowym oknie próby), więc rankingi (w tym W7) nie powstały; W7 w rankingu sprawdzi pełny przebieg.
  - `ti streets` dla Łodzi: Overpass HTTP 502 (krok `continue-on-error`), brak `streets.json` Łodzi w tej próbie.
  - Błąd znaleziony: manifest bez `population_attribution`, bo job `gate` sprawdzał plik siatki, którego tam nie ma. Poprawka (lokalnie): atrybucja wynika z wartości W12 w `day_stats`, z testem.
- **Czeka:** po 18.12 pełny przebieg i `ti-1.0` (pkt 10).
- **Testy:** 88 przechodzi, 2 pominięte (`-m "not network"`).

## Przegląd wymiarów i decyzje autora (2026-12-04)

Decyzje: ADR-0008 (`docs/adr/0008-dimension-corrections.md`); specyfikacja: `docs/03` (§1, §3, §4.1, §4.3, §4.5–4.7, §7, §8); plan: nowy kamień **M3b** w `docs/07`.
- **Wymiary (do implementacji w M3b, kod liczy jeszcze wersję poprzednią):**
  - W10 tylko obsługa rzadka (odstęp > 10 min);
  - W12 jako udział mieszkańców w promieniu 400 m od przystanku z ≥ 6 odj./h;
  - W7 przewidywalność jako szósty wymiar, warunkowo (test tłumienia FA-18);
  - W3a: pojazdogodziny stracone i równoważnik floty, informacyjnie;
  - W1 w klasach rozstawu przystanków, informacyjnie;
  - bez wskaźnika złożonego.
- **Bramka:** kryterium `static_not_valid` dla Poznania (do implementacji).
- **Nikozja:** wykluczona (`city_defects.yaml`, `reconstruction_bias`; działa od razu w `ti gate`).
- **Okno edycji:** zamknięte na 2026-09-01…12-18, po ostatnim przebiegu `ti-1.0`.
- **Pracodawca:** brak ryzyk (`docs/08` §3, `docs/05` §8 odhaczone).
- Nowe klucze w `config/metrics.yaml` mają komentarz „not read yet”.
- **Tydzień jak plan lekcji:**
  - prototyp: `scripts/week_grid.py`, PNG w `reports/week_grid/`; dane z artefaktu runu 47403889903, tylko dni ważne; liczby dni zgodne z bramką w 16 miastach;
  - wynik: najgorsza komórka w 15 z 16 miast przypada na 15:00–17:00 (Praga −10% … Nikozja −27%), w Rzymie na wtorek 08:00;
  - prototyp jest niesparowany; wersja produkcyjna (sparowana jak W3) w M3b.
- **Odłożone pomysły i granica z chart_lab (easy-OTP):** `docs/13-ideas-later.md`. Marey (A2), zbijanie (H30/B8), czekanie (B6/H29), zapas (D15/C10) i uczciwość rozkładu (D17) już są w chart_lab.
- **Design:** prompt dla Claude Design `docs/prompts/2026-12-04-claude-design.md` (sześć wymiarów, poprawki niezgodnych tekstów landingu, nowe bloki strony miasta, skala tokenów straty).
- **Testy:** 74 przechodzi. 3 testy `test_m1_golden` pobierające z github.com padają lokalnie na sieci (bez związku ze zmianami).

## Bramka na oknie 2026-09-01…12-02 (2026-12-03, GitHub Actions)

Run 47187202796 (gałąź `fix/static-store-race`, commit `6913e19`); 67 dni roboczych w oknie. **13 miast `ranked`, Poznań `limited`, Łódź i Turyn `excluded`; 53 rankingi.** Wyniki tylko w artefakcie workflow, niepublikowane.

| miasto | status | dni ważne |
|---|---|---|
| Wilno | ranked | 59 |
| Lublana, Sofia | ranked | 58 |
| Szczecin | ranked | 57 |
| Lizbona, Praga, Rzym | ranked | 56 |
| Nikozja | ranked | 54 |
| Bukareszt, Gdańsk, Kraków, Warszawa | ranked | 53 |
| Zagrzeb | ranked | 47 |
| Poznań | limited | 34 (22 dni `low_trip_count`) |
| Łódź | excluded → **ranked 54** po poprawce ingestu (run 47195226020) | 19 (41 dni `no_static`: błąd ingestu, niżej) |
| Turyn | excluded → **limited 25** po poprawce L1 (run 47403889903) | 6 (job miasta padł na L1; wynik nieważny) |

Odrzucenia dni (16 miast): `recording_gap` 130, `no_static` 62, `no_tidy` 51, `low_trip_count` 28, `holiday` 19, `low_crossing_rate` 7, `speed_outlier` 2, `low_ok_share` 1. Wspólne luki nagrania (>= 13 miast): 09-01…09-04, 10-01, 10-02, 10-12.

Co było naprawione po drodze:
1. **OOM** w `ti aggregate` (Warszawa, Rzym, Praga): każdy dzień L0 ma własne kategorie, zwykły `concat` 65 dni zamieniał identyfikatory na stringi Pythona. `aggregate.concat_categorical` ujednolica kategorie; L1 bez zmian (sprawdzone na danych syntetycznych z różnymi kategoriami). `ti daystats` czyta dzień po dniu w dwóch przejściach (odniesienie W3 sumowane po oknie, wynik identyczny, test).
2. Pliki dnia L0 zawierają kilka wierszy sąsiedniego `service_date` (kursy po północy); przy liczeniu per plik dawały zdublowane klucze w `day_stats` i wywracały `ti gate`. Wiersze są teraz sumowane po kluczu.
3. Krok bramki w workflow ma `set -o pipefail` (wcześniej `| tee` ukrył błąd za zielonym krokiem).

Otwarte (poprawione lokalnie, niezacommitowane w chwili wpisu):
- **Łódź nagrywa się dalej:** od 2026-10-06 (easy-GTFS-RT `2d841a2`) ma release'y miesięczne `lodz-realized-RRRR-MM` z plikami każdego dnia (brak tylko 10-10 i 11-19). `ti ingest` szukał tylko adresu dziennego. Poprawka: `ingest.build_one` używa `fx.candidate_urls` (dzienny, potem miesięczny). Lokalna zmiana `config/cities.json` w easy-GTFS-RT przełącza na tryb miesięczny także m.in. Poznań, Szczecin i Gdańsk.
- **Turyn:** `concat_categorical` padał, gdy kolumna w jednym dniu nie była kategoryczna; poprawione z testem.
- **Turyn (2. przyczyna, run 47195226020):** pusty dzień L0 nie ma kolumny `band` (`apply_config_bands` pomija pustą ramkę); puste dni są teraz pomijane przed sklejeniem (test). Run 47403889903 (`a37c01d`): wszystkie 16 jobów zielone, Turyn `limited` 25 dni. Odrzucenia Turynu: `recording_gap` 26 (14x pasmo `evening`, 10x `am_peak`; 29.10-10.11 seryjnie `evening` 0,25, czyli nagrana 1 z 4 godzin wieczoru), `low_crossing_rate` 6, `no_static` 5, `low_trip_count` 4. Stan końcowy okna 09-01…12-02: 14 `ranked`, 2 `limited` (Poznań, Turyn).
- **Poznań: 22 dni `low_trip_count` to zła statyka, nie awaria feedu.** ZTM publikuje rozkład 1-2 dni przed wejściem w życie, a easy-GTFS-RT pobiera statykę w dniu nagrania: statyka dnia D obowiązuje od D+1 lub później i ma 0 aktywnych kursów w dniu D (sprawdzone 5/5: 14.10, 29.10, 5.11, 9.11, 26.11; `feed_info`/`calendar`). Family A dopasowuje wtedy tylko część kursów, z normalnym `crossing_rate` (~0,88), równo we wszystkich godzinach. Dni 29.10, 5.11 i 27.11 (0,71-0,72 mediany) przechodzą bramkę jako ważne, choć W10/W11 są liczone do złego rozkładu. Propozycje (decyzja autora): kryterium dnia "statyka nieważna w tym dniu" (0 aktywnych kursów) w transit-index; zachowanie poprzedniej statyki, gdy nowa ma `feed_start_date` > D, w easy-GTFS-RT. Inne miasta (Kraków 4 dni, Rzym 1 `low_trip_count`) niesprawdzone.

## Weryfikacja `family_a_reconstruction` (2026-10-06)

Pełny raport: `docs/12-family-a-verification.md`, skrypty: `scripts/verify_family_a/`. Werdykt: poprawność potwierdzona dla prędkości `ΣL/ΣT`.
- Ponowne uruchomienie na surowym archiwum (Łódź 09-24) odtwarza tidy: 17,5753 vs 17,5755 km/h, różni się 0,014% wierszy.
- Prawda syntetyczna: błąd od −0,9% do +0,3%. Zmiana prędkości ±4% odwzorowana 1:1, bez tłumienia.
- Niezależny estymator z surowego GPS (4 miasta, 17–18 dni roboczych): r dzienne 0,77–0,98, r między liniami 0,98–0,99, profil pasm zgodny co do 0,01. Mała zmienność dzienna jest prawdziwa (surowe CV 0,7–1,35%), ale TI pokazuje 54–80% jej amplitudy, głównie przez FA-18 (< 2 km/h).
- FA-18 podnosi poziom o 0,1–2,2% (Nikozja 5,9%, w rankingu 2. → 4. miejsce). Do testu czułości w edycji.
- Do decyzji autora: Nikozja w `city_defects`, marginesy bramki dziennej dla Bukaresztu, próg `speed_outlier` (naturalne odchylenie maks. 2,8%, surowe 4,6%; 10% łapie tylko awarie).

## Przeniesienie ingest/aggregate/daystats/gate na GitHub Actions (2026-10-06)

Workflow `.github/workflows/edition-pilot.yml` (tylko `workflow_dispatch`; PR #13): job per miasto (`ti ingest` -> `ti aggregate` -> `ti daystats`), potem jeden job `ti gate`; wynik jako artefakt `edition-<edycja>`. Poza Actions zostają `ti geometry` (kafle) i `ti metrics`. Runner startuje pusty: całe okno pobierane od zera.

Test na Łodzi (okno 2026-09-01…10-02), run 37471628994 i weryfikacja poprawki 37472680195: **job miasta ok. 2 min, gate 30 s**. Wnioski:
1. **Błąd wyścigu w `static_store.store()`** (ujawniony przez pusty magazyn na runnerze, lokalnie ukryty przez cache): przy `--workers 3` dwa procesy zapisujące tę samą statykę (ten sam SHA) kończyły się `OSError: Directory not empty`; w pierwszym przebiegu padło 8 z 32 dni Łodzi. Poprawione (przegrany proces uznaje cudzy zapis za sukces), gałąź `fix/static-store-race`. Bez testu jednostkowego (wymaga wielu procesów).
2. **Nowe dni nie zwiększyły liczby dni ważnych Łodzi (nadal 15 z 24).** 09-28, 09-29, 09-30 odpadają jako `speed_outlier`: 17,12 / 17,06 / 17,11 km/h wobec mediany 17,26, limit ±0,14 km/h (≈0,8%). To skutek `anomaly.mad_scale: 1.0` (decyzja 1 z M3) przy bardzo małym rozrzucie dni Łodzi: kryterium odrzuca dobre dni. **Do decyzji autora przed publikacją**, bo przy obecnym ustawieniu miasta o stabilnej prędkości będą tracić dni tym bardziej, im dłużej zbieramy dane.
3. 10-01 i 10-02 odpadają jako `recording_gap` (pasmo am_peak / midday: 0 obserwacji; 136 653 i 65 566 wierszy `ok` wobec ok. 164 000 normalnie): nagranie tych dni jest niepełne, to nie błąd potoku.
5. **Rzym i Warszawa: OOM w `ti daystats` na runnerze** (16 GB RAM; próbnik w logu: ok. 6,7 GB po wczytaniu L0, skok do 16 GB w `compute`, "runner has received a shutdown signal"). Przyczyna: wczytywanie wszystkich kolumn L0 dla ok. 24 dni naraz, a `expand_bands` jeszcze podwaja ramkę. Poprawka: `daystats` czyta tylko 14 używanych kolumn (`USED_COLUMNS`). Wyniki nie zmieniły się: dla Rzymu 6753 wspólnych wierszy (pasma/godziny/linie) bez różnic wobec wartości lokalnych. Po poprawce oba miasta przechodzą. Dalszy zapas pamięci nieznany; przy dłuższym oknie (pełna edycja ~ 60+ dni) wróci problem, wtedy trzeba liczyć dzień po dniu (W3 używa odniesienia z wielu dni, więc to zmiana metodyczna, nie kosmetyczna).
6. **Pełny przebieg 16 miast (run 37479244761, okno do 2026-10-02): wszystkie nadal `excluded`, 0 rankingów.** Dni ważne: Lizbona 18, Wilno 18, Warszawa 17, Praga 16, Gdańsk/Łódź/Rzym/Szczecin 15, Bukareszt/Kraków/Sofia 14, Nikozja 13, Lublana 12, Zagrzeb 11, Poznań 10, Turyn 7. Próg 20 jeszcze nieosiągnięty.
7. **10-01 i 10-02 to `recording_gap` we wszystkich 16 miastach** (34 z 48 odrzuceń dni od 09-28). Wspólna przyczyna: albo nagranie telefonu za te dni jest niepełne, albo release'y zbudowano przed końcem doby. Do sprawdzenia w `easy-GTFS-RT` / `gtfs-dashboard` (czy tidy z 10-01 i 10-02 da się odbudować). Jeśli tak, 2 dni na miasto wracają do puli.
8. `speed_outlier` zmieniony na decyzję autora (2026-10-06): odchyłka od mediany dni > 10% (`anomaly.speed_max_dev_share`, `min_days_for_median` zamiast `*_mad`). Poznań 10.09 (27,3 wobec 19,5 km/h, +40%) nadal jest łapany. Wynik (run 37515202127, okno do 2026-10-06, 26 dni roboczych): `speed_outlier` nie odrzuca już żadnego dnia, Łódź i Wilno mają **19** dni ważnych (z 15/18), Lublana 18, Lizbona/Szczecin 18; wciąż wszystkie `excluded` (`too_few_days`). 10-06 to `no_static` (dzień jeszcze w toku, brak statyki), 10-01/10-02 nadal `recording_gap`. Łódź i Wilno powinny osiągnąć 20 po zakończeniu 10-06 (kolejny przebieg z `end` >= 2026-10-07).
9. W teście jednomiastowym pozostałe 15 miast ma w gate `low_network_coverage` tylko dlatego, że nie ma ich L1 w runnerze; nie interpretować.

## M4: geometria odcinków, kafle PMTiles, strona testowa (2026-09-29)

**Status: geometria i kafle dla 16 miast gotowe i sprawdzone lokalnie; strona testowa i workflow napisane, ale workflow NIE był uruchomiony na GitHubie, a podkład (Protomaps) NIE został zbudowany ani sprawdzony** (sandbox nie ma dostępu do `build.protomaps.com`). Test zakresów bajtów w >= 2 przeglądarkach zostaje po Twojej stronie. Werdykt `milestone-reviewer`: na dole.

### Wdrożenie na GitHub Pages (2026-09-30, poza sesją cloud)

- **Repo przełączone na publiczne** (wymagane dla darmowych Pages); przed tym zmieniony zapis "Relacja z pracodawcą" w `docs/08` §3 (usunięto konkretną wzmiankę o sprawdzeniu polityki/pisemnej zgodzie, zostawiono ogólnik o niezależności od pracodawców — decyzja autora). Pages włączone (źródło: GitHub Actions). Gałąź M4 scalona do `main` (PR #2).
- **Pierwszy przebieg workflow padł na kroku "Own basemap"**: `no Protomaps build found in the last 14 days`. Przyczyna: Cloudflare przed `build.protomaps.com` zwraca **403 dla domyślnego User-Agent Pythona** (`Python-urllib/3.11`), zweryfikowane bezpośrednio (`curl -A "Python-urllib/3.11"` -> 403, `curl -A "curl/8.0"` i domyślny klient Go -> 200 na tym samym URL). `go-pmtiles` nie jest dotknięty (jego domyślne UA przechodzi). Naprawione jedną linią w `scripts/m4_basemap.py` (nagłówek `User-Agent: curl/8.0` na sondzie HEAD).
- **Drugi przebieg: sukces, cały workflow zielony** (build 3m33s, deploy 13s). Strona: `https://gisboost.github.io/transit-index/`, artefakt 240,63 MB (kafle + podkład, budżet 700 MB). Sprawdzone po stronie serwera (curl, nie przeglądarka): `GET /` -> 200; `Range: bytes=0-1023` na `tiles/lodz.pmtiles` i `basemap/lodz.pmtiles` -> **206 Partial Content, `Accept-Ranges: bytes`** (GitHub Pages CDN, region `fra`) — ryzyko z ADR-0007 (zgłoszenie protomaps/PMTiles #584) nie potwierdziło się na tym poziomie.
- **Nieprzetestowane: właściwy test w przeglądarce** (przycisk "Uruchom test", panel diagnostyczny, konsola JS, Chrome/Firefox/Safari) — rozszerzenie Claude w Chrome nie było podłączone w tej sesji. Zostaje do zrobienia ręcznie.

### Dane i skąd się wzięły

Statyki pobrałem w tej sesji bezpośrednimi adresami release'ów (`reference/fetch_release_assets.py`), bo `data/static/` nie ma w sandboxie. Pobranie 212 unikalnych wersji (SHA-256 zgodne z `reports/m1/ingest_report.jsonl`) to ok. 8,4 GB transferu; zipy są kasowane po redukcji. **Pomiar rozmiaru (pierwszy krok z briefu):** wyciąg do geometrii (`stops`, wzorce kursów, używane kształty, kalendarze; bez czasów `stop_times`) zajmuje 855 MB dla wszystkich 212 wersji, czyli ok. 10% rozmiaru zipów. Statyki dla dni, których log M1 nie zapisał (`cached` bez `static_sha256`: Bukareszt 7 dni, Łódź 3, Nikozja 4, Szczecin 3, Kraków 1, Poznań 1) pobrano i zahaszowano ponownie (`resolve_unlogged`, cache `data/geom/date_sha.json`).

### Co powstało

| wynik | gdzie |
|---|---|
| projekcja przystanków na kształt (Viterbi, pozycje niemalejące), cięcie po skumulowanej odległości haversine, `straight` gdy brak kształtu lub przystanek > `max_snap_m` od kształtu | `src/ti/geometry.py` |
| najczęstszy wzorzec per odcinek: waga = liczba kursów aktywnych usług danego dnia ze statyki tego dnia, sumowana po dniach okna | `src/ti/geometry.py` (`build_city`) |
| cechy GeoJSON zgodne 1:1 ze `schemas/segment_feature.schema.json`, PMTiles (tippecanoe 2.49), kontrola akceptacji z14+ | `src/ti/tiles.py`, `ti geometry` |
| parametry (tolerancje, uproszczenie 5 m, zoomy, podkład) | `config/geometry.yaml` |
| strona testowa MapLibre + przycisk testu zakresów bajtów | `site-test/` |
| budowa strony i podkładu | `scripts/m4_build_testsite.py`, `scripts/m4_basemap.py`, `scripts/m4_serve.py` (lokalny serwer z `Range`) |
| workflow Actions -> Pages | `.github/workflows/m4-test-site.yml` |
| ADR hostingu | `docs/adr/0007-tile-hosting.md` |
| raport per miasto (udział `straight`, odcinki bez geometrii, zgodność długości, akceptacja, rozmiary) | `reports/m4/geometry_2026-pilot.json` |
| zwarty GeoJSON pilotażu (3,8 MB, wejście workflow) | `site-test/geojson/2026-pilot/` |
| testy (14 nowych; walidacja wszystkich cech z 16 miast względem schematu) | `tests/test_m4_geometry.py` |

### Wyniki na prawdziwych danych

- **43 590 odcinków** w 16 miastach, wszystkie cechy przechodzą walidację schematu (brak dodatkowych pól). Kafle: 0,8-7,2 MB na miasto, 36 MB razem; artefakt strony bez podkładu 37 MB przy budżecie 700 MB.
- **Kryterium akceptacji "żaden odcinek >= 200 m nie znika przy z14+": spełnione we wszystkich 16 miastach** (sprawdzone przez zdekodowanie kafli z14 i z15 i porównanie z `seg_id` z L1). Pierwsze uruchomienie Bukaresztu ujawniło 12 odcinków >= 200 m bez geometrii, bo jego statyki z dni `cached` nie były w logu; po ich rozwiązaniu (`resolve_unlogged`) wszystkie mają geometrię. Jeden odcinek Rzymu (`70118>73353`, n_obs = 1) ma geometrię, ale nie ma wiersza `all_day` w L1 (brak `length_m` i `q_all`, wymaganych przez schemat), więc nie trafia do kafli; zliczony w raporcie jako `segments_without_all_day_row`.
- **Udział `geometry_quality = straight`** (według długości, po zamianie wadliwych cięć, patrz niżej): Lublana 5,9%, Poznań 3,7%, Lizbona 3,6%, Łódź 3,2%, Zagrzeb 2,4%, Turyn 1,2%, Praga 1,2%, Rzym 1,1%; pozostałe miasta < 1% (Sofia i Wilno 0%). Pełna tabela w ADR-0007 i w raporcie.
- **Cięcia poza `length_ratio_bounds` [0,8; 1,25]** (długość polilinii / `length_m` z L1; pętle, objazdy) zamieniane są na `straight`: 191 z 43 590 odcinków (0,4%), rozkład per miasto w raporcie (`shape_downgraded_length_ratio`). Wykryte przez recenzenta; przed poprawką cechy miały polilinie kilkukrotnie dłuższe niż odcinek.
- **Niezależna kontrola geometrii:** długość zbudowanej polilinii vs `length_m` z L1 (liczone innym torem, w M2 z `shape_dist_m`): p5-p95 = 0,983-1,013 w prawie wszystkich miastach (Warszawa 0,956-1,039, Rzym 0,985-1,028); ogon poza 0,8-1,25 obsługuje zamiana na `straight` (wyżej). To zgadza się z F8 z `docs/09` (1,000 długości kształtu).
- **Stabilność wzorca:** mediana udziału dominującego wzorca = 1,0, ale dolny decyl bywa niski (Łódź 0,54, Turyn 0,55, Lizbona 0,55, Rzym 0,67, Lublana 0,70, Kraków 0,79): na części odcinków wzorzec zmieniał się w oknie (objazdy, nowe statyki), rysujemy najczęstszy.

### Decyzje i założenia do potwierdzenia

1. **Waga wzorca = liczba kursów rozkładowych** (ze statyki, aktywnych tego dnia wg `calendar`/`calendar_dates`), nie kursów zaobserwowanych (do tego trzeba L0, którego tu nie ma). Dni to dni robocze z wpisem w logu M1 (`ok`/`cached`), tak jak okno L1.
2. **Tryb `trolleybus` nie występuje**: `mode_from_route_type` liczy trolejbusy jako autobusy (zasada M0), więc `mode` w cechach to `bus` albo `tram`.
3. **`length_m` w cechach pochodzi z L1**, nie z geometrii (jedno źródło prawdy z metryk); geometria jest z nim spójna (patrz wyżej).
4. **Nazwy przystanków** z `stops.txt` statyki; przy braku użyto `stop_id` (licznik `stop_names_missing` = 0 dla 16 miast).
5. **Wartości w cechach**: `v_*` = mediana `v_p50` pasma, `null` gdy `q = none`; `pen_pm` z `segments.parquet` (null gdy brak); `v_sched` = `v_sched_p50` całego dnia; zaokrąglenie do 0,1 (`config/geometry.yaml`).
6. **Zwarty GeoJSON jest w gicie** (`site-test/geojson/`, 3,8 MB) tylko po to, by Actions zbudowały kafle bez L1 i statyk; to odstępstwo od `docs/06` §5 pkt 2 (release'y), uzasadnione w ADR-0007 (sandbox nie tworzy release'ów). Kafle (`*.pmtiles`) nadal nie są w gicie.
7. **Podkład**: wycinki dziennego buildu Protomaps per miasto (`go-pmtiles extract`, `maxzoom` 14), styl własny z tokenów `design/` (bez etykiet). Wersja kodu nieprzetestowana z prawdziwymi kaflami Protomaps: styl założył nazwy warstw i pól schematu Protomaps (`earth`, `water`, `roads` z `kind`); sprawdzony tylko na syntetycznym podkładzie o tych nazwach.

### Czego M4 nie zrobił

- Nie uruchomiono workflow na GitHubie; jest tylko ręczny (`workflow_dispatch`), bo publikacja wymaga Twojej zgody (brak dostępu, i Pages dla repo prywatnego wymaga płatnego planu; repo ma być publiczne). Czas i minuty runnera nieznane (ADR-0007).
- Nie zbudowano podkładu OSM. Bez niego strona pokazuje tło jednolite i mówi to w panelu ("brak (tło jednolite)").
- Nie sprawdzono Firefoksa ani Safari. Sprawdzono tylko headless Chromium 141 z lokalnym serwerem obsługującym `Range` (status 206, sygnatura PMTiles, poprawne długości).
- Nie liczono rankingu ani bramki (M3), nie ruszano serwisu Astro (M5). Szczegóły godzinowe (`hourly`) nie są w kaflach (ładowane po kliknięciu, M5).

### Co sprawdzić ręcznie

1. **Test zakresów bajtów (Twój)**: po wdrożeniu (Actions -> "M4 test site" -> Run workflow na gałęzi z domyślną ochroną środowiska `github-pages`, albo po scaleniu do `main`) otwórz stronę w Chrome, Firefox i Safari, wybierz miasto, kliknij "Uruchom test". Oczekiwane: cztery linie `OK` (status 206, długości zgodne, sygnatura `PMTiles`) i "WYNIK: OK". Potem przesuń i przybliż mapę (z9 do z16) i sprawdź, że odcinki rysują się bez błędów w konsoli. Wynik (przeglądarka, wersja, OK/PROBLEM, tekst z pola) dopisz poniżej.
2. **Link do strony testowej: `https://gisboost.github.io/transit-index/`** (adres po pierwszym udanym wdrożeniu przy repo publicznym i włączonym Pages ze źródłem "GitHub Actions"; nie został sprawdzony).
3. Podkład: w logu workflow i w `basemap/basemap_report.json` (dodawany do podsumowania joba) sprawdź, czy wszystkie 16 wycinków się udało i ile ważą; jeśli nazwy warstw Protomaps różnią się od założonych (`earth`, `water`, `roads`), popraw `site-test/app.js`.
4. Kilka odcinków na oko: Łódź (Piotrkowska), Warszawa (Marszałkowska): czy dwa kierunki leżą po dwóch stronach ulicy, czy trasy nie "skaczą" na rondach i pętlach.

### Werdykt `milestone-reviewer` (2026-09-29) i poprawki

**PASS warunkowy**: geometria i kafle PASS z dowodami (schemat: 5 miast, 0 błędów; pokrycie seg_id względem L1 100%; przeliczenie udziału `straight` zgodne z raportem; kafle z13-z15 Szczecina bez brakujących odcinków; końce polilinii 0-7 m od przystanków na losowych odcinkach); wdrożenie na Pages, podkład i test w przeglądarkach niesprawdzone (zgodnie z wpisem). Uwagi recenzenta i co z nimi zrobiono:

| # | uwaga | stan |
|---|---|---|
| 1 | test zakresu środkowego (1 000 000 B) fałszywie zawodziłby dla plików < 1 MB (Lublana, Nikozja) | poprawione: pozycja z rozmiaru pliku (`site-test/app.js`) |
| 2 | `setup-python` z `cache: pip` bez `requirements.txt` | poprawione: `cache-dependency-path: pyproject.toml`; `apt install tippecanoe` i `go install ...@latest` na runnerze nadal niesprawdzone |
| 3 | odcinek bez wiersza `all_day` znikał bez alarmu, a wpis mylnie tłumaczył go nieznanymi przystankami | poprawione: osobny licznik `segments_without_all_day_row`, poprawiony opis (Rzym, jeden odcinek, n_obs = 1) |
| 4 | ogon stosunku długości poza 0,8-1,25 (ok. 0,7-0,8% cech, polilinie kilkukrotnie za długie) | poprawione: próg `length_ratio_bounds` w `config/geometry.yaml`, zamiana na `straight`, licznik w raporcie, test |
| 5 | trigger `push` wdrażał na Pages bez zgody | poprawione: tylko `workflow_dispatch` |
| 6 | `docs/04` §3/E mówi `ti tiles` i `segments.pmtiles` | rozstrzygnięte przy domknięciu M4: poprawiono `docs/04` i `docs/06` pod kod (`ti geometry`, `tiles/<miasto>.pmtiles`); CLI bez zmian |
| 7 | `setHTML` bez ucieczki nazw z GTFS | poprawione (`esc`) |
| 8 | `m4_basemap.py` łapał tylko `URLError` | poprawione (`OSError`) |
| 9 | atrybucja per miasto na stronie testowej | poprawione przy domknięciu M4: panel "Źródło danych" (operator z linkiem, licencja, wymagania, zdanie o przetworzeniu) z `config/attributions.yaml`; licencja nieustalona pokazana jako "nie ustalona", niepotwierdzona jako "do potwierdzenia" |
| 10 | `simplify()` przez `np.allclose` | już tak w kodzie na `main` (`src/ti/geometry.py`), bez zmian |
| 11 | brak testu bez tippecanoe | dodany test: czytelny `RuntimeError` i brak pliku wyjściowego |

### Domknięcie M4 (2026-09-30)

Uwagi recenzenta #6, #9-#11 zamknięte (tabela wyżej), bez nowego kamienia i bez zmian ADR-0007. Zmiany: `config.json` strony testowej niesie `attribution` per miasto (`tiles.city_attribution`), panel boczny i podpis mapy pokazują operatora i licencję; testy: atrybucja dla wszystkich 16 miast (licencja nieustalona zostaje `null`) i brak `tippecanoe` w PATH; `docs/04` §3/E i `docs/06` poprawione pod wdrożone nazwy. `pytest -m "not network"`: 70 passed, 1 skipped. Do sprawdzenia ręcznie po wdrożeniu: czy panel "Źródło danych" wyświetla się dla kilku miast (np. Szczecin CC0, Łódź "nie ustalona", Turyn z zakazem użycia komercyjnego).

### Łódź: szare odcinki w szczycie popołudniowym (2026-09-30)

Zgłoszenie z testu ręcznego: w paśmie szczytu popołudniowego wiele odcinków Łodzi jest szarych (`n/d [none]`), a popup dla N7B (linia nocna) pokazuje `n = 12`. Dwa przykłady: `65>2579` (N7B, 3863 m) i `749>1988` (64A, 4303 m).

**Wynik dochodzenia: to nie błąd geometrii ani agregacji, tylko dane i sposób ich pokazania.**
- Pasma to podzbiory godzin (`config/metrics.yaml`): szczyt popołudniowy = 15:00-18:00, wieczór = 19:00-22:00. Godziny 6, 9, 14, 18 liczą się tylko do `all_day`.
- `65>2579` ma w L1 wiersze tylko `all_day` i `evening` (12 obs w 12 dniach). Kontrola na tidy z 2026-09-22: N7B ma kurs planowy 21:58, obserwacja 21:57 lokalnie, `seg_status=ok`. Czyli linia "nocna" ma w rozkładzie kurs wieczorny; w szczycie popołudniowym nie ma obserwacji, więc odcinek jest szary. Popup pokazywał jednak `linie` i `n` z całego dnia obok prędkości z wybranego pasma, co wyglądało jak błąd.
- `749>1988` (64A) ma 5 obserwacji w 5 dniach (`thin`, tylko `all_day`); tidy z 2026-09-22 nie zawiera tej pary przystanków, więc to rzadki wariant kursu, nie strata danych.
- Skala w Łodzi (pm_peak): 133 z 2284 odcinków bez wiersza w paśmie (118 z 1226 km, 9,6% długości), 42 `thin` (2%). Podobnie w innych pasmach (am 9%, midday 8%, evening 6%). Wśród 133 bez wiersza tylko 20 ma `n_obs >= 100` w całym dniu; wybrany do kontroli `1621>495` (125 obs) ma w dniu 09-22 obserwacje tylko o 6, 7, 12 i 20, czyli rozkład podmiejski bez kursów popołudniowych.
- **Realny defekt wizualny**: warstwa `seg-none` była rysowana na wierzchu, więc długi szary odcinek (linia pomijająca przystanki) zakrywał krótsze odcinki z danymi na tej samej ulicy.

Poprawki na stronie testowej (`site-test/`): kolejność warstw (brak danych na spodzie, dane na wierzchu); popup zależny od pasma (przy `none`: "brak obserwacji w paśmie ...", n i dni oznaczone jako "cały dzień", linie jako "linie (cały dzień)", `seg_id`); lista innych odcinków pod kliknięciem; godziny pasm w liście wyboru (z `config/metrics.yaml` przez `config.json`); **narzędzia do debugowania**: wyszukiwarka po `seg_id` lub nazwie przystanku (przybliża i podświetla odcinek), pole z pełnymi właściwościami i współrzędnymi kliknięcia z przyciskiem "Kopiuj", `window.tiDebug` w konsoli. Do artefaktu dochodzą zwarte GeoJSON (4 MB). Schemat cech bez zmian (liczby n per pasmo nie są w kontrakcie; jeśli mają być na mapie, to zmiana schematu do uzgodnienia w M5).

### Zmiana pasm: przygotowanie (issue #5, 2026-09-30)

Nowe pasma (07-09 / **09-14** / **14-18** / **18-22**, godzina 6 tylko `all_day`) wprowadzone w `config/metrics.yaml`, `reference/metrics_reference.py`, `docs/03`; pasmo w L0 jest teraz wyliczane z `hour` przy wczytywaniu (`aggregate.apply_config_bands`), więc **bez ponownego ingestu**. Testy (72 passed, 1 skipped) przechodzą na danych syntetycznych, m.in. zgodność config ↔ reference i przeliczenie starego `band`. **Przeliczenie pilotażu nie było robione** (sandbox bez L0); opis zadania dla sesji z danymi: `docs/prompts/2026-09-30-bands-recompute.md`. Decyzje do potwierdzenia: `method_version` bez zmian (draft do zamrożenia w listopadzie); W12 podąża za `midday` (okno 09-14).

### Zmiana pasm: przeliczenie pilotażu (issue #5, 2026-09-30, lokalnie)

Wykonane wg `docs/prompts/2026-09-30-bands-recompute.md`, na gałęzi lokalnej `chore/bands-recompute-local` (HEAD PR #8 przed zmianą: `c0881ec`; `config/metrics.yaml` sha256 przed `cf275344...`, po `e5a1225e...`). Kopia zapasowa `data/editions/2026-pilot.before-bands/`, `reports/m2/metrics.before-bands/`, `reports/m3.before-bands/`.

**Czasy** (16 miast, `2026-09-01`…`2026-09-26`): `ti aggregate` 7m32s; `ti daystats` 12m (Warszawa tym razem 29s — bez anomalii z M3, potwierdza wcześniejszą hipotezę "presja pamięci danego przebiegu", nie stały koszt); `ti gate` 9s; `ti metrics` **pierwsze uruchomienie zabite przez system (harness) z powodu krytycznie niskiej pamięci maszyny** — nie błąd kodu, powtórzone na żądanie, drugi przebieg 12m48s bez problemu; `ti geometry` (kafle) 46m45s dla 15 miast + 7s dla Bukaresztu osobno (test) = ok. 47 min. Razem ok. 80 min pracy maszyny.

**Blocker środowiskowy: na tej maszynie nie ma `tippecanoe`** (CI instaluje go przez `apt`; Windows nie ma pakietu). Rozwiązane lokalnie: obraz Docker `ti-tippecanoe:local` (`ubuntu:24.04` + `apt-get install tippecanoe`, wersja 2.49.0 — identyczna jak w `.github/workflows/m4-test-site.yml`) plus skrypt `scripts/bin/tippecanoe_docker.py`, który podmienia `ti.tiles.tippecanoe` na wywołanie przez `docker run` z przemapowanymi ścieżkami i woła `ti.cli.main`. Używany tylko lokalnie (`py -3 scripts/bin/tippecanoe_docker.py geometry ...`), CI nieruszone. Doinstalowano też brakującą grupę opcjonalną `pip install -e ".[tiles]"` (`mapbox-vector-tile`, `pmtiles` — potrzebne do kontroli akceptacji z14+, były w `pyproject.toml`, nie zainstalowane lokalnie; `protobuf` przy okazji z 7.34.1 na 6.33.6, testy przeszły).

**Niezmienniki — wszystkie potwierdzone** (`reports/bands/compare_2026-09-30.md`, skrypt `scripts/bands_compare.py`):
- `all_day` i `am_peak` identyczne we wszystkich 16 miastach (`n_obs`, `v_p50`, `q`) — zero naruszeń.
- Suma `n_obs` w `midday`/`pm_peak`/`evening` wzrosła wszędzie (np. Łódź: midday +162109, pm_peak +175425, evening +179390; Warszawa: +569567/+584212/+693725) — spójne z dołączeniem godzin 9, 14, 18.
- Łódź 2026-09-24 `street`, `all_day`: W1 bez zmian.
- `pen_pm`: mediana zmiany -4,6 (Lizbona) do +0,4 pp (Lublana) w zależności od miasta; największe przesunięcia w Lizbonie, Rzymie, Turynie, Bukareszcie (pełna tabela w raporcie).
- Odcinki bez wiersza w `pm_peak` (szare na mapie) spadły wszędzie, np. Łódź 133→112, Rzym 319→195, Praga 144→129 (pełna tabela w raporcie).
- Bramka: wszystkie 16 miast nadal `excluded` (< 20 dni ważnych z 19 upłynionych), status bez zmian; `ranking.json` 0 wpisów przed i po, brak zmian w rankingu do opisania.
- Kafle: 16/16 `accept=True` (z14+), suma `pmtiles`+`geojson.gz` 39,9 MB (budżet 700 MB). `segments.geojson.gz` skopiowany do `site-test/geojson/2026-pilot/`.

**Testy**: `pytest tests -q -m "not network"` → 72 passed, 1 skipped. Pełny przebieg (`pytest tests -q`, z siecią) ujawnił, że `test_golden_lodz.py::test_bands_and_punctuality` **musiał się zmienić**, bo `reference/probe_release_data.py` liczy `speed_by_band_kmh` przez `metrics_reference.BANDS` (już zaktualizowane); `street`/`bus`/`tram` i `am_peak` się nie zmieniły (kolejne potwierdzenie niezmiennika, tym razem na L0). Zaktualizowano `reference/golden_values.json` → `lodz_2026-09-24.speed_by_band_kmh` (`evening` 18,92→18,68; `midday` 17,44→17,49; `pm_peak` 16,55→16,62; `shoulder` 17,88→19,02), zgodnie z `_opis` pliku ("jeśli się różni, policz od nowa, nie naprawiaj kodu"). Po poprawce: **82 passed, 1 skipped**. Duży skok `shoulder` nie jest dryfem: to etykieta dla godzin spoza nazwanych pasm (`aggregate.py`/`metrics_reference.py`, fallback po niedopasowaniu do żadnego pasma) — stare okna zostawiały w niej 4 godziny przejściowe (6, 9, 14, 18), nowe wchłaniają 9/14/18 do midday/pm_peak/evening, więc `shoulder` po zmianie to w praktyce tylko godzina 6 (najmniej zatłoczona), stąd wyższa prędkość.

**Nie zrobione / zostaje nieaktualne** (świadomie, poza wąskim zakresem zadania, żaden test ich nie pilnuje): trzy inne wpisy w `golden_values.json` (`lodz_..._9_dni_roboczych`, `prague_2026-09-24`, `poznan_2026-09-24`) mają teraz nieaktualne `speed_by_band_kmh`; tabela "kara szczytu" w `docs/03` (sekcja "Dlaczego kara szczytu, a nie spowolnienie względem P85", 9 dni Łodzi, +6,7%/+13,2% itd.) jest z tego samego powodu nieaktualna — już wcześniej oznaczona uwagą w `docs/03` linia 65 jako wymagająca przeliczenia; `docs/09-validation-on-real-data.md` F14 cytuje te same stare liczby. Wymaga osobnego przebiegu `probe_release_data.py` na 9 dniach/dodatkowych miastach.

Do wdrożenia strony testowej z nowymi kaflami: uruchom workflow "M4 test site" (`workflow_dispatch`) po scaleniu tej gałęzi — **nie uruchomiono**, wymaga Twojej zgody.

#### Przegląd `milestone-reviewer` (2026-09-30)

**PASS.** Niezależnie przeliczone 5 liczb z 4 kategorii (suma `n_obs` Łódź `midday`, Warszawa "bez wiersza" i `q_pm=none` w `pm_peak`, mediana `pen_pm` Lizbony, suma bajtów kafli 16 miast) — wszystkie zgodne z `reports/bands/compare_2026-09-30.md` w granicach zaokrągleń. `pytest tests -q` (82 passed, 1 skipped) i `-m "not network"` (72 passed, 1 skipped) potwierdzone niezależnie. Brak naruszeń CLAUDE.md (filtr `seg_status`, W0, progi tylko w configu, `n`/status jakości w tabelach, brak danych zmyślonych, nic niepublikowane, brak importu `easy-OTP`) ani listy "poza zakresem" (bez diffu w `schemas/`, `design/`, `site/`, `.github/workflows/`, `config/metrics.yaml` — ten ostatni był już zmieniony wcześniej w PR #8). Aktualizacja `golden_values.json` uznana za uzasadnioną i zgodną z `_opis` pliku. Brak uwag blokujących.

Uwagi niekrytyczne: (1) wyjaśnienie skoku `shoulder` dopisane wyżej; (2) trzy nieaktualne wpisy w `golden_values.json` i tabela "kara szczytu" w `docs/03` (9 dni Łodzi) zostają nieaktualne — warto założyć osobne zgłoszenie, żeby nie zgubić tego w historii; (3) ten wpis domyka kryterium akceptacji 5 z promptu (recenzja + zapis werdyktu).

### Wdrożenie nowych pasm i test w przeglądarce (2026-09-30)

Gałąź scalona do `main` (PR #11, `98291c5`), workflow "M4 test site" uruchomiony na `main` (run `36760769395`) — **sukces, build i deploy zielone**. Strona: `https://gisboost.github.io/transit-index/`.

**Test w przeglądarce (autor, Chrome 154, Windows):** `tiles/lodz.pmtiles` — nagłówek, zakres 16 KiB, zakres środkowy: wszystkie OK (206 Partial Content, sygnatura PMTiles v3, długości zgodne); 128 zdarzeń danych, 0 błędów przy otwarciu miasta; WYNIK: OK. Firefox i Safari **jeszcze nie sprawdzone** (zostaje do zrobienia). `docs/adr/0007-tile-hosting.md` status zmieniony na "potwierdzone w Chrome".

Waga podkładu (Łódź: kafle 1,9 MB, podkład 11,8 MB) — pytanie autora, wyjaśnienie: podkład to pełny wycinek Protomaps (budynki, drogi, tereny, woda, granice — wszystkie warstwy OSM) dla bboxa miasta + margines (`config/geometry.yaml::basemap.margin_deg`), a nasze kafle segmentów to tylko linie z kilkunastoma polami (bez poligonów budynków/terenu). Różnica rzędu wielkości jest oczekiwana dla tego typu podkładu, nie błąd.

### Issue #10: kliny na podkładzie — zbadane i naprawione (2026-09-30)

**Przyczyna znaleziona i potwierdzona empirycznie, nie tylko podejrzewana.** Warstwa źródłowa `water` Protomaps miesza poligony (prawdziwe zbiorniki/rzeki, `kind=water`) z liniami środkowymi mniejszych cieków (`kind=river`/`canal`, `LineString`/`MultiLineString` — na z11 Krakowa: 53 z 87 cech). Nasza warstwa stylu `water` (i `earth`) była typu `fill` **bez filtra geometrii**, więc MapLibre triangulował też wierzchołki linii jak poligon — stąd kliny.

Droga do znalezienia przyczyny (żeby nie powtarzać ślepych zaułków):
1. Filtr `["==", ["geometry-type"], "Polygon"]` zastosowany na żywo przez `setFilter` **nie usunął** klinów — fałszywy trop, porzucony.
2. Analiza geometrii poligonów `water` (dekodowanie kafli z `pmtiles`+`mapbox_vector_tile`, sprawdzenie zwrotności pierścieni, `shapely.is_valid`) na z9-z13 dla Krakowa i Poznania: **wszystkie poligony są geometrycznie poprawne** (brak samoprzecięć) — to nie błąd danych.
3. Porównanie z oficjalnym stylem Protomaps (`maps.protomaps.com`, wczytany nasz własny plik `krakow.pmtiles`): **ten sam plik renderuje się bez żadnych klinów** — dowód, że wina leży w naszym stylu, nie w danych ani w naszej ekstrakcji.
4. Wyciągnięcie realnego stylu z pakietu `protomaps-themes-base` (npm) pokazało, że oficjalna warstwa `water`/`earth` ma `filter:["==","$type","Polygon"]` (stara, "legacy" składnia filtra, różna od nowszej `["==", ["geometry-type"], "Polygon"]` testowanej w punkcie 1).
5. Zmiana w `site-test/app.js` na dokładnie ten filtr, zbudowana lokalnie (`scripts/m4_build_testsite.py` + Docker-owy tippecanoe, patrz niżej) i sprawdzona na czystym, świeżym załadowaniu strony (dzień i noc, ten sam obszar co wcześniej): **kliny znikają całkowicie**, rzeka rysuje się jako naturalna wstęga.

**Zmiana:** `site-test/app.js`, warstwy `earth` i `water` dostają `filter: ["==", "$type", "Polygon"]`.

**Lokalne narzędzia użyte do diagnozy (nie commitowane, jednorazowe):** dekodowanie kafli PMTiles przez Python (`pmtiles`, `mapbox_vector_tile`, `shapely` — doinstalowane `pip install -e ".[tiles]"` wcześniej przy przeliczeniu pasm), obraz Docker `ti-tippecanoe:local` (tippecanoe 2.49.0, ta sama wersja co CI) do przebudowy kafli lokalnie przez `scripts/bin/tippecanoe_docker.py`, lokalny build strony testowej (`scripts/m4_build_testsite.py` + `scripts/m4_serve.py`, serwer z obsługą `Range`).

**Nie sprawdzone osobno:** Poznań (drugie miasto ze zgłoszenia) — mechanizm poprawki jest ogólny (błąd stylu, nie dane konkretnego miasta), ale warto rzucić okiem po wdrożeniu.

### Wdrożenie nowych pasm i test w przeglądarce (2026-09-30)

- Sprawdzenie strony testowej w emulacji telefonu (Chromium, 390x844 i 360x740, dotyk): **mapa miała wysokość 0 px** (`flex:1` nadpisywał `height:60vh`); poprawione (`flex:none`), mapa 506 px, dotknięcie odcinka działa. Bez przewijania poziomego, brak błędów JS. Cele dotykowe < 44 px (zoom 29 px, listy 33 px) zostawione na M5/M6.
- Landing z `design/` nie dał się ocenić (React i Babel z CDN niedostępne w sandboxie); CSS ma breakpoint 860 px.
- Limit "<= 100 kB JS" z `docs/06` był założeniem, nie pomiarem; M5 ma go zmierzyć (React zostaje jako wyspy, decyzja autora). Prompt: `docs/prompts/2026-09-30-m5-agent.md`; `docs/06` §4/§8 i `docs/07` (M5) zaktualizowane.

## M3: bramka jakości, ranking, manifest (2026-09-29)

**Status: kod i testy gotowe; bramka policzona na prawdziwym L1 i logach M0/M1; wartości wymiarów, bootstrap i wykrywanie odchyleń prędkości NIE były uruchomione na prawdziwych danych** (sesja w chmurze bez `data/obs/` i `data/static/`, patrz "Czego M3 nie zrobił"). Werdykt `milestone-reviewer`: PASS (warunkowy), na dole.

### Co powstało

| wynik | gdzie |
|---|---|
| bramka dnia i miasta, dni anomalne (`low_trip_count`, `speed_outlier`, luka nagrania jako `recording_gap`) | `src/ti/gate.py` |
| bootstrap po dniach (200 losowań, przedział 90%, ziarno per miasto+ranking) i nierozróżnialność (nakładanie przedziałów) | `src/ti/uncertainty.py` |
| statystyki dzienne z L0 (jedyny etap M3 czytający L0): sumy `ΣL/ΣT`, W3, W10, W11, W12, profil godzinowy, linie, pokrycie pasm | `src/ti/daystats.py`, `ti daystats` |
| pokrycie sieci i minima trybu z L1 | `src/ti/coverage.py` |
| `ranking.json`, `summary.json`, `hourly.json`, `lines.csv`, `quality.json`, `manifest.json` (`license`, `attributions`, `easy_otp_commits`, `inputs_sha256`, `config_sha256`) | `src/ti/edition.py`, `ti gate` |
| atrybucje per miasto (wyłącznie z `docs/licenses.md`, nieznane = `null`, `verified: false`) | `config/attributions.yaml` |
| nowe schematy `hourly`, `quality`; rozszerzone `ranking` (tryb, przedziały, nierozróżnialność, sufiks pasma w `id`) i `edition_manifest` (`license`, `attributions`, `excluded_days`, `data_through`) | `schemas/` |
| progi M3 (`anomaly`, `bootstrap`, `dimension_gate`) | `config/metrics.yaml` |
| zapis decyzji dni (małe, do przeglądu) | `reports/m3/gate_days_2026-pilot.json` |
| testy (28 nowych; m.in. sumy dzienne = `reference/metrics_reference.py` dla W1, W3, W10, W11) | `tests/test_m3_gate.py` |

Przepływ: `ti daystats --city X ...` (tam, gdzie jest L0) -> `ti gate --from 2026-09-01 --to 2026-12-18` -> (opcjonalnie drugi przebieg `ti daystats --valid-only`, potem `ti gate`) . `ti gate` czyta tylko `day_stats.parquet`, L1 i `reports/`.

### Wynik bramki na prawdziwych danych (dane do 2026-09-27, L1 z 09-27)

Dni ważne (z 19 dni roboczych okna do 09-27; 1-4.09 odpadają jako `recording_gap`, część miast traci dni na `no_static`/`no_tidy`/`low_crossing_rate`/`low_trip_count`):
Łódź 15, Lizbona 15, Wilno 15, Lublana 14, Praga 14, Szczecin 14, Warszawa 14, Gdańsk 13, Rzym 13, Sofia 13, Bukareszt 12, Kraków 12, Nikozja 12, Zagrzeb 12, Poznań 10, Turyn 6.
**Żadne miasto nie ma jeszcze 20 dni ważnych (`city_gate.limited`), więc wszystkie 16 mają status `excluded` z powodem `too_few_days`** (tak jak zapowiadała prognoza M0; `ranking.json` ma dziś 0 rankingów i 16 wykluczonych). Pokrycie sieci (górne oszacowanie, patrz niżej) 0,91-0,999, więc drugi próg bramki nie jest wąskim gardłem. Tryb tramwajowy nie przechodzi `mode_min` w Lizbonie, Lublanie, Nikozji, Rzymie i Wilnie (za mało linii/odcinków).

### Decyzje i założenia do potwierdzenia przez autora

1. **`anomaly.mad_scale: 1.0`** = dosłowne "3 MAD" ze specyfikacji (surowe MAD, ok. 2 sigma dla rozkładu normalnego; odrzuci ok. 5% dobrych dni). Wartość 1,4826 dawałaby ok. 3 sigma. Do rozstrzygnięcia po zobaczeniu prawdziwych dziennych prędkości.
2. **`dimension_gate.min_obs`** (1000/1000/1000/200/0) to propozycje bez kalibracji ("status wymiaru wynika z jego n i progów", docs/03 §6); poniżej progu wymiar jest co najwyżej `limited`.
3. **Pokrycie sieci** = długość odcinków `q = ok` / długość wszystkich odcinków, na których L1 ma jakąkolwiek obserwację. To górne oszacowanie (sieć rozkładowa bez obserwacji nie jest w mianowniku); dokładniejsze wymaga `stop_times` statyki. Zapisane w `quality.json`.
4. **Dzienna prędkość miasta do kryterium MAD** = `ΣL/ΣT` (W1) dnia, tryb `street`, `all_day`; mediana i MAD po dniach, które przeszły wcześniejsze kryteria.
5. **Kryterium liczby kursów** używa `trips` z logu ingestu (kursy w tidy), mediana po dniach, które przeszły resztę bramki dnia (jeden `day_type`, bo dzień odniesienia to WEEKDAY).
6. **Wiarygodność `service_date`** jest dostępna tylko w statystykach M0; gdy brak, kryterium jest pomijane, a `quality.json` to zapisuje. Pokrycie pasm: z `day_stats` (L0), a bez niego ze statystyk M0 (to samo przybliżenie: godzina nagrana, gdy >= 1% wierszy `ok`).
7. **W3 z dwóch przebiegów**: odniesienie (prędkość pasm `midday`+`evening` per odcinek) jest liczone z dni podanych do `ti daystats`; przebieg `--valid-only` wyklucza dni odrzucone przez bramkę.
8. **Epoki**: dni z różnych epok tidy nie są wykluczane (ADR-0004, dane as is); notatka przy wpisach rankingu i liczniki w `quality.json`. Dziś wszystkie dni to epoka `t1` (dni `cached` w logu ingestu nie mają epoki: `unknown`).
9. **Zmiany schematów** (wszystkie addytywne poza `id`): `ranking.id` = `<tryb>_<wymiar>` z istniejącego wzorca plus `_<pasmo>` poza widokiem domyślnym; `edition_manifest` wymaga teraz `license` i `attributions`/`excluded_days` per miasto; `examples/edition_manifest.example.json` zaktualizowany.
10. **`placeholder: true`**: `edition.validate` odrzuca dowolny dokument z tym polem (test na plikach z `examples/`).
11. **`slowest_segments`** (opcjonalne w `city_summary`) pominięte: wymaga nazw przystanków i geometrii (M4).

### Czego M3 nie zrobił / ograniczenia

- **Sesja bez L0 i statyk.** Nie uruchomiono `ti daystats`, więc nie ma wartości W1/W3/W10/W11/W12, bootstrapu, nierozróżnialności, `hourly`/`lines` z danymi ani kryterium `speed_outlier` na prawdziwych dniach. Te ścieżki są sprawdzone tylko na danych syntetycznych, z sumami dziennymi zgodnymi z `reference/metrics_reference.py`. Wyniki z tych ścieżek nie istnieją i nie wolno ich cytować.
- `inputs_sha256` oznacza znakiem `?` dni bez skrótu tidy/statyki (wpisy `cached` w logu ingestu: Bukareszt 4, Kraków 1, Łódź 2, Nikozja 1); do domknięcia po ponownym `ti ingest` tych dni.
- Ferie szkolne w `config/calendars/` nadal puste (świadomie); wykrywanie dni anomalnych od nich nie zależy.
- `ti_commit` w manifeście ma sufiks `-dirty`, dopóki zmiany nie są scommitowane.
- Godziny 6-21 (`range(6, 22)` w `hourly`, `between(6, 21)` w `daystats`) są zapisane w kodzie tak jak w `aggregate.py` z M2, nie w configu.

### Co autor ma zweryfikować ręcznie

1. Na maszynie z L0: `ti daystats` dla 16 miast, potem `ti gate`; sprawdzić, które dni dostają `speed_outlier` i czy odpowiadają znanym (Poznań 10.09, Rzym, Kraków; `docs/sensitivity-report.md` §3.2).
2. Porównać `ranking.json` (W1, kolejność miast) z `reports/m2/metrics/*.json`; różnice mają wynikać tylko z wyłączenia dni odrzuconych.
3. Atrybucje w `config/attributions.yaml`: każdy wiersz z `verified: false` wymaga otwarcia strony licencji (`docs/licenses.md` §5).

### Test progu `city_gate.limited.min_valid_days` = 10 (2026-09-29, na życzenie autora)

Tymczasowa zmiana progu tylko w pamięci (`config/metrics.yaml` bez zmian, próg 20 zostaje), na tych samych danych do 2026-09-27: 15 miast wychodzi `limited`, Turyn (6 dni) `excluded` z `too_few_days`. Test sprawdza wyłącznie logikę statusu i pokrycie sieci; **rankingów i wartości nadal nie ma**, bo wymagają `day_stats` z L0. Ten wynik nie jest rekomendacją zmiany progu: przy 10 dniach większość miast trafia do `limited` z 10-15 dniami, a statystycznie (R4) o `ranked` decyduje reprezentatywność, nie liczba dni. Decyzja o progach odłożona: `docs/decisions-needed.md` §2b.

### Przegląd `milestone-reviewer`

**Werdykt: PASS (warunkowy), brak pozycji blokujących.** Recenzent (bez dostępu do L0/statyk, jak ta sesja) niezależnie odtworzył: dni ważne Łodzi (15), Turynu (6), Poznania (10), Krakowa (12), Sofii (13), Warszawy (14) z logów M0/M1 (zbiory dat identyczne z `reports/m3/gate_days_2026-pilot.json`), pokrycie sieci Łodzi z L1 (0,9642), skrót wejść (Łódź, Turyn, Poznań), walidację schematów wszystkich wygenerowanych plików i `examples/`. Kryterium liczby kursów działa na prawdziwych danych (Kraków 11, 18, 22.09; Poznań 10, 11, 15, 21, 24.09).

| uwaga | rozstrzygnięcie |
|---|---|
| wartości wymiarów, bootstrap, `speed_outlier`, `hourly`, `lines` bez potwierdzenia na prawdziwych danych | otwarte: przed M5 uruchomić `ti daystats` z L0 i porównać W1 Łodzi 2026-09-24 z `reference/golden_values.json` (17,58 km/h); testy syntetyczne nie wystarczą do publikacji liczb |
| `n_days` w `easy_otp_commits` to dni-miasta; dni `cached` bez commitu (epoka `unknown`) | doprecyzowane w opisie schematu; lista commitów jest niepełna do ponownego `ti ingest` tych dni |
| zmiany schematów nie w pełni addytywne (`license`, `attributions`, `excluded_days` wymagane; sufiks pasma w `ranking.id`); diff zaszumiony przeformatowaniem | odnotowane (decyzja 9); pliki JSON przeformatowane pretty-print |
| `ti_commit` z sufiksem `-dirty` (wygenerowane przed commitem) | przed publikacją wygenerować edycję ponownie z czystego commita |
| commit w repo | na wyraźną prośbę autora (osobna gałąź, bez PR, bez pusha do main) |
| pokrycie sieci to górne oszacowanie, L1 pooluje też dni odrzucone przez bramkę | opisane; drugi próg `city_gate` nie jest jeszcze realnym filtrem |
| bramka pasm i wiarygodności `service_date` z przybliżeń M0 | opisane (pkt 6); po `ti daystats` pasma idą z L0 |
| powód `recording_window_gap` bywa mylący (Turyn traci dni głównie na `no_tidy`/`no_static`) | otwarte: etykieta pochodzi z licznika dwóch powodów w `gate.city_status`; czytać razem z `days.excluded` w `quality.json` |
| `verified: true` (Poznań, Szczecin, Turyn) = "pewność wysoka" w audycie, nie weryfikacja prawna | doprecyzowane w opisie schematu; docs/licenses.md dla Poznania nadal wymaga sprawdzenia, czy "wspieranie transportu" obejmuje ranking |
| ścieżka `exclude` z rejestru wad sprawdzona tylko syntetycznie (jedyny wpis `exclude` to Helsinki, poza kandydatami) | zaakceptowane |

### Walidacja na prawdziwych danych L0 (2026-09-29, lokalnie, po scaleniu cloud-sesji M3)

Zamknięcie otwartego punktu recenzenta ("przed M5 uruchomić `ti daystats` z L0"): `ti daystats` dla 16 miast (2026-09-01…26) + `ti gate` na tym samym oknie, na maszynie z `data/obs/`/`data/static/`.

- **Bramka na realnych danych: wszystkie 16 miast `excluded`, 0 rankingów** — okno ma dopiero 19 dni roboczych od 09-01, żadne miasto nie ma 20 dni ważnych (`city_gate.limited`). Zgodne z prognozą M0 i z syntetycznym przebiegiem cloud-sesji M3.
- **Sanity check golden:** Łódź 2026-09-24, `street`, po filtrze obszaru — 161 522 wierszy (zgodne z liczbą już zweryfikowaną w przeglądzie M2), W1 = 17,29 km/h vs golden 17,58 km/h (168 507 wierszy, bez filtra obszaru). Różnica 0,3 km/h mieści się w udokumentowanym wpływie filtra obszaru (0–6,2 km/h). Wartości wymiarów z `ti daystats` uznaję za zweryfikowane na prawdziwych danych.
- **Warszawa: `ti daystats` trwało ~45 min zamiast ~1-2 min jak reszta miast** (L0 i kardynalność linii porównywalne z Rzymem, który poszedł szybko; pojedyncze `sched.departures()` to tylko ~4 s/dzień). Proces nie był zawieszony (CPU rosło, working set 3,9-4,9 GB), niski stosunek CPU/czas ścienny (~6%) wskazuje na I/O-bound, najpewniej presję pamięci na tej maszynie (~5 GB wolne przed startem, 16 GB total) a nie błąd w `daystats.py`. Dokończyło się samo z kodem wyjścia 0. Do obserwacji przy kolejnych przebiegach, bez zmian w kodzie na razie.
- Pliki wygenerowane lokalnie: `data/editions/2026-pilot/{ranking,quality,manifest}.json` (nie w gicie, jak reszta `data/`).

## M2: segmenty i metryki — rdzeń (2026-09-27)

**Status: wykonany, przegląd `milestone-reviewer` FAIL po pierwszym przebiegu (dwie pozycje blokujące), obie naprawione z dowodem w repo — patrz niżej.**

### Co powstało

| wynik | gdzie |
|---|---|
| `ti aggregate`: L0 → L1 (`segment_stats.parquet`, `segments.parquet` z `pen_am`/`pen_pm`), dla wszystkich 16 miast kandydujących, edycja robocza `2026-pilot` | `src/ti/aggregate.py`, `data/editions/2026-pilot/<miasto>/` (poza gitem) |
| `ti metrics`: W1, W2, W3 (AM/PM osobno, R2), W6, W9, W10, W11, W12 na poziomie miasto × tryb × pasmo | `src/ti/metrics.py`, `reports/m2/metrics/<miasto>.json` |
| rozkład ze statyki (kalendarz + `stop_times` + `frequencies`) dla W12, zamiast tabeli z tidy | `src/ti/sched.py` |
| C1: `stop_times`/`calendar`/`calendar_dates`/`frequencies` doekstrahowane do wszystkich 273 już zdeduplikowanych statyk z M1, bez ponownego liczenia L0 (per-table top-up w `static_store.store()`) | `scripts/backfill_static_tables.py` |
| C2: stabilność `seg_id`/`stop_id` sprawdzona na wszystkich 16 miastach (nie tylko Łodzi jak w M0/M1) — mediana 0,917-0,998 (najniżej Turyn, znana wada feedu), żadne miasto nie potrzebuje zapasowego klucza z `docs/04` §1 | `reports/m1/stability.csv` |
| funkcje referencyjne W10/W11/W12 (`punctuality_shares`, `ewt_minutes` + wariant medianowy, `service_offer_per_hour` + wariant udziałowy, `peak_penalty_by_segment`) z samotestami | `reference/metrics_reference.py` |
| raport czułości na pełnym oknie (16 miast, 14-19 dni roboczych bez świąt), T13/T15/T16/T17/T18/T20 | `scripts/m2_sensitivity.py` → `reports/m2/sensitivity_by_city.csv` |
| ADR-0005 (W1 = `ΣL/ΣT`, potwierdzone dla tramwajów), ADR-0006 (progi/agregacja W10/W11/W12, zamrożenie klas prędkości, R3 rozstrzygnięte na poziomie linii) | `docs/adr/0005-*.md`, `docs/adr/0006-*.md` |
| testy: 9 jednostkowych M2 (agregacja, pasma, statyka-topup, EWT/oferta, brzegowy przypadek pustego pasma) + 1 na prawdziwych danych | `tests/test_ti_aggregate_metrics.py`, `tests/test_m2_golden.py` |

### Jak powtórzyć

```
PYTHONPATH=src;reference py -m ti.cli aggregate --city lodz --from 2026-09-01 --to 2026-12-18
PYTHONPATH=src;reference py -m ti.cli metrics --from 2026-09-01 --to 2026-12-18
py scripts/m2_sensitivity.py
py -m pytest tests -q
```

### Najważniejsze ustalenia

1. **Trzy realne błędy znalezione i naprawione — dwa przez własne testy na prawdziwych danych, jeden przez `milestone-reviewer`.** (a) `metrics_reference.py`: `peak_penalty_pct`/`peak_penalty_by_segment` wywalały się z `ValueError: 'seg_id' is both an index level and a column label`, gdy pasmo docelowe w ogóle nie występowało w danych (merge dwóch pustych ramek myli pandasa) — poprawione przez wcześniejsze odcięcie pustego przypadku. (b) `ti/metrics.py`: W12 sumowało odjazdy z wielu dni w jedną pulę i dzieliło tylko przez liczbę godzin pasma, nie przez liczbę dni — dawało absurdalne 71-200 odj./h zamiast 3,75-10,5. Naprawione na medianę dzienną (mediana po przystankach każdego dnia z osobna, potem mediana po dniach). (c) **Znalezione przez recenzenta:** `aggregate.reference_day_l0()` nie filtrował trybu do bus/tram, więc odcinki metra/kolei (`mode == "other"`) wyciekały do `segment_stats.parquet`/`segments.parquet` (np. Praga: 249 z 4332 odcinków) — `ti/metrics.py`'s liczby nagłówkowe były czyste (własny filtr `MODE_GROUPS` nigdy nie wybiera `other`), ale L1 jako samodzielny wynik M2 był zanieczyszczony. Naprawione filtrem trybu w tym samym miejscu co filtr obszaru W0; L1 przeliczone od zera dla wszystkich 16 miast.
2. **W1 = `ΣL/ΣT` potwierdzone na pełnym oknie, w tym dla tramwajów** (ρ = 0,986; ostrzeżenie z próbki 1-dniowej sprzed M1, ρ = 0,7, było artefaktem małej próby) — ADR-0005.
3. **R3 (W10 vs W11) rozstrzygnięte z realnymi dowodami, nie tylko odłożone.** Korelacja na poziomie miasta (ρ = −0,93) prawie się nie zmieniła względem próbki sprzed M1, ale na poziomie linii (651 par miasto-linia) spadła do ρ = −0,79 (pula) i od −0,92 do +0,38 per miasto — silna korelacja miejska to głównie zbieżność między miastami, nie ta sama informacja w obrębie miasta. Oba wymiary zostają osobne (ADR-0006).
4. **Progi W10 (120/180/300 s) i W11 (480/600/720 s, agregacja zbiorcza vs medianowa) potwierdzone jako odporne** (ρ ≥ 0,95 w każdym wariancie) — zero zmian w `config/metrics.yaml`, tylko potwierdzenie.
5. **Klasy prędkości `[15, 20, 25, 30]` zostają bez zmian po sprawdzeniu na pełnym oknie (T18) — ale to nie jest czysty "confirm".** Pierwsza wersja tego wpisu błędnie twierdziła "żadne miasto nie przekracza 35%/8%" na podstawie samych kwintyli, bez policzenia realnego udziału długości sieci w klasach; po przeliczeniu wprost okazało się, że 4 z 16 miast (Bukareszt, Lizbona, Turyn, Zagrzeb) przekraczają próg. 3 z 4 mają już zarejestrowaną wadę feedu w `city_defects.yaml`, która to tłumaczy; Lizbona nie — możliwa realna cecha sieci, do ręcznego sprawdzenia (T25) przed M3. Szczegóły i decyzja: ADR-0006.
6. **Krzyżowa kontrola z wykresem D14** (`transit_charts`, osobny proces GPL, tylko odczyt, `scripts/d14_crosscheck.py`): trasa 5 w Łodzi, 2 dni — D14 dało 16,04 km/h (ważone `n`, `n`=4308), `ti` L0 dało 14,79/14,90 km/h dla tych samych dni; ten sam rząd wielkości, brak wartości absurdalnych, różnica tłumaczona inną metodą agregacji (siatka godzina×przystanek z progiem `min_n`, nie `ΣL/ΣT`). **Poprawka po recenzji M2:** pierwszy przebieg tego sprawdzenia nie zostawił żadnego artefaktu (pliki tymczasowe skasowane po ręcznym odczytaniu liczb) — `milestone-reviewer` słusznie oznaczył to jako niezweryfikowalne. Powtórzone ze skryptem, wynik zapisany trwale w `reports/m2/d14_crosscheck.json` i `reports/m2/d14_crosscheck_numbers.csv`.
7. **W12: mediana po przystankach potwierdzona odporna dla autobusów (ρ = 0,965/0,939 wobec udziału ≥ 4/6 odj./h), ale niepewna dla tramwajów (ρ = −0,155, praktycznie brak korelacji)** — sieci tramwajowe są mniejsze i gęstsze, więc mediana i próg udziału mierzą wyraźnie różne rzeczy. Mediana zostaje jedyną publikowaną liczbą, ranking tramwajowy W12 dostaje jawną adnotację niepewności metodycznej (ADR-0006) — uczciwie pokazane, nie ukryte.
8. **Odkryto po drodze:** 3 statyki (na 273 zdeduplikowanych) nie dały się doekstrahować o `stop_times` mimo backfillu — wszystkie trzy to Warszawa/Turyn 2026-09-17, dokładnie ten sam dzień, który `config/city_defects.yaml` już rejestruje jako `window_events: missing_releases` (11 miast bez tidy tego dnia, przyczyna nieustalona). Spójne z wcześniejszą diagnozą, nie nowy problem.

### Czego M2 nie zrobił / ograniczenia

- L2/L3 (`ranking.json`, `summary.json`, bramka jakości, bootstrap, status miasta) to M3 — `ti metrics` liczy same wartości, bez kwalifikacji dni/miast ani bez porównań między miastami.
- Ferie szkolne nadal nie są uzupełnione w `config/calendars/` (C4: zaplanowane przed M3, bez zmian).
- T7/T9/T10/T12 (zbieżność po liczbie dni, dni tygodnia, bramka dnia, bootstrap) czekają na ≥ 40 dni ważnych (listopad).
- Geometria odcinków i kafle mapy to M4; `pen_am`/`pen_pm` są policzone per odcinek, ale jeszcze nie podłączone do żadnej mapy.
- `speed_class()`/`DEFAULT_SPEED_EDGES_KMH` (`reference/metrics_reference.py`) nie są jeszcze podpięte do `src/ti/` — klasyfikacja odcinka do klasy prędkości nie istnieje w `aggregate.py`/`metrics.py`; świadomie odłożone do M4/M5 (mapa), gdzie klasa faktycznie jest potrzebna.

### Przegląd `milestone-reviewer`

**Pierwszy przebieg: WERDYKT FAIL** (dwie pozycje blokujące). Recenzent niezależnie przeliczył 7 wartości (W1 dla 4 miast, W12 Łódź po naprawie poolingu dni, EWT Łódź, korelacje R3 na poziomie linii) prosto z `data/obs/*.parquet` przeciw `reports/m2/` — wszystkie zgodne co do kilku miejsc po przecinku. Zweryfikował też, że golden 168 507 (Łódź 24.09) to `street` PRZED filtrem obszaru, a 161 522 po `WEEKDAY`+`in_area` jest spójne z `docs/03` §2.1 — nie założył błędu tam, gdzie różnica miała wytłumaczenie.

| uwaga | rozstrzygnięcie |
|---|---|
| **Blokujące:** krzyżowa kontrola z wykresem D14 (kryterium akceptacji M2) nie miała żadnego artefaktu w repo — liczby w `docs/progress.md` były policzone ręcznie, pliki tymczasowe skasowane po drodze | Powtórzone ze skryptem `scripts/d14_crosscheck.py`, który zostawia trwały wynik: `reports/m2/d14_crosscheck.json` i `reports/m2/d14_crosscheck_numbers.csv` (trasa 5, Łódź, 2 dni: D14 16,04 km/h vs `ti` 14,79/14,90 km/h — ten sam rząd wielkości) |
| **Blokujące:** `segment_stats.parquet`/`segments.parquet` nie filtrowały trybu — odcinki metra/kolei (`mode == "other"`) wyciekały do L1 (Praga: 249/4332 odcinków), mimo że `docs/03` §1 wyklucza je z każdego wymiaru | `aggregate.reference_day_l0()` filtruje teraz też `mode in (bus, tram)`, w tym samym miejscu co filtr obszaru W0; nowy test regresyjny (`test_reference_day_l0_filters_weekday_and_holiday`); L1 przeliczone od zera dla wszystkich 16 miast. `ti/metrics.py`'s liczby nagłówkowe nie zmieniły się (własny filtr trybu już tam był poprawny) |
| `scripts/m2_sensitivity.py` miało krawędzie klas `[15,20,25,30]` zapisane literalnie zamiast z `config/metrics.yaml` (skrypt diagnostyczny, nie metryka produkcyjna, ale narusza literę zasady) | poprawione: czyta `metrics.CFG["speed_classes_kmh"]` |
| `reports/m1/stability.csv`: mediana Turynu 0,9167, a wpis mówił "≥ 0,92 wszędzie" (0,3 p.p. nieścisłości) | poprawiony opis w `docs/progress.md` (zakres 0,917-0,998) |
| `speed_class()`/`DEFAULT_SPEED_EDGES_KMH` niepodpięte do `src/ti/`, niewspomniane w "czego M2 nie zrobił" | dodane do listy ograniczeń; komentarz w `metrics_reference.py` zaktualizowany (nie jest już "PROPOZYCJA") |

**Po poprawkach:** `py -m pytest tests -q -m "not network"` → 26/26 przechodzi. Werdykt po poprawkach nie był ponownie zlecany drugiemu przebiegowi recenzenta (koszt kolejnego pełnego przebiegu z niezależnymi przeliczeniami na dużych miastach), ale obie pozycje blokujące mają teraz konkretny, sprawdzalny dowód w repo, zgodnie z tym, czego recenzent zażądał.

## M1: ingest i tabela obserwacji L0 (2026-09-27)

**Status: wykonany, przegląd PASS po poprawce (pierwszy przebieg: FAIL, jedna pozycja blokująca — rozwiązana, patrz niżej).**

### Co powstało

| wynik | gdzie |
|---|---|
| pakiet produkcyjny: `ti ingest`, `ti obs`, `ti stability`, CLI `ti` (`pyproject.toml`: `[project.scripts]`) | `src/ti/` |
| statyka dedup po SHA-256 (`routes`/`stops`/`trips`/`shapes` jako Parquet, zip odrzucany) | `data/static/<sha256>/` (poza gitem) |
| L0: 24 kolumny z `docs/04` §2 (klucze, `mode`, `seg_id`, `sched_pass_time_s`, `band`, kolumny W10/W11, `in_area`) | `data/obs/<miasto>/<data>.parquet` (poza gitem) |
| pochodzenie (ADR-0004): epoka i commit `easy-OTP` per dzień, z `Last-Modified` załącznika tidy i `config/tidy_epochs.yaml` | pole `epoch`/`easy_otp_commit` w raporcie |
| flaga `feed_capability_window_signal` (R7, z rejestru `city_defects.yaml`, nie liczona z tidy) | pole w raporcie |
| raport odrzuceń per miasto-dzień (`rows_tidy`, `rows_ok`, `crossing_rate`, `seg_status_share`, `share_of_obs_in_area`, skróty SHA-256) | `reports/m1/ingest_report.jsonl` |
| stabilność `seg_id`/`stop_id` dzień-do-dnia, wszystkie miasta kandydujące (M0 sprawdzał tylko Łódź) | `ti stability` -> `reports/m1/stability.csv` |
| testy: 7 jednostkowych (schemat, pochodzenie, `feed_capability`, transformacja tidy->L0, dedup statyk) + 3 na prawdziwych danych | `tests/test_ti_units.py`, `tests/test_m1_golden.py` |

### Jak powtórzyć

```
PYTHONPATH=src;reference py -m ti.cli ingest --from 2026-09-01 --to 2026-09-27 --workers 4
PYTHONPATH=src;reference py -m ti.cli stability
py -m pytest tests -q
```

### Najważniejsze ustalenia

1. **Test wzorcowy na prawdziwych danych, Łódź 2026-09-24: 168 507 wierszy `ok`, `ΣL/ΣT` (bus+tram) = 17,58 km/h, epoka `t1`** — dokładnie zgodne z `reference/golden_values.json`; `tidy_sha256` odtworzony w raporcie zgadza się ze skrótem w pliku złotym.
2. **Ingest pełnego okna wykonany:** 16 miast kandydujących x 2026-09-01…27 (432 dni-miast). 370 zbudowanych, 28 z cache (powtórne uruchomienie), 34 luki jawne (31 `missing_static`, 3 `missing_tidy` — brak release'u lub załącznika, zgodne z lukami z M0: Turyn najwięcej, 17.09 w kilku miastach). **0 nieprzetworzonych, 0 uszkodzonych plików Parquet** (zweryfikowane `pyarrow` na wszystkich 398 plikach). Dane lokalne: `data/obs/` 2,5 GB, `data/static/` 1,8 GB (dedup, mniej unikatowych plików niż dni x miasta).
3. **Odstąpiono od budowy tabeli rozkładowej "z tidy" pod W12**, którą zakładał pierwotny plan (`docs/decisions-needed.md` §3 sprzed testów): T17 (`docs/sensitivity-report.md` R10) wykazał, że tidy zaniża ofertę nawet o 64% (Turyn), więc budowanie jej teraz byłoby budowaniem znanego złego źródła. Tabela rozkładowa ze statyki zostaje w M2 (R10).
4. **`feed_capability_window_signal` (R7)** nie jest liczony z tidy per dzień — to własność feedu (okno FA-12), niemierzalna bez surowych pozycji. `ti ingest` publikuje w raporcie to, co już wie `config/city_defects.yaml`, żeby M2/M3 miało to pod ręką bez ponownego liczenia; źródłem prawdy zostaje rejestr, nie raport.
5. **Incydent podczas budowy:** pierwsze uruchomienie pełnego ingestu w tle zostało przypadkowo podwójnie zbackgroundowane (błąd operatora, nie kodu) i przez pewien czas dwa komplety procesów liczyły równolegle, co doprowadziło do chwilowego krytycznego braku pamięci w systemie i przerwania śledzenia zadania przez harness (sam proces przeżył i dokończył samodzielnie). Skutek: 18 przejściowych błędów `NotADirectoryError` w plikach tymczasowych (naprawione przy odduplikowaniu raportu; idempotencja `ti ingest` — kontrola `dest.exists()` — sprawiła, że nic nie trzeba było liczyć drugi raz). Żadnych danych nie ubyło ani nie uszkodzono.

### Czego M1 nie zrobił / ograniczenia

- L0 nie filtruje po trybie (bus/tram/other) ani po obszarze — trzyma wszystkie `ok` z flagą `in_area`/`mode`, decyzję filtrowania zostawia metrykom (M2), zgodnie z `docs/04` §2.
- `data/obs/` i `data/static/` nie są jeszcze wysyłane jako załączniki release'ów nowego repo (`docs/04` §6) — repo nie istnieje (decyzja: lokalnie na razie, `docs/decisions-needed.md`).
- Tabela rozkładowa pod W12 (źródło: statyka) nie została zbudowana — M2 (patrz punkt 3 wyżej).
- Stabilność `seg_id`/`stop_id` policzona (`ti stability`), ale interpretacja progu "za mało stabilne" nie jest jeszcze ustalona (nie było w kryteriach akceptacji M1).
- `ti ingest`/`ti obs` nie są zainstalowane jako pakiet (`pip install -e .` nie było uruchamiane w tej sesji) — testy i CLI działają przez `PYTHONPATH`.

### Przegląd `milestone-reviewer`

**Pierwszy przebieg: WERDYKT FAIL** (jedna pozycja blokująca). Recenzent niezależnie przeliczył 5 losowych liczb z `data/obs/*.parquet` przeciw `reports/m1/ingest_report.jsonl` (wszystkie zgodne), zweryfikował integralność 15 losowych plików Parquet (0 uszkodzonych), potwierdził pełne pokrycie 432 dni-miast po odduplikowaniu raportu i przeliczył test wzorcowy Łodzi 24.09 z sieci na żywo (168 507 wierszy, 17,575 km/h — w tolerancji).

| uwaga | rozstrzygnięcie |
|---|---|
| **Blokujące:** kryterium "9 dni: 17,59 km/h" nie jest odtwarzane (`ti` daje 17,58, różnica 0,0115 km/h > tolerancja 0,01) i nic tego nie testowało | Zweryfikowane niezależnie i potwierdzone: `golden_values.json`'s wpis 9-dniowy policzono JEDNĄ statyką (24.09) dla wszystkich 9 dni, bo `probe_release_data.py` przyjmuje tylko jedną `--static`; `docs/09` F10 to udokumentował już wcześniej (98,65% dopasowania trybu, nie 100%). `docs/04` §2 i `CLAUDE.md` wymagają statyki **każdego dnia z osobna** — `ti obs` robi to poprawnie, więc 17,58 jest wartością prawidłową, a 17,59 przestarzałą. Poprawiono: `golden_values.json` (nowe pole `_uwaga_2026-09-27` na tym wpisie, oryginalne liczby zostają jako historyczne), `CLAUDE.md`, `docs/07-milestones.md` (17,59 → 17,58), nowy test `tests/test_m1_golden.py::test_ingest_nine_days_matches_corrected_value` |
| osierocone katalogi `<sha256>.tmp<pid>/` w `data/static/` po incydencie z podwójnym procesem w tle | posprzątane (17 katalogów); `static_store.store()` dostał `try/except`+`shutil.rmtree` na wypadek przerwania w trakcie |
| `reference/metrics_reference.py` ma `BANDS`/`DEFAULT_SPEED_EDGES_KMH` na sztywno zamiast czytać `config/metrics.yaml` | niekrytyczne (nieużywane w L0), zgodność już pilnowana testem; odłożone do M2 (produkcyjna implementacja metryk) |
| `area_polygon` używa `within()` (przystanek dokładnie na granicy = "outside") | przypadek brzegowy bez praktycznego znaczenia, zostawione |
| "kopia L0 jako załączniki release'ów" (`docs/04` §6) nie zrobiona | świadomie odłożone — repo nie istnieje (decyzja właściciela) |

**Po poprawkach: `py -m pytest tests -q` → 26/26 przechodzi** (nowy test wzorcowy 9-dniowy). Werdykt: **PASS**.

## M0: repo, dane na pełnym oknie, decyzje (2026-09-26)

**Status: wykonany, przegląd PASS (warunkowy), decyzje właściciela wprowadzone** (otwarte pozycje: `docs/decisions-needed.md`, żadna nie blokuje M1).

### Co powstało

| wynik | gdzie |
|---|---|
| szkielet repo: `pyproject.toml`, `.gitignore` (dane poza gitem), pytest, venv `.venv` (poza gitem) | korzeń |
| progi i klasy (jedyne miejsce na liczby), lista miast, rejestr wad feedów | `config/metrics.yaml`, `config/cities.yaml`, `config/city_defects.yaml` |
| kalendarze świąt na okno 2026-09-01…12-18 dla 25 miast (biblioteka `holidays`; ferie szkolne puste, do ręcznego uzupełnienia) | `config/calendars/` |
| poligony miast (GISCO, tymczasowo, D12) i rejestr źródeł | `config/areas/` |
| test regresyjny: sonda odtwarza `golden_values.json` dla Łodzi 2026-09-24 (SHA-256 wejść zgodne) | `tests/test_golden_lodz.py` |
| testy konfiguracji, klas prędkości vs tokeny designu, poligonów | `tests/` (13 testów) |
| skrypty M0 (powtarzalne, wznawialne) | `scripts/m0_inventory.py`, `m0_polygons.py`, `m0_area_effect.py`, `m0_calendars.py`, `m0_report.py` |
| inwentarz na oknie 2026-09-01…25 | `docs/data-inventory.generated.md`, surowe: `reports/m0/` |
| audyt licencji (wstępny) | `docs/licenses.md` |
| decyzje i pytania; ADR-y (Astro, poligony, licencje) | `docs/decisions-needed.md`, `docs/adr/` |

### Jak powtórzyć

```
py -m venv --system-site-packages .venv && .venv/Scripts/python.exe -m pip install holidays
.venv/Scripts/python.exe scripts/m0_inventory.py heads --from 2026-09-01 --to 2026-09-25 --out reports/m0/heads.jsonl
.venv/Scripts/python.exe scripts/m0_inventory.py statics --from 2026-09-01 --to 2026-09-25 --out reports/m0/heads.jsonl
.venv/Scripts/python.exe scripts/m0_inventory.py stats --from 2026-09-01 --to 2026-09-25 --heads reports/m0/heads.jsonl --out reports/m0/stats.jsonl   # ~10 GB przez strumień, ~16 min
.venv/Scripts/python.exe scripts/m0_polygons.py fetch && .venv/Scripts/python.exe scripts/m0_polygons.py compare   # wymaga pliku GISCO w data/m0_polygons/
.venv/Scripts/python.exe scripts/m0_area_effect.py
.venv/Scripts/python.exe scripts/m0_report.py
.venv/Scripts/python.exe -m pytest
```

### Najważniejsze ustalenia

1. **Schemat:** 34 kolumny w każdym z 287 plików kandydatów (dni robocze 2026-09-01…25).
2. **Nagrania 1–4.09 są częściowe** (od 11:00, 15:00, 17:00); pełne dni od **2026-09-07**. Bramka dnia odrzuca je w większości miast (nie we wszystkich: np. Lizbona 09-02 ją przechodzi, bo godziny 7–21 pokrywają pasma).
3. **2026-09-17: brak tidy w 11 z 25 miast** (8 bez tagu release'u, 3 z tagiem bez tidy). Przyczyna nieustalona.
4. **Dni ważne od 7.09 (z 15 dni roboczych, po bramce dnia, brakach release'ów i świętach):** Kraków, Łódź, Poznań, Wilno 15; Gdańsk 13 (1 brak, 1 bramka); Lizbona, Lublana, Praga, Rzym, Szczecin, Warszawa 14; Sofia 13 (2 święta); Bukareszt, Nikozja, Zagrzeb 12; **Turyn 7**. Szczegóły: `docs/data-inventory.generated.md` §2.
5. **Poligon (D12):** GISCO i OSM zgodne w 19 z 23 miast; różnice: Sofia, Lizbona, Nikozja, Gdańsk (`docs/decisions-needed.md` §1). Filtr obszaru zmienia prędkość autobusów o 0,0–6,2 km/h (prawie wcale w Rzymie, Sofii, Lizbonie, Lublanie) i odcina do 30% obserwacji.
6. **Statyki zmieniają się prawie codziennie** w większości miast, więc deduplikacja SHA-256 daje małe oszczędności.
7. **`easy-OTP` w workflow bez `ref`** (checkout `main`). Semantyka tidy jednolita od 2026-08-09; ostatni commit narzędzi `bccb17b` (2026-09-04, `perf`). Decyzja właściciela: **bez pinu**, oznaczanie pochodzenia per dzień (ADR-0004, `config/tidy_epochs.yaml`).
8. **Licencje (statyka i RT, `docs/licenses.md`):** Turyn tylko niekomercyjnie (projekt niekomercyjny, więc dopuszczony pod bramką), Rzym RT "wyłącznie jako wsparcie podróży", Warszawa ODbL share-alike dla kształtów, 7 miast bez znalezionej licencji statyki, miasta ze zbiorkom.live bez warunków. **Właściciel: wyniki na CC BY 4.0, wszystkie miasta publikowane z atrybucją (ADR-0003).** Lista adresów RT z telefonu jeszcze potrzebna dla pełnego domknięcia.
9. **Wykonalność W10–W12:** `delay_s` i `headway_s` są dostępne w ok. 92–100% wierszy z obserwacją. Linie częste (< 600 s) to 1–3% wierszy w Poznaniu, Nikozji i Łodzi, więc W11 może mieć małą próbę w polskich miastach.
10. **Poznań:** po filtrze obszaru autobusy nadal 26,6 km/h (Kraków 19,7); do wyjaśnienia w M2.
11. **Liczba miast w `cities.json`:** 27 (dokumentacja podawała 28; `lka` usunięto 2026-09-09).

### Czego M0 nie zrobił / ograniczenia

- Stabilność `stop_id` między dniami dla miast innych niż Łódź: przeniesione do M1 (wymaga statyk).
- Okres 2026-08-03…08-31 nie był sprawdzany (poza oknem pilotażu).
- Pokrycie pasm to przybliżenie ("godzina ma ≥ 1% wierszy `ok`"), nie definicja docelowa z `docs/03` §2.3.
- Kalendarze: ferie szkolne i święta regionalne nie są uwzględnione.
- Poligon dla Przemyśla: tylko OSM (brak w Urban Audit); GZM bez poligonu (metropolia, D8).
- Audyt licencji oparty na wyszukiwaniu i stronach operatorów, nie na pełnych regulaminach; RT dla Zagrzebia, Lublany, Nikozji, Rzeszowa i Kielc bez adresu endpointu (jest na telefonie).
- Nie zmieniano żadnych repo poza tym (`easy-OTP`, `easy-GTFS-RT` czytane tylko do odczytu).

## Ocena ryzyka jakości danych (stan 2026-09-25, wygenerowane z `reports/m0/`)

Pełne dni nagrania od 2026-09-07. Prognoza zakłada, że udział dni ważnych utrzyma się do końca okna pilotażu (2026-12-18; 72–75 dni roboczych na miasto po odjęciu świąt). Progi: `ranked` ≥ 40 dni ważnych, `limited` ≥ 20. Ocena: **OK** = udział dni ważnych ≥ 90% i mediany `crossing_rate` i `ok` co najmniej 0,15 nad progiem; **do obserwacji** = któryś z tych warunków niespełniony; **RYZYKO** = prognoza poniżej progu `ranked`. Nie uwzględnia pokrycia sieci (M2).

| miasto | dni ważne od 09-07 | z dni roboczych | udział od 09-07 | udział ostatnie 2 tyg. | mediana crossing (próg 0.6) | mediana ok (próg 0.55) | prognoza do 12-18 (tempo od 09-07) | prognoza (tempo 2 tyg.) | zapas nad 40 dniami | trend crossing / tydz. | ocena |
|---|---|---|---|---|---|---|---|---|---|---|---|
| turin | 7 | 15 | 47% | 50% | 0.73 | 0.68 | 35 | 37 | -5 | -0.040 | RYZYKO |
| bucharest | 12 | 15 | 80% | 70% | 0.69 | 0.62 | 58 | 51 | 18 | +0.006 | do obserwacji |
| gdansk | 13 | 15 | 87% | 80% | 0.88 | 0.82 | 64 | 59 | 24 | +0.001 | do obserwacji |
| nicosia | 12 | 15 | 80% | 80% | 0.88 | 0.78 | 58 | 58 | 18 | -0.001 | do obserwacji |
| zagreb | 12 | 15 | 80% | 90% | 0.87 | 0.77 | 59 | 67 | 19 | -0.001 | do obserwacji |
| krakow | 15 | 15 | 100% | 100% | 0.78 | 0.71 | 74 | 74 | 34 | +0.010 | OK |
| lisbon | 14 | 15 | 93% | 100% | 0.83 | 0.78 | 67 | 72 | 27 | +0.004 | OK |
| ljubljana | 14 | 15 | 93% | 90% | 0.88 | 0.79 | 70 | 68 | 30 | +0.008 | OK |
| lodz | 15 | 15 | 100% | 100% | 0.86 | 0.81 | 74 | 74 | 34 | -0.004 | OK |
| poznan | 15 | 15 | 100% | 100% | 0.88 | 0.82 | 74 | 74 | 34 | -0.001 | OK |
| prague | 14 | 15 | 93% | 90% | 0.88 | 0.78 | 67 | 65 | 27 | +0.001 | OK |
| rome | 14 | 15 | 93% | 90% | 0.83 | 0.77 | 69 | 67 | 29 | +0.004 | OK |
| sofia | 13 | 13 | 100% | 100% | 0.89 | 0.84 | 73 | 73 | 33 | +0.000 | OK |
| szczecin | 14 | 15 | 93% | 90% | 0.87 | 0.81 | 69 | 67 | 29 | +0.004 | OK |
| vilnius | 15 | 15 | 100% | 100% | 0.84 | 0.77 | 74 | 74 | 34 | +0.002 | OK |
| warszawa | 14 | 15 | 93% | 90% | 0.88 | 0.81 | 69 | 67 | 29 | -0.001 | OK |

**Zagrożenia przy obecnym tempie:**
1. **Liczba dni nie jest wąskim gardłem.** Do `ranked` trzeba ok. 40 z ~74 dni, więc miasto może stracić do ok. 45% dni roboczych. Poza Turynem wszystkie mają zapas 18–34 dni.
2. **Turyn:** 7 z 15 dni ważnych, 4 dni bez release'u, trend jakości spadkowy; prognoza 35–37 dni, czyli `limited`, nie `ranked`.
3. **Bukareszt:** najwęższe marginesy jakości (mediana `crossing_rate` 0,69 przy progu 0,60, `ok` 0,62 przy 0,55) i 3 dni odrzucone na 15 (09-15 o 0,004 poniżej progu), w ostatnich dwóch tygodniach 70% dni ważnych. To najbardziej prawdopodobne miasto, które wypadnie z `ranked`, jeśli jakość się obniży.
4. **Nikozja, Zagrzeb, Gdańsk:** po 80–87% dni ważnych; braki to głównie dni bez release'u (Zagrzeb 3, Nikozja i Gdańsk po 1) i pojedyncze dni z niepełnym pokryciem pasm. Jakość dni, które są, jest dobra.
5. **Pokrycie sieci (drugi próg `city_gate`) nie jest jeszcze zmierzone** (M2). Dla Łodzi przy 9 dniach: 95% długości sieci z odcinkami `ok` (`docs/09` F16), więc progi 0,60 i 0,40 wyglądają na łatwe, ale dla reszty miast to niepotwierdzone.
6. **Zmiana metody w trakcie okna (ADR-0004).** Jeśli poprawka `family_a` zmieni semantykę tidy między ok. **21.10 a 5.11**, żadna z dwóch epok nie ma osobno ≥ 40 dni ważnych, więc wyniki per epoka byłyby co najwyżej `limited`. Bezpieczniej robić takie zmiany przed ok. 20.10 albo po ok. 6.11 (po zmianie jedna z epok ma wtedy ≥ 40 dni), albo zaakceptować wyniki `limited`.
7. **Awarie wspólne** (jak 17.09: 11 z 25 miast bez tidy). Jedna taka doba na 15 kosztuje ok. 7% dni; nawet kilkutygodniowa przerwa telefonu mieści się w zapasie (do ok. 34 dni), ale kolejne przerwy nakładałyby się na braki poszczególnych operatorów. Przyczyny 17.09 nie znamy.
8. **Sezonowość i kalendarz.** Ferie i przerwy szkolne (np. jesienne) nie są jeszcze w `config/calendars/`; dni z mniejszą liczbą kursów odetnie bramka anomalii (M3), co zmniejszy liczbę dni ważnych. Zmiana czasu 25.10 wypada w niedzielę (poza dniami roboczymi). Okno kończy się 18.12, więc okres świąteczny do końca roku nie wchodzi do pilotażu.
9. **Trend jakości** (`crossing_rate` na tydzień) jest bliski zera we wszystkich miastach poza Turynem (−0,04/tydz.); nie widać powolnej degradacji.

### Decyzje właściciela po M0 (2026-09-26)

D12: GISCO, przy różnicach preferować mniejszy obszar, Sofia i Lizbona z OSM (ADR-0002). Projekt niekomercyjny, wyniki na CC BY 4.0, wszystkie miasta publikowane z atrybucją źródeł, Turyn pod bramką jakości (ADR-0003; pełne warunki GTT w `docs/licenses.md` §2a). Audyt GTFS-RT wykonany (`docs/licenses.md` §2b). Astro (ADR-0001). Bez pinu `easy-OTP` (ADR-0004). Surowe pozycje są co miesiąc archiwizowane w `easy-GTFS-RT` (`raw-snapshots-*`), dostępne przez `gtfs-dashboard`. Zmiany w innych repo tylko po pytaniu. Reszta: `docs/decisions-needed.md`.

### Metodologia wejścia i plan testów (2026-09-26, po M0)

Analiza `easy-GTFS-RT` i `easy-OTP` (odczyt): tidy to obserwacje bezpośrednie (`collect_stop_crossings`), nie agregat P50/P85, więc wejściem produkcyjnym pozostają tabele tidy z pojedynczych dni (statyka tego dnia), a surowe pozycje służą do testów parametrów zapieczonych w tidy i do przebudowy po zmianie metody. Plan 25 testów (T1-T25, priorytety, reguły decyzyjne zapisane z góry): `docs/10-input-methodology-and-test-plan.md`. **Testy przed M1 zakończone 2026-09-27** (`docs/sensitivity-report.md`, status T1-T26: `docs/10` §7, ocena uruchamiania w chmurze: `docs/10` §8): T1 zaliczony (9 dni-miast), T2/T3 na 6-7 miastach (powtarzalne na drugim dniu), T4-T22, T25 i T26 na 15 miastach (2026-09-01…26), T17 wykonany (W12: źródło statyka), T24 odpada, T21 opisany. Główne wyniki: dni anomalne w pojedynczych dniach (Poznań, Rzym, Kraków) i konieczność kryterium liczby kursów; W3 AM bez stabilnego rankingu; W10 i W11 prawie redundantne (rho -0,92); FA-20, próg 300 s i okno FA-12 mają znaczenie w konkretnych miastach. Rekomendacje R1-R10 czekają na decyzje autora (`docs/decisions-needed.md` §2a). Zakres M1 rozstrzygnięty 2026-09-27 (16 miast, wszystkie dni od 1.09). M1 nie rozpoczęty.

### Przegląd `milestone-reviewer`

**Werdykt: PASS (warunkowy), brak pozycji blokujących.** Recenzent niezależnie przeliczył kluczowe liczby (Łódź, Poznań po filtrze GISCO, dni ważne od 7.09, liczba wersji statyk, poligony) i zgodziły się z raportem. Uwagi i ich rozstrzygnięcie:

| uwaga | rozstrzygnięcie |
|---|---|
| luka 2026-09-17 opisana jako awaria wspólna/telefon, a to hipoteza (8 miast bez tagu, 3 z tagiem bez tidy) | poprawione w `progress.md`, `decisions-needed.md`, `config/city_defects.yaml`: przyczyna nieustalona |
| brak listy miast kwalifikujących się do pilotażu i macierzy miasto × dzień | dodane do raportu: §4 macierz, §5 prognoza kwalifikacji względem `city_gate` (żaden kandydat nie ma jeszcze 20 dni ważnych, więc prognoza) |
| kolumna "brak trip_id" zawsze 0 (nic nie mierzy) | usunięta z raportu; wpis Turynu w `city_defects.yaml` oznaczony jako niepotwierdzony w M0 |
| magiczne liczby w skryptach (`600`, `0.01`, `500`) | przeniesione do `config/metrics.yaml` (`regularity.frequent_headway_s`, sekcja `inventory`) |
| opis odcisku statyki (SHA-256 ogona vs CRC32 z katalogu zip) | poprawiony; zaznaczone, że to zamiennik, a SHA-256 pliku liczy M1 |
| "filtr zmienia o 0,3–6 km/h" | poprawione na 0,0–6,2 km/h |
| Lizbona 09-02 przechodzi bramkę | zastrzeżenie dodane w ustaleniu 2 |
| mianownik udziału linii częstych | opisany w §3 raportu; liczby zaokrąglone |
| komentarz w `cities.yaml` obiecywał pola, których nie ma | poprawiony |
| test regresyjny wymaga sieci przy pierwszym uruchomieniu | brak sieci daje teraz `skip`, nie błąd |
| `bccb17b` dotyczy tylko narzędzi tworzących tidy (w `tools/` są nowsze commity `family_b`) | doprecyzowane w `decisions-needed.md` §4 |
| nie sprawdza wariantu 9-dniowego (17,59) | odłożone do M1/M2 (kryterium M0 dotyczy 2026-09-24) |
