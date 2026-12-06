# Pakiet dla operatorów: szkic (M7, podgląd; nic nie wysłano)

Szkic według `docs/05` §5 i §7. **Nie wysyłać** przed zamrożeniem `ti-1.0`, pełnym przebiegiem edycji i zgodą autora (D9: styczeń). Dane operatorów i adresy: `[UZUPEŁNIJ]`.

## Co dostaje operator (jedno miasto, jedna paczka)

| element | źródło | stan |
|---|---|---|
| Wyniki miasta: 6 wymiarów, `n`, status, powód wykluczenia | `data/editions/<id>/<miasto>/summary.json`, strona `/miasto/<id>/` | gotowe w podglądzie (dane testowe) |
| Mapa odcinków i tabela odcinków | `/mapa/?miasto=<id>`, `segments.geojson.gz` | gotowe |
| Opis metody i ograniczeń | `/metodyka/`, `/jakosc/` | gotowe, test czułości do opublikowania po pełnym przebiegu |
| Wady danych własnych miasta (feed, kształty, tryb) | `quality.json`, `docs/02` §8 | do uzupełnienia po pełnym przebiegu |
| Licencja i atrybucja (CC BY 4.0, źródło) | `docs/licenses.md` | gotowe |
| Termin i zasady odpowiedzi | `docs/05` §5 | poniżej |

## Szkic wiadomości (PL)

> Temat: Transit Index: wyniki [miasto] do przeglądu przed publikacją
>
> Dzień dobry, [UZUPEŁNIJ: imię/nazwa]. Niezależnie, na otwartych danych, liczę z pozycji pojazdów (GTFS-RT) jakość funkcjonowania transportu publicznego w kilkunastu europejskich miastach. W załączeniu wyniki [miasto] z okna [UZUPEŁNIJ: daty]: prędkość, obciążenie szczytu, przewidywalność, punktualność, regularność i oferta rozkładowa, każdy wymiar osobno, z liczbą obserwacji i statusem jakości.
>
> Do [UZUPEŁNIJ: data, ok. 2 tygodnie] można zgłosić **błąd faktyczny w danych** (np. wadliwy feed, kształty, tryb pojazdu); zgłoszenia zostaną sprawdzone, a poprawka wprowadzona, jeśli błąd potwierdzą dane. Niekorzystny wynik nie jest podstawą zmiany. Spór o jakość danych oznacza status „ograniczony” lub „wykluczony” z powodem `operator_dispute`. Brak odpowiedzi nie wstrzymuje publikacji; strona poda, że operator nie odpowiedział. Odpowiedzi zapisujemy w `docs/operator-feedback/`.
>
> Projekt jest niekomercyjny, wyniki na CC BY 4.0, bez reklam. Autor: Michał Kaczorowski (GISBoost). [UZUPEŁNIJ: kontakt]

## Lista kontrolna z `docs/05` §8 (stan 2026-12-06)

| punkt | stan | uwaga |
|---|---|---|
| Definicja zamrożona i otagowana; `easy_otp_commits`, epoki | **nie** | `ti-1.0` zamrożony po 18.12 (krok 1 planu, poza podglądem) |
| Status, `n_days`, `n_obs`, pokrycie per miasto; powód wykluczenia | częściowo | są w danych testowych; wszystkie 16 miast `excluded` w próbie |
| Test czułości na stronie metodyki | **nie** | wymaga pełnego przebiegu |
| Przegląd operatorów, odpowiedzi zapisane | **nie** | szkic wyżej, nic nie wysłano |
| Licencje danych, atrybucje w stopce i plikach | częściowo | atrybucje są (M5); sprawdzenie per miasto po pełnym przebiegu |
| Dostępność i budżet wydajności | częściowo | `docs/audit-m6.md`; mapa Performance 76; klawiatura na mapie i Firefox/Safari do ręcznego sprawdzenia |
| Poligony W0 zatwierdzone, wersja źródła w manifeście | **nie** | do zatwierdzenia przez autora |
| Polityka pracodawcy i wizerunek | tak | decyzja autora 2026-12-04 |
| Zenodo/DOI, manifest, sumy kontrolne | **nie** | po publikacji; manifest ma sumy wejść |

## Podgląd rankingu (nie jest wynikiem)

`scripts/preview_ranking.py` buduje ranking z `summary.json` miast, które mają dane, przy zrelaksowanej bramce: wszystkie wpisy `limited`, plik `placeholder: true`. `site_prepare.py --ranking-file … --allow-placeholder` wstawia go na stronę główną z baneru „dane zastępcze”; bez flagi budowa zawodzi, workflow flagi nie przekazuje. W próbie rankingi mają dwa miasta (Łódź, Poznań); W10 (punktualność) brak, W12 tylko dla PL.
