from bot.production_plans import carrier_first_expand_ready, carrier_mineral_reserve_active


def test_first_expand_waits_for_three_completed_carriers():
    assert not carrier_first_expand_ready(
        carriers_completed=2, carriers_pending=0, minerals=800, nexus_cost=400
    )
    assert carrier_first_expand_ready(
        carriers_completed=3, carriers_pending=0, minerals=0, nexus_cost=400
    )


def test_first_expand_can_start_during_carrier_production_with_nexus_funds():
    assert not carrier_first_expand_ready(
        carriers_completed=0, carriers_pending=1, minerals=399, nexus_cost=400
    )
    assert carrier_first_expand_ready(
        carriers_completed=0, carriers_pending=1, minerals=400, nexus_cost=400
    )


def test_carrier_reserve_requires_gas_tech_idle_gate_and_supply():
    args = dict(flow_name="carrier", fleet_beacon_ready=True, idle_stargates=1,
                vespene=250, carrier_gas_cost=250, supply_left=6,
                carrier_supply_cost=6)
    assert carrier_mineral_reserve_active(**args)
    for change in ({"vespene": 249}, {"idle_stargates": 0},
                   {"fleet_beacon_ready": False}, {"supply_left": 5},
                   {"flow_name": "stalker"}):
        assert not carrier_mineral_reserve_active(**(args | change))
