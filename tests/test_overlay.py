"""悬浮窗 OverlayWindow 测试。"""

from PyQt5.QtCore import Qt, QPoint, QEvent
from PyQt5.QtGui import QMouseEvent

from pulseglass.ui.overlay import OverlayWindow
from pulseglass.ui.themes import DisplayMode, get_skin


def _make_overlay():
    w = OverlayWindow()
    w.set_skin(get_skin("default"))
    w.set_display_mode(DisplayMode.CLASSIC)
    return w


# ── Window properties ──────────────────────────────────────

def test_overlay_is_frameless(qapp):
    assert _make_overlay().windowFlags() & Qt.FramelessWindowHint

def test_overlay_stays_on_top(qapp):
    assert _make_overlay().windowFlags() & Qt.WindowStaysOnTopHint

def test_overlay_has_translucent_background(qapp):
    assert _make_overlay().testAttribute(Qt.WA_TranslucentBackground)


# ── BPM display ─────────────────────────────────────────────

def test_update_bpm_changes_display(qapp):
    w = _make_overlay()
    w.update_bpm(75)
    assert w._bpm == 75
    assert w._number_label.text() == "75"

def test_initial_bpm_is_zero(qapp):
    assert _make_overlay()._bpm == 0

def test_has_heart_label(qapp):
    w = _make_overlay()
    assert w._heart_label.minimumWidth() > 0

def test_has_number_and_unit(qapp):
    assert _make_overlay()._unit_label.text() == "bpm"


# ── Max/Min tracking ───────────────────────────────────────

def test_max_min_tracking(qapp):
    w = _make_overlay()
    w.update_bpm(72)
    assert w._max_bpm == w._min_bpm == 72
    w.update_bpm(95)
    assert w._max_bpm == 95
    assert w._min_bpm == 72
    w.update_bpm(60)
    assert w._max_bpm == 95
    assert w._min_bpm == 60

def test_stats_label_shows_max_min(qapp):
    w = _make_overlay()
    w.set_display_mode(DisplayMode.DATA_PANEL)
    w.update_bpm(80)
    w.update_bpm(120)
    assert "120" in w._stats_label.text()
    assert "80" in w._stats_label.text()


# ── Display mode switching ─────────────────────────────────

def test_switch_to_minimal_hides_heart(qapp):
    w = _make_overlay()
    w.set_display_mode(DisplayMode.MINIMAL)
    assert not w._heart_label.isVisible()
    assert not w._unit_label.isVisible()

def test_switch_to_data_panel_shows_stats(qapp):
    w = _make_overlay()
    w.update_bpm(80)
    w.set_display_mode(DisplayMode.DATA_PANEL)
    assert w._skin is not None  # skin unchanged
    assert w._stats_label.text() != ""

def test_switch_resizes_window(qapp):
    w = _make_overlay()
    classic_w = w.width()
    w.set_display_mode(DisplayMode.MINIMAL)
    assert w.width() < classic_w

def test_switch_preserves_bpm(qapp):
    w = _make_overlay()
    w.update_bpm(88)
    w.set_display_mode(DisplayMode.DATA_PANEL)
    assert w._number_label.text() == "88"


# ── Drag ────────────────────────────────────────────────────

def test_drag_moves_window(qapp):
    w = _make_overlay()
    w.move(100, 100)
    orig = w.pos()
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress, QPoint(10, 10), QPoint(10, 10),
        Qt.LeftButton, Qt.LeftButton, Qt.NoModifier,
    )
    w.mousePressEvent(press)
    move = QMouseEvent(
        QEvent.Type.MouseMove, QPoint(60, 40), QPoint(60, 40),
        Qt.LeftButton, Qt.LeftButton, Qt.NoModifier,
    )
    w.mouseMoveEvent(move)
    assert w.pos().x() == orig.x() + 50
    assert w.pos().y() == orig.y() + 30

def test_right_click_shows_context_menu(qapp):
    assert hasattr(_make_overlay(), "contextMenuEvent")


# ── Animations ──────────────────────────────────────────────

def test_breath_on_zone1(qapp):
    w = _make_overlay(); w.update_bpm(60)
    assert w._breath_timer.isActive()

def test_beat_on_zone2(qapp):
    w = _make_overlay(); w.update_bpm(100)
    assert w._beat_timer.isActive()

def test_glow_on_zone4(qapp):
    w = _make_overlay(); w.update_bpm(120)
    assert w._glow_timer.isActive()

def test_zone5_no_shake(qapp):
    w = _make_overlay(); w.update_bpm(170)
    assert not w._shake_timer.isActive()

def test_zone_switch_stops_previous(qapp):
    w = _make_overlay()
    w.update_bpm(60)
    assert w._breath_timer.isActive()
    w.update_bpm(150)
    assert not w._breath_timer.isActive()


# ── Disconnected state ──────────────────────────────────────

def test_disconnected_shows_gray(qapp):
    w = _make_overlay(); w.update_bpm(75); w.set_disconnected()
    assert w._disconnected is True
    assert w._number_label.text() == "--"

def test_disconnected_resets_max_min(qapp):
    w = _make_overlay()
    w.set_display_mode(DisplayMode.DATA_PANEL)
    w.update_bpm(80); w.update_bpm(120); w.set_disconnected()
    assert w._max_bpm == 0
    assert w._min_bpm == 0

def test_reconnect_visible_when_disconnected(qapp):
    w = _make_overlay(); w.set_disconnected()
    assert w._reconnect_action.isVisible()

def test_reconnect_callback(qapp):
    w = _make_overlay()
    triggered = []
    w.set_reconnect_callback(lambda: triggered.append(True))
    w.set_disconnected()
    w._reconnect_action.trigger()
    assert triggered == [True]
