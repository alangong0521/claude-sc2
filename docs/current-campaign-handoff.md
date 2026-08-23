# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-23

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`
- 最新本地闭环提交：`ecf0bd0 o453 提前虚空并直研风暴`。
- **本地提交尚未push**：环境访问GitHub时代理`127.0.0.1:1`拒绝；司令已明确
  后续不用管push失败，保留本地commit并持续推进，不再重试push。
- 当前主目标：继续 Zerg Macro；最近5局0胜5负，连胜0。
- O453：Defeat 1013.0s；快空军样本，699s已有5暴风/448气但0虚空，787s突现
  10腐化+重地面，851s主舰清零；Archive566s但Storm851s才完成。五星门地板
  dispatched 12次却峰5。已落地虚空预警750→650s、Archive就绪直研Storm、
  五星门改全部实体+tracker硬账。
- 最新测试基线：941 passed, 1 skipped；production/combat/templar/main import
  smoke通过。

## O453 后的实机待验收项（O454）

1. 650-750s已有2-4实际虚空，首腐化海前成型。
2. Archive就绪直接研究Storm，约750s前完成并有真实确认。
3. 五星门地板不再重复派工，实体峰稳定5。
4. 快空军波下保住8+主舰进入1000s。
5. 恢复中长局经济打击并争取首胜。

## 每个有效样本的不可跳过硬门

1. `scripts/autopsy_summary.py`
2. state关键帧聚合
3. `scripts/replay_bases.py`
4. 至少3项互相区分、有数据依据的优化实际落地
5. 对应纯函数/单测
6. py_compile、完整`pytest tests -q`、import smoke
7. 更新`docs/battle-log.md`
8. commit并尝试push `develop`；push失败则记录原因，下一步完成后重试，不阻塞推进
9. 以上完成后才可启动下一局

## token降耗执行规约

- 新阶段优先从本文件恢复，不读取battle-log大段尾部。
- state只输出8-12个关键时间点和所需字段，不列全量文件。
- 一次shell调用合并autopsy、录像与关键帧聚合。
- 定向测试、全量测试、import smoke各自合并，成功输出控制在1,000 token内。
- 对局监控尽量由单个本地脚本汇总，只在结果或关键异常时返回模型。
- 不重复打印完整git diff；只看`--stat`和相关hunk。
- 每个种族/风格完成后开启新Codex会话，继续引用本文件。
- 上下文handoff甜点明确按**已使用比例**计算：已使用约50-60%（即剩余40-50%）
  时，在最近的“单局已完成尸检/优化/测试/战报/本地commit”硬门边界切换；
  剩余>55%通常继续下一轮，除非阶段完成或预计下一轮异常长。避免在剩余68%时
  过早切换并额外支付约15-30k tokens的规则/仓库重建成本。push失败只记录并在
  下一步后重试，不再作为停局或handoff的必要条件。
