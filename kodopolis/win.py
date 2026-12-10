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

from . import __version__
from .core import FPS, HEIGHTS, REPO_LIMITS, SPEEDS, STYLES, Core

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


def pin_to_desktop(hwnd: int) -> bool:
    """Robi z okna tapetę: dziecko warstwy pulpitu, bez ramki, na cały ekran wirtualny."""
    parent = desktop_layer()
    if not parent:
        return False
    style = user32.GetWindowLongPtrW(hwnd, GWL_STYLE)
    style = (style & ~(WS_POPUP | WS_CAPTION | WS_THICKFRAME)) | WS_CHILD
    user32.SetWindowLongPtrW(hwnd, GWL_STYLE, style)
    ex = user32.GetWindowLongPtrW(hwnd, GWL_EXSTYLE)
    user32.SetWindowLongPtrW(hwnd, GWL_EXSTYLE, (ex & ~WS_EX_APPWINDOW) | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
    user32.SetParent(hwnd, parent)
    width = user32.GetSystemMetrics(78)  # SM_CXVIRTUALSCREEN
    height = user32.GetSystemMetrics(79)  # SM_CYVIRTUALSCREEN
    user32.SetWindowPos(hwnd, None, 0, 0, width, height, SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED)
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
    def __init__(self) -> None:
        import webview
        self.webview = webview
        self.core = Core()
        self.url = self.core.start_server()
        self.wallpaper = None
        self.preview = None
        self.icon = None

    def run(self) -> None:
        wv = self.webview
        self.wallpaper = wv.create_window("Kodopolis – tapeta", self.url, frameless=True, easy_drag=False,
                                          background_color="#070708", width=800, height=600,
                                          hidden=not self.core.settings.wallpaper, focus=False)
        self.core.listeners.append(self._changed)
        self.core.start_update_checks()
        wv.start(self._started, gui="edgechromium", private_mode=True)

    def _started(self) -> None:
        """Wątek pywebview po starcie: przypięcie tapety, zasobnik, pierwsze odświeżenie."""
        self._pin()
        threading.Thread(target=self._tray, name="tray", daemon=True).start()
        if self.core.settings.user and self.core.city is None:
            self.core.refresh()
        if not self.core.settings.user:
            self.ask("user")

    def _pin(self) -> None:
        if self.wallpaper is None or not self.core.settings.wallpaper:
            return
        try:
            hwnd = int(self.wallpaper.native.Handle.ToInt64())
        except Exception:
            return
        pin_to_desktop(hwnd)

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
            text = "Kliknij ikonę prawym przyciskiem → Pobierz nową wersję." if self.core.update_release else text
            self.icon.notify(text, title)
        if self.icon is not None:
            s = self.core.status
            self.icon.title = (s.text if s.busy else s.error or "Kodopolis")[:120]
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

        def status_text(_i):
            s = core.status
            return s.text if s.busy else (f"⚠ {s.error}" if s.error else (s.text or "Gotowe"))

        return Menu(
            Item(lambda _i: f"Kodopolis · @{core.settings.user}" if core.settings.user else "Kodopolis", None,
                 enabled=False),
            Item(status_text, None, enabled=False),
            Menu.SEPARATOR,
            Item("Użytkownik GitHub…", lambda: self.ask("user"), default=True),
            Item("Odśwież dane", lambda: core.refresh(), enabled=lambda _i: bool(core.settings.user)),
            Menu.SEPARATOR,
            choices("Styl", "style", STYLES),
            choices("Kamera", "speed", SPEEDS),
            choices("Wysokość budynków", "height", HEIGHTS),
            choices("Liczba repozytoriów", "max_repos", REPO_LIMITS),
            choices("Płynność", "fps", FPS),
            toggle("Nazwy dzielnic", "show_labels"),
            toggle("Uwzględniaj forki", "include_forks"),
            Menu.SEPARATOR,
            toggle("Pokazuj tapetę", "wallpaper"),
            Item("Podgląd w oknie", self.show_preview),
            Item("Token GitHub…", lambda: self.ask("token")),
            Item("Uruchamiaj przy starcie Windowsa", self.toggle_login, checked=lambda _i: login_enabled(),
                 enabled=lambda _i: autostart_available()),
            Menu.SEPARATOR,
            Item(lambda _i: (f"Pobierz nową wersję {core.update_release.version}…" if core.update_release
                             else "Sprawdź aktualizacje…"), self.update_clicked),
            Item(f"O Kodopolis (v{__version__})", lambda: webbrowser.open(REPO_URL)),
            Item("Zakończ", self.quit),
        )

    # ---------- akcje ----------

    def update_clicked(self) -> None:
        if self.core.update_release:
            webbrowser.open(self.core.update_release.download_url)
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
        self.preview = self.webview.create_window("Kodopolis – podgląd", self.url, width=1200, height=720,
                                                  background_color="#070708")

    def toggle_login(self) -> None:
        try:
            set_login(not login_enabled())
        except OSError:
            pass

    def quit(self) -> None:
        self.core.stop()
        if self.icon is not None:
            self.icon.stop()
        for window in list(self.webview.windows):
            window.destroy()
        os._exit(0)


def run() -> None:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    global _mutex
    _mutex = kernel32.CreateMutexW(None, False, "Local\\Kodopolis-SmileyyPK")
    if ctypes.get_last_error() == 183:  # już działa
        user32.MessageBoxW(None, "Kodopolis już działa. Ikona jest w zasobniku obok zegara.", "Kodopolis", 0x40)
        return
    WindowsApp().run()


_mutex = None
