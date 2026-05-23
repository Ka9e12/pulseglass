"""PulseGlass 应用核心：桥接 BLE 后端与 UI 前端。

asyncio 在主线程运行（bleak/WinRT 要求），
Qt 通过 app.processEvents() 由 asyncio 定时驱动。
"""

from __future__ import annotations

import asyncio
import signal

from PyQt5.QtWidgets import QApplication

from pulseglass.ble import HeartRateMonitor
from pulseglass.ble.scanner import scan_for_hr_device
from pulseglass.ui.overlay import OverlayWindow
from pulseglass.ui.themes import DisplayMode, get_skin


class PulseGlassApp:
    """PulseGlass 主应用：粘合 BLE 监听器与悬浮窗 UI。"""

    RECONNECT_TIMEOUT = 60

    def __init__(self, config: dict, app: QApplication) -> None:
        self._config = config
        self._app = app
        self._loop: asyncio.AbstractEventLoop | None = None
        self.monitor: HeartRateMonitor | None = None

        # UI
        self.overlay = OverlayWindow()
        x = config.get("ui", {}).get("default_x", 50)
        y = config.get("ui", {}).get("default_y", 50)
        self.overlay.move(x, y)

        self.overlay.set_reconnect_callback(self._request_reconnect)
        self.overlay.set_display_mode_callback(self._on_display_mode_switch)
        self.overlay.set_skin_switch_callback(self._on_skin_switch)
        self.overlay.set_zoom_callback(self._on_zoom_change)

        # 注入皮肤
        skin_name = config.get("skin", "default")
        self.overlay.set_skin(get_skin(skin_name))

        # 注入显示模式
        mode_str = config.get("display_mode", "classic")
        mode = DisplayMode[mode_str.upper()] if mode_str.upper() in DisplayMode.__members__ else DisplayMode.CLASSIC
        self.overlay.set_display_mode(mode)

        # 注入区间阈值
        fixed_zones = config.get("fixed_zones", {})
        if fixed_zones:
            self.overlay.set_zone_thresholds(fixed_zones)

        # 初始灰色态
        self.overlay.set_disconnected()

        # 所有设置完成后再显示，避免空白闪现
        self.overlay.show()

    def _on_heart_rate(self, bpm: int) -> None:
        self.overlay.update_bpm(bpm)

    def _on_status_change(self, status: str) -> None:
        if status == "connected":
            self.overlay.set_connected()
        elif status == "disconnected":
            self.overlay.set_disconnected()

    def _connect_monitor(self, mac: str) -> None:
        self.monitor = HeartRateMonitor(mac, self._config["ble"])
        self.monitor.on_heart_rate(self._on_heart_rate)
        self.monitor.on_status_change(self._on_status_change)

    async def _qt_pump(self) -> None:
        while True:
            self._app.processEvents()
            await asyncio.sleep(0.02)

    async def _auto_discover_and_connect(self) -> None:
        mac = self._config.get("device", {}).get("mac_address", "")

        if not mac:
            device = await scan_for_hr_device(self._config["ble"]["scan_timeout"])
            if device:
                mac = device["address"]
            else:
                self.overlay.set_disconnected()
                return

        self._connect_monitor(mac)
        await self.monitor.start(timeout=self.RECONNECT_TIMEOUT)
        self.overlay.set_disconnected()

    def _request_reconnect(self) -> None:
        if self.monitor:
            self.monitor.stop()
        if self._loop and self._loop.is_running():
            self._loop.call_soon_threadsafe(
                lambda: self._loop.create_task(self._auto_discover_and_connect())
            )

    def _on_display_mode_switch(self, mode: DisplayMode) -> None:
        self._config["display_mode"] = mode.name.lower()

    def _on_skin_switch(self, skin_name: str) -> None:
        self._config["skin"] = skin_name

    def _on_zoom_change(self, factor: float) -> None:
        self._config["zoom"] = factor

    def quit(self) -> None:
        if self.monitor:
            self.monitor.stop()
        if self._loop:
            self._loop.stop()
        self._app.quit()

    def run(self) -> int:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop

        loop.create_task(self._qt_pump())
        loop.create_task(self._auto_discover_and_connect())

        # Windows 兼容的 Ctrl+C 退出
        signal.signal(signal.SIGINT, lambda *_: self.quit())

        try:
            loop.run_forever()
        finally:
            loop.close()
        return 0
