"""配置管理：加载 config.json，缺失时使用默认值。"""

import copy
import json
from pathlib import Path
from typing import Any

DEFAULT_CONFIG: dict[str, Any] = {
    "device": {
        "mac_address": "",
    },
    "ble": {
        "scan_timeout": 10.0,
        "reconnect_interval": 5.0,
        "heart_rate_service_uuid": "0000180d-0000-1000-8000-00805f9b34fb",
        "heart_rate_char_uuid": "00002a37-0000-1000-8000-00805f9b34fb",
    },
    "ui": {
        "opacity": 0.85,
        "default_x": 50,
        "default_y": 50,
    },
    "mode": "fixed_bpm",
    "skin": "default",
    "fixed_zones": {
        "zone1_max": 75,
        "zone2_max": 95,
        "zone3_max": 115,
        "zone4_max": 130,
    },
}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_config(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        return copy.deepcopy(DEFAULT_CONFIG)

    with open(config_path, encoding="utf-8") as f:
        user_config = json.load(f)

    return _deep_merge(DEFAULT_CONFIG, user_config)
