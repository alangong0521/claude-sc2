# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-25（O466 完整闭环后，O467 启动前）

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`。
- 当前无正在运行的对局；O467 尚未启动。
- 最新战术闭环：`4f5d664 o466 二矿成型舰队解除永久锁守`。
- O466运行修复：`3a52d08 o466 修复首波仲裁作用域`。
- 最新交接文档：`eeb8d48 docs 刷新o465资源仲裁交接`。
- O466代码、测试和战报均已本地提交；本交接提交后工作区应为clean。
- 用户已明确：不用处理或重试 GitHub push，保留本地 commit 并持续推进。
- 当前主目标仍是 Zerg Macro 严格认证。
- 最近5局 O462-O466：`Defeat / Defeat / Victory / Defeat / Defeat`，即
  **1胜4负**；当前连胜**0**。
- 认证要求仍未达成：最近5局至少3胜且必须3连胜。
- 最新测试基线（O466闭环）：**946 passed, 1 skipped**；定向
  `test_production_plans.py`为**604 passed**，py_compile与
  voidray/production/combat/main import smoke通过。

## O466 对局结果与关键结论

- 正式有效`o466-vh-zerg-macro/game_01`：**Defeat 1979.4s**，无运行错误；
  autopsy、12点state与replay基地时间线均完成。
- 前两次`UnboundLocalError`异常及一次SC2停滞均不计战绩；作用域修复已提交。
- 650s已有8暴风，首虚空703.1s；852s为13暴风+6虚空，956-1690s长期19舰。
- 903s掉至两矿后O449永久锁守；O451要求3矿才释放，19舰无法断经济。
- 1358s掉一矿，敌滚大后1735-1759s连续损失12暴风。

## O466 已完整闭环

1. O451受控出击基地门3→2，仍需守满180s、12舰和2虚空；单矿禁止。
2. 崩塌狂热触发敌地面10→4。
3. 崩塌狂热目标8→12。
4. 测试基线仍为**946 passed, 1 skipped**，定向**604 passed**；py_compile与
   production/combat/main import smoke通过。提交为`4f5d664`，未push。

## 接手后立即执行

1. 确认工作区clean后启动O467，不再修改O466闭环。
2. 对局结束后一次性完成autopsy summary、8-12个state关键帧和replay基地
   时间线。
3. 根据有效样本落地至少3项有数据依据且互相区分的优化，完成测试、战报与
   本地提交后才能继续O468。

## O467 实机验收重点

1. 两矿O449守满180s后，12舰+2虚空应触发O451受控出击。
2. 4+拆矿兵触发狂热补到12，空军出击时收入点仍有守军。
3. 若进入终局，验收16点20s轮转清场。
4. 重新争取胜局并开启连胜。

启动命令：

```bash
cd /Users/calla/work/claude-sc2/ares-bot
poetry run python bench.py \
  --flow carrier --diff VeryHard --race Zerg \
  --map AbyssalReefLE --ai-build Macro \
  -n 1 --tag o467-vh-zerg-macro --replay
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
