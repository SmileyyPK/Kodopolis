"""Dawna nazwa (Kodopolis): dane, pamięć podręczna i autostart przechodzą na Repopolis."""
from pathlib import Path

from repopolis import legacy


def test_mac_moves_settings_and_cache(tmp_path: Path) -> None:
    support = tmp_path / "Library" / "Application Support" / "Kodopolis"
    caches = tmp_path / "Library" / "Caches" / "Kodopolis"
    support.mkdir(parents=True)
    caches.mkdir(parents=True)
    (support / "settings.json").write_text("{}", encoding="utf-8")
    assert legacy.migrate_folders(platform="darwin", home=tmp_path) == 2
    assert (tmp_path / "Library" / "Application Support" / "Repopolis" / "settings.json").exists()
    assert (tmp_path / "Library" / "Caches" / "Repopolis").is_dir()
    assert not support.exists() and not caches.exists()


def test_windows_moves_appdata_folders(tmp_path: Path) -> None:
    env = {"APPDATA": str(tmp_path / "Roaming"), "LOCALAPPDATA": str(tmp_path / "Local")}
    (tmp_path / "Roaming" / "Kodopolis").mkdir(parents=True)
    (tmp_path / "Local" / "Kodopolis" / "repos").mkdir(parents=True)
    assert legacy.migrate_folders(platform="win32", home=tmp_path, env=env) == 2
    assert (tmp_path / "Roaming" / "Repopolis").is_dir()
    assert (tmp_path / "Local" / "Repopolis" / "repos").is_dir()


def test_keeps_new_folder_when_both_exist(tmp_path: Path) -> None:
    old, new = tmp_path / "Kodopolis", tmp_path / "Repopolis"
    old.mkdir()
    new.mkdir()
    assert not legacy.move_folder(old, new)
    assert old.exists()


def test_mac_login_replaces_old_agent(tmp_path: Path) -> None:
    old = legacy.old_agent_path(tmp_path)
    old.parent.mkdir(parents=True)
    old.write_bytes(b"old")
    calls = []
    assert legacy.migrate_mac_login(calls.append, home=tmp_path)
    assert not old.exists() and calls == [True]


def test_mac_login_without_old_agent_does_nothing(tmp_path: Path) -> None:
    calls = []
    assert not legacy.migrate_mac_login(calls.append, home=tmp_path)
    assert calls == []
