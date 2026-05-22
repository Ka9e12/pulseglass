"""悬浮窗 UI 模块。

无边框、置顶、半透明悬浮窗，显示心率数字。
"""

from __future__ import annotations

from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QPainter
from PyQt5.QtWidgets import QWidget, QLabel, QHBoxLayout, QMenu, QAction

from pulseglass.core.zones import Zone, get_zone
from pulseglass.ui.themes import ZONE_THEMES


class OverlayWindow(QWidget):
    """心率悬浮窗。

    无边框置顶半透明窗口，显示心形符号和 BPM 数字。
    调用 update_bpm() 更新心率，自动根据区间切换主题。
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._bpm: int = 0
        self._current_zone: Zone = Zone.ZONE1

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

        self._apply_theme(ZONE_THEMES[0])
        self.setFixedSize(200, 60)

    def update_bpm(self, bpm: int) -> None:
        """更新显示的心率值，并根据区间自动切换主题。"""
        self._bpm = bpm
        self._bpm_label.setText(f"{bpm} bpm")

        new_zone = get_zone(bpm)
        if new_zone != self._current_zone:
            self._current_zone = new_zone
            self._apply_theme(ZONE_THEMES[new_zone])

        self.update()

    def paintEvent(self, event):
        """绘制半透明圆角背景。"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        theme = ZONE_THEMES[self._current_zone]
        painter.setBrush(theme.bg_color)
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

    def mouseMoveEvent(self, event):
        """鼠标移动：拖拽窗口。"""
        if event.buttons() & Qt.LeftButton:
            self.move(self.pos() + event.pos() - self._drag_offset)

    def mouseReleaseEvent(self, event):
        """鼠标释放。"""
        pass

    def contextMenuEvent(self, event):
        """右键菜单。"""
        self._context_menu.exec_(event.globalPos())

    def _create_context_menu(self):
        """创建右键上下文菜单。"""
        self._context_menu = QMenu(self)

        quit_action = QAction("退出 PulseGlass", self)
        quit_action.triggered.connect(self.close)
        self._context_menu.addAction(quit_action)
