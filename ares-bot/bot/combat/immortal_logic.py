"""不朽者专属微操纯逻辑。"""

from __future__ import annotations


def immortal_target_key(
    *, armored: bool, can_attack_ground: bool, is_structure: bool, health: float
) -> tuple[int, int, int, float]:
    """重甲作战单位优先，其次能还手单位；同档点低血目标。"""
    return (
        int(armored),
        int(can_attack_ground and not is_structure),
        int(not is_structure),
        -float(health),
    )


def immortal_wounded(
    shield: float,
    health: float,
    shield_max: float,
    health_max: float,
    threshold: float = 0.35,
) -> bool:
    total_max = max(1.0, float(shield_max) + float(health_max))
    return (float(shield) + float(health)) / total_max < threshold
