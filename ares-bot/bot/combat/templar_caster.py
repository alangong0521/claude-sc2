"""高阶圣堂武士(高模)专属作战 (M4, combat=templar_caster)。

借 ares `UseAOEAbility` 放灵能风暴(Psi Storm):附近敌人扎堆(≥min_targets)且能量够(≥75)
就 A 一发风暴;否则跟大部队推进/自保。风暴避免落在自己地面单位上(avoid_own_ground)。

⚠️ 未跑局验证(M4):落点预判/能量管理/合体成执政官都没做,需实测(见 status-and-roadmap M4)。
"""
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ares import ManagerMediator, UnitTreeQueryType
from ares.behaviors.combat import CombatManeuver
from ares.behaviors.combat.individual import AMove, KeepUnitSafe, UseAOEAbility
from sc2.ids.ability_id import AbilityId
from sc2.unit import Unit
from sc2.units import Units

from bot.combat.base_unit import BaseUnit
from bot.combat.templar_logic import (
    storm_cast_allowed,
    storm_cast_confirmed,
    storm_command_timed_out,
    storm_prefers_air_targets,
    stormable_enemy,
)

if TYPE_CHECKING:
    from ares import AresBot

# 灵能风暴 ability(离线无法核对 sc2 枚举,getattr 兜底:名字对不上就不放风暴,不崩)
_PSI_STORM = getattr(AbilityId, "PSISTORM_PSISTORM", None)
_STORM_ENERGY = 75
_MIN_TARGETS = 3


@dataclass
class TemplarCaster(BaseUnit):
    ai: "AresBot"
    config: dict
    mediator: ManagerMediator
    _last_storm_at: float = -9999.0
    _pending_storm_tag: int | None = None
    _pending_storm_energy: float = 0.0
    _pending_storm_at: float = -9999.0
    _pending_storm_candidates: int = 0

    def execute(self, units: Units, **kwargs) -> None:
        """逐个高模:能量够+敌扎堆 → 放风暴;否则跟队/自保。

        Keyword Arguments
        -----------------
        attack_target : Point2  大部队推进点
        """
        assert "attack_target" in kwargs, "attack_target is required"
        target = kwargs["attack_target"]

        near: dict[int, Units] = self.mediator.get_units_in_range(
            start_points=units,
            distances=11,   # 风暴范围内的敌人
            query_tree=UnitTreeQueryType.AllEnemy,
            return_as_dict=True,
        )
        pending = (
            units.find_by_tag(self._pending_storm_tag)
            if self._pending_storm_tag is not None
            else None
        )
        if pending is not None and storm_cast_confirmed(
            energy_before=self._pending_storm_energy,
            energy_now=pending.energy,
        ):
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O437:高模灵能风暴确认"
                    f"(候选{self._pending_storm_candidates})"
                ),
            })
            self._pending_storm_tag = None
        elif self._pending_storm_tag is not None and (
            pending is None
            or storm_command_timed_out(
                now=self.ai.time,
                ordered_at=self._pending_storm_at,
            )
        ):
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O437:高模风暴命令超时重选",
            })
            self._pending_storm_tag = None

        command_pending = self._pending_storm_tag is not None
        cast_already = False
        for unit in sorted(units, key=lambda u: u.energy, reverse=True):
            enemies: list[Unit] = [
                u for u in near[unit.tag]
                if stormable_enemy(
                    is_memory=bool(u.is_memory),
                    is_structure=bool(u.is_structure),
                )
            ]
            flying_enemies = [u for u in enemies if u.is_flying]
            prefer_air = storm_prefers_air_targets(
                flying_targets=len(flying_enemies),
                total_targets=len(enemies),
            )
            storm_targets = flying_enemies if prefer_air else enemies
            plan: CombatManeuver = CombatManeuver()
            can_storm = (
                _PSI_STORM is not None
                and not command_pending
                and storm_cast_allowed(
                    energy=unit.energy,
                    targets=len(storm_targets),
                    cast_already=cast_already,
                    now=self.ai.time,
                    last_cast_at=self._last_storm_at,
                    energy_cost=_STORM_ENERGY,
                    min_targets=_MIN_TARGETS,
                )
            )
            if can_storm:
                plan.add(UseAOEAbility(
                    unit, _PSI_STORM, targets=storm_targets,
                    min_targets=_MIN_TARGETS, avoid_own_ground=not prefer_air,
                ))
                cast_already = True
                self._last_storm_at = self.ai.time
                self._pending_storm_tag = unit.tag
                self._pending_storm_energy = unit.energy
                self._pending_storm_at = self.ai.time
                self._pending_storm_candidates = len(storm_targets)
                command_pending = True
            elif self._pending_storm_tag == unit.tag:
                # 已下达 Storm 的高模不能被 KeepUnitSafe/AMove 覆盖命令。
                continue
            elif enemies:
                # 敌近但不放风暴(能量不够)→ 别送,自保
                plan.add(KeepUnitSafe(unit, self.mediator.get_ground_grid))
            else:
                plan.add(AMove(unit, target))  # 跟大部队
            self.ai.register_behavior(plan)
