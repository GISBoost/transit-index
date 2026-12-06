# Lista kontrolna autora: Firefox i Safari (M4, potem M5)

Co sprawdzić ręcznie; tego nie da się zweryfikować z sesji bez tych przeglądarek. Wynik (przeglądarka, wersja, OK/PROBLEM, tekst z pola testu) dopisz do `docs/progress.md` w sekcji M4.

**Gdzie:** strona testowa M4, `https://gisboost.github.io/transit-index/` (wdrożona 30.09, kafle bez pól godzinowych). Chrome potwierdzony (ADR-0007). Safari na Windowsie nie istnieje: iPhone/iPad albo Mac.

## Test zakresów bajtów (Firefox, Safari)
1. Wybierz miasto (np. Łódź, Rzym jako największy plik), kliknij „Uruchom test”.
2. Oczekiwane: cztery linie `OK` (206, długości zgodne, sygnatura `PMTiles`) i „WYNIK: OK”.
3. Przybliż i oddal mapę (z9 do z16), przesuń: odcinki rysują się bez dziur, w konsoli brak błędów (Firefox: F12 → Konsola; Safari: Develop → Show JavaScript Console, albo na iPhonie podłącz do Maca).
4. Przełącz motyw dzienny/nocny i pasmo: kolory zmieniają się bez przeładowania kafli (karta Sieć: brak nowych żądań po zmianie pasma).
5. Zgłoszenie #584 (sporadyczne błędy zakresów na Pages): odśwież stronę 5 razy z wyłączonym cache (Firefox: Ctrl+Shift+R) i sprawdź, czy któryś raz test daje PROBLEM.

## Animacja godzinowa (po wdrożeniu M5, na podglądzie lokalnym wcześniej)
Pola `v_h06…v_h21` są tylko w nowych kaflach (Actions po `7939485`); wdrożona strona testowa ich nie ma.
1. Suwak godziny 6–21 przesuwa kolory odcinków; odcinek bez pola godziny jest szary „brak danych”, nie „wolny”.
2. Odtwarzanie nie zacina się na telefonie (Safari iOS, ok. 2 500 odcinków Łodzi).
3. `prefers-reduced-motion` (Firefox: about:config → `ui.prefersReducedMotion` = 1): bez odtwarzania, tylko suwak.
