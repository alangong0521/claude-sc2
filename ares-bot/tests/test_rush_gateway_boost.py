"""Regression coverage for flows without a transition configuration."""

from collections import defaultdict
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock

_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_ROOT / "ares-sc2" / "src" / "ares"),
                str(_ROOT / "ares-sc2" / "src"), str(_ROOT / "ares-sc2")]

from bot.managers.production_manager import ProductionManager


class RushGatewayBoostTests(TestCase):
    def test_flow_without_transition_does_not_crash(self):
        manager = MagicMock()
        manager._zt_pocket_expand_active.return_value = False
        manager._flow = SimpleNamespace(transition=None, pivot=None)
        manager._opp_race = "zerg"
        manager._ai_build = "macro"
        manager._rush_active = False
        manager._rush_confirmed = False
        manager._transition_active = False
        manager.ai.enemy_units = []
        manager.manager_mediator.get_own_structures_dict = defaultdict(list)
        manager.manager_mediator.get_building_counter = defaultdict(int)
        manager.manager_mediator.get_own_unit_count.return_value = 0

        ProductionManager._rush_gateway_boost(manager)

        manager.ai.register_behavior.assert_not_called()
