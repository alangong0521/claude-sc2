# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-26（北京时间，O499完整闭环后）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O500尚未启动。
- 最新战术闭环：`1c9ddbc o499 收紧转矿解除并提前安全清场`。
- O499代码、测试和战报已本地提交；本文档提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O495-O499：**2胜3负**；当前连胜**1**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O499闭环）：**955 passed, 1 skipped**；定向
  `test_production_plans.py + test_push_gate.py`为**637 passed**，py_compile与
  production/voidray/tempest/combat/main import smoke通过。

## O499 对局结果与关键结论

- 正式有效 **Victory 1310.3s**，bench自然取得结果JSON，无误判/重试。
- 我方二/三矿159.3/392.5s；三矿775s掉落、823.2s重建，四矿924.5s落地；
  终局4矿57工、200人口、17暴风+8虚空+5追猎+4不朽+3高模。
- 整局无损失暴风事件，O498腐化撤退/护航链兑现。
- `(70,94)`零塔基地被支援硬帽拦到终局843s；968-1023s转矿被keep_gas五次
  在约200矿旁路解除；1201s安全清场条件已近满足但O403拖到1245s。

## O499 已完整闭环

1. 每个物理零塔分矿动态预留3个支援塔硬账位，实体首塔出现后自动回收。
2. keep_gas解除同样服从矿≥400或气<250恢复线，不再旁路紧急转矿。
3. Zerg Macro安全终结可见残兵帽12→16，敌军信用/腐化信用门不变。
4. 测试基线为**955 passed, 1 skipped**，定向**637 passed**；py_compile与
   production/voidray/tempest/combat/main import smoke通过。提交为`1c9ddbc`，未push。

## 接手后立即执行

1. 若用户要求继续，确认工作区clean后启动O500，不再修改O499闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、
   战报与本地提交后才能继续O501。

## O500 实机验收重点（若继续）

1. 零塔三矿突破支援硬账，落出物理首塔。
2. 高气低矿转矿不再被keep_gas在约200矿旁路解除。
3. 敌军信用≤24、腐化≤2且可见残兵13-16时提前进入O403。
4. 保持17暴风+8虚空主力生存，争取两连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o500-vh-zerg-macro --replay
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
