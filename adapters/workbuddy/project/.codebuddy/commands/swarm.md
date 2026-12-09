---
description: 管理当前 WorkBuddy 对话的蜂窝模式、任务收尾和问题查询
argument-hint: "[on|off|status|review|finish|reassign|answer|retry|任务内容]"
disable-model-invocation: true
---

这是用户调用的 WorkBuddy 项目命令 `/swarm`。按 `.codebuddy/rules/portable-swarm.md` 处理本轮模式和委派。

- 无参数或 `on`，开启当前对话的蜂窝模式并确认状态。如本轮已有任务，接着处理该任务。
- 参数是 `off` 或 `关闭`，退出蜂窝模式并同步状态。参数是 `status`，仅报告当前对话的有效状态。
- `review [run_id]` 用 `review --findings-only` 查询已记录的协作问题。提供轮次编号时传 `--run ID`。
- `finish [completed|failed|interrupted]` 用 `finish --findings-only` 关闭当前轮次并保存内部诊断。省略结果时先核实是否已完成。正常完成时传 `--require-ack`，有待领取交接时保留开放轮次。失败或中止时保留交接欠项和实际结果。按项目规则交付结果，有经核实的协作问题时简述证据、影响和改法。
- `reassign R5/I2 成员` 用该轮当前版本转派同一事项；`answer R5/D3 答复` 只接受原根聊天的真实用户输入；`retry R5` 只尝试尚未确认投递的事项通知。按项目规则调用原生 `Agent` 并记录成功或失败。
- 其他参数是随命令提交的任务。开启蜂窝模式，按共享 Skill 先分析再执行。

用户参数：$ARGUMENTS
