# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-25（O468 完整闭环后，O469 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O469 尚未启动。
- 最新战术闭环：`69e75ed o468 返航改救热点并补足守军`。
- O468代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O464-O468：`Victory / Defeat / Defeat / Defeat / Defeat`，即
  **1胜4负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O468闭环）：**946 passed, 1 skipped**；定向
  `test_production_plans.py + test_push_gate.py`为**630 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O468 对局结果与关键结论

- 首次运行在游戏时间1411.6s被bench判停滞并自动重试，不计正式样本。
- 正式有效`o468-vh-zerg-macro/game_01`：**Defeat 1697.7s**，无运行错误；
  autopsy、12点state与replay基地时间线均完成。
- 751.3s有6暴风+5虚空+12地面支援，851.8s为6暴风+6虚空；1181.2s仍有
  7暴风+4虚空、三矿55农及2405矿/2256气，但狂热/追猎/不朽/执政官仅10。
- 1090.5s在10守军时触发O390；1114.2s敌空军再现后进入O446返航锁。
  1180.4/1183.3s两个零塔矿各遭4兵，返航空军仍去静态锚点而非热点矿。
- 1205.4s掉三→两矿；1213.4/1229.5s各损失2暴风，1241.5s主舰归零。
  O451/override本局未触发，因O449启动时舰队和守军已不达释放门。

## O468 已完整闭环

1. Zerg Macro O390新增地面守军≥12出发门。
2. 900s后常备12地面守军，不足时纯矿狂热压过高模预留。
3. O446返航期间使用4兵hot门，有热点先救受袭矿、无热点才守静态锚点。
4. 零塔分矿允许第4根局部自救水晶，常态水晶帽仍为3。
5. 测试基线仍为**946 passed, 1 skipped**，定向**630 passed**；py_compile与
   voidray/production/combat/main import smoke通过。提交为`69e75ed`，未push。

## 接手后立即执行

1. 确认工作区clean后启动O469，不再修改O468闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O470。

## O469 实机验收重点

1. 900s后守军不足12时不得O390，生产侧能用狂热补齐而非永久蹲守。
2. O446返航遇4兵时空军改航实际受袭矿，保住三矿。
3. 零塔分矿第4水晶能带出首塔，避免长期0塔反复告警。
4. 若发生O449/O451，继续验收12守军释放与override四兵回援；若进入终局，
   验收16点20s轮转清场。
5. 重新争取胜局并开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o469-vh-zerg-macro --replay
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
