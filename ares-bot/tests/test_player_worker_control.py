"""Player-selected workers must not be reclaimed while building."""
from collections import defaultdict
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock

root = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(root / "ares-sc2" / "src" / "ares"), str(root / "ares-sc2" / "src"), str(root / "ares-sc2")]
from ares.consts import ID, TIME_ORDER_COMMENCED, UnitRole
from sc2.ids.unit_typeid import UnitTypeId
from bot.main import MyBot


class PlayerWorkerControlTests(TestCase):
    def test_unaffordable_idle_builder_is_released_after_grace(self):
        worker = SimpleNamespace(tag=9, gather=MagicMock())
        mediator = MagicMock()
        mediator.get_building_tracker_dict = {
            9: {ID: UnitTypeId.FORGE, TIME_ORDER_COMMENCED: 130.0}
        }
        mediator.get_building_counter = defaultdict(int, {UnitTypeId.FORGE: 1})
        minerals = SimpleNamespace(closest_to=lambda unit: "mineral")
        ai = SimpleNamespace(
            workers=SimpleNamespace(idle=[worker]), mediator=mediator, time=130.0,
            _last_idle_sweep=0.0, _current_role=lambda tag: UnitRole.BUILDING.name,
            _idle_builder_fuse_release=lambda unit, info: False,
            production_manager=SimpleNamespace(
                rush_active=False, _defense_urgent=False,
                _mineral_income_per_sec=lambda: 100.0,
            ),
            can_afford=lambda structure: False, mineral_field=minerals,
            minerals=0, calculate_cost=lambda structure: SimpleNamespace(minerals=150),
            _o11_released_at={},
        )
        MyBot._handle_idle_workers(ai)
        self.assertIn(9, mediator.get_building_tracker_dict)
        ai.time = 136.1
        MyBot._handle_idle_workers(ai)
        self.assertNotIn(9, mediator.get_building_tracker_dict)
        self.assertEqual(mediator.get_building_counter[UnitTypeId.FORGE], 0)
        self.assertEqual(ai._o11_released_at[UnitTypeId.FORGE], 136.1)
        mediator.assign_role.assert_called_with(tag=9, role=UnitRole.GATHERING)
        worker.gather.assert_called_once_with("mineral")

    def test_selected_builder_released_and_manual_build_protected(self):
        worker = SimpleNamespace(tag=7, type_id=SimpleNamespace(name="PROBE"), is_selected=True, orders=[])
        mediator = MagicMock()
        mediator.get_building_tracker_dict = {7: {ID: UnitTypeId.FORGE}}
        mediator.get_building_counter = defaultdict(int, {UnitTypeId.FORGE: 1})
        ai = SimpleNamespace(time=0., state=SimpleNamespace(actions_unit_commands=[]), units=[worker],
                             all_own_units=SimpleNamespace(find_by_tag=lambda tag: worker), mediator=mediator,
                             _player_ctrl={}, _events=[], _scout_tag=None, _current_role=lambda tag: "BUILDING")
        MyBot._handle_player_control(ai)
        mediator.assign_role.assert_called_with(tag=7, role=UnitRole.PERSISTENT_BUILDER)
        self.assertNotIn(7, mediator.get_building_tracker_dict)
        self.assertEqual(mediator.get_building_counter[UnitTypeId.FORGE], 0)
        ai.time = 1.
        ai.state.actions_unit_commands = [SimpleNamespace(unit_tags=[7], ability_id=SimpleNamespace(name="BUILD_NEXUS"))]
        MyBot._handle_player_control(ai)
        worker.is_selected = False
        worker.orders = [SimpleNamespace(ability=SimpleNamespace(id=SimpleNamespace(name="BUILD_NEXUS")))]
        ai.state.actions_unit_commands = []
        ai.time = 40.
        MyBot._handle_player_control(ai)
        self.assertIn(7, ai._player_ctrl)
        worker.orders = []
        MyBot._handle_player_control(ai)
        mediator.assign_role.assert_called_with(tag=7, role=UnitRole.GATHERING)
        self.assertNotIn(7, ai._player_ctrl)
