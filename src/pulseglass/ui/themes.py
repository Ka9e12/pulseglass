"""区间换肤主题定义模块。

定义 Zone 1/2/3 三个心率区间的视觉样式。
"""

from __future__ import annotations

from dataclasses import dataclass

from PyQt5.QtGui import QColor


@dataclass
class ZoneTheme:
    """单个心率区间的视觉主题。"""
    label: str
    bg_color: QColor
    text_color: QColor
    font_size: int
    heart_symbol: str
    breath_speed: float = 0.0
    shake_amplitude: int = 0


ZONE_THEMES: list[ZoneTheme] = [
    ZoneTheme(
        label="Zone 1",
        bg_color=QColor(255, 182, 193, 180),
        text_color=QColor(255, 255, 255, 230),
        font_size=18,
        heart_symbol="♥",
        breath_speed=0.8,
    ),
    ZoneTheme(
        label="Zone 2",
        bg_color=QColor(220, 50, 50, 200),
        text_color=QColor(255, 255, 255, 240),
        font_size=24,
        heart_symbol="♥",
    ),
    ZoneTheme(
        label="Zone 3",
        bg_color=QColor(255, 0, 0, 230),
        text_color=QColor(255, 255, 255, 255),
        font_size=32,
        heart_symbol="❤",
        shake_amplitude=3,
    ),
]
