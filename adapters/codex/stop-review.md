# Codex 收尾提醒

协调者完成验收后，用 `finish --findings-only` 关闭任务轮次。如果与 Codex 回合绑定的轮次仍然开放，这个可选 Hook 会在回合结束时提醒一次。协调者可以恢复任务，或核对交付后按实际结果完成收尾。

在 macOS 或 Linux 上，可把以下两条 handler 合并到可信项目的 `.codex/hooks.json`。两个事件都已有 handler 时，在各自数组追加一项。把命令中的路径换成已检出的仓库绝对路径，确认协调者工具与 hook 使用相同的板存储目录，再从 Codex 桌面版「设置 → Hooks」或 CLI 的 `/hooks` 审查并信任。用户级安装可合并到 `$CODEX_HOME/hooks.json`。停用时移除追加的两个 handler。[Codex Hooks 配置与信任说明](https://learn.chatgpt.com/docs/hooks)

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 '/path/to/portable-agent-swarm/adapters/codex/stop_review.py'",
            "timeout": 1
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 '/path/to/portable-agent-swarm/adapters/codex/stop_review.py'",
            "timeout": 1
          }
        ]
      }
    ]
  }
}
```

聊天已经启用蜂群时，`UserPromptSubmit` 将真实的 Codex `turn_id` 和绑定命令放进这次回合的协调者上下文。开始或恢复蜂群任务后，协调者执行提示中的 `arm --run <run-id> --turn <turn-id>`。绑定和提醒回执都存在该根聊天的私有板上。只有会话、Codex 回合、蜂群轮次都匹配且轮次还开放时，`Stop` 才显示 `systemMessage`。每个已绑定的回合最多提醒一次，轮次状态仍由协调者维护。[UserPromptSubmit 和 Stop 的输入输出](https://learn.chatgpt.com/docs/hooks#userpromptsubmit)

首次建板发生在 `UserPromptSubmit` 之后，通常从下一次用户发言开始能绑定。中断、宿主退出或 hook 未送达时，下一次进入聊天按板上的开放轮次恢复或收尾。
