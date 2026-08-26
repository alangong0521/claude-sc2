# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-26（北京时间，O493完整闭环后）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O494尚未启动。
- 最新战术闭环：`5e6604c o493 提前扩张并贯通零塔供电`。
- O493代码、测试和战报已本地提交；本文档提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O489-O493：五局均Defeat，即 **0胜5负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O493闭环）：**948 passed, 1 skipped**；定向
  `test_production_plans.py + test_push_gate.py`为**632 passed**，py_compile与
  production/voidray/combat/main import smoke通过。

## O493 对局结果与关键结论

- 正式有效`o493-vh-zerg-macro/game_01`：**Defeat 1194.9s**，墙钟336s，
  实测约3.56×实时速度，无运行错误。
- autopsy、23个关键state与replay基地时间线已完成。我方二/三矿开工
  229.2/491.6s；电脑扩到1065.3s。
- 二矿较O484/O485胜局约148s慢85s；三矿在521.8/551.9s补电均被
  `pylon_local_cap`拦下，563s遧17地面波，712s遧18地面+17空军波掉矿。
- 600s已4主舰，但真转换仍吃650s/5舰旧门，698s才下首个虚空订单、
  735s首艘成型，晚于711s的11腐化+6飞龙波。

## O493 已完整闭环

1. Zerg Macro首扩独占基金220→150s。
2. 零塔新矿补电继承生存豁免；常规3水晶帽不变，生存口径可到5。
3. 虚空真转换门650s/5舰→600s/4舰，与预置目标门对齐。
4. 测试基线为**948 passed, 1 skipped**，定向**632 passed**；py_compile与
   production/voidray/combat/main import smoke通过。提交为`5e6604c`，未push。

## 接手后立即执行

1. 若用户要求继续，确认工作区clean后启动O494，不再修改O493闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、
   战报与本地提交后才能继续O495。

## O494 实机验收重点（若继续）

1. 二矿开工回到约150s，不再拖到220s以后。
2. 三矿局部3水晶却零塔时，第4/5根救援水晶与首塔链能闭环。
3. 600s且已4主舰时开始虚空转换，首虚空显著早于735s。
4. 保住三矿并重新争取胜局、开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o494-vh-zerg-macro --replay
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
