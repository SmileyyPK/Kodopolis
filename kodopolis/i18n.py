"""UI texts in English (default) and Polish.

The language is a setting (Settings.language) and is shared with the wallpaper page through /api/state:
city.js and prompt.html keep their own small dictionaries with the same two languages.
"""

from __future__ import annotations

LANGUAGES = {"en": "English", "pl": "Polski"}
DEFAULT_LANGUAGE = "en"

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        # choices
        "style.noc": "Night (black and red)",
        "style.neon": "Neon",
        "style.mono": "Mono",
        "speed.stop": "Stopped",
        "speed.slow": "Slow",
        "speed.normal": "Normal",
        "speed.fast": "Fast",
        "height.low": "Low",
        "height.normal": "Normal",
        "height.high": "High",
        "repos.10": "10",
        "repos.25": "25",
        "repos.50": "50",
        "repos.all": "All",
        "fps.30": "30 fps (power saving)",
        "fps.60": "60 fps (smooth)",
        "monitor.main": "Main display",
        "monitor.all": "All displays",
        "monitor.primary_suffix": ", main",
        "monitor.screen": "Screen {n}",
        # status
        "status.listing": "Fetching the repository list of @{user}…",
        "status.no_repos": "@{user} has no public repositories with code.",
        "status.analyzing": "Analyzing {i}/{n}: {name}",
        "status.skipped": " (skipped: {names})",
        "status.summary": "{repos} repositories · {files} files · {lines} lines",
        "status.ready": "Ready",
        # GitHub errors
        "gh.no_user": "There is no such user on GitHub.",
        "gh.bad_token": "The GitHub token is invalid or has expired.",
        "gh.retry_in": " Try again in about {minutes} min",
        "gh.rate_limited": "GitHub is temporarily limiting requests.{when} or add a token in the menu.",
        "gh.http_error": "GitHub responded with error {code}.",
        "gh.offline": "No connection to GitHub. Check your internet.",
        "gh.invalid_login": "That doesn't look like a GitHub username.",
        "gh.unexpected": "Unexpected response from GitHub.",
        # updates
        "upd.no_release": "There are no releases on GitHub yet.",
        "upd.rate_limited": "GitHub is temporarily limiting requests. Try again later.",
        "upd.http_error": "GitHub responded with error {code}.",
        "upd.offline": "No connection to GitHub. Check your internet.",
        "upd.no_version": "GitHub returned a release without a version number.",
        "upd.failed": "Couldn't check for updates ({error}).",
        "upd.new_title": "New Kodopolis version {version}",
        "upd.new_text": "Choose “Download new version” in the menu.",
        "upd.new_text_tray": "Right-click the tray icon → Download new version.",
        "upd.latest": "You have the latest version ({version}).",
        "upd.download": "Download",
        "upd.later": "Later",
        # menu
        "menu.user": "GitHub user…",
        "menu.refresh": "Refresh data",
        "menu.style": "Style",
        "menu.camera": "Camera",
        "menu.height": "Building height",
        "menu.repos": "Number of repositories",
        "menu.fps": "Smoothness",
        "menu.labels": "District names",
        "menu.forks": "Include forks",
        "menu.wallpaper": "Show wallpaper",
        "menu.monitor": "Wallpaper display",
        "menu.preview": "Preview in a window",
        "menu.token": "GitHub token…",
        "menu.login_mac": "Open at login",
        "menu.login_win": "Start with Windows",
        "menu.language": "Language",
        "menu.download_update": "Download new version {version}…",
        "menu.check_updates": "Check for updates…",
        "menu.about": "About Kodopolis (v{version})",
        "menu.quit": "Quit",
        # dialogs and windows
        "ask.user_title": "GitHub user",
        "ask.user_text": "Kodopolis will build a city from their public repositories. Enter a name, e.g. torvalds.",
        "ask.token_title": "GitHub token (optional)",
        "ask.token_text": "Without a token GitHub allows 60 requests per hour. A token with read-only access to "
                          "public data raises the limit. Leave empty to remove it.",
        "ask.save": "Save",
        "ask.cancel": "Cancel",
        "err.login": "Couldn't change the open-at-login setting: {error}",
        "window.preview": "Kodopolis – preview",
        "window.wallpaper": "Kodopolis – wallpaper",
        "app.already_running": "Kodopolis is already running. Its icon is in the tray next to the clock.",
        "app.unsupported": "Kodopolis runs on macOS and Windows.",
    },
    "pl": {
        "style.noc": "Noc (czerń i czerwień)",
        "style.neon": "Neon",
        "style.mono": "Mono",
        "speed.stop": "Zatrzymana",
        "speed.slow": "Wolno",
        "speed.normal": "Normalnie",
        "speed.fast": "Szybko",
        "height.low": "Niskie",
        "height.normal": "Normalne",
        "height.high": "Wysokie",
        "repos.10": "10",
        "repos.25": "25",
        "repos.50": "50",
        "repos.all": "Wszystkie",
        "fps.30": "30 kl./s (oszczędnie)",
        "fps.60": "60 kl./s (płynnie)",
        "monitor.main": "Główny monitor",
        "monitor.all": "Wszystkie monitory",
        "monitor.primary_suffix": ", główny",
        "monitor.screen": "Ekran {n}",
        "status.listing": "Pobieram listę repozytoriów @{user}…",
        "status.no_repos": "@{user} nie ma publicznych repozytoriów z kodem.",
        "status.analyzing": "Analizuję {i}/{n}: {name}",
        "status.skipped": " (pominięte: {names})",
        "status.summary": "{repos} repozytoriów · {files} plików · {lines} linii",
        "status.ready": "Gotowe",
        "gh.no_user": "Nie ma takiego użytkownika na GitHubie.",
        "gh.bad_token": "Token GitHub jest nieprawidłowy albo wygasł.",
        "gh.retry_in": " Spróbuj za ok. {minutes} min",
        "gh.rate_limited": "GitHub chwilowo ograniczył liczbę zapytań.{when} albo dodaj token w menu.",
        "gh.http_error": "GitHub odpowiedział błędem {code}.",
        "gh.offline": "Brak połączenia z GitHubem. Sprawdź internet.",
        "gh.invalid_login": "To nie wygląda jak nazwa użytkownika GitHub.",
        "gh.unexpected": "Nieoczekiwana odpowiedź GitHuba.",
        "upd.no_release": "Na GitHubie nie ma jeszcze żadnego wydania.",
        "upd.rate_limited": "GitHub chwilowo ograniczył liczbę zapytań. Spróbuj później.",
        "upd.http_error": "GitHub odpowiedział błędem {code}.",
        "upd.offline": "Brak połączenia z GitHubem. Sprawdź internet.",
        "upd.no_version": "GitHub zwrócił wydanie bez numeru wersji.",
        "upd.failed": "Nie udało się sprawdzić aktualizacji ({error}).",
        "upd.new_title": "Nowa wersja Kodopolis {version}",
        "upd.new_text": "Wybierz „Pobierz nową wersję” w menu.",
        "upd.new_text_tray": "Kliknij ikonę prawym przyciskiem → Pobierz nową wersję.",
        "upd.latest": "Masz najnowszą wersję ({version}).",
        "upd.download": "Pobierz",
        "upd.later": "Później",
        "menu.user": "Użytkownik GitHub…",
        "menu.refresh": "Odśwież dane",
        "menu.style": "Styl",
        "menu.camera": "Kamera",
        "menu.height": "Wysokość budynków",
        "menu.repos": "Liczba repozytoriów",
        "menu.fps": "Płynność",
        "menu.labels": "Nazwy dzielnic",
        "menu.forks": "Uwzględniaj forki",
        "menu.wallpaper": "Pokazuj tapetę",
        "menu.monitor": "Monitor z tapetą",
        "menu.preview": "Podgląd w oknie",
        "menu.token": "Token GitHub…",
        "menu.login_mac": "Uruchamiaj przy logowaniu",
        "menu.login_win": "Uruchamiaj przy starcie Windowsa",
        "menu.language": "Język",
        "menu.download_update": "Pobierz nową wersję {version}…",
        "menu.check_updates": "Sprawdź aktualizacje…",
        "menu.about": "O Kodopolis (v{version})",
        "menu.quit": "Zakończ",
        "ask.user_title": "Użytkownik GitHub",
        "ask.user_text": "Kodopolis zbuduje miasto z jego publicznych repozytoriów. Wpisz nazwę, np. torvalds.",
        "ask.token_title": "Token GitHub (opcjonalnie)",
        "ask.token_text": "Bez tokenu GitHub pozwala na 60 zapytań na godzinę. Token z uprawnieniem tylko do odczytu "
                          "publicznych danych podnosi limit. Zostaw puste, żeby usunąć.",
        "ask.save": "Zapisz",
        "ask.cancel": "Anuluj",
        "err.login": "Nie udało się zmienić startu przy logowaniu: {error}",
        "window.preview": "Kodopolis – podgląd",
        "window.wallpaper": "Kodopolis – tapeta",
        "app.already_running": "Kodopolis już działa. Ikona jest w zasobniku obok zegara.",
        "app.unsupported": "Kodopolis działa na macOS i Windowsie.",
    },
}

_language = DEFAULT_LANGUAGE


def set_language(language: str) -> None:
    """Switches the UI language; unknown codes fall back to English."""
    global _language
    _language = language if language in STRINGS else DEFAULT_LANGUAGE


def get_language() -> str:
    return _language


def t(key: str, **kwargs) -> str:
    """Text for the current language (English if a key is missing), with {placeholders} filled in."""
    text = STRINGS[_language].get(key) or STRINGS[DEFAULT_LANGUAGE][key]
    return text.format(**kwargs) if kwargs else text
