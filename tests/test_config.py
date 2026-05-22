"""配置模块测试。"""

import json
import tempfile
from pathlib import Path

from pulseglass.core.config import load_config, DEFAULT_CONFIG


def test_default_config_has_required_keys():
    """默认配置必须包含所有必要字段。"""
    assert "ble" in DEFAULT_CONFIG
    assert "ui" in DEFAULT_CONFIG
    assert "zones" in DEFAULT_CONFIG


def test_default_config_zones_boundaries():
    """Zone 阈值必须满足: zone1 < zone2。"""
    zones = DEFAULT_CONFIG["zones"]
    assert zones["zone1_max"] < zones["zone2_max"]


def test_load_config_from_file():
    """从 JSON 文件加载配置应覆盖默认值。"""
    custom = {
        "zones": {
            "zone1_max": 80,
            "zone2_max": 120,
        }
    }
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as f:
        json.dump(custom, f)
        tmp = f.name

    try:
        cfg = load_config(Path(tmp))
        assert cfg["zones"]["zone1_max"] == 80
        assert cfg["zones"]["zone2_max"] == 120
        # 未覆盖的键保留默认值
        assert "ble" in cfg
    finally:
        Path(tmp).unlink()


def test_load_config_missing_file_uses_defaults():
    """配置文件不存在时应回退到默认配置。"""
    cfg = load_config(Path("nonexistent.json"))
    assert cfg == DEFAULT_CONFIG
