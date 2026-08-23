"""不朽者专属作战：重甲集火、伤兵回撤、跟随主力推进。"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ares import ManagerMediator, UnitTreeQueryType
from ares.behaviors.combat import CombatManeuver
from ares.behaviors.combat.individual import AMove, PathUnitToTarget, StutterUnitBack
from cython_extensions.units_utils import cy_in_attack_range
from sc2.unit import Unit
from sc2.units import Units

from bot.combat.base_unit import BaseUnit
from bot.combat.immortal_logic import immortal_target_key, immortal_wounded

if TYPE_CHECKING:
    from ares import AresBot


@dataclass
class ImmortalOffensive(BaseUnit):
    ai: "AresBot"
    config: dict
    mediator: ManagerMediator

    def execute(self, units: Units, **kwargs) -> None:
        assert "attack_target" in kwargs, "attack_target is required"
        attack_target = kwargs["attack_target"]
        retreat_point = kwargs.get("retreat_point")
        near = self.mediator.get_units_in_range(
            start_points=units,
            distances=15,
            query_tree=UnitTreeQueryType.AllEnemy,
            return_as_dict=True,
        )
        for unit in units:
            plan = CombatManeuver()
            enemies = [
                e for e in near[unit.tag]
                if not e.is_memory and not e.is_flying
            ]
            if (
                retreat_point is not None
                and immortal_wounded(
                    unit.shield, unit.health, unit.shield_max, unit.health_max
                )
                and unit.distance_to(retreat_point) > 5.0
            ):
                plan.add(
                    PathUnitToTarget(
                        unit, self.mediator.get_ground_grid, retreat_point
                    )
                )
            else:
                in_range = cy_in_attack_range(unit, Units(enemies, self.ai))
                pool = in_range or enemies
                if pool:
                    target: Unit = max(
                        pool,
                        key=lambda e: immortal_target_key(
                            armored=bool(getattr(e, "is_armored", False)),
                            can_attack_ground=bool(
                                getattr(e, "can_attack_ground", False)
                            ),
                            is_structure=bool(e.is_structure),
                            health=float(e.health + e.shield),
                        ),
                    )
                    if in_range:
                        plan.add(
                            StutterUnitBack(
                                unit,
                                target,
                                True,
                                self.mediator.get_ground_grid,
                            )
                        )
                    else:
                        plan.add(AMove(unit, target.position))
                else:
                    plan.add(
                        PathUnitToTarget(
                            unit, self.mediator.get_ground_grid, attack_target
                        )
                    )
            self.ai.register_behavior(plan)
