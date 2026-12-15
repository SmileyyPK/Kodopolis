"""Moduły systemowe dają się wczytać na swoim systemie (na innych testy są pomijane)."""

import sys

import pytest

from repopolis.icons import app_icon, tray_icon


def test_icons():
    assert app_icon(256).size == (256, 256) and tray_icon().size == (64, 64)


@pytest.mark.skipif(sys.platform != "darwin", reason="tylko macOS")
def test_mac_module(tmp_path, monkeypatch):
    from repopolis import mac
    monkeypatch.setattr(mac, "LAUNCH_AGENT", tmp_path / "agent.plist")
    assert not mac.login_enabled()
    mac.set_login(True)
    assert mac.login_enabled() and b"RunAtLoad" in (tmp_path / "agent.plist").read_bytes()
    mac.set_login(False)
    assert not mac.login_enabled()


@pytest.mark.skipif(sys.platform != "win32", reason="tylko Windows")
def test_windows_module():
    import webview  # noqa: F401

    from repopolis import win
    assert callable(win.pin_to_desktop) and win.desktop_layer() is not None
    monitors = win.list_monitors()
    assert monitors and monitors[0].primary and all(m.width > 0 and m.height > 0 for m in monitors)
    assert win.wallpaper_rect("main")[2:] == (monitors[0].width, monitors[0].height)
    assert not win.autostart_available()  # z Pythona (nie .exe) autostart jest wyłączony


def test_hub_arguments(tmp_path, monkeypatch):
    """SmileyyHub: --language zapisuje język w settings.json, --settings trafia do run()."""
    from repopolis import __main__ as entry
    from repopolis.core import Settings
    module = "repopolis.mac" if sys.platform == "darwin" else "repopolis.win"
    if sys.platform not in ("darwin", "win32"):
        pytest.skip("tylko macOS i Windows")
    calls = []
    monkeypatch.setattr("repopolis.core.data_dir", lambda: tmp_path)
    monkeypatch.setattr(f"{module}.run", lambda open_settings=False: calls.append(open_settings))
    monkeypatch.setattr("sys.argv", ["repopolis", "--language", "pl", "--settings"])
    entry.main()
    assert calls == [True]
    assert Settings.load(tmp_path / "settings.json").language == "pl"
    monkeypatch.setattr("sys.argv", ["repopolis"])
    entry.main()
    assert calls == [True, False]
