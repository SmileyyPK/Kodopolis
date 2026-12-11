"""Every test starts in the default language (English): the language is a module-level setting."""
import pytest

from kodopolis import i18n


@pytest.fixture(autouse=True)
def default_language():
    i18n.set_language(i18n.DEFAULT_LANGUAGE)
    yield
    i18n.set_language(i18n.DEFAULT_LANGUAGE)
