"""PulseGlass 入口点。支持 `py -m pulseglass` 启动。"""

import sys

from PyQt5.QtWidgets import QApplication

from pulseglass.app import PulseGlassApp
from pulseglass.core.config import load_config
from pathlib import Path


def main():
    pulseglass = __import__("pulseglass")
    print(f"PulseGlass v{pulseglass.__version__}")

    config = load_config(Path("config.json"))
    mac = config.get("device", {}).get("mac_address", "")

    if mac:
        print(f"已配置设备: {mac}")
    else:
        print("未配置 MAC 地址，将自动扫描心率设备...")

    app = QApplication(sys.argv)
    pg = PulseGlassApp(config, app)

    # 右键菜单退出时触发完整清理
    original_close = pg.overlay.close
    pg.overlay.close = lambda: (pg.quit(), original_close())

    sys.exit(pg.run())


if __name__ == "__main__":
    main()
