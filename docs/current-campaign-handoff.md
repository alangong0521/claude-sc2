# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-26（北京时间，O494完整闭环后）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O495尚未启动。
- 最新战术闭环：`199cebb o494 满编虚空护航并兑现健康扩张`。
- O494代码、测试和战报已本地提交；本文档提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O490-O494：五局均Defeat，即 **0胜5负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O494闭环）：**949 passed, 1 skipped**；定向
  `test_production_plans.py + test_push_gate.py`为**633 passed**，py_compile与
  production/voidray/combat/main import smoke通过。

## O494 对局结果与关键结论

- 正式有效`o494-vh-zerg-macro/game_01`：**Defeat 1910.5s**，墙钟675s，
  实测约2.83×实时速度，无运行错误。
- autopsy、16个关键state与replay基地时间线已完成。我方二/三矿开工
  147.9/387.0s，但整局未落四矿；电脑扩到1871.8s。
- 956-1575s长期12暴风，但虚空从8艘掉到1-3艘后仍在1030/1107/1243/
  1397/1562s反复O390。1562s再出门后，1579s显形18腐化+5大龙，
  1599s暴风12→5，1615s掉矿。
- 三矿在732-1596s多次物理零塔，1505/1536/1566s首塔仍被
  `zerg_macro_capped`拦下。930.9s已触发健康扩张，但EC无prioritize，
  5星门/6兵营使存款永远不到400。

## O494 已完整闭环

1. O390实场虚空屏障2→8；7不出击、8才放行。
2. 零物理塔保护持有到实体出现；在途不假成交，首塔跳过Macro常规帽。
3. 健康扩张ExpansionController强制prioritize，确保四矿Nexus成交。
4. 测试基线为**949 passed, 1 skipped**，定向**633 passed**；py_compile与
   production/voidray/combat/main import smoke通过。提交为`199cebb`，未push。

## 接手后立即执行

1. 若用户要求继续，确认工作区clean后启动O495，不再修改O494闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、
   战报与本地提交后才能继续O496。

## O495 实机验收重点（若继续）

1. 实场虚空<8时不再O390，屏障恢复到8才出击。
2. 零物理塔矿的首塔真正落地，不再被在途记录/常规帽假拦截。
3. 12暴风且健康矿区不足后落四矿，不再长期卡三矿。
4. 保住主舰与经济，重新争取胜局、开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o495-vh-zerg-macro --replay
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

## 游戏时间提速口径

- O493在`REALTIME=False`+`GameStep=2`下为1194.9游戏秒/336墙钟秒，约3.56×。
- 内存当时约60%可用，不是瓶颈；单lane主要受SC2单局模拟与API串行链路限制。
- `GAME_STEP=4/6/8`可减少回调/API往返，但会改变微操、撤退、召回和生产
  决策频率，属于战术变量，不能在当前严格认证中直接切换。
- 如需评估，应在单局完整硬门边界做非认证step 2/4 A/B，比较墙钟、结果和
  关键战术事件偏移；当前认证保持`GameStep=2`。

## token降耗执行规约

- 新阶段优先从本文件恢复，不读取battle-log大段尾部。
- state只输出8-12个关键时间点和所需字段，不列全量文件。
- 一次shell调用合并autopsy、录像与关键帧聚合。
- 定向测试、全量测试、import smoke各自合并，成功输出控制在1,000 token内。
- 对局监控尽量由单个本地脚本汇总，只在结果或关键异常时返回模型。
- 不重复打印完整git diff；只看`--stat`和相关hunk。
