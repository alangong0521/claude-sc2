"""高阶圣堂纯逻辑：灵能风暴候选过滤。"""

from __future__ import annotations


def stormable_enemy(*, is_memory: bool, is_structure: bool) -> bool:
    """真实单位均可成为风暴候选；空中单位不能被错误排除。"""
    return not is_memory and not is_structure


def storm_cast_allowed(
    *,
    energy: float,
    targets: int,
    cast_already: bool,
    now: float,
    last_cast_at: float,
    energy_cost: float = 75.0,
    min_targets: int = 3,
    command_cooldown: float = 1.0,
) -> bool:
    """同一执行帧只允许一名高模放风暴，并抑制重复下令。"""
    return (
        not cast_already
        and energy >= energy_cost
        and targets >= min_targets
        and now - last_cast_at >= command_cooldown
    )
