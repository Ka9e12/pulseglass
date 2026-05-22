"""BLE 心率连接工具：连接指定 MAC 的设备，订阅心率通知并实时打印 BPM。

用法: py connect_hr.py <MAC地址>
示例: py connect_hr.py AA:BB:CC:DD:EE:FF
"""

import asyncio
import sys
import signal

from bleak import BleakClient

# 标准 BLE 心率服务与特征 UUID
HR_SERVICE_UUID = "0000180d-0000-1000-8000-00805f9b34fb"
HR_MEASUREMENT_UUID = "00002a37-0000-1000-8000-00805f9b34fb"

RECONNECT_DELAY = 3.0


def parse_heart_rate(data: bytearray) -> int:
    """解析 BLE 心率测量值数据。

    0x2A37 数据格式:
      Byte 0: Flags
        - Bit 0: 0=UINT8 格式 (Byte 1), 1=UINT16 格式 (Byte 1-2)
      Byte 1 (或 1-2): 心率值 (BPM)
    """
    if not data:
        return 0
    flags = data[0]
    if flags & 0x01:
        # UINT16 格式
        return int.from_bytes(data[1:3], byteorder="little")
    else:
        # UINT8 格式
        return data[1]


def notification_handler(sender, data: bytearray):
    """心率通知回调。"""
    bpm = parse_heart_rate(data)
    print(f"❤️  心率: {bpm} BPM", flush=True)


async def connect_and_listen(mac_address: str):
    """连接设备并持续监听心率通知，断线自动重连。"""
    print(f"正在连接 {mac_address} ...")

    while True:
        try:
            async with BleakClient(mac_address) as client:
                print(f"✅ 已连接: {client.address}")
                print(f"正在订阅心率通知 (UUID: {HR_MEASUREMENT_UUID}) ...\n")

                await client.start_notify(HR_MEASUREMENT_UUID, notification_handler)

                print("=== 监听中，按 Ctrl+C 退出 ===\n")

                # 保持连接，直到用户中断或断线
                while client.is_connected:
                    await asyncio.sleep(1.0)

        except asyncio.CancelledError:
            print("\n用户中断，正在退出...")
            return

        except Exception as e:
            print(f"\n⚠️  连接异常: {e}")
            print(f"将在 {RECONNECT_DELAY} 秒后尝试重连...\n")
            await asyncio.sleep(RECONNECT_DELAY)
            print(f"正在重连 {mac_address} ...")


def main():
    if len(sys.argv) < 2:
        print("用法: py connect_hr.py <MAC地址>")
        print('示例: py connect_hr.py AA:BB:CC:DD:EE:FF')
        sys.exit(1)

    mac = sys.argv[1].strip().upper()

    # 兼容 Windows 上可能出现的 "BluetoothDevice" 前缀格式
    if mac.startswith("BLUETOOTHDEVICE#"):
        pass
    # 兼容用户直接输入 Windows 设备路径
    elif "(" in mac and ")" in mac:
        pass

    print(f"PulseGlass BLE 心率监听工具")
    print(f"目标设备: {mac}\n")

    loop = asyncio.new_event_loop()

    # 处理 Ctrl+C
    task = loop.create_task(connect_and_listen(mac))
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, task.cancel)
        except NotImplementedError:
            # Windows 不完全支持 add_signal_handler，用 KeyboardInterrupt 兜底
            pass

    try:
        loop.run_until_complete(task)
    except KeyboardInterrupt:
        print("\n已退出。")
    finally:
        loop.close()


if __name__ == "__main__":
    main()
