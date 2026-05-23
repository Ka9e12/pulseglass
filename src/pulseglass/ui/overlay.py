"""悬浮窗 UI 模块。

无边框、置顶、半透明悬浮窗，显示心率数字，带区间动画效果。
"""

from __future__ import annotations

import math

from PyQt5.QtCore import Qt, QPoint, QTimer
from PyQt5.QtGui import QPainter, QColor
from PyQt5.QtWidgets import QWidget, QLabel, QHBoxLayout, QMenu, QAction

from pulseglass.core.zones import Zone, get_zone
from pulseglass.ui.themes import ZONE_THEMES


class OverlayWindow(QWidget):
    """心率悬浮窗。

    Zone 1: 呼吸灯效果（透明度正弦波动）
    Zone 2: 心跳同步（心形缩放，间隔 = 60000/BPM ms）
    Zone 3: 闪烁震动（背景闪烁 + 窗口微抖）
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._bpm: int = 0
        self._current_zone: Zone = Zone.ZONE1
        self._shake_base: QPoint | None = None

        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)

        self._heart_label = QLabel()
        self._bpm_label = QLabel()

        layout.addWidget(self._heart_label)
        layout.addWidget(self._bpm_label)

        self._drag_offset = QPoint()
        self._create_context_menu()

        # Animation timers
        self._breath_timer = QTimer(self)
        self._breath_timer.timeout.connect(self._tick_breath)
        self._breath_phase = 0.0

        self._beat_timer = QTimer(self)
        self._beat_timer.timeout.connect(self._tick_beat)
        self._beat_scale = False

        self._shake_timer = QTimer(self)
        self._shake_timer.timeout.connect(self._tick_shake)
        self._shake_offset = False

        self._apply_theme(ZONE_THEMES[0])
        self.setFixedSize(200, 60)
        self._start_zone_animation(Zone.ZONE1)

    def update_bpm(self, bpm: int) -> None:
        """更新显示的心率值，并根据区间自动切换主题。"""
        self._bpm = bpm
        self._bpm_label.setText(f"{bpm} bpm")

        new_zone = get_zone(bpm)
        if new_zone != self._current_zone:
            self._stop_all_animations()
            self._current_zone = new_zone
            self._apply_theme(ZONE_THEMES[new_zone])
            self._start_zone_animation(new_zone)

        if new_zone == Zone.ZONE2 and bpm > 0:
            self._beat_timer.setInterval(max(200, 60000 // bpm))

        self.update()

    def _start_zone_animation(self, zone: Zone) -> None:
        theme = ZONE_THEMES[zone]
        if zone == Zone.ZONE1 and theme.breath_speed > 0:
            self._breath_phase = 0.0
            self._breath_timer.start(50)
        elif zone == Zone.ZONE2:
            interval = max(200, 60000 // max(self._bpm, 1))
            self._beat_timer.start(interval)
        elif zone == Zone.ZONE3 and theme.shake_amplitude > 0:
            self._shake_timer.start(80)

    def _stop_all_animations(self) -> None:
        self._breath_timer.stop()
        self._beat_timer.stop()
        self._shake_timer.stop()
        self.setWindowOpacity(1.0)
        if self._shake_base is not None:
            self.move(self._shake_base)

    def _tick_breath(self) -> None:
        theme = ZONE_THEMES[Zone.ZONE1]
        self._breath_phase += theme.breath_speed * 0.05
        opacity = 0.6 + 0.4 * (0.5 + 0.5 * math.sin(self._breath_phase))
        self.setWindowOpacity(opacity)

    def _tick_beat(self) -> None:
        theme = ZONE_THEMES[Zone.ZONE2]
        self._beat_scale = not self._beat_scale
        size = theme.font_size + 6
        if self._beat_scale:
            size += 6
        color_hex = theme.text_color.name()
        self._heart_label.setStyleSheet(
            f"color: {color_hex}; font-size: {size}px; border: none;"
        )

    def _tick_shake(self) -> None:
        theme = ZONE_THEMES[Zone.ZONE3]
        self._shake_offset = not self._shake_offset
        dx = theme.shake_amplitude if self._shake_offset else -theme.shake_amplitude
        if self._shake_base is None:
            self._shake_base = QPoint(self.pos().x(), self.pos().y())
        self.move(self._shake_base.x() + dx, self._shake_base.y())
        self.update()

    def paintEvent(self, event):
        """绘制半透明圆角背景。"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        theme = ZONE_THEMES[self._current_zone]
        bg = QColor(theme.bg_color)
        if self._current_zone == Zone.ZONE3 and self._shake_offset:
            bg = bg.lighter(140)
        painter.setBrush(bg)
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(self.rect(), 15, 15)
        painter.end()

    def _apply_theme(self, theme) -> None:
        """应用主题样式到标签。"""
        color_hex = theme.text_color.name()
        self._heart_label.setText(theme.heart_symbol)
        self._heart_label.setStyleSheet(
            f"color: {color_hex}; font-size: {theme.font_size + 6}px; border: none;"
        )
        self._bpm_label.setStyleSheet(
            f"color: {color_hex}; font-size: {theme.font_size}px; font-weight: bold; border: none;"
        )
        self._bpm_label.setText(f"{self._bpm} bpm")

    def mousePressEvent(self, event):
        """鼠标按下：记录拖拽偏移量。"""
        if event.button() == Qt.LeftButton:
            self._drag_offset = event.pos()
            self._shake_base = None

    def mouseMoveEvent(self, event):
        """鼠标移动：拖拽窗口。"""
        if event.buttons() & Qt.LeftButton:
            new_pos = self.pos() + event.pos() - self._drag_offset
            self.move(new_pos)
            self._shake_base = QPoint(new_pos.x(), new_pos.y())

    def mouseReleaseEvent(self, event):
        """鼠标释放。"""
        pass

    def contextMenuEvent(self, event):
        """右键菜单。"""
        self._context_menu.exec_(event.globalPos())

    def _create_context_menu(self):
        """创建右键上下文菜单。"""
        self._context_menu = QMenu(self)
        quit_action = QAction("Exit PulseGlass", self)
        quit_action.triggered.connect(self.close)
        self._context_menu.addAction(quit_action)
