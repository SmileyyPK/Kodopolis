"""Punkt startowy wersji do pobrania (PyInstaller)."""
import os
import sys

if sys.platform not in ("darwin", "win32"):
    sys.exit("Kodopolis działa na macOS i Windowsie.")

if os.environ.get("SMOKE_TEST"):  # CI: czy spakowana aplikacja ma wszystkie moduły i pliki strony
    import certifi
    import dulwich.porcelain  # noqa: F401

    import kodopolis.updates  # noqa: F401

    from kodopolis import __version__
    from kodopolis.core import WEB_DIR, Core
    from kodopolis.layout import build_city

    for name in ("index.html", "city.js", "prompt.html", "vendor/three.module.min.js"):
        if not (WEB_DIR / name).is_file():
            sys.exit(f"Brak pliku strony: {name}")
    if sys.platform == "darwin":
        import WebKit  # noqa: F401

        import kodopolis.mac  # noqa: F401
    else:
        import pystray  # noqa: F401
        import webview  # noqa: F401

        import kodopolis.win  # noqa: F401
    if not os.path.exists(certifi.where()):
        sys.exit("Brak certyfikatów certifi (sprawdzanie aktualizacji)")
    build_city("test", [])
    print("Kodopolis", __version__, "OK")
    sys.exit(0)

from kodopolis.__main__ import main  # noqa: E402,F401  (uruchamia aplikację)
