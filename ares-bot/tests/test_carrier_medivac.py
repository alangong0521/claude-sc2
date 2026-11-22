"""航母只优先点射放机距离内的医疗运输机。"""
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase

root = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(root / "ares-sc2" / "src" / "ares"), str(root / "ares-sc2" / "src"), str(root / "ares-sc2")]
from sc2.ids.unit_typeid import UnitTypeId as UnitID
from bot.combat.generic_offensive import carrier_medivac_target


class CarrierMedivacTests(TestCase):
    def test_prioritizes_visible_nearest_in_range_without_chasing(self):
        carrier = SimpleNamespace(radius=1., distance_to=lambda enemy: enemy.dist)
        def enemy(kind, dist, memory=False):
            return SimpleNamespace(type_id=kind, dist=dist, radius=0.5, is_memory=memory, can_be_attacked=True)
        far = enemy(UnitID.MEDIVAC, 12.)
        hidden = enemy(UnitID.MEDIVAC, 3., True)
        near = enemy(UnitID.MEDIVAC, 8.)
        self.assertIs(carrier_medivac_target(carrier, [far, hidden, enemy(UnitID.MARINE, 2.), near]), near)
        self.assertIsNone(carrier_medivac_target(carrier, [far, hidden]))
