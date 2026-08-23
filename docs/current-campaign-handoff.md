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
- 最新本地闭环提交：`bc1ad4f o435 引入高模不朽观察者支援底盘`。
- **当前提交尚未push**：环境访问GitHub时代理`127.0.0.1:1`拒绝，去代理
  直连443也超时。按CLAUDE.md最新规则，push失败不阻碍推进；记录待推送提交，
  工作区clean即可开下一局，并在下一步本地commit后重试push。
- 当前主目标：继续 Zerg Macro；最近5局0胜5负，连胜0。
- O435：Defeat 989.2s；839.7s敌15腐化+5刺蛇+13蟑螂+2破坏者+2感染虫+
  1潜伏者，我方5暴风+8追猎+1狂热，879.9s主舰归零。已完成全硬门并落地
  高模/不朽/观察者3兵种底盘，详见`docs/carrier-support-units.md`。
- 最新测试基线：938 passed, 1 skipped；生产/战斗/support/main import smoke通过。

## O435 后的实机待验收项（O436）

1. 首舰出/在产且≥420s后补ROBOTICSFACILITY与TEMPLARARCHIVE，不得拖慢首舰。
2. 800s主力前应有1观察者、1-2不朽、2-3高模，且PSISTORMTECH完成。
3. 高模风暴必须能选中腐化者等空中单位；不再只炸地面。
4. 观察者跟随主力，潜伏者在主力14格内时前压侦测，遇10格内对空火力自保。
5. 不朽优先集火蟑螂/破坏者重甲，35%盾血以下在防守战撤回掩体。
6. 巨像本轮明确不入：腐化可直接攻击巨像；干扰者待净化新星底层完成后再评估。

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
