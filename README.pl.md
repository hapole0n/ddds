[English](README.md) | **Polski**

![DDDS: ekran radaru w Rzeszowie, pokazany na żywo, robi się purpurowy, gdy telefon odtwarza dźwięk drona. Obok model 3D stanowiska nasłuchowego, które jest w planach i jeszcze nie powstało](docs/assets/banner.webp)

<sub>Lewy film: radar pokazany na żywo w Rzeszowie. Prawy film: **model 3D, stanowisko jest w planach i jeszcze nie powstało**.</sub>

[![CI](https://github.com/hapole0n/ddds/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/ddds/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/demo-Python_3.11+-000080)
![Licencja](https://img.shields.io/badge/licencja-teksty_zastrzeżone,_demo_MIT-808080)

# DDDS, Distributed Drone Detection System

DDDS wykrywa małe, nisko lecące drony, przede wszystkim po dźwięku. Słucha przez 4 do 8 mikrofonów, mówi, czy słyszy drona, i pokazuje na radarze kierunek, z którego dobiega dźwięk. W 2026 roku zajął 2. miejsce z 16 na Detect and Defend w Rzeszowie, a razem z zespołem AeroRozum 2. miejsce w zadaniu Counter UAS w Tampere.

**Kod nie jest publiczny, zachowuję go dla produktu.** DDDS to mój pomysł, a koledzy jeżdżą ze mną na hackathony i pomagają we wszystkim. Ta strona pokazuje, co system robi. W folderze [`demo/`](demo) jest osobny, mały program do nauki o tej samej fizyce, napisany na potrzeby tej strony.

Szukam osób do zespołu (dźwięk i sieci neuronowe, sprzęt, C lub C++ i oprogramowanie wbudowane) oraz inwestorów: [Dołącz albo zainwestuj](#dołącz-albo-zainwestuj), mail@kropyva.com.

![Drugie miejsce w Rzeszowie i nagroda w Tampere](docs/assets/stages.webp)

<sub>Po lewej na scenie w Rzeszowie zespół z tamtego weekendu i Benjamin, organizator hackathonu, po prawej wręczenie nagrody w Tampere. Zdjęcia: European Defense Tech Hub (Rzeszów), Ultrahack (Tampere).</sub>

## Co działało na żywo

Na pokazach DDDS pracował na jednym laptopie, do którego było podłączonych naraz od 4 do 8 zewnętrznych mikrofonów.

- **Rozpoznanie drona po dźwięku.** Sieć neuronowa odróżnia drona od wiatru, samochodu i agregatu prądotwórczego.
- **Kierunek do drona,** wyznaczony z różnic czasu, w jakim dźwięk dociera do poszczególnych mikrofonów.
- **Radar na ekranie.** Na filmie z radarem u góry telefon odtwarza dźwięk drona, a radar zmienia kolor z niebieskiego na purpurowy.
- **Mapa na ekranie.** Pokazywała też prawdziwego drona. W Krakowie, na zdjęciu poniżej, węzły i drony były symulowane.

![Kraków: spektrogram dźwięku na żywo i mapa DDDS z symulacją](docs/assets/krakow.webp)

<sub>Kraków, marzec 2026. Po lewej spektrogram na żywo: ostatnie pięć sekund dźwięku, z prawej strony jego głośność. Po prawej mapa, na której działa **symulacja** węzłów i dronów. Napisy na tym ekranie są rozmyte.</sub>

## Planowane stanowisko nasłuchowe

![Film z modelem 3D: stanowisko nasłuchowe na zamglonym polu, kamera je okrąża, a obok przelatuje dron. To plan, stanowisko jeszcze nie powstało](docs/assets/post.webp)

**Model 3D: stanowisko jest w planach i jeszcze nie powstało.** Film w pełnym rozmiarze jest w [wydaniu](https://github.com/hapole0n/ddds/releases/tag/v1.0.0).

Tak mogłoby wyglądać jedno stanowisko. Do czego mają służyć jego części:

- **Cztery mikrofony na ramionach** słyszą dźwięk w nieco różnych chwilach i z tych różnic oblicza się kierunek. Piankowe osłony chronią je przed wiatrem.
- **Czujnik wiatru** na szczycie mówi, ile szumu może pochodzić od wiatru. **Czujnik pogody** z boku mierzy temperaturę, bo zależy od niej prędkość dźwięku.
- **Antena LoRa** służy do wymiany komunikatów radiowych z innymi stanowiskami, bez internetu.
- **Panel słoneczny** ładuje **akumulator LiFePO4** w skrzynce, w której jest też płytka z elektroniką.
- **Statyw** ma nogi o regulowanej długości, więc można go ustawić na nierównym terenie, a rura nad nim pozwala zmienić wysokość mikrofonów.

![Dwa zbliżenia modelu 3D: mikrofony z czujnikiem wiatru oraz skrzynka z panelem słonecznym i czujnikiem pogody. To plan, stanowisko jeszcze nie powstało](docs/assets/post-close.webp)

Model 3D: stanowisko jest w planach i jeszcze nie powstało.

[![Model 3D rozłożony na części, z nazwami 27 elementów po angielsku. To plan, stanowisko jeszcze nie powstało](docs/assets/post-exploded.webp)](docs/model/model-exploded.webp)

Model 3D: stanowisko jest w planach i jeszcze nie powstało. Kliknięcie otwiera pełny rozmiar.

<sub>Projekt 3D stanowiska na EDTH w Warszawie: Kateryna Zinchuk. Ten model: Blender, grudzień 2026, na podstawie rysunku technicznego, który wykonał Ihor Paukov (15.04.2026).</sub>

## Co jest dopiero w planach

Tych rzeczy jeszcze nie zbudowaliśmy:

- plan: tanie węzły, które same wykonują obliczenia,
- plan: sieć mesh między węzłami, działająca bez internetu,
- plan: skaner radiowy obok mikrofonów,
- plan: pozycja drona wyznaczana z kilku węzłów,
- plan: ranking według wartości chronionego miejsca, pozostałego czasu i pewności wykrycia,
- plan: alerty dla operatora.

![Schemat: część, która działała na żywo, i część planowana](docs/assets/scheme.pl.svg)

Następny film to rysunek planu. Teren, zasięg 1,5 km i wszystkie liczby na nim są wymyślone.

![Planowana sieć węzłów na wymyślonym terenie, z rankingiem dla operatora](docs/assets/network.webp)

## Wydarzenia w 2026 roku

| Kiedy | Wydarzenie | Co pokazaliśmy | Wynik |
|---|---|---|---|
| 6-8 marca | Detect and Defend, Rzeszów | dźwięk, kierunek, radar | **2. miejsce z 16** |
| 26-28 marca | EUDIS Defence Hackathon, Kraków | spektrogram na żywo, mapa z symulacją | bez nagrody |
| 9-11 czerwca | Drone Innovation Hackathon 2, Tampere | wspólny system z AeroRozum: dźwięk i kamery | **2. miejsce w zadaniu Counter UAS** |
| 19-21 czerwca | European Defense Tech Hackathon, Warszawa | z AeroRozum, projekt 3D: Kateryna Zinchuk | udział |

W Tampere wspólny system wykrył drony we wszystkich próbach na poziomach 1 i 2 oraz w 3 z 4 prób na poziomie 3. Detektory z kamerami przygotował zespół AeroRozum. Na filmie poniżej ich detektor ruchu śledzi małego drona w Nokia Arena, a okno po prawej go powiększa.

![Detektor ruchu AeroRozum śledzi małego drona w Nokia Arena](docs/assets/arena.webp)

![Cztery detektory w Nokia Arena i trzy osoby z DDDS](docs/assets/tampere.webp)

W czerwcu 2026 roku detektory były też sprawdzane na poligonie pod Warszawą, przy kontrolowanych wybuchach.

![Próba na poligonie pod Warszawą, kamera zwykła i termowizyjna, oraz zdjęcie z hackathonu](docs/assets/range_test.webp)

<sub>Film z poligonu: po lewej kamera termowizyjna, po prawej zwykła, dym po kontrolowanym wybuchu. Drona na tym filmie nie ma.</sub>

Więcej zdjęć, dzień po dniu (po angielsku): [docs/timeline.md](docs/timeline.md). Strona o detektorze ruchu: [docs/motion-detector.md](docs/motion-detector.md).

## Demo do nauki: program, który słyszy drona

`demo/` to pakiet w Pythonie, który potrzebuje tylko numpy. Tworzy sztuczne dźwięki (dron, wiatr, samochód, agregat), rozpoznaje drona i ustala, gdzie on jest. **To nie jest kod DDDS i jego wyniki nic o DDDS nie mówią.**

![Demo: sztuczny dron przelatuje obok trzech miejsc nasłuchu, włącza się alarm, a kierunki się przecinają](docs/assets/flight.webp)

### Co zmierzyło demo

Test objął 3000 jednosekundowych okien, w połowie z nich był dron o głośności od -20 do 15 dB względem tła. Żadne z nich nie służyło do uczenia (do tego było 4000 innych okien).

| | Mała sieć | Sam wynik grzebienia |
|---|---|---|
| pole pod krzywą ROC | **0,944** (0,935 do 0,951) | 0,784 (0,767 do 0,801) |
| wykryte drony przy 1 % fałszywych alarmów | **73 %** (71 do 76) | 5 % (3 do 7) |
| to samo, gdy dron jest głośniejszy niż -5 dB | 97 do 100 % | 0 do 23 % |

![Krzywe ROC i wykrywanie w zależności od szumu](docs/assets/detection.png)

W nawiasach podaję przedziały 95 % z 1000 ponownych losowań okien testowych, dla jednej wyuczonej sieci. Próg dla 1 % fałszywych alarmów (0,715) został wybrany na tych samych oknach testowych. Jest zapisany razem z modelem i używa go `dronehear`.

- Alarmy bez drona: w 21 różnych minutowych dźwiękach (wiatr, ruch uliczny, agregaty) próg przekroczyło 6 pojedynczych okien, a alarm (trzy okna z pięciu) ani razu się nie włączył.
- Kierunek z dwóch mikrofonów oddalonych o 0,5 m: mediana błędu od 1,2 do 1,6 stopnia, gdy dron jest do 60 stopni w bok, przy 0 dB. Przy 75 stopniach błąd wynosi 4,4 stopnia. Dla każdego kąta było 40 prób.
- Pozycja z czterech mikrofonów ustawionych w kwadrat o boku 20 m, dron wisi nieruchomo 60 m dalej: mediana błędu 0,6 m. Kwadrat o boku 1 m myli się o 49 m, ale kierunek podaje z błędem 0,4 stopnia. Dla każdej odległości było 30 prób, w szumie białym.
- **Kosę spalinową program bierze za drona w 199 z 200 okien.** Nie było jej w uczeniu, a jej dźwięk ma taki sam grzebień.

Wszystkie liczby są w pliku [`demo/results.json`](demo/results.json). `dronehear evaluate` liczy je od nowa w 4 do 8 minut.

### Jedna rzecz dokładniej: po co kilka małych grup mikrofonów

![Błąd pozycji i kierunku dla kwadratów w trzech rozmiarach](docs/assets/place.png)

Od rozmiaru kwadratu zależy, jak dobrze cztery mikrofony mierzą odległość, dlatego jeden szeroki kwadrat wydaje się najlepszy. W symulacji sprawdza się jednak tylko wtedy, gdy dron wisi w miejscu. Lecący dron zbliża się do jednego mikrofonu, a oddala od drugiego, więc opóźnienie zmienia się w trakcie pomiaru i korelacja się rozpada.

| Mediana błędu, 6 lotów po 300 m przy wietrze, ruchu ulicznym i agregatach | Mikrofony | Razem | Pojedyncze loty |
|---|---|---|---|
| jeden kwadrat 20 m, dron leci | 4 | **91 m** | 82 do 102 m |
| ten sam kwadrat, te same miejsca i tło, dron wisi | 4 | **0,6 m** | 0,3 do 0,9 m |
| trzy kwadraty 1 m, dron leci, kierunki się przecinają | 12 | **3,1 m** | 2,4 do 4,0 m |

Drugi wiersz to pomiar kontrolny: miejsce i szum są takie same, brakuje tylko ruchu. W trzecim wierszu jest też trzy razy więcej mikrofonów, więc nie wiadomo, ile daje ich liczba, a ile ustawienie.

W małej grupie wszystkie mikrofony słyszą prawie to samo, a miejsce wynika z przecięcia kierunków. Więcej (po angielsku): [docs/direction.md](docs/direction.md), [docs/detection.md](docs/detection.md).

### Co poszło nie tak i co zmieniłem

| Błąd w demo | Jak się objawił | Zmiana |
|---|---|---|
| Okna dźwięku były ucinane bez wyciszenia. Ucięte brzegi silnego, niskiego szumu wiatru wypadają w każdym kanale w tej samej chwili. | Przy silnym wietrze kierunek był błędny o 11 stopni, a z wyciszeniem o 0,0 (ziarno 5 w teście) | Łagodne wyciszenie brzegów przed korelacją i test z wiatrem |
| Dla lecącego źródła program brał odległość z chwili słyszenia zamiast z chwili wysłania dźwięku. | Test oczekiwał 1096 Hz z efektu Dopplera, a wyszło 1087 | Chwila wysłania jest obliczana z czasu dotarcia |
| Jeden kwadrat o boku 20 m dla lecącego drona. | Mediana błędu 91 m | Trzy małe kwadraty i przecięcie kierunków |
| Mediana krocząca była liczona dla oszczędności tylko co ósmą częstotliwość. | Do 23 dB błędu w pojedynczych punktach | Dokładna mediana, przyspieszona przez `np.partition` |
| Sam wynik grzebienia jako detektor. | 5 % wykrytych przy 1 % fałszywych alarmów | 15 cech i mała sieć |

### Uruchomienie

```bash
git clone https://github.com/hapole0n/ddds
cd ddds/demo
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                                               # 47 testów
dronehear demo                                       # przelot obok trzech miejsc nasłuchu
dronehear synth drone.wav --kind car --snr 5         # samochód i dron w pliku wav
dronehear listen drone.wav                           # albo własny plik wav
pip install -e ".[mic]" && dronehear mic             # mikrofon komputera
```

Notatnik [`hears_a_drone.ipynb`](demo/notebooks/hears_a_drone.ipynb) pokazuje każdy krok na wykresach.

## Zawartość

| Folder | Co w nim jest |
|---|---|
| [`demo/`](demo) | pakiet do nauki `dronehear`, testy, notatnik, `results.json` |
| [`docs/`](docs) | [wykrywanie](docs/detection.md), [kierunek](docs/direction.md), [detektor ruchu](docs/motion-detector.md), [kalendarium](docs/timeline.md), zdjęcia, obrazy modelu 3D |
| [`tools/`](tools) | skrypty, które rysują obrazy na tej stronie |

Pełne filmy są w [wydaniu](https://github.com/hapole0n/ddds/releases/tag/v1.0.0).

## Ograniczenia

- Ta strona nie podaje zasięgu ani odsetka błędów samego DDDS.
- Demo zna tylko sztuczne dźwięki. Nie było sprawdzane na nagraniach prawdziwych dronów, nie ma w nim echa, a dźwięki testowe tworzy ten sam program co dźwięki do uczenia.
- Polecenie `dronehear mic` nie było próbowane z prawdziwym mikrofonem.

## Dołącz albo zainwestuj

Zespół tworzą teraz Oleh Kropyva (założyciel) i Dmytro Verheles. Szukam osób, które znają się na:

- dźwięku i sieciach neuronowych,
- sprzęcie i płytkach elektronicznych,
- C lub C++ i oprogramowaniu wbudowanym,

a także inwestorów. Proszę pisać na adres **mail@kropyva.com**.

## O projekcie

Założyciel: Oleh Kropyva, student studiów magisterskich na Politechnice Lubelskiej. Składy: w Rzeszowie Denys Kril i Karol Skroban, w Krakowie Denys Kril, Ihor Paukov i Aleks Nowacki, w Tampere Dmytro Verheles i Illia Lipsha oraz Yehor Tereshchenko i Vladyslav Stadnichuk z AeroRozum. Byłem kapitanem DDDS.

![Druga w nocy w Rzeszowie i kapibara zespołu w Krakowie](docs/assets/night.webp)

Zdjęcia w `docs/diary/` trafiły do gita w grudniu 2026 roku, każdy commit ma datę zrobienia zdjęcia. Wszystko inne ma datę dnia, w którym powstało.

## Licencja

Teksty, rysunki, zdjęcia, filmy i obrazy modelu 3D: wszelkie prawa zastrzeżone, zobacz [LICENSE](LICENSE). Program w `demo/` i skrypty w `tools/`: MIT. Zdjęcia European Defense Tech Hub i Ultrahack należą do ich autorów i nie obejmuje ich żadna licencja z tej strony.
