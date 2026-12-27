"""2026-08-30 Newkirk 人机共驾败局的纯逻辑回归。"""

from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ares-sc2" / "src"))

from bot.main import update_gas_topup
from bot.production_plans import (
    carrier_early_gas_allowed,
    carrier_gas_dispatch_allowed,
    carrier_primary_pressure_strength,
    carrier_opening_gas_cap,
    carrier_opening_gas_needed,
    carrier_tempest_scout_harass_active,
    frontline_static_base_allowed,
    frontline_static_deficit_active,
    local_survival_static_power_reanchor_needed,
    economic_collapse_carrier_breakout,
    economic_collapse_last_base_escape,
    worker_transfer_effective_count,
    worker_transfer_route_allowed,
    zerg_macro_carrier_direct_train_needed,
    zerg_macro_carrier_floor_fund_active,
    zerg_macro_carrier_floor_committed,
    zerg_macro_carrier_floor_recovery_deferred,
    zerg_macro_carrier_floor_spending_allowed,
    zerg_macro_carrier_floor_target,
    zerg_macro_frontline_defense_targets,
    zerg_macro_frontline_expand_blocked,
    zerg_macro_fleet_infrastructure_recovery_active,
    zerg_macro_emergency_gas_topup_active,
    zerg_macro_low_gas_restore_needed,
    zerg_macro_observer_chain_waits_for_stargate,
    zerg_macro_observer_production_waits_for_fleet_beacon,
    frontline_static_ring_contains,
    local_power_reanchor_dispatch_allowed,
    frontline_static_committed,
    hard_aa_quiet_duration,
    economic_collapse_static_is_local,
    economic_collapse_static_cover,
    new_base_defense_pins,
    zerg_control_air_threat_credit,
    economic_collapse_escape_air_unsafe,
    economic_collapse_force_mineral_workers,
    economic_collapse_worker_recovery_priority,
    nexus_recovery_preposition_allowed,
    last_base_air_retreat_uses_map_escape,
    production_credit_air_retreat_needed,
)


def test_o266_pending_workers_count_toward_destination():
    assert worker_transfer_effective_count(9, incoming=3) == 12
    assert worker_transfer_effective_count(16, outgoing=3) == 13
    assert worker_transfer_effective_count(1, outgoing=4) == 0
    assert not worker_transfer_route_allowed(
        now=100.0, last_at=95.0, pending_total=0, pending_on_route=0,
    )
    assert not worker_transfer_route_allowed(
        now=100.0, last_at=0.0, pending_total=8, pending_on_route=0,
    )
    assert not worker_transfer_route_allowed(
        now=100.0, last_at=0.0, pending_total=4, pending_on_route=1,
    )
    assert worker_transfer_route_allowed(
        now=100.0, last_at=80.0, pending_total=4, pending_on_route=0,
    )


def test_carrier_first_gas_opens_after_gateway_is_committed():
    assert carrier_early_gas_allowed(
        flow_name="carrier", gateway_present_or_pending=True,
        workers=12, current_gas_buildings=0,
    )
    assert not carrier_early_gas_allowed(
        flow_name="carrier", gateway_present_or_pending=False,
        workers=20, current_gas_buildings=0,
    )
    assert carrier_early_gas_allowed(
        flow_name="carrier", gateway_present_or_pending=True,
        workers=12, current_gas_buildings=1,
    )
    assert not carrier_early_gas_allowed(
        flow_name="carrier", gateway_present_or_pending=True,
        workers=12, current_gas_buildings=2,
    )
    assert not carrier_early_gas_allowed(
        flow_name="carrier", gateway_present_or_pending=True,
        workers=11, current_gas_buildings=1,
    )
    assert carrier_opening_gas_cap(
        flow_name="carrier", normal_target=4,
        stargate_present_or_pending=False, fleet_beacon_ready=False,
    ) == 4
    assert carrier_opening_gas_cap(
        flow_name="carrier", normal_target=4,
        stargate_present_or_pending=True, fleet_beacon_ready=False,
    ) == 4
    assert carrier_opening_gas_cap(
        flow_name="carrier", normal_target=6,
        stargate_present_or_pending=True, fleet_beacon_ready=True,
    ) == 6
    assert carrier_opening_gas_needed(
        flow_name="carrier", committed_gas=1, normal_target=4,
        stargate_present_or_pending=False, fleet_beacon_ready=False,
    )
    assert not carrier_opening_gas_needed(
        flow_name="carrier", committed_gas=4, normal_target=4,
        stargate_present_or_pending=False, fleet_beacon_ready=False,
    )
    assert carrier_opening_gas_needed(
        flow_name="carrier", committed_gas=1, normal_target=4,
        stargate_present_or_pending=True, fleet_beacon_ready=False,
    )
    assert not carrier_gas_dispatch_allowed(
        flow_name="carrier", now=225.0, last_dispatch_at=225.0,
    )
    assert carrier_gas_dispatch_allowed(
        flow_name="carrier", now=226.0, last_dispatch_at=225.0,
    )
    assert carrier_gas_dispatch_allowed(
        flow_name="stalker", now=225.0, last_dispatch_at=225.0,
    )


def test_frontline_static_targets_and_expand_gate():
    base = dict(
        opp_race="zerg", ai_build="macro", now=590.0,
        current_bases=3, defense_weight=1.0,
    )
    assert zerg_macro_frontline_defense_targets(
        **base, enemy_ground_supply=30.0,
    ) == (6, 3)
    assert zerg_macro_frontline_defense_targets(
        **base, enemy_ground_supply=40.0,
    ) == (8, 4)
    assert zerg_macro_frontline_defense_targets(
        **base, enemy_ground_supply=40.0, fleet_onfield=5,
    ) == (6, 3)
    assert zerg_macro_frontline_defense_targets(
        **{**base, "now": 800.0}, enemy_ground_supply=99.0,
    ) == (8, 4)
    assert zerg_macro_frontline_defense_targets(
        **{**base, "now": 1200.1}, enemy_ground_supply=99.0,
    ) == (0, 0)
    assert zerg_macro_frontline_expand_blocked(
        opp_race="zerg", ai_build="macro", now=750.0,
        current_bases=3, cannons_placed=1,
        batteries_placed=1, cannon_target=6, battery_target=3,
    )
    assert not zerg_macro_frontline_expand_blocked(
        opp_race="zerg", ai_build="macro", now=750.0,
        current_bases=3, cannons_placed=6,
        batteries_placed=3, cannon_target=6, battery_target=3,
    )
    assert zerg_macro_frontline_expand_blocked(
        opp_race="zerg", ai_build="macro", now=900.0,
        current_bases=3, cannons_placed=1,
        batteries_placed=1, cannon_target=6, battery_target=3,
    )
    # O565:未落位路线即使把承诺账抬到6，也不能替两座真实炮塔放行。
    assert zerg_macro_frontline_expand_blocked(
        opp_race="zerg", ai_build="macro", now=426.9,
        current_bases=2, cannons_placed=2,
        batteries_placed=3, cannon_target=6, battery_target=3,
    )
    assert frontline_static_base_allowed(
        frontline_deficit_active=True, is_frontline=True,
        zero_cannon_survival=False,
    )
    assert frontline_static_base_allowed(
        frontline_deficit_active=True, is_frontline=False,
        zero_cannon_survival=True,
    )
    assert not frontline_static_base_allowed(
        frontline_deficit_active=True, is_frontline=False,
        zero_cannon_survival=False,
    )
    assert frontline_static_deficit_active(
        cannons_placed=5, batteries_placed=2,
        cannon_target=6, battery_target=3,
    )
    assert not frontline_static_deficit_active(
        cannons_placed=6, batteries_placed=3,
        cannon_target=6, battery_target=3,
    )
    assert frontline_static_base_allowed(
        frontline_deficit_active=False, is_frontline=False,
        zero_cannon_survival=False,
    )


def test_o568_frontline_static_reanchors_power_inside_cover_radius():
    assert local_survival_static_power_reanchor_needed(
        survival_static=True, is_expansion=True,
        local_free_slots=3, local_powered_free_slots=0,
    )
    assert not local_survival_static_power_reanchor_needed(
        survival_static=True, is_expansion=True,
        local_free_slots=3, local_powered_free_slots=1,
    )
    assert not local_survival_static_power_reanchor_needed(
        survival_static=False, is_expansion=True,
        local_free_slots=3, local_powered_free_slots=0,
    )


def test_o568_lost_base_fund_restores_fleet_infrastructure():
    base = dict(
        opp_race="zerg", ai_build="macro", first_fleet_seen=True,
        nexus_fund_active=True, current_bases=2, minerals=1765.0,
        missing_infrastructure=True,
    )
    assert zerg_macro_fleet_infrastructure_recovery_active(**base)
    assert not zerg_macro_fleet_infrastructure_recovery_active(
        **{**base, "minerals": 799.0}
    )
    assert not zerg_macro_fleet_infrastructure_recovery_active(
        **{**base, "nexus_fund_active": False}
    )
    assert not zerg_macro_fleet_infrastructure_recovery_active(
        **{**base, "missing_infrastructure": False}
    )


def test_o568_mineral_rich_gas_starved_recovery_bypasses_threat_hold():
    base = dict(
        opp_race="zerg", ai_build="macro", minerals=1765.0,
        vespene=117.0, workers=40, stargates=0,
        fleet_beacon_ready=False,
    )
    assert zerg_macro_emergency_gas_topup_active(**base)
    assert not zerg_macro_emergency_gas_topup_active(
        **{**base, "vespene": 200.0}
    )
    assert not zerg_macro_emergency_gas_topup_active(
        **{**base, "workers": 11}
    )
    assert not zerg_macro_emergency_gas_topup_active(
        **{**base, "stargates": 1, "fleet_beacon_ready": True}
    )
    assert zerg_macro_emergency_gas_topup_active(
        **{
            **base, "stargates": 1, "fleet_beacon_ready": True,
            "primary_fleet": 0,
        }
    )


def test_o584_macro_low_gas_restores_incomplete_fleet():
    assert zerg_macro_low_gas_restore_needed(
        opp_race="zerg", ai_build="macro", vespene=32, workers=42,
        primary_fleet=7, voidrays=8, carriers=3,
    )
    assert not zerg_macro_low_gas_restore_needed(
        opp_race="zerg", ai_build="macro", vespene=300, workers=42,
        primary_fleet=7, voidrays=8, carriers=3,
    )
    assert not zerg_macro_low_gas_restore_needed(
        opp_race="zerg", ai_build="macro", vespene=32, workers=42,
        primary_fleet=16, voidrays=8, carriers=4,
    )
    assert not zerg_macro_low_gas_restore_needed(
        opp_race="zerg", ai_build="macro", vespene=32, workers=42,
        primary_fleet=7, voidrays=8, carriers=3, now=699.9,
    )


def test_o585_direct_aa_retreat_scales_with_primary_fleet():
    assert production_credit_air_retreat_needed(
        hard_aa_credited=20, primary_fleet=5,
    )
    assert not production_credit_air_retreat_needed(
        hard_aa_credited=9, primary_fleet=16,
    )
    assert not production_credit_air_retreat_needed(
        hard_aa_credited=16, primary_fleet=16,
    )
    assert production_credit_air_retreat_needed(
        hard_aa_credited=17, primary_fleet=16,
    )


def test_o568_gas_topup_operation_defines_emergency_state_before_use():
    ai = SimpleNamespace(
        time=10.0,
        _last_gas_topup_scan=0.0,
        production_manager=SimpleNamespace(
            rush_active=False,
            _threat_active=True,
            _opp_race="zerg",
            _ai_build="macro",
            _gas_hard_stop_active=False,
            _gas_stopped_tags=set(),
        ),
        minerals=1765.0,
        vespene=117.0,
        supply_workers=40,
        structures=[],
        gas_buildings=[],
        mineral_field=[],
        townhalls=[],
    )
    update_gas_topup(ai)
    assert ai._last_gas_topup_scan == 10.0


def test_o569_observer_chain_preserves_first_stargate_gas():
    assert zerg_macro_observer_chain_waits_for_stargate(
        opp_race="zerg", ai_build="macro",
        stargate_present_or_pending=False, detection_threat=False,
    )
    assert not zerg_macro_observer_chain_waits_for_stargate(
        opp_race="zerg", ai_build="macro",
        stargate_present_or_pending=True, detection_threat=False,
    )
    assert not zerg_macro_observer_chain_waits_for_stargate(
        opp_race="zerg", ai_build="macro",
        stargate_present_or_pending=False, detection_threat=True,
    )
    assert zerg_macro_observer_production_waits_for_fleet_beacon(
        opp_race="zerg", ai_build="macro",
        fleet_beacon_entity=False, detection_threat=False,
    )
    assert not zerg_macro_observer_production_waits_for_fleet_beacon(
        opp_race="zerg", ai_build="macro",
        fleet_beacon_entity=True, detection_threat=False,
    )
    assert not zerg_macro_observer_production_waits_for_fleet_beacon(
        opp_race="zerg", ai_build="macro",
        fleet_beacon_entity=False, detection_threat=True,
    )


def test_o576_frontline_excludes_static_too_far_to_cover_the_nexus():
    assert frontline_static_ring_contains(16.5)
    assert not frontline_static_ring_contains(17.0)
    assert not frontline_static_ring_contains(21.9)
    assert frontline_static_committed(2, 3) == 5
    assert frontline_static_committed(2, 0) == 2
    assert local_power_reanchor_dispatch_allowed(
        now=120.0, last_dispatch_at=100.0,
    )
    assert not local_power_reanchor_dispatch_allowed(
        now=119.9, last_dispatch_at=100.0,
    )


def test_o573_frontline_batteries_stop_at_ring_target_and_cover_is_weighted():
    assert new_base_defense_pins(
        forge_ready=True,
        cyber_ready=True,
        cannons_near=6,
        cannons_in_flight=0,
        batteries_near=6,
        batteries_in_flight=0,
        cannon_target=8,
        battery_target=4,
    ) == (True, False)
    assert economic_collapse_static_is_local(11.9)
    assert not economic_collapse_static_is_local(12.0)
    assert economic_collapse_static_cover(cannons=1, batteries=5) == 2
    assert economic_collapse_static_cover(cannons=1, batteries=6) == 3


def test_o574_mass_mutalisks_and_infestors_enter_air_threat_credit():
    assert zerg_control_air_threat_credit(
        corruptors_broodlords=0, mutalisks=7, infestors=3,
    ) == 13
    assert zerg_control_air_threat_credit(
        corruptors_broodlords=0, mutalisks=5, infestors=0,
    ) == 0
    assert zerg_control_air_threat_credit(
        corruptors_broodlords=8, mutalisks=8, infestors=0,
    ) == 16


def test_o575_last_base_escape_waits_for_air_safety_and_cancels_on_return():
    assert economic_collapse_escape_air_unsafe(
        visible_enemy_air=16, hard_aa_credited=13,
    )
    assert economic_collapse_escape_air_unsafe(
        visible_enemy_air=0, hard_aa_credited=13,
    )
    assert not economic_collapse_escape_air_unsafe(
        visible_enemy_air=0, hard_aa_credited=0,
    )
    assert not economic_collapse_last_base_escape(
        current_bases=1, primary_fleet=28, voidrays_onfield=8,
        static_cover=2, air_safe=False,
    )


def test_o576_single_base_income_recovers_before_carrier_floor_spending():
    assert economic_collapse_worker_recovery_priority(
        current_bases=1, workers=4, minerals=25,
    )
    assert economic_collapse_worker_recovery_priority(
        current_bases=1, workers=15, minerals=399,
    )
    assert not economic_collapse_worker_recovery_priority(
        current_bases=1, workers=16, minerals=399,
    )
    assert economic_collapse_force_mineral_workers(
        current_bases=1, workers=5, minerals=25, vespene=1598,
    )
    assert not economic_collapse_force_mineral_workers(
        current_bases=1, workers=17, minerals=25, vespene=1598,
    )
    assert not nexus_recovery_preposition_allowed(
        workers=8, minerals=399,
    )
    assert nexus_recovery_preposition_allowed(
        workers=9, minerals=0,
    )


def test_o577_single_base_recovery_defers_carrier_replacement():
    assert zerg_macro_carrier_floor_recovery_deferred(
        current_bases=1, workers=12, hard_aa_credited=0,
    )
    assert zerg_macro_carrier_floor_recovery_deferred(
        current_bases=1, workers=20, hard_aa_credited=14,
    )
    assert not zerg_macro_carrier_floor_recovery_deferred(
        current_bases=2, workers=12, hard_aa_credited=14,
    )
    assert not zerg_macro_carrier_floor_fund_active(
        opp_race="zerg", ai_build="macro", now=900.0,
        fb_ready=True, carriers_or_pending=3, voidrays_onfield=8,
        voidray_conversion_active=False, can_afford=False,
        recovery_deferred=True,
    )


def test_o580_carrier_floor_waits_for_matching_tempest_screen():
    assert not zerg_macro_carrier_floor_fund_active(
        opp_race="zerg", ai_build="macro", now=700.0,
        fb_ready=True, carriers_or_pending=1, voidrays_onfield=8,
        voidray_conversion_active=False, can_afford=False,
        tempests_onfield=1,
    )
    assert zerg_macro_carrier_floor_fund_active(
        opp_race="zerg", ai_build="macro", now=700.0,
        fb_ready=True, carriers_or_pending=1, voidrays_onfield=8,
        voidray_conversion_active=False, can_afford=False,
        tempests_onfield=2,
    )


def test_o582_last_base_under_aa_uses_map_escape():
    assert last_base_air_retreat_uses_map_escape(
        current_bases=1, hard_aa_credited=20, base_threat_active=True,
        workers=4, minerals=399,
    )
    assert not last_base_air_retreat_uses_map_escape(
        current_bases=2, hard_aa_credited=20, base_threat_active=True,
        workers=4, minerals=399,
    )
    assert not last_base_air_retreat_uses_map_escape(
        current_bases=1, hard_aa_credited=7, base_threat_active=True,
        workers=4, minerals=399,
    )
    assert not last_base_air_retreat_uses_map_escape(
        current_bases=1, hard_aa_credited=20, base_threat_active=True,
        workers=27, minerals=50,
    )


def test_four_carrier_fleet_can_break_economic_recall():
    assert carrier_primary_pressure_strength(
        tempests_onfield=10, carriers_onfield=4,
    ) == 16
    assert economic_collapse_carrier_breakout(
        current_bases=2, tempests_onfield=10, carriers_onfield=4,
        voidrays_onfield=8, visible_enemy_air=0, visible_hard_aa=0,
    )
    assert not economic_collapse_carrier_breakout(
        current_bases=2, tempests_onfield=9, carriers_onfield=4,
        voidrays_onfield=8, visible_enemy_air=0, visible_hard_aa=0,
    )
    assert not economic_collapse_carrier_breakout(
        current_bases=2, tempests_onfield=10, carriers_onfield=4,
        voidrays_onfield=8, visible_enemy_air=1, visible_hard_aa=0,
    )
    assert not economic_collapse_carrier_breakout(
        current_bases=1, tempests_onfield=11, carriers_onfield=4,
        voidrays_onfield=8, visible_enemy_air=0, visible_hard_aa=0,
    )
    # O566:当帧视野清零不够；距上一轮硬AA只有41s时不得反压。
    assert not economic_collapse_carrier_breakout(
        current_bases=2, tempests_onfield=12, carriers_onfield=4,
        voidrays_onfield=8, visible_enemy_air=0, visible_hard_aa=0,
        hard_aa_quiet_for=41.0,
    )
    assert not economic_collapse_carrier_breakout(
        current_bases=2, tempests_onfield=12, carriers_onfield=4,
        voidrays_onfield=8, visible_enemy_air=0, visible_hard_aa=0,
        hard_aa_quiet_for=120.0, hard_aa_credited=4,
    )
    assert not economic_collapse_carrier_breakout(
        current_bases=2, tempests_onfield=12, carriers_onfield=4,
        voidrays_onfield=8, visible_enemy_air=0, visible_hard_aa=0,
        hard_aa_quiet_for=120.0, base_threat_active=True,
    )
    assert hard_aa_quiet_duration(
        now=1195.2, combat_peak_at=-9999.0,
        production_corruptor_peak_at=1181.2,
    ) == 14.0


def test_real_carrier_floor_and_direct_train():
    assert zerg_macro_carrier_floor_committed(
        carriers_onfield=1, carriers_pending=1,
    ) == 2
    assert zerg_macro_carrier_floor_target(
        opp_race="zerg", ai_build="macro", now=499.9,
    ) == 0
    assert zerg_macro_carrier_floor_target(
        opp_race="zerg", ai_build="macro", now=500.0,
    ) == 1
    assert zerg_macro_carrier_floor_target(
        opp_race="zerg", ai_build="macro", now=600.0,
    ) == 2
    assert zerg_macro_carrier_floor_target(
        opp_race="zerg", ai_build="macro", now=700.0,
    ) == 2
    assert zerg_macro_carrier_direct_train_needed(
        opp_race="zerg", ai_build="macro", now=500.0, fb_ready=True,
        carriers_or_pending=0, voidrays_onfield=0,
        voidray_conversion_active=True, can_afford=True,
        tempests_onfield=1,
    )
    assert zerg_macro_carrier_direct_train_needed(
        opp_race="zerg", ai_build="macro", now=700.0, fb_ready=True,
        carriers_or_pending=1, voidrays_onfield=4,
        voidray_conversion_active=True, can_afford=True,
    )
    assert not zerg_macro_carrier_direct_train_needed(
        opp_race="zerg", ai_build="macro", now=700.0, fb_ready=True,
        carriers_or_pending=1, voidrays_onfield=3,
        voidray_conversion_active=True, can_afford=True,
    )
    assert zerg_macro_carrier_floor_fund_active(
        opp_race="zerg", ai_build="macro", now=700.0, fb_ready=True,
        carriers_or_pending=1, voidrays_onfield=4,
        voidray_conversion_active=True, can_afford=False,
    )
    assert zerg_macro_carrier_floor_fund_active(
        opp_race="zerg", ai_build="macro", now=700.0, fb_ready=True,
        carriers_or_pending=1, voidrays_onfield=4,
        voidray_conversion_active=True, can_afford=True,
    )
    assert not zerg_macro_carrier_floor_fund_active(
        opp_race="zerg", ai_build="macro", now=700.0, fb_ready=True,
        carriers_or_pending=2, voidrays_onfield=4,
        voidray_conversion_active=True, can_afford=False,
    )
    assert not zerg_macro_carrier_floor_spending_allowed(
        fund_active=True, purpose="ground",
    )
    assert not zerg_macro_carrier_floor_spending_allowed(
        fund_active=True, purpose="expand",
    )
    assert zerg_macro_carrier_floor_spending_allowed(
        fund_active=True, purpose="observer",
    )
    assert zerg_macro_carrier_floor_spending_allowed(
        fund_active=True, purpose="static", survival=True,
    )


def test_first_tempest_can_scout_while_rest_of_army_rallies():
    assert carrier_tempest_scout_harass_active(
        flow_name="carrier", explicit_stance=False, rally_holding=True,
        tempests=1, base_threat=False, air_recall=False,
    )
    assert not carrier_tempest_scout_harass_active(
        flow_name="carrier", explicit_stance=False, rally_holding=True,
        tempests=1, base_threat=True, air_recall=False,
    )
