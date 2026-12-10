<p align="center">
  <img src="docs/icon.svg" width="128" height="128" alt="Ikona Kodopolis">
</p>

<h1 align="center">Kodopolis</h1>

<p align="center">
  <b>Twój kod z GitHuba jako miasto 3D – animowana tapeta na macOS i Windows.</b><br>
  Każde repozytorium to dzielnica, każdy plik to budynek. Wysokość to liczba linii, a kolor mówi, jak często plik się zmieniał.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/Kodopolis/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/Kodopolis?label=wydanie&color=ff2a3d" alt="Najnowsze wydanie"></a>
  <img src="https://img.shields.io/badge/macOS-pasek%20menu-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 i 11">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Three.js-r160-000000?logo=threedotjs&logoColor=white" alt="Three.js">
  <img src="https://img.shields.io/badge/git-dulwich-F05032?logo=git&logoColor=white" alt="dulwich">
  <a href="https://github.com/SmileyyPK/Kodopolis/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/Kodopolis/actions/workflows/tests.yml/badge.svg" alt="Testy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencja-MIT-blue" alt="Licencja MIT"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · wszystkie moje aplikacje w jednym miejscu
</p>

<p align="center">
  <img src="docs/screenshot.jpg" alt="Tapeta Kodopolis: nocne miasto z repozytoriów @SmileyyPK, dzielnice z nazwami i budynki z oknami">
</p>

---

## W skrócie

| Krok | Co się dzieje |
|:---:|---|
| **1** | Uruchamiasz Kodopolis. W pasku menu (Mac) albo w zasobniku (Windows) pojawia się ikona z budynkami. |
| **2** | Wpisujesz login z GitHuba, np. `torvalds`. Aplikacja pobiera jego publiczne repozytoria i liczy kod. |
| **3** | Na pulpicie, pod ikonami, wyrasta miasto. Kamera powoli krąży, a najczęściej zmieniane pliki świecą na czerwono. |

Wszystkie ustawienia są w menu. Nie ma żadnego okna aplikacji.

## Spis treści

- [Co potrafi](#-co-potrafi)
- [Pobierz](#-pobierz)
- [Menu](#-menu)
- [Jak to liczy](#-jak-to-liczy)
- [Jak działa tapeta](#️-jak-działa-tapeta)
- [Budowanie ze źródeł](#budowanie-ze-źródeł)
- [Struktura](#struktura)
- [Odinstalowanie](#odinstalowanie)
- [Prywatność](#prywatność)
- [Licencja](#licencja)

## ✨ Co potrafi

| | Funkcja | Opis |
|---|---|---|
| 🏙️ | **Miasto z kodu** | Wpisujesz login z GitHuba, a Kodopolis przegląda wszystkie jego publiczne repozytoria i buduje z nich miasto. |
| 📏 | **Wysokość = linie** | Im więcej linii ma plik, tym wyższy budynek. Wysokości są liczone względem największego pliku, więc każde miasto ma ładną panoramę. |
| 🔥 | **Kolor = zmiany** | Pliki zmieniane rzadko są szare, a często zmieniane coraz czerwieńsze. Nad najgorętszymi plikami pulsują światła. |
| 🖼️ | **Animowana tapeta** | Miasto żyje na pulpicie, pod ikonami: kamera powoli krąży, okna świecą, a po odświeżeniu budynki wyrastają po kolei. |
| 🍎 | **Menu w pasku menu** | Na Macu wszystko ustawiasz z ikony w prawym górnym rogu, bez żadnego okna. Na Windowsie z ikony w zasobniku obok zegara. |
| 🎨 | **Trzy style** | Noc (czerń i czerwień, jak na stronie), Neon i Mono. |
| 🖥️ | **Kilka monitorów** | Wybierasz, gdzie ma być tapeta: na głównym monitorze, na jednym konkretnym albo na wszystkich (na Macu także na każdym biurku). |
| 🚀 | **Start przy logowaniu** | Jeden przełącznik w menu. |
| 🔔 | **Powiadomienie o aktualizacji** | Przy starcie i raz na dobę sprawdza na GitHubie, czy jest nowa wersja. Gdy jest, mówi o tym, a w menu pojawia się **Pobierz nową wersję**. |
| 🔋 | **Oszczędnie** | Domyślnie 30 klatek na sekundę, wyłączona tapeta niczego nie rysuje, a repozytoria są pobierane od nowa tylko po zmianach. |

## 📥 Pobierz

Gotowe wersje są w [Releases](https://github.com/SmileyyPK/Kodopolis/releases/latest) i na stronie
[smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS (Apple Silicon: M1 i nowsze) | [Kodopolis-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/Kodopolis/releases/latest/download/Kodopolis-macOS-AppleSilicon.zip) |
| macOS (Intel) | [Kodopolis-macOS-Intel.zip](https://github.com/SmileyyPK/Kodopolis/releases/latest/download/Kodopolis-macOS-Intel.zip) |
| Windows 10 i 11 | [Kodopolis-Windows.exe](https://github.com/SmileyyPK/Kodopolis/releases/latest/download/Kodopolis-Windows.exe) |

**macOS:** rozpakuj, przeciągnij `Kodopolis.app` do **Aplikacji** i uruchom. Aplikacja nie jest podpisana
płatnym certyfikatem Apple, więc za pierwszym razem wybierz **Ustawienia systemowe → Prywatność i ochrona →
Otwórz mimo to**. W pasku menu pojawi się ikona z budynkami i okienko z pytaniem o użytkownika GitHub.

**Windows:** pobierz i uruchom `Kodopolis-Windows.exe` (jeden plik, bez instalatora). Jeśli pojawi się okno
**„System Windows ochronił ten komputer”**, kliknij **Więcej informacji → Uruchom mimo to**. Tapeta korzysta
z WebView2, który jest wbudowany w Windows 10 i 11.

## 🧭 Menu

| Pozycja | Co robi |
|---|---|
| **Użytkownik GitHub…** | Login, z którego repozytoriów powstaje miasto (np. `torvalds`). |
| **Odśwież dane** | Pobiera zmiany i buduje miasto od nowa. Postęp widać w menu. |
| **Styl** | Noc · Neon · Mono. |
| **Kamera** | Zatrzymana · Wolno · Normalnie · Szybko. |
| **Wysokość budynków** | Niskie · Normalne · Wysokie. |
| **Liczba repozytoriów** | 10 · 25 · 50 · Wszystkie (od ostatnio zmienianych). |
| **Płynność** | 30 kl./s (oszczędnie) albo 60 kl./s (płynnie). |
| **Nazwy dzielnic** | Podpisy z nazwą repozytorium, liczbą plików i linii. |
| **Uwzględniaj forki** | Czy dołączać rozwidlone repozytoria. |
| **Pokazuj tapetę** | Chowa i pokazuje tapetę bez zamykania aplikacji. |
| **Monitor z tapetą** | Widać tylko przy kilku monitorach: główny, wybrany albo wszystkie. Odłączony monitor → tapeta wraca na główny. |
| **Podgląd w oknie** | To samo miasto w zwykłym oknie. |
| **Token GitHub…** | Opcjonalny, dla większego limitu zapytań (patrz niżej). |
| **Uruchamiaj przy logowaniu** | Start razem z systemem. |
| **Sprawdź aktualizacje…** | Pyta GitHuba o nową wersję. Gdy jest, pozycja zmienia się w **Pobierz nową wersję**. |

Na Windowsie podwójne kliknięcie ikony w zasobniku otwiera okno wyboru użytkownika.

## 🔎 Jak to liczy

1. **Lista repozytoriów** przychodzi z API GitHuba: publiczne repozytoria użytkownika, bez pustych i (domyślnie)
   bez forków, od ostatnio zmienianych.
2. **Każde repozytorium jest klonowane** do pamięci podręcznej (`~/Library/Caches/Kodopolis` na Macu,
   `%LOCALAPPDATA%\Kodopolis` na Windowsie) przez [dulwich](https://www.dulwich.io/), czyli gita napisanego
   w Pythonie. Nie trzeba mieć zainstalowanego gita. Przy kolejnym odświeżeniu niezmienione repozytoria
   nie są pobierane drugi raz.
3. **Linie** to liczba wierszy każdego pliku w ostatnim stanie domyślnej gałęzi. Pomijane są pliki binarne,
   pliki powyżej 2 MB, zależności (`node_modules`, `vendor`, `venv`…), wyniki budowania (`dist`, `build`…)
   i pliki generowane (`*.min.js`, `package-lock.json`, `*.lock`…).
4. **Zmiany** to liczba commitów (z ostatnich 3000), które dotknęły pliku. „Ciepło” budynku to
   `log(1 + zmiany) / log(1 + najwięcej zmian w mieście)`, więc różnice są widoczne także przy kilku commitach.
5. **Układ:** w dzielnicy budynki stoją w kwadratowej siatce, pogrupowane według folderów, a dzielnice są
   układane rzędami od największej. Każda dzielnica ma najwyżej 400 budynków (największe pliki).

**Limit GitHuba.** Bez tokenu API pozwala na 60 zapytań na godzinę. Kodopolis zużywa jedno zapytanie na
100 repozytoriów (resztę robi klonowanie), więc zwykle to wystarcza. Gdy często zmieniasz użytkowników,
dodaj w menu **token** (wystarczy token „fine-grained” bez żadnych uprawnień, tylko do publicznych danych).
Token zostaje na Twoim komputerze i nigdy nie trafia do strony z miastem.

## 🖼️ Jak działa tapeta

| | macOS | Windows |
|---|---|---|
| Okno tapety | `NSWindow` na poziomie pulpitu (pod ikonami Findera), na wybranych monitorach i każdym biurku | okno WebView2 przypięte pod ikony pulpitu (warstwa `WorkerW`, także w Windows 11 24H2) na prostokącie wybranych monitorów; co 3 s sprawdza, czy nadal jest na miejscu (restart Eksploratora, zmiana monitorów) |
| Silnik strony | WKWebView (Safari) | WebView2 (Edge) przez [pywebview](https://pywebview.flowrl.com/) |
| Menu | `NSStatusItem` w pasku menu | ikona w zasobniku ([pystray](https://github.com/moses-palmer/pystray)) |
| Start przy logowaniu | agent w `~/Library/LaunchAgents` | klucz `Run` w rejestrze użytkownika |
| Ustawienia | `~/Library/Application Support/Kodopolis` | `%APPDATA%\Kodopolis` |

Miasto rysuje [Three.js](https://threejs.org/) (dołączony do aplikacji, działa bez internetu). Wszystkie
budynki to jedna siatka instancji (`InstancedMesh`), więc nawet kilka tysięcy plików rysuje się szybko.
Okna budynków to tekstura świecąca (`emissiveMap`) powtarzana zgodnie z wysokością budynku.

Aplikacja w Pythonie uruchamia mały serwer na `127.0.0.1` (losowy port, tylko lokalnie). Strona co sekundę
pyta o stan i pobiera nowe miasto albo ustawienia, gdy coś się zmieni.

## Budowanie ze źródeł

**Wymagania:** Python 3.12.

```bash
git clone https://github.com/SmileyyPK/Kodopolis.git
cd Kodopolis
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m kodopolis                # uruchomienie
python -m pytest                   # testy
pip install pyinstaller
python packaging/build.py          # dist/upload/Kodopolis-…
```

Testy sprawdzają: pobieranie listy repozytoriów (stronicowanie, forki, puste repozytoria, czytelne błędy
404, limitu i tokenu), liczenie linii i zmian na prawdziwym repozytorium tworzonym w teście, pomijanie
zależności i plików binarnych, układ miasta (dzielnice się nie nakładają, miasto jest wyśrodkowane),
odświeżanie w tle (także gdy jedno repozytorium się nie pobierze), lokalny serwer (brak dostępu do plików
spoza strony, zapis ustawień tylko z kluczem) i start przy logowaniu na Macu. CI uruchamia je na Linuksie,
macOS i Windowsie, a budowanie każdej wersji kończy się testem spakowanej aplikacji.

### Wydawanie nowej wersji

```bash
git tag v1.0.1
git push --tags
```

Workflow [`release.yml`](.github/workflows/release.yml) buduje wersje na macOS (Apple Silicon i Intel)
i Windows i publikuje je w Releases.

## Struktura

```
kodopolis/
├── github.py          // lista publicznych repozytoriów z API GitHuba, czytelne błędy
├── analyze.py         // klon (dulwich), linie każdego pliku, zmiany w historii, co pomijać
├── layout.py          // dzielnice i budynki: siatka, półki, środek miasta, „ciepło”
├── core.py            // ustawienia, odświeżanie w tle, lokalny serwer dla tapety
├── mac.py             // macOS: tapeta (NSWindow + WKWebView) i menu w pasku menu
├── win.py             // Windows: tapeta (WebView2 pod ikonami pulpitu) i menu w zasobniku
├── icons.py           // ikona aplikacji rysowana w Pillow
├── updates.py         // sprawdzanie aktualizacji (GitHub Releases)
└── web/
    ├── index.html     // tapeta: napisy, legenda
    ├── city.js        // miasto w Three.js: budynki, dzielnice, kamera, animacje, style
    ├── prompt.html    // okienko z polem (Windows)
    └── vendor/        // Three.js r160, czcionki Space Grotesk i JetBrains Mono
```

## Odinstalowanie

**macOS:** w menu wyłącz **Uruchamiaj przy logowaniu**, wybierz **Zakończ**, usuń `Kodopolis.app` oraz foldery
`~/Library/Application Support/Kodopolis` i `~/Library/Caches/Kodopolis`.

**Windows:** w menu wyłącz start z Windowsem, wybierz **Zakończ**, usuń `Kodopolis-Windows.exe` oraz foldery
`%APPDATA%\Kodopolis` i `%LOCALAPPDATA%\Kodopolis`.

## Prywatność

- Kodopolis czyta tylko **publiczne** dane z GitHuba: listę repozytoriów i ich kod.
- Wszystko jest liczone na Twoim komputerze. Nic nie jest wysyłane nigdzie poza zapytaniami do GitHuba
  (także jednym o najnowszą wersję Kodopolis, bez żadnych Twoich danych). Automatyczne sprawdzanie
  aktualizacji wyłączysz zmienną środowiskową `SMILEYY_NO_UPDATE_CHECK=1`.
- Serwer tapety słucha tylko na `127.0.0.1`. Zmienić ustawienia przez niego może wyłącznie okienko aplikacji
  (losowy klucz na każde uruchomienie).

## Licencja

[MIT](LICENSE): możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze.

[Three.js](https://github.com/mrdoob/three.js) jest na licencji MIT, a czcionki
[Space Grotesk](https://github.com/floriankarsten/space-grotesk) i [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)
na licencji SIL Open Font License (pliki licencji w `kodopolis/web/vendor`).

---

<p align="center">Zrobione przez <a href="https://smileyypk.github.io">Smileyy</a> · więcej aplikacji na <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
