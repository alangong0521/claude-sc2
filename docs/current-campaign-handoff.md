# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-24（O460 完整闭环后，O461 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O461 尚未启动。
- 最新已提交代码闭环：`33beabf o460 阻断迷雾假清场拆舰队`。
- 最新已提交交接文档：`00e73ad docs 刷新o459清场闭环交接`。
- O460代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O456-O460：`Victory / Defeat / Defeat / Defeat / Defeat`，即
  **1胜4负**；当前连胜 **0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O460闭环）：**946 passed, 1 skipped**；定向
  `test_production_plans.py`为**604 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O460 对局结果与关键结论

- 启动首尝试被bench判无结果并自动重试，不计正式样本；正式有效样本
  `o460-vh-zerg-macro/game_01`为**Defeat 1820.5s**，无bot运行错误。
- autopsy、12点state取证和replay基地时间线已完成；存款峰值1780，基地峰4。
- O458编成再次成立：900s有8暴风+7虚空+4不朽；1000s有12暴风+6虚空；
  1398s达到15暴风+6虚空+12追猎+4不朽。
- 败因是O459并行清场被过早激活：
  - 1450s敌仍有15腐化+17蟑螂等，1498s仍有7腐化+9蟑螂。
  - 1494s刚丢3→2矿，1501s却因短暂视野收缩触发O403，1502s同时触发
    O449经济召回；清场lane优先级更高，舰队仍被拆开。
  - 1539-1559s敌重新显形为18腐化+20蟑螂+5飞龙等，1566s又误触O403。
  - 1599s我方仍有16暴风+2虚空；1623-1643s连续损失14艘暴风，1659s
    舰队归零。
- 当前判断：O459四类目标合并本身仍应保留，但只能在“信用敌军已降为残余且
  没有舰队召回”时使用；不能再以单帧视野作为终局开关。

## O460 已完整闭环

1. `terminal_cleanup_active`新增120s敌军supply信用门，只有
   `enemy_army_supply_credited<=24`才允许终结；24.0/24.1边界已测。
2. 同时新增180s腐化信用门，只有`credited_corruptors<=2`才允许拆舰队；
   2/3边界已测。
3. 新增`terminal_cleanup_parallel_dispatch_allowed`，经济崩塌召回、敌空军
   90s撤锁、基地威胁召回任一激活时，空军召回优先于清场lane；地面仍可并行。
4. `docs/battle-log.md`已追加O460；代码、测试和战报提交为`33beabf`。未尝试
   push，符合用户要求。

## 接手后立即执行

1. 确认工作区clean后启动O461，不再修改O460闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O462。

## O461 实机验收重点

1. 复现12-16暴风、4-7虚空及完整地面/施法支援。
2. 敌大军进迷雾后120s信用窗内不得出现O403；腐化信用3+时不得拆分空军。
3. 丢矿、敌空军再现或基地受压时，空军必须先回防并保持暴风/虚空编队。
4. 只有敌军信用≤24且腐化信用≤2后，才开启O459四类目标并行搜残。
5. 争取把O459已证明可打穿主力的编成转成胜局，重新开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o461-vh-zerg-macro --replay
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
