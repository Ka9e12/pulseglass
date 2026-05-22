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


async def scan_for_hr_device(
    timeout: float = 10.0,
) -> dict[str, Any] | None:
    """扫描支持心率服务的 BLE 设备，返回信号最强的那个。

    通过检查设备的 service UUIDs 是否包含标准心率服务 (0x180D) 来筛选。
    返回 {"address": "...", "name": "...", "rssi": ...} 或 None。
    """
    HR_SERVICE = "0000180d-0000-1000-8000-00805f9b34fb"

    devices = await BleakScanner.discover(timeout=timeout, return_adv=True)

    candidates: list[dict[str, Any]] = []
    for address, (device, adv) in devices.items():
        uuids = adv.service_uuids or []
        if any(u.lower() == HR_SERVICE for u in uuids):
            candidates.append({
                "address": address,
                "name": adv.local_name or device.name or "(未知)",
                "rssi": adv.rssi or -999,
            })

    if not candidates:
        return None

    candidates.sort(key=lambda d: d["rssi"], reverse=True)
    return candidates[0]
