"""O454:虚空舰贴暴风护航、重甲棱镜与劣势撤退。"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ares import ManagerMediator, UnitTreeQueryType
from ares.behaviors.combat import CombatManeuver
from ares.behaviors.combat.individual import AttackTarget, PathUnitToTarget
from sc2.ids.ability_id import AbilityId
from sc2.ids.unit_typeid import UnitTypeId as UnitID
from sc2.position import Point2
from sc2.units import Units

from bot.combat.base_unit import BaseUnit
from bot.combat.voidray_logic import (
    voidray_should_align,
    voidray_should_retreat,
    voidray_target_priority,
)
from bot.production_plans import strategic_air_retreat_active

if TYPE_CHECKING:
    from ares import AresBot


_ALIGN = AbilityId.EFFECT_VOIDRAYPRISMATICALIGNMENT


@dataclass
class VoidrayOffensive(BaseUnit):
    ai: "AresBot"
    config: dict
    mediator: ManagerMediator

    def execute(self, units: Units, **kwargs) -> None:
        assert "attack_target" in kwargs, "attack_target is required"
        attack_target: Point2 = kwargs["attack_target"]
        air_retreat_target = kwargs.get("air_retreat_target")
        strategic_retreat = strategic_air_retreat_active(
            retreat_latched=kwargs.get("strategic_air_retreat", False),
            target_available=air_retreat_target is not None,
        )
        tempests = self.ai.units.filter(lambda u: u.type_id == UnitID.TEMPEST)
        escort = tempests.center if tempests else self.ai.start_location
        near = self.mediator.get_units_in_range(
            start_points=units,
            distances=12,
            query_tree=UnitTreeQueryType.AllEnemy,
            return_as_dict=True,
        )

        for unit in units:
            enemies = near[unit.tag].filter(lambda e: not e.is_memory)
            air_threats = [e for e in enemies if getattr(e, "can_attack_air", False)]
            friendly_escorts = sum(
                1 for ally in [*tempests, *units]
                if ally.tag != unit.tag and ally.distance_to(unit) <= 12.0
            )
            plan = CombatManeuver()
            if strategic_retreat:
                plan.add(
                    PathUnitToTarget(
                        unit, self.mediator.get_air_grid, air_retreat_target
                    )
                )
                self.ai.register_behavior(plan)
                continue
            if voidray_should_retreat(
                shield_health_percentage=unit.shield_health_percentage,
                enemy_air_threats=len(air_threats),
                friendly_air_escorts=friendly_escorts,
            ):
                plan.add(PathUnitToTarget(unit, self.mediator.get_air_grid, escort))
                self.ai.register_behavior(plan)
                continue

            armored_in_range = [
                e for e in enemies
                if e.is_armored and unit.distance_to(e) <= 8.0
            ]
            if voidray_should_align(
                ability_available=_ALIGN in unit.abilities,
                armored_targets_in_range=len(armored_in_range),
            ):
                unit(_ALIGN)
                continue

            if enemies:
                target = max(
                    enemies,
                    key=lambda e: voidray_target_priority(
                        armored=bool(e.is_armored),
                        flying=bool(e.is_flying),
                        can_attack_air=bool(getattr(e, "can_attack_air", False)),
                        health=e.health + e.shield,
                    ),
                )
                plan.add(AttackTarget(unit=unit, target=target))
            else:
                destination = escort if unit.distance_to(escort) > 6.0 else attack_target
                plan.add(PathUnitToTarget(unit, self.mediator.get_air_grid, destination))
            self.ai.register_behavior(plan)
