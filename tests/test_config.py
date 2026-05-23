"""配置模块测试。"""

import json
import tempfile
from pathlib import Path

from pulseglass.core.config import load_config, DEFAULT_CONFIG


def test_default_config_has_required_keys():
    assert "ble" in DEFAULT_CONFIG
    assert "ui" in DEFAULT_CONFIG
    assert "fixed_zones" in DEFAULT_CONFIG
    assert "skin" in DEFAULT_CONFIG


def test_default_skin_is_default():
    assert DEFAULT_CONFIG["skin"] == "default"


def test_fixed_zones_ordering():
    fz = DEFAULT_CONFIG["fixed_zones"]
    assert fz["zone1_max"] < fz["zone2_max"] < fz["zone3_max"] < fz["zone4_max"]


def test_load_config_from_file():
    custom = {
        "skin": "dark_punk",
        "display_mode": "data_panel",
        "fixed_zones": {"zone1_max": 80, "zone2_max": 100, "zone3_max": 130, "zone4_max": 160},
    }
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as f:
        json.dump(custom, f)
        tmp = f.name
    try:
        cfg = load_config(Path(tmp))
        assert cfg["skin"] == "dark_punk"
        assert cfg["display_mode"] == "data_panel"
        assert cfg["fixed_zones"]["zone1_max"] == 80
    finally:
        Path(tmp).unlink()


def test_load_config_missing_file_uses_defaults():
    cfg = load_config(Path("nonexistent.json"))
    assert cfg == DEFAULT_CONFIG
