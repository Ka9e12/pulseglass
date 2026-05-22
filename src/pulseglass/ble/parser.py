"""BLE 心率测量值解析器。

解析 BLE Heart Rate Measurement (UUID 0x2A37) 的原始字节。
"""

from __future__ import annotations


def parse_hr_measurement(data: bytearray) -> int:
    """解析心率测量值数据，返回 BPM。

    0x2A37 数据格式 (Bluetooth SIG HRM spec):
      Byte 0: Flags
        - Bit 0: 0=UINT8 格式, 1=UINT16 格式
      Byte 1 (或 Byte 1-2): 心率值
    """
    if len(data) < 2:
        return 0

    flags = data[0]
    if flags & 0x01:
        return int.from_bytes(data[1:3], byteorder="little")
    return data[1]
