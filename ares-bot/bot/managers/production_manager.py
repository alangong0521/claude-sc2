import math
import os
from typing import TYPE_CHECKING

from sc2.unit import Unit

from ares.behaviors.macro import (
    AutoSupply,
    BuildStructure,
    BuildWorkers,
    ExpansionController,
    GasBuildingController,
    ProductionController,
    ProtossStaticDefence,
    SpawnController,
    TechUp,
    UpgradeCCs,
    UpgradeController,
)
from ares.behaviors.macro.macro_plan import MacroPlan
from ares.consts import (
    ID as TRACKER_ID,
    TARGET,
    TIME_ORDER_COMMENCED,
    BuildingSize,
    UnitRole,
)
from cython_extensions.general_utils import cy_unit_pending
from cython_extensions import cy_pylon_matrix_covers
from ares.managers.manager import Manager
from ares.managers.manager_mediator import ManagerMediator
from sc2.data import Race
from sc2.ids.ability_id import AbilityId
from sc2.ids.buff_id import BuffId
from sc2.ids.unit_typeid import UnitTypeId as UnitID
from sc2.ids.upgrade_id import UpgradeId
from sc2.position import Point2
from sc2.units import Units

from bot.production_plans import (
    carrier_first_expand_ready,
    carrier_mineral_reserve_active,
    assimilator_attempt_stuck,
    bank_production_target,
    base_defense_anchor,
    base_rebuild_active,
    gas_stop_requisition_ok,
    gas_restore_needed,
    gas_restore_done,
    nexus_deal_confirmed,
    nexus_deal_verify_failed,
    nexus_pin_yield_gate,
    cyber_core_watchdog,
    anchor_retry_ok,
    cannon_target_capped,
    cannon_safe_anchor,
    carrier_quota_active,
    carrier_quota_spawn,
    carrier_support_archon_morph_allowed,
    archon_morph_command_allowed,
    cannon_entity_ledger,
    cannon_surplus_cancel_plan,
    cannon_survival_rebalance_cap,
    carrier_support_cannon_batch_capped,
    carrier_support_cannon_cap_active,
    carrier_support_cannon_limit,
    mining_base_defense_weight,
    weighted_cannon_ledger,
    main_production_cannon_ledger,
    zerg_macro_main_cannon_target,
    zerg_macro_main_psd_target,
    zerg_macro_main_siege_psd_allowed,
    zerg_macro_main_manual_cannon_needed,
    weighted_expansion_cannon_floor,
    weighted_expansion_cannon_deficit,
    expansion_cannon_target_yields_to_deficit,
    dynamic_cannon_budget,
    dynamic_main_cannon_budget,
    carrier_support_cannon_survival_reserve,
    carrier_support_cannon_capped,
    carrier_support_cannon_dispatch_capped,
    carrier_support_cannon_targets,
    carrier_support_package_active,
    carrier_support_tech_priority,
    carrier_support_robo_priority,
    zerg_macro_observer_yields_to_immortals,
    zerg_macro_observer_chain_waits_for_stargate,
    zerg_macro_observer_production_waits_for_fleet_beacon,
    zerg_macro_templar_yields_to_immortals,
    carrier_support_storm_direct_research_needed,
    carrier_support_templar_reserves_gateway,
    carrier_support_unit_cap,
    carrier_support_unit_needed,
    carrier_transition_ready,
    carrier_transition_time_box,
    chrono_first_zealot,
    chrono_forge_first,
    critical_dispatch_exempt,
    chrono_primary_id,
    core_tech_allowed,
    defense_sprint_active,
    defense_syncs_with_nexus,
    defensive_rally_point,
    dispatch_viable,
    rebuild_preposition_allowed,
    early_scout_verdict,
    escort_worker_count,
    escort_stance,
    expand_holding_should_abort,
    holding_allows_cyber,
    serialize_presumed_cannons,
    unknown_zt_floor_cap,
    zt_wave_read,
    worker_last_stand_hopeless,
    expansion_cannon_count,
    expansion_cannon_min_dynamic,
    expansion_max_pending,
    terran_timing_multi_expand_cap,
    zerg_macro_multi_expand_cap,
    expansion_blocked,
    f2_dispatch_guard_bypassed,
    extra_production_mineral_gate,
    fb_stall_recovery_needed,
    fleet_expand_holds,
    fleet_exit_allowed,
    fleet_expansion_reserve,
    fleet_rebuild_cannon_cap,
    fleet_rebuild_window,
    fleet_stargate_reserve,
    fleet_supply_buffer_needed,
    emergency_pylon_route_cap,
    fleet_tech_reserve,
    fleet_transition_ready,
    fleet_transition_strong_exit,
    first_zealot_sprint,
    forced_expand_during_transition,
    floor_exits,
    forge_first_probe_yield,
    forge_first_pylon_yield,
    early_gas_overflow_pull,
    expand_pin_workers_ok,
    multi_expand_threat_ok,
    fb_missing_expand_hold,
    fb_saving_window,
    forge_pin_affordable,
    gas_to_minerals_needed,
    terran_timing_gas_stop_blocked,
    gas_to_minerals_released,
    gas_pull_window_expired,
    gas_pull_rearm_allowed,
    townhall_skips_placement,
    fb_fund_window,
    fb_fund_probe_yield,
    fb_fund_cannon_blocked,
    fb_fund_upgrade_kept,
    cannon_global_capped,
    cannon_absolute_capped,
    holding_abort_keep_first_expand,
    mothership_economy_ok,
    mothership_window_open,
    ms_window_probe_yield,
    rescue_pylon_anchor,
    second_rescue_pylon_needed,
    cannon_stall_rescue,
    ms_window_fleet_suppressed,
    mothership_supply_ok,
    pin_reanchor,
    reanchor_bases,
    reanchor_cooldown_until,
    zt_forge_pin_gate,
    zt_cannon_pending_probe_yield,
    zt_second_cannon_pin_ok,
    event_throttle_ok,
    sg_rebuild_cooldown_ok,
    tempest_dump_suppressed,
    cannon_capped,
    sg2_pin_economy_ok,
    sg_pin_expand_ok,
    zt_zealot_yield,
    zt_vacuum_buffer_caps,
    zt_sg_pin_time_ok,
    pin_deadlock_fuse,
    new_base_defense_pins,
    new_base_cannon_fb_fund_exempt,
    nexus_fund_hold_active,
    nexus_fund_hold_blocks,
    gas_stop_release_blocked,
    zerg_macro_gas_fuse_release_blocked,
    zerg_macro_keep_gas_release_allowed,
    carrier_hard_convert_ok,
    manual_cannon_anchor,
    escort_hard_cap,
    pin_repin_blocked,
    gas_pull_thresholds,
    fb_fund_ground_yield,
    fb_fund_sg2_blocked,
    fb_fund_probe_brake,
    fb_safe_anchor,
    fb_arrival_guard_active,
    tempest_gas_dump_ok,
    zt_expand_reserve_exempt,
    expand_exempt_zealot_only,
    oracle_gas_yield,
    new_base_survival_cannon_ok,
    extra_stargate_minerals_ok,
    fb_fund_window_stalled,
    fb_bankrupt_needed,
    fb_bankrupt_cleared,
    fb_fund_gas_gate,
    power_precheck_needed,
    fb_fund_latch_needed,
    fb_latch_stalled,
    sg_idle_reset_needed,
    sg_post_fb_fill,
    power_precheck_covered,
    power_precheck_stalled,
    reanchor_fallback_default,
    cannon_investment_freeze,
    cannon_freeze_clamp,
    fb_latch_pin_allowed,
    nexus_repin_loop_forced,
    fb_rescue_expansion_bypass,
    cyber_core_build_allowed,
    build_runner_owns_unique_core,
    build_runner_step_stalled,
    carrier_opener_watchdog_timeout,
    expansion_defense_guard_active,
    timing_defense_chain_active,
    cyber_core_np_default_fallback,
    stargate_pin_retry_needed,
    sg_gap_pin_needed,
    new_base_f2_cannon_floor,
    zerg_macro_expansion_cannon_floor,
    zerg_macro_defense_base_priority,
    nexus_pin_yield_clamp,
    new_base_no_cannon_alarm,
    f2_survival_floor,
    f2_target_literal,
    f2_global_cannon_cap,
    cannon_hard_cap_active,
    nexus_repin_afford_ok,
    wave_cannon_floor_active,
    wave_cannon_floor_trigger,
    enemy_supply_credited,
    terran_timing_supply_sticky_window,
    aa_peak_sticky,
    fb_latch_pin_afford_ok,
    sg2_pre_fb_pin_needed,
    e10_sg2_pin_needed,
    sg_prefb_voidray_fill,
    zerg_sg_pin_lane_active,
    fb_rebuild_latch_needed,
    forge_rebuild_guarantee_ok,
    fb_latch_yields_first_cannon,
    sg_power_reserve_needed,
    fleet_rebuild_watchdog_needed,
    fleet_collapse_clock_reset,
    fb_latch_trigger_gated,
    fb_yield_deadlock_fuse,
    pylon_rescue_pin_ok,
    rush_economy_release,
    probe_economy_hard_floor,
    terran_false_rush_release,
    gas_hard_stop_required,
    gas_stop_repull_action,
    new_base_cannon_fund_needed,
    new_base_cannon_fund_fulfilled,
    new_base_cannon_fund_rearm_needed,
    cannon_fund_nonmoney_release_due,
    cannon_fund_nonmoney_retry_delay,
    survival_cannon_absolute_capped,
    local_defense_pylon_capped,
    local_defense_pylon_cap_ledger,
    new_base_defense_pylon_survival_ok,
    healthy_mining_sufficient_to_stop_extra,
    healthy_expand_should_prioritize,
    nexus_first_expand_fund_at,
    nexus_priority_fund_active,
    nexus_fund_probe_hard_floor,
    nexus_fund_should_cut_build_runner,
    mineral_patch_worker_slots,
    healthy_mining_expand_needed,
    terran_precontact_cannon_capped,
    terran_precontact_ground_pause,
    terran_precontact_local_defense_targets,
    terran_rush_fourth_before_contact_blocked,
    terran_rush_robo_needed,
    terran_rush_immortal_needed,
    terran_early_air_local_defense_targets,
    timing_carrier_transition_allowed,
    terminal_cleanup_active,
    terminal_cleanup_intel_confirmed,
    terminal_cleanup_profile,
    terminal_cleanup_production_latched,
    terminal_cleanup_static_dispatch_plan,
    terminal_cleanup_static_guard_allowed,
    least_recent_gas_target_index,
    bank_rich_lost_base_repin_needed,
    zerg_macro_opening_cannon_routes,
    zerg_macro_opening_cannon_dispatch_blocked,
    terran_timing_third_before_immortals_blocked,
    terran_timing_fourth_before_fleet_blocked,
    terran_timing_gateway_capped,
    terran_timing_cannon_before_second_blocked,
    terran_timing_opening_package_incomplete,
    terran_timing_opening_defense_targets,
    terran_power_fourth_before_fleet_blocked,
    terran_power_stargate_capped,
    zerg_macro_stargate_capped,
    zerg_macro_stargate_hard_capped,
    zerg_macro_maxed_stargate_capped,
    terran_pressure_rebuild_fund_bypassed,
    zerg_macro_rebuild_fund_bypassed,
    zerg_macro_expansion_cap,
    zerg_macro_expansion_blocked,
    zerg_macro_next_expand_defense_blocked,
    zerg_macro_frontline_defense_targets,
    zerg_macro_frontline_expand_blocked,
    frontline_static_deficit_active,
    frontline_static_base_allowed,
    frontline_static_dispatch_interval,
    local_survival_static_power_reanchor_needed,
    frontline_static_ring_contains,
    local_power_reanchor_dispatch_allowed,
    frontline_static_committed,
    zerg_macro_fleet_infrastructure_recovery_active,
    zerg_macro_low_gas_restore_needed,
    zerg_macro_third_fund_active,
    zerg_macro_third_fund_latch_active,
    zerg_macro_third_fund_blocks_gateway,
    zerg_macro_third_fund_pauses_spawn,
    zerg_macro_third_fund_probe_yield,
    zerg_macro_third_fund_blocks_static,
    new_base_cannon_fund_pauses_spawn,
    new_base_first_cannon_route_blocks_spending,
    terran_macro_fourth_blocked,
    terran_macro_sg_recovery_needed,
    zerg_rush_late_stalker_escort_needed,
    zerg_macro_escort_gateway_target,
    zerg_macro_ground_screen_needed,
    zerg_macro_late_fleet_blocks_ground,
    zerg_macro_voidray_needed,
    zerg_macro_voidray_conversion_active,
    zerg_macro_voidray_spawn_required,
    zerg_macro_voidray_direct_train_needed,
    zerg_macro_late_screen_yields_to_primary,
    zerg_macro_voidray_target,
    zerg_macro_voidray_preemptive_active,
    zerg_macro_voidray_preemptive_latched,
    zerg_macro_carrier_floor_target,
    zerg_macro_carrier_floor_committed,
    zerg_macro_carrier_floor_recovery_deferred,
    zerg_macro_carrier_direct_train_needed,
    zerg_macro_carrier_floor_fund_active,
    zerg_macro_carrier_floor_spending_allowed,
    zerg_macro_voidray_gas_reserve_active,
    zerg_macro_conversion_suppresses_primary,
    zerg_macro_fleet_rebuild_prefers_voidray,
    zerg_macro_voidray_rebuild_fund_active,
    zerg_macro_voidray_rebuild_blocks_spending,
    zerg_macro_primary_rebuild_fund_active,
    zerg_macro_primary_rebuild_fund_completed,
    zerg_macro_primary_rebuild_floor,
    zerg_macro_primary_rebuild_blocks_spending,
    zerg_macro_primary_rebuild_direct_train_needed,
    zerg_macro_voidray_fund_expand_due,
    zerg_macro_voidray_fund_expand_target,
    zerg_macro_voidray_rebuild_mineral_reserve,
    zerg_macro_voidray_direct_purchase_allowed,
    zerg_macro_carrier_suppressed,
    zerg_macro_gas_stop_blocked,
    zerg_macro_upgrade_kept,
    zerg_macro_conversion_stalker_cap,
    zerg_macro_stalker_gas_cap_active,
    zerg_macro_stargate_floor_needed,
    zerg_macro_stargate_route_cap,
    zerg_macro_early_ground_buffer_needed,
    zerg_macro_emergency_gas_pull,
    zerg_macro_gas_pull_allowed,
    zerg_macro_immortal_cap,
    zerg_macro_collapse_ground_buffer_needed,
    zerg_macro_late_ground_garrison_needed,
    zerg_macro_ground_buffer_overrides_templar_reserve,
    zerg_macro_escort_fleet_suppressed,
    zerg_macro_worker_cap,
    zerg_macro_mature_air_garrison_needed,
    zerg_macro_corruptor_sticky_window,
    zerg_macro_cannon_capped,
    zerg_macro_cannon_dispatch_capped,
    zerg_rush_late_expand_blocked,
    pick_safest_rebuild_expansion,
    terran_post_rebuild_recovery_active,
    fleet_onfield_started,
    healthy_expand_latch_active,
    economic_collapse_force_mineral_workers,
    economic_collapse_worker_recovery_priority,
    nexus_recovery_preposition_allowed,
    anchor_buildable,
    pylon_ring_fallback_anchor,
    tower_sector_fallback_due,
    main_defense_bank_fuse,
    zt_fast_expand_pin,
    zt_defense_at_natural,
    gas_gated_stargate_target,
    gas_target,
    carrier_early_gas_allowed,
    carrier_opening_gas_cap,
    carrier_opening_gas_needed,
    carrier_gas_dispatch_allowed,
    forge_before_first_gateway,
    gateway_chain_after_first_zealot,
    gateway_yields_tech_slots,
    ground_floor_gateways,
    ground_floor_unmet,
    ground_floor_active,
    fb_gate_f2_exempt_zt,
    is_combat_type,
    main_siege_active,
    mineral_crisis_gas_stop,
    natural_predefense_allowed,
    nexus_rebuild_active,
    nexus_rebuild_viable,
    oracle_before_fleet_allowed,
    pick_slot_anchor,
    pick_walk_patch,
    pick_wall_positions,
    pocket_saving_cannons,
    pivot_stalker_cap,
    carrier_reserve_ok,
    fleet_infra_rebuild_active,
    forge_rebuild_probe_yield,
    zt_prewave_trickle_needed,
    pivot_primary_id,
    pre_fleet_cap,
    pre_fleet_spawn,
    probe_floor_cap,
    probe_floor_needed,
    redispatch_cooled_down,
    _pylon_redispatch_ok,
    rebuild_extra_production_id,
    rebuild_window_spawn,
    rescout_verdict,
    RESCOUT_DISPATCH_AT,
    RESCOUT_HARD_DEADLINE,
    research_paused_for_rush,
    reserve_deadlock_break,
    rush_cancellable_structure,
    rush_cannon_bypass,
    rush_defense_past_holding,
    rush_defers_second_gateway,
    rush_blocks_reserve,
    rush_contact_arms,
    rush_deadzone_active,
    rush_defend_base,
    rush_hold_batteries,
    rush_needs_gateway,
    rush_stops_gas,
    rush_triggers_defense,
    rush_gas_stop_window,
    rush_worker_escort_needed,
    save_up_spawn,
    scout_early_redispatch_needed,
    scout_next_step,
    scout_verdict,
    scout_verdict_timing,
    presumed_rush_defense,
    cancel_presumed_forge,
    carrier_sg_bonus,
    should_expand_dynamic,
    should_pivot_tempest,
    should_register_autosupply,
    spawn_pause_reason,
    sprint_blocks_probes,
    sprint_timer_update,
    stargate_double_opener,
    stargate_gas_gate_bonus,
    tempest_primary_spawn,
    tech_yields_to_threat,
    tech_goes_to_expansion,
    tracker_entry_stale,
    fleet_gas_starved,
    rush_spawn_fleet_escape,
    threat_ground_exemption,
    threat_response_active,
    transition_expand_blocked,
    transition_expand_after_first_wave,
    transition_expand_ready,
    transition_expand_reserve,
    transition_battery_floor,
    transition_cannon_cap,
    transition_gateway_allowed,
    transition_gateway_reserve,
    transition_needs_cybercore,
    transition_needs_gateways,
    transition_pauses_gas,
    transition_probe_yield,
    transition_should_enter,
    transition_timing_sprint,
    transition_expand_at_210,
    tower_yields_gateway_chain,    transition_stargate_allowed,
    transition_tech_frozen,
    tower_zone_pylon_needed,
    unknown_verdict_defense,
    zerg_timing_unknown_floor,
    zerg_timing_expand_allowed,
    pick_pocket_expansion,
    ring_openness,
    upgrade_tech_buildings,
    wall_disabled_after,
    wall_escort_needed,
    wall_fallback_due,
    wall_hold_point,
    worker_target,
)

if TYPE_CHECKING:
    from ares import AresBot

# O19:防御塔派工的走位时间估算(基地内,秒)——dispatch_viable 用,见 F2 注册点
_DEFENCE_WALK_TIME: float = 5.0
# O19 二轮:O11 撤回塔工后的重派冷却(秒)——redispatch_cooled_down 用
# O139-②:15→10,且手动派工链(_dispatch_structure)同读此冷却
_DEFENCE_REDISPATCH_CD: float = 10.0
# O362-②(o361b g2 僵尸局实证):钉点死锁保险丝的 critical 钉点族 ——
# forge/塔/Nexus/FB 统一过 pin_deadlock_fuse(农<10 全场最多 1 钉点,
# 等钱 >60s 强制释放回采,30s 冷却才允许重钉)
_PIN_FUSE_FAMILY = (
    UnitID.FORGE,
    UnitID.PHOTONCANNON,
    UnitID.NEXUS,
    UnitID.FLEETBEACON,
)
# O362-②:释放后的重钉冷却(秒)
_PIN_FUSE_REPIN_CD: float = 30.0
# E9:threat 地面豁免用的神族空军类型表(sc2 Attribute 无 flying 判定,
# 神族流派出兵表内可能出现的空军兵种全列;地面 = spawn 里不在此表的)
_FLYING_UNITS = {
    UnitID.CARRIER,
    UnitID.TEMPEST,
    UnitID.ORACLE,
    UnitID.PHOENIX,
    UnitID.VOIDRAY,
    UnitID.MOTHERSHIP,
    UnitID.MOTHERSHIPCORE,
    UnitID.WARPPRISM,
    UnitID.OBSERVER,
}
# O19:探机/农民移动速度(格/游戏秒),扩张走位时间估算用
_WORKER_SPEED: float = 3.94

# 神族流派(造兵配方/科技链/升级/chrono/追加产能/一次性建造)全部进 flows.yml,
# 按 BUILD env 选块(run.py 在起游戏前已把 BUILD 写进 os.environ 并归一)。
# 本文件不再有 per-流派硬编码常量 —— 加流派改 flows.yml,不动这里。
from bot.flow_config import FlowConfig


class ProductionManager(Manager):
    def __init__(
        self,
        ai: "AresBot",
        config: dict,
        mediator: ManagerMediator,
    ) -> None:
        """Set up the manager.

        Parameters
        ----------
        ai :
            Bot object that will be running the game
        config :
            Dictionary with the data from the configuration file
        mediator :
            ManagerMediator used for getting information from other managers.

        Returns
        -------

        """
        super().__init__(ai, config, mediator)

        self._built_single_oracle: bool = False
        self._built_extra_production_pylon: bool = False
        self._forward_pylon_built: bool = False  # F1: 前线水晶塔(一次性,给折跃门提供前线电源)
        # can use a single chrono for the oracle
        self._oracle_chrono: bool = False
        # 通用建筑杠杆 build=<结构>（expand=yes 是 build=nexus 的别名）。
        # 一次性锁定：记下"目标数量"，造到就停；想再造先 clear 再下（同 scout 手感）。
        self._build_key: str | None = None
        self._build_target: int | None = None
        # pivot 自适应状态(反rush/反空军)
        self._early_scout_done: bool = False
        self._scout_verdict_done: bool = False  # O9:侦查情报→开局决策,一局评一次
        # E8:O9/E7 侦查结论(greedy/rush/unknown),combat 集结纪律读;未评估=None
        self._verdict: str | None = None
        # E7/O16 侦查断链:pivot 探机 tag(判"还在路上"用)+ 补派只一次(防送死)
        self._pivot_scout_tag: int | None = None
        self._pivot_redispatched: bool = False
        # O36: pivot 探机待排查出生点(近→远),_update_early_scout_route 逐点推进
        self._pivot_scout_route: list = []
        # O71: 二次侦查(首判后 t=250 复核开局,rush 确认偏晚修复)
        self._rescout_done: bool = False
        # O279:首波预警 latch(二判敌兵 ≥6 → 扩张暂停+叉增产;接触即解除)
        self._wave_incoming: bool = False
        self._rescout_tag: int | None = None
        self._rescout_verdict_done: bool = False
        # O72: O71 情报确认的 rush 预警持有到接触(上限时刻;None=不持有)
        self._rush_hold_until: float | None = None
        # E10 策略 pivot:风暴压制 → 航母终结的一次性转型 latch
        self._pivot_transitioned: bool = False
        # O378-②(o377a 三局尸检):E10 转型点/时间盒触发即 critical
        # 钉 SG2 的 latch(转型帧置位,SG 总数 ≥2 判据自灭;不修则
        # fleet≥5@[500,570] 永不可达,recipe_push_exempt 死代码);
        # __init__ 初始化。
        self._o378_e10_sg2_needed: bool = False
        self._rush_active: bool = False
        # O204:舰队成型后硬解 rush_active 只执行一次的 latch,避免中后期
        # rush 再触发后经济被永久锁死。
        self._rush_hard_cleared: bool = False
        # O205:硬解触发时刻,60s 内不因敌兵重新进入 full rush-lock,
        # 但 threat_response_active 仍可激活塔/兵响应。
        self._rush_hard_cleared_at: float | None = None
        # E9 中局威胁响应(carrier):敌可见作战 supply 大幅压过我方 → True(滞回)
        self._threat_active: bool = False
        self._rush_clear_since: float | None = None
        # O92 过渡形态(carrier 配了 transition 才生效):rush 确认 → 地面过渡,
        # 威胁清除后转舰队。active/转舰队两个 latch 各走一次,不回头。
        self._transition_active: bool = False
        self._fleet_transitioned: bool = False
        self._transition_clear_since: float | None = None
        # O92:rush 已被证实(接触式检测 / O71 二次侦查确认)的 latch ——
        # 过渡形态进入判据用它而非裸 _rush_active(unknown  verdict 的 60s
        # 保守响应包不该触发冻星门的大承诺)。
        self._rush_confirmed: bool = False
        # O110-①:舰队科技(SG/FB)停滞自救计时(每 sid 一条;O93 的单一
        # _fb_stall_since 升级而来,判据 fb_stall_recovery_needed 复用)
        # ⚠️ 命名勿用 _tech_stall_since —— 那是 O55 的 float 时间戳
        # (o110 局5 实证:撞名崩溃 'float' has no 'setdefault')
        self._fleet_stall_since: dict = {}
        # O173:FleetBeacon 实体缺失连续计时——pending 抖动导致「无实体」信号
        # 每帧翻板,o172/o173 守卫被绕过。用时间积分稳定:FB 实体为 0 时累计,
        # 一旦实体出现立即清零。
        self._fb_missing_since: float | None = None
        # O175:稳定信号挂到实例前先给默认值,避免 update 首帧前被 _want_dynamic_expand
        # /_spend_bank 读取时 AttributeError(尽管当前流程不会,防御性初始化)。
        self._fb_truly_missing: bool = False
        # O183:Zerg Timing/Rush 动态调首扩时间，优先保家再开二矿。
        self._opp_race: str = os.environ.get("OPPONENT_RACE", "").lower()
        self._ai_build: str = os.environ.get("AI_BUILD", "").lower()
        # O439/O440:原始Archon合体命令锁；失败最多20s后重试。
        self._o439_archon_morph_retry_at: float = 0.0
        self._o443_voidray_direct_active: bool = False
        # O507:500s/3主舰预置一旦武装，后续主舰战损/信用过期不关门。
        self._o507_voidray_preempt_armed: bool = False
        # 人机共驾尸检:一旦见过潜伏者/其它隐形威胁即保持反隐优先。
        self._detection_threat_latched: bool = False
        self._codrive_carrier_log_ts: float = 0.0
        self._codrive_carrier_floor_fund_active: bool = False
        self._o508_voidray_rebuild_fund_active: bool = False
        self._o523_primary_rebuild_fund_active: bool = False
        self._o517_voidray_fund_expand_override: bool = False
        self._o520_voidray_fund_expand_target_bases: int | None = None
        self._o443_cannon_cancel_log_ts: float = 0.0
        # O503:完整 O403 安全门首次成立后，生产层跨残余结构/工人视野
        # 抖动保持让位；若主舰或180s敌军/腐化信用重新越线则解除。
        self._o503_terminal_cleanup_latched: bool = False
        self._o503_terminal_static_reset: bool = False
        # O176:FB 已派工但买不起的让位信号,防御性初始化。
        self._fb_waiting: bool = False
        # O115-③:watchdog 开火记录(停滞确认的科技)——科技攒钱预留在
        # 落位停滞局必须解除,否则地面回填被连坐(o114 局3:FB 被杀+
        # 落位失败 → 预留永开 → army 清零后 100s 零补员)
        self._fleet_stall_fired: set = set()
        # O117-①:停气窗口计时( None=未在停气窗;transition 流派 45s 窗)
        self._gas_stop_since: float | None = None
        # O157:矿物危机停气状态(vespene 烂银行、minerals 枯竭且舰队未成规模)
        self._mineral_crisis_gas_stop: bool = False
        # O327-①:早窗气烂抽矿状态(150-420s 气 ≥400 且矿 ≤250,FB 就绪前)
        self._early_gas_pull: bool = False
        # O358-②(o357 尸检):矿气倒挂停气转矿状态(气 >800 且矿 <300
        # 触发,气 <500 滞回解除;复用 _GAS_STOP_ROLE 停气通道)。
        self._o358_gas_pull: bool = False
        # O380-②:ares Mining 的 workers_per_gas 硬切换状态。True 时
        # main.py 本帧注册 workers_per_gas=0 的 Mining，杜绝补气回填。
        self._gas_hard_stop_active: bool = False
        # O359-②(o358 六局尸检):停气触发簿记的 30s 节流时刻
        # (o358b g2 零停气事件=无簿记而非未接线,补观测)。
        self._o359_gas_log_ts: float = 0.0
        # O359-⑤(o358 六局尸检):波前第二塔钉点重试节流(30s,
        # 失败重试同 O332-④ 规约);__init__ 初始化,不用 getattr 兜底。
        self._o359_c2_last: float = 0.0
        # O354-②(o353 五局尸检):母舰资金窗旗标(每帧在 update 重算;
        # O260 兜底与塔/电池钉点读取)。__init__ 初始化,不用 getattr 兜底。
        self._ms_window: bool = False
        # O359-④(o358 六局尸检):母舰窗防御档(保 O358-③ 的 300 矿底,
        # 只拦塔/电池钉点);奢侈品档 _ms_window 无矿底(死锁修复)。
        self._ms_window_defense: bool = False
        # O360-②(o359b 尸检):FB 专项基金窗旗标族(每帧在 update 重算)——
        # SG 就绪且 FB 无实体期间抑制探机(农≥28)/第 3+ 座塔/≥200 矿
        # 升级,把资金窗让给 FB 钉点;90s 超时强制派工一次后关窗
        # (O106 死锁教训:超时+threat 豁免,非全局暂停)。__init__ 初始化。
        self._fb_fund_window: bool = False
        self._fb_fund_since: float | None = None
        self._fb_fund_forced: bool = False
        self._fb_fund_log_ts: float = 0.0
        # O360-④(o359a/o359b 尸检):停气转矿连续计时与强制解除冷却
        # (解除条件曾 194s/整局走不到,加 60s 棘轮保险丝)。
        self._o358_gas_pull_since: float | None = None
        self._o358_gas_pull_cooldown_until: float | None = None
        # O360-⑤(o359a 尸检):O359-③ 探机让位触发/解除簿记的边沿旗标
        # (o359a g1 农民 84-204s 冻在 16-18 零日志,静默触发实证)。
        self._o359_yield_active: bool = False
        # O362-②(o361b g2 僵尸局实证):钉点死锁保险丝的重钉冷却台账
        # (sid → 释放时刻,30s 内同型不重钉)与事件节流;__init__ 初始化。
        self._o362_repin_cd: dict = {}
        self._o362_fuse_log_ts: float = 0.0
        # O363-①(o362b g3 实证):新矿落地即配塔的 per-base 节流台账
        # ((round(x),round(y)) → 上次钉点时刻;原全局节流只服务首矿)。
        self._o363_base_def_last: dict = {}
        # O363-②a(o362b g2/o362a g1 实证):钉点等钱的跨 pop 累计台账
        # (sid → 首次挂出时刻)—— tracker 条目被 O307 撤派工/O110 自救/
        # O118-② 快回收 pop 后 TIME_ORDER_COMMENCED 归零,60s 保险丝
        # 永不积累;条目清空(开工/释放)才销账。
        self._o363_pin_since: dict = {}
        # O363-②b(o362b g2 实证):O307 撤派工后的 60s 防夺回封锁
        # (sid → 封锁截止时刻,期内 _dispatch_structure 拒同型重钉)。
        self._o363_repin_block_until: dict = {}
        # O363-④d:O218「气烂银行追加星门」事件 30s 节流时刻(rc 振荡
        # 期 rc-change 簿记每帧刷屏实证)。
        self._o218_log_ts: float = 0.0
        # O364-①(o363a g3 直接死因):Nexus 资金窗独占旗标 —— 首扩
        # 等钱 >60s 时 luxury 钉点族(SG2+/FB/风暴/航母/Robo/Twilight)
        # hold,Nexus 钉点独占资金窗;成交/45s 超时/threat 豁免放行。
        self._o364_nexus_fund_hold_until: float = 0.0
        self._o364_nexus_hold_armed: bool = False
        # O364-④(o363b g2 实证):航母硬转化事件 30s 节流时刻
        # (O239 同款,只节流言不节流下单)。
        self._o364_carrier_log_ts: float = 0.0
        # O364-⑤a(o363a g1/g2 实证):分矿塔链 no_placement 手工锚点
        # 台账(base key → 连续 no_placement 起点/已试外扩次数)。
        self._o364_cannon_np_since: dict = {}
        self._o364_anchor_attempts: dict = {}
        # O380-③:新 Nexus 开工到首塔在途之间的 150 矿窄域基金窗。
        # key=分矿坐标；完成/超时后写入 funded 集，避免同一基地反复续杯。
        self._o380_cannon_fund_key: tuple[int, int] | None = None
        self._o380_cannon_fund_until: float = 0.0
        self._o380_cannon_fund_since: float = 0.0
        self._o380_cannon_funded_bases: set[tuple[int, int]] = set()
        self._o380_cannon_fund_retry_after: dict[tuple[int, int], float] = {}
        self._o380_cannon_fund_active: bool = False
        # O505:首塔非资金失败退避必须独立于手工锚点次数；后者一旦
        # 派工成功就会 pop，O505 实证让 O504 退避长期重置回15s。
        self._o505_cannon_nonmoney_failures: dict[tuple[int, int], int] = {}
        # O365-②(o364b g3 实证):气枯强制复气状态(矿>600/气<125/
        # 航母<2/FB 就绪触发,气≥300 解除恢复停气棘轮)与硬转化
        # 诊断的 30s 节流时刻。__init__ 初始化,不用 getattr 兜底。
        self._o365_gas_restore: bool = False
        self._o365_carrier_diag_ts: float = 0.0
        # O365-③b/③c(o364a g3 假成交实证):成交 T+15s placement
        # 校验时刻(0=无待校验成交);保险丝 pop 后已重回 hold 的
        # 边沿簿记(防每帧续杯把 45s 超时死锁保护续没)。
        self._o364_deal_verify_at: float = 0.0
        self._o364_pop_rehold: bool = False
        # O365-④(o364b g1 实证):第 3+ 塔/电池让位 Nexus 钉点事件
        # 30s 节流时刻(只节流言不节流钳制)。
        self._o365_yield_log_ts: float = 0.0
        # O365-⑤a(o364a g2 实证):BY 芯核 watchdog 事件 30s 节流时刻。
        self._o365_cyber_wd_ts: float = 0.0
        # O371-⑤(o370a g3 实证):BY watchdog 连续 no_placement 计数
        # (≥2 走 O369-④ 默认 placement 回退;非 no_placement 即清零)。
        self._o371_cyber_np_streak: int = 0
        # O365-⑤c(o364b g3 实证):手工锚点 per-base 上次重试时刻
        # (持续重试簿记;原 _o364_anchor_attempts 只记次数)。
        self._o364_anchor_last: dict = {}
        # O366-①c(o365 双 lane 尸检):FB 落成增防簿记 —— FB 就绪边沿
        # 时刻(落成后 60s 增防窗)与事件 30s 节流;__init__ 初始化。
        self._fb_completed_at: float | None = None
        self._fb_guard_log_ts: float = 0.0
        # O366-③b(o365b g3 实证):F2 钳 2/2 激活边沿簿记(True=上一帧
        # 钳制生效;Nexus 钉点成交后打解钳事件,塔目标恢复)。
        self._o366_f2_clamped: bool = False
        # O366-④a(o365a g3 实证):O126 expand_reserve 威胁豁免 latch
        # (zt_expand_reserve_exempt 的滞回态;敌 supply <20 才恢复)。
        self._o366_expand_exempt: bool = False
        # O367-①(o366 双 lane 尸检):FB 基金窗健康监控簿记 —— 10s
        # 滑窗矿采样(时刻/矿量)与 stall 关窗冷却截止(窗攒不动矿
        # 就关窗放行一轮,o366a g2 三窗零成交实证);__init__ 初始化。
        self._fb_fund_m_sample_t: float = 0.0
        self._fb_fund_m_sample_v: float = 0.0
        self._fb_fund_stall_until: float = 0.0
        # O367-⑤c(o366 六局尸检):F2 35+ 波塔地板事件 30s 节流时刻。
        self._o367_wave_log_ts: float = 0.0
        # O368-①b(o367 双 lane 尸检):FB 破产分支 —— O110 FB no_money
        # 自救连击计数(≥3 触发)与暂停旗标(暂停 O337 分矿塔/O363
        # 电池钉点/第 2+ 星门/升级,保命塔除外;FB 落成/threat 解除)。
        # O369-①b:计数改累计口径(不再要求连续),清零只在解除处。
        self._fb_nomoney_streak: int = 0
        self._fb_bankrupt: bool = False
        # O369-①(o368 双 lane 尸检):FB fund-first latch 簿记 ——
        # ①c stall 健康监控的 10s 滑窗矿采样(时刻/矿量)与零积累
        # 起点(持续 30s 零积累临时解除),临时解除截止(60s 后重
        # 评估);__init__ 初始化。
        self._fb_latch_m_sample_t: float = 0.0
        self._fb_latch_m_sample_v: float = 0.0
        self._fb_latch_stall_since: float | None = None
        self._fb_latch_release_until: float = 0.0
        # O372-②(o371b g2 尸检):FB 曾落成簿记 —— 被拆(实体归零)
        # 时重建 latch 直接触发(fb_rebuild_latch_needed),不等
        # no_money 连击/矿 <300;__init__ 初始化。
        self._fb_ever_completed: bool = False
        # O372-④(o371a g2/g3 尸检):舰队重建 watchdog 簿记 —— 舰队
        # (TEMPEST+CARRIER,就绪+在建)峰值、塌缩(<2)起点与 90s
        # 节流时刻;__init__ 初始化。
        self._o372_fleet_peak: int = 0
        self._o372_fleet_collapsed_since: float | None = None
        self._o372_fleet_wd_ts: float = 0.0
        # O373-④(o372b g1 实证):watchdog 双孔封堵簿记 —— ④a 塌缩
        # 计时累计制的恢复起点(回到 ≥2 不足 15s 不清零,None=未在
        # 恢复观察);④b「断档但无钱」事件 30s 节流时刻(不再静默)。
        self._o372_fleet_recovered_since: float | None = None
        self._o372_fleet_nomoney_ts: float = 0.0
        # O373-①(o372a g3 尸检):让位死锁三刀簿记 —— 让位起始戳
        # (None=未在让位)、熔断旗标(让位 ≥60s 或首塔 no_placement
        # ≥3 判链路坏死,让位自灭;首塔立起复位)、首塔 survival
        # 派工 no_placement 连击;__init__ 初始化。
        self._o373_yield_since: float | None = None
        self._o373_yield_fused: bool = False
        self._o373_cannon_np_streak: int = 0
        # O373-①c(o372a g3 的 30 根水晶实证):O110 贴槽水晶自救
        # per-base 末次钉点时刻台账(60s 冷却 + 钉后矿 ≥300 专款
        # 下限;precheck/电力预留三处贴槽水晶共用)。
        self._o373_pylon_pin_at: dict = {}
        # O373-②(o372 三局 7 次 F2 注册 target=0 尸检):分矿在途塔
        # 黄了补注册事件 per-base 30s 节流时刻(只节流言)。
        self._o373_rereg_last: dict = {}
        # O373-③b(o372b g3 实证):FB 非 latch 通道封堵旗标 —— O370
        # 仲裁判让位时每帧置 True,_dispatch_structure 入口统一读
        # (仲裁结果单一出口,latch 钉点只在放行时调用不受影响)。
        self._o373_fb_pin_yield: bool = False
        # O369-⑤(o368b g2 实证):塔投资总量闸旗标(F2 段每帧重算;
        # O337 分矿守卫钉点闸读上一帧值)。
        self._o369_cannon_freeze: bool = False
        # O370-①b(o369 尸检):冻结启动时的注册 target 快照(断「钳
        # 现有」向下棘轮;0=未冻结,冻结解除即清零)。
        self._o370_freeze_floor: int = 0
        # O370-②b(o369a g3 实证):Nexus「条目消失无实体」循环计数
        # (>3 轮强制 critical 直钉绕保险丝冷却;成交即清零)。
        self._o370_nexus_loop: int = 0
        # O374-③b(o373b g3 实证):Nexus 重派工的上轮目标台账
        # ((round(x),round(y));循环 ≥2 轮换矿点时排除,None=未派过);
        # __init__ 初始化。
        self._o374_nexus_last_target: tuple | None = None
        # O375-②/④(o374 双 lane 尸检):敌 supply remembered 峰值台账
        # (aa_peak_sticky 同构粘滞;O376-③ 起窗长 120s;每帧由
        # _enemy_army_supply_credited 喂当帧可见值)—— 塔地板预警
        # 与出发闸共用;__init__ 初始化。
        self._o375_supply_peak: float = 0.0
        self._o375_supply_peak_at: float = -9999.0
        self._o422_corruptor_peak: int = 0
        self._o422_corruptor_peak_at: float = -9999.0
        # O375-③a(o374b 三局尸检):SG1 落成即钉 SG2 的 30s 节流时刻
        # (只节流言不节流钉点,O357-④ 规约);__init__ 初始化。
        self._o375_sg2_last: float = 0.0
        # O376-⑥(o375a g2 实证):O182 紧急重建星门的 30s 冷却时刻
        # (一秒连发 15 条实证;节流注册行为本身,非只节流言);
        # __init__ 初始化。
        self._o182_sg_rebuild_last: float = 0.0
        # O377-⑤(o376a 尸检):供电预检(power_precheck)滞留 per-base
        # 起点台账 —— 「带电余=0→钉水晶」后塔落点重试链的起点
        # (滞留 ≥30s 并入 no_placement 手工锚点链);__init__ 初始化。
        self._o377_precheck_since: dict = {}
        # O377-⑥(o376b g1 尸检):forge 重建保底簿记 —— forge 缺失且
        # 分矿有塔需求(塔链 tech_not_ready 空转)的起点,与保底钉点
        # 30s 节流时刻;__init__ 初始化。
        self._o377_tech_stall_since: float | None = None
        self._o377_forge_pin_last: float = 0.0
        # O374-④a(o373a 双负尸检):敌坦克首现 latch(SIEGETANK/
        # SIEGETANKSIEGED 任一可见即锁存)—— E10 航母转型点与敌情
        # 挂钩的输入;__init__ 初始化。
        self._o374_tank_seen: bool = False
        # O370-③b(o369 尸检):latch 攒够但钉点在途(非 latch 通道
        # 成交)的归属事件 30s 节流时刻(只节流言)。
        self._o370_latch_inflight_ts: float = 0.0
        # O370-⑤b(o369 尸检):O218/O369-⑥ 追加星门钉点时刻簿记
        # (0=无在途钉点;30s 未落成无条件重钉)与重钉事件节流。
        self._o370_sg_pin_at: float = 0.0
        self._o370_sg_retry_ts: float = 0.0
        # O369-⑥(o368b g2 实证):舰队缺口硬钉星门的失败簿记 30s
        # 节流时刻(只节流言不节流钉点)。
        self._o369_sg_gap_ts: float = 0.0
        # O368-②(o367a 尸检):星门死锁自救计时 —— 就绪 SG 全闲起点
        # (None=有 SG 在产/无就绪 SG/FB 已落成);≥60s 转产虚空。
        # O369-②a:销账口径改 sg_idle_reset_needed(只在产舰队单位
        # 才销,在产虚空/先知填线保留计时);FB 落成不再销账(②b
        # post-FB 矿穷填线读同一计时器)。
        self._sg_idle_since: float | None = None
        # O368-③(o367a g1 (162,22) 尸检):SG/FB 钉点供电预检事件
        # 30s 节流时刻(只节流言,预检拦截每帧生效)。
        self._o368_precheck_log_ts: float = 0.0
        # O368-④(o367 双 lane 尸检):Nexus 落成时刻台账((round(x),
        # round(y)) → 首帧就绪时刻;④a F2 新基地 target 下限/④c 60s
        # 无塔告警的 age 口径)与告警 per-base 30s 节流。
        self._nexus_ready_at: dict = {}
        self._o368_alarm_last: dict = {}
        # O117-②:防御紧急旗标(rush确认/过渡/presumed 合成,每帧更新)——
        # main.py 的 O11 钉点撤回豁免读它(presumed 期塔工不再被撤回循环)
        self._defense_urgent: bool = False
        # O210:Zerg Rush/Timing 单矿太久时 O189 强制开二矿,本帧强制预走位。
        self._o189_forced_expand: bool = False
        # O216g:O189 事件只记一次(原每帧 append,日志刷屏)。
        self._o189_logged: bool = False
        # O129:冲刺总闸旗标(每帧在 update 头部重算;_rush_gateway_boost 读)
        self._sprint_active: bool = False
        # O130-①:冲刺起始时刻(逃逸阀计时;None=不在冲刺)
        self._sprint_since: float | None = None
        # O353-②:冲刺中断滞回计时(连续 exit_grace 秒不满足才清零;
        # None=上一帧在冲刺或计时器已清零)
        self._sprint_false_since: float | None = None
        # O354(o353b game_02 AttributeError 实证):forge 钉点族簿记
        # 一律 __init__ 初始化 —— _o350_forge_fails 原先只在首次
        # 派工成功分支置 0,首钉即 no_placement 时 += 1 直接炸全局。
        self._o333_forge_last: float = 0.0
        self._o333_forge_logged: bool = False
        self._o349_forge_logged: bool = False
        self._o350_forge_fails: int = 0
        # O356-①c(o355b g3 实证):首塔派工死等自救簿记 —— forge 就绪后
        # 连续失败(no_placement/not_viable/tech_not_ready)的起点与上次
        # 补钉时刻(30s 节流);__init__ 初始化,不用 getattr 兜底。
        self._o356_cannon_fail_since: float | None = None
        self._o356_cannon_rescue_ts: float = 0.0
        # O356-②d(o355b g1 实证):母舰 supply 卡死自救水晶的钉点节流
        # (终局 199/200 全资金满足却下不了单;30s 节流防刷)。
        self._o356_supply_pin_ts: float = 0.0
        # O357-①(o356 尸检):右下出生点死槽拉黑换锚台账 ——
        # {sid: {"anchor": (x,y)|None, "blacklist": [(rx,ry), ...]}};
        # forge/机械台钉点 no_placement 即换锚(见 _dispatch_pin_reanchor)。
        self._o357_reanchor: dict = {}
        # O357-④a(o356b g3 实证):O239 航母点单簿记的 30s 节流时刻
        # (只节流言不节流下单;同秒 8-14 条刷屏实证)。
        self._o239_log_ts: float = 0.0
        # O133-②:过渡期 timing 防御冲刺旗标(update 头部每帧重算;
        # F2 注册闸/塔目标/_rush_gateway_boost/_build_extra_production 读)
        # O144-②:判据缺省关断(无差别冲刺在非 rush 局白吃矿)→ 恒 False
        self._timing_sprint: bool = False
        # O144-③:地面 floor 激活闸(rush 确认或敌可见地面 ≥4;每帧重算,
        # _apply_floor/_build_extra_production/UC prioritize 闸读)
        self._floor_active: bool = False
        # O255-③:Zerg Timing unknown 死窗叉子 floor 旗标(每帧重算;
        # 激活时 _apply_floor 把追猎 cap 压 0、叉 cap 压 3)
        self._floor_unknown_zt: bool = False
        # O146-①:threat 末次激活时刻(急性窗 25s 延展用;None=本局未威胁)
        self._threat_last_active: float | None = None
        # O150-②:rush 证实时刻(接触/情报谁先谁记;过渡进入的接触时限用,
        # >360s 的接触是正常推进波不是 rush)
        self._rush_confirmed_at: float | None = None
        # O150-③:greedy 退保只执行一次
        self._presumed_forge_cancelled: bool = False
        # O136:坡口墙 —— 墙位簿记(首帧懒算;None=无墙位图/非 transition 流)
        # _wall_hold_point/_wall_gap_point 供 combat _rush_defend_anchor 与
        # 协防堵缝读;_wall_sealed 供协防归队判据读
        self._wall_info: tuple | None = None
        self._wall_info_done: bool = False
        self._wall_hold_point = None
        self._wall_gap_point = None
        self._wall_sealed: bool = False
        self._wall_logged: bool = False
        # O137-①②:墙派工失败台账 —— fail_since(sid 首败时刻)/strikes(失败
        # 计数,≥2 latch 关墙)/fallback(已回落普通槽的 sid)/last_result(取证节流)
        self._wall_fail_since: dict = {}
        self._wall_last_result: dict = {}
        self._wall_fallback: set = set()
        self._wall_strikes: int = 0
        self._wall_disabled: bool = False
        # O131-③:预留连续激活起始(None=无预留;死锁保险丝计时)
        self._reserve_since: float | None = None
        # O132-③(o131 timing 局1 实证):炮塔峰值 latch —— 塔被 wave 拆掉后
        # 「cannons≥2」前提反锁兵营链 ~250s(t=253 塔 3→1,GW 链恒 1-3,
        # 415-425 矿 1100-1400 也拍不下 GW3)。兵营闸改吃峰值,塔损不再关门。
        # 两个口径:peak=已有(含在建实体)+building_counter(transition_gateway_allowed
        # 用);ready_peak=就绪口径(tower_yields_gateway_chain 用)。
        self._cannons_peak: int = 0
        self._cannons_ready_peak: int = 0
        # O94:首波农民协防台账(在岗农民 tag;判据翻假自动归队,无 latch)
        self._escort_tags: set[int] = set()
        self._escort_active: bool = False
        # O104-①:mineral-walk 走位目标簿记(tag → 当前矿簇目标点)
        self._escort_targets: dict = {}
        # O122-②:首波见闻 latch(敌进家 40 格 ≥3 见过即 True)——
        # 「首波清除即扩张」判据用(o121b:清净秒数窗被波次切碎,改用波次相位)
        self._saw_wave: bool = False
        # O105-①b:过渡期「站稳」判定台账(_want_dynamic_expand 每帧重算,
        # update 头部的扩张攒钱预留读它)
        self._tr_expand_ready: bool = False
        # O108-③:presumed 启动簿记只发一次(诊断断链兜底到底哪秒启动)
        self._presumed_logged: bool = False
        # O114-③b:首塔停滞簿记计时(forge 就绪却 0 塔的持续起点)
        self._cannon_stall_since: float | None = None
        # 基地数峰值(重建模式的"真的丢过基地"门,E6b 回归修复:开局 1<max_bases 不算丢)
        self._peak_townhalls: int = 0
        # O381-①/②:首扩 300s 硬线与分矿损失恢复共用的 Nexus 独占基金。
        # reason=None/first_expand/lost_base；边沿变化写事件，调用方统一
        # 冻结非生存开销，Nexus 实体出现即自灭。
        self._o381_nexus_fund_reason: str | None = None
        self._o381_nexus_fund_active: bool = False
        self._o477_third_fund_latched: bool = False
        # O381-③:健康矿区不足触发扩张的事件节流。
        self._o381_healthy_expand_log_ts: float = 0.0
        self._o381_healthy_expand_active: bool = False
        # O383:Terran 零接触窗/丢矿后恢复窗台账。
        self._o383_terran_contact_seen: bool = False
        self._o383_post_rebuild_until: float = 0.0
        self._o383_healthy_expand_from_bases: int | None = None
        self._o387_terran_robo_logged: bool = False
        # B4③ 停气台账:rush 期间被拉下气矿的农民 tag(role 归 _GAS_STOP_ROLE),
        # rush 解除后统一归 GATHERING 回气(ares 记账不动,见 _rush_gas_stop)。
        self._gas_stopped_tags: set[int] = set()
        # O504:每个气口最近派工时刻；双气口按最久未试优先轮转，
        # 避免落点失败后永远重撞离 Nexus 最近的同一口。
        self._o504_gas_target_last: dict[tuple[int, int], float] = {}
        self._o564_last_gas_dispatch_at: float = -9999.0
        # O328:口袋矿选址缓存(townhalls==1 期静态;选址含 24 点环采样,
        # 不缓存则每帧多处调用重复算)
        self._pocket_target_cache = None
        # O329/O334:速二矿钉点状态(失败计时/上次 rc/日志节流)
        self._o329_fail_since = None
        self._o329_last_rc = None
        self._o329_rc_ts = 0.0
        self._o329_fail_log_ts = 0.0
        # 流派配置(flows.yml,神族生产侧单一真相源);Terran/Zerg 路径不走它。
        self._flow: FlowConfig = FlowConfig.load(os.environ.get("BUILD"))
        # O184/O190/O208:Zerg Rush/Timing 直接强制进 transition，用 ground_spawn
        # 守窗后再转舰队；O207 让 Timing 走非 transition，结果 FleetBeacon 在
        # 578-650s 才落成、二矿被锁 2 基地、中期地面海缺失，被 Roach/Ravager/Hydra
        # 波次滚平。Timing 用比 Rush 晚的 fleet_at(380) 和更大 gateway_cap(2)，
        # 其余流忽略。
        # O248(o246b 双 lane 0-10 实证):O207 年代的基建链已被 O224-O229/O218
        # 全部重写 —— transition 把舰队起点推迟到 exit(330-450)+130s,
        # 首舰 550-620 恒晚于 500-700 波次窗;Zerg Timing 不再强制 transition
        # (Rush 保留),直爬 cyber→SG→FB,首舰目标 ≤450s,塔+追猎核守窗。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "rush"
            and self._flow.transition is not None
        ):
            self._transition_active = True
        # 兵种组成注册表(army_composition.yml):Terran/Zerg 路径的 spawn/升级从这里读,
        # 神族路径的造兵已改走 self._flow。
        from bot.army_config import ArmyComposition, bot_race_name
        self._army = ArmyComposition.load(race=bot_race_name(ai))

    async def update(self, iteration: int) -> None:
        """Handle production.

        TODO: Add `AutoSupply` when that feature is ready in ares

        Parameters
        ----------
        iteration :
            The game iteration.
        """
        # 种族分派:Terran 走 M1 生产层(ares ProductionController + SpawnController);
        # Zerg 尚未实现(见 status-and-roadmap M2)——先 no-op 造农民保命,不崩。
        if self.ai.race == Race.Terran:
            self._update_terran()
            return
        if self.ai.race == Race.Zerg:
            self._update_zerg()
            return

        # O210:O189 强制开矿旗标每帧由 _want_dynamic_expand 重算,
        # update 头部先清零,避免 _rebuild_nexus 分支跳过导致旧值残留。
        self._o189_forced_expand = False
        self._update_carrier_build_runner_watchdog()

        # O383-①:Terran Rush 实测首个作战单位 500s+ 才到；
        # 接触前只需窄域保底，不能因一座兵营把4塔+6叉
        # 当成早期 all-in。首次可见作战单位后 latch 永久解锁。
        if not self._o383_terran_contact_seen and any(
            not u.is_structure and is_combat_type(u.type_id)
            for u in self.ai.enemy_units
        ):
            self._o383_terran_contact_seen = True
            if self._opp_race == "terran" and self._ai_build == "rush":
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O383:Terran首接触,解除早期塔/地面上限",
                })

        # O508/O509/O515/O526:预置武装后虚空实场不足10即硬留
        # 250矿给直接VOIDRAY；含在产达10只启动主舰接力，
        # 不提前释放其他开销。
        _o508_primary_fleet = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            )
            + self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            )
        )
        _o508_voidrays_onfield = self.manager_mediator.get_own_unit_count(
            unit_type_id=UnitID.VOIDRAY, include_pending=False
        )
        _o508_voidrays_total = (
            _o508_voidrays_onfield
            + cy_unit_pending(self.ai, UnitID.VOIDRAY)
        )
        _o508_old_fund = self._o508_voidray_rebuild_fund_active
        self._o508_voidray_rebuild_fund_active = (
            zerg_macro_voidray_rebuild_fund_active(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                preemptive_armed=self._o507_voidray_preempt_armed,
                fleet_peak=getattr(self, "_o372_fleet_peak", 0),
                primary_fleet_onfield=_o508_primary_fleet,
                voidrays_onfield=_o508_voidrays_onfield,
            )
        )
        if self._o508_voidray_rebuild_fund_active != _o508_old_fund:
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O509:虚空屏障250矿基金"
                    f"{'启动' if self._o508_voidray_rebuild_fund_active else '成交'}"
                    f"(峰值={getattr(self, '_o372_fleet_peak', 0)},"
                    f"主舰={_o508_primary_fleet},虚空实场="
                    f"{_o508_voidrays_onfield},含在产={_o508_voidrays_total})"
                ),
            })

        _o523_primary_total = (
            _o508_primary_fleet
            + cy_unit_pending(self.ai, UnitID.TEMPEST)
            + cy_unit_pending(self.ai, UnitID.CARRIER)
        )
        _o523_old_fund = self._o523_primary_rebuild_fund_active
        self._o523_primary_rebuild_fund_active = (
            zerg_macro_primary_rebuild_fund_active(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                preemptive_armed=self._o507_voidray_preempt_armed,
                voidrays_or_pending=_o508_voidrays_total,
                primary_or_pending=_o523_primary_total,
                now=self.ai.time,
            )
        )
        if self._o523_primary_rebuild_fund_active != _o523_old_fund:
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O523:屏障后主舰300矿恢复基金"
                    f"{'启动' if self._o523_primary_rebuild_fund_active else (
                        '成交' if zerg_macro_primary_rebuild_fund_completed(
                            _o523_primary_total, now=self.ai.time
                        ) else '让位屏障'
                    )}"
                    f"(主舰含在产={_o523_primary_total},"
                    f"目标={zerg_macro_primary_rebuild_floor(self.ai.time)},"
                    f"屏障订单={_o508_voidrays_total})"
                ),
            })

        _carrier_floor_target = zerg_macro_carrier_floor_target(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
        )
        _carrier_floor_total = zerg_macro_carrier_floor_committed(
            carriers_onfield=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            ),
            carriers_pending=cy_unit_pending(self.ai, UnitID.CARRIER),
        )
        _carrier_floor_void_target = zerg_macro_voidray_target(
            visible_enemy_air=sum(
                1 for u in self.ai.enemy_units
                if u.is_flying and is_combat_type(u.type_id)
            ),
            preemptive=self._o507_voidray_preempt_armed,
            now=self.ai.time,
        )
        _carrier_floor_conversion = zerg_macro_voidray_conversion_active(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            corruptor_credit=self._corruptors_credited(),
            voidrays=_o508_voidrays_onfield,
            now=self.ai.time,
            fleet_onfield=_o508_primary_fleet,
            voidray_target=_carrier_floor_void_target,
            preemptive_armed=self._o507_voidray_preempt_armed,
        )
        _carrier_floor_deferred = (
            _carrier_floor_target > 0
            and _carrier_floor_total < _carrier_floor_target
            and zerg_macro_carrier_floor_recovery_deferred(
                current_bases=self.ai.townhalls.amount,
                workers=self.ai.supply_workers,
                hard_aa_credited=self._corruptors_credited(),
            )
        )
        _carrier_tempest_screen_wait = (
            _carrier_floor_target > 0
            and _carrier_floor_total < _carrier_floor_target
            and self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            ) < _carrier_floor_target
        )
        if _carrier_tempest_screen_wait != getattr(
            self, "_o580_carrier_tempest_screen_wait", False
        ):
            self._o580_carrier_tempest_screen_wait = _carrier_tempest_screen_wait
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O580:航母地板等同级Tempest屏障"
                    f"({'启动' if _carrier_tempest_screen_wait else '解除'},"
                    f"T={self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST, include_pending=False)},"
                    f"C={_carrier_floor_total}/{_carrier_floor_target})"
                ),
            })
        if _carrier_floor_deferred != getattr(
            self, "_o577_carrier_floor_deferred", False
        ):
            self._o577_carrier_floor_deferred = _carrier_floor_deferred
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O577:单矿恢复/AA期推迟航母地板"
                    f"({'启动' if _carrier_floor_deferred else '解除'},"
                    f"基地={self.ai.townhalls.amount},农={self.ai.supply_workers},"
                    f"AA信用={self._corruptors_credited()})"
                ),
            })
        _idle_carrier_gates = [
            s for s in self.manager_mediator.get_own_structures_dict[UnitID.STARGATE]
            if s.is_ready and s.is_idle
        ]
        _carrier_cost = self.ai.calculate_cost(UnitID.CARRIER)
        self._carrier_mineral_reserve = carrier_mineral_reserve_active(
            flow_name=self._flow.name,
            fleet_beacon_ready=any(
                s.is_ready for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.FLEETBEACON
                ]
            ),
            idle_stargates=len(_idle_carrier_gates),
            vespene=self.ai.vespene,
            carrier_gas_cost=_carrier_cost.vespene,
            supply_left=self.ai.supply_left,
            carrier_supply_cost=self.ai.calculate_supply_cost(UnitID.CARRIER),
        )
        if self._carrier_mineral_reserve and self.ai.can_afford(UnitID.CARRIER):
            _idle_carrier_gates[0].train(UnitID.CARRIER)
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "航母资金优先:空闲星门直接生产航母",
            })
        _carrier_floor_old = self._codrive_carrier_floor_fund_active
        self._codrive_carrier_floor_fund_active = (
            self._carrier_mineral_reserve or zerg_macro_carrier_floor_fund_active(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                fb_ready=any(
                    s.is_ready
                    for s in self.manager_mediator.get_own_structures_dict[
                        UnitID.FLEETBEACON
                    ]
                ),
                carriers_or_pending=_carrier_floor_total,
                voidrays_onfield=_o508_voidrays_onfield,
                voidray_conversion_active=_carrier_floor_conversion,
                can_afford=self.ai.can_afford(UnitID.CARRIER),
                recovery_deferred=_carrier_floor_deferred,
                tempests_onfield=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                ),
            )
        )
        if self._codrive_carrier_floor_fund_active != _carrier_floor_old:
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "共驾修复:航母硬地板基金"
                    f"{'启动' if self._codrive_carrier_floor_fund_active else '解除'}"
                    f"(航母={_carrier_floor_total}/{_carrier_floor_target},"
                    f"虚空={_o508_voidrays_onfield},矿={self.ai.minerals:.0f},"
                    f"气={self.ai.vespene:.0f})"
                ),
            })

        # O503(o503 胜局):战斗层 1187s 已进 O403，生产层却因扫图
        # 重新看见残余工人/结构而翻板，1227/1242/1261s 继续刷
        # O380/O384。完整安全门成立后先销掉未开工炮塔派工和首塔
        # 基金；硬敌军信用/腐化信用或主舰损失仍可解除 latch。
        _terminal_cleanup_now = self._terminal_cleanup_production_active()
        _terminal_cannon_routes = [
            (tag, info)
            for tag, info in list(
                self.manager_mediator.get_building_tracker_dict.items()
            )
            if info[TRACKER_ID] == UnitID.PHOTONCANNON
        ]
        _terminal_cancel_routes, _terminal_clear_fund = (
            terminal_cleanup_static_dispatch_plan(
                cleanup_active=_terminal_cleanup_now,
                cannon_routes=len(_terminal_cannon_routes),
                cannon_fund_open=(self._o380_cannon_fund_key is not None),
            )
        )
        if _terminal_cleanup_now and not self._o503_terminal_static_reset:
            _tracker = self.manager_mediator.get_building_tracker_dict
            for _tag, _info in _terminal_cannon_routes[:_terminal_cancel_routes]:
                self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ] -= 1
                _tracker.pop(_tag, None)
                if (_worker := self.ai.workers.find_by_tag(_tag)) is not None:
                    self.manager_mediator.assign_role(
                        tag=_tag, role=UnitRole.GATHERING
                    )
                    if self.ai.mineral_field:
                        _worker.gather(self.ai.mineral_field.closest_to(_worker))
            if _terminal_clear_fund:
                self._o380_cannon_fund_key = None
                self._o380_cannon_fund_since = 0.0
                self._o380_cannon_fund_until = 0.0
            self._o380_cannon_fund_active = False
            self._o503_terminal_static_reset = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O503:终结期停止静态派工"
                    f"(撤炮塔派工={_terminal_cancel_routes},"
                    f"关闭首塔基金={int(_terminal_clear_fund)})"
                ),
            })
        elif not _terminal_cleanup_now:
            self._o503_terminal_static_reset = False

        # O381-①/②:先于任何 pylon/科技/产兵注册计算 Nexus 基金，避免
        # 同帧先花钱后才发现应该攒基地。townhalls 含在建 Nexus，因此
        # Nexus 一开工基金自动成交关闭；0 基地仍交既有 Q4 路径。
        self._peak_townhalls = max(self._peak_townhalls, self.ai.townhalls.amount)
        _o518_nexus_pending = (
            any(not th.is_ready for th in self.ai.townhalls)
            or self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
            or self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0
        )
        _o557_own_army_supply = max(
            0.0, self.ai.supply_used - self.ai.supply_workers
        )
        _o557_enemy_supply_credit = self._enemy_army_supply_credited()
        if bank_rich_lost_base_repin_needed(
            current_bases=self.ai.townhalls.amount,
            peak_bases=self._peak_townhalls,
            minerals=self.ai.minerals,
            nexus_pending=_o518_nexus_pending,
            own_army_supply=_o557_own_army_supply,
            credited_enemy_supply=_o557_enemy_supply_credit,
        ):
            # O518:EC 在掉矿银行915→4495期间长期零成交。足额银行下
            # 清钉点冷却，直接走已验证的critical/换矿点重钉通道。
            self._o362_repin_cd.pop(UnitID.NEXUS, None)
            self._o363_repin_block_until.pop(UnitID.NEXUS, None)
            _o518_rc = self._o365_repin_nexus(force=True)
            if event_throttle_ok(
                self.ai.time,
                getattr(self, "_o518_repin_log_ts", -9999.0),
                15.0,
            ):
                self._o518_repin_log_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O518:掉矿足额银行critical重钉Nexus"
                        f"(基地={self.ai.townhalls.amount}/峰{self._peak_townhalls},"
                        f"矿={self.ai.minerals:.0f},派工={_o518_rc})"
                    ),
                })
        elif (
            self.ai.townhalls.amount < self._peak_townhalls
            and self.ai.minerals >= 400
            and not _o518_nexus_pending
            and _o557_enemy_supply_credit > _o557_own_army_supply
            and event_throttle_ok(
                self.ai.time,
                getattr(self, "_o557_repin_hold_log_ts", -9999.0),
                30.0,
            )
        ):
            self._o557_repin_hold_log_ts = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O557:敌军优势期暂停critical重扩"
                    f"(我军={_o557_own_army_supply:.0f},"
                    f"敌军信用={_o557_enemy_supply_credit:.0f},"
                    f"矿={self.ai.minerals:.0f})"
                ),
            })
        # 首扩规则只针对从未拥有过二矿的航母流；单位标签累计出厂数，阵亡不回退。
        _carrier_tags = getattr(self, "_first_expand_carrier_tags", set())
        _carrier_tags.update(u.tag for u in self.ai.units(UnitID.CARRIER).ready)
        self._first_expand_carrier_tags = _carrier_tags
        _carrier_first_expand = (
            self._flow.name == "carrier"
            and self.ai.townhalls.amount == 1
            and self._peak_townhalls <= 1
        )
        _carrier_first_expand_ready = carrier_first_expand_ready(
            carriers_completed=len(_carrier_tags),
            carriers_pending=cy_unit_pending(self.ai, UnitID.CARRIER),
            minerals=self.ai.minerals,
            nexus_cost=self.ai.calculate_cost(UnitID.NEXUS).minerals,
        )
        _target_bases = self._flow.auto_expand.max_bases if (
            self._flow.auto_expand and self._flow.auto_expand.max_bases
        ) else None
        _o381_reason = nexus_priority_fund_active(
            self.ai.time,
            self.ai.townhalls.amount,
            self._peak_townhalls,
            _target_bases,
            # O401/O493:对局特化启动线由纯函数统一决策。
            first_expand_arm_at=nexus_first_expand_fund_at(
                self._opp_race, self._ai_build
            ),
        )
        if _carrier_first_expand and _o381_reason == "first_expand":
            _o381_reason = None
        if (
            _o381_reason == "lost_base"
            and (
                terran_pressure_rebuild_fund_bypassed(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    current_bases=self.ai.townhalls.amount,
                    fleet_onfield=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        )
                    ),
                )
                or zerg_macro_rebuild_fund_bypassed(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    current_bases=self.ai.townhalls.amount,
                    fleet_onfield=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        )
                    ),
                )
            )
        ):
            _o381_reason = None
        self._o381_nexus_fund_active = _o381_reason is not None
        if _o381_reason != self._o381_nexus_fund_reason:
            if _o381_reason is not None:
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O382:首扩220s硬基金启动(270s前Nexus必须落地)"
                        if _o381_reason == "first_expand"
                        else (
                            f"O381:分矿损失基地恢复基金启动"
                            f"(峰值{self._peak_townhalls},现{self.ai.townhalls.amount})"
                        )
                    ),
                })
            elif self._o381_nexus_fund_reason is not None:
                if self._o381_nexus_fund_reason == "lost_base":
                    self._o383_post_rebuild_until = self.ai.time + 120.0
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O383:Nexus恢复成交,开启120s产能重建窗"
                        if self._o381_nexus_fund_reason == "lost_base"
                        else "O381:Nexus实体出现,基地基金成交恢复运营"
                    ),
                })
            self._o381_nexus_fund_reason = _o381_reason

        # O382-①(o381a g1 局终尸检):基金虽在 250.0s 启动，ares 的
        # BuildOrderRunner 却在 ProductionManager 之外继续执行到 312s，
        # 依次花钱下叉/探机/水晶/BY/SG，Nexus 被拖到 368.2s。基金
        # 启动即截断剩余 opener；set_build_completed 同时释放持久建造工，
        # 未完成的核心科技待 Nexus 成交后由常态生产层补齐。
        _o382_bor = getattr(self.ai, "build_order_runner", None)
        if (
            _o382_bor is not None
            and nexus_fund_should_cut_build_runner(
                self._o381_nexus_fund_active,
                _o382_bor.build_completed,
            )
        ):
            _o382_step = getattr(_o382_bor, "build_step", -1)
            _o382_bor.set_build_completed()
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O382:基地基金截断开局runner(停在step#{_o382_step})",
            })

        # O132-③:炮塔峰值 latch(每帧)——兵营链各闸吃峰值不吃实时值,
        # 塔被 wave 拆掉不再反锁 GW 链(见 __init__ 台账注释)
        self._cannons_peak = max(
            self._cannons_peak,
            len(self.manager_mediator.get_own_structures_dict[UnitID.PHOTONCANNON])
            + self.manager_mediator.get_building_counter[UnitID.PHOTONCANNON],
        )
        self._cannons_ready_peak = max(
            self._cannons_ready_peak,
            sum(
                1 for s in self.ai.structures.ready
                if s.type_id == UnitID.PHOTONCANNON
            ),
        )

        # O166/O167/O168: 8 农民开局 carrier 前期资源极紧，避免水晶/塔/追加产能/
        # 二气把 CYBERNETICCORE/STARGATE/FLEETBEACON/NEXUS 的钱吃光。
        # 只在「非 rush 证实、无威胁、单矿早期」生效；unknown verdict 的保守
        # rush_active 不应关闭本闸，否则 Forge 仍会拖慢科技链。
        # O182(o181c-vh-zerg-timing game_01 实证):把 FleetBeacon 移出 early_core
        # 清单。原清单要求 cyber/stargate/FB 全部 pending 才让开矿，导致二矿被
        # 拖到 FleetBeacon 开始建(≈290s)才能启动，game_01 二矿 361s 才落、经济
        # 被中局波次碾平。只守 cyber+stargate 可让二矿在 first_expand_at(210s)
        # 正常启动，FB 资金仍由 _expand_holding + _fb_truly_missing/_fb_waiting 保护。
        _early_core_missing = (
            self._flow.name == "carrier"
            and self.ai.time < 300.0
            and self.ai.townhalls.amount < 2
            and not self._rush_confirmed
            and not self._threat_active
            and any(
                _sid in self._flow.core_structure_ids()
                and not self._structure_present_or_pending(_sid)
                for _sid in (UnitID.CYBERNETICSCORE, UnitID.STARGATE)
            )
        )
        # O166: 有农民已派去造 Nexus 但钱不够 → 把余钱锁给 Nexus，别让其他建筑插队。
        _nexus_waiting = False
        if self.ai.minerals < self.ai.calculate_cost(UnitID.NEXUS).minerals:
            for _info in self.manager_mediator.get_building_tracker_dict.values():
                if _info.get(TRACKER_ID) == UnitID.NEXUS:
                    _nexus_waiting = True
                    break
        self._early_core_missing = _early_core_missing
        self._nexus_waiting = _nexus_waiting

        # can_afford 守卫：钱够才派农民去造 pylon，否则农民走过去干等不采矿（idle bug 根因）。
        # O166: 前期核心科技/二矿未落时，这根额外水晶会让 CYBERNETICCORE/NEXUS 资金窗被挤掉，先忍一忍。
        if (
            not self._built_extra_production_pylon
            and self.ai.can_afford(UnitID.PYLON)
            and not _early_core_missing
            and not _nexus_waiting
            and (
                not self._o381_nexus_fund_active
                or self.ai.supply_left < 0
            )
        ):
            self.ai.register_behavior(
                BuildStructure(self.ai.start_location, UnitID.PYLON)
            )
            self._built_extra_production_pylon = True

        # use ares-sc2 macro behaviors for building pylons and units
        macro_plan: MacroPlan = MacroPlan()
        # O15:基地清零 → 一切开销让位重建 Nexus(没经济一切免谈)。截断 = 不注册
        # 研究/出兵,只留 AutoSupply;命保防御(ProtossStaticDefence,无基地时自然 no-op)。
        # O156-③(o155-vh-zerg-power game_01 实证):基地清零后存款 30、5 工人、
        # 矿脉虽在但无收入口，重建 Nexus 数学死局;O126 仍暂停出兵 250s 空转。
        # 加可行性门：存款 <400 且 0 基地时不再停产攒钱，把余钱/人口变成最后抵抗。
        _rebuild_nexus = nexus_rebuild_active(self.ai.townhalls.amount) and nexus_rebuild_viable(
            workers=self.ai.workers.amount,
            minerals_left=self.ai.mineral_field.amount,
            bank=self.ai.minerals,
        )
        # E3k:动态开矿触发判定(算一次,EC 注册/攒钱预留共用);rush 内建门,重建优先。
        _nexus_recovery_preposition_ok = nexus_recovery_preposition_allowed(
            workers=self.ai.supply_workers,
            minerals=self.ai.minerals,
        )
        _o576_worker_recovery = (
            self.ai.time >= 700.0
            and economic_collapse_worker_recovery_priority(
                current_bases=self.ai.townhalls.amount,
                workers=self.ai.supply_workers,
                minerals=self.ai.minerals,
            )
        )
        if _o576_worker_recovery != getattr(
            self, "_o576_worker_recovery_active", False
        ):
            self._o576_worker_recovery_active = _o576_worker_recovery
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O576:单矿低农恢复穿过航母基金"
                    f"({'启动' if _o576_worker_recovery else '解除'},"
                    f"农={self.ai.supply_workers},矿={self.ai.minerals:.0f})"
                ),
            })
        _want_expand = (
            self._want_dynamic_expand()
            if not _rebuild_nexus and _nexus_recovery_preposition_ok
            else False
        )
        if self._o381_nexus_fund_active and _nexus_recovery_preposition_ok:
            # 首扩硬截止/分矿恢复不再受 early_core、rush、fleet 或 threat
            # 动态闸否决；生存防御仍由既有 critical 通道并行。
            _want_expand = True
        if _carrier_first_expand and not _rebuild_nexus:
            # 一旦满足条件即可启动；未满足时也不为首扩预留资金。
            _want_expand = _carrier_first_expand_ready
        # O51(o49/o50 连败实证):预走位等钱的 Nexus(building_tracker 里 pending)
        # 让 should_expand_dynamic 因 nexus_pending 翻 false → 预留/停塔/停科技闸
        # 全开,银行在 250-400 振荡被塔/科技/兵吃干,等钱的 Nexus 永远开不了工。
        # O54(o53 game_01 实证):闸门带「买不起」条款也会翻板 —— 银行一跨 400
        # 持有期翻 false,塔(150)抢在 pending Nexus 付款前吃银行,科技链在反复
        # 翻板中饿死(t=273 无控制核心)。持有期 = 想开矿 或 Nexus 在建(含未付款),
        # 不问银行;期间塔(O50 闸)/科技链(O43)/追加产能/研究/出兵全部让位。
        # (取代 E3k 的 _expansion_reserve —— 它只看「想开矿且买不起」,漏了 pending 窗口)
        # O156-②(o155-vh-zerg-power game_02 实证):预走位但还没开工的 Nexus
        # 也未被计入 holding，塔链持续注册、Nexus 工人在目标点干等 800s+。
        _expand_holding = (
            _want_expand
            or self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0
            or self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
            or self._o381_nexus_fund_active
        )
        # O307-③(o306c game_05 实证):holding 死锁自愈 —— Nexus 预走位等钱
        # 90s+ 未开工(game_05 持了 326s),科技链/塔/研究全冻结,气烂 1300
        # 两波滚死。超时且仍买不起 → 撤销预走位派工(镜像 assimilator 反卡死),
        # 解锁 45s 让科技链/产线恢复,冷却后动态开矿自然重评。
        if _expand_holding:
            self._expand_holding_since = self._expand_holding_since or self.ai.time
        else:
            self._expand_holding_since = None
        if not (
            self._o381_nexus_fund_active
            or self._o381_healthy_expand_active
        ) and expand_holding_should_abort(
            self.ai.time - (self._expand_holding_since or self.ai.time),
            self.ai.not_started_but_in_building_tracker(UnitID.NEXUS),
            self.ai.can_afford(UnitID.NEXUS),
        ):
            # O336-①(o335a game_02 实证):ZT 首扩只解锁不撤销 —— 等钱
            # 多半是首波 rush 防御开销挤的,撤销重派 = 工人再走 20s +
            # 资金窗重算(281/457s 二连撤销 → 落成 578s vs 胜局
            # 212-233s);派工保留,仅释放 holding 30s 让科技链恢复
            # (o306c 的科技冻结死因不回潮)。
            # O365-③a(o364b g1 实证):hold 分支的 timing 门改 zerg 全
            # build —— 旧门下 rush 局回退旧 O307 撤销路径,二矿裸建
            # 69s 被拆;首扩只解锁不撤销对 rush/power 同样成立。
            _o336_keep = holding_abort_keep_first_expand(
                self._opp_race == "zerg",
                self.ai.townhalls.amount,
            )
            if not _o336_keep:
                _tracker = self.manager_mediator.get_building_tracker_dict
                for _tag, _info in list(_tracker.items()):
                    if _info[TRACKER_ID] == UnitID.NEXUS:
                        self.manager_mediator.get_building_counter[UnitID.NEXUS] -= 1
                        _tracker.pop(_tag)
                # O363-②b(o362b g2 实证):撤派工后 60s 防夺回封锁 ——
                # g2 撤派工 4 次(255/317/393/460s),每次 30s 冷却一过
                # 被同一钉点夺回,开矿钉点等钱 290s、二矿拖到 498s;
                # 封锁期内 _dispatch_structure 拒 NEXUS 重钉(pin_fuse_cd),
                # 资金/科技链真正解锁一轮。
                self._o363_repin_block_until[UnitID.NEXUS] = self.ai.time + 60.0
                # O363-②a:撤派工同步销累计台账(下一轮重钉重计等钱)
                self._o363_pin_since.pop(UnitID.NEXUS, None)
                self._expand_holding_since = None
                self._expand_abort_until = self.ai.time + 30.0  # O309-③:45→30
                _expand_holding = False
            else:
                # O364-①(o363a g3 直接死因):方向反转 —— 旧「解锁科技链
                # 30s」实证是科技消费(SG 261s/FB 325s/3 风暴/Robo/
                # Twilight ≈2000+ 矿)把 Nexus 的 400 矿窗永久挤掉
                # (首扩 470s 到死没落成,单矿 31 农,752s 被 54-supply
                # 波破主基)。改为:派工与 holding 都保留(科技链持续
                # 让位),luxury 钉点族 hold 45s(_o364_nexus_fund_hold
                # 闸 SG2+/FB/风暴/航母/Robo 各钉点),Nexus 钉点独占
                # 资金窗;成交(开工)/45s 超时/threat 豁免放行,防死锁。
                self._expand_holding_since = None
                self._o364_nexus_fund_hold_until = self.ai.time + 45.0
                self._o364_nexus_hold_armed = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O364:首扩等钱>60s,luxury钉点hold45s,Nexus独占资金窗"
                    if _o336_keep
                    else "O307:开矿持有>60s未开工,撤销派工解锁科技链(冷却30s)"
                ),
            })
        elif self.ai.time < getattr(self, "_expand_abort_until", 0.0):
            _expand_holding = False
        # O364-①:成交边沿簿记 —— Nexus 开工(tracker 无 NEXUS 条目)
        # 即放行资金窗(45s 超时在 nexus_fund_hold_active 内判)。
        # O365-③c(o364a g3 假成交实证):成交改双条件 —— tracker 真空
        # + Nexus 实体实证(townhalls ≥2,含在建)。hold 期内保险丝
        # pop/静默回收条目只满足前者:不判成交,重回 hold 45s 一次
        # (_o364_pop_rehold 边沿簿记,防每帧续杯把超时死锁保护续没)
        # 并重派工。
        _nx_pending = self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)
        if self._o364_pop_rehold and _nx_pending > 0:
            self._o364_pop_rehold = False  # 重钉已挂出,恢复正常 hold 流程
        if self._o364_nexus_hold_armed and _nx_pending == 0:
            if nexus_deal_confirmed(_nx_pending, self.ai.townhalls.amount):
                self._o364_nexus_hold_armed = False
                self._o370_nexus_loop = 0  # O370-②b:成交即清零循环计数
                # O365-③b:报成交后 T+15s 校验 placement(防假成交)
                self._o364_deal_verify_at = self.ai.time + 15.0
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O364:Nexus开工成交,luxury钉点放行",
                })
            elif not self._o364_pop_rehold:
                self._o364_pop_rehold = True
                self._o364_nexus_fund_hold_until = self.ai.time + 45.0
                # O370-②b(o369a g3 实证):消失→重钉循环计数 —— g3
                # 的 4 hold+3 fuse+8 次消失死循环(9 分钟无二矿,
                # 全程单矿):条目是 O362 保险丝 pop 的(等钱 >60s
                # 强制释放,30s 重钉冷却构成空转)。超 3 轮强制
                # critical 直钉(EC 通道 max_on_route=99+清保险丝
                # 重钉冷却),「消失→重钉」60s 内收敛。
                self._o370_nexus_loop += 1
                _o370_forced = nexus_repin_loop_forced(self._o370_nexus_loop)
                if _o370_forced:
                    self._o362_repin_cd.pop(UnitID.NEXUS, None)
                    self._o363_repin_block_until.pop(UnitID.NEXUS, None)
                _rc = self._o365_repin_nexus(force=_o370_forced)
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O365:Nexus条目消失无实体(非成交),重回hold+"
                        f"重派工(派工={_rc},循环{self._o370_nexus_loop}轮"
                        f"{'强制直钉' if _o370_forced else ''})"
                    ),
                })
            else:
                # 持续重派工:pop 边沿的首次尝试多半撞上保险丝 30s
                # 冷却(pin_fuse_cd),不补每帧重试 = o364a g3 的
                # 「成交后 bases 全程=1」复现;冷却过后自然挂出,
                # tracker 有条目后 _o364_pop_rehold 在上方清除。
                # O370-②b:循环 >3 轮持续走强制直钉(60s 内收敛)。
                _o370_forced2 = nexus_repin_loop_forced(self._o370_nexus_loop)
                if _o370_forced2:
                    self._o362_repin_cd.pop(UnitID.NEXUS, None)
                    self._o363_repin_block_until.pop(UnitID.NEXUS, None)
                self._o365_repin_nexus(force=_o370_forced2)
        # O365-③b(o364a g3 实证):成交 T+15s placement 校验 ——
        # o364a g3 报成交后 bases 全程=1(358.3/418.4s O340 仍诊断
        # 首扩未开工)。校验失败 → 撤销成交、重回 hold 并重派工。
        if nexus_deal_verify_failed(
            self.ai.time, self._o364_deal_verify_at, self.ai.townhalls.amount
        ):
            self._o364_deal_verify_at = 0.0
            self._o364_nexus_hold_armed = True
            self._o364_nexus_fund_hold_until = self.ai.time + 45.0
            # O374-③c(o373b g3 尸检):成交校验失败路径并入循环计数
            # —— 成交(含在建口径)即清 _o370_nexus_loop(上方成交
            # 分支),在建 Nexus 被拆/取消走本路径重钉,旧代码不计数
            # 不强制,max_rounds=1 在本路径永不生效(计数被成交清零);
            # 与「条目消失」分支同计数同强制直钉。
            self._o370_nexus_loop += 1
            _o370_forced3 = nexus_repin_loop_forced(self._o370_nexus_loop)
            if _o370_forced3:
                self._o362_repin_cd.pop(UnitID.NEXUS, None)
                self._o363_repin_block_until.pop(UnitID.NEXUS, None)
            _rc = self._o365_repin_nexus(force=_o370_forced3)
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O365:成交T+15s校验失败(仍无Nexus实体),"
                    f"撤销成交重回hold+重派工(派工={_rc},"
                    f"循环{self._o370_nexus_loop}轮"
                    f"{'强制直钉' if _o370_forced3 else ''})"
                ),
            })
        elif self._o364_deal_verify_at > 0.0 and self.ai.townhalls.amount >= 2:
            self._o364_deal_verify_at = 0.0  # 校验通过销账
        # O365-⑤a(o364a g2 实证):BY 芯核兜底 watchdog —— g2 全场无
        # BY(build yml ~474s 跑完即无后继,Timing lane 更上游断链,
        # O245 建台失败 ×12 只是下游症状)。t>150s(O370-④a:180→150,
        # o369a Timing 三局 BY 156.7/192.9/245.1 全超标实证)且无实体
        # 无在途 → 最高优先 critical 钉点:驻点等钱(资金走低时天然
        # 最优先,不发明新预留),no_placement 由 _dispatch_pin_reanchor
        # 的 O357 死槽换锚处理;30s 节流打事件。
        # O370-④b(o369b g2/g3 双 BY 白扔 100+ 矿实证):防重 ——
        # opening runner 后续步仍排着 core(runner 会自己建,bot
        # 钉点重复一座)时跳过;runner 步卡死(O324 看门狗,bot 层
        # 接管)则放行兜底。
        _o370_bor = getattr(self.ai, "build_order_runner", None)
        _o370_runner_core_ahead = build_runner_owns_unique_core(
            runner_present=_o370_bor is not None,
            build_completed=(
                _o370_bor.build_completed if _o370_bor is not None else True
            ),
            runner_stalled=getattr(self, "_o324_runner_stalled", False),
        )
        if not self._o381_nexus_fund_active and cyber_core_watchdog(
            self.ai.time,
            self._structure_present_or_pending(UnitID.CYBERNETICSCORE),
        ) and cyber_core_build_allowed(
            self._structure_present_or_pending(UnitID.CYBERNETICSCORE),
            _o370_runner_core_ahead,
        ):
            # O371-⑤(o370a g3 实证):watchdog no_placement 改序 ——
            # g3 的 211s no_placement 卡在不换锚死等(O370-④a 阈值
            # ≥1 让首次失败即走默认槽,O357 换锚重选被短路,默认槽
            # 同样是 solver 黑格时永循环)。fallback_threshold=2:
            # 首次 no_placement 立即走 O357 换锚重选(派工每帧在跑,
            # 不等任何节流);watchdog 侧连续 2 次 no_placement(换锚
            # 无候选/黑名单不涨时 streak 兜底)再走 O369-④ 默认
            # placement 回退(cyber_core_np_default_fallback)。
            _cy_rc = self._dispatch_pin_reanchor(
                UnitID.CYBERNETICSCORE, self.ai.start_location,
                fallback_threshold=2,
            )
            if _cy_rc == "no_placement":
                self._o371_cyber_np_streak += 1
                if cyber_core_np_default_fallback(self._o371_cyber_np_streak):
                    _cy_rc2 = self._dispatch_structure(
                        UnitID.CYBERNETICSCORE, self.ai.start_location,
                        critical=True,
                    )
                    _cy_rc = f"{_cy_rc}+O371默认回退:{_cy_rc2}"
            else:
                self._o371_cyber_np_streak = 0
            if event_throttle_ok(self.ai.time, self._o365_cyber_wd_ts):
                self._o365_cyber_wd_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O365:BY芯核watchdog钉点(派工={_cy_rc})",
                })
        # O323-③(o321b game_01 实证):分矿落成即钉 1 塔(critical,驻点等钱)
        # —— 分矿塔常态靠 F2 余钱,落成后裸奔 30-100s 被波收(490s 落成
        # 506s 失守)。落成交接棒:先 1 塔保命,F2 后续按目标补齐。
        # O337-①(o336a game_01 实证):一次性 latch 改持续守卫 ——
        # O334-④ 后 Nexus 开工飞快(~190s),旧触发在「开工」帧即走
        # (townhalls 含在建),forge 未就绪 → tech_not_ready 一次性
        # 哑火,分矿零塔被 302s 波 26 supply 推平(507s 速败,E6「敌4
        # 地面,无塔」三连实证)。改为持续守卫:任意非主基基地 12 格内
        # 就绪塔 <2 → 先补电(不要 forge),forge 就绪即钉塔(30s 节流);
        # 覆盖开工快/落成慢/塔被拆补建全部形态。
        # O363-①(o362a/o362b 尸检):新矿落地即配塔,三处修补 ——
        # ① 旧循环钉完第一个分矿即 break + 30s 节流是全局单簿记,
        #    3/4 矿整局没人管(o362b g3 四矿 522s target=0 被连抄三次,
        #    累计撤 69 农人次);改 per-base 节流(_o363_base_def_last)
        #    并遍历全部非主基基地;
        # ② 电池同钉(cyber 就绪且 12 格内 0 电池)—— 单塔无奶 = 一次性
        #    防御(O256-③ 双电池奶塔存活×3 实证);
        # ③ 判据抽纯函数 new_base_defense_pins;通道仍是 fb_fund 同款
        #    critical 钉点(无视资金守卫,threat 时天然优先)。
        # O364-②(o363b 三局一致 + o363a g1 实证):配塔提前到「Nexus
        # 开工」并发 —— ① lane 闸 timing → timing+rush:旧闸下 Rush
        # lane 本守卫从不运行,新矿塔靠 F2 余钱,落成时才开始攒 350
        # 矿(2 塔+1 电池),落成后 +68-71s 塔才在途,验收线 60s
        # 稳定差一口气;townhalls 含在建(ares main.py:691),本循环
        # 的触发帧即「开工」,开工即发钉点,落成时塔已在途/已落成;
        # ② 在建 Nexus 的首座塔豁免 FB 基金窗(new_base_cannon_
        # fb_fund_exempt,o363a g1 塔被基金窗压到落成后 272s 实证),
        # 资金紧张也至少 1 塔走 critical。
        _th_now = self.ai.townhalls.amount
        # O377-⑥(o376b g1 尸检):塔需求登记(forge 重建保底的空转
        # 口径,就绪+在途 <2,与 new_base_defense_pins 同口径)。
        _o377_tower_demand = False
        # O383-④:基金窗每帧重算。新矿验收是90s内首塔，旧 45s
        # 会在塔仍等钱时提前释放产兵/升级，并再冷却30s，把
        # o382c 二矿首塔拖到398s（Nexus 270s）。改为90s窗+15s冷却。
        # 永久标成完成；首塔实体/在途才是真成交。
        self._o380_cannon_fund_active = False
        if (
            self._o380_cannon_fund_key is not None
            and cannon_fund_nonmoney_release_due(
                self.ai.time - self._o380_cannon_fund_since,
                self.ai.can_afford(UnitID.PHOTONCANNON),
                (
                    self.ai.not_started_but_in_building_tracker(UnitID.PHOTONCANNON)
                    + self.manager_mediator.get_building_counter[UnitID.PHOTONCANNON]
                )
                > 0,
            )
        ):
            _nonmoney_key = self._o380_cannon_fund_key
            # O385-①(o385a g1):释放基金后若不认账失败，15s后
            # 仍从同一扇形锚点重试，二矿首塔仍拖到~394s。
            # 非资金失败直接累计该基地锚点重试次数，达3次后
            # O379 链跳扇形走水晶环带 fallback。
            self._o364_anchor_attempts[_nonmoney_key] = (
                self._o364_anchor_attempts.get(_nonmoney_key, 0) + 1
            )
            # O504:同一非资金故障从第3次起15→45→75→105→120s退避。
            # O504 对(130,50)在553-2461s刷了40+轮15s基金/15s重试，
            # 反复冻结全局开销却无法修 placement/power 根因。
            self._o505_cannon_nonmoney_failures[_nonmoney_key] = (
                self._o505_cannon_nonmoney_failures.get(_nonmoney_key, 0) + 1
            )
            _retry_delay = cannon_fund_nonmoney_retry_delay(
                self._o505_cannon_nonmoney_failures[_nonmoney_key]
            )
            self._o380_cannon_fund_retry_after[_nonmoney_key] = (
                self.ai.time + _retry_delay
            )
            self._o380_cannon_fund_key = None
            self._o380_cannon_fund_since = 0.0
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O384:新矿首塔非资金失败({_nonmoney_key}),"
                    f"释放全局基金并{_retry_delay:.0f}s后重试"
                ),
            })
        if (
            self._o380_cannon_fund_key is not None
            and self.ai.time >= self._o380_cannon_fund_until
        ):
            _expired_key = self._o380_cannon_fund_key
            self._o380_cannon_fund_retry_after[_expired_key] = self.ai.time + 15.0
            self._o380_cannon_fund_key = None
            self._o380_cannon_fund_since = 0.0
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O383:新矿首塔基金窗90s超时({_expired_key}),15s后重试",
            })
        # O371-①a(o370b Terran Power 0/3 尸检):守卫块去 zerg 门 ——
        # o370b 三局三矿落成后裸奔 60-80s 被 ~495-510s 首波(25-30
        # supply M&M+坦克)准点收走(O337/O363 事件全 0)。terran 全
        # build 生效;zerg timing/rush 经 expansion_defense_guard_active
        # 返回值与原门完全一致,分支内部逻辑一行未动 = zerg 行为不变。
        _frontline_profile = self._zerg_macro_frontline_profile()
        _frontline_deficit_active = bool(
            _frontline_profile is not None
            and frontline_static_deficit_active(
                cannons_placed=_frontline_profile[6],
                batteries_placed=_frontline_profile[7],
                cannon_target=_frontline_profile[4],
                battery_target=_frontline_profile[5],
            )
        )
        if (
            expansion_defense_guard_active(self._opp_race, self._ai_build)
            and not self._terminal_cleanup_production_active()
            and (
                _frontline_deficit_active
                or not zerg_macro_voidray_rebuild_blocks_spending(
                    self._o508_voidray_rebuild_fund_active,
                    "static",
                    minerals=self.ai.minerals,
                    mineral_cost=150.0,
                    reserve=self._voidray_rebuild_mineral_reserve(),
                )
            )
            and (
                _frontline_deficit_active
                or not zerg_macro_primary_rebuild_blocks_spending(
                    self._o523_primary_rebuild_fund_active, "static"
                )
            )
        ):
            for _exp_th in self.ai.townhalls:
                if _exp_th.position.distance_to(self.ai.start_location) <= 5.0:
                    continue
                # O373-②c(o372b g1 实测):Nexus 落成台账前移登记 ——
                # 原登记在 update 尾部 FB 段,受段内闸门影响告警 age
                # 晚起算 68s;本循环首帧见到就绪 Nexus 即记,④c 告警
                # age 从真·落成起算。
                if _exp_th.is_ready:
                    self._nexus_ready_at.setdefault(
                        (
                            round(_exp_th.position.x),
                            round(_exp_th.position.y),
                        ),
                        self.ai.time,
                    )
                _bk = (round(_exp_th.position.x), round(_exp_th.position.y))
                _exp_defense_weight = self._mining_defense_weight_at(
                    _exp_th.position, include_unready_bases=True
                )
                # O543:采空/无矿分基地防御价值为0；不再为它启动首塔基金、
                # 补电、塔或电池链。主基不在本循环，生产区防御语义不变。
                if (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                    and _exp_defense_weight <= 0.0
                ):
                    if self._o380_cannon_fund_key == _bk:
                        self._o380_cannon_fund_key = None
                        self._o380_cannon_fund_since = 0.0
                        self._o380_cannon_fund_active = False
                    continue
                # O440:局部首塔判据同全局硬账，未就绪炮塔也是实体。
                # 旧ready口径让首塔建造期反复判“零塔”并重复占保命席。
                _cn_near = sum(
                    1
                    for s in self.ai.structures
                    if s.type_id == UnitID.PHOTONCANNON
                    and s.position.distance_to(_exp_th.position) < 12
                )
                _cn_if = self._in_flight_near(
                    UnitID.PHOTONCANNON, _exp_th.position
                )
                if not frontline_static_base_allowed(
                    frontline_deficit_active=_frontline_deficit_active,
                    is_frontline=(
                        _frontline_profile is not None
                        and _bk == _frontline_profile[1]
                    ),
                    zero_cannon_survival=(_cn_near + _cn_if == 0),
                ):
                    continue
                _local_cannon_target = (
                    weighted_expansion_cannon_floor(
                        defense_weight=_exp_defense_weight,
                    )
                    if (
                        self._opp_race == "zerg"
                        and self._ai_build == "macro"
                    )
                    else 2
                )
                _local_battery_target = 1
                _frontline_exempt = bool(
                    _frontline_profile is not None
                    and _bk == _frontline_profile[1]
                    and _frontline_profile[4] > 0
                )
                if _frontline_exempt:
                    _local_cannon_target = max(
                        _local_cannon_target, _frontline_profile[4]
                    )
                    _local_battery_target = max(
                        _local_battery_target, _frontline_profile[5]
                    )
                if self._flow.name == "carrier":
                    _local_battery_target = min(_local_battery_target, 1)
                _batt_near = sum(
                    1
                    for s in self.ai.structures
                    if s.type_id == UnitID.SHIELDBATTERY
                    and s.position.distance_to(_exp_th.position) < 12
                )
                _batt_if = self._in_flight_near(
                    UnitID.SHIELDBATTERY, _exp_th.position
                )
                if _frontline_exempt:
                    # O571/O576:前沿派工/在途/落地/扩张门共用17格有效环。
                    # 普通分矿加权地板仍用12格，不扩散口径。
                    _cn_near = _frontline_profile[6]
                    _cn_if = max(
                        0, _frontline_profile[2] - _frontline_profile[6]
                    )
                    _batt_near = _frontline_profile[7]
                    _batt_if = max(
                        0, _frontline_profile[3] - _frontline_profile[7]
                    )
                if new_base_cannon_fund_rearm_needed(
                    _bk in self._o380_cannon_funded_bases, _cn_near
                ):
                    self._o380_cannon_funded_bases.discard(_bk)
                _pylon_survival_exempt = new_base_defense_pylon_survival_ok(
                    _cn_near, _cn_if
                )
                if (
                    _cn_near >= _local_cannon_target
                    and _batt_near + _batt_if >= _local_battery_target
                ):
                    continue
                # O377-⑥:塔需求在节流前登记 —— 被 30s 节流跳过的
                # 基地也算需求(forge 保底看全局 tech_not_ready 空转,
                # 与单基地钉点节流无关)。
                if _cn_near + _cn_if < _local_cannon_target:
                    _o377_tower_demand = True
                # O363-①:per-base 节流(原全局 _o323_cannon_last 被首矿
                # 吃掉后其余基地排队整局)
                _bk = (round(_exp_th.position.x), round(_exp_th.position.y))
                if (
                    self.ai.time - self._o363_base_def_last.get(_bk, -9999.0)
                    <= frontline_static_dispatch_interval(
                        frontline_deficit_active=(
                            _frontline_deficit_active
                            and _frontline_profile is not None
                            and _bk == _frontline_profile[1]
                        )
                    )
                ):
                    continue
                # O339-③(o338a game_01 实证):补电判据加「带电槽=0」——
                # 旧口径只看有无就绪水晶;水晶在但 2x2 带电槽被塔/电池/
                # 墙建筑占满(512-843s no_placement 常驻)时不补,塔阵
                # 永远铺不开。口径同 O296-③ 主基(_slot_counts_at)。
                # O345-①(o344 全 6 局实证):补电/钉塔的 taken 判据从全局
                # 改局部 —— _dispatch_structure 的 taken 是全图同型计数,
                # 别处在途水晶(前线走位水晶可飞 100s+)把分矿补电恒挡在
                # taken(132-800s 全 6 局),分矿无电 → forge/塔全
                # no_placement → E6「无塔」抄矿四连败。目标点 15 格内
                # 无在途/在建水晶即放行(max_on_route=99 绕过全局计数)。
                _exp_pyl_ok = any(
                    s.type_id == UnitID.PYLON and s.is_ready
                    and s.position.distance_to(_exp_th.position) < 12
                    for s in self.ai.structures
                )
                if (
                    not _exp_pyl_ok
                    or self._slot_counts_at(
                        _exp_th.position, BuildingSize.TWO_BY_TWO
                    )[0] == 0
                ) and self._in_flight_near(
                    UnitID.PYLON, _exp_th.position
                ) == 0:
                    # O344-③(o343 多局实证):分矿补电 rc 可见化 —— 守卫
                    # 塔 no_placement 常驻(600s+)时补电水晶的成败
                    # 不可读;结果变化即记 + 30s 节流。
                    _prc = self._dispatch_structure(
                        UnitID.PYLON, _exp_th.position,
                        closest_to=_exp_th.position, needs_power=False,
                        critical=True, max_on_route=99,
                        survival_exempt=(
                            _pylon_survival_exempt or _frontline_exempt
                        ),
                    )
                    if _prc != "dispatched" and (
                        _prc != getattr(self, "_o344_pyl_rc", None)
                        or self.ai.time - getattr(self, "_o344_pyl_ts", 0.0) > 30.0
                    ):
                        self._o344_pyl_ts = self.ai.time
                        # O346-②:失败事件带三池余量(下轮尸检直接读
                        # no_worker 是 GATHERING 抽干还是 E6/停气锁池)
                        self.ai._events.append({
                            "t": round(self.ai.time, 1),
                            "msg": (
                                f"O344:分矿补电失败={_prc}(共{_th_now}基地,"
                                f"采集池={len(self.manager_mediator.get_unit_role_dict.get(UnitRole.GATHERING, set()))},"
                                f"停气池={len(self._gas_stopped_tags)},"
                                f"E6池={len(self.manager_mediator.get_unit_role_dict.get(UnitRole.CONTROL_GROUP_ONE, set()))})"
                            ),
                        })
                    self._o344_pyl_rc = _prc
                # O380-③(o379 六局尸检):首塔瓶颈是等 150 矿而非锚点。
                # Nexus 实体一出现(含在建)即开 45s 窄域基金窗；本帧下方
                # 仍走既有 critical 钉塔，后续探机/研究/产兵/科技/扩产
                # 让位，直到首塔在途或窗口超时。
                if (
                    self._o380_cannon_fund_key == _bk
                    and new_base_cannon_fund_fulfilled(_cn_near)
                ):
                    self._o380_cannon_funded_bases.add(_bk)
                    self._o380_cannon_fund_key = None
                    self._o380_cannon_fund_since = 0.0
                    self._o505_cannon_nonmoney_failures.pop(_bk, None)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"O380:新矿首塔基金成交({_bk}),塔已在途/就绪",
                    })
                if (
                    new_base_cannon_fund_needed(True, _cn_near, _cn_if)
                    and _bk not in self._o380_cannon_funded_bases
                    and self._o380_cannon_fund_key is None
                    and self.ai.time
                    >= self._o380_cannon_fund_retry_after.get(_bk, -9999.0)
                ):
                    self._o380_cannon_fund_key = _bk
                    self._o380_cannon_fund_since = self.ai.time
                    self._o380_cannon_fund_until = self.ai.time + 90.0
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"O380:Nexus开工同帧开启首塔150矿基金({_bk})",
                    })
                if self._o380_cannon_fund_key == _bk:
                    self._o380_cannon_fund_active = True
                _pin_cn, _pin_batt = new_base_defense_pins(
                    forge_ready=any(
                        s.is_ready
                        for s in self.manager_mediator.get_own_structures_dict[
                            UnitID.FORGE
                        ]
                    ),
                    cyber_ready=any(
                        s.is_ready
                        for s in self.manager_mediator.get_own_structures_dict[
                            UnitID.CYBERNETICSCORE
                        ]
                    ),
                    cannons_near=_cn_near,
                    cannons_in_flight=_cn_if,
                    batteries_near=_batt_near,
                    batteries_in_flight=_batt_if,
                    cannon_target=_local_cannon_target,
                    battery_target=_local_battery_target,
                )
                # O368-④c/①b:首座保命塔豁免判据先算一次(④c 告警与
                # 下方派工的 survival_exempt 同口径;①b 破产分支暂停
                # 分矿塔时保命塔除外)。
                _surv_exempt = new_base_survival_cannon_ok(
                    _exp_th.is_ready, _cn_near, _cn_if
                )
                _rebalance_exempt = (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                    and weighted_expansion_cannon_deficit(
                        defense_weight=self._expansion_defense_weight_at(
                            _exp_th.position, include_unready_bases=True
                        ),
                        cannons_ready_or_pending=_cn_near + _cn_if,
                    ) > 0
                ) or _frontline_exempt
                # O368-④c(o367 双 lane 尸检):新基地 60s 无塔健康告警
                # —— o367a g3 二矿落成 28s 被拆、o367b g2 二矿 450s
                # 无塔掉落/g3 三矿全程无塔实证;30s 节流只节流言,强钉
                # 走下方既有 critical 通道(_surv_exempt 豁免基金/钳制闸)。
                _nb_age = (
                    self.ai.time - self._nexus_ready_at[_bk]
                    if _bk in self._nexus_ready_at
                    else None
                )
                if new_base_no_cannon_alarm(
                    _nb_age,
                    _cn_near,
                    self._in_flight_near(UnitID.PHOTONCANNON, _exp_th.position),
                ) and event_throttle_ok(
                    self.ai.time, self._o368_alarm_last.get(_bk, -9999.0)
                ):
                    self._o368_alarm_last[_bk] = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O368:新基地{_bk}落成60s无塔,健康告警+强钉"
                            f"(age={_nb_age:.0f}s)"
                        ),
                    })
                # O368-①b:FB 破产分支暂停 O337 分矿塔(首座保命塔除外,
                # _surv_exempt 即保命塔口径)。
                # O369-⑤:塔投资冻结期分矿守卫同样停钉(首座保命塔
                # 豁免;o368b g2 的 25 塔/6 舰队反面教材,钱让给舰队)。
                if (
                    _pin_cn
                    and (
                        not self._fb_bankrupt
                        or _surv_exempt
                        or _frontline_exempt
                    )
                    and (
                        not self._o369_cannon_freeze
                        or _surv_exempt
                        or _frontline_exempt
                    )
                ):
                    self._o363_base_def_last[_bk] = self.ai.time
                    # O345-①:塔钉同病 —— 主基在途塔把分矿塔恒挡 taken,
                    # 目标点局部在途+就绪 <2 才钉(max_on_route=99 绕全局)。
                    # O364-②:在建 Nexus 首座塔豁免 FB 基金窗(开工即发,
                    # 资金紧张也至少 1 塔走 critical)。
                    # O367-⑤a:落成新矿零塔时首座保命塔豁免一切基金/钳制
                    # 闸(new_base_survival_cannon_ok)—— o366 三局 F2
                    # target=0(fb_missing)丢矿共同死因;O364-② 管在建,
                    # 本豁免管落成后,均限首塔。
                    _rc = self._dispatch_structure(
                        UnitID.PHOTONCANNON, _exp_th.position,
                        closest_to=_exp_th.position, critical=True,
                        max_on_route=99,
                        fb_fund_exempt=new_base_cannon_fb_fund_exempt(
                            _exp_th.is_ready, _cn_near, _cn_if
                        ),
                        survival_exempt=(
                            _surv_exempt or _frontline_exempt
                        ),
                        rebalance_exempt=_rebalance_exempt,
                    )
                    # O373-①a(o372a g3 尸检):首塔(survival 豁免)派工
                    # no_placement 连击 —— 让位死锁熔断判据 b(≥3 次判
                    # 首塔链路坏死,见 latch 段 fb_yield_deadlock_fuse);
                    # dispatched 即清零。
                    if _surv_exempt:
                        if _rc == "no_placement":
                            self._o373_cannon_np_streak += 1
                        elif _rc == "dispatched":
                            self._o373_cannon_np_streak = 0
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"O337:分矿塔持续守卫(共{_th_now}基地,派工={_rc})",
                    })
                    # O377-⑤(o376a 尸检):供电预检滞留簿记 —— 「带电余
                    # =0→先钉水晶」返回 power_precheck 后旧版直接丢弃
                    # (不进下方重试链),水晶在途/贴槽资金门卡住时塔
                    # 落点永不再试,重建/新矿裸奔 150-400s(g1 二矿、
                    # g3 三矿丢基地实证)。滞留 ≥30s 视同 no_placement
                    # 进 O364/O365 手工锚点重试链(O357 换锚同教义);
                    # 其它结果(dispatched/taken 等)销账。
                    if _rc == "power_precheck":
                        self._o377_precheck_since.setdefault(_bk, self.ai.time)
                    else:
                        self._o377_precheck_since.pop(_bk, None)
                    # O364-⑤a(o363a g1/g2 实证):塔链 no_placement 连续
                    # 30s → 手工锚点兜底 —— placement solver 黑格(主基
                    # 26 水晶却报带电 2x2 槽=0)实证空转 271→512s(g2)/
                    # 311→436s(g1);不再依赖 solver,按 Nexus 坐标+矿线
                    # 几何直算塔锚(manual_cannon_anchor,放不进每次外扩
                    # 1 格),先立 1 塔再说(O357 死槽换锚同教义)。
                    if _rc == "no_placement" or (
                        _rc == "power_precheck"
                        and power_precheck_stalled(
                            self.ai.time, self._o377_precheck_since.get(_bk)
                        )
                    ):
                        # O377-⑤:滞留预检并入时簿记起点用预检起点
                        # (不从头再计 30s,新矿 90s 验收窗装不下)
                        _np0 = self._o364_cannon_np_since.setdefault(
                            _bk,
                            (
                                self._o377_precheck_since.get(
                                    _bk, self.ai.time
                                )
                                if _rc == "power_precheck"
                                else self.ai.time
                            ),
                        )
                        # O365-⑤c(o364b g3 实证):per-base 簿记+持续
                        # 重试 —— 旧版 taken/其它失败即销账,下次
                        # no_placement 重等 30s 连续窗,手工锚点 fired
                        # 一次后静默 121s(902-1023s 又空转)。attempt
                        # 簿记跨失败保留,30s 节流持续重试(每次外扩
                        # 1 格+打日志),仅 dispatched 才销账。
                        if anchor_retry_ok(
                            self.ai.time,
                            _np0,
                            self._o364_anchor_last.get(_bk, -9999.0),
                        ):
                            _mh = self.ai.mineral_field.closer_than(
                                10, _exp_th.position
                            )
                            _mxy = (
                                (
                                    sum(m.position.x for m in _mh) / len(_mh),
                                    sum(m.position.y for m in _mh) / len(_mh),
                                )
                                if _mh
                                else None
                            )
                            # O366-③c(o365a g1 实证):扇形锚 + 可建性
                            # 过滤 —— o365a g1 三矿 (70,94) 手工锚点
                            # 重试连败:旧版单射线外扩撞矿簇/不可建
                            # 地形,游戏侧拒建(非 solver no_placement,
                            # 重试只是换个坐标再被拒)。每帧最多走 8
                            # 个候选(manual_cannon_anchor 的 8 向扇
                            # 形),第一个过 anchor_buildable(2x2 足
                            # 迹可建 + 避让矿簇/气矿)的才派工。
                            _grid = self.ai.game_info.placement_grid.data_numpy
                            _res_xy = [
                                (m.position.x, m.position.y)
                                for m in self.ai.mineral_field.closer_than(
                                    15, _exp_th.position
                                )
                            ] + [
                                (g.position.x, g.position.y)
                                for g in self.ai.gas_buildings.closer_than(
                                    15, _exp_th.position
                                )
                            ]
                            _ax = _ay = None
                            # O379-③(o378b g2/g3 尸检):重试计数降级
                            # —— O378-⑤ 的水晶旁兜底只在「扇形 8 候选
                            # 全灭」触发,六局零事件;真实失败模式是
                            # 预检过/实建败(no_placement/power_precheck
                            # 带电余=0/等钱/no_worker)后手工锚点重试
                            # 连败仍在扇形里打转(g2/g3 第 5/6 次仍
                            # 扇形,新矿裸奔 130-262s)。per-base 重试
                            # 台账(_o364_anchor_attempts,O365-⑤c 起
                            # 持续簿记,no_placement/滞留预检/O368 强钉
                            # 同链并账)≥3 即跳扇形,直接走下方水晶旁
                            # 2x2 扫描(pylon_ring_fallback_anchor)。
                            _att = self._o364_anchor_attempts.get(_bk, 0)
                            if tower_sector_fallback_due(_att):
                                self.ai._events.append({
                                    "t": round(self.ai.time, 1),
                                    "msg": (
                                        f"O379:重试{_att}次跳扇形,"
                                        f"水晶旁扫描({_bk})"
                                    ),
                                })
                            else:
                                for _k in range(8):
                                    _att = self._o364_anchor_attempts.get(
                                        _bk, 0
                                    )
                                    _cx, _cy = manual_cannon_anchor(
                                        (_exp_th.position.x, _exp_th.position.y),
                                        _mxy, _att,
                                    )
                                    self._o364_anchor_attempts[_bk] = _att + 1
                                    if anchor_buildable(_grid, _cx, _cy, _res_xy):
                                        _ax, _ay = _cx, _cy
                                        break
                            # O378-⑤(o377b 尸检):扇形 8 候选全失败
                            # → 降级「水晶旁任意可建 2x2」—— o377b
                            # AbyssalReef (130,26)/(130,50) 矿位扇形
                            # 4-7 向全失败(撞矿簇/不可建地形),重试
                            # 链空转 200s,6 次开矿仅 2 次 90s 内
                            # 达标。放宽锚点几何:按离基地距离排序
                            # 的水晶 ±6 环带内 placement grid 扫描,
                            # 第一个过 anchor_buildable 的 2x2 即锚
                            # (塔必须带电,水晶旁天然满足供电;资源
                            # 避让沿用 _res_xy 口径)。选本方案而非
                            # 「塔锚先行、水晶贴塔」反转顺序 —— 只加
                            # 一个纯函数+本降级分支,不动既有钉电链。
                            if _ax is None:
                                _pylon_xy = sorted(
                                    (
                                        (p.position.x, p.position.y)
                                        for p in self.ai.structures.ready
                                        if p.type_id == UnitID.PYLON
                                        and p.position.distance_to(
                                            _exp_th.position
                                        ) < 20
                                    ),
                                    key=lambda q: (
                                        (q[0] - _exp_th.position.x) ** 2
                                        + (q[1] - _exp_th.position.y) ** 2
                                    ),
                                )
                                _fb_anchor = pylon_ring_fallback_anchor(
                                    _grid, _pylon_xy, _res_xy
                                )
                                if _fb_anchor is not None:
                                    _ax, _ay = _fb_anchor
                                    self.ai._events.append({
                                        "t": round(self.ai.time, 1),
                                        "msg": (
                                            f"O378:扇形连败降级水晶旁扫描"
                                            f"({_bk},锚=({_ax:.0f},{_ay:.0f}))"
                                        ),
                                    })
                            _worker = (
                                self.ai.mediator.select_worker(
                                    target_position=Point2((_ax, _ay)),
                                    force_close=True,
                                )
                                if _ax is not None
                                else None
                            )
                            if _worker is not None:
                                self.ai.mediator.build_with_specific_worker(
                                    worker=_worker,
                                    structure_type=UnitID.PHOTONCANNON,
                                    pos=Point2((_ax, _ay)),
                                )
                                self._o364_anchor_last[_bk] = self.ai.time
                                self.ai._events.append({
                                    "t": round(self.ai.time, 1),
                                    "msg": (
                                        f"O365:分矿塔手工锚点重试({_bk},"
                                        f"第{_att + 1}次,扇形{_att % 8}向/"
                                        f"外扩{_att // 8}格,"
                                        f"锚=({_ax:.0f},{_ay:.0f}))"
                                    ),
                                })
                    elif _rc == "dispatched":
                        # 派工成功 → 销空转/重试台账(taken/其它失败
                        # 保留簿记,O365-⑤c 持续重试)
                        self._o364_cannon_np_since.pop(_bk, None)
                        self._o364_anchor_attempts.pop(_bk, None)
                        self._o364_anchor_last.pop(_bk, None)
                # O368-①b:FB 破产分支暂停 O363 电池钉点(100 矿/颗,
                # 非保命支出;保命塔豁免只盖塔不盖电池)。
                if _pin_batt and (
                    not self._fb_bankrupt or _frontline_exempt
                ):
                    # O363-①:电池同钉(fb_fund 同款 critical 钉点通道);
                    # 无电时 no_placement,下轮补电落成后重钉(30s 节流)
                    self._o363_base_def_last[_bk] = self.ai.time
                    _brc = self._dispatch_structure(
                        UnitID.SHIELDBATTERY, _exp_th.position,
                        closest_to=_exp_th.position, critical=True,
                        max_on_route=99,
                        survival_exempt=_frontline_exempt,
                    )
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"O363:新矿电池钉点({_bk},派工={_brc})",
                    })
        # O377-⑥(o376b g1 尸检):forge 重建保底 —— g1 在 594s 起
        # 塔链 tech_not_ready 空转 292s:forge 被拆后重建只靠常态
        # 钉点(O333),非威胁期矿门(forge_pin_affordable 矿 ≥100)
        # 在「矿只有 40、气 524 烂银行」的受压局恒关,forge 永远
        # 不钉 → 没 forge 不能补塔,农民 43→7。空转 ≥60s 触发
        # critical 资金通道:critical 钉 FORGE(150 预扣 = 钉点
        # 驻点等钱,critical 天然绕 dispatch_viable/矿门,对齐 FB
        # latch 的「攒够即 critical 钉」语义),落点走 O357 换锚
        # (_dispatch_pin_reanchor,主基锚 O351-① 教义);30s 节流
        # (O340 同款)。只保 FORGE —— BY/SG 空转无尸检证据,
        # 不同口径扩张(diff 最小)。
        if expansion_defense_guard_active(self._opp_race, self._ai_build):
            if _o377_tower_demand and not self._structure_present_or_pending(
                UnitID.FORGE
            ):
                if self._o377_tech_stall_since is None:
                    self._o377_tech_stall_since = self.ai.time
            else:
                self._o377_tech_stall_since = None
            if (
                forge_rebuild_guarantee_ok(
                    (
                        None
                        if self._o377_tech_stall_since is None
                        else self.ai.time - self._o377_tech_stall_since
                    ),
                    self._structure_present_or_pending(UnitID.FORGE),
                )
                and self.ai.time - self._o377_forge_pin_last > 30.0
            ):
                self._o377_forge_pin_last = self.ai.time
                _rc377 = self._dispatch_pin_reanchor(
                    UnitID.FORGE, self.ai.start_location
                )
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O377:forge重建保底(critical钉,"
                        f"空转{self.ai.time - self._o377_tech_stall_since:.0f}s,"
                        f"派工={_rc377})"
                    ),
                })
        self._o323_th_last = _th_now
        # O329-③(司令 2026-08-18 拍板):分矿塔链前移到「Nexus 在途」——
        # 落成再钉 = 裸奔 30-100s(o321b 实证);防御跟着 2 矿走,Nexus
        # 建筑期(~70s)并行把电+首塔铺到口袋矿。forge 在途才启动
        # (否则塔工在分矿干等 forge 落成 80s+,暴露窗太长);落成时的
        # O323-③ 触发会再补第二塔(不重复补电,守卫已在)。
        if (
            # O371-①b(o370b 尸检):O329 预置塔链同去门 —— o370b 该链
            # 事件 7→0,Terran 局分矿裸奔共犯。zerg timing 返回值与原
            # 门一致(行为不变),terran 全 build 生效。
            timing_defense_chain_active(self._opp_race, self._ai_build)
            and self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
            and self._structure_present_or_pending(UnitID.FORGE)
            and not getattr(self, "_o329_predef_fired", False)
            # O332-④(o331a game_01 实证):派工=taken 后 fired 照样置位,
            # 预置塔整局不再尝试(分矿塔实际 463s 落成触发才来,489s
            # 波 38 supply 走进裸奔分矿)——失败重试,30s 节流。
            and self.ai.time - getattr(self, "_o329_predef_last", 0.0) > 30.0
        ):
            # 目标 = 在建分矿 Nexus(已开工后 pocket_target 因 townhalls
            # !=1 返回 None,必须改读在建基地);未开工窗退回 pocket 选址。
            _pre_th = next(
                (
                    t
                    for t in self.ai.townhalls
                    if not t.is_ready
                    and t.position.distance_to(self.ai.start_location) > 5.0
                ),
                None,
            )
            _pre_target = (
                _pre_th.position
                if _pre_th is not None
                else self._zt_pocket_expand_target()
            )
            if _pre_target is not None:
                # O342(o341 前 2 局实证):落点朝敌偏移 ~7 格 —— 水晶/塔
                # 直拍口袋点会占住 Nexus 5x5 footprint,EC 工人到位
                # 开不了工(在途1→0 静默蒸发,开工拖 542-759s);朝敌
                # 方向偏移 = 口袋矿入口堵口位(司令 doctrine),塔阵
                # 位置反而更优,同时把 Nexus 落点让出来。
                _place_at = _pre_target
                if self.ai.enemy_start_locations:
                    _es = self.ai.enemy_start_locations[0]
                    _dx = _es.x - _pre_target.x
                    _dy = _es.y - _pre_target.y
                    _dd = (_dx * _dx + _dy * _dy) ** 0.5 or 1.0
                    _place_at = Point2((
                        _pre_target.x + _dx / _dd * 7.0,
                        _pre_target.y + _dy / _dd * 7.0,
                    ))
                # O332-④:只有塔派工成功才置 fired;taken/失败记时间戳,
                # 30s 后重试(守卫在上面的 if 条件里)。
                self._o329_predef_last = self.ai.time
                # O345-①:max_on_route=99 绕全局 taken(别处在途水晶/塔
                # 不再挡分矿预置链;fired+30s 重试已含去重)。
                self._dispatch_structure(
                    UnitID.PYLON, _pre_target,
                    closest_to=_place_at, needs_power=False,
                    critical=True, max_on_route=99,
                )
                _rc = self._dispatch_structure(
                    UnitID.PHOTONCANNON, _pre_target,
                    closest_to=_place_at, critical=True, max_on_route=99,
                )
                if _rc == "dispatched":
                    self._o329_predef_fired = True
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O329:分矿预置塔链(Nexus在途,派工={_rc})",
                })
        # O359-⑤(o358 六局尸检):波前第二塔钉点 —— 305-309s 致死波
        # (12-16 狗+5-9 蟑螂,三局一致)单塔守不住(o358b g1 塔 257s
        # 落成照样穿、342s 被拆归零);六局仅 o358a g3(首塔 149s)在
        # 300s 前有 ≥2 塔,其余二塔 325-378s 或整局没有。首波窗
        # (t<330)内首塔落成(就绪 ≥1)即 critical 钉第二塔,落点锚
        # 首塔(塔阵同位,电力已由首塔链解决);总数(实体+在途)≥2
        # 或出窗自停(自校正,无 latch)。失败重试 30s 节流(O332-④
        # 同规约)。资金由 O359-③ 的塔等钱探机让位配套(同一笔
        # 150 矿短窗预算)。验收口径:300s 前 ≥2 塔。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and zt_second_cannon_pin_ok(
                self.ai.time,
                sum(
                    1
                    for s in self.ai.structures.ready
                    if s.type_id == UnitID.PHOTONCANNON
                ),
                len(self.manager_mediator.get_own_structures_dict[UnitID.PHOTONCANNON])
                + self.manager_mediator.get_building_counter[UnitID.PHOTONCANNON],
            )
            and self.ai.time - self._o359_c2_last > 30.0
        ):
            self._o359_c2_last = self.ai.time
            _c1 = next(
                (
                    s
                    for s in self.ai.structures.ready
                    if s.type_id == UnitID.PHOTONCANNON
                ),
                None,
            )
            _rc2 = self._dispatch_structure(
                UnitID.PHOTONCANNON, _c1.position,
                closest_to=_c1.position, critical=True, max_on_route=99,
            )
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O359:波前第二塔钉点(critical,派工={_rc2})",
            })
        # O166: 这些闸在 update 尾部的方法(_spend_bank/_build_extra_production/
        # _build_forward_pylon)里也要读，挂到实例上避免 NameError。
        self._expand_holding = _expand_holding
        # 基地被打掉重建：真的丢过基地(峰值>当前)且 < 目标基地数时进入重建模式。
        # E6b 回归实证:只看"当前<目标"会在开局(1<max_bases)就误触发,
        # 造农民/出兵整局被掐死 —— 必须带峰值门(见 production_plans.base_rebuild_active)。
        # O381-②(司令观察/o380 六局):推翻 O84 的「重建时照常产兵」。
        # o380a g3 分矿 490s 被端后，虚空/升级/FB/暮光/暴风继续花钱，
        # Nexus 711s 才补回；o380b g2 3→2 后 221s 才恢复。生产资料
        # 的恢复优先级必须高于新增作战单位和升级，基金期由下方统一停产。
        _base_rebuild = base_rebuild_active(
            self.ai.townhalls.amount,
            self._peak_townhalls,
            _target_bases,
            self.ai.can_afford(UnitID.NEXUS),
            False,  # O381:分矿损失不再被慢性 rush latch 否决
        )
        # O410:O409只关了update头部的lost_base基金，spawn_pause_reason
        # 还会从这条独立_base_rebuild路径返回rebuild_nexus。成型舰队同口径
        # 豁免，彻底保持产兵；扩张意图仍由_want_expand负责恢复基地。
        _rebuild_fleet_onfield = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            )
            + self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            )
        )
        if (
            terran_pressure_rebuild_fund_bypassed(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=_rebuild_fleet_onfield,
            )
            or zerg_macro_rebuild_fund_bypassed(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=_rebuild_fleet_onfield,
            )
        ):
            _base_rebuild = False
        # O97-B(o96 局5 实证):首舰已出+单矿+想开矿且买不起 → SpawnController
        # 暂停攒钱(局5:矿恒 50-250 被舰队/塔吃光,Nexus 400 攒不出,单矿
        # 20 农民打到死)。买得起/威胁/rush 自解除;农民照造(=收入来源)。
        # 状态读的是上帧值(_update_*_state 在后段才跑),一帧滞后无妨。
        # O151-①:预留的 rush 否决改急性口径(家 40 格有敌才算急性)——
        # 波间隙的 rush latch 不再压扩张攒钱(o150 局2:235 接触的 latch
        # 压住预留,塔照吃,Nexus 拖到 546)
        _rush_blocks = rush_blocks_reserve(
            self._rush_active,
            sum(
                1 for u in self.ai.enemy_units
                if not u.is_structure and is_combat_type(u.type_id)
                and u.position.distance_to(self.ai.start_location) < 40
            ),
        )
        _fleet_reserve = fleet_expansion_reserve(
            fleet_transitioned=self._fleet_transitioned,
            first_fleet_seen=(
                self._first_fleet_seen() if self._fleet_transitioned else False
            ),
            bases=self.ai.townhalls.amount,
            want_expand=_want_expand,
            can_afford_nexus=self.ai.can_afford(UnitID.NEXUS),
            threat_active=self._threat_active,
            rush_active=_rush_blocks,
            # O145-②:评分 ≥25 豁免首舰前提(首舰前科技链会把 Nexus 的 400
            # 吃光 —— o144 局3:SG 570/FB 616,bases=1 到死)
            defense_score=self._defense_score(),
        )
        _live_base_threat = any(
            sum(
                1 for u in self.ai.enemy_units
                if not u.is_structure and not u.is_flying
                and is_combat_type(u.type_id)
                and u.position.distance_to(th.position) < 25
            ) >= 4
            for th in self.ai.ready_townhalls
        )
        _zerg_frontline_fund_blocked = (
            self._zerg_macro_frontline_expand_blocker() is not None
        )
        _zerg_third_candidate = zerg_macro_third_fund_active(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            current_bases=self.ai.townhalls.amount,
            peak_bases=getattr(
                self, "_peak_townhalls", self.ai.townhalls.amount
            ),
            fleet_onfield=_rebuild_fleet_onfield,
            minerals=self.ai.minerals,
            threat_active=(self._threat_active or _live_base_threat),
            frontline_blocked=_zerg_frontline_fund_blocked,
        )
        self._o477_third_fund_latched = zerg_macro_third_fund_latch_active(
            was_active=self._o477_third_fund_latched,
            candidate_active=_zerg_third_candidate,
            current_bases=self.ai.townhalls.amount,
            nexus_pending=(
                # O501:派工/BuildingTracker不是Nexus成交；工人等钱时
                # 基金继续冻结，直到真实Nexus实体进入townhalls。
                any(not th.is_ready for th in self.ai.townhalls)
            ),
            base_threat_active=(self._threat_active or _live_base_threat),
            frontline_blocked=_zerg_frontline_fund_blocked,
        )
        _zerg_third_fund = self._o477_third_fund_latched
        _fleet_reserve = _fleet_reserve or _zerg_third_fund
        # O105-①b(o104 局2 实证):过渡期站稳想开矿但买不起 → 出兵暂停攒钱
        # (局2:站稳但矿恒 0-170,Nexus 400 攒不出,扩张门形同虚设)。
        # rush/threat 不预留;买得起即解除。
        _transition_reserve = transition_expand_reserve(
            self._transition_active,
            self._tr_expand_ready,
            self.ai.can_afford(UnitID.NEXUS),
            self._threat_active,
            rush_active=_rush_blocks,
        )
        # O106-②(o105 局3 实证):重建窗科技链(cyber→SG→FB)攒钱预留 ——
        # 局3 窗内矿被电池×2+塔重建+叉/追猎吃光,SG 的 150 矿 110s 凑不出;
        # 下一件科技缺失且买不起 → 停产攒钱,威胁/rush 不预留,买得起即解除。
        _next_tech = None
        if self._fleet_transitioned:
            _core = set(self._flow.core_structure_ids())
            for _sid in (UnitID.CYBERNETICSCORE, UnitID.STARGATE, UnitID.FLEETBEACON):
                if _sid in _core and not self._structure_present_or_pending(_sid):
                    _next_tech = _sid
                    break
        _tech_reserve = fleet_tech_reserve(
            fleet_transitioned=self._fleet_transitioned,
            first_fleet_seen=(
                self._first_fleet_seen() if self._fleet_transitioned else False
            ),
            next_tech_missing=_next_tech is not None,
            next_tech_affordable=(
                self.ai.can_afford(_next_tech) if _next_tech is not None else True
            ),
            threat_active=self._threat_active,
            rush_active=self._rush_active,
            # O115-③:落位停滞确认(watchdog 已开火) → 预留解除,
            # 地面回填优先(o114 局3:预留永开 → army 清零后零补员)
            tech_stalled=bool(self._fleet_stall_fired),
            # O122-①(o121b 局1):先有一艘虚空能打的,再攒 FB ——
            # 预留不得挡虚空填窗(局1:为 FB 攒资把虚空也掐死,波到脸两头空)
            voidray_pending_or_seen=(
                cy_unit_pending(self.ai, UnitID.VOIDRAY)
                or self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.VOIDRAY
                )
                > 0
            ),
        )
        # O131-②(o130 局2/局5 实证):暂停型 gw_reserve 废除(死锁发生器:
        # 暂停产兵攒钱,塔照建照吃,永远攒不到),改排队型 —— 2 塔后 GW<cap
        # 时塔/水晶让位,SpawnController 永不停,GW 钱到就拍
        _gw_priority = tower_yields_gateway_chain(
            self._transition_active,
            gateways_have=(
                len(self.manager_mediator.get_own_structures_dict[UnitID.GATEWAY])
                + len(self.manager_mediator.get_own_structures_dict[UnitID.WARPGATE])
                + self.manager_mediator.get_building_counter[UnitID.GATEWAY]
            ),
            gateway_cap=(
                # O208:Zerg Timing 混编地面需要 2 兵营，塔链让位目标同步。
                2
                if (
                    self._flow.transition
                    and self._opp_race == "zerg"
                    and self._ai_build == "timing"
                )
                else (self._flow.transition.gateway_cap if self._flow.transition else 0)
            ),
            # O132-③:cannons 吃就绪峰值 latch —— 塔损不反锁兵营链
            cannons_ready=self._cannons_ready_peak,
        )
        # O109-②(o108 局3 实证):首舰后 SG 爬坡预留 —— 局3 SG 恒 2 座 600s+,
        # 暴风即产即吃矿,追加门槛 250 恒不触发;停产一艘攒 SG3 = 产能复利。
        # O152-③(o151 尸检:胜局 SG 3-9/暴风 27-29,败局 SG 1-3):FB 在链
        # 即启动爬坡(不等首舰 —— 首舰要等 SG→FB→43s 产出一整链,SG 爬坡
        # 与首舰并行才对);气体闸计在途气矿;carrier 流 bonus+1
        _sg_reserve = False
        if (
            self._flow.transition is not None
            and self._fleet_transitioned
            and self._structure_present_or_pending(UnitID.FLEETBEACON)
            and self._flow.extra_production is not None
            # O176:FB 已派工但买不起时,追加星门会抽干 FB 资金窗,先让位。
            and not self._fb_waiting
        ):
            _gas_per_base = [
                # O152-③:在途气矿也算(21s 后就是产能;SG 建造 43s,无 stale 风险)
                self.ai.gas_buildings.closer_than(12, th).amount
                for th in self.ai.townhalls.ready
            ]
            _sg_reserve = fleet_stargate_reserve(
                True,
                sg_have=(
                    len(self.manager_mediator.get_own_structures_dict[UnitID.STARGATE])
                    + self.manager_mediator.get_building_counter[UnitID.STARGATE]
                ),
                sg_target=gas_gated_stargate_target(
                    self._flow.extra_production.cap,
                    _gas_per_base,
                    bonus=stargate_gas_gate_bonus(False)
                    + carrier_sg_bonus(self._flow.transition is not None),
                ),
                can_afford_sg=self.ai.can_afford(UnitID.STARGATE),
            )
        # O131-③(o130 局2/局5 实证):预留死锁保险丝 —— 任何预留连续
        # >60s 且矿 <150(目标价一半)→ 强制全部解除(簿记)。
        # O135 后预留只闸建筑注册(产兵永动,建筑用余钱),保险丝防的是
        # 「余钱永远不够 → 建筑永久冻结」的镜像死锁
        _any_reserve = (
            _fleet_reserve or _transition_reserve or _tech_reserve or _sg_reserve
        )
        if _any_reserve and self._reserve_since is None:
            self._reserve_since = self.ai.time
        elif not _any_reserve:
            self._reserve_since = None
        # O214:Zerg Timing 的二矿资金窗常被 O131 保险丝在 60s 内打断,
        # 导致防御把 Nexus 400 矿抽干、单矿经济崩盘。扩张预留期间延长
        # 到 120s/400minerals(打断线 200),给 Nexus 更长的攒钱窗口。
        _expand_reserve = (
            _transition_reserve or self._expand_holding or _zerg_third_fund
        )
        _fuse_timeout = 120.0 if (
            _zerg_third_fund
            or (
                _expand_reserve
                and self._opp_race == "zerg"
                and self._ai_build == "timing"
            )
        ) else 60.0
        _fuse_min_price = 400.0 if (
            _zerg_third_fund
            or (
                _expand_reserve
                and self._opp_race == "zerg"
                and self._ai_build == "timing"
            )
        ) else 300.0
        if reserve_deadlock_break(
            self._reserve_since,
            self.ai.time,
            self.ai.minerals,
            timeout=_fuse_timeout,
            min_price=_fuse_min_price,
        ):
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O131:预留死锁保险丝熔断(矿{self.ai.minerals:.0f},"
                    f"fleet={_fleet_reserve},expand={_transition_reserve},"
                    f"tech={_tech_reserve},sg={_sg_reserve})"
                ),
            })
            _fleet_reserve = _transition_reserve = False
            _tech_reserve = _sg_reserve = False
            self._reserve_since = None
        # O6: ares AutoSupply 同样不查 can_afford(auto_supply.py:52-55 直接调
        # BuildStructure),钱不够农民就钉在 pylon 建造点干等 —— 只在买得起时注册,
        # supply 缺口的判定仍归 ares 内部。
        # E3g:return_true_if_supply_required=False 必须显式给 —— 默认 True 时
        # supply 紧张期它每帧返回 True 截断 MacroPlan,后面的 UpgradeController/
        # SpawnController 整段饿死(e3g game_01:120s 零航母零研究,gas 囤 2000+)。
        # E3h:水晶紧急通道 —— supply_left ≤ 2 时即便买不起也注册(卡人口 68-100s
        # 的代价比钉一个工人大,见 should_register_autosupply)。
        # O103-③(o102 局3/局5 实证):forge 未落地前水晶让位 —— supply_left 15
        # 时水晶 #3(t≈108-116,100 矿)抢 forge 资金窗,forge 125-129 才落地,
        # 首塔 190-225 vs 波次 155-237。defense_urgent = rush 确认/过渡/疑似;
        # 人口紧急(≤4)照建(E3h 语义优先)。_presumed_rush 提前到这里算,
        # F2 段复用(状态均为一帧滞后,无妨)。
        # O320-①②③(o306-o319 共 14 轮尸检):ZT 快慢波分档 —— verdict 一发
        # latch 后到达的情报(ROACHWARREN ~136s/敌分矿)此前无人消费,每局
        # 盲打 presumed 包(~500 矿)。fast:warren 先行 → 武装 rush 证实包
        # (O107 先例:情报确认算证实);slow:敌开矿优先 → presumed 退保
        # (下方闸)+ 开矿窗提前 200s(zerg_timing_expand_allowed 调用点)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and getattr(self, "_zt_wave_mode", None) is None
        ):
            _mode = zt_wave_read(
                any(
                    s.type_id == UnitID.ROACHWARREN
                    for s in self.ai.enemy_structures
                ),
                sum(
                    1 for s in self.ai.enemy_structures
                    if s.type_id in self._ENEMY_TOWNHALL_IDS
                ),
                self.ai.time,
            )
            if _mode is not None:
                self._zt_wave_mode = _mode
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O320:ZT波档判读={_mode}(快波武装/慢波退保)",
                })
                if _mode == "fast":
                    self._rush_confirmed = True
                    self._rush_confirmed_at = self.ai.time
        _presumed_rush = presumed_rush_defense(
            getattr(getattr(self.ai, "enemy_race", None), "name", None) == "Zerg",
            self._flow.transition is not None,
            self._scout_verdict_done,
            self._rush_confirmed,
            self.ai.time,
            scout_lost=self._scout_lost(),
            # O320-②:slow 档 presumed 退保(省 ~500 矿包给经济/科技)
        ) and getattr(self, "_zt_wave_mode", None) != "slow"
        # O300-②:_build_flow_structures 的停气闸也读 presumed(局部变量
        # 不出 update 作用域),存属性供跨方法读。
        self._presumed_rush = _presumed_rush
        # O133-③(o132 timing 局1/2/5 实证):vs Zerg 二判仍 unknown 且 t≥200
        # → 按 presumed 同等级拉防御(F2 target 2 塔)——unknown ≠ 等到接触
        # O207:Zerg Timing 局若首判/二判仍是 unknown，t≥200 起按 presumed
        # 同等级拉 2 塔防御，不能等到接触再拍 forge。
        _unknown_defense = unknown_verdict_defense(
            getattr(getattr(self.ai, "enemy_race", None), "name", None) == "Zerg",
            self._flow.transition is not None,
            self._verdict,
            self._rush_confirmed,
            self._transition_active,
            self.ai.time,
            enabled=(self._ai_build == "timing"),
        )
        # O117-②:防御紧急旗标每帧更新(main.py O11 撤回豁免读)
        self._defense_urgent = (
            self._rush_confirmed
            or self._transition_active
            or _presumed_rush
            or _unknown_defense
        )
        # O150-③(o149 zerg-power 实证):greedy 早判(t≤110)退保 ——
        # presumed 在 verdict 落地时自动关(塔不再拍),在建 forge 是最后
        # 一笔:取消退 75%,不为不存在的 rush 付 250 矿保险;盾升级要
        # forge 时由 upgrade_tech_buildings 补建(运营局负担得起)
        if (
            not self._presumed_forge_cancelled
            and cancel_presumed_forge(self._verdict, self.ai.time)
        ):
            for s in self.manager_mediator.get_own_structures_dict[UnitID.FORGE]:
                if not s.is_ready:
                    s(AbilityId.CANCEL)
                    self._presumed_forge_cancelled = True
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O150:greedy早判退保,取消在建 forge(退75%)",
                    })
        _enemy_home_now = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
            and u.position.distance_to(self.ai.start_location) < 40
        )
        _cannons_ready_home = sum(
            1 for s in self.ai.structures.ready
            if s.type_id == UnitID.PHOTONCANNON
            and s.position.distance_to(self.ai.start_location) < 25
        )
        # O129:冲刺总闸 —— presumed/rush 确认起,到「forge 就绪+首塔落地+
        # 首叉在产」全链路完成前,一切非链开销(农民/水晶/GW2+/气矿/研究)
        # 统一掐死;接触(敌进家 ≥2)即退出交还 F2;链完成自解除。
        # O168:8 农民 carrier 核心科技缺失期不 sprint，避免 120s 冻结把
        # Cybercore/Stargate/气矿全部拖后；真实 rush 局 _early_core_missing=False
        # → sprint 正常触发，Forge/首塔/首叉链不受影响。
        # O216f:Zerg Timing 不是 Rush,不需要 120s 全链冲刺;把 max_age 压到
        # 60s,让 F2 防御和科技链更快并行,避免 sprint 把经济锁死在 forge/首塔。
        _sprint_max_age = (
            60.0
            if (self._opp_race == "zerg" and self._ai_build == "timing")
            else 120.0
        )
        _sprint = (
            defense_sprint_active(
                has_transition=self._flow.transition is not None,
                defense_urgent=self._defense_urgent,
                forge_ready=any(
                    s.is_ready
                    for s in self.manager_mediator.get_own_structures_dict[UnitID.FORGE]
                ),
                first_cannon_ready=_cannons_ready_home > 0,
                first_zealot_seen=(
                    self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
                    > 0
                    or cy_unit_pending(self.ai, UnitID.ZEALOT)
                ),
                enemy_home=_enemy_home_now,
                sprint_age=(
                    self.ai.time - self._sprint_since
                    if self._sprint_since is not None
                    else 0.0
                ),
                max_age=_sprint_max_age,
            )
            # O207:Zerg Rush/Timing 的早期防御链优先于核心科技排队;
            # 核心科技缺失期仍允许冲刺，避免首塔被 cybercore 资金窗卡死。
            and (not _early_core_missing or self._is_zerg_rush_timing())
        )
        # O130-①:逃逸阀计时(冲刺 >120s 强制退出,链断不拖死全局)
        # O353-②(o352 六局尸检):累计制滞回 —— 旧逻辑单帧 _sprint=False
        # 即清零重计,被叉数/敌近家抖动反复重置(g1 连续 sprint 200-440s,
        # 60s 逃逸阀形同虚设);改 sprint_timer_update:中断须连续 10s 才
        # 清零,抖动期间 age 照累计,ZT 的 max_age=60s 真正生效。
        self._sprint_since, self._sprint_false_since = sprint_timer_update(
            _sprint, self._sprint_since, self._sprint_false_since, self.ai.time
        )
        self._sprint_active = _sprint  # 供 _rush_gateway_boost 等闸外方法读
        # O133-②:过渡期 250-300 防御冲刺旗标(t≥240+过渡 active+verdict≠greedy)
        # —— 塔补到 3/GW 让位闸旁路,不管清净/威胁(timing 波必来);
        # 供 F2 注册闸/塔目标/_rush_gateway_boost/_build_extra_production 读
        # O207:Zerg Timing 局波次 273-289 到脸，启用 t≥240 的防御冲刺，
        # 临时把塔补到 3 并旁路 GW 让位闸，避免波到脸时只有 1-2 塔。
        self._timing_sprint = transition_timing_sprint(
            self._transition_active,
            self._verdict,
            self.ai.time,
            enabled=(self._ai_build == "timing"),
        )
        # O144-③:地面 floor 激活闸(rush 确认 / 敌可见地面 ≥4;纯运营局
        # 不产地面,矿全进舰队科技链 —— O134 无差别 floor 挤科技钱实证)
        # O253 已回滚(o253 双 lane 0-7 全速败实证):t≥240 floor 常开把
        # SG/FB/塔的钱吃成叉/追猎,舰队更晚、早期更脆,比 bank 闲置更糟。
        self._floor_active = ground_floor_active(
            self._rush_confirmed,
            sum(
                1 for u in self.ai.enemy_units
                if not u.is_structure and not u.is_flying
                and is_combat_type(u.type_id)
            ),
        )
        # O255-③(o254 双 lane 0-10 尸检):Zerg Timing + verdict=unknown +
        # t≥220 + 舰队未出 → 死窗叉子 floor(仅叉 cap 3,追猎 cap 0 ——
        # 与 O253 的区别:不碰气、上限极小、舰队一出即退)。波 280-310 到脸时
        # 不再 0 地面裸接;o252/o254 长局与速败的分野就是这波硬币。
        self._floor_unknown_zt = zerg_timing_unknown_floor(
            self._opp_race == "zerg" and self._ai_build == "timing",
            self._verdict,
            self.ai.time,
            self._first_fleet_seen(),
        )
        if self._floor_unknown_zt:
            self._floor_active = True
        # O332-②(司令 doctrine 2026-08-18):二矿开工前零兵种 —— o331 实证
        # opener 零叉后 bot 层 floor 在 Nexus 开工前照出 5-6 叉(500-600
        # 矿),把 O329 钉点资金窗抽干;_effective_spawn 的叉 floor_cap
        # 读此闸归零。Nexus 开工(townhalls≥2 含在建)/rush 确认后恢复。
        self._o332_zyt = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and zt_zealot_yield(
                self.ai.townhalls.amount,
                self._rush_confirmed,
                self._threat_active,
                self._wave_incoming,
                self.ai.time,
            )
        )
        # O279:预警 latch 接触即解除(威胁响应包接管,预警使命完成)
        if self._wave_incoming and (self._threat_active or self._rush_active):
            self._wave_incoming = False
        # O146-①:急性窗标记(敌进家 40 格 / threat 激活或 25s 内)——
        # 农民下限与刹车家族都读它;慢性状态(rush latch/sprint/过渡态
        # 本身)一律不得压农民
        if self._threat_active:
            self._threat_last_active = self.ai.time
        _acute = (
            _enemy_home_now >= 1
            or self._threat_active
            or _sprint
            # O147 实证(smoke-o147):sprint(防链未成)必须算急性窗 ——
            # 否则农民下限(<16 必产)在 forge 竞速窗与关键三件抢矿,
            # forge 驻车 50s(99.6 钉点,152.7 才落地)。O146 的口径本意
            # 是压慢性状态,sprint 是 O129 的急性防链窗
            or (
                self._threat_last_active is not None
                and self.ai.time - self._threat_last_active <= 25.0
            )
        )
        # O136:坡口墙状态每帧刷新(rush 确认/presumed 时武装)——
        # combat _rush_defend_anchor 读 _wall_hold_point(叉子墙后站位),
        # 协防读 _wall_gap_point/_wall_sealed(封口前农民肉身堵缝)
        # O255-②(o254 尸检):unknown 保守防御(t≥200)同样武装 —— presumed
        # 在 verdict=unknown 落地(~80s)即解除,Timing 波 280-310 到脸时墙后
        # 站位/堵缝全黑,狗群直穿矿线屠农(o254a game_03/04:25→6)。
        # O258-②:ZT unknown 窗 force 重开墙槽(O138 关断只针对 rush 早期窗),
        # 武装/封口判定/建造链才能拿到槽位数据。
        _wall = self._wall_slots(
            force=(
                self._opp_race == "zerg"
                and self._ai_build == "timing"
                and _unknown_defense
            )
        )
        if _wall is not None and (
            self._rush_confirmed or _presumed_rush or _unknown_defense
        ):
            _gap = _wall[2]
            _hp = wall_hold_point(
                (_gap.x, _gap.y),
                (self.ai.start_location.x, self.ai.start_location.y),
            )
            self._wall_hold_point = Point2(_hp)
            self._wall_gap_point = _gap
            self._wall_sealed = all(
                any(
                    s.is_ready and s.position.distance_to(slot) < 2.0
                    for s in self.ai.structures
                )
                for slot in _wall[1]
            )
            if not self._wall_logged:
                self._wall_logged = True
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O136:坡口墙武装(缝=({_gap.x:.0f},{_gap.y:.0f}),"
                        f"槽={','.join(f'({s.x:.0f},{s.y:.0f})' for s in _wall[1])})"
                    ),
                })
        else:
            self._wall_hold_point = None
            self._wall_gap_point = None
            self._wall_sealed = False
        if _presumed_rush and not self._presumed_logged:
            # O108-③(o107 局1):presumed 到底哪秒启动直接决定 forge/首塔时点,
            # 簿记一次(速骰局尸检要这个数)
            self._presumed_logged = True
            self.ai._events.append(
                {"t": round(self.ai.time, 1), "msg": "O98:presumed兜底启动(forge+首塔)"}
            )
        # O124-③(o123 系列实证):首叉冲刺 —— rush 确认/过渡 + 有就绪兵营
        # + 首叉未出未在产 + 矿 <100 → 水晶/农民全停,直到首叉在产
        # O336-③(o335a game_02 实证):零兵种窗(_o332_zyt)内冲刺让位 ——
        # presumed 从 55s 常驻,冲刺把农民/水晶全停去等一只本就被
        # O336-② 封掉的叉,O145 矿 45 时农民停产 = Nexus 收入断流。
        _zealot_sprint = first_zealot_sprint(
            defense_urgent=(
                self._rush_confirmed or self._transition_active or _presumed_rush
            ),
            gateway_ready=any(
                g.is_ready
                for g in self.manager_mediator.get_own_structures_dict[
                    UnitID.GATEWAY
                ]
            ),
            zealot_seen_or_pending=(
                cy_unit_pending(self.ai, UnitID.ZEALOT)
                or self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.ZEALOT
                )
                > 0
            ),
            minerals=self.ai.minerals,
        ) and not getattr(self, "_o332_zyt", False)
        # O168:8 农民 carrier 前期矿极紧，核心科技缺失期间 AutoSupply 不因
        # can_afford 就注册水晶，只在 supply_left<=2 紧急通道放行。
        if should_register_autosupply(
            self.ai.can_afford(UnitID.PYLON) and not _early_core_missing,
            self.ai.supply_left,
        ) and not forge_first_pylon_yield(
            defense_urgent=(
                self._rush_confirmed or self._transition_active or _presumed_rush
            ),
            forge_present=bool(
                self.manager_mediator.get_own_structures_dict[UnitID.FORGE]
            ),
            supply_left=self.ai.supply_left,
        ) and not (
            # O119-①:科技攒钱预留期水晶也让位(人口紧急 ≤2 照建,E3h 兜底)
            _tech_reserve and self.ai.supply_left > 2
        ) and not _zealot_sprint and not (
            # O124-③:首叉冲刺期水晶停;O129:冲刺总闸(supply ≤1 应急放行)
            _sprint and self.ai.supply_left > 1
        ) and not (
            # O381:基地基金期水晶让位；仅 supply≤1 的硬卡人口通道保留。
            self._o381_nexus_fund_active and self.ai.supply_left > 1
        ) and (
            # O156-②:AutoSupply 被 O11 撤回后 10s 内不重复注册(非紧急人口)。
            # 原行为：水晶工被撤后 AutoSupply 每帧重派新工，造成 idle_builder
            # 刷屏且水晶抢 forge/Nexus 资金窗(o155 game_01/02 实证)。
            # O192-①(o191-vh-zerg-timing game_01 实证):开局前 60s 即使 supply_left<=2,
            # 也强制 2s 冷却,让被撤 PYLON 农民先采矿,避免同一农民反复钉点 30s+
            # 空转;60s 后恢复紧急通道立即补人口。
            _pylon_redispatch_ok(
                self.ai.time,
                self.ai.supply_left,
                getattr(self.ai, "_o11_released_at", {}).get(UnitID.PYLON),
                cooldown=_DEFENCE_REDISPATCH_CD,
                can_afford=self.ai.can_afford(UnitID.PYLON),
            )
        ):
            macro_plan.add(
                AutoSupply(
                    base_location=self.ai.start_location,
                    return_true_if_supply_required=False,
                )
            )
        # O109-①(o108 局3 实证):舰队期人口 buffer —— 暴风 6 人口/艘,
        # AutoSupply 默认阈值太紧(supply_block×3:89/90、86/82 反超停产);
        # supply_left ≤8 且买得起就直接补,BuildStructure 自带 max_on_route 去重
        # O166: 单矿早期先保科技和 Nexus，buffer 水晶不急。
        if (
            fleet_supply_buffer_needed(
                self._flow.transition is not None
                and (self._transition_active or self._fleet_transitioned),
                self.ai.supply_left,
            )
            and self.ai.can_afford(UnitID.PYLON)
            and not _early_core_missing
            and not _nexus_waiting
            and not self._o381_nexus_fund_active
            # O198:buffer 水晶直接走 BuildStructure,钱在派工后被抽干会触发 idle_builder;
            # 加收入守卫:到位时矿+走位收入能覆盖 100 矿才派,农民不钉点等钱。
            and dispatch_viable(
                self.ai.minerals, self._mineral_income_per_sec(), 3.0, 100.0, buffer=15.0
            )
            # O198:FleetBeacon 已可建却买不起时,100 矿 buffer 水晶也让位,
            # 优先把 300/200 FB 资金窗攒出来,否则舰队转型永远完不成。
            and not self._fb_ready_to_build()
        ):
            # O119-②b(o118b 局1/局5 实证):入侵期 buffer 水晶落矿线深处 ——
            # 落前线/生产区会被狗顺路点杀(水晶一死,带电槽归零,塔/科技
            # 全成 no_placement);矿线深处与首塔同遮蔽位
            _pa = None
            _ramp = getattr(self.ai, "main_base_ramp", None)
            _mh = self.ai.mineral_field.closer_than(10, self.ai.start_location)
            if self._defense_urgent and _mh and _ramp is not None and getattr(_ramp, "top_center", None):
                _cx = sum(m.position.x for m in _mh) / len(_mh)
                _cy = sum(m.position.y for m in _mh) / len(_mh)
                _pa = Point2(cannon_safe_anchor(
                    (_cx, _cy), (_ramp.top_center.x, _ramp.top_center.y)
                ))
            self.ai.register_behavior(
                BuildStructure(
                    self.ai.start_location, UnitID.PYLON,
                    max_on_route=emergency_pylon_route_cap(
                        self.ai.supply_left
                    ),
                    closest_to=_pa,
                )
            )
            _pylon_routes = emergency_pylon_route_cap(self.ai.supply_left)
            if (
                _pylon_routes > 1
                and event_throttle_ok(
                    self.ai.time,
                    getattr(self, "_o559_pylon_routes_log_at", -9999.0),
                    30.0,
                )
            ):
                self._o559_pylon_routes_log_at = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O559:负人口并发补水晶"
                        f"(左={self.ai.supply_left:.0f},在途上限={_pylon_routes})"
                    ),
                })
        # E3k-fix:开矿排在研究/出兵之前 —— UpgradeController(prioritize) 会把
        # plan 尾部的 ExpansionController 饿死(e3k game_03 实证)。
        # prioritize=True = 欠费也先派工人走位(钉在扩张点等 400 是正常开矿打法,
        # O11 watchdog 已对基地建筑豁免,见 main.py)。
        # O19:预走位收窄 —— 「预计到达时可负担」才允许欠费派工(dispatch_viable);
        # 到位还等不起的不派(农民照采,Nexus 起建时间不变),不再钉点干等
        # (e7e8 bench:NEXUS 干等 2-7 次/局,终局 1144s 仍有)。
        # 基地重建也需要开矿
        if _nexus_recovery_preposition_ok and (
            (
                _want_expand
                and zerg_macro_carrier_floor_spending_allowed(
                    fund_active=self._codrive_carrier_floor_fund_active,
                    purpose="expand",
                    survival=(
                        self.ai.townhalls.amount <= 1
                        and self.ai.can_afford(UnitID.NEXUS)
                    ),
                )
            )
            or _base_rebuild
        ):
            # B7③(QueenBot 扩张动态 max_pending):矿>1250 且离 max_bases 有富余时
            # 允许多片矿同建(治 bank+扩张慢);rush 否决在判据层(should_expand_dynamic)。
            # _pending=1 时与旧行为完全一致(to_count=+1, max_pending=1)。⚠️ 未验证
            _headroom = (
                _target_bases - self.ai.townhalls.amount if _target_bases else 1
            )
            _pending = expansion_max_pending(
                self.ai.minerals, headroom=max(1, _headroom)
            )
            _pending = terran_timing_multi_expand_cap(
                _pending,
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
            _pending = zerg_macro_multi_expand_cap(
                _pending,
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
            _preposition = dispatch_viable(
                self.ai.minerals,
                self._mineral_income_per_sec(),
                self._expansion_walk_time(),
                self.ai.calculate_cost(UnitID.NEXUS).minerals,
                # O181:留 25 矿 buffer，避免 Nexus 工位刚出发就被塔/兵抽干；
                # 50 矿在部分图会把二矿拖慢 30s+，导致前期防御/舰队整体后移。
                # O206(o205-vh-zerg-power 败局):Nexus 工人被钉 3.5min+ 不采矿,
                # 采矿损失远超二矿晚 10-20s。buffer 提到 75 矿,让工人接近
                # 凑够 400 矿再出发,减少工地空转。
                buffer=75.0,
            )
            # O210:O189 强制开二矿时立即预走位,不等 dispatch_viable 凑够
            # 475 矿(原 buffer=75 导致 150 矿触发后仍不派工,二矿永远落不了地)。
            # O281:ZT 首扩定点口袋矿(避 305-320s 死窗波路径,o280 基线 0-9
            # 实证 natural 拍进波路径);定点时 max_pending 钳 1,防同点双派。
            _exp_loc = self._zt_pocket_expand_target()
            # O383-②(o382d g1):丢矿基金只管「快」不管「哪里」，
            # 561/668/749/834s 把 Nexus 连续拍进 Terran 死亡球路径，
            # 400 矿反复白送。急性丢矿时从空闲矿点里选离当前
            # 可见敌地面主力最远的点，ExpansionController 的安全网格/
            # blocked 检查仍保留。
            if _exp_loc is None and self._o381_nexus_fund_reason == "lost_base":
                _free_exps = [
                    el
                    for el in self.ai.expansion_locations_list
                    if not self.ai.townhalls.closer_than(5.0, el)
                ]
                _enemy_ground_pos = [
                    u.position
                    for u in self.ai.enemy_units
                    if not u.is_structure
                    and not u.is_flying
                    and is_combat_type(u.type_id)
                ]
                _exp_loc = pick_safest_rebuild_expansion(
                    _free_exps,
                    _enemy_ground_pos,
                    self.ai.start_location,
                )
            if _exp_loc is not None:
                _pending = 1
            _expansion_to = self.ai.townhalls.amount + _pending
            # O405:最终注册层硬钳，堵住上游 _want_dynamic_expand 判False
            # 后仍被健康扩张/latch/恢复路径带入的旁路。Timing双不朽真实
            # 出场前最多2基地；Power真实舰队4前最多3基地。
            if terran_timing_third_before_immortals_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_beacon_present=self._structure_present_or_pending(
                    UnitID.FLEETBEACON
                ),
                immortals_or_pending=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.IMMORTAL, include_pending=False
                ),
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            ):
                _expansion_to = min(_expansion_to, 2)
            if terran_timing_fourth_before_fleet_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            ):
                _expansion_to = min(_expansion_to, 3)
            if terran_power_fourth_before_fleet_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            ):
                _expansion_to = min(_expansion_to, 3)
            if terran_macro_fourth_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
                min_local_cannons=self._min_ready_cannons_per_base(),
            ):
                _expansion_to = min(_expansion_to, 3)
            _zerg_macro_expansion_cap = zerg_macro_expansion_cap(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
            if (
                _zerg_macro_expansion_cap is not None
                and not self._o517_voidray_fund_expand_override
            ):
                _expansion_to = min(
                    _expansion_to, _zerg_macro_expansion_cap
                )
            if _expansion_to > self.ai.townhalls.amount:
                macro_plan.add(
                    ExpansionController(
                        to_count=_expansion_to,
                        max_pending=_pending,
                        # O341-①:latch 期强制 prioritize(欠费先派走位,
                        # 到位等钱)—— EC 非 prioritize 要全值 400,
                        # 矿窗一帧后永不派工(o340a game_01/05 在途0 实证)
                        prioritize=_preposition
                        or healthy_expand_should_prioritize(
                            healthy_expand_active=self._o381_healthy_expand_active,
                            expansion_to=_expansion_to,
                            current_bases=self.ai.townhalls.amount,
                        )
                        or self._o517_voidray_fund_expand_override
                        or self._o189_forced_expand
                        or (
                            self._o381_nexus_fund_active
                            and rebuild_preposition_allowed(
                                reason=self._o381_nexus_fund_reason,
                                current_bases=self.ai.townhalls.amount,
                                minerals=self.ai.minerals,
                            )
                        )
                        or (
                            getattr(self, "_o329_latched", False)
                            and self._opp_race == "zerg"
                            and self._ai_build == "timing"
                        ),
                        location=_exp_loc,
                    )
                )
        # 升级(O1/O8/O10):研究交 UpgradeController 并进 MacroPlan 且 prioritize=True ——
        # 研究就绪但买不起时返回 True 截断 plan,SpawnController 暂停花钱 → 资源攒给
        # 研究(O8 长研究预留,Forge/科技建筑一好就点);建筑缺失/前置未就绪时返回 False
        # 不阻塞 plan(不会存款死锁)。前置科技建筑不走它的 auto tech-up(ares TechUp
        # 不查 can_afford,O1 实证),由带守卫的 _build_core_structure 补建(见 update 尾部)。
        # ⚠️ E3 回归:rush_active 期间研究整体让位(不注册)——预留会把 rush 响应包
        # (叉子/塔都在 plan 后续)饿死;rush 解除后自动恢复预留。
        # E3k:开矿攒钱预留期间研究同样让位(Nexus > 研究 > 出兵)。O51:含 pending 等待期。
        # O134-②(o133 局2 实证):地面保底未达 → 研究不得截断产兵 —— 局2
        # cyber 就绪(~400)后 UC prioritize=True 为空军升级攒钱、每帧截断
        # plan,SpawnController 拿不到帧也拿不到矿(矿恒 0-50,气 2900 烂着),
        # 叉卡 1 直到 525 波;floor 未达时 prioritize 翻假(研究买得起才点)
        _pf0 = self._flow.pre_fleet
        _floor_unmet = (
            # O144-③:floor 未激活(纯运营局)→ 不干预 UC 优先级
            self._floor_active
            and ground_floor_unmet(
                _pf0 is not None,
                self._transition_active,
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
                + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.STALKER),
                (_pf0.cap + _pf0.cap2) if _pf0 else 0,
            )
        )
        _carrier_support_active = carrier_support_package_active(
            flow_name=self._flow.name,
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            first_fleet_seen=self._first_fleet_seen(),
        )
        _observer_support_active = _carrier_support_active or (
            self._flow.name == "carrier"
            and self._opp_race == "zerg"
            and self._ai_build == "macro"
            and self.ai.time >= 340.0
        )
        _carrier_support_cannon_cap_active = carrier_support_cannon_cap_active(
            flow_name=self._flow.name,
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
        )
        if (
            _carrier_support_cannon_cap_active
            and not self._terminal_cleanup_production_active()
        ):
            _carrier_support_cannon_limit = self._dynamic_cannon_budget()
            _all_cannons = [
                s for s in self.ai.structures
                if s.type_id == UnitID.PHOTONCANNON
            ]
            _unfinished_cannons = sorted(
                (s for s in _all_cannons if not s.is_ready),
                key=lambda s: s.build_progress,
            )
            _tracker = self.manager_mediator.get_building_tracker_dict
            _cannon_routes = [
                (tag, info) for tag, info in list(_tracker.items())
                if info[TRACKER_ID] == UnitID.PHOTONCANNON
            ]
            _zero_tower_bases = sum(
                1 for th in self.ai.ready_townhalls
                if not any(
                    c.position.distance_to(th.position) < 12
                    for c in _all_cannons
                )
            )
            _cannon_cleanup_cap = cannon_survival_rebalance_cap(
                base_cap=_carrier_support_cannon_limit,
                zero_tower_bases=_zero_tower_bases,
            )
            if self._opp_race == "zerg" and self._ai_build == "macro":
                # O537:价值帽不主动拆沉没防御；只限制后续有效投资。
                _cancel_routes, _cancel_structures = 0, 0
            else:
                _cancel_routes, _cancel_structures = cannon_surplus_cancel_plan(
                    entities=len(_all_cannons),
                    unfinished_entities=len(_unfinished_cannons),
                    workers_en_route=len(_cannon_routes),
                    cap=_cannon_cleanup_cap,
                )
            for _tag, _info in _cannon_routes[:_cancel_routes]:
                self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ] -= 1
                _tracker.pop(_tag, None)
                if (_worker := self.ai.workers.find_by_tag(_tag)) is not None:
                    self.manager_mediator.assign_role(
                        tag=_tag, role=UnitRole.GATHERING
                    )
                    if self.ai.mineral_field:
                        _worker.gather(self.ai.mineral_field.closest_to(_worker))
            for _cannon in _unfinished_cannons[:_cancel_structures]:
                _cannon(AbilityId.CANCEL_BUILDINPROGRESS)
            if (
                (_cancel_routes or _cancel_structures)
                and self.ai.time - self._o443_cannon_cancel_log_ts > 5.0
            ):
                self._o443_cannon_cancel_log_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O443:塔硬帽主动回收"
                        f"(撤派{_cancel_routes},取消在建{_cancel_structures})"
                    ),
                })
        if (
            not _rebuild_nexus
            and not self._o381_nexus_fund_active
            and carrier_support_tech_priority(
                active=_carrier_support_active,
                archive_present_or_pending=self._structure_present_or_pending(
                    UnitID.TEMPLARARCHIVE
                ),
            )
        ):
            # O441:通用upgrade_tech_buildings在update尾部，F2/扩产已先花矿。
            # 前移Twilight→Archive注册；tech progress/can_afford由原守卫统一处理。
            await self._build_core_structure(UnitID.TWILIGHTCOUNCIL)
            await self._build_core_structure(UnitID.TEMPLARARCHIVE)
        _observer_chain_waits_for_sg = (
            zerg_macro_observer_chain_waits_for_stargate(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                stargate_present_or_pending=bool(
                    self.manager_mediator.get_own_structures_dict[
                        UnitID.STARGATE
                    ]
                ),
                detection_threat=(
                    self._detection_threat_latched
                    or any(
                        u.type_id in {
                            UnitID.LURKERMP,
                            UnitID.LURKERMPBURROWED,
                            UnitID.WIDOWMINE,
                            UnitID.WIDOWMINEBURROWED,
                            UnitID.DARKTEMPLAR,
                            UnitID.BANSHEE,
                        }
                        for u in self.ai.enemy_units
                    )
                ),
            )
        )
        if (
            not _rebuild_nexus
            and not self._o381_nexus_fund_active
            and not _observer_chain_waits_for_sg
            and carrier_support_robo_priority(
                active=_observer_support_active,
                robo_present_or_pending=self._structure_present_or_pending(
                    UnitID.ROBOTICSFACILITY
                ),
            )
        ):
            await self._build_core_structure(UnitID.ROBOTICSFACILITY)
        _ready_idle_archives = [
            ta for ta in self.manager_mediator.get_own_structures_dict[
                UnitID.TEMPLARARCHIVE
            ]
            if ta.is_ready and ta.is_idle
        ]
        if carrier_support_storm_direct_research_needed(
            active=_carrier_support_active,
            archive_ready_idle=bool(_ready_idle_archives),
            storm_pending_or_complete=self.ai.pending_or_complete_upgrade(
                UpgradeId.PSISTORMTECH
            ),
            can_afford=self.ai.can_afford(UpgradeId.PSISTORMTECH),
        ) and zerg_macro_carrier_floor_spending_allowed(
            fund_active=self._codrive_carrier_floor_fund_active,
            purpose="upgrade",
        ):
            _ready_idle_archives[0].research(UpgradeId.PSISTORMTECH)
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O453:Archive就绪直研灵能风暴",
            })
        _support_fleet_onfield = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            )
            + self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            )
        )
        if zerg_macro_stargate_floor_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            stargates=(
                sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.STARGATE
                )
                + self.manager_mediator.get_building_counter[UnitID.STARGATE]
            ),
            fleet_onfield=_support_fleet_onfield,
            minerals=self.ai.minerals,
            vespene=self.ai.vespene,
            fleet_beacon_ready=any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.FLEETBEACON
                ]
            ),
        ) and zerg_macro_carrier_floor_spending_allowed(
            fund_active=self._codrive_carrier_floor_fund_active,
            purpose="production",
        ):
            _rc_o450 = self._dispatch_structure(
                UnitID.STARGATE, self.ai.start_location, critical=True,
                max_on_route=zerg_macro_stargate_route_cap(self.ai.minerals),
            )
            if _rc_o450 == "dispatched":
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O450:Zerg Macro五星门产能地板",
                })
        _upgrades = self._flow.upgrade_ids()
        # 空军攻防优先；灵能风暴由独立研究路径及队列兜底。
        if (
            _carrier_support_active
            and UpgradeId.PSISTORMTECH not in self.ai.state.upgrades
        ):
            _upgrades = [*_upgrades, UpgradeId.PSISTORMTECH]
        if self._opp_race == "zerg" and self._ai_build == "macro":
            _upgrades = [u for u in _upgrades if zerg_macro_upgrade_kept(u.name)]
        # O368-①b(o367 尸检):FB 破产分支 —— no_money 自救 ≥3 连击
        # 期间升级(无论贵贱)全停,矿/气全部留给 FB 钉点;保命塔除外
        # 条款在防御侧,升级无豁免。FB 落成/threat 自动解除。
        if (
            self._fb_bankrupt
            or self._o380_cannon_fund_active
            or self._o381_nexus_fund_active
            or zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active, "upgrade"
            )
            or zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "upgrade"
            )
            or self._first_cannon_route_wait_active()
            or terran_post_rebuild_recovery_active(
                self._opp_race,
                self.ai.time,
                self._o383_post_rebuild_until,
            )
        ):
            _upgrades = []
        # O360-②(o359b 尸检):FB 基金窗内 ≥200 矿升级让位 —— 空军 2 攻/
        # 2 防级升级一笔顶大半座 FB,是 FB no_money 的帧级抽水机之一;
        # <200 的便宜升级与窗外一切升级照常。calculate_cost 支持 UpgradeId。
        if self._fb_fund_window and _upgrades:
            _upgrades = [
                u
                for u in _upgrades
                if fb_fund_upgrade_kept(
                    True, self.ai.calculate_cost(u).minerals
                )
            ]
        if (
            _upgrades
            # O103-①:过渡期全程停研究(接触式 rush_active 60s 解除后 UC 恢复
            # 预留会把守窗叉子饿死 —— o102 局3/局5 兵营空转 26s 根因)
            and not research_paused_for_rush(self._rush_active, self._transition_active)
            and not _rebuild_nexus
            and not _expand_holding
            and zerg_macro_carrier_floor_spending_allowed(
                fund_active=self._codrive_carrier_floor_fund_active,
                purpose="upgrade",
            )
            and not _sprint  # O129:冲刺期研究停(链外开销)
        ):
            # 每项独立尝试：ares 对缺失研究建筑或未满足前置的项目会直接
            # 返回 False，整表交给一个 controller 会让该项挡住后续可研究项。
            for _upgrade in _upgrades:
                macro_plan.add(UpgradeController(
                    [_upgrade],
                    base_location=self.ai.start_location,
                    auto_tech_up_enabled=False,
                    prioritize=not _floor_unmet,  # O134-②:见上
                ))
        # 兵种配方从 flows.yml 当前流派读(spawn_dict 只含 proportion>0 的兵种)。
        # freeflow_mode 按流派配置:多兵种流派必开(true=配比只当优先序不当上限),
        # 否则兵力在精确配比点永久死锁(C3c 诊断出的 stalker 停产第二根因)。
        # E3b: rush_active 期间 spawn_target 从前线切回防守 —— 前线折跃点=敌群方向,
        # 响应兵种一落地就进狗群分批送死(trickle);平时才用 F1 前线投送。
        # B4 防守三角:防守落点不再是基地中心 —— 分矿承压折跃被攻击的分矿
        # (② sharpy 防御性折跃),主基承压折跃坡口顶端下 4 格集结点
        # (① sharpy PlanHeatDefender),见 _rush_spawn_target。⚠️ 未验证
        # O56(o55b game_01 实证):持有期不再冻出兵 —— 饱和农民(≥16/矿)让 want_expand
        # 在中局常驻,SpawnController 被 _expand_holding 冻结:3200 气烂在银行、
        # 4 星门闲置、只有 1 航母,波次一波波磨死我们。矿的敌人是建筑(塔/科技,
        # 已被 O43/O50 冻),不是部队 —— 航母本来就是赢的方式,舰队 > 下一矿。
        # E3k 原意(Nexus 不排在叉后)由 rush 门保留(rush 期 SpawnController 照停)。
        # O126-②:六道闸统一仲裁(优先级:首叉冲刺>叉子保底>GW链>forge/塔>
        # 科技>扩张);O126-①:叉子保底(空闲GW+矿≥100+需要地面)凌驾一切
        # 预留 —— o125 局1:GW1 完工撞上 forge+GW2 抢矿,首叉拖 15s
        # O135(o134 系列 0-5 尸检):暂停型预留体系整体证伪 —— 预留不再
        # 暂停产兵(攒钱期间建筑照吃 = 兵营空转死锁,o134 局1:42 农 2 GW
        # 就绪 t=542 仅 3 叉)。SpawnController 永动,攒钱只暂停建筑注册
        # (F2/水晶侧闸门保留);仅剩基地清零应急(rebuild_nexus)停产
        _ground_army_now = (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
            + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.STALKER)
        )
        # O366-④a(o365a g3 实证):expand_reserve 威胁豁免 latch ——
        # o365a g3 在 599s 敌压境时 expand_reserve 仍锁死地面(兵力
        # ={});敌可见 supply >30 或 t>500 强制豁免(滞回:<20 恢复)。
        _o366_enemy_supply = sum(
            self.ai.calculate_supply_cost(u.type_id)
            for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
        )
        self._o366_expand_exempt = zt_expand_reserve_exempt(
            _o366_enemy_supply, self.ai.time, self._o366_expand_exempt
        )
        _spawn_pause = spawn_pause_reason(
            rebuild_nexus=(
                _rebuild_nexus
                or _base_rebuild
                or self._o381_nexus_fund_active
            ),
            expand_holding=self._expand_holding,
            is_zerg_timing=(
                self._opp_race == "zerg" and self._ai_build == "timing"
            ),
            nexus_unstarted=self.ai.not_started_but_in_building_tracker(
                UnitID.NEXUS
            ),
            minerals=self.ai.minerals,
            nexus_price=self.ai.calculate_cost(UnitID.NEXUS).minerals,
            # O298-②:expand_reserve 敌情闸(与 O296-① carrier 闸同口径)
            enemy_supply=_o366_enemy_supply,
            own_supply=float(self.ai.supply_army),
            # O366-④a:威胁豁免闸(上置 latch,带滞回)
            expand_reserve_exempt=self._o366_expand_exempt,
            # O307-②:地面保底闸 —— 低于 12 supply(≈6 兵)不停产攒 Nexus。
            ground_supply=2.0 * _ground_army_now,
            # O224:transition 期 zealot 吃光 SG/FB 资金窗(SG ~500s/首舰 620+)。
            # 防御已立(t≥240+塔≥2)且 SG/FB 缺失 → 停产攒钱,买得起即恢复。
            # O226(o222-lane2 game_04 实证):塔≥2 门太严(本局塔 1 拖到 281s,
            # O110 SG 自救 no_money),降到 塔≥1 提前开攒,等 O216i 门开就有钱。
            tech_saving=(
                self._opp_race == "zerg"
                and self._ai_build == "timing"
                and self._transition_active
                and self.ai.time >= 240.0
                and self._cannons_ready_peak >= 1
                and (
                    not self._structure_present_or_pending(UnitID.STARGATE)
                    or not self._structure_present_or_pending(UnitID.FLEETBEACON)
                )
            ),
            tech_price=(
                150.0
                if not self._structure_present_or_pending(UnitID.STARGATE)
                else 300.0
            ),
            # O240:气烂 ≥800 且航母配比落后(航母 < 暴风/6)时攒 350 矿点航母;
            # 航母在产/配比达标即恢复产线(自校正)。
            # O294-②(o293a game_04 实证):主基决死窗(敌 28-31 地面、地面兵 3、
            # SG 已毁)停产攒航母=自杀 —— 预留要有就绪 SG(产得出)+ 非急性
            # 威胁期(停得起)才成立。
            carrier_saving=(
                self._opp_race == "zerg"
                and self._ai_build == "timing"
                and not self._transition_active
                and self.ai.vespene >= 800.0
                and self._fb_entities_now > 0
                and carrier_reserve_ok(
                    sg_ready=any(
                        s.is_ready
                        for s in self.manager_mediator.get_own_structures_dict[
                            UnitID.STARGATE
                        ]
                    ),
                    threat_active=self._threat_active,
                    # O295-②(o294a game_02 实证):threat 侦测滞后,E9 翻旗前
                    # 76-supply 波已在途仍停产 —— 敌可见 supply > 我方军队
                    # supply 时产线永不停(攒钱是波间隙特权)。
                    enemy_supply=sum(
                        self.ai.calculate_supply_cost(u.type_id)
                        for u in self.ai.enemy_units
                        if not u.is_structure and is_combat_type(u.type_id)
                    ),
                    own_supply=float(self.ai.supply_army),
                )
                and (
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                    + cy_unit_pending(self.ai, UnitID.CARRIER)
                )
                < max(
                    1,
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST
                    )
                    // 6,
                )
            ),
            # O245e 的 immortal_reserve 已废弃(O245e-lane1 game_02 实证:
            # 停产期间塔/探机照抽,275 永远攒不出、地面 0 败亡);
            # 不朽者改用 spawn dict 首位优先序(_effective_spawn O245 块)。
            immortal_saving=False,
        )
        if zerg_macro_third_fund_pauses_spawn(
            fund_active=_zerg_third_fund
        ):
            _spawn_pause = _spawn_pause or "zerg_macro_third_fund"
        if self._o380_cannon_fund_active:
            _cannon_fund_ground = sum(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=uid, include_pending=False
                )
                for uid in (
                    UnitID.ZEALOT, UnitID.STALKER,
                    UnitID.IMMORTAL, UnitID.ARCHON,
                )
            )
            if new_base_cannon_fund_pauses_spawn(
                fund_active=True,
                ground_defenders=_cannon_fund_ground,
                minerals=self.ai.minerals,
            ):
                _spawn_pause = _spawn_pause or "new_base_cannon_fund"
        if zerg_macro_voidray_rebuild_blocks_spending(
            self._o508_voidray_rebuild_fund_active, "spawn"
        ):
            _spawn_pause = "voidray_rebuild_fund"
        if zerg_macro_primary_rebuild_blocks_spending(
            self._o523_primary_rebuild_fund_active, "spawn"
        ):
            _spawn_pause = "primary_rebuild_fund"
        if self._codrive_carrier_floor_fund_active:
            _spawn_pause = "carrier_floor_fund"
        if self._first_cannon_route_wait_active():
            _spawn_pause = "first_cannon_route_wait"
        if terran_precontact_ground_pause(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            contact_seen=self._o383_terran_contact_seen,
            now=self.ai.time,
            ground_count=_ground_army_now,
        ):
            _spawn_pause = _spawn_pause or "terran_precontact_ground_cap"
        if _spawn_pause is None:
            macro_plan.add(
                SpawnController(
                    army_composition_dict=self._effective_spawn(),
                    spawn_target=(
                        # O210:transition/timing 冲刺期地面兵也走防守集结点,
                        # 避免小股折跃到前线被虫群分批吃掉(trickle)。
                        self._rush_spawn_target() if (
                            self._rush_active
                            or self._transition_active
                            or self._timing_sprint
                        ) else self._front_point()  # F1: 折跃向前线(非主基地),配合前线水晶塔远程投送
                    ),
                    freeflow_mode=self._flow.freeflow,
                )
            )
        elif self.ai.time - getattr(self, "_spawn_pause_logged_at", 0.0) > 30.0:
            # O126-①:暂停簿记 —— 哪道闸停的,30s 节流,下轮尸检直接读
            self._spawn_pause_logged_at = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O126:产兵暂停={_spawn_pause}(矿{self.ai.minerals:.0f},地面{_ground_army_now})",
            })
        # 运营指挥·通用建筑杠杆 build=<结构>（expand=yes = build=nexus 别名）
        _order = getattr(self.ai, "steer_order", None) or {}
        self._handle_manual_build(_order, macro_plan)
        self.ai.register_behavior(macro_plan)

        # O83-O87 舰队饥饿信号(全帧算一次,三处共用:F2 塔目标 O87 / 追加产能
        # O86 / FB 豁免 O83+O85):气银行 ≥600 + 无 FB + 有星门 + 科技链含 FB。
        # 容量口径(已有+在建星门)拦花钱 —— 星门群会在首座就绪前一起排队
        # (n5m-terran-power game_04),只数就绪的拦不住;就绪口径救 FB(FB 需
        # 就绪星门)。
        # O167:就绪口径阈值 600→400,8 农民开局气收入低但星门就绪后仍要尽快
        # 把气转成 FleetBeacon,避免气烂银行、星门空转。
        _sg_all = self.manager_mediator.get_own_structures_dict[UnitID.STARGATE]
        _fb_pending = self._structure_present_or_pending(UnitID.FLEETBEACON)
        _fb_in_core = UnitID.FLEETBEACON in self._flow.core_structure_ids()
        # O172/O173:用「无 FB 实体」(不含 pending)判断舰队饥饿——o172 game_01
        # 实证 FB 工人被 O11 反复释放,pending 为真但实体永远落不了地,导致原
        # present_or_pending 门被绕过,三矿/过量电池照样建。
        # O175:building_counter 含 pending,不能直接当「实体」;pending-but-stuck
        # 时 still 无实体,必须用真正落成/在建中的建筑计数。
        _fb_entities_now = len(
            self.manager_mediator.get_own_structures_dict[UnitID.FLEETBEACON]
        )
        _fb_structures_now = (
            _fb_entities_now
            + self.manager_mediator.get_building_counter[UnitID.FLEETBEACON]
        )
        # O216d:把实体计数挂到实例,供追加产能/塔帽读取,避免 FB pending 期间被星门抽干。
        self._fb_entities_now = _fb_entities_now
        self._fb_structures_now = _fb_structures_now
        # O366-①c(o365 双 lane 尸检):FB 就绪边沿簿记 —— 落成后 60s
        # 内 F2 主基 target 临时 +2(fb_arrival_guard_active,见 F2 段);
        # FB 被拆(实体归零)销账,重建落成重新起窗。
        if any(
            s.is_ready
            for s in self.manager_mediator.get_own_structures_dict[
                UnitID.FLEETBEACON
            ]
        ):
            if self._fb_completed_at is None:
                self._fb_completed_at = self.ai.time
            # O372-②(o371b g2 尸检):FB 曾落成簿记 —— 被拆后重建
            # latch 触发分支(fb_rebuild_latch_needed)的前提。
            self._fb_ever_completed = True
        else:
            self._fb_completed_at = None
        if _fb_entities_now == 0:
            if self._fb_missing_since is None:
                self._fb_missing_since = self.ai.time
        else:
            self._fb_missing_since = None
        # O173/O175:pending 抖动让「当前无实体」每秒翻板;要求连续 5s 无真正
        # 实体才视为缺失,避免一帧 pending 就打开三矿/电池开关。
        _fb_truly_missing = (
            _fb_in_core
            and _fb_entities_now == 0
            and self._fb_missing_since is not None
            and self.ai.time - self._fb_missing_since >= 5.0
        )
        # O175:稳定信号挂到实例,供 _want_dynamic_expand / _spend_bank 读取,
        # 避免三矿门/滚雪球门再用含 pending 的本地计算。
        self._fb_truly_missing = _fb_truly_missing
        # O176(o175-vh-zerg-power game_01 实证):FB 已派工但钱被 F2/追加星门
        # 抽干,工人干等 160s+。无真正实体且买不起时强制让位,比 truly_missing
        # 更早生效,也不影响正常 43s 建造(有钱即不触发);FB 被摧毁后同样生效。
        self._fb_waiting = (
            _fb_in_core
            and _fb_entities_now == 0
            and not self.ai.can_afford(UnitID.FLEETBEACON)
        )
        # O360-②(o359b 尸检):FB 专项基金窗 —— SG 就绪且 FB 无实体期间
        # 抑制探机(农≥28)/第 3+ 座塔/≥200 矿升级,把资金窗让给 FB 钉点
        # (o359b O110 自救 3 局 ×10 全 no_money:塔/探机/升级帧级插队)。
        # 90s 超时强制按现状派工一次后关窗(O106 死锁教训:超时+threat
        # 豁免,非全局暂停);FB 实体落成/被拆重建自动开新一轮。
        # O362-④(o361b 尸检):开窗加资源路径(气≥400 且(矿≥150 或窗
        # 已开))—— o361b 窗开 5 次零成交:矿 <200 时 FB 永远买不起,
        # 不看资源的窗白压经济;窗内追加抑制 trickle 兵营单位(_effective_
        # spawn)/第 2+ 星门(O326)/45s 凑不够矿强制停探机(_probe_yield)。
        # O367-①(o366 双 lane 0/6 尸检):①a 回退 —— sg_started 开窗
        # 触发实证钱序倒错(o366b g1:SG(329)→FB(406)→Nexus(430,
        # 被挤晚 133s),农峰 44 vs 胜局 72),恢复 SG 就绪才开窗;
        # 窗内停气让位一并回退(_rush_gas_stop 段,o366b g1 气 532
        # 淤积、星门空转 170s 实证:窗开→停气禁→气≥400→窗续开,
        # 窗自持)。新增健康监控:窗开期间矿净积累 ≤0(10s 滑窗)
        # 立即关窗放行 30s(o366a g2 三窗零成交纯压经济实证)。
        # O375-⑤b(o374a g1 尸检):FB/二矿硬序 —— g1 FB(285s)抢在
        # 二矿(321s)前落成,基金窗与扩张争矿,二矿 +100s(胜局钱序
        # 221 二矿→309 FB)。二矿未开工(townhalls 含在建口径 <2,
        # 与 O373-③a latch 触发门同判据)不开 FB 基金窗;Nexus 开工
        # 后恢复常态。
        _fb_fund_raw = fb_fund_window(
            sg_ready=any(s.is_ready for s in _sg_all),
            fb_entities=_fb_entities_now,
            fb_in_core=_fb_in_core,
            threat_active=(self._rush_active or self._threat_active),
            timed_out=False,
            vespene=self.ai.vespene,
            minerals=self.ai.minerals,
            window_open=self._fb_fund_window,
        ) and fb_latch_trigger_gated(self.ai.townhalls.amount)
        if _fb_fund_raw:
            if self._fb_fund_since is None:
                self._fb_fund_since = self.ai.time
        else:
            self._fb_fund_since = None
            self._fb_fund_forced = False
            # O367-①:窗关采样台账同步销,下轮开窗重建档
            self._fb_fund_m_sample_t = 0.0
        _fb_fund_timed_out = (
            self._fb_fund_since is not None
            and self.ai.time - self._fb_fund_since >= 90.0
        )
        # O367-①:健康监控 —— 窗开期间每 10s 采样矿量,净积累 ≤0
        # 关窗放行 30s(旧关窗条件只有落成/90s 超时/气<400,买不起
        # 时窗纯压经济);采样台账随窗关清零(上方 else 分支)。
        if _fb_fund_raw and not _fb_fund_timed_out:
            if self._fb_fund_m_sample_t == 0.0:
                self._fb_fund_m_sample_t = self.ai.time
                self._fb_fund_m_sample_v = self.ai.minerals
            elif fb_fund_window_stalled(
                self.ai.minerals - self._fb_fund_m_sample_v,
                self.ai.time - self._fb_fund_m_sample_t,
            ):
                self._fb_fund_stall_until = self.ai.time + 30.0
                self._fb_fund_m_sample_t = 0.0
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O367:FB基金窗10s矿净积累≤0,关窗放行30s"
                        f"(矿{self.ai.minerals:.0f})"
                    ),
                })
            elif self.ai.time - self._fb_fund_m_sample_t >= 10.0:
                # 健康窗(矿在涨)→ 滑窗重采样
                self._fb_fund_m_sample_t = self.ai.time
                self._fb_fund_m_sample_v = self.ai.minerals
        self._fb_fund_window = (
            _fb_fund_raw
            and not _fb_fund_timed_out
            and self.ai.time >= self._fb_fund_stall_until
        )
        if self._fb_fund_window and event_throttle_ok(
            self.ai.time, self._fb_fund_log_ts
        ):
            self._fb_fund_log_ts = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O360:FB基金窗开(矿{self.ai.minerals:.0f},"
                    f"气{self.ai.vespene:.0f})"
                ),
            })
        if _fb_fund_timed_out and not self._fb_fund_forced:
            # 超时强制按现状派工一次(防抑制本身把 FB 钉死),随后关窗。
            # O366-①b:落点同 ZT 钉点 —— 主基塔阵后方锚(_fb_safe_anchor)。
            self._fb_fund_forced = True
            _fb_rc = self._dispatch_structure(
                UnitID.FLEETBEACON,
                self.ai.start_location,
                closest_to=self._fb_safe_anchor(),
                critical=True,
            )
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O360:FB基金窗90s超时,强制派工一次(派工={_fb_rc})",
            })
        # O369-①(o368 双 lane 尸检):FB fund-first latch —— 触发口径
        # 从 O368-①b 的「no_money 连击 ≥3」改 latch 常态生效(o368a
        # 三局基金窗 0 开、O110 连钉 12 次落成 0 次实证:矿 5-756
        # 反复被 Nexus/塔/电池/虚空抢走):SG 就绪且 FB 无实体且非
        # threat 且(矿 <300 或气 <200)即开暂停(升级/SG2/分矿塔/
        # 电池四闸沿用 _fb_bankrupt,保命塔豁免;O369 追加探机(农
        # ≥28)/三矿+让位,见 _build_probes/_want_dynamic_expand)。
        # 兜底触发:no_money **累计** ≥3(不再要求连续,o368a g2
        # rush 常亮把连击打断后再也攒不到 3)或 FB 缺失 >120s(仅
        # SG 就绪+truly_missing 口径,opener 期不误触)。解除去掉
        # rush 常亮屏蔽:只 threat_active 临时解除,rush 期也保
        # latch。①c stall 防死锁:latch 期矿净积累 ≤0 持续 30s
        # 临时解除,60s 后重评估(O367-① 健康监控同教义)。单建筑
        # 窄域暂停(O360/O368 同谱系加强),非全局资金冻结。
        _sg_ready_now = any(s.is_ready for s in _sg_all)
        # O372-①b(o371b g1 尸检):新矿首塔未立 → FB latch 让位 ——
        # g1 的 FB latch 431.5s 抽走 500 资源(攒够 300+200 即
        # critical 钉),正好压掉新矿首塔窗(450s 全矿仅 95 矿,首塔
        # 无款可钉)。任一落成新矿零塔(O367-⑤a 保命塔口径)期间:
        # latch 不触发(下方触发闸)、已激活不钉 FB(钉点分支让位),
        # 150 矿首塔专款优先;首塔立起判据自灭。
        _o372_nb_cannon_missing = any(
            th.position.distance_to(self.ai.start_location) > 5.0
            and not (
                self._opp_race == "zerg"
                and self._ai_build == "macro"
                and self._mining_defense_weight_at(
                    th.position, include_unready_bases=True
                ) <= 0.0
            )
            and new_base_survival_cannon_ok(
                True,
                sum(
                    1 for s in self.ai.structures.ready
                    if s.type_id == UnitID.PHOTONCANNON
                    and s.position.distance_to(th.position) < 12
                ),
                self._in_flight_near(UnitID.PHOTONCANNON, th.position),
            )
            for th in self.ai.townhalls.ready
        )
        # O373-①(o372a g3 尸检):让位死锁三刀 ——
        # a) 超时熔断:g3 三次「首塔未立,latch钉FB让位」(302.7/
        #    353.3/383.3s)循环空转,被让位的首塔因「带电余=0→贴槽
        #    水晶」+「O337派工=no_placement」立不起(204.9→567.1s,
        #    晚 362s),让位无超时/升级出口 → FB 554.5s(vs 基线
        #    377.7s,+177s),舰队全程 0。让位 ≥60s 或首塔 survival
        #    派工连续 no_placement ≥3 → 判链路坏死,让位自灭恢复
        #    critical 钉 FB(fb_yield_deadlock_fuse);首塔立起复位。
        # b) 资金冗余门:矿 ≥400(塔100+FB300)时不让位,二者并行
        #    (g3 基金窗开时矿300气522充足仍让位空转实证)—— 门在
        #    fb_latch_yields_first_cannon 内,下方统一读
        #    _o373_yield_active。
        if not _o372_nb_cannon_missing:
            # 首塔立起 → 熔断台账复位(下轮让位重新计时/连击清零)
            self._o373_yield_fused = False
            self._o373_cannon_np_streak = 0
        _o373_yield_wanted = fb_latch_yields_first_cannon(
            _o372_nb_cannon_missing, self.ai.minerals
        )
        if self._fb_bankrupt and _o373_yield_wanted and (
            not self._o373_yield_fused
        ):
            if self._o373_yield_since is None:
                self._o373_yield_since = self.ai.time
        else:
            self._o373_yield_since = None
        if not self._o373_yield_fused and fb_yield_deadlock_fuse(
            self._o373_yield_since, self.ai.time, self._o373_cannon_np_streak
        ):
            self._o373_yield_fused = True
            self._o373_yield_since = None
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O373:让位死锁熔断,恢复critical钉FB"
                    f"(首塔no_placement连击{self._o373_cannon_np_streak})"
                ),
            })
        _o373_yield_active = _o373_yield_wanted and not self._o373_yield_fused
        # O373-③a(o372b g3 实证):latch 触发门 —— 单矿局(二矿
        # Nexus 无实体无在建,townhalls 含在建口径 <2)不触发
        # latch:g3 387.3s latch 在矿够 Nexus 时抽走 475 矿,二矿
        # 派工 4 轮失败拖到 526.3s(420s 仍单矿)。
        if not self._fb_bankrupt and not self._threat_active and (
            self.ai.time >= self._fb_latch_release_until
        ) and not _o373_yield_active and fb_latch_trigger_gated(
            self.ai.townhalls.amount
        ):
            _latch_missing_s = (
                self.ai.time - self._fb_missing_since
                if (
                    _fb_truly_missing
                    and _sg_ready_now
                    and self._fb_missing_since is not None
                )
                else None
            )
            # O372-②(o371b g2 尸检):重建分支 —— FB 曾落成且实体
            # 归零(被拆)即直接 latch(被拆瞬间锁资金,不等矿 <300
            # 才开攒;g2 重建 O110 自救 ×3 全 no_money 空转 170s
            # 到死实证)。解除沿用 fb_bankrupt_cleared。
            if fb_fund_latch_needed(
                sg_ready=_sg_ready_now,
                fb_entities=_fb_entities_now,
                threat_active=self._threat_active,
                minerals=self.ai.minerals,
                vespene=self.ai.vespene,
            ) or fb_bankrupt_needed(
                self._fb_nomoney_streak, fb_missing_s=_latch_missing_s
            ) or fb_rebuild_latch_needed(
                self._fb_ever_completed, _fb_entities_now, _sg_ready_now
            ):
                self._fb_bankrupt = True
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O369:FB fund-first latch触发"
                        f"(矿{self.ai.minerals:.0f},气{self.ai.vespene:.0f},"
                        f"no_money累计{self._fb_nomoney_streak},"
                        f"缺失{0.0 if _latch_missing_s is None else _latch_missing_s:.0f}s,"
                        f"重建={self._fb_ever_completed})"
                    ),
                })
        # O369-①a:攒够 300+200 即钉 —— latch 期买得起就 critical
        # 钉 FB(tracker 在途即跳过,钉点族 pin fuse 自带 30s 重钉
        # 冷却,不刷屏;落点同 O360 超时强制派工的安全锚)。
        # O370-②a(o369b g3/o369a g3 实证):latch×Nexus 互斥仲裁 ——
        # 二矿未成交(无实体无在建,townhalls 含在建口径)或 Nexus
        # 资金窗独占期,latch 钉 FB 排队等 Nexus 成交(单矿局不得
        # 出现 latch 压过 Nexus 窗:o369b g3 的 511.2s latch 钉压过
        # 498.1s hold,Nexus 假成交两次、二矿晚 230-250s);二矿
        # 成交且窗放行后 latch 钉点先行。
        # O370-③b(o369 尸检):归属埋点 —— 攒够但 tracker 已有在途
        # (成交走其它通道)时打节流事件,Timing lane 3/3 局「攒够
        # 300+200」埋点缺失(验收无据)的修复。
        _o370_second_base_dealt = self.ai.townhalls.amount >= 2
        _o370_fb_in_tracker = (
            self.ai.not_started_but_in_building_tracker(UnitID.FLEETBEACON)
            > 0
        )
        # O373-③b(o372b g3 实证):仲裁结果统一出口 —— O370 判让位
        # 期每帧置旗标,_dispatch_structure 入口堵 FB 一切非 latch
        # 通道(g3 仲裁判了让位,FB 仍经 O110 自救等非 latch 通道
        # 落地实证);latch 钉点只在仲裁放行分支调用,天然不受影响。
        self._o373_fb_pin_yield = not fb_latch_pin_allowed(
            _o370_second_base_dealt, self._o364_nexus_fund_hold()
        )
        # O375-③a(o374b 三局尸检):SG2 预扣 —— o374b latch 提前触发
        # (g1 450.2s/g2 395.1s)囤矿 300+200,SG2 饿死(851.8/871.9/
        # 全程没有 vs o373b 胜局 413.8s)。zerg timing 且 SG1 就绪且
        # SG2 未钉(含在途 <2)时,钉 FB 的可负担口径改「存款 ≥FB+
        # SG2 全款」(fb_latch_pin_afford_ok):SG2 豁免钉点(下方
        # sg2_pre_fb_pin_needed 分支)随时可钉,预扣保证 SG2 钉走后
        # latch 仍能攒回 FB 全款,FB 不被饿死;SG2 在途/落成后预扣
        # 自灭,恢复 300/200 原口径。
        _o375_sg2_reserve = (
            zerg_sg_pin_lane_active(self._opp_race, self._ai_build)  # O376-①
            and _sg_ready_now
            and (
                len(_sg_all)
                + self.manager_mediator.get_building_counter[UnitID.STARGATE]
            ) < 2
        )
        if (
            self._fb_bankrupt
            and _fb_entities_now == 0
            and fb_latch_pin_afford_ok(
                self.ai.minerals, self.ai.vespene, _o375_sg2_reserve
            )
        ):
            if _o370_fb_in_tracker:
                if event_throttle_ok(self.ai.time, self._o370_latch_inflight_ts):
                    self._o370_latch_inflight_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            "O370:FB latch攒够300+200,钉点在途待成交"
                            "(非latch通道)"
                        ),
                    })
            elif _o373_yield_active:
                # O372-①b(o371b g1 实证):新矿首塔未立,latch 钉 FB
                # 让位 —— 150 矿首塔专款优先(触发闸同口径互斥;
                # 30s 节流只节流言)。O373-①:让位死锁熔断/矿≥400
                # 冗余门已在 _o373_yield_active 内合成。
                if event_throttle_ok(self.ai.time, self._o370_latch_inflight_ts):
                    self._o370_latch_inflight_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            "O372:新矿首塔未立,latch钉FB让位"
                            "(首塔专款优先)"
                        ),
                    })
            elif fb_latch_pin_allowed(
                _o370_second_base_dealt, self._o364_nexus_fund_hold()
            ):
                _fb_rc = self._dispatch_structure(
                    UnitID.FLEETBEACON,
                    self.ai.start_location,
                    closest_to=self._fb_safe_anchor(),
                    critical=True,
                )
                if _fb_rc == "dispatched":
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O369:FB latch攒够300+200,critical钉FB",
                    })
            elif event_throttle_ok(self.ai.time, self._o370_latch_inflight_ts):
                self._o370_latch_inflight_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O370:FB latch攒够300+200,排队等Nexus成交"
                        "(二矿未成交,latch让位)"
                    ),
                })
        # O369-①c:latch 健康监控 —— 10s 滑窗采样矿量,零积累起点
        # 累计 30s → 临时解除 60s(攒不动就别压,O367-① 同教义);
        # 采样台账随解除/触发轮换重建。
        if self._fb_bankrupt:
            if self._fb_latch_m_sample_t == 0.0:
                self._fb_latch_m_sample_t = self.ai.time
                self._fb_latch_m_sample_v = self.ai.minerals
            elif self.ai.time - self._fb_latch_m_sample_t >= 10.0:
                if self.ai.minerals - self._fb_latch_m_sample_v <= 0.0:
                    if self._fb_latch_stall_since is None:
                        self._fb_latch_stall_since = self.ai.time
                else:
                    self._fb_latch_stall_since = None
                self._fb_latch_m_sample_t = self.ai.time
                self._fb_latch_m_sample_v = self.ai.minerals
            if fb_latch_stalled(self._fb_latch_stall_since, self.ai.time):
                self._fb_bankrupt = False
                self._fb_latch_release_until = self.ai.time + 60.0
                self._fb_latch_stall_since = None
                self._fb_latch_m_sample_t = 0.0
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O369:FB latch30s矿净积累≤0,临时解除60s"
                        f"(矿{self.ai.minerals:.0f})"
                    ),
                })
        # O368-①b(o367 双 lane 尸检):FB 破产分支解除评估 —— 触发
        # 在 O110 自救与 O369-① latch 常态判据;FB 实体出现(钉下去
        # 了)或 threat 激活即解除,连击计数同步清零重新积累。窄域
        # 暂停(O360 先例),非全局资金冻结。
        # O369-①b:解除只传 threat_active(去掉 rush 常亮屏蔽 ——
        # o368a g2 破产分支 526s 解除后 rush 常亮,latch 再也保不住,
        # FB 到死没落);stall 台账同步销。
        if fb_bankrupt_cleared(_fb_entities_now, self._threat_active):
            if self._fb_bankrupt:
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O368:FB破产分支解除"
                        f"(FB实体={_fb_entities_now},"
                        f"threat={self._threat_active})"
                    ),
                })
            self._fb_bankrupt = False
            self._fb_nomoney_streak = 0
            self._fb_latch_m_sample_t = 0.0
            self._fb_latch_stall_since = None
        # O368-④(o367 双 lane 尸检):Nexus 落成时刻台账 —— 新基地
        # 保命塔硬兜底(④a F2 target 下限/④c 60s 无塔告警)的 age
        # 口径;基地被拆 key 保留(重建同点位重置为新落成,语义正确)。
        for _th in self.ai.townhalls.ready:
            self._nexus_ready_at.setdefault(
                (round(_th.position.x), round(_th.position.y)), self.ai.time
            )
        # O354-②(o353 五局尸检):母舰资金窗 —— 母舰出门槛除 can_afford
        # 外全满足(FB 就绪/t≥700/舰队≥3/气≥400/经济门/无母舰)且矿 <400
        # 时开窗,O260 暴风兜底与塔/电池钉点让位母舰资金(矿被 O260/塔/农
        # 每帧吃光,母舰 0/5);矿 ≥400 或条件失效自动关窗。窄域优先级修正。
        # O355-①(o354 六局尸检):气门 600→400(与 O260 的 500 泄气闸
        # 死锁,气永被压在 600 下,母舰 0/9);窗内追加探机让位(O355-①,
        # 见 _build_probes)。
        # O358-③(o357 尸检):开窗加矿 ≥300 判据 —— o357a g3 空窗 60s
        # (气够矿 <300 买不起),塔链让位期分矿被压掉四矿;窗改
        # 「攒够了才开」(矿 300-400 冲刺窗),<300 不抑制防御链。
        # O359-④(o358 六局尸检,母舰 0/6 实锤):O358-③ 的 300 矿底
        # 对奢侈品抑制构成死锁 —— 矿恒 <300 → 窗不开 → O260/O239
        # 不抑制 → 矿永远攒不到 400(o358b g2 矿峰值 250/1040-1319s)。
        # 拆两档:_ms_window = 奢侈品档(O260/O239/舰队新单/探机让位,
        # 抑制它们就是攒钱手段,无矿底);_ms_window_defense = 防御档
        # (塔/电池钉点,保 300 矿底,o357a g3 空窗掉四矿的初衷不动)。
        self._ms_window = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and mothership_window_open(
                fb_ready=_fb_entities_now > 0,
                now=self.ai.time,
                fleet_count=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                ),
                vespene=self.ai.vespene,
                bases=self.ai.townhalls.amount,
                workers=self.ai.supply_workers,
                motherships=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.MOTHERSHIP
                    )
                    + cy_unit_pending(self.ai, UnitID.MOTHERSHIP)
                ),
                minerals=self.ai.minerals,
                min_minerals=0.0,
            )
        )
        self._ms_window_defense = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and mothership_window_open(
                fb_ready=_fb_entities_now > 0,
                now=self.ai.time,
                fleet_count=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                ),
                vespene=self.ai.vespene,
                bases=self.ai.townhalls.amount,
                workers=self.ai.supply_workers,
                motherships=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.MOTHERSHIP
                    )
                    + cy_unit_pending(self.ai, UnitID.MOTHERSHIP)
                ),
                minerals=self.ai.minerals,
            )
        )
        _fleet_starved_capacity = (
            fleet_gas_starved(
                vespene=self.ai.vespene,
                fb_present_or_pending=_fb_pending,
                stargates=len(_sg_all),
                fb_in_core=_fb_in_core,
            )
            # O168e:FB 是 fleet 产出的硬性前置，FB 未建时一律视为舰队饥饿，
            # 阻止追加星门/塔把 300/300 的资金窗吃掉。
            or (_fb_in_core and not _fb_pending)
        )
        _fleet_starved = fleet_gas_starved(
            vespene=self.ai.vespene,
            fb_present_or_pending=_fb_pending,
            stargates=len([s for s in _sg_all if s.is_ready]),
            fb_in_core=_fb_in_core,
            min_vespene=400.0,
        )

        # F2: 按局势铺防御塔(B+F+Cannon)——框架自动建 forge + 光子炮 + 护盾电池并补前置科技。
        # E2: 配了 expansion_cannons 的流派塔数动态化(min + 敌可见作战单位//4,封顶 max),
        # 每帧重算重注册,ProtossStaticDefence 参数本就支持每帧变。
        # O19:到位可负担才注册 —— ares ProtossStaticDefence→BuildStructure 全程不查
        # can_afford,钱不够也派农民钉在塔点等钱(e7e8 bench idle_builder 最大头:
        # PHOTONCANNON 9-21 次/局)。守卫后不派而非派了再撤(农民照采,塔起建时间不变,
        # E4c 撤回循环前科不存在这个问题)。
        # O19 二轮(o19fix 复验):守卫只挡注册瞬间,收入高时恒真——派工后钱被
        # warp-in/航母抽干 → 钉 6s → O11 撤回 → 下帧守卫又过 → 再派(循环,
        # 同 tag 反复 episode)。加撤回冷却:15s 内被 O11 撤过塔工 → 不注册。
        # O41(game_01 实证):开矿攒钱预留期间 F2 铺塔也让位 —— 预留期存款高,
        # dispatch_viable 恒真,塔持续抽干 Nexus 基金(二矿等钱 5 次、拖到 t=550 才落地,
        # 落地 45s 被 10 分钟波推平)。E3k 注释本意「Nexus 不排在塔后」,
        # 但 F2 注册在 MacroPlan 之外从没接预留闸 —— 这里补上(威胁响应 E9 不受限:
        # 敌压境时塔优先级仍高于开矿)。
        # O50(o49 game_01 实证):闸门从「预留中(买不起)」放宽到「想要开矿中」 ——
        # 银行到 400 的瞬间 can_afford=true → 预留翻 false → 塔抢在 Nexus 开工前
        # 吃掉银行(8 塔 vs 200s 开不出的二矿,振荡泄漏)。开矿意图期间(到 Nexus
        # 开工为止)一律不铺新塔,威胁仍例外。
        # O74(n5c 两连崩实证):例外补上 rush/持有期 —— O71 判 rush 后恰是持续
        # 开矿窗(t=330-550 三矿),每帧都被 _expand_holding 拦下,塔链全程不注册
        # (持有 3.9 分钟,接触时自然只有 1 塔,18 枪兵直接穿)。
        # O98-②(o97 局1/3/4/5 实证):vs Zerg 侦查断链兜底 —— 探机被截杀时
        # t≥120 仍无 verdict 且无接触确认 → 按疑似 rush 先启动节制版防御链
        # (F2 target=1:forge+首塔);verdict 落地或接触确认即翻假交还。
        # O100-④:失联即 presumed(不等 120)。计算已前移到 AutoSupply 闸处(O103-③)。
        # O118-①/O127-①:presumed 防御链手动版(forge 直补+手动首塔),
        # 绕开 PSD 的 per-base 水晶(200 矿买在 forge 前面,o117 局1/局3 实证);
        # 接触/威胁后回落 F2 正常链(满编塔阵)。
        # O128-①(o127 局2 实证):手动链窗口从「presumed 且非 rush」扩到
        # 「防御紧急且 forge 未就绪且未接触」—— 局2:早评 rush(t=81)置
        # rush_active 后手动链即退出,PSD 接管先拍它的水晶(200 矿),
        # forge 拖到 137;forge 就绪/首塔落地即交还 F2(只赛首波)。
        _presumed_manual = (
            (
                _presumed_rush
                or (
                    self._defense_urgent
                    and not any(
                        s.is_ready
                        for s in self.manager_mediator.get_own_structures_dict[
                            UnitID.FORGE
                        ]
                    )
                )
            )
            # O316-②(o315b game_01 实证):presumed 窗不再要求 _sprint ——
            # 55s presumed 启动后 sprint 未激活时手动链整段停摆,首塔
            # 零派工尝试 55→301s(塔 281s 才落地,波 281s 同帧到脸)。
            # presumed/defense_urgent 本身就是防御紧急信号,手动链串行
            # (forge→供电→首塔)与 F2 的重复由 O286 全口径计数兜底。
            and not self._threat_active
            # O202:CarrierOpenerZergRush 早期由 build order 自己铺 forge+双塔,
            # 手动链不抢资源,避免把二塔拖到 5 分钟后。
            and not self._carrier_rush_opener_early()
            # O329-④/O332-①:ZT 主基防御链全程噤声(司令拍板:放弃主基
            # 分散铺塔;o331 实证 Nexus 开工前 presumed 链已在主基铺
            # 3-5 塔抽干钉点资金窗)。forge 由 opener 18 步负责,塔链
            # 在分矿(O329-③)。rush 确认(fuse)即恢复主基防御。
            and not (
                self._opp_race == "zerg"
                and self._ai_build == "timing"
                and not self._rush_confirmed
            )
        )
        if _presumed_manual:
            await self._presumed_defense_chain()
        # O257-①(o256 双 lane 0-10 尸检):ZT unknown 窗(verdict=unknown,
        # t≥200)坡口墙造到封口为止 —— presumed 在 ~80s 解除后墙链停摆,
        # 死窗波(9蟑螂+11狗,~30 supply,305-320s 到脸)无墙可挡,塔/叉/追猎
        # 全组合实测守不住(o252-o256 累计 0-38)。物理封口 + 塔/电池墙后
        # 输出是 rush 局已验证的解;波到脸(threat)即停工转防守。
        # O257-① 墙链曾于 O261-② 关断(o258/o260 双系列实证:墙 400 矿在
        # 261-330s 资金窗挤死塔3与 SG)。
        # O289(2026-08-16 司令拍板 A 案重开)再证伪:o289 双 lane 0-10,
        # 墙 GW 261-369s 反复「派→等→撤→再派」 churn(o289b-g01),
        # one_base×2 —— 墙在资金窗抢钱、二矿开不出,o258 旧证据成立,
        # 重新关断(缝位堵件 combat wall_hold 分支不花钱,保留)。
        if False and (  # noqa: SIM115 — 关断备查,勿删(o289 尸检证据)
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and _unknown_defense
            and not _presumed_manual
            and not self._threat_active
            and self._structure_present_or_pending(UnitID.STARGATE)
            and self._wall_slots(force=True) is not None
            and not self._wall_sealed
        ):
            self._wall_build_chain(self.ai.start_location, force=True)
        # O179/O181:舰队总规模(就绪+在建)在 F2 注册判断与塔目标分支都要读,
        # 提到 if 链之前,避免 UnboundLocalError 并减少重复计算。
        _fleet_total_now = (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
            + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
            + cy_unit_pending(self.ai, UnitID.TEMPEST)
            + cy_unit_pending(self.ai, UnitID.CARRIER)
        )
        # O324-②(o315b/o316a/o321b/o323b 四局同一模式实证):银行熔断 ——
        # 矿 485-1340 烂在银行 + 主基就绪塔 <3,资金预估守卫(dispatch_viable
        # 的收入投影)在「大钱已在手」时仍按流量判穷,塔永远等下一帧。
        # 存款 ≥500 就是支付能力本身,熔断注册+守卫,塔先落地再算账。
        _ready_cannons_main = sum(
            1 for s in self.ai.structures.ready
            if s.type_id == UnitID.PHOTONCANNON
            and s.position.distance_to(self.ai.start_location) < 25
        )
        _bank_rot = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self.ai.time >= 240.0
            and self.ai.minerals >= 500.0
            and _ready_cannons_main < 3
        )
        # O220(o217-lane2 game_02 实证):任一就绪基地 0 就绪塔 = 无防基地,
        # dispatch_viable 资金守卫在矿 20-70 振荡期永远不过 → 新矿落成 100s
        # 零塔被 4 地面抄家。无防基地 F2 必须注册(钉点几秒 > 裸奔 100s)。
        _defenseless_base = any(
            sum(
                1 for s in self.ai.structures.ready
                if s.type_id == UnitID.PHOTONCANNON
                and s.position.distance_to(th.position) < 12
            ) == 0
            for th in self.ai.ready_townhalls
        )
        if (
            (
                self._should_build_defense(_order)
                or (_presumed_rush and not _presumed_manual)
                # O133-③:unknown 判决保守防御(presumed 同级,F2 target 2 塔)
                or _unknown_defense
                # O133-②:timing 冲刺期 F2 强制注册(不管清净/威胁,波必来)
                or self._timing_sprint
                # O220:无防基地强制注册(豁免下方 dispatch_viable 守卫)
                or _defenseless_base
                # O324-②:银行熔断(矿≥500+塔<3,存款本身就是支付能力)
                or _bank_rot
            )
            # O506:O503只包住手工O337/F2入口，框架PSD仍在O403后
            # 把炮塔15→26。整段注册统一服从生产终结latch。
            and terminal_cleanup_static_guard_allowed(
                self._terminal_cleanup_production_active()
            )
            and not zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active,
                "static",
                minerals=self.ai.minerals,
                mineral_cost=150.0,
                reserve=self._voidray_rebuild_mineral_reserve(),
            )
            and not zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "static"
            )
            # O321(A 案):ZT opener 执行期 F2 整段噤声 —— 重写后的
            # CarrierOpenerZergTiming 自带完整防御链(forge+双塔+双电池+
            # 双兵营),presumed/unknown/sprint/无防各入口都会让 PSD 与
            # runner 抢矿抢工(15 轮调参胜率不动的执行层病根);opener
            # 完成(或 2 塔在途/落地)后自动交还(与 O202 ZergRush 同语义)。
            and not self._carrier_rush_opener_early()
            # O119-①(o118b 局3/4/5 实证):科技攒钱预留激活 → F2 塔重建/电池
            # 整段让位 —— 局3/4/5 SG 停滞 100-300s,watchdog 报 no_money:
            # 钱被 F2 重建持续吃掉。预留激活 ⟹ 非威胁非 rush(判据内含),
            # 地面防御是存量,塔钱 = SG/FB 的钱
            # O133-②:timing 冲刺期不让位(timing 波 273-289 到脸,塔>SG)
            and (not _tech_reserve or self._timing_sprint)
            # O216h(o216g-lane2 game_01 实证):强开二矿的 Nexus 工人已钉点未开工时,
            # 威胁期炮塔持续注册把银行抽干 → 工人钉 15s+ 进「派→等→撤→再派」循环,
            # 二矿永远落不了地。≥2 塔保底后塔链整段让位,银行 ~12s 攒到 400;
            # rush_active 期保命塔除外(六连动不变)。
            and not (
                self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
                and self._cannons_ready_peak >= 2
                and not self._rush_active
            )
            # O94-A:rush 确认(latch)过的局,F2 不再被持有期拦 —— rush_active
            # 60s 自动解除(t≈190)到首波再接触(t≈195-200)的黑窗恰是锻造炉
            # 就绪窗口,炮塔派工容错被砍光(o93 局1/局2、o92 局1 实证速败)。
            and not (
                _expand_holding
                and not self._threat_active
                and not self._rush_active
                and not rush_defense_past_holding(
                    self._rush_confirmed, self._flow.transition is not None
                )
                # O99-②(o98 局5 实证):presumed 兜底也不能被持有期拦 —— 局5
                # 农民 t≈120 到 16 触发 first_due,持有期把 presumed 的 F2
                # 整段挡死,直到 187 接触才注册第一座塔
                and not _presumed_rush
                # O133-②③:unknown 保守防御/timing 冲刺同样不被持有期拦
                and not _unknown_defense
                and not self._timing_sprint
            )
            # O168:8 农民 carrier 核心科技(CYBERNETICCORE/STARGATE/FLEETBEACON)缺失期，
            # F2 整段让位，避免 PSD 自动拍 Forge/水晶把科技链资金吃掉。
            # 真实 rush/威胁局 _early_core_missing 为假 → F2 正常注册。
            # O207:vs Zerg Rush/Timing 时 forge/首塔必须先于 cybercore 启动,
            # 核心科技缺失期仍注册 F2(节制版/presumed 链并行)，防止 timing 波裸接。
            and (not _early_core_missing or self._is_zerg_rush_timing())
            and redispatch_cooled_down(
                getattr(self.ai, "_o11_released_at", {}).get(UnitID.PHOTONCANNON),
                self.ai.time,
                _DEFENCE_REDISPATCH_CD,
            )
            and (
                dispatch_viable(
                    self.ai.minerals,
                    self._mineral_income_per_sec(),
                    _DEFENCE_WALK_TIME,
                    self.ai.calculate_cost(UnitID.PHOTONCANNON).minerals,
                    # O181:仅 Nexus 在途且舰队未成规模时留 30 矿 buffer，避免炮塔
                    # 把 Nexus/首舰资金抽干；常规威胁窗口不挡 F2 注册。
                    # O204:前期(time<120)建筑资金窗口极紧，把 buffer 提到 75，
                    # 避免 forge/塔/水晶并行派工时农民等钱 idle_builder。
                    buffer=(
                        75.0 if self.ai.time < 120.0
                        # O215:Zerg Timing 二矿/FB 资金窗期间,把 buffer 提到 250,
                        # 确保 Nexus(400矿)/FB(300矿) 优先落袋,避免炮塔重建把
                        # 关键资金窗吃光。常规局保持 75(Rush 等仍走 rush/threat
                        # 分支,buffer 不影响保命塔)。
                        else (
                            250.0 if (
                                _expand_holding and _fleet_total_now < 4
                                and self._opp_race == "zerg"
                                and self._ai_build == "timing"
                            )
                            else (75.0 if _expand_holding and _fleet_total_now < 4 else 0.0)
                        )
                    ),
                )
                # O114-③(o113 局3/局4 实证):防御紧急且 0 塔时跳过资金预估
                # 守卫 —— presumed 65 启动却被守卫拦到 t=110 才注册,forge
                # 133、首塔 185 vs 波次 160,45s 全丢在这
                # O206(o205-vh-zerg-power 败局):plain _presumed_rush 不再 bypass,
                # 避免 Power/Macro 局里 PSD 提前注册把农民钉在工地。
                or f2_dispatch_guard_bypassed(
                    self._rush_confirmed or self._transition_active,
                    sum(
                        1 for s in self.ai.structures.ready
                        if s.type_id == UnitID.PHOTONCANNON
                        and s.position.distance_to(self.ai.start_location) < 25
                    ),
                )
                # O220:无防基地(任一就绪基地 0 就绪塔)同样豁免资金守卫 ——
                # 新矿落成后矿振荡期守卫永假 = 基地裸奔被抄(o217-lane2 game_02)
                or _defenseless_base
                # O324-②:银行熔断同豁免(存款 ≥500 即支付能力,不等收入投影)
                or _bank_rot
            )
            and not _gw_priority  # O131-②:排队型让位(2 塔后 GW 链优先)
            # O131-①/O135:扩张/舰队预留激活 → F2 同步暂停 —— O135 语义反转后
            # 预留只闸建筑侧(产兵永动,钱先喂产线,塔/水晶用余钱);
            # O133-②:timing 冲刺期不让位(波必来,塔优先于扩张/舰队攒钱)
            # O221:无防基地同样不让位(新矿裸奔时被预留拦 52s,敌到脸才注册)
            and (not _transition_reserve or self._timing_sprint or _defenseless_base)
            and (not _fleet_reserve or self._timing_sprint or _defenseless_base)
            and (not self._carrier_mineral_reserve or self._defense_urgent)
            # O170/O172:o169/o172 game_01 实证,FleetBeacon 工人被反复释放,
            # pending 为真但实体不落,F2 持续派工造 PhotonCannon/Pylon/电池把
            # 300 矿 FB 资金窗抽干。用「无 FB 实体」判断,非 rush/威胁/timing 时
            # F2 整段让位,优先把 FB 拍出来,否则塔再多也没有舰队输出。
            # O176:再补「FB 已派工但买不起」闸,避免 truly_missing 偶尔未翻板时
            # 塔/追加星门继续抽干资金。
            # O221(o220-lane1 game_01 实证):无防基地豁免 —— 新二矿落成后
            # FB 等待闸把 F2 拦了 52s(385→442),敌 4 地面到脸时水晶/塔刚开工。
            # O255-①(o254 双 lane 0-10 尸检):Zerg Timing 直爬路线 SG 未就绪时
            # FB 资金窗根本不存在(FB 需就绪 SG),F2 给「还不存在的窗」让位 =
            # 200-350s 防御建设整段冻结(game_02:1 塔 0 电池接 300s 波,银行
            # 躺 1900;O216i 的 2 塔条件同步死锁,SG 被推到 305s)。SG 就绪前
            # 豁免,SG 就绪后(FB 窗真实存在)恢复原语义。
            and (
                (not _fb_truly_missing and not self._fb_waiting)
                or self._threat_active
                or self._rush_active
                or self._timing_sprint
                or _defenseless_base
                or fb_gate_f2_exempt_zt(
                    self._opp_race == "zerg" and self._ai_build == "timing",
                    any(
                        s.is_ready
                        for s in self.manager_mediator.get_own_structures_dict[
                            UnitID.STARGATE
                        ]
                    ),
                )
            )
            and not _sprint  # O129:冲刺期 F2 整块让位(手动链管 forge+首塔)
        ):
            ec = self._flow.expansion_cannons
            _rush_hold = (
                self._rush_hold_until is not None
                and self.ai.time < self._rush_hold_until
            )
            # O181:威胁分支与 else 分支都要用 _ec_min,提前计算避免重复。
            # O198:ec 为 None 时给 1 的兜底,供下方 FB 资金帽使用。
            _ec_min = expansion_cannon_min_dynamic(
                ec.min if ec is not None else 1, _fleet_total_now, fleet_min=3, early_cap=3
            )
            # O268-②(o267 尸检,司令观察):ZT 塔底线 2→3 —— 败局分矿 0-1 塔
            # 被 10+ 地面白拆(o267a-g03:分矿 541s 塔1 被抄、战损后 90s 裸奔
            # 再被抄、811s 丢矿);胜/败局塔量差仅 1 座/基地,就是这条命。
            if (
                self._opp_race == "zerg"
                and self._ai_build == "timing"
            ):
                _ec_min = max(_ec_min, 3)
            # O209:Zerg Timing 炮塔目标封顶 3/基地。O208 出现 20+ 炮塔局，
            # 把舰队成型资金吃光；3 基地 9 塔足够配合地面/舰队守家。
            # O231 曾降 3→2,但 O231b/O233 把追猎核后置到舰队≥3 后,中期
            # (500-700s)基地只剩 2 塔+零追猎,二矿连丢(o232 双 lane 0-8)——
            # 回滚到 3/基地,追猎核是增量不是替代。
            _ec_max = ec.max if ec is not None else 2
            if (
                self._opp_race == "zerg"
                and self._ai_build == "timing"
            ):
                _ec_max = min(_ec_max, 3)
            if ec is None:
                cannons = 2
            elif _rush_hold:
                # O73(n5b 两连崩实证):O71 情报确认的 rush 持有期塔目标拉满 ——
                # 敌 18 枪兵在对面家里(可见=0),按可见数目标停 min=4,摊到
                # 2-3 基地每处 2-3 塔接触即穿;兵力已被侦查证实,不需「看见」。
                cannons = _ec_max
            elif (
                self._threat_active and not self._rush_active
                and not _fleet_starved_capacity  # O87:见下行注释
                # O179(o178-vh-zerg-timing game_01-03 实证):0 舰队时拉满 max 会把
                # Nexus/首舰资金吃光,退回到动态式(min+敌兵//4),先保出一艘舰队。
                # O191(o190-vh-zerg-timing game_01 实证):1-2 艘舰队拉满 max 同样把
                # 矿吃光(23 炮 vs 7 艘 fleet),fleet 无法成型;改≥3 艘才拉满。
                and _fleet_total_now >= 3
                and (
                    not _expand_holding
                    or self._visible_enemy_army_supply() >= 25  # O49
                )
            ):
                # E9:敌压境 → 塔目标拉满 _ec.max(覆盖 cannon_target_capped 限流,
                # 修正限流在中局一波时防御变弱的副作用);rush 期按 rush 走不叠加
                # O46(Harder game_02 实证):开矿预留期威胁不拉满 —— Harder 的 E9
                # 高频触发(14-21 supply 挠痒波),每次威胁 ec.max=8 塔把 Nexus 基金
                # 吸干(6 塔+2 星门+FB,二矿 t>460 开不出)。预留期威胁走动态式
                # (min+敌//4),塔够用即可,Nexus 优先。
                # O49(Harder 三连败实证):O46 一刀切错了另一边 —— 真波(≥25 supply)
                # 来了还在省塔钱开矿 = 塔不够被一波穿。按威胁规模分流:
                # 挠痒(<25 supply)走动态式保 Nexus,真波(≥25)照旧拉满 ec.max。
                # O87(n5m-protoss-rush game_02 / n5m-zerg-timing game_02 实证):
                # 舰队饥饿期威胁不拉满 —— 慢性威胁下 12-13 座塔把 FB(300矿)的
                # 钱吃光,塔照样守不住(基地连丢),舰队才是翻盘点;饥饿期走动态式。
                cannons = _ec_max
                # O181:即使真波，Nexus 在途且舰队<3 时仍按动态式，避免 Nexus/首舰
                # 资金被大量塔吃光（game_02 二矿 361s 才落，威胁期 8+ 塔把 Nexus
                # 基金反复抽干，idle_builder 等钱造 Nexus 3 次）。
                # O191:前置条件已要求 fleet≥3,本特例基本不会触发,保留兜底。
                if _expand_holding and _fleet_total_now < 3:
                    cannons = expansion_cannon_count(
                        _ec_min, _ec_max, self._visible_enemy_army_count()
                    )
            elif _unknown_defense:
                # O133-③:unknown 判决保守防御 —— presumed 同级但 target 2 塔
                # (200s 的 unknown ≠ 65s 的 unknown,timing 波 273 必来)
                # O256-②(o255b game_02 实证):2 塔接不住 9 蟑螂+11 狗 ——
                # 塔3/塔4 在波到脸后(329-333s)才拍下,建造期被拆;ZT unknown
                # 窗目标 2→3,第三座塔在 ~280s 就绪,波到脸是 3 座成型塔。
                # O260-③:第三座塔同样让 SG 先派工(舰队科技优先,o259b-g01
                # 防御超支饿死 SG 实证);SG 在途/就绪后补。
                cannons = (
                    3
                    if (
                        self._opp_race == "zerg"
                        and self._ai_build == "timing"
                        and self._structure_present_or_pending(UnitID.STARGATE)
                    )
                    else 2
                )
            elif _presumed_rush:
                # O98-②:疑似 rush 节制版 —— forge+1 塔先立(PSD 自动补 forge),
                # 不多铺(贪心局只亏 1 塔钱);rush/threat 分支优先于本分支。
                cannons = 1
            else:
                # O161/O179: 舰队成型前压低 expansion_cannons baseline，避免二矿刚落
                # 就铺 6 塔把舰队科技/产能憋死。fleet=0 时进一步压到 1(见函数内 zero_fleet_cap)。
                cannons = cannon_target_capped(
                    # Macro 局塔重建限流(诊断 #2,o19b-macro 实证):憋舰队期
                    # (矿 < 舰队矿价 且非 rush)塔目标压回 min —— 16 座塔≈7 艘
                    # 航母的矿不该在气 2200 烂掉时继续出血;rush 期不限(保命)。
                    # O157: 气体富余但矿物紧缺、舰队未成规模时同样限流;
                    # O161: 基地被压缩且舰队未成规模时仍限流,优先让舰队成型。
                    expansion_cannon_count(
                        _ec_min, _ec_max, self._visible_enemy_army_count()
                    ),
                    _ec_min,
                    self.ai.minerals,
                    self.ai.calculate_cost(self._primary_unit_id()).minerals,
                    self._rush_active,
                    vespene=self.ai.vespene,
                    fleet_total=_fleet_total_now,
                    bases=self.ai.townhalls.amount,
                )
            # O198(o197-vh-zerg-rush game_01 实证):FB 已可建但买不起时,
            # rush/threat/timing 例外会把 300 矿 FB 资金窗抽干,舰队转型永远完不成。
            # 此处硬帽:FB 资金缺口期间塔目标最多 _ec_min,保命底线塔外全部让位给 FB。
            if self._fb_waiting:
                cannons = min(cannons, _ec_min)
            # O201(o200-vh-zerg-rush 3-7 实证):开矿持有期 Nexus 资金常被 F2 塔链
            # 持续抽干,二矿永远开不出;把塔目标压到 ec.min(1-2 座保命塔)。
            if self._expand_holding:
                cannons = min(cannons, _ec_min)
            # O290(B 案,司令 2026-08-16 拍板;o283dbg/o288 实证):口袋激活期
            # 非急性塔/电池/siege 全封顶 —— threat/rush 例外条款让塔链在
            # active=True 期间照长(塔 3→10、电池 1→6),银行振荡 25-315
            # 永远攒不到 400,Nexus 拖 375-614s。激活且非急性 → 塔/电池
            # 目标归 0(存量防御硬顶 20-40s 攒钱窗);急性(threat)不冻,
            # 保命塔照拍。Nexus 派出后 active 翻假(O54 条款接管),链恢复。
            # 与 o284 的 F2 整段冻结不同:不拦防御注册/电池奶/堵件,
            # 且激活只覆盖首扩(townhalls==1),窗短,无裸奔链式扩张问题。
            _pocket_saving = (
                self._zt_pocket_expand_active() and not self._threat_active
            )
            if _pocket_saving:
                # O293-②(o292a game_01 实证):0 封 → 3 座地板 —— 首波正落
                # 攒钱窗,threat 翻真再补塔来不及;胜局波前 3 塔是存活地板。
                cannons = pocket_saving_cannons(cannons)
            # O308-③(o307a game_03/o306c game_05 实证):ZT presumed/unknown 窗
            # 首塔未就绪时目标压 1 串行化 —— 3 塔同排(450 矿窗口)把资金摊薄,
            # 首塔拖到 200-225s 才就绪,波 ~240s 到脸;集中资金首塔 ~60s 提前。
            if (
                cannons > 1
                and self._opp_race == "zerg"
                and self._ai_build == "timing"
                and (_presumed_rush or _unknown_defense)
                and serialize_presumed_cannons(
                    sum(
                        1 for s in self.ai.structures.ready
                        if s.type_id == UnitID.PHOTONCANNON
                        and s.position.distance_to(self.ai.start_location) < 25
                    )
                )
            ):
                cannons = 1
            # O216d(O216c 败局):FB 实体落成前,动态塔目标扩到 3-4 座/基地会反复
            # 抽干 300 矿 FB 资金窗,舰队继续空转。压回 ec.min(1-2 座保命塔),
            # 让 FB 优先落地。过渡期地面防御不动。
            if (
                self._fb_entities_now == 0
                and _fleet_total_now < 3
                and not self._transition_active
            ):
                cannons = min(cannons, _ec_min)
            # O313-①(o312b game_03/04 实证):ZT 波窗(t≥240)塔地板 3 后置 ——
            # 让位 min 链(fb_waiting/holding/O216d 的 FB 优先)把 ZT 地板
            # 压穿:game_03 分矿 486s 失守时全场 1 塔、主基 0 塔到 440s,
            # 31-supply 波到脸两基地合计 1-2 塔。O293-② 已确立「波前
            # 3 塔 = 存活地板」,本闸把它挪到所有让位之后(串行化闸除外:
            # 首塔就绪前的 0→1 阶段不受本闸影响,cannons≤1 原样)。
            if (
                self._opp_race == "zerg"
                and self._ai_build == "timing"
                and self.ai.time >= 240.0
            ):
                cannons = max(cannons, 3)
            # E3d:rush 期电池让位(要 CYBERNETICSCORE,_tech_required 阻塞塔链,
            # game_01 零炮塔败北);E3f:max_on_route=2 允许 2 座同建(塔目标随敌兵
            # 爬升,单线 ~29s 追不上两段式 rush)。两实例共用。
            # O52(Harder 连败实证):电池 1→2 —— 波峰时塔被集火,双电池互充+奶塔
            # 显著延长塔存活,给舰队回援争取时间(新经济体养得起)。
            # O73(n5b-b 实证 0 电池):O71 持有期(t=330+,cyber 早成)恢复双电池 ——
            # 接触式 rush 的让位理由是「电池阻塞塔链」,持有期塔链早已建成,适用相反。
            # O98-②:presumed 节制版电池让位 —— 电池要 CYBERNETICSCORE,PSD 的
            # tech 链会为它先补 cyber(150 矿),阻塞 forge+首塔(E3d 同构教训)
            batt = 0 if _presumed_rush else rush_hold_batteries(self._rush_active, _rush_hold)
            # O120-③(o119 局2 实证):过渡期电池保底 2(cyber 在链上才抬,
            # 防 E3d 电池压塔链)—— 塔群无电池续航 = 一次性防御
            batt = transition_battery_floor(
                self._transition_active,
                self._structure_present_or_pending(UnitID.CYBERNETICSCORE),
                batt,
            )
            # O290(B 案):激活期电池同封顶(transition 流电池走手动派工,
            # batt=0 即不派,见下方 O140-②)。
            if _pocket_saving:
                batt = 0
            # O140-②(o139 terran-rush 局2 实证):transition 流的电池从 PSD
            # 剥离 —— PSD/BuildStructure 无 can_afford 守卫,穷局电池工
            # 「驻车↔O11撤回」死循环(局2:batt=2 自 258 注册,280s 零落地)。
            # 改 _dispatch_structure 手动派工(自带 dispatch_viable+撤回冷却,
            # 钱到位才派);PSD 侧电池数置 0 防双建。非 transition 流不变。
            _batt_psd = 0 if self._flow.transition is not None else batt
            # O172:o171/o172 game_01 实证,FB 工人被反复释放导致 pending 为真但
            # 实体不落,PSD 仍按 threat 分支铺出 7 电池/主基,把 FB 的 300 矿吸干。
            # 用 update 头部已计算的「无 FB 实体」判断,非 rush/timing 时电池目标压到 1/基地。
            if (
                _fb_truly_missing
                and not self._rush_active
                and not self._timing_sprint
            ):
                batt = min(batt, 1)
                _batt_psd = 0 if self._flow.transition is not None else batt
                # O175:FB 饥饿期电池帽临时诊断——只在状态变化时输出,
                # 避免每 10s 刷屏挤掉关键事件。
                _prev = getattr(self, "_fb_diag_prev", False)
                if _fb_truly_missing != _prev:
                    self._fb_diag_prev = _fb_truly_missing
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"FB_DIAG:truly_missing={_fb_truly_missing},"
                            f"entities_now={_fb_entities_now},"
                            f"structures_now={_fb_structures_now},"
                            f"missing_since={self._fb_missing_since:.1f},"
                            f"batt={batt},rush={self._rush_active},"
                            f"timing={self._timing_sprint},fb_in_core={_fb_in_core},"
                            f"fb_pending={_fb_pending}"
                        ),
                    })
            # O179(o178-vh-zerg-timing game_01-03 实证):FB 已就绪但一艘舰队都没下
            # 时,2 电池/基地仍把 Nexus/首舰资金抽干,压到 1。rush/timing 冲刺期保命
            # 优先,不受此帽限制。
            if (
                _fleet_total_now == 0
                and not self._rush_active
                and not self._timing_sprint
            ):
                batt = min(batt, 1)
                _batt_psd = 0 if self._flow.transition is not None else batt
            # O256-③(o255b game_02 实证):ZT unknown 防御窗电池 1→2 —— 9 蟑螂
            # 集火 6s 一座塔,单电池奶不住;双电池互充+奶塔把塔存活拉长 ~3 倍,
            # 给决死协防的农民/叉子换输出时间。100 矿出自死窗期 1300+ 银行。
            # O260-③:第二块电池同样让 SG 先派工(舰队科技优先)。
            # O317-③(cyber+首塔前提、presumed 放开)已证伪回退(o317 双系列
            # Harder 0/10):电池 200 矿提前到波前窗,与叉/塔抢同一份钱。
            if (
                _unknown_defense
                and self._opp_race == "zerg"
                and self._ai_build == "timing"
                and self._structure_present_or_pending(UnitID.STARGATE)
            ):
                batt = max(batt, 2)
            # O102-②/O132-②:过渡期塔封顶(cap=3)—— 第 4+ 座塔的钱
            # 换叉;cap=2 时 timing 波稳定穿防(o131 实证)
            cannons = transition_cannon_cap(cannons, self._transition_active)
            # O133-②:timing 冲刺期塔补到 3(不管清净/威胁 —— 波 273-289
            # 必到脸,守军从 6-8 叉+1-2 塔抬到 10-12 叉+3 塔)
            if self._timing_sprint:
                cannons = max(cannons, 3)
            # O105-③b(o104 局2/局5 实证):舰队重建窗放宽到 6 —— 首舰前必须
            # 顶住 1-2 波,局2 有 13叉4塔 仍被 723 波清零;窗关恢复原逻辑
            cannons = fleet_rebuild_cannon_cap(
                cannons,
                self._flow.transition is not None
                and fleet_rebuild_window(
                    self._fleet_transitioned, self._first_fleet_seen()
                ),
            )
            # O210:非紧急状态下钱不够光子炮就不请求新塔,杜绝 dispatch_viable
            # 预测可用、途中被兵/升级抽干导致的 idle_builder 驻点等钱。
            # rush/威胁/timing 冲刺/rush 持有期保命优先,保持原逻辑。
            _cannon_emergency = (
                self._rush_active
                or self._threat_active
                or self._timing_sprint
                or _rush_hold
                or _presumed_rush
            )
            if (
                not _cannon_emergency
                and cannons > 0
                and not self.ai.can_afford(UnitID.PHOTONCANNON)
            ):
                cannons = 0
            # O367-⑤c(o366 六局尸检):35+ 波塔地板 —— O366-③a 动态档
            # 六局零触发的根因是作用窗错位(只活在 Nexus 钉点钳制窗
            # ~40-60s 内,35+ 波全部 614s+ 才可见,日志实证零重叠);
            # 改接到威胁窗:敌可见 supply >35 → F2 塔目标强制 ≥3
            # (在 fb_waiting/holding/O216d/O210 min 链之后抬回,波
            # 到脸是生死窗,基金让位不适用;分矿保底 _cannons_expansion
            # 在下方继承本值)。O365-④ 钉点钳制窗内仍走动态档(Nexus
            # 资金优先,窗短)。
            # O374-④c(o373a 三局尸检):种族门改 wave_cannon_floor_active
            # —— 旧门只认 zerg timing/rush,Terran 三局 35+ 窗口地板
            # 零触发(门没开,判据无恙),550-700s 塔厚度不够被 MM 波
            # 连穿;terran 全 build 开门,protoss 无证据不开。
            # O375-②(o374 双 lane 尸检):触发源改预警 —— 旧「敌可见
            # supply>35」全部在波已进门后才抬(o374a g1 547.9/g2
            # 833.3/g3 812.6,塔峰 4-6 低于胜局 11);改信用口径
            # (max(当帧可见, remembered 峰值;O376-③ 起窗 120s)≥30)
            # 或 terran
            # t≥480 定时兜底,波进门前把塔立起来。
            if wave_cannon_floor_active(
                self._opp_race, self._ai_build
            ) and wave_cannon_floor_trigger(
                self._enemy_army_supply_credited(), self._opp_race, self.ai.time
            ):
                _wave_floored = max(cannons, 3)
                if _wave_floored != cannons:
                    cannons = _wave_floored
                    if event_throttle_ok(self.ai.time, self._o367_wave_log_ts):
                        self._o367_wave_log_ts = self.ai.time
                        self.ai._events.append({
                            "t": round(self.ai.time, 1),
                            "msg": (
                                f"O375:敌波预警,F2塔目标地板抬3"
                                f"(信用supply={self._o375_supply_peak:.0f})"
                            ),
                        })
            # O216j(o216h-lane2 game_04 实证):O210 的「买不起即归零」让新分矿
            # 落成后 88s 塔目标恒 0,敌 4 地面抄家时无塔丢矿(12 农民+基地)。
            # 分矿保底塔不走归零 —— 外层 dispatch_viable 守卫已管钉点,
            # 工人到位等几秒 > 分矿整段裸奔;主基 PSD 路径保持 O210 不变。
            _cannons_expansion = cannons if cannons > 0 else min(_ec_min, 2)
            # O372-①a(o371a g1 尸检):主基 target=0 变体兜底 ——
            # O210「买不起即归零」只放过了分矿(O216j),主基 PSD
            # target 在穷局整局归 0(g1 主基整局 0 塔、首塔晚 234s;
            # 日志「F2 注册 target=0」印的正是被归零的 cannons)。
            # 主基零塔(就绪+在途皆 0)时 target 下限 1 —— 首座保命
            # 塔豁免征用(O216j「保底塔不走归零」同教义扩到主基:
            # 钉点等几秒 > 主基整局裸奔);有塔/在途或 target >0
            # 不动(常态/让位语义不变)。
            _o374_if_main = self._in_flight_near(
                UnitID.PHOTONCANNON, self.ai.start_location
            )
            cannons = f2_survival_floor(
                cannons,
                _ready_cannons_main,
                _o374_if_main,
            )
            # O374-⑤(o373b 尸检):F2 target 字面收口 —— o373b 仍有
            # 4 次「F2 注册 target=0」全为在途豁免(就绪 0+在途 ≥1
            # 时地板不动 target,字面 0 每轮尸检要人工解读)。在途/
            # 已有塔计入注册值:target=0 且(就绪+在途)>0 → 字面
            # 抬 1(报在途;PSD to_count 口径含在途/已有,不会多建),
            # 「零 target=0」成字面硬口径;在途黄了仍走 O373-②b
            # 清台账补注册(分工不变)。
            cannons = f2_target_literal(
                cannons, _ready_cannons_main, _o374_if_main
            )
            # O274-②(司令观察):防御集中到分矿 —— 塔/电池分铺主分矿 =
            # 两处都薄(o267a-g03:主 1 塔/分 1 塔,波到分矿即穿)。ZT 且
            # 二矿已落成:分矿塔目标抬到 ≥3(+电池,迎敌侧锚点已有 O38),
            # 主基降到 1(坡口墙/叉子已在,塔是补漏);死窗期(单基地)
            # 主基目标不动。
            _zt_fortify_natural = (
                self._opp_race == "zerg"
                and self._ai_build == "timing"
                and self.ai.townhalls.ready.amount >= 2
            )
            if _zt_fortify_natural:
                # O277-①(司令观察):分矿口塔 3→4 —— 3 塔+电池仍被 10+ 蟑螂
                # 突进(o274 败局实证),分矿口是主防区,按主防区配塔。
                # O278(司令观察+36 局塔损顺序检索):分矿先拔 16/21(76%)
                # —— 分矿是事实主战场。落成后主基塔只留 1 座补漏(威胁/
                # rush 期不动),塔钱全给分矿:5 塔 + 2 电池 + 双兵营墙。
                _cannons_expansion = max(_cannons_expansion, 5)
                # O306-②(o256-③ 双电池奶塔存活×3 实证外推):中局 44-82
                # supply 波集火下双电池奶量见底(塔 8→0 序列),分矿电池
                # 2→3(塔存活≈波战损的直接杠杆;100 矿出自防御窗银行)。
                batt = max(batt, 3)
                # 主基降到 ≤1(坡口墙/叉子在,塔是补漏);威胁/rush 期不动
                # 主基目标(波打主基时塔照拉满)。
                if cannons > 0 and not self._threat_active and not self._rush_active:
                    cannons = min(cannons, 1)
            # O369-⑤(o368b g2 反面教材):塔投资总量闸 —— g2 在 956s
            # 有 25 座塔(≈3750 矿 ≈ 9 艘航母)被腐化波逐波拆光,同期
            # 舰队停 6 艘:塔保不住被狙的舰队,腐化波需要的是舰队
            # 数量;35+ 波(wave_active,O367-⑤c 同口径)仍可按
            # wave floor 补 —— 冻结管常态投资,不管波到脸的生死窗。
            # O370-①a(o369 双 lane 尸检,6/6 局误触发真回归):触发
            # 改认腐化信用 ≥4(旧判据舰队<8 在成型前恒真,t>600
            # 常开,全部在敌 0 腐化时开火)。O434:改传60s粘滞信用 ——
            # 819-860s 腐化离视野时新增3塔约耗450矿，首虚空拖到859.8s；
            # 真实见过腐化后应持续冻结。
            # O370-①b/①c:钳制断向下棘轮(钳 max(现有,冻结启动时
            # 注册 target 快照),塔被拆按快照补回)+新矿首批豁免
            # (落成 <120s 的新矿每座 +1 名额,O368-④a 同口径,
            # o369b g1 三矿 target=0 裸奔 44s 被拆实证)。
            # 旗标挂实例,O337 分矿守卫钉点闸读(上一帧值)。
            _o370_freeze_now = cannon_investment_freeze(
                enemy_corruptors=sum(
                    2
                    for u in self.ai.enemy_units
                    if u.type_id == UnitID.CORRUPTOR
                ),
                wave_active=self._visible_enemy_army_supply() > 35.0,
                corruptor_credit=self._corruptors_credited(),
                survival_deficit=(
                    self._main_production_cannon_ledger() < 2
                    or self._committed_expansion_cannon_deficit() > 0
                ),
            )
            if _o370_freeze_now and not self._o369_cannon_freeze:
                # 冻结启动边沿:快照注册 target(棘轮的锚)
                self._o370_freeze_floor = max(cannons, _cannons_expansion)
            elif not _o370_freeze_now and self._o369_cannon_freeze:
                self._o370_freeze_floor = 0  # 解除即清零,下轮重锚
            self._o369_cannon_freeze = _o370_freeze_now
            if self._o369_cannon_freeze:
                _cn_global_now = (
                    len(
                        self.manager_mediator.get_own_structures_dict[
                            UnitID.PHOTONCANNON
                        ]
                    )
                    + self.manager_mediator.get_building_counter[
                        UnitID.PHOTONCANNON
                    ]
                )
                # 新矿(落成 <120s,O368-④a 同口径)首批塔豁免征
                _o370_new_bases = sum(
                    1
                    for _th in self.ai.townhalls.ready
                    if _th.position.distance_to(self.ai.start_location) > 5.0
                    and (
                        self.ai.time
                        - self._nexus_ready_at.get(
                            (
                                round(_th.position.x),
                                round(_th.position.y),
                            ),
                            -9999.0,
                        )
                    )
                    < 120.0
                )
                cannons = cannon_freeze_clamp(
                    cannons, _cn_global_now, self._o370_freeze_floor
                )
                _cannons_expansion = cannon_freeze_clamp(
                    _cannons_expansion,
                    _cn_global_now,
                    self._o370_freeze_floor,
                    new_base_exempt=_o370_new_bases,
                )
                if event_throttle_ok(self.ai.time, self._o367_wave_log_ts):
                    self._o367_wave_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O370:塔投资冻结(腐化可见≥4),目标钳"
                            f"max(现有{_cn_global_now},快照"
                            f"{self._o370_freeze_floor})"
                            f"+新矿豁免{_o370_new_bases}"
                        ),
                    })
            # O365-④(o364b g1 实证):倒挂前置到钉点排队层 —— g1 在
            # 196-225s 先立 3 塔+2 电池(~500 矿),Nexus ~318s 才钉,
            # 二矿 381.7s 比胜局晚 80s,O364-① 的 hold 根本没机会
            # 武装。矿≥400(Nexus 钱够)且二矿未钉(无实体无在途)
            # 且主基 ≥2 塔 → 第 3+ 塔/电池让位:F2 目标直接钳 2/2,
            # Nexus 钉点独占银行;主基 <2 塔(保命塔未齐)不让位。
            # O366-③b:钳制边沿簿记 —— 二矿钉点成交(实体/在途任一
            # 成立,nexus_pin_yield_gate 的 second_base_pinned 口径)
            # 即解钳打事件,塔目标回本系统常态值(F2 每帧重算,补塔
            # 由 mor/O268-③ 裸矿多槽兜底)。
            _o366_second_base_pinned = (
                any(
                    t.position.distance_to(self.ai.start_location) > 5.0
                    for t in self.ai.townhalls
                )
                or self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)
                > 0
                or self.manager_mediator.get_building_counter[UnitID.NEXUS]
                > 0
            )
            if (
                self._opp_race == "zerg"
                and self._ai_build in ("timing", "rush")
                and nexus_pin_yield_gate(
                    minerals=self.ai.minerals,
                    second_base_pinned=_o366_second_base_pinned,
                    main_cannons_ready=sum(
                        1
                        for s in self.ai.structures.ready
                        if s.type_id == UnitID.PHOTONCANNON
                        and s.position.distance_to(self.ai.start_location) < 25
                    ),
                )
            ):
                # O368-④b(o367 双 lane 尸检):让位钳新语义 —— 钳
                # max(1, target-1) 而非整钳(O365-④/O366-③a 的
                # min(target, cap) 动态档):o367b g2 二矿 450s 无塔
                # 掉落、g3 三矿全程无塔实证,整钳把保命塔一并让位;
                # 新钳让位只减 1 座,保底 1 座保命塔豁免于让位。
                cannons = nexus_pin_yield_clamp(cannons)
                batt = nexus_pin_yield_clamp(batt)
                self._o366_f2_clamped = True
                if event_throttle_ok(self.ai.time, self._o365_yield_log_ts):
                    self._o365_yield_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O365:第3+塔/电池让位Nexus钉点"
                            f"(矿={self.ai.minerals:.0f},"
                            f"目标钳{cannons}/{batt},O368-④b)"
                        ),
                    })
            elif self._o366_f2_clamped:
                self._o366_f2_clamped = False
                if _o366_second_base_pinned:
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O366:Nexus钉点成交,F2钳制解除,塔目标恢复",
                    })
            # O366-①c(o365 双 lane 尸检):FB 落成增防 —— FB 在建/落成
            # 后 60s 内敌可见地面 >8 → 主基 target 临时 +2,加在所有
            # 钳制(O216d/O365-④ 等 min 链)之后:钳制管常态资金,本
            # 闸管 FB 落成的生死窗(o365b g3 FB 落成 12s 被拔实证)。
            if fb_arrival_guard_active(
                now=self.ai.time,
                fb_building=any(
                    not s.is_ready
                    for s in self.manager_mediator.get_own_structures_dict[
                        UnitID.FLEETBEACON
                    ]
                ),
                fb_completed_at=self._fb_completed_at,
                enemy_ground_visible=sum(
                    1
                    for u in self.ai.enemy_units
                    if not u.is_structure
                    and not u.is_flying
                    and u.type_id
                    not in (UnitID.SCV, UnitID.PROBE, UnitID.DRONE, UnitID.MULE)
                ),
            ):
                cannons += 2
                if event_throttle_ok(self.ai.time, self._fb_guard_log_ts):
                    self._fb_guard_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"O366:FB落成增防,主基塔target+2(={cannons})",
                    })
            # O376-④(o375b 尸检):F2 塔目标全局总闸 —— o375b g2 塔峰
            # 23(F2 累积+O375-② 地板+O366-①c +2 三路叠加)≈3450 矿
            # ≈ 一艘半航母舰队。FB 落成后钳 min(总塔 ≤14, 每基地 ≤4)
            # (f2_global_cannon_cap),主基先占份额分矿均摊余额;
            # threat/rush 豁免(生死窗塔不设顶,O375-② 地板语义优先)。
            # 放在所有地板/增防之后:帽管总量,不管哪一路抬上来的。
            # O377-③(o376b 尸检):threat 豁免加帽上帽 —— 就绪塔总数
            # ≥18(全通道硬账,cannon_hard_cap_active)时豁免截止、
            # 总帽恢复钳制;o376b 两胜局塔峰 17/21,17 在顶内不动、
            # 21 超顶被钳。硬顶同时关 main_siege 加强通道(下方)。
            # O391(o390双胜尸检):只数ready会让同帧在途批量越顶，
            # o390a/o390b塔峰仍达26/35；改为实体+tracker在途硬账。
            _o377_physical_total = cannon_entity_ledger(
                entities=sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.PHOTONCANNON
                ),
                workers_en_route=self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ],
            )
            _o377_effective_total = (
                self._effective_cannon_ledger()
                if (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                )
                else _o377_physical_total
            )
            _o377_cn_total = (
                self._committed_cannon_ledger()
                if (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                )
                else _o377_physical_total
            )
            _o537_dynamic_cap = self._dynamic_cannon_budget()
            if (
                self._opp_race == "zerg"
                and self._ai_build == "macro"
                and event_throttle_ok(
                    self.ai.time,
                    getattr(self, "_o537_cannon_budget_log_ts", -9999.0),
                    30.0,
                )
            ):
                self._o537_cannon_budget_log_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O537:动态有效塔账"
                        f"(物理={_o377_physical_total},"
                        f"有效={_o377_effective_total:.1f},"
                        f"承诺={_o377_cn_total:.1f},"
                        f"主基承诺={self._main_production_cannon_ledger()}/"
                        f"{self._dynamic_main_cannon_budget()},"
                        f"分矿缺口={self._committed_expansion_cannon_deficit()},"
                        f"预算={_o537_dynamic_cap},"
                        f"健康分矿等价="
                        f"{self._healthy_expansion_equivalents():.1f},"
                        f"承诺分矿等价="
                        f"{self._committed_expansion_equivalents():.1f},"
                        f"我方人口={self.ai.supply_used:.0f},"
                        f"敌军信用="
                        f"{self._enemy_army_supply_credited():.0f})"
                    ),
                })
            _o377_hard_capped = (
                cannon_hard_cap_active(
                    _o377_cn_total, hard_cap=_o537_dynamic_cap
                )
                or carrier_support_cannon_capped(
                    active=_carrier_support_cannon_cap_active,
                    cannons_ready_or_pending=_o377_cn_total,
                    cap=_o537_dynamic_cap,
                )
                or carrier_support_cannon_batch_capped(
                    active=_carrier_support_cannon_cap_active,
                    cannons_ready_or_pending=_o377_cn_total,
                    registration_paths=max(
                        10, self.ai.townhalls.ready.amount
                    ),
                    cap=_o537_dynamic_cap,
                )
            )
            cannons, _cannons_expansion = f2_global_cannon_cap(
                cannons,
                _cannons_expansion,
                bases=max(1, self.ai.townhalls.ready.amount),
                fb_done=self._fb_completed_at is not None,
                threat_active=(self._threat_active or self._rush_active)
                and not _o377_hard_capped,
                total_cap=_o537_dynamic_cap,
                enforce_before_fb=(
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                ),
            )
            # O439:carrier支援塔硬账/批量预算一旦触顶，PSD最终目标必须归零。
            # 只关闭threat豁免仍会让局部少塔基地按to_count继续派工，重演总量越顶。
            cannons, _cannons_expansion = carrier_support_cannon_targets(
                capped=(
                    _carrier_support_cannon_cap_active and _o377_hard_capped
                ),
                main_target=cannons,
                expansion_target=_cannons_expansion,
            )
            if (
                self._opp_race == "zerg"
                and self._ai_build == "macro"
                and _o377_cn_total >= _o537_dynamic_cap
            ) or zerg_macro_cannon_capped(
                opp_race=(
                    "" if (
                        self._opp_race == "zerg"
                        and self._ai_build == "macro"
                    ) else self._opp_race
                ),
                ai_build=self._ai_build,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
                cannons=_o377_cn_total,
            ):
                cannons = 0
                _cannons_expansion = 0
            # O384-①(o383 Terran g2):手动派工口的 precontact_cap
            # 确实返回 capped，但 ProtossStaticDefence 目标层绕过，
            # 293s 还2塔、394s已5塔。上限前移到最终目标：
            # 首接触/420s前主基与每分矿各1塔/1电池，接触后原逻辑恢复。
            if (
                self._opp_race == "terran"
                and self._ai_build == "rush"
                and not self._o383_terran_contact_seen
                and self.ai.time < 420.0
            ):
                cannons, _cannons_expansion, batt = (
                    terran_precontact_local_defense_targets(
                        cannons,
                        _cannons_expansion,
                        batt,
                    )
                )
                _batt_psd = 0 if self._flow.transition is not None else batt
            # O399:Timing 胜负与 240s 资金倒挂完全相关。二矿实体/在途前
            # 将最终 PSD 目标压到 0，封住 presumed/timing_sprint/
            # defenseless_base 等所有抬目标入口；真实威胁到脸仍可造保命塔。
            _o399_second_base_pinned = (
                any(
                    t.position.distance_to(self.ai.start_location) > 5.0
                    for t in self.ai.townhalls
                )
                or self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
                or self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0
            )
            if terran_timing_cannon_before_second_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                second_base_pinned=_o399_second_base_pinned,
                threat_active=(self._threat_active or self._rush_active),
            ):
                cannons = 0
                _cannons_expansion = 0
                batt = 0
                _batt_psd = 0
            # O400:o399b 394s 已5塔却零舰队；o399a 731s 仍只有4舰队、
            # 气1248烂银行。首暴风+双就绪不朽前把PSD压到主2/分1/电1，
            # 让后续矿优先转成首波包；包完成即恢复原动态目标。
            _o400_tempests = (
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST
                )
                + cy_unit_pending(self.ai, UnitID.TEMPEST)
            )
            _o400_immortals_ready = self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.IMMORTAL, include_pending=False
            )
            if terran_timing_opening_package_incomplete(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                tempests_or_pending=_o400_tempests,
                immortals_ready=_o400_immortals_ready,
                threat_active=(self._threat_active or self._rush_active),
            ):
                cannons, _cannons_expansion, batt = (
                    terran_timing_opening_defense_targets(
                        cannons, _cannons_expansion, batt
                    )
                )
                _batt_psd = 0 if self._flow.transition is not None else batt
            # O413:o412a 一架Banshee显形时全局已有8塔，但二矿局部0塔，
            # 409s直接被拆。早期空军目标放在O400省矿钳之后抬回，确保
            # 主基和每个分矿都有可对空/反隐的局部火力。
            cannons, _cannons_expansion, batt = (
                terran_early_air_local_defense_targets(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    visible_air_combat=sum(
                        1
                        for u in self.ai.enemy_units
                        if not u.is_structure
                        and u.is_flying
                        and is_combat_type(u.type_id)
                    ),
                    main_cannons=cannons,
                    expansion_cannons=_cannons_expansion,
                    batteries=batt,
                )
            )
            _batt_psd = 0 if self._flow.transition is not None else batt
            if self._flow.name == "carrier":
                batt = min(batt, 1)
                _batt_psd = 0 if self._flow.transition is not None else batt
                # 用实际实体及在途派工计数，而非仅统计预设建筑槽。
                _main_batteries = sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.SHIELDBATTERY
                    and s.position.distance_to(self.ai.start_location) < 25
                ) + self._pending_near(
                    UnitID.SHIELDBATTERY, self.ai.start_location, 25.0
                )
                if _main_batteries < batt:
                    self._dispatch_structure(
                        UnitID.SHIELDBATTERY, self.ai.start_location,
                        max_on_route=1,
                    )
            _o547_main_manual_needed = zerg_macro_main_manual_cannon_needed(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                main_committed=self._main_production_cannon_ledger(),
                main_cap=self._dynamic_main_cannon_budget(),
                total_committed=_o377_cn_total,
                total_cap=_o537_dynamic_cap,
                expansion_deficit=(
                    self._committed_expansion_cannon_deficit()
                ),
            )
            # O565:O564 的“后方让槽”只包住分矿 O337/O363，主基 O547
            # 仍在 335-357s 前沿缺口期连续派工，408s 主基承诺 7/6，
            # 同期自然矿仅 2/6。主基已有首塔后同样让出串行建造槽；
            # 主基零塔保命仍由共用纯函数放行。
            _o547_main_manual_needed = (
                _o547_main_manual_needed
                and frontline_static_base_allowed(
                    frontline_deficit_active=_frontline_deficit_active,
                    is_frontline=False,
                    zero_cannon_survival=(
                        self._main_production_cannon_ledger() == 0
                    ),
                )
            )
            cannons = zerg_macro_main_psd_target(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                target=cannons,
            )
            # O79b:持有期建造槽翻倍 —— max_on_route 是全图共享计数,主分矿
            # 并发抢 2 槽时主基(先注册/离工人近)恒赢;4 槽让分矿也起得了塔。
            # O207:非紧急状态下把 mor 压到 1，避免 PSD 一次派多个工人等钱
            # (dispatch_viable 只按单塔估算，多工人同时派 = idle_builder)。
            # rush/威胁/timing 冲刺期才允许多槽并行。
            if _rush_hold:
                mor = 4
            elif self._rush_active or self._threat_active or self._timing_sprint:
                mor = 2
            else:
                mor = 1
            # O268-③(o267a-g03 实证):裸矿(有基地 0 就绪塔)战损补塔串行
            # 太慢 —— 分矿 2 塔被拆后 ~90s 才补回 1 座,次波到脸仍裸奔丢矿。
            # 裸矿时建造槽保底 2(双塔并行,补防速度翻倍;急性期本来就 ≥2)。
            # O277-③:裸矿槽 2→3 —— o274 局补回 3 塔仍要 ~90s(600→694s),
            # 三槽并行把「补满前线塔阵」压进波间隙(~60s)。
            if _defenseless_base:
                mor = max(mor, 3)
            # O506:188.6s两名炮塔工同帧等钱；Macro早窗前两塔串行，
            # 首塔实体形成后恢复既有threat/裸矿并发语义。
            mor = zerg_macro_opening_cannon_routes(
                mor,
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                cannon_entities=_o377_cn_total,
                threat_active=(
                    self._rush_active
                    or self._threat_active
                    or self._timing_sprint
                    or _rush_hold
                ),
            )
            # O207:Nexus/FB 资金窗期间，塔串行建造，避免多工人同时抽干
            # 让位资金。rush/威胁/timing 冲刺期已走多槽，不覆盖。
            # O268-③:裸矿补塔豁免串行(补防速度优先于资金窗整洁)。
            if (_expand_holding or self._fb_waiting) and mor <= 2 and not _defenseless_base:
                mor = 1
            # O31:主基堵口塔跟 ramp 口(集中火力,不散基地周边)。ramp.top 朝基地 -4 格
            # (= defensive_rally_point 同款 sharpy PlanHeatDefender)。没 ramp → None 不 override。
            rally = None
            _ramp = getattr(self.ai, "main_base_ramp", None)
            if _ramp is not None and getattr(_ramp, "top_center", None) and getattr(_ramp, "bottom_center", None):
                try:
                    rally = _ramp.top_center.towards(_ramp.bottom_center, -4)
                except Exception:
                    rally = None
            if _o547_main_manual_needed:
                _main_rc = self._dispatch_structure(
                    UnitID.PHOTONCANNON,
                    self.ai.start_location,
                    closest_to=(rally or self.ai.start_location),
                    max_on_route=1,
                )
                if _main_rc == "dispatched":
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            "O547:主基动态塔串行派工"
                            f"(承诺={self._main_production_cannon_ledger()}/"
                            f"{self._dynamic_main_cannon_budget()})"
                        ),
                    })
            ms = self._flow.main_siege
            siege = self._main_under_siege() if ms else False
            # O223(o220-lane1 game_03 实证):FB 未落成且舰队未成规模时,主基 siege
            # 6 塔(900 矿)把 FB/首舰资金吃光 —— 塔 9 座、舰队 0 败亡。siege 加强
            # 只在「FB 已出 或 舰队 ≥3 或 rush 保命」时开火;其余走原 cannons 目标。
            if (
                siege
                and self._fb_entities_now == 0
                and _fleet_total_now < 3
                and not self._rush_active
            ):
                siege = False
            # O290(B 案):激活期 siege 12 塔链同封顶(o283dbg 塔 6→10 主嫌)。
            if _pocket_saving:
                siege = False
            # O377-③(o376b 尸检):main_siege 通道纳入全通道硬顶 ——
            # 旧版 siege 分支(前线 6 塔/基地,flows.yml:130)不过
            # f2_global_cannon_cap,叠加 threat 常开,塔峰 17/21 全在
            # 台账外;就绪塔 ≥18 时 siege 加强整体关闭,回退下方已
            # 钳制的常态 PSD 目标(cannons 已过总帽)。
            if _o377_hard_capped:
                siege = False
            if siege and not zerg_macro_main_siege_psd_allowed(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
            ):
                siege = False
                if event_throttle_ok(
                    self.ai.time,
                    getattr(self, "_o548_siege_psd_log_ts", -9999.0),
                ):
                    self._o548_siege_psd_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O548:受压保持动态分区塔链,禁用siege双PSD",
                    })
            if siege and ms is not None:
                # 需求3:敌大军压上分矿(前线)→ 双实例(exclude 互补:只前线加强,
                # 不叠加超造 —— to_count_per_base 是 per-base_loc)。造塔~29s,radius
                # 放大(默认 25)给塔成型留提前量(敌压脸上再建来不及)。
                base_locs = list(self.manager_mediator.get_placements_dict.keys())
                if base_locs:
                    main_loc = min(
                        base_locs,
                        key=lambda bl: bl.distance_to(self.ai.focused_enemy_start()),
                    )
                    others = set(base_locs) - {main_loc}
                    self.ai.register_behavior(   # A:只前线分矿,高 cannons
                        ProtossStaticDefence(
                            photon_cannons_per_base=ms.cannons,
                            shield_batteries_per_base=0 if self._flow.name == "carrier" else _batt_psd,
                            max_on_route=mor,
                            exclude_base_locations=others,
                        )
                    )
                    self.ai.register_behavior(   # B:其余基地,原 cannons(排除主基)
                        ProtossStaticDefence(
                            photon_cannons_per_base=cannons,
                            shield_batteries_per_base=0 if self._flow.name == "carrier" else _batt_psd,
                            max_on_route=mor,
                            exclude_base_locations={main_loc},
                        )
                    )
                else:
                    self.ai.register_behavior(   # 兜底:拿不到 placements → 全局
                        ProtossStaticDefence(
                            photon_cannons_per_base=ms.cannons,
                            shield_batteries_per_base=0 if self._flow.name == "carrier" else _batt_psd, max_on_route=mor,
                        )
                    )
            else:
                # O38(司令观察·建筑学):每基地独立锚点 —— 塔/电池落在「基地朝敌
                # 一侧」(敌来犯路径与矿区之间),不再矿区背后扎堆;电池同锚点 →
                # 自然贴着塔(电池射程 6,离塔远了就是废铁)。锚点纯函数
                # production_plans.base_defense_anchor:主基沿用 O31 ramp 口,
                # 分矿 = 朝焦点敌方向 6 格(敌未定位时=最近候选出生点)。
                base_locs = list(self.manager_mediator.get_placements_dict.keys())
                focus = self.ai.focused_enemy_start()
                registered = False
                # O329-④(司令 2026-08-18 拍板):防御重心迁 2 矿 —— Nexus
                # 在途/分矿存在时,建造槽先喂分矿堵口阵,主基塔归零(塔+
                # 电池聚在一起才有效;主基分散铺塔 = 2 矿裸奔被一波推上
                # 高地,司令观战实证)。rush 激活/分矿全丢自动回退主基。
                _zt_def_natural = (
                    self._opp_race == "zerg"
                    and self._ai_build == "timing"
                    and zt_defense_at_natural(
                        self.ai.not_started_but_in_building_tracker(UnitID.NEXUS),
                        any(
                            t.position.distance_to(self.ai.start_location) > 5.0
                            for t in self.ai.townhalls
                        ),
                        self._rush_active,
                    )
                )
                # O332-①(o331 尸检):主基塔全程归零 —— O329-④ 只在 Nexus
                # 在途后封主基,但 115s 注册(presumed/F2)已在 200-300s
                # 给主基铺 3-5 塔+电池(600-900 矿),正是钉点资金窗被
                # 抽干的元凶;Nexus 开工前主基也不铺塔(rush 激活回退)。
                # O334-③(o333a game_03 实证):银行熔断 —— 钉点哑故障局
                # 银行烂到 1315 主基仍零塔(波 289s 裸接);矿 ≥600 且
                # Nexus 未开工时主基塔放行(钱不是瓶颈),滞回 400 复位。
                self._o334_bank_fuse = main_defense_bank_fuse(
                    self.ai.minerals,
                    nexus_started=self.ai.townhalls.amount >= 2,
                    fuse_on=getattr(self, "_o334_bank_fuse", False),
                )
                _zt_no_main_def = (
                    self._opp_race == "zerg"
                    and self._ai_build == "timing"
                    and not self._rush_active
                    and not self._o334_bank_fuse
                )
                # O76b 诊断(n5/o76 分矿恒 1 塔悬案):每基地首次注册 + 每 30s 每基地
                # 塔数上报事件,定位「没注册 / 注册不建 / 建了被拆」哪一环。
                # O77(诊断一层):按离敌距离升序注册 —— 最暴露的基地(分矿)先抢
                # 建造槽。BuildStructure 的 max_on_route 是**全图共享**计数,
                # 主基实例每帧先执行先占满 2 槽,分矿实例恒抢不到槽(o76b 实证:
                # 分矿 t=267 已注册 target=4,70s 后仍 0 塔,主基同窗 4 塔)。
                # O78(o77 实证):排序键改「塔数升序,再按离敌」—— 敌打的是
                # **最弱**的基地不是最近的(o77 局:6 塔分矿闲置,1 塔主基被绕开
                # 打穿)。先补最少的,自然均衡,新落成的矿自动排最前(O37 同源)。
                _cannons_near = {
                    th.tag: sum(
                        1 for s in self.ai.structures.ready
                        if s.type_id == UnitID.PHOTONCANNON
                        and s.position.distance_to(th.position) < 12
                    )
                    for th in self.ai.townhalls
                }
                def _defense_base_priority(th):
                    _is_main = (
                        th.position.distance_to(self.ai.start_location) < 5.0
                    )
                    if (
                        self._opp_race == "zerg"
                        and self._ai_build == "macro"
                    ):
                        return zerg_macro_defense_base_priority(
                            is_main=_is_main,
                            local_cannons=_cannons_near.get(th.tag, 0),
                            defense_weight=self._mining_defense_weight_at(
                                th.position, include_unready_bases=True
                            ),
                            enemy_distance=th.position.distance_to(focus),
                            acute_defense=(
                                self._rush_active
                                or self._threat_active
                                or _rush_hold
                            ),
                        )
                    return (
                        (th.position.distance_to(self.ai.start_location) > 5.0)
                        != _zt_def_natural,
                        _cannons_near.get(th.tag, 0),
                        th.position.distance_to(focus),
                    )

                for th in sorted(
                    self.ai.townhalls,
                    # O81(n5h 实证):主基永远先抢建造槽 —— O78 的「塔数最少
                    # 优先」把 t=213-371 的槽全喂给注定弃守的分矿,主基坡口
                    # 到接触只有 2-3 塔(o67 胜局同期 5-8 塔)。rush 教义的
                    # 正确读法:主基是先保的那个,槽就该先给主基。
                    # O329-④:ZT 防御重心迁 2 矿时排序反转(分矿先抢槽)。
                    key=_defense_base_priority,
                ):
                    if not base_locs:
                        break
                    bloc = min(base_locs, key=lambda bl: bl.distance_to(th.position))
                    if bloc.distance_to(th.position) > 5.5:  # NEXUS_BASE_DISTANCE 同款口径
                        continue
                    is_main = th.position.distance_to(self.ai.start_location) < 5.0
                    # O80b(n5 系实证):rush/持有期防御只堆主基坡口 —— 分矿在
                    # ~160s 预警窗内建不起 4-6 塔(实测恒 1-2 塔被穿),
                    # 建造槽全给主基(坡口塔阵 = 六局实跑唯一稳定守住的点),
                    # 分矿放弃,农民已由 O80 提前撤回主矿。
                    if not is_main and (self._rush_active or _rush_hold):
                        continue
                    _reg_key = (round(th.position.x), round(th.position.y))
                    if _reg_key not in getattr(self, "_f2_reg_logged", set()):
                        if not hasattr(self, "_f2_reg_logged"):
                            self._f2_reg_logged = set()
                        self._f2_reg_logged.add(_reg_key)
                        self.ai._events.append({
                            "t": round(self.ai.time, 1),
                            "msg": (
                                f"F2:注册防御 base={_reg_key},target={cannons},"
                                f"batt={batt},fb_missing={_fb_truly_missing},"
                                f"fb_pending={_fb_pending}"
                            ),
                        })
                    if not is_main:
                        _exp_defense_weight = self._mining_defense_weight_at(
                            th.position, include_unready_bases=True
                        )
                        # O543:采空分矿不注册水晶/塔/电池链；其旧塔权重0，
                        # 预算自然留给健康矿区。主基生产区不受此分支影响。
                        if (
                            self._opp_race == "zerg"
                            and self._ai_build == "macro"
                            and _exp_defense_weight <= 0.0
                        ):
                            registered = True
                            continue
                        # O368-④a(o367 双 lane 尸检):新基地(落成 <120s)
                        # F2 target 下限 0→1 —— o367b g2 二矿 450s 无塔
                        # 掉落、g3 三矿全程无塔(两负直接死因);不依赖敌
                        # supply>35 的瞬时地板抬(f2_wave_cannon_floor
                        # 触发 5 次但稳态 target=0),首座保命塔硬兜底。
                        _exp_cannons = new_base_f2_cannon_floor(
                            (
                                self.ai.time - self._nexus_ready_at[_reg_key]
                                if _reg_key in self._nexus_ready_at
                                else None
                            ),
                            _cannons_expansion,
                        )
                        _exp_cannons = zerg_macro_expansion_cannon_floor(
                            opp_race=self._opp_race,
                            ai_build=self._ai_build,
                            now=self.ai.time,
                            target=_exp_cannons,
                            defense_weight=_exp_defense_weight,
                        )
                        _front_battery_target = 0
                        if (
                            _frontline_profile is not None
                            and _reg_key == _frontline_profile[1]
                            and _frontline_profile[4] > 0
                        ):
                            _exp_cannons = max(
                                _exp_cannons, _frontline_profile[4]
                            )
                            _front_battery_target = _frontline_profile[5]
                        _exp_if = self._in_flight_near(
                            UnitID.PHOTONCANNON, th.position
                        )
                        _local_exp_deficit = weighted_expansion_cannon_deficit(
                            defense_weight=_exp_defense_weight,
                            cannons_ready_or_pending=(
                                _cannons_near.get(th.tag, 0) + _exp_if
                            ),
                        )
                        _exp_cannons = expansion_cannon_target_yields_to_deficit(
                            target=_exp_cannons,
                            total_deficit=(
                                self._committed_expansion_cannon_deficit()
                            ),
                            local_deficit=_local_exp_deficit,
                        )
                        # O372-①a(o371 双 lane 尸检):注册下限 —— 任何
                        # 零塔分矿(就绪+在途皆 0)注册即 ≥1,不受 ④a
                        # 的 120s 新矿窗/O370 冻结钳影响(o371b g3 三矿
                        # target=0 两度被拆、o369b g3 二矿同型实证);
                        # 有塔/在途或 target >0 不动。
                        # O373-②b(o372 三局 7 次 F2 注册 target=0 尸检):
                        # 在途塔黄了即清 —— 注册瞬间在途塔把地板顶成 0,
                        # 在途订单黄了(工人死/被拽走闲置)但 tracker
                        # 条目残留,_in_flight_near 恒计数 → 地板恒 0
                        # 无人补注册。借用 _dispatch_structure 的 taken
                        # 快回收同判据(tracker_entry_stale)清本基 15
                        # 格内残留条目,清后地板当帧抬 1 补注册(豁免
                        # 收窄口径合同见 f2_survival_floor docstring)。
                        if _exp_if > 0 and _cannons_near.get(th.tag, 0) == 0:
                            _trk = (
                                self.manager_mediator.get_building_tracker_dict
                            )
                            _purged = 0
                            for _tag, _info in list(_trk.items()):
                                if _info[TRACKER_ID] != UnitID.PHOTONCANNON:
                                    continue
                                _w = self.ai.workers.find_by_tag(_tag)
                                if _w is not None and (
                                    _w.position.distance_to(th.position)
                                    >= 15.0
                                ):
                                    continue
                                if tracker_entry_stale(
                                    _w is not None,
                                    _w.is_idle if _w is not None else False,
                                    self.ai.time
                                    - _info[TIME_ORDER_COMMENCED],
                                ):
                                    self.manager_mediator.get_building_counter[
                                        UnitID.PHOTONCANNON
                                    ] -= 1
                                    _trk.pop(_tag)
                                    _purged += 1
                            if _purged:
                                _exp_if = self._in_flight_near(
                                    UnitID.PHOTONCANNON, th.position
                                )
                                if event_throttle_ok(
                                    self.ai.time,
                                    self._o373_rereg_last.get(
                                        _reg_key, -9999.0
                                    ),
                                ):
                                    self._o373_rereg_last[_reg_key] = (
                                        self.ai.time
                                    )
                                    self.ai._events.append({
                                        "t": round(self.ai.time, 1),
                                        "msg": (
                                            f"O373:分矿{_reg_key}在途塔黄了,"
                                            f"清台账×{_purged}补注册"
                                        ),
                                    })
                        _exp_cannons = f2_survival_floor(
                            _exp_cannons,
                            _cannons_near.get(th.tag, 0),
                            _exp_if,
                        )
                        # O78c(o78b 实证):分矿防御绕过 ProtossStaticDefence —— 其
                        # static_defence=True 的槽位检索在分矿静默返回 None
                        # (分矿恒 0 塔:注册在、优先级在、就是不放塔)。
                        # 直接 BuildStructure 普通落位(找任意有电可建点,电池同)。
                        # O78d:先补分矿 pylon —— 分矿无电时 within_psionic_matrix
                        # 让所有塔/电池落位返回 None(悬案的最后一层)。
                        self.ai.register_behavior(
                            BuildStructure(
                                bloc, UnitID.PYLON,
                                max_on_route=1,
                                to_count_per_base=2,
                                find_alternative=True,
                                production=False,
                            )
                        )
                        self.ai.register_behavior(
                            BuildStructure(
                                bloc, UnitID.PHOTONCANNON,
                                max_on_route=mor,
                                static_defence=False,
                                to_count_per_base=_exp_cannons,  # O216j:分矿保底塔不走 O210 归零;O368-④a:新基地下限 1
                                # O79c:塔贴着分矿 pylon 建(必有电) ——
                                # 裸 base_loc 落位会落到无电/矿区死角(o78 系实证)。
                                closest_to=(
                                    _pyl.position if (_pyl := next(
                                        (s for s in self.ai.structures.ready
                                         if s.type_id == UnitID.PYLON
                                         and s.position.distance_to(th.position) < 12),
                                        None,
                                    )) else None
                                ),
                                find_alternative=True,
                            )
                        )
                        if _batt_psd or _front_battery_target > 0:
                            self.ai.register_behavior(
                                BuildStructure(
                                    bloc, UnitID.SHIELDBATTERY,
                                    max_on_route=1,
                                    static_defence=False,
                                    to_count_per_base=min(1, max(
                                        batt if _batt_psd else 0,
                                        _front_battery_target,
                                    )) if self._flow.name == "carrier" else max(
                                        batt if _batt_psd else 0,
                                        _front_battery_target,
                                    ),
                                    closest_to=(
                                        _pyl2.position if (_pyl2 := next(
                                            (s for s in self.ai.structures.ready
                                             if s.type_id == UnitID.PYLON
                                             and s.position.distance_to(th.position) < 12),
                                            None,
                                        )) else None
                                    ),  # O79c:电池同塔,贴 pylon 必有电
                                    find_alternative=True,
                                )
                            )
                        registered = True
                        continue
                    # O78b(o78 实证):分矿放弃 O38 朝敌锚点,回落 ares 默认落位
                    # (基地附近**有电**的位置)。锚点概念(塔朝敌 6 格)对分矿是
                    # 连环失败源:锚点无电/不可建 → 塔单静默失败(分矿恒 0-1 塔,
                    # 主基坡口锚点无恙故主基保留)—— 矿线侧的塔 > 锚点空气。
                    if is_main and _zt_no_main_def:
                        # O329-④/O332-①(司令拍板):防御重心在 2 矿 —— 主基
                        # 塔/电池全程归零(Nexus 开工前也不铺),建造槽全喂
                        # 分矿堵口阵;registered=True 防落全局兜底 PSD。
                        # rush 激活时判据翻假,主基防御自动恢复。
                        registered = True
                        continue
                    anchor_xy = base_defense_anchor(
                        is_main,
                        (th.position.x, th.position.y),
                        (focus.x, focus.y),
                        main_rally_xy=(rally.x, rally.y) if rally is not None else None,
                    ) if is_main else None
                    self.ai.register_behavior(
                        ProtossStaticDefence(
                            photon_cannons_per_base=cannons,
                            shield_batteries_per_base=0 if self._flow.name == "carrier" else _batt_psd,
                            max_on_route=mor,
                            exclude_base_locations=set(base_locs) - {bloc},
                            closest_to_override=(
                                Point2(anchor_xy) if anchor_xy is not None else None
                            ),
                        )
                    )
                    registered = True
                if not registered:
                    self.ai.register_behavior(  # 兜底:拿不到 placements → 原全局单实例
                        ProtossStaticDefence(
                            photon_cannons_per_base=cannons,
                            shield_batteries_per_base=0 if self._flow.name == "carrier" else _batt_psd, max_on_route=mor,
                            closest_to_override=rally,  # O31:塔跟主基 ramp 堵口
                        )
                    )
                # O140-②:transition 流电池手动派工(从 PSD 剥离,见上)——
                # 锚点 = 最近就绪塔(电池贴塔奶);钱到位才派(不驻车)
                # O277-②(司令观察):锚点从「任意最近塔」(恒落主基)改
                # 「最暴露基地(离敌焦点最近)附近的塔」—— 电池跟着前线
                # 塔阵走,分矿堵口阵才有奶;无塔可贴时落最暴露基地锚点。
                if self._flow.transition is not None and batt > 0:
                    _batt_have = (
                        len(
                            self.manager_mediator.get_own_structures_dict[
                                UnitID.SHIELDBATTERY
                            ]
                        )
                        + self.manager_mediator.get_building_counter[
                            UnitID.SHIELDBATTERY
                        ]
                    )
                    if _batt_have < batt:
                        _focus = self.ai.focused_enemy_start()
                        _front_th = min(
                            self.ai.townhalls.ready,
                            key=lambda t: t.position.distance_to(_focus),
                            default=None,
                        )
                        _batt_anchor = next(
                            (
                                s.position
                                for s in self.ai.structures.ready
                                if s.type_id == UnitID.PHOTONCANNON
                                and (
                                    _front_th is None
                                    or s.position.distance_to(_front_th.position)
                                    < 15
                                )
                            ),
                            _front_th.position if _front_th is not None else rally,
                        )
                        self._dispatch_structure(
                            UnitID.SHIELDBATTERY,
                            self.ai.start_location,
                            closest_to=_batt_anchor,
                        )
                # O76b 诊断:每 30s 上报每基地塔数(与 E6 同 12 格口径)
                # O78c 追加每基地 pylon 数 —— 排查「分矿无电 → within_psionic_matrix
                # 下所有塔落位返回 None」这一层(o78b/o78c 分矿恒 0 塔)。
                if self.ai.time - getattr(self, "_f2_count_ts", 0.0) > 30.0:
                    self._f2_count_ts = self.ai.time
                    _per_base = [
                        (
                            round(th.position.x), round(th.position.y),
                            sum(
                                1 for s in self.ai.structures.ready
                                if s.type_id == UnitID.PHOTONCANNON
                                and s.position.distance_to(th.position) < 12
                            ),
                            sum(
                                1 for s in self.ai.structures.ready
                                if s.type_id == UnitID.PYLON
                                and s.position.distance_to(th.position) < 12
                            ),
                        )
                        for th in self.ai.townhalls
                    ]
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"F2:每基地(塔,晶)={_per_base}",
                    })

        # O149-②/O151-②:Nexus 在途 → 分矿 2 塔+1 电池预派 —— 移出 F2 闸:
        # F2 整体被 _expand_holding 按住(Nexus 在途即 holding,E3l 的注册
        # 也被同一闸否决),挂在 F2 里 = 在唯一需要它的窗口里是死代码
        # (o150 局2:546 裸开,16s 被 37-supply 波秒)。挂 carrier 门
        # (transition 配置),tempest/stalker 基线不变
        if (
            self._flow.transition is not None
            and self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0
        ):
            self._expansion_predefense()
        # O278:分矿口防御先于 Nexus(塔 250s 起铺,二矿窗 280s 跟进)——
        # 波路径穿分矿,后建塔永远晚于波;与 Nexus 在途预派互补。
        if self._flow.transition is not None:
            self._natural_forward_defense()

        # O94-D(o93 局1 实证):rush 确认且主基无就绪炮塔 → 通用 2x2 槽的炮塔
        # 绕过实例。PSD 的 static_defence 槽(坡口锚点+要电)会静默返回 None
        # (局1:forge t≈185 就绪、矿 435、F2 注册正常,炮塔零派出败亡)——
        # O78c 在分矿绕过同类失败的同思路:槽池大、有电即可,锚点优先。
        # BuildStructure 自带 tech 闸(forge 未就绪不派工),首座就绪后退出。
        # O286:在途驻点条目计入去重(与 presumed 链同口径),
        # 防「派→等→撤→再派」多工人钉点。
        if (
            rush_cannon_bypass(
                self._rush_confirmed,
                self._flow.transition is not None,
                sum(
                    1 for s in self.ai.structures.ready
                    if s.type_id == UnitID.PHOTONCANNON
                    and s.position.distance_to(self.ai.start_location) < 25
                ),
            )
            and self.ai.not_started_but_in_building_tracker(UnitID.PHOTONCANNON) == 0
        ):
            # O356-①:锚点计算抽成 _first_cannon_anchor() —— 本派工与
            # forge 自救第二根水晶(O356-①b)共用同一钉点源。
            # O101-X:协防塔锚点 = 矿线质心(狗绕坡口直进矿线,塔要在矿线);
            # O118-③(o117 局1/2/4 实证):再朝远离坡口退 2.5 格 —— 首塔
            # 建造期 25-29s 被狗两口咬掉三局实证;矿线深处建造期不吃狗,
            # 成型后射程 7 照样覆盖矿线。坡口迎敌位留给 F2 主链的后续塔
            _anchor = self._first_cannon_anchor()
            # O116-①:首塔走手动取证派工 —— 失败环节写进事件
            # (no_placement/no_worker/tech_not_ready/taken 四分类);
            # O119-②a:入侵期选工锚点=基地中心(家里方向挑人,
            # 不走坡口入侵路径)
            _dispatch = self._dispatch_structure(
                UnitID.PHOTONCANNON, self.ai.start_location, closest_to=_anchor,
                worker_origin=(
                    self.ai.start_location if self._defense_urgent else None
                ),
                survival_exempt=True,
            )
            # O296-③(o295a game_02/o292b 多局实证):首塔 no_placement 多为
            # 主基带电 2x2 槽归零(带电余=0 反复出现)——塔链无电自救,
            # 防御窗干等死。no_placement 且带电槽 0 → 钉点补电(O55/O295-①
            # 同构;critical 钉点等钱=钱到即开工,can_afford 守卫防穷局钉死)。
            # O314-②(o313b game_03 实证):not_viable(等钱)也查带电余 ——
            # 波后银行 15-105,塔(150)等不起先钉电(100);且 can_afford 门
            # 与 critical 钉点语义矛盾(钉点就是等钱),穷局恰恰最该钉。
            if (
                _dispatch in ("no_placement", "not_viable")
                and self._slot_counts_at(
                    self.ai.start_location, BuildingSize.TWO_BY_TWO
                )[0] == 0
                # O355-②(o354b game_03 实证):自救水晶的 taken 判据从全局
                # 改局部 —— 旧版默认 max_on_route=1,AutoSupply buffer
                # 水晶/前线走位水晶在途即把自救恒挡 taken(首塔到死
                # not_viable,带电 2x2 槽=0 无人补,0 塔接 271s 狗蟑波);
                # 主基 15 格内无在途水晶才钉,max_on_route=99 绕全局计数
                # (O345-① 分矿补电同构)。
                and self._in_flight_near(UnitID.PYLON, self.ai.start_location) == 0
            ):
                # O337-②(o336b game_01 实证):补电对准塔锚点 —— 旧版拍在
                # 主基中心(默认落位),坡口/矿线锚点区带电槽仍 0
                # (282-343s 首塔 no_placement/not_viable 连发 60s+,
                # 波到脸塔铺不开);closest_to=锚点 + 自带电源,下一根
                # 水晶直接覆盖塔位。
                self._dispatch_structure(
                    UnitID.PYLON, self.ai.start_location,
                    closest_to=_anchor, needs_power=False, critical=True,
                    max_on_route=99,
                )
            # O118-①:防御紧急窗内派工即时簿记(结果变化或 5s 节流)——
            # forge 就绪 → 首塔落地的静默段逐帧可见,不等 15s 停滞
            if self._defense_urgent and (
                _dispatch != getattr(self, "_last_cannon_dispatch", None)
                or self.ai.time - getattr(self, "_last_cannon_dispatch_ts", 0.0) > 5.0
            ):
                self._last_cannon_dispatch = _dispatch
                self._last_cannon_dispatch_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O118:首塔派工={_dispatch}",
                })
            # O114-③b/O116-①:首塔停滞簿记 —— forge 就绪 >15s 仍 0 塔,
            # 报失败环节 + 主基 2x2 槽带电三值 + GATHERING 池余量
            _forge_ready = any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[UnitID.FORGE]
            )
            if _forge_ready:
                if self._cannon_stall_since is None:
                    self._cannon_stall_since = self.ai.time
                elif self.ai.time - self._cannon_stall_since > 15.0:
                    self._cannon_stall_since = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O116:首塔派工={ _dispatch },"
                            f"主基2x2槽(带电余,空闲余,总)="
                            f"{self._slot_counts_at(self.ai.start_location, BuildingSize.TWO_BY_TWO)},"
                            f"采集池={len(self.manager_mediator.get_unit_role_dict.get(UnitRole.GATHERING, set()))},"
                            f"停气池={len(self._gas_stopped_tags)},协防={len(self._escort_tags)}"
                        ),
                    })
            else:
                self._cannon_stall_since = None
            # O356-①c(o355b g3 实证):首塔派工死等自救 —— O296-③ 的自救
            # 被 _in_flight_near 门挡死(forge 自救水晶在途/在建 15 格内
            # 恒 >0),落成后那根又没覆盖首塔 2x2 钉点(该局 O116 报
            # (0,0,29),0 塔接 271s 波)。forge 就绪后派工连续失败
            # (no_placement/not_viable/tech_not_ready)超 30s → 无视
            # 在途门直接在首塔锚点旁补钉(30s 节流防刷;O296-③ 同构
            # 但解除在途阻塞,钉点源同 _first_cannon_anchor)。
            if _dispatch in ("no_placement", "not_viable", "tech_not_ready"):
                if self._o356_cannon_fail_since is None:
                    self._o356_cannon_fail_since = self.ai.time
            else:
                self._o356_cannon_fail_since = None
            if (
                cannon_stall_rescue(
                    0.0
                    if self._o356_cannon_fail_since is None
                    else self.ai.time - self._o356_cannon_fail_since,
                    _forge_ready,
                )
                and _anchor is not None
                and self.ai.time - self._o356_cannon_rescue_ts > 30.0
            ):
                self._o356_cannon_rescue_ts = self.ai.time
                _prc356 = self._dispatch_structure(
                    UnitID.PYLON, self.ai.start_location,
                    closest_to=_anchor, needs_power=False, critical=True,
                    max_on_route=99,
                )
                # O357-④b(o356 尸检):死等自救独立事件标签 —— 旧版触发
                # 与否不可判读;带死等时长,尸检直接读自救何时开火。
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O357:首塔死等自救"
                        f"(死等{self.ai.time - self._o356_cannon_fail_since:.0f}s,"
                        f"派工={_dispatch},自救电={_prc356})"
                    ),
                })

        # custom behavior for all other production, using ares-sc2 to help
        building_counter: dict[UnitID, int] = self.manager_mediator.get_building_counter
        structures_dict: dict[
            UnitID, list[Unit]
        ] = self.manager_mediator.get_own_structures_dict

        # E3d: rush 期间连造农民也让位(50 矿/个是防御链的最大竞争项)
        # O42(o39-carrier-hard-zerg-macro 0-3 实证):开矿攒钱预留**不再掐农民** ——
        # first_expand_at:150 让预留从 t=150 起常驻 ~400s,期间农民从 14 爬到 20,
        # 收入锁死单矿 700/min,Nexus 基金反而攒更慢(恶性循环,retro one_base×3)。
        # E3k 短预留(rush 收尾矿紧)的让位语义已由 rush 门覆盖;预留期让位的仍是
        # 出兵/研究/塔(O41),农民 = 攒 Nexus 的收入来源,掐农民 = 掐开矿本身。
        # O75(n5d 四连败实证):O71 预警持有期不掐农民 —— E3d 的掐农民是给
        # 「接触式 rush 急性防御窗」(几十秒)设计的;O72 把 rush_active 拉长到
        # t=330-600,农民冻 270s → 接触时只有 23-34 农民、银行烂 3000-5900,
        # 塔再满也付不起恢复战。持有期农民 = 防御链的收入来源,照造不误。
        _rush_hold = (
            self._rush_hold_until is not None
            and self.ai.time < self._rush_hold_until
        )
        # O97-C(o96 局1/局3 实证):过渡期农民够保底且地面未到目标 → 农民让位
        # 地面产能(局1:农民 17→29 吃 600 矿,叉子 7 个迎 30-supply 波;
        # 局3:农民每次吃掉 50,叉子 100 永远攒不出,116s 零叉)。自校正无 latch。
        _probe_yield = transition_probe_yield(
            self._transition_active,
            self.ai.supply_workers,
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
            + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.STALKER),
            acute=_acute,  # O146-②:非急性窗(慢性过渡)不让位
        ) or zerg_macro_third_fund_probe_yield(
            fund_active=_zerg_third_fund,
            workers=self.ai.supply_workers,
        ) or (
            # O101-Y(o100 局4 实证):舰队重建窗内农民 ≥14 也停训 —— 局4 转舰队
            # 后农民 13→20(350 矿)+电池(100)把 SG 挤到 t=605 才落地;
            # 重建窗内一切非舰队开销都是凶手,首舰出场即解除
            # O194-②(o193-vh-zerg-rush game_01 实证):阈值 14 过低,2 基地局 27 农仍被掐,
            # 108s 重建窗内零农民增长→经济断气。改为按当前基地饱和数:1 基地 22 农,
            # 2 基地 44 农,未饱和时继续造农民回血。
            fleet_rebuild_window(
                self._fleet_transitioned, self._first_fleet_seen()
            )
            and self.ai.supply_workers >= 22 * max(1, self.ai.townhalls.amount)
        ) or forge_first_probe_yield(
            # O111-③(o110 局1/局2 实证):forge 未落地前 2-3 个农民(各 50)
            # 排在 forge(150)前面 —— 防御紧急时农民 ≥12 即让位,首塔目标 ≤150
            defense_urgent=(
                self._rush_confirmed or self._transition_active or _presumed_rush
            ),
            forge_present=bool(
                self.manager_mediator.get_own_structures_dict[UnitID.FORGE]
            ),
            workers=self.ai.supply_workers,
            now=self.ai.time,  # O146-②:竞速窗截止 200s(防 latch 压农民到终局)
        ) or (
            # O359-③(o358 六局尸检):塔等钱期探机让位 —— O358-⑤ 的
            # 550 门只在钉点帧生效,o358a g1 实证 Nexus 一拍账上剩 ~65,
            # 探机/水晶继续抽水,塔链工人干等 ~100s(234 派工→342 落成,
            # 305-309 致死波零塔)。首波窗内有塔在 tracker 等钱即停探机
            # (单建筑 150 矿短窗预算保护,非全局面冻结;O146-① 的
            # 16 农 floor 在上方,双闸不打架)。O359-⑤ 第二塔共用。
            # O360-⑤(o359a 尸检):min_workers 16→20(16 线把扩张期
            # 农民冻在 16-18、二矿 526s)+ Nexus 在途/开工豁免(扩张期
            # 经济优先);触发/解除边沿簿记在下方(原静默触发零日志)。
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and zt_cannon_pending_probe_yield(
                self.ai.time,
                self.ai.not_started_but_in_building_tracker(UnitID.PHOTONCANNON),
                self.ai.supply_workers,
                nexus_in_flight=(
                    self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)
                    + sum(1 for th in self.ai.townhalls if not th.is_ready)
                ),
            )
        ) or fb_fund_probe_yield(
            # O360-②(o359b 尸检):FB 基金窗内探机让位(农≥28)——
            # 50 矿/个是 FB no_money 的帧级抽水机之一;窗随 FB 实体
            # 落成/90s 超时自动关(自校正,无 latch)。
            self._fb_fund_window, self.ai.supply_workers
        ) or fb_fund_probe_yield(
            # O369-①a(o368a g2 实证):FB latch 期探机同口径让位
            # (农≥28 才停,小农局探机是收入本身)—— g2 矿 5-756
            # 反复被探机/塔/电池/虚空抢走,FB 连钉 12 次落成 0 次。
            self._fb_bankrupt, self.ai.supply_workers
        ) or fb_fund_probe_brake(
            # O362-④(o361b 尸检):窗开 45s 仍凑不够 300 矿 → 强制停
            # 探机一轮(农≥20);窄口刹车,窗随成交/超时自关,非全局
            # 冻结(O106 证伪边界不动)。
            (
                None
                if not self._fb_fund_window or self._fb_fund_since is None
                else self.ai.time - self._fb_fund_since
            ),
            self.ai.minerals,
            self.ai.supply_workers,
        ) or _zealot_sprint or self._o380_cannon_fund_active or (
            # O381:基金期只允许下方 16/12 农生存硬底线继续造探机，
            # 常态 22/40 经济追赶暂停到 Nexus 成交。
            self._o381_nexus_fund_active
        ) or not zerg_macro_carrier_floor_spending_allowed(
            fund_active=self._codrive_carrier_floor_fund_active,
            purpose="probe",
            survival=_o576_worker_recovery,
        )
        # O124-③:首叉冲刺期农民停；O380-③:首塔基金窗也停。
        # O360-⑤(o359a 尸检):O359-③ 触发/解除边沿簿记 —— o359a g1
        # 农民 84-204s 冻在 16-18 零日志(静默触发实证);30s 节流只
        # 节流言,边沿各记一条。
        _o359_yield_now = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and zt_cannon_pending_probe_yield(
                self.ai.time,
                self.ai.not_started_but_in_building_tracker(UnitID.PHOTONCANNON),
                self.ai.supply_workers,
                nexus_in_flight=(
                    self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)
                    + sum(1 for th in self.ai.townhalls if not th.is_ready)
                ),
            )
        )
        if _o359_yield_now != self._o359_yield_active:
            self._o359_yield_active = _o359_yield_now
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O359-③:探机让位{'触发' if _o359_yield_now else '解除'}"
                    f"(农{self.ai.supply_workers},矿{self.ai.minerals:.0f})"
                ),
            })
        # O146-①(元诊断:赢局退出时 15-20 农,现局被刹车家族压在 12):
        # t≤350 且非急性窗且农民 <16 → 必产,一切 yield/brake 不得压
        # O353-②(o352 六局尸检):ZT 两矿 floor 16→28 —— g1 农民被 16
        # 钉死 240s,全局采矿 ~756/min(两矿饱和应 ~1800/min),是一切
        # no_money 的上游;一矿保持 16(一矿要冲刺出兵)。
        _probe_floor = probe_floor_needed(
            self.ai.time,
            self.ai.supply_workers,
            _acute,
            floor=probe_floor_cap(
                self._opp_race == "zerg" and self._ai_build == "timing",
                self.ai.townhalls.amount,
            ),
        )
        # O203:经济崩溃底线——农民掉到临界值以下时,无论 rush/transition/
        # 重建窗,优先补农民。没有农民就没有矿物,没有矿物舰队/塔都造不出。
        _econ_floor = (
            nexus_fund_probe_hard_floor(
                self.ai.supply_workers, self._o381_nexus_fund_reason
            )
            if self._o381_nexus_fund_active
            else probe_economy_hard_floor(
                self.ai.supply_workers, self.ai.townhalls.amount
            )
        )
        # O311-① 已证伪回退(o311 双 lane 0-10):ZT 单矿农民上限 20 看似
        # 省 250-400 矿买防御,实测农民少 → 收入少 → 首波兵更薄(我6-10
        # supply vs 此前 8-12),基地照丢且经济更穷。农民的账不能按
        # 「饱和溢出」算 —— 首波战损 9-12 后,超产的 4-8 农恰是重建火种。
        if _probe_floor or _econ_floor or (
            (not self._rush_active or _rush_hold)
            and not _probe_yield
            # O130-①:农民 <8 豁免冲刺闸(经济活命优先于链纯洁)
            and not (_sprint and sprint_blocks_probes(self.ai.supply_workers))
        ):
            self._build_probes(
                self.ai.ready_townhalls, hard_floor=_econ_floor
            )
        # O145-①(o144 局3 实证):农民 402-643 恒 12-13(240s 零增长,矿 280
        # 躺着)—— 各闸静态读都假,取证事件直接读(30s 节流,有农民在产/
        # 无基地/开局序列期不报)
        if (
            self.ai.time > 200
            and self.ai.supply_workers
            < min(
                zerg_macro_worker_cap(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    mature_air_fleet=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        ) >= 16
                        and self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.VOIDRAY, include_pending=False
                        ) >= 8
                    ),
                ),
                22 * max(1, self.ai.townhalls.amount),
            )
            and self.ai.ready_townhalls
            and not cy_unit_pending(self.ai, UnitID.PROBE)
            and self.ai.time - getattr(self, "_probe_block_logged_at", 0.0) > 30.0
        ):
            self._probe_block_logged_at = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O145:农民停滞 wrk={self.ai.supply_workers}"
                    f"(rush={self._rush_active},hold={_rush_hold},"
                    f"yield={_probe_yield},sprint={_sprint},急性={_acute},"
                    f"矿{self.ai.minerals:.0f},左{self.ai.supply_left:.0f},"
                    f"闲置基地{len(self.ai.ready_townhalls.idle)},"
                    f"过渡={self._transition_active},转舰队={self._fleet_transitioned})"
                ),
            })
        self._ensure_townhall()  # Q4:保底主基地(被打爆到 0 且有矿区价值时重建)
        self._early_scout()      # pivot:2分钟自动派一个探机看对面开局
        self._update_early_scout_route()  # O36:多出生点逐点推进(4人图不赌单点)
        self._evaluate_scout_intel()  # O9:侦查情报→开局决策(t≈170s,一局一次)
        self._rescout()  # O71:二次侦查(t=250 派出,敌兵出门前复核开局)
        self._update_rush_state()  # pivot:rush 检测/解除(响应包=叉子+塔+守家)
        self._update_threat_state()  # E9:中局威胁检测/解除(carrier,塔满+地面豁免+停开矿)
        self._update_transition_state()  # O92:过渡形态状态机(carrier,rush确认→地面过渡→转舰队)
        # B4③(QueenBot rush 应激清单)经济侧联动:停气+取消在建非关键科技。
        # 放 rush 检测之后:本帧最新状态;role 改动先于 _after_step 的 Mining 执行生效。
        self._rush_economy_response()
        # O94-C:首波农民协防(炮塔/叉子就绪前的物理空窗,农民坡口顶 10-20s)
        self._rush_worker_escort()
        # E3d: rush 期间资源全部让位防御链(叉子/塔) —— 暂停科技链(cybercore/星门/
        # 第二气)、造农民、追加产能、滚雪球、前线塔;rush 解除后各自恢复。
        # 保底:_rush_gateway_boost 保证兵营产能,升级循环保留 FORGE(炮塔前置,见下)。
        # O80c(n5 系实证):O71 持有期**不停科技链** —— 持有窗 t=330-600 全停 =
        # 舰队晚 ~4 分钟,恢复战(t=750+ 二波)撞上零舰队;E3d 的暂停是给
        # 「接触式 rush 急性窗」设计的,持有期农民(O75)+塔+科技并行养得起。
        _rush_hold_tech = (
            self._rush_hold_until is not None
            and self.ai.time < self._rush_hold_until
        )
        # O83/O85/O86/O87 舰队饥饿信号已在上方(macro_plan 注册后)算好:
        # _fleet_starved(就绪口径,救 FB)/ _fleet_starved_capacity(容量口径,
        # 拦塔/拦追加产能)。
        # O216f(o216e-vh-zerg-timing game_01 双车道实证):Zerg Timing 的 sprint
        # 把科技链(CYBERNETICCORE→STARGATE→FLEETBEACON)冻结 200s+,星门 450s
        # 才出现、首舰 731s 才出,transition 退出后无舰队可转。Timing 不是 Rush,
        # 波次晚,允许 sprint 期间并行建核心科技,把舰队科技窗口提前。
        _sprint_freeze_tech = _sprint and not (
            self._opp_race == "zerg" and self._ai_build == "timing"
        )
        # O568:Macro 掉矿基金会在外层冻结整个 _build_flow_structures，
        # O568 1125-1519s 因此在 1765-7460 矿银行下恒0 Stargate。
        # 舰队曾成型且银行留足 Nexus 全款时，独立串行恢复
        # Cybercore→Stargate→FleetBeacon；不解冻升级/追加产能等普通消费。
        _macro_recovery_sid = None
        if not self._structure_present_or_pending(UnitID.CYBERNETICSCORE):
            _macro_recovery_sid = UnitID.CYBERNETICSCORE
        elif (
            any(s.is_ready for s in structures_dict[UnitID.CYBERNETICSCORE])
            and not self._structure_present_or_pending(UnitID.STARGATE)
        ):
            _macro_recovery_sid = UnitID.STARGATE
        elif (
            any(s.is_ready for s in structures_dict[UnitID.STARGATE])
            and not self._structure_present_or_pending(UnitID.FLEETBEACON)
        ):
            _macro_recovery_sid = UnitID.FLEETBEACON
        if zerg_macro_fleet_infrastructure_recovery_active(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            first_fleet_seen=self._first_fleet_seen(),
            nexus_fund_active=self._o381_nexus_fund_active,
            current_bases=self.ai.townhalls.amount,
            minerals=self.ai.minerals,
            missing_infrastructure=_macro_recovery_sid is not None,
        ):
            _recovery_bases = [th.position for th in self.ai.ready_townhalls]
            _recovery_base = (
                min(
                    _recovery_bases,
                    key=lambda pos: pos.distance_to(self.ai.start_location),
                )
                if _recovery_bases
                else self.ai.start_location
            )
            _macro_recovery_rc = self._dispatch_structure(
                _macro_recovery_sid,
                _recovery_base,
                critical=True,
                nexus_fund_exempt=True,
            )
            if (
                _macro_recovery_rc == "dispatched"
                or event_throttle_ok(
                    self.ai.time,
                    getattr(self, "_o568_infra_recovery_log_ts", -9999.0),
                    30.0,
                )
            ):
                self._o568_infra_recovery_log_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O568:掉矿基金内恢复舰队基建"
                        f"({_macro_recovery_sid.name},派工={_macro_recovery_rc},"
                        f"矿={self.ai.minerals:.0f},气={self.ai.vespene:.0f})"
                    ),
                })
        # 航母流的分矿补气不随扩张基金或过渡期冻结；急性 rush 仍优先生存。
        if self._flow.name == "carrier" and not self._rush_active:
            self._ensure_expansion_gas()
        if (
            (not self._rush_active or _rush_hold_tech)
            and not _rebuild_nexus
            and not self._o381_nexus_fund_active
            and not _sprint_freeze_tech
        ):
            # O43(o42 bench 实证):开矿攒钱预留期间科技链(星门/舰队航标 ~450 矿)
            # 也让位 Nexus —— 预留只剩农民/气矿/pylon 花费,Nexus 从 t=490 提前到
            # ~430,分矿塔链才能在 10 分钟波(t≈560)前落地(塔链=水晶25s+塔29s,
            # 晚一秒都是"无塔"丢矿)。气矿照采(航母的气不能断)。
            # O216f:Zerg Timing sprint 期间强开 core_allowed,确保 cybercore/stargate/FB
            # 都能排队,不被持有期/预留卡住。
            _zerg_timing_sprint_core = (
                _sprint
                and self._opp_race == "zerg"
                and self._ai_build == "timing"
            )
            await self._build_flow_structures(
                building_counter, structures_dict,
                # O51:含 pending 等待期;O93-B1:转舰队后科技链不再让位持有期
                # (o92 局3:持有期恒 True → 解冻后星门/FB 仍零建,死锁)
                # O145-②:但扩张攒钱预留(_fleet_reserve,评分≥25 豁免首舰
                # 前提后)期间让位 —— 否则 SG/FB 把 Nexus 的 400 吃光,
                # bases=1 到死(o144 局3 实证:SG 570/FB 616,二矿从未开)
                # O166: 单矿早期核心科技(CYBERNETICCORE/STARGATE)缺失时，即便想开二矿
                # 也不冻结科技链 —— 否则 Nexus 工人在目标点干等钱、科技又建不了，两头空。
                core_allowed=(
                    core_tech_allowed(_expand_holding, self._fleet_transitioned)
                    or _early_core_missing
                    or _zerg_timing_sprint_core
                    or self._flow.name == "carrier"
                ) and (self._flow.name == "carrier" or (
                    not _fleet_reserve
                    and not self._o380_cannon_fund_active
                    and not self._o381_nexus_fund_active
                )),
            )
            # O13:每个就绪基地双气满采,优先级高于一切矿物开销(气矿买上再谈产能/滚雪球)
            # O124-②:过渡期缓气(叉海不吃气),退出后恢复满采
            if self._flow.name != "carrier" and not transition_pauses_gas(self._transition_active):
                self._ensure_expansion_gas()
            # O79:每个就绪基地保底 2 pylon(电力跟 Nexus 走,不等防御激活)
            # O127-①:防御紧急且 forge 未拍 → 保底水晶让位(o126b 局1:O79
            # 路径 90/110 各 100 矿偷 forge 资金窗,上轮漏网)
            if not forge_first_pylon_yield(
                self._defense_urgent,
                bool(self.manager_mediator.get_own_structures_dict[UnitID.FORGE]),
                self.ai.supply_left,
            ):
                self._ensure_expansion_pylon()
                self._ensure_expansion_wall_gateway()
            # 按流派配置扩产能(矿富余追加产兵建筑,治"矿堆花不出去")
            # O43:预留期间不追加(第二星门 150 矿同样抢 Nexus 基金)
            # O67(Terran Rush game_01 实证):E9 威胁期也不追加 —— 敌压境时
            # 追加星门抢光塔钱(「等钱造PHOTONCANNON」干等,0 塔基地被推平)。
            # O86(n5m-terran-power game_02 / terran-timing game_03 实证):舰队饥饿
            # 期更不追加 —— 3-4 座星门(450-600 矿气)先于 FB 落地 = 无科技可用的
            # 死钱,FB(300矿)被挤得 200s 落不了地,中局波(t≈500-540)到脸时
            # 舰队零产出。产能 > 科技是本末倒置,先 FB 后星门。
            # O182:星门被拆光且有余钱时紧急重建产能，避免 late-game 气体烂银行
            # 却造不出舰队。前置：FB 还在科技链上、非 rush/timing 冲刺保命期、
            # 至少还有一个基地能落建筑。
            # O376-⑥(o375a g2 实证):30s 冷却 —— 星门建造 43s,就绪+在途
            # 归零窗内每帧都满足触发,1260s 一秒连发 15 条注册;冷却期
            # 不重注册(sg_rebuild_cooldown_ok),落成/在途出现判据自灭。
            _sg_ready_and_pending = (
                len(self.manager_mediator.get_own_structures_dict[UnitID.STARGATE])
                + self.manager_mediator.get_building_counter[UnitID.STARGATE]
            )
            if (
                _sg_ready_and_pending == 0
                and self.ai.townhalls.amount >= 1
                and self._structure_present_or_pending(UnitID.FLEETBEACON)
                and not self._rush_active
                and not self._timing_sprint
                and self.ai.can_afford(UnitID.STARGATE)
                and sg_rebuild_cooldown_ok(
                    self.ai.time, self._o182_sg_rebuild_last
                )
            ):
                self._o182_sg_rebuild_last = self.ai.time
                self.ai.register_behavior(
                    BuildStructure(self.ai.start_location, UnitID.STARGATE)
                )
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O182:紧急重建星门(0 SG,有余钱)",
                })
            if (
                not _expand_holding
                and not self._o380_cannon_fund_active
                and zerg_macro_carrier_floor_spending_allowed(
                    fund_active=self._codrive_carrier_floor_fund_active,
                    purpose="production",
                )
                and not _fleet_starved_capacity
                and not tech_yields_to_threat(
                    self._threat_active, self._rush_active
                )
            ):
                self._build_extra_production(structures_dict)
            if (
                not self._o380_cannon_fund_active
                and zerg_macro_carrier_floor_spending_allowed(
                    fund_active=self._codrive_carrier_floor_fund_active,
                    purpose="bank",
                )
            ):
                self._spend_bank()  # Q3:存款淤积时换成开矿/追加产能
            self._build_forward_pylon()  # F1: 前线水晶塔(投送),各流派共用
        # O98-③c(o97 局2 实证):过渡期 CYBERNETICSCORE 豁免 E3d rush 全停 ——
        # 追猎是气出口 + 对蟑螂/刺蛇波的关键 DPS(局2:气烂 2000,二波
        # 30 supply 穿 8 叉)。星门/FB 仍冻结;can_afford 守卫让急性窗
        # 自然让位塔/叉(矿 <150 时本就不建)。
        if transition_needs_cybercore(
            self._transition_active,
            self._structure_present_or_pending(UnitID.CYBERNETICSCORE),
            # O103-①:先有两个叉站岗再谈追猎科技(局3/5:cyber 抢 150 矿,
            # 首叉 156→183)
            ground_army=(
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
                + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.STALKER)
            ),
        ) and not _rebuild_nexus:
            await self._build_core_structure(UnitID.CYBERNETICSCORE)
        # O108-②(o107 局4 实证):重建窗内 SG/FB 同样豁免 E3d rush 全停 ——
        # 局4:420 转舰队(评分36),425 波次接触 → rush_active 恒真 → 刚解冻
        # 的科技链被 E3d 重新冻结,SG 到死(t=476)没拍。豁免只挂重建窗
        # (首舰出场即恢复 rush 停产语义);can_afford 守卫让急性窗资金仍
        # 优先塔/叉。FB 沿用「需就绪星门」特判。
        if (
            self._flow.transition is not None
            and fleet_rebuild_window(
                self._fleet_transitioned, self._first_fleet_seen()
            )
            and not _rebuild_nexus
        ):
            # O112-②(o110 局1/3/4 实证):有二矿 → SG/FB 优先落分矿
            # (主基 3x3 槽被塔/兵营占满,分矿槽位全新)
            _others = [
                th for th in self.ai.townhalls.ready
                if th.position.distance_to(self.ai.start_location) > 5.0
            ]
            _tech_base = (
                _others[0].position
                if tech_goes_to_expansion(True, len(_others))
                else None
            )
            if not self._structure_present_or_pending(UnitID.STARGATE):
                await self._build_core_structure(UnitID.STARGATE, base=_tech_base)
            elif (
                not self._structure_present_or_pending(UnitID.FLEETBEACON)
                and [s for s in structures_dict[UnitID.STARGATE] if s.is_ready]
            ):
                # O228(o224-lane1 game_02 实证):FB 走 can_afford 派工,矿到 300 同帧
                # 被 zealot/探机/塔抢走,O110 自救 95 次全 no_money,FB 到死未落。
                # Zerg Timing 改关键件钉点派工(同 O147 forge:驻点等钱=钱到立刻
                # 开工),让 FB 排进资金第一顺位;其余流派维持 can_afford 守卫。
                if self._opp_race == "zerg" and self._ai_build == "timing":
                    self._dispatch_structure(
                        UnitID.FLEETBEACON,
                        _tech_base or self.ai.start_location,
                        critical=True,
                    )
                else:
                    await self._build_core_structure(
                        UnitID.FLEETBEACON, base=_tech_base
                    )
        # O109-③(o108 局3 实证):分矿供电豁免 rush 全停(仅 transition 流派)——
        # 局3 分矿晶落后 Nexus ~80-100s(波次接触期上面整块被跳),分矿塔
        # 恒 0-1、两掉两分矿。与块内调用幂等(在建计数 + max_on_route 去重)。
        if self._flow.transition is not None and not _rebuild_nexus:
            # O127-①:防御紧急且 forge 未拍 → 保底水晶让位(o126b 局1:O79
            # 路径 90/110 各 100 矿偷 forge 资金窗,上轮漏网)
            if not forge_first_pylon_yield(
                self._defense_urgent,
                bool(self.manager_mediator.get_own_structures_dict[UnitID.FORGE]),
                self.ai.supply_left,
            ):
                self._ensure_expansion_pylon()
                self._ensure_expansion_wall_gateway()
        # O105-③a(o104 局2/局5 实证):重建窗星门双开 —— 串行 SG1→SG2 亏一整个
        # 建造周期(~45s),首舰 ~640→~680 撞 650-720 大波;钱够两座就同时拍
        # O216d:FB 实体落成前不双开,否则第二座星门直接吃掉 FB 的 300 矿。
        if (
            stargate_double_opener(
                self._fleet_transitioned,
                self._first_fleet_seen(),
                len(structures_dict[UnitID.STARGATE])
                + self.manager_mediator.get_building_counter[UnitID.STARGATE],
                self.ai.minerals,
                self.ai.vespene,
            )
            and self._fb_entities_now > 0
            and not self._o380_cannon_fund_active
        ):
            await self._build_core_structure(UnitID.STARGATE)
        # O218(o217 lane1/lane2 game_01 双实证):转舰队后星门恒 1 ——
        # extra_production 被 threat/_fleet_starved_capacity/_expand_holding
        # 常年闸住,气烂 400-736 而舰队 300s 只涨 1-4 艘,被 60+ supply 波滚平。
        # FB 实体在 + 首舰已出 + 气 ≥400(留 250 产舰) + SG 数 < min(8, 1+就绪基地)
        # → 直接补一座星门(can_afford 守卫,不抢塔/Nexus 保命钱)。
        _sg_total_o218 = (
            len(structures_dict[UnitID.STARGATE])
            + self.manager_mediator.get_building_counter[UnitID.STARGATE]
        )
        if (
            # O249(o248-lane1 game_01 实证):O248 不再强制 transition 后
            # _fleet_transitioned 永假,O218 追加 SG 整局不触发(星门恒 1);
            # 改为转舰队 或 首舰已出 皆可(Timing 直爬路线同样生效)。
            (self._fleet_transitioned or self._first_fleet_seen())
            and self._fb_entities_now > 0
            and self._first_fleet_seen()
            and not zerg_macro_stargate_hard_capped(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                stargates=_sg_total_o218,
            )
            and not zerg_macro_maxed_stargate_capped(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                supply_used=self.ai.supply_used,
                stargates=_sg_total_o218,
                tempests=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                ),
                voidrays=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.VOIDRAY, include_pending=False
                ),
            )
            and _sg_total_o218 < min(8, 1 + self.ai.townhalls.ready.amount)
            and self.ai.vespene >= 400.0
            # O367-⑤b(o366b 尸检):矿判据 —— 矿 <150 时钉点 no_money
            # 事件空转(o366b 三次,气随后被泄掉永不重试);矿 ≥150
            # (SG 造价)才派工,否则等矿帧重试。与 O301-③ 移除
            # can_afford 帧判不矛盾(那防矿振荡闸死钉点);本门只看
            # 单一矿价,「买得起才挂点」。
            and extra_stargate_minerals_ok(self.ai.minerals)
            # O301-③(o300b game_03 实证):can_afford 门挡在钉点之外 —— 矿
            # 振荡 0-175 时闸不开,钉点永远不成立,SG1 整局、气 1060 烂。
            # ZT 走 critical 钉点(驻点等钱=钱到即开工,O229),不需要帧判
            # 钱够;非 ZT 路径 _build_core_structure 内部自带 can_afford
            # 守卫(5823),本门移除两侧都安全。
            # O233(o232-lane1 game_01 实证):rush latch 长期化把追加 SG 闸死,
            # 舰队 280s 卡 1 艘;放宽为「急性 rush(家 40 格敌 ≥4)」才闸,
            # 波间隙 latch 不挡产能。
            and not (
                self._rush_active
                and sum(
                    1 for u in self.ai.enemy_units
                    if not u.is_structure and is_combat_type(u.type_id)
                    and u.position.distance_to(self.ai.start_location) < 40
                ) >= 4
            )
            # O364-①:Nexus 资金窗独占期第 2+ 星门 hold(O218 追加
            # SG 前提含首舰已出 → 恒为 2+ 座,属 hold 清单)
            and not (
                self._o364_nexus_fund_hold()
                and nexus_fund_hold_blocks("STARGATE", _sg_total_o218)
            )
            and not self._o380_cannon_fund_active
        ):
            # O229(o227-lane2 game_01 实证):O218 事件连发 58+ 次但 SG2 至死
            # 未落成 —— can_afford 帧判后矿被 zealot/探机/塔同帧抢走,与 FB
            # 同型。Zerg Timing 追加星门同样改关键件钉点派工(驻点等钱)。
            # O295-①(o294a game_02 实证):钉点仍不落地 —— 主基带电 3x3 槽
            # 归零(no_placement),事件每帧无条件刷屏 100+ 次掩盖真因。
            # 改:就绪基地逐个试落位(主基满了落分矿);全部 no_placement →
            # 钉点补电(O55 同构自救);事件只在结果变化时记(节流治刷屏)。
            if self._opp_race == "zerg" and self._ai_build == "timing":
                _rc = None
                _blocs = [th.position for th in self.ai.townhalls.ready]
                for _bloc in (_blocs or [self.ai.start_location]):
                    _rc = self._dispatch_structure(
                        UnitID.STARGATE, _bloc, critical=True
                    )
                    if _rc == "dispatched":
                        break
                if _rc == "no_placement":
                    self._dispatch_structure(
                        UnitID.PYLON, self.ai.start_location, critical=True
                    )
                # O370-⑤b(o369 尸检):dispatched 簿记 —— 两次追加
                # 「dispatched 后没落成」实证(条目被 O362 保险丝/
                # O118-② 快回收 pop 后气门已关,无人重钉),30s 未
                # 落成走下方重钉通道。
                if _rc == "dispatched":
                    self._o370_sg_pin_at = self.ai.time
                # O363-④d:rc 振荡期 rc-change 簿记每帧刷屏(dispatched↔
                # no_placement 逐帧翻转实证)—— 加 30s 节流(只节流言、
                # 不节流派工,O357-④ 规约)。
                if _rc != getattr(self, "_o218_last_rc", None) and event_throttle_ok(
                    self.ai.time, self._o218_log_ts
                ):
                    self._o218_last_rc = _rc
                    self._o218_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O218:气烂银行追加星门(SG={_sg_total_o218},"
                            f"气={self.ai.vespene:.0f},派工={_rc})"
                        ),
                    })
            else:
                await self._build_core_structure(UnitID.STARGATE)
                # O364-⑤c(o363b g1 实证):非 ZT 分支簿记原本零节流 ——
                # rush lane 走本分支,条件持续成立时每帧 append
                # (674-729s 刷上百条);与 ZT 分支同 30s 节流
                # (只节流言、不节流建造,O357-④ 规约)。
                if event_throttle_ok(self.ai.time, self._o218_log_ts):
                    self._o218_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O218:气烂银行追加星门(SG={_sg_total_o218},"
                            f"气={self.ai.vespene:.0f})"
                        ),
                    })
        if terran_macro_sg_recovery_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
            stargates=_sg_total_o218,
            fb_ready=self._fb_entities_now > 0,
            minerals=self.ai.minerals,
            vespene=self.ai.vespene,
        ):
            _rc414 = self._dispatch_structure(
                UnitID.STARGATE, self.ai.start_location, critical=True
            )
            if _rc414 == "dispatched":
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O414:Terran Macro恢复四星门地板",
                })
        # O369-⑥(o368b g2 实证):星门按舰队缺口硬钉 —— O218 等气烂
        # 银行(气 ≥400)触发太晚:g2 追加 794s 才动、到死只有 3 座
        # (胜局 844s 已 7 座);舰队缺口在前、气淤积在后,等气就是
        # 等死。FB 落成后:就绪 SG 全忙(产线满载,加产能不浪费)
        # 且舰队(含在产)<8 且 SG 总数 <3 → 直接 critical 钉
        # SG2/SG3;矿 <150 不钉(O367-⑤b 矿门兼容:穷局钉点
        # no_money 空转,o366b 三次实证)。与 ① latch 不冲突:
        # latch 只活在 FB 未落时,本钉要求 FB 已落。
        _sg_ready_o369 = [
            s for s in structures_dict[UnitID.STARGATE] if s.is_ready
        ]
        if (
            zerg_sg_pin_lane_active(self._opp_race, self._ai_build)  # O376-①
            and sg_gap_pin_needed(
                fb_entities=self._fb_entities_now,
                ready_sg=len(_sg_ready_o369),
                ready_sg_all_busy=all(
                    not s.is_idle for s in _sg_ready_o369
                ),
                fleet=_fleet_total_now,
                sg_total=_sg_total_o218,
                minerals=self.ai.minerals,
                vespene=self.ai.vespene,
            )
        ):
            _rc = self._dispatch_structure(
                UnitID.STARGATE, self.ai.start_location, critical=True
            )
            if _rc == "dispatched":
                self._o370_sg_pin_at = self.ai.time  # O370-⑤b:同 O218 簿记
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O369:舰队缺口硬钉星门(SG={_sg_total_o218},"
                        f"舰队={_fleet_total_now})"
                    ),
                })
            elif event_throttle_ok(self.ai.time, self._o369_sg_gap_ts):
                # 失败 30s 节流(只节流言不节流钉点,O357-④ 规约)
                self._o369_sg_gap_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O369:舰队缺口硬钉星门失败={_rc}",
                })
        # O375-③a(o374b 三局尸检):SG1 落成即钉 SG2 —— o373b 胜局
        # 配方 SG2@413.8s;o374b latch 提前触发(g1 450.2s/g2 395.1s)
        # 后 O326-②(FB 在途+气≥400+豁免 latch/基金窗)与 O369-⑥
        # (FB 已落成)双双够不到,SG2 饿死 851.8/871.9/全程没有。
        # pre-FB 窗口 critical 钉 SG2:豁免疫 FB latch 暂停清单与
        # 基金窗 SG2 让位(150/150 由 latch 钉 FB 的预扣口径
        # fb_latch_pin_afford_ok 保底,FB 不被饿死);二矿让位
        # (sg2_pin_economy_ok)与 Nexus 资金窗独占
        # (nexus_fund_hold_blocks)两道既有闸保留,SG2 不抢扩张
        # 全款;30s 节流防连拍(O333-④ 同规约),dispatched 簿记
        # 走 O370-⑤b 同一 30s 重钉通道。FB 落成后判据自灭,回归
        # O326-②/O369-⑥ 常态通道。
        if (
            zerg_sg_pin_lane_active(self._opp_race, self._ai_build)  # O376-①
            and sg2_pre_fb_pin_needed(
                sg1_ready=len(_sg_ready_o369) > 0,
                sg_total=_sg_total_o218,
                fb_entities=self._fb_entities_now,
            )
            and sg2_pin_economy_ok(self.ai.townhalls.amount, self.ai.minerals)
            and self.ai.can_afford(UnitID.STARGATE)
            and self.ai.time - self._o375_sg2_last > 30.0
            and not (
                self._o364_nexus_fund_hold()
                and nexus_fund_hold_blocks("STARGATE", _sg_total_o218)
            )
        ):
            self._o375_sg2_last = self.ai.time
            _rc = self._dispatch_structure(
                UnitID.STARGATE, self.ai.start_location, critical=True
            )
            if _rc == "dispatched":
                self._o370_sg_pin_at = self.ai.time  # O370-⑤b:同 O218 簿记
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O375:SG1落成即钉SG2(豁免FB latch预扣,"
                        f"SG={_sg_total_o218})"
                    ),
                })
            else:
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O375:SG2预扣钉点失败={_rc}",
                })
        # O378-②(o377a 三局尸检):E10 航母转型点/时间盒(O377-②)
        # 触发即 critical 钉 SG2 —— o377a 实证 E10 时间盒 480s 准点
        # 触发但单 SG+风暴排队,首航母落地 +130-155s(608-638s,
        # 验收 ≤480s 永远 FAIL),三局 SG2 全在 743s+:fleet≥5@
        # [500,570] 数学上不可达,recipe_push_exempt(O377-①b)的
        # 窗成死代码。转型 latch(_pivot_tempest_mode 置位)即钉:
        # 豁免 FB 基金窗预扣(fb_fund_sg2_blocked 不入闸,与
        # O375-③a「豁免疫 FB latch/基金窗」同教义 —— 时间盒硬转
        # 时 FB 多半已落,窗已关;即便窗开,SG2 的 150/150 是舰队
        # 成型关键链,不让位);二矿让位(sg2_pin_economy_ok)与
        # Nexus 资金窗独占(nexus_fund_hold_blocks)两道既有闸
        # 保留,SG2 不抢扩张全款;30s 节流与 O370-⑤b 重钉簿记
        # 走既有通道(与已有 SG2 通道对齐)。SG 总数 ≥2 判据自灭。
        if (
            e10_sg2_pin_needed(self._o378_e10_sg2_needed, _sg_total_o218)
            and sg2_pin_economy_ok(self.ai.townhalls.amount, self.ai.minerals)
            and self.ai.can_afford(UnitID.STARGATE)
            and self.ai.time - self._o375_sg2_last > 30.0
            and not (
                self._o364_nexus_fund_hold()
                and nexus_fund_hold_blocks("STARGATE", _sg_total_o218)
            )
        ):
            self._o375_sg2_last = self.ai.time
            _rc = self._dispatch_structure(
                UnitID.STARGATE, self.ai.start_location, critical=True
            )
            if _rc == "dispatched":
                self._o370_sg_pin_at = self.ai.time  # O370-⑤b:同 O218 簿记
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O378:E10转型即钉SG2(豁免FB基金窗预扣,"
                        f"SG={_sg_total_o218})"
                    ),
                })
            else:
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O378:E10 SG2钉点失败={_rc}",
                })
        # O370-⑤b(o369 尸检):追加星门钉点 30s 未落成重钉 ——
        # O218/O369-⑥ 「dispatched 后没落成」归因:钉点派工后气被
        # 产线花掉气门(≥400)关闭,触发闸永假;条目被 O362 保险丝/
        # O118-② 快回收 pop(工人走位中死亡/被拽)即无人重钉。实体
        # /在途任一出现即销账;30s 仍无 → 不依赖气门无条件重钉一次
        # 并重计 30s;重钉 rc 即归因证据(taken/no_placement/
        # pin_fuse_cd 直接可读),30s 节流打事件。
        _o370_sg_pending = self._structure_present_or_pending(UnitID.STARGATE)
        if _o370_sg_pending and self._o370_sg_pin_at > 0.0:
            self._o370_sg_pin_at = 0.0  # 落成/在途销账
        elif (
            zerg_sg_pin_lane_active(self._opp_race, self._ai_build)  # O376-①
            and stargate_pin_retry_needed(
                self._o370_sg_pin_at, self.ai.time, _o370_sg_pending
            )
        ):
            _o370_retry_rc = None
            for _bloc in (
                [th.position for th in self.ai.townhalls.ready]
                or [self.ai.start_location]
            ):
                _o370_retry_rc = self._dispatch_structure(
                    UnitID.STARGATE, _bloc, critical=True
                )
                if _o370_retry_rc == "dispatched":
                    break
            self._o370_sg_pin_at = (
                self.ai.time if _o370_retry_rc == "dispatched" else 0.0
            )
            if event_throttle_ok(self.ai.time, self._o370_sg_retry_ts):
                self._o370_sg_retry_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O370:追加星门30s未落成重钉(派工={_o370_retry_rc})"
                    ),
                })
        # O83(n5m-zerg-rush game_03 实证):舰队饥饿豁免 —— 慢性威胁/持续抄家时
        # rush 分支(上)与 E9 让位(tech_yields_to_threat)把舰队航标永久冻结:
        # 3 就绪星门 250s 零产出、气烂 2500+ 败亡(流派出兵全是耗气的暴风/航母)。
        # 气银行 ≥600 + 无 FB + 有就绪星门 = 管线明确停转,防御已饱和后
        # FB(300矿/200气)豁免一切冻结单独补建。急性 rush 窗(O67)气攒不到
        # 600,语义不受影响。
        # O85(n5m-terran-timing game_01 实证):豁免不能再让 _expand_holding ——
        # 拉锯局 Nexus pending/重建几乎常驻,holding 把豁免一并跳过,FB 照旧死锁
        # (SG 就绪 300s、气 2400、无 FB)。舰队饥饿时 FB > 下一矿(O56/O57 同构:
        # 舰队成型前不开三矿,同理舰队饥饿时先 FB 后 Nexus)。
        # O92:过渡形态期冻结 FB 豁免 —— 豁免的本意是救舰队管线,过渡期舰队
        # 是故意推迟的(气攒着无害,追猎也在吃),转舰队后豁免自然恢复。
        if (
            _fleet_starved
            and not self._transition_active
            # O364-①:Nexus 资金窗独占期 FB 钉点 hold(300/200 是
            # Nexus 400 矿窗的同台竞争者;threat 豁免在判据内)
            and not (
                self._o364_nexus_fund_hold()
                and nexus_fund_hold_blocks("FLEETBEACON", 0)
            )
        ):
            # O235(o234-lane1 game_01 实证):中后局 FB 被拆后重建走 can_afford
            # 同帧抢单老路,气烂 2400/5 星门/舰队停产 300s+ 僵死。Zerg Timing
            # FB 重建同走 O228 关键件钉点派工。
            if self._opp_race == "zerg" and self._ai_build == "timing":
                self._dispatch_structure(
                    UnitID.FLEETBEACON, self.ai.start_location, critical=True
                )
            else:
                await self._build_core_structure(UnitID.FLEETBEACON)
        # O93-B3:FB 建造停滞自救(买得起+有就绪星门却始终无 FB 实体 →
        # 落位静默失败/tracker 泄漏,见方法注释)。_fleet_starved 豁免只管注册,
        # 不管"注册了但永远建不出来"。
        if not self._o381_nexus_fund_active:
            self._fleet_stall_watchdog(structures_dict)
        # O357-②(o356b g2/o355a g2 实证):O264 母舰块前移到 O239 航母块
        # 之前 —— 旧序 O239 在前,ms_window 判据是「矿<400」,矿一跨
        # 400 窗关、O239 同帧先花 350 矿点航母(o356b g2:747.3→749.9、
        # 791.5→791.7 两次实锤;o355a g2:794.2s 同款;o356b g2 窗开
        # ~10 次母舰 0 艘)。母舰块每帧先判:买得起就先下母舰,同帧
        # 截胡结构性消除。O356-② 的 supply 门与钉水晶自救原样保留
        # (本块 if/elif),O239/O260 的 not self._ms_window 抑制不动。
        # O264-②(司令观察③):舰队 ≥3 艘后补母舰 —— 隐身场(Cloaking Field)
        # 覆盖航母/暴风/地面混编,Zerg Timing AI 反隐靠眼虫、推进通常不带,
        # 隐身期舰队存活显著拉长;母舰本体还有光束输出。只吃烂气窗口
        # (气够且买得起才点,400/400 不抢舰队产能资金窗);全局 1 艘。
        # O266b(o266 双 lane 实证):Nexus 全程在产农 → idle 永不成立,
        # 母舰整轮零出场;改为允许排队(跟在 1 个农民后 +12s,可接受)。
        # O356-②c(o355b g1 实证):下单门气 600→400,与 O355-① 的窗判据
        # (min_gas=400)一致 —— 旧门 600 与窗 400 错位,窗内气上 739 但
        # 「同帧 400 矿+600 气」概率为零,母舰永远差最后一步。
        _ms_order_ready = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not self._o381_nexus_fund_active
            and self._fb_entities_now > 0
            and self.ai.vespene >= 400.0
            and (
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
                + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
            ) >= 3
            and (
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.MOTHERSHIP
                )
                + cy_unit_pending(self.ai, UnitID.MOTHERSHIP)
            )
            == 0
            and self.ai.can_afford(UnitID.MOTHERSHIP)
            # O327-③(o326a 尸检):经济门 —— 3 基地或 ≥36 农才出母舰;
            # 2 基地 22-28 农局 300/300 + 占 Nexus 队列 71s 是净负。
            and mothership_economy_ok(
                self.ai.townhalls.amount, self.ai.supply_workers
            )
        )
        # O356-②d(o355b g1 实证):supply 余量门 —— 终局矿 590/气 437
        # 全满足但 199/200,母舰 8 人口卡死;O109-① 的舰队人口 buffer
        # 闸要 _transition_active/_fleet_transitioned,ZT 两旗常年假
        # (O297-①),buffer 在 ZT 局从不触发。下单条件除 supply 外全
        # 满足而 supply_left <10 → 钉一根水晶(30s 节流),人口补上后
        # 下帧自动下单(自校正,无 latch)。
        if _ms_order_ready and mothership_supply_ok(self.ai.supply_left):
            for _th in self.ai.townhalls.ready:
                if _th.orders and len(_th.orders) >= 2:
                    continue  # 队列里已有 2 条(农民+母舰在途)就别再压
                _th.train(UnitID.MOTHERSHIP)
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O264:母舰开造(隐身场保舰队)",
                })
                break
        elif (
            _ms_order_ready
            and self.ai.time - self._o356_supply_pin_ts > 30.0
        ):
            self._o356_supply_pin_ts = self.ai.time
            _prc_ms = self._dispatch_structure(
                UnitID.PYLON, self.ai.start_location,
                needs_power=False, critical=True, max_on_route=99,
            )
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O356:母舰supply卡死补水晶"
                    f"(左{self.ai.supply_left:.0f},自救电={_prc_ms})"
                ),
            })
        # Newkirk 人机共驾尸检：Zerg Macro 原来没有 O239/O364 的航母
        # 直产兜底，freeflow 的高优先暴风 + 10/12虚空屏障把 Carrier
        # 永久饿成0。首舰期/两波前/后期分别硬保1/2/4艘真实航母；
        # 虚空转换期先有4艘屏障再接力，避免完全裸对腐化。
        _codrive_carriers = zerg_macro_carrier_floor_committed(
            carriers_onfield=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            ),
            carriers_pending=cy_unit_pending(self.ai, UnitID.CARRIER),
        )
        _codrive_voids = self.manager_mediator.get_own_unit_count(
            unit_type_id=UnitID.VOIDRAY, include_pending=False
        )
        _codrive_primary = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            )
            + self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            )
        )
        _codrive_void_target = zerg_macro_voidray_target(
            visible_enemy_air=sum(
                1 for u in self.ai.enemy_units
                if u.is_flying and is_combat_type(u.type_id)
            ),
            preemptive=self._o507_voidray_preempt_armed,
            now=self.ai.time,
        )
        _codrive_void_conversion = zerg_macro_voidray_conversion_active(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            corruptor_credit=self._corruptors_credited(),
            voidrays=_codrive_voids,
            now=self.ai.time,
            fleet_onfield=_codrive_primary,
            voidray_target=_codrive_void_target,
            preemptive_armed=self._o507_voidray_preempt_armed,
        )
        if (
            not self._carrier_mineral_reserve
            and zerg_macro_carrier_direct_train_needed(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                fb_ready=self._fb_entities_now > 0,
                carriers_or_pending=_codrive_carriers,
                voidrays_onfield=_codrive_voids,
                voidray_conversion_active=_codrive_void_conversion,
                can_afford=self.ai.can_afford(UnitID.CARRIER),
                recovery_deferred=getattr(
                    self, "_o577_carrier_floor_deferred", False
                ),
                tempests_onfield=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                ),
            )
            and not self._ms_window
            and not self._o364_nexus_fund_hold()
        ):
            for _sg in self.manager_mediator.get_own_structures_dict[
                UnitID.STARGATE
            ]:
                if _sg.is_ready and _sg.is_idle:
                    _sg.train(UnitID.CARRIER)
                    if event_throttle_ok(
                        self.ai.time, self._codrive_carrier_log_ts, 30.0
                    ):
                        self._codrive_carrier_log_ts = self.ai.time
                        self.ai._events.append({
                            "t": round(self.ai.time, 1),
                            "msg": (
                                "共驾修复:航母硬地板直产"
                                f"(航母={_codrive_carriers}/"
                                f"{zerg_macro_carrier_floor_target(opp_race=self._opp_race, ai_build=self._ai_build, now=self.ai.time)},"
                                f"虚空={_codrive_voids})"
                            ),
                        })
                    break
        # O239(o237 多局尸检):气烂 ≥700 而矿恒 <100 的局,暴风(250 矿)产不动,
        # 舰队 6-9 艘打不赢 60-90 supply 地面波。航母拦截机吸火+本体远程,
        # vs 无对空地面是质变(胜局均有 3-4 航母混编)。气烂且 FB 在时,
        # 空闲就绪星门直接点航母(每帧最多 1 座,can_afford 含 350 矿判)。
        # O352-①(o351 18 局尸检):气门 700→400 —— 700 在 ZT 局不可达
        # (气峰值常 300-600),O260 兜底 300 又把气提前点成暴风,航母
        # 18 局产出全 0;400 与 O260 新门 500 错档,气先跨航母门。
        # O356-②a(o355a g2 实证):母舰资金窗内抑制 —— 794.2s 在气 614
        # 时花 350 矿点航母,母舰只差 ≤50 矿被截胡;与 O260 的
        # not self._ms_window 同口径,窗随矿 ≥400 自动关(自校正)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self.ai.vespene >= 400.0
            and self._fb_entities_now > 0
            and self.ai.can_afford(UnitID.CARRIER)
            and not self._ms_window
            # O364-①:Nexus 资金窗独占期航母(350 矿)hold
            and not self._o364_nexus_fund_hold()
        ):
            for _sg in self.manager_mediator.get_own_structures_dict[
                UnitID.STARGATE
            ]:
                if _sg.is_ready and _sg.is_idle:
                    _sg.train(UnitID.CARRIER)
                    # O357-④a(o356b g3 实证):30s 节流簿记(O340 同规约)
                    # —— 旧版逐帧 append(同秒 8-14 条,514-530s 持续
                    # 刷屏,日志不可读);下单行为本身不节流,只节流言。
                    if event_throttle_ok(self.ai.time, self._o239_log_ts):
                        self._o239_log_ts = self.ai.time
                        self.ai._events.append({
                            "t": round(self.ai.time, 1),
                            "msg": f"O239:气烂银行点航母(气={self.ai.vespene:.0f})",
                        })
                    break
        # O364-④(o363b g2 实证):航母硬转化 —— 矿烂银行局航母转化
        # 缺失(农 72/矿 955 烂银行,航母只有 1 艘;O239 的气 ≥400 门
        # 在矿烂气平局不 trigger;Rush lane 航母首产 755-900s vs
        # Power 胜局 590-739s;暴风为主的舰队遇腐化 12-16 零还手)。
        # FB 就绪 + 矿 >600 + 航母(含在产)<2 → 空闲就绪星门直接
        # train(绕过 SpawnController 比例分配,O239 同通道,每帧
        # 最多 1 座,30s 事件节流)。与 tempest_dump_suppressed 联动
        # 不打架:O354-① 已保证航母 <2 时 O260 不点暴风。
        # O365-②(o364b g3 实证):硬转化条件诊断 —— 气枯窗口矿>600
        # 持续 40s 零转化零日志(静默断点),下轮尸检无从读起。矿>600
        # 且 FB 就绪时 30s 节流上报各条件命中状态(只节流言)。
        if (
            self._opp_race == "zerg"
            and self._ai_build in ("timing", "rush")
            and self.ai.minerals > 600.0
            and self._fb_entities_now > 0
            and event_throttle_ok(self.ai.time, self._o365_carrier_diag_ts)
        ):
            self._o365_carrier_diag_ts = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O365:硬转化诊断(FB=True,矿={self.ai.minerals:.0f},"
                    f"气={self.ai.vespene:.0f},航母={self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER) + cy_unit_pending(self.ai, UnitID.CARRIER)},"
                    f"复气={self._o365_gas_restore},"
                    f"买得起={self.ai.can_afford(UnitID.CARRIER)})"
                ),
            })
        if (
            self._opp_race == "zerg"
            and self._ai_build in ("timing", "rush")
            and carrier_hard_convert_ok(
                fb_ready=self._fb_entities_now > 0,
                minerals=self.ai.minerals,
                carriers=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                    + cy_unit_pending(self.ai, UnitID.CARRIER)
                ),
                can_afford=self.ai.can_afford(UnitID.CARRIER),
            )
            and not self._ms_window
            # O364-①:Nexus 资金窗独占期同 hold(与 O239 同口径)
            and not self._o364_nexus_fund_hold()
        ):
            for _sg in self.manager_mediator.get_own_structures_dict[
                UnitID.STARGATE
            ]:
                if _sg.is_ready and _sg.is_idle:
                    _sg.train(UnitID.CARRIER)
                    if event_throttle_ok(self.ai.time, self._o364_carrier_log_ts):
                        self._o364_carrier_log_ts = self.ai.time
                        self.ai._events.append({
                            "t": round(self.ai.time, 1),
                            "msg": (
                                f"O364:航母硬转化(矿={self.ai.minerals:.0f})"
                            ),
                        })
                    break
        # O372-④(o371a g2/g3 尸检):舰队重建 watchdog —— g2 航母
        # 803s 死后双星门+气 500 在手 200s 零补充(839-952s 共 112s
        # 军队零变化)、g3 航母 2→0 后长断档实证:O239/O260/O364
        # 三条补产通道全挂 zerg 门,非 ZT 局舰队死后无人补产。峰值
        # 簿记(曾 ≥3)+塌缩(<2)计时,持续 >60s 且 FB 就绪+空闲
        # 就绪星门 → critical train 强制补产(航母优先,买不起退
        # 风暴),90s 节流+事件。种族不挂门:只在「成型舰队塌掉
        # ≥60s」开火,ZT 既有通道正常期先于它触发,天然不打架。
        self._o372_fleet_peak = max(self._o372_fleet_peak, _fleet_total_now)
        # O373-④a(o372b g1 实证):塌缩计时改累计制 —— g1 舰队 1121s
        # 跌破 2 后短暂回到 2 艘,旧连续制把 collapsed_since 清零
        # 重计,断档永远攒不满 60s,至终局 70s 零补产。回到 ≥2 只
        # 进入恢复观察(recovered_since),持续 ≥15s 才清零
        # (fleet_collapse_clock_reset);再度跌破放弃清零、原样累计。
        if _fleet_total_now < 2:
            self._o372_fleet_recovered_since = None
            if self._o372_fleet_collapsed_since is None:
                self._o372_fleet_collapsed_since = self.ai.time
        elif self._o372_fleet_collapsed_since is not None:
            if self._o372_fleet_recovered_since is None:
                self._o372_fleet_recovered_since = self.ai.time
            elif fleet_collapse_clock_reset(
                self._o372_fleet_recovered_since, self.ai.time
            ):
                self._o372_fleet_collapsed_since = None
                self._o372_fleet_recovered_since = None
        _o372_idle_sg = [
            s
            for s in self.manager_mediator.get_own_structures_dict[
                UnitID.STARGATE
            ]
            if s.is_ready and s.is_idle
        ]
        if (
            (not self._o381_nexus_fund_active or self._o508_voidray_rebuild_fund_active)
            and fleet_rebuild_watchdog_needed(
            fleet_peak=self._o372_fleet_peak,
            fleet_now=_fleet_total_now,
            collapsed_since=self._o372_fleet_collapsed_since,
            now=self.ai.time,
            fb_ready=self._fb_entities_now > 0,
                idle_ready_sg=len(_o372_idle_sg),
            )
        ):
            _o507_rebuild_voidray = zerg_macro_fleet_rebuild_prefers_voidray(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                preemptive_armed=self._o507_voidray_preempt_armed,
                voidrays_onfield=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.VOIDRAY, include_pending=False
                ),
            )
            if _o507_rebuild_voidray:
                _o372_train = (
                    UnitID.VOIDRAY
                    if (
                        self.ai.can_afford(UnitID.VOIDRAY)
                        and zerg_macro_voidray_direct_purchase_allowed(
                            fund_active=self._o508_voidray_rebuild_fund_active,
                            minerals=self.ai.minerals,
                            mineral_reserve=(
                                self._voidray_rebuild_mineral_reserve()
                            ),
                        )
                    )
                    else None
                )
            else:
                _o372_train = (
                    UnitID.CARRIER
                    if self.ai.can_afford(UnitID.CARRIER)
                    else (
                        UnitID.TEMPEST
                        if self.ai.can_afford(UnitID.TEMPEST)
                        else None
                    )
                )
            if _o372_train is None:
                # O373-④b(o372b g1 实证):断档但无钱不再静默 —— g1
                # can_afford 不满足时静默跳过,败局永远静默;30s 节流
                # 发事件(只节流言),尸检直接可读断档时长与银行。
                if event_throttle_ok(
                    self.ai.time, self._o372_fleet_nomoney_ts, 30.0
                ):
                    self._o372_fleet_nomoney_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O373:舰队断档但无钱(峰值"
                            f"{self._o372_fleet_peak},现{_fleet_total_now},"
                            f"断档{self.ai.time - self._o372_fleet_collapsed_since:.0f}s,"
                            f"矿{self.ai.minerals:.0f},气{self.ai.vespene:.0f})"
                        ),
                    })
            elif event_throttle_ok(self.ai.time, self._o372_fleet_wd_ts, 90.0):
                _o372_idle_sg[0].train(_o372_train)
                self._o372_fleet_wd_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O372:舰队断档重建(峰值{self._o372_fleet_peak},"
                        f"现{_fleet_total_now},断档"
                        f"{self.ai.time - self._o372_fleet_collapsed_since:.0f}s,"
                        f"补{_o372_train.name})"
                    ),
                })
        # O260-②(o259b-g02 实证):航母买不起(矿恒 <350)但暴风买得起且气
        # ≥500 → 空闲星门先点暴风。save_up 截断(航母占比落后只留航母)把
        # 星门押给永远凑不齐的 350 矿,气 1000+ 烂 300s 只产 1 暴风 1 航母;
        # 舰队数量 > 完美配比,暴风落地即战力。
        # O301-②(o300b game_03 实证):气门 500 太高 —— 气 365-507 窗星门
        # 全闲(G1 整局),暴风 175/125 本可负担却一艘不点,追猎洪水抢矿。
        # 300 以上即点(暴风气耗 125,留 175 余量给 FB/航母接力)。
        # O352-①(o351 18 局尸检):气门 300→500 —— 300 门让气一到 300 就
        # 点成暴风,永远攒不到 O239 航母门(新档 400),航母 18 局产出全 0;
        # 500 > 400 让气先跨航母门,航母买不起(can_afford 含 350 矿判)
        # 时才回落本兜底。
        # O354-①(o353 五局尸检):航母破零优先 —— 航母(含在产)<2 且
        # 暴风 <4 时不点暴风(game_01 气 886 点了第 7 艘暴风而非第 2 艘
        # 航母;矿是唯一硬约束,留给 O239 的 350 矿航母订单)。
        # O354-②:母舰资金窗内同抑制(矿让给母舰 400)。
        # O366-②b(o365 双 lane 尸检):气爆折现 —— o365 六局矿常年
        # <200、气溢出 300-1700、星门 257-269s 就闲置:「买不起航母」
        # 前提在矿枯局把烂气永久锁在银行。气 ≥400 且舰队(含在产)<8
        # 时不再要求买不起航母(tempest_gas_dump_ok),空闲就绪星门
        # 直接点风暴;航母 <2 优先仍由 tempest_dump_suppressed 保证。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not self._o381_nexus_fund_active
            and self._fb_entities_now > 0
            and self.ai.can_afford(UnitID.TEMPEST)
            and (
                (
                    self.ai.vespene >= 500.0
                    and not self.ai.can_afford(UnitID.CARRIER)
                )
                or tempest_gas_dump_ok(
                    self.ai.vespene,
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                    + cy_unit_pending(self.ai, UnitID.TEMPEST)
                    + cy_unit_pending(self.ai, UnitID.CARRIER),
                    # O367-③(o366a Timing 0/3 尸检):穷局门槛 —— 舰队
                    # ≥8 或 SG≥2 或已有 ≥1 航母才折现;单星门零航母
                    # 穷局保航母气和产能(o366a 三局风暴×3 排航母前,
                    # 首航母 719→948s 实证)。
                    stargates=len(
                        self.manager_mediator.get_own_structures_dict[
                            UnitID.STARGATE
                        ]
                    ),
                    carriers=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER
                        )
                        + cy_unit_pending(self.ai, UnitID.CARRIER)
                    ),
                )
            )
            and not self._ms_window
            # O364-①:Nexus 资金窗独占期风暴(250 矿)hold
            and not self._o364_nexus_fund_hold()
            and not tempest_dump_suppressed(
                carriers=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                    + cy_unit_pending(self.ai, UnitID.CARRIER)
                ),
                tempests=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST
                    )
                    + cy_unit_pending(self.ai, UnitID.TEMPEST)
                ),
                fb_ready=self._fb_entities_now > 0,
                vespene=self.ai.vespene,
                # O366-②b:折现分支气门降到 400,航母<2 优先的抑制闸
                # 同步降到 400(否则 400-500 窗航母优先被架空)。
                min_gas=400.0,
            )
        ):
            for _sg in self.manager_mediator.get_own_structures_dict[
                UnitID.STARGATE
            ]:
                if _sg.is_ready and _sg.is_idle:
                    _sg.train(UnitID.TEMPEST)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"O260:气烂点暴风兜底(气={self.ai.vespene:.0f})",
                    })
                    break
        # O261-①(o224 胜局编配实证 + o254-o260 累计 0-58 死窗尸检):ZT 直爬
        # SG 就绪(261-281s)→FB 就绪(~385s)之间星门空转 100s+,而死窗波
        # (9蟑螂+11狗)零对空 —— 虚空(仅需 SG)是死窗唯一的真实战力:
        # 2 艘虚空 ~20dps 无战损点杀蟑螂,o224 首胜编配里就有 3 虚空。
        # FB 就绪即停(舰队科技接管星门),最多 2 艘(300/200,不抢 FB 窗)。
        # O353-③(o352 六局尸检):FB 攒钱窗内禁用 —— 本兜底要求 FB 缺失
        # 才触发,恰好与 FB 攒钱窗重合(game_03 在 622s 还点 2 艘虚空,
        # 2×250 矿反抢 FB 资金,FB pending 275s 矿恒差 300 一口气)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not self._o381_nexus_fund_active
            and self._fb_entities_now == 0
            and not self._structure_present_or_pending(UnitID.FLEETBEACON)
            and not fb_saving_window(
                any(
                    s.is_ready
                    for s in self.manager_mediator.get_own_structures_dict[
                        UnitID.STARGATE
                    ]
                ),
                self._structure_present_or_pending(UnitID.FLEETBEACON),
            )
            and (
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.VOIDRAY)
                + cy_unit_pending(self.ai, UnitID.VOIDRAY)
            ) < 2
            and self.ai.can_afford(UnitID.VOIDRAY)
            # O368-①c(o367b g3 实证):FB 基金窗内气耗闸 —— 虚空 514s
            # 产于 FB 窗 427-558 内,窗 558s 零积累关窗;窗内造气耗
            # 单位需保 FB 的 200 气预留(气 ≥ 200+150 才放行)。
            and fb_fund_gas_gate(
                self._fb_fund_window,
                self.ai.vespene,
                self.ai.calculate_cost(UnitID.VOIDRAY).vespene,
            )
            # O369-①a:FB latch 期不产虚空(250 矿/艘正是 latch 要
            # 攒的 300 矿的同台竞争者;latch 解除自动恢复)。
            and not self._fb_bankrupt
        ):
            for _sg in self.manager_mediator.get_own_structures_dict[
                UnitID.STARGATE
            ]:
                if _sg.is_ready and _sg.is_idle:
                    _sg.train(UnitID.VOIDRAY)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O261:死窗虚空(FB 前星门不空转)",
                    })
                    break
        # O368-②(o367 双 lane 尸检):星门死锁自救 —— SG 落成 60s
        # 零产出且 FB 未落成时,解绑 fb_entities 产线转产虚空
        # (VOIDRAY 只需 SG,不耗 FB 前置)。o367a 实证:g1 SG 277s
        # 落成→699s 死零产出(空转 422s)、g3 空转 388s —— 产线绑
        # fb_entities,FB pending(挂出落不了)期 O261 被 O353-③
        # 攒钱窗抑制,SG 恒闲;o367b 胜局 VOIDRAY@418 证明虚空能
        # 撑中段。自救豁免 ①c 气耗闸:死锁 = FB 已落不了,保气线
        # 救的对象不存在,空转比花气更亏。
        # O369-②a(o368a g2 实证):起点口径修复 —— 旧口径「任何在
        # 产即销账」被在产虚空/先知(O261 死窗兜底/oracle 产线)
        # 打断:g2 自救报空转 223s(设计 60s),填线在产 ≠ 舰队
        # 产线复活却把计时反复归零。新口径(sg_idle_reset_needed):
        # 只有无就绪 SG 或有 SG 在产舰队单位(TEMPEST/CARRIER)
        # 才销账;在产 VOIDRAY/ORACLE(填线)保留计时。FB 落成
        # 不再销账(②b post-FB 矿穷填线要读同一计时器)。
        # O375-③b(o374b 三局尸检):填充判据改 sg_prefb_voidray_fill
        # —— 60s 死锁门槛叠加 latch 期不产,o374b 虚空峰 2/4/1 vs
        # o373b 胜局 12(胜局中段支柱正是虚空群);SG 落成到 FB 落成
        # 动辄 100-200s,门槛把填充窗砍掉大半。就绪 SG 存在且 FB 未
        # 落成即允许填充(本通道合并,不另立分支;空转计时器保留给
        # ②b),cap 4→8(验收口径虚空峰 ≥6;填充通道留气给舰队接力)。
        _sg_ready_all = [
            s
            for s in self.manager_mediator.get_own_structures_dict[
                UnitID.STARGATE
            ]
            if s.is_ready
        ]
        _sg_fleet_busy = any(
            (not s.is_idle)
            and s.orders
            and s.orders[0].ability.id
            in (
                AbilityId.STARGATETRAIN_TEMPEST,
                AbilityId.STARGATETRAIN_CARRIER,
            )
            for s in _sg_ready_all
        )
        if sg_idle_reset_needed(len(_sg_ready_all), _sg_fleet_busy):
            self._sg_idle_since = None
        elif self._sg_idle_since is None:
            self._sg_idle_since = self.ai.time
        if (
            zerg_sg_pin_lane_active(self._opp_race, self._ai_build)  # O376-①
            and not self._o381_nexus_fund_active
            and sg_prefb_voidray_fill(
                ready_sg=len(_sg_ready_all),
                fb_entities=self._fb_entities_now,
                voidrays=(
                    self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.VOIDRAY)
                    + cy_unit_pending(self.ai, UnitID.VOIDRAY)
                ),
                # O378-④(o377b g2 实证):zerg lane cap 8→2 —— 腐化+
                # 刺蛇环境虚空是负资产(g2 填线 9 虚空 1350 气,
                # 932-952s 全灭,FB 被饿到 @751,航母链 +230s);
                # terran lane 不经本通道(zerg_sg_pin_lane_active
                # 门),一行不动。
                cap=2,
            )
            and self.ai.can_afford(UnitID.VOIDRAY)
            # O369-①a/O375-③b:latch 期不产(攒钱给 FB+SG2 预扣,
            # 不饿死 FB;latch 解除自动恢复)
            and not self._fb_bankrupt
        ):
            for _sg in _sg_ready_all:
                if _sg.is_idle:
                    _sg.train(UnitID.VOIDRAY)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O375:pre-FB星门填充,产虚空"
                            f"(SG空转{0.0 if self._sg_idle_since is None else self.ai.time - self._sg_idle_since:.0f}s,"
                            "FB未落成)"
                        ),
                    })
                    break
        # O369-②b(o368a g3 实证):post-FB 矿穷填线 —— O368-② 自救
        # 按设计在 FB 落成后自灭,但矿穷期 SG 照样空转 153-237s
        # (g3:FB 建成 ~481s→首风暴 590s):舰队产线绑 can_afford
        # (TEMPEST 300 矿),矿 <300 期 SG 全闲零产出。FB 已落、
        # 空转 ≥60s 且买不起风暴 → 产虚空填线(与 ① latch 兼容:
        # latch 只活在 FB 未落时,本分支 FB 已落,天然不打架;
        # 矿够 300 正常产线接管,判据自灭)。
        # O378-④(o377b g2 实证):虚空帽 4→2 并入判据(sg_post_fb_fill
        # 的 voidrays/voidray_cap 参数)—— g2 pre/post-FB 填线共产
        # 9 虚空(1350 气)在腐化+刺蛇环境 932-952s 全灭,FB 被饿到
        # @751;负资产兵种不再无上限填。
        if (
            zerg_sg_pin_lane_active(self._opp_race, self._ai_build)  # O376-①
            and not self._o381_nexus_fund_active
            and sg_post_fb_fill(
                self._sg_idle_since,
                self.ai.time,
                self._fb_entities_now,
                self.ai.minerals,
                voidrays=(
                    self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.VOIDRAY)
                    + cy_unit_pending(self.ai, UnitID.VOIDRAY)
                ),
            )
            and self.ai.can_afford(UnitID.VOIDRAY)
        ):
            for _sg in _sg_ready_all:
                if _sg.is_idle:
                    _sg.train(UnitID.VOIDRAY)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O369:post-FB矿穷填线,产虚空"
                            f"(SG空转{self.ai.time - self._sg_idle_since:.0f}s,"
                            f"矿{self.ai.minerals:.0f}<300)"
                        ),
                    })
                    break
        # O329-②(司令 2026-08-18 拍板):速二矿 —— 电脑 VeryHard Zerg 二矿
        # 119-150s(录像实测),我方 377-500s 是经济差滚雪球的起点。
        # O334-④(o334 双 lane 实证):执行通道从手动 _dispatch_structure
        # 改为 ExpansionController(_want_dynamic_expand 的 O334-④ 分支,
        # location=口袋点)——手动派工对口袋点恒 no_placement(10/10 局
        # 哑故障 200-400s),ares 通道实战建成了全部 Nexus;且 holding
        # 自带锁钱(科技/塔让位 Nexus),正是 O333-② 想要的语义。
        # 此处只留一次事件簿记,rush 确认 fuse 弃权,O251 兜底不变。
        # O358-⑤(o357 尸检):首塔未落成且 t<330 矿门 475→550(给
        # 首塔留 150;首塔资金优先于二矿,验收:左上首塔 <300s)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not getattr(self, "_o329_logged", False)
            and zt_fast_expand_pin(
                self.ai.time,
                self.ai.minerals,
                self.ai.townhalls.amount,
                self.ai.not_started_but_in_building_tracker(UnitID.NEXUS),
                self._rush_confirmed,
                first_cannon_ready=self._cannons_ready_peak >= 1,
            )
        ):
            self._o329_logged = True
            self._o329_started_at = self.ai.time
            # O341-①(o340a game_01/05 实证):钉点 latch —— 矿窗只开一帧
            # (104s 摸到 350 后探机/水晶花到 35-60),EC 非 prioritize
            # 要全值 400 永不派工(在途0 持续 300+s,514s 才开工);
            # latch 到 Nexus 开工/rush 确认为止(解除在
            # _want_dynamic_expand 的 O341-① 分支)。
            self._o329_latched = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O329:速二矿启动(ExpansionController,120s向电脑看齐)",
            })
        # O340-③(o339a game_02 实证):首扩开工延迟诊断 —— O329 启动后
        # Nexus 346s 未开工(104.6→450s),黑盒无数据;60s 节流记
        # 矿/农/在途/holding/威胁,下轮尸检直接读延迟真因。
        if (
            getattr(self, "_o329_started_at", None) is not None
            and self.ai.townhalls.amount == 1
            and self.ai.time - self._o329_started_at > 60.0
            and self.ai.time - getattr(self, "_o340_diag_ts", 0.0) > 60.0
        ):
            self._o340_diag_ts = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O340:首扩未开工诊断(矿{self.ai.minerals:.0f},"
                    f"农{self.ai.supply_workers},"
                    f"在途{self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)},"
                    f"holding={self._expand_holding},"
                    f"威胁={self._threat_active},rush={self._rush_active})"
                ),
            })
        # O333-②(o332 双 lane 实证):forge 钉点随 Nexus 开工 —— opener
        # 摘除 forge/core/GW2 后(O329 钉点的 400 矿零竞争,开工 ~130s),
        # 分矿塔链的前置 forge 由 bot 层在 Nexus 开工(townhalls≥2 含
        # 在建)即 critical 拍回;core/GW2 走原科技链/追加产能。
        # O343-②(o341/o342 累计 8 局实证):从「Nexus 在途」回退到
        # 「Nexus 开工」—— O338-① 的在途钉让 forge 的 150 也挤进
        # 走位窗(opener 流水 +forge ≈800 矿 vs 窗内收入 ~1000),
        # 是工人到位银行 <400 被 ares 取消的共犯;开工后钉(落成
        # ~230s → 首塔 ~270s)仍赶上 270-300s 小股窗,塔链节奏不变。
        # O352-③(o351 18 局尸检):近可负担门(矿 ≥150,与 O262-③
        # 的 350 门同构)——critical 派工后驻点工人 232-300s 反复等钱
        # (钱被探机/GW2/SG/水晶同帧即时消费抢走),forge 落成迟到
        # 237-354s;矿不够不派工/不驻点/不设 tracker(避免 O349
        # 看门狗误清),也不刷新 30s 节流(钱够下帧即钉)。
        # O353-①(o352 六局尸检):威胁期(threat/rush 激活,O344-②
        # 同款状态源)免门 —— 威胁期矿恒 <150,门成永久锁(g3 到死
        # 无 forge,首塔 tech_not_ready 空转 142-185s);驻点等钱是
        # 对的,forge 是救命建筑。非威胁期保持矿 ≥150 门。
        # O354-⑤(o353b game_01 实证):非威胁期门 150→100(矿 254-380s
        # 持续 50-95,门恒关 forge 拖到 361.6s);威胁期免门不动。
        # O357-③(o356 尸检):townhalls≥2 门改 zt_forge_pin_gate ——
        # 左上开局 forge 落点原是 dice roll(forge-first 104.5s vs
        # cyber-first 等 Nexus 钉点 217-237s,首塔 301s+ 晚于致死窗
        # 274-322s);时间/资金门放行,forge ≤150s 落成成为确定性。
        # rush 墙 fallback(threat/rush 免矿门)不动。
        # O358-①(o357 尸检):O357-③ 的 t≥60 门吃掉 opener 的
        # GATEWAY 资金(GATEWAY 68.3→104.5-132.6s,首叉晚 40-80s
        # 撞 ZT 首波);门改「GATEWAY 已下单 or (t≥75 且矿≥200)」,
        # 验收口径:GATEWAY ≤75s 基线恢复 + forge 仍 ≤150s。
        # O359-①(o358 六局尸检,事件簿实锤):「已下单」仍假放行 ——
        # o358b g2:70.7s 事件「农民干等3s(等钱造GATEWAY)」时
        # GATEWAY 已 pending(门开),但 63.4s forge 钉点先吃 150、
        # 88/104/112s 三根水晶再吃 300,GATEWAY 放置拖到 124.6s。
        # pending(派工)≠ placed(放置):判据改吃实体(含在建),
        # 放置前 forge 不抢 opener 资金;兜底 t≥75 且矿 ≥200 不变。
        if (
            # O371-①c(o370b 尸检):forge 钉点去门 —— o370b Terran 局
            # forge 晚至 168-217s(vs zerg 局 92s),分矿塔链 tech_not_ready
            # 静默。zerg timing 返回值与原门一致(行为不变),terran
            # 全 build 生效(门内 zt_forge_pin_gate/资金门不变)。
            timing_defense_chain_active(self._opp_race, self._ai_build)
            and zt_forge_pin_gate(
                gateway_placed=bool(
                    self.manager_mediator.get_own_structures_dict[UnitID.GATEWAY]
                ),
                now=self.ai.time,
                minerals=self.ai.minerals,
            )
            and not self._structure_present_or_pending(UnitID.FORGE)
            and forge_pin_affordable(
                self.ai.minerals,
                threat_active=(self._threat_active or self._rush_active),
            )
            # O340-①(o339b game_05 实证):forge 钉点失败静默 —— 预置塔链
            # 连报 tech_not_ready(108/138s)而 forge 钉点零事件,失败
            # 环节不可读;rc 簿记 + 30s 节流(与其他钉点同款)。
            and self.ai.time - getattr(self, "_o333_forge_last", 0.0) > 30.0
        ):
            self._o333_forge_last = self.ai.time
            # O351-①(o350 槽位取证实证):forge 落位永久回主基 ——
            # O344-① 的「forge 是分矿塔阵前置,站位跟着防御走」
            # 教条证伪终结:① forge 是全局科技建筑(升级/解锁),
            # 站位零战力贡献,防御集结的是塔/电池/墙不是 forge;
            # ② 分矿 3x3 带电槽 = 0 常驻(o350:空闲 11-25 但带电
            # 0/11-25,自救电水晶落点偏离塔位槽区,铺不进);
            # ③ 主基有 O337-② 锚点补电自救(o336 实证带电余
            # 0→4→10 恢复,o335-o340 胜期 forge 全在主基)。
            _forge_base = self.ai.start_location
            # O357-①(o356 尸检):右下出生点死槽拉黑换锚 —— 首次
            # no_placement 即加黑当前锚点并重选(带电优先、离斜坡口
            # 更近优先,显式 closest_to),验收口径:右下 forge 落成
            # <150s。下方 O348-① 自救水晶保留,但只补纯电问题
            # (带电余=0);placement 几何故障走本换锚,不走补电。
            _rc = self._dispatch_pin_reanchor(UnitID.FORGE, _forge_base)
            if _rc == "dispatched" and not getattr(self, "_o333_forge_logged", False):
                self._o333_forge_logged = True
                self._o350_forge_fails = 0
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O333:forge钉点(O357门放行,分矿塔链前置)",
                })
            elif _rc != "dispatched":
                # O348-①(o347 全 6 局实证):forge no_placement 自救补电
                # —— 分矿 forge 要电,132s 时全图带电 3x3 槽被 GW/core/
                # nexus 占满(96 次失败/6 局),钉点空转整链卡死;
                # no_placement 即在同基地钉一根水晶(自带电源),下轮
                # 重试(30s 节流) forge 自然有位。O296-③ 主基首塔
                # 自救的分矿版。
                if _rc == "no_placement":
                    self._o350_forge_fails += 1
                    # O355-②(o354b 三局合计 6 次 no_placement 尸检):
                    # ① 自救水晶先落地再重试 —— 旧版每次 30s 节流重试
                    # 都再钉一根(max_on_route=99 绕 taken),在途水晶
                    # 未落地时重复钉点=水晶 spam;主基 15 格内有在途
                    # 水晶就让它们先落成(O345-① 局部口径同构)。
                    # ② 锚点升级(O356-①a 起首次失败即生效,min_fails
                    # 2→1:首次失败→自救派工间隔 92-112s vs 274s 致死波,
                    # 等第二次失败就是死刑)—— 旧锚点=主基中心,
                    # 水晶落在建筑密集区旁,电力覆盖的全是已被 GW/
                    # core/nexus/电池挤占的槽,空闲槽仍在电外;改对准
                    # 离基地最近的空闲 3x3 槽(rescue_pylon_anchor),
                    # 水晶落成即把该槽纳入电网。
                    if self._in_flight_near(UnitID.PYLON, _forge_base) == 0:
                        _pyl_anchor = rescue_pylon_anchor(
                            [
                                (x, y)
                                for x, y, free in self._free_3x3_slots_at(
                                    _forge_base
                                )
                                if free
                            ],
                            (_forge_base.x, _forge_base.y),
                            self._o350_forge_fails,
                        )
                        _prc = self._dispatch_structure(
                            UnitID.PYLON, _forge_base,
                            closest_to=(
                                Point2(_pyl_anchor)
                                if _pyl_anchor is not None
                                else _forge_base
                            ),
                            needs_power=False,
                            critical=True, max_on_route=99,
                        )
                        # O356-①b(o355b g3 实证):自救水晶锚的 3x3 槽
                        # 未必覆盖首塔 2x2 钉点 —— g3 水晶落成后首塔
                        # 钉点仍无电(O116 报 (0,0,29)),0 塔接 271s
                        # 狗蟑波。钉点当前不带电 且 自救锚点电力半径
                        # 照不到钉点(second_rescue_pylon_needed)→
                        # 同帧在首塔锚点旁补第二根(needs_power=False+
                        # critical,与 O296-③ 同构;钉点源同
                        # _first_cannon_anchor,两处锚点不漂移)。
                        _cannon_anchor = self._first_cannon_anchor()
                        _ready_pylons = [
                            s
                            for s in self.manager_mediator
                            .get_own_structures_dict[UnitID.PYLON]
                            if s.is_ready
                        ]
                        _cannon_pin_powered = (
                            _cannon_anchor is None
                            or cy_pylon_matrix_covers(
                                _cannon_anchor, _ready_pylons,
                                self.ai.game_info.terrain_height.data_numpy,
                            )
                        )
                        if second_rescue_pylon_needed(
                            (_cannon_anchor.x, _cannon_anchor.y)
                            if _cannon_anchor is not None
                            else None,
                            _cannon_pin_powered,
                            _pyl_anchor,
                        ):
                            _prc2 = self._dispatch_structure(
                                UnitID.PYLON, _forge_base,
                                closest_to=_cannon_anchor,
                                needs_power=False,
                                critical=True, max_on_route=99,
                            )
                            _prc = f"{_prc}+首塔二根:{_prc2}"
                    else:
                        _prc = "pylon_in_flight"
                else:
                    _prc = "-"
                # O350-①:失败事件带槽位三值+自救水晶 rc(下轮尸检直接
                # 读是「无电」(带电余0)还是「无槽几何」(总=0/个位数))。
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O340:forge钉点失败={_rc}"
                        f"(槽{self._slot_counts_at(_forge_base, BuildingSize.THREE_BY_THREE)},"
                        f"自救电={_prc})"
                    ),
                })
        # O349-①(o348a game_03 实证):forge 停滞看门狗 —— ares TechUp
        # 路径也会拍 forge 且不查 can_afford(O1 实证),工人驻点等钱
        # 300s+(252→575s),期间 _structure_present_or_pending 恒真
        # 把 O340 钉点锁死,主基首塔/分矿塔链 tech_not_ready 全灭
        # (无塔期 320s+,653s 败)。无就绪 forge 且 tracker 条目
        # >60s 未落成 → 清条目 + 钉点重派(带电自救),30s 节流
        # (O324 runner 看门狗同构)。
        if (
            # O371-①c:forge 停滞看门狗同去门(o370b Terran 局 forge
            # 钉点失败无人清扫的兜底);zerg timing 行为不变。
            timing_defense_chain_active(self._opp_race, self._ai_build)
            and not any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[UnitID.FORGE]
            )
        ):
            _forge_stale = False
            _ftracker = self.manager_mediator.get_building_tracker_dict
            for _tag, _info in list(_ftracker.items()):
                if _info[TRACKER_ID] != UnitID.FORGE:
                    continue
                if self.ai.time - _info[TIME_ORDER_COMMENCED] > 60.0:
                    self.manager_mediator.get_building_counter[UnitID.FORGE] -= 1
                    _ftracker.pop(_tag)
                    _forge_stale = True
            if _forge_stale and not getattr(self, "_o349_forge_logged", False):
                self._o349_forge_logged = True
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O349:forge驻点>60s未落成,清tracker重派",
                })
        # O362-②(o361b g2 僵尸局实证):钉点死锁保险丝清扫 —— O349 的
        # forge 单点看门狗推广到 critical 钉点族(forge/塔/Nexus/FB):
        # 任一钉点等钱 >60s 强制释放(清 tracker 让农民回采,30s 冷却
        # 才允许重钉);农 <10 时全场最多 1 个钉点(留等得最久的,它最
        # 接近开工)。g2 三农民 481-832s 轮流钉 FORGE、矿钉死 47 的
        # 零收入死锁不再可能。
        self._pin_deadlock_sweep()
        if (
            # O371-①c(o370b 尸检):GW2 钉点去门 —— o370b Terran 局
            # GW2 静默、零地面填线,M&M 波到脸无兵可填(GW2 对 M&M
            # 填线是命根)。zerg timing 行为不变,terran 全 build 生效。
            timing_defense_chain_active(self._opp_race, self._ai_build)
            and self.ai.townhalls.amount >= 2
            and (
                len(
                    self.manager_mediator.get_own_structures_dict[UnitID.GATEWAY]
                )
                + self.manager_mediator.get_building_counter[UnitID.GATEWAY]
            ) < 2
        ):
            # O338-②(o337a game_03 实证):GW2 钉点随 Nexus 开工 —— 单兵营
            # 28s/叉,波后补员是天花板(o315 实证 4-5 叉),敌 15-26 supply
            # 波两线(主基+分矿小股)时 4-6 叉顾此失彼;双兵营产能翻倍。
            # 位置取最近非主基基地(分矿堵口,与 O216 墙兵营同区)。
            _gw2_base = next(
                (
                    t.position
                    for t in self.ai.townhalls
                    if t.position.distance_to(self.ai.start_location) > 5.0
                ),
                self.ai.start_location,
            )
            _rc = self._dispatch_structure(
                UnitID.GATEWAY, _gw2_base, critical=True
            )
            if _rc == "dispatched" and not getattr(self, "_o338_gw2_logged", False):
                self._o338_gw2_logged = True
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O338:GW2钉点(Nexus开工,波前双兵营)",
                })
        # Nexus 因矿恒 <475(dispatch_viable buffer)永远排不出,2 基地 44 农封顶
        # 被慢性磨死。硬饱和时对最近空闲扩张点钉点派 Nexus(驻点等钱,与
        # SG/FB/robo 同款),三矿真正把饱和农民变成收入。
        # O262-②(o261 双 lane 0-10 尸检,复盘 one_base×5):钉点开矿从三矿
        # 起(2<=bases)扩到首扩(1<=bases)——单矿硬饱和(≥24 农)时同样钉点,
        # 治「主闸已放行但 Nexus 排不出/被波次打断」。
        # O311-③(24→20)已证伪回退(o311b game_01:门放宽后钉点在 456s
        # 波战中拍 Nexus,矿 405 烂银行基地照丢 —— 钉点要在波间隙,
        # 门松让波中拍矿的概率上升)。
        # O262-③:钉点派工加近可负担门(矿 ≥350)——驻点等钱从 100s+ 压到
        # <10s,暴露窗与 idle_builder 等钱同步收敛(o261a-g01 两次钉点
        # 各等 100s+ 被波次打断)。
        # O263-②:首扩钉点叠加「320s 窗 + 分矿点无敌」——O262-② 的无窗首扩
        # 钉点会把 Nexus 拍进首波行进路线(o262a-g02 白捐 400 实证);
        # 多矿钉点(o251 原场景)行为不变。
        # O265 已证伪回退(220s 实验双 lane 1-4/1-2,速败回升):窗保持 320s。
        # O274-①(司令观察):首扩钉点去 rush 闸 —— 波 60-90s 一波,
        # rush latch 近半时间激活,钉点被无限推迟(二矿 422-482s 甚至不开,
        # 司令实证)。波在主基被塔/墙接住时正是分矿空窗,保留
        # 320s 窗 + 分矿点无敌 + 矿 ≥350 三重保护,不再等 rush 解除。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and 1 <= self.ai.townhalls.amount < 5
            # O327-②(o326 尸检+司令观察):2+ 基地的农民门槛放宽(≥26 或
            # t≥600 兜底)——旧门槛 40 农在败局(峰值 22-28)永远等不到,
            # 三矿永不开,20 分钟仍 2 矿,经济差滚雪球。判据抽纯函数。
            and expand_pin_workers_ok(
                self.ai.supply_workers, self.ai.townhalls.amount, self.ai.time
            )
            and self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) == 0
            # O344-②(o343a game_02 实证):多矿(3 矿+)rush 闸改 threat 闸
            # —— rush latch 在波 60-90s 一波下近半时间激活,三矿钉点
            # 被无限封锁(2 基 47 农打 99 supply 滚死);波间隙(threat
            # 翻假)即开,O274-①「波打主基正是分矿空窗」同教义。
            # 首扩(townhalls==1)原语义不变(O274-① 已去 rush 闸)。
            # O352-②(o351 18 局尸检):threat latch 在持续挨打局近常真,
            # 三矿 17/18 局从不开(唯一开出局=唯一胜局)。判据抽纯函数
            # multi_expand_threat_ok:保留 rush∧threat 锁,加时间兜底
            # (O353-④ 从 t≥600 下调到 t≥480)+ 闸内放宽解除口径
            # (max(8, 我方×1.25))两道旁路。
            and multi_expand_threat_ok(
                rush_active=self._rush_active,
                threat_active=self._threat_active,
                townhalls=self.ai.townhalls.amount,
                now=self.ai.time,
                visible_enemy_army_supply=self._visible_enemy_army_supply(),
                own_army_supply=self.ai.supply_used - self.ai.supply_workers,
            )
            and self.ai.minerals >= 350.0
            # O279:首波预警期暂停扩张钉点 —— 波出门后往分矿点派工人/拍
            # Nexus = 往波路径上送 400 矿(o262 白捐实证);预警解除(接触)
            # 后波打主基,分矿空窗再开。
            and not self._wave_incoming
            and (
                self.ai.townhalls.amount >= 2
                or (
                    # O278-②:首扩窗 320→280,与分矿口预置塔(t≥250)联动
                    # O281:踩点检查对着首扩目标点(口袋矿),不是 natural
                    # O313-③(o311b game_01 实证):threat 激活期不拍首扩 ——
                    # _wave_incoming 只管预警,接触后 threat 常驻期间钉点
                    # = 400 矿冻结 + 农民往波路径上送(485s 波中拍矿,
                    # 矿 405 烂银行、基地 562s 失守)。
                    # O315(B 案):O312 的 200s 窗/GW1 前提回退(280s/首塔)。
                    not self._threat_active
                    and self.ai.time >= 280.0
                    and self._cannons_ready_peak >= 1
                    and self._zt_enemy_near_expand_target() == 0
                )
            )
        ):
            _free_exp = [
                el
                for el in self.ai.expansion_locations_list
                if not self.ai.townhalls.closer_than(5.0, el)
            ]
            if _free_exp:
                # O281:ZT 首扩(townhalls==1)钉点目标 = 口袋矿(离敌最远);
                # 多矿钉点(o251 原场景)仍取最近,行为不变。
                _exp_target = self._zt_pocket_expand_target() or min(
                    _free_exp,
                    key=lambda el: min(el.distance_to(th) for th in self.ai.townhalls),
                )
                self._dispatch_structure(
                    UnitID.NEXUS, _exp_target, critical=True, needs_power=False
                )
                if not getattr(self, "_o251_logged", False):
                    self._o251_logged = True
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O251:硬饱和钉点开矿(Nexus 驻点等钱)",
                    })
        # O245(Zerg Timing 攻坚,vs roach/hydra 地面海的正确答案):转舰队后
        # 敌可见地面 ≥6 且无机械台 → 钉点派工建 ROBOTICSFACILITY(与 SG/FB
        # 同优先级,驻点等钱),不朽者混编见 _effective_spawn O245 块。
        # O245b(o245 双 lane game_01 实证):first_fleet_seen 前置太晚(robo
        # 600s+ 才排,基地 500-700s 已丢),去掉;落位优先分矿(主基被围/
        # 槽位满/工人被杀是 game_01 robo 派工 8 次零落成的直接原因)。
        # O245d(o245-lane2 game_03 实证):波次连续时 transition 常驻不退出,
        # _fleet_transitioned 永假 → robo 整局不排(本局 1354s robo=0)。
        # 加时间旁路:转舰队 或 t≥360 且敌地面 ≥6 即排。
        # O257-②(o256 尸检):360s 太晚 —— 波 305-315s 已可见(敌地面 ≥6),
        # 360 才排 → 首不朽 ~450s,波 2-6(350-660s 连续)已把经济磨穿;
        # 降到 280(敌地面 ≥6 前提不变,无形早排风险)。
        _robo_present = self._structure_present_or_pending(
            UnitID.ROBOTICSFACILITY
        )
        _terran_rush_robo = terran_rush_robo_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            bases=self.ai.townhalls.amount,
            fleet_count=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER
                )
            ),
            fleet_beacon_present=self._structure_present_or_pending(
                UnitID.FLEETBEACON
            ),
            robo_present=_robo_present,
        )
        _zerg_timing_robo = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and (self._fleet_transitioned or self.ai.time >= 280.0)
            and self._visible_enemy_army_count() >= 6
        )
        if (
            (_zerg_timing_robo or _terran_rush_robo)
            and not _robo_present
            # O364-①:Nexus 资金窗独占期 Robo 钉点 hold(300 矿同台
            # 竞争 Nexus 400 矿窗;threat 豁免在判据内,急性威胁不锁)
            and not (
                self._o364_nexus_fund_hold()
                and nexus_fund_hold_blocks("ROBOTICSFACILITY", 0)
            )
        ):
            _robo_others = [
                th
                for th in self.ai.townhalls.ready
                if th.position.distance_to(self.ai.start_location) > 5.0
            ]
            _robo_base = (
                _robo_others[0].position if _robo_others else self.ai.start_location
            )
            # O357-①(o356 尸检):机械台与 forge 走同一死槽拉黑换锚
            # 机制 —— 右下出生点机械台同样三连 no_placement;首次
            # 失败即换锚(带电优先、离主基斜坡口更近优先)。
            _robo_result = self._dispatch_pin_reanchor(
                UnitID.ROBOTICSFACILITY, _robo_base
            )
            # O245f(o245e 双 lane game_01 实证):建台派工反复尝试零落成,
            # 失败环节(no_worker/no_placement/taken/tech_not_ready)取证,
            # 30s 节流;dispatched 时记落成跟踪。
            if _robo_result != "dispatched" and (
                self.ai.time - getattr(self, "_o245_fail_logged_at", 0.0) > 30.0
            ):
                self._o245_fail_logged_at = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O245:建台派工失败={_robo_result}",
                })
            if _terran_rush_robo and not self._o387_terran_robo_logged:
                self._o387_terran_robo_logged = True
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O387:Terran死亡球前预置机械台(不朽者反重甲)",
                })
            elif _zerg_timing_robo and not getattr(self, "_o245_logged", False):
                self._o245_logged = True
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O245:敌地面重型,钉点建机械台(不朽者混编)",
                })
        # O245e(o245-lane1 game_04 实证):SpawnController 优先级竞争中不朽者
        # 每帧让位暴风,零产出。机械台就绪且敌地面 ≥6 且不朽 <4 且买得起
        # → 空闲机械台直接点不朽(与 O239 航母同机制,绕过配比竞争);
        # 买不起时由 spawn_pause_reason 的 immortal_reserve 攒钱。
        # O297-②(o296b game_02 实证):舰队基建已活后不朽 275 矿/个与暴风
        # 抢矿(2 不朽 ≈ 3 暴风的矿,94 人口杂牌军被 82 波碾)——让位舰队。
        _immortals_now = (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.IMMORTAL)
            + cy_unit_pending(self.ai, UnitID.IMMORTAL)
        )
        if any(
            u.type_id in {
                UnitID.LURKERMP,
                UnitID.LURKERMPBURROWED,
                UnitID.WIDOWMINE,
                UnitID.WIDOWMINEBURROWED,
                UnitID.DARKTEMPLAR,
                UnitID.BANSHEE,
            }
            for u in self.ai.enemy_units
        ):
            self._detection_threat_latched = True
        _support_observers_now = (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.OBSERVER)
            + cy_unit_pending(self.ai, UnitID.OBSERVER)
        )
        _support_visible_ground = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure
            and not u.is_flying
            and is_combat_type(u.type_id)
        )
        _support_observer_needed = carrier_support_unit_needed(
            active=_observer_support_active,
            current_or_pending=_support_observers_now,
            cap=carrier_support_unit_cap(
                "OBSERVER", opp_race=self._opp_race, ai_build=self._ai_build
            ),
        ) and not zerg_macro_observer_yields_to_immortals(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            immortals=_immortals_now,
            observers=_support_observers_now,
            detection_threat=self._detection_threat_latched,
        ) and not _observer_chain_waits_for_sg and not (
            zerg_macro_observer_production_waits_for_fleet_beacon(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                fleet_beacon_entity=bool(
                    self.manager_mediator.get_own_structures_dict[
                        UnitID.FLEETBEACON
                    ]
                ),
                detection_threat=self._detection_threat_latched,
            )
        )
        _observer_survival_priority = _support_observer_needed and (
            _support_observers_now < 2 or self._detection_threat_latched
        )
        _support_voidrays_onfield = self.manager_mediator.get_own_unit_count(
            unit_type_id=UnitID.VOIDRAY, include_pending=False
        )
        self._o507_voidray_preempt_armed = (
            zerg_macro_voidray_preemptive_latched(
                was_armed=self._o507_voidray_preempt_armed,
                now=self.ai.time,
                fleet_onfield=_support_fleet_onfield,
            )
        )
        _support_voidray_target = zerg_macro_voidray_target(
            visible_enemy_air=sum(
                1 for u in self.ai.enemy_units
                if u.is_flying and is_combat_type(u.type_id)
            ),
            preemptive=self._o507_voidray_preempt_armed,
            now=self.ai.time,
        )
        _support_voidray_conversion = zerg_macro_voidray_conversion_active(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            corruptor_credit=self._corruptors_credited(),
            voidrays=_support_voidrays_onfield,
            now=self.ai.time,
            fleet_onfield=_support_fleet_onfield,
            voidray_target=_support_voidray_target,
            preemptive_armed=self._o507_voidray_preempt_armed,
        )
        _voidray_gas_reserve = zerg_macro_voidray_gas_reserve_active(
            conversion_active=_support_voidray_conversion,
            voidrays_onfield=_support_voidrays_onfield,
            vespene=self.ai.vespene,
            minerals=self.ai.minerals,
            field_floor=_support_voidray_target,
        )
        _support_immortal_needed = carrier_support_unit_needed(
            active=_carrier_support_active,
            current_or_pending=_immortals_now,
            cap=zerg_macro_immortal_cap(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                visible_ground=_support_visible_ground,
                base_cap=carrier_support_unit_cap(
                    "IMMORTAL",
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                ),
            ),
        )
        if (
            (
                _observer_survival_priority
                or not self._o381_nexus_fund_active
            )
            and (
                _observer_survival_priority
                or not zerg_macro_voidray_rebuild_blocks_spending(
                    self._o508_voidray_rebuild_fund_active, "support"
                )
            )
            and (
                _observer_survival_priority
                or not zerg_macro_primary_rebuild_blocks_spending(
                    self._o523_primary_rebuild_fund_active, "support"
                )
            )
            and (
                _observer_survival_priority
                or not self._first_cannon_route_wait_active()
            )
            and (
            _support_observer_needed
            or (
                _support_immortal_needed
                and not _voidray_gas_reserve
                and zerg_macro_carrier_floor_spending_allowed(
                    fund_active=self._codrive_carrier_floor_fund_active,
                    purpose="support",
                )
            )
            )
        ):
            for _robo in self.manager_mediator.get_own_structures_dict[
                UnitID.ROBOTICSFACILITY
            ]:
                if not (_robo.is_ready and _robo.is_idle):
                    continue
                if _support_observer_needed and self.ai.can_afford(UnitID.OBSERVER):
                    _robo.train(UnitID.OBSERVER)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O435:机械台首产观察者反隐",
                    })
                    break
                if (
                    _support_immortal_needed
                    and not _voidray_gas_reserve
                    and self.ai.can_afford(UnitID.IMMORTAL)
                ):
                    _robo.train(UnitID.IMMORTAL)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O435:机械台产不朽反蟑螂重甲",
                    })
                    break
        _direct_voidrays_onfield = self.manager_mediator.get_own_unit_count(
            unit_type_id=UnitID.VOIDRAY, include_pending=False
        )
        _direct_voidrays_total = (
            _direct_voidrays_onfield + cy_unit_pending(self.ai, UnitID.VOIDRAY)
        )
        _direct_voidray_target = zerg_macro_voidray_target(
            visible_enemy_air=sum(
                1 for u in self.ai.enemy_units
                if u.is_flying and is_combat_type(u.type_id)
            ),
            preemptive=self._o507_voidray_preempt_armed,
            now=self.ai.time,
        )
        _direct_voidray_conversion = zerg_macro_voidray_conversion_active(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            corruptor_credit=self._corruptors_credited(),
            voidrays=_direct_voidrays_onfield,
            now=self.ai.time,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
            voidray_target=_direct_voidray_target,
            preemptive_armed=self._o507_voidray_preempt_armed,
        )
        _direct_primary_onfield = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            )
            + self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            )
        )
        _direct_primary_total = (
            _direct_primary_onfield
            + cy_unit_pending(self.ai, UnitID.TEMPEST)
            + cy_unit_pending(self.ai, UnitID.CARRIER)
        )
        _late_fleet_blocks_ground = zerg_macro_late_fleet_blocks_ground(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            primary_onfield=_direct_primary_onfield,
            voidrays_onfield=_direct_voidrays_onfield,
        )
        self._o443_voidray_direct_active = (
            zerg_macro_voidray_direct_train_needed(
                conversion_active=_direct_voidray_conversion,
                voidrays_onfield=_direct_voidrays_onfield,
                voidrays_or_pending=_direct_voidrays_total,
                target=_direct_voidray_target,
                field_floor=4 if _direct_voidray_target >= 6 else 2,
                reserve_cap=_direct_voidray_target + 2,
            )
            and not zerg_macro_late_screen_yields_to_primary(
                voidrays_or_pending=_direct_voidrays_total,
                primary_or_pending=_direct_primary_total,
            )
            and not self._codrive_carrier_floor_fund_active
        )
        if (
            self._o443_voidray_direct_active
            and (
                not self._o381_nexus_fund_active
                or self._o508_voidray_rebuild_fund_active
            )
            and zerg_macro_voidray_direct_purchase_allowed(
                fund_active=self._o508_voidray_rebuild_fund_active,
                minerals=self.ai.minerals,
                mineral_reserve=self._voidray_rebuild_mineral_reserve(),
            )
            and self.ai.can_afford(UnitID.VOIDRAY)
        ):
            for _sg in structures_dict[UnitID.STARGATE]:
                if _sg.is_ready and _sg.is_idle:
                    _sg.train(UnitID.VOIDRAY)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O443:转换期星门直产虚空",
                    })
                    break
        if (
            zerg_macro_primary_rebuild_direct_train_needed(
                fund_active=self._o523_primary_rebuild_fund_active,
                nexus_fund_active=self._o381_nexus_fund_active,
                voidray_direct_active=self._o443_voidray_direct_active,
            )
            and not self._codrive_carrier_floor_fund_active
            and self.ai.can_afford(UnitID.TEMPEST)
        ):
            for _sg in structures_dict[UnitID.STARGATE]:
                if _sg.is_ready and _sg.is_idle:
                    _sg.train(UnitID.TEMPEST)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O523:屏障完成后星门直产暴风",
                    })
                    break
        _visible_terran_armored_ground = sum(
            1
            for u in self.ai.enemy_units
            if not u.is_structure
            and not u.is_flying
            and u.type_id in {
                UnitID.MARAUDER,
                UnitID.SIEGETANK,
                UnitID.SIEGETANKSIEGED,
                UnitID.THOR,
            }
        )
        _visible_terran_air_combat = sum(
            1
            for u in self.ai.enemy_units
            if not u.is_structure and u.is_flying and is_combat_type(u.type_id)
        )
        _support_templars_now = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.HIGHTEMPLAR
            )
            + cy_unit_pending(self.ai, UnitID.HIGHTEMPLAR)
        )
        _support_templar_reserve = carrier_support_templar_reserves_gateway(
            active=_carrier_support_active,
            current_or_pending=_support_templars_now,
            cap=carrier_support_unit_cap(
                "HIGHTEMPLAR",
                opp_race=self._opp_race,
                ai_build=self._ai_build,
            ),
            archive_ready=any(
                ta.is_ready
                for ta in self.manager_mediator.get_own_structures_dict[
                    UnitID.TEMPLARARCHIVE
                ]
            ),
        )
        _terran_rush_immortal = terran_rush_immortal_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            visible_armored_ground=_visible_terran_armored_ground,
            immortals=_immortals_now,
            visible_air_combat=_visible_terran_air_combat,
        )
        _zerg_timing_immortal = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self._visible_enemy_army_count() >= 6
            and not self._zt_fleet_infra_live()
            and _immortals_now < 4
        )
        if (
            not self._o381_nexus_fund_active
            and (_zerg_timing_immortal or _terran_rush_immortal)
            and self.ai.can_afford(UnitID.IMMORTAL)
        ):
            for _robo in self.manager_mediator.get_own_structures_dict[
                UnitID.ROBOTICSFACILITY
            ]:
                if _robo.is_ready and _robo.is_idle:
                    _robo.train(UnitID.IMMORTAL)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            "O387:机械台直产不朽反Marauder/Tank"
                            if _terran_rush_immortal
                            else "O245e:机械台直产不朽"
                        ),
                    })
                    break
        if (
            not self._o381_nexus_fund_active
            and not zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active, "ground"
            )
            and not zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "ground"
            )
            and not self._first_cannon_route_wait_active()
            and not zerg_macro_third_fund_blocks_gateway(
                fund_active=_zerg_third_fund, unit_name="STALKER"
            )
            and self._ai_build == "macro"
            and zerg_macro_carrier_floor_spending_allowed(
                fund_active=self._codrive_carrier_floor_fund_active,
                purpose="ground",
            )
            and not _late_fleet_blocks_ground
            and not _support_templar_reserve
            and not _voidray_gas_reserve
            and zerg_rush_late_stalker_escort_needed(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                fleet_count=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
                stalkers=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.STALKER
                    )
                    + cy_unit_pending(self.ai, UnitID.STALKER)
                ),
                voidray_conversion_active=zerg_macro_stalker_gas_cap_active(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    now=self.ai.time,
                    conversion_active=zerg_macro_voidray_conversion_active(
                        opp_race=self._opp_race,
                        ai_build=self._ai_build,
                        corruptor_credit=self._corruptors_credited(),
                        voidrays=self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.VOIDRAY, include_pending=False
                        ),
                        now=self.ai.time,
                        fleet_onfield=(
                            self.manager_mediator.get_own_unit_count(
                                unit_type_id=UnitID.TEMPEST,
                                include_pending=False,
                            )
                            + self.manager_mediator.get_own_unit_count(
                                unit_type_id=UnitID.CARRIER,
                                include_pending=False,
                            )
                        ),
                        preemptive_armed=self._o507_voidray_preempt_armed,
                    ),
                ),
            )
            and self.ai.can_afford(UnitID.STALKER)
        ):
            for _gw in structures_dict[UnitID.GATEWAY]:
                if _gw.is_ready and _gw.is_idle:
                    _gw.train(UnitID.STALKER)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O417:Zerg Macro直产追猎护航",
                    })
                    break
        _visible_zerg_ground_combat = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure
            and not u.is_flying
            and is_combat_type(u.type_id)
        )
        _zealots_now = (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
            + cy_unit_pending(self.ai, UnitID.ZEALOT)
        )
        _early_ground_buffer = zerg_macro_early_ground_buffer_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            visible_ground=_visible_zerg_ground_combat,
            zealots=_zealots_now,
        )
        _collapse_ground_buffer = zerg_macro_collapse_ground_buffer_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            current_bases=self.ai.townhalls.amount,
            visible_ground=_visible_zerg_ground_combat,
            zealots=_zealots_now,
        )
        _late_ground_garrison = zerg_macro_late_ground_garrison_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            ground_defenders=sum(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=uid, include_pending=False
                )
                + cy_unit_pending(self.ai, uid)
                for uid in (
                    UnitID.ZEALOT,
                    UnitID.STALKER,
                    UnitID.IMMORTAL,
                    UnitID.ARCHON,
                )
            ),
            zealots=_zealots_now,
        )
        if (
            not self._o381_nexus_fund_active
            and not zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active,
                "ground_mineral",
                minerals=self.ai.minerals,
                mineral_cost=100.0,
                reserve=self._voidray_rebuild_mineral_reserve(),
            )
            and not zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "ground_mineral"
            )
            and not self._first_cannon_route_wait_active()
            and not zerg_macro_third_fund_blocks_gateway(
                fund_active=_zerg_third_fund, unit_name="ZEALOT"
            )
            and zerg_macro_carrier_floor_spending_allowed(
                fund_active=self._codrive_carrier_floor_fund_active,
                purpose="ground",
            )
            and not _late_fleet_blocks_ground
            and (
                not _support_templar_reserve
                or zerg_macro_ground_buffer_overrides_templar_reserve(
                    early_ground_buffer=_early_ground_buffer,
                    collapse_ground_buffer=_collapse_ground_buffer,
                    late_ground_garrison=_late_ground_garrison,
                )
            )
            and (
                _early_ground_buffer
                or _collapse_ground_buffer
                or _late_ground_garrison
                or zerg_macro_ground_screen_needed(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    visible_ground_combat=_visible_zerg_ground_combat,
                    corruptor_credit=self._corruptors_credited(),
                    zealots=_zealots_now,
                )
            )
            and (
                _early_ground_buffer
                or _collapse_ground_buffer
                or _late_ground_garrison
                or not self.ai.can_afford(UnitID.STALKER)
            )
            and self.ai.can_afford(UnitID.ZEALOT)
        ):
            for _gw in structures_dict[UnitID.GATEWAY]:
                if _gw.is_ready and _gw.is_idle:
                    _gw.train(UnitID.ZEALOT)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O426:无气地面波直产狂热屏障",
                    })
                    break
        if (
            not self._o381_nexus_fund_active
            and not zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active, "support"
            )
            and not zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "support"
            )
            and not self._first_cannon_route_wait_active()
            and _support_templar_reserve
            and not zerg_macro_ground_buffer_overrides_templar_reserve(
                early_ground_buffer=_early_ground_buffer,
                collapse_ground_buffer=_collapse_ground_buffer,
                late_ground_garrison=_late_ground_garrison,
            )
            and not _voidray_gas_reserve
            and not zerg_macro_third_fund_blocks_gateway(
                fund_active=_zerg_third_fund, unit_name="HIGHTEMPLAR"
            )
            and zerg_macro_carrier_floor_spending_allowed(
                fund_active=self._codrive_carrier_floor_fund_active,
                purpose="support",
            )
            and not zerg_macro_templar_yields_to_immortals(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                immortals=_immortals_now,
            )
            and self.ai.can_afford(UnitID.HIGHTEMPLAR)
        ):
            for _gw in structures_dict[UnitID.GATEWAY]:
                if _gw.is_ready and _gw.is_idle:
                    _gw.train(UnitID.HIGHTEMPLAR)
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O435:Gateway产高模反空地混合波",
                    })
                    break
        _templars_onfield = [
            u for u in self.ai.units if u.type_id == UnitID.HIGHTEMPLAR
        ]
        _low_energy_templars = sorted(
            (u for u in _templars_onfield if u.energy <= 49.0),
            key=lambda u: u.energy,
        )
        _archon_morph_eligible = carrier_support_archon_morph_allowed(
            storm_researched=UpgradeId.PSISTORMTECH in self.ai.state.upgrades,
            templar_energies=[u.energy for u in _templars_onfield],
            archons=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.ARCHON, include_pending=False
            ),
        )
        if _carrier_support_active and archon_morph_command_allowed(
            eligible=_archon_morph_eligible,
            now=self.ai.time,
            retry_at=self._o439_archon_morph_retry_at,
        ):
            await self.ai._do_archon_morph(_low_energy_templars[:2])
            self._o439_archon_morph_retry_at = self.ai.time + 20.0
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O440:低能高模合体执政官(命令锁20s)",
            })
        if not self._o381_nexus_fund_active:
            self._rush_gateway_boost()  # E3d:rush 敌兵>叉子时追加 gateway
        self._morph_gateways()
        if (
            not _rebuild_nexus
            and not self._o381_nexus_fund_active
            and zerg_macro_carrier_floor_spending_allowed(
                fund_active=self._codrive_carrier_floor_fund_active,
                purpose="expand",
            )
        ):
            self._auto_expand(macro_plan)
            self._chrono_structures()
        # 升级前置科技建筑补建(O1/O10):core_structures 没覆盖的(如 FORGE,
        # 以及盾 L2/L3 需要的 TWILIGHTCOUNCIL)由带 can_afford 守卫的
        # _build_core_structure 补建;已覆盖的走 _build_flow_structures(保留
        # FLEETBEACON 需就绪星门的特判)。研究本身在上方 MacroPlan 里(O8)。
        if (
            _upgrades
            and not _rebuild_nexus
            and not self._o381_nexus_fund_active
        ):
            _covered = set(self._flow.core_structure_ids())
            for _tech_building in upgrade_tech_buildings(
                _upgrades, done=self.ai.state.upgrades
            ):
                if _tech_building not in _covered:
                    # E3d: rush 期间只保炮塔前置 FORGE,其余科技建筑(暮光等)让位
                    if self._rush_active and _tech_building != UnitID.FORGE:
                        continue
                    # O168:8 农民 carrier 核心科技缺失期间，升级的 Forge 前置也让位，
                    # 避免空军攻 L1 把 Cybercore/Stargate 的 150 矿吃掉。
                    if (
                        _early_core_missing
                        and _tech_building == UnitID.FORGE
                    ):
                        continue
                    await self._build_core_structure(_tech_building)
        # O435:观察者/不朽共用机械台。只在首舰已出且目标组合命中后开支线，
        # 避免 Robo 在 SG/FB opener 前抢150矿/100气。
        if (
            _carrier_support_active
            and not _rebuild_nexus
            and not self._o381_nexus_fund_active
        ):
            await self._build_core_structure(UnitID.ROBOTICSFACILITY)

        # one off task to build an oracle（流派配置里 one_off 含 ORACLE 才造；
        # 需舰队航标 + 有空闲就绪星门）
        # A2:pivot 模式下先知推迟到首艘 TEMPEST 之后(先知 150/150 插队星门
        # 是首艘风暴晚 50-70s 的另一半原因);非 pivot 行为零变化
        # O96:转舰队后(fleet_transitioned)同闸 —— o95 局3/局4 先知在舰队
        # 零产出窗口抢 150/150,首暴风拖到 t=791
        if (
            not self._o381_nexus_fund_active
            and not self._built_single_oracle
            and UnitID.ORACLE in self._flow.one_off_ids()
        ):
            if (
                self.ai.can_afford(UnitID.ORACLE)
                and oracle_before_fleet_allowed(
                    self._pivot_tempest_mode(),
                    self._first_fleet_seen(),
                    self._fleet_transitioned,
                )
                # O367-④b(o366 双 lane 尸检):先知让位闸 —— o366 三局
                # 754-784s 各出 1 先知(150/150+37-43s 星门产能),基准
                # 胜局全程无先知;航母<2 或气<300 时不造(穷局先知的
                # 气和星门产能是航母的)。
                and not oracle_gas_yield(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                    + cy_unit_pending(self.ai, UnitID.CARRIER),
                    self.ai.vespene,
                )
                and len(structures_dict[UnitID.FLEETBEACON]) > 0
                and self.ai.structures.filter(
                    lambda u: u.type_id == UnitID.STARGATE and u.is_ready and u.is_idle
                )
            ):
                self.ai.train(UnitID.ORACLE)
                self._built_single_oracle = True

        # O325-③(司令观察③):母舰隐身力场 —— FB 就绪且 t≥700 出母舰,
        # 给暴风/追猎/地面提供持续隐身,敌无反隐时空军无法锁定,
        # 针对 850s+ 腐化/大龙波下舰队 48s 蒸发(o324b game_04:
        # 暴风 6→0)的生存短板。400/400 出自中局气烂银行(常态 1000+)。
        # O326-①(o325 全 10 局未出实证):townhalls.ready.idle 恒空
        # (基地农民训练不间断),改用任意就绪基地排队(农民让一艘母舰,
        # 400 矿的舰队保命符 > 8 个农民的采矿量)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not self._o381_nexus_fund_active
            and self.ai.time >= 700.0
            and any(s.is_ready for s in structures_dict[UnitID.FLEETBEACON])
            and self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.MOTHERSHIP
            ) == 0
            and not cy_unit_pending(self.ai, UnitID.MOTHERSHIP)
            and self.ai.can_afford(UnitID.MOTHERSHIP)
            # O327-③(o326a 尸检):经济门 —— 同 O264 块,3 基地或 ≥36 农
            # 才出母舰;经济挣扎局 300/300 + Nexus 队列 71s 是净负。
            and mothership_economy_ok(
                self.ai.townhalls.amount, self.ai.supply_workers
            )
            # O356-②d(o355b g1 实证):supply 余量门 —— 母舰 8 人口,
            # 199/200 卡死局 supply_left<10 时下单无意义;不足由
            # O264 块 elif 分支钉水晶补(O356-②d)。
            and mothership_supply_ok(self.ai.supply_left)
        ):
            _nex = self.ai.townhalls.ready.first
            if _nex is not None:
                _nex.train(UnitID.MOTHERSHIP)
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O325:母舰下水(隐身力场保舰队)",
                })

    # ────────────────────────────── Terran 生产层 (M1) ──────────────────────────────
    def _update_terran(self) -> None:
        """人族生产:全部借 ares 种族无关/人族支持的宏行为,不手写建造顺序。

        组成: AutoSupply(补给站) + BuildWorkers(SCV) + GasBuildingController(炼油厂)
             + ProductionController(按 army_comp 自动补 rax/factory/starport,人族支持)
             + SpawnController(按 army_comp 出兵) + UpgradeCCs(升轨道指挥) + build 杠杆。
        ⚠️ 未跑局验证(M1):建造时机/addon(techlab/reactor)管理/架坦克等细节留待实测调
           (见 docs/status-and-roadmap.md M1/M4)。开局序列可由 terran_builds.yml 的 build runner 接管。
        """
        ai = self.ai
        base = ai.start_location
        spawn = self._army.spawn_dict()

        # 农民 + 轨道指挥(种族无关的 SCV/CC 升级)
        ai.register_behavior(BuildWorkers(to_count=worker_target(ai.townhalls.amount)))
        ai.register_behavior(UpgradeCCs(to=UnitID.ORBITALCOMMAND))

        # M3:升级配置化 —— army_composition.yml 的 terran.upgrades 交 ares UpgradeController
        # (种族无关,自动 tech-up)。列表空则不注册。
        if upgrades := self._army.upgrade_ids():
            ai.register_behavior(UpgradeController(upgrades, base_location=base))

        # 气:有军事生产建筑后每矿双气,开局先单气
        has_prod = any(
            self._structure_present_or_pending(s)
            for s in (UnitID.BARRACKS, UnitID.FACTORY, UnitID.STARPORT)
        )
        ai.register_behavior(GasBuildingController(
            to_count=gas_target(ai.townhalls.ready.amount, has_prod),
            closest_to=base,
        ))

        # 供给 / 造兵 / 自动补生产建筑(ProductionController 人族/神族支持)
        plan: MacroPlan = MacroPlan()
        plan.add(AutoSupply(base_location=base))
        if spawn:
            plan.add(SpawnController(army_composition_dict=spawn))
            plan.add(ProductionController(spawn, base_location=base))
        # 运营杠杆(build=barracks / expand=yes 等)复用同一套(expand 走 ExpansionController,种族无关)
        _order = getattr(ai, "steer_order", None) or {}
        self._handle_manual_build(_order, plan)
        ai.register_behavior(plan)

    def _update_zerg(self) -> None:
        """虫族生产 (M2):无 ProductionController(不支持 Zerg),改用 ares 种族无关积木自建。

        组成: BuildWorkers(drone) + AutoSupply(overlord,种族无关) + SpawnController(larva/morph 出兵)
             + TechUp(每个组成兵种自动补科技建筑,如 ROACH→RoachWarren,种族无关)
             + 女王(每巢一只) + UpgradeController(M3) + build/expand 杠杆(expand→hatchery)。
        ⚠️ 未跑局验证(M2):larva 注卵(inject)/铺菌毯/兵种节奏都没做 —— Zerg 宏离不开注卵,
           这块是 M2 剩余大头,必须跑局调(见 status-and-roadmap M2)。开局序可交 zerg_builds.yml。
        """
        ai = self.ai
        base = ai.start_location
        spawn = self._army.spawn_dict()

        ai.register_behavior(BuildWorkers(to_count=worker_target(ai.townhalls.amount)))

        plan: MacroPlan = MacroPlan()
        plan.add(AutoSupply(base_location=base))  # 种族无关:Zerg 下自动造 overlord
        if spawn:
            plan.add(SpawnController(army_composition_dict=spawn))
        # 每个在产兵种自动补所需科技建筑(TechUp 种族无关:ROACH→RoachWarren 等)
        for spec in self._army.units:
            if spec.proportion <= 0:
                continue
            uid = getattr(UnitID, spec.id_name, None)
            if uid is not None:
                plan.add(TechUp(desired_tech=uid, base_location=base))
        if upgrades := self._army.upgrade_ids():
            plan.add(UpgradeController(upgrades, base_location=base))
        _order = getattr(ai, "steer_order", None) or {}
        self._handle_manual_build(_order, plan)
        ai.register_behavior(plan)

        self._build_zerg_queens()

    # ────────────────────── pivot 自适应(反rush/反空军,2026-07) ──────────────────────
    def _early_scout(self) -> None:
        """pivot·早侦查:t≈100s 自动派一个探机看对面开局(看有没有 rush 迹象),到点撤回。
        O36(司令观察,4人图实证):多出生点地图近→远逐点排查,不是只赌最近一个点
        (推进由 _update_early_scout_route 负责)。"""
        if self._early_scout_done or self.ai.time < (
            # O97:transition 流派探机 t≈55 出发(事件驱动早评,防链前移 ~40s);
            # O98(o97 局1/3/4/5 实证):再提前到 40 —— 55 出发 t≈95-105 才到
            # 敌家,撞上出门狗群(~95-105)被截杀,4/5 局从未送达;40 出发
            # t≈75-85 到,早于最早狗群孵化。其余流派保持 100 不变
            40 if self._flow.transition is not None else 100
        ):
            return
        self._early_scout_done = True
        self._pivot_scout_route = list(self.ai.enemy_starts_ranked())
        if not self._pivot_scout_route:
            return
        if w := self.ai.mediator.select_worker(
            target_position=self._pivot_scout_route[0]
        ):
            self.ai.mediator.assign_role(tag=w.tag, role=UnitRole.SCOUTING)
            w.move(self._pivot_scout_route[0])
            self._pivot_scout_tag = w.tag  # E7:记下tag,断链判"还在路上"用
            if self._flow.transition is not None:
                # O99-② 簿记:出发一条(抵达=O97 早评事件,失联=O99 补派事件)
                self.ai._events.append(
                    {
                        "t": round(self.ai.time, 1),
                        "msg": f"O99:早侦查探机出发(目标{self._pivot_scout_route[0]})",
                    }
                )

    def _update_early_scout_route(self) -> None:
        """O36(司令观察,4人图 CactusValley 实证):pivot 早侦查探机逐点推进出生点。
        摸到空点(无建筑)→ 去下一点;情报到手 → 停推进,撤回交给 O35(tempest/stalker)
        /O9(carrier);全部摸完仍无情报 → 直接回家采矿(对面主基必占其一,纯兜底)。
        判据纯函数 production_plans.scout_next_step。"""
        tag = self._pivot_scout_tag
        if tag is None or not self._pivot_scout_route:
            return
        scout = self.ai.units.find_by_tag(tag)
        if scout is None:
            self._pivot_scout_route = []
            return
        step = scout_next_step(
            self._pivot_scout_route,
            arrived=scout.distance_to(self._pivot_scout_route[0]) < 12,
            intel_found=bool(self.ai.enemy_structures),
        )
        if step == "next":
            self._pivot_scout_route.pop(0)
            scout.move(self._pivot_scout_route[0])
        elif step == "home":
            self._pivot_scout_route = []
            if not self.ai.enemy_structures:
                self.ai.mediator.assign_role(tag=scout.tag, role=UnitRole.GATHERING)
                scout.move(self.ai.start_location)
                self._pivot_scout_tag = None
        elif scout.is_idle:
            scout.move(self._pivot_scout_route[0])

    # O9: 侦查情报→开局决策的评估时点(探机 100s 出发,留 70s 赶路/送死窗口)
    _SCOUT_VERDICT_AT: float = 170.0
    # E7:无情报时的宽限/补派硬底线(之后按「侦查已尽力未送达」保守 rush)
    _SCOUT_HARD_DEADLINE: float = 230.0
    # O9: rush 征兆的"早出兵建筑"(看到 ≥2 个即判 rush;与判据早期多兵互补)
    _MILITARY_STRUCTS = {
        UnitID.BARRACKS, UnitID.GATEWAY, UnitID.SPAWNINGPOOL, UnitID.ROACHWARREN,
    }
    # O97:早评/O71 共用的敌基地口径(开二矿 = 运营开局证据)
    _ENEMY_TOWNHALL_IDS = {
        UnitID.NEXUS, UnitID.COMMANDCENTER, UnitID.HATCHERY,
        UnitID.ORBITALCOMMAND, UnitID.PLANETARYFORTRESS,
        UnitID.LAIR, UnitID.HIVE,
    }

    # O138(o136b/o137 0-10 实证):坡口墙默认关断 —— _wall_slots() 入口闸,
    # 墙链/墙后站位/农民堵缝全由此取 None 回退 o135 行为;重开实验翻 True
    _WALL_ENABLED: bool = False

    def _wall_slots(self, force: bool = False) -> tuple | None:
        """O136-①:主坡墙位簿记 = (墙位水晶点, [3x3 墙槽×2], 墙缝点)。

        读 burnysc2 Ramp 的 protoss_wall_pylon/protoss_wall_buildings/
        protoss_wall_warpin(ares placement 已按同组数据预计算 wall 槽,
        BuildStructure/request_building_placement 传 wall=True 即取)。
        只挂 transition 流派(carrier);非主图结构(槽 <2/ramp 数据异常)
        → None,调用方回退原防链。一局算一次(位置静态)。
        O137-②:派工失败 ≥2 次 latch 关闭(_wall_disabled)→ 恒 None。
        O138(o136b/o137 两系列 0-10,avg 231-233 远差于 o135 基线 570-640):
        坡口墙实验整体证伪 —— 墙派工(水晶→GW→forge 串行+等电窗)拖累
        防链,两轮修复没救回。默认关断(代码保留备查,重开= _WALL_ENABLED
        翻 True);protoss_builds.yml 的 '12 gateway' 开局独立有效,不受影响。
        force(O258-②):O138 关断针对的是 rush 早期窗(55-150s 墙派工抢
        forge/首塔钱);ZT unknown 窗(t≥200,银行 1300+,threat 即停工)是
        不同的经济上下文,调用方传 force=True 局部重开,_WALL_ENABLED
        保持 False 不动 O138 语义。"""
        if not (self._WALL_ENABLED or force):
            return None
        if self._wall_disabled:
            return None
        if self._wall_info_done:
            return self._wall_info
        self._wall_info_done = True
        if self._flow.transition is None:
            return None
        ramp = getattr(self.ai, "main_base_ramp", None)
        if ramp is None:
            return None
        try:
            buildings = list(ramp.protoss_wall_buildings)
            pylon = ramp.protoss_wall_pylon
            gap = ramp.protoss_wall_warpin
        except Exception:  # 槽数不对的图 burnysc2 直接 raise —— 当无墙位处理
            return None
        if pylon is None or gap is None:
            return None
        home = self.ai.start_location
        slots = pick_wall_positions(
            [(p.x, p.y) for p in buildings], (home.x, home.y)
        )
        if len(slots) < 2:
            return None
        self._wall_info = (
            Point2(pylon),
            [Point2(s) for s in slots],
            Point2(gap),
        )
        return self._wall_info

    def _pending_near(self, sid, pos, radius: float = 3.0) -> int:
        """O136:tracker 里目标点在 pos 半径内的在途建筑数(墙槽占用口径,
        补 structures 只看已落地的盲区)。"""
        n = 0
        for info in self.manager_mediator.get_building_tracker_dict.values():
            if info[TRACKER_ID] != sid or not info.get(TARGET):
                continue
            if Point2(info[TARGET]).distance_to(pos) < radius:
                n += 1
        return n

    def _on_wall(self, slots, sid) -> bool:
        """O136:墙槽上是否已有(落地或在途)该型建筑。"""
        for slot in slots:
            if any(
                s.type_id == sid and s.position.distance_to(slot) < 2.0
                for s in self.ai.structures
            ) or self._pending_near(sid, slot, 2.0):
                return True
        return False

    def _wall_strike(self, sid, reason: str) -> None:
        """O137-②:墙派工失败记一击 + 簿记;≥2 击 latch 关墙(回退 o135)。"""
        self._wall_strikes += 1
        self.ai._events.append({
            "t": round(self.ai.time, 1),
            "msg": f"O137:墙派工失败×{self._wall_strikes}({sid.name},{reason})",
        })
        if wall_disabled_after(self._wall_strikes):
            self._wall_disabled = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O137:墙逻辑本局关闭(latch),防链回退普通槽",
            })

    def _wall_track(self, sid, result: str) -> bool:
        """O137-①:墙派工四分类取证(O116 同型:taken/no_placement/no_worker/
        dispatched,结果变化时簿记)+ 失败计时;超 30s → 回落普通槽+记一击。
        返回 True = 已回落(调用方本帧起落回原链)。"""
        if result != self._wall_last_result.get(sid):
            self._wall_last_result[sid] = result
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O137:墙派工{sid.name}={result}",
            })
        if result == "dispatched":
            self._wall_fail_since.pop(sid, None)
            return False
        if result in ("not_viable", "cooldown"):
            # O139:缺钱/撤回冷却是全局资源态,不是墙槽的问题 —— 不计失败
            # 时钟/击数(否则穷局墙被误判死刑,富局墙也没机会)
            return False
        since = self._wall_fail_since.setdefault(sid, self.ai.time)
        if wall_fallback_due(since, self.ai.time):
            self._wall_fallback.add(sid)
            self._wall_fail_since.pop(sid, None)
            self._wall_strike(sid, result)
            return True
        return False

    def _wall_release_stalled(self, sid, slots) -> bool:
        """O137-①:墙槽在途 sid 超 30s 未开工(驻车干等)→ 清 tracker 放人
        回采 + 记一击 + 回落普通槽。o136b 局1:无 can_afford 守卫的墙派工
        让 2/11 工人在墙槽干等 90s+,钱全被水晶吃光。返回 True=本帧有释放。"""
        tracker = self.manager_mediator.get_building_tracker_dict
        for tag, info in list(tracker.items()):
            if info[TRACKER_ID] != sid or not info.get(TARGET):
                continue
            tgt = Point2(info[TARGET])
            if not any(tgt.distance_to(slot) < 2.0 for slot in slots):
                continue  # 普通槽的在途同型不归墙管
            if any(
                s.type_id == sid and s.position.distance_to(tgt) < 2.0
                for s in self.ai.structures
            ):
                continue  # 已开工
            if not wall_fallback_due(info[TIME_ORDER_COMMENCED], self.ai.time):
                continue
            self.manager_mediator.get_building_counter[sid] -= 1
            tracker.pop(tag)
            w = self.ai.workers.find_by_tag(tag)
            if w is not None:
                self.manager_mediator.assign_role(tag=tag, role=UnitRole.GATHERING)
                if self.ai.mineral_field:
                    w.gather(self.ai.mineral_field.closest_to(w))
            self._wall_fallback.add(sid)
            self._wall_strike(sid, "stalled")
            return True
        return False

    def _wall_build_chain(self, home, force: bool = False) -> bool:
        """O136-①/O257 抽取:坡口墙建造链(墙位水晶 → GW 上墙 → forge 上墙)。

        True = 墙工在途/等钱(调用方串行返回,一次只推进一步);
        False = 无墙槽 或 三件已在墙(调用方继续后续链)。
        物理封口后狗群进不来,叉/塔竞速(差 1-2s 的硬币)整个家族被消灭。
        runner 的 '12 gateway' 若抢先落普通槽不冲突 —— rush 局 GW2 本来
        就要(③b cap 3),max_on_route=2 不被它在途占住。
        force(O258-②):透传 _wall_slots 的局部重开(ZT unknown 窗)。
        """
        wall = self._wall_slots(force=force)
        if wall is None:
            return False
        _pylon_pos, _slots, _gap = wall
        # O137-①:墙槽在途超 30s 未开工(驻车干等)→ 放人回落普通槽
        for _wsid in (UnitID.PYLON, UnitID.GATEWAY, UnitID.FORGE):
            self._wall_release_stalled(_wsid, [_pylon_pos] if _wsid == UnitID.PYLON else _slots)
        # ① 墙位供电水晶(墙两件没电起不来;水晶自身即电源 needs_power=False)
        # O137-①②:can_afford 守卫(无钱不派工不驻车)+ 失败取证/30s 回落
        if UnitID.PYLON not in self._wall_fallback and (
            sum(
                1 for s in self.ai.structures
                if s.type_id == UnitID.PYLON
                and s.position.distance_to(_pylon_pos) < 3.0
            )
            + self._pending_near(UnitID.PYLON, _pylon_pos)
        ) == 0:
            if not self.ai.can_afford(UnitID.PYLON):
                return True  # 无钱:等下帧(原链各步自带守卫,同样无米下锅)
            self._wall_track(
                UnitID.PYLON,
                self._dispatch_structure(
                    UnitID.PYLON, home,
                    closest_to=_pylon_pos, needs_power=False, wall=True,
                ),
            )
            return True
        # ② GW 上墙(血厚墙件;在普通槽的 runner GW 不算数)
        if UnitID.GATEWAY not in self._wall_fallback and not self._on_wall(
            _slots, UnitID.GATEWAY
        ):
            if not self.ai.can_afford(UnitID.GATEWAY):
                return True
            self._wall_track(
                UnitID.GATEWAY,
                self._dispatch_structure(
                    UnitID.GATEWAY, home, wall=True, max_on_route=2
                ),
            )
            return True
        # ③ forge 上墙(第二墙件;墙两件+缝 = 物理封口,只漏 1 格单位缝)
        # O317-①:普通槽已有 forge(present/pending)则跳过 —— presumed 链
        # 已改为 forge 先行,墙链不再为其另建第二座(150 矿不重复)。
        if (
            UnitID.FORGE not in self._wall_fallback
            and not self._on_wall(_slots, UnitID.FORGE)
            and not self._structure_present_or_pending(UnitID.FORGE)
        ):
            if not self.ai.can_afford(UnitID.FORGE):
                return True
            self._wall_track(
                UnitID.FORGE,
                self._dispatch_structure(UnitID.FORGE, home, wall=True),
            )
            return True
        # O288-②(司令观察「彻底堵口+折射出门」):缝不用建筑封 —— 农民
        # 开矿/调拨必须步行出缝,建筑封死=自囚(口袋矿经济链断)。
        # 缝的防守交给 O136 武装的站位/堵件逻辑(_wall_gap_point 消费方),
        # 这里补墙外折射水晶:地面部队出门靠折射到低地水晶能量场
        # (缝朝坡底 5 格),同时给墙后塔阵供电。
        _ramp = getattr(self.ai, "main_base_ramp", None)
        if _ramp is not None and getattr(_ramp, "bottom_center", None) is not None:
            _out = Point2(_gap).towards(Point2(_ramp.bottom_center), 5.0)
            if (
                sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.PYLON
                    and s.position.distance_to(_out) < 4.0
                )
                + self._pending_near(UnitID.PYLON, _out, 4.0)
            ) == 0:
                if not self.ai.can_afford(UnitID.PYLON):
                    return True
                self._wall_track(
                    UnitID.PYLON,
                    self._dispatch_structure(
                        UnitID.PYLON, home, closest_to=_out, needs_power=False,
                    ),
                )
                return True
        return False

    async def _presumed_defense_chain(self) -> None:
        """O118-①/O127-①/O129:presumed/冲刺窗防御链手动版,不走 PSD。

        PSD 的 per-base 水晶先吃 200 矿(o117 实证);O129 链序硬编码:
        forge(150) → 塔位供电水晶+首塔(150) → GW1(150) → 首叉(100),
        前一步「已拍或在建」才放行下一步。波次接触(threat/敌进家)即
        交还 F2 正常防御链(调用方条件保证)。
        """
        home = self.ai.start_location
        # O136-①:坡口墙链(O257 起抽为 _wall_build_chain, presumed 链与
        # ZT unknown 窗共用);True=墙工在途/等钱,调用方串行返回
        # O317-①(forge 先于墙)已证伪回退(o317 双系列 Harder 0/10):
        # 墙(物理封口)被推到 forge+首塔之后,波前封口不完整;且 o316a
        # game_01 的「墙卡 forge 195s」病根是墙链 churn,不是顺序。
        if self._wall_build_chain(home):
            return
        # O168:8 农民开局 carrier 核心科技(CYBERNETICCORE/STARGATE/FLEETBEACON)
        # 缺失期间，presumed 链连 forge 一起跳过，把 150 矿留给科技链。
        # 真实 rush 局 _rush_active 为真 → _early_core_missing 为假 → 链正常走。
        # O207:vs Zerg Rush/Timing 不能等 cybercore 排队再铺 forge——timing 波
        # 273-289s 到脸，cybercore 90s 才排，等 cybercore 再 forge 首塔赶不上。
        if self._early_core_missing and not self._is_zerg_rush_timing():
            return
        # ① forge(未拍才补;present_or_pending 守卫在上)
        # O147-①:forge 走关键件豁免派工(钉点驻点等钱 = 钱到立刻开工,
        # O118 时代 forge 95-110 靠它;_build_core_structure 的 can_afford
        # 守卫 + O139 禁钉把 forge 治回 125-155,o146b 局1 实证 153)
        # O206(o205-vh-zerg-power 败局实证):Power/Macro 局里 _presumed_rush
        # 长期触发,关键件豁免把农民钉在 FORGE 3.5min+ 不采矿。仅在地
        # rush_confirmed(情报/接触证实)时才豁免;plain presumed 走资金守卫。
        if not self._structure_present_or_pending(UnitID.FORGE):
            self._dispatch_structure(
                UnitID.FORGE, home,
                critical=(
                    self._rush_confirmed
                    and critical_dispatch_exempt(
                        "FORGE",
                        len(self.manager_mediator.get_own_structures_dict[UnitID.FORGE]),
                    )
                ),
            )
            return
        _forge_ready = any(
            s.is_ready
            for s in self.manager_mediator.get_own_structures_dict[UnitID.FORGE]
        )
        _cannons_pp = (
            sum(
                1 for s in self.ai.structures
                if s.type_id == UnitID.PHOTONCANNON
                and s.position.distance_to(home) < 25
            )
            + self.manager_mediator.get_building_counter[UnitID.PHOTONCANNON]
            # O286(o285b-g03 实证):驻点等钱的在途条目必须计入 —— 原口径漏
            # not_started tracker,派工下帧即「0 塔」再派,126s 三农民钉点
            # 干等(派→等→撤→再派循环),forge/首塔资金被钉穿,首波 236s
            # 到脸 0 塔。计入后单一驻点,O212 熔断正常收尾。
            + self.ai.not_started_but_in_building_tracker(UnitID.PHOTONCANNON)
        )
        # O168:核心科技缺失期间 presumed 链已在上游跳过 forge；这里再拦一次
        # 首塔/首叉，确保非 rush 运营局不把矿投进防御链。
        if self._early_core_missing:
            return
        # ② 首塔(forge 就绪才可拍;塔位供电水晶先行 —— 矿线无电是四局累犯)
        if not _cannons_pp:
            if not _forge_ready:
                return
            _anchor = None
            _mh = self.ai.mineral_field.closer_than(10, home)
            if _mh:
                _anchor = Point2((
                    sum(m.position.x for m in _mh) / len(_mh),
                    sum(m.position.y for m in _mh) / len(_mh),
                ))
            _pyl_near = (
                sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.PYLON and _anchor is not None
                    and s.position.distance_to(_anchor) < 9
                )
                + self.manager_mediator.get_building_counter[UnitID.PYLON]
            )
            if _anchor is not None and tower_zone_pylon_needed(0, 0, _pyl_near):
                # O147-①:首塔的供电水晶同豁免(它是首塔链路的一段)
                # O206:同 FORGE,仅 rush_confirmed 真触发时豁免。
                self._dispatch_structure(
                    UnitID.PYLON, home, closest_to=_anchor, needs_power=False,
                    critical=self._rush_confirmed,
                )
            # O147-①②:首塔豁免 —— forge 就绪同帧即派(驻点等钱),
            # 消灭 forge→首塔 43s 空档(o146b 局1:153→196)
            # O206:同 FORGE,仅 rush_confirmed 真触发时豁免。
            self._dispatch_structure(
                UnitID.PHOTONCANNON, home, closest_to=_anchor,
                critical=(
                    self._rush_confirmed
                    and critical_dispatch_exempt("PHOTONCANNON", _cannons_pp)
                ),
            )
            return
        # ③ GW1(首塔已拍才放行)
        if (
            not self.manager_mediator.get_own_structures_dict[UnitID.GATEWAY]
            and self.manager_mediator.get_building_counter[UnitID.GATEWAY] == 0
        ):
            # O147-①:GW1 豁免(首叉竞速链路的最后一段)
            # O206:同 FORGE,仅 rush_confirmed 真触发时豁免。
            self._dispatch_structure(
                UnitID.GATEWAY, home,
                critical=(
                    self._rush_confirmed
                    and critical_dispatch_exempt("GATEWAY", 0)
                ),
            )

    def _scout_lost(self) -> bool:
        """O99-②:早侦查探机是否失联 —— 三态:派发失败(tag=None)/ 单位死了 /
        活着但被摘了 SCOUTING role(idle 清扫扫回采矿)。O100-④ 起供
        _evaluate_scout_intel 早补派与 presumed 兜底两处共用。"""
        if not self._early_scout_done:
            return False
        if self._pivot_scout_tag is None:
            return True
        scout = self.ai.units.find_by_tag(self._pivot_scout_tag)
        return scout is None or scout.tag not in (
            self.manager_mediator.get_unit_role_dict[UnitRole.SCOUTING]
        )

    def _evaluate_scout_intel(self) -> None:
        """O9+E7 侦查情报 → 开局决策闭环(carrier 流,一局一次,t≈170s)。

        O9 三档(判据纯函数 production_plans.scout_verdict):
        (a) rush 征兆(早出兵建筑×2 / 早期多兵) → 提前置 _rush_active,
            复用现有响应包(出叉+铺塔+守家),比"敌兵压到 40 格"提前 ~1 分钟;
        (b) 对面开矿/科技开局 → 维持贪打法(什么都不做);
        (c) 没探到 → 保守按疑似 rush。
        E7(O16 侦查断链修复,时机判据纯函数 production_plans.scout_verdict_timing):
        verdict 不再只看「情报有无」一锤定音 —— 区分「还没走到」和「尽力未送达」:
        探机还在路上 → 宽限到 230s;探机死/被 O4 提前撤回且非 rush → 补派一次
        (仅一次,防无限续命送死;rush 中不补派——走进狗群是白送,且 rush 响应包
        已在跑);硬底线仍无情报 → 才按「尽力未送达」保守 rush(=旧 unknown 行为)。
        评估完把 SCOUTING 农民撤回采矿(情报已用,别留在敌家白送,同 O4 精神)。
        只挂 carrier:tempest/stalker 是已验证基线,行为一行不动。"""
        if self._scout_verdict_done or self._flow.name != "carrier":
            return
        if self._flow.pivot is None:
            return
        intel = bool(self.ai.enemy_structures)
        scout = (
            self.ai.units.find_by_tag(self._pivot_scout_tag)
            if self._pivot_scout_tag is not None
            else None
        )
        en_route = scout is not None and scout.tag in (
            self.manager_mediator.get_unit_role_dict[UnitRole.SCOUTING]
        )
        # O97(o96 局1/2/4 实证):事件驱动早评 —— 情报到手且探机已抵敌家附近
        # 即评估,不等 170 定时(局2 探机 t=144.6 已看到 SPAWNINGPOOL,干等
        # 170 纯浪费 25s+;首波 155-195 到脸,这 25-40s 是防链的全部差距)。
        # 只挂 transition 流派;无情报/未抵达 → 走 170/230 老路径,语义不变。
        _early_eval = (
            self._flow.transition is not None
            and intel
            and scout is not None
            and scout.distance_to(self.ai.focused_enemy_start()) < 15
        )
        if _early_eval:
            action = "evaluate"
        else:
            action = scout_verdict_timing(
                intel=intel,
                scout_en_route=en_route,
                redispatched=self._pivot_redispatched,
                rush_active=self._rush_active,
                now=self.ai.time,
                verdict_at=self._SCOUT_VERDICT_AT,
                hard_deadline=self._SCOUT_HARD_DEADLINE,
            )
        # O98-①/O99-②:探机失联(死/被摘 role/派发失败)时,不等 170 定时 ——
        # t≈105 无情报且探机失联 → 立即补派一次(只一次)。
        # O99-②(o98 局5 实证):O98 的「单位没了才算死」漏两种失联 ——
        # 派发失败(tag=None)与探机活着但被 idle 清扫摘了 SCOUTING role。
        if action == "pending" and scout_early_redispatch_needed(
            has_transition=self._flow.transition is not None,
            intel=intel,
            scout_lost=self._scout_lost(),  # O99-②:三态失联(死/被摘role/派发失败)
            redispatched=self._pivot_redispatched,
            now=self.ai.time,
        ):
            action = "redispatch"
            self.ai._events.append(
                {
                    "t": round(self.ai.time, 1),
                    "msg": "O99:探机失联(死亡/被扫回/派发失败),不等170补派一次",
                }
            )
        if action in ("pending", "wait"):
            return
        if action == "redispatch":
            enemy_main = self.ai.focused_enemy_start()
            if w := self.ai.mediator.select_worker(target_position=enemy_main):
                self.ai.mediator.assign_role(tag=w.tag, role=UnitRole.SCOUTING)
                w.move(enemy_main)
                self._pivot_scout_tag = w.tag
                self._pivot_scout_route = []  # O36:补派走单点老逻辑,不带路线
                self.ai._events.append(
                    {
                        "t": round(self.ai.time, 1),
                        "msg": "E7:侦查断链(未送达),补派探机一次(O16)",
                    }
                )
            self._pivot_redispatched = True  # 没可选农民也只试这一次
            return
        if action == "fallback":
            self.ai._events.append(
                {
                    "t": round(self.ai.time, 1),
                    "msg": "E7:侦查未送达(尽力),按保守rush(O16)",
                }
            )
        # evaluate / fallback → 一局一次 latch,按 O9 三档评估
        self._scout_verdict_done = True
        military = sum(
            1 for s in self.ai.enemy_structures if s.type_id in self._MILITARY_STRUCTS
        )
        # P1:作战单位口径(is_combat_type)——排除 OVERLORD/OVERSEER 等侦查/运输,
        # 否则 Zerg Macro 常规运营(pool+overlord 铺开)在 ~170s 必 ≥6 误判 rush
        army = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
        )
        if _early_eval:
            # O97:早评用带基地数的判据 —— 敌单基地+出兵建筑(pool/兵营/gateway
            # ≥1)即 rush;敌已开二矿才 greedy(证据标准不降);回落老三档。
            verdict = early_scout_verdict(
                intel=intel,
                military_structs=military,
                early_army=army,
                enemy_townhalls=sum(
                    1 for s in self.ai.enemy_structures
                    if s.type_id in self._ENEMY_TOWNHALL_IDS
                ),
                # O100-③(o99 局2):hatch-first+pool 不开 greedy 绿灯
                enemy_is_zerg=(
                    getattr(getattr(self.ai, "enemy_race", None), "name", None)
                    == "Zerg"
                ),
            )
            self.ai._events.append(
                {
                    "t": round(self.ai.time, 1),
                    "msg": f"O97:情报到手即评(t<{self._SCOUT_VERDICT_AT:.0f}前),结论={verdict}",
                }
            )
        else:
            verdict = scout_verdict(
                intel=intel,
                military_structs=military,
                early_army=army,
            )
        self._verdict = verdict  # E8:存结论,combat 集结纪律(O17/O18)读它
        # E10:侦查判非 rush(greedy) → 策略 pivot 风暴主 C 压制(spawn 层分流,
        # 见 _pivot_tempest_mode);rush/unknown 不 pivot,维持现状逻辑
        if verdict == "greedy" and self._flow.name == "carrier":
            self.ai._events.append(
                {
                    "t": round(self.ai.time, 1),
                    "msg": "E10:侦查判非rush,风暴主C压制(成型后转航母)",
                }
            )
        if verdict != "greedy":
            self._rush_active = True
            self._rush_clear_since = None
        if verdict == "rush":
            # O107(o106 局1 实证):情报确认的 rush 也算「证实」—— 此前
            # _rush_confirmed 只在接触/rescout 设置,早评 rush 局(t≈81)里
            # O94-D 炮塔绕过/rush_defense_past_holding/O94-B 等全部
            # rush_confirmed 门要到接触(t≈154)才武装,白丢 70s 防链窗口
            self._rush_confirmed = True
            self._rush_confirmed_at = self.ai.time  # O150-②:接触时限台账
        for s in self.manager_mediator.get_units_from_role(role=UnitRole.SCOUTING):
            self.manager_mediator.assign_role(tag=s.tag, role=UnitRole.GATHERING)
            if self.ai.mineral_field:
                s.gather(self.ai.mineral_field.closest_to(s))

    # O71: 二次侦查时点(首判 t≈170 后,rush 兵营刚成型、敌兵未出门的窗口)
    # O133-①(o132 timing 1-4 尸检):250/330 看到兵时 timing 波已出门
    # (273-289 到脸)——提前到 195/260,波出门前读真实开局
    _RESCOUT_DISPATCH_AT: float = RESCOUT_DISPATCH_AT
    _RESCOUT_HARD_DEADLINE: float = RESCOUT_HARD_DEADLINE

    def _rescout(self) -> None:
        """O71(二次侦查):首判(t≈170)后 t=195 再派一个探机复核对面开局。

        首判时点 rush 兵营还没成型(3BB/3BG t=210-240 才完工,只能判 greedy),
        之后 6 分钟零情报 —— Terran Rush 两局实败(3→2→1→0 连锁、t=845 早夭)
        都是敌兵 t=500+ 到脸上才确认。二次侦查在敌兵出门前(O133-①:Zerg
        timing 波 ~250 成型、273-289 到脸,195 派出/260 硬截止)读
        真实开局:单基地+兵营类≥2+兵≥6(或兵≥10) → rush,提前启动
        防御包(叉+塔+守家,塔链=水晶25s+塔29s,早一秒都是命);对面开矿 → 维持贪。
        rush 旗标与 O9 同路(_update_rush_state 60s 无接触自动解除 —— 预警
        窗口本身就是价值:塔先落位,接触后响应包重新激活);rush_confirmed
        latch 置位后 _update_transition_state 下帧即进过渡形态(O133-①:
        防御链提前 60-80s 启动,不等接触)。
        判据纯函数 production_plans.rescout_verdict。只挂 carrier,一局一次。
        """
        if self._flow.name != "carrier" or self._flow.pivot is None:
            return
        if not self._scout_verdict_done:
            return  # 首判还没落地,不抢跑
        if self._rush_active:
            self._rescout_done = True  # rush 已确认,响应包在跑,不必复核
            return
        if not self._rescout_done:
            if self.ai.time < self._RESCOUT_DISPATCH_AT:
                return
            self._rescout_done = True
            enemy_main = self.ai.focused_enemy_start()
            if w := self.ai.mediator.select_worker(target_position=enemy_main):
                self.ai.mediator.assign_role(tag=w.tag, role=UnitRole.SCOUTING)
                w.move(enemy_main)
                self._rescout_tag = w.tag
                self.ai._events.append(
                    {"t": round(self.ai.time, 1), "msg": "O71:二次侦查派出(t=195,首判后复核)"}
                )
            return
        if self._rescout_verdict_done:
            return
        # 等探机到位(情报才是新鲜的);走不到/死了 → 硬底线按现有情报兜底
        scout = (
            self.ai.units.find_by_tag(self._rescout_tag)
            if self._rescout_tag is not None
            else None
        )
        arrived = (
            scout is not None
            and scout.distance_to(self.ai.focused_enemy_start()) < 15
        )
        if not arrived and self.ai.time < self._RESCOUT_HARD_DEADLINE:
            return
        self._rescout_verdict_done = True
        has_expo = (
            sum(
                1 for s in self.ai.enemy_structures
                if s.type_id in self._ENEMY_TOWNHALL_IDS
            )
            >= 2
        )
        military = sum(
            1 for s in self.ai.enemy_structures if s.type_id in self._MILITARY_STRUCTS
        )
        army = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
        )
        verdict = rescout_verdict(has_expo, military, army)
        self.ai._events.append(
            {
                "t": round(self.ai.time, 1),
                "msg": f"O71:二次侦查结论={verdict}"
                f"(开矿={has_expo},兵营={military},兵={army})",
            }
        )
        # O380-④(o379b 三局实证):Terran Rush 在 78.8s 仅凭一座
        # BARRACKS 被早评为 rush，但 260s 二判仍是 1 兵营/0 兵；真实
        # 首波 502-538s 才到。撤销 O92 地面应急形态与 full rush-lock，
        # 把 260-500s 的零接触窗还给探机、二矿和舰队科技。后续真波
        # 由 E9 threat response 接管；>360s 的接触不会重进 O92。
        if terran_false_rush_release(
            self._opp_race, verdict, military, army, self.ai.time
        ):
            self._verdict = "unknown"
            self._rush_active = False
            self._rush_clear_since = None
            self._rush_confirmed = False
            self._rush_confirmed_at = None
            self._transition_active = False
            self._transition_clear_since = None
            self._rush_hard_cleared = True
            self._rush_hard_cleared_at = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O380:Terran二判零兵,撤销rush/O92应急形态恢复运营",
            })
        # O279(A 方向):首波预警 —— 二判读到敌兵 ≥6(蟑螂群成型)且非 greedy
        # → 置 _wave_incoming:扩张钉点暂停(不往波路径送 Nexus 工人),
        # 死窗叉 cap 3→5(墙缝多两条命)。E9 接触(只剩 ~25s)不再等于
        # 首次知情 —— 预警把防御反应提前 40-60s。接触即解除(交还威胁响应)。
        if army >= 6 and verdict != "greedy" and not self._wave_incoming:
            self._wave_incoming = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O279:首波预警(敌兵{army}成型中,扩张暂停+叉增产)",
            })
        if verdict == "rush":
            self._rush_active = True
            self._rush_clear_since = None
            self._rush_confirmed = True  # O92:O71 情报确认的 rush 也算证实(过渡形态进入用)
            self._rush_confirmed_at = self.ai.time  # O150-②
            # O133-①:rush_confirmed latch → _update_transition_state 下帧
            # 进过渡形态(防御链提前 60-80s,不等 273-289 接触)
            # O82(n5i 0-5 实证回滚):不再持有 rush 预警 —— O72 的 600s 持有
            # 让 rush_active 贯穿 t=330-600 整段舰队管线窗,科技/经济全方位
            # 扭曲(后续 O75/O80c/O81 打补丁也救不回):n5i 五局全灭,
            # 对照无持有的第一轮 2-3(o67/o70b/o71 胜局全是 60s 自动解除、
            # 快速恢复正常运营,t=750-900 舰队 8-12 艘到位)。回到接触式
            # 检测的 60s 自动解除(预警的价值=提前 60s 的塔/叉,不是锁运营)。
            # O80(n5 系实证):分矿不可守,早撤离保农民 —— rush 波到达窗口
            # (~160s) < 分矿从零建防所需 (~200s+:2 晶+4 塔的建造+走位),
            # 塔永远少 2-3 座。判 rush 即刻把分矿农民拉回主矿(主基坡口塔阵
            # 是六局实跑唯一稳定守住的点),农民不死在半路 = 恢复的本钱。
            main_pos = self.ai.start_location
            if self.ai.mineral_field:
                main_min = self.ai.mineral_field.closest_to(main_pos)
                for w in self.ai.workers:
                    if w.position.distance_to(main_pos) > 30:
                        w.gather(main_min)
        elif verdict != "unknown":
            self._verdict = verdict  # 新鲜情报覆盖首判的 unknown(E8 集结纪律读)
        # 撤回侦查农民(情报已用,别留在敌家白送,同 O9/O4 精神)
        for s in self.manager_mediator.get_units_from_role(role=UnitRole.SCOUTING):
            self.manager_mediator.assign_role(tag=s.tag, role=UnitRole.GATHERING)
            if self.ai.mineral_field:
                s.gather(self.ai.mineral_field.closest_to(s))

    @property
    def verdict(self) -> str | None:
        """O9/E7 侦查结论(greedy/rush/unknown;未评估=None)。
        E8:combat_manager 的 C3a 集结纪律按它调阈值(rally_min_for_verdict)。
        非 carrier 流恒 None(不评估)→ 集结行为不变。"""
        return self._verdict

    @property
    def rush_active(self) -> bool:
        """rush 检测是否成立。combat 守家、O4 侦查农民撤回都读它。"""
        return self._rush_active

    @property
    def workers_per_gas_target(self) -> int:
        """O380-②:交给 main.py/ares Mining 的硬气矿目标。"""
        return 0 if self._gas_hard_stop_active else 3

    def _fleet_stall_watchdog(self, structures_dict: dict[UnitID, list[Unit]]) -> None:
        """O93-B3 + O110-①(o109 局2/局4 实证):舰队科技(SG/FB)建造停滞自救。

        O93 原版(o92 局2):FB 注册后建不出来没人管(落位静默 None / 工人
        死在路上 tracker 泄漏)。O110-① 修两个失效点(局4 实证:FB 买得起
        却 450s 没拍,watchdog 一次没火):
        a) 计时条件摘掉 can_afford —— 矿在造价上下振荡时计时器反复归零,
           「连续 45s 买得起」永不成立;停滞与否不该问银行(重试仍由
           can_afford 守,事件照发);
        b) 监视面扩到 SG(重建窗内)—— 局2 SG 落位停滞整局,O55 补电救
           不回(缺的不是电,是空闲 3x3 槽)。
        自救动作:① 清超龄 tracker 条目(O13 同构);② 主基换落位池
        (production=False,通用 3x3 槽)重试;③ 有其他就绪基地 → 那边
        也试一座(分矿槽位全新);④ 发事件(尸检可读)。45s 一轮,直到
        实体出现。过渡期 FB 故意冻结、非重建窗 SG 未到点 → 都不监视。
        """
        fb = UnitID.FLEETBEACON
        sg = UnitID.STARGATE
        fb_in_core = fb in self._flow.core_structure_ids()
        sg_ready = len([s for s in structures_dict[sg] if s.is_ready])
        _rebuild = self._flow.transition is not None and fleet_rebuild_window(
            self._fleet_transitioned, self._first_fleet_seen()
        )
        watch: list = []
        if fb_in_core and sg_ready and not self._transition_active:
            watch.append(fb)  # 过渡期 FB 是故意冻结,不算停滞
        if _rebuild and self._structure_present_or_pending(
            UnitID.CYBERNETICSCORE
        ):
            watch.append(sg)  # 重建窗内 SG 该在建/已有
        for sid in watch:
            if len(structures_dict[sid]) > 0:
                self._fleet_stall_since.pop(sid, None)
                continue
            since = self._fleet_stall_since.setdefault(sid, self.ai.time)
            stall_age = self.ai.time - since
            if not fb_stall_recovery_needed(True, 1, False, stall_age):
                continue
            self._fleet_stall_since[sid] = self.ai.time  # 每 45s 一轮
            self._fleet_stall_fired.add(sid)  # O115-③:停滞确认,科技预留解除
            # ① 清超龄 tracker 条目(O13 反卡死同构)
            purged = 0
            tracker = self.manager_mediator.get_building_tracker_dict
            for tag, info in list(tracker.items()):
                if info[TRACKER_ID] == sid and assimilator_attempt_stuck(
                    self.ai.time, info[TIME_ORDER_COMMENCED]
                ):
                    self.manager_mediator.get_building_counter[sid] -= 1
                    tracker.pop(tag)
                    purged += 1
            # ② 主基换落位池手动取证派工 + 贴槽水晶;③ 有其他就绪基地 → 分矿也试
            # O370-③a(o369a g2 实证):FB 落点收口 —— 主基重试强制
            # fb_safe_anchor 安全锚(原默认落位池),「分矿试建」旁路
            # 对 FB 禁用(g2 的 FB 498.2s 走旁路钉在全场唯一无塔分矿,
            # 534.4s 被 4 个地面单位 35s 拆掉);SG 保留旁路(分矿
            # 3x3 槽位全新,O110 原语义)。
            _retry = "no_money"
            if self.ai.can_afford(sid):
                _retry = self._dispatch_structure(
                    sid,
                    self.ai.start_location,
                    needs_power=True,
                    closest_to=(
                        self._fb_safe_anchor() if sid == fb else None
                    ),
                )
                # O373-①c(o372a g3 的 30 根水晶实证):贴槽水晶自救
                # 冷却 —— 同一基地 60s 内不重复钉,且钉后矿不得击穿
                # FB/塔专款下限 300(矿 ≥400 才钉;g3 水晶 8→30 根
                # ≈烧 2000 矿、塔反因 no_money 立不起实证)。
                _pyl_bk = (
                    round(self.ai.start_location.x),
                    round(self.ai.start_location.y),
                )
                if self.ai.can_afford(UnitID.PYLON) and pylon_rescue_pin_ok(
                    self._o373_pylon_pin_at.get(_pyl_bk, -9999.0),
                    self.ai.time,
                    self.ai.minerals,
                ):
                    # O113-①(o112 局2/局5 实证):贴最近的空闲 3x3 槽落水晶
                    # —— 簿记实锤「余20/总25,槽没占满,是带电槽为零」;
                    # 泛泛补水晶落点不覆盖空闲槽,自救空转两轮
                    _anchor = pick_slot_anchor(
                        self._free_3x3_slots_at(self.ai.start_location),
                        (self.ai.start_location.x, self.ai.start_location.y),
                    )
                    self._o373_pylon_pin_at[_pyl_bk] = self.ai.time
                    self.ai.register_behavior(
                        BuildStructure(
                            self.ai.start_location,
                            UnitID.PYLON,
                            closest_to=Point2(_anchor) if _anchor else None,
                        )
                    )
                if fb_rescue_expansion_bypass(sid.name):
                    for th in self.ai.townhalls.ready:
                        if th.position.distance_to(self.ai.start_location) > 5.0:
                            self.ai.register_behavior(
                                BuildStructure(th.position, sid, production=False)
                            )
                            break
            # O112-③/O114-①:细粒度簿记 —— 各基地 3x3 槽(带电空闲/空闲/总),
            # 下轮尸检据此区分「槽物理占满」vs「电力不覆盖」vs「预约泄漏」
            _slot_report = []
            for th in self.ai.townhalls.ready:
                _pw, _fr, _tot = self._slot_counts_at(
                    th.position, BuildingSize.THREE_BY_THREE
                )
                _slot_report.append(
                    (round(th.position.x), round(th.position.y), _pw, _fr, _tot)
                )
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O110:{sid.name}建造停滞>45s,自救"
                    f"(清tracker×{purged}+主基派工={_retry}+贴槽水晶+分矿试建)"
                    f" 槽位(基x,y,带电余,空闲余,总)={_slot_report}"
                ),
            })
            # O368-①b(o367 尸检):FB no_money 自救连击计数 —— 连续
            # ≥3 次开破产分支(暂停非必要支出,见 update 解除评估与
            # 升级/SG2/O337/O363 四处暂停闸);dispatched(钉下去了)
            # 即清零。o367a g1/g3 各 6-8 次循环到死的直接对策。
            # O369-①b(o368a g2 实证):改**累计**口径 —— 不再要求
            # 连续(g2 破产分支 526s 解除后 rush 常亮,连击被打断
            # 再也攒不到 3,FB 到死没落);清零只在 update 解除处
            # (FB 落成/threat/stall 释放)。
            if sid == fb:
                if _retry == "no_money":
                    self._fb_nomoney_streak += 1
                if fb_bankrupt_needed(self._fb_nomoney_streak) and (
                    not self._fb_bankrupt
                ):
                    self._fb_bankrupt = True
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O368:FB破产分支触发(no_money连击"
                            f"{self._fb_nomoney_streak}次,暂停升级/"
                            f"SG2/分矿塔/电池钉点)"
                        ),
                    })

    def _expansion_predefense(self) -> None:
        """O149-②/O151-②:Nexus 在途分矿防御预派 —— 塔 29s vs Nexus 71s,
        Nexus 落地瞬间已有 2 塔(+1 电池)。

        断点 1(O149):F2 per-base 循环只迭代「已落地」townhalls,分矿从
        Nexus 落地到塔链就绪裸奔 30-60s。
        断点 2(O151,o150 局2 实证):调用点挂在 F2 闸内,而 F2 整体被
        _expand_holding 按住(Nexus 在途即 holding)→ 唯一需要它的窗口里
        是死代码;已移出 F2(carrier 门)。Nexus 未开工(在途/等钱)不预派
        —— 400 还是 Nexus 基金;开工(71s)后再派,塔 29s 照样先完工。
        实现:tracker 在途 Nexus 目标点 → 先供电水晶 → 2 塔 → 1 电池
        (cyber 未就绪时 tech 闸自然等待)。在途计数含本帧新派,天然防重派。
        """
        tracker = self.manager_mediator.get_building_tracker_dict
        for info in list(tracker.values()):
            if info[TRACKER_ID] != UnitID.NEXUS or not info.get(TARGET):
                continue
            pos = Point2(info[TARGET])
            if pos.distance_to(self.ai.start_location) < 5.0:
                continue  # 主基重建不是扩张
            # O205:Nexus 落成前即预铺 2 炮+1 电池,但 Nexus 基金优先:
            # 仅当 Nexus 已开工,或矿足够同时付 Nexus+防御(含 buffer)才预派。
            # 避免塔先动导致 Nexus 永远开不了工。
            _nexus_started = any(
                s.type_id == UnitID.NEXUS and s.position.distance_to(pos) < 3.0
                for s in self.ai.structures
            )
            if not natural_predefense_allowed(
                _nexus_started,
                self.ai.minerals,
                self.ai.calculate_cost(UnitID.NEXUS).minerals,
            ):
                continue
            _pyl = (
                sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.PYLON
                    and s.position.distance_to(pos) < 9
                )
                + self._pending_near(UnitID.PYLON, pos, 9.0)
            )
            if _pyl == 0:
                self._dispatch_structure(
                    UnitID.PYLON, pos, closest_to=pos, needs_power=False
                )
                continue
            _can = (
                sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.PHOTONCANNON
                    and s.position.distance_to(pos) < 12
                )
                + self._pending_near(UnitID.PHOTONCANNON, pos, 12.0)
            )
            if _can < 2:
                # O288-①:塔贴电池(电池幸存/塔战损重建时塔阵不散)
                _canchor = self._cannon_anchor_near_battery(pos, pos)
                self._dispatch_structure(
                    UnitID.PHOTONCANNON, pos, closest_to=_canchor
                )
                continue
            _bat = (
                sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.SHIELDBATTERY
                    and s.position.distance_to(pos) < 12
                )
                + self._pending_near(UnitID.SHIELDBATTERY, pos, 12.0)
            )
            if _bat < 1:
                self._dispatch_structure(
                    UnitID.SHIELDBATTERY, pos, closest_to=pos
                )

    def _cannon_anchor_near_battery(self, base_pos, fallback):
        """O288-①(司令观察):塔贴着电池建 —— 电池奶射程(6)内的塔阵才是
        完整防线,塔散在电池奶不到的地方是废铁。基地 15 格内有就绪电池
        且其 6 格内尚无就绪塔 → 下一座塔锚到电池位;否则回落原锚点。"""
        for s in self.ai.structures.ready:
            if s.type_id != UnitID.SHIELDBATTERY:
                continue
            if s.position.distance_to(base_pos) > 15.0:
                continue
            if any(
                c.type_id == UnitID.PHOTONCANNON
                and c.position.distance_to(s.position) < 6.0
                for c in self.ai.structures.ready
            ):
                continue
            return s.position
        return fallback

    def _natural_forward_defense(self) -> None:
        """O278(司令观察②):分矿口防御先于 Nexus —— 波(305-320s)路径穿分矿,
        后建的塔永远晚于波(o262 裸 Nexus 被白拆;36 局检索分矿先拔 76%)。
        ZT + t≥250 + 主基就绪塔 ≥2 + 分矿点 35 格无敌 + 尚无分矿基地
        → 提前在分矿口锚点铺 水晶→2 塔→电池;配合二矿窗 280s(O278-②),
        二矿落在已设防的口子上,波到脸撞上的是塔阵不是建筑期 Nexus。
        与 _expansion_predefense(Nexus 在途才预派)互补:本函数管 Nexus 之前。"""
        if self._opp_race != "zerg" or self._ai_build != "timing":
            return
        if not self.ai.townhalls:
            return  # 基地全灭后 min() 空序列(o278a-g03 实证崩溃)
        if self.ai.time < 250.0 or self._cannons_ready_peak < 2:
            return
        if any(
            th.position.distance_to(self.ai.start_location) > 5.0
            for th in self.ai.townhalls
        ):
            return  # 已有分矿(含在建已落) → 交 F2/_expansion_predefense
        if self._zt_enemy_near_natural() > 0:
            return  # 波在踩点,不送建筑材料
        free = [
            el
            for el in self.ai.expansion_locations_list
            if not self.ai.townhalls.closer_than(5.0, el)
        ]
        if not free:
            return
        nat = min(
            free, key=lambda el: min(el.distance_to(th) for th in self.ai.townhalls)
        )
        _enemy = self.ai.focused_enemy_start()
        _anchor = base_defense_anchor(
            False, (nat.x, nat.y), (_enemy.x, _enemy.y), forward=4.0
        )
        _at = Point2(_anchor) if _anchor is not None else nat
        if (
            sum(
                1
                for s in self.ai.structures
                if s.type_id == UnitID.PYLON and s.position.distance_to(nat) < 9
            )
            + self._pending_near(UnitID.PYLON, nat, 9.0)
        ) == 0:
            self._dispatch_structure(
                UnitID.PYLON, nat, closest_to=_at, needs_power=False
            )
            return
        if (
            sum(
                1
                for s in self.ai.structures
                if s.type_id == UnitID.PHOTONCANNON
                and s.position.distance_to(_at) < 12
            )
            + self._pending_near(UnitID.PHOTONCANNON, _at, 12.0)
        ) < 2:
            # O288-①:塔贴电池(电池奶射程内的塔阵才是完整防线)
            _cat = self._cannon_anchor_near_battery(nat, _at)
            self._dispatch_structure(UnitID.PHOTONCANNON, nat, closest_to=_cat)
            return
        if (
            sum(
                1
                for s in self.ai.structures
                if s.type_id == UnitID.SHIELDBATTERY
                and s.position.distance_to(_at) < 12
            )
            + self._pending_near(UnitID.SHIELDBATTERY, _at, 12.0)
        ) < 1:
            self._dispatch_structure(UnitID.SHIELDBATTERY, nat, closest_to=_at)

    # O94-C 农民协防 role(E6 撤离=CONTROL_GROUP_ONE、B4 停气=TWO,均无框架消费者)
    _ESCORT_ROLE = UnitRole.CONTROL_GROUP_THREE
    # O101-X(o100 局1/3/5 实证):协防触发半径 25→40 —— 3-6 狗绕坡口塔直进
    # 矿线,25 格触发时狗已在咬农民(农民 12→5-6);40 格 ≈ 与 rush 接触
    # 检测同圈,协防在狗进矿线前 5-8s 就位
    _ESCORT_TRIGGER_RADIUS: float = 40.0

    def _rush_worker_escort(self) -> None:
        """O94-C(o93 局1/局2、o92 局1 首波速败实证):炮塔/叉子就绪前的物理空窗
        拉农民协防。

        物理账:rush 确认(t≈130)时狗已过半场,炮塔链(forge 33s+塔 29s+派工)
        最快 t≈205 出首座,首波 t≈195-201 到脸 —— 差 10-20s 只能用人顶。
        判据纯函数 rush_worker_escort_needed:敌地面进主基 25 格 ≥3 且主基
        无就绪炮塔且叉子 <2 → 在岗;炮塔就绪/叉子够/敌退 → 自动归队
        (自校正,无 latch)。只挂配了 transition 的流派(carrier)。
        实现同 E6/B4 停气:role 一切换脱离 Mining;建造中/司令接管的农民不动;
        在岗农民每帧补 attack 保持不闲置(_handle_idle_workers 不豁免本 role)。
        O96(o95 局2/局5 实证)修正:数量随威胁伸缩(escort_worker_count)。
        O104-①(o103 局1/3/4/5 实证):「攻击最近敌」证伪,改双姿态 ——
        有就绪塔 → 塔下作战(attack 塔位);无塔 → mineral-walk 穿矿拖延
        (不接敌,甩包围;其余农民照采不接管)。归队门槛 1 塔→2 塔
        (1 塔就放人回矿线 = 狗继续咬采矿农民)。"""
        if self._flow.transition is None:
            return
        home = self.ai.start_location
        enemies_near = [
            u for u in self.ai.enemy_units
            if not u.is_structure and not u.is_flying and is_combat_type(u.type_id)
            and u.position.distance_to(home) < self._ESCORT_TRIGGER_RADIUS
        ]
        enemy_near = len(enemies_near)
        cannons_ready = sum(
            1 for s in self.ai.structures.ready
            if s.type_id == UnitID.PHOTONCANNON
            and s.position.distance_to(home) < 25
        )
        zealots = self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
        # O299-②(o298b game_03 实证):164s 1-2 狗进矿线时 min_enemy=3 不触发,
        # 无人应答 → 狗群 234s 滚到 4+ 才协防,249s 农民 24→7 崩盘。
        # ZT 首波窗触发收到 2(协防池 O130 采矿底线不变,过度拉人自有 cap)。
        need = rush_worker_escort_needed(
            enemy_near, cannons_ready, zealots,
            min_enemy=(
                2
                if (self._opp_race == "zerg" and self._ai_build == "timing")
                else 3
            ),
            # O309-②:白送上界(同 O306-③口径),超线不拉,留经济火种
            # O310-②(o309a game_01/02/05 实证):0 塔时白送线 14→8 ——
            # 敌 8-9 地面塔未就绪照拉 ×6,10s 骤减 4-6,纯喂。
            # O314-③(o313b game_03 实证):塔口径 6→4 —— 敌 20 塔 1 时
            # 线 20 恰好不触发,×6 协防两轮农 20→11;O94 矿线协防
            # 比 O256 塔下协防弱(无塔罩),线应更紧:塔1→18、塔2→22。
            hopeless=worker_last_stand_hopeless(
                enemy_near, cannons_ready,
                hopeless_base=(8 if cannons_ready == 0 else 14),
                hopeless_per_cannon=4,
            ),
        )
        # O136-③:坡口墙模式未封口 + 敌地面近家 ≥2 → 协防去墙缝肉身填缝
        # (墙建筑完工前的空窗 = 速骰局死刑窗;封口/敌退自动归队)
        _wall_plug = wall_escort_needed(
            self._wall_gap_point is not None, self._wall_sealed, enemy_near
        )
        if not need and not _wall_plug:
            if self._escort_tags:
                alive = {w.tag: w for w in self.ai.workers}
                for tag in list(self._escort_tags):
                    self.manager_mediator.assign_role(tag=tag, role=UnitRole.GATHERING)
                    w = alive.get(tag)
                    if w is not None and self.ai.mineral_field:
                        w.gather(self.ai.mineral_field.closest_to(w))
                    self._escort_tags.discard(tag)
                self._escort_targets.clear()  # O104-①:mineral-walk 簿记随归队清
                if self._escort_active:
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": "O94:炮塔/叉子就位或敌退,协防农民回采",
                    })
                self._escort_active = False
            return
        # 需要在岗:补足 escort_worker_count(只拉 GATHERING;建造链/司令接管的不动)
        # O130-③/O166: 保留采矿底线动态 = max(4, 农民//2)，cap 压到 6。
        # 避免 Power 中后期反复扰家时把经济拉崩(局1 从 21 农崩到 8 农)。
        # O364-⑤b(o363a g2 实证):cap 6→3(escort_hard_cap)—— 首波
        # 杀农 15(23→8)其中 6 个是协防拉出塔/电池射程送死的;协防
        # 是拖延(塔下作战/穿矿甩包围)不是决战,3 农塔下足够。
        _keep_mining = max(4, len(self.ai.workers) // 2)
        want = escort_hard_cap(
            enemy_near, len(self.ai.workers),
            keep_mining=_keep_mining,
        )
        alive = {w.tag for w in self.ai.workers}
        self._escort_tags &= alive
        gathering = self.manager_mediator.get_unit_role_dict.get(
            UnitRole.GATHERING, set()
        )
        # O105-②(o104 局3 实证):rush 期停气(B4③-a,6 个气矿农民摘出
        # GATHERING)+建造链+侦查把候选池抽干 → 协防只拉出 1 人(敌12地面
        # 进主基)。停气农民本就已离矿,是天然协防候选;归队回 GATHERING 后
        # Mining 按原记账自动派回气矿,台账无冲突。
        gathering = gathering | self.manager_mediator.get_unit_role_dict.get(
            self._GAS_STOP_ROLE, set()
        )
        player_ctrl = getattr(self.ai, "_player_ctrl", {})
        tracker = self.manager_mediator.get_building_tracker_dict
        for w in self.ai.workers:
            if len(self._escort_tags) >= want:
                break
            if (
                w.tag in gathering
                and w.tag not in player_ctrl
                and w.tag not in tracker
            ):
                self.manager_mediator.assign_role(tag=w.tag, role=self._ESCORT_ROLE)
                self._escort_tags.add(w.tag)
        if not self._escort_tags:
            return
        # O136-③:堵缝优先于塔下/穿矿 —— 墙未封口时协防 attack 到缝点,
        # 肉身物理封堵(接触即战;封口后判据翻假,下帧归队回采)
        if _wall_plug and self._wall_gap_point is not None:
            for w in self.ai.workers:
                if w.tag in self._escort_tags:
                    w.attack(self._wall_gap_point)
            return
        # O104-①(o103 局1/3/4/5 实证):「攻击最近敌」范式证伪 —— 协防 ×5
        # 主动 charge,赢战斗也输经济(农民 13→4)。改双姿态:
        # 有就绪塔 → 塔下作战(attack 塔位,敌进塔程被塔+农民双打);
        # 无塔 → mineral-walk(穿矿往返甩包围,不接敌,纯拖时间等塔/叉)。
        stance = escort_stance(
            cannons_ready,
            # O127-③:有塔在建 → 协防回撤守建造点(29s 建造窗=新的死亡窗)
            cannon_pending=bool(
                [
                    s
                    for s in self.ai.structures
                    if s.type_id == UnitID.PHOTONCANNON and not s.is_ready
                ]
            ),
        )
        if stance == "tower":
            self._escort_targets.clear()
            # O364-⑤b(o363a g2 实证):作战锚 = 最近的塔或电池(电池
            # 射程=奶程,同教义)—— 协防只在塔/电池射程内作战;旧
            # 「无塔锚 → attack 最近敌」把农民拉出射程送死(g2 协防
            # 6 农全灭实证),锚缺失退回坡口集结点(不接敌)。
            _anchor = min(
                (
                    s for s in self.ai.structures  # O127-③:含在建(守建造点)
                    if s.type_id in (UnitID.PHOTONCANNON, UnitID.SHIELDBATTERY)
                ),
                key=lambda s: s.position.distance_to(home),
                default=None,
            )
            if _anchor is not None:
                point = _anchor.position
            else:
                ramp = self.ai.main_base_ramp
                point = Point2(defensive_rally_point(
                    (ramp.top_center.x, ramp.top_center.y),
                    (ramp.bottom_center.x, ramp.bottom_center.y),
                ))
            for w in self.ai.workers:
                if w.tag in self._escort_tags:
                    w.attack(point)
        else:
            patches = self.ai.mineral_field.closer_than(11, home)
            for w in self.ai.workers:
                if w.tag not in self._escort_tags:
                    continue
                if not patches:
                    # 矿线取不到 → 回退坡口蹲点(不动比送强)
                    ramp = self.ai.main_base_ramp
                    w.move(Point2(defensive_rally_point(
                        (ramp.top_center.x, ramp.top_center.y),
                        (ramp.bottom_center.x, ramp.bottom_center.y),
                    )))
                    continue
                tgt = self._escort_targets.get(w.tag)
                if tgt is None or w.distance_to(tgt) < 2.5:
                    # O118-③(o117 局1 实证):目标 = 离最近威胁最远的矿簇
                    # (穿矿背狗侧走位);旧版「离自己最远」会径直穿狗群,
                    # 协防 30s 死 10
                    _threat = min(
                        enemies_near,
                        key=lambda u: u.position.distance_to(w.position),
                    )
                    _p = pick_walk_patch(
                        [(m.position.x, m.position.y) for m in patches],
                        (_threat.position.x, _threat.position.y),
                    )
                    if _p is None:
                        continue
                    tgt = Point2(_p)
                    self._escort_targets[w.tag] = tgt
                    w.move(tgt)
        if not self._escort_active:
            self._escort_active = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O94:首波农民协防×{len(self._escort_tags)}"
                    f"(炮塔未就绪,顶窗口;敌{enemy_near}地面进主基)"
                ),
            })

    def _rush_gateway_boost(self) -> None:
        """E3d: rush 期间敌可见兵力超过在场叉子数时追加 gateway(封顶 2)。
        单 gateway ~28s 一叉是实证瓶颈——叉子永远分批到场被围殴(在场恒 1)。
        O323-①(o322b game_04 实证):口袋攒钱期(ZT)兵营链冻结 —— GW2/3
        各 150 矿在 270-440s 把 Nexus 基金磨穿;rush 保命例外。"""
        if (
            self._zt_pocket_expand_active()
            and not self._rush_active
            and self._opp_race == "zerg"
            and self._ai_build == "timing"
        ):
            return
        pv = self._flow.pivot
        # P1:作战单位口径(is_combat_type),排除侦查/运输(见 _evaluate_scout_intel)
        enemy_army = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
        )
        have = (
            len(self.manager_mediator.get_own_structures_dict[UnitID.GATEWAY])
            + len(self.manager_mediator.get_own_structures_dict[UnitID.WARPGATE])
            + self.manager_mediator.get_building_counter[UnitID.GATEWAY]
        )
        # O94-B:forge 实体落地前缓建追加兵营 —— 第二兵营的叉子 t≈215 才出场,
        # 赶不上首波(t≈200);炮塔链(forge 33s+塔 29s)是唯一能赶上的防线,
        # 兵营的 150 矿先给 forge(o93 局1:兵营抢钱,forge 拖 30s,0 炮塔速败)。
        # O102-①(o101 局3/4/5 实证):只拦 GW2/GW3 —— GW1 与 forge 并行双开
        # (各 150,t≈110 前),GW1 t≈110 完工 → 首叉 ~140-155 正好进首波守窗;
        # 塔先排序管 GW1 的局(o101)首叉 195+,完美错过
        if rush_defers_second_gateway(
            self._rush_confirmed,
            self._flow.transition is not None,
            bool(self.manager_mediator.get_own_structures_dict[UnitID.FORGE]),
            have,
        ):
            return
        # O98-③b(o97 局2 实证):过渡期兵营直补到 cap —— 不等敌兵对比(首波后
        # 敌可见=0 判据停)、不等 rush 解除(extra_production 被 rush 分支挡)。
        # 局2 GW2 拖到 t=301,二波(30 supply)只有 8 叉;产能=过渡形态命根。
        # O99-①(o98 局3/4 实证):但必须先有 2 塔(已有+在建)——③b 的直补把
        # 塔链饿死(局3:兵营×3 吃光矿,300s 零塔)。资金顺序:塔 2 → 兵营 cap。
        # O126-①(o125 局1 实证):GW2+ 必须等首叉在产/出场 —— 局1 GW2 在
        # GW1 完工前 10s 抢走 150,首叉 163→178
        tr = self._flow.transition
        # O208:Zerg Timing 混编地面需要 2 兵营产能；Rush 保持 flows.yml 的 1。
        _timing_gateway_cap = tr.gateway_cap if tr is not None else 0
        if (
            self._transition_active
            and self._opp_race in ("zerg", "terran")
            and self._ai_build == "timing"
        ):
            _timing_gateway_cap = 2
        # O315(B 案,司令 2026-08-17 拍板):ZT 防守总量 —— presumed/unknown
        # 防御窗同样双兵营。O249b 禁 transition 后 ZT 恒单兵营(~28s/叉,
        # 300s 仅 4-5 叉 = 我 8-10 supply 的天花板,o314d game_03/04 实证);
        # 双兵营交错 ~14s/叉,300s 可达 7-8 叉(配塔 3+电池 2 接 20 波)。
        _zt_defense_window = (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and (
                self._presumed_rush
                or self._rush_confirmed
                or self._floor_unknown_zt
            )
        )
        if _zt_defense_window:
            _timing_gateway_cap = 2
        if (
            tr is not None
            and not self._sprint_active  # O129:冲刺期兵营链由手动防链独管
            and transition_needs_gateways(
                self._transition_active or _zt_defense_window,
                have,
                _timing_gateway_cap,
            )
            and not gateway_chain_after_first_zealot(
                have,
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
                > 0
                or cy_unit_pending(self.ai, UnitID.ZEALOT),
            )
            # O128-①(数据终裁顺序):forge 未拍 → GW1 也让位(③b 不过
            # forge 顺序闸,o127 局2:GW1 在 t=122 抢走 forge 的 150)
            and not forge_before_first_gateway(
                self._defense_urgent,
                self._structure_present_or_pending(UnitID.FORGE),
                # O308-①:Zerg Timing 豁免(GW1 先拍,首叉 ~180s)
                self._opp_race == "zerg" and self._ai_build == "timing",
            )
            # O112-①:GW3+ 在主基 3x3 余量 <2 时让位科技槽(给 cyber/SG/FB
            # 留位)—— rush 局主基铺满塔是必然,不能等舰队期才发现没地方放
            # O133-②:timing 冲刺期不让位(GW3 的叉 > 科技槽,波 273-289 到脸)
            and not (
                gateway_yields_tech_slots(have, self._main_free_3x3())
                and not self._timing_sprint
            )
            and transition_gateway_allowed(
                have,
                # O132-③:峰值口径 —— 塔被拆不再反锁 GW2+(o131 timing 局1)
                self._cannons_peak,
                # O316-③(o315b game_01 实证):ZT 防御窗塔门 2→1 —— 首塔
                # 281s 才落时 2 塔门把 GW2 锁到 350s+,叉产能翻倍完美
                # 错过 280-310s 波;塔量由 O313-① 波窗地板 3 独立保护,
                # 不靠本闸省矿(O99-① 的「塔链饿死」场景已被地板覆盖)。
                min_cannons=(1 if _zt_defense_window else 2),
            )
            and self.ai.can_afford(UnitID.GATEWAY)
            # O197:星门已就绪但 FleetBeacon 还没影时,不再追加兵营,
            # 把 150 矿留给 FB(300/200),避免 transition 期兵营链把舰队转型资金永远吃光。
            and not self._fb_ready_to_build()
        ):
            self.ai.register_behavior(
                BuildStructure(self.ai.start_location, UnitID.GATEWAY)
            )
            return
        # O197:同 transition 块,FB 已可建时优先保 FB 资金,不再应急追加 gateway。
        _rush_gw_needed = (
            rush_needs_gateway(
                rush_active=self._rush_active,
                rush_zealots=pv.rush_zealots if pv else 0,
                enemy_army=enemy_army,
                zealots=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.ZEALOT
                ),
                gateways_have=have,
            )
            and self.ai.can_afford(UnitID.GATEWAY)
            and not self._fb_ready_to_build()
        )
        if _rush_gw_needed:
            if terran_timing_gateway_capped(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                gateways=have,
            ):
                return
            # O107(o106 局1 实证):E3d 老路在过渡期也走塔先闸 —— 局1 GW1
            # 就绪瞬间此路不过闸抢建 GW2(150),首叉 156→182;③b 直补块
            # 有闸、此路没有,补同一只(transition_gateway_allowed 对
            # GW1 天然放行,非过渡期此判据不生效)
            if self._transition_active and not transition_gateway_allowed(
                have,
                # O132-③:峰值口径(同 ③b)
                self._cannons_peak,
            ):
                return
            self.ai.register_behavior(
                BuildStructure(self.ai.start_location, UnitID.GATEWAY)
            )

    def _update_rush_state(self) -> None:
        """pivot·rush 检测与解除。判据(2026-07 初版):
        ≥2 敌作战单位压到家 40 格内(沿用 F2) 或 4 分钟前敌可见兵力 ≥6(兵力异常=快攻)。
        成立后:连出叉子顶(见 _effective_spawn) + F2 铺塔 + 全军守家(combat 读 _rush_active)
        + B4 防守三角(折跃落点 _rush_spawn_target、应激经济 _rush_economy_response);
        40 格内无敌 60 秒后自动解除,恢复正常生产/进攻。"""
        if self._flow.pivot is None:
            return
        home = self.ai.start_location
        # P1:作战单位口径(is_combat_type)——排除 OVERLORD/OVERSEER 侦查/运输;
        # 旧口径「非工人即算兵」让 Zerg Macro 的 overlord 铺开每局误触发
        # early_swarm(E10-macro 五局 169s 全误中,O4 误撤侦查农民)。
        # O207:Zerg Timing 是中局波次而非 all-in，降低 rush latch 敏感度并
        # 缩短自动解除时间，避免波间隙被 60s 锁死导致开不出二矿。
        _near_threshold = 2
        _clear_timeout = 60.0
        if self._opp_race == "zerg" and self._ai_build == "timing":
            _near_threshold = 3
            _clear_timeout = 25.0
        near = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
            and u.position.distance_to(home) < 40
        )
        early_swarm = (
            self.ai.time < 240
            and sum(1 for u in self.ai.enemy_units
                    if not u.is_structure and is_combat_type(u.type_id)) >= 6
        )
        # O380-①(o379a 经济死锁):full rush-lock 不再等「实际舰队≥3」
        # 才解除。塔/地面防御评分达标即把经济交还正常运营；评分口径
        # 若失效，低于 40 农且确认窗已持续 180s 走硬时间盒。先于接触
        # 分支求值，敌仍在家门口时也能把守家职责交给 E9 threat，而非
        # 继续冻结探机/扩张/舰队链。60s deadzone 防下一帧立刻重锁。
        if (
            self._rush_active
            and rush_economy_release(
                defense_score=self._defense_score(),
                workers=self.ai.supply_workers,
                now=self.ai.time,
                confirmed_at=self._rush_confirmed_at,
            )
        ):
            _score = self._defense_score()
            self._rush_active = False
            self._rush_clear_since = None
            self._rush_hold_until = None
            self._rush_hard_cleared = True
            self._rush_hard_cleared_at = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O380:防御站稳/时间盒解除rush经济锁"
                    f"(评分{_score:.0f},农{self.ai.supply_workers})"
                ),
            })
        # O154-②:greedy 判决(侦查确认运营)后接触不置 rush latch ——
        # 小股骚扰/中期推进波由 E9 威胁包处理(塔+守家,不动科技链);
        # greedy 局置 latch = 过渡误入 + 农民/科技被接触语义反复掐(o153 局1)
        if (near >= _near_threshold or early_swarm) and rush_contact_arms(self._verdict):
            # O205:硬解 rush 后 60s 死区 —— 期间不因敌兵重新进入 full rush-lock,
            # 让经济/扩张/FB 不再被反复掐死;E9 threat 仍正常响应塔/兵。
            if rush_deadzone_active(
                self._rush_hard_cleared_at, self.ai.time, deadzone=60.0
            ):
                return
            self._rush_active = True
            self._rush_clear_since = None
            self._rush_hold_until = None  # O72:接触了,预警持有使命完成,走正常解除
            self._rush_confirmed = True  # O92:接触/早群证实 rush(过渡形态进入判据用)
            if self._rush_confirmed_at is None:
                self._rush_confirmed_at = self.ai.time  # O150-②:首次证实时刻
            return
        if self._rush_active:
            # O72(n5 三连败实证):O71 情报确认的 rush 预警,敌未出门前
            # (持有上限内)不做 60s 自动解除 —— 否则 t=330 判 rush、t≈390
            # 旗标过期,防御包只建一半(接触时 2-3 塔被 15-18 枪兵淹没)。
            if (
                self._rush_hold_until is not None
                and self.ai.time < self._rush_hold_until
            ):
                return
            if self._rush_clear_since is None:
                self._rush_clear_since = self.ai.time
            elif self.ai.time - self._rush_clear_since > _clear_timeout:
                self._rush_active = False
                self._rush_clear_since = None

    def _update_threat_state(self) -> None:
        """E9 中局威胁检测与解除(只挂 carrier,判据纯函数
        production_plans.threat_response_active)。

        macro-fix1 五局实证:威胁响应原来只覆盖早期 rush,Macro AI 的中局一波
        (t≈520-560 敌 15-25 作战单位到脸)bot 毫无反应——继续开矿/憋航母/
        塔被限流压着,常备军 ≈6 叉对敌 20+,基地连丢。激活效果(update 各处):
        塔目标=ec.max(覆盖 cannon_target_capped 限流)、save_up 不截地面防御
        兵种、暂停开新矿。rush 六连动优先级更高(threat 与 rush 同时激活时
        各效果按 rush 走,不叠加)。状态每帧更新,激活/解除各记一次事件。"""
        if self._flow.name != "carrier":
            return
        own = self.ai.supply_used - self.ai.supply_workers
        enemy = self._visible_enemy_army_supply()
        was = self._threat_active
        self._threat_active = threat_response_active(enemy, own, was)
        if self._threat_active == was:
            return
        msg = (
            f"E9:敌压境威胁响应(敌可见{enemy:.0f}supply vs 我{own:.0f})"
            if self._threat_active
            else "E9:威胁解除,恢复运营"
        )
        self.ai._events.append({"t": round(self.ai.time, 1), "msg": msg})
        # O322-③(o321b game_01 实证):threat 激活瞬间撤销未开工 Nexus 钉点 ——
        # 波在脸时钉点工往分矿走 = 农民+资金窗双捐(game_01:490s 落成、
        # 498s 波到、506s 分矿失守;O313-③ 只拦新钉,存量钉没人管)。
        # 钉点语义本就是「驻点等钱」(未付款),撤销零成本,波后重评。
        # O333-①(o332 双 lane 实证):首扩(townhalls==1)豁免 —— O328 口袋
        # 选址后首扩不在波路径上(波打主基),且 O329 速开钉点 104s 后
        # 驻点等钱必然横跨 257-320s 波窗,逢波就撤 = 首扩循环撤销
        # 整局开不出(game_01 单基地到死);O322 原实证是口袋选址前的
        # natural 沿波路径局,场景已覆盖。3 矿+ 钉点撤销语义不变。
        if (
            self._threat_active
            and self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self.ai.townhalls.amount >= 2
        ):
            _tracker = self.manager_mediator.get_building_tracker_dict
            _cancelled = 0
            for _tag, _info in list(_tracker.items()):
                if _info[TRACKER_ID] == UnitID.NEXUS:
                    self.manager_mediator.get_building_counter[UnitID.NEXUS] -= 1
                    _tracker.pop(_tag)
                    _cancelled += 1
            if _cancelled:
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O322:威胁激活,撤销{_cancelled}个未开工Nexus钉点",
                })

    def _update_transition_state(self) -> None:
        """O92 过渡形态状态机(只挂配了 transition 的流派,现仅 carrier)。

        进入(latch 一次):transition_should_enter —— verdict == "rush"(O9 首判
        情报确认)或 rush 已证实(_rush_confirmed:接触式检测/O71 二次侦查)。
        unknown(侦查尽力未送达)不进入 —— 它的 60s 响应包照跑,但冻星门的大
        承诺不押未确认情报;greedy/未接触 → 永远不进(Macro/Air 对阵零变化)。
        激活期间(update 各处接入):spawn 换 ground_spawn(_effective_spawn)、
        科技链冻结 STARGATE/FLEETBEACON(_build_flow_structures)、追加产能改
        GATEWAY ≤gateway_cap(_build_extra_production/_spend_bank)、save_up/
        pre_fleet 随配方早退自然挂起。塔防/开矿/rush 六连动/E6/E9 不动。
        退出(latch 不回头):fleet_transition_ready —— time ≥ fleet_at 且家
        (start_location)40 格内无敌作战单位持续 30s;到点威胁未清 → 保持过渡
        直到清(防"转舰队瞬间被波次打死")。退出后科技链/配比/憋气自动恢复
        (所有接入点都吃 _transition_active,旗标一落全恢复)。"""
        tr = self._flow.transition
        if tr is None or self._fleet_transitioned:
            return
        if not self._transition_active:
            # O150-①②:单程化(fleet_transitioned 判据层硬关断)+ 接触时限
            # (>360s 的接触是推进波不是 rush,verdict=rush 情报确认不受限)
            # O249b(o249-lane game_01 实证):O248 只去掉开局强制,接触/verdict
            # 仍会在 ~300s 触发 transition → 直爬舰队路线被 ground_spawn 截胡;
            # Zerg Timing 禁止进入 transition(Rush 保留)。
            if self._opp_race == "zerg" and self._ai_build == "timing":
                return
            if transition_should_enter(
                self._verdict,
                self._rush_confirmed,
                fleet_transitioned=self._fleet_transitioned,
                rush_confirmed_at=self._rush_confirmed_at,
            ):
                self._transition_active = True
                self._transition_clear_since = None
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O92:过渡形态(叉/追猎),推迟星门"
                        f"(verdict={self._verdict},接触证实={self._rush_confirmed})"
                    ),
                })
            return
        home = self.ai.start_location
        enemy_near = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
            and u.position.distance_to(home) < 40
        )
        if enemy_near:
            self._transition_clear_since = None
            if enemy_near >= 3:
                self._saw_wave = True  # O122-②:首波见闻(扩张相位判据用)
        elif self._transition_clear_since is None:
            self._transition_clear_since = self.ai.time
        # O185:Zerg Rush 把舰队退出点从 320 提到 500,让地面多守/多推。
        # O192-②(o191-vh-zerg-timing game_01 实证):Timing 局拖到 500 才转舰队,
        # 舰队成型过晚被滚雪球;仅 Rush 保持 500,Timing 走 flow.fleet_at(320)。
        # O193-③(o192-vh-zerg-rush game_01 实证):500 仍太晚,单矿地面被滚雪球,
        # 提前到 450 给舰队更多成型窗口,strong_exit 评分门兜底防早退。
        # O201(o200-vh-zerg-rush 3-7 实证):450 仍太晚,Lane1 失败局 transition 期
        # 纯地面硬顶 7-8 分钟,单矿经济被滚雪球;再降到 360,让 fleet 更早成型。
        # O204(o203-vh-zerg-rush 1-9 实证):360 仍导致 Carrier 首次出现 972-1146s,
        # 再降到 280,并同步放宽 strong_exit/exit_allowed 门,让 fleet 在 6-7 分钟成型。
        # O208/O209:Zerg Timing 强制进 transition。O208 用 380s 偏保守，
        # Paladino 多局 FleetBeacon 拖到 550s+ 甚至不建，舰队成型过晚被滚雪球。
        # O209 把 timing fleet_at 降到 340s（更接近 flows.yml 的 320），并同步
        # 放宽退出阈值，让 transition 在 6 分钟左右退出、FleetBeacon 尽早落成。
        # O216:flows.yml fleet_at 已降到 280,Timing 同步降到 280,避免 ground_spawn
        # 把资源永远锁在地面部队里,加速舰队转型。
        _is_zerg_rush = self._opp_race == "zerg" and self._ai_build == "rush"
        _is_zerg_timing = self._opp_race == "zerg" and self._ai_build == "timing"
        _fleet_at = tr.fleet_at
        if _is_zerg_rush or _is_zerg_timing:
            _fleet_at = max(_fleet_at, 280.0)
        # O100-②(o99 局1/局5 实证):完全清净 30s 对持续骚扰局永假 —— 加
        # 放宽通道:t≥fleet_at 且防御达标(地面×2+就绪塔×3+就绪电池×2 ≥25)
        # 且领先敌可见 supply 10+ → 也退;敌波到脸(28-45 supply)不放行,
        # 防「带波转舰队瞬间被打死」。时间闸保留(不到 fleet_at 两路都不退)。
        # O209:Timing 阈值进一步放宽，匹配 340s fleet_at。
        if _is_zerg_rush:
            _min_defense, _clear_needed = 20.0, 20.0
        elif _is_zerg_timing:
            _min_defense, _clear_needed = 18.0, 20.0
        else:
            _min_defense, _clear_needed = 25.0, 30.0
        _defense_score = self._defense_score()
        _strong_exit = (
            self.ai.time >= _fleet_at
            and fleet_transition_strong_exit(
                _defense_score,
                # O102-③:敌情口径从全图可见 supply 改家 40 格(is_combat_type
                # 口径,顺带排除 overlord —— _visible_enemy_army_supply 把
                # 王虫也算 supply,远图残兵/王虫不该挡退出门)
                sum(
                    self.ai.calculate_supply_cost(u.type_id)
                    for u in self.ai.enemy_units
                    if not u.is_structure and is_combat_type(u.type_id)
                    and u.position.distance_to(home) < 40
                ),
                # O110-②:清净深度 ≥30s —— strong 通道只落在波间隙深位
                # (o108 局2/局4:score 一够就放 = 波前 40s 退出,撞上 440 波)
                # O204:Zerg Rush 骚扰密度高,30s 太奢侈,降到 20s。
                clear_for=(
                    self.ai.time - self._transition_clear_since
                    if self._transition_clear_since is not None
                    else 0.0
                ),
                min_defense=_min_defense,
                clear_needed=_clear_needed,
            )
        )
        # O119-①③(o118 局5 实证):退出加经济+地面前提 —— 单矿 12-14 农
        # 退出 = 死亡判决(440+ 波次前产出物理不够)
        # O132-①(o131 系列尸检):经济门三选一(bases≥2 / 地面≥20 / 防御
        # 评分≥35),死线 600→540 —— bases≥2 门上线后 0 胜(单矿局永远
        # 等不到二矿);地面 ≥14 supply(≈7 叉)与 SG 前提不变
        # O143(o142 双系列 0-10):评分 ≥25 直接放行 —— 叠加门在评分门上
        # 是死锁放大器(o129 局5 评分 41 清净 60s+ 不退被一波清零)
        # O201(o200-vh-zerg-rush 3-7 实证):Rush 局地面门槛 14 supply 太高,
        # 单矿经济养不起,舰队永远解不了冻;降到 10 supply,deadline 延到 480s。
        # O204(o203 实证):Rush 局地面门槛 10 仍太高,评分门 25 偏严;
        # 降到 6 supply,评分门降到 20,让 transition 更早退出转舰队。
        # O209:Timing 阈值进一步放宽，匹配 340s fleet_at，避免 ground_spawn
        # 把资源永远锁在地面部队里。
        if _is_zerg_rush:
            _exit_min_ground, _exit_deadline, _exit_strong_score = 6.0, 480.0, 20.0
        elif _is_zerg_timing:
            _exit_min_ground, _exit_deadline, _exit_strong_score = 8.0, 480.0, 18.0
        else:
            _exit_min_ground, _exit_deadline, _exit_strong_score = 14.0, 540.0, 25.0
        _exit_allowed = fleet_exit_allowed(
            bases=self.ai.townhalls.amount,
            ground_supply=2.0
            * (
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
                + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.STALKER)
            ),
            now=self.ai.time,
            defense_score=_defense_score,
            # O121-③:SG 未拍就退出 = 空窗 +60s(配套过渡期达标解冻)
            # O140-①:评分 ≥35 豁免 SG 前提 —— o139 局2 死锁:SG 解冻
            # (评分≥25)虽已亮但单矿矿恒 25-75,SG 150 永攒不出;「SG 已拍
            # 才准退、SG 要退了才有钱拍」循环,543 波穿防死 575
            sg_present_or_pending=self._structure_present_or_pending(
                UnitID.STARGATE
            ),
            min_ground=_exit_min_ground,
            deadline=_exit_deadline,
            strong_exit_score=_exit_strong_score,
        )
        if _exit_allowed and (
            fleet_transition_ready(
                self.ai.time, _fleet_at, enemy_near, self._transition_clear_since
            )
            or _strong_exit
        ):
            self._transition_active = False
            self._fleet_transitioned = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    "O92:威胁清除,转舰队(解冻星门/舰队航标)"
                    if not _strong_exit
                    else f"O100:防御达标转舰队(评分{_defense_score:.0f},解冻星门/舰队航标)"
                ),
            })

    # ────────────────────── B4 防守三角(2026-07,来源:sharpy/QueenBot) ──────────────────────
    def _rush_spawn_target(self) -> Point2:
        """B4 rush 折跃落点(取代 E3b 的"切回主基中心")。⚠️ 未验证(未跑局)。

        ②(sharpy 防御性折跃):威胁位置取各基地 25 格内敌地面单位计数(与
        _update_rush_state 的威胁口径同源),最多的分矿 = 被攻击的基地,折跃过去;
        ①(sharpy PlanHeatDefender):主基承压/无明确威胁 → 主坡口顶端下 4 格的
        防守集结点(而非基地中心) —— 集结在坡后高地,响应兵落地即占坡口。
        主坡口取 ai.main_base_ramp(ares/python-sc2 现成属性,无需 mediator)。"""
        workers = {UnitID.SCV, UnitID.PROBE, UnitID.DRONE, UnitID.MULE}
        threats = []
        for th in self.ai.townhalls:
            n = sum(
                1 for u in self.ai.enemy_units
                if not u.is_structure and u.type_id not in workers
                and u.position.distance_to(th) < 25
            )
            threats.append((th.position.x, th.position.y, n))
        main = self.ai.start_location
        base = rush_defend_base(threats, (main.x, main.y))
        if base is not None:
            return Point2(base)  # ② 分矿承压 → 折跃被攻击的分矿
        ramp = self.ai.main_base_ramp  # ① 主基 → 坡口顶端下 4 格
        return Point2(defensive_rally_point(
            (ramp.top_center.x, ramp.top_center.y),
            (ramp.bottom_center.x, ramp.bottom_center.y),
        ))

    # B4③-a 停气用的兜底 role(同 E6 的 CONTROL_GROUP_ONE 套路:vendored ares 无
    # 消费者,Mining 只指挥 GATHERING,role 一切换自然脱离气矿指派)。
    _GAS_STOP_ROLE = UnitRole.CONTROL_GROUP_TWO

    def _rush_economy_response(self) -> None:
        """B4③(QueenBot rush 应激清单)经济侧联动:
        a) 停气(见 _rush_gas_stop):rush 期间气矿农民拉去采矿;
        b) 取消在建非关键科技建筑换现金(极保守白名单,见 rush_cancellable_structure)。
        扩张暂停走判据层(should_expand_dynamic / _auto_expand 的 rush 否决,B7③)。
        rush 未激活时停气台账自动清(农民归 GATHERING 回气),取消建筑自然不触发。"""
        self._rush_gas_stop()
        if not self._rush_active:
            return
        for s in self.ai.structures:
            if rush_cancellable_structure(
                True,
                s.type_id.name,
                s.is_ready,
                preserve_fleet_beacon=self._flow.name == "carrier",
            ):
                # ⚠️ 未验证:取消指令(AbilityId.CANCEL)与返款比例未跑局确认
                s(AbilityId.CANCEL)

    def _rush_gas_stop(self) -> None:
        """B4③-a(QueenBot 停气):rush 期间把气矿农民拉去采矿(气换矿 —— 叉子/塔全矿耗)。
        ⚠️ 未验证(未跑局)。

        实现说明:不能直接 mediator.set_workers_per_gas(0) —— main.py 的 Mining 行为
        每帧末尾重置回 3(mining.py:240,本任务不改 main.py);故学 E6 撤离改 role
        脱离 Mining,ares ResourceManager 的记账(worker_to_geyser)不动,rush 解除
        归 GATHERING 后 Mining 按原记账自动派回气矿。被司令接管的农民不动(人机共驾)。
        已停农民闲置时补采集命令(main.py 的 _handle_idle_workers 不豁免本 role,
        靠"不闲置"避免被扫走;同帧本方法在其后重停,单帧抖动无害)。
        O117-①(o116 局3/局1 实证):停气加时间窗(45s,仅 transition 流派)——
        慢性波次下 rush_active 长期 latch,停气单向棘轮把全局农民摘进台账
        (局3:停气池 38/40,采集池=0,经济停摆);窗后自动回气。"""
        # O117-①:窗口感知(非 transition 流派 window=inf = 旧行为)
        if self._rush_active and self._gas_stop_since is None:
            self._gas_stop_since = self.ai.time
        if not self._rush_active:
            self._gas_stop_since = None
        _stop_age = (
            self.ai.time - self._gas_stop_since
            if self._gas_stop_since is not None
            else 0.0
        )
        # O157:气体烂银行、矿物枯竭、舰队未成规模 → 停气转矿。
        _fleet_total = (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
            + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
            + cy_unit_pending(self.ai, UnitID.TEMPEST)
            + cy_unit_pending(self.ai, UnitID.CARRIER)
        )
        _crisis_now = mineral_crisis_gas_stop(
            self.ai.vespene,
            self.ai.minerals,
            _fleet_total,
            bases=self.ai.townhalls.amount,
        )
        if _crisis_now:
            self._mineral_crisis_gas_stop = True
        # O160: 恢复阈值下调并与触发阈值拉开滞回(触发 vespene≥600/minerals≤300,
        # 恢复 vespene<300 或 minerals>500),避免每帧抖动。
        elif self._mineral_crisis_gas_stop and (
            self.ai.vespene < 300 or self.ai.minerals > 500
        ):
            self._mineral_crisis_gas_stop = False
        # O327-①(o326 双 lane 尸检):早窗气烂抽矿 —— 150-420s 气已烂银行
        # (472-876)而矿 <250 卡死 Nexus/农民/塔时,FB 就绪前把气农抽回矿线
        # (窗口期 ~+400 矿 ≈ 一个 Nexus)。滞回复位:气 <200 / FB 就绪 / 出窗。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and early_gas_overflow_pull(
                self.ai.time,
                self.ai.vespene,
                self.ai.minerals,
                fleet_tech_ready=self._fb_entities_now > 0,
            )
        ):
            self._early_gas_pull = True
        elif self._early_gas_pull and (
            self.ai.vespene < 200.0
            or self._fb_entities_now > 0
            or self.ai.time > 420.0
        ):
            self._early_gas_pull = False
        # O358-②(o357 尸检):矿气倒挂停气转矿 —— 气 >800 且矿 <300
        # 触发(o357 三局气峰 779/1184/2524 而矿常年 5-300,母舰窗
        # 空开 60s 买不起 300 矿母舰实证);解除滞回气 <500 —— 比
        # O157 的「矿 >500 即回气」按得更久,锯齿期烂气持续换矿。
        # 复用本方法 _GAS_STOP_ROLE 停气通道,不新发明框架。
        # O359-②(o358 六局尸检):① 阈值 800/300 → 500/200、滞回
        # 500 → 350(o358b g2 实测倒挂带 = 气 712-1118/矿 5-250);
        # ② 接线核查:本方法经 update → _rush_economy_response 每帧
        # 必达(非 rush 门),旗标每帧求值 —— o358b g2 零停气事件是
        # 「无簿记」而非「未接线」;补事件簿记(30s 节流,O340 同规约),
        # 下轮尸检直接读触发/解除。③ 拉动网放宽:o358b g1 实证机制
        # 有效(停气池 31、气冻结 723 持续 90s),但 g2 晚期气满采
        # 116s 零拉动 —— 旧判据要求 role==GATHERING,角色漂移(撤离/
        # 建造台账轮换)的农民持 gas 簿记续采却抓不到;改为「在 gas
        # 簿记且非建造/侦查/撤离/司令接管」即拉,簿记才是 ares Mining
        # 派气的权威口径。
        # O360-④(o359a/o359b 尸检):解除改双向缓解即解 —— 旧滞回
        # 「气 <350」实证走不到(o359a 三局触发有事件、解除 0 事件,
        # 气超冲 616-694;o359b g1 触发后 194s 才解除);「气 <500
        # (烂气被花掉)或 矿 >400(矿荒已缓)」任一成立即解除,解除
        # 事件必有。加 60s 棘轮保险丝:连续停气 ≥60s 强制解除一轮
        # (30s 冷却后才允许再触发)—— O117-① 同教义,防任何解除
        # 条件失效把停气钉成终局状态。
        # O363-④b(o362a/o362b 尸检):解除改纯气压滞回 气<250 ——
        # 「矿 >400 即解」让停气形同虚设(矿一缓就放回气矿,气压不
        # 下去,o362a g3 触发后气照涨 +220);解除只认气压,60s 棘轮
        # 保险丝保留为兜底。
        _gas_pull_cooling = (
            self._o358_gas_pull_cooldown_until is not None
            and self.ai.time < self._o358_gas_pull_cooldown_until
        )
        # O362-⑤(o361b 尸检):ZT 且 t<360 停气转矿提前 —— b lane 气银行
        # 1500-2100 vs 矿常年 <100,前期气需求低、矿是命,O359-② 的
        # 500/200 触发太晚;早窗档 气>300/矿<150,解除气档同步降 300
        # (防触发/解除单帧振荡),矿 >400 解除与 60s 棘轮保险丝不变。
        # O363-④c(o362b g1 实证):早窗摘掉矿档并联 —— 「气>300 且
        # 矿<150」在矿不低时气照囤(g1 气峰 684 零舰队);早窗舰队
        # 科技未起、气本无消费者,气 >300 即停(矿档 +inf 恒真)。
        # O366-②a(o365 双 lane 尸检):早窗气档 300→250 —— o365 六局
        # 矿常年 <200、气溢出 300-1700、星门 257-269s 闲置;250-300
        # 这段死钱正是矿枯窗,提前触发(见 gas_pull_thresholds)。
        _gp_vth, _gp_mth = gas_pull_thresholds(
            self._opp_race == "zerg" and self._ai_build == "timing",
            self.ai.time,
        )
        # O367-①(o366 双 lane 尸检):O366-①a 的「窗内停气让位」随
        # 开窗前置一并回退 —— 窗自持帮凶实证(o366b g1):窗开→停气
        # 被禁→气≥400→窗判据(气≥400)续真→窗续开,气 532 淤积、
        # 星门空转 170s;停气转矿按自身判据走,不再看基金窗。
        _zerg_macro_keep_gas = zerg_macro_gas_stop_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            visible_corruptors=self._corruptors_credited(),
            now=self.ai.time,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
            stalkers=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.STALKER, include_pending=False
            ),
            vespene=self.ai.vespene,
        )
        _zerg_macro_emergency_pull = zerg_macro_emergency_gas_pull(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            vespene=self.ai.vespene,
            minerals=self.ai.minerals,
            now=self.ai.time,
            current_bases=self.ai.townhalls.amount,
        )
        _o583_macro_release_blocked = zerg_macro_gas_fuse_release_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            vespene=self.ai.vespene,
            minerals=self.ai.minerals,
        )
        if (
            gas_to_minerals_needed(
                self.ai.vespene, self.ai.minerals,
                vespene_threshold=_gp_vth, mineral_threshold=_gp_mth,
            )
            and not terran_timing_gas_stop_blocked(
                self._opp_race,
                self._ai_build,
                (
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
                fleet_tech_ready=self._fb_entities_now > 0,
            )
            and zerg_macro_gas_pull_allowed(
                keep_gas=_zerg_macro_keep_gas,
                emergency_pull=_zerg_macro_emergency_pull,
            )
            # O506:60s保险丝于1087.8s强制复气，emergency在1087.9s
            # 同帧旁路30s冷却重停，保险丝失效；冷却期一律不可重武装。
            and gas_pull_rearm_allowed(_gas_pull_cooling)
        ):
            if not self._o358_gas_pull and event_throttle_ok(
                self.ai.time, self._o359_gas_log_ts
            ):
                self._o359_gas_log_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O359:停气转矿触发(气{self.ai.vespene:.0f},"
                        f"矿{self.ai.minerals:.0f})"
                    ),
                })
            if not self._o358_gas_pull:
                self._o358_gas_pull_since = self.ai.time
            self._o358_gas_pull = True
        elif self._o358_gas_pull and (
            zerg_macro_keep_gas_release_allowed(
                keep_gas=_zerg_macro_keep_gas,
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                vespene=self.ai.vespene,
                minerals=self.ai.minerals,
            )
            or (
                gas_to_minerals_released(
                    self.ai.vespene, self.ai.minerals,
                )
                and not _o583_macro_release_blocked
            )
            or (
                gas_pull_window_expired(self._o358_gas_pull_since, self.ai.time)
                # O364-③c(o363b g2 实证):棘轮解除加闸 —— 气 >400 且
                # 舰队(TEMPEST+CARRIER)<6 不解除(解除后 +354 漏回
                # 实证:气压没下去、舰队没成型,放回气矿只是再烂一轮);
                # 气压滞回(气<250)解除不受本闸。
                and not gas_stop_release_blocked(self.ai.vespene, _fleet_total)
                and not _o583_macro_release_blocked
            )
        ):
            _gas_forced = gas_pull_window_expired(
                self._o358_gas_pull_since, self.ai.time
            ) and not gas_to_minerals_released(
                self.ai.vespene, self.ai.minerals,
            )
            self._o358_gas_pull = False
            self._o358_gas_pull_since = None
            if _gas_forced:
                self._o358_gas_pull_cooldown_until = self.ai.time + 30.0
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O359:停气转矿解除{'(60s保险丝)' if _gas_forced else ''}"
                    f"(气{self.ai.vespene:.0f},"
                    f"矿{self.ai.minerals:.0f})"
                ),
            })
        # O365-②(o364b g3 实证):航母硬转化的气枯强制复气 —— 矿>600
        # 窗口 908-948s(40s)气仅 7-79,can_afford(250气) 恒假,硬转化
        # 0 次且无日志,航母 0。矿>600 且气<125 且航母<2 且 FB 就绪 →
        # 强制复气:本帧起抑制一切停气分支(下方大 if 整段跳过),停气
        # 池农民归 GATHERING 后 ares Mining 按每气矿 3 人自动补回;气
        # ≥300 解除,停气棘轮恢复各自触发条件,硬转化走原通道。
        _o584_macro_gas_restore = zerg_macro_low_gas_restore_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            vespene=self.ai.vespene,
            workers=self.ai.supply_workers,
            primary_fleet=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
            voidrays=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.VOIDRAY, include_pending=False
            ),
            carriers=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            ),
            now=self.ai.time,
        )
        if (
            not self._o365_gas_restore
            and (
                _o584_macro_gas_restore
                or (
                    self._opp_race == "zerg"
                    and self._ai_build in ("timing", "rush")
                    and gas_restore_needed(
                        minerals=self.ai.minerals,
                        vespene=self.ai.vespene,
                        carriers=(
                            self.manager_mediator.get_own_unit_count(
                                unit_type_id=UnitID.CARRIER
                            )
                            + cy_unit_pending(self.ai, UnitID.CARRIER)
                        ),
                        fb_ready=self._fb_entities_now > 0,
                    )
                )
            )
        ):
            self._o365_gas_restore = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"{'O584:Macro舰队残缺强制复气' if _o584_macro_gas_restore else 'O365:气枯强制复气'}"
                    f"(矿{self.ai.minerals:.0f},"
                    f"气{self.ai.vespene:.0f},解除停气棘轮)"
                ),
            })
        elif self._o365_gas_restore and gas_restore_done(self.ai.vespene):
            self._o365_gas_restore = False
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O365:复气完成(气{self.ai.vespene:.0f}),"
                    "恢复停气棘轮+硬转化"
                ),
            })
        _rush_stop_now = rush_gas_stop_window(
            self._rush_active,
            _stop_age,
            window=45.0 if self._flow.transition is not None else float("inf"),
        )
        self._gas_hard_stop_active = gas_hard_stop_required(
            rush_window=_rush_stop_now,
            mineral_crisis=self._mineral_crisis_gas_stop,
            early_pull=self._early_gas_pull and self._flow.name != "carrier",
            imbalance_pull=self._o358_gas_pull and self._flow.name != "carrier",
            gas_restore=self._o365_gas_restore,
        )
        # O380-②:与 ares Mining 共用同一目标；main.py 本帧也会用
        # workers_per_gas_target 注册 Mining，避免它在行为执行尾部写回 3。
        self.manager_mediator.set_workers_per_gas(
            amount=0 if self._gas_hard_stop_active else 3
        )
        if self._gas_hard_stop_active:
            gas_workers = self.manager_mediator.get_worker_to_vespene_dict
            # O359-②:拉动豁免集 —— 建造台账(BuildingManager 的责任,
            # O1/O2 教训)/侦查/E6 撤离/司令接管各有属主,不抢;其余
            # 角色只要在 gas 簿记就一次性抽干。
            _pull_exempt = set(
                self.manager_mediator.get_building_tracker_dict
            )
            _role_dict = self.manager_mediator.get_unit_role_dict
            _o576_force_minerals = economic_collapse_force_mineral_workers(
                current_bases=self.ai.townhalls.amount,
                workers=self.ai.supply_workers,
                minerals=self.ai.minerals,
                vespene=self.ai.vespene,
            )
            if _o576_force_minerals != getattr(
                self, "_o576_force_minerals_active", False
            ):
                self._o576_force_minerals_active = _o576_force_minerals
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O576:单矿低农强制停气转矿"
                        f"({'启动' if _o576_force_minerals else '解除'},"
                        f"农={self.ai.supply_workers},矿={self.ai.minerals:.0f},"
                        f"气={self.ai.vespene:.0f})"
                    ),
                })
            _protected_roles = [
                UnitRole.SCOUTING,
                UnitRole.PERSISTENT_BUILDER,
            ]
            if not _o576_force_minerals:
                _protected_roles.append(UnitRole.CONTROL_GROUP_ONE)
            for _r in _protected_roles:
                _pull_exempt |= _role_dict.get(_r, set())
            player_ctrl = getattr(self.ai, "_player_ctrl", {})
            _rm = self.ai.manager_hub.resource_manager
            for w in self.ai.workers:
                _exempt = w.tag in player_ctrl or w.tag in _pull_exempt
                _gas_action = gas_stop_repull_action(
                    w.tag in gas_workers, w.is_carrying_vespene, _exempt
                )
                if _gas_action != "none":
                    _rm._remove_worker_from_vespene(w.tag)
                if _gas_action == "unassign_only":
                    continue
                if _gas_action != "none":
                    if w.tag not in self._gas_stopped_tags:
                        self.manager_mediator.assign_role(
                            tag=w.tag, role=self._GAS_STOP_ROLE
                        )
                        self._gas_stopped_tags.add(w.tag)
                    if _gas_action == "return_resource":
                        w.return_resource()
                    elif _gas_action == "smart_mineral" and self.ai.mineral_field:
                        w.smart(self.ai.mineral_field.closest_to(w))
                elif w.tag in self._gas_stopped_tags:
                    # 已抽干的农民只需保持在矿侧；workers_per_gas=0 后
                    # Mining 不会再补新气工，不再需要 2s 增速校验/复拽环。
                    if w.tag in _role_dict.get(UnitRole.GATHERING, set()):
                        self.manager_mediator.assign_role(
                            tag=w.tag, role=self._GAS_STOP_ROLE
                        )
                    if w.is_idle and self.ai.mineral_field:
                        w.gather(self.ai.mineral_field.closest_to(w))
        elif self._gas_stopped_tags:
            alive = {w.tag for w in self.ai.workers}
            for tag in list(self._gas_stopped_tags):
                if tag in alive:
                    self.manager_mediator.assign_role(
                        tag=tag, role=UnitRole.GATHERING
                    )
                self._gas_stopped_tags.discard(tag)
    def _effective_spawn(self) -> dict:
        """当前实际 spawn 配方 = 流派配方 + pivot 动态修正:
        rush 中 → 只出叉子顶到 rush_zealots 个;对面爆空军 → 混入 anti_air_units;
        侦查判 greedy → E10 风暴主 C 压制(成型/中后期转回航母)。"""
        pv = self._flow.pivot
        if pv is None:
            return self._flow.spawn_dict()
        # O92:过渡形态激活 → ground_spawn 就是主配方(不是临时补丁):
        # rush 纯叉覆盖/O89 逃生门/E10 pivot/反空军混编/pre_fleet/save_up 全部
        # 让位 —— 星门已冻(舰队分支无意义),追猎自带对空(反空军多余),
        # 地面配方不吃气(憋气无意义),叉/追猎本身就是主 C(不需要保底)。
        # O208:Zerg Timing 的 timing 压力比 Rush 晚，Roach/Ravager 混合波次
        # 对纯 Zealot 不利，改用 Stalker/Zealot 混编(追猎吃气先行、叉子矿耗补位)。
        if self._transition_active and self._flow.transition is not None:
            if self._opp_race == "zerg" and self._ai_build == "timing":
                return {
                    UnitID.STALKER: {"proportion": 0.4, "priority": 0},
                    UnitID.ZEALOT: {"proportion": 0.6, "priority": 1},
                }
            return self._flow.transition.ground_spawn_dict()
        # rush 响应:叉子还没顶够数,全力补叉
        # O203:舰队已转型成功 → 不再走 rush_zealots 分支,避免 zealot 持续吞矿、
        # gas 烂银行。fleet 成型后的赢法是舰队规模,不是填叉子。
        # O297-①(o296b game_02 实证):ZT 的 _fleet_transitioned 永假 → rush
        # 纯叉分支整局有效,舰队基建已活仍波后叉子回填(5×100 矿/波 ≈ 2.5
        # 暴风的矿);与 O203 同语义,舰队基建活即退出本分支。
        if (
            self._rush_active
            and pv.rush_zealots
            and not self._fleet_transitioned
            and not self._zt_fleet_infra_live()
        ):
            zealots = self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.ZEALOT
            )
            if zealots < pv.rush_zealots:
                # O89(n5m-terran-air game_05 实证):舰队逃生门 —— 慢性接触下
                # 叉子即出即死、永远填不满 cap,纯叉配方把星门永久饿死
                # (4 SG+FB 就绪、气 2344、124s+ 零舰队败亡)。基建齐 + 气 ≥800
                # → 混编:叉子续防吃矿,舰队吃叉子用不上的气;配比减半、
                # 优先级后移,叉子保持第一优先。急性 rush 早期基建未齐,门不开。
                if rush_spawn_fleet_escape(
                    vespene=self.ai.vespene,
                    ready_stargates=len(
                        [
                            s
                            for s in self.manager_mediator.get_own_structures_dict[
                                UnitID.STARGATE
                            ]
                            if s.is_ready
                        ]
                    ),
                    fb_present_or_pending=self._structure_present_or_pending(
                        UnitID.FLEETBEACON
                    ),
                ):
                    # O200(o199b-vh-zerg-rush game_04 910s 仅 2 虚空):mixed 模式 Zealot
                    # 比例过高,持续吞 mineral 窗,舰队成型不足。降到 0.3,舰队占 0.7,
                    # 让 FB/星门就绪后舰队更快上量。
                    mixed = {UnitID.ZEALOT: {"proportion": 0.3, "priority": 0}}
                    for uid, conf in self._flow.spawn_dict().items():
                        mixed[uid] = {
                            "proportion": conf["proportion"] * 0.7,
                            "priority": conf["priority"] + 1,
                        }
                    return mixed
                return {UnitID.ZEALOT: {"proportion": 1.0, "priority": 0}}
        if (
            self._flow.name == "carrier"
            and len(getattr(self, "_first_expand_carrier_tags", set())) < 3
        ):
            # 首三艘优先航母，保留配置中的少量地面保底。
            return self._apply_floor({
                UnitID.CARRIER: {"proportion": 1.0, "priority": 0}
            })
        # O292(D1,o291a game_01 实证):ZT 首波预备产兵 —— rush 确认=波到脸
        # 才开闸,GW1 156s 就绪后空转 93s,首叉 249s,波 278s 到脸只 1 叉
        # +2 塔,矿 415/气 552 烂银行。GW 就绪即开闸:追猎/叉子混编(气全
        # 烂银行,追猎=白捡的对重甲 DPS),cap 6 自校正 —— 够数即回舰队配方。
        # 与 O208 证伪的 transition 不同:不冻星门/FB 科技链,只动用闲置 GW
        # 产能;rush 确认后上方 rush 分支接管(纯叉顶数),本分支自然让位。
        # fleet_infra_live 即关闸:舰队上量第一优先,trickle 不压舰队(败局层②)。
        # O293-①(o292a game_01 实证):口袋 Nexus 激活期 cap 6→3 —— 保留
        # 首波核心 3 地面兵,余下 ~300 矿让进 Nexus 400 资金窗(O290 塔链
        # 已封顶,trickle 不让位 = Nexus 永远攒不出);Nexus 派出 active 翻假,
        # cap 自动回 6。
        # O336-②(o335a game_02 实证):trickle 接入零兵种闸 —— 本分支是
        # 「零叉 opener」外最后的地面泄漏口(GW1 就绪 ~110s 即产,
        # 153-273s 漏 5 叉+1 追猎 ≈700 矿,首波 rush 开销前就把 Nexus
        # 资金窗先啃掉一半)。二矿开工(townhalls≥2)/rush/威胁时
        # _o332_zyt 翻假,本分支照常(trickle 语义不变)。
        # O362-④(o361b 尸检):FB 基金窗内 trickle 让位 —— 窗零成交
        # 共犯(探机/塔/升级让位了,兵营单位没让,cap 3-6 ≈300-700 矿
        # 同帧抽干 FB 矿窗);floor 保底不动,threat 豁免在窗判据上游。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not getattr(self, "_o332_zyt", False)
            and not fb_fund_ground_yield(self._fb_fund_window)
            and zt_prewave_trickle_needed(
                fleet_infra_live=self._zt_fleet_infra_live(),
                gateway_ready=any(
                    g.is_ready
                    for g in self.manager_mediator.get_own_structures_dict[
                        UnitID.GATEWAY
                    ]
                ),
                ground_count=(
                    self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.STALKER
                    )
                ),
                cap=(
                    3
                    if (
                        self._zt_pocket_expand_active()
                        and self.ai.townhalls.amount < 2
                    )
                    else 6
                ),
            )
        ):
            return {
                UnitID.STALKER: {"proportion": 0.4, "priority": 0},
                UnitID.ZEALOT: {"proportion": 0.6, "priority": 1},
            }
        # O367-④a(o366b g1 实证):expand_reserve 豁免期产兵限叉 ——
        # o366b g1 矿 5-120 穷局豁免期维持 8-13 地面兵,追猎(50 气/
        # 只)抢航母气;豁免的本意是产线不停,不是放开气耗单位。与
        # expand_reserve 分支同上下文(豁免激活 且 Nexus 钉点未开工
        # 持有期)才换纯叉配方;豁免外常态产线零变化。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and expand_exempt_zealot_only(
                self._o366_expand_exempt,
                self._expand_holding,
                self.ai.not_started_but_in_building_tracker(UnitID.NEXUS),
            )
        ):
            return {UnitID.ZEALOT: {"proportion": 1.0, "priority": 0}}
        spawn = self._flow.spawn_dict()
        # E10 策略 pivot(只挂 carrier × 侦查 verdict=greedy):舰队成型前
        # 风暴主 C 压制(9c2f89d 认证赢法),成型/中后期转回航母主 C 终结。
        # rush/unknown/未判定 → 不 pivot(保守默认,绝不按 Macro 打)。
        if self._pivot_tempest_mode():
            spawn = tempest_primary_spawn(spawn, UnitID.CARRIER, UnitID.TEMPEST)
        _fleet_for_escort = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            )
            + self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            )
        )
        _stalkers_for_escort = self.manager_mediator.get_own_unit_count(
            unit_type_id=UnitID.STALKER
        )
        if zerg_rush_late_stalker_escort_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            fleet_count=_fleet_for_escort,
            stalkers=_stalkers_for_escort,
            voidray_conversion_active=zerg_macro_stalker_gas_cap_active(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                conversion_active=zerg_macro_voidray_conversion_active(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    corruptor_credit=self._corruptors_credited(),
                    voidrays=self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.VOIDRAY, include_pending=False
                    ),
                    now=self.ai.time,
                    fleet_onfield=_fleet_for_escort,
                    preemptive_armed=self._o507_voidray_preempt_armed,
                ),
            ),
        ):
            # O388-②:两座Gateway从900s起补到8追猎后自灭；同优先级
            # 放在舰队配方前，确保腐化19条显形前已有地面对空护航。
            spawn = {
                UnitID.STALKER: {
                    "proportion": 0.3 if self._ai_build == "macro" else 0.2,
                    "priority": 0,
                },
                **spawn,
            }
        # 反空军 pivot:敌可见空军主力 ≥ trigger → 混入对空兵种
        air_threat = sum(
            1 for u in self.ai.enemy_units
            if u.is_flying and not u.is_structure
            and u.type_id not in (UnitID.OBSERVER, UnitID.WARPPRISM,
                                  UnitID.MEDIVAC, UnitID.OVERSEER)
        )
        # O301-①(o300a game_01 实证):pivot 追猎 p0/0.3 在 freeflow 下无上限
        # —— 兵营快(30s/125 矿)对星门(43s/175 矿+125 气)速度碾压,追猎
        # 洪水 28 只(3500 矿+1400 气)把暴风挤到 4 艘(胜局配方 14-17)。
        # 追猎混入加上限:现有 <12 才混(防空保险够用的量,矿留给暴风)。
        # O303-③(o302b game_04 实证):腐化海(19-20 条)时 cap 12 = 缴械
        # —— 暴风被 massive 加成克死,追猎是唯一能还手的;cap 动态化
        # (pivot_stalker_cap:腐化 ≥9 按 1.5× 放量)。
        if air_threat >= pv.anti_air_trigger and pv.anti_air_units:
            _corruptors = sum(
                1 for u in self.ai.enemy_units
                if u.type_id == UnitID.CORRUPTOR
            )
            _stalker_cap = zerg_macro_conversion_stalker_cap(
                conversion_active=zerg_macro_stalker_gas_cap_active(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    now=self.ai.time,
                    conversion_active=zerg_macro_voidray_conversion_active(
                        opp_race=self._opp_race,
                        ai_build=self._ai_build,
                        corruptor_credit=self._corruptors_credited(),
                        voidrays=self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.VOIDRAY, include_pending=False
                        ),
                        now=self.ai.time,
                        fleet_onfield=_fleet_for_escort,
                        preemptive_armed=self._o507_voidray_preempt_armed,
                    ),
                ),
                dynamic_cap=pivot_stalker_cap(_corruptors),
            )
            for name in pv.anti_air_units:
                uid = getattr(UnitID, name, None)
                if uid is not None:
                    if (
                        uid == UnitID.STALKER
                        and self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.STALKER
                        )
                        >= _stalker_cap
                    ):
                        continue
                    spawn[uid] = {
                        "proportion": pv.anti_air_proportion, "priority": 0,
                    }
        _voidrays_for_conversion = self.manager_mediator.get_own_unit_count(
            unit_type_id=UnitID.VOIDRAY, include_pending=False
        )
        _voidrays_or_pending = (
            _voidrays_for_conversion + cy_unit_pending(self.ai, UnitID.VOIDRAY)
        )
        _spawn_voidray_target = zerg_macro_voidray_target(
            visible_enemy_air=sum(
                1 for u in self.ai.enemy_units
                if u.is_flying and is_combat_type(u.type_id)
            ),
            preemptive=self._o507_voidray_preempt_armed,
            now=self.ai.time,
        )
        _voidray_conversion_active = zerg_macro_voidray_conversion_active(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            corruptor_credit=self._corruptors_credited(),
            voidrays=_voidrays_for_conversion,
            now=self.ai.time,
            fleet_onfield=_fleet_for_escort,
            voidray_target=_spawn_voidray_target,
            preemptive_armed=self._o507_voidray_preempt_armed,
        )
        _voidray_normal_needed = zerg_macro_voidray_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            corruptor_credit=self._corruptors_credited(),
            voidrays=_voidrays_or_pending,
        )
        if zerg_macro_voidray_spawn_required(
            normal_needed=(
                _voidray_normal_needed and not self._o443_voidray_direct_active
            ),
            conversion_active=(
                _voidray_conversion_active
                and not self._o443_voidray_direct_active
            ),
            voidrays_or_pending=_voidrays_or_pending,
            target=_spawn_voidray_target,
        ):
            spawn = {
                UnitID.VOIDRAY: {"proportion": 0.4, "priority": 0},
                **spawn,
            }
        # O245(Zerg Timing 攻坚):敌地面重型(roach/hydra 波)时 pivot 不触发、
        # 追猎/叉子被滚平——混编不朽者(蟑螂重甲被不朽加成攻击克制,刚毅护盾
        # 站线)。机械台就绪 + 敌可见地面 ≥6 + 不朽 <4 → **dict 首位**混入
        # (p0/proportion 1.0):275 矿可付时优先于暴风,250-274 时暴风照产
        # (O245e 的 reserve 停产实证:其他开销照抽,275 永远攒不出,地面 0
        # 败亡——用优先序而不是停产解决)。
        # O297-②:舰队基建已活 → 不朽让位(矿集中灌暴风,对齐胜局配方)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not self._zt_fleet_infra_live()
            and any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.ROBOTICSFACILITY
                ]
            )
            and self._visible_enemy_army_count() >= 6
            and self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.IMMORTAL)
            < 4
        ):
            spawn = {
                **{UnitID.IMMORTAL: {"proportion": 1.0, "priority": 0}},
                **spawn,
            }
        # O121-①(o120 局2/3/4 实证):重建窗(FB 未就绪)星门填 VOIDRAY ——
        # 退出即产,exit+60s 有 1-2 虚空顶空窗;TEMPEST 随 FB 就绪入队后
        # 同档 p0、dict 序在前自然挤占,窗关配方复原
        spawn = rebuild_window_spawn(
            spawn,
            self._flow.transition is not None
            and fleet_rebuild_window(
                self._fleet_transitioned, self._first_fleet_seen()
            ),
            UnitID.VOIDRAY,
            # O379-②(o378b g1 实证):zerg lane 虚空总量帽 2(场上含
            # 在产口径,与舰队计数 cy_unit_pending 同源)—— g1 重建窗
            # = 转舰队(295s)→首风暴(892s)近 600s,VOIDRAY 全程在
            # 配方无帽,矿穷期 Tempest(300 矿)买不起就 fall-through
            # 产虚空,10 艘×150 气=1500 气反过来饿死风暴/航母;
            # terran lane 不传帽(None)一行不动。
            voidray_field=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.VOIDRAY
                )
                + cy_unit_pending(self.ai, UnitID.VOIDRAY)
            ),
            voidray_cap=2 if self._opp_race == "zerg" else None,
        )
        # O155/O156: carrier 流暴风海成型后强制补航母配额。
        # 当前 TEMPEST p0/CARRIER p1 + save_up=0 导致航母被永久截断、永不出场
        # (O154 终局编成 28 暴风 0 航母实证)。触发配额时把 CARRIER 提为 p0
        # 并开动态 save_up，憋出航母后再恢复暴风主 C。
        # O156: 计入在产/在队列的舰队，避免 11 艘差一点永远到不了阈值。
        force_gap = self._flow.save_up
        if carrier_quota_active(
            self._flow.name,
            self._first_fleet_seen(),
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST),
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER),
            pending_tempest=cy_unit_pending(self.ai, UnitID.TEMPEST),
            pending_carrier=cy_unit_pending(self.ai, UnitID.CARRIER),
        ):
            spawn = carrier_quota_spawn(spawn, UnitID.CARRIER, UnitID.TEMPEST)
            force_gap = max(force_gap, 250)
        _visible_corruptors_for_spawn = self._corruptors_credited()
        if zerg_macro_carrier_suppressed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            visible_corruptors=_visible_corruptors_for_spawn,
            tempests=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            ),
        ):
            spawn.pop(UnitID.CARRIER, None)
            force_gap = self._flow.save_up
        # O442/O505:转换必须同时满足“强制注入虚空”和“保留8暴风硬底”。
        if zerg_macro_conversion_suppresses_primary(
            conversion_active=_voidray_conversion_active,
            # O509:五星门在实场到8前已各排一艘，落地后8→13超调；
            # 生产抑制看实场+在产，订单已锁定即切虚空，不虚增战力闸。
            tempests_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + cy_unit_pending(self.ai, UnitID.TEMPEST)
            ),
            voidrays_onfield=_voidrays_for_conversion,
            corruptor_credit=_visible_corruptors_for_spawn,
        ):
            spawn.pop(UnitID.TEMPEST, None)
            spawn.pop(UnitID.CARRIER, None)
            force_gap = self._flow.save_up
        if zerg_macro_escort_fleet_suppressed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
            stalkers=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.STALKER, include_pending=False
            ),
        ):
            spawn.pop(UnitID.TEMPEST, None)
            spawn.pop(UnitID.CARRIER, None)
            force_gap = self._flow.save_up
        # O356-②b(o355b g1 实证):母舰资金窗内星门舰队新单让位 ——
        # 窗 48s 内舰队 8→13(5 艘×300 矿≈1500 矿)把母舰 400 矿资金
        # 窗吃光。窗内且舰队(TEMPEST+CARRIER+在产)≥6 → 从配方摘除
        # 舰队兵种(星门不再新单,矿留给母舰);地面 floor 生产不动
        # (O355-① 同口径:窄域优先级修正,不是全局面冻结)。舰队 <6
        # 不动 —— 窗内舰队太弱还得造。自校正无 latch:窗随矿 ≥400
        # 自动关,配方下帧复原。
        if ms_window_fleet_suppressed(
            self._ms_window,
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
            + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
            + cy_unit_pending(self.ai, UnitID.TEMPEST)
            + cy_unit_pending(self.ai, UnitID.CARRIER),
        ):
            spawn = {
                uid: conf
                for uid, conf in spawn.items()
                if uid not in (UnitID.TEMPEST, UnitID.CARRIER)
            }
        _o579_ground_defenders = sum(
            self.manager_mediator.get_own_unit_count(
                unit_type_id=uid, include_pending=False
            )
            for uid in (
                UnitID.ZEALOT, UnitID.STALKER,
                UnitID.IMMORTAL, UnitID.ARCHON,
            )
        )
        if zerg_macro_mature_air_garrison_needed(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            primary_fleet=_fleet_for_escort,
            voidrays_onfield=_voidrays_for_conversion,
            ground_defenders=_o579_ground_defenders,
        ):
            spawn = {
                UnitID.ZEALOT: {"proportion": 0.6, "priority": 0},
                UnitID.STALKER: {"proportion": 0.4, "priority": 1},
            }
            force_gap = 0
            if event_throttle_ok(
                self.ai.time,
                getattr(self, "_o579_garrison_log_at", -9999.0),
                30.0,
            ):
                self._o579_garrison_log_at = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O579:完整空军转16地面守矿人口"
                        f"(主舰={_fleet_for_escort},虚空={_voidrays_for_conversion},"
                        f"地面={_o579_ground_defenders})"
                    ),
                })
        return self._apply_save_up(self._apply_floor(spawn), force_gap=force_gap)

    def _first_tempest_seen(self) -> bool:
        """A1/A2:首艘 TEMPEST 是否已出或在产(在产也算——生产窗已被主 C 占上,
        追加星门此时不再抢窗)。"""
        return (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
            > 0
            or cy_unit_pending(self.ai, UnitID.TEMPEST)
        )

    def _first_fleet_seen(self) -> bool:
        """O96:首艘舰队单位(TEMPEST/CARRIER)是否已出或在产 —— 首舰闸
        (fleet_expand_holds/oracle_before_fleet_allowed)的放行信号。"""
        return (
            self._first_tempest_seen()
            or self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
            > 0
            or cy_unit_pending(self.ai, UnitID.CARRIER)
        )

    def _pivot_tempest_mode(self) -> bool:
        """E10:当前是否处于「风暴主 C 压制」模式(只挂 carrier × 侦查 greedy)。

        进入条件:verdict == greedy(E7 侦查判非 rush)且未到转型点;
        退出(一次性 latch):carrier_transition_ready 到点/到量 → 记事件,
        之后恒回航母主 C(不随风暴数量回落反复横跳)。
        O32:vs Zerg 不 pivot(Zerg Macro 双矿爆兵,风暴压不死;航母主 C 龟缩憋航母+早2矿)。"""
        if self._pivot_transitioned:
            return False
        _er = getattr(getattr(self.ai, "enemy_race", None), "name", None)
        if not should_pivot_tempest(self._verdict, self._flow.name, _er):
            return False
        # O374-④a(o373a 双负同谱系尸检):转型点与敌情挂钩 ——
        # o373a 两负 550-700s 舰队 2-6 艘对 MM 27-56 supply+维京
        # 4-8 架点名必穿,固定 600s 转型太晚、航母始终没出来;敌
        # 可见地面 supply ≥35 或坦克首现(SIEGETANK/SIEGETANKSIEGED
        # latch,__init__ 初始化)即转(carrier_transition_ready
        # 敌情参数,口径 is_combat_type + 非飞行,与 strong_exit
        # 敌情口径同源)。latch 只锁存不回落(首现 = 转型情报已
        # 确认,坦克回迷雾不撤销)。
        if not self._o374_tank_seen and any(
            u.type_id in (UnitID.SIEGETANK, UnitID.SIEGETANKSIEGED)
            for u in self.ai.enemy_units
        ):
            self._o374_tank_seen = True
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O374:敌坦克首现,航母转型点提前(E10)",
            })
        _tempests_for_transition = self.manager_mediator.get_own_unit_count(
            unit_type_id=UnitID.TEMPEST, include_pending=False
        )
        if timing_carrier_transition_allowed(
            self._ai_build, _tempests_for_transition
        ) and (
            carrier_transition_ready(
                self.ai.time,
                _tempests_for_transition,
                enemy_ground_supply=sum(
                    self.ai.calculate_supply_cost(u.type_id)
                    for u in self.ai.enemy_units
                    if not u.is_structure
                    and not u.is_flying
                    and is_combat_type(u.type_id)
                ),
                tank_seen=self._o374_tank_seen,
            )
            or carrier_transition_time_box(
                # O377-②(o376a 三局 0/3 尸检):vs Terran 时间盒硬转。
                self.ai.time,
                self._fb_completed_at,
                self._opp_race,
            )
        ):
            self._pivot_transitioned = True
            # O378-②(o377a 三局尸检):转型点/时间盒触发即钉 SG2 —
            # — 不修则单 SG+风暴排队,首航母 +130-155s(608-638s,
            # 验收 ≤480s 永远 FAIL),fleet≥5@[500,570] 永不可达,
            # recipe_push_exempt 的 [500,570] 窗成死代码;钉点分支
            # 见 SG 钉点段(e10_sg2_pin_needed)。
            self._o378_e10_sg2_needed = True
            self.ai._events.append(
                {
                    "t": round(self.ai.time, 1),
                    "msg": "E10:风暴压制转航母终结(转型点)",
                }
            )
            return False
        return True

    def _apply_floor(self, spawn: dict) -> dict:
        """E3e 舰队成型前地面保底:舰队主 C 出生前混入保底兵种(默认叉子,矿耗
        不吃气),达 cap 或主 C 上线自动退出。rush 响应的叉子覆盖优先(不进这里);
        保底兵种在 save_up 里走 exempt(保命不截断,见 _apply_save_up)。
        O134-①(o133 局2 实证):第二保底(id2/cap2,追猎)—— 非过渡局 525 波
        (25+ supply)到脸仅 1 叉;追猎吃烂在银行的气(局2 气 2900),priority
        先于叉子(气耗兵种先行的过渡配方同原则:叉子恒可负担,先放叉追猎出不来)。
        O144-③(o133 以来 10+ 系列零胜尸检):floor 收窄 —— 仅 rush 确认或
        敌可见地面 ≥4 时激活(_floor_active);纯运营局不产地面,矿全进
        舰队科技链(无差别 floor 挤 SG/FB 的钱,非 rush 局全慢半拍)。"""
        pf = self._flow.pre_fleet
        if pf is None:
            return spawn
        # O362-①(o361b Harder Timing 0/3 尸检):真空窗地面缓冲 —— 零兵种
        # 闸(_o332_zyt)内 GATEWAY 就绪(t≥120)后叉 floor 0→3、core 就绪
        # 后追猎 floor 1,直到二矿开工闸自动恢复;闸外恒 (0,0),旧路径零
        # 变化。缓冲期 _floor_active 未开(rush/敌可见/unknown 死窗都没
        # 触发)也要放行 —— 缓冲的全部意义就是 120-240s 这段。
        _vac_zcap, _vac_scap = 0, 0
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and getattr(self, "_o332_zyt", False)
        ):
            _vac_zcap, _vac_scap = zt_vacuum_buffer_caps(
                gateway_ready=any(
                    g.is_ready
                    for g in self.manager_mediator.get_own_structures_dict[
                        UnitID.GATEWAY
                    ]
                ),
                core_ready=any(
                    s.is_ready
                    for s in self.manager_mediator.get_own_structures_dict[
                        UnitID.CYBERNETICSCORE
                    ]
                ),
                now=self.ai.time,
            )
        if not self._floor_active and _vac_zcap == 0 and _vac_scap == 0:
            return spawn
        # O298-③(o297a game_03 实证):重建二矿钉点期(707-791s)叉子 floor
        # 回填(100 矿/个,波后 3→7 只)把 400 矿 Nexus 资金窗磨穿,
        # expand_reserve 三连停仍开不出 —— 叉子 floor 与追猎 cap2(O236)
        # 同口径:bases<2 且 Nexus 钉点未开工 → floor 全停;解除自动恢复。
        # O317-②(波窗豁免)已证伪回退(o318 回退验证 Harder 0/5 未回
        # 2/5 带):钉点期产兵吃掉 Nexus 资金窗的原始证据(o297a)更硬。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self.ai.townhalls.amount < 2
            and self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
        ):
            return spawn
        uid = getattr(UnitID, pf.id_name, None)
        if uid is None:
            return spawn
        # C1:floor 退出判据收紧 —— 主 C 上线 且 地面作战单位 ≥4 才退;
        # 地面被打穿(<4)即便舰队在线也继续补叉(E10d 实证:叉子一波战死后
        # floor 已退、地面零补员 = trickle 根因)。pre_fleet 只有 carrier 配,
        # stalker/tempest/dt 无此配置,floor 语义天然不变。
        fleet_online = floor_exits(
            self.manager_mediator.get_own_unit_count(
                unit_type_id=self._primary_unit_id()
            ),
            self._ground_combat_count(),
            ground_min=pf.exit_ground,  # O48:carrier vs Harder 波次要 8(默认 4)
        )
        # O134-①:追猎先行(p5,气耗),叉子补位(p6,矿耗)
        if pf.id2 and pf.cap2 > 0:
            uid2 = getattr(UnitID, pf.id2, None)
            if uid2 is not None:
                # O230(o224 胜局 vs o229-lane1 game_01 败局对照):胜局靠 pivot
                # 反空军混出 25 追猎(吃烂气、对空对地双用)才守住;败局敌纯地面
                # 时追猎 cap2=2,基地被 27 地面滚平。Zerg Timing cap2 2→8,
                # 用烂在银行的气(常态 1000+)养追猎防守核,不抢舰队矿。
                # O231b(o230-lane2 game_01 实证):8 追猎(125 矿/只)在 FB 资金窗
                # 同样抢矿,FB 钉点派工 21 次 no_money;cap2=8 推迟到首舰出场后
                # (胜局的追猎海本来就是舰队成型后经 pivot 混出来的)。
                # O233(o232-lane1 game_01 实证):首舰刚出(舰队 1-2)时 8 追猎
                # 与暴风抢矿,舰队 280s 卡 1 艘;cap2=8 再后置到舰队 ≥3。
                _cap2 = pf.cap2
                # O255-③:unknown 死窗 floor 不产追猎 —— 追猎吃气(125/50)
                # 直接抢 SG/FB 资金窗(O253 实证 0-7);死窗只要矿耗叉子。
                # O322-①(o321b 三局实证):t≥360 且气 ≥250 解禁 —— unknown
                # 窗贯穿全局时追猎恒 0,400-650s 舰队真空期军队质量 ~25
                # supply 对敌 38-90 波;胜局(o230)靠的正是 21-25 追猎海。
                # 气已烂在银行(SG 未拍用不掉),追猎吃的是死钱不是窗。
                # O323-①(o322b game_04 实证):口袋攒钱期解禁无效 —— 追猎
                # 125 矿/只在 270-440s 把 Nexus 基金磨穿(m 恒 10-305),
                # 口袋激活期 cap2 照样归零(攒钱优先级最高)。
                if self._floor_unknown_zt and not (
                    self.ai.time >= 360.0 and self.ai.vespene >= 250.0
                    and not self._zt_pocket_expand_active()
                ):
                    _cap2 = 0
                # O323-①:口袋攒钱期(非 unknown 档)追猎核同样归零。
                elif self._zt_pocket_expand_active():
                    _cap2 = 0
                # O236:Nexus 钉点期间追猎 floor 归零(125 矿/只),与探机暂停
                # 一起把 400 矿资金窗让给二矿;pinning 解除自动恢复。
                # O238:只限首扩钉点(bases<2);三矿以上钉点追猎核照产(防守优先)。
                elif (
                    self._opp_race == "zerg"
                    and self._ai_build == "timing"
                    and self.ai.townhalls.amount < 2
                    and self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)
                    > 0
                    # O317-② 的 cap2 波窗豁免同步回退(o318 实证)。
                ):
                    _cap2 = 0
                elif self._opp_race == "zerg" and self._ai_build == "timing":
                    # O241(0-30 回归排查):O230 原版(无条件 cap2=8)是两场胜局的
                    # 代码状态;O231b/O233 的舰队≥3/敌≥8 前置让中期追猎零产,
                    # 恰是 0-30 的起点。回滚为无条件 cap2=8(吃烂气防守核)。
                    # O246(o245e 系列 0-10 实证):500-700s 窗口 8 追猎仍被
                    # 10-27 地面波滚平(不朽者 650s+ 才到,补不上窗);胜局的
                    # 21-25 追猎海才是守窗答案。舰队 <8(未成型)时 cap2 8→12,
                    # 吃烂气(常态 1000+),舰队成型后回 8 让气给航母/暴风。
                    _fleet_now_o246 = (
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER
                        )
                    )
                    _cap2 = max(_cap2, 12 if _fleet_now_o246 < 8 else 8)
                    # O260-①(o259b-g02 实证):气烂 ≥600 说明瓶颈是矿不是气,
                    # 12 追猎(1500 矿)波灭即重建,把航母(350 矿)的资金窗
                    # 磨没(舰队 750-1050s 卡 2-3,气 1000+ 恒在)。气烂时
                    # 追猎核收到 4,矿让给舰队。
                    if self.ai.vespene >= 600.0:
                        _cap2 = min(_cap2, 4)
                    # O272-②(o270b-g03 实证):敌制空成群(腐化/飞蛇/大龙)时
                    # 追猎是暴风唯一的存活保障(对装甲加成,射程外点杀腐化),
                    # 节流让位 —— cap 拉回 12,舰队被腐化磨光比矿窗更要命。
                    _enemy_aa = sum(
                        1
                        for u in self.ai.enemy_units
                        if u.is_flying
                        and u.type_id
                        in (
                            UnitID.CORRUPTOR,
                            UnitID.VIPER,
                            UnitID.MUTALISK,
                            UnitID.BROODLORD,
                        )
                    )
                    if _enemy_aa >= 4:
                        _cap2 = max(_cap2, 12)
                    # O273-①(o272b-g01 实证):敌制空转型是预见性的(700s 后
                    # 必来),等看见腐化再产追猎 = 30s+ 产能空窗,舰队 8s 内
                    # 先死(4→0)。t≥700 追猎 cap 预置 8(防空保险),
                    # 舰队成型(≥8)后回 4 让矿给航母。
                    # O304-③(o303a game_05 实证):快尖塔局腐化 723s 出场时
                    # 我方追猎仅 2 只 —— 预置窗提前到 650s,腐化一到即有
                    # 追猎核可战。
                    if self.ai.time >= 650.0 and _fleet_now_o246 < 8:
                        _cap2 = max(_cap2, 8)
                # O362-①:真空窗缓冲 —— 零兵种闸内追猎 floor 以缓冲 cap
                # 为准(core 未就绪 _vac_scap=0,与旧零兵种语义一致;core
                # 就绪后放 1 只吃烂气)。口袋攒钱期(O323-①)不让 ——
                # 攒钱优先级最高,缓冲只动闲置 GW 产能的余钱。
                if getattr(self, "_o332_zyt", False):
                    _cap2 = (
                        0 if self._zt_pocket_expand_active() else _vac_scap
                    )
                spawn = pre_fleet_spawn(
                    spawn,
                    floor_id=uid2,
                    floor_count=self.manager_mediator.get_own_unit_count(
                        unit_type_id=uid2
                    ),
                    floor_cap=_cap2,
                    fleet_online=fleet_online,
                    priority=5,
                )
        return pre_fleet_spawn(
            spawn,
            floor_id=uid,
            floor_count=self.manager_mediator.get_own_unit_count(unit_type_id=uid),
            # O255-③:unknown 死窗 floor 叉子上限压 3(300 矿,从常态 1300+
            # 银行出);常规 floor 通道(rush 确认/敌可见 ≥4)不受影响。
            # O279:首波预警期(敌兵成型情报到手)叉 cap 3→5 —— 墙缝/塔阵
            # 多两条命,波 40-60s 后到脸正好折跃完。
            # O314-③(o313b game_02/03 实证):波窗(t≥240)敌可见 ≥4 →
            # cap 8 —— 早二矿落定后 cap 3 是绞索(我 11-13 vs 敌 20-27)。
            floor_cap=(
                # O362-①:真空窗缓冲 —— 零兵种闸内叉 floor 0→_vac_zcap
                # (GATEWAY 就绪+t≥120 → 3;塔链冲突时塔优先:叉走
                # SpawnController 普通 can_afford,塔走 critical 钉点)。
                _vac_zcap
                if getattr(self, "_o332_zyt", False)
                else (
                    min(
                        pre_fleet_cap(
                            pf.cap, pf.per_enemy, pf.max,
                            self._visible_enemy_army_count(),
                        ),
                        unknown_zt_floor_cap(
                            self.ai.time,
                            self._visible_enemy_army_count(),
                            self._wave_incoming,
                        ),
                    )
                    if self._floor_unknown_zt
                    else pre_fleet_cap(
                        pf.cap, pf.per_enemy, pf.max, self._visible_enemy_army_count()
                    )
                )
            ),
            fleet_online=fleet_online,
            priority=6,
        )

    def _ground_combat_count(self) -> int:
        """C1:我方地面作战单位数(ATTACKING 编制内非空军非建筑)。"""
        return sum(
            1
            for u in self.manager_mediator.get_units_from_role(
                role=UnitRole.ATTACKING
            )
            if not u.is_flying and not u.is_structure
        )

    def _apply_save_up(self, spawn: dict, force_gap: int | None = None) -> dict:
        """O5 憋气机制(方案 b):spawn dict 喂 SpawnController 前过 save_up_spawn。
        freeflow 下 p0(航母)买不起就会被 p1(风暴)fall-through 吃掉每一滴气,
        永远攒不出 250 气 —— 这里按占比/气缺口动态截断低优先兵种。
        阈值 = flows.yml 的 save_up(气缺口,0=关);单兵种配方无需处理直接返回。
        E3c:pivot 反空军混编兵种(STALKER)走 exempt 永不截断 —— 它是保命的防空,
        不是副 C(敌 6 腐化时被截断 = 零对空团灭)。
        O155: force_gap 覆盖 flow.save_up，用于 carrier 配额窗口强制憋气。
        """
        gap = force_gap if force_gap is not None else self._flow.save_up
        if not gap or len(spawn) < 2:
            return spawn
        pv = self._flow.pivot
        exempt = {
            uid
            for name in (pv.anti_air_units if pv else ())
            if (uid := getattr(UnitID, name, None)) is not None and uid in spawn
        }
        # E3e:保底兵种同样 exempt(保命不截断,与反空军同原则)
        pf = self._flow.pre_fleet
        if pf is not None:
            floor_uid = getattr(UnitID, pf.id_name, None)
            if floor_uid in spawn:
                exempt.add(floor_uid)
            # O134-①:第二保底兵种(追猎)同例 exempt
            if pf.id2:
                floor_uid2 = getattr(UnitID, pf.id2, None)
                if floor_uid2 in spawn:
                    exempt.add(floor_uid2)
        # E9:threat 激活(且非 rush) → 地面防御兵种全部 exempt —— 敌大部队
        # 压境还憋舰队截地面就是裸奔(macro-fix1 实证:敌 20+ 到脸我方 6 叉)。
        # rush 期六连动已全权接管,不叠加。
        if self._threat_active and not self._rush_active:
            exempt |= threat_ground_exemption(spawn, _FLYING_UNITS)
        return save_up_spawn(
            spawn,
            counts={
                uid: self.manager_mediator.get_own_unit_count(unit_type_id=uid)
                for uid in spawn
            },
            affordable={uid: self.ai.can_afford(uid) for uid in spawn},
            resource_gap={
                # E3h:缺口看矿+气两者取大 —— 只看气会在矿瓶颈局把 p1 锁死
                uid: max(
                    0,
                    self.ai.calculate_cost(uid).vespene - self.ai.vespene,
                    self.ai.calculate_cost(uid).minerals - self.ai.minerals,
                )
                for uid in spawn
            },
            buildable={uid: self.ai.tech_ready_for_unit(uid) for uid in spawn},
            max_gap=gap,
            exempt=exempt,
        )

    def _defense_score(self) -> float:
        """O100-② 防御评分口径:地面(叉/追猎)×2 + 就绪塔×3 + 就绪电池×2。
        strong-exit(O100)/扩张门豁免(O105-①)共用。"""
        return (
            2 * (
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
                + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.STALKER)
            )
            + 3 * sum(
                1 for s in self.ai.structures.ready
                if s.type_id == UnitID.PHOTONCANNON
            )
            + 2 * sum(
                1 for s in self.ai.structures.ready
                if s.type_id == UnitID.SHIELDBATTERY
            )
        )

    def _zt_enemy_near_natural(self) -> int:
        """O263-①:最近的空闲扩张点 35 格内敌作战单位数(波次路径踩点检查)。

        无空闲扩张点 → 0(不挡开矿闸,反正也开不了)。
        O263b(o263a 两局 ERROR 实证):基地死光后 townhalls 为空,
        min() 空序列炸 ValueError 整局崩 —— 空列表守卫。"""
        if not self.ai.townhalls:
            return 0
        free = [
            el
            for el in self.ai.expansion_locations_list
            if not self.ai.townhalls.closer_than(5.0, el)
        ]
        if not free:
            return 0
        nat = min(
            free,
            key=lambda el: min(el.distance_to(th) for th in self.ai.townhalls),
        )
        return sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
            and u.position.distance_to(nat) < 35
        )

    def _zt_pocket_expand_target(self):
        """O281(o280 基线复测 0-9 裁决打法上限):ZT 口袋矿选址。

        natural 在 305-320s 死窗波行进路径上,Nexus 建筑期被首波打断/白捐
        (o280 复盘 one_base×2:420s 仍单矿)。首扩(townhalls==1)目标改取
        离敌出生点最远的空闲扩张点;非 ZT / bases>=2 / 敌点未知 / 无空闲点
        → None(调用方退回原 natural 逻辑)。空集合守卫同 O263b。
        O283 推广到 1..max_bases-1 已证伪回退(o283/o284/o285 三个 0-10:
        首扩行为不变、三矿早落但新矿裸奔被小股轮抄,胜场反消失)。"""
        if not (self._opp_race == "zerg" and self._ai_build == "timing"):
            return None
        if self.ai.townhalls.amount != 1:
            return None
        if not self.ai.enemy_start_locations:
            return None
        free = [
            el
            for el in self.ai.expansion_locations_list
            if not self.ai.townhalls.closer_than(5.0, el)
        ]
        # O291(司令观察):传 playable 区域 → 选址加地形分(背靠图缘的
        # 矿点背后墙体天然封口,只需封正面 1-2 个口)。
        _pa = getattr(self.ai.game_info, "playable_area", None)
        _rect = (_pa.x, _pa.y, _pa.width, _pa.height) if _pa is not None else None
        # O328(司令观察+探针取证):开阔度 = pathing grid r=14 环 24 采样
        # (ring_openness 口径),结果随 townhalls==1 全程静态 → 缓存,
        # 本方法每帧被多处调用(开矿闸/防御注册/钉点豁免),缓存后零开销。
        if self._pocket_target_cache is not None and not self.ai.townhalls.closer_than(
            5.0, self._pocket_target_cache
        ):
            return self._pocket_target_cache
        _grid = getattr(self.ai.game_info, "pathing_grid", None)
        _openness = (
            (lambda el, g=_grid: ring_openness(g, el)) if _grid is not None else None
        )
        _target = pick_pocket_expansion(
            free,
            self.ai.enemy_start_locations[0],
            _rect,
            main=self.ai.start_location,
            openness=_openness,
        )
        self._pocket_target_cache = _target
        return _target

    def _zt_enemy_near_expand_target(self) -> int:
        """O281:扩张目标点(口袋矿)35 格内敌作战单位数。

        波压在 natural(波路径)上时口袋矿仍安全,开矿闸应看目标点而不是
        natural —— 否则波一到 natural 开矿永被锁死(o280 one_base 死法)。
        非 ZT 场景退回 _zt_enemy_near_natural(行为不变)。
        O296-②(o295a game_02 实证):35 格半径把主基交战圈也罩进来
        (口袋-主基仅 ~28 格)——敌一波主基,口袋开矿就被锁,激活拖到
        600s 错过 ≤413s 配方窗。收到 20 格:只看口袋矿线/逼近路口的敌,
        主基交战(塔阵接敌)不再锁口袋(O282「敌压主基正是口袋空窗」本意)。"""
        target = self._zt_pocket_expand_target()
        if target is None:
            return self._zt_enemy_near_natural()
        return sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and is_combat_type(u.type_id)
            and u.position.distance_to(target) < 20
        )

    def _zt_fleet_infra_live(self) -> bool:
        """O297:ZT 舰队基建是否已活(SG 就绪 + FB 在场/在建)。

        ZT 的 _fleet_transitioned 永假(transition 禁入,O249b),凡以
        「已转型」为闸的逻辑(O203 rush 纯叉退出/O292 trickle 关闸)对 ZT
        都失效 —— 本方法提供统一的 ZT 实况口径。"""
        return (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.STARGATE
                ]
            )
            and self._structure_present_or_pending(UnitID.FLEETBEACON)
        )

    def _zt_pocket_expand_active(self) -> bool:
        """O282(o281 双 lane 0-9 尸检):口袋矿首扩激活判据。

        o281 实证:口袋矿机制成立(死窗波不再收割,存活 697-949s)但扩张
        拖到 442-671s —— enemy_home/rush 闸在波 305-660s 常闭,holding 随闸
        翻板,矿被塔/地面吃干,窗开放后永远攒不到 400。口袋矿远离主基前线,
        敌压主基正是口袋空窗(塔阵接敌):激活期(窗开放+首塔就绪+口袋点
        无敌+无 Nexus 在途)直接想开,holding 锁死攒钱,目标落成 ≤400s
        (O236 胜负线)。Nexus 一旦在途,holding 由 O54 的 counter/tracker
        条款接管,本判据退出。"""
        if self._zt_pocket_expand_target() is None:
            return False
        # O287(跨 60 局胜/败局支出结构对照):激活窗 280→200 —— 唯一胜局
        # (o282a-g02)的赢面轨迹是 ~180s 起零新增建筑、硬攒到 790 银行,
        # 窗开即拍 Nexus(309s);败局共同点是 190-280s 零星支出(水晶 5-6/
        # 二 forge/塔 2-3)把银行滴干,窗开时 m=20-90。早激活 = 早 holding =
        # 非威胁开销全让位;威胁/rush 例外不变,真波来仍放塔。
        if self.ai.time < 200.0 or self._cannons_ready_peak < 1:
            return False
        if self._zt_enemy_near_expand_target() > 0:
            return False
        if self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0:
            return False
        if self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0:
            return False
        return True

    def _zt_pocket_expand_debug(self) -> None:
        """O283d(o283 双 lane 0-10 排查):口袋激活判据逐子条件节流记账。

        o283 实证:激活旁路整局未触发(二矿走 O251 硬饱和钉点 584s),
        静态读码定位不到哪个子条件为假 —— 运行时记账,10s 一条。"""
        if not (self._opp_race == "zerg" and self._ai_build == "timing"):
            return
        if not (1 <= self.ai.townhalls.amount <= 2):
            return
        if not (270.0 < self.ai.time < 700.0):
            return
        _last = getattr(self, "_o283_dbg_ts", 0.0)
        if self.ai.time - _last < 10.0:
            return
        self._o283_dbg_ts = self.ai.time
        _near_main = sum(
            1 for s in self.ai.structures.ready
            if s.type_id == UnitID.PHOTONCANNON
            and s.position.distance_to(self.ai.start_location) < 25
        )
        self.ai._events.append({
            "t": round(self.ai.time, 1),
            "msg": (
                f"O283d: target={self._zt_pocket_expand_target() is not None}"
                f" cannons_peak={self._cannons_ready_peak}"
                f" near={self._zt_enemy_near_expand_target()}"
                f" counter={self.manager_mediator.get_building_counter[UnitID.NEXUS]}"
                f" tracker={self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)}"
                f" active={self._zt_pocket_expand_active()}"
                f" cn_main={_near_main}"
                f" rush={self._rush_active}/{self._rush_confirmed}"
                f" threat={self._threat_active}"
                f" m={round(self.ai.minerals)}"
            ),
        })

    def _healthy_ready_mining_bases(self, min_slots: int = 15) -> int:
        """O381-③:就绪 Nexus 周围剩余矿工位 >=min_slots 的矿区数。

        只数 ready townhall；在建 Nexus 不提前冒充收入。矿点消失时
        python-sc2 会从 mineral_field 移除；矿点本身的
        ideal_harvesters 实测为 0，因此按实时剩余矿点数×2求位数。
        """
        healthy = 0
        for th in self.ai.townhalls.ready:
            slots = mineral_patch_worker_slots(
                self.ai.mineral_field.closer_than(10.0, th.position).amount
            )
            if slots >= min_slots:
                healthy += 1
        return healthy

    def _min_ready_cannons_per_base(self) -> int:
        """O414:所有就绪基地中最薄的局部就绪炮塔数。"""
        if not self.ai.ready_townhalls:
            return 0
        return min(
            sum(
                1
                for s in self.ai.structures.ready
                if s.type_id == UnitID.PHOTONCANNON
                and s.position.distance_to(th.position) < 12.0
            )
            for th in self.ai.ready_townhalls
        )

    def _terminal_cleanup_production_active(self) -> bool:
        """O416/O503:终结阶段生产层停止扩张/扩产和静态派工。"""
        workers = {UnitID.SCV, UnitID.PROBE, UnitID.DRONE, UnitID.MULE}
        min_time, structure_cap, worker_cap, combat_cap = terminal_cleanup_profile(
            self._opp_race, self._ai_build
        )
        fleet_count = (
            self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.TEMPEST, include_pending=False
            )
            + self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.CARRIER, include_pending=False
            )
        )
        enemy_supply_credited = self._enemy_army_supply_credited()
        credited_corruptors = self._corruptors_credited()
        _townhall_types = {
            UnitID.NEXUS,
            UnitID.COMMANDCENTER,
            UnitID.ORBITALCOMMAND,
            UnitID.PLANETARYFORTRESS,
            UnitID.HATCHERY,
            UnitID.LAIR,
            UnitID.HIVE,
        }
        _known_townhalls = [
            s for s in self.ai.enemy_structures
            if s.type_id in _townhall_types
        ]
        _visible_known_townhalls = sum(
            1 for th in _known_townhalls
            if self.ai.is_visible(th.position)
        )
        active_now = terminal_cleanup_active(
            now=self.ai.time,
            fleet_count=fleet_count,
            enemy_structures=sum(
                1
                for s in self.ai.enemy_structures
                if self.ai.is_visible(s.position)
            ),
            enemy_workers=sum(
                1 for u in self.ai.enemy_units if u.type_id in workers
            ),
            enemy_combat=sum(
                1
                for u in self.ai.enemy_units
                if not u.is_structure
                and u.type_id not in workers
                and is_combat_type(u.type_id)
            ),
            enemy_army_supply_credited=enemy_supply_credited,
            credited_corruptors=credited_corruptors,
            min_time=min_time,
            max_structures=structure_cap,
            max_workers=worker_cap,
            max_combat=combat_cap,
        ) and terminal_cleanup_intel_confirmed(
            known_townhalls=len(_known_townhalls),
            visible_known_townhalls=_visible_known_townhalls,
        )
        self._o503_terminal_cleanup_latched = (
            terminal_cleanup_production_latched(
                was_active=self._o503_terminal_cleanup_latched,
                active_now=active_now,
                fleet_count=fleet_count,
                enemy_army_supply_credited=enemy_supply_credited,
                credited_corruptors=credited_corruptors,
            )
        )
        return self._o503_terminal_cleanup_latched

    def _voidray_rebuild_mineral_reserve(self) -> float:
        """O511:虚空基金常态留250；气枯且可扩矿时改留400 Nexus。"""
        max_bases = (
            self._flow.auto_expand.max_bases
            if self._flow.auto_expand is not None
            else None
        )
        return zerg_macro_voidray_rebuild_mineral_reserve(
            fund_active=self._o508_voidray_rebuild_fund_active,
            vespene=self.ai.vespene,
            current_bases=self.ai.townhalls.amount,
            max_bases=max_bases,
            peak_bases=self._peak_townhalls,
            primary_fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
            voidrays_onfield=self.manager_mediator.get_own_unit_count(
                unit_type_id=UnitID.VOIDRAY, include_pending=False
            ),
            nexus_pending=(
                any(not th.is_ready for th in self.ai.townhalls)
                or self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
                or self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0
            ),
        )

    def _first_cannon_route_wait_active(self) -> bool:
        """O527:首塔工人已在途/驻点，无塔基地保留150矿到开工。"""
        _tracker = getattr(
            self.ai, "not_started_but_in_building_tracker", None
        )
        _routes = int(_tracker(UnitID.PHOTONCANNON)) if callable(_tracker) else 0
        _physical_cannons = [
            s for s in self.ai.structures
            if s.type_id == UnitID.PHOTONCANNON
        ]
        _defenseless = sum(
            1 for th in self.ai.ready_townhalls
            if not any(
                s.position.distance_to(th.position) < 12
                for s in _physical_cannons
            )
        )
        return new_base_first_cannon_route_blocks_spending(
            cannon_routes=_routes, defenseless_bases=_defenseless
        )

    def _mining_defense_weight_at(
        self, position, *, include_unready_bases: bool = False
    ) -> float:
        """O537:主基生产区全价；分矿按周围剩余矿物加权。"""
        if position.distance_to(self.ai.start_location) < 25.0:
            return 1.0
        return self._expansion_defense_weight_at(
            position, include_unready_bases=include_unready_bases
        )

    def _expansion_defense_weight_at(
        self, position, *, include_unready_bases: bool = False
    ) -> float:
        """O549:只回答位置是否属于有价值分矿，不套主基25格例外。"""
        _townhalls = (
            self.ai.townhalls
            if include_unready_bases
            else self.ai.ready_townhalls
        )
        _expansions = [
            th for th in _townhalls
            if th.position.distance_to(self.ai.start_location) > 5.0
        ]
        if not _expansions:
            return 0.0
        _nearest = min(
            _expansions, key=lambda th: th.position.distance_to(position)
        )
        if _nearest.position.distance_to(position) >= 12.0:
            return 0.0
        _remaining = sum(
            max(0.0, float(getattr(mf, "mineral_contents", 0.0)))
            for mf in self.ai.mineral_field
            if mf.position.distance_to(_nearest.position) < 12.0
        )
        return mining_base_defense_weight(_remaining)

    def _cannon_ledger(self, *, include_unready_bases: bool) -> float:
        _main = 0.0
        _groups: list[tuple[float, float]] = []
        for cannon in self.ai.structures:
            if cannon.type_id != UnitID.PHOTONCANNON:
                continue
            _weight = self._mining_defense_weight_at(
                cannon.position,
                include_unready_bases=include_unready_bases,
            )
            if cannon.position.distance_to(self.ai.start_location) < 25.0:
                _main += 1.0
            else:
                _groups.append((1.0, _weight))
        _tracked_routes = 0
        for info in self.manager_mediator.get_building_tracker_dict.values():
            if info[TRACKER_ID] != UnitID.PHOTONCANNON:
                continue
            _tracked_routes += 1
            if not info.get(TARGET):
                continue
            _target = Point2(info[TARGET])
            _weight = self._mining_defense_weight_at(
                _target,
                include_unready_bases=include_unready_bases,
            )
            if _target.distance_to(self.ai.start_location) < 25.0:
                _main += 1.0
            else:
                _groups.append((1.0, _weight))
        _unassigned_routes = max(
            0,
            int(
                self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ]
            ) - _tracked_routes,
        )
        return weighted_cannon_ledger(
            main_cannons=_main,
            expansion_groups=_groups,
            unassigned_routes=float(_unassigned_routes),
        )

    def _effective_cannon_ledger(self) -> float:
        """O537:只按当前就绪矿区计算实时防御价值。"""
        return self._cannon_ledger(include_unready_bases=False)

    def _main_production_cannon_ledger(self) -> int:
        """O546/O549:主基独占区实体+定位路线；健康分矿重叠区优先归分矿。"""
        _physical_main = sum(
            1 for cannon in self.ai.structures
            if cannon.type_id == UnitID.PHOTONCANNON
            and cannon.position.distance_to(self.ai.start_location) < 25.0
            and self._expansion_defense_weight_at(
                cannon.position, include_unready_bases=True
            ) <= 0.0
        )
        _tracked_main = 0
        for info in self.manager_mediator.get_building_tracker_dict.values():
            if info[TRACKER_ID] != UnitID.PHOTONCANNON:
                continue
            if not info.get(TARGET):
                continue
            _target = Point2(info[TARGET])
            if (
                _target.distance_to(self.ai.start_location) < 25.0
                and self._expansion_defense_weight_at(
                    _target, include_unready_bases=True
                ) <= 0.0
            ):
                _tracked_main += 1
        return main_production_cannon_ledger(
            physical_main=_physical_main,
            tracked_main=_tracked_main,
        )

    def _committed_cannon_ledger(self) -> float:
        """O541:在建Nexus周围塔按未来健康矿预占投资预算。"""
        return self._cannon_ledger(include_unready_bases=True)

    def _healthy_expansion_equivalents(self) -> float:
        """O537:只按已就绪矿区计算当前健康分矿等价值。"""
        return sum(
            self._mining_defense_weight_at(th.position)
            for th in self.ai.ready_townhalls
            if th.position.distance_to(self.ai.start_location) > 5.0
        )

    def _committed_expansion_equivalents(self) -> float:
        """O542:在建Nexus也提前提供与未来防御承诺同步的预算。"""
        return sum(
            self._mining_defense_weight_at(
                th.position, include_unready_bases=True
            )
            for th in self.ai.townhalls
            if th.position.distance_to(self.ai.start_location) > 5.0
        )

    def _committed_expansion_cannon_deficit(self) -> int:
        """O551:全部当前健康/在建分矿的加权地板缺口，含局部在途。"""
        deficit = 0
        for th in self.ai.townhalls:
            if th.position.distance_to(self.ai.start_location) <= 5.0:
                continue
            weight = self._expansion_defense_weight_at(
                th.position, include_unready_bases=True
            )
            local = sum(
                1 for cannon in self.ai.structures
                if cannon.type_id == UnitID.PHOTONCANNON
                and cannon.position.distance_to(th.position) < 12.0
            ) + self._in_flight_near(
                UnitID.PHOTONCANNON, th.position, radius=12.0
            )
            deficit += weighted_expansion_cannon_deficit(
                defense_weight=weight,
                cannons_ready_or_pending=local,
            )
        return deficit

    def _dynamic_cannon_budget(self) -> int:
        """O537/O542:人口、敌军信用和承诺矿区决定塔投资预算。"""
        if not (self._opp_race == "zerg" and self._ai_build == "macro"):
            return carrier_support_cannon_limit(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
        return dynamic_cannon_budget(
            own_supply=float(self.ai.supply_used),
            enemy_supply_credited=float(self._enemy_army_supply_credited()),
            expansion_equivalents=(
                self._committed_expansion_equivalents()
            ),
        )

    def _dynamic_main_cannon_budget(self) -> int:
        """O546:主基4基础额度叠加双方人口奖金，不吞分矿每矿3的额度。"""
        if not (self._opp_race == "zerg" and self._ai_build == "macro"):
            return 4
        return dynamic_main_cannon_budget(
            own_supply=float(self.ai.supply_used),
            enemy_supply_credited=float(self._enemy_army_supply_credited()),
        )

    def _zerg_macro_frontline_profile(self):
        """返回最靠近敌方的健康分矿及其塔电池承诺/目标。"""
        if not (self._opp_race == "zerg" and self._ai_build == "macro"):
            return None
        focus = self.ai.focused_enemy_start()
        candidates = [
            th for th in self.ai.townhalls
            if th.position.distance_to(self.ai.start_location) > 5.0
            and self._mining_defense_weight_at(
                th.position, include_unready_bases=True
            ) >= 0.5
        ]
        if not candidates:
            return None
        front = min(candidates, key=lambda th: th.position.distance_to(focus))
        weight = self._mining_defense_weight_at(
            front.position, include_unready_bases=True
        )
        cannon_target, battery_target = zerg_macro_frontline_defense_targets(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            current_bases=self.ai.townhalls.amount,
            defense_weight=weight,
            enemy_ground_supply=float(self._visible_enemy_army_supply()),
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
        )
        cannons_placed = sum(
            1 for s in self.ai.structures
            if s.type_id == UnitID.PHOTONCANNON
            and frontline_static_ring_contains(
                s.position.distance_to(front.position)
            )
        )
        batteries_placed = sum(
            1 for s in self.ai.structures
            if s.type_id == UnitID.SHIELDBATTERY
            and frontline_static_ring_contains(
                s.position.distance_to(front.position)
            )
        )
        cannons = frontline_static_committed(
            cannons_placed,
            self._tracker_routes_near(
                UnitID.PHOTONCANNON, front.position, radius=17.0
            ),
        )
        batteries = frontline_static_committed(
            batteries_placed,
            self._tracker_routes_near(
                UnitID.SHIELDBATTERY, front.position, radius=17.0
            ),
        )
        return (
            front,
            (round(front.position.x), round(front.position.y)),
            cannons,
            batteries,
            cannon_target,
            battery_target,
            cannons_placed,
            batteries_placed,
        )

    def _zerg_macro_frontline_expand_blocker(self):
        """O564:返回当前会封锁所有扩张出口的前沿阵地画像。"""
        profile = self._zerg_macro_frontline_profile()
        if profile is None:
            return None
        if zerg_macro_frontline_expand_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            current_bases=self.ai.townhalls.amount,
            cannons_placed=profile[6],
            batteries_placed=profile[7],
            cannon_target=profile[4],
            battery_target=profile[5],
        ):
            return profile
        return None

    def _want_dynamic_expand(self) -> bool:
        """动态开矿是否已触发(配了 max_bases 的流派,rush 内建门)。
        E3k:update 头部算一次,ExpansionController 注册与攒钱预留共用。"""
        self._zt_pocket_expand_debug()  # O283d:激活判据节流记账(排查期)
        _frontline = self._zerg_macro_frontline_expand_blocker()
        if _frontline is not None:
            self._o517_voidray_fund_expand_override = False
            self._o520_voidray_fund_expand_target_bases = None
            if event_throttle_ok(
                self.ai.time,
                getattr(self, "_codrive_front_expand_log_ts", -9999.0),
                30.0,
            ):
                self._codrive_front_expand_log_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "共驾修复:前沿阵地未成暂停扩张"
                        f"(基地={_frontline[1]},落地炮={_frontline[6]}/{_frontline[4]},"
                        f"落地电={_frontline[7]}/{_frontline[5]},"
                        f"含在途={_frontline[2]}/{_frontline[3]})"
                    ),
                })
            return False
        _o510_max_bases = (
            self._flow.auto_expand.max_bases
            if self._flow.auto_expand is not None
            else None
        )
        _o520_expand_due = zerg_macro_voidray_fund_expand_due(
                fund_active=self._o508_voidray_rebuild_fund_active,
                current_bases=self.ai.townhalls.amount,
                max_bases=_o510_max_bases,
                minerals=self.ai.minerals,
                peak_bases=self._peak_townhalls,
                primary_fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
                voidrays_onfield=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.VOIDRAY, include_pending=False
                ),
                nexus_pending=(
                    any(not th.is_ready for th in self.ai.townhalls)
                    or self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
                    or self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0
                ),
                vespene=self.ai.vespene,
                min_local_cannons=self._min_ready_cannons_per_base(),
            )
        self._o520_voidray_fund_expand_target_bases = (
            zerg_macro_voidray_fund_expand_target(
                fund_active=self._o508_voidray_rebuild_fund_active,
                current_bases=self.ai.townhalls.amount,
                current_target=self._o520_voidray_fund_expand_target_bases,
                expand_due=_o520_expand_due,
                vespene=self.ai.vespene,
            )
        )
        self._o517_voidray_fund_expand_override = (
            self._o520_voidray_fund_expand_target_bases is not None
            and self.ai.townhalls.amount
            < self._o520_voidray_fund_expand_target_bases
        )
        if self._o517_voidray_fund_expand_override:
            if event_throttle_ok(
                self.ai.time,
                getattr(self, "_o517_fund_expand_log_ts", -9999.0),
                30.0,
            ):
                self._o517_fund_expand_log_ts = self.ai.time
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O517:虚空基金恢复矿绕过舰队基地帽"
                        f"(基地={self.ai.townhalls.amount},"
                        f"目标={self._o520_voidray_fund_expand_target_bases},"
                        f"矿={self.ai.minerals:.0f},气={self.ai.vespene:.0f})"
                    ),
                })
            return True
        if self._o520_voidray_fund_expand_target_bases is not None:
            # O520:同一基金周期已达到current+1，只维持该目标；基金
            # 结束前禁止继续开第五/第六矿，掉回目标以下仍可恢复。
            return False
        if zerg_macro_voidray_rebuild_blocks_spending(
            self._o508_voidray_rebuild_fund_active,
            "expand",
            minerals=self.ai.minerals,
            mineral_cost=400.0,
            reserve=self._voidray_rebuild_mineral_reserve(),
        ):
            return False
        if zerg_macro_primary_rebuild_blocks_spending(
            self._o523_primary_rebuild_fund_active, "expand"
        ):
            return False
        if self._terminal_cleanup_production_active():
            return False
        if terran_rush_fourth_before_contact_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            current_bases=self.ai.townhalls.amount,
            contact_seen=self._o383_terran_contact_seen,
        ):
            # O387-①(o386b g1):四矿510s落成、死亡球537s到脸，
            # 27s连首塔都来不及完成。三矿先把400矿转舰队/机械台，
            # 接触兑现后立即恢复健康/常态扩张。
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if terran_timing_third_before_immortals_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            current_bases=self.ai.townhalls.amount,
            fleet_beacon_present=self._structure_present_or_pending(
                UnitID.FLEETBEACON
            ),
            immortals_or_pending=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.IMMORTAL, include_pending=False
                )
            ),
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
        ):
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if terran_timing_fourth_before_fleet_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            current_bases=self.ai.townhalls.amount,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
        ):
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if terran_power_fourth_before_fleet_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            current_bases=self.ai.townhalls.amount,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
        ):
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if terran_macro_fourth_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            current_bases=self.ai.townhalls.amount,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
            min_local_cannons=self._min_ready_cannons_per_base(),
        ):
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if zerg_macro_next_expand_defense_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            current_bases=self.ai.townhalls.amount,
            min_local_cannons=self._min_ready_cannons_per_base(),
        ):
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if zerg_macro_expansion_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            current_bases=self.ai.townhalls.amount,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
        ):
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if zerg_rush_late_expand_blocked(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            now=self.ai.time,
            current_bases=self.ai.townhalls.amount,
            enemy_army_supply_credited=self._enemy_army_supply_credited(),
            own_army_supply=self.ai.supply_used - self.ai.supply_workers,
        ):
            # O388-③(o386a g1):945s敌信用86>我军67仍开裸四矿，
            # 400矿+首塔基金恰好撞上1044s腐化/大龙死亡球。
            self._o383_healthy_expand_from_bases = None
            self._o381_healthy_expand_active = False
            return False
        if self._o383_healthy_expand_from_bases is not None:
            if not healthy_expand_latch_active(
                self._o383_healthy_expand_from_bases,
                self.ai.townhalls.amount,
            ):
                self._o383_healthy_expand_from_bases = None
            else:
                # O383-④(o382c g1):健康矿区不足在617s触发后，
                # worker/tracker 使 nexus_pending 翻真，判据下帧反而翻假，
                # O307 便在635/753/831/944s反复撤派。从触发基地数
                # latch 到 Nexus 实体计数+1，期间恒保持扩张与持有。
                self._o381_healthy_expand_active = True
                return True
        self._o381_healthy_expand_active = False
        # O381-③(司令观察):名义三矿不等于健康经济。主矿采干、二矿
        # 只剩 4 个矿工位时，即使 fleet/mineral/saturation 旧门不满足，
        # 也必须提前开四/五矿，维持 2-3 片各 >=15 矿位的就绪矿区。
        _ae_health = self._flow.auto_expand
        if _ae_health is not None and _ae_health.max_bases:
            _nx_in_flight = (
                self.manager_mediator.get_building_counter[UnitID.NEXUS]
                + self.ai.not_started_but_in_building_tracker(UnitID.NEXUS)
                + sum(1 for th in self.ai.townhalls if not th.is_ready)
            )
            _healthy = self._healthy_ready_mining_bases()
            if healthy_mining_expand_needed(
                bases=self.ai.townhalls.amount,
                max_bases=_ae_health.max_bases,
                nexus_pending=_nx_in_flight,
                healthy_ready_bases=_healthy,
                workers=self.ai.supply_workers,
            ):
                self._o381_healthy_expand_active = True
                self._o383_healthy_expand_from_bases = self.ai.townhalls.amount
                if event_throttle_ok(
                    self.ai.time, self._o381_healthy_expand_log_ts, 30.0
                ):
                    self._o381_healthy_expand_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O381:健康矿区不足提前开矿"
                            f"(健康={_healthy},基地={self.ai.townhalls.amount},"
                            f"农={self.ai.supply_workers})"
                        ),
                    })
                return True
            if healthy_mining_sufficient_to_stop_extra(
                bases=self.ai.townhalls.amount,
                healthy_ready_bases=_healthy,
                workers=self.ai.supply_workers,
            ):
                # 四矿且实时仍有2-3片健康矿区时，不再因常态
                # workers/saturation 门追五矿；旧矿采干导致健康不足时
                # 上方健康分支仍会立即开五/六矿。
                return False
        # O369-①a(o368a g2 实证):FB fund-first latch 期三矿+让位 ——
        # g2 矿 5-756 反复被 Nexus/塔/电池/虚空抢走,FB 连钉 12 次
        # 落成 0 次。二矿未成交豁免(Timing 经济命脉,o368a g3 二矿
        # 494s 太晚的教训不动);二矿已成交后 400 矿/座的 Nexus 是
        # FB 300/200 的同台竞争者,latch 解除(FB 落成/threat/stall)
        # 自动恢复。
        if self._fb_bankrupt and self.ai.townhalls.amount >= 2:
            return False
        # O168:8 农民 carrier 核心科技缺失期间禁扩张，避免 Nexus 把
        # CYBERNETICCORE/STARGATE/FLEETBEACON 的资金窗吸干。
        # O216:Zerg Timing 下二矿是生存前提,150s 触发不能被 early_core_missing
        # 阻塞到 300s;Rush/Power/Macro 仍保持原保护。
        if (
            getattr(self, "_early_core_missing", False)
            and not (
                self._opp_race == "zerg" and self._ai_build == "timing"
            )
        ):
            return False
        # O216i(o216h-lane2 game_01 实证):Zerg Timing 首塔未就绪不开矿 ——
        # 196s 派 Nexus 时 0 塔,银行被塔链/科技抽干,Nexus 工人钉点后撤,
        # 306s 波到脸 0 塔被推平(O216a 150s 无防强开教训复现)。防御先行。
        # O315(B 案):O312 的 GW1 替代前提回退 —— 恢复「首塔就绪才开矿」。
        # O334-④(o334 双 lane 实证):O329 速开走 ExpansionController ——
        # 手动 _dispatch_structure(NEXUS, 口袋点) 恒 no_placement(10/10
        # 局哑故障 200-400s),而 ExpansionController(location=口袋点)
        # 实战建成了全部 Nexus;钉点条件成立即「想开」,绕过 O216i
        # 首塔闸(塔链由 O329-③ 随 Nexus 在途铺,不再首塔先行)。
        # O341-①(o340a game_01/05 实证):钉点 latch 生命周期 —— 矿窗
        # 只开一帧(104s 摸到 350 后探机/水晶花到 35-60),EC 非
        # prioritize 要全值 400 永不派工(在途0 持续 300+s);latch
        # 到 Nexus 开工/rush 确认解除,期间「想开」+prioritize 双保。
        if getattr(self, "_o329_latched", False) and (
            self.ai.townhalls.amount >= 2 or self._rush_confirmed
        ):
            self._o329_latched = False
        # O358-⑤(o357 尸检):首塔未落成且 t<330 → 矿门 475→550
        # (400 Nexus + 给首塔留 150;o357 首塔 281-365s 被 233-237s
        # 二矿挤占实证)。验收口径:左上首塔 <300s。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and zt_fast_expand_pin(
                self.ai.time,
                self.ai.minerals,
                self.ai.townhalls.amount,
                self.ai.not_started_but_in_building_tracker(UnitID.NEXUS),
                self._rush_confirmed,
                first_cannon_ready=self._cannons_ready_peak >= 1,
            )
        ):
            return True
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and getattr(self, "_o329_latched", False)
            and self.ai.townhalls.amount == 1
            and not self._rush_confirmed
        ):
            return True
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self._cannons_ready_peak < 1
        ):
            return False
        # O282(o281 双 lane 0-9 尸检):口袋矿首扩激活 → 不看主基前线
        # (enemy_home/rush/transition 闸在波 305-660s 常闭,holding 翻板,
        # 矿被塔/地面吃干,Nexus 拖 442-671s 全在 O236 负侧)。口袋矿远离
        # 前线,敌压主基正是口袋空窗,塔阵接敌与开矿并行。
        if self._zt_pocket_expand_active():
            return True
        # O247(o246 系列 0-15 实证):二矿 400-500s 落成即被 10-27 地面波轮抄,
        # 经济永远起不来;改舰队先行 —— 首舰(Tempest)出场前不开二矿,
        # 舰队掩护下再扩(600s 前后),单矿期矿全给塔/地面/舰队科技。
        # 本门在 O189 强开上游,首舰前 O189 同步不触发(语义一致)。
        # O258-①(o257 双 lane 0-10 尸检):O255-O257 后死窗/波 2-6 可守,
        # 闸改防御驱动(zerg_timing_expand_allowed):t≥340 且非急性窗即放行,
        # 不等首舰 —— O236 对照「二矿 ≤400s=胜、≥500s=负」,原闸把落成压到
        # 518-671s 全在负侧(单矿 22-24 农养不起航母海,舰队 2-3 封顶被磨死)。
        # O262-①(o261 双 lane 0-10 尸检):threat 首波后几乎常驻,闸整局不开
        # (o261a-g01 单矿到 900s);窗提前到 260s 且去 threat 条件(波打主基
        # 正是分矿空窗),家 40 格有敌仍不开。
        if not zerg_timing_expand_allowed(
            self._opp_race == "zerg" and self._ai_build == "timing",
            self._first_fleet_seen(),
            self.ai.time,
            sum(
                1 for u in self.ai.enemy_units
                if not u.is_structure and is_combat_type(u.type_id)
                and u.position.distance_to(self.ai.start_location) < 40
            ),
            self._zt_enemy_near_expand_target(),  # O281:对着首扩目标点(口袋矿)
            self._cannons_ready_peak,
            # O315(B 案,司令 2026-08-17 拍板):O312 的 200s 窗/GW1 前提
            # 回退(280s/首塔)—— A 案三轮 Harder 0+1+0/15 未跑赢基线:
            # 单矿经济撑不起[nexus+forge+塔+农民+8叉]三线投入,波窗
            # 恰在投入期。防守总量优先,二矿回首波后(~350s)。
            # O320-③:slow 档(敌开矿优先,波 ≥440s)窗提前 200s ——
            # A 案资产的情报驱动版:早开矿只在慢波判决后启用。
            at=(200.0 if getattr(self, "_zt_wave_mode", None) == "slow" else 280.0),
        ):
            return False
        ae = self._flow.auto_expand
        if ae is None or not ae.max_bases:
            return False
        # O183:Zerg Timing/Rush 不能按 210s 抢二矿，先把 400 矿投入防御；
        # Power/Macro 等已验证组合保持原 first_expand_at。
        # O207:Timing 压力比 Rush 晚/轻，允许 240s 启动二矿(仍晚于首波 160-200)，
        # 避免 Paladino 系列 one_base×4 被滚雪球；Rush 保持 300s 先站稳。
        # O215:Timing 二矿仍太晚(430-470s)，降到 180s——首波 160-200s 前 forge+
        # 1-2 塔已就位，180s 开始攒 Nexus 能在 240-280s 落成，比当前 430s+ 早一
        # 个波次周期；Rush 维持 300s 先站稳。
        _first_expand_at = ae.first_expand_at
        if self._opp_race == "zerg" and self._ai_build == "rush":
            _first_expand_at = max(_first_expand_at, 300.0)
        elif self._opp_race == "zerg" and self._ai_build == "timing":
            # O216(o215-vh-zerg-timing 0-9 实证):Timing 二矿仍太晚(373-630s),
            # 降到 180s 让 Nexus 资金窗在首波间隙出现;二矿存活率=胜率。
            # 150s 实证(O216a game_01):forge/首塔尚未就绪,无防御强开被滚雪球,
            # 回调到 180s 等基础防御落位。
            # O315(B 案):O312 的 150s 回退 180s —— A 案三轮实测:早开矿与
            # 首波防守抢同一份钱,波窗(300-330s)恰在投入期,防不住=白搭。
            _first_expand_at = max(_first_expand_at, 180.0)
        # O96(o95 局1 实证):过渡期兵营未到 cap 不开矿 —— 局1 二矿 t≈290
        # 抢走 400 矿,兵营#2 拖到 t≈280,单兵营 7 叉迎 30-supply 波。
        # 「已有+在建」口径与 _build_extra_production 同源。
        tr = self._flow.transition
        if tr is not None:
            _gw = (
                len(self.manager_mediator.get_own_structures_dict[UnitID.GATEWAY])
                + len(self.manager_mediator.get_own_structures_dict[UnitID.WARPGATE])
                + self.manager_mediator.get_building_counter[UnitID.GATEWAY]
            )
            # O191(o190-vh-zerg-rush game_01 实证):Rush transition 中 gateway_cap=3
            # 卡住二矿——单矿要同时造 3 个兵营+塔+气矿+科技,400 矿永远攒不出来;
            # 降到 2 让二矿在站稳后能启动,双矿经济支撑地面阶段/舰队转型。
            _expand_gateway_cap = tr.gateway_cap
            # O208:Zerg Timing 混编地面需要更多兵营产能，cap 提到 2；
            # Rush 保持上限 2 避免兵营吞二矿资金。
            if (
                self._transition_active
                and self._opp_race == "zerg"
                and self._ai_build in ("rush", "timing")
            ):
                _expand_gateway_cap = max(min(_expand_gateway_cap, 2), 2)
            # O216:Zerg Timing 下二矿优先于兵营 cap 凑齐——等 2 兵营+2 塔再开矿,
            # 在 timing 局永远凑不齐(首波 160-200s 后到脸,地面/塔钱持续被抽)。
            # Rush 仍保持阻塞,先站稳。
            if (
                transition_expand_blocked(
                    self._transition_active, _gw, _expand_gateway_cap
                )
                and not (
                    self._opp_race == "zerg" and self._ai_build == "timing"
                )
            ):
                return False
            # O100-①(o99 局1/局5 实证):过渡期防御站稳(塔≥2+地面≥8+家 40 格
            # 清净 15s)→ 允许开二矿,不等转舰队 —— 波次 60-90s 一波的局清净
            # 退出门永假,单矿 12-15 农民缓慢必死;双矿地面产能翻倍,要么地面
            # 打死对面,要么攒出退出门。rush 否决旁路(站稳三重门已含敌情)。
            if self._transition_active:
                _clear = (
                    self.ai.time - self._transition_clear_since
                    if self._transition_clear_since is not None
                    else 0.0
                )
                # O105-①b:站稳判定记账(update 头部的扩张攒钱预留读)
                _cannons_ready = sum(
                    1 for s in self.ai.structures.ready
                    if s.type_id == UnitID.PHOTONCANNON
                )
                _ground = (
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.ZEALOT
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.STALKER
                    )
                )
                _enemy_home = sum(
                    1 for u in self.ai.enemy_units
                    if not u.is_structure and is_combat_type(u.type_id)
                    and u.position.distance_to(self.ai.start_location) < 40
                )
                # O204:Zerg Rush 二矿门槛进一步降低:地面 4→2,清净 8s→5s。
                _tr_min_ground = 2 if (
                    self._opp_race == "zerg" and self._ai_build == "rush"
                ) else 4
                _tr_clear_needed = 5.0 if (
                    self._opp_race == "zerg" and self._ai_build == "rush"
                ) else 8.0
                self._tr_expand_ready = transition_expand_ready(
                    True,
                    cannons_ready=_cannons_ready,
                    ground_army=_ground,
                    clear_for=_clear,
                    min_ground=_tr_min_ground,
                    clear_needed=_tr_clear_needed,
                ) or transition_expand_after_first_wave(
                    # O122-②(o121b 实证):清净秒数窗被波次切碎(全系列 0 触发)
                    # —— 见过一波且当前已清 + 塔/地面达标即开,不等秒数
                    True,
                    self._saw_wave and _enemy_home == 0,
                    cannons_ready=_cannons_ready,
                    ground_army=_ground,
                )
                # O149-①(o133-o148 元诊断:二矿存活率=胜率):定时强开 ——
                # t≥210 且首波已清 → 直接开,不等站稳三重门/兵力优势
                # (timing 局清净窗永远不够,触发率≈0 的判据等于没有)
                # O216:Zerg Timing 强开线降到 150s,且放宽到「首波已清 或 时间到
                # 180s」,避免 timing 波连续到脸导致 saw_wave 后 enemy_home 不空、
                # 二矿永远开不出。
                _tr_expand_at = 180.0 if (
                    self._opp_race == "zerg" and self._ai_build == "timing"
                ) else 210.0
                if transition_expand_at_210(
                    self._transition_active,
                    self._saw_wave or (
                        self._opp_race == "zerg"
                        and self._ai_build == "timing"
                        and self.ai.time >= 200.0
                    ),
                    _enemy_home,
                    self.ai.time,
                    at=_tr_expand_at,
                ):
                    self._tr_expand_ready = True
                    return True
                if not self._tr_expand_ready:
                    # O189:Zerg Timing/Rush 在 transition 中常因波次不断、 mineral
                    # 被防御吸干而永远开不出二矿，单矿经济撑不到 fleet 成型。
                    # 兜底：t≥210、仅 1 基地、无 Nexus 在造、矿≥150 时强制开二矿。
                    # O201(o200-vh-zerg-rush 3-7 实证):Lane1 5/5 one_base,240/200
                    # 仍太高;降到 210/150,让二矿资金窗更早出现。
                    # O214:Timing 压力比 Rush 更早更重,再降到 180/100,让二矿
                    # 在首波 160-200s 到来前开始攒/拍,避免单矿被滚雪球。
                    # O216:Timing 降到 180/100,二矿资金窗必须让出来;
                    # 150s 实证 forge/首塔未就绪,回调到 180 等基础防御。
                    # O216g(o216f 尸检:idle_builder NEXUS 42-166 次/局):
                    # 事件只记一次,不再每帧刷屏。
                    # O216h(o216g-lane2 game_01 实证):矿门 300 回调到 150 ——
                    # 威胁期塔链持续抽干银行,300 矿门整局不触发=二矿永远不开;
                    # 配合 F2「Nexus 钉点期间塔链让位」闸,银行 ~12s 攒到 400,
                    # 钉点有界且二矿真正落地。
                    _o189_at = 210.0
                    _o189_minerals = 150.0
                    if self._opp_race == "zerg" and self._ai_build == "timing":
                        _o189_at = 180.0
                        _o189_minerals = 150.0
                    if (
                        self._opp_race == "zerg"
                        and self._ai_build in ("rush", "timing")
                        and self.ai.time >= _o189_at
                        and self.ai.townhalls.amount == 1
                        and self.manager_mediator.get_building_counter[UnitID.NEXUS] == 0
                        and self.ai.minerals >= _o189_minerals
                    ):
                        self._o189_forced_expand = True
                        if not self._o189_logged:
                            self._o189_logged = True
                            self.ai._events.append({
                                "t": round(self.ai.time, 1),
                                "msg": "O189:Zerg rush/timing 单矿太久,强制开二矿",
                            })
                        return True
                    # O204:transition 期强制二矿触发器(与 rush_active 解耦):
                    # 180s 后只要 2 塔就绪、家附近无敌、矿够 450 就强开。
                    if forced_expand_during_transition(
                        True,
                        self.ai.time,
                        _cannons_ready,
                        _enemy_home,
                        self.ai.minerals,
                        self.manager_mediator.get_building_counter[UnitID.NEXUS],
                        self.ai.calculate_cost(UnitID.NEXUS).minerals,
                    ):
                        self.ai._events.append({
                            "t": round(self.ai.time, 1),
                            "msg": "O204:transition 防御站稳,强制开二矿",
                        })
                        return True
                    return False
                _fleet_total = (
                    self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
                    + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
                    + cy_unit_pending(self.ai, UnitID.TEMPEST)
                    + cy_unit_pending(self.ai, UnitID.CARRIER)
                )
                # O186:Zerg Rush 的 transition 延长到 500s,若 max_bases 仍
                # 用 3,bot 会铺 3-4 基地把舰队资金吃光;封顶 2 基地,让资源优先变
                # 成地面防御/兵营/舰队科技。
                # O208:Zerg Timing 需要 3 基地经济支撑 carrier 后期舰队规模，
                # 仅 Rush 锁 2 基地，Timing 保持 flows.yml 的 max_bases(3)。
                _max_bases = ae.max_bases
                if self._opp_race == "zerg" and self._ai_build == "rush":
                    _max_bases = min(_max_bases, 2)
                return should_expand_dynamic(
                    bases=self.ai.townhalls.amount,
                    max_bases=_max_bases,
                    nexus_pending=self.manager_mediator.get_building_counter[
                        UnitID.NEXUS
                    ],
                    supply_workers=self.ai.supply_workers,
                    workers_per_base=ae.when_workers,
                    own_army_supply=self.ai.supply_used - self.ai.supply_workers,
                    enemy_army_supply=self._visible_enemy_army_supply(),
                    advantage_supply=ae.advantage_supply,
                    now=self.ai.time,
                    first_expand_at=_first_expand_at,
                    rush_active=False,  # O100-①:站稳窗内 rush 不否决
                    minerals=self.ai.minerals,
                    fleet_total=_fleet_total,
                )
            self._tr_expand_ready = False
        # O93-B2/O96/O105-①:转舰队后首舰(已出/在产)前不开矿;O105 起防御
        # 评分达标(≥25,strong-exit 同口径)豁免 —— o104 局2:首舰门与
        # strong-exit 接力把扩张连挡 ~260s,单矿被 723 波磨死。
        # 未转舰队 → 走原 O57 门,行为不变。
        if fleet_expand_holds(
            self._fleet_transitioned,
            self._first_fleet_seen(),
            self._defense_score(),
        ):
            return False
        # O57/o172/o175:o172 game_01 实证,FleetBeacon 工人被反复释放导致 pending
        # 为真但实体永远落不了地,原「present_or_pending」门被绕过,三矿照样开。
        # O175 改用 update 头部稳定信号:连续 5s 无真正实体才视为缺失,避免
        # pending 抖动一帧破防。
        # O352-②(o351 18 局尸检):本闸与 O344-② threat 闸串联锁死三矿
        # (FB 重建期 100s+ 内经济硬饱和也不许开)。判据抽纯函数
        # fb_missing_expand_hold:农 ≥28 或 t≥480 豁免(O353-④ 从
        # 40/600 下调 —— 原口径触发时局已崩,28 农 ~450s 即可达)。
        if fb_missing_expand_hold(
            self.ai.townhalls.amount,
            getattr(self, "_fb_truly_missing", False),
            self.ai.supply_workers,
            self.ai.time,
        ):
            return False
        _fleet_total = (
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
            + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
            + cy_unit_pending(self.ai, UnitID.TEMPEST)
            + cy_unit_pending(self.ai, UnitID.CARRIER)
        )
        return should_expand_dynamic(
            bases=self.ai.townhalls.amount,
            max_bases=ae.max_bases,
            nexus_pending=self.manager_mediator.get_building_counter[UnitID.NEXUS],
            supply_workers=self.ai.supply_workers,
            workers_per_base=ae.when_workers,
            own_army_supply=self.ai.supply_used - self.ai.supply_workers,
            enemy_army_supply=self._visible_enemy_army_supply(),
            advantage_supply=ae.advantage_supply,
            now=self.ai.time,
            first_expand_at=_first_expand_at,
            # B1(E9 停开矿的 Macro 适配):rush 恒停开;非 pivot 按 E9 threat 停;
            # pivot 模式 threat 不再停开,改「敌作战单位压到家 40 格 ≥2」才停
            # (rush 同款语义)——threat 在 Macro 局常驻,两轮 bench 二矿 700s+
            # 或开不出(one_base×5,单矿经济是天花板)。E9 塔拉满/地面混编不变。
            rush_active=expansion_blocked(
                rush_active=self._rush_active,
                threat_active=self._threat_active,
                pivot_active=self._pivot_tempest_mode(),
                enemy_near_home=sum(
                    1
                    for u in self.ai.enemy_units
                    if not u.is_structure
                    and is_combat_type(u.type_id)
                    and u.position.distance_to(self.ai.start_location) < 40
                )
                >= 2,
                bases=self.ai.townhalls.amount,  # O29:首扩(bases<=1)放行
            ),
            minerals=self.ai.minerals,
            fleet_total=_fleet_total,
        )

    def _auto_expand(self, macro_plan: MacroPlan) -> None:
        """自动开矿(flows.yml auto_expand,缺省关)。两种模式:
        旧式(stalker,没配 max_bases):到 at 秒 或 农民 ≥ when_workers 触发,一次扩到 to 个;
        动态(carrier,配了 max_bases):爆仓(农民 ≥ when_workers×当前基地数)或
        前线优势(我方 army supply ≥ 敌可见 army supply + advantage_supply)时逐矿 +1,
        rush_active 期间不开(E2,司令:有能力开到 4 矿,不设死 2 矿)。
        与司令 expand=yes 杠杆不冲突:到数后自然停。
        E3k:动态路径已上移到 plan 构建处(EC 排 UC 前+prioritize,见 update),
        这里只剩旧式。"""
        ae = self._flow.auto_expand
        if ae is None or ae.max_bases:
            return
        # B7③:rush_active 时禁扩张(动态路径的否决在 should_expand_dynamic,
        # 这里补旧式;stalker 没配 pivot → _rush_active 恒 False,基线行为不变)
        if self._rush_active:
            return
        if self.ai.townhalls.amount >= ae.to:
            return
        triggered = self.ai.time >= ae.at or (
            ae.when_workers and self.ai.supply_workers >= ae.when_workers
        )
        if not triggered:
            return
        macro_plan.add(ExpansionController(to_count=ae.to, max_pending=1))

    def _visible_enemy_army_supply(self) -> float:
        """敌可见作战单位的 supply 合计(E2 优势判据;排除农民/建筑,与 rush 判据同源)。"""
        workers = {UnitID.SCV, UnitID.PROBE, UnitID.DRONE, UnitID.MULE}
        return sum(
            self.ai.calculate_supply_cost(u.type_id)
            for u in self.ai.enemy_units
            if not u.is_structure and u.type_id not in workers
        )

    def _enemy_army_supply_credited(self) -> float:
        """O375-②/④(o374 双 lane 尸检):敌 supply 信用口径 —— 每帧
        喂当帧可见值进 remembered 峰值台账(_o375_supply_peak,
        aa_peak_sticky 粘滞),返回 max(当帧可见, 粘滞峰值)
        (enemy_supply_credited)。o374b g2 实证:O302 commit 后
        3-10s 敌 51-79 supply 才显形,只认当帧 = 波进迷雾即归零;
        o374a 三局塔地板全在波进门后才抬。塔地板预警(O375-②)
        与 combat 出发闸(O375-④)共用本口径(同帧多次调用幂等:
        峰值时刻不后退)。
        O376-③(o375 双 lane 尸检):supply 峰值粘滞窗 60s→120s ——
        60s 窗对 Zerg Rush ~90-120s 波次节奏太短,o375b 出击正撞
        侦察空窗(波离视野 >60s 即归零);120s 覆盖一个完整波次周
        期。AA 粘滞窗(combat _o374_aa_peak)不动,60s 已验证。"""
        _vis = self._visible_enemy_army_supply()
        self._o375_supply_peak, self._o375_supply_peak_at = aa_peak_sticky(
            self.ai.time,
            _vis,
            self._o375_supply_peak,
            self._o375_supply_peak_at,
            window=terran_timing_supply_sticky_window(
                self._opp_race, self._ai_build
            ),
        )
        return enemy_supply_credited(_vis, self._o375_supply_peak)

    def _corruptors_credited(self) -> int:
        """O422:生产配方共用180s腐化信用，跨越Macro迷雾视野洞。"""
        visible = sum(
            1 for u in self.ai.enemy_units
            if u.type_id == UnitID.CORRUPTOR
        )
        (
            self._o422_corruptor_peak,
            self._o422_corruptor_peak_at,
        ) = aa_peak_sticky(
            self.ai.time,
            visible,
            self._o422_corruptor_peak,
            self._o422_corruptor_peak_at,
            window=zerg_macro_corruptor_sticky_window(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
            ),
        )
        return max(visible, self._o422_corruptor_peak)

    def _visible_enemy_army_count(self) -> int:
        """敌可见作战单位数(E2 分矿塔数估算;口径同 _visible_enemy_army_supply)。"""
        workers = {UnitID.SCV, UnitID.PROBE, UnitID.DRONE, UnitID.MULE}
        return sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and u.type_id not in workers
        )

    def _ensure_townhall(self) -> None:
        """保底主基地(Q4,全流派):基地被打爆到 0 时,出生点矿区还有价值(有矿)且脚下
        没敌军 → 立刻重建。没基地=没农民=慢性死亡;在建/已有/矿干/被压则 no-op。"""
        if self.ai.townhalls.amount > 0:
            return
        if self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0:
            return
        if not self.ai.can_afford(UnitID.NEXUS):
            return
        minerals_left = sum(
            mf.mineral_contents
            for mf in self.ai.mineral_field.closer_than(10, self.ai.start_location)
        ) if self.ai.mineral_field else 0
        if minerals_left <= 0:
            # O15:主矿已干 → 不在原地重建,交 ExpansionController 找新矿点
            self.ai.register_behavior(
                ExpansionController(to_count=1, max_pending=1)
            )
            return
        if any(
            not u.is_structure
            and u.position.distance_to(self.ai.start_location) < 15
            for u in self.ai.enemy_units
        ):
            return  # 出生点被压着,重建白送
        # O93(o92 局1 实证):神族落位簿记只有 3x3/2x2 两种尺寸(protobuf 求解器
        # 不为 5x5 基地生成槽位)—— BuildStructure(NEXUS) 的落位请求恒返回
        # None(warning 刷屏 76 条,重建静默零进展)。走 ExpansionController
        # (自己的扩张选址逻辑,含安全/占位检查),与矿干分支同一路径。
        self.ai.register_behavior(
            ExpansionController(to_count=1, max_pending=1)
        )

    def _build_zerg_queens(self) -> None:
        """每个巢穴配一只女王(需孵化池;由 TechUp/ZERGLING 或 build 杠杆先造出)。
        ⚠️ 只造女王,**没做注卵(inject larva)** —— 注卵是 Zerg 爆兵核心,列 M2 剩余,需跑局。"""
        ai = self.ai
        queen = getattr(UnitID, "QUEEN", None)
        pool = getattr(UnitID, "SPAWNINGPOOL", None)
        if queen is None or pool is None:
            return
        if not self._structure_present_or_pending(pool):
            return  # 没孵化池造不了女王
        have = ai.units(queen).amount + self.manager_mediator.get_building_counter[queen]
        if have >= ai.townhalls.amount:
            return
        for th in ai.townhalls.ready.idle:
            if ai.can_afford(queen):
                th.train(queen)
                break

    def _structure_present_or_pending(self, structure_type: UnitID) -> bool:
        return (
            len(self.manager_mediator.get_own_structures_dict[structure_type]) > 0
            or self.manager_mediator.get_building_counter[structure_type] > 0
        )

    def _fb_ready_to_build(self) -> bool:
        """O197:判断 FleetBeacon 是否已到「该建却还没建」的节点。

        条件：FB 在 core 链上、至少一座星门已就绪、当前没有任何 FB 实体/pending。
        此时再追加 Gateway/塔会抢走 FB 的 300/200 资金窗,导致舰队转型失败。
        """
        if UnitID.FLEETBEACON not in self._flow.core_structure_ids():
            return False
        if self._structure_present_or_pending(UnitID.FLEETBEACON):
            return False
        stargates = self.manager_mediator.get_own_structures_dict[UnitID.STARGATE]
        return any(s.is_ready for s in stargates)

    def _dispatch_structure(
        self,
        sid,
        base_location,
        closest_to=None,
        max_on_route: int = 1,
        needs_power: bool = True,
        allow_borrow: bool = True,
        worker_origin=None,
        wall: bool = False,
        critical: bool = False,
        fb_fund_exempt: bool = False,
        survival_exempt: bool = False,
        rebalance_exempt: bool = False,
        nexus_fund_exempt: bool = False,
    ) -> str:
        """O116-①(o115 局3/局5 实证):BuildStructure 的手动取证版 ——
        落位→选工→下单三段拆开,返回失败环节字符串;成功返回 "dispatched"。

        背景:「钱够槽够电够就是不建」三局实证,BuildStructure 静默返回
        False 无区分度。四类失败:taken(同型已在途)/ tech_not_ready /
        no_placement(落位请求 None)/ no_worker(GATHERING 池被协防+停气
        +建造抽干,select_worker 恒 None —— 局3 首塔 218→266 的主嫌)。
        no_worker 且 allow_borrow → 从停气池借(gas_stop_requisition_ok,
        O365-①:塔/电池/补电不再要求采集池归零;
        借出即从 _gas_stopped_tags 摘除,防 rush 解除的回气循环把建造工
        从建造点拽走)。失败环节由调用方写事件(下轮尸检直接读)。
        """
        _budget_exempt = survival_exempt or rebalance_exempt
        if self._flow.name == "carrier" and sid == UnitID.SHIELDBATTERY:
            anchor = closest_to if closest_to is not None else base_location
            base = min(
                self.ai.townhalls,
                key=lambda th: th.position.distance_to(anchor),
                default=None,
            )
            if base is not None and sum(
                1 for s in self.ai.structures
                if s.type_id == UnitID.SHIELDBATTERY
                and s.position.distance_to(base.position) < 15
            ) + self._pending_near(
                UnitID.SHIELDBATTERY, base.position, 15.0
            ) >= 1:
                return "base_battery_cap"
        if (
            getattr(self, "_carrier_mineral_reserve", False)
            and sid not in (UnitID.PYLON, UnitID.NEXUS)
            and not survival_exempt
            and not self._defense_urgent
        ):
            return "carrier_mineral_reserve"
        # O503:O337/F2/O380 等所有炮塔入口统一服从终结 latch，避免
        # 只包住某个调用方后由另一通道在 O403 后重新派工。
        if (
            sid == UnitID.PHOTONCANNON
            and self._terminal_cleanup_production_active()
        ):
            return "terminal_cleanup"
        if (
            sid == UnitID.PHOTONCANNON
            and self._opp_race == "zerg"
            and self._ai_build == "macro"
            and base_location.distance_to(self.ai.start_location) < 25.0
            and zerg_macro_main_cannon_target(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                target=1,
                main_committed=self._main_production_cannon_ledger(),
                cap=self._dynamic_main_cannon_budget(),
                registration_paths=1,
            ) == 0
        ):
            return "main_dynamic_cap"
        if (
            sid in (UnitID.PHOTONCANNON, UnitID.SHIELDBATTERY)
            and zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active,
                "static",
                minerals=self.ai.minerals,
                mineral_cost=self.ai.calculate_cost(sid).minerals,
                reserve=self._voidray_rebuild_mineral_reserve(),
                survival_static=survival_exempt,
            )
        ):
            return "voidray_rebuild_fund"
        if (
            sid in (UnitID.PHOTONCANNON, UnitID.SHIELDBATTERY)
            and zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "static",
                survival_static=survival_exempt,
            )
        ):
            return "primary_rebuild_fund"
        if sid == UnitID.PHOTONCANNON and (
            zerg_macro_opening_cannon_dispatch_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                physical_cannons=sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.PHOTONCANNON
                ),
                workers_en_route=self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ],
            )
        ):
            return "opening_cannon_serial"
        if sid == UnitID.STARGATE:
            _power_sg_have = (
                len(
                    self.manager_mediator.get_own_structures_dict[
                        UnitID.STARGATE
                    ]
                )
                + self.manager_mediator.get_building_counter[UnitID.STARGATE]
            )
            _power_fleet = (
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            )
            if terran_power_stargate_capped(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                stargates=_power_sg_have,
                fleet_onfield=_power_fleet,
            ):
                return "power_opening_sg_cap"
        # O382-①:基地基金的统一结构漏口。critical 只代表调用方想抢
        # 普通优先级，不代表可以抢 Nexus；基金期仅保基地本身和生存级
        # 静态防御链，BY/SG/FB/GW/Robo/Twilight/气矿等全部返回让位。
        if self._o381_nexus_fund_active and not nexus_fund_exempt and sid not in (
            UnitID.NEXUS,
            UnitID.PYLON,
            UnitID.FORGE,
            UnitID.PHOTONCANNON,
            UnitID.SHIELDBATTERY,
        ):
            return "nexus_fund"
        if zerg_macro_third_fund_blocks_static(
            fund_active=self._o477_third_fund_latched,
            structure_name=sid.name,
            survival_static=survival_exempt,
        ):
            return "third_fund"
        if (
            sid == UnitID.PYLON
            and critical
            and base_location is not None
            and base_location.distance_to(self.ai.start_location) > 5.0
        ):
            _local_pylons_12 = sum(
                1
                for p in self.manager_mediator.get_own_structures_dict[UnitID.PYLON]
                if p.position.distance_to(base_location) < 12.0
            ) + self._in_flight_near(UnitID.PYLON, base_location, radius=12.0)
            _local_pylons_15 = sum(
                1
                for p in self.manager_mediator.get_own_structures_dict[UnitID.PYLON]
                if p.position.distance_to(base_location) < 15.0
            ) + self._in_flight_near(UnitID.PYLON, base_location, radius=15.0)
            _local_pylons = local_defense_pylon_cap_ledger(
                pylons_within_power_radius=_local_pylons_12,
                pylons_within_dispatch_radius=_local_pylons_15,
                survival_exempt=survival_exempt,
            )
            if local_defense_pylon_capped(
                _local_pylons, survival_exempt=survival_exempt
            ):
                return "pylon_local_cap"
        if sid == UnitID.PHOTONCANNON:
            _macro_physical_cannons = cannon_entity_ledger(
                entities=sum(
                    1 for s in self.ai.structures
                    if s.type_id == UnitID.PHOTONCANNON
                ),
                workers_en_route=self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ],
            )
            _macro_cannons_now = (
                self._committed_cannon_ledger()
                if (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                )
                else _macro_physical_cannons
            )
            _o537_dispatch_cap = self._dynamic_cannon_budget()
            if carrier_support_cannon_dispatch_capped(
                active=carrier_support_cannon_cap_active(
                    flow_name=self._flow.name,
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    now=self.ai.time,
                ),
                cannon_entities_and_tracker=_macro_cannons_now,
                survival_exempt=survival_exempt,
                rebalance_exempt=rebalance_exempt,
                cap=_o537_dispatch_cap,
                survival_reserve=carrier_support_cannon_survival_reserve(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    current_bases=self.ai.townhalls.amount,
                    fleet_onfield=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        )
                    ),
                ),
                survival_overflow=(
                    cannon_survival_rebalance_cap(
                        base_cap=0,
                        zero_tower_bases=sum(
                            1
                            for th in self.ai.townhalls
                            if th.position.distance_to(self.ai.start_location) > 5.0
                            and not any(
                                c.type_id == UnitID.PHOTONCANNON
                                and c.position.distance_to(th.position) < 12.0
                                for c in self.ai.structures
                            )
                            and self._in_flight_near(
                                UnitID.PHOTONCANNON,
                                th.position,
                                radius=12.0,
                            ) == 0
                        ),
                        expansion_deficit=(
                            self._committed_expansion_cannon_deficit()
                        ),
                        existing_overage=math.ceil(max(
                            0.0,
                            _macro_cannons_now - _o537_dispatch_cap,
                        )),
                    )
                    if (
                        self._opp_race == "zerg"
                        and self._ai_build == "macro"
                    )
                    else 0
                ),
            ):
                return "carrier_support_cannon_cap"
            if zerg_macro_cannon_dispatch_capped(
                macro_cap_reached=(
                    _macro_cannons_now >= _o537_dispatch_cap
                    if (
                        self._opp_race == "zerg"
                        and self._ai_build == "macro"
                    )
                    else zerg_macro_cannon_capped(
                        opp_race=self._opp_race,
                        ai_build=self._ai_build,
                        fleet_onfield=(
                            self.manager_mediator.get_own_unit_count(
                                unit_type_id=UnitID.TEMPEST,
                                include_pending=False,
                            )
                            + self.manager_mediator.get_own_unit_count(
                                unit_type_id=UnitID.CARRIER,
                                include_pending=False,
                            )
                        ),
                        cannons=_macro_cannons_now,
                    )
                ),
                survival_exempt=_budget_exempt,
            ):
                return "zerg_macro_capped"
        # O383-③(o382d g1):Nexus 成交后的120s先重建核心产能。
        # 新矿零塔的 survival_exempt 首塔保留，第2+塔/电池与研究
        # 让位 BY→SG→FB，防止 47 农+1000气却 0 SG/0 舰队。
        if (
            terran_post_rebuild_recovery_active(
                self._opp_race,
                self.ai.time,
                self._o383_post_rebuild_until,
            )
            and sid in (UnitID.PHOTONCANNON, UnitID.SHIELDBATTERY)
            and not _budget_exempt
        ):
            return "post_rebuild_recovery"
        # O373-③b(o372b g3 实证):仲裁判让位期堵 FB 非 latch 通道
        # —— O370 判了让位,FB 仍经 O110 自救/O360 超时强制等非
        # latch 通道落地(全部过本函数);入口统一读仲裁旗标
        # (_o373_fb_pin_yield,latch 段每帧重算),latch 钉点只在
        # 仲裁放行分支调用,不受影响。
        if sid == UnitID.FLEETBEACON and self._o373_fb_pin_yield:
            return "nexus_yield"
        # O354-④(o353 五局尸检):静态防御封顶 —— 败局塔峰值 8-13 座
        # (≈1950 矿 ≈ 5 艘航母),舰队 ≥4 后仍在补塔。t≥600 且舰队
        # (TEMPEST+CARRIER)≥4 且全局塔 ≥8 → 不再新钉塔(返回 "capped");
        # rush/threat 激活豁免(被骑脸时该补还得补)。集中在本入口,
        # 覆盖 O337 分矿守卫/预置塔链/F2 手动钉点全部塔派工路径。
        if sid == UnitID.PHOTONCANNON and _budget_exempt:
            _survival_cannons_now = (
                len(
                    self.manager_mediator.get_own_structures_dict[
                        UnitID.PHOTONCANNON
                    ]
                )
                + self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ]
            )
            if (
                not (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                )
                and survival_cannon_absolute_capped(_survival_cannons_now)
            ):
                return "capped"
        if sid == UnitID.PHOTONCANNON and not _budget_exempt:
            # O367-⑤a:survival_exempt(新落成基地首座保命塔)豁免下方
            # cannon_capped/cannon_global_capped/fb_fund 三道闸 ——
            # o366 三局丢矿共同死因:F2 target=0(fb_missing 穷局),
            # 落成新矿首塔被基金/钳制闸拦死裸奔(o366b g2 二矿 412s
            # 被 5 蟑螂拔裸矿实证);仅零塔基地首塔走本豁免(判据
            # new_base_survival_cannon_ok),第 2 座起回归常规纪律。
            _physical_cannons_now = (
                len(
                    self.manager_mediator.get_own_structures_dict[
                        UnitID.PHOTONCANNON
                    ]
                )
                + self.manager_mediator.get_building_counter[
                    UnitID.PHOTONCANNON
                ]
            )
            _cannons_now = (
                self._committed_cannon_ledger()
                if (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                )
                else _physical_cannons_now
            )
            _o399_second_base_pinned = (
                any(
                    t.position.distance_to(self.ai.start_location) > 5.0
                    for t in self.ai.townhalls
                )
                or self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
                or self.manager_mediator.get_building_counter[UnitID.NEXUS] > 0
            )
            if terran_timing_cannon_before_second_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                second_base_pinned=_o399_second_base_pinned,
                threat_active=(self._threat_active or self._rush_active),
            ):
                return "timing_second_base_fund"
            if (
                _cannons_now >= 3
                and terran_timing_opening_package_incomplete(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    tempests_or_pending=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST
                        )
                        + cy_unit_pending(self.ai, UnitID.TEMPEST)
                    ),
                    immortals_ready=self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.IMMORTAL, include_pending=False
                    ),
                    threat_active=(self._threat_active or self._rush_active),
                )
            ):
                return "timing_opening_package_cap"
            if terran_precontact_cannon_capped(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                contact_seen=self._o383_terran_contact_seen,
                now=self.ai.time,
                cannons=_cannons_now,
            ):
                return "precontact_cap"
            # O382-⑤(o381b g1 塔峰25):慢性 threat/rush latch 不再
            # 让全局塔无上限增长。本块已由 not survival_exempt 包住，
            # 新矿零塔的首座保命塔仍可突破 18 座绝对顶。
            if (
                self._opp_race == "zerg"
                and self._ai_build == "macro"
                and _cannons_now >= self._dynamic_cannon_budget()
            ):
                return "capped"
            if (
                not (
                    self._opp_race == "zerg"
                    and self._ai_build == "macro"
                )
                and cannon_absolute_capped(_cannons_now)
            ):
                return "capped"
            if not (
                self._opp_race == "zerg"
                and self._ai_build == "macro"
            ) and cannon_capped(
                now=self.ai.time,
                fleet_count=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER
                    )
                ),
                cannons=_cannons_now,
                threat_active=(self._rush_active or self._threat_active),
            ):
                return "capped"
            # O360-③(o359b 尸检):静态防御全局总投资软顶 —— o359b g2
            # 实证 19 座塔 ≈2850 矿 ≈ 7 艘航母;cannon_capped 只管
            # t≥600+舰队≥4 的舰队期,本软顶管全期:ZT 下全局塔 ≥12 且
            # 非 threat/rush → 停钉新塔(任何时段),threat 豁免保留。
            if (
                self._opp_race == "zerg"
                and self._ai_build == "timing"
                and cannon_global_capped(
                    _cannons_now,
                    threat_active=(self._rush_active or self._threat_active),
                )
            ):
                return "capped"
            # O360-②(o359b 尸检):FB 基金窗内第 3+ 座塔让位 —— 塔 150
            # 矿/座正是 FB no_money 的帧级抽水机之一;前 2 座保命塔
            # 照钉,threat 豁免在窗判据上游(fb_fund_window)。
            # O364-②:fb_fund_exempt(在建 Nexus 首座塔)豁免本闸 ——
            # o363a g1 塔链被基金窗压到落成后 272s 实证。
            if fb_fund_cannon_blocked(self._fb_fund_window, _cannons_now) and not fb_fund_exempt:
                return "fb_fund"
        # O354-②(o353 五局尸检):母舰资金窗 —— 窗内新塔/电池钉点让位
        # 母舰 400 矿(母舰 0/5 的死因就是矿被塔/农/O260 每帧吃光);
        # 窗随矿 ≥400 或条件失效自动关。窄域优先级修正,不是资金冻结。
        # O359-④:防御链抑制走 _ms_window_defense(保 O358-③ 的 300
        # 矿底,防 o357a g3 空窗期塔链让位掉四矿);奢侈品抑制(O260/
        # O239/舰队新单/探机)走无矿底的 _ms_window(死锁修复见上)。
        if self._ms_window_defense and sid in (
            UnitID.PHOTONCANNON,
            UnitID.SHIELDBATTERY,
        ):
            return "ms_window"
        # O362-②(o361b g2 僵尸局实证):钉点死锁保险丝 —— critical 钉点族
        # (forge/塔/Nexus/FB)统一过闸:① 释放后 30s 冷却内同型不重钉
        # (防「放→钉→等→放」空转);② 农 <10 时全场最多 1 个钉点
        # (2-3 农全钉点=零收入死锁,g2 三农民 481-832s 轮流钉 FORGE
        # 实证)。非 critical/非族内结构不受影响。
        if critical and sid in _PIN_FUSE_FAMILY:
            if (
                self.ai.time - self._o362_repin_cd.get(sid, -9999.0)
                < _PIN_FUSE_REPIN_CD
            ):
                return "pin_fuse_cd"
            # O363-②b(o362b g2 实证):O307 撤派工后的 60s 防夺回封锁 ——
            # 撤派工 4 次每次 30s 冷却一过被同一钉点夺回,二矿拖到 498s;
            # 封锁期内拒同型重钉,资金/科技链真正解锁一轮。
            if pin_repin_blocked(
                self.ai.time, self._o363_repin_block_until.get(sid)
            ):
                return "pin_fuse_cd"
            _pins_now = sum(
                1
                for _info in self.manager_mediator.get_building_tracker_dict.values()
                if _info[TRACKER_ID] in _PIN_FUSE_FAMILY
            )
            if pin_deadlock_fuse(self.ai.supply_workers, _pins_now + 1, 0.0):
                return "pin_fuse"
        # O568:前沿有带电槽但都在Nexus 12格防区外时，旧路径
        # 会把炮/电落到17-21格外。生存静态先在本地空槽补电，
        # 本地槽带电后才允许派工；后方常态落位不受影响。
        if (
            sid in (UnitID.PHOTONCANNON, UnitID.SHIELDBATTERY)
            and survival_exempt
            and base_location is not None
        ):
            _local_free_static = [
                Point2((x, y))
                for x, y, free in self._free_3x3_slots_at(
                    base_location, BuildingSize.TWO_BY_TWO
                )
                if free and Point2((x, y)).distance_to(base_location) < 12.0
            ]
            _ready_local_pylons = [
                p for p in self.manager_mediator.get_own_structures_dict[
                    UnitID.PYLON
                ]
                if p.is_ready
            ]
            _local_powered_static = sum(
                1 for pos in _local_free_static
                if cy_pylon_matrix_covers(
                    pos,
                    _ready_local_pylons,
                    self.ai.game_info.terrain_height.data_numpy,
                )
            )
            if local_survival_static_power_reanchor_needed(
                survival_static=True,
                is_expansion=(
                    base_location.distance_to(self.ai.start_location) > 5.0
                ),
                local_free_slots=len(_local_free_static),
                local_powered_free_slots=_local_powered_static,
            ):
                _local_power_key = (
                    round(base_location.x), round(base_location.y)
                )
                _local_power_last = getattr(
                    self, "_o571_local_power_pin_at", {}
                )
                if self._in_flight_near(
                    UnitID.PYLON, base_location, radius=12.0
                ) == 0 and local_power_reanchor_dispatch_allowed(
                    now=self.ai.time,
                    last_dispatch_at=_local_power_last.get(
                        _local_power_key, -9999.0
                    ),
                ):
                    _local_anchor = min(
                        _local_free_static,
                        key=lambda pos: pos.distance_to(base_location),
                    )
                    _local_power_rc = self._dispatch_structure(
                        UnitID.PYLON,
                        base_location,
                        closest_to=_local_anchor,
                        needs_power=False,
                        critical=True,
                        max_on_route=99,
                        survival_exempt=True,
                    )
                    if _local_power_rc == "dispatched":
                        if not hasattr(self, "_o571_local_power_pin_at"):
                            self._o571_local_power_pin_at = {}
                        self._o571_local_power_pin_at[
                            _local_power_key
                        ] = self.ai.time
                return "local_power_precheck"
        # O368-③(o367a g1 (162,22) 尸检):SG/FB 钉点前供电预检 ——
        # 带电余=0 且空闲余>0(12 空槽全无电)时,先在空闲槽旁
        # critical 钉一根水晶(needs_power=False),水晶落地前建筑
        # 钉点挂起返回 "power_precheck";把 O348-①/O110 的「失败后
        # 补救」改成「钉点前预检」。o367a g1 实证已有逻辑为何没生效:
        # O110 的贴槽水晶挂在 can_afford(FB) 分支内,no_money 循环
        # (330-362s 起到死)里永不执行,FB no_placement 死等整局。
        # 簿记拿不到槽(_slot_counts_at 的 (99,99,-1))不触发,
        # 几何死槽(空闲余=0)归 O357 换锚管,本预检只补电。
        # O369-③(o368a g1 (162,22) 实证):覆盖清单推广到 needs_power
        # 的防御建筑(PHOTONCANNON/SHIELDBATTERY,2x2 槽)—— g1 首塔
        # O116 not_viable(带电余=0)268-315s 正是被穿窗口,塔钉点
        # 需要同款「先贴槽水晶再钉」;事件 30s 节流(只节流言)。
        if power_precheck_covered(sid.name, needs_power):
            _pc_size = (
                BuildingSize.THREE_BY_THREE
                if sid in (UnitID.STARGATE, UnitID.FLEETBEACON)
                else BuildingSize.TWO_BY_TWO
            )
            _pw, _fr, _ = self._slot_counts_at(base_location, _pc_size)
            if power_precheck_needed(_pw, _fr):
                # O373-①c(o372a g3 的 30 根水晶实证):贴槽水晶 per-base
                # 60s 冷却 + 钉后矿 ≥300 专款下限(矿 <400 不钉,别把
                # FB/塔专款烧成水晶);在途守卫同 O368-③ 原语义。
                _pw_bk = (round(base_location.x), round(base_location.y))
                if self._in_flight_near(
                    UnitID.PYLON, base_location
                ) == 0 and pylon_rescue_pin_ok(
                    self._o373_pylon_pin_at.get(_pw_bk, -9999.0),
                    self.ai.time,
                    self.ai.minerals,
                ):
                    _pw_anchor = pick_slot_anchor(
                        self._free_3x3_slots_at(base_location, _pc_size),
                        (base_location.x, base_location.y),
                    )
                    self._o373_pylon_pin_at[_pw_bk] = self.ai.time
                    self._dispatch_structure(
                        UnitID.PYLON, base_location,
                        closest_to=(
                            Point2(_pw_anchor) if _pw_anchor is not None else None
                        ),
                        needs_power=False, critical=True, max_on_route=99,
                        survival_exempt=survival_exempt,
                    )
                if event_throttle_ok(self.ai.time, self._o368_precheck_log_ts):
                    self._o368_precheck_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O368:{sid.name}钉点供电预检:带电余=0,"
                            f"先钉贴槽水晶(空闲余={_fr})"
                        ),
                    })
                return "power_precheck"
        if self.ai.not_started_but_in_building_tracker(sid) >= max_on_route:
            # O118-②(o117 局1/2/4 实证):taken 快回收 —— 条目工人已死立即清
            # (45s 周期对 190s 死局是 eternity);活着但闲置超 10s(被拽走/
            # 卡死)也清;活着走位中保留。防御窗的塔/科技等不起
            tracker = self.manager_mediator.get_building_tracker_dict
            for tag, info in list(tracker.items()):
                if info[TRACKER_ID] != sid:
                    continue
                w = self.ai.workers.find_by_tag(tag)
                if tracker_entry_stale(
                    w is not None,
                    w.is_idle if w is not None else False,
                    self.ai.time - info[TIME_ORDER_COMMENCED],
                ):
                    self.manager_mediator.get_building_counter[sid] -= 1
                    tracker.pop(tag)
            if self.ai.not_started_but_in_building_tracker(sid) >= max_on_route:
                return "taken"
        if self.ai.tech_requirement_progress(sid) < 0.85:
            return "tech_not_ready"
        # O139-②:O11 撤回冷却接入手动链(此前只 F2 读)—— 撤回后 10s 内
        # 不重派同型,防「派→钉→撤→下帧又派」循环
        # O147-①:关键三件(forge/首塔/GW1)豁免 —— 驻点等钱=钱到立刻开工,
        # 是 forge 准点的关键机制(O118 forge 95-110 靠钉点;O139 禁钉后
        # forge 漂回 125-155、forge→首塔 43s 空档,o146b 局1 实证)
        if not critical and not redispatch_cooled_down(
            getattr(self.ai, "_o11_released_at", {}).get(sid),
            self.ai.time,
            _DEFENCE_REDISPATCH_CD,
        ):
            return "cooldown"
        # O139-①(o137 两 lane 干等事件实证):手动派工链接入收入守卫(与 F2
        # 同判据 dispatch_viable)—— 到位时钱不够就不派(农民继续采矿);
        # O147-①:关键三件豁免(同上)
        if not critical and not dispatch_viable(
            self.ai.minerals,
            self._mineral_income_per_sec(),
            _DEFENCE_WALK_TIME,
            self.ai.calculate_cost(sid).minerals,
        ):
            return "not_viable"
        # O360-①(o359b 尸检):城镇厅(5x5)绕过 ares 落位簿记 —— 神族
        # 簿记只有 2x2/3x3 槽,request_building_placement(NEXUS) 恒
        # warning+None(o359b g1 刷 256 条,O251 钉点恒 no_placement
        # 哑故障;O93/O334-④ 同根因)。城镇厅落在矿点坐标本身
        # (ExpansionController 同款,实战建成了全部 Nexus)。
        if townhall_skips_placement(sid.name):
            placement = base_location
        else:
            placement = self.manager_mediator.request_building_placement(
                base_location=base_location,
                structure_type=sid,
                within_psionic_matrix=needs_power,
                production=False,
                closest_to=closest_to,
                find_alternative=True,
                wall=wall,  # O136-①:坡口墙槽(主坡 3x3/墙位水晶)
            )
        if placement is None:
            return "no_placement"
        worker = self.ai.mediator.select_worker(
            # O119-②a(o118b 局1/局5 实证):入侵期从家里方向(基地中心)
            # 挑建造工,不从坡口入侵路径方向送死;None=落点就近(原行为)
            target_position=worker_origin if worker_origin is not None else placement,
            force_close=True,
        )
        if worker is None and allow_borrow and gas_stop_requisition_ok(
            sid.name,
            not self.manager_mediator.get_unit_role_dict.get(
                UnitRole.GATHERING, set()
            ),
            len(self._gas_stopped_tags),
        ):
            # O116-②:GATHERING 抽干 → 停气池借最近的建造工
            # O365-①(o364b g3 实证):塔/电池/补电不再要求采集池簿记
            # 归零 —— 簿记含气矿工虚高(O347-①),o364b g3 采集池=1
            # (虚)、停气池=63 被整体豁免 → 四矿零塔 no_worker 被抄家。
            # 停气农民在采矿,拉 1 人钉塔不伤停气(gas_stop_requisition_ok)。
            alive = {w.tag: w for w in self.ai.workers}
            candidates = [
                alive[t] for t in self._gas_stopped_tags if t in alive
            ]
            if candidates:
                worker = min(
                    candidates, key=lambda w: w.position.distance_to(placement)
                )
                self._gas_stopped_tags.discard(worker.tag)
        if worker is None and allow_borrow:
            # O346-①(o345 全 6 局实证):E6 撤离池借工 —— 连续小股抄矿
            # 下 E6 池锁 10-23 农(敌 4-16 地面 latch),GATHERING 池
            # 归零、停气池空,分矿补电/钉塔恒 no_worker(最缺塔的
            # 窗口恰恰最没工人);撤离池是离建造点最近的闲工(敌退
            # 前本来就在安全基地等),借出即从 _evac_bases 台账摘除,
            # 防敌退回采循环把建造工拽走(与 O116-② 停气池借用同款)。
            _evac_tags = self.manager_mediator.get_unit_role_dict.get(
                UnitRole.CONTROL_GROUP_ONE, set()
            )
            if _evac_tags:
                alive = {w.tag: w for w in self.ai.workers}
                _evac_cands = [alive[t] for t in _evac_tags if t in alive]
                if _evac_cands:
                    worker = min(
                        _evac_cands,
                        key=lambda w: w.position.distance_to(placement),
                    )
                    for _info in getattr(self.ai, "_evac_bases", {}).values():
                        _info.get("workers", set()).discard(worker.tag)
        if worker is None and allow_borrow:
            # O347-①(o346 多局实证):气矿农民对 ares select_worker
            # 不可见 —— 它只从「矿簇指派且未载货」挑选(resource_manager
            # .py:400),气矿工(常态 6 个)永不入选;「采集池」簿记含
            # 气矿工(虚高),小农经济局(14-17 农:6 气矿+搬运+建造)
            # 可用矿工恒 0 → 分矿补电/forge/塔 no_worker 刷屏,首波
            # 前塔链立不起来(o342-o346 速败系列总根)。直接从气矿
            # 记账里就近摘一个 —— 气矿短期让位防御链(B4③ 停气同
            # 哲学);build_with_specific_worker 接管 role/记账。
            _geyser_tags = self.manager_mediator.get_worker_to_vespene_dict
            _gcands = [w for w in self.ai.workers if w.tag in _geyser_tags]
            if _gcands:
                worker = min(
                    _gcands, key=lambda w: w.position.distance_to(placement)
                )
        if worker is None:
            return "no_worker"
        self.ai.mediator.build_with_specific_worker(
            worker=worker, structure_type=sid, pos=placement
        )
        return "dispatched"

    def _dispatch_pin_reanchor(
        self, sid, base_location, fallback_threshold: int = 1
    ) -> str:
        """O357-①(o356 尸检):死槽拉黑换锚派工 —— _dispatch_structure
        的钉点包装:critical 派工;no_placement 即把当前锚点(坐标
        取整)加进拉黑集,并在该基地空闲 3x3 槽中按「带电优先、离
        致死波入口(主基斜坡口)更近优先」重选新锚(pin_reanchor),
        下次派工显式 closest_to=新锚 —— o355 已查明 ares
        request_building_placement 无 radius 参数,坐标级控制只能
        走 closest_to(任务书方案 a)。
        o356 实证:AbyssalReefLE 右下出生点(50% 概率)主基 forge
        钉点 ~135s 起确定性 no_placement(槽位三值 (0,23,25),多轮
        4/4 局逐帧一致),自救水晶全落地但无效(几何故障不是没电),
        机械台同样三连 no_placement。验收口径:右下 forge 落成
        <150s。纯电问题(带电余=0)仍由 O356-① 自救水晶负责 —
        换锚与补电不冲突(几何走换锚,没电走补电)。
        O358-④(o357 尸检):a) 槽池扩出主基拥挤圈 —— o357a g1
        机械台 5 次换锚全在主基圈(坐标 30-56,116-134)仍
        no_placement,整局机械台=0;候选槽纳入分基/副基槽表
        (reanchor_bases)。b) 换锚 ≥3 次仍 no_placement → 冷却
        60s 放弃 critical 钉点(避免每 30s 节流空转刷屏+占调度,
        g2 958.6s 换锚×5 → 986.9/1123.5s 仍失败实证),冷却期
        返回 "cooldown",60s 后重试(槽位随建筑落成释放)。
        O371-⑤(o370a g3 实证):fallback_threshold 参数 —— O369-④
        默认槽回退的黑名单阈值(默认 1 = O370-④a 原行为,其他
        调用方不变);BY watchdog 传 2 = 首次 no_placement 先走
        O357 换锚重选,二连黑才回退默认槽(修「默认槽黑格时
        换锚被阈值 1 短路、永不换锚死等」)。
        """
        st = self._o357_reanchor.setdefault(
            sid, {"anchor": None, "blacklist": [], "cooldown_until": 0.0}
        )
        # O358-④b:冷却闸 —— 换锚不收敛期不派工不刷屏,60s 后重试
        if self.ai.time < st["cooldown_until"]:
            return "cooldown"
        rc = self._dispatch_structure(
            sid,
            base_location,
            closest_to=(
                Point2(st["anchor"]) if st["anchor"] is not None else None
            ),
            critical=True,
        )
        if rc != "no_placement":
            return rc
        _tried = (
            st["anchor"]
            if st["anchor"] is not None
            else (base_location.x, base_location.y)
        )
        _key = (round(_tried[0]), round(_tried[1]))
        if _key not in st["blacklist"]:
            st["blacklist"].append(_key)
        # O369-④(o368a g1 实证):BY/GATEWAY 等 opener 关键链黑名单
        # ≥2 → 不进 O358-④b 的 60s 冷却,直接回退主基内侧常规槽
        # (ares 默认 placement 通道,不带 closest_to)—— g1 BY 换锚
        # 二连黑后进冷却拖到 221s,237s 狗毒爆破塔时没活到 SG;
        # 60s 冷却对 opener 关键链是死等(科技链全停)。forge 已有
        # O351 主基锚、机械台非 opener 关键链,维持原冷却。
        # O371-⑤:阈值经 fallback_threshold 传入(默认 1=O370-④a;
        # BY watchdog 传 2 = 先换锚重选、二连黑才回退)。
        if reanchor_fallback_default(
            sid.name, len(st["blacklist"]), threshold=fallback_threshold
        ):
            _rc2 = self._dispatch_structure(sid, base_location, critical=True)
            if _rc2 == "dispatched":
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        f"O369:{sid.name}换锚黑{len(st['blacklist'])},"
                        "回退默认槽(不带closest_to)"
                    ),
                })
            return _rc2
        # O358-④b:拉黑 ≥3 次仍 no_placement → 开冷却(60s)
        _cd = reanchor_cooldown_until(len(st["blacklist"]), self.ai.time)
        if _cd is not None:
            st["cooldown_until"] = _cd
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O358:{sid.name}换锚不收敛冷却"
                    f"(黑{len(st['blacklist'])},60s后重试)"
                ),
            })
            return "cooldown"
        _ramp = getattr(self.ai, "main_base_ramp", None)
        if _ramp is None or getattr(_ramp, "top_center", None) is None:
            return rc
        _ready_pylons = [
            s
            for s in self.manager_mediator.get_own_structures_dict[UnitID.PYLON]
            if s.is_ready
        ]
        _heights = self.ai.game_info.terrain_height.data_numpy
        # O358-④a:槽池扩出主基 —— 主基 + 各分基/副基的 3x3 槽表
        _slots = []
        for _bx, _by in reanchor_bases(
            (base_location.x, base_location.y),
            [(th.position.x, th.position.y) for th in self.ai.townhalls],
        ):
            _slots.extend(
                (
                    x, y, free,
                    cy_pylon_matrix_covers(Point2((x, y)), _ready_pylons, _heights),
                )
                for x, y, free in self._free_3x3_slots_at(Point2((_bx, _by)))
            )
        _new = pin_reanchor(
            _slots, (_ramp.top_center.x, _ramp.top_center.y), st["blacklist"]
        )
        if _new is not None and _new != st["anchor"]:
            st["anchor"] = _new
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": (
                    f"O357:{sid.name}死槽换锚(黑{len(st['blacklist'])},"
                    f"新锚=({_new[0]:.0f},{_new[1]:.0f}))"
                ),
            })
        return rc

    def _pin_deadlock_sweep(self) -> None:
        """O362-②(o361b g2 僵尸局实证):钉点死锁保险丝清扫(每帧)。

        对 critical 钉点族(_PIN_FUSE_FAMILY:forge/塔/Nexus/FB)统一过
        pin_deadlock_fuse:
        ① 任一钉点等钱 >60s(TIME_ORDER_COMMENCED 起算,含走位,与
           O349 forge 看门狗同口径)→ 强制释放:清 tracker 条目 +
           building_counter 回退(O118-② 快回收同款),农民回采;
        ② 农 <10 时全场最多 1 个钉点 —— 按等待时长降序留最久的
           (它最接近开工),其余释放。
        释放后记 _o362_repin_cd,30s 内同型不重钉(_dispatch_structure
        的 pin_fuse_cd 闸),防「放→钉→等→放」空转。O349 的 forge
        单点看门狗保留(幂等,条目已被本清扫先清则不触发)。
        O363-②a:等钱时长改读 _o363_pin_since 跨 pop 累计台账 ——
        O307 撤派工(60s 阈抢先于保险丝)/O110 自救/O118-② 快回收
        都会 pop 重挂条目把 TIME_ORDER_COMMENCED 归零,Nexus/FB 钉点
        单条目口径下永远等不到 60s(o362b g2 钉 290s、o362a g1 FB
        等钱 ~200s 无释放实证)。
        """
        tracker = self.manager_mediator.get_building_tracker_dict
        pins = [
            (_tag, _info)
            for _tag, _info in tracker.items()
            if _info[TRACKER_ID] in _PIN_FUSE_FAMILY
        ]
        # O363-②a(o362b g2/o362a g1 实证):跨 pop 累计等钱台账 ——
        # tracker 条目被 O307 撤派工(60s 抢先于保险丝)/O110 自救清
        # 超龄条目/O118-② 快回收 pop 后重挂,TIME_ORDER_COMMENCED
        # 归零,旧口径的 60s 保险丝永不积累(Nexus 钉点 290s/FB 等钱
        # ~200s 无释放实证)。按 sid 记最早挂出时刻,等钱时长跨 pop
        # 累计;tracker 无该型条目(开工/被撤)即销账,下轮重钉重计。
        _pinned_sids = {_info[TRACKER_ID] for _tag, _info in pins}
        for _sid in list(self._o363_pin_since):
            if _sid not in _pinned_sids:
                self._o363_pin_since.pop(_sid)
        for _tag, _info in pins:
            _sid = _info[TRACKER_ID]
            self._o363_pin_since[_sid] = min(
                self._o363_pin_since.get(_sid, _info[TIME_ORDER_COMMENCED]),
                _info[TIME_ORDER_COMMENCED],
            )
        if not pins:
            return
        # 等得最久的排前面(农 <10 收编时留它)
        pins.sort(
            key=lambda kv: self.ai.time - kv[1][TIME_ORDER_COMMENCED],
            reverse=True,
        )
        _workers = self.ai.supply_workers
        _kept = 0
        for _tag, _info in pins:
            _sid = _info[TRACKER_ID]
            # O363-②a:等钱时长读累计台账(跨 pop),不再读单条目
            _waiting = self.ai.time - self._o363_pin_since.get(
                _sid, _info[TIME_ORDER_COMMENCED]
            )
            if pin_deadlock_fuse(_workers, _kept + 1, _waiting):
                self.manager_mediator.get_building_counter[_sid] -= 1
                tracker.pop(_tag)
                self._o363_pin_since.pop(_sid, None)
                self._o362_repin_cd[_sid] = self.ai.time
                if event_throttle_ok(self.ai.time, self._o362_fuse_log_ts):
                    self._o362_fuse_log_ts = self.ai.time
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": (
                            f"O362:钉点保险丝释放={_sid.name}"
                            f"(等钱{_waiting:.0f}s,农{_workers},"
                            f"30s后允许重钉)"
                        ),
                    })
            else:
                _kept += 1

    def _o364_nexus_fund_hold(self) -> bool:
        """O364-①(o363a g3 直接死因):Nexus 资金窗独占期判据 ——
        纯函数 nexus_fund_hold_active 的实例包装。首扩等钱 >60s
        时(O336 分支武装 45s)luxury 钉点族 hold:SG 第 2+ 座/
        FB/风暴/航母(O239/O260/O364-④)/Robo 各钉点调用方读
        本闸;成交(Nexus 开工)/超时/threat 豁免放行。"""
        if self._o381_nexus_fund_active:
            return True
        return nexus_fund_hold_active(
            now=self.ai.time,
            hold_until=self._o364_nexus_fund_hold_until,
            nexus_pending=self.ai.not_started_but_in_building_tracker(UnitID.NEXUS),
            threat_active=(self._rush_active or self._threat_active),
        )

    def _o365_repin_nexus(self, force: bool = False) -> str:
        """O365-③b/③c(o364a g3 实证):假成交/保险丝 pop 后的 Nexus
        重派工 —— 目标选取同 O251(ZT 首扩口袋矿,否则最近空闲点),
        critical 钉点驻点等钱。返回 _dispatch_structure 的 rc 供事件
        取证;pin_fuse_cd(保险丝 30s 冷却)期内返回 "pin_fuse_cd",
        冷却过后调用方的每帧重试自然挂出。
        O370-②b(o369a g3 实证):force=True(消失→重钉循环 >3 轮)
        走 EC 通道 max_on_route=99 强制直钉 —— 循环的放大器正是
        max_on_route=1 被在途条目占满后恒 "taken" 叠加保险丝冷却;
        调用方已先清 _o362_repin_cd/_o363_repin_block_until。
        O374-③a(o373b g3 实证):矿 <400 不派工(返回 "no_money")
        —— g3 循环 6 轮烧 150s,强制直钉(O371-③)第 2 轮起已
        生效仍不收敛:发动机是等钱(银行 20-445 振荡,381.7s 唯一
        一次够 400,20s 内被保命开销吃掉),工人到位没钱,条目
        30-60s 后被 ares 清扫/保险丝 pop,重钉重走空转。矿不够
        不派(O364 hold 资金窗 + O51/O54 holding 让位继续攒),
        够了才钉,钉即开工;循环计数只在「派了工又消失」时涨,
        no_money 期不涨(nexus_repin_afford_ok)。
        O374-③b:force(循环 ≥2 轮)且目标同上轮 → 换矿点(排除
        上轮目标选最近空闲点)—— 同一矿点反复消失(被堵/被压)
        不再死磕;唯一空闲点/目标已变 → 原选取不动。
        O375-⑤a(o374b g3 尸检):force(循环 ≥2 轮)免矿量门 ——
        g3 三轮 no_money 重派工 336→424s 原地空转(银行 88s 没过
        400,保命开销持续吃钱):门后无派工 = 零进展。forced 直接
        驻点等钱成交(max_on_route=99+清保险丝冷却,O370-②b),
        O364/O51/O54 让位继续攒钱,矿到 400 自动开工;与旧驻点
        空转(无强制、被 pop 即 30s 冷却)不同构。"""
        # O567:单矿≤4农时，驻点会抽走最后收入工；先采到400再派。
        if not nexus_recovery_preposition_allowed(
            workers=self.ai.supply_workers,
            minerals=self.ai.minerals,
        ):
            return "low_worker_recovery"
        # O374-③a:矿量门(驻点等钱在本路径已证伪:等钱的条目
        # 被 pop 构成循环,不是「钱到即开工」)
        # O375-⑤a:forced(循环 ≥2 轮)免门 —— no_money 封顶,
        # 不再原地空转(nexus_repin_afford_ok 的 forced 口径)。
        if not nexus_repin_afford_ok(self.ai.minerals, forced=force):
            return "no_money"
        _free = [
            el
            for el in self.ai.expansion_locations_list
            if not self.ai.townhalls.closer_than(5.0, el)
        ]
        if not _free:
            return "no_expansion"
        _target = self._zt_pocket_expand_target() or min(
            _free,
            key=lambda el: min(el.distance_to(th) for th in self.ai.townhalls),
        )
        # O374-③b:循环 ≥2 轮换矿点(排除上轮失败目标)
        _tkey = (round(_target.x), round(_target.y))
        if (
            force
            and self._o374_nexus_last_target is not None
            and _tkey == self._o374_nexus_last_target
            and len(_free) > 1
        ):
            _alt = [
                el
                for el in _free
                if (round(el.x), round(el.y)) != _tkey
            ]
            _target = min(
                _alt,
                key=lambda el: min(
                    el.distance_to(th) for th in self.ai.townhalls
                ),
            )
            _tkey = (round(_target.x), round(_target.y))
        self._o374_nexus_last_target = _tkey
        return self._dispatch_structure(
            UnitID.NEXUS,
            _target,
            critical=True,
            needs_power=False,
            max_on_route=99 if force else 1,
        )

    def _first_cannon_anchor(self):
        """O356-①(o355 尸检):首塔钉点锚点 —— rush_cannon_bypass 派工与
        forge 自救第二根水晶(O356-①b)共用同一钉点源,避免两处各自算
        出不同锚点。None=矿线/坡口都拿不到(调用方退回基地方位)。

        O101-X:锚点=矿线质心(狗绕坡口直进矿线,塔要在矿线);
        O118-③(o117 局1/2/4 实证):再朝远离坡口退 2.5 格 —— 首塔
        建造期 25-29s 被狗两口咬掉三局实证;矿线深处建造期不吃狗,
        成型后射程 7 照样覆盖矿线。无矿线退坡口集结点。
        """
        _ramp = getattr(self.ai, "main_base_ramp", None)
        _mh = self.ai.mineral_field.closer_than(10, self.ai.start_location)
        if _mh and _ramp is not None and getattr(_ramp, "top_center", None):
            _cx = sum(m.position.x for m in _mh) / len(_mh)
            _cy = sum(m.position.y for m in _mh) / len(_mh)
            return Point2(cannon_safe_anchor(
                (_cx, _cy), (_ramp.top_center.x, _ramp.top_center.y)
            ))
        elif _mh:
            return Point2((
                sum(m.position.x for m in _mh) / len(_mh),
                sum(m.position.y for m in _mh) / len(_mh),
            ))
        elif _ramp is not None and getattr(_ramp, "top_center", None) and getattr(_ramp, "bottom_center", None):
            return Point2(defensive_rally_point(
                (_ramp.top_center.x, _ramp.top_center.y),
                (_ramp.bottom_center.x, _ramp.bottom_center.y),
            ))
        return None

    def _in_flight_near(self, sid, pos, radius: float = 15.0) -> int:
        """O345-①(o344 全 6 局实证):目标点附近在途+在建同型建筑数。

        _dispatch_structure 的 taken 判据是全图同型计数 —— 别处在途
        水晶/塔(前线走位水晶可飞 100s+、主基塔链)把分矿钉点恒挡在
        taken(132-800s 全 6 局),分矿无电无塔被 E6「无塔」连抄。
        局部口径:tracker 条目按派工工人当前位置归(走位中工人位置
        即落点近似),在建(已开工)按建筑位置归。
        """
        n = 0
        for _tag, _info in self.manager_mediator.get_building_tracker_dict.items():
            if _info[TRACKER_ID] != sid:
                continue
            w = self.ai.workers.find_by_tag(_tag)
            if w is not None and w.position.distance_to(pos) < radius:
                n += 1
        n += sum(
            1
            for s in self.ai.structures
            if s.type_id == sid
            and not s.is_ready
            and s.position.distance_to(pos) < radius
        )
        return n

    def _tracker_routes_near(self, sid, pos, radius: float = 15.0) -> int:
        """O571:只数未落地tracker路线，不把已出现的在建实体再算2次。"""
        n = 0
        for tag, info in self.manager_mediator.get_building_tracker_dict.items():
            if info[TRACKER_ID] != sid:
                continue
            worker = self.ai.workers.find_by_tag(tag)
            if worker is not None and worker.position.distance_to(pos) < radius:
                n += 1
        return n

    def _slot_counts_at(self, base_location, size) -> tuple[int, int, int]:
        """O114-①(o113 局1 实证):(空闲且带电, 空闲, 总数) 槽口径 ——
        读 placement 簿记 + psionic matrix 过滤。簿记的 available 不含电力
        (局1:余 21/25 全不带电,SG 停滞 6 轮自救空转),下游门(槽让位/
        自救决策)必须读带电口径。簿记拿不到 → (99, 99, -1)(不挡任何闸)。"""
        placements = self.manager_mediator.get_placements_dict
        if not placements:
            return (99, 99, -1)
        bloc = min(
            placements.keys(), key=lambda k: k.distance_to(base_location)
        )
        slots = placements[bloc].get(size, {})
        free = [
            pos
            for pos, v in slots.items()
            if v.get("available") and not v.get("worker_on_route")
        ]
        pylons = self.manager_mediator.get_own_structures_dict[UnitID.PYLON]
        heights = self.ai.game_info.terrain_height.data_numpy
        powered = sum(
            1 for pos in free if cy_pylon_matrix_covers(pos, pylons, heights)
        )
        return (powered, len(free), len(slots))

    def _free_3x3_at(self, base_location) -> int:
        """O112:某基地空闲 3x3 槽数;O114-① 起为**带电**口径(空闲且通电)。"""
        return self._slot_counts_at(base_location, BuildingSize.THREE_BY_THREE)[0]

    def _total_3x3_at(self, base_location) -> int:
        """O112 尸检用:某基地 3x3 槽总数。"""
        placements = self.manager_mediator.get_placements_dict
        if not placements:
            return -1
        bloc = min(
            placements.keys(), key=lambda k: k.distance_to(base_location)
        )
        return len(placements[bloc].get(BuildingSize.THREE_BY_THREE, {}))

    def _main_free_3x3(self) -> int:
        """O112-①:主基空闲 3x3 槽数(_free_3x3_at 的主基便捷口径)。"""
        return self._free_3x3_at(self.ai.start_location)

    def _free_3x3_slots_at(self, base_location, size=None) -> list:
        """O113-①:某基地 3x3 槽 [(x, y, free), ...] —— 贴槽落水晶的锚点源。
        O369-③:size 参数(默认 THREE_BY_THREE 保持旧口径)—— 塔/电池
        钉点的供电预检要贴 2x2 空闲槽落水晶。"""
        if size is None:
            size = BuildingSize.THREE_BY_THREE
        placements = self.manager_mediator.get_placements_dict
        if not placements:
            return []
        bloc = min(
            placements.keys(), key=lambda k: k.distance_to(base_location)
        )
        return [
            (pos.x, pos.y, v.get("available") and not v.get("worker_on_route"))
            for pos, v in placements[bloc].get(size, {}).items()
        ]

    def _fb_safe_anchor(self):
        """O366-①b(o365 双 lane 尸检):FB 派工落点 —— 主基塔阵后方锚。

        o365b 实证:FB 落成 12s 即被蟑螂波顺手拆掉(g2 626.8s/g3
        642.9s)—— 默认落位在基地朝向/坡口侧,敌地面一波就到脸。
        强制选「离主基斜坡口最远的带电 3x3 空闲槽」(fb_safe_anchor,
        槽表与 _dispatch_pin_reanchor 同口径:_free_3x3_slots_at +
        cy_pylon_matrix_covers 电力标注);无带电空闲槽/无坡口信息 →
        None(退回默认落位,别为落点把 FB 卡死)。重建同口径。
        """
        _ramp = getattr(self.ai, "main_base_ramp", None)
        if _ramp is None or getattr(_ramp, "top_center", None) is None:
            return None
        _ready_pylons = [
            s
            for s in self.manager_mediator.get_own_structures_dict[UnitID.PYLON]
            if s.is_ready
        ]
        _heights = self.ai.game_info.terrain_height.data_numpy
        _slots = [
            (
                x, y, free,
                cy_pylon_matrix_covers(Point2((x, y)), _ready_pylons, _heights),
            )
            for x, y, free in self._free_3x3_slots_at(self.ai.start_location)
        ]
        # O371-④(o370a g3 实证):occupied_fallback=True —— 无带电
        # 空闲槽时降级到带电非空闲槽(force place 尝试),FB 整局
        # 悬空(O110 自救 ×8 全落空)不得再发生;全无带电槽仍 None
        # (退回默认落位,原语义)。
        _anchor = fb_safe_anchor(
            _slots, (_ramp.top_center.x, _ramp.top_center.y),
            occupied_fallback=True,
        )
        return Point2(_anchor) if _anchor is not None else None

    async def _build_core_structure(
        self, structure_id: UnitID, base: Point2 | None = None
    ) -> None:
        """Here to prevent repeated logic building core structures.
        O112-②:base 可选指定落位基地(科技落分矿),None=主基(原行为)。

        Parameters
        ----------
        structure_id : UnitTypeId
            What we want to build
        """
        if self._o381_nexus_fund_active:
            return
        if structure_id == UnitID.CYBERNETICSCORE:
            _runner = getattr(self.ai, "build_order_runner", None)
            if build_runner_owns_unique_core(
                runner_present=_runner is not None,
                build_completed=(
                    _runner.build_completed if _runner is not None else True
                ),
                runner_stalled=getattr(self, "_o324_runner_stalled", False),
            ):
                # O394(o393a):Timing flow科技链与Runner同帧各注册一座BY。
                # Runner未完成/未卡死时由Runner独占唯一BY。
                return
        # O216i(o216h-lane2 game_01 实证):Zerg Timing 前期(300s 前)主基 2 塔
        # 未就绪时 STARGATE/FLEETBEACON 让位塔链 —— SG 在 0 塔窗口抢走 150 矿,
        # 306s 波到脸时 0 塔被推平;舰队科技晚 ~60s 不影响成型窗。
        if (
            structure_id in (UnitID.STARGATE, UnitID.FLEETBEACON)
            and self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self.ai.time < 300.0
            and self._cannons_ready_peak < 2
            and not self._fleet_transitioned
        ):
            return
        # O372-③(o371b g2/g3 尸检):主基电力预留 —— 本通道(ares
        # BuildStructure)没有 O368-③ 的钉点前供电预检:g2 SG 停滞
        # O110 自救 ×3(446s 带电余=0)卡到 490s(晚 30-90s)、g3 SG
        # 429.9s(O110×3)实证,带电余=0 时落位静默 None 死等。SG/FB
        # 钉点前带电余=0 且仍有空闲槽 → 先 critical 钉 1 根贴槽水晶
        # (判据 sg_power_reserve_needed 与 _dispatch_structure 预检
        # 同口径合并;在途水晶守卫防重复钉,别重复钉);放在
        # can_afford 门外 —— 没钱等钱期先把电补上,钱到即落。
        if (
            not self._structure_present_or_pending(structure_id)
            and self.ai.tech_requirement_progress(structure_id) >= 1.0
            and power_precheck_covered(structure_id.name, True)
        ):
            _pc_base = base or self.ai.start_location
            _pw, _fr, _ = self._slot_counts_at(
                _pc_base, BuildingSize.THREE_BY_THREE
            )
            if sg_power_reserve_needed(_pw, _fr) and (
                self._in_flight_near(UnitID.PYLON, _pc_base) == 0
            # O373-①c(o372a g3 的 30 根水晶实证):电力预留贴槽水晶
            # 同冷却 —— per-base 60s + 钉后矿 ≥300 专款下限。
            ) and pylon_rescue_pin_ok(
                self._o373_pylon_pin_at.get(
                    (round(_pc_base.x), round(_pc_base.y)), -9999.0
                ),
                self.ai.time,
                self.ai.minerals,
            ):
                _pw_anchor = pick_slot_anchor(
                    self._free_3x3_slots_at(
                        _pc_base, BuildingSize.THREE_BY_THREE
                    ),
                    (_pc_base.x, _pc_base.y),
                )
                self._o373_pylon_pin_at[
                    (round(_pc_base.x), round(_pc_base.y))
                ] = self.ai.time
                self._dispatch_structure(
                    UnitID.PYLON, _pc_base,
                    closest_to=(
                        Point2(_pw_anchor) if _pw_anchor is not None else None
                    ),
                    needs_power=False, critical=True, max_on_route=99,
                )
        if (
            not self._structure_present_or_pending(structure_id)
            and self.ai.tech_requirement_progress(structure_id) >= 1.0
            and self.ai.can_afford(structure_id)
        ):
            self.ai.register_behavior(
                BuildStructure(base or self.ai.start_location, structure_id)
            )

    def _build_probes(
        self, ready_townhalls: Units, hard_floor: bool = False
    ) -> None:
        """Add probes.

        Parameters
        ----------
        ready_townhalls : Units
            Current ready nexuses we can train from.
        """
        # O380-①:经济硬底线必须在所有历史 yield/hold 之前直接成交。
        # 单矿目标 22；Nexus 开工后基地数≥2，目标抬到 40。这里只
        # 绕过策略刹车，钱/人口/空闲 Nexus 三个物理条件仍必须满足。
        if hard_floor:
            _target = min(40, 22 * max(1, self.ai.townhalls.amount))
            if zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active,
                "probe",
                minerals=self.ai.minerals,
                mineral_cost=50.0,
                reserve=self._voidray_rebuild_mineral_reserve(),
            ):
                _target = min(_target, 12)
            if zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "probe"
            ):
                _target = min(_target, 40)
            if (
                self.ai.supply_workers < _target
                and self.ai.can_afford(UnitID.PROBE)
                and self.ai.supply_left > 0
            ):
                for nexus in ready_townhalls.idle:
                    nexus.train(UnitID.PROBE)
            return
        if (
            zerg_macro_voidray_rebuild_blocks_spending(
                self._o508_voidray_rebuild_fund_active,
                "probe",
                minerals=self.ai.minerals,
                mineral_cost=50.0,
                reserve=self._voidray_rebuild_mineral_reserve(),
            )
            and self.ai.supply_workers >= 12
        ):
            return
        if (
            zerg_macro_primary_rebuild_blocks_spending(
                self._o523_primary_rebuild_fund_active, "probe"
            )
            and self.ai.supply_workers >= 40
        ):
            return
        if (
            self._first_cannon_route_wait_active()
            and self.ai.supply_workers >= 40
        ):
            return
        # O236(o229 胜局 vs o234 败局对照):二矿时点 ≤400s=胜、≥500s=负。
        # Nexus 钉点期间探机(50 矿/个)是最大抽血源之一,暂停探机把 400 矿
        # 资金窗让给 Nexus;18+ 农民已够当前矿线, pinning 解除自动恢复。
        # O238(o237-lane1 game_01 实证):钉点反复发生(二矿/三矿/四矿),每次都
        # 停探机 = 累计农民缺口(峰值 44 vs 胜局 63-71)。只限首扩钉点(bases<2),
        # 三矿以上钉点照产探机,经济不再被掐尖。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self.ai.townhalls.amount < 2
            and self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
            and self.ai.workers.amount >= 18
        ):
            return
        # O240:航母攒钱期探机(50 矿/个)同样让位,与产线暂停同口径。
        # O352-①(o351 18 局尸检):气门 800→500 —— 800 在 ZT 局不可达
        # (气峰值常 300-600),探机全程抢矿,航母资金窗永远凑不齐。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and not self._transition_active
            and self.ai.vespene >= 500.0
            and getattr(self, "_fb_entities_now", 0) > 0
            and (
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
                + cy_unit_pending(self.ai, UnitID.CARRIER)
            )
            < max(
                1,
                self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
                // 6,
            )
        ):
            return
        # O225(o222-lane2 game_03 实证):FB 停滞自救 60 次全 no_money ——
        # 探机 35→42 连续训练(50 矿/个)把 FB 的 300 矿资金窗吃光,
        # fleet 0 到 800s 败亡。SG 就绪 + FB 无实体 + 舰队 0 + 农民 ≥28
        # → 暂停探机,矿全部让给 FB(农民 28+ 已超双矿饱和线的 87%)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and getattr(self, "_fb_entities_now", 1) == 0
            and not self._first_fleet_seen()
            and self.ai.workers.amount >= 28
            and any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.STARGATE
                ]
            )
        ):
            return
        # O294-①(o293a game_04 实证):forge 随分矿阵亡后,150 矿重建资金窗
        # 被探机+叉子吃干,塔链 tech_not_ready 80s+、塔 8→0 连锁丢基。
        # 无就绪 forge + 急性防御 + 矿不够 forge → 探机让位资金窗(自校正)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and forge_rebuild_probe_yield(
                forge_ready=any(
                    s.is_ready
                    for s in self.manager_mediator.get_own_structures_dict[
                        UnitID.FORGE
                    ]
                ),
                defense_acute=(self._threat_active or self._rush_active),
                minerals=self.ai.minerals,
                forge_price=self.ai.calculate_cost(UnitID.FORGE).minerals,
            )
        ):
            return
        # O295-③(o294a game_02 实证):O218 追加星门钉点 100+ 帧不落地 ——
        # 钉点无资金预留,150 矿窗被探机(50/个)帧级抢走(与 O236 Nexus
        # 钉点同型)。SG 钉点未开工 + 矿不够 SG → 探机让位资金窗(自校正:
        # SG 开工/矿够即恢复)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and self.ai.not_started_but_in_building_tracker(UnitID.STARGATE) > 0
            and self.ai.minerals
            < self.ai.calculate_cost(UnitID.STARGATE).minerals
        ):
            return
        # O355-①(o354 六局尸检):母舰资金窗内探机(50 矿/个)同样让位 ——
        # o354a g1 窗口开过一次(728.6s),窗口期矿 175→45→5 一路下滑
        # 从未到 400,母舰始终未下单;与 O240/O225 探机让位同口径
        # (农民 ≥28 已超双矿饱和线 87%),窗随矿 ≥400 自动关(自校正)。
        if ms_window_probe_yield(self._ms_window, self.ai.workers.amount):
            return
        # 农民上限随基地数放大：每矿 ~22（16 矿 + 6 气），封顶 70 给军队留供给。
        # 单矿时 22*1=22 与旧行为一致；开二矿后目标自动抬到 44，接着补农民采矿采气。
        _worker_cap = zerg_macro_worker_cap(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            mature_air_fleet=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                ) >= 16
                and self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.VOIDRAY, include_pending=False
                ) >= 8
            ),
        )
        if (
            self.ai.supply_workers
            < min(_worker_cap, 22 * self.ai.townhalls.amount)
            and self.ai.can_afford(UnitID.PROBE)
            and self.ai.supply_left > 0
        ):
            if idle_ths := ready_townhalls.idle:
                for nexus in idle_ths:
                    nexus.train(UnitID.PROBE)

    async def _build_flow_structures(
        self,
        building_counter: dict[UnitID, int],
        structures_dict: dict[UnitID, list[Unit]],
        core_allowed: bool = True,
    ) -> None:
        """按当前流派的 core_structures 爬科技链(flows.yml 配置驱动)。
        core_allowed=False(O43 开矿预留)→ 只补气和 pylon 前置,核心科技让位 Nexus。

        building_counter : Dict[UnitTypeId, int]
            What is currently pending in the building tracker
        structures_dict : Dict[UnitTypeId, Units]
            Data structure of current buildings.
        """
        # 气随基地数放大：每个已建好的基地采满 2 个气矿（吃气大户流派的命脉）。
        # 前期没兵营时先只开 1 个气（保持原起手节奏）。
        # O165:本机 SC2 环境 Protoss 开局只有 8 农民,过早下气矿(24s)会拖慢
        # pylon/gate/cyber 节奏;农民<12 且兵营未好前不开气,把矿留给建筑和农民。
        # ⚠️ structures_dict 是 defaultdict,只要被访问过 key 就会存在,
        # 所以不能用 `UnitID.GATEWAY in structures_dict`,要用 len>0 判断。
        _gateway_present_or_pending = self._structure_present_or_pending(
            UnitID.GATEWAY
        )
        _have_gateway = _gateway_present_or_pending
        if _have_gateway:
            max_gas_buildings = 2 * self.ai.townhalls.ready.amount
        else:
            # O167b:8 农民开局矿极紧，兵营落地前连 1 气都别开，
            # 把 75 矿留给 Pylon/Gateway/Cybercore 科技链。
            max_gas_buildings = 0
        # 核心科技缺失时，carrier 在兵营已承诺且达到农民门槛后允许双气；
        # 其他流派仍遵循原来的 Cybercore / 单气限制。
        if self._early_core_missing:
            if carrier_early_gas_allowed(
                flow_name=self._flow.name,
                gateway_present_or_pending=_gateway_present_or_pending,
                workers=self.ai.supply_workers,
                current_gas_buildings=(
                    self.ai.gas_buildings.amount
                    + building_counter[UnitID.ASSIMILATOR]
                ),
            ):
                max_gas_buildings = 2
            elif self._structure_present_or_pending(UnitID.CYBERNETICSCORE):
                max_gas_buildings = min(max_gas_buildings, 1)
            else:
                max_gas_buildings = 0
        max_gas_buildings = carrier_opening_gas_cap(
            flow_name=self._flow.name,
            normal_target=max_gas_buildings,
            stargate_present_or_pending=self._structure_present_or_pending(
                UnitID.STARGATE
            ),
            fleet_beacon_ready=any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.FLEETBEACON
                ]
            ),
        )
        # O124-②(o123 局1 实证):过渡期不建新气矿 —— 叉海不吃气,
        # 每个气矿 75-150 矿是 forge/GW/叉的钱;退出后自动恢复
        # O187:Zerg Timing/Rush 例外 —— 舰队科技(Stargate/FleetBeacon)需要气,
        # 若 transition 全程锁气,星门永远落不了地,transition 退出后 100-200s
        # 无舰队。允许下气矿但保留 max_gas_buildings 上限,不抢前期防御资金。
        _gas_paused = self._flow.name != "carrier" and transition_pauses_gas(self._transition_active) and not (
            self._opp_race == "zerg" and self._ai_build in ("rush", "timing")
        )
        # O299-③(o298b game_03 实证):rush 确认后 forge/首塔资金窗仍被新
        # 气矿(75 矿/个)抢 —— forge 220s 等钱、首塔 249s 才落成,249s
        # 农民 24→7 崩盘。ZT rush 确认且 forge 未就绪 → 暂停新气矿
        # (75 矿=半个塔/半个 forge),forge 就绪自动恢复。
        # O300-②(o299a game_01 实证):接触确认(~290s)太晚 —— 首塔 203.6s
        # 等钱时双气已在跑(气 444+),确认前资金窗早被吃。扩到 presumed
        # (55s 起):forge 准点(95-110s)时气矿窗本来就在 100s+,误伤极小;
        # forge 晚点时新气矿让位正是本意。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and (self._rush_confirmed or getattr(self, "_presumed_rush", False))
            and not any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[UnitID.FORGE]
            )
        ):
            _gas_paused = True
        if (
            self.ai.gas_buildings.amount < max_gas_buildings
            and not _gas_paused
        ):
            self._build_gas()

        ready_pylons: list[Unit] = [
            p for p in structures_dict[UnitID.PYLON] if p.is_ready
        ]
        if not ready_pylons:
            return

        # O55(o53/o54 连败实证):核心科技「想建建不了」自救 —— TechUp 与
        # _build_core_structure 双双尝试无进展 = 生产区无电(3x3 不在水晶覆盖内,
        # 水晶被 O38 锚去了坡口/矿区)。首个缺失且买得起的科技连续 >20s 无进展
        # → 在科技点补一根水晶恢复供电,之后科技自然能落位。
        # O55b:必须放在 core_allowed 早退之前 —— 开矿持有期(_expand_holding)
        # 冻科技链时也冻了自救,而停滞恰恰常发生在持有期(三矿 pending 期间
        # gateway/CC 双双卡壳,195-394 实证)。
        missing_sid = next(
            (
                sid for sid in self._flow.core_structure_ids()
                # O92:冻结中的建筑不算"缺失"(故意不建,不是停滞)
                if not transition_tech_frozen(self._transition_active, sid.name)
                and not self._structure_present_or_pending(sid)
            ),
            None,
        )
        if (
            missing_sid is not None
            and self.ai.can_afford(missing_sid)
            and missing_sid == getattr(self, "_tech_stall_id", None)
            and self.ai.time - getattr(self, "_tech_stall_since", 0.0) > 20.0
        ):
            self.ai.register_behavior(
                BuildStructure(self.ai.start_location, UnitID.PYLON)
            )
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": f"O55:科技{missing_sid.name}停滞>20s,补供电水晶",
            })
            self._tech_stall_since = self.ai.time  # 一根一根来,过 20s 再评
        else:
            self._tech_stall_id = missing_sid
            self._tech_stall_since = self.ai.time

        # O294-③(o293a game_04 实证):舰队基建(SG 642s/FB 679s 随分矿阵亡)
        # 被拆后到判负 100s+ 零重建 —— 开矿持有冻核心链(core_allowed=False
        # 早退)、FB 重建闸要就绪 SG、威胁让位闸三层堵死,878 气烂银行。
        # ZT 且舰队曾成型(first_fleet_seen=基建曾存在,开局不误触发)→
        # cyber→SG→FB 链式钉点补建,放在 core_allowed 早退之前(同 O55b
        # 理由:冻结期恰恰是最需要自救的窗口)。critical 钉点等钱=钱到即开工;
        # _dispatch_structure 自带 taken/tech 闸,重复调用安全。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and fleet_infra_rebuild_active(self._first_fleet_seen(), self.ai.time)
        ):
            _rebuild_sid = None
            if not self._structure_present_or_pending(UnitID.CYBERNETICSCORE):
                _rebuild_sid = UnitID.CYBERNETICSCORE
            elif not self._structure_present_or_pending(UnitID.STARGATE):
                _rebuild_sid = UnitID.STARGATE
            elif (
                not self._structure_present_or_pending(UnitID.FLEETBEACON)
                and any(s.is_ready for s in structures_dict[UnitID.STARGATE])
            ):
                _rebuild_sid = UnitID.FLEETBEACON
            if _rebuild_sid is not None:
                _rc = self._dispatch_structure(
                    _rebuild_sid, self.ai.start_location, critical=True
                )
                if _rc == "dispatched":
                    self.ai._events.append({
                        "t": round(self.ai.time, 1),
                        "msg": f"O294:舰队基建重建钉点={_rebuild_sid.name}",
                    })

        # O323-②(o322b 三局实证):SG 时点目标化 —— SG 落地 405-623s 方差
        # 过大,每晚 30s 首舰晚一波(舰队真空=中局死因)。ZT 且 t≥300 且
        # cyber 就绪且无 SG → 钉点派工(驻点等钱,钱到即开工),不让 SG
        # 在塔/叉/追猎后面排队等余钱;口袋攒钱期(O323-①)让位 Nexus。
        # O362-③(o361b g1 实证):时间门 300→240 —— g1 build order
        # runner 的 PROBE 尾巴排到 10:00,SG 被拖到 643s;舰队首舰
        # ~425-475s 硬约束下 ZT lane 必须 SG ≤300s。本钉点在
        # core_allowed/_expand_holding 早退之前(独立通道),不被 runner
        # 全局 holding 挡,只需降时间门(diff 最小方案)。
        if (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            and zt_sg_pin_time_ok(self.ai.time)
            and any(
                s.is_ready for s in structures_dict[UnitID.CYBERNETICSCORE]
            )
            and not self._structure_present_or_pending(UnitID.STARGATE)
            and not self._zt_pocket_expand_active()
            # O330-③(o329b game_01 实证):SG 让位扩张 —— 新 opener 无首塔
            # 后「口袋攒钱期」守卫失效,342s 连拍 4 次 SG 抢光二矿资金窗,
            # 单基地到死;2 基地/Nexus 在途放行,单基地硬时限 360s。
            # O363-③(o362a 尸检):t≥240 后连环门豁免 —— SG 钉点 401s 仍
            # 等 Nexus 同 tick 才放行(g3),SG 354-450s 全超 ≤300s 线;
            # t≥240(cyber 就绪在上游)后 SG 与扩张并行预算。
            and sg_pin_expand_ok(
                self.ai.townhalls.amount,
                self.ai.not_started_but_in_building_tracker(UnitID.NEXUS),
                self.ai.time,
            )
            # O333-④(o332b game_05 实证):派工失败 30s 节流 —— 驻点失败
            # (taken/no_placement)每 ~4s 重试连拍 12 次,事件刷屏且
            # 反复抢派工槽。
            and self.ai.time - getattr(self, "_o323_sg_last", 0.0) > 30.0
            # O339-①(o338a game_01 实证):SG 同 SG2 的驻点等钱 pop 循环
            # —— 穷局「成功」派工 4 连(360-450s)零落地(到位→等钱→
            # 10s 僵死 pop→30s 重派),舰队链(SG→FB→首舰)整体晚 ~90s;
            # 买得起才派,派了即开工(O337-③ SG2 同款)。
            and self.ai.can_afford(UnitID.STARGATE)
        ):
            self._o323_sg_last = self.ai.time
            _rc = self._dispatch_structure(
                UnitID.STARGATE, self.ai.start_location, critical=True
            )
            if _rc == "dispatched":
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O323:SG钉点(t≥240+cyber就绪,O362-③)",
                })
            else:
                # O337-③:失败 rc 可见化(同 O334-①;30s 节流已在钉点门上)
                # O349-②(o348 全 6 局 23 次实证):SG no_placement 自救
                # 补电 —— 主基带电 3x3 槽被 GW/core/forge/电池占满时
                # SG 钉点空转(O348-① forge 同型),失败即贴主基钉
                # 一根水晶(自带电源),下轮重试自然有位。
                if _rc == "no_placement":
                    self._dispatch_structure(
                        UnitID.PYLON, self.ai.start_location,
                        needs_power=False, critical=True, max_on_route=99,
                    )
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O323:SG钉点失败={_rc}",
                })
        # O326-②(o325 尸检):SG2 紧随 FB —— 单 SG 出 6 暴风要 ~260s,
        # 舰队 6 艘拖到 950-990s,黄金窗(750-870s)推出时腐化 4-13 已
        # 出场(o325a game_04 实证)。FB 拍下 + 首 SG 就绪 + 气 ≥400 +
        # SG <2 → 钉点第二星门,双 SG 并行把舰队 6 艘提前 ~150s。
        if (
            zerg_sg_pin_lane_active(self._opp_race, self._ai_build)  # O376-①
            and any(s.is_ready for s in structures_dict[UnitID.STARGATE])
            and self._structure_present_or_pending(UnitID.FLEETBEACON)
            and self.ai.vespene >= 400.0
            and (
                len(structures_dict[UnitID.STARGATE])
                + self.manager_mediator.get_building_counter[UnitID.STARGATE]
            ) < 2
            and not self._zt_pocket_expand_active()
            # O327-④(o326a vs o325a 对照):SG2 让位二矿 —— 仍单基地时
            # 要求矿 ≥550(拍完还剩 400 给 Nexus);SG2 的 150 不抢扩张
            # 资金窗(o326a 二矿均值 ~576s vs o325a ~503s,同资金窗挤压)。
            # O333-④(o332b game_03/04 实证):矿 ≥550 替代项去掉(等钱期
            # 矿过 550 是常态,SG2 又插队)+ 派工失败 30s 节流(连拍 19 次)。
            and sg2_pin_economy_ok(self.ai.townhalls.amount, self.ai.minerals)
            # O337-③(o336b game_01 实证):SG2 加可负担门 —— 穷局(矿 <150)
            # 驻点等钱触发「到位→等钱→10s 僵死 pop→30s 重派」循环(489-
            # 639s 七连派 SG2 不落地,工人每轮白走 25s);买得起才派,
            # 派了即开工。失败 rc 簿记(30s 节流已在钉点门上)。
            and self.ai.can_afford(UnitID.STARGATE)
            and self.ai.time - getattr(self, "_o326_sg2_last", 0.0) > 30.0
            # O362-④(o361b 尸检):FB 基金窗内第 2+ 星门让位 —— SG2 的
            # 150 矿+150 气正是 FB 300/200 的同台竞争者(窗零成交共犯);
            # 首座 SG 是 FB 前置,不在本闸管辖区。
            and not fb_fund_sg2_blocked(
                self._fb_fund_window,
                len(structures_dict[UnitID.STARGATE])
                + self.manager_mediator.get_building_counter[UnitID.STARGATE],
            )
            # O368-①b(o367 尸检):FB 破产分支暂停第 2+ 星门(150矿+
            # 150气正是 FB 300/200 的同台竞争者;首座 SG 是 FB 前置,
            # 不在本块管辖区)。
            and not self._fb_bankrupt
            # O364-①:Nexus 资金窗独占期 SG2 钉点 hold(150/150 同台
            # 竞争 Nexus 400 矿窗;首座 SG 不在本块管辖区)
            and not (
                self._o364_nexus_fund_hold()
                and nexus_fund_hold_blocks(
                    "STARGATE",
                    len(structures_dict[UnitID.STARGATE])
                    + self.manager_mediator.get_building_counter[UnitID.STARGATE],
                )
            )
        ):
            self._o326_sg2_last = self.ai.time
            _rc = self._dispatch_structure(
                UnitID.STARGATE, self.ai.start_location, critical=True
            )
            if _rc == "dispatched":
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": "O326:SG2钉点(FB+气400,黄金窗抢时间)",
                })
            else:
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": f"O326:SG2钉点失败={_rc}",
                })

        if not core_allowed:
            # O163(o162-vh-zerg-power game_01 实证):经济开局(CarrierOpener)把
            # first_expand_at 压到 150s,想开矿期间 core_allowed=False 导致 GATEWAY
            # 也被冻结;到 4 分半仍零科技、零兵,被 Power 中局波次直接碾穿。
            # 解冻首 GATEWAY:即使持有期也要拍下兵营,保证起码的地面产能和防御。
            if not self._structure_present_or_pending(UnitID.GATEWAY):
                await self._build_core_structure(UnitID.GATEWAY)
            # O307-①(o306c game_03/05 实证):holding 期放行 CYBERNETICSCORE ——
            # 仅 50 矿(Nexus 的 1/8),却是追猎/星门链总开关;两局败局气烂
            # 700-1300 零追猎。兵营就绪才建(链序不乱),限 Zerg Timing。
            if (
                holding_allows_cyber(
                    self._opp_race == "zerg" and self._ai_build == "timing",
                    any(s.is_ready for s in structures_dict[UnitID.GATEWAY]),
                )
                and not self._structure_present_or_pending(UnitID.CYBERNETICSCORE)
            ):
                await self._build_core_structure(UnitID.CYBERNETICSCORE)
            # O215:Zerg Timing 开矿持有期仍允许 FleetBeacon——Nexus 在建时 FB
            # 被冻是舰队成型过晚的主因。此处只放行 FB,其它核心科技继续让位。
            # O364-①:Nexus 资金窗独占期(O336 等钱 >60s 武装)FB 也
            # hold —— o363a g3 实证 FB 325s 的 300/200 正是挤掉 Nexus
            # 400 矿窗的科技消费之一;成交/45s 超时/threat 放行。
            if self._is_zerg_timing_fb_exempt() and not (
                self._o364_nexus_fund_hold()
                and nexus_fund_hold_blocks("FLEETBEACON", 0)
            ):
                if (
                    not self._structure_present_or_pending(UnitID.FLEETBEACON)
                    and [s for s in structures_dict[UnitID.STARGATE] if s.is_ready]
                ):
                    await self._build_core_structure(UnitID.FLEETBEACON)
            return

        # O186:Zerg Timing/Rush 的 ground_spawn 延长到 500s,若仍冻结星门/航标,
        # 则 transition 退出后要花 100-200s 补舰队科技,被中局波次直接碾穿。
        # 这里改为不冻结舰队科技,仅由 ground_spawn 把舰队单位产出压到 500s,
        # 确保星门/航标提前就绪,transition 一退就能立刻转舰队。
        _zerg_rush_timing_fleet_tech = (
            self._opp_race == "zerg"
            and self._ai_build in ("rush", "timing")
            and self._transition_active
        )
        for structure_id in self._flow.core_structure_ids():
            # O92:过渡形态冻结星门/舰队航标(地面产能优先;CYBERNETICSCORE 保留,
            # 追猎要它)。已 pending 的不取消(冻结只拦新建),转舰队后自动解冻补建。
            # O186:Zerg Timing/Rush 例外——让舰队科技提前落成。
            if (
                transition_tech_frozen(self._transition_active, structure_id.name)
                and not (
                    _zerg_rush_timing_fleet_tech
                    and structure_id.name in ("STARGATE", "FLEETBEACON")
                )
            ):
                # O121-③(o120 局2/3/4 实证):防御评分达标(strong 同口径)→
                # SG 过渡期提前解冻 —— 退出时链上只剩 FB,空窗 190s→~100s;
                # FB 维持冻结(舰队本体不提前,波次资源仍优先生存)
                if not (
                    structure_id == UnitID.STARGATE
                    and transition_stargate_allowed(
                        self._transition_active, self._defense_score()
                    )
                ):
                    continue
            # O127-①(数据终裁,恢复 O118-②):防御紧急且 forge 未拍 →
            # 首兵营让位 forge;forge 一拍下 GW1 即紧随,不互抢
            if (
                structure_id == UnitID.GATEWAY
                and self._flow.transition is not None
                and forge_before_first_gateway(
                    self._defense_urgent,
                    self._structure_present_or_pending(UnitID.FORGE),
                    # O308-①:Zerg Timing 豁免(GW1 先拍,首叉 ~180s)
                    self._opp_race == "zerg" and self._ai_build == "timing",
                )
            ):
                continue
            if structure_id == UnitID.FLEETBEACON:
                # O213:power/macro 风格下,单基地且无 Nexus pending/在建时,
                # FB 让位二矿——O212 Lane1 game_03 实证:FB 抢先派工吸走 300 矿,
                # 首座 Nexus 拖到 466s 才落成,经济崩盘。先把二矿拍下去再舰队。
                if (
                    self._flow.name != "carrier"
                    and
                    self._ai_build in ("power", "macro")
                    and self.ai.townhalls.amount == 1
                    and not self._structure_present_or_pending(UnitID.NEXUS)
                ):
                    continue
                # 特例:tech_requirement_progress 对舰队航标不准,需有就绪星门才建
                # O67(Terran Rush game_01 实证):E9 威胁期 FB(300 矿)让位塔链 ——
                # 敌压境窗口里 FB+追加星门抢光塔钱,0 塔基地被推平(3→2→1 连锁)。
                # O207:FB 已被摧毁且已转舰队时，舰队是唯一翻盘手段，威胁期也
                # 必须重建 FB；F2 目标已被 _fb_waiting 压到保命底限。
                # O209:Zerg Timing 在 transition 内若星门已就绪且 t≥360s，
                # 即使威胁期也允许建 FB——拖延 FB 是导致 FleetBeacon 过晚/不建、
                # 舰队无法成型的主因。 timing 波次间隙足够让 FB 落成。
                _fb_truly_missing = getattr(self, "_fb_truly_missing", False)
                _timing_fb_gate = (
                    self._opp_race == "zerg"
                    and self._ai_build == "timing"
                    and self._transition_active
                    # O216f:科技链 sprint 期间可建后,星门/FB 能提前到 200-250s
                    # 落成;把 FB 门从 280 降到 200,匹配新窗口,避免 FB 被 threat
                    # 门卡到 500s+。
                    and self.ai.time >= 200.0
                )
                if (
                    not self._structure_present_or_pending(UnitID.FLEETBEACON)
                    and [s for s in structures_dict[UnitID.STARGATE] if s.is_ready]
                    and (
                        not tech_yields_to_threat(
                            self._threat_active, self._rush_active
                        )
                        or (self._fleet_transitioned and _fb_truly_missing)
                        or _timing_fb_gate
                    )
                ):
                    # O259(o258 双 lane 0-10 尸检):ZT 直爬路线 FB 帧级抢钱
                    # 连败 —— game_02:FB 380s 起派,no_money 反复,667s 才落
                    # (Nexus/塔/农民每帧抽走 300 矿窗),首舰拖到 788s。
                    # O228 的钉点派工(驻点等钱=钱到立刻开工)从重建窗扩到
                    # ZT 直爬;威胁让位闸(threat/rush)不变。
                    # O276(A 方向结构改):FB 钉点等首艘虚空 —— SG 就绪即钉 FB
                    # 会把 O261 死窗虚空永远堵死(FB pending 整窗);虚空是
                    # 死窗波(零对空)的唯一真实战力。首艘虚空在产/就绪,或
                    # t≥320(等不起的兜底)才钉 FB;舰队成型只晚 ~30s。
                    if self._opp_race == "zerg" and self._ai_build == "timing":
                        _voids_now = (
                            self.manager_mediator.get_own_unit_count(
                                unit_type_id=UnitID.VOIDRAY
                            )
                            + cy_unit_pending(self.ai, UnitID.VOIDRAY)
                        )
                        # O364-①:Nexus 资金窗独占期 FB 钉点 hold
                        if (
                            _voids_now >= 1 or self.ai.time >= 320.0
                        ) and not (
                            self._o364_nexus_fund_hold()
                            and nexus_fund_hold_blocks("FLEETBEACON", 0)
                        ):
                            # O366-①b(o365b 尸检):FB 落点强制主基塔阵
                            # 后方(离斜坡口最远的带电 3x3 槽)—— 默认
                            # 落位被蟑螂波顺手拆(落成 12s 即消失),重建
                            # 同口径(_fb_safe_anchor)。
                            self._dispatch_structure(
                                UnitID.FLEETBEACON,
                                self.ai.start_location,
                                closest_to=self._fb_safe_anchor(),
                                critical=True,
                            )
                    else:
                        await self._build_core_structure(UnitID.FLEETBEACON)
            else:
                await self._build_core_structure(structure_id)

    def _morph_gateways(self) -> None:
        """WARPGATERESEARCH 完成后,把就绪空闲的 gateway 变形为 warpgate。

        关键背景(B2 baseline 0-10 的根因):ares `SpawnController.execute` 在 warpgate
        研究完成后,只要还有就绪空闲的 gateway 就 `return False` —— 主动停产等变形;
        而 vendored ares 全框架**没有**现成的变形行为,不下 MORPH_WARPGATE 的话,
        生产从研究完成那一刻起永久停摆。没研究(默认流派不含该升级)时 no-op。"""
        if UpgradeId.WARPGATERESEARCH not in self.ai.state.upgrades:
            return
        for gateway in self.manager_mediator.get_own_structures_dict[UnitID.GATEWAY]:
            if gateway.is_ready and gateway.is_idle:
                gateway(AbilityId.MORPH_WARPGATE)

    def _build_gas(self, near: Unit | None = None) -> None:
        """在离某个基地最近的空气矿上建一个气矿厂（自动选农民）。含分矿的气矿。
        near: 指定只建该基地 15 格内的气矿(O13 按基地补气);None=全局最近的。
        O26:去掉全局 assimilator!=0 一票否决(原 forcing 串行 → 3 矿双气被锁、
        气断航母补充不上),改由 _ensure_expansion_gas 的 have+pending<2 按基地
        自控 + can_afford 守卫 + assimilator_attempt_stuck 反卡死兜底。"""
        if (
            not self.ai.can_afford(UnitID.ASSIMILATOR)
            or not self.ai.townhalls
            or not carrier_gas_dispatch_allowed(
                flow_name=self._flow.name,
                now=self.ai.time,
                last_dispatch_at=self._o564_last_gas_dispatch_at,
            )
        ):
            return
        ref = near.position if near is not None else self.ai.start_location
        geysers: Units = self.ai.vespene_geyser.filter(
            lambda vg: not self.ai.gas_buildings.closer_than(2, vg)
            and vg.distance_to(ref) < 15
        )
        if not geysers:
            return
        # O504:旧逻辑永远 cy_closest_to(ref, geysers)，第四矿同一气口
        # 1921/1939/2381-2435s 反复黄单，另一个气口从未尝试；后段
        # 气固定35、虚空8→0。按最近尝试时刻轮转双气口。
        _gas_candidates = list(geysers)
        _gas_keys = [
            (round(g.position.x), round(g.position.y))
            for g in _gas_candidates
        ]
        _gas_idx = least_recent_gas_target_index([
            self._o504_gas_target_last.get(k, -9999.0)
            for k in _gas_keys
        ])
        if _gas_idx is None:
            return
        _gas_target = _gas_candidates[_gas_idx]
        if worker := self.ai.mediator.select_worker(target_position=ref):
            self.ai.mediator.build_with_specific_worker(
                worker=worker,
                structure_type=UnitID.ASSIMILATOR,
                pos=_gas_target,
            )
            self._o504_gas_target_last[_gas_keys[_gas_idx]] = self.ai.time
            self._o564_last_gas_dispatch_at = self.ai.time
            self.ai.mediator.assign_role(tag=worker.tag, role=UnitRole.BUILDING)

    def _ensure_expansion_gas(self) -> None:
        """O13:每个就绪基地必须双气满采 —— 气矿优先级高于一切矿物开销(司令拍板),
        每帧在 _build_extra_production/_spend_bank 之前调用,矿再富也得先把气买上。
        反卡死:在建气矿超 45s 没落地(工人被截/建造点被压) → 拆 tracker 重派
        (e3i game_01 实证:二矿 420s 无气,矿 6075 气 0)。rush 期间不调用(可缓)。"""
        # 反卡死:清超龄的在建气矿尝试(镜像 ares 计数维护)
        now = self.ai.time
        tracker = self.manager_mediator.get_building_tracker_dict
        for tag, info in list(tracker.items()):
            if info[TRACKER_ID] == UnitID.ASSIMILATOR and assimilator_attempt_stuck(
                now, info[TIME_ORDER_COMMENCED]
            ):
                self.manager_mediator.get_building_counter[
                    UnitID.ASSIMILATOR
                ] -= 1
                tracker.pop(tag)
        # O165-fix:defaultdict 的 key 被访问过即存在,用 len 判是否存在建筑。
        if (
            len(self.manager_mediator.get_own_structures_dict.get(UnitID.GATEWAY, []))
            == 0
        ):
            return  # 起手单气节奏归 _build_flow_structures,这里只管"有兵营后双气满采"
        if not carrier_opening_gas_needed(
            flow_name=self._flow.name,
            committed_gas=(
                self.ai.gas_buildings.amount
                + self.manager_mediator.get_building_counter[UnitID.ASSIMILATOR]
            ),
            normal_target=2 * self.ai.townhalls.ready.amount,
            stargate_present_or_pending=self._structure_present_or_pending(
                UnitID.STARGATE
            ),
            fleet_beacon_ready=any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.FLEETBEACON
                ]
            ),
        ):
            return
        # 在建气矿的落点(算各基地 pending 数用)
        pending_at = [
            info[TARGET].position
            for info in tracker.values()
            if info[TRACKER_ID] == UnitID.ASSIMILATOR and info.get(TARGET)
        ]
        for th in self.ai.townhalls.ready:
            have = self.ai.gas_buildings.closer_than(15, th).amount
            pending = sum(1 for p in pending_at if th.position.distance_to(p) < 15)
            if have + pending < 2:
                self._build_gas(near=th)
                return

    def _ensure_expansion_pylon(self) -> None:
        """O79(o78d 实证):每个就绪基地保底 2 根 pylon(矿区 12 格内) —— 分矿
        电力基础设施跟 Nexus 走,不等防御注册(t=267)再补(t=290 才有电)。

        分矿恒 0-1 塔悬案的根底层:无电 → within_psionic_matrix 下所有塔落位
        返回 None。防御激活时塔要能立刻起建(t=267 接触前 ~200s 窗 = 4-6 塔,
        晚一秒都是命)。在建(pending)也算数,防每帧重复注册。
        O115-②(o114 局3 实证):在建 Nexus 同步供电 —— 局3 分矿 482 失守时
        0 塔:水晶等 Nexus 落成才开始,再落后 80-100s(工人走路+被截),
        塔链全程没赶上波次。与 Nexus 并行 → 落成即有电、塔立刻起建。
        O168:8 农民 carrier 核心科技缺失期间不铺保底水晶，把矿留给科技链。
        """
        if (
            getattr(self, "_early_core_missing", False)
            and not (
                self._opp_race == "zerg" and self._ai_build == "timing"
            )
        ):
            return
        tracker = self.manager_mediator.get_building_tracker_dict
        pending_at = [
            info[TARGET].position
            for info in tracker.values()
            if info[TRACKER_ID] == UnitID.PYLON and info.get(TARGET)
        ]
        # O115-②:供电目标 = 就绪基地 + 在建 Nexus 落点(并行建,不等落成)
        _targets = [th.position for th in self.ai.townhalls.ready]
        for info in tracker.values():
            if info[TRACKER_ID] == UnitID.NEXUS and info.get(TARGET):
                _targets.append(info[TARGET].position)
        for th_pos in _targets:
            have = self.ai.structures.ready.closer_than(12, th_pos).filter(
                lambda s: s.type_id == UnitID.PYLON
            ).amount
            pending = sum(1 for p in pending_at if th_pos.distance_to(p) < 12)
            if have + pending < 2 and self.ai.can_afford(UnitID.PYLON):
                # O79c:分矿 pylon 朝敌侧落位 —— 塔贴着它建(O38 精神),
                # 既供电又保塔在迎敌正面(不再是矿线背后)。
                _anchor = base_defense_anchor(
                    False,
                    (th_pos.x, th_pos.y),
                    (self.ai.focused_enemy_start().x, self.ai.focused_enemy_start().y),
                )
                self.ai.register_behavior(
                    BuildStructure(
                        th_pos, UnitID.PYLON, max_on_route=1,
                        closest_to=Point2(_anchor) if _anchor else None,
                        find_alternative=True,
                    )
                )

    def _ensure_expansion_wall_gateway(self) -> None:
        """O216:分矿 gateway 堵口——司令指示分矿 ramp 前/路口排一个兵营顶前,
        后方密集光子塔防守。只针对 Zerg Timing(当前最劣对局),在分矿 Nexus
        在建或就绪后,于其迎敌侧补一座 gateway,作为墙体/诱饵让塔集火。
        """
        if self._opp_race != "zerg" or self._ai_build != "timing":
            return
        # O216:即使 early_core_missing 也允许分矿 gateway 堵口,
        # 它与 cybercore/stargate/FB 是并行防御投资,不抢核心科技资金。
        if not self.ai.can_afford(UnitID.GATEWAY):
            return
        # O216c:Nexus 尚未开工时,gateway 150 矿可能把 Nexus 基金从 400+
        # 吃回 250+,导致二矿继续拖延。先保证 Nexus 能落地,再补 gateway。
        _nexus_unstarted = self.ai.not_started_but_in_building_tracker(
            UnitID.NEXUS
        )
        _nexus_price = self.ai.calculate_cost(UnitID.NEXUS).minerals
        if (
            _nexus_unstarted > 0
            and self.ai.minerals < _nexus_price + 150.0
        ):
            return
        # 找分矿落点:就绪基地中离主基最远的,或在建 Nexus 的目标位置
        _targets: list[Point2] = []
        _start = self.ai.start_location
        _ready = sorted(
            [th.position for th in self.ai.townhalls.ready],
            key=lambda p: p.distance_to(_start),
        )
        if len(_ready) >= 2:
            _targets.append(_ready[-1])
        tracker = self.manager_mediator.get_building_tracker_dict
        for info in tracker.values():
            if info[TRACKER_ID] == UnitID.NEXUS and info.get(TARGET):
                _targets.append(info[TARGET].position)
        if not _targets:
            return
        _enemy = self.ai.focused_enemy_start()
        _pending_at = [
            info[TARGET].position
            for info in tracker.values()
            if info[TRACKER_ID] == UnitID.GATEWAY and info.get(TARGET)
        ]
        for th_pos in _targets:
            # 该基地 10 格内是否已有 gateway/warpgate(就绪或在建)
            _have = (
                self.ai.structures.ready.closer_than(10, th_pos).filter(
                    lambda s: s.type_id in (UnitID.GATEWAY, UnitID.WARPGATE)
                ).amount
                + sum(1 for p in _pending_at if th_pos.distance_to(p) < 10)
            )
            # O277-④(司令观察):单兵营堵口挡不住蟑螂大军 —— 兵营血厚便宜,
            # 分矿口墙件 1→2(双兵营+塔阵+电池构成主防区);
            # 多出来的兵营后段照常当产能,不浪费。
            _wall_want = 2 if self.ai.townhalls.ready.amount >= 2 else 1
            if _have >= _wall_want:
                continue
            # O268-①(o267a-g03 实证):BuildStructure 在途不落 tracker TARGET,
            # _pending_at 恒查不到 → 每帧重注册+刷事件(80s+ 空转几百次,
            # 墙件实际没多建)。按落点 latch:派过就记,45s 后仍未落成才重派。
            _wlatch = getattr(self, "_o216_dispatched", None)
            if _wlatch is None:
                _wlatch = self._o216_dispatched = {}
            _key = (round(th_pos.x), round(th_pos.y))
            if self.ai.time - _wlatch.get(_key, -999.0) < 45.0:
                continue
            _anchor = base_defense_anchor(
                False,
                (th_pos.x, th_pos.y),
                (_enemy.x, _enemy.y),
                forward=4.0,
            )
            if _anchor is None:
                continue
            self.ai.register_behavior(
                BuildStructure(
                    th_pos,
                    UnitID.GATEWAY,
                    max_on_route=1,
                    closest_to=Point2(_anchor),
                    find_alternative=True,
                )
            )
            _wlatch[_key] = self.ai.time
            self.ai._events.append({
                "t": round(self.ai.time, 1),
                "msg": "O216:分矿 gateway 堵口",
            })
            break  # 每帧只派一座,避免抢矿

    def _build_extra_production(self, structures_dict: dict[UnitID, list[Unit]]) -> None:
        """矿有富余时按流派配置追加产兵建筑（治"矿堆花不出去"）。
        得先有第一个同类建筑（核心科技就位）才追加。GATEWAY 特例:升级成 WARPGATE
        后类型变了,两者都算产能。
        E2 气体闸门:星门目标数 = min(cap, 满采气基地数 + 1)——1 个满采气基地(2 个
        ready assimilator)≈ 养 1 个星门全力产航母;+1 是司令口径(气有存款可爆兵、
        风暴耗气更慢,产能可略超稳态气收入)。超出的不加
        (单矿 cap 6 是摆设,瓶颈是气;存款改由 _spend_bank/动态开矿去开矿)。"""
        ep = self._flow.extra_production
        if ep is None:
            return
        if self._terminal_cleanup_production_active():
            return
        if terran_post_rebuild_recovery_active(
            self._opp_race,
            self.ai.time,
            self._o383_post_rebuild_until,
        ):
            return
        if zerg_macro_voidray_rebuild_blocks_spending(
            self._o508_voidray_rebuild_fund_active, "production"
        ):
            return
        if zerg_macro_primary_rebuild_blocks_spending(
            self._o523_primary_rebuild_fund_active, "production"
        ):
            return
        if self._first_cannon_route_wait_active():
            return
        # O134-①(o133 局2 实证):非过渡地面保底的兵营产能位 —— 局2 单 GW
        # 拖到 ~350 才落地(核心链被塔/水晶/研究挤),floor 有配方无产能,
        # 525 波到脸仅 1 叉。pre_fleet 流派(现仅 carrier)非过渡期保底 2 GW;
        # 过渡激活后由过渡 gateway_cap 接管(不双管)。矿够就拍,不等矿门槛
        # O144-③:floor 未激活(纯运营局)→ 不保底 GW2(矿全进舰队科技)
        _floor_gateways_now = (
            len(structures_dict[UnitID.GATEWAY])
            + self.manager_mediator.get_building_counter[UnitID.GATEWAY]
            + len(structures_dict.get(UnitID.WARPGATE, []))
        )
        _escort_gateway_target = zerg_macro_escort_gateway_target(
            opp_race=self._opp_race,
            ai_build=self._ai_build,
            visible_corruptors=self._corruptors_credited(),
            now=self.ai.time,
            fleet_onfield=(
                self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.TEMPEST, include_pending=False
                )
                + self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.CARRIER, include_pending=False
                )
            ),
        )
        if (
            _floor_gateways_now < _escort_gateway_target
            and not self._o381_nexus_fund_active
            and self.ai.can_afford(UnitID.GATEWAY)
        ):
            _escort_rc = self._dispatch_structure(
                UnitID.GATEWAY, self.ai.start_location, critical=True
            )
            if _escort_rc == "dispatched":
                self.ai._events.append({
                    "t": round(self.ai.time, 1),
                    "msg": (
                        "O422:腐化信用扩追猎产能"
                        f"(Gateway={_floor_gateways_now}→{_escort_gateway_target})"
                    ),
                })
            return
        if (
            self._floor_active
            and ground_floor_gateways(
                self._flow.pre_fleet is not None,
                self._transition_active,
                _floor_gateways_now,
            )
            and not terran_timing_gateway_capped(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                gateways=_floor_gateways_now,
            )
            and self.ai.can_afford(UnitID.GATEWAY)
        ):
            self.ai.register_behavior(
                BuildStructure(self.ai.start_location, UnitID.GATEWAY)
            )
            return
        # O92:过渡形态期追加产能从星门改兵营(cap=transition.gateway_cap;
        # 不追加星门 —— 星门已冻,追它是无科技可用的死钱)。矿门槛沿用 ep.mineral_gate。
        # O101-Z(o100 局2/4/5 实证):舰队重建窗(转舰队→首舰)同样保兵营 ——
        # 窗内地面保底叉/追猎是 590-650 波的唯一答案(局4 兵营被打掉不补,
        # 4 叉+4 塔顶 30+ supply);首舰出场后恢复星门追加。
        _rebuild_win = self._flow.transition is not None and fleet_rebuild_window(
            self._fleet_transitioned, self._first_fleet_seen()
        )
        tr = (
            self._flow.transition
            if (self._transition_active or _rebuild_win)
            else None
        )
        if tr is not None:
            # O115-①(o114 局3 实证):重建窗内 FB 已拍且 SG<3 → 追加 STARGATE
            # 爬坡(局3 窗内一律 GATEWAY → SG 恒 1,产能爬坡断档);过渡期/
            # 其他情况仍 GATEWAY(地面保底)
            sid = getattr(
                UnitID,
                rebuild_extra_production_id(
                    _rebuild_win,
                    self._structure_present_or_pending(UnitID.FLEETBEACON),
                    len(structures_dict[UnitID.STARGATE])
                    + self.manager_mediator.get_building_counter[UnitID.STARGATE],
                ),
            )
            if sid == UnitID.GATEWAY:
                # O99-①/O102-①:GW2/GW3 等首 2 塔(已有+在建);GW1 与 forge 并行;
                # O112-①:GW3 还要给科技槽让位(主基 3x3 余量 <2 不拍);
                # O126-①:GW2+ 等首叉在产/出场(GW 链不抢现役兵营的首叉矿)
                _gw_have = (
                    len(structures_dict[UnitID.GATEWAY])
                    + self.manager_mediator.get_building_counter[UnitID.GATEWAY]
                    + len(structures_dict.get(UnitID.WARPGATE, []))
                )
                if gateway_chain_after_first_zealot(
                    _gw_have,
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.ZEALOT
                    )
                    > 0
                    or cy_unit_pending(self.ai, UnitID.ZEALOT),
                ):
                    return
                # O133-②:timing 冲刺期科技槽让位旁路(GW3 优先,波必来)
                if not self._timing_sprint and gateway_yields_tech_slots(
                    _gw_have, self._main_free_3x3()
                ):
                    return
                if not transition_gateway_allowed(
                    _gw_have,
                    # O132-③:峰值口径 —— 塔损不反锁兵营链(o131 timing 局1)
                    self._cannons_peak,
                ):
                    return
        else:
            sid = getattr(UnitID, ep.id_name, None)
        if sid is None:
            return
        # O216d(O216c-vh-zerg-timing 0-9 实证):FleetBeacon 实体落成之前,
        # 追加星门会抢走 300/200 的 FB 资金窗,导致 3-4 星门空转、气体烂银行、
        # 舰队转型永远完不成。先拍完 FB(实体)再爬坡;FB 被摧毁后同理先重建。
        # O216e(o216d-vh-zerg-timing game_01/02 实证):FB 实体落成后仍不能追加 SG,
        # 必须等首艘舰队单位(Tempest/Carrier)已在产/已出,否则 3 星门空转、
        # pre_fleet 地面 floor 把资源吃干,首舰永远出不来。
        if (
            sid == UnitID.STARGATE
            and UnitID.FLEETBEACON in self._flow.core_structure_ids()
            and (
                self._fb_entities_now == 0
                or not fleet_onfield_started(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST,
                        include_pending=False,
                    ),
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER,
                        include_pending=False,
                    ),
                )
            )
        ):
            return
        # P2:pivot 模式(风暴主 C)产能解放——豁免矿门槛+气体闸门放宽;
        # 非 pivot 时三处判据全走默认值,行为零变化
        pivot = self._pivot_tempest_mode()
        have_structures: list[Unit] = list(structures_dict[sid])
        if sid == UnitID.GATEWAY:
            have_structures += structures_dict[UnitID.WARPGATE]
        if not have_structures:
            return
        if tr is not None and sid == UnitID.GATEWAY:
            # O208:Zerg Timing 混编地面需要 2 兵营，Rush 用 flows.yml 的 cap。
            _gw_cap = (
                2
                if (self._opp_race == "zerg" and self._ai_build == "timing")
                else tr.gateway_cap
            )
            desired = _gw_cap  # O92:过渡期兵营目标 = gateway_cap(总数口径)
        elif sid == UnitID.STARGATE:
            gas_per_base = [
                # O152-③:在途气矿也算(SG 建造 43s,在途气 21s 后即产能)
                self.ai.gas_buildings.closer_than(12, th).amount
                for th in self.ai.townhalls.ready
            ]
            desired = gas_gated_stargate_target(
                ep.cap, gas_per_base,
                # P2b:pivot 模式气体闸门放宽(单矿 2→3 星门,留数据空间不一步到4)
                # O152-③:carrier 流再 +1(双矿四气 → SG 目标 3→4,
                # 胜局产速 25+ 艘的产能前提;tempest/stalker 基线不变)
                bonus=stargate_gas_gate_bonus(pivot)
                + carrier_sg_bonus(self._flow.transition is not None),
            )
        else:
            desired = min(ep.cap, ep.base + self.ai.townhalls.ready.amount)
        have = len(have_structures) + self.manager_mediator.get_building_counter[sid]
        if (
            sid == UnitID.STARGATE
            and (
                zerg_macro_stargate_hard_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    stargates=have,
                )
                or zerg_macro_maxed_stargate_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    supply_used=self.ai.supply_used,
                    stargates=have,
                    tempests=self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    ),
                    voidrays=self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.VOIDRAY, include_pending=False
                    ),
                )
                or terran_power_stargate_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    stargates=have,
                    fleet_onfield=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        )
                    ),
                )
                or zerg_macro_stargate_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    stargates=have,
                    fleet_onfield=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        )
                    ),
                )
            )
        ):
            return
        if (
            have < desired
            # O176:FB 已派工但买不起时,追加产能会抽干 FB 资金窗,先让位。
            and not getattr(self, "_fb_waiting", False)
            # P2a:pivot 模式豁免「矿>400」追加门槛,两道前置:FB 就绪/在建
            # (E10c:追加星门抢 FB 的钱)+ 首艘 TEMPEST 已出/在产(E10d:追加
            # 星门卡「FB就绪→首艘风暴」窗,首艘晚 50-70s);非 pivot 门槛 400 原样
            and self.ai.minerals
            > extra_production_mineral_gate(
                pivot,
                self._structure_present_or_pending(UnitID.FLEETBEACON),
                self._first_tempest_seen(),
                # O53:carrier 提前第二星门(250);
                # O97-C:过渡期兵营追加门槛=0(o96 局1/局3 实证:兵营=过渡期
                # 命根,250 门槛让它排在塔/水晶/农民后面,gateway#2 迟到 40s+),
                # 只看下面的 can_afford;
                # O109-②:首舰后 SG 追加同设 0 —— 与 SG 爬坡预留配套
                # (攒够 150 的那一刻立刻拍出,不再等 250 门槛)
                default_gate=(
                    0.0
                    if (
                        tr is not None
                        or (
                            self._flow.transition is not None
                            and self._first_fleet_seen()
                        )
                    )
                    else ep.mineral_gate
                ),
                # O157: 气体富余但矿物紧缺时抬高追加产能门槛。
                vespene=self.ai.vespene,
                minerals=self.ai.minerals,
                fleet_total=(
                    self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.TEMPEST)
                    + self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.CARRIER)
                    + cy_unit_pending(self.ai, UnitID.TEMPEST)
                    + cy_unit_pending(self.ai, UnitID.CARRIER)
                ),
            )
            and self.ai.can_afford(sid)
        ):
            self.ai.register_behavior(
                BuildStructure(self.ai.start_location, sid)
            )

    def _spend_bank(self) -> None:
        """滚雪球(Q3,司令要求):前 20 分钟存款淤积时把钱换成战场优势——
        能开矿先开(基地<4,钱生钱,维持原 800 矿阈值不动),否则突破流派常规上限
        追加产兵建筑(存款越多补得越多)。治"经济优势大但钱花不完,没转化成兵力"。
        B7②(12PoolBot add_production_at_bank=(400,400)):追加产能的存款判据抽纯函数
        bank_production_target —— 矿>400 且气>400 才追加(旧版只看矿≥800),封顶 12。
        ⚠️ 未验证:阈值改动未跑局(bank 局追加更早,且多一道气>400 闸门)。"""
        if self.ai.time > 1200:
            return
        if self._terminal_cleanup_production_active():
            return
        # 开矿分支维持原阈值(矿≥800 才触发,Q3 已验证行为不变)
        # O93-B2/O96:转舰队后首舰(已出/在产)前不开矿 —— 局2 的 FB 资金窗被
        # 三矿吃掉;局4 实证等「FB 实体」不够,首舰前的二矿同样致命。
        # O171:o171 game_01 实证,Stargate 就绪后 FleetBeacon 因没钱停滞 250s+,
        # 此时 _spend_bank 却把 800 矿拿去开三矿,FB 永远落不了地。舰队饥饿期
        # (FB 缺失且星门就绪)禁止滚雪球开矿,先把 FB 拍出来。
        # O172/O175:o172 game_01 实证,FB pending 但工人被 O11 反复释放,实体永
        # 远不落地;用稳定「无实体」信号(连续 5s 无真正实体)而非 present_or_pending,
        # 确保 800 矿存款优先变成 FB。
        _fb_missing_starved = (
            UnitID.FLEETBEACON in self._flow.core_structure_ids()
            and (
                getattr(self, "_fb_truly_missing", False)
                or getattr(self, "_fb_waiting", False)
            )
            and any(
                s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.STARGATE
                ]
            )
        )
        if (
            self.ai.minerals >= 800
            and self.ai.townhalls.amount < 4
            and self.ai.can_afford(UnitID.NEXUS)
            and not _fb_missing_starved
            # O564:滚雪球开矿必须复用动态开矿的前沿6炮3电门。
            # O564 实场 700-820s 主门持续拒绝，但本出口在 831.9s
            # 仍绕开阵地门拍出四矿，直接摊薄前沿。
            and self._zerg_macro_frontline_expand_blocker() is None
            # O406:_spend_bank 是主 MacroPlan 之外的第二个开矿出口；
            # O405a 在双不朽未齐时仍由此用800矿直接拍三矿。与最终
            # ExpansionController 硬钳同口径，Timing/Power 开局都读。
            and not terran_timing_third_before_immortals_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_beacon_present=self._structure_present_or_pending(
                    UnitID.FLEETBEACON
                ),
                immortals_or_pending=self.manager_mediator.get_own_unit_count(
                    unit_type_id=UnitID.IMMORTAL, include_pending=False
                ),
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
            and not terran_timing_fourth_before_fleet_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
            and not terran_power_fourth_before_fleet_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
            and not terran_macro_fourth_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
                min_local_cannons=self._min_ready_cannons_per_base(),
            )
            and not zerg_macro_expansion_blocked(
                opp_race=self._opp_race,
                ai_build=self._ai_build,
                now=self.ai.time,
                current_bases=self.ai.townhalls.amount,
                fleet_onfield=(
                    self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    )
                    + self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.CARRIER, include_pending=False
                    )
                ),
            )
            # O250(o249-lane game_04/05 实证):O247 首舰前不开矿被 _spend_bank
            # 绕开(存款 800 早到 + SG 未就绪 → fb_missing_starved 永假,
            # 二矿 249s 落成即被轮抄);舰队先行门同步接入滚雪球开矿。
            # O258-①:与主闸同源改防御驱动(zerg_timing_expand_allowed)。
            # O262-①:去 threat 条件,窗 260s(同主闸)。
            # O263-①:窗 320s + 分矿点 35 格无敌(260 强开拍进波路径实证)。
            # O265:窗 220s + 首塔就绪前提(宗师速开二矿实验,同主闸)。
            and zerg_timing_expand_allowed(
                self._opp_race == "zerg" and self._ai_build == "timing",
                self._first_fleet_seen(),
                self.ai.time,
                sum(
                    1 for u in self.ai.enemy_units
                    if not u.is_structure and is_combat_type(u.type_id)
                    and u.position.distance_to(self.ai.start_location) < 40
                ),
                self._zt_enemy_near_expand_target(),  # O281:对着首扩目标点(口袋矿)
                self._cannons_ready_peak,
            )
            and not fleet_expand_holds(
                self._fleet_transitioned,
                self._first_fleet_seen(),
                self._defense_score(),  # O105-①:防御达标豁免首舰门
            )
        ):
            # O281:ZT 定点口袋矿;_zt_pocket_expand_target 非 ZT 返回
            # None,ExpansionController 走原 own_expansions 排序,行为不变。
            self.ai.register_behavior(
                ExpansionController(
                    to_count=self.ai.townhalls.amount + 1,
                    max_pending=1,
                    location=self._zt_pocket_expand_target(),
                )
            )
            return
        ep = self._flow.extra_production
        if ep is None:
            return
        # O166: 首矿扩张未落地/核心科技未出前，不拿追加产能(STARGATE/GATEWAY)
        # 和 Nexus/科技抢钱。transition 流因 transition_expand_blocked 会自然放行。
        # O176:FB 已派工但买不起时,追加产能/滚雪球会抽干 FB 资金,先让位。
        if (
            (self._expand_holding and self.ai.townhalls.amount < 2)
            or self._nexus_waiting
            or self._early_core_missing
            or getattr(self, "_fb_waiting", False)
        ):
            return
        # O92:过渡形态期滚雪球也追加兵营不追加星门(与 _build_extra_production 同旨),
        # 目标数压到 gateway_cap(银行公式 cap=12 是给星门群的,兵营不需要)。
        tr = self._flow.transition if self._transition_active else None
        sid = UnitID.GATEWAY if tr is not None else getattr(UnitID, ep.id_name, None)
        if sid is None or not self.ai.can_afford(sid):
            return
        # O216d:滚雪球追加星门同样要等国航标实体落成,否则 800 矿存款会先变成
        # 第二/三座星门,FB 建造窗被挤占、舰队产线继续空转。
        # O216e:FB 实体落成后仍要守到首艘舰队单位在产/已出,避免星门空转。
        if (
            sid == UnitID.STARGATE
            and UnitID.FLEETBEACON in self._flow.core_structure_ids()
            and (
                self._fb_entities_now == 0
                or not self._first_fleet_seen()
            )
        ):
            return
        desired = bank_production_target(
            self.ai.minerals,
            self.ai.vespene,
            base=ep.base,
            ready_bases=self.ai.townhalls.ready.amount,
            cap=ep.cap,
        )
        if desired is None:
            return
        if tr is not None:
            # O208:Zerg Timing 混编地面需要 2 兵营滚雪球上限。
            _gw_cap = (
                2
                if (self._opp_race == "zerg" and self._ai_build == "timing")
                else tr.gateway_cap
            )
            desired = min(desired, _gw_cap)
        have = (
            len(self.manager_mediator.get_own_structures_dict[sid])
            + self.manager_mediator.get_building_counter[sid]
        )
        if sid == UnitID.GATEWAY:  # warpgate 也是产能
            have += len(self.manager_mediator.get_own_structures_dict[UnitID.WARPGATE])
        if (
            sid == UnitID.STARGATE
            and (
                zerg_macro_stargate_hard_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    stargates=have,
                )
                or zerg_macro_maxed_stargate_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    supply_used=self.ai.supply_used,
                    stargates=have,
                    tempests=self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.TEMPEST, include_pending=False
                    ),
                    voidrays=self.manager_mediator.get_own_unit_count(
                        unit_type_id=UnitID.VOIDRAY, include_pending=False
                    ),
                )
                or terran_power_stargate_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    stargates=have,
                    fleet_onfield=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        )
                    ),
                )
                or zerg_macro_stargate_capped(
                    opp_race=self._opp_race,
                    ai_build=self._ai_build,
                    stargates=have,
                    fleet_onfield=(
                        self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.TEMPEST, include_pending=False
                        )
                        + self.manager_mediator.get_own_unit_count(
                            unit_type_id=UnitID.CARRIER, include_pending=False
                        )
                    ),
                )
            )
        ):
            return
        if have < desired:
            self.ai.register_behavior(BuildStructure(self.ai.start_location, sid))

    def _front_point(self) -> Point2:
        """F1: 前线折跃点 —— 敌我之间偏敌 60%。让 WarpInManager 优先把兵折跃到前线
        水晶塔（而非主基地），配合 _build_forward_pylon 实现远程投送。"""
        return self.ai.start_location.towards(self.ai.focused_enemy_start(), 0.6)

    def _mineral_income_per_sec(self) -> float:
        """当前矿收入速率(矿/游戏秒)——dispatch_viable 的「路上收入」估算(O19)。
        score 不可用时回退 0(=只认当前存款,最保守)。"""
        try:
            return self.ai.state.score.collection_rate_minerals / 60.0
        except (AttributeError, TypeError):
            return 0.0

    def _expansion_walk_time(self) -> float:
        """农民走到下一个空闲扩张点的估算时间(秒)——dispatch_viable 预走位用(O19)。
        取「我基地 → 空闲扩张点」的最短距离 ÷ 农民速度;没有空闲点 → 0(只认现钱)。"""
        if not self.ai.townhalls or not self.ai.expansion_locations_list:
            return 0.0
        free = [
            el
            for el in self.ai.expansion_locations_list
            if not self.ai.townhalls.closer_than(5.0, el)
        ]
        if not free:
            return 0.0
        dist = min(el.distance_to(th) for el in free for th in self.ai.townhalls)
        return dist / _WORKER_SPEED

    def _build_forward_pylon(self) -> None:
        """F1: 在前线造水晶塔，给折跃门提供前线电源（兵秒投前线，不全程走）。
        条件：warpgate 已研究（能折跃）+ 矿富余 + 还没造过（一次性）。
        ⚠️ 前线塔易被打，是最小方案的固有风险（完整方案会用折跃棱镜）。"""
        if self._forward_pylon_built:
            return
        # warpgate 研究好才值得造前线塔（否则 gateway train 用不上前线电源）
        if UpgradeId.WARPGATERESEARCH not in self.ai.state.upgrades:
            return
        # O166: 前期不拿前线塔和科技/Nexus 抢钱
        if self._early_core_missing or self._nexus_waiting:
            return
        if self.ai.minerals > 300 and self.ai.can_afford(UnitID.PYLON):
            self.ai.register_behavior(
                BuildStructure(self._front_point(), UnitID.PYLON)
            )
            self._forward_pylon_built = True

    def _should_build_defense(self, order: dict) -> bool:
        """F2: 是否铺防御塔(B+F+Cannon)。判据: 司令下令 defend=yes / 中后期(>6分钟)自动铺 /
        rush 检测成立立即铺(E3b) / rush 预警(≥2 敌作战单位压到家门口 40 格,农民侦查不算)。
        E1: rush 相关铺塔受 pivot.rush_cannons 开关控制(false = 臂 B 纯叉子不铺塔;
        defend=yes 和 6 分钟自动铺不受影响,司令始终能手动铺)。"""
        # O202:CarrierOpenerZergRush 的 build order 已硬编码 forge+双塔,
        # 在 build order 完成/二塔在途前,PSD 不插手,避免与 build order 抢工人抢矿。
        if self._carrier_rush_opener_early():
            return False
        if order.get("defend") == "yes":
            return True
        # vs Zerg 提前到 4 分钟自动铺塔(roach/ravager all-in ~5:00,hydra push ~5:30;原 6 分钟太晚)
        _er = getattr(self.ai, "enemy_race", None)
        if self.ai.time > (240 if _er == Race.Zerg else 360):
            return True
        pv = self._flow.pivot
        if pv is not None and not pv.rush_cannons:
            return False
        # E3l:分矿塔与 Nexus 同步 —— 有 Nexus 在建/已多基地立即启动分矿塔防
        # (原来要等落地+6 分钟自动线,分矿裸奔 30-100s 被敌反复拆,e3l 三局实证)
        if defense_syncs_with_nexus(
            self.manager_mediator.get_building_counter[UnitID.NEXUS],
            self.ai.townhalls.amount,
        ):
            return True
        # E3b: rush 检测成立即铺塔 —— 原来塔的触发只看"敌兵压到 40 格",
        # 炮塔 ~30s 建造 + 要水晶供电,压到门口再建来不及(e3b game_02:
        # 检测 130s 成立,首塔 221s 才立)。rush_cannons=False(臂 B)保持不铺。
        if rush_triggers_defense(
            self._rush_active, True if pv is None else pv.rush_cannons
        ):
            return True
        home = self.ai.start_location
        workers = {UnitID.SCV, UnitID.PROBE, UnitID.DRONE, UnitID.MULE}
        attackers = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and u.type_id not in workers
            and u.position.distance_to(home) < 40
        )
        return attackers >= 2

    def _update_carrier_build_runner_watchdog(self) -> None:
        """O419:carrier opening卡步45s后交棒，经济 opener 同时终止runner。"""
        if self._flow.name != "carrier":
            return
        bor = getattr(self.ai, "build_order_runner", None)
        if bor is None or bor.build_completed:
            return
        step = bor.build_step
        last_step, since = getattr(
            self, "_o324_runner_watch", (None, self.ai.time)
        )
        if step != last_step:
            self._o324_runner_watch = (step, self.ai.time)
            return
        if getattr(self, "_o324_runner_stalled", False):
            return
        opening = getattr(bor, "chosen_opening", "")
        timeout = carrier_opener_watchdog_timeout(
            opening=opening,
            gateway_present_or_pending=self._structure_present_or_pending(
                UnitID.GATEWAY
            ),
        )
        if not build_runner_step_stalled(
            build_completed=bor.build_completed,
            stalled_age=self.ai.time - since,
            timeout=timeout,
        ):
            return
        self._o324_runner_stalled = True
        if opening == "CarrierOpener":
            bor.set_build_completed()
            msg = (
                f"O419:经济opener步#{step}卡死>{timeout:.0f}s,"
                "终止runner并交棒bot科技链"
            )
        else:
            msg = f"O324:runner步#{step}卡死>45s,bot层接管防御链"
        self.ai._events.append({"t": round(self.ai.time, 1), "msg": msg})

    def _carrier_rush_opener_early(self) -> bool:
        """O202:判断当前是否为 CarrierOpenerZergRush 早期。

        在该 opener 下,build order 已负责 forge+双塔的硬防御链;
        在 build order 完成或至少 2 座 photoncannon 在途/落地前,
        禁止 PSD/_presumed_defense_chain 插手,防止派工/矿物竞争把塔 timing 拖崩。

        O321(2026-08-18 司令拍板 A 案):覆盖扩到 CarrierOpenerZergTiming ——
        重写后的 ZT opener 自带完整防御链(forge+双塔+双电池+双兵营),
        执行期 bot 层防御开销(presumed 包/F2/PSD)全部噤声,否则 runner
        与 bot 层在波前抢同一份钱(15 轮调参胜率不动的执行层病根)。
        O322-②(o321b game_02 实证):噤声加 300s 时限 —— runner forge 步
        卡壳 ~230s(银行 1340、塔 0),bot 层电力自救被噤声连带关闭;
        300s 后无论 runner 完成与否 bot 层恢复接管(仅 ZT opener;
        ZergRush 的 O202 语义不变,走完原判据)。
        """
        bor = getattr(self.ai, "build_order_runner", None)
        if bor is None or bor.chosen_opening not in (
            "CarrierOpenerZergRush",
            "CarrierOpenerZergTiming",
        ):
            return False
        if getattr(self, "_o324_runner_stalled", False):
            return False
        if bor.chosen_opening == "CarrierOpenerZergTiming":
            # O329-⑤:速二矿 opener(O329-①)不再含主基防御链 —— Nexus
            # 在途/落成即交棒 bot 层(O329-③ 分矿预置塔链/F2 迁矿),
            # 不再等 build_completed/300s(否则分矿塔 ~250s 才启动,
            # 波 305s 到脸裸接)。rush 确认 = fuse 同步交棒(速开弃权,
            # 主基防御由 presumed/F2 旧链接管)。
            if (
                self.ai.not_started_but_in_building_tracker(UnitID.NEXUS) > 0
                or self.ai.townhalls.amount >= 2
                or self._rush_confirmed
            ):
                return False
            if self.ai.time >= 300.0:
                return False
        if bor.build_completed:
            return False
        return self._count_structure(UnitID.PHOTONCANNON) < 2

    def _is_zerg_rush_timing(self) -> bool:
        """O207:当前为 vs Zerg 的 Rush 或 Timing 对局。

        这类对局需要早期防御链(forge+首塔)在 cybercore/stargate 排队前启动,
        因此部分被 `_early_core_missing` 保护的注册点要对 Zerg Rush/Timing 放行。
        """
        return self._opp_race == "zerg" and self._ai_build in ("rush", "timing")

    def _is_zerg_timing_fb_exempt(self) -> bool:
        """O215:vs Zerg Timing 时,开矿持有期仍允许 FleetBeacon 派工。

        否则 Nexus 在途期间 core_allowed=False 会冻结 FB, Nexus 落成后 minerals
        又被塔/兵抽干,FB 系统性晚 50-150s,舰队无法成型。
        """
        return (
            self._opp_race == "zerg"
            and self._ai_build == "timing"
            # O216:从 240 降到 180,Nexus 在途更早放行 FB,避免 fleet 转型被拖 50-150s。
            and self.ai.time >= 180.0
        )

    def _main_townhall(self):
        """需求3:压境防御锚定的 townhall = 最靠近敌方的 ready townhall(前线门户/分矿)。
        司令战术:分矿=前线咽喉,守分矿=挡住正面陆军=主基自然安全(2026-07-25 修正:
        原选最靠近 start_location 的主基,方向错 → 敌压分矿时主基堆塔没用)。单基地
        时退化(唯一 townhall 即前线)。没有就绪基地 → None。"""
        ths = [t for t in self.ai.townhalls if t.is_ready]
        if not ths:
            return None
        enemy = self.ai.focused_enemy_start()
        return min(ths, key=lambda t: t.position.distance_to(enemy))

    def _main_under_siege(self) -> bool:
        """需求3:敌大军压上分矿(前线门户)。复用 is_combat_type 口径(排除工人/侦查/运输),
        前线 townhall(最靠近敌方)radius 内敌地面作战单位 ≥ threshold → True。radius
        放大(默认 25)给造塔 ~29s 留提前量(敌到 15 格再建来不及)。"""
        ms = self._flow.main_siege
        if ms is None:
            return False
        th = self._main_townhall()
        if th is None:
            return False
        n = sum(
            1 for u in self.ai.enemy_units
            if not u.is_structure and not u.is_flying
            and is_combat_type(u.type_id)
            and u.position.distance_to(th.position) < ms.radius
        )
        return main_siege_active(n, ms.threshold)

    def _resolve_buildable(self, name: str) -> UnitID | None:
        """build=<名> → UnitID。先走 levers.resolve_build_name 归一(复用 CLI 同一份逻辑),
        再 getattr(UnitID, ...)。认不出 → None。"""
        from bot.levers import resolve_build_name
        enum_name = resolve_build_name(name)
        if enum_name is None:
            return None
        return getattr(UnitID, enum_name, None)

    def _count_structure(self, sid: UnitID) -> int:
        """已有 + 在建 的数量（nexus 用 townhalls 计）。"""
        if sid == UnitID.NEXUS:
            return self.ai.townhalls.amount
        return (
            len(self.manager_mediator.get_own_structures_dict[sid])
            + self.manager_mediator.get_building_counter[sid]
        )

    def _handle_manual_build(self, order: dict, macro_plan: MacroPlan) -> None:
        """通用建筑杠杆 build=<结构>：参谋长只说造什么，选农民/选位置全归 bot（ares 原语）。
        一次性锁定："当前数量+1"为目标，造到就停；想再造先 clear 再下（同 scout/expand）。
        expand=yes 收编为 build=nexus 的别名。"""
        want = (order.get("build") or "").strip().lower()
        if not want and order.get("expand") == "yes":
            want = "nexus"
        if not want:
            self._build_key = None
            self._build_target = None
            return

        sid = self._resolve_buildable(want)
        if sid is None:
            return  # 认不出的结构名，忽略

        # 新的 build 请求 → 锁定目标数量
        if self._build_key != want:
            self._build_key = want
            self._build_target = self._count_structure(sid) + 1

        if self._count_structure(sid) >= self._build_target:
            return  # 已达目标，停（等 clear 重置）

        if sid == UnitID.NEXUS:
            macro_plan.add(
                ExpansionController(to_count=self._build_target, max_pending=1)
            )
        elif sid == UnitID.ASSIMILATOR:
            self._build_gas()
        elif (
            self.manager_mediator.get_building_counter[sid] == 0
            and self.ai.can_afford(sid)
        ):
            self.ai.register_behavior(BuildStructure(self.ai.start_location, sid))

    def _primary_unit_id(self) -> UnitID:
        """当前流派 spawn 里优先级最高(proportion>0 且 priority 最小)的兵种枚举。
        chrono 判断"主力是否在造"用它;换流派自动跟随 flows.yml 配置。"""
        candidates = [
            (name, cfg) for name, cfg in self._flow.spawn.items()
            if cfg["proportion"] > 0
        ]
        if not candidates:
            return UnitID.TEMPEST  # 兜底
        name = min(candidates, key=lambda kv: kv[1]["priority"])[0]
        return getattr(UnitID, name, UnitID.TEMPEST)

    def _chrono_structures(self):
        """按流派 chrono 配置加速:targets 顺序取第一个有建筑的;
        when=always 见忙就加速,primary_pending 等主力在产(或一次性 oracle 的首次加速)。"""
        # O141-②(o141 一轮 smoke 实证):forge chrono —— 防御紧急窗 forge
        # 在 warp 且首塔未出 → chrono forge(33s→~23s,完工 133→~104);
        # 首塔出现即让位首叉 chrono(下块),不双抢能量
        if self._flow.transition is not None and chrono_forge_first(
            self._defense_urgent,
            any(
                not s.is_ready
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.FORGE
                ]
            ),
            any(
                s.type_id == UnitID.PHOTONCANNON for s in self.ai.structures
            ),
        ):
            _warping_forge = [
                s
                for s in self.manager_mediator.get_own_structures_dict[
                    UnitID.FORGE
                ]
                if not s.is_ready
                and not s.has_buff(BuffId.CHRONOBOOSTENERGYCOST)
            ]
            if _warping_forge:
                for nexus in self.ai.townhalls:
                    if nexus.energy >= 50:
                        nexus(AbilityId.EFFECT_CHRONOBOOSTENERGYCOST, _warping_forge[0])
                        return
        # O125-②(o124 局1 实证):首叉 chrono —— rush/过渡窗内 SG 未建,
        # targets 空转能量闲置;GW 在产且首叉未出 → chrono 兵营(27s→~19s)
        if self._flow.transition is not None and chrono_first_zealot(
            self._defense_urgent,
            self.manager_mediator.get_own_unit_count(unit_type_id=UnitID.ZEALOT)
            > 0,
        ):
            _busy_gw = [
                g
                for g in self.manager_mediator.get_own_structures_dict[
                    UnitID.GATEWAY
                ]
                if g.is_ready
                and not g.is_idle
                and not g.has_buff(BuffId.CHRONOBOOSTENERGYCOST)
            ]
            if _busy_gw:
                for nexus in self.ai.townhalls:
                    if nexus.energy >= 50:
                        nexus(AbilityId.EFFECT_CHRONOBOOSTENERGYCOST, _busy_gw[0])
                        return
        targets: list[Unit] = []
        for name in self._flow.chrono.targets:
            sid = getattr(UnitID, name, None)
            if sid is None:
                continue
            targets = self.manager_mediator.get_own_structures_dict[sid]
            if targets:
                break
        if not targets:
            # O264(司令观察②):SG 落地前 chrono 全程闲置(0-260s 能量白攒
            # 50-100)—— 宗师开局惯例:前期 chrono 全给 Nexus 加速产农。
            # 目标=在产且未加速的 Nexus;任何能量 ≥50 的基地施放。
            # SG 出现后由下方流派 targets 接管(舰队科技优先),语义不回头。
            _busy_th = [
                t
                for t in self.ai.townhalls
                if t.is_ready
                and not t.is_idle
                and not t.has_buff(BuffId.CHRONOBOOSTENERGYCOST)
            ]
            if _busy_th:
                for nexus in self.ai.townhalls:
                    if nexus.energy >= 50:
                        nexus(AbilityId.EFFECT_CHRONOBOOSTENERGYCOST, _busy_th[0])
                        return
            return
        # P2c:chrono 主 C 判定 verdict 化 —— pivot 风暴主 C 阶段认 TEMPEST
        # (否则 primary_pending 等航母在产,星门整段无 chrono,E10b 实锤星门 1-2);
        # 非 pivot 读 flows.yml 原主 C,行为零变化
        primary = chrono_primary_id(
            self._pivot_tempest_mode(), self._primary_unit_id(), UnitID.TEMPEST
        )
        for nexus in self.ai.townhalls:
            if nexus.energy < 50:
                continue
            non_idle = [
                s for s in targets
                if not s.is_idle
                and not s.has_buff(BuffId.CHRONOBOOSTENERGYCOST)
            ]
            if not non_idle:
                continue
            if self._flow.chrono.when == "always" or cy_unit_pending(self.ai, primary):
                nexus(AbilityId.EFFECT_CHRONOBOOSTENERGYCOST, non_idle[0])
                return
            if not self._oracle_chrono:
                nexus(AbilityId.EFFECT_CHRONOBOOSTENERGYCOST, non_idle[0])
                self._oracle_chrono = True
