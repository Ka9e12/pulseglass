"""PulseGlass 应用核心：桥接 BLE 后端与 UI 前端。"""

from __future__ import annotations

import asyncio
import sys

import qasync
from PyQt5.QtWidgets import QApplication

from pulseglass.ble import HeartRateMonitor
from pulseglass.ui.overlay import OverlayWindow


class PulseGlassApp:
    """PulseGlass 主应用：粘合 BLE 监听器与悬浮窗 UI。"""

    def __init__(self, config: dict, app: QApplication) -> None:
        self._config = config
        self._app = app

        # UI
        self.overlay = OverlayWindow()
        x = config.get("ui", {}).get("default_x", 50)
        y = config.get("ui", {}).get("default_y", 50)
        self.overlay.move(x, y)
        self.overlay.show()

        # BLE 后端
        mac = config.get("device", {}).get("mac_address", "")
        if mac:
            self.monitor = HeartRateMonitor(mac, config["ble"])
            self.monitor.on_heart_rate(self._on_heart_rate)
        else:
            self.monitor = None

    def _on_heart_rate(self, bpm: int) -> None:
        """心率回调：将 BPM 推送到 UI。"""
        self.overlay.update_bpm(bpm)

    def quit(self) -> None:
        """清理并退出。"""
        if self.monitor:
            self.monitor.stop()
        self._app.quit()

    def run(self) -> int:
        """启动 qasync 事件循环并运行。"""
        loop = qasync.QEventLoop(self._app)
        asyncio.set_event_loop(loop)

        with loop:
            if self.monitor:
                loop.create_task(self.monitor.start())
            return loop.run_forever()
