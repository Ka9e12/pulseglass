"""悬浮窗 UI — 纯渲染壳，皮肤 + 显示模式驱动。

皮肤 (SkinConfig)：控制色系、字体、动画。
显示模式 (DisplayMode)：控制布局、数据内容。
两者正交，可独立切换。
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Callable

from PyQt5.QtCore import Qt, QPoint, QTimer
from PyQt5.QtGui import (
    QFontDatabase, QPainter, QColor, QPen, QPainterPath, QTransform,
    QLinearGradient,
)
from PyQt5.QtWidgets import (
    QWidget, QLabel, QHBoxLayout, QVBoxLayout, QMenu, QAction,
    QWidgetAction, QSlider,
)

from pulseglass.core.zones import Zone, get_zone
from pulseglass.ui.themes import (
    SkinConfig, ZoneSkin, DisplayMode, DISPLAY_LAYOUTS, SKIN_NAMES, get_skin,
)

_GRAY_TEXT = "#C8C8C8"


def _resource_dir() -> Path:
    """打包资源目录（字体等）。打包后指向 _internal/，开发时指向项目根。"""
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # PyInstaller 解压目录
    return Path(__file__).resolve().parent.parent.parent


_FONTS_DIR = _resource_dir() / "assets" / "fonts"


def _load_app_fonts() -> dict[str, str]:
    """加载 assets/fonts/ 下的字体，返回 {family_name: file_path}。"""
    db = QFontDatabase()
    loaded: dict[str, str] = {}
    if not _FONTS_DIR.is_dir():
        return loaded
    for fp in _FONTS_DIR.glob("*.ttf"):
        fid = db.addApplicationFont(str(fp))
        if fid != -1:
            families = db.applicationFontFamilies(fid)
            for fam in families:
                loaded[fam] = str(fp)
    return loaded


_LOADED_FONTS: dict[str, str] | None = None


def get_loaded_fonts() -> dict[str, str]:
    global _LOADED_FONTS
    if _LOADED_FONTS is None:
        _LOADED_FONTS = _load_app_fonts()
    return _LOADED_FONTS


class OverlayWindow(QWidget):
    """心率悬浮窗 — 皮肤 + 显示模式驱动。"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        # 确保字体已加载
        get_loaded_fonts()

        self._bpm: int = 0
        self._max_bpm: int = 0
        self._min_bpm: int = 0
        self._current_zone: Zone = Zone.ZONE1
        self._shake_base: QPoint | None = None
        self._disconnected: bool = False
        self._reconnect_callback: Callable[[], None] | None = None
        self._display_mode_callback: Callable[[DisplayMode], None] | None = None
        self._skin_switch_callback: Callable[[str], None] | None = None
        self._zoom_callback: Callable[[float], None] | None = None
        self._zone_thresholds: dict = {}
        self._skin: SkinConfig | None = None
        self._display_mode: DisplayMode = DisplayMode.CLASSIC
        self._current_zone_skin: ZoneSkin | None = None

        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)

        # 缩放因子 (1.0 = 100%)
        self._zoom: float = 1.0
        self.setAttribute(Qt.WA_ShowWithoutActivating)

        # ── 布局 ──────────────────────────────────────────
        root = QHBoxLayout(self)
        root.setContentsMargins(12, 6, 12, 6)
        root.setSpacing(4)

        self._heart_label = QLabel("❤")
        self._heart_label.setAlignment(Qt.AlignVCenter)

        content = QVBoxLayout()
        content.setSpacing(0)

        top_row = QHBoxLayout()
        top_row.setSpacing(2)
        self._number_label = QLabel("--")
        self._number_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        unit_col = QVBoxLayout()
        unit_col.setSpacing(0)
        unit_col.addStretch()
        self._unit_label = QLabel("bpm")
        self._unit_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)

        top_row.addWidget(self._number_label)
        top_row.addLayout(unit_col)

        self._stats_label = QLabel("")
        self._stats_label.setAlignment(Qt.AlignCenter)
        self._stats_label.setContentsMargins(0, 2, 0, 0)

        content.addLayout(top_row)
        content.addWidget(self._stats_label)

        root.addWidget(self._heart_label)
        root.addLayout(content)

        self._drag_offset = QPoint()
        self._create_context_menu()

        # ── Animation timers ──────────────────────────────
        self._breath_timer = QTimer(self)
        self._breath_timer.timeout.connect(self._tick_breath)
        self._breath_phase = 0.0

        self._beat_timer = QTimer(self)
        self._beat_timer.timeout.connect(self._tick_beat)
        self._beat_scale = False

        self._shake_timer = QTimer(self)
        self._shake_timer.timeout.connect(self._tick_shake)
        self._shake_offset = False

        self._glow_timer = QTimer(self)
        self._glow_timer.timeout.connect(self._tick_glow)
        self._glow_phase = 0.0

        self._flash_timer = QTimer(self)
        self._flash_timer.timeout.connect(self._tick_flash)
        self._flash_on = False

        self._ekg_timer = QTimer(self)
        self._ekg_timer.timeout.connect(self._tick_ekg)
        self._ekg_phase = 0.0

        self._heartbeat_timer = QTimer(self)
        self._heartbeat_timer.timeout.connect(self._tick_heartbeat)
        self._heartbeat_phase = 0.0

        self._rainbow_timer = QTimer(self)
        self._rainbow_timer.timeout.connect(self._tick_rainbow)
        self._rainbow_phase = 0.0

    # ── Public API ──────────────────────────────────────────

    def set_skin(self, skin: SkinConfig) -> None:
        """加载皮肤（色系 + 字体）。"""
        self._skin = skin
        if skin.zones:
            self._current_zone_skin = skin.zones[0]

        # 所有皮肤：心形统一由 paintEvent 绘制
        self._heart_label.setText("")
        self._apply_zoom()

        self._apply_zone_skin(self._current_zone)
        self._start_zone_animation(self._current_zone)
        self._update_skin_checkmarks(skin.name)

        # 心跳动画 — 所有皮肤共用
        if not self._heartbeat_timer.isActive():
            self._heartbeat_phase = 0.0
            self._heartbeat_timer.start(60)

        # 皮肤专属定时器
        if skin.heart_ekg and not self._ekg_timer.isActive():
            self._ekg_phase = 0.0
            self._ekg_timer.start(50)
        elif not skin.heart_ekg:
            self._ekg_timer.stop()

        if skin.rainbow_heart and not self._rainbow_timer.isActive():
            self._rainbow_phase = 0.0
            self._rainbow_timer.start(40)
        elif not skin.rainbow_heart:
            self._rainbow_timer.stop()

    def set_display_mode(self, mode: DisplayMode) -> None:
        """切换显示模式（布局 + 数据内容）。"""
        self._display_mode = mode
        layout = DISPLAY_LAYOUTS[mode]
        self._heart_label.setVisible(layout.show_heart)
        self._unit_label.setVisible(layout.show_unit)
        self._stats_label.setVisible(layout.show_stats)
        self._apply_zoom()
        self._update_stats()
        self._update_mode_checkmarks(mode)

    def set_zone_thresholds(self, thresholds: dict) -> None:
        self._zone_thresholds = thresholds

    def set_reconnect_callback(self, callback: Callable[[], None]) -> None:
        self._reconnect_callback = callback

    def set_display_mode_callback(self, callback: Callable[[DisplayMode], None]) -> None:
        self._display_mode_callback = callback

    def set_skin_switch_callback(self, callback: Callable[[str], None]) -> None:
        self._skin_switch_callback = callback

    def set_zoom_callback(self, callback: Callable[[float], None]) -> None:
        self._zoom_callback = callback

    def set_zoom(self, factor: float) -> None:
        """设置整体缩放因子 (0.5 ~ 2.0)。"""
        self._zoom = max(0.5, min(2.0, factor))
        self._apply_zoom()
        self._apply_zone_skin(self._current_zone)
        self.update()

    def _apply_zoom(self) -> None:
        """根据 zoom 因子调整窗口尺寸和心形标签。"""
        layout = DISPLAY_LAYOUTS[self._display_mode]
        z = self._zoom
        self.setFixedSize(int(layout.width * z), int(layout.height * z))

        if self._skin:
            if self._skin.pixel_heart:
                base_w, base_h = 56, 48
            elif self._skin.heart_ekg:
                base_w, base_h = 78, 58
            else:
                base_w, base_h = 56, 56
            w = int(base_w * z)
            h = int(base_h * z)
            self._heart_label.setMinimumSize(w, h)
            self._heart_label.setMaximumSize(w, h)

    def set_disconnected(self) -> None:
        self._disconnected = True
        self._stop_all_animations()
        self._ekg_timer.stop()
        self._heartbeat_timer.stop()
        self._rainbow_timer.stop()
        self._bpm = 0
        self._max_bpm = 0
        self._min_bpm = 0
        self._number_label.setText("--")
        self._stats_label.setText("")
        self._apply_number_style(_GRAY_TEXT, 1.0)
        self._apply_unit_style(_GRAY_TEXT, 120)
        self._apply_heart_style(_GRAY_TEXT, 120)
        self._apply_stats_style(_GRAY_TEXT, 100)
        self._reconnect_action.setVisible(True)
        self.update()

    def set_connected(self) -> None:
        self._disconnected = False
        self._reconnect_action.setVisible(False)
        if self._current_zone_skin:
            self._apply_zone_skin(self._current_zone)
            self._start_zone_animation(self._current_zone)
        self._number_label.setText(str(self._bpm))
        self._update_stats()
        self.update()

    def update_bpm(self, bpm: int) -> None:
        if self._disconnected:
            self._disconnected = False
            self._reconnect_action.setVisible(False)

        self._bpm = bpm
        if bpm > 0:
            if self._max_bpm == 0:
                self._max_bpm = bpm
                self._min_bpm = bpm
            else:
                self._max_bpm = max(self._max_bpm, bpm)
                self._min_bpm = min(self._min_bpm, bpm)

        self._number_label.setText(str(bpm))
        self._update_stats()

        new_zone = self._get_zone(bpm)
        if new_zone != self._current_zone:
            self._stop_all_animations()
            self._current_zone = new_zone
            self._apply_zone_skin(new_zone)
            self._start_zone_animation(new_zone)

        if new_zone in (Zone.ZONE2, Zone.ZONE3) and bpm > 0:
            self._beat_timer.setInterval(max(200, 60000 // bpm))

        self.update()

    # ── Stats ────────────────────────────────────────────────

    def _update_stats(self) -> None:
        layout = DISPLAY_LAYOUTS[self._display_mode]
        if layout.show_stats:
            self._stats_label.setText(f"↑{self._max_bpm}  ↓{self._min_bpm}")

    # ── Zone skin application ────────────────────────────────

    def _apply_zone_skin(self, zone: Zone) -> None:
        if not self._skin or zone.value >= len(self._skin.zones):
            return
        zs = self._skin.zones[zone.value]
        self._current_zone_skin = zs
        self._apply_number_style(zs.number_color, zs.font_scale)
        self._apply_unit_style(zs.unit_color, zs.unit_opacity)
        self._apply_heart_style(zs.number_color, zs.unit_opacity, zs.font_scale)
        self._apply_stats_style(zs.unit_color, zs.unit_opacity)

    def _apply_number_style(self, color: str, scale: float) -> None:
        if not self._skin:
            return
        size = int(self._skin.number_size * scale * self._zoom)
        fonts = f"'{self._skin.font_family}', {self._skin.fallback_fonts}"
        bold = "font-weight: bold;" if self._skin.pixel_heart else ""
        self._number_label.setStyleSheet(
            f"color: {color}; font-size: {size}px; font-family: {fonts}; {bold} border: none;"
        )

    def _apply_heart_style(self, color: str, opacity: int, scale: float = 1.0) -> None:
        heart_size = int(self._skin.number_size * scale * self._zoom) if self._skin else 56
        self._heart_label.setStyleSheet(
            f"color: rgba({int(color[1:3], 16)},{int(color[3:5], 16)},{int(color[5:7], 16)},{opacity}); "
            f"font-size: {heart_size}px; border: none;"
        )

    def _apply_unit_style(self, color: str, opacity: int) -> None:
        if not self._skin:
            return
        fonts = f"'{self._skin.font_family}', {self._skin.fallback_fonts}"
        self._unit_label.setStyleSheet(
            f"color: rgba({int(color[1:3], 16)},{int(color[3:5], 16)},{int(color[5:7], 16)},{opacity}); "
            f"font-size: {int(self._skin.unit_size * self._zoom)}px; font-family: {fonts}; border: none;"
        )

    def _apply_stats_style(self, color: str, opacity: int) -> None:
        if not self._skin:
            return
        fonts = f"'{self._skin.font_family}', {self._skin.fallback_fonts}"
        stats_size = max(18, int(self._skin.number_size * 0.38 * self._zoom))
        self._stats_label.setStyleSheet(
            f"color: rgba({int(color[1:3], 16)},{int(color[3:5], 16)},{int(color[5:7], 16)},{opacity}); "
            f"font-size: {stats_size}px; font-family: {fonts}; border: none;"
        )

    # ── Animations ──────────────────────────────────────────

    def _start_zone_animation(self, zone: Zone) -> None:
        if not self._skin or zone.value >= len(self._skin.zones):
            return
        zs = self._skin.zones[zone.value]

        if zone == Zone.ZONE1 and zs.breath_speed > 0:
            self._breath_phase = 0.0
            self._breath_timer.start(50)
        elif zone in (Zone.ZONE2, Zone.ZONE3) and zs.scale_beat:
            interval = max(200, 60000 // max(self._bpm, 1))
            self._beat_timer.start(interval)
        elif zone == Zone.ZONE4 and zs.glow_radius > 0:
            self._glow_phase = 0.0
            self._glow_timer.start(60)
        elif zone == Zone.ZONE5 and zs.shake_amplitude > 0:
            self._shake_timer.start(60)
            self._flash_timer.start(200)

    def _stop_all_animations(self) -> None:
        self._breath_timer.stop()
        self._beat_timer.stop()
        self._shake_timer.stop()
        self._glow_timer.stop()
        self._flash_timer.stop()
        # 皮肤级定时器不在此处停止，由 set_disconnected / set_skin 管理
        self.setWindowOpacity(1.0)
        if self._shake_base is not None:
            self.move(self._shake_base)

    def _tick_breath(self) -> None:
        zs = self._skin.zones[Zone.ZONE1.value]
        self._breath_phase += zs.breath_speed * 0.05
        opacity = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(self._breath_phase))
        self.setWindowOpacity(opacity)

    def _tick_beat(self) -> None:
        self._beat_scale = not self._beat_scale
        zs = self._current_zone_skin
        if not zs:
            return
        size = int(self._skin.number_size * zs.font_scale * self._zoom)
        if self._beat_scale:
            size += int(8 * self._zoom)
        self._number_label.setStyleSheet(
            f"color: {zs.number_color}; font-size: {size}px; "
            f"font-family: '{self._skin.font_family}', {self._skin.fallback_fonts}; border: none;"
        )

    def _tick_glow(self) -> None:
        self._glow_phase += 0.08
        self.update()

    def _tick_shake(self) -> None:
        zs = self._skin.zones[Zone.ZONE5.value]
        self._shake_offset = not self._shake_offset
        dx = zs.shake_amplitude if self._shake_offset else -zs.shake_amplitude
        if self._shake_base is None:
            self._shake_base = QPoint(self.pos().x(), self.pos().y())
        self.move(self._shake_base.x() + dx, self._shake_base.y())

    def _tick_flash(self) -> None:
        self._flash_on = not self._flash_on
        self.update()

    def _tick_ekg(self) -> None:
        bpm = max(self._bpm, 60)
        speed = bpm / 60.0 * 0.04
        self._ekg_phase += speed
        if self._ekg_phase > 1.0:
            self._ekg_phase -= 1.0
        self.update()

    def _tick_heartbeat(self) -> None:
        bpm = max(self._bpm, 60)
        cycle_ms = 60000.0 / bpm
        advance = 60.0 / cycle_ms
        self._heartbeat_phase += advance
        if self._heartbeat_phase >= 1.0:
            self._heartbeat_phase -= 1.0
        self.update()

    def _tick_rainbow(self) -> None:
        self._rainbow_phase += 0.025
        if self._rainbow_phase >= 1.0:
            self._rainbow_phase -= 1.0
        self.update()

    # ── Paint ───────────────────────────────────────────────

    def paintEvent(self, event):
        painter = QPainter(self)
        if self._skin and self._skin.pixel_heart:
            painter.setRenderHint(QPainter.Antialiasing, False)
        else:
            painter.setRenderHint(QPainter.Antialiasing)

        skin = self._skin
        zs = self._current_zone_skin
        radius = skin.border_radius if skin else 12

        if zs:
            bg = QColor(*zs.bg_rgba)

            if self._current_zone == Zone.ZONE5 and self._flash_on:
                flash_color = QColor(zs.number_color)
                flash_color.setAlpha(30)
                painter.setBrush(flash_color)
                painter.setPen(Qt.NoPen)
                painter.drawRoundedRect(self.rect(), radius, radius)

            if self._current_zone == Zone.ZONE4 and zs.glow_rgba and zs.glow_radius > 0:
                pulse = 0.5 + 0.5 * math.sin(self._glow_phase)
                alpha = int(zs.glow_rgba[3] * (0.3 + 0.7 * pulse))
                glow = QColor(zs.glow_rgba[0], zs.glow_rgba[1], zs.glow_rgba[2], alpha)
                painter.setBrush(glow)
                painter.setPen(Qt.NoPen)
                r = self.rect()
                gr = zs.glow_radius
                painter.drawRoundedRect(
                    r.x() - gr, r.y() - gr,
                    r.width() + 2 * gr, r.height() + 2 * gr,
                    radius + gr, radius + gr,
                )

            painter.setBrush(bg)
            if skin and skin.border_color and skin.border_width > 0:
                pen = QPen(QColor(skin.border_color))
                pen.setWidth(skin.border_width)
                painter.setPen(pen)
            else:
                painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(self.rect(), radius, radius)

            # HypeRate: 自定义绘制心形 + EKG 线
            if skin and skin.heart_ekg and self._heart_label.isVisible():
                self._paint_tactical_heart(painter)
            elif skin and skin.pixel_heart and self._heart_label.isVisible():
                self._paint_pixel_heart(painter)
            elif skin and skin.rainbow_heart and self._heart_label.isVisible():
                self._paint_rainbow_heart(painter)
            elif self._heart_label.isVisible():
                self._paint_emoji_heart(painter)
        else:
            painter.setBrush(QColor(0, 0, 0, 15))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(self.rect(), radius, radius)

        painter.end()

    def _paint_tactical_heart(self, painter: QPainter) -> None:
        """Tactical HUD heart — fixed Bézier silhouette + stylized ECG sweep.

        Uses exact SVG paths for geometric ground truth:
          heart: compact wide-body, oversized upper lobes, shallow cleft
          ecg:   thick round-cap round-join geometric waveform
        """
        # ── Fixed SVG paths (viewBox 0 0 650 520) ──────────────

        # Heart silhouette — symmetric around x=355
        _HEART_PTS = [
            (355, 460),                          # moveTo — bottom cusp (center)
            (279, 390, 110, 320, 110, 220),      # → left side
            (110, 135, 175, 90, 240, 90),         # → left lobe peak
            (285, 90, 320, 120, 355, 155),         # → center cleft (center)
            (390, 120, 425, 90, 470, 90),          # → right lobe peak
            (535, 90, 600, 135, 600, 220),         # → right side
            (600, 320, 431, 390, 355, 460),        # → back to cusp (center)
        ]

        # ECG waveform
        _ECG_PTS = [
            (40, 260), (165, 260), (220, 180), (255, 340),
            (315, 260), (285, 310), (410, 260), (560, 260),
        ]

        # ── Coordinate mapping: SVG → widget ───────────────────
        SVG_X0, SVG_Y0 = 30.0, 80.0
        SVG_X1, SVG_Y1 = 610.0, 470.0
        SVG_CW = SVG_X1 - SVG_X0
        SVG_CH = SVG_Y1 - SVG_Y0

        r = self._heart_label.geometry()
        sx = r.width() / SVG_CW
        sy = r.height() / SVG_CH
        s = min(sx, sy)
        ox = r.x() + (r.width() - SVG_CW * s) / 2
        oy = r.y() + (r.height() - SVG_CH * s) / 2

        painter.save()
        painter.translate(ox - SVG_X0 * s, oy - SVG_Y0 * s)
        painter.scale(s, s)

        # ── Draw heart silhouette ──────────────────────────────
        zs = self._current_zone_skin
        heart_color = QColor(zs.number_color) if zs else QColor("#ff1744")

        heart = QPainterPath()
        heart.moveTo(*_HEART_PTS[0])
        for cp in _HEART_PTS[1:]:
            heart.cubicTo(*cp)
        heart.closeSubpath()

        # Universal heartbeat scale
        beat = self._get_heartbeat_scale()

        if beat != 1.0:
            t = QTransform()
            t.translate(355.0, 275.0)
            t.scale(beat, beat)
            t.translate(-355.0, -275.0)
            heart = t.map(heart)

        painter.setPen(Qt.NoPen)
        painter.setBrush(heart_color)
        painter.drawPath(heart)

        # ── Draw ECG waveform (on top of heart) ───────────────
        # Full background ECG (faint)
        ekg_full = QPainterPath()
        ekg_full.moveTo(*_ECG_PTS[0])
        for pt in _ECG_PTS[1:]:
            ekg_full.lineTo(*pt)

        bg_pen = QPen(QColor(255, 255, 255, 60), 2.5 / s)
        bg_pen.setCapStyle(Qt.RoundCap)
        bg_pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(bg_pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(ekg_full)

        # Animated bright sweep segment
        phase = self._ekg_phase
        n_segs = len(_ECG_PTS) - 1
        sweep_len = 0.35

        ekg_bright = QPainterPath()
        seg_started = False

        for i in range(1, len(_ECG_PTS)):
            seg_start = (i - 1) / n_segs
            seg_end = i / n_segs
            in_sweep = seg_end > phase - sweep_len and seg_start < phase
            if not in_sweep:
                if seg_started:
                    break
                continue

            x0, y0 = _ECG_PTS[i - 1]
            x1, y1 = _ECG_PTS[i]

            if not seg_started:
                entry = phase - sweep_len
                if seg_start < entry:
                    t = (entry - seg_start) / (seg_end - seg_start)
                    ekg_bright.moveTo(
                        x0 + t * (x1 - x0),
                        y0 + t * (y1 - y0),
                    )
                else:
                    ekg_bright.moveTo(x0, y0)
                seg_started = True

            if seg_end > phase:
                t = (phase - seg_start) / (seg_end - seg_start)
                ekg_bright.lineTo(
                    x0 + t * (x1 - x0),
                    y0 + t * (y1 - y0),
                )
            else:
                ekg_bright.lineTo(x1, y1)

        if seg_started:
            bright_pen = QPen(QColor(255, 255, 255, 235), 3.0 / s)
            bright_pen.setCapStyle(Qt.RoundCap)
            bright_pen.setJoinStyle(Qt.RoundJoin)
            painter.setPen(bright_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(ekg_bright)

        painter.restore()

    # Pixel heart sprite: 0=empty, 1=heart, 2=highlight
    _PIXEL_SPRITE: list[list[int]] = [
        [0, 0, 1, 1, 0, 1, 1, 0, 0],
        [0, 1, 2, 1, 1, 1, 1, 1, 0],
        [1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1],
        [0, 1, 1, 1, 1, 1, 1, 1, 0],
        [0, 0, 1, 1, 1, 1, 1, 0, 0],
        [0, 0, 0, 1, 1, 1, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 0],
    ]

    def _paint_pixel_heart(self, painter: QPainter) -> None:
        """Retro pixel heart — block-based sprite with heartbeat pulse."""
        zs = self._current_zone_skin
        heart_color = QColor(zs.number_color) if zs else QColor("#FF0000")
        highlight = QColor("#FFFFFF")

        sprite = self._PIXEL_SPRITE
        cols = len(sprite[0])
        rows = len(sprite)

        r = self._heart_label.geometry()
        base_px = min(r.width() // cols, r.height() // rows)

        # Heartbeat pulse: discrete pixel offset
        phase = self._heartbeat_phase
        if phase < 0.10:
            px = base_px + 1
        elif phase < 0.25:
            px = base_px - 1
        else:
            px = base_px
        if px < 2:
            px = 2

        total_w = cols * px
        total_h = rows * px
        ox = r.x() + (r.width() - total_w) // 2
        oy = r.y() + (r.height() - total_h) // 2

        painter.setPen(Qt.NoPen)
        for row_i, row in enumerate(sprite):
            for col_i, val in enumerate(row):
                if val == 0:
                    continue
                x = ox + col_i * px
                y = oy + row_i * px
                color = highlight if val == 2 else heart_color
                painter.fillRect(x, y, px, px, color)

    def _get_heartbeat_scale(self) -> float:
        """Compute heartbeat scale factor from universal phase."""
        phase = self._heartbeat_phase
        if phase < 0.12:
            return 1.0 + 0.10 * (phase / 0.12)
        elif phase < 0.28:
            return 1.10 - 0.14 * ((phase - 0.12) / 0.16)
        else:
            return 0.96 + 0.04 * ((phase - 0.28) / 0.72)

    def _paint_emoji_heart(self, painter: QPainter) -> None:
        """Default emoji ❤ with heartbeat scale."""
        zs = self._current_zone_skin
        color = zs.number_color if zs else "#E0E0E0"
        opacity = zs.unit_opacity if zs else 140

        r = self._heart_label.geometry()
        beat = self._get_heartbeat_scale()
        size = int(40 * beat * self._zoom)

        painter.save()
        font = painter.font()
        font.setFamily("Segoe UI Emoji, Apple Color Emoji, sans-serif")
        font.setPixelSize(size)
        painter.setFont(font)

        c = QColor(color)
        c.setAlpha(opacity)
        painter.setPen(c)
        painter.drawText(r, Qt.AlignCenter, "❤")
        painter.restore()

    def _paint_rainbow_heart(self, painter: QPainter) -> None:
        """Dual-layer rainbow heart with chromatic overlap drift animation."""
        # Symmetric HUD heart silhouette (SVG coords, centered at x=355)
        _RAINBOW_HEART = [
            (355, 460),
            (279, 390, 110, 320, 110, 220),
            (110, 135, 175, 90, 240, 90),
            (285, 90, 320, 120, 355, 155),
            (390, 120, 425, 90, 470, 90),
            (535, 90, 600, 135, 600, 220),
            (600, 320, 431, 390, 355, 460),
        ]

        SVG_X0, SVG_Y0 = 30.0, 80.0
        SVG_X1, SVG_Y1 = 610.0, 470.0
        SVG_CW = SVG_X1 - SVG_X0
        SVG_CH = SVG_Y1 - SVG_Y0

        r = self._heart_label.geometry()
        sx = r.width() / SVG_CW
        sy = r.height() / SVG_CH
        s = min(sx, sy)
        ox = r.x() + (r.width() - SVG_CW * s) / 2
        oy = r.y() + (r.height() - SVG_CH * s) / 2

        # Build heart path once
        heart = QPainterPath()
        heart.moveTo(*_RAINBOW_HEART[0])
        for cp in _RAINBOW_HEART[1:]:
            heart.cubicTo(*cp)
        heart.closeSubpath()

        # Animation: phase 0→1, ~1.6s loop
        phase = self._rainbow_phase
        drift = 4.0 * s  # pixel offset for RGB split
        sin_p = math.sin(phase * 2 * math.pi)

        # Layer A: blue→cyan→green, drifts left/up
        offset_a_x = -drift * 0.5 * (1 + sin_p)
        offset_a_y = -drift * 0.3 * (1 + sin_p)
        alpha_a = int(150 - 25 * sin_p)

        # Layer A: vivid spectral — electric violet → blue → cyan → emerald
        grad_a = QLinearGradient(110, 90, 600, 460)
        grad_a.setColorAt(0.0, QColor(160, 80, 255, alpha_a))
        grad_a.setColorAt(0.25, QColor(60, 120, 255, alpha_a))
        grad_a.setColorAt(0.5, QColor(0, 200, 255, alpha_a))
        grad_a.setColorAt(0.75, QColor(0, 235, 180, alpha_a))
        grad_a.setColorAt(1.0, QColor(40, 220, 100, alpha_a))

        # Layer B: yellow→orange→pink, drifts right/down (opposite)
        offset_b_x = drift * 0.5 * (1 - sin_p)
        offset_b_y = drift * 0.3 * (1 - sin_p)
        alpha_b = int(150 + 25 * sin_p)

        # Layer B: vivid spectral — hot pink → coral → amber → lime
        grad_b = QLinearGradient(110, 90, 600, 460)
        grad_b.setColorAt(0.0, QColor(255, 55, 150, alpha_b))
        grad_b.setColorAt(0.25, QColor(255, 100, 80, alpha_b))
        grad_b.setColorAt(0.5, QColor(255, 180, 40, alpha_b))
        grad_b.setColorAt(0.75, QColor(200, 230, 40, alpha_b))
        grad_b.setColorAt(1.0, QColor(80, 240, 80, alpha_b))

        painter.save()
        painter.translate(ox - SVG_X0 * s, oy - SVG_Y0 * s)
        painter.scale(s, s)

        # Universal heartbeat scale
        beat = self._get_heartbeat_scale()
        if beat != 1.0:
            painter.translate(355.0, 275.0)
            painter.scale(beat, beat)
            painter.translate(-355.0, -275.0)

        painter.setPen(Qt.NoPen)

        # Draw Layer A
        painter.save()
        painter.translate(offset_a_x, offset_a_y)
        painter.setBrush(grad_a)
        painter.drawPath(heart)
        painter.restore()

        # Draw Layer B
        painter.save()
        painter.translate(offset_b_x, offset_b_y)
        painter.setBrush(grad_b)
        painter.drawPath(heart)
        painter.restore()

        painter.restore()

    # ── Mouse & Menu ────────────────────────────────────────

    def _get_zone(self, bpm: int) -> Zone:
        return get_zone(bpm, **self._zone_thresholds)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_offset = event.pos()
            self._shake_base = None

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            new_pos = self.pos() + event.pos() - self._drag_offset
            self.move(new_pos)
            self._shake_base = QPoint(new_pos.x(), new_pos.y())

    def mouseReleaseEvent(self, event):
        pass

    def contextMenuEvent(self, event):
        self._context_menu.exec_(event.globalPos())

    def _create_context_menu(self):
        self._context_menu = QMenu(self)

        # 皮肤子菜单
        self._skin_menu = QMenu("Skin", self)
        self._skin_actions = []
        for skin_name in SKIN_NAMES:
            skin = get_skin(skin_name)
            action = QAction(skin.display_name, self)
            action.setCheckable(True)
            action.setData(skin_name)
            action.triggered.connect(self._on_skin_switch)
            self._skin_actions.append(action)
            self._skin_menu.addAction(action)

        self._context_menu.addMenu(self._skin_menu)

        # 显示模式子菜单
        self._mode_menu = QMenu("Display Mode", self)
        self._mode_actions = []
        for mode in DisplayMode:
            layout = DISPLAY_LAYOUTS[mode]
            action = QAction(layout.display_name, self)
            action.setCheckable(True)
            action.setData(int(mode))
            action.triggered.connect(self._on_mode_switch)
            self._mode_actions.append(action)
            self._mode_menu.addAction(action)

        self._context_menu.addMenu(self._mode_menu)

        # 缩放滑条
        self._zoom_slider = QSlider(Qt.Horizontal)
        self._zoom_slider.setRange(50, 200)
        self._zoom_slider.setValue(100)
        self._zoom_slider.setTickPosition(QSlider.TicksBelow)
        self._zoom_slider.setTickInterval(25)
        self._zoom_slider.setMinimumWidth(160)
        self._zoom_slider.valueChanged.connect(self._on_zoom_changed)

        zoom_widget = QWidget()
        zoom_layout = QHBoxLayout(zoom_widget)
        zoom_layout.setContentsMargins(8, 4, 8, 4)
        zoom_layout.addWidget(QLabel("50%"))
        zoom_layout.addWidget(self._zoom_slider)
        zoom_layout.addWidget(QLabel("200%"))

        zoom_action = QWidgetAction(self)
        zoom_action.setDefaultWidget(zoom_widget)

        self._zoom_menu = QMenu("Size", self)
        self._zoom_menu.addAction(zoom_action)
        self._context_menu.addMenu(self._zoom_menu)

        self._context_menu.addSeparator()

        self._reconnect_action = QAction("Reconnect", self)
        self._reconnect_action.triggered.connect(self._on_reconnect)
        self._reconnect_action.setVisible(False)
        self._context_menu.addAction(self._reconnect_action)

        self._context_menu.addSeparator()

        quit_action = QAction("Exit PulseGlass", self)
        quit_action.triggered.connect(self.close)
        self._context_menu.addAction(quit_action)

    def _on_skin_switch(self) -> None:
        action = self.sender()
        if not action:
            return
        skin_name = action.data()
        self.set_skin(get_skin(skin_name))
        if self._skin_switch_callback:
            self._skin_switch_callback(skin_name)

    def _update_skin_checkmarks(self, active_name: str) -> None:
        for action in self._skin_actions:
            action.setChecked(action.data() == active_name)

    def _on_mode_switch(self) -> None:
        action = self.sender()
        if not action:
            return
        mode = DisplayMode(action.data())
        self.set_display_mode(mode)
        if self._display_mode_callback:
            self._display_mode_callback(mode)

    def _update_mode_checkmarks(self, active: DisplayMode) -> None:
        for action in self._mode_actions:
            action.setChecked(action.data() == int(active))

    def _on_reconnect(self) -> None:
        if self._reconnect_callback:
            self._reconnect_callback()

    def _on_zoom_changed(self, value: int) -> None:
        self.set_zoom(value / 100.0)
        if self._zoom_callback:
            self._zoom_callback(self._zoom)
