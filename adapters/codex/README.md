# Codex

在 Codex 的输入框键入 `$portable-swarm` 并选择技能。发送 `$portable-swarm on` 启用当前聊天的蜂群模式，`$portable-swarm status` 查看状态，`$portable-swarm off` 关闭。启用时可在 `on` 后接任务。直接说“用蜂窝模式完成这项任务”也可触发。

希望新聊天默认评估并行收益、最多使用十名子代理时，可采用[默认并行规则与模型路由示例](defaults.md)。

## 成员漏报时怎么看

在协调者所在的 Codex 终端中，用下列命令启动看板。`board` 是该聊天的 SQLite 板路径。再次运行会返回同一个地址。

```sh
python3 skills/portable-swarm/scripts/swarm_view.py --ensure --board "$board" --chat-host codex --owner --codex-thread "$CODEX_THREAD_ID"
```

含 `#owner=…` 的链接仅交给有权查看私信的当前用户。需给多人发链接时，运行同一命令并省略 `--owner`。

页面读取本机 Codex 的线程索引和已关联子线程的近期任务事件，补出本聊天直接派出的成员。点击成员可查已记录的模型和推理档位。成员自行发布的任务、依赖和回执都保存在板上。补出的成员尚无任务说明时，页面会显示“任务说明待上报”。当前读取器依赖本机的状态库格式，宿主不提供这些数据时，页面仍可显示共享板上的成员。WorkBuddy 和 DSH 启动通用看板时省略 `--codex-thread`。

## Install

在本仓库根目录运行以下命令。链接会跟随仓库中的 [技能正文](../../skills/portable-swarm/SKILL.md)和相邻脚本生效。

```sh
mkdir -p "$HOME/.agents/skills"
skill_link="$HOME/.agents/skills/portable-swarm"
if [ ! -e "$skill_link" ] && [ ! -L "$skill_link" ]; then
  ln -s "$PWD/skills/portable-swarm" "$skill_link"
fi
```

若目标已存在，先确认指向哪份技能。安装后打开新聊天，CLI 也可用内置 `/skills` 选择 `portable-swarm`。本地技能路径和显式调用方式见 [OpenAI 技能指南](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)。

## Session

启用状态随当前根聊天延续。用 `init --host codex --chat "$CODEX_THREAD_ID"` 找回板，再按任务键开启或恢复轮次。每轮独立验收后用 `finish "$board" --run ID --outcome completed --require-ack --findings-only` 保存内部记录。有经核实的协作问题时，在聊天简述证据、影响和改法。正常收尾只交付任务结果。协调者发布模式事件并记录任务板路径，给已派成员发宿主消息，在新成员简报中附上模式、任务板地址、相关事件和验收要求。关闭时发布 `swarm=off` 并通知成员。重新启用前，后续任务继续遵循该聊天适用的默认派单规则。

可选的 [Stop 收尾提醒](stop-review.md) 可以在与当前宿主回合精确绑定的开放轮次结束时提示协调者。提醒只针对未关闭的轮次。历史问题可用 `review "$board" --run ID --findings-only` 查看。排查时省略 `--findings-only` 可读完整诊断。

## 转派事项和回答决定

在原 Codex 聊天说 `蜂窝转派 R5/I2 给 复核员`，或从看板复制答复前缀后发 `蜂窝答复 R5/D3 选 A`。当前聊天尚未加载 Skill 时，从技能菜单选择 `portable-swarm` 并一同提交操作。协调者用该根聊天的板定位编号，从 `items` 或 `decisions` 核对当前版本与成员。只把真实用户在该聊天里的回答记为决定。问题和答案是看板可见摘要，凭据留在原有授权渠道。

1. 在同一轮用 `item reassign` 按版本转派，或用 `item answer --decision D` 写入答复。答复的通知按记录投递给原提问者。保留返回的 `notification_id`；重复请求沿用原编号及 `--request-id`。
2. 用 `pending` 查询通知，按已登记的 Codex 原生目标 ID 投递。执行 `delivery --event E --recipient MEMBER --status begin` 并保存返回的 `delivery_attempt`，只在 `claimed:true` 时调用宿主。用原生成员消息投递给运行中的代理，用 `followup_task` 唤醒已完成代理。消息附板、轮次、事项号和通知事件号，由接收者按号读取。
3. 原生接口确认接收后，以同一轮、事件、成员和 `--attempt N` 标记 `delivery --status sent`。失败标记 `failed`，保留待重试通知。成员用 `ack --json` 领取，只有 `claimed:true` 才执行。已在处理的原事项沿用其记录。验收由指定验收者在交付后完成。

只读面板和板 CLI 可以定位、记录和排队，真正唤醒发生在原 Codex 聊天中的宿主调用。当前回合没有可用原生入口时，向用户报告待投递事件号。会话恢复后可说“重试 R5 的事项通知”。

## Command compatibility

- 本机 Codex CLI `0.169.0` 拒绝 `/swarm on`，报 `Unrecognized command '/swarm'`。从 `$` 菜单选择 `portable-swarm` 并发送 `status` 后，CLI 附上了技能正文，代理读取后返回当前聊天的状态。其 [`/presets` 菜单](https://learn.chatgpt.com/docs/developer-commands?surface=cli#reuse-prompts-and-commands-with-presets)提供编号槽位。
- 历史自定义提示词入口为 `/prompts:swarm`，本机 CLI 同样报 `Unrecognized command`。仍提供此功能的版本可以将 [swarm.md](swarm.md) 复制到 Codex home 的 `prompts/` 目录，再重启并在命令菜单确认可用。 [OpenAI 自定义提示词指南](https://learn.chatgpt.com/docs/custom-prompts)
- 本机桌面版捆绑的 Codex `0.171.0-alpha.13.2` 经 App Server `skills/list` 确认发现并启用了该技能。桌面输入框未实测。可用入口见 [OpenAI 桌面命令指南](https://learn.chatgpt.com/docs/reference/slash-commands)。

卸载时将 `~/.agents/skills/portable-swarm` 链接移出扫描目录，仓库里的技能文件会保留。
