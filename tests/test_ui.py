"""Tests for NEXUS UI — Theme, Tray, i18n."""
import pytest
from nexus.ui.theme import COLORS, STYLESHEET
from nexus.ui.tray import create_icon, make_menu
from nexus.daemon.i18n import t, set_lang, get_lang, LANGUAGES


# === Theme Tests ===

def test_theme_colors():
    assert "bg" in COLORS
    assert "blue" in COLORS
    assert "red" in COLORS
    assert COLORS["bg"] == "#1e1e2e"


def test_theme_stylesheet():
    assert "QMainWindow" in STYLESHEET
    assert "QPushButton" in STYLESHEET


# === Tray Tests ===

def test_tray_icon_ready():
    img = create_icon("ready")
    assert img.size == (64, 64)


def test_tray_icon_thinking():
    img = create_icon("thinking")
    assert img.size == (64, 64)


def test_tray_icon_error():
    img = create_icon("error")
    assert img.size == (64, 64)


def test_tray_icon_unknown():
    img = create_icon("unknown")
    assert img.size == (64, 64)


def test_tray_menu():
    import pystray
    menu = make_menu([pystray.MenuItem("test", None)])
    assert menu is not None


# === i18n Tests ===

def test_i18n_ru():
    set_lang("ru")
    assert get_lang() == "ru"
    assert t("app_name") == "NEXUS"
    assert t("thinking") == "Думаю..."


def test_i18n_en():
    set_lang("en")
    assert get_lang() == "en"
    assert t("thinking") == "Thinking..."


def test_i18n_zh():
    set_lang("zh")
    assert get_lang() == "zh"
    assert t("thinking") == "思考中..."


def test_i18n_missing():
    set_lang("ru")
    assert t("nonexistent_key") == "nonexistent_key"


def test_i18n_invalid():
    set_lang("ru")  # Reset to valid
    set_lang("invalid")
    assert get_lang() == "ru"  # Should not change


def test_i18n_all_keys():
    """All languages should have all keys."""
    for lang, translations in LANGUAGES.items():
        for key in LANGUAGES["ru"]:
            assert key in translations, f"Missing key '{key}' in language '{lang}'"
