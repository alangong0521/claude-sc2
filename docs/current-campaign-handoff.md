# VeryHard carrier 严格认证：当前短交接

更新时间：2026-08-22

## 固定攻坚顺序

1. Zerg Macro：最近5局至少3胜且3连胜
2. Zerg Air：最近5局至少3胜且3连胜
3. Terran Air：最近5局至少3胜且3连胜
4. Zerg Timing：稳定3连胜

Terran Macro 已完成严格认证：O414b/O415b/O416b 三连胜。

## 当前状态

- 分支：`develop`
- 最新本地提交：`bb0c8cf o434 虚空成型口径与转换资源仲裁`。
- **当前提交尚未push**：环境访问GitHub时代理`127.0.0.1:1`拒绝，去代理
  直连443也超时。按CLAUDE.md最新规则，push失败不阻碍推进；记录待推送提交，
  工作区clean即可开下一局，并在下一步本地commit后重试push。
- 当前主目标：继续 Zerg Macro；最近5局0胜5负，连胜0。
- O434：Defeat 1304.7s，已完成日志/state/录像尸检、3项优化、全量测试、
  battle-log和本地commit；push失败已记录，不阻碍O435。
- 最新测试基线：932 passed, 1 skipped；生产模块import smoke通过。

## O434 后的实机待验收项

1. 腐化信用达到4即把Gateway目标从4提高到6（O434已实机通过，需防回归）。
2. 实际在场VOIDRAY达到4前持续暂停新TEMPEST/CARRIER；pending不再凑成型数。
3. 转换期追猎补到12即暂停，4虚空成型后恢复常态16追猎目标。
4. 腐化离开视野后的60s信用期仍冻结常态新增塔；35+supply大波豁免不变。
5. 首批4虚空应明显早于O434的859.8s，并接住约19腐化窗口。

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
- 上下文handoff甜点：主观估计约55%时提醒，最迟约60%；优先选在“单局已完成
  尸检/优化/测试/战报/本地commit”的硬门边界。push失败只记录并在下一步后重试，
  不再作为停局或handoff的必要条件。
