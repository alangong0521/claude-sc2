# Newkirk 人机共驾局优化清单（2026-08-30）

对局：carrier / VeryHard / Zerg Macro / NewkirkPrecinctTE / REALTIME=True  
结果：Defeat，1568.5 游戏秒；录像：`ares-bot/replays/NewkirkPrecinctTE_vs_VeryHard.SC2Replay`

状态说明：`待取证` → `已确认` → `实现中` → `测试通过（待实战）` → `完成`。

| # | 优化项 | 司令观察与当前证据 | 验收标准 | 状态 |
|---|---|---|---|---|
| 1 | 清除额外 idle probe / builder | 终局 Idle worker time=653.8s；75.9s O419过早交棒 | O562 Gateway提前至72s，但仍有1次等钱idle；继续复验 | 测试通过（待O563） |
| 2 | 修复 O266 跨矿区“集体旅游” | O563仍22次、在途峰12，3–9s可连续叠批 | 同路线12s等待且pending清零；全图在途≤8 | 测试通过（待O564） |
| 3 | 航母流提前第一/第二气 | O563 225s无SG已有2气、337s无SG有4气/798气 | `_ensure_expansion_gas`同样服从首SG前1气、FB前2气 | 测试通过（待O564） |
| 4 | 扩张必须服从前沿防御就绪 | O562 703s仍三矿且持续拒绝第四矿 | 两矿/三矿前沿阵地未达标均禁止继续扩张 | 完成 |
| 5 | 前12分钟集中加固最近战场 | O563三矿前沿460–700s长期1炮2电，命中pylon_local_cap | 前沿水晶生存豁免；目标/扩张门延至1200s | 测试通过（待O564） |
| 6 | 防御规模由敌军实况驱动 | O562目标已算出但未能成交 | 6/3→8/4目标穿透内部基金与腐化冻结 | 测试通过（待O563） |
| 7 | 首艘暴风舰低风险骚扰兼侦察 | O563在522/561/696s出现侦察事件 | 首舰可前出且威胁时自动回撤 | 完成 |
| 8 | 恢复“carrier”真实航母编成 | O563首Carrier554.5s、843s实场4，但基金pending双算且地面旁路填人口 | 精确实场+pending账；基金冻结全部普通消费 | 测试通过（待O564） |
| 9 | 限制10–12虚空屏障挤占主舰 | O562 Void Ray峰值8 | 屏障目标6→8及相关门同步8 | 完成 |
| 10 | Observer 提高到3–4个并抢占反隐优先级 | O563首个413.8s、634.8s已有4个 | 保持4个实场侦测 | 完成 |
| 11 | Observer 跟随前沿舰队/基地提供持续侦测 | O562因0 Observer未获站位窗口 | 第1个跟主力，其余分散驻守基地 | 测试通过（待O563） |

## 当前验证结果

- 定向测试：668 passed。
- 完整测试：977 passed, 1 skipped。
- py_compile 与 production/combat/support/main import smoke：通过。
- 代码修改已完成；各项等待下一局实场验收，通过后改为 `完成`。

## 完成定义

- 每项有录像、日志或代码路径证据。
- 修改落到代码/配置及纯函数测试，不以文档代替实现。
- `py_compile`、完整 `pytest tests -q`、production/combat/support/main import smoke 全部通过。
- 更新 `docs/battle-log.md`，本地 commit，工作区干净。
- 司令确认后才启动下一局。
