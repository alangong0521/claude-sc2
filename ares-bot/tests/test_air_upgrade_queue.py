"""An unavailable upgrade must not block another research building."""

from collections import defaultdict
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import MagicMock

_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_ROOT / "ares-sc2" / "src" / "ares"),
                str(_ROOT / "ares-sc2" / "src"), str(_ROOT / "ares-sc2")]

from ares.behaviors.macro import MacroPlan, UpgradeController
from sc2.data import Race
from sc2.dicts.unit_research_abilities import RESEARCH_INFO
from sc2.ids.unit_typeid import UnitTypeId
from sc2.ids.upgrade_id import UpgradeId


class AirUpgradeQueueTests(TestCase):
    def test_unavailable_core_does_not_block_forge(self):
        ai = MagicMock()
        ai.race = Race.Protoss
        ai.pending_or_complete_upgrade.return_value = False
        ai.can_afford.return_value = True
        forge = MagicMock(is_ready=True, is_idle=True, is_powered=True)
        upgrade = UpgradeId.PROTOSSSHIELDSLEVEL1
        forge.abilities = [RESEARCH_INFO[UnitTypeId.FORGE][upgrade]["ability"]]
        mediator = MagicMock()
        mediator.get_own_structures_dict = defaultdict(list, {UnitTypeId.FORGE: [forge]})
        plan = MacroPlan()
        for item in (UpgradeId.PROTOSSAIRWEAPONSLEVEL1, upgrade):
            plan.add(UpgradeController([item], base_location=MagicMock(),
                                       auto_tech_up_enabled=False))

        self.assertTrue(plan.execute(ai, {}, mediator))
        forge.research.assert_called_once_with(upgrade)
