"""Repopolis: kod z GitHuba jako miasto 3D – animowana tapeta na macOS i Windows."""

try:  # plik dopisuje packaging/build.py na podstawie tagu wersji
    from ._build_version import VERSION as __version__
except ImportError:
    __version__ = "1.6.0"

REPO = "Repopolis"  # github.com/SmileyyPK/<REPO>: stąd sprawdzanie aktualizacji
APP_NAME = "Repopolis"  # nazwa plików w Releases
