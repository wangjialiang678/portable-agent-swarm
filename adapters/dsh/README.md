# DeepSeek Harness

在 DSH 根对话里输入 `/swarm`，或者直接说“蜂窝模式”或“启用蜂窝模式”。再发下一项任务时照常聊天。用 `/swarm status` 看当前开关、任务板路径、模式事件编号和活跃成员，用 `/swarm off` 结束本对话的蜂窝模式。`/swarm on <任务>` 可以同时启用与提交任务。“仅这次单人”让当前任务由主会话处理，后续任务恢复协作。

## 从项目启动

在受信仓库根目录生成启动补丁，用 DSH 打开同一个项目。已有 `.dsh/skills/portable-swarm` 时沿用现有安装。

```sh
swarm_repo=$(pwd -P)
mkdir -p .dsh/skills
ln -s "$swarm_repo/skills/portable-swarm" .dsh/skills/portable-swarm
swarm_patch=$(mktemp /tmp/portable-dsh.XXXXXX)
python3 "$swarm_repo/adapters/dsh/patch.py" > "$swarm_patch"
dsh --profile web --patch "$swarm_patch"
```

浏览器会话按 DSH 的正常流程选择模型或登录。使用既有 Web profile 时沿用其注册的 provider。项目可用 `--no-open --port 0` 启动另一实例。

### 已使用 dsh-swarm-board 的 Web profile

原插件提供 `/swarm <任务>` 和 Swarm 面板。用 `--with-swarm-board` 生成启动补丁，可以在同一个 profile 中使用两套命令。

```sh
python3 adapters/dsh/patch.py --with-swarm-board > "$swarm_patch"
dsh --profile web --patch "$swarm_patch"
```

用 `/portable-swarm on`、`/portable-swarm status`、`/portable-swarm off` 操作本项目的会话级模式。中文启用语句也适用。原插件的 `/swarm status` 查询原插件任务，两个面板和记录采用各自的数据入口。

要让后续启动自动加载并排入口，在仓库根目录执行 `dsh plugin --profile web add "link:$(pwd -P)/adapters/dsh"`。本地链接让插件与仓库中的共用脚本一起使用。先备份相应 profile 的包清单和锁文件，使用正在运行该 profile 的 DSH 版本。CLI 安装加入下一次启动的 Bundle 列表。等当前会话有合适的重启窗口时，按原方式启动 Web profile。用 `dsh --profile web --dump-config` 核对 `swarm-board` 与 `portable-swarm`。撤回时运行 `dsh plugin --profile web remove @portable-agent-swarm/dsh`，再启动该 profile。

## 会话与成员

适配器用 DSH 根会话 ID 和 `--host dsh` 定位持久板。它从板读取最近一次模式事件，尝试通过 DSH 向在场成员发送切换通知，并在本会话及直接子代理继续时注入模式和板路径。控制台显示原生调用结果，成员实际接手仍需确认。用 `/swarm off` 关闭后可以重新启用并沿用本聊天的记录。

`$DSH_HOME/portable-swarm`（默认 `~/.dsh/portable-swarm`）是旧版本的绑定目录。升级后可读取仍在的旧板，在下一次启用、关闭已启用模式或开始处理实际任务时迁移历史。旧文件已清理时，`status` 与 `off` 会报告历史缺口，`on` 建立本聊天的新板。只读查询不会建板。已运行的进程在按正常流程重新启动后加载新版适配器。

协调者先确认并行带来的收益。新任务用用户消息的稳定键创建轮次，恢复同一任务时先读取开放轮次和待领取交接，再沿用原 `run_id`。完成后按共享 Skill 核对交付并生成复盘。在触发 `agent/turn-stopping` 的宿主中，当前输入对应的轮次仍开放时，会再提示协调者核实交付与交接并据实收尾。也可用 `/swarm review [轮次编号]` 查看已经收工且有证据的协作问题，运行中或正常结束时不输出复盘，或在确认轮次实际结果后用 `/swarm finish [completed|failed|interrupted]` 收尾。在启用了并排入口的 profile 上，将这些命令的前缀改为 `/portable-swarm`。

`/swarm finish` 和 `/swarm finish completed` 都要求该轮的交接已确认领取。有待领取事件时，命令会列出事件并保留开放轮次。失败或中止时选 `failed` 或 `interrupted`，复盘会保留尚未确认的交接。

派单给可继续的原生成员时记录其子会话 ID。发布需要接手的事件后用宿主 `send_message` 告知子会话板、轮次和事件号，成员接手后用 `ack --json` 确认。纯模式通知只表示宿主接受了消息调用。插件重新注入时也会提示恢复开放轮次。

## 转派事项和回答决定

在原 DSH 根聊天发 `蜂窝转派 R5/I2 给 复核员` 或 `蜂窝答复 R5/D3 选 A`。命令对应 `/swarm reassign R5/I2 复核员`、`/swarm answer R5/D3 选 A`。并排安装时用 `/portable-swarm` 替换 `/swarm`。适配器只解释来自根聊天真实用户消息的决定。问题及答复以可展示摘要保存，凭据留在原有授权渠道。

接手者和提问成员使用 DSH 原生子会话 ID。转派命令支持将本聊天内唯一匹配的成员标签解析为原生 ID。保存后，插件调用同一根聊天的 DSH 原生续跑入口，拿到宿主的消息 ID 才记为已接收。接收者用 `ack --json` 领取通知，按事项编号继续工作。唤醒不了的通知保留为待重试，可在下一回合自动尝试，或用 `/swarm retry R5` 立即尝试。需要重新核对具体状态时查任务板的 `pending`。原生入口的接收语义见官方 [DSH 子代理消息说明](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/subagent.md)。

```sh
python3 skills/portable-swarm/scripts/swarm_view.py --ensure --board "$board" --chat-host dsh --owner
```

含 `#owner=…` 的链接仅交给有权查看私信的当前用户。多人共享时用同一命令并省略 `--owner`。

命令面向 Web 等有命令注册器的界面。headless 接受语句或斜杠文本，模型身份和登录遵循 headless profile 的 provider 设置。

```sh
dsh --profile headless --patch "$swarm_patch" --json \
  '蜂窝模式：用两个原生子代理分别完成两个互不依赖的只读任务，各自在同一任务板回执。'
dsh --profile headless --patch "$swarm_patch" --json --session-id '<sessionId>' \
  '继续处理任务，并使用原来的协作方式。'
```

取首轮 JSON 的 `sessionId`，在相同工作区、相同 profile 和 `DSH_HOME` 下恢复。用原生工具事件核对 `subagent` 或该版本对应的子代理工具是否真正派单，用 Python 任务板核对两位成员的回执。

使用默认的 `deepseek-official` provider 时，DSH 通过 Anthropic Messages 接口连接 DeepSeek。如需为当前进程设置 `DEEPSEEK_BASE_URL`，使用 Anthropic 格式的根地址。[DeepSeek API 接入说明](https://api-docs.deepseek.com/guides/anthropic_api/)

本机的独立 CLI `0.2.3-alpha.3` 与 `dsh-swarm-board@0.9.7` 可同时装配。随桌面应用提供的 CLI `0.2.2-rc.1` 支持本项目的启动补丁，原插件版本由其兼容性检查跳过。具体命令与版本以当地 `dsh --version` 和 `dsh --profile web --dump-config` 为准。

[DSH 源码](https://github.com/deepseek-ai/deepseek-harness) · [DSH 命令服务](https://github.com/deepseek-ai/deepseek-harness/tree/master/packages/interaction/commands) · [dsh-swarm-board](https://github.com/ionaryu/dsh-swarm-board)
