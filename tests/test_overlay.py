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


from PyQt5.QtCore import QPoint, QEvent
from PyQt5.QtGui import QMouseEvent
from PyQt5.QtWidgets import QMenu


def test_drag_moves_window(qapp):
    """鼠标左键拖拽应移动窗口位置。"""
    w = OverlayWindow()
    w.move(100, 100)
    original_pos = w.pos()

    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPoint(10, 10),
        QPoint(10, 10),
        Qt.LeftButton,
        Qt.LeftButton,
        Qt.NoModifier,
    )
    w.mousePressEvent(press)

    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPoint(60, 40),
        QPoint(60, 40),
        Qt.LeftButton,
        Qt.LeftButton,
        Qt.NoModifier,
    )
    w.mouseMoveEvent(move)

    new_pos = w.pos()
    assert new_pos.x() == original_pos.x() + 50
    assert new_pos.y() == original_pos.y() + 30


def test_drag_offset_tracked(qapp):
    """按下时应记录偏移量。"""
    w = OverlayWindow()
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPoint(15, 20),
        QPoint(15, 20),
        Qt.LeftButton,
        Qt.LeftButton,
        Qt.NoModifier,
    )
    w.mousePressEvent(press)
    assert w._drag_offset.x() == 15
    assert w._drag_offset.y() == 20


def test_right_click_shows_context_menu(qapp):
    """右键应能触发上下文菜单。"""
    w = OverlayWindow()
    assert hasattr(w, "contextMenuEvent")
    assert callable(getattr(w, "_create_context_menu", None))


import math


def test_animation_breath_timer_on_zone1(qapp):
    """Zone 1 should start breath timer."""
    w = OverlayWindow()
    w.update_bpm(60)
    assert w._breath_timer is not None
    assert w._breath_timer.isActive()


def test_animation_beat_timer_on_zone2(qapp):
    """Zone 2 should start heartbeat timer."""
    w = OverlayWindow()
    w.update_bpm(100)
    assert w._beat_timer is not None
    assert w._beat_timer.isActive()


def test_animation_shake_timer_on_zone3(qapp):
    """Zone 3 should start shake timer."""
    w = OverlayWindow()
    w.update_bpm(150)
    assert w._shake_timer is not None
    assert w._shake_timer.isActive()


def test_zone_switch_stops_previous_animation(qapp):
    """Switching zones should stop previous zone animation."""
    w = OverlayWindow()
    w.update_bpm(60)
    assert w._breath_timer.isActive()
    w.update_bpm(100)
    assert not w._breath_timer.isActive()


def test_beat_interval_matches_bpm(qapp):
    """Zone 2 beat interval should match BPM."""
    w = OverlayWindow()
    w.update_bpm(120)
    interval = w._beat_timer.interval()
    assert 450 <= interval <= 550
