# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-25（O462 完整闭环后，O463 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O463 尚未启动。
- 最新已提交代码闭环：`7cc7dfa o462 崩塌舰队优先守实际受袭矿`。
- 最新已提交交接文档：`adcf2e8 docs 刷新o461虚空专款交接`。
- O462代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O458-O462：五局均为`Defeat`，即**0胜5负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O462闭环）：**946 passed, 1 skipped**；定向
  `test_production_plans.py`为**604 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O462 对局结果与关键结论

- 正式有效`o462-vh-zerg-macro/game_01`：**Defeat 1481.0s**，无运行错误；
  autopsy、12点state与replay基地时间线均完成。
- 首虚空683.0s，比O461提前184.9s；751s已有5暴风+4虚空，852s有6虚空，
  O461预置与专款方向成立。
- 常规护航漏过O461的追猎帽：650s 2追猎→699s 8→751s 12。
- 956s三矿→两矿、1294s两矿→一矿；O449固定回主基，未截击多次4只地面兵
  拆裸矿。1481s基地清零时仍有7暴风+5虚空，败因是保矿而非舰队先归零。

## O462 已完整闭环

1. 常规护航`zerg_rush_late_stalker_escort_needed`的转换期追猎地板12→6，
   与反空pivot统一。
2. 崩塌召回优先当前hot base，否则守最暴露矿，不再固定回主基。
3. O449激活时hot-base威胁门6→4，正常运营仍为6。
4. 测试基线仍为**946 passed, 1 skipped**，定向**604 passed**；py_compile与
   production/combat/main import smoke通过。提交为`7cc7dfa`，未push。

## 接手后立即执行

1. 确认工作区clean后启动O463，不再修改O462闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O464。

## O463 实机验收重点

1. 保持650-750s形成4虚空，转换期追猎不得继续补过6。
2. 掉矿后舰队转向实际受袭矿；4只拆矿兵也应触发截击。
3. 保住至少两矿与10+主舰进入后期，继续确认无迷雾假O403。
4. 争取恢复胜局并开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o463-vh-zerg-macro --replay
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
