# Codex

在 Codex 的输入框键入 `$portable-swarm` 并选择技能。发送 `$portable-swarm on` 启用当前聊天的蜂群模式，`$portable-swarm status` 查看状态，`$portable-swarm off` 关闭。启用时可在 `on` 后接任务。直接说“用蜂窝模式完成这项任务”也可触发。

希望新聊天默认评估并行收益、最多使用十名子代理时，可采用[默认并行规则与模型路由示例](defaults.md)。

## 成员漏报时怎么看

在协调者所在的 Codex 终端中，用下列命令启动看板。`board` 是该聊天的 SQLite 板路径。再次运行会返回同一个地址。

```sh
python3 skills/portable-swarm/scripts/swarm_view.py --ensure --board "$board" --codex-thread "$CODEX_THREAD_ID"
```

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

## Command compatibility

- 本机 Codex CLI `0.169.0` 拒绝 `/swarm on`，报 `Unrecognized command '/swarm'`。从 `$` 菜单选择 `portable-swarm` 并发送 `status` 后，CLI 附上了技能正文，代理读取后返回当前聊天的状态。其 [`/presets` 菜单](https://learn.chatgpt.com/docs/developer-commands?surface=cli#reuse-prompts-and-commands-with-presets)提供编号槽位。
- 历史自定义提示词入口为 `/prompts:swarm`，本机 CLI 同样报 `Unrecognized command`。仍提供此功能的版本可以将 [swarm.md](swarm.md) 复制到 Codex home 的 `prompts/` 目录，再重启并在命令菜单确认可用。 [OpenAI 自定义提示词指南](https://learn.chatgpt.com/docs/custom-prompts)
- 本机桌面版捆绑的 Codex `0.171.0-alpha.13.2` 经 App Server `skills/list` 确认发现并启用了该技能。桌面输入框未实测。可用入口见 [OpenAI 桌面命令指南](https://learn.chatgpt.com/docs/reference/slash-commands)。

卸载时将 `~/.agents/skills/portable-swarm` 链接移出扫描目录，仓库里的技能文件会保留。
