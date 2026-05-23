"""PulseGlass 入口点。支持 `py -m pulseglass` 启动。"""

import sys
from pathlib import Path

from PyQt5.QtWidgets import QApplication

from pulseglass.app import PulseGlassApp
from pulseglass.core.config import load_config


def _app_dir() -> Path:
    """获取应用根目录（兼容打包后 exe 和开发环境）。"""
    # PyInstaller 打包后 sys.executable 指向 exe 本身
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent.parent


def main():
    pulseglass = __import__("pulseglass")
    print(f"PulseGlass v{pulseglass.__version__}")

    base = _app_dir()
    config = load_config(base / "config.json")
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
