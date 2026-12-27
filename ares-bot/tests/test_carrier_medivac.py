"""航母只优先点射放机距离内的医疗运输机。"""
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, patch

root = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(root / "ares-sc2" / "src" / "ares"), str(root / "ares-sc2" / "src"), str(root / "ares-sc2")]
from sc2.ids.unit_typeid import UnitTypeId as UnitID
from bot.combat.generic_offensive import GenericOffensive, carrier_medivac_target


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

    def test_carrier_attacks_other_target_without_weapon_cooldown(self):
        target = SimpleNamespace(type_id=UnitID.MARINE, radius=.5, is_memory=False, can_be_attacked=True)
        carrier = SimpleNamespace(tag=7, type_id=UnitID.CARRIER, radius=1., distance_to=lambda e: 5.)
        nearby = MagicMock()
        nearby.filter.return_value = [target]
        mediator = MagicMock()
        mediator.get_units_in_range.return_value = {7: nearby}
        ai = MagicMock()
        with patch("bot.combat.generic_offensive._pick_focus", return_value=target):
            GenericOffensive(ai, {}, mediator).execute([carrier], attack_target="enemy")
        plan = ai.register_behavior.call_args.args[0]
        self.assertIs(plan.micros[0].target, target)
