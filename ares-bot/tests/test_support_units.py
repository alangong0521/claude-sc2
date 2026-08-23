"""O435 高模/不朽/观察者支援包纯逻辑测试。"""

from bot.combat.immortal_logic import immortal_target_key, immortal_wounded
from bot.combat.observer_logic import observer_anchor, observer_in_danger
from bot.combat.templar_logic import stormable_enemy
from bot.production_plans import (
    carrier_support_package_active,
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
    ) == 1
    assert carrier_support_unit_cap(
        "IMMORTAL", opp_race="zerg", ai_build="macro"
    ) == 2
    assert carrier_support_unit_cap(
        "IMMORTAL", opp_race="zerg", ai_build="air"
    ) == 0
    assert carrier_support_unit_needed(active=True, current_or_pending=1, cap=2)
    assert not carrier_support_unit_needed(active=True, current_or_pending=2, cap=2)
    assert not carrier_support_unit_needed(active=False, current_or_pending=0, cap=2)


def test_storm_candidates_include_air_units_but_not_memory_or_structures():
    # flying 不再是过滤维度：腐化者与地面刺蛇都能进入 UseAOEAbility 候选。
    assert stormable_enemy(is_memory=False, is_structure=False)
    assert not stormable_enemy(is_memory=True, is_structure=False)
    assert not stormable_enemy(is_memory=False, is_structure=True)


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
