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
from bot.combat.observer_logic import (
    observer_anchor,
    observer_in_danger,
    observer_reserve_anchor,
    observer_should_scout_expansions,
)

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

_ENEMY_TOWNHALLS = {
    UnitID.HATCHERY, UnitID.LAIR, UnitID.HIVE,
    UnitID.NEXUS, UnitID.COMMANDCENTER, UnitID.ORBITALCOMMAND,
    UnitID.PLANETARYFORTRESS,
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
        _known_enemy_bases = sum(
            1 for s in self.ai.enemy_structures
            if s.type_id in _ENEMY_TOWNHALLS
        )
        _visible_threats = sum(
            1 for e in self.ai.enemy_units
            if not e.is_memory
            and not e.is_structure
            and (getattr(e, "can_attack_air", False)
                 or getattr(e, "can_attack_ground", False))
        )
        _scout_expansions = observer_should_scout_expansions(
            now=self.ai.time,
            visible_threats=_visible_threats,
            known_enemy_bases=_known_enemy_bases,
        )
        ordered_units = sorted(units, key=lambda u: u.tag)
        _base_anchors = sorted(
            [(th.position.x, th.position.y) for th in self.ai.townhalls.ready],
            key=lambda p: Point2(p).distance_to(self.ai.focused_enemy_start()),
        )
        for slot, unit in enumerate(ordered_units):
            plan = CombatManeuver()
            air_threat_distances = [
                unit.distance_to(e)
                for e in near[unit.tag]
                if not e.is_memory and getattr(e, "can_attack_air", False)
            ]
            if observer_in_danger(air_threat_distances):
                plan.add(KeepUnitSafe(unit, self.mediator.get_air_grid))
            else:
                _unknown_expansions = [
                    p for p in self.ai.expansion_locations_list
                    if not self.ai.is_visible(p)
                    and all(p.distance_to(th) > 10.0 for th in self.ai.townhalls)
                ] if _scout_expansions else []
                _army_anchor = observer_anchor(
                        army_center=army_xy,
                        attack_target=target_xy,
                        detection_targets=[(p.x, p.y) for p in detection_targets],
                    )
                if slot == 0:
                    anchor = Point2(_army_anchor)
                elif _unknown_expansions and slot >= len(_base_anchors) + 1:
                    anchor = _unknown_expansions[
                        (slot - len(_base_anchors) - 1)
                        % len(_unknown_expansions)
                    ]
                else:
                    anchor = Point2(observer_reserve_anchor(
                        slot=slot,
                        base_anchors=_base_anchors,
                        fallback=_army_anchor,
                    ))
                plan.add(
                    PathUnitToTarget(
                        unit, self.mediator.get_air_grid, anchor
                    )
                )
            self.ai.register_behavior(plan)
