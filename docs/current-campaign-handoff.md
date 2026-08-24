# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-24（O461 完整闭环后，O462 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O462 尚未启动。
- 最新已提交代码闭环：`d4d4964 o461 虚空专款优先反腐化补充`。
- 最新已提交交接文档：`27d004d docs 刷新o460迷雾清场交接`。
- O461代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O457-O461：五局均为`Defeat`，即**0胜5负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O460闭环）：**946 passed, 1 skipped**；定向
  `test_production_plans.py`为**604 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O461 对局结果与关键结论

- 正式有效`o461-vh-zerg-macro/game_01`：**Defeat 1746.1s**，无运行错误；
  autopsy、12点state与replay基地时间线均完成。
- O460门实机有效：全局无O403，未再发生迷雾假清场拆舰队。
- 650.9s仅4暴风，旧5舰预置门未开；首虚空867.9s，而851.8s敌已有13腐化。
- 1048.7s一度形成5暴风+7虚空+12追猎+4不朽；1350s为13暴风+4虚空。
- 1450s虚空战损归零后，转换期12追猎与不朽/高模继续耗气；1550s仅92气，
  1579.6s才重下虚空，1603-1627s连续损失7暴风，1631s舰队归零。

## O461 已完整闭环

1. 新增`zerg_macro_voidray_preemptive_active`：650s且4舰即预置6虚空。
2. 转换期追猎帽12→6，释放750矿/300气给虚空恢复。
3. 新增`zerg_macro_voidray_gas_reserve_active`：实际虚空<4且气<150时，
   不朽、追猎、高模直产让位；到150气或4虚空解除。
4. 测试基线仍为**946 passed, 1 skipped**，定向**604 passed**；py_compile与
   production/combat/main import smoke通过。提交为`d4d4964`，未push。

## 接手后立即执行

1. 确认工作区clean后启动O462，不再修改O461闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O463。

## O462 实机验收重点

1. 650-750s出现首批虚空，不再拖到868s。
2. 转换期追猎不再超过6继续吃气；虚空战损后优先回补到4。
3. 保持10+暴风过主战，并继续确认无迷雾假O403。
4. 争取恢复胜局并开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o462-vh-zerg-macro --replay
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
