# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-26（北京时间，O498完整闭环后）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O499尚未启动。
- 最新战术闭环：`e927b4a o498 修复终局竞态并强化腐化生存链`。
- O498代码、测试和战报已本地提交；本文档提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O494-O498：**1胜4负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O498闭环）：**954 passed, 1 skipped**；定向
  `test_production_plans.py + test_push_gate.py`为**636 passed**，py_compile与
  production/voidray/tempest/combat/main import smoke通过。

## O498 对局结果与关键结论

- 正式有效 **Defeat 1467.9s**。我方二/三矿147.9/386.4s；电脑83.9s二矿并
  持续扩到1448.1s。三矿长期零塔，最终0基地、27工、1观察者。
- 首塔627s因在途黄单报成交，但657-1048s持续零塔；补电反复命中局部5水晶帽。
- 1032.8s气601/矿40触发转矿，1121.9s气533/矿35却被60s保险丝解除。
- 831/835s暴风6→1；后段恢复11暴风+6虚空，1422-1434s面对17腐化+6大龙
  每4秒损2暴风，主舰归零。
- bench首个尝试也已在`run.log.1`证实正常Defeat，但旧PID竞态在结果JSON写入前
  杀掉run.py并在重试前覆盖state/replay；不能做独立硬门，未另计认证样本。

## O498 已完整闭环

1. 首塔基金只认局部物理炮塔实体成交；在途黄单消失后可重开基金。
2. 零塔分矿补电生存帽5→7，常态3水晶帽不变。
3. Zerg Macro气≥250且矿<400时禁止60s保险丝复气。
4. 腐化信用权重2→3；全局腐化劣势可以打断commit推进。
5. SC2退出后给run.py 15s写结局，修复正常Defeat/Victory被误判崩溃的竞态。
6. 测试基线为**954 passed, 1 skipped**，定向**636 passed**；py_compile与
   production/voidray/tempest/combat/main import smoke通过。提交为`e927b4a`，未push。

## 接手后立即执行

1. 若用户要求继续，确认工作区clean后启动O499，不再修改O498闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、
   战报与本地提交后才能继续O500。

## O499 实机验收重点（若继续）

1. SC2正常终局不再被bench误判异常，结果JSON自然落盘。
2. 在途首塔黄单消失后基金重开；零塔三矿最多7水晶寻找可用供电槽并落物理塔。
3. 三矿高气低矿转矿持续到矿≥400或气<250。
4. 4腐化对6暴风+6追猎即撤；全局劣势即使commit中也回掩体。
5. 重新争取胜局。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o499-vh-zerg-macro --replay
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
