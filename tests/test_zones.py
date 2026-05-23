"""心率区间状态机测试。"""

from pulseglass.core.zones import get_zone, Zone


def test_low_hr_is_zone1():
    assert get_zone(60) == Zone.ZONE1


def test_zone1_boundary():
    assert get_zone(74) == Zone.ZONE1


def test_zone2_lower_boundary():
    assert get_zone(75) == Zone.ZONE2


def test_zone2_mid():
    assert get_zone(85) == Zone.ZONE2


def test_zone2_upper_boundary():
    assert get_zone(94) == Zone.ZONE2


def test_zone3_lower_boundary():
    assert get_zone(95) == Zone.ZONE3


def test_zone3_mid():
    assert get_zone(105) == Zone.ZONE3


def test_zone3_upper_boundary():
    assert get_zone(114) == Zone.ZONE3


def test_zone4_lower_boundary():
    assert get_zone(115) == Zone.ZONE4


def test_zone4_mid():
    assert get_zone(122) == Zone.ZONE4


def test_zone4_upper_boundary():
    assert get_zone(129) == Zone.ZONE4


def test_zone5_lower_boundary():
    assert get_zone(130) == Zone.ZONE5


def test_zone5_high_hr():
    assert get_zone(200) == Zone.ZONE5


def test_get_zone_with_custom_thresholds():
    """自定义阈值应正确覆盖。"""
    t = {"zone1_max": 80, "zone2_max": 100, "zone3_max": 120, "zone4_max": 150}
    assert get_zone(75, **t) == Zone.ZONE1
    assert get_zone(90, **t) == Zone.ZONE2
    assert get_zone(110, **t) == Zone.ZONE3
    assert get_zone(135, **t) == Zone.ZONE4
    assert get_zone(160, **t) == Zone.ZONE5
