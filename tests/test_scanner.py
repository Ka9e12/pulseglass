"""BLE 扫描模块测试。"""

import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

from pulseglass.ble.scanner import scan_devices


def _make_mock_device(address: str, name: str, rssi: int):
    device = MagicMock()
    device.address = address
    device.name = name
    adv = MagicMock()
    adv.local_name = name
    adv.rssi = rssi
    return device, adv


@patch("pulseglass.ble.scanner.BleakScanner.discover", new_callable=AsyncMock)
async def test_scan_returns_formatted_list(mock_discover):
    dev1, adv1 = _make_mock_device("AA:BB:CC:DD:EE:FF", "Mi Band 9", -45)
    dev2, adv2 = _make_mock_device("11:22:33:44:55:66", "Some Device", -67)

    mock_discover.return_value = {
        "AA:BB:CC:DD:EE:FF": (dev1, adv1),
        "11:22:33:44:55:66": (dev2, adv2),
    }

    results = await scan_devices(timeout=5.0)
    assert len(results) == 2
    assert results[0]["address"] == "AA:BB:CC:DD:EE:FF"
    assert results[0]["name"] == "Mi Band 9"
    assert results[0]["rssi"] == -45


@patch("pulseglass.ble.scanner.BleakScanner.discover", new_callable=AsyncMock)
async def test_scan_empty_returns_empty_list(mock_discover):
    mock_discover.return_value = {}

    results = await scan_devices(timeout=1.0)
    assert results == []


@patch("pulseglass.ble.scanner.BleakScanner.discover", new_callable=AsyncMock)
async def test_scan_uses_provided_timeout(mock_discover):
    mock_discover.return_value = {}

    await scan_devices(timeout=3.5)
    mock_discover.assert_called_once_with(
        timeout=3.5, return_adv=True
    )
