"""Moduły systemowe dają się wczytać na swoim systemie (na innych testy są pomijane)."""

import sys

import pytest

from kodopolis.icons import app_icon, tray_icon


def test_icons():
    assert app_icon(256).size == (256, 256) and tray_icon().size == (64, 64)


@pytest.mark.skipif(sys.platform != "darwin", reason="tylko macOS")
def test_mac_module(tmp_path, monkeypatch):
    from kodopolis import mac
    monkeypatch.setattr(mac, "LAUNCH_AGENT", tmp_path / "agent.plist")
    assert not mac.login_enabled()
    mac.set_login(True)
    assert mac.login_enabled() and b"RunAtLoad" in (tmp_path / "agent.plist").read_bytes()
    mac.set_login(False)
    assert not mac.login_enabled()


@pytest.mark.skipif(sys.platform != "win32", reason="tylko Windows")
def test_windows_module():
    import webview  # noqa: F401

    from kodopolis import win
    assert callable(win.pin_to_desktop) and win.desktop_layer() is not None
    assert not win.autostart_available()  # z Pythona (nie .exe) autostart jest wyłączony
