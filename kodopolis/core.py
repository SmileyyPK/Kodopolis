"""Wspólny stan aplikacji (macOS i Windows): ustawienia, dane miasta, odświeżanie w tle
i mały serwer HTTP na 127.0.0.1, z którego tapeta (strona Three.js) pobiera miasto i ustawienia.
"""

from __future__ import annotations

import datetime as dt
import json
import mimetypes
import os
import secrets
import sys
import threading
from dataclasses import asdict, dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import urlparse

from . import APP_NAME, REPO, __version__, selfupdate, updates
from .analyze import analyze_repo
from .github import GitHubError, list_repos
from .i18n import DEFAULT_LANGUAGE, LANGUAGES, get_language, set_language, t
from .layout import build_city

WEB_DIR = Path(__file__).resolve().parent / "web"

# Wartość ustawienia → klucz tekstu w i18n (etykiety w menu daje labels()).
STYLES = {"noc": "style.noc", "neon": "style.neon", "mono": "style.mono"}
SPEEDS = {"stop": "speed.stop", "slow": "speed.slow", "normal": "speed.normal", "fast": "speed.fast"}
HEIGHTS = {"low": "height.low", "normal": "height.normal", "high": "height.high"}
REPO_LIMITS = {10: "repos.10", 25: "repos.25", 50: "repos.50", 0: "repos.all"}
FPS = {30: "fps.30", 60: "fps.60"}
MAIN_MONITOR, ALL_MONITORS = "main", "all"  # ustawienie „monitor”: te dwa albo identyfikator monitora


def labels(options: dict) -> dict:
    """Pozycje menu w bieżącym języku: {wartość ustawienia: etykieta}."""
    return {value: t(key) for value, key in options.items()}


@dataclass(frozen=True)
class Monitor:
    """Monitor w układzie systemu: id (stały dla danego monitora), nazwa i prostokąt w pikselach ekranu."""
    id: str
    name: str
    x: int
    y: int
    width: int
    height: int
    primary: bool = False


def pick_monitors(monitors: list[Monitor], choice: str) -> list[Monitor]:
    """Monitory, na których ma być tapeta. Odłączony monitor z ustawień → główny."""
    if not monitors:
        return []
    if choice == ALL_MONITORS:
        return list(monitors)
    chosen = [m for m in monitors if m.id == choice]
    return chosen or [next((m for m in monitors if m.primary), monitors[0])]


def bounding_box(monitors: list[Monitor]) -> tuple[int, int, int, int]:
    """(x, y, szerokość, wysokość) prostokąta obejmującego wszystkie podane monitory."""
    left = min(m.x for m in monitors)
    top = min(m.y for m in monitors)
    right = max(m.x + m.width for m in monitors)
    bottom = max(m.y + m.height for m in monitors)
    return left, top, right - left, bottom - top


def monitor_choices(monitors: list[Monitor]) -> dict[str, str]:
    """Pozycje menu „Monitor z tapetą”: główny, każdy monitor osobno i wszystkie naraz."""
    options = {MAIN_MONITOR: t("monitor.main")}
    seen: dict[str, int] = {}
    for m in monitors:
        label = f"{m.name} ({m.width}×{m.height}{t('monitor.primary_suffix') if m.primary else ''})"
        seen[label] = seen.get(label, 0) + 1
        options[m.id] = label if seen[label] == 1 else f"{label} #{seen[label]}"
    options[ALL_MONITORS] = t("monitor.all")
    return options


def data_dir() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Kodopolis"
    appdata = os.environ.get("APPDATA")
    return Path(appdata) / "Kodopolis" if appdata else Path.home() / ".kodopolis"


def cache_dir() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "Kodopolis"
    local = os.environ.get("LOCALAPPDATA")
    return Path(local) / "Kodopolis" / "repos" if local else Path.home() / ".kodopolis" / "repos"


@dataclass
class Settings:
    user: str = ""
    token: str = ""  # opcjonalny token GitHub – nigdy nie trafia do strony
    style: str = "noc"
    speed: str = "slow"
    height: str = "normal"
    max_repos: int = 25
    include_forks: bool = False
    show_labels: bool = True
    fps: int = 30
    wallpaper: bool = True
    monitor: str = MAIN_MONITOR  # „main”, „all” albo identyfikator monitora (pick_monitors)
    language: str = DEFAULT_LANGUAGE  # "en" (domyślnie) albo "pl"

    CHOICES = {"style": STYLES, "speed": SPEEDS, "height": HEIGHTS, "max_repos": REPO_LIMITS, "fps": FPS,
               "language": LANGUAGES}

    @classmethod
    def load(cls, path: Path) -> "Settings":
        s = cls()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return s
        if not isinstance(data, dict):
            return s
        for key, default in asdict(cls()).items():
            value = data.get(key)
            if value is None or type(value) is not type(default):
                continue
            if key in cls.CHOICES and value not in cls.CHOICES[key]:
                continue
            setattr(s, key, value)
        return s

    def save(self, path: Path) -> None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(path)
        except OSError:
            pass

    def public(self) -> dict:
        data = asdict(self)
        data.pop("token")
        return data


@dataclass
class Status:
    busy: bool = False
    text: str = ""
    error: str = ""
    done: int = 0
    total: int = 0


class Core:
    def __init__(self, directory: Optional[Path] = None, cache: Optional[Path] = None,
                 lister: Callable = list_repos, analyzer: Callable = analyze_repo) -> None:
        self.dir = directory or data_dir()
        self.cache = cache or cache_dir()
        self.settings_path = self.dir / "settings.json"
        self.city_path = self.dir / "city.json"
        self.settings = Settings.load(self.settings_path)
        set_language(self.settings.language)
        self.status = Status()
        self.city: Optional[dict] = None
        try:
            self.city = json.loads(self.city_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.city = None
        self.version = 1  # rośnie przy każdej zmianie – strona wtedy pobiera nowe dane
        self.lister = lister
        self.analyzer = analyzer
        self.listeners: list[Callable[[], None]] = []
        self._lock = threading.Lock()
        self._worker: Optional[threading.Thread] = None
        self._cancel = threading.Event()
        self.server: Optional[ThreadingHTTPServer] = None
        # Klucz dla okienek z polem (Windows): tylko one mogą zmieniać ustawienia przez serwer.
        self.secret = secrets.token_urlsafe(24)
        # Aktualizacje: znalezione wydanie zostaje w menu, a notice to komunikat do pokazania raz.
        self.update_release: Optional[updates.Release] = None
        self.update_notice: Optional[tuple[str, str]] = None  # (tytuł, treść)
        self._update_announced = ""
        self._stop_updates = threading.Event()
        self.update_status = ""  # postęp aktualizacji jednym kliknięciem (pusty, gdy nic się nie dzieje)
        selfupdate.language = get_language

    # ---------- zmiany ----------

    def _changed(self) -> None:
        with self._lock:
            self.version += 1
        for listener in list(self.listeners):
            try:
                listener()
            except Exception:  # odbiorca (np. menu) nie może przerwać odświeżania
                pass

    def update(self, **changes: Any) -> None:
        """Zmienia ustawienia i zapisuje je od razu."""
        refresh = False
        for key, value in changes.items():
            if not hasattr(self.settings, key):
                raise KeyError(key)
            if key in ("user", "include_forks", "max_repos", "token") and getattr(self.settings, key) != value:
                refresh = True
            setattr(self.settings, key, value)
            if key == "language":
                set_language(value)
        self.settings.save(self.settings_path)
        self._changed()
        if refresh and self.settings.user:
            self.refresh()

    # ---------- odświeżanie ----------

    def refresh(self) -> None:
        """Pobiera repozytoria użytkownika i buduje miasto od nowa (w tle)."""
        if not self.settings.user:
            return
        if self._worker and self._worker.is_alive():
            self._cancel.set()
            self._worker.join(5)
        self._cancel = threading.Event()
        self._worker = threading.Thread(target=self._refresh, args=(self._cancel,), name="refresh", daemon=True)
        self._worker.start()

    def _set_status(self, **fields: Any) -> None:
        for key, value in fields.items():
            setattr(self.status, key, value)
        self._changed()

    def _refresh(self, cancel: threading.Event) -> None:
        s = self.settings
        user = s.user
        self._set_status(busy=True, error="", text=t("status.listing", user=user), done=0, total=0)
        try:
            repos = self.lister(user, s.token or None, s.include_forks)
        except GitHubError as error:
            self._set_status(busy=False, error=str(error), text="")
            return
        if s.max_repos:
            repos = repos[: s.max_repos]
        if not repos:
            self._set_status(busy=False, error=t("status.no_repos", user=user), text="")
            return
        stats = []
        failed = []
        for i, info in enumerate(repos):
            if cancel.is_set():
                return
            self._set_status(text=t("status.analyzing", i=i + 1, n=len(repos), name=info.name), done=i, total=len(repos))
            try:
                stats.append(self.analyzer(info, self.cache))
            except Exception:  # jedno zepsute repozytorium nie psuje całego miasta
                failed.append(info.name)
        if cancel.is_set():
            return
        now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        city = build_city(user, stats, generated=now)
        self.city = city
        try:
            self.dir.mkdir(parents=True, exist_ok=True)
            self.city_path.write_text(json.dumps(city, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
        note = t("status.skipped", names=", ".join(failed)) if failed else ""
        lines = f"{city['totalLines']:,}".replace(",", " ")
        self._set_status(busy=False, error="", done=len(repos), total=len(repos),
                         text=t("status.summary", repos=len(city["districts"]), files=city["totalFiles"],
                                lines=lines) + note)

    # ---------- serwer ----------

    def state(self) -> dict:
        return {"version": self.version, "app": __version__, "settings": self.settings.public(),
                "status": asdict(self.status),
                "cityId": f"{self.city.get('user')}|{self.city.get('generated')}" if self.city else ""}

    def start_server(self) -> str:
        core = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args) -> None:
                pass

            def _send(self, code: int, body: bytes, kind: str) -> None:
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self) -> None:
                path = urlparse(self.path).path
                if path == "/api/state":
                    return self._send(200, json.dumps(core.state()).encode(), "application/json")
                if path == "/api/city":
                    body = json.dumps(core.city or {}, ensure_ascii=False).encode("utf-8")
                    return self._send(200, body, "application/json; charset=utf-8")
                name = "index.html" if path in ("/", "") else path.lstrip("/")
                target = (WEB_DIR / name).resolve()
                if WEB_DIR.resolve() not in target.parents or not target.is_file():
                    return self._send(404, b"", "text/plain")
                kind = "text/javascript" if target.suffix == ".js" else (
                    mimetypes.guess_type(target.name)[0] or "application/octet-stream")
                self._send(200, target.read_bytes(), kind)

            def do_POST(self) -> None:
                """Zapis nazwy użytkownika albo tokenu z okienka prompt.html (tylko z kluczem)."""
                from .github import valid_login
                if urlparse(self.path).path != "/api/set":
                    return self._send(404, b"", "text/plain")
                try:
                    length = min(int(self.headers.get("Content-Length") or 0), 4096)
                    data = json.loads(self.rfile.read(length).decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    return self._send(400, b"", "text/plain")
                if not isinstance(data, dict) or not secrets.compare_digest(str(data.get("k", "")), core.secret):
                    return self._send(403, b"", "text/plain")
                field, value = data.get("field"), str(data.get("value", "")).strip()
                if field == "user":
                    value = value.lstrip("@")
                    if value and not valid_login(value):
                        return self._send(422, json.dumps({"error": t("gh.invalid_login")})
                                          .encode(), "application/json")
                    if value == core.settings.user and value:
                        core.refresh()
                    else:
                        core.update(user=value)
                elif field == "token":
                    core.update(token=value)
                else:
                    return self._send(400, b"", "text/plain")
                self._send(200, b"{}", "application/json")

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, name="server", daemon=True).start()
        return f"http://127.0.0.1:{self.server.server_address[1]}/"

    # ---------- aktualizacje ----------

    def check_updates(self, manual: bool = False) -> None:
        """Sprawdza w tle; wynik trafia do update_release / update_notice i wywołuje odbiorców zmian."""
        def done(found: Optional[updates.Release], error: Optional[str]) -> None:
            if found:
                self.update_release = found
                if manual or found.version != self._update_announced:
                    self._update_announced = found.version
                    self.update_notice = (t("upd.new_title", version=found.version), t("upd.new_text"))
            elif manual:
                self.update_notice = ("Kodopolis", error or t("upd.latest", version=__version__))
            self._changed()

        updates.check_in_background(REPO, APP_NAME, __version__, done)

    def install_update(self, open_url: Callable[[str], None], quit_app: Callable[[], None]) -> None:
        """Pobiera nową wersję, podmienia aplikację i uruchamia ją ponownie (bez możliwości: przeglądarka).

        quit_app jest wołane z wątku aktualizacji: interfejs sam przenosi zamknięcie do swojego wątku.
        """
        if not self.update_release:
            return

        def status(text: str) -> None:
            self.update_status = text
            self._changed()

        def failed(text: str) -> None:
            self.update_status = ""
            self.update_notice = ("Kodopolis", text)
            self._changed()

        selfupdate.update_or_open(self.update_release, open_url, status, quit_app, on_failed=failed)

    def start_update_checks(self, every: float = 24 * 60 * 60) -> None:
        """Kodopolis działa w tle całymi dniami: sprawdza przy starcie i raz na dobę."""
        if not updates.auto_check_allowed():
            return

        def loop() -> None:
            while not self._stop_updates.wait(5 if first[0] else every):
                first[0] = False
                self.check_updates()

        first = [True]
        threading.Thread(target=loop, name="update-loop", daemon=True).start()

    def stop(self) -> None:
        self._stop_updates.set()
        self._cancel.set()
        if self.server:
            self.server.shutdown()
