"""心率区间状态机模块。

根据 BPM 值判定当前心率所属区间。
"""

from __future__ import annotations

from enum import IntEnum


class Zone(IntEnum):
    ZONE1 = 0  # 静息/平稳
    ZONE2 = 1  # 专注/燃脂
    ZONE3 = 2  # 极限/恐慌


def get_zone(bpm: int, zone1_max: int = 90, zone2_max: int = 130) -> Zone:
    """根据 BPM 返回对应心率区间。

    Zone 1: bpm < zone1_max
    Zone 2: zone1_max <= bpm <= zone2_max
    Zone 3: bpm > zone2_max
    """
    if bpm < zone1_max:
        return Zone.ZONE1
    if bpm <= zone2_max:
        return Zone.ZONE2
    return Zone.ZONE3
