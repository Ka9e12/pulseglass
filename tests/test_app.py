"""PulseGlass 应用集成测试。"""

from unittest.mock import MagicMock

from pulseglass.app import PulseGlassApp
from pulseglass.core.config import DEFAULT_CONFIG
from PyQt5.QtWidgets import QApplication


def test_app_creates_overlay(qapp):
    """PulseGlassApp 应创建 OverlayWindow。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    assert app.overlay is not None


def test_app_creates_monitor_when_mac_set(qapp):
    """MAC 地址非空时应创建 HeartRateMonitor。"""
    config = DEFAULT_CONFIG.copy()
    config["device"] = {"mac_address": "AA:BB:CC:DD:EE:FF"}
    app = PulseGlassApp(config, qapp)
    assert app.monitor is not None
    assert app.monitor._address == "AA:BB:CC:DD:EE:FF"


def test_app_monitor_is_none_when_no_mac(qapp):
    """MAC 地址为空时不应创建 HeartRateMonitor。"""
    config = DEFAULT_CONFIG.copy()
    config["device"] = {"mac_address": ""}
    app = PulseGlassApp(config, qapp)
    assert app.monitor is None


def test_app_heart_rate_callback_updates_overlay(qapp):
    """心率回调应更新 overlay 的 BPM。"""
    config = DEFAULT_CONFIG.copy()
    config["device"] = {"mac_address": "AA:BB:CC:DD:EE:FF"}
    app = PulseGlassApp(config, qapp)

    app._on_heart_rate(88)
    assert app.overlay._bpm == 88


def test_app_quit_stops_monitor(qapp):
    """退出时应停止 monitor。"""
    config = DEFAULT_CONFIG.copy()
    config["device"] = {"mac_address": "AA:BB:CC:DD:EE:FF"}
    app = PulseGlassApp(config, qapp)
    app.quit()
    if app.monitor:
        assert app.monitor.status == "disconnected"
