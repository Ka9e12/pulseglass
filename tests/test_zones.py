"""心率区间状态机测试。"""

from pulseglass.core.zones import get_zone, Zone


def test_low_hr_is_zone1():
    assert get_zone(60, zone1_max=90, zone2_max=130) == Zone.ZONE1


def test_zone1_boundary():
    assert get_zone(89, zone1_max=90, zone2_max=130) == Zone.ZONE1


def test_zone2_lower_boundary():
    assert get_zone(90, zone1_max=90, zone2_max=130) == Zone.ZONE2


def test_zone2_mid():
    assert get_zone(110, zone1_max=90, zone2_max=130) == Zone.ZONE2


def test_zone2_upper_boundary():
    assert get_zone(130, zone1_max=90, zone2_max=130) == Zone.ZONE2


def test_zone3_above_threshold():
    assert get_zone(131, zone1_max=90, zone2_max=130) == Zone.ZONE3


def test_zone3_high_hr():
    assert get_zone(180, zone1_max=90, zone2_max=130) == Zone.ZONE3


def test_get_zone_with_config_dict():
    """从配置字典获取阈值的便捷用法。"""
    config = {"zone1_max": 80, "zone2_max": 120}
    assert get_zone(75, **config) == Zone.ZONE1
    assert get_zone(100, **config) == Zone.ZONE2
    assert get_zone(150, **config) == Zone.ZONE3
