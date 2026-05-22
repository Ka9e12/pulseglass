"""BLE 扫描工具：列出周围所有蓝牙低功耗设备。

用法: py scan_devices.py [--timeout 10]
"""

import asyncio
import argparse

from bleak import BleakScanner


async def scan(timeout: float):
    print(f"正在扫描周围 BLE 设备（{timeout} 秒）...\n")
    devices = await BleakScanner.discover(timeout=timeout, return_adv=True)

    if not devices:
        print("未发现任何 BLE 设备。请确认：")
        print("  1. 电脑蓝牙已开启")
        print("  2. 手环在附近且电量充足")
        print("  3. 手环未被其他 App 占用连接")
        return

    print(f"发现 {len(devices)} 个设备:\n")
    print(f"{'MAC 地址':<22} {'名称':<30} {'信号(dBm)':<10}")
    print("-" * 62)

    for addr, (device, adv) in sorted(
        devices.items(), key=lambda x: x[1][1].rssi or -999, reverse=True
    ):
        name = adv.local_name or device.name or "(未知)"
        rssi = adv.rssi or "N/A"
        print(f"{addr:<22} {name:<30} {rssi:<10}")

    print("\n请在列表中找到你的手环，复制其 MAC 地址（如 AA:BB:CC:DD:EE:FF）。")


def main():
    parser = argparse.ArgumentParser(description="扫描 BLE 设备")
    parser.add_argument("--timeout", type=float, default=10.0, help="扫描时长（秒）")
    args = parser.parse_args()
    asyncio.run(scan(args.timeout))


if __name__ == "__main__":
    main()
