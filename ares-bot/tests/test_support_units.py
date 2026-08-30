"""O435 高模/不朽/观察者支援包纯逻辑测试。"""

from bot.combat.immortal_logic import immortal_target_key, immortal_wounded
from bot.combat.observer_logic import (
    observer_anchor,
    observer_in_danger,
    observer_reserve_anchor,
    observer_should_scout_expansions,
)
from bot.combat.templar_logic import (
    storm_cast_allowed,
    storm_cast_confirmed,
    storm_command_timed_out,
    storm_prefers_air_targets,
    stormable_enemy,
)
from bot.combat.voidray_logic import (
    voidray_should_align,
    voidray_should_retreat,
    voidray_target_priority,
)
from bot.production_plans import (
    archon_morph_command_allowed,
    cannon_entity_ledger,
    cannon_surplus_cancel_plan,
    carrier_support_archon_morph_allowed,
    carrier_support_cannon_batch_capped,
    carrier_support_cannon_cap_active,
    carrier_support_cannon_capped,
    carrier_support_cannon_dispatch_capped,
    carrier_support_cannon_targets,
    carrier_support_package_active,
    carrier_support_tech_priority,
    carrier_support_robo_priority,
    carrier_support_storm_direct_research_needed,
    carrier_support_templar_reserves_gateway,
    carrier_support_unit_cap,
    carrier_support_unit_needed,
)


def test_support_package_matchups_and_timing():
    base = dict(
        flow_name="carrier", opp_race="zerg", ai_build="macro",
        now=420.0, first_fleet_seen=True,
    )
    assert carrier_support_package_active(**base)
    assert not carrier_support_package_active(**{**base, "now": 419.9})
    assert not carrier_support_package_active(
        **{**base, "first_fleet_seen": False}
    )
    assert carrier_support_package_active(
        **{**base, "opp_race": "terran", "ai_build": "air"}
    )
    assert not carrier_support_package_active(
        **{**base, "opp_race": "terran", "ai_build": "macro"}
    )


def test_support_caps_are_matchup_specific():
    assert carrier_support_unit_cap(
        "HIGHTEMPLAR", opp_race="zerg", ai_build="macro"
    ) == 3
    assert carrier_support_unit_cap(
        "OBSERVER", opp_race="terran", ai_build="air"
    ) == 3
    assert carrier_support_unit_cap(
        "OBSERVER", opp_race="zerg", ai_build="macro"
    ) == 4
    assert carrier_support_unit_cap(
        "IMMORTAL", opp_race="zerg", ai_build="macro"
    ) == 2
    assert carrier_support_unit_cap(
        "IMMORTAL", opp_race="zerg", ai_build="air"
    ) == 0
    assert carrier_support_unit_needed(active=True, current_or_pending=1, cap=2)
    assert not carrier_support_unit_needed(active=True, current_or_pending=2, cap=2)
    assert not carrier_support_unit_needed(active=False, current_or_pending=0, cap=2)
    assert carrier_support_templar_reserves_gateway(
        active=True, current_or_pending=2, cap=3, archive_ready=True
    )
    assert not carrier_support_templar_reserves_gateway(
        active=True, current_or_pending=3, cap=3, archive_ready=True
    )
    assert not carrier_support_templar_reserves_gateway(
        active=True, current_or_pending=2, cap=3, archive_ready=False
    )
    assert carrier_support_tech_priority(
        active=True, archive_present_or_pending=False
    )
    assert not carrier_support_tech_priority(
        active=True, archive_present_or_pending=True
    )
    assert carrier_support_robo_priority(
        active=True, robo_present_or_pending=False
    )
    assert not carrier_support_robo_priority(
        active=True, robo_present_or_pending=True
    )
    assert carrier_support_storm_direct_research_needed(
        active=True, archive_ready_idle=True,
        storm_pending_or_complete=False, can_afford=True,
    )
    assert not carrier_support_storm_direct_research_needed(
        active=True, archive_ready_idle=True,
        storm_pending_or_complete=True, can_afford=True,
    )


def test_storm_candidates_include_air_units_but_not_memory_or_structures():
    # flying 不再是过滤维度：腐化者与地面刺蛇都能进入 UseAOEAbility 候选。
    assert stormable_enemy(is_memory=False, is_structure=False)
    assert not stormable_enemy(is_memory=True, is_structure=False)
    assert not stormable_enemy(is_memory=False, is_structure=True)


def test_storm_cast_budget_prevents_triple_overlap():
    base = dict(energy=100, targets=8, now=700.0, last_cast_at=690.0)
    assert storm_cast_allowed(**base, cast_already=False)
    assert not storm_cast_allowed(**base, cast_already=True)
    assert not storm_cast_allowed(**{**base, "last_cast_at": 699.5}, cast_already=False)


def test_storm_air_priority_confirmation_and_timeout():
    assert storm_prefers_air_targets(flying_targets=5, total_targets=11)
    assert not storm_prefers_air_targets(flying_targets=4, total_targets=20)
    assert storm_cast_confirmed(energy_before=76.0, energy_now=1.0)
    assert not storm_cast_confirmed(energy_before=76.0, energy_now=74.0)
    assert storm_command_timed_out(now=904.0, ordered_at=900.0)
    assert not storm_command_timed_out(now=903.9, ordered_at=900.0)


def test_immortal_prioritizes_armored_and_retreats_when_wounded():
    armored = immortal_target_key(
        armored=True, can_attack_ground=True, is_structure=False, health=500
    )
    light = immortal_target_key(
        armored=False, can_attack_ground=True, is_structure=False, health=10
    )
    assert armored > light
    assert immortal_wounded(10, 40, 100, 100)
    assert not immortal_wounded(50, 100, 100, 100)


def test_observer_stays_leashed_and_avoids_air_threats():
    assert observer_anchor(
        army_center=(10.0, 10.0),
        attack_target=(100.0, 100.0),
        detection_targets=[(15.0, 10.0), (40.0, 40.0)],
    ) == (15.0, 10.0)
    assert observer_anchor(
        army_center=(10.0, 10.0),
        attack_target=(100.0, 100.0),
        detection_targets=[(40.0, 40.0)],
    ) == (10.0, 10.0)
    assert observer_in_danger([11.0, 9.9])
    assert not observer_in_danger([10.1, 20.0])
    assert observer_should_scout_expansions(
        now=900.0, visible_threats=0, known_enemy_bases=1
    )
    assert not observer_should_scout_expansions(
        now=900.0, visible_threats=1, known_enemy_bases=1
    )
    assert observer_reserve_anchor(
        slot=1, base_anchors=[(1.0, 1.0), (2.0, 2.0)], fallback=(9.0, 9.0)
    ) == (1.0, 1.0)
    assert observer_reserve_anchor(
        slot=3, base_anchors=[(1.0, 1.0), (2.0, 2.0)], fallback=(9.0, 9.0)
    ) == (1.0, 1.0)


def test_support_cannon_cap_and_spent_templar_archon_morph():
    assert carrier_support_cannon_cap_active(
        flow_name="carrier", opp_race="zerg", ai_build="macro", now=150.0
    )
    assert not carrier_support_cannon_cap_active(
        flow_name="carrier", opp_race="zerg", ai_build="macro", now=149.9
    )
    assert carrier_support_cannon_capped(
        active=True, cannons_ready_or_pending=14
    )
    assert not carrier_support_cannon_capped(
        active=True, cannons_ready_or_pending=13
    )
    assert carrier_support_cannon_batch_capped(
        active=True, cannons_ready_or_pending=12, registration_paths=3
    )
    assert not carrier_support_cannon_batch_capped(
        active=True, cannons_ready_or_pending=11, registration_paths=3
    )
    assert not carrier_support_cannon_batch_capped(
        active=True, cannons_ready_or_pending=3, registration_paths=10, cap=13
    )
    assert carrier_support_cannon_batch_capped(
        active=True, cannons_ready_or_pending=4, registration_paths=10, cap=13
    )
    assert cannon_entity_ledger(entities=8, workers_en_route=6) == 14
    assert cannon_surplus_cancel_plan(
        entities=18, unfinished_entities=7, workers_en_route=3
    ) == (3, 4)
    assert cannon_surplus_cancel_plan(
        entities=12, unfinished_entities=4, workers_en_route=1
    ) == (0, 0)
    assert carrier_support_cannon_dispatch_capped(
        active=True, cannon_entities_and_tracker=13, survival_exempt=False
    )
    assert not carrier_support_cannon_dispatch_capped(
        active=True, cannon_entities_and_tracker=13, survival_exempt=True
    )
    assert carrier_support_cannon_dispatch_capped(
        active=True, cannon_entities_and_tracker=14, survival_exempt=True
    )
    assert carrier_support_cannon_targets(
        capped=True, main_target=6, expansion_target=4
    ) == (0, 0)
    assert carrier_support_cannon_targets(
        capped=False, main_target=4, expansion_target=3
    ) == (4, 3)
    assert carrier_support_archon_morph_allowed(
        storm_researched=True,
        templar_energies=[22.0, 48.0, 80.0],
        archons=0,
    )
    assert not carrier_support_archon_morph_allowed(
        storm_researched=True,
        templar_energies=[22.0, 60.0, 80.0],
        archons=0,
    )
    assert not carrier_support_archon_morph_allowed(
        storm_researched=True,
        templar_energies=[22.0, 48.0],
        archons=2,
    )
    assert archon_morph_command_allowed(
        eligible=True, now=900.0, retry_at=900.0
    )
    assert not archon_morph_command_allowed(
        eligible=True, now=919.9, retry_at=920.0
    )
    assert not archon_morph_command_allowed(
        eligible=False, now=920.0, retry_at=920.0
    )


def test_voidray_escorts_aligns_and_retreats():
    armored_air = voidray_target_priority(
        armored=True, flying=True, can_attack_air=True, health=200
    )
    ground_light = voidray_target_priority(
        armored=False, flying=False, can_attack_air=False, health=20
    )
    assert armored_air > ground_light
    assert voidray_should_align(
        ability_available=True, armored_targets_in_range=1
    )
    assert not voidray_should_align(
        ability_available=True, armored_targets_in_range=0
    )
    assert voidray_should_retreat(
        shield_health_percentage=0.2,
        enemy_air_threats=1,
        friendly_air_escorts=4,
    )
    assert voidray_should_retreat(
        shield_health_percentage=1.0,
        enemy_air_threats=5,
        friendly_air_escorts=2,
    )
