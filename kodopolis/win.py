"""Windows: ikona w zasobniku obok zegara (odpowiednik paska menu na Macu) i tapeta.

Tapeta to okno WebView2 (pywebview) przypięte pod ikony pulpitu – tak samo jak robią to programy
z animowanymi tapetami: Progman dostaje komunikat 0x052C, który tworzy warstwę „WorkerW” między
tapetą a ikonami, i nasze okno staje się jej dzieckiem. Działa też w Windows 11 24H2, gdzie ta
warstwa jest dzieckiem Progman.
"""

from __future__ import annotations

import ctypes
import os
import sys
import threading
import webbrowser
from ctypes import wintypes
from typing import Optional

from . import __version__, selfupdate
from .core import (FPS, HEIGHTS, REPO_LIMITS, SPEEDS, STYLES, Core, Monitor, Settings, bounding_box, data_dir,
                   labels, monitor_choices, pick_monitors)
from .i18n import LANGUAGES, get_language, set_language, t

REPO_URL = "https://github.com/SmileyyPK/Kodopolis"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = "Kodopolis"

user32 = ctypes.WinDLL("user32", use_last_error=True) if sys.platform == "win32" else None
if user32 is not None:
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.FindWindowW.restype = wintypes.HWND
    user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    user32.FindWindowExW.restype = wintypes.HWND
    user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
    user32.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
                                           wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
    user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
    user32.SetParent.restype = wintypes.HWND
    user32.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
    user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
    user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                    ctypes.c_int, wintypes.UINT]
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    user32.GetParent.restype = wintypes.HWND
    user32.GetParent.argtypes = [wintypes.HWND]
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]

    class MONITORINFOEXW(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT), ("rcWork", wintypes.RECT),
                    ("dwFlags", wintypes.DWORD), ("szDevice", wintypes.WCHAR * 32)]

    MONITORENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC,
                                         ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
    user32.EnumDisplayMonitors.argtypes = [wintypes.HDC, ctypes.POINTER(wintypes.RECT), MONITORENUMPROC,
                                           wintypes.LPARAM]
    user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(MONITORINFOEXW)]

GWL_STYLE, GWL_EXSTYLE = -16, -20
WS_CHILD, WS_POPUP, WS_CAPTION, WS_THICKFRAME = 0x40000000, 0x80000000, 0x00C00000, 0x00040000
WS_EX_TOOLWINDOW, WS_EX_APPWINDOW, WS_EX_NOACTIVATE = 0x80, 0x40000, 0x08000000
SWP_NOACTIVATE, SWP_SHOWWINDOW, SWP_FRAMECHANGED = 0x0010, 0x0040, 0x0020


def desktop_layer() -> Optional[int]:
    """Uchwyt warstwy między tapetą a ikonami pulpitu (WorkerW) albo Progman."""
    progman = user32.FindWindowW("Progman", None)
    if not progman:
        return None
    result = ctypes.c_size_t()
    user32.SendMessageTimeoutW(progman, 0x052C, 0xD, 0x1, 0, 1000, ctypes.byref(result))
    user32.SendMessageTimeoutW(progman, 0x052C, 0, 0, 0, 1000, ctypes.byref(result))
    found: list[int] = []

    def visit(top, _lparam):
        if user32.FindWindowExW(top, None, "SHELLDLL_DefView", None):
            worker = user32.FindWindowExW(None, top, "WorkerW", None)
            if worker:
                found.append(worker)
        return True

    user32.EnumWindows(WNDENUMPROC(visit), 0)
    if found:
        return found[0]
    worker = user32.FindWindowExW(progman, None, "WorkerW", None)  # Windows 11 24H2
    return worker or progman


def list_monitors() -> list[Monitor]:
    """Monitory z WinAPI; id to nazwa urządzenia (np. \\\\.\\DISPLAY2), główny na początku."""
    found: list[Monitor] = []

    def visit(handle, _hdc, _rect, _lparam):
        info = MONITORINFOEXW()
        info.cbSize = ctypes.sizeof(info)
        if user32.GetMonitorInfoW(handle, ctypes.byref(info)):
            rc = info.rcMonitor
            device = info.szDevice
            digits = "".join(ch for ch in device if ch.isdigit())
            found.append(Monitor(device, f"Monitor {digits}" if digits else "Monitor", rc.left, rc.top,
                                 rc.right - rc.left, rc.bottom - rc.top, bool(info.dwFlags & 1)))
        return True

    user32.EnumDisplayMonitors(None, None, MONITORENUMPROC(visit), 0)
    return sorted(found, key=lambda m: (not m.primary, m.x, m.y))


def _rect(hwnd: int) -> tuple[int, int, int, int]:
    rc = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rc))
    return rc.left, rc.top, rc.right - rc.left, rc.bottom - rc.top


def wallpaper_rect(choice: str) -> Optional[tuple[int, int, int, int]]:
    """Prostokąt tapety w pikselach ekranu: wybrany monitor albo wszystkie (pick_monitors)."""
    picked = pick_monitors(list_monitors(), choice)
    return bounding_box(picked) if picked else None


_pinned_parent: Optional[int] = None


def is_pinned(hwnd: int, choice: str) -> bool:
    """Czy okno nadal jest tapetą na właściwym miejscu (Explorer mógł się zrestartować, pywebview zmienić rozmiar,
    a monitory się zmienić)."""
    parent = user32.GetParent(hwnd)
    if not parent or parent != _pinned_parent or not user32.IsWindow(parent):
        return False
    target = wallpaper_rect(choice)
    return target is None or _rect(hwnd) == target


def pin_to_desktop(hwnd: int, choice: str) -> bool:
    """Robi z okna tapetę: dziecko warstwy pulpitu, bez ramki, na wybranym monitorze (albo na wszystkich)."""
    global _pinned_parent
    parent = desktop_layer()
    if not parent:
        return False
    style = user32.GetWindowLongPtrW(hwnd, GWL_STYLE)
    style = (style & ~(WS_POPUP | WS_CAPTION | WS_THICKFRAME)) | WS_CHILD
    user32.SetWindowLongPtrW(hwnd, GWL_STYLE, style)
    ex = user32.GetWindowLongPtrW(hwnd, GWL_EXSTYLE)
    user32.SetWindowLongPtrW(hwnd, GWL_EXSTYLE, (ex & ~WS_EX_APPWINDOW) | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
    user32.SetParent(hwnd, parent)
    _pinned_parent = parent
    target = wallpaper_rect(choice) or (user32.GetSystemMetrics(76), user32.GetSystemMetrics(77),
                                        user32.GetSystemMetrics(78), user32.GetSystemMetrics(79))
    # Dziecko warstwy pulpitu ma współrzędne liczone od jej lewego górnego rogu (początek ekranu wirtualnego).
    px, py, _, _ = _rect(parent)
    x, y, width, height = target
    user32.SetWindowPos(hwnd, None, x - px, y - py, width, height,
                        SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED)
    return True


# ---------- autostart ----------

def autostart_available() -> bool:
    return bool(getattr(sys, "frozen", False))


def login_enabled() -> bool:
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            return bool(winreg.QueryValueEx(key, RUN_VALUE)[0])
    except OSError:
        return False


def set_login(enabled: bool) -> None:
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, RUN_VALUE, 0, winreg.REG_SZ, f'"{sys.executable}"')
        else:
            try:
                winreg.DeleteValue(key, RUN_VALUE)
            except FileNotFoundError:
                pass


# ---------- aplikacja ----------

class WindowsApp:
    def __init__(self, open_settings: bool = False) -> None:
        import webview
        self.webview = webview
        self.core = Core()
        self.url = self.core.start_server()
        self.wallpaper = None
        self.preview = None
        self.icon = None
        self.menu_language = get_language()  # menu zasobnika budujemy od nowa po zmianie języka
        self._stopping = threading.Event()
        self.open_settings = open_settings  # SmileyyHub --settings: po starcie rozwijamy menu zasobnika

    def run(self) -> None:
        wv = self.webview
        self.wallpaper = wv.create_window(t("window.wallpaper"), self.url, frameless=True, easy_drag=False,
                                          background_color="#070708", width=800, height=600,
                                          hidden=not self.core.settings.wallpaper, focus=False)
        self.core.listeners.append(self._changed)
        self.core.start_update_checks()
        wv.start(self._started, gui="edgechromium", private_mode=True)

    def _started(self) -> None:
        """Wątek pywebview po starcie: przypięcie tapety, zasobnik, pierwsze odświeżenie."""
        self._pin()
        # pywebview kończy przygotowanie okna już po tym wywołaniu (wraca wtedy do 800×600), Explorer może się
        # zrestartować, a monitory zmienić — co kilka sekund sprawdzamy i w razie potrzeby przypinamy ponownie.
        threading.Thread(target=self._keep_pinned, name="pin", daemon=True).start()
        threading.Thread(target=self._tray, name="tray", daemon=True).start()
        if self.core.settings.user and self.core.city is None:
            self.core.refresh()
        if not self.core.settings.user:
            self.ask("user")
        elif self.open_settings:
            threading.Thread(target=self.show_menu, name="menu", daemon=True).start()

    def show_menu(self) -> None:
        """Ustawienia Kodopolis są w menu zasobnika: gdy ikona już jest, prosimy ją o pokazanie menu,
        tak jak po kliknięciu prawym przyciskiem (komunikat trafia do wątku zasobnika)."""
        import time

        from pystray._util import win32 as tray_win32
        for _ in range(50):
            hwnd = getattr(self.icon, "_hwnd", None)
            if hwnd and self.icon.visible:
                time.sleep(0.3)
                tray_win32.PostMessage(hwnd, tray_win32.WM_NOTIFY, 0, tray_win32.WM_RBUTTONUP)
                return
            time.sleep(0.1)

    def _pin(self, only_if_needed: bool = False) -> None:
        if self.wallpaper is None or not self.core.settings.wallpaper:
            return
        try:
            hwnd = int(self.wallpaper.native.Handle.ToInt64())
        except Exception:
            return
        choice = self.core.settings.monitor
        if only_if_needed and is_pinned(hwnd, choice):
            return
        pin_to_desktop(hwnd, choice)

    def _keep_pinned(self) -> None:
        delay = 0.5
        while not self._stopping.wait(delay):
            try:
                self._pin(only_if_needed=True)
            except Exception:
                pass
            delay = min(delay * 2, 3.0)  # szybko po starcie, potem co 3 s

    def choose_monitor(self, value: str) -> None:
        self.core.update(monitor=value)
        self._pin()

    # ---------- zasobnik ----------

    def _tray(self) -> None:
        import pystray
        from PIL import Image

        from .icons import tray_icon
        image: Image.Image = tray_icon()
        self.icon = pystray.Icon("Kodopolis", image, "Kodopolis", self._menu())
        self.icon.run()

    def _changed(self) -> None:
        notice, self.core.update_notice = self.core.update_notice, None
        if notice and self.icon is not None:
            title, text = notice
            text = t("upd.new_text_tray") if self.core.update_release else text
            self.icon.notify(text, title)
        if self.icon is not None:
            s = self.core.status
            self.icon.title = (s.text if s.busy else s.error or "Kodopolis")[:120]
            if self.menu_language != get_language():
                self.menu_language = get_language()
                self.icon.menu = self._menu()  # setter pystray sam odświeża menu
            else:
                self.icon.update_menu()

    def _menu(self):
        import pystray
        Item, Menu = pystray.MenuItem, pystray.Menu
        core = self.core

        def choices(title, key, options):
            def make(value, label):
                return Item(label, lambda: core.update(**{key: value}),
                            checked=lambda _i: getattr(core.settings, key) == value, radio=True)
            return Item(title, Menu(*(make(v, l) for v, l in options.items())))

        def toggle(title, key):
            def flip():
                value = not getattr(core.settings, key)
                core.update(**{key: value})
                if key == "wallpaper":
                    self.show_wallpaper(value)
            return Item(title, flip, checked=lambda _i: getattr(core.settings, key))

        def monitor_item(value, label):
            return Item(label, lambda: self.choose_monitor(value),
                        checked=lambda _i: core.settings.monitor == value, radio=True)

        def status_text(_i):
            s = core.status
            return s.text if s.busy else (f"⚠ {s.error}" if s.error else (s.text or t("status.ready")))

        return Menu(
            Item(lambda _i: f"Kodopolis · @{core.settings.user}" if core.settings.user else "Kodopolis", None,
                 enabled=False),
            Item(status_text, None, enabled=False),
            Menu.SEPARATOR,
            Item(t("menu.user"), lambda: self.ask("user"), default=True),
            Item(t("menu.refresh"), lambda: core.refresh(), enabled=lambda _i: bool(core.settings.user)),
            Menu.SEPARATOR,
            choices(t("menu.style"), "style", labels(STYLES)),
            choices(t("menu.camera"), "speed", labels(SPEEDS)),
            choices(t("menu.height"), "height", labels(HEIGHTS)),
            choices(t("menu.repos"), "max_repos", labels(REPO_LIMITS)),
            choices(t("menu.fps"), "fps", labels(FPS)),
            toggle(t("menu.labels"), "show_labels"),
            toggle(t("menu.forks"), "include_forks"),
            Menu.SEPARATOR,
            toggle(t("menu.wallpaper"), "wallpaper"),
            Item(t("menu.monitor"), Menu(lambda: tuple(
                monitor_item(v, l) for v, l in monitor_choices(list_monitors()).items())),
                visible=lambda _i: len(list_monitors()) > 1),
            Item(t("menu.preview"), self.show_preview),
            Item(t("menu.token"), lambda: self.ask("token")),
            Item(t("menu.login_win"), self.toggle_login, checked=lambda _i: login_enabled(),
                 enabled=lambda _i: autostart_available()),
            choices(t("menu.language"), "language", LANGUAGES),
            Menu.SEPARATOR,
            Item(lambda _i: (core.update_status or
                             (selfupdate.t("install_version", version=core.update_release.version)
                              if core.update_release else t("menu.check_updates"))), self.update_clicked),
            Item(t("menu.about", version=__version__), lambda: webbrowser.open(REPO_URL)),
            Item(t("menu.quit"), self.quit),
        )

    # ---------- akcje ----------

    def update_clicked(self) -> None:
        if self.core.update_release:
            self.core.install_update(webbrowser.open, self.quit)  # quit() kończy proces z dowolnego wątku
        else:
            self.core.check_updates(manual=True)

    def ask(self, field: str) -> None:
        """Małe okno z polem (strona prompt.html) – pywebview nie ma własnych okien dialogowych."""
        url = f"{self.url}prompt.html?field={field}&k={self.core.secret}"
        self.webview.create_window("Kodopolis", url, width=460, height=300, resizable=False,
                                   background_color="#070708", on_top=True)

    def show_wallpaper(self, visible: bool) -> None:
        if self.wallpaper is None:
            return
        if visible:
            self.wallpaper.show()
            self._pin()
        else:
            self.wallpaper.hide()

    def show_preview(self) -> None:
        self.preview = self.webview.create_window(t("window.preview"), self.url, width=1200, height=720,
                                                  background_color="#070708")

    def toggle_login(self) -> None:
        try:
            set_login(not login_enabled())
        except OSError:
            pass

    def quit(self) -> None:
        self._stopping.set()
        self.core.stop()
        if self.icon is not None:
            self.icon.stop()
        for window in list(self.webview.windows):
            window.destroy()
        os._exit(0)


def dpi_aware() -> None:
    """Prawdziwe piksele monitorów: bez tego przy skalowaniu 125–150 % Windows podaje mniejsze wymiary
    i tapeta nie zakrywa całego ekranu."""
    try:
        if user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):  # PER_MONITOR_AWARE_V2
            return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.WinDLL("shcore").SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        user32.SetProcessDPIAware()


def run(open_settings: bool = False) -> None:
    dpi_aware()
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    global _mutex
    _mutex = kernel32.CreateMutexW(None, False, "Local\\Kodopolis-SmileyyPK")
    if ctypes.get_last_error() == 183:  # już działa
        set_language(Settings.load(data_dir() / "settings.json").language)
        user32.MessageBoxW(None, t("app.already_running"), "Kodopolis", 0x40)
        return
    WindowsApp(open_settings).run()


_mutex = None
