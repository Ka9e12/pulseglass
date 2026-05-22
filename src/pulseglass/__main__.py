"""PulseGlass 入口点。支持 `py -m pulseglass` 启动。"""

import asyncio
from pathlib import Path

from pulseglass.core.config import load_config
from pulseglass.ble import HeartRateMonitor, scan_devices


def main():
    pulseglass = __import__("pulseglass")
    print(f"PulseGlass v{pulseglass.__version__}")

    config = load_config(Path("config.json"))
    mac = config.get("device", {}).get("mac_address", "")

    if not mac:
        print("未配置设备 MAC 地址，正在扫描...")
        devices = asyncio.run(scan_devices(config["ble"]["scan_timeout"]))
        if not devices:
            print("未发现 BLE 设备。")
            return
        print("\n发现设备:")
        for i, d in enumerate(devices, 1):
            print(f"  {i}. {d['name']:<30} {d['address']}")
        print(f"\n请在 config.json 中设置 device.mac_address 后重新运行。")
        return

    print(f"正在连接 {mac} ...")

    def on_hr(bpm: int):
        print(f"❤️  {bpm} BPM", flush=True)

    monitor = HeartRateMonitor(mac, config["ble"])
    monitor.on_heart_rate(on_hr)

    try:
        asyncio.run(monitor.start())
    except KeyboardInterrupt:
        monitor.stop()
        print("\n已退出。")


if __name__ == "__main__":
    main()
