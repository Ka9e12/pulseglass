"""区间主题定义测试。"""

from pulseglass.ui.themes import ZONE_THEMES, ZoneTheme


def test_zone_themes_has_three_zones():
    """必须定义 Zone 1/2/3 三个区间主题。"""
    assert len(ZONE_THEMES) == 3


def test_zone1_theme_values():
    """Zone 1 (静息/平稳) 主题属性验证。"""
    z1 = ZONE_THEMES[0]
    assert z1.label == "Zone 1"
    assert z1.bg_color.alpha() < 255  # 半透明
    assert z1.font_size < ZONE_THEMES[1].font_size  # 字体较小
    assert z1.breath_speed > 0
    assert z1.shake_amplitude == 0


def test_zone2_theme_values():
    """Zone 2 (专注/燃脂) 主题属性验证。"""
    z2 = ZONE_THEMES[1]
    assert z2.label == "Zone 2"
    assert z2.font_size > ZONE_THEMES[0].font_size
    assert z2.breath_speed == 0.0
    assert z2.shake_amplitude == 0


def test_zone3_theme_values():
    """Zone 3 (极限/恐慌) 主题属性验证。"""
    z3 = ZONE_THEMES[2]
    assert z3.label == "Zone 3"
    assert z3.font_size > ZONE_THEMES[1].font_size
    assert z3.shake_amplitude > 0
    assert z3.breath_speed == 0.0


def test_zone_theme_is_dataclass():
    """ZoneTheme 应为可实例化的 dataclass。"""
    from dataclasses import is_dataclass
    assert is_dataclass(ZoneTheme)


def test_zone_theme_has_required_fields():
    """ZoneTheme 必须包含所有必要的视觉字段。"""
    z = ZONE_THEMES[0]
    assert hasattr(z, "label")
    assert hasattr(z, "bg_color")
    assert hasattr(z, "text_color")
    assert hasattr(z, "font_size")
    assert hasattr(z, "heart_symbol")
    assert hasattr(z, "breath_speed")
    assert hasattr(z, "shake_amplitude")
