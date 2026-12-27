"""探机侦查到达后明确返回己方矿线。"""
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock

root = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(root / "ares-sc2" / "src" / "ares"), str(root / "ares-sc2" / "src"), str(root / "ares-sc2")]
from ares.consts import UnitRole
from bot.main import MyBot


class ScoutReturnTests(TestCase):
    def test_arriving_scout_is_ordered_to_home_minerals(self):
        scout = MagicMock(tag=7)
        scout.distance_to.return_value = 1
        mineral_field = MagicMock()
        mineral_field.closest_to.return_value = "home mineral"
        ai = SimpleNamespace(focused_enemy_start=lambda: "enemy", steer_order={"scout": "on"},
                             _scout_done=True, _scout_tag=7, _player_ctrl={},
                             units=SimpleNamespace(find_by_tag=lambda tag: scout),
                             mediator=MagicMock(), mineral_field=mineral_field, start_location="home")
        MyBot._handle_scout(ai)
        ai.mediator.assign_role.assert_called_once_with(tag=7, role=UnitRole.GATHERING)
        mineral_field.closest_to.assert_called_once_with("home")
        scout.gather.assert_called_once_with("home mineral")
