"""悬浮窗 OverlayWindow 测试。"""

from PyQt5.QtCore import Qt

from pulseglass.ui.overlay import OverlayWindow
from pulseglass.ui.themes import ZONE_THEMES


def test_overlay_is_frameless(qapp):
    """窗口必须无边框。"""
    w = OverlayWindow()
    flags = w.windowFlags()
    assert flags & Qt.FramelessWindowHint


def test_overlay_stays_on_top(qapp):
    """窗口必须置顶。"""
    w = OverlayWindow()
    flags = w.windowFlags()
    assert flags & Qt.WindowStaysOnTopHint


def test_overlay_has_translucent_background(qapp):
    """窗口背景必须支持透明。"""
    w = OverlayWindow()
    assert w.testAttribute(Qt.WA_TranslucentBackground)


def test_overlay_update_bpm_changes_display(qapp):
    """update_bpm() 应更新显示的心率数字。"""
    w = OverlayWindow()
    w.update_bpm(75)
    assert w._bpm == 75
    assert "75" in w._bpm_label.text()


def test_overlay_initial_bpm_is_zero(qapp):
    """初始 BPM 应为 0。"""
    w = OverlayWindow()
    assert w._bpm == 0


def test_overlay_default_geometry(qapp):
    """默认窗口大小应合理（不超过 300x100）。"""
    w = OverlayWindow()
    assert w.width() <= 300
    assert w.height() <= 100


def test_overlay_applies_zone1_theme_by_default(qapp):
    """默认应使用 Zone 1 主题。"""
    w = OverlayWindow()
    z1 = ZONE_THEMES[0]
    assert w._heart_label.text() == z1.heart_symbol
