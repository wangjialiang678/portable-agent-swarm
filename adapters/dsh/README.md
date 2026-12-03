# DeepSeek Harness

在 DSH 根对话里输入 `/swarm`，或者直接说“蜂窝模式”或“启用蜂窝模式”。再发下一项任务时照常聊天。用 `/swarm status` 看当前开关、任务板路径和事件编号，用 `/swarm off` 结束本对话的蜂窝模式。`/swarm on <任务>` 可以同时启用与提交任务。“仅这次单人”让当前任务由主会话处理，后续任务恢复协作。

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

适配器为每个根会话记录自己的任务板绑定，绑定保存在 `$DSH_HOME/portable-swarm`（默认 `~/.dsh/portable-swarm`）。它从任务板读取最近一次模式事件，给在场的 DSH 本地成员发送通知，并在该会话及其直接子代理继续运行时注入最新模式和板路径。状态和消息投递结果可在命令输出及共享任务板核对。重开原会话会读取原绑定，新会话按自己的指令决定是否启用。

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
