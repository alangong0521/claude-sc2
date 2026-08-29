"""O542 动态塔预算接线测试：在建矿区与附近塔承诺同步入账。"""

import math
import os
import sys
import unittest
from collections import defaultdict
from types import SimpleNamespace

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path[:0] = [
    os.path.join(_ROOT, "ares-sc2", "src", "ares"),
    os.path.join(_ROOT, "ares-sc2", "src"),
    os.path.join(_ROOT, "ares-sc2"),
    _ROOT,
]

from bot.managers.production_manager import ProductionManager  # noqa: E402
from bot.production_plans import dynamic_cannon_budget  # noqa: E402
from sc2.ids.unit_typeid import UnitTypeId as UnitID  # noqa: E402


class _Position:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def distance_to(self, other: "_Position") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)


def _townhall(x: float, *, ready: bool) -> SimpleNamespace:
    return SimpleNamespace(position=_Position(x, 0.0), is_ready=ready)


def _mineral_patch(x: float, remaining: float) -> SimpleNamespace:
    return SimpleNamespace(
        position=_Position(x + 1.0, 0.0), mineral_contents=remaining
    )


def _manager(*, future_minerals: float = 9000.0) -> ProductionManager:
    main = _townhall(0.0, ready=True)
    natural = _townhall(32.0, ready=True)
    future = _townhall(64.0, ready=False)
    pm = ProductionManager.__new__(ProductionManager)
    pm._opp_race = "zerg"
    pm._ai_build = "macro"
    pm.ai = SimpleNamespace(
        start_location=main.position,
        ready_townhalls=[main, natural],
        townhalls=[main, natural, future],
        mineral_field=[
            _mineral_patch(32.0, 9000.0),
            _mineral_patch(64.0, future_minerals),
        ],
        structures=[],
        supply_used=57.0,
    )
    pm.manager_mediator = SimpleNamespace(
        get_building_tracker_dict={},
        get_building_counter=defaultdict(int),
    )
    pm._enemy_army_supply_credited = lambda: 1.0
    return pm


class TestDynamicCannonBudgetWiring(unittest.TestCase):
    def test_unready_nexus_only_enters_committed_equivalents(self):
        pm = _manager()
        self.assertEqual(pm._healthy_expansion_equivalents(), 1.0)
        self.assertEqual(pm._committed_expansion_equivalents(), 2.0)

    def test_budget_rises_when_future_base_and_towers_are_committed(self):
        pm = _manager()
        self.assertEqual(
            dynamic_cannon_budget(
                own_supply=57.0,
                enemy_supply_credited=1.0,
                expansion_equivalents=(
                    pm._healthy_expansion_equivalents()
                ),
            ),
            10,
        )
        self.assertEqual(pm._dynamic_cannon_budget(), 12)

    def test_future_base_budget_keeps_mineral_depletion_weight(self):
        pm = _manager(future_minerals=4500.0)
        self.assertEqual(pm._committed_expansion_equivalents(), 1.5)
        self.assertEqual(pm._dynamic_cannon_budget(), 11)

    def test_healthy_expansion_overlap_and_unknown_routes_stay_out_of_main(self):
        pm = _manager()
        overlap = _Position(22.0, 0.0)
        main_only = _Position(5.0, 0.0)
        self.assertEqual(pm._expansion_defense_weight_at(overlap), 1.0)
        pm.ai.structures = [
            SimpleNamespace(type_id=UnitID.PHOTONCANNON, position=overlap),
            SimpleNamespace(type_id=UnitID.PHOTONCANNON, position=main_only),
        ]
        pm.manager_mediator.get_building_counter[UnitID.PHOTONCANNON] = 2
        self.assertEqual(pm._main_production_cannon_ledger(), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
