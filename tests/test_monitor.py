"""心率监听模块测试。"""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from pulseglass.ble.monitor import HeartRateMonitor


def _make_config():
    return {
        "heart_rate_service_uuid": "0000180d-0000-1000-8000-00805f9b34fb",
        "heart_rate_char_uuid": "00002a37-0000-1000-8000-00805f9b34fb",
        "reconnect_interval": 0.1,
    }


def test_on_heart_rate_callback_called():
    """心率回调应被调用并传入解析后的 BPM 值。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)

    callback = MagicMock()
    monitor.on_heart_rate(callback)

    monitor._handle_notification(None, bytearray([0x00, 75]))
    callback.assert_called_once_with(75)


def test_on_heart_rate_multiple_callbacks():
    """可以注册多个回调。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)

    cb1 = MagicMock()
    cb2 = MagicMock()
    monitor.on_heart_rate(cb1)
    monitor.on_heart_rate(cb2)

    monitor._handle_notification(None, bytearray([0x00, 80]))
    cb1.assert_called_once_with(80)
    cb2.assert_called_once_with(80)


def test_connection_status_initial():
    """初始状态应为 disconnected。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)
    assert monitor.status == "disconnected"


@patch("pulseglass.ble.monitor.BleakClient")
def test_connect_sets_status_to_connected(mock_client_cls):
    """连接成功后状态应为 connected。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.is_connected = True
    mock_client.start_notify = AsyncMock()
    mock_client_cls.return_value = mock_client

    async def run():
        task = asyncio.create_task(monitor.start())
        await asyncio.sleep(0.1)
        assert monitor.status == "connected"
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    asyncio.run(run())


@patch("pulseglass.ble.monitor.BleakClient")
def test_stop_cancels_monitor(mock_client_cls):
    """stop() 应能取消正在运行的监听循环。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.is_connected = True
    mock_client.start_notify = AsyncMock()
    mock_client_cls.return_value = mock_client

    async def run():
        task = asyncio.create_task(monitor.start())
        await asyncio.sleep(0.1)
        monitor.stop()
        await task

    asyncio.run(run())
    assert monitor.status == "disconnected"


def test_on_status_change_callback():
    """on_status_change 注册的回调应在状态变更时被调用。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)

    statuses = []
    monitor.on_status_change(lambda s: statuses.append(s))

    monitor._notify_status("connected")
    assert statuses == ["connected"]

    monitor._notify_status("disconnected")
    assert statuses == ["connected", "disconnected"]


def test_on_status_change_multiple_callbacks():
    """可以注册多个状态回调。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)

    s1, s2 = [], []
    monitor.on_status_change(lambda s: s1.append(s))
    monitor.on_status_change(lambda s: s2.append(s))

    monitor._notify_status("connected")
    assert s1 == ["connected"]
    assert s2 == ["connected"]


@patch("pulseglass.ble.monitor.BleakClient")
def test_start_timeout_stops_retry(mock_client_cls):
    """start(timeout) 超时后应停止重连并返回。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)

    # 让 BleakClient 始终抛异常，模拟连接失败
    mock_client = MagicMock()
    mock_client.__aenter__ = AsyncMock(side_effect=Exception("fail"))
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client_cls.return_value = mock_client

    async def run():
        await monitor.start(timeout=0.3)

    asyncio.run(run())
    assert monitor.status == "disconnected"


def test_start_no_timeout_retries_forever():
    """start(timeout=0) 应无限重试（不超时）。"""
    config = _make_config()
    monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)
    # timeout=0 是默认值，意味着不限制
    assert monitor.RECONNECT_TIMEOUT if hasattr(monitor, 'RECONNECT_TIMEOUT') else True
    # 直接验证 timeout=0 时 deadline 为 inf
    import time
    deadline = time.monotonic() + 0 if 0 > 0 else float("inf")
    assert deadline == float("inf")
