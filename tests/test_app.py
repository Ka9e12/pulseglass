"""PulseGlass 应用集成测试。"""

from pulseglass.app import PulseGlassApp
from pulseglass.core.config import DEFAULT_CONFIG


def test_app_creates_overlay(qapp):
    """PulseGlassApp 应创建 OverlayWindow。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    assert app.overlay is not None


def test_app_monitor_initially_none(qapp):
    """初始时 monitor 未创建（等待连接）。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    assert app.monitor is None


def test_app_connect_monitor_creates_and_binds(qapp):
    """_connect_monitor 应创建 HeartRateMonitor 并绑定回调。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    app._connect_monitor("AA:BB:CC:DD:EE:FF")
    assert app.monitor is not None
    assert app.monitor._address == "AA:BB:CC:DD:EE:FF"


def test_app_heart_rate_callback_updates_overlay(qapp):
    """心率回调应更新 overlay。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    app._connect_monitor("AA:BB:CC:DD:EE:FF")
    app._on_heart_rate(88)
    assert app.overlay._bpm == 88


def test_app_quit_stops_monitor(qapp):
    """退出时应停止 monitor。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    app._connect_monitor("AA:BB:CC:DD:EE:FF")
    app.quit()
    assert app.monitor.status == "disconnected"


def test_app_starts_with_disconnected_overlay(qapp):
    """启动时 overlay 应处于灰色断连态。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    assert app.overlay._disconnected is True


def test_app_status_change_syncs_to_overlay(qapp):
    """monitor 状态变更应同步到 overlay。"""
    app = PulseGlassApp(DEFAULT_CONFIG, qapp)
    app._connect_monitor("AA:BB:CC:DD:EE:FF")
    app._on_status_change("connected")
    assert app.overlay._disconnected is False
    app._on_status_change("disconnected")
    assert app.overlay._disconnected is True


def test_app_reconnect_timeout_is_60(qapp):
    """自动重连超时应为 60 秒。"""
    assert PulseGlassApp.RECONNECT_TIMEOUT == 60
