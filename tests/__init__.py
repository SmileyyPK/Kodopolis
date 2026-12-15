"""Testy działają w tymczasowym katalogu domowym.

Dzięki temu żaden test nie dotknie prawdziwych ustawień, historii ani autostartu
(np. przeniesienia danych ze starej nazwy aplikacji przy starcie).
"""

import os
import tempfile
from pathlib import Path

_HOME = Path(tempfile.mkdtemp(prefix="smileyy-tests-home-"))
os.environ["HOME"] = str(_HOME)
os.environ["USERPROFILE"] = str(_HOME)
os.environ["APPDATA"] = str(_HOME / "AppData" / "Roaming")
os.environ["LOCALAPPDATA"] = str(_HOME / "AppData" / "Local")
os.environ["XDG_CONFIG_HOME"] = str(_HOME / ".config")
