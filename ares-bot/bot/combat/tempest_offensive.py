from dataclasses import dataclass
from typing import TYPE_CHECKING

from ares import ManagerMediator, UnitTreeQueryType
from ares.behaviors.combat import CombatManeuver
from ares.behaviors.combat.individual import AMove, PathUnitToTarget, StutterUnitBack
from cython_extensions.combat_utils import cy_pick_enemy_target
from cython_extensions.units_utils import cy_in_attack_range
from sc2.unit import Unit
from sc2.units import Units


from bot.levers import pick_focus_key, prefer_void_rays
from bot.production_plans import (
    cover_hold_should_fire,
    strongest_cover_index,
    tempest_aa_retreat_needed,
    tempest_global_aa_retreat_needed,
    tempest_local_spellcaster_retreat_needed,
    tempest_voidray_cover_active,
    strategic_air_retreat_active,
)
from sc2.ids.unit_typeid import UnitTypeId as UnitID

# O272-①:制空避战触发单位(实证:o270b-g03 暴风 9→2 被 腐化8-13+飞蛇 磨光)。
# O273-②:加入 INFESTOR —— 霉菌(fungal)定身暴风 = 空中判死刑,
# 见虫即撤(o272b-g01:暴风 4→0 仅 8s,内有 3 感染虫)。
_AA_COUNTER = {UnitID.CORRUPTOR, UnitID.VIPER, UnitID.INFESTOR}


def _pick_focus(enemies, focus: str | None, origin=None) -> Unit:
    """③焦点：从敌人里按参谋长的 focus 挑目标。认不出 / 没命中 → 默认选法。

    纯选择逻辑委托给 levers.pick_focus_key(单一真相源,可离线单测);它返回 None 时
    先走 O88 虚空优先(prefer_void_rays:棱镜烧装甲暴风是最快战损来源,暴风
    射程 10>6,优先点杀=虚空死在爬进 beam 射程的路上),再退回 ares 的
    cy_pick_enemy_target(引擎默认选法)。origin=发起攻击的单位,
    用于 closest 按"离它最近"挑(tempest 风筝时传 unit)。"""
    chosen = pick_focus_key(enemies, focus, origin=origin)
    if chosen is not None:
        return chosen
    # O304-①(o303a game_05/o302b game_04 实证):大龙 > 腐化优先 —— 大龙
    # 射程 10 在塔程(7)外白拆基地,是终局最大失血点(1173s 暴风被腐化
    # 海猎杀前,基地已被大龙磨穿);暴风对 massive 加成,2-3 轮点杀一条。
    # 腐化有 O272 掩体撤退兜底,大龙没有任何反制 —— 见大龙先点大龙。
    for _uid in (UnitID.BROODLORD, UnitID.CORRUPTOR):
        _cand = [u for u in enemies if not u.is_structure and u.type_id == _uid]
        if _cand:
            if origin is not None:
                return min(
                    _cand, key=lambda u: u.position.distance_to(origin.position)
                )
            return _cand[0]
    void = prefer_void_rays(enemies, origin=origin)
    if void is not None:
        return void
    return cy_pick_enemy_target(enemies)

from bot.combat.base_unit import BaseUnit

if TYPE_CHECKING:
    from ares import AresBot


@dataclass
class TempestOffensive(BaseUnit):
    """Execute behavior for Tempest offensive attack.

    Called from `CombatManager`

    Parameters
    ----------
    ai : AresBot
        Bot object that will be running the game
    config : Dict[Any, Any]
        Dictionary with the data from the configuration file
    mediator : ManagerMediator
        Used for getting information from managers in Ares.
    """

    ai: "AresBot"
    config: dict
    mediator: ManagerMediator

    def execute(self, units: Units, **kwargs) -> None:
        """Actually execute tempest attack.

        Parameters
        ----------
        units : list[Unit]
            The units we want OracleHarass to control.
        **kwargs :
            See below.

        Keyword Arguments
        -----------------
        attack_target : Point2
            Point on the map Tempest should head towards.
        """

        assert (
            "attack_target" in kwargs
        ), "No value for scout_target was passed into kwargs."
        attack_target = kwargs["attack_target"]
        scout_harass_target = kwargs.get("scout_harass_target")
        scout_harass_tag = (
            min(units, key=lambda u: u.tag).tag
            if scout_harass_target is not None and units else None
        )
        focus = kwargs.get("focus")          # ③焦点
        maneuver = kwargs.get("maneuver")    # ④机动意图
        # O65(o64 game_01 实证):推进承诺(闸全开)→ 行军模式 —— 不追 15 格内的
        # 过路敌(只打进了射程的),主力压向 attack_target。否则 Power 的小队骚扰
        # 在行为层把每艘暴风永久钩在原地风筝(敌退缩→追不上→敌回头→再风筝),
        # attack_target 给得再对,舰队也永远走不出去(满人口 260+s 寸功未立)。
        commit_push = kwargs.get("commit_push", False)
        # 埋伏/占位：到位后蹲点等敌进入射程，不主动追近敌（只打进了射程的）
        ambush = maneuver in ("ambush", "hold_position")
        everything_near_tempests: dict[int, Units] = self.mediator.get_units_in_range(
            start_points=units,
            distances=15,
            query_tree=UnitTreeQueryType.AllEnemy,
            return_as_dict=True,
        )
        # O272-①:撤避掩体点(最近就绪塔/电池,无则主基) —— 腐化/飞蛇成群逼近时
        # 暴风不风筝硬拼(腐化对装甲加成+速度碾压,风筝=慢速送死,实证:o270b-g03
        # 暴风 9→2 全灭),撤回地面火力圈上空,让塔/追猎接手制空。
        _cover_structures = [
            s
            for s in self.ai.structures.ready
            if s.type_id in (UnitID.PHOTONCANNON, UnitID.SHIELDBATTERY)
        ]
        _cover_data = [
            (
                s.position.x,
                s.position.y,
                2 if s.type_id == UnitID.SHIELDBATTERY else 1,
            )
            for s in _cover_structures
        ]
        _visible_corruptors = sum(
            1 for u in self.ai.enemy_units if u.type_id == UnitID.CORRUPTOR
        )
        _visible_vipers = sum(
            1 for u in self.ai.enemy_units if u.type_id == UnitID.VIPER
        )
        _own_tempests = len(units)
        _own_stalkers = self.mediator.get_own_unit_count(
            unit_type_id=UnitID.STALKER, include_pending=False
        )
        _voidray_cover = self.ai.units(UnitID.VOIDRAY)
        _air_retreat_target = kwargs.get("air_retreat_target")
        _strategic_retreat = strategic_air_retreat_active(
            retreat_latched=kwargs.get("strategic_air_retreat", False),
            target_available=_air_retreat_target is not None,
        )

        def _strongest_cover(unit: Unit):
            index = strongest_cover_index(
                _cover_data, (unit.position.x, unit.position.y)
            )
            return (
                _cover_structures[index].position
                if index is not None
                else self.ai.start_location
            )

        for unit in units:
            offensive_maneuver: CombatManeuver = CombatManeuver()
            movement_target = (
                scout_harass_target
                if unit.tag == scout_harass_tag else attack_target
            )

            enemy_near_tempest: Units = everything_near_tempests[unit.tag].filter(
                lambda u: not u.is_memory
            )

            # O272-①:制空避战 —— 腐化 ≥3 或飞蛇/感染虫 ≥1(寄生弹/霉菌)
            # 进入 15 格圈,直接脱离战场回掩体上空(不 commit_push 时;
            # 承诺推进照打)。
            _aa_close = [
                u
                for u in enemy_near_tempest
                if not u.is_structure and u.type_id in _AA_COUNTER
            ]
            if _strategic_retreat or tempest_aa_retreat_needed(
                commit_push=commit_push,
                global_retreat=tempest_global_aa_retreat_needed(
                    visible_corruptors=_visible_corruptors,
                    visible_vipers=_visible_vipers,
                    own_tempests=_own_tempests,
                    own_stalkers=_own_stalkers,
                ),
                nearby_corruptors=sum(
                    1 for u in _aa_close if u.type_id == UnitID.CORRUPTOR
                ),
                local_spellcaster_retreat=tempest_local_spellcaster_retreat_needed(
                    nearby_vipers=sum(
                        1 for u in _aa_close if u.type_id == UnitID.VIPER
                    ),
                    nearby_infestors=sum(
                        1 for u in _aa_close if u.type_id == UnitID.INFESTOR
                    ),
                    own_tempests=_own_tempests,
                ),
            ):
                _fallback = _air_retreat_target if _strategic_retreat else (
                    _voidray_cover.center
                    if tempest_voidray_cover_active(
                        voidrays_onfield=_voidray_cover.amount
                    )
                    else _strongest_cover(unit)
                )
                _attackable = cy_in_attack_range(unit, enemy_near_tempest)
                if cover_hold_should_fire(
                    unit.position.distance_to(_fallback), len(_attackable)
                ):
                    _target = _pick_focus(_attackable, focus, origin=unit)
                    offensive_maneuver.add(AMove(unit, _target.position))
                else:
                    offensive_maneuver.add(
                        PathUnitToTarget(
                            unit, self.mediator.get_air_grid, _fallback
                        )
                    )
                self.ai.register_behavior(offensive_maneuver)
                continue

            # O300-①(o291-o299 系列「损失暴风舰×2」连发实证):敌地对空群
            # (刺蛇/皇后,can_attack_air 的地面单位)≥4 进 15 格且有掩体时,
            # 通用分支的 StutterUnitBack 倒飞 = 被 4.09 速(on-creep)蛇群
            # 追出塔阵单独追死(暴风 2.8 速跑不过)。改撤到最近塔/电池上空
            # 站定输出:塔阵接敌+电池奶盾,暴风射程 10 在掩体上空白打;
            # 掩体 6 格内即站定 AMove 集火,不再倒飞。commit_push 行军纪律
            # 不变(推进期照原分支)。
            _ground_aa = [
                u for u in enemy_near_tempest
                if not u.is_structure and not u.is_flying
                and getattr(u, "can_attack_air", False)
            ]
            if (
                not commit_push
                and len(_ground_aa) >= 4
                and _cover_structures
            ):
                _fallback = _strongest_cover(unit)
                if unit.position.distance_to(_fallback) > 6.0:
                    offensive_maneuver.add(
                        PathUnitToTarget(unit, self.mediator.get_air_grid, _fallback)
                    )
                else:
                    _tgt = _pick_focus(_ground_aa, focus, origin=unit)
                    offensive_maneuver.add(AMove(unit, _tgt.position))
                self.ai.register_behavior(offensive_maneuver)
                continue

            in_attack_range: list[Unit] = cy_in_attack_range(unit, enemy_near_tempest)

            if len(in_attack_range) > 0 and commit_push:
                # O68(o67-vh-protoss-power game_01 实证):攻城纪律 —— 满人口收尾期
                # 暴风被「射程内有敌就风筝」钩在敌残基地门口:叉子/追猎轮流折跃
                # 进来当诱饵,暴风全程 StutterUnitBack 放风筝,300+s 拆不掉
                # 2 塔+电池护着的 Nexus,对面从容重建(5→16 建筑)。
                # 有对空单位(追猎/凤凰/维京等)照风筝;否则建筑优先站定集火
                # (23 暴风一轮一座塔,电池奶不回来);只有非对空单位就直接行军,
                # 叉子/农民够不着空军,不配当诱饵。
                aa_threats = [
                    u for u in in_attack_range
                    if not u.is_structure and getattr(u, "can_attack_air", False)
                ]
                structs = [u for u in in_attack_range if u.is_structure]
                if aa_threats:
                    target = _pick_focus(aa_threats, focus, origin=unit)
                    offensive_maneuver.add(
                        StutterUnitBack(unit, target, True, self.mediator.get_air_grid)
                    )
                elif structs:
                    closest = min(
                        structs, key=lambda s: s.position.distance_to(unit.position)
                    )
                    offensive_maneuver.add(
                        AMove(unit, closest.position)
                    )
                else:
                    offensive_maneuver.add(
                        PathUnitToTarget(unit, self.mediator.get_air_grid, movement_target)
                    )
            elif len(in_attack_range) > 0:
                # 射程内有敌：按③焦点选目标点杀（埋伏时也照打进了范围的）
                target: Unit = _pick_focus(in_attack_range, focus, origin=unit)
                offensive_maneuver.add(
                    StutterUnitBack(unit, target, True, self.mediator.get_air_grid)
                )

            elif enemy_near_tempest and not ambush and not commit_push:
                # 附近有敌但没进射程：默认主动风筝追击；埋伏/占位时不追，继续蹲向目标点
                # O65:行军模式(commit_push)下也不追 —— 过路敌交给射程纪律,
                # 舰队保持压向 attack_target,不被小队钩回跑步机
                target: Unit = _pick_focus(enemy_near_tempest, focus, origin=unit)
                offensive_maneuver.add(
                    StutterUnitBack(unit, target, True, self.mediator.get_air_grid)
                )
            else:
                offensive_maneuver.add(
                    PathUnitToTarget(unit, self.mediator.get_air_grid, movement_target)
                )

            self.ai.register_behavior(offensive_maneuver)
