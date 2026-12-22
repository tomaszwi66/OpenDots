![OpenDots na laptopie i turkusowy Dot. Darmowy asystent do pracy z Pythonem, wyszukiwania w sieci, zarządzania pamięcią i czytania wyników na głos.](OpenDots-banner.png)

# OpenDots

**Lokalny asystent AI dla Windows po polsku i angielsku.** Autor - [Tomasz Wietrzykowski](https://github.com/tomaszwi66).

[English](README.md)

Poproś model o kod w Pythonie, sprawdź go i uruchom w przeglądarce. Wynik możesz wstawić do tej samej rozmowy. Panel otworzysz turkusowym przyciskiem Dot lub skrótem **Alt+D**.

## Standard czy Creative

Po wyborze modelu czatu instalator pyta o wersję. **Standard** instaluje narzędzia czatu. **Creative** pobiera też [ComfyUI 0.46.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.46.0), PyTorch z CUDA oraz [FLUX.2 Klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) z enkoderem i VAE. Przygotuj co najmniej 30 GB dodatkowego miejsca na dysku profilu Windows. Same wagi zajmują około 16,1 GB. Potrzebujesz zgodnej karty NVIDIA i sterownika obsługującego CUDA 13.

Jeśli poprzednia usługa nadal działa, po instalacji uruchom ponownie Windows. Jako lokalny administrator otwórz Dot > **Obrazy**. Poczekaj na start ComfyUI pod adresem 127.0.0.1:8191, wpisz opis i wygeneruj obraz. Kliknij wynik, żeby pobrać PNG 1024 x 1024. Najpierw poczekaj na zakończenie odpowiedzi na czacie. Panel zwalnia wybrany model Ollamy przed generowaniem i zleca zwolnienie pamięci GPU po nim. Pliki pozostają w lokalnym katalogu output ComfyUI. Creative to wersja testowa. Pełne pobieranie i generowanie na GPU wymagają jeszcze testu na czystym komputerze.

## Wybierz model

| Opcja | Zastosowanie | Pobieranie |
| --- | --- | --- |
| 1. Qwen 4 35B-A3B, Q4_K_M | Tekst, zrzuty ekranu i pytania o obrazy. Kontekst 32K. | Około 37 GB na sam model |
| 2. Qwen3 4B | Rozmowy tekstowe na słabszych komputerach | Kilka GB |

Wybierz jeden model podczas instalacji. [Qwen 4](https://ollama.com/library/qwen4:35b-a3b-q4_K_M) potrzebuje sporo pamięci. Rozmiar pliku nie określa wymaganej pamięci VRAM. Zostaw dodatkowe miejsce na zależności i dane. Jeśli masz mało pamięci, zacznij od opcji 2.

## Instalacja

1. Przygotuj Windows 11, Edge, WinGet i [Python 3.12 x64](https://www.python.org/downloads/windows/) z Tk i programem uruchamiającym Python. Jeśli nie masz WinGet, zainstaluj wcześniej [Ollamę](https://ollama.com/download/windows).
2. Wybierz **Code > Download ZIP** i rozpakuj archiwum do folderu z prawem zapisu.
3. Przejrzyj i uruchom **Install.cmd**. Skrypt tworzy środowisko Pythona, instaluje zależności, sprawdza lub instaluje Ollamę i pobiera wybrany model. Potrzebujesz internetu i kilku GB wolnego miejsca.
4. Uruchom **Start.cmd**. Przy pierwszym starcie utwórz konto lokalne. Pierwsze konto zarządza tą instalacją. Pierwsze uruchomienie może wymagać pobrania dodatkowych plików.
5. Język panelu Dot domyślnie odpowiada językowi Windows. Możesz go zmienić w panelu. Język Open WebUI ustawia się osobno. Do odczytu tekstu potrzebny jest lokalny głos Windows w wybranym języku.

## Pierwsze zadanie

W **Pracowni** wybierz **Wykres i PDF**, uruchom kod i pobierz oba pliki. Potem dodaj własny plik CSV w Pracowni, wybierz **Analiza CSV** i wstaw podsumowanie do rozmowy. Są też przykłady generowania dokumentów Word i arkuszy Excel.

- **Badanie WWW** porównuje fragmenty stron lub opisy wyników dla maksymalnie trzech zapytań. Raport zapiszesz w Markdown. Sprawdź odnośniki i wnioski.
- **Pamięć** pozwala dodawać, czytać, zmieniać i usuwać wpisy konta Open WebUI.
- **GPU i głos** pokazuje pamięć VRAM modeli Ollamy, pozwala zwolnić model i odczytać wynik na głos.

## Konfiguracja i prywatność

Panel działa pod adresem [127.0.0.1:8787](http://127.0.0.1:8787), a Ollama na porcie 11434. Zamknięcie okna pozostawia usługi w tle. Dane konta, ustawienia i logi znajdują się w `%LOCALAPPDATA%\OpenDotsCommunity`. Zachowaj ten folder dla siebie.

Aby zmienić model, pobierz go przez `ollama pull`, wpisz pełny identyfikator w polu `model` pliku `settings.json`, uruchom ponownie usługę i wybierz model w czacie. Do zrzutów ekranu wybierz `opendots-qwen4:32k`. Ponowne uruchomienie Install.cmd zmienia wybór modelu i zachowuje pozostałe ustawienia.

Zapytania WWW trafiają do wyszukiwarki. Kod uruchamiaj po sprawdzeniu. Worker przeglądarki nie gwarantuje izolacji złośliwego kodu. Pobierz wyniki przed odświeżeniem okna.

Wersja Community korzysta z Open WebUI 0.14.3. Nie zawiera prywatnych rozmów, poświadczeń, osobistego modelu głosu, wag ComfyUI ani instalatora offline. Pełna instalacja na czystym Windows pozostaje do sprawdzenia. Open WebUI, Ollama, Pyodide i modele zachowują własne licencje.

