"""O454:虚空舰专属纯逻辑。"""

from __future__ import annotations


def voidray_target_priority(
    *, armored: bool, flying: bool, can_attack_air: bool, health: float
) -> tuple[int, int, int, float]:
    """重甲飞行对空威胁优先，其次其他重甲/飞行目标与低血单位。"""
    return (
        int(armored and flying and can_attack_air),
        int(armored),
        int(flying),
        -float(health),
    )


def voidray_should_align(
    *, ability_available: bool, armored_targets_in_range: int
) -> bool:
    """至少一个射程内重甲目标时开启棱镜对齐。"""
    return ability_available and armored_targets_in_range > 0


def voidray_should_retreat(
    *, shield_health_percentage: float, enemy_air_threats: int,
    friendly_air_escorts: int, shield_floor: float = 0.35,
) -> bool:
    """残盾或局部对空数量超过护航时回到暴风编队。"""
    return (
        shield_health_percentage < shield_floor
        or enemy_air_threats > max(1, friendly_air_escorts)
    )
