"""Carrier economy and upgrade configuration regression tests."""

import unittest
from bot.flow_config import FlowConfig
from bot.production_plans import carrier_gas_limited_expand


class CarrierEconomyTests(unittest.TestCase):
    def test_second_base_and_air_upgrade_chain(self):
        flow = FlowConfig.load("carrier")
        self.assertEqual((flow.auto_expand.at, flow.auto_expand.to), (210, 2))
        for kind in ("PROTOSSAIRWEAPONS", "PROTOSSAIRARMORS", "PROTOSSSHIELDS"):
            for level in (1, 2, 3):
                self.assertIn(f"{kind}LEVEL{level}", flow.upgrades)
        self.assertEqual(len(flow.upgrade_ids()), len(flow.upgrades))

    def test_expand_only_when_gas_limited_with_no_pending_base(self):
        for bases in (1, 2, 3):
            self.assertTrue(carrier_gas_limited_expand("carrier", 400, 249, bases, 0))
        for args in (("carrier", 399, 0, 1, 0), ("carrier", 400, 250, 1, 0),
                     ("carrier", 400, 0, 4, 0), ("carrier", 400, 0, 2, 1),
                     ("tempest", 400, 0, 1, 0)):
            self.assertFalse(carrier_gas_limited_expand(*args))
