# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-26（北京时间，O502完整闭环后）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O503尚未启动。
- 最新战术闭环：`8de909a o502 拆分终结空军并停止静态派工`。
- O501/O502代码、测试和战报已本地提交；本文档提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O498-O502：**2胜3负**；当前连胜**1**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O499闭环）：**955 passed, 1 skipped**；定向
  `test_production_plans.py + test_push_gate.py`为**637 passed**，py_compile与
  production/voidray/tempest/combat/main import smoke通过。

## O502 对局结果与关键结论

- 正式有效 **Victory 2012.9s**。我方二/三/四矿148.0/386.2/1025.9s；
  终局4矿61工、17暴风+8虚空+6追猎+4不朽+3高模，当前连胜1。
- O501修复兑现：四矿基金持有到Nexus实体；停气气603→501且矿到400才解除；
  首塔被拆后基金持续重新武装。整局无暴风损失。
- O403从1461s生效，但电脑持续重建到1856s，清场又拖552s，终局银行8986/2597。

## O501/O502 已完整闭环

1. O501：Nexus基金只认真实实体；停气豁免角色仍摘气矿簿记；首塔被拆后基金重武装。
2. O502：终结期17暴风拆4条lane、8虚空拆2条lane并行扫重建点。
3. O502：O403安全门成立后停止静态守卫/首塔基金派工。
4. 测试基线为**955 passed, 1 skipped**，定向**637 passed**；py_compile与
   production/voidray/tempest/combat/main import smoke通过。提交为`cbb8cef`、
   `8de909a`，未push。

## 接手后立即执行

1. 若用户要求继续，确认工作区clean后启动O503，不再修改O502闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、
   战报与本地提交后才能继续O504。

## O503 实机验收重点（若继续）

1. O403后暴风4组+虚空2组并行扫点。
2. 终结期不再刷O380/O384静态派工。
3. 保持四矿、转矿和主舰生存修复，缩短终结尾巴并争取两连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o503-vh-zerg-macro --replay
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
