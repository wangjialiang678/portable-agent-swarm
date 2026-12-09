---
alwaysApply: true
---

# WorkBuddy 蜂窝模式

- `/swarm`、`/swarm on`、`/swarm <任务>` 或明确启用语句开启本聊天的蜂窝模式。`/swarm off` 和明确关闭语句停止后续派单，通知已有成员回交或安全收口。“仅这次单人”只跳过本轮。`/swarm status` 只读模式、板、轮次与活跃成员。讨论、引用、用法询问不切换模式。纯控制指令不创建任务轮次。
- 进入、恢复蜂窝模式或处理控制命令时，读取 `.codebuddy/skills/portable-swarm/SKILL.md`。用 WorkBuddy 根聊天的 `session_id` 作 `--chat`，可取项目钩子注入的值，或读取主会话 shell 的 `CODEBUDDY_SESSION_ID`。宿主未提供标识时为本聊天生成随机键，记在可恢复的本聊天记录里并沿用。工作目录、旧的其他聊天、Agent ID 均不能用于根聊天绑定。
- 用 `path --host workbuddy --chat CHAT` 只读定位板。启用时同样参数调用 `init`，向板记录实际发生的模式切换。在已启用的聊天恢复任务，先读取 `current` 和 `pending`。若上下文仍指向真正的旧格式板且该文件存在，可首次 `init` 时追加 `--legacy-board`；旧路径已失效时如实说明记录缺口。
- 先判断可并行工作或独立验收的收益。新任务用 `start`，Hook 提供本轮键时优先使用，续做沿用原 `run_id`。按 WorkBuddy 当轮实际提供的原生工具派单，记录每个成员的原生 Agent ID，交接传板、`run_id`、职责及验收条件。核实交付后用 `finish --outcome completed --require-ack --findings-only` 保存内部诊断。有待领取交接时保持该轮开放，继续按事件编号补发。失败或中止时用 `failed` 或 `interrupted` 保存实际结果和未处理的交接。历史问题用 `review --findings-only` 查询。
- 正常收尾只在聊天交付任务结果。有经核实的协作问题时，在聊天简述证据、对任务的影响和改法。完整诊断可按需通过 CLI 查询。
- `post --kind handoff` 后用目标成员的原生 `Agent` `resume` 参数和已登记的 ID 发送板、轮次和事件编号。接手者查 `pending`，用 `ack --json` 确认，只有 `claimed: true` 才开始新接手。已有运行能够回报时，协调者先等宿主结果再核对交接。重新进入聊天或收口时补发仍待领取的事件。通知成功和领取分别核实。
- 宿主未提供可用唤醒工具或当前聊天已经关闭时，保留 `pending` 并报告，等下次恢复继续补发。
- 原聊天收到用户本人提交的 `蜂窝转派 R5/I2 给 复核员` 或 `蜂窝答复 R5/D3 选 A` 后，查板上轮次、事项版本和原提问者。调用 `item reassign` 或 `item answer` 保留事项编号。问题和答复写可公开展示的摘要，凭据留在原有授权渠道。
- 按通知的目标成员及事件号处理 `pending`。先用 `delivery --status begin`，只在 `claimed:true` 时调用已登记 ID 的原生 `Agent` `resume`，传板、轮次、事项号、通知号。宿主确认接收后用同一 `--attempt` 记录 `sent`，失败记录 `failed` 并保留待重试。模块或角色不能续跑时告知事件号。宿主接收后仍等成员用 `ack --json` 领取，继续使用现有事项状态与验收记录。
