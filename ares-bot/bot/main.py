import os
from collections import Counter
from typing import Optional

from ares import AresBot, Hub, ManagerMediator
from ares.behaviors.macro import Mining
from ares.consts import ID as TRACKER_ID, UnitRole
from sc2.data import Race
from sc2.ids.unit_typeid import UnitTypeId as UnitID
from sc2.unit import Unit

from bot import steer
from bot.managers.combat_manager import CombatManager
from bot.managers.oracle_manager import OracleManager
from bot.managers.production_manager import ProductionManager

# 每隔几游戏秒发布 state.json + 读 orders.json
_STEER_EVERY: float = 4.0
# 人机共驾：司令一旦亲手操作某单位，bot 让权 N 游戏秒；期间不再自动指挥它，
# 使用独立控制组隔离司令单位；PERSISTENT_BUILDER 会被开局建造器重新选走。
_PLAYER_YIELD: float = 3.0
_PLAYER_BUILD_YIELD: float = 30.0
_PLAYER_BUILD_MAX_YIELD: float = 180.0
_PLAYER_CONTROL_ROLE = UnitRole.CONTROL_GROUP_NINE


def release_from_build_tracker(mediator, tag: int) -> bool:
    tracker = mediator.get_building_tracker_dict
    if tag not in tracker:
        return False
    mediator.get_building_counter[tracker[tag][TRACKER_ID]] -= 1
    tracker.pop(tag)
    return True


def player_worker_building(unit) -> bool:
    return any(getattr(getattr(order.ability, "id", None), "name", "").startswith("BUILD")
               for order in unit.orders)


class MyBot(AresBot):
    combat_manager: CombatManager
    oracle_manager: OracleManager
    production_manager: ProductionManager

    def __init__(self, game_step_override: Optional[int] = None):
        """Initiate custom bot

        Parameters
        ----------
        game_step_override :
            If provided, set the game_step to this value regardless of how it was
            specified elsewhere
        """
        super().__init__(game_step_override)
        # 人机共驾关键开关：默认 True 会让 bot 每条 raw 命令都改变 UI 当前选中 →
        # (a) 不停抢走司令的手动框选/点选；(b) bot 自己的命令回显进 state.actions，
        # 污染让权检测（把 bot 命令误当玩家手操）。设 False：bot 命令不碰 UI 选择、
        # 不回显进 actions → 司令手操顺畅，且 actions 只剩真正的玩家操作，让权信号变干净。
        self.raw_affects_selection = False
        # 参谋长指挥：粘性命令（全部字段见 steer_vocab.FIELDS），combat_manager 每帧读它覆盖默认进攻
        self.steer_order: dict = {}
        self._last_steer: float = -999.0
        # 侦察：一次 scout=on 只派一个农民，看完撤回/死了不补（_scout_done 防止无限续命送死）
        self._scout_tag: int | None = None
        self._scout_done: bool = False
        # 滚动事件日志：bot 侧检测值得注意的事（丢矿/被骚扰/损兵/发现敌情），
        # 只留最近 N 条写进 state.json，参谋长只读这个尾巴 → 拿"最近发生了啥"而不必翻旧对话。
        self._events: list[dict] = []
        self._prev_metrics: dict | None = None
        self._enemy_seen_types: dict[str, set] = {}
        # 人机共驾·让权：tag -> {"until": 归还时间, "role": 接管前的原 role 名}
        self._player_ctrl: dict[int, dict] = {}
        self._idle_builder_since: dict[int, float] = {}

    async def on_step(self, iteration: int) -> None:
        # 必须先于父类的 building manager 和开局建造器，避免本帧先抢走选中的工人。
        self._handle_player_control()
        await super(MyBot, self).on_step(iteration)

        if iteration == 0 and not os.environ.get("STEER_NO_RESET"):
            steer.reset()  # 清上一局残留命令/战况（STEER_NO_RESET=1 保留预设命令，测试用）

        self._release_unaffordable_idle_builders()
        self.register_behavior(Mining(mineral_boost=False, vespene_boost=False))
        self._handle_scout()

        await self.production_manager.update(iteration)

        # 参谋长接缝：每几秒发布战况、读最新命令
        if self.time - self._last_steer >= _STEER_EVERY:
            self._last_steer = self.time
            steer.publish_state(self._steer_snapshot())
            self.steer_order = steer.read_order()

    def _release_unaffordable_idle_builders(self) -> None:
        """借鉴后续 O11：已派工但资金被占且闲置超过 6 秒，撤回采矿。"""
        tracker = self.mediator.get_building_tracker_dict
        idle_tags = set()
        for worker in self.workers.idle:
            tag = worker.tag
            if tag in self._player_ctrl or tag not in tracker:
                continue
            structure = tracker[tag][TRACKER_ID]
            if self.can_afford(structure):
                continue
            idle_tags.add(tag)
            since = self._idle_builder_since.setdefault(tag, self.time)
            if self.time - since >= 6.0 and self.mineral_field:
                release_from_build_tracker(self.mediator, tag)
                self.mediator.assign_role(tag=tag, role=UnitRole.GATHERING)
                worker.gather(self.mineral_field.closest_to(worker))
                self._idle_builder_since.pop(tag, None)
        for tag in list(self._idle_builder_since):
            if tag not in idle_tags:
                self._idle_builder_since.pop(tag, None)

    def _handle_scout(self) -> None:
        """⑦侦察·派农民：scout=on 只派**一个** probe 去敌方主基探查。
        它摸到对面就撤回来采矿；死了就死了，**绝不补新的**（否则粘性命令会无限续命送死）。
        想再派一个 → 参谋长先 clear/scout=off 再 scout=on（_scout_done 被重置）。
        多人混战：默认摸**最近的敌人**（E1）；想摸别家先 enemy=E2 再 scout=on。"""
        enemy_main = self.focused_enemy_start()
        if (self.steer_order or {}).get("scout") != "on":
            # 命令撤销 → 把还在路上的侦查农民拉回采矿(别留着 SCOUTING role 继续送),
            # 并重置 _scout_done 允许下次重新派
            if self._scout_tag:
                scout = self.units.find_by_tag(self._scout_tag)
                if scout is not None:
                    self.mediator.assign_role(tag=scout.tag, role=UnitRole.GATHERING)
                self._scout_tag = None
            self._scout_done = False
            return

        if self._scout_done:
            # 已经派过一个了：活着的就管它撤回，死了不补
            scout = self.units.find_by_tag(self._scout_tag) if self._scout_tag else None
            if scout is not None and scout.tag in self._player_ctrl:
                self._scout_tag = None
                return
            if scout is not None:
                if scout.distance_to(enemy_main) < 12:
                    # 摸到对面了，看够了 → 撤回家采矿（"要么回来"）
                    self.mediator.assign_role(tag=scout.tag, role=UnitRole.GATHERING)
                    if self.mineral_field:
                        scout.gather(self.mineral_field.closest_to(self.start_location))
                    else:
                        scout.move(self.start_location)
                    self._scout_tag = None
                elif scout.is_idle:
                    scout.move(enemy_main)
            return

        # 还没派过 → 抽一个去侦察，标记已派（之后绝不补）
        w = self.mediator.select_worker(target_position=enemy_main)
        if w:
            self.mediator.assign_role(tag=w.tag, role=UnitRole.SCOUTING)
            w.move(enemy_main)
            self._scout_tag = w.tag
            self._scout_done = True

    def _current_role(self, tag: int) -> str | None:
        """反查某单位当前的 role 名（用于接管前记住、归还时恢复）。"""
        for role, tags in self.mediator.get_unit_role_dict.items():
            if tag in tags:
                return role.name if hasattr(role, "name") else str(role)
        return None

    def _handle_player_control(self) -> None:
        """农民选中即让权，手动建造途中保持控制；其他单位仍按命令让权。"""
        now = self.time
        debug = bool(os.environ.get("STEER_DEBUG"))

        cmd_tags: set[int] = set()
        cmd_ability: dict[int, str] = {}
        for a in self.state.actions_unit_commands:
            cmd_tags.update(a.unit_tags)
            name = getattr(getattr(a, "ability_id", None), "name", "")
            for tag in a.unit_tags:
                cmd_ability[tag] = name

        for u in self.units:  # 自己的非建筑单位（农民 + 军队）
            if not u.is_selected:
                continue
            tag = u.tag
            is_worker = u.type_id.name in ("PROBE", "SCV", "DRONE")
            already = tag in self._player_ctrl
            has_cmd = tag in cmd_tags
            if not already and not has_cmd and not is_worker:
                continue  # 选中但还没下命令 → 先不让权（严格"操作即让权"）
            if not already:
                prev = self._current_role(tag)
                self.mediator.assign_role(tag=tag, role=_PLAYER_CONTROL_ROLE)
                release_from_build_tracker(self.mediator, tag)
                if is_worker and self._scout_tag == tag:
                    self._scout_tag = None
                self._player_ctrl[tag] = {"role": UnitRole.GATHERING.name if is_worker else prev,
                                          "until": now + _PLAYER_YIELD}
                self._events.append(
                    {"t": round(now, 1), "msg": f"司令接管 {u.type_id.name}"}
                )
                if debug:
                    print(f"[player-ctrl] t={now:.1f} 接管 {u.type_id.name} "
                          f"tag={tag} 原role={prev}", flush=True)
            elif has_cmd:  # 已让权 + 又有新命令（bot 不碰它→必是司令的）→ 刷新倒计时
                self._player_ctrl[tag]["until"] = now + _PLAYER_YIELD
                if debug:
                    print(f"[player-ctrl] t={now:.1f} 刷新 tag={tag}", flush=True)

            if has_cmd and is_worker:
                if cmd_ability.get(tag, "").startswith("BUILD"):
                    self._player_ctrl[tag]["until"] = now + _PLAYER_BUILD_YIELD
                    self._player_ctrl[tag]["build_until"] = now + _PLAYER_BUILD_MAX_YIELD
                else:
                    self._player_ctrl[tag].pop("build_until", None)

        for tag in list(self._player_ctrl):
            unit = self.all_own_units.find_by_tag(tag)
            if unit is not None and unit.type_id.name in ("PROBE", "SCV", "DRONE"):
                if unit.is_selected:
                    self._player_ctrl[tag]["until"] = max(self._player_ctrl[tag]["until"], now + _PLAYER_YIELD)
                if (now < self._player_ctrl[tag].get("build_until", 0)
                        and player_worker_building(unit)):
                    continue
            if now >= self._player_ctrl[tag]["until"]:
                prev = self._player_ctrl.pop(tag)["role"]
                if unit is not None:
                    # prev 正常都有;拿不到(接管瞬间的一帧窗口)给兜底 role —— 别让它
                    # 避免滞留在司令控制组永远不干活
                    role = UnitRole(prev) if prev else (
                        UnitRole.GATHERING
                        if unit.type_id.name in ("PROBE", "SCV", "DRONE")
                        else UnitRole.ATTACKING
                    )
                    self.mediator.assign_role(tag=tag, role=role)
                if debug:
                    print(f"[player-ctrl] t={now:.1f} 归还 tag={tag} → {prev}",
                          flush=True)

    def enemy_starts_ranked(self) -> list:
        """敌方起始点按"离我家距离"排序 → 稳定槽位 E1(最近)..EN。
        全 bot（combat / oracle / 侦查 / 敌情分栏）统一走它，保证大家对"哪个是 E1"一致。
        1v1 时列表长度为 1，一切退化成原来的 enemy_start_locations[0]。"""
        return sorted(
            self.enemy_start_locations,
            key=lambda p: p.distance_to(self.start_location),
        )

    def focused_enemy_start(self):
        """当前焦点敌人的起始点：参谋长 enemy=E2 选槽，默认最近的 E1。
        所有"敌人相关"的目标解析都相对它；1v1 恒为唯一敌人，行为与旧版一致。"""
        starts = self.enemy_starts_ranked()
        idx = steer.enemy_slot_index((self.steer_order or {}).get("enemy"))
        if idx is None or idx >= len(starts):
            idx = 0
        return starts[idx]

    def _steer_snapshot(self) -> dict:
        """整理战况发布给参谋长：经济 + 我方军队 + 敌情 + 生效命令。

        敌情统一放在 enemies[]（按敌人分栏，不再另存冗余的全体合计）：每个敌方起始点一个
        槽位 E1..EN（E1=离我最近），单位/建筑按最近的敌方起始点归类；army 只报实时可见，
        建筑分 visible（此刻看得到）/ remembered（曾侦查、现在迷雾里，可能已变）。
        1v1 时 enemies 长度为 1。另附 events[]（最近事件流）供参谋长读近况。
        """
        army = Counter(u.type_id.name for u in self.units if u.type_id != UnitID.PROBE)

        # —— 按敌人分栏：每个敌方起始点一个槽位，单位/建筑归到最近的槽位 ——
        starts = self.enemy_starts_ranked()
        enemies = [
            {
                "id": f"E{i + 1}",
                "base": [round(s.x), round(s.y)],
                "dist": round(s.distance_to(self.start_location)),
                "visible": {"army": Counter(), "structures": Counter()},
                "remembered": {"structures": Counter()},
            }
            for i, s in enumerate(starts)
        ]

        def _slot(pos) -> int:
            return min(range(len(starts)), key=lambda i: starts[i].distance_to(pos))

        if starts:
            for u in self.enemy_units:
                if u.is_visible:  # 移动单位只报实时可见（迷雾快照位置不准）
                    enemies[_slot(u.position)]["visible"]["army"][u.type_id.name] += 1
            for st in self.enemy_structures:
                bucket = "visible" if st.is_visible else "remembered"
                enemies[_slot(st.position)][bucket]["structures"][st.type_id.name] += 1
            for e in enemies:  # Counter → dict，方便 JSON
                e["visible"]["army"] = dict(e["visible"]["army"])
                e["visible"]["structures"] = dict(e["visible"]["structures"])
                e["remembered"]["structures"] = dict(e["remembered"]["structures"])

        bases = self.townhalls.amount
        workers = self.workers.amount
        self._detect_events(round(self.time, 1), bases, workers, dict(army), enemies)

        return {
            "time": round(self.time, 1),
            "minerals": self.minerals,
            "vespene": self.vespene,
            "supply": f"{self.supply_used}/{self.supply_cap}",
            "workers": workers,
            "bases": bases,
            "army": dict(army),
            # 自调优诊断字段(纯增量,参谋可忽略):我方建筑编成 + 已研究升级
            # —— 回答「gateway 还在吗/ pylons 够吗/ blink 研究了吗」这类验证台常问的问题
            "structures": dict(
                Counter(u.type_id.name for u in self.structures)
            ),
            "upgrades": sorted(u.name for u in self.state.upgrades),
            "enemies": enemies,
            "events": self._events[-12:],
            "order": self.steer_order,
        }

    def _detect_events(
        self, t: float, bases: int, workers: int, army: dict, enemies: list
    ) -> None:
        """对比上一帧，检测值得注意的事，追加到滚动事件日志（只留最近 12 条）。"""
        prev = self._prev_metrics
        if prev is not None:
            if bases < prev["bases"]:
                self._events.append({"t": t, "msg": f"丢失基地：{prev['bases']}→{bases}"})
            elif bases > prev["bases"]:
                self._events.append({"t": t, "msg": f"新基地建成：共 {bases}"})
            dw = prev["workers"] - workers
            if dw >= 4:
                self._events.append({"t": t, "msg": f"农民骤减 {dw}（疑被攻击/抄家）"})
            lost = prev["army"].get("TEMPEST", 0) - army.get("TEMPEST", 0)
            if lost >= 2:
                self._events.append({"t": t, "msg": f"损失暴风舰 {lost} 艘"})
        # 敌方建筑类型首见（按槽位）→ 帮参谋长察觉对手在憋什么
        for e in enemies:
            seen = self._enemy_seen_types.setdefault(e["id"], set())
            cur = set(e["visible"]["structures"]) | set(e["remembered"]["structures"])
            for s in sorted(cur - seen):
                self._events.append({"t": t, "msg": f"{e['id']} 发现 {s}"})
            seen |= cur
        self._events = self._events[-12:]
        self._prev_metrics = {"bases": bases, "workers": workers, "army": army}

    def register_managers(self) -> None:
        """
        Override the default `register_managers` in Ares, so we can
        add our own managers.
        """
        # 多人混战：python-sc2 用 `3 - player_id`（只对 2 人局成立）算敌方种族，
        # 多人局算不出 → enemy_race 为 None，ares 挑 build 时 .name 崩。
        # 兜底当作 Random（protoss_builds.yml 有 Random build）；1v1 恒非空 → no-op。
        if self.enemy_race is None:
            self.enemy_race = Race.Random
        manager_mediator = ManagerMediator()
        self.combat_manager = CombatManager(self, self.config, manager_mediator)
        self.oracle_manager = OracleManager(self, self.config, manager_mediator)
        # update this one manually (don't add to ares manager hub)
        self.production_manager = ProductionManager(self, self.config, manager_mediator)

        self.manager_hub = Hub(
            self,
            self.config,
            manager_mediator,
            additional_managers=[
                self.combat_manager,
                self.oracle_manager,
            ],
        )

        self.manager_hub.init_managers()

    """
    Can use `python-sc2` hooks as usual, but make a call the inherited method in the superclass
    Examples:
    """

    # async def on_start(self) -> None:
    #     await super(MyBot, self).on_start()
    #
    #     # on_start logic here ...
    #
    # async def on_building_construction_complete(self, unit: Unit) -> None:
    #     await super(MyBot, self).on_building_construction_complete(unit)
    #
    #     # custom on_building_construction_complete logic here ...
    #
    async def on_end(self, game_result) -> None:
        """结局捕获:bench runner 注入 BENCH_DIR 时把本局结果写成 JSON(胜负信号,
        见 docs/bot-self-tuning-plan.md Phase A)。缺省(正常玩法)不写文件。
        纯增量,不影响对局内行为。"""
        await super(MyBot, self).on_end(game_result)
        bench_dir = os.environ.get("BENCH_DIR")
        if not bench_dir:
            return
        import json
        import uuid
        from pathlib import Path

        d = Path(bench_dir)
        d.mkdir(parents=True, exist_ok=True)
        army = Counter(u.type_id.name for u in self.units if u.type_id != UnitID.PROBE)
        payload = {
            "result": getattr(game_result, "name", str(game_result)),
            "game_time": round(self.time, 1),
            "flow": os.environ.get("BUILD", "tempest"),
            "army": dict(army),
            "bases": self.townhalls.amount,
            "workers": self.workers.amount,
            "supply": f"{self.supply_used}/{self.supply_cap}",
        }
        (d / f"game_{uuid.uuid4().hex[:8]}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    async def on_unit_created(self, unit: Unit) -> None:
        await super(MyBot, self).on_unit_created(unit)

        if unit.type_id == UnitID.ORACLE:
            self.mediator.assign_role(tag=unit.tag, role=UnitRole.HARASSING)
            return

        # assign all units to ATTACKING role by default
        if unit.type_id != UnitID.PROBE:
            self.mediator.assign_role(tag=unit.tag, role=UnitRole.ATTACKING)

    async def on_unit_took_damage(self, unit: Unit, amount_damage_taken: float) -> None:
        await super(MyBot, self).on_unit_took_damage(unit, amount_damage_taken)

        self.oracle_manager.on_unit_took_damage(unit)
