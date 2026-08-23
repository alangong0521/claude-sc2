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


def storm_prefers_air_targets(
    *, flying_targets: int, total_targets: int, min_flying_targets: int = 5
) -> bool:
    """O437:腐化/维京大团优先按纯空军簇选点。

    常规 ``avoid_own_ground`` 会在空军贴着我方地面屏障时拒绝施法；只在
    至少五个真实飞行目标成团时承担友军地面溅射风险，确保反空军 Storm
    不会永远停留在候选阶段。
    """
    return total_targets >= flying_targets >= min_flying_targets


def storm_cast_confirmed(
    *, energy_before: float, energy_now: float, min_energy_spent: float = 60.0
) -> bool:
    """O437:以能量真实下降确认 Storm 已成交，而非把注册行为当施法。"""
    return energy_before - energy_now >= min_energy_spent


def storm_command_timed_out(
    *, now: float, ordered_at: float, timeout: float = 4.0
) -> bool:
    """O437:移动目标/友军遮挡导致命令未成交时，有限等待后允许重选点。"""
    return now - ordered_at >= timeout
