"""Translations: English by default, Polish on request, the setting persists and both languages are complete."""
import json
import re
from pathlib import Path

from kodopolis import i18n
from kodopolis.core import FPS, HEIGHTS, REPO_LIMITS, SPEEDS, STYLES, Core, Settings, labels, monitor_choices
from kodopolis.i18n import LANGUAGES, STRINGS, get_language, set_language, t

WEB = Path(__file__).resolve().parents[1] / "kodopolis" / "web"


def placeholders(text: str) -> set[str]:
    return set(re.findall(r"{(\w+)}", text))


def test_default_language_is_english(tmp_path):
    assert Settings().language == "en"
    Core(tmp_path / "data", tmp_path / "cache")
    assert get_language() == "en"
    assert t("menu.quit") == "Quit"
    assert labels(SPEEDS)["slow"] == "Slow"


def test_old_settings_without_language_get_english(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"user": "ktos", "style": "neon"}), encoding="utf-8")
    s = Settings.load(path)
    assert s.language == "en" and s.user == "ktos"


def test_unknown_language_is_ignored(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"language": "de"}), encoding="utf-8")
    assert Settings.load(path).language == "en"
    set_language("de")
    assert get_language() == "en"


def test_switching_to_polish_changes_texts(tmp_path):
    core = Core(tmp_path / "data", tmp_path / "cache")
    core.update(language="pl")
    assert get_language() == "pl"
    assert t("menu.quit") == "Zakończ"
    assert labels(STYLES)["noc"] == "Noc (czerń i czerwień)"
    assert monitor_choices([])["main"] == "Główny monitor"
    assert core.state()["settings"]["language"] == "pl"  # strona (city.js, prompt.html) czyta język stąd
    core.update(language="en")
    assert t("menu.quit") == "Quit"


def test_language_setting_persists(tmp_path):
    core = Core(tmp_path / "data", tmp_path / "cache")
    core.update(language="pl")
    set_language("en")
    again = Core(tmp_path / "data", tmp_path / "cache")
    assert again.settings.language == "pl" and get_language() == "pl"


def test_every_key_in_both_languages():
    assert set(STRINGS) == set(LANGUAGES)
    assert set(STRINGS["en"]) == set(STRINGS["pl"])
    assert all(STRINGS[lang][key].strip() for lang in STRINGS for key in STRINGS[lang])


def test_placeholders_match():
    for key, text in STRINGS["en"].items():
        assert placeholders(text) == placeholders(STRINGS["pl"][key]), key


def test_menu_choices_have_texts():
    for options in (STYLES, SPEEDS, HEIGHTS, REPO_LIMITS, FPS):
        for key in options.values():
            assert key in STRINGS["en"]


def test_web_pages_have_both_languages():
    for name in ("city.js", "prompt.html"):
        source = (WEB / name).read_text(encoding="utf-8")
        assert re.search(r"\ben: {", source) and re.search(r"\bpl: {", source), name
        assert "settings.language" in source, name


def test_t_falls_back_to_english_for_missing_key(monkeypatch):
    monkeypatch.setitem(i18n.STRINGS, "pl", {})
    set_language("pl")
    assert t("menu.quit") == "Quit"
