"""高阶圣堂纯逻辑：灵能风暴候选过滤。"""

from __future__ import annotations


def stormable_enemy(*, is_memory: bool, is_structure: bool) -> bool:
    """真实单位均可成为风暴候选；空中单位不能被错误排除。"""
    return not is_memory and not is_structure
