"""心率数据解析器测试。"""

from pulseglass.ble.parser import parse_hr_measurement


def test_uint8_format_heart_rate():
    """Flags bit0=0 时，心率在 Byte 1 (UINT8)。"""
    data = bytearray([0x00, 72])
    assert parse_hr_measurement(data) == 72


def test_uint16_format_heart_rate():
    """Flags bit0=1 时，心率在 Byte 1-2 (UINT16 little-endian)。"""
    data = bytearray([0x01, 0x00, 0x01])  # 256 in little-endian
    assert parse_hr_measurement(data) == 256


def test_empty_data_returns_zero():
    """空数据返回 0。"""
    assert parse_hr_measurement(bytearray()) == 0


def test_single_byte_returns_zero():
    """仅有 flags 字节无心率值时返回 0。"""
    assert parse_hr_measurement(bytearray([0x00])) == 0


def test_uint8_boundary_255():
    """UINT8 最大值 255。"""
    data = bytearray([0x00, 0xFF])
    assert parse_hr_measurement(data) == 255


def test_uint16_realistic_high_hr():
    """UINT16 格式的真实高心率值。"""
    data = bytearray([0x01, 0x8C, 0x00])  # 140
    assert parse_hr_measurement(data) == 140


def test_ignores_extra_bytes():
    """多余字节（如 RR-interval 数据）不影响心率解析。"""
    data = bytearray([0x00, 75, 0x11, 0x22, 0x33])
    assert parse_hr_measurement(data) == 75
