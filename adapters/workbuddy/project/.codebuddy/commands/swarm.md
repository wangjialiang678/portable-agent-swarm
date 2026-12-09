---
description: 操作当前 WorkBuddy 对话的蜂窝模式和任务复盘
argument-hint: "[on|off|status|review|finish|任务内容]"
disable-model-invocation: true
---

这是用户调用的 WorkBuddy 项目命令 `/swarm`。按 `.codebuddy/rules/portable-swarm.md` 处理本轮模式和委派。

- 无参数或 `on`，开启当前对话的蜂窝模式并确认状态。如本轮已有任务，接着处理该任务。
- 参数是 `off` 或 `关闭`，退出蜂窝模式并同步状态。参数是 `status`，仅报告当前对话的有效状态。
- `review [run_id]` 读取复盘。`finish [completed|failed|interrupted]` 关闭当前轮次并生成复盘，省略结果时先核实是否已完成。正常完成时传 `--require-ack`，有待领取交接时保留开放轮次。失败或中止时保留交接欠项和实际结果。
- 其他参数是随命令提交的任务。开启蜂窝模式，按共享 Skill 先分析再执行。

用户参数：$ARGUMENTS
