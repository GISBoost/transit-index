# ADR-0008: Korekty wymiarów jakości, bramki dnia i zakresu edycji pilotażowej

Status: przyjęta 2026-12-04 (decyzja autora po przeglądzie krytycznym wymiarów). Zastępuje część ADR-0006 (zakres W10, wartość publikowana W12). Implementacja: `docs/07` (M3b). Do czasu implementacji kod liczy wersję sprzed tej decyzji. Nowe klucze `config/metrics.yaml` są oznaczone „not read yet”.

## Kontekst

Pierwsza bramka na pełnym oknie (2026-09-01…12-02, run 47403889903) dała 14 miast `ranked`. Przegląd wymiarów przed serwisem wykazał trzy rodzaje problemów:

1. **Wymiary mierzą częściowo to samo.** W10 jest liczone na wszystkich liniach, także częstych, gdzie pasażer nie korzysta z rozkładu. Stąd ρ = −0,93 z W11 na poziomie miasta.
2. **Wartości trudne do odczytania przez mieszkańca.** W12 to mediana po przystankach, niepewna dla tramwajów (ρ = −0,155). W3 podaje tylko procent, bez skali.
3. **Brak wymiaru przewidywalności.** Mieszkańca obchodzi, ile zapasu czasu musi brać.

Bramka przepuszczała dni ze statyką, która w danym dniu jeszcze nie obowiązywała (Poznań, `docs/progress.md`).

## Decyzje

Wskaźnika złożonego nadal nie ma (D11). Każdy wymiar ma własny ranking, `n` i status.

| # | element | decyzja |
|---|---|---|
| 1 | W1 prędkość | Wartość rankingowa bez zmian (`ΣL/ΣT`). Obok W1 w klasach rozstawu przystanków (długość odcinka `< 300`, `300–500`, `≥ 500` m; `stop_spacing_classes_m`), tylko informacyjnie i bez modelu korygującego. Na stronie wprost: „waga = pojazdo-kilometry, nie pasażerowie”. |
| 2 | W3 kara szczytu | Wartość rankingowa bez zmian (%). Dochodzą dwie wartości informacyjne, bez rankingu, bo rosną z wielkością sieci. **Pojazdogodziny stracone** na dzień roboczy: `Σ(T − L/v_ref)` po tych samych sparowanych odcinkach co W3. **Równoważnik floty**: pojazdogodziny stracone ÷ długość pasma w godzinach, czyli ile pojazdów więcej trzeba wystawić w szczycie. |
| 3 | W10 punktualność | **Tylko obsługa rzadka:** `sched_headway_s > 600` albo brak rozkładowego odstępu (`punctuality_scope.min_sched_headway_s`). Obsługa częsta należy do W11. Progi „o czasie” bez zmian. Wartości nieporównywalne z M2 (nowa `method_version`). Miasta z małą liczbą linii rzadkich w obszarze dostaną status wymiaru `limited` z `dimension_gate`. |
| 4 | W11 regularność | Bez zmian w liczeniu. Podpis językiem pasażera: „czekasz średnio X min dłużej, niż obiecuje rozkład”. |
| 5 | W12 oferta | **Nowa wartość publikowana:** udział mieszkańców obszaru miasta mieszkających w promieniu 400 m (w linii prostej) od przystanku z ≥ 6 rozkładowymi odjazdami na godzinę w paśmie `midday` (oba kierunki, statyka tego samego dnia), mediana po dniach; osobno tramwaj, autobus, łącznie (`service_coverage`). Siatka ludności: **propozycja GHSL GHS-POP 100 m** (JRC, licencja do potwierdzenia przy implementacji). Siatka 1 km (spis 2021) jest za gruba dla promienia 400 m. Dotychczasowa mediana po przystankach zostaje w `summary.json` jako informacja, bez rankingu. |
| 6 | W7 przewidywalność | **Szósty wymiar, status: propozycja.** Wartość: mediana ważona długością z `P85(T)/P50(T)` po komórkach odcinek × pasmo (`predictability`), mniej = lepiej. Warunek publikacji: test tłumienia przez FA-18 (`docs/12`): ranking W7 z TI vs estymator z surowego GPS na 4 miastach ze `scripts/verify_family_a/`. Jeśli ρ ≥ 0,9, wymiar wchodzi do rankingu. Jeśli nie, zostaje tylko informacją na stronie miasta. |
| 7 | bramka dnia | Nowe kryterium `static_not_valid`: dzień nieważny, gdy statyka zapisana dla dnia D ma < 1 kurs aktywny w D wg `calendar`/`calendar_dates` (`day_gate.min_active_static_trips`). Poprawka w easy-GTFS-RT (zachować poprzednią statykę, gdy nowa ma `feed_start_date` > D) jest osobną, opcjonalną pracą w tamtym repo. |
| 8 | Nikozja | Wykluczona z rankingu pilotażu (`city_defects.yaml`, `reconstruction_bias`): FA-18 podnosi poziom prędkości o 5,9% (inne miasta 0,1–2,2%). |
| 9 | okno edycji | 2026-09-01…12-18, zamknięte. Po ostatnim przebiegu `method_version` = `ti-1.0` (zamrożone). |
| 10 | tydzień jak plan lekcji | Nowa wizualizacja na stronie miasta (`docs/03` §4.6), informacyjna, bez rankingu. |
| 11 | treści strony miasta | Przyjęte z przeglądu: przyrost opóźnienia na km per linia z miejscem, gdzie rośnie (narracja „gdzie miasto zabiera czas”, nie „zły przewoźnik”); najwolniejsze ulice (odcinki zagregowane do nazwy ulicy z OSM) i odcinki wolniejsze od pieszego/rowerzysty; animacja mapy godzina po godzinie (h06–h21). Definicje: `docs/03` §4.7. |
| 12 | niezależność od pracodawców | Brak ryzyk ze strony pracodawcy (decyzja autora). Zdanie o niezależności (`docs/08` §3) jest na stronie. |

## Alternatywy odrzucone

- **Korekta W1 regresją na rozstaw przystanków:** to model ukryty w liczbie rankingowej i krok w stronę wskaźnika złożonego. Zamiast tego jest podział na klasy, bez korekty.
- **Stopnie A–F jak w raporcie NYC Comptroller:** wymagają wag, czyli wskaźnika złożonego (D11).
- **„Ghost buses” (kursy niezrealizowane):** nie da się odróżnić kursu odwołanego od zgubionego w feedzie (`docs/03` §1). Zostaje poza modelem.

## Konsekwencje

- Wyniki W10 i W12 z M2/M3 nie są porównywalne z nowymi; schematy `city_summary`/`ranking` dostają pola addytywne (W7, W3 bezwzględne, W12 udział mieszkańców, siatka tygodnia).
- Nowe dane wejściowe (siatka ludności, nazwy ulic z OSM) wymagają wpisów w `docs/licenses.md` i atrybucji.
- Design musi uwzględnić szósty wymiar i nowe elementy strony miasta (prompt `docs/prompts/2026-12-04-claude-design.md`).
