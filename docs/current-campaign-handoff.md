# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-25（O464 胜局完整闭环后，O465 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O465 尚未启动。
- 最新已提交代码闭环：`a35a8d2 o464 轮转十六点终局清场`。
- 最新已提交交接文档：`90719fe docs 刷新o463预置包交接`。
- O464代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O460-O464：`Defeat / Defeat / Defeat / Defeat / Victory`，即
  **1胜4负**；当前连胜**1**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O464闭环）：**946 passed, 1 skipped**；定向
  `test_production_plans.py`为**604 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O464 对局结果与关键结论

- 正式有效`o464-vh-zerg-macro/game_01`：**Victory 2619.3s**，无运行错误；
  autopsy、12点state与replay基地时间线均完成。
- 900s已有8暴风；1101s形成9暴风+7虚空；1398s达到18暴风+6虚空。
- 终局为18暴风+6虚空+1航母+6追猎及完整支援、5矿、199人口。
- 1377s首次安全O403到2619s结束仍耗1242s；期间电脑重建二十余座Hatchery。
- 清场慢因：仅12巡逻点、兵种lane固定、单个可见工蜂占TEMPEST lane0。

## O464 已完整闭环

1. Zerg Macro终局巡逻12→16点，其他组合仍6。
2. 新增20s lane phase，各兵种错位目标定时整体轮转。
3. 合并顺序改为已知基地→结构→巡逻→单位，单工蜂不再占主舰lane0。
4. 测试基线仍为**946 passed, 1 skipped**，定向**604 passed**；py_compile与
   production/combat/main import smoke通过。提交为`a35a8d2`，未push。

## 接手后立即执行

1. 确认工作区clean后启动O465，不再修改O464闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O466。

## O465 实机验收重点

1. 复现18暴风+6虚空及5矿终局体系。
2. O403后各兵种每20s轮转16个扩张点，单工蜂不能吸住主舰。
3. 把O403到结束的1242s显著压缩，争取两连胜。
4. 认证仍需最近5局至少3胜且3连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o465-vh-zerg-macro --replay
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
