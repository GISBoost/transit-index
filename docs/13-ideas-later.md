# 13 · Pomysły odłożone i granica z chart_lab (easy-OTP)

**Status: odłożone (decyzja autora 2026-12-04).** Ten plik nie jest specyfikacją. Przyjęte pomysły są w `docs/03` §4.6–§4.7 i ADR-0008.

## 1. Granica z `chart_lab` / `transit_charts` (easy-OTP)

`easy-OTP/tools/chart_lab` to GUI do wykresów diagnostycznych z tabel tidy. Wykresy pochodzą z `transit_charts`, rejestr: `transit_charts/registry.py`, 16 wykresów. Narzędzie jest na licencji GPL. Transit Index nie importuje jego kodu, czyta tylko dane (`CLAUDE.md`).

Podział ról:
- **chart_lab:** analiza jednej linii albo jednego dnia, dla analityka.
- **Transit Index:** porównanie miast na całym oknie, z bramką jakości, dla mieszkańca.

Pomysł, który powiela wykres chart_lab, nie wchodzi do Transit Index. Wyjątek: wersja wielodniowa i porównawcza, której chart_lab nie robi, i wtedy z odnośnikiem do chart_lab.

| pomysł (przegląd 2026-12-04) | odpowiednik w chart_lab | decyzja |
|---|---|---|
| wykres Mareya jednej linii (kursy jako trajektorie, zbijanie) | **A2** „every trip run as its own trajectory” | nie robimy; odsyłamy do chart_lab |
| indeks zbijania per linia | **H30** (sieć: linia × godzina), **B8** (przystanek × godzina) | nie robimy jako osobnej treści; zbijanie jest w W11 (EWT) |
| „Twój przystanek”: czekanie obiecane vs realne | **B6** (AWT vs SWT), **H29** (ranking EWT linii) | odłożone; ewentualnie jako wyszukiwarka danych W11 |
| „ile zapasu brać” na odcinku | **D15** (systematyczne vs losowe), **C10** (wachlarz opóźnień) | na poziomie miasta przechodzi do W7 (ADR-0008); per odcinek zostaje w chart_lab |
| uczciwość rozkładu per linia (W6) | **D17** (schedule slack) | nie robimy per linia; W6 zostaje informacją miasta |
| profil godzinowy prędkości odcinka | **D14** | Transit Index ma W9 (miasto) i animację godzinową (mapa); per odcinek zostaje w chart_lab |
| porównanie odstępów między miastami w ciągu dnia | **J39** | nie powielamy |

## 2. Pomysły odłożone (bez odpowiednika w chart_lab)

1. **Pareto miasta:** „20% odcinków odpowiada za X% straconego czasu”, z W3a po odcinkach.
2. **Przed i po remoncie:** wykrywanie skoków prędkości odcinka w oknie, powiązane z mapą remontów w `mapy-analizy`. Wymaga dłuższego szeregu niż jedna edycja.
3. **Czy buspasy działają:** odcinki z buspasem (OSM `busway`/`lanes:psv`) vs bez, w tym samym mieście, z W7. Hipoteza z literatury: buspas zmniejsza głównie zmienność, mniej czas. Tramwaje: torowisko wydzielone vs w jezdni.
4. **Zdarzenia:** pierwszy śnieg, ulewy (Open-Meteo), mecze. Dzienna seria W1 miasta.
5. **Dostępność zrealizowana vs rozkładowa** („ile miejsc pracy tracisz przez opóźnienia”; Liu i in. 2023, Wessel i Farber 2019) z realizowanym GTFS i easy-R5. To osobny artykuł, poza tym repo; wpis w `phd-research/pomysly-badawcze.md` przy podjęciu.
6. **Kursy niezrealizowane („ghost buses”):** poza modelem (`docs/03` §1). Wraca tylko, jeśli feed zacznie odróżniać kurs odwołany od zgubionego.

## 3. Inspiracje (przegląd 2026-12-04)

- NYC Comptroller, *Bus Report Card*: stopnie A–F z punktualności, prędkości i zbijania. Stopnie wymagają wag, więc nie (D11).
- TransitMatters (Boston), *Pokey/Schleppie*: najwolniejsze i najbardziej zbijające się linie, coroczna kontynuacja.
- Transit Costs Project, *Mapping the Speed of Surface Transit*: 32 miasta, prędkość z rozkładu. Transit Index różni się tym, że prędkość jest zmierzona.
- Polskie rankingi prędkości tramwajów (spidersweb 2023, antyweb 2021) też liczą z rozkładu.
- Metody:
  - Aemmer, Ranjbari i MacKenzie: opóźnienia z GTFS-RT przypisane do odcinków ulic (Seattle);
  - metryki TSP Cal-ITP;
  - GTFShift (IST Lizbona): priorytet autobusów z GTFS, GTFS-RT i OSM.
