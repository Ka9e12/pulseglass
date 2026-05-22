"""BLE 扫描模块测试。"""

import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

from pulseglass.ble.scanner import scan_devices, scan_for_hr_device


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


def _make_hr_mock_device(address: str, name: str, rssi: int):
    device = MagicMock()
    device.address = address
    device.name = name
    adv = MagicMock()
    adv.local_name = name
    adv.rssi = rssi
    adv.service_uuids = ["0000180d-0000-1000-8000-00805f9b34fb"]
    return device, adv


@patch("pulseglass.ble.scanner.BleakScanner.discover", new_callable=AsyncMock)
async def test_scan_for_hr_device_finds_hr_device(mock_discover):
    dev1, adv1 = _make_hr_mock_device("AA:BB:CC:DD:EE:FF", "Mi Band 9", -45)
    dev2, adv2 = _make_mock_device("11:22:33:44:55:66", "Random Device", -67)
    adv2.service_uuids = []

    mock_discover.return_value = {
        "AA:BB:CC:DD:EE:FF": (dev1, adv1),
        "11:22:33:44:55:66": (dev2, adv2),
    }

    result = await scan_for_hr_device(timeout=5.0)
    assert result is not None
    assert result["address"] == "AA:BB:CC:DD:EE:FF"


@patch("pulseglass.ble.scanner.BleakScanner.discover", new_callable=AsyncMock)
async def test_scan_for_hr_device_returns_none_when_not_found(mock_discover):
    dev1, adv1 = _make_mock_device("11:22:33:44:55:66", "Random", -67)
    adv1.service_uuids = []

    mock_discover.return_value = {
        "11:22:33:44:55:66": (dev1, adv1),
    }

    result = await scan_for_hr_device(timeout=5.0)
    assert result is None
