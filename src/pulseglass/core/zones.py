"""心率区间状态机模块。

根据 BPM 值判定当前心率所属区间。
支持 5 区间固定 BPM 模式。
"""

from __future__ import annotations

from enum import IntEnum


class Zone(IntEnum):
    ZONE1 = 0  # 静息/平稳
    ZONE2 = 1  # 专注/燃脂
    ZONE3 = 2  # 高强度
    ZONE4 = 3  # 极速
    ZONE5 = 4  # 极限/恐慌


def get_zone(
    bpm: int,
    *,
    zone1_max: int = 75,
    zone2_max: int = 95,
    zone3_max: int = 115,
    zone4_max: int = 130,
) -> Zone:
    """根据 BPM 返回对应心率区间（5 区间固定数值模式）。

    Zone 1: bpm < zone1_max       (< 75)
    Zone 2: zone1_max <= bpm < zone2_max  (75 ~ 94)
    Zone 3: zone2_max <= bpm < zone3_max  (95 ~ 114)
    Zone 4: zone3_max <= bpm < zone4_max  (115 ~ 129)
    Zone 5: bpm >= zone4_max       (>= 130)
    """
    if bpm < zone1_max:
        return Zone.ZONE1
    if bpm < zone2_max:
        return Zone.ZONE2
    if bpm < zone3_max:
        return Zone.ZONE3
    if bpm < zone4_max:
        return Zone.ZONE4
    return Zone.ZONE5
