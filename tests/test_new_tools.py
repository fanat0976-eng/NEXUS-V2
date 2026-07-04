"""Tests for new NEXUS tools — browser, smart home, settings, hotkey."""
import pytest
from nexus.tools.browser_tool import BrowserTool
from nexus.tools.smart_home import SmartHomeTool
from nexus.ui.settings import SettingsWindow
from nexus.ui.hotkey import HotkeyManager
from nexus.core.config import Config


# === BrowserTool Tests ===

def test_browser_tool_init():
    bt = BrowserTool()
    assert "browser" in bt.description.lower() or "url" in bt.description.lower()


def test_browser_fetch():
    bt = BrowserTool()
    result = bt.execute(action="fetch", url="http://example.com")
    assert result["status"] == "ok"
    assert result["status_code"] == 200


def test_browser_unknown_action():
    bt = BrowserTool()
    result = bt.execute(action="unknown")
    assert result["status"] == "error"


# === SmartHomeTool Tests ===

def test_smart_home_init():
    sht = SmartHomeTool()
    assert "smart" in sht.description.lower() or "home" in sht.description.lower()


def test_smart_home_status():
    sht = SmartHomeTool()
    result = sht.execute(action="status", device="light1")
    assert result["status"] == "ok"


def test_smart_home_turn_on():
    sht = SmartHomeTool()
    result = sht.execute(action="turn_on", device="light1")
    assert result["status"] == "ok"


# === HotkeyManager Tests ===

def test_hotkey_init():
    hm = HotkeyManager()
    assert len(hm._hotkeys) == 0


def test_hotkey_register():
    hm = HotkeyManager()
    callback = lambda: None
    hm.register("ctrl+alt+n", callback)
    assert "ctrl+alt+n" in hm._hotkeys


def test_hotkey_match():
    hm = HotkeyManager()
    assert hm._match_hotkey("ctrl_l", "ctrl")
    assert hm._match_hotkey("alt_l", "alt")
    assert not hm._match_hotkey("ctrl_l", "alt")


# === Settings Tests ===

def test_settings_init():
    config = Config()
    # Can't test GUI without display, just check import works
    assert SettingsWindow is not None
