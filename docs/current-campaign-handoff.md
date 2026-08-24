# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-24（O459 完整闭环后，O460 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O460 尚未启动。
- 最新已提交代码闭环：`a5b6da2 o459 并行合并终局清场目标`。
- 最新已提交交接文档：`10da15c docs 刷新o458预防包交接`。
- O459代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O455-O459：`Defeat / Victory / Defeat / Defeat / Defeat`，即
  **1胜4负**；当前连胜 **0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O459闭环）：**944 passed, 1 skipped**；定向
  `test_production_plans.py`为**602 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O459 对局结果与关键结论

- 正式有效样本：`o459-vh-zerg-macro`，**Defeat 2909.8s**，无运行错误。
- autopsy、关键 state 取证和 replay 基地时间线已完成；summary 记录存款峰值
  7770、卡人口964s，终局兵力敌41对我12。
- 本局中后期正面体系已经打穿电脑主力：
  - 1716s：17暴风+6虚空，对18腐化+6飞龙仍存活。
  - 2286s：20暴风+4虚空，敌方只剩2腐化+2蟑螂。
  - 2459s：敌方只剩1工蜂；我方仍有21暴风+5虚空及完整支援。
- 败因不是正面战力，而是终局搜残失效：
  - `worker`目标优先级让全舰队整团追逐单个工蜂。
  - 隐蔽 Hatchery 没有被及时纳入并行搜索。
  - 2676s敌方已恢复35工蜂。
  - 2909s敌方恢复到6 Hatchery、16腐化和完整地面军，最终翻盘。
- 当前判断：编成、运营和正面换血已具备赢法；最短板已经转为“优势局可靠
  终结”，必须先修复清场，不能直接把 O459 当作普通战力不足继续堆兵。

## O459 已完整闭环

1. `terminal_cleanup_target_class`中，已知基地/可见结构之后改为巡逻点优先于
   单个工蜂，避免整支舰队被工蜂吸走。
2. 新增`terminal_cleanup_parallel_targets`，按顺序合并并去重：
   - 已知敌方基地
   - 可见敌方结构
   - 可见敌方单位
   - 最多12个未揭视野巡逻点
3. CombatManager终局并行lane不再要求“敌方单位和结构均为空”才开启；即使
   存在工蜂或少量残兵，各兵种仍会分派到合并后的不同目标。
4. 新增单测覆盖四类目标顺序、重复坐标去重、`limit=3/0`边界，以及巡逻点与
   工蜂并存时优先`patrol`；并修正`limit<=0`仍返回首目标的边界问题。
5. `docs/battle-log.md`已追加O459；代码、测试和战报提交为`a5b6da2`。未尝试
   push，符合用户要求。

## 接手后立即执行

1. 确认工作区clean后启动O460，不再修改O459闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O461。

## O460 实机验收重点

1. 复现O459的中后期强编成：17-21暴风、4-6虚空及完整地面/施法支援。
2. 敌方主力被清空后，各兵种同时搜索已知基地、可见目标和不同巡逻点。
3. 单个工蜂或少量残兵不能再吸走整支舰队。
4. 隐藏/重建Hatchery应在敌方重新滚起经济前被发现并摧毁。
5. 优势局终局时间应显著短于O459的2909.8s，并争取重新取得胜局、开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o460-vh-zerg-macro --replay
```

## 每个有效样本的不可跳过硬门

1. `scripts/autopsy_summary.py`
2. state关键帧聚合
3. `scripts/replay_bases.py`
4. 至少3项互相区分、有数据依据的实际优化
5. 对应纯函数/单测
6. py_compile、完整`pytest tests -q`、import smoke
7. 更新`docs/battle-log.md`
8. 本地commit；不再尝试push
9. 工作区clean后才可启动下一局

## token降耗执行规约

- 新阶段优先从本文件恢复，不读取battle-log大段尾部。
- state只输出8-12个关键时间点和所需字段，不列全量文件。
- 一次shell调用合并autopsy、录像与关键帧聚合。
- 定向测试、全量测试、import smoke各自合并，成功输出控制在1,000 token内。
- 对局监控尽量由单个本地脚本汇总，只在结果或关键异常时返回模型。
- 不重复打印完整git diff；只看`--stat`和相关hunk。
- 每个种族/风格完成后开启新Codex会话，继续引用本文件。
- handoff甜点按已使用比例计算：已使用约50-60%（剩余40-50%）时，在最近的
  单局完整硬门边界切换；剩余>55%通常继续下一轮。避免在剩余68%时过早切换并
  额外支付约15-30k tokens的规则与仓库重建成本。
