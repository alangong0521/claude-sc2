"""观察者专属支援：跟随主力、贴近隐形威胁、遇对空火力自保。"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ares import ManagerMediator, UnitTreeQueryType
from ares.behaviors.combat import CombatManeuver
from ares.behaviors.combat.individual import KeepUnitSafe, PathUnitToTarget
from sc2.ids.unit_typeid import UnitTypeId as UnitID
from sc2.position import Point2
from sc2.units import Units

from bot.combat.base_unit import BaseUnit
from bot.combat.observer_logic import observer_anchor, observer_in_danger

if TYPE_CHECKING:
    from ares import AresBot


_DETECTION_TARGETS = {
    UnitID.LURKERMP,
    UnitID.LURKERMPBURROWED,
    UnitID.WIDOWMINE,
    UnitID.WIDOWMINEBURROWED,
    UnitID.DARKTEMPLAR,
    UnitID.BANSHEE,
    UnitID.GHOST,
}


@dataclass
class ObserverSupport(BaseUnit):
    ai: "AresBot"
    config: dict
    mediator: ManagerMediator

    def execute(self, units: Units, **kwargs) -> None:
        assert "attack_target" in kwargs, "attack_target is required"
        attack_target = kwargs["attack_target"]
        regroup_center = kwargs.get("regroup_center")
        near = self.mediator.get_units_in_range(
            start_points=units,
            distances=12,
            query_tree=UnitTreeQueryType.AllEnemy,
            return_as_dict=True,
        )
        detection_targets = [
            e.position for e in self.ai.enemy_units
            if not e.is_memory and e.type_id in _DETECTION_TARGETS
        ]
        army_xy = (
            (regroup_center.x, regroup_center.y)
            if regroup_center is not None else None
        )
        target_xy = (attack_target.x, attack_target.y)
        for unit in units:
            plan = CombatManeuver()
            air_threat_distances = [
                unit.distance_to(e)
                for e in near[unit.tag]
                if not e.is_memory and getattr(e, "can_attack_air", False)
            ]
            if observer_in_danger(air_threat_distances):
                plan.add(KeepUnitSafe(unit, self.mediator.get_air_grid))
            else:
                anchor = observer_anchor(
                    army_center=army_xy,
                    attack_target=target_xy,
                    detection_targets=[(p.x, p.y) for p in detection_targets],
                )
                plan.add(
                    PathUnitToTarget(
                        unit, self.mediator.get_air_grid, Point2(anchor)
                    )
                )
            self.ai.register_behavior(plan)
