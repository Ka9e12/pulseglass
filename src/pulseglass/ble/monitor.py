"""BLE 心率监听与自动重连模块。

连接指定 BLE 设备，订阅标准心率通知 (0x2A37)，
通过回调将解析后的 BPM 推送给消费者。
"""

from __future__ import annotations

import asyncio
import time
from typing import Callable

from bleak import BleakClient

from pulseglass.ble.parser import parse_hr_measurement


class HeartRateMonitor:
    """心率监听器：连接 BLE 设备并持续推送心率数据。

    用法:
        monitor = HeartRateMonitor("AA:BB:CC:DD:EE:FF", config)
        monitor.on_heart_rate(lambda bpm: print(f"{bpm} BPM"))
        await monitor.start(timeout=60)  # 60秒内自动重连
    """

    def __init__(self, address: str, config: dict) -> None:
        self._address = address
        self._config = config
        self._callbacks: list[Callable[[int], None]] = []
        self._status_callbacks: list[Callable[[str], None]] = []
        self._running = False
        self._status = "disconnected"

    @property
    def status(self) -> str:
        return self._status

    def on_heart_rate(self, callback: Callable[[int], None]) -> None:
        """注册心率更新回调。可多次调用注册多个回调。"""
        self._callbacks.append(callback)

    def on_status_change(self, callback: Callable[[str], None]) -> None:
        """注册连接状态变更回调。回调参数为 "connected" 或 "disconnected"。"""
        self._status_callbacks.append(callback)

    def stop(self) -> None:
        """停止监听循环。"""
        self._running = False

    def _notify_status(self, status: str) -> None:
        self._status = status
        for cb in self._status_callbacks:
            cb(status)

    def _handle_notification(self, _sender, data: bytearray) -> None:
        """BLE 通知回调：解析心率并分发给所有注册回调。"""
        bpm = parse_hr_measurement(data)
        for cb in self._callbacks:
            cb(bpm)

    async def start(self, timeout: float = 0) -> None:
        """连接设备并持续监听，断线自动重连。

        Args:
            timeout: 最大重试秒数。0 表示无限重试。超时后停止重连并返回。
        """
        self._running = True
        hr_char = self._config["heart_rate_char_uuid"]
        reconnect_interval = self._config["reconnect_interval"]
        deadline = time.monotonic() + timeout if timeout > 0 else float("inf")

        while self._running:
            try:
                async with BleakClient(self._address) as client:
                    self._notify_status("connected")

                    await client.start_notify(hr_char, self._handle_notification)

                    # 连接成功后重置 deadline（在线期间不计时）
                    if timeout > 0:
                        deadline = time.monotonic() + timeout

                    while client.is_connected and self._running:
                        await asyncio.sleep(0.5)

                    if not self._running:
                        self._notify_status("disconnected")
                        return

            except asyncio.CancelledError:
                self._notify_status("disconnected")
                return

            except Exception:
                pass

            self._notify_status("disconnected")
            if self._running:
                if time.monotonic() >= deadline:
                    return
                await asyncio.sleep(reconnect_interval)

        self._notify_status("disconnected")
