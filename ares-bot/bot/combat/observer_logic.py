"""观察者跟队/侦测牵引纯逻辑。"""

from __future__ import annotations

from math import hypot


def _distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    return hypot(a[0] - b[0], a[1] - b[1])


def observer_anchor(
    *,
    army_center: tuple[float, float] | None,
    attack_target: tuple[float, float],
    detection_targets: list[tuple[float, float]],
    max_leash: float = 14.0,
) -> tuple[float, float]:
    """只追主力14格内的隐形威胁，否则留在主力中心，避免单独送死。"""
    base = army_center or attack_target
    nearby = [p for p in detection_targets if _distance(p, base) <= max_leash]
    return min(nearby, key=lambda p: _distance(p, base)) if nearby else base


def observer_in_danger(
    enemy_air_threat_distances: list[float], danger_radius: float = 10.0
) -> bool:
    return any(float(d) <= danger_radius for d in enemy_air_threat_distances)


def observer_should_scout_expansions(
    *, now: float, visible_threats: int, known_enemy_bases: int,
    start_at: float = 900.0, known_target: int = 2,
) -> bool:
    """O444:安全期敌矿情报不足时，观察者离队巡查未知扩张点。"""
    return (
        now >= start_at
        and visible_threats == 0
        and known_enemy_bases < known_target
    )


def observer_reserve_anchor(
    *, slot: int, base_anchors: list[tuple[float, float]],
    fallback: tuple[float, float],
) -> tuple[float, float]:
    """多观察者分散驻守：slot1+依次覆盖前沿/后方基地，避免扎堆同死。"""
    if slot <= 0 or not base_anchors:
        return fallback
    return base_anchors[(slot - 1) % len(base_anchors)]
