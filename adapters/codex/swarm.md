---
description: 切换或查看当前对话的 Swarm 多代理协作模式
argument-hint: "[on|off|status|reassign|answer|retry] [任务或编号]"
---

使用 `portable-swarm` 技能。先读取技能的 `SKILL.md`。如果当前技能列表没有给出路径，从 `~/.agents/skills/portable-swarm/SKILL.md` 读取。把下行作为这次显式请求，按技能约定处理命令和任务。模式作用于当前对话。

`reassign R5/I2 成员`、`answer R5/D3 答复` 或 `retry R5` 均在原根聊天按技能所在仓库的 `adapters/codex/README.md` 执行。接到真实用户提交的答复后写板，然后调用本聊天提供的成员消息或续跑工具，按原生回执更新投递状态。

/swarm $ARGUMENTS
