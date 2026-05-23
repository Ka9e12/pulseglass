"""多皮肤 + 显示模式测试。"""

from pulseglass.ui.themes import (
    SKINS, SKIN_NAMES, SkinConfig, ZoneSkin,
    DisplayMode, DISPLAY_LAYOUTS, get_skin,
)


# ── Default Skin ────────────────────────────────────────────

def test_default_skin_exists():
    assert "default" in SKINS


def test_hypreate_skin_exists():
    assert "hypreate" in SKINS


def test_skin_names_list():
    assert SKIN_NAMES == list(SKINS.keys())


def test_get_skin_fallback():
    assert get_skin("nonexistent").name == "default"


def test_skin_has_five_zones():
    skin = get_skin("default")
    assert len(skin.zones) == 5


def test_skin_has_font_config():
    skin = get_skin("default")
    assert skin.font_family
    assert skin.number_size > 0


def test_skin_does_not_have_layout_fields():
    """SkinConfig 只管色系，不管布局。"""
    skin = get_skin("default")
    assert not hasattr(skin, "show_heart")
    assert not hasattr(skin, "show_stats")


def test_zone1_white_gray():
    z1 = get_skin("default").zones[0]
    assert z1.number_color == "#E0E0E0"
    assert z1.breath_speed > 0


def test_zone4_glow():
    z4 = get_skin("default").zones[3]
    assert z4.glow_rgba is not None
    assert z4.font_scale > 1.0


# ── HypeRate Skin ───────────────────────────────────────────

def test_hypreate_has_red_zone3():
    z3 = get_skin("hypreate").zones[2]
    assert z3.number_color == "#FF0000"


def test_hypreate_has_border():
    skin = get_skin("hypreate")
    assert skin.border_color == "#FFFFFF"
    assert skin.border_width > 0
    assert skin.border_radius == 8


def test_hypreate_has_ekg():
    assert get_skin("hypreate").heart_ekg is True


def test_hypreate_ekg_default_false():
    assert get_skin("default").heart_ekg is False


def test_hypreate_no_border_default():
    assert get_skin("default").border_color == ""


def test_hypreate_zone1_dark_bg():
    z1 = get_skin("hypreate").zones[0]
    assert z1.bg_rgba[3] == 80


def test_hypreate_has_five_zones():
    assert len(get_skin("hypreate").zones) == 5


# ── Display Mode ────────────────────────────────────────────

def test_three_display_modes():
    assert len(DISPLAY_LAYOUTS) == 3
    assert DisplayMode.CLASSIC in DISPLAY_LAYOUTS
    assert DisplayMode.DATA_PANEL in DISPLAY_LAYOUTS
    assert DisplayMode.MINIMAL in DISPLAY_LAYOUTS


def test_classic_shows_heart_and_unit():
    layout = DISPLAY_LAYOUTS[DisplayMode.CLASSIC]
    assert layout.show_heart is True
    assert layout.show_unit is True
    assert layout.show_stats is False


def test_data_panel_shows_stats():
    layout = DISPLAY_LAYOUTS[DisplayMode.DATA_PANEL]
    assert layout.show_heart is True
    assert layout.show_unit is True
    assert layout.show_stats is True


def test_minimal_hides_everything():
    layout = DISPLAY_LAYOUTS[DisplayMode.MINIMAL]
    assert layout.show_heart is False
    assert layout.show_unit is False
    assert layout.show_stats is False


def test_minimal_is_smallest():
    classic = DISPLAY_LAYOUTS[DisplayMode.CLASSIC]
    minimal = DISPLAY_LAYOUTS[DisplayMode.MINIMAL]
    assert minimal.width < classic.width
    assert minimal.height <= classic.height
