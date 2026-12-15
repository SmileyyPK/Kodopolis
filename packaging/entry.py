"""Punkt startowy wersji do pobrania (PyInstaller)."""
import os
import sys

if sys.platform not in ("darwin", "win32"):
    sys.exit("Repopolis runs on macOS and Windows.")

if os.environ.get("SMOKE_TEST"):  # CI: czy spakowana aplikacja ma wszystkie moduły i pliki strony
    import certifi
    import dulwich.porcelain  # noqa: F401

    import repopolis.updates  # noqa: F401

    from repopolis import __version__
    from repopolis.core import WEB_DIR, Core
    from repopolis.layout import build_city

    for name in ("index.html", "city.js", "prompt.html", "vendor/three.module.min.js"):
        if not (WEB_DIR / name).is_file():
            sys.exit(f"Brak pliku strony: {name}")
    if sys.platform == "darwin":
        import WebKit  # noqa: F401

        import repopolis.mac  # noqa: F401
    else:
        import pystray  # noqa: F401
        import webview  # noqa: F401

        import repopolis.win  # noqa: F401
    if not os.path.exists(certifi.where()):
        sys.exit("Brak certyfikatów certifi (sprawdzanie aktualizacji)")
    build_city("test", [])
    print("Repopolis", __version__, "OK")
    sys.exit(0)

from repopolis.__main__ import main  # noqa: E402,F401  (uruchamia aplikację)
