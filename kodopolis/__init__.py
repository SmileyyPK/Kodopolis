"""Kodopolis: kod z GitHuba jako miasto 3D – animowana tapeta na macOS i Windows."""

try:  # plik dopisuje packaging/build.py na podstawie tagu wersji
    from ._build_version import VERSION as __version__
except ImportError:
    __version__ = "1.1.0"

REPO = "Kodopolis"  # github.com/SmileyyPK/<REPO>: stąd sprawdzanie aktualizacji
APP_NAME = "Kodopolis"  # nazwa plików w Releases
