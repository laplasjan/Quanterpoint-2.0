# Quanterpoint 2.0 • Instrukcja po polsku

## Pierwsze trzy minuty

1. Rozpakuj archiwum. Otwórz **Quanterpoint_Live.html** w Chrome lub Edge. Do gry wystarcza przeglądarka.
2. Ustaw widoczność na 1,00 i fazę na 0°. Kliknij **Graj w pętli**. Obie struny będą zaczynały równocześnie, w odstępie oktawy.
3. Przesuń fazę do 90°. Średnio połowa par będzie w oktawie. Na krótkim odcinku wynik może odbiegać od 50%.
4. Ustaw 180°. Teraz jedna struna odezwie się 105 ms po drugiej. Ten efekt łatwo usłyszeć w słuchawkach.
5. Użyj klawiszy 1–8, żeby wybrać podstawę następnego kroku. Po zatrzymaniu możesz grać pojedyncze pary. **Wyczyść** zeruje zapis i statystykę.
6. Zatrzymaj pętlę i zachowaj WAV oraz JSON. Zapis zachowuje kolejność zdarzeń na równej siatce 120 BPM. Przerwy między ręcznymi naciśnięciami znikają. Limit jednej sesji wynosi 2048 kroków.

Na ekranie są dwie różne liczby. „Szansa na oktawę” dotyczy obecnego ustawienia. „Oktawy w zapisie” obejmują całą sesję od ostatniego wyczyszczenia. Jeśli chcesz porównać ustawienia, zapisz i wyczyść każdą próbę osobno.

## Co robi kubit

Każdy krok ma dwa bity. A steruje niższą struną, B wyższą. Wariant 1 przesuwa głos na wyższą nutę, opóźnia atak, skraca nutę, zwiększa amplitudę i przesuwa miejsce szarpnięcia. Przy równych bitach oba głosy grają w oktawie. Przy różnych bitach zmienia się odstęp oraz moment wejścia.

W Pythonie domyślny kontroler oblicza macierz gęstości układu dwóch kubitów. W przeglądarce generator klasyczny odtwarza ten sam rozkład prawdopodobieństwa. Współczynnik C = v cos φ obejmuje wartości od −1 do 1. Dla danej struny prawdopodobieństwo wariantu 1 pozostaje równe 1/2. Zmienia się wspólne zachowanie obu głosów.

## Twój pierwszy utwór w Pythonie

W PowerShellu przejdź do rozpakowanego folderu z README. Poniższe polecenia tworzą opcjonalne środowisko robocze i zapisują nowy utwór w katalogu output.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m quanterpoint play --form arc --seed 731 --beats 96 --bpm 92 --tonic 48 --concert --prefix output/moj_duet
~~~

Otrzymasz nagranie WAV, dwie ścieżki instrumentalne w MIDI oraz partyturę JSON. Zmiana wartości seed daje inne wykonanie. Aby użyć partytury z przeglądarki, umieść pobrany plik JSON obok README i wykonaj

~~~powershell
.\.venv\Scripts\python.exe -m quanterpoint play --replay Quanterpoint_session.json --concert --prefix output/sesja
~~~

Bez flagi `--concert` otrzymasz krótsze, rozdzielone dźwięki w mono. Flaga dodaje panoramę, akcenty, wydłużenia i odbicia. Różnice rzędu pojedynczego kroku PCM między przeglądarką a Pythonem są możliwe ze względu na arytmetykę zmiennoprzecinkową.

## Jak odtworzyć eksperyment

~~~powershell
.\.venv\Scripts\python.exe reproduce.py
~~~

W repozytorium tabela 280 800 ocen jest zapisana bezstratnie w pliku results/trials.csv.gz. Skrypt weryfikacyjny odczytuje ją bez rozpakowywania.

Program uruchamia testy, generuje wyniki w katalogu reproduction i porównuje je z results. Pełny opis znajduje się w docs/METHOD.md. Własne nagranie można zbadać poleceniem

~~~powershell
.\.venv\Scripts\python.exe -m quanterpoint estimate results/checks/middle.wav --probe lag
~~~

Wynik dla tej konkretnej próbki to około 0,7063 przy nastawie C = 0,5. Model odczytuje jedną wylosowaną frazę, więc nie zna dokładnej wartości zadanej. Do analizy używaj nagrań mono 24 kHz, 16 bitów, po 0,5 s na krok, ze stałą nastawą i bez efektów. Próbki koncertowe służą do słuchania.

## Jak czytać wyniki

RMSE to pierwiastek średniego błędu kwadratowego. Tutaj mierzy błąd oszacowania C. Przykładowo 0,1103 na skali C odpowiada około 5,52 punktu procentowego RMSE w oszacowaniu szansy na oktawę, bo ta szansa wynosi (1+C)/2. Nie jest to ocena jakości muzycznej.

Wyniki pokazują, że sygnał audio przenosi informację o powiązaniu głosów. Ze względu na równoważny generator klasyczny takie nagranie nie rozstrzyga, czy źródło było kwantowe. Wersja 2.0 nie wymaga konta IBM. W historycznym przykładzie Archive wykorzystano wyłącznie zapisane wcześniej liczby.
