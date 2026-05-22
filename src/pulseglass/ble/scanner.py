"""BLE 设备扫描模块。

扫描周围的 BLE 设备，返回设备地址、名称和信号强度列表。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from bleak import BleakScanner


@dataclass
class BLEDeviceInfo:
    address: str
    name: str
    rssi: int


async def scan_devices(timeout: float = 10.0) -> list[dict[str, Any]]:
    """扫描 BLE 设备，返回按信号强度降序排列的设备列表。

    Returns:
        [{"address": "AA:BB:...", "name": "Mi Band 9", "rssi": -45}, ...]
    """
    devices = await BleakScanner.discover(timeout=timeout, return_adv=True)

    results: list[dict[str, Any]] = []
    for address, (device, adv) in devices.items():
        results.append({
            "address": address,
            "name": adv.local_name or device.name or "(未知)",
            "rssi": adv.rssi or -999,
        })

    results.sort(key=lambda d: d["rssi"], reverse=True)
    return results
