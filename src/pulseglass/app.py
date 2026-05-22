"""PulseGlass 应用核心：桥接 BLE 后端与 UI 前端。"""

from __future__ import annotations

import asyncio
import sys

import qasync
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

    async def _auto_discover(self) -> str | None:
        """自动扫描支持心率服务的设备，返回 MAC 或 None。"""
        timeout = self._config["ble"]["scan_timeout"]
        print(f"正在扫描心率设备（{timeout}秒）...")
        device = await scan_for_hr_device(timeout)
        if device:
            print(f"发现心率设备: {device['name']} ({device['address']})")
            return device["address"]
        return None

    def quit(self) -> None:
        """清理并退出。"""
        if self.monitor:
            self.monitor.stop()
        self._app.quit()

    def run(self) -> int:
        """启动 qasync 事件循环，自动发现设备并连接。"""
        loop = qasync.QEventLoop(self._app)
        asyncio.set_event_loop(loop)

        async def _start():
            # 优先使用已配置的 MAC
            mac = self._config.get("device", {}).get("mac_address", "")

            if not mac:
                mac = await self._auto_discover()

            if not mac:
                print("未发现心率设备，请确认手环在附近且蓝牙已开启。")
                self._app.quit()
                return

            print(f"正在连接 {mac} ...")
            self._connect_monitor(mac)
            await self.monitor.start()

        with loop:
            loop.create_task(_start())
            return loop.run_forever()
