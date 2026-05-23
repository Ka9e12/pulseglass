"""PulseGlass 应用核心：桥接 BLE 后端与 UI 前端。

asyncio 在主线程运行（bleak/WinRT 要求），
Qt 通过 app.processEvents() 由 asyncio 定时驱动。
"""

from __future__ import annotations

import asyncio

from PyQt5.QtWidgets import QApplication

from pulseglass.ble import HeartRateMonitor
from pulseglass.ble.scanner import scan_for_hr_device
from pulseglass.ui.overlay import OverlayWindow


class PulseGlassApp:
    """PulseGlass 主应用：粘合 BLE 监听器与悬浮窗 UI。"""

    def __init__(self, config: dict, app: QApplication) -> None:
        self._config = config
        self._app = app
        self.monitor: HeartRateMonitor | None = None

        # UI
        self.overlay = OverlayWindow()
        x = config.get("ui", {}).get("default_x", 50)
        y = config.get("ui", {}).get("default_y", 50)
        self.overlay.move(x, y)
        self.overlay.show()

    def _on_heart_rate(self, bpm: int) -> None:
        """心率回调：将 BPM 推送到 UI。"""
        self.overlay.update_bpm(bpm)

    def _connect_monitor(self, mac: str) -> None:
        """创建并绑定 HeartRateMonitor。"""
        self.monitor = HeartRateMonitor(mac, self._config["ble"])
        self.monitor.on_heart_rate(self._on_heart_rate)

    async def _qt_pump(self) -> None:
        """定期驱动 Qt 事件处理。"""
        while True:
            self._app.processEvents()
            await asyncio.sleep(0.02)

    async def _auto_discover_and_connect(self) -> None:
        """扫描心率设备并连接。"""
        mac = self._config.get("device", {}).get("mac_address", "")

        if not mac:
            print("Scanning for HR device...")
            device = await scan_for_hr_device(self._config["ble"]["scan_timeout"])
            if device:
                mac = device["address"]
                print(f"Found: {device['name']} ({mac})")
            else:
                print("No HR device found.")
                self._app.quit()
                return

        print(f"Connecting to {mac}...")
        self._connect_monitor(mac)
        await self.monitor.start()

    def quit(self) -> None:
        """清理并退出。"""
        if self.monitor:
            self.monitor.stop()
        self._app.quit()

    def run(self) -> int:
        """启动应用。"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        with loop:
            loop.create_task(self._qt_pump())
            loop.create_task(self._auto_discover_and_connect())
            return loop.run_forever()
