# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-25（O463 完整闭环后，O464 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O464 尚未启动。
- 最新已提交代码闭环：`5e18991 o463 前移首轮地空预置包`。
- 最新已提交交接文档：`28a1185 docs 刷新o462保矿闭环交接`。
- O463代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O459-O463：五局均为`Defeat`，即**0胜5负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O463闭环）：**946 passed, 1 skipped**；定向
  `test_production_plans.py`为**604 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O463 对局结果与关键结论

- 正式有效`o463-vh-zerg-macro/game_01`：**Defeat 1238.6s**，无运行错误；
  autopsy、12点state与replay基地时间线均完成。
- O462追猎帽有效：699s短暂7只（在途），751s回到6且不再涨12；首虚空683s。
- 546-553s敌10地面同时压两矿，当时仅1-5暴风，无虚空/狂热屏障；702s第二波
  后743/775s连续掉两矿。598s仍有1105矿/205气，资源足够提前预置。
- 944-948s连续损失5暴风，956s主舰归零；后续无军队重建失败。

## O463 已完整闭环

1. 狂热预置600→520s，纯矿补到6。
2. 不朽扩编700→520s，上限2→4。
3. 4主舰虚空预置650→600s，争取633s首虚空赶上702s第二波。
4. 测试基线仍为**946 passed, 1 skipped**，定向**604 passed**；py_compile与
   production/combat/main import smoke通过。提交为`5e18991`，未push。

## 接手后立即执行

1. 确认工作区clean后启动O464，不再修改O463闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O465。

## O464 实机验收重点

1. 546s首波前形成狂热/不朽屏障，650s前出现首批虚空。
2. 保住三矿进入900s，转换期追猎不得继续补过6。
3. 保持10+主舰进入后期，继续确认无迷雾假O403。
4. 争取恢复胜局并开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o464-vh-zerg-macro --replay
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
