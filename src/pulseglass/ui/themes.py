"""多皮肤系统 + 显示模式定义。

皮肤 (Skin)：色系、字体、动画参数 — 控制外观风格。
显示模式 (DisplayMode)：布局、数据内容 — 控制显示什么、窗口多大。
两者正交组合：同一皮肤可切换不同显示模式。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


# ═══════════════════════════════════════════════════════════
#  Zone Skin — 单区间的视觉参数（颜色、动画）
# ═══════════════════════════════════════════════════════════

@dataclass
class ZoneSkin:
    """单个区间的视觉参数。"""
    number_color: str
    unit_color: str
    unit_opacity: int
    bg_rgba: tuple[int, int, int, int] = (0, 0, 0, 15)
    glow_rgba: tuple[int, int, int, int] | None = None
    glow_radius: int = 0
    breath_speed: float = 0.0
    shake_amplitude: int = 0
    scale_beat: bool = False
    font_scale: float = 1.0


# ═══════════════════════════════════════════════════════════
#  Skin — 完整皮肤定义（色系 + 字体 + 动画）
# ═══════════════════════════════════════════════════════════

@dataclass
class SkinConfig:
    """完整皮肤定义 — 仅管色系和字体，不管布局。"""
    name: str
    display_name: str
    font_family: str
    fallback_fonts: str
    number_size: int
    unit_size: int
    zones: list[ZoneSkin] = field(default_factory=list)
    border_color: str = ""
    border_width: int = 0
    border_radius: int = 12
    heart_ekg: bool = False
    pixel_heart: bool = False
    rainbow_heart: bool = False


# ═══════════════════════════════════════════════════════════
#  Display Mode — 布局与数据内容
# ═══════════════════════════════════════════════════════════

class DisplayMode(IntEnum):
    CLASSIC = 0     # ❤ + 大数字 + bpm
    DATA_PANEL = 1  # ❤ + 数字 + bpm + max/min 统计
    MINIMAL = 2     # 纯数字，无 ❤ 无 bpm


@dataclass
class DisplayLayout:
    """显示模式的布局参数。"""
    name: str
    display_name: str
    show_heart: bool = True
    show_unit: bool = True
    show_stats: bool = False
    width: int = 180
    height: int = 70


DISPLAY_LAYOUTS: dict[DisplayMode, DisplayLayout] = {
    DisplayMode.CLASSIC: DisplayLayout(
        name="classic",
        display_name="Classic",
        show_heart=True,
        show_unit=True,
        show_stats=False,
        width=180,
        height=70,
    ),
    DisplayMode.DATA_PANEL: DisplayLayout(
        name="data_panel",
        display_name="Data Panel",
        show_heart=True,
        show_unit=True,
        show_stats=True,
        width=200,
        height=90,
    ),
    DisplayMode.MINIMAL: DisplayLayout(
        name="minimal",
        display_name="Minimal",
        show_heart=False,
        show_unit=False,
        show_stats=False,
        width=100,
        height=60,
    ),
}


# ═══════════════════════════════════════════════════════════
#  5 区间共享色号
# ═══════════════════════════════════════════════════════════

def _make_zones() -> list[ZoneSkin]:
    import copy
    return copy.deepcopy(_ZONES)


def _make_hypreate_zones() -> list[ZoneSkin]:
    import copy
    return copy.deepcopy(_HYPERATE_ZONES)


def _make_pixel_zones() -> list[ZoneSkin]:
    import copy
    return copy.deepcopy(_PIXEL_ZONES)


def _make_rainbow_zones() -> list[ZoneSkin]:
    import copy
    return copy.deepcopy(_RAINBOW_ZONES)


_ZONES = [
    ZoneSkin(number_color="#E0E0E0", unit_color="#E0E0E0", unit_opacity=140, breath_speed=0.8),
    ZoneSkin(number_color="#FF8A80", unit_color="#FF8A80", unit_opacity=160, scale_beat=True),
    ZoneSkin(number_color="#FF5252", unit_color="#FF5252", unit_opacity=180, scale_beat=True),
    ZoneSkin(
        number_color="#FF1744", unit_color="#FF1744", unit_opacity=200,
        glow_rgba=(255, 23, 68, 100), glow_radius=20, font_scale=1.15,
    ),
    ZoneSkin(number_color="#D500F9", unit_color="#D500F9", unit_opacity=220),
]

_HYPERATE_ZONES = [
    ZoneSkin(number_color="#E0E0E0", unit_color="#E0E0E0", unit_opacity=200, bg_rgba=(15, 15, 15, 80), breath_speed=0.8),
    ZoneSkin(number_color="#FF4444", unit_color="#FF4444", unit_opacity=200, bg_rgba=(15, 15, 15, 90), scale_beat=True),
    ZoneSkin(number_color="#FF0000", unit_color="#FF0000", unit_opacity=200, bg_rgba=(15, 15, 15, 100), scale_beat=True),
    ZoneSkin(
        number_color="#FF1744", unit_color="#FF1744", unit_opacity=200,
        bg_rgba=(15, 15, 15, 110), glow_rgba=(255, 23, 68, 80),
        glow_radius=18, font_scale=1.15,
    ),
    ZoneSkin(number_color="#D50000", unit_color="#D50000", unit_opacity=220, bg_rgba=(15, 15, 15, 120)),
]

_PIXEL_ZONES = [
    ZoneSkin(number_color="#FF0000", unit_color="#AAAAAA", unit_opacity=200, bg_rgba=(0, 0, 0, 15)),
    ZoneSkin(number_color="#FF4444", unit_color="#FF6666", unit_opacity=200, bg_rgba=(0, 0, 0, 20)),
    ZoneSkin(number_color="#FF0000", unit_color="#FF4444", unit_opacity=220, bg_rgba=(0, 0, 0, 25)),
    ZoneSkin(number_color="#FF0000", unit_color="#FF2222", unit_opacity=230, bg_rgba=(0, 0, 0, 30), font_scale=1.1),
    ZoneSkin(number_color="#CC0000", unit_color="#CC0000", unit_opacity=240, bg_rgba=(0, 0, 0, 35)),
]

_RAINBOW_ZONES = [
    ZoneSkin(number_color="#FFFFFF", unit_color="#BBBBBB", unit_opacity=200, bg_rgba=(0, 0, 0, 15)),
    ZoneSkin(number_color="#66DDFF", unit_color="#66DDFF", unit_opacity=200, bg_rgba=(0, 0, 0, 15)),
    ZoneSkin(number_color="#66FF99", unit_color="#66FF99", unit_opacity=220, bg_rgba=(0, 0, 0, 15)),
    ZoneSkin(number_color="#FFAA44", unit_color="#FFAA44", unit_opacity=230, bg_rgba=(0, 0, 0, 15), font_scale=1.1),
    ZoneSkin(number_color="#FF66CC", unit_color="#FF66CC", unit_opacity=240, bg_rgba=(0, 0, 0, 15)),
]


# ═══════════════════════════════════════════════════════════
#  皮肤注册表
# ═══════════════════════════════════════════════════════════

SKINS: dict[str, SkinConfig] = {
    "default": SkinConfig(
        name="default",
        display_name="Default",
        font_family="Impact",
        fallback_fonts="Arial Black, Segoe UI Semibold, sans-serif",
        number_size=56,
        unit_size=22,
        zones=_make_zones(),
    ),
    "hypreate": SkinConfig(
        name="hypreate",
        display_name="HypeRate",
        font_family="Mistral",
        fallback_fonts="Segoe Script, Arial, sans-serif",
        number_size=52,
        unit_size=18,
        zones=_make_hypreate_zones(),
        border_color="#FFFFFF",
        border_width=1,
        border_radius=8,
        heart_ekg=True,
    ),
    "pixel": SkinConfig(
        name="pixel",
        display_name="Pixel",
        font_family="Agency FB",
        fallback_fonts="Segoe UI, Arial, sans-serif",
        number_size=48,
        unit_size=18,
        zones=_make_pixel_zones(),
        border_color="#FFFFFF",
        border_width=2,
        border_radius=0,
        pixel_heart=True,
    ),
    "rainbow": SkinConfig(
        name="rainbow",
        display_name="Rainbow",
        font_family="Harrington",
        fallback_fonts="Segoe UI, Georgia, serif",
        number_size=48,
        unit_size=18,
        zones=_make_rainbow_zones(),
        rainbow_heart=True,
    ),
}


def get_skin(name: str) -> SkinConfig:
    return SKINS.get(name, SKINS["default"])


SKIN_NAMES: list[str] = list(SKINS.keys())
