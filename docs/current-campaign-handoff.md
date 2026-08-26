# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-26（北京时间，O495完整闭环后）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O496尚未启动。
- 最新战术闭环：`877c790 o495 串行防守扩张并冻结满编产能`。
- O495代码、测试和战报已本地提交；本文档提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O491-O495：**1胜4负**；当前连胜**1**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O495闭环）：**949 passed, 1 skipped**；定向
  `test_production_plans.py + test_push_gate.py`为**633 passed**，py_compile与
  production/voidray/combat/main import smoke通过。

## O495 对局结果与关键结论

- 首次尝试在强胜势阶段SC2异常退出，无结果，不计有效样本；bench重试
  取得正式有效 **Victory 1126.9s**，无运行错误，当前连胜1。
- autopsy、11个关键state与replay基地时间线已完成。我方二/三/四/五矿开工
  169.3/394.2/873.8/961.9s。
- 终局5矿、56农民、16暴风+8虚空+6追猎+4不朽+3高模+2狂热+
  观察者。799.6s已8虚空，900s达16暴风+8虚空；虚空战损到6-7时
  没有O390，恢复8后1092.9s才出击。1104.7s进O403，22.2s后结束。

## O495 已完整闭环

1. 在建Nexus立即获得首塔生存豁免，缩短建筑期裸矿黑窗。
2. 四矿起任一就绪基地物理零塔时暂停下一矿，首塔出现自动解冻。
3. 人口≥195、16暴风+8虚空完整时星门封顶5座，战损后自动解冻。
4. 测试基线为**949 passed, 1 skipped**，定向**633 passed**；py_compile与
   production/voidray/combat/main import smoke通过。提交为`877c790`，未push。

## 接手后立即执行

1. 若用户要求继续，确认工作区clean后启动O496，不再修改O495闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、
   战报与本地提交后才能继续O497。

## O496 实机验收重点（若继续）

1. 四矿在建期即落首塔，不再有70s级裸矿黑窗。
2. 四矿物理零塔时不继续开五矿，首塔后恢复。
3. 满编16暴风+8虚空时星门停在5座，战损时恢复扩产。
4. 复现强编成并争取两连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o496-vh-zerg-macro --replay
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
