# WorkBuddy

从仓库根目录把蜂窝模式装到现有工作区。安装器复制项目命令、常驻规则、共享 Skill 和会话钩子，再把本项目的三个 Hook 条目加入 `.codebuddy/settings.local.json`。遇到同名文件内容不一致时先保留原文件。

```sh
sh adapters/workbuddy/install.sh /path/to/workspace
```

WorkBuddy 桌面侧在「新建任务」的「选择分组」中选择该文件夹。进入该工作区的新对话，在输入框键入 `/swarm`。命令在支持项目命令补全的版本和会话中可见，补全不可用时可以明确说“用蜂窝模式”。`/swarm off` 或“关闭蜂窝模式”结束当前对话的模式，`/swarm status` 读取状态。具体模式与工具能力以当前 WorkBuddy 会话为准。[WorkBuddy 项目配置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) · [桌面命令补全](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)

本机 WorkBuddy 5.11.3 使用项目补全选择并发送 `/swarm` 后开启了模式。该版桌面把 `/swarm` 交给主代理，项目规则随会话注入。内置原生子代理独立回报，协调者用共享板登记退回和修订。[运行记录](run-notes.md)

## 同一聊天继续协作

WorkBuddy Code 的 `SessionStart` 和 `UserPromptSubmit` 项目 Hook 将宿主自己的根 `session_id` 注入主会话。协调者也可查询当前主会话 shell 中的 `CODEBUDDY_SESSION_ID`，该变量由本机 5.12.3 捆绑引擎注入。两处都无可用值时，为本聊天生成随机键并记录在对话上下文中。恢复时沿用已有标识，再用 `path` / `init --host workbuddy --chat CHAT` 绑定持久板。在同一工作区打开新聊天时使用新标识。[WorkBuddy Code Hook 事件和字段](https://www.codebuddy.cn/docs/cli/hooks)

每项新任务先判断并行收益，再用 `start` 写入独立轮次。补充要求、恢复或重试沿用原 `run_id`。用 `/swarm status` 查看模式。正常交付前用 `finish --outcome completed --require-ack --findings-only` 保存内部诊断，待领取的交接会阻止关闭轮次。也可在确认结果后用 `/swarm finish [completed|failed|interrupted]` 收尾。失败或中止会保留未确认交接。

正常收尾时聊天只交付任务结果。有经核实的协作问题时，看板按轮次展示，聊天简述证据、影响和改法。用 `/swarm review [轮次编号]` 或 `review "$board" --run ID --findings-only` 查看已记录的问题。需要排查时在 CLI 省略 `--findings-only` 可读完整诊断。

主代理发布交接事件后保存 Agent ID，用 WorkBuddy 原生 `Agent` 的 `resume` 参数把事件送给同一成员。成员通过 `pending` 查待办并用 `ack --json` 确认，协调者在恢复、收口时补发。支持 `Stop` Hook 且带 `generation_id` 的会话，在相同请求的轮次仍开放时会收到一次收尾提示，有待领取交接时先复核交接。聊天已关闭或没有原生唤醒手段时，事件保留到恢复时补发。[WorkBuddy Code Hook 停止语义](https://www.codebuddy.cn/docs/cli/hooks)

上述新增 Hook 接线需在当前桌面版本独立验证。先前桌面运行留下了原生 `Agent` 恢复既有成员的记录，未覆盖新的 `pending`、`ack` 和 Stop Hook 联动。[原生 Agent 记录](run-notes.md)

## 转派事项和回答决定

回到原 WorkBuddy 聊天，发 `蜂窝转派 R5/I2 给 复核员` 或 `蜂窝答复 R5/D3 选 A`。也可用 `/swarm reassign R5/I2 复核员`、`/swarm answer R5/D3 选 A` 和 `/swarm retry R5`。协调者从任务板核对轮次、事项版本与原提问者，只处理原根聊天用户亲自提交的决定。问题和答案会显示在看板，凭据留在原有授权渠道。

协调者用 `item reassign` 或 `item answer` 保存操作，再为通知申请一次 `delivery --status begin` 的投递。拿到 `claimed:true` 后，使用已登记的 Agent ID 和原生 `Agent` 的 `resume` 参数发出板、轮次、事项号和通知事件号。原生工具确认接收后用该次 `--attempt` 标记 `sent`，失败标记 `failed`。成员用 `ack --json` 确认领取并沿用原事项编号，指定验收者负责验收。项目 Hook 只在会话内补充上下文，可在下一次用户输入时提示重试；实际唤醒由协调者调用宿主。

```sh
python3 .codebuddy/skills/portable-swarm/scripts/swarm_view.py --ensure --board "$board" --chat-host workbuddy --owner
```

含 `#owner=…` 的链接仅交给有权查看私信的当前用户。多人共享时用同一命令并省略 `--owner`。

## 虚构示例

```sh
sh adapters/workbuddy/install.sh adapters/workbuddy/demo
```

在桌面选中 `adapters/workbuddy/demo` 后，发送 `/swarm 读取 brief.md 并完成星砂图书站开放预演`。协调者先读简报并说明判断标准，再分别派原生子代理核对场地和报名，收齐结果后比较两档可接待人数。后续发出一项有两路独立工作的任务，可以观察同一对话是否继承模式。最后发送 `/swarm off`。

撤销项目安装时，从 `.codebuddy/settings.local.json` 移除指向 `portable_swarm.py` 的三项 Hook，再将 `.codebuddy/commands/swarm.md`、`.codebuddy/rules/portable-swarm.md`、`.codebuddy/hooks/portable_swarm.py` 和 `.codebuddy/skills/portable-swarm/` 移到备份目录。
