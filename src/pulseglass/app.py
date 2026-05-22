"""PulseGlass 应用核心：桥接 BLE 后端与 UI 前端。

BLE 监听在独立线程中运行 asyncio 事件循环，
通过 Qt 信号将 BPM 数据安全传递到 UI 线程。
"""

from __future__ import annotations

import asyncio
import sys
import threading

from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import QApplication

from pulseglass.ble import HeartRateMonitor
from pulseglass.ble.scanner import scan_for_hr_device
from pulseglass.ui.overlay import OverlayWindow


class _Bridge(QObject):
    """线程桥：BLE 线程通过信号将 BPM 传递到 Qt UI 线程。"""

    bpm_updated = pyqtSignal(int)


class PulseGlassApp:
    """PulseGlass 主应用：粘合 BLE 监听器与悬浮窗 UI。"""

    def __init__(self, config: dict, app: QApplication) -> None:
        self._config = config
        self._app = app
        self.monitor: HeartRateMonitor | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None

        # UI
        self.overlay = OverlayWindow()
        x = config.get("ui", {}).get("default_x", 50)
        y = config.get("ui", {}).get("default_y", 50)
        self.overlay.move(x, y)
        self.overlay.show()

        # 线程桥
        self._bridge = _Bridge()
        self._bridge.bpm_updated.connect(self.overlay.update_bpm)

    def _on_heart_rate(self, bpm: int) -> None:
        """BLE 回调（在 BLE 线程中执行）：通过信号传递到 UI 线程。"""
        self._bridge.bpm_updated.emit(bpm)

    def _connect_monitor(self, mac: str) -> None:
        """创建并绑定 HeartRateMonitor。"""
        self.monitor = HeartRateMonitor(mac, self._config["ble"])
        self.monitor.on_heart_rate(self._on_heart_rate)

    def _run_ble_loop(self, mac: str) -> None:
        """在独立线程中运行 asyncio 事件循环。"""
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self.monitor.start())
        except Exception:
            pass
        finally:
            self._loop.close()

    def _start_background(self, mac: str) -> None:
        """启动 BLE 监听线程。"""
        self._connect_monitor(mac)
        self._thread = threading.Thread(target=self._run_ble_loop, args=(mac,), daemon=True)
        self._thread.start()

    def run(self) -> int:
        """启动应用：自动发现设备并连接。"""
        import concurrent.futures

        mac = self._config.get("device", {}).get("mac_address", "")

        if not mac:
            print("正在扫描心率设备...")
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(
                    asyncio.run,
                    scan_for_hr_device(self._config["ble"]["scan_timeout"]),
                )
                device = future.result()

            if device:
                mac = device["address"]
                print(f"发现: {device['name']} ({mac})")
            else:
                print("未发现心率设备。")
                self._app.quit()
                return 1

        print(f"正在连接 {mac} ...")
        self._start_background(mac)
        return self._app.exec_()

    def quit(self) -> None:
        """清理并退出。"""
        if self.monitor:
            self.monitor.stop()
        self._app.quit()
