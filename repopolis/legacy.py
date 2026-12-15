"""Przejście ze starej nazwy (Kodopolis, do wersji 1.5) na Repopolis.

Przy starcie przenosi ustawienia, zapisane miasto i pamięć podręczną repozytoriów do folderów
z nową nazwą oraz zamienia stary wpis startu przy logowaniu na nowy. Każdy krok wykonuje się raz:
gdy starych danych już nie ma, nic się nie dzieje.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from typing import Callable, Optional

OLD = "Kodopolis"
NEW = "Repopolis"
OLD_LABEL = "pl.smileyy.kodopolis"
OLD_RUN_VALUE = "Kodopolis"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def folder_pairs(platform: Optional[str] = None, home: Optional[Path] = None,
                 env: Optional[dict] = None) -> list[tuple[Path, Path]]:
    """(stary folder, nowy folder) dla tego systemu."""
    platform = platform or sys.platform
    home = home or Path.home()
    env = os.environ if env is None else env
    if platform == "darwin":
        library = home / "Library"
        return [(library / "Application Support" / OLD, library / "Application Support" / NEW),
                (library / "Caches" / OLD, library / "Caches" / NEW)]
    pairs = [(home / f".{OLD.lower()}", home / f".{NEW.lower()}")]
    for var in ("APPDATA", "LOCALAPPDATA"):
        if env.get(var):
            base = Path(env[var])
            pairs.append((base / OLD, base / NEW))
    return pairs


def move_folder(old: Path, new: Path) -> bool:
    """Przenosi folder, jeśli nowego jeszcze nie ma. Zwraca True, gdy coś przeniesiono."""
    if new.exists() or not old.is_dir():
        return False
    try:
        old.rename(new)
    except OSError:
        try:
            shutil.copytree(old, new)
        except OSError:
            return False
    return True


def migrate_folders(**kwargs) -> int:
    return sum(move_folder(old, new) for old, new in folder_pairs(**kwargs))


def old_agent_path(home: Optional[Path] = None) -> Path:
    return (home or Path.home()) / "Library" / "LaunchAgents" / f"{OLD_LABEL}.plist"


def migrate_mac_login(enable: Callable[[bool], None], home: Optional[Path] = None) -> bool:
    """Usuwa stary agent startu i włącza nowy przez `enable` (mac.set_login)."""
    old = old_agent_path(home)
    if not old.exists():
        return False
    old.unlink()
    enable(True)
    return True


def migrate_windows_login(enable: Callable[[bool], None]) -> bool:
    """Usuwa starą wartość „Kodopolis” z klucza Run i włącza nowy wpis przez `enable` (win.set_login)."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                            winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
            winreg.QueryValueEx(key, OLD_RUN_VALUE)
            winreg.DeleteValue(key, OLD_RUN_VALUE)
    except OSError:
        return False
    enable(True)
    return True


def migrate() -> None:
    """Wywoływane raz przy starcie, przed wczytaniem ustawień. Błędy nie zatrzymują startu."""
    try:
        migrate_folders()
    except OSError as error:
        print(f"⚠️  {error}")
    try:
        if sys.platform == "darwin":
            from .mac import set_login
            migrate_mac_login(set_login)
        elif sys.platform == "win32":
            from .win import autostart_available, set_login
            if autostart_available():
                migrate_windows_login(set_login)
    except (OSError, ImportError) as error:
        print(f"⚠️  {error}")
