# Portable Agent Swarm

一套面向 Codex、WorkBuddy 和 DeepSeek Harness 的蜂群协作技能。协调者拆开能独立完成的工作，给执行者明确职责，由另一位成员验收。各成员共享简报、交接和结果；实际启动模型、并发上限、消息与唤醒由当前宿主提供。

## 开始

将 [通用技能](skills/portable-swarm/SKILL.md) 安装到宿主能发现的技能目录，连同相邻的 scripts 目录一起安装。宿主配置见 [Codex](adapters/codex/)、[WorkBuddy](adapters/workbuddy/) 和 [DeepSeek Harness](adapters/dsh/)。Python 3 标准库即可运行任务板。

在聊天里说「用蜂窝模式，把下面两份虚构材料交给两位成员检查，再让另一位验收」。显式启用的模式属于当前聊天，后续任务自动沿用，直到说「关闭蜂窝模式」。询问如何使用只返回用法。支持快捷入口的宿主中，启动、查询和退出的语义分别为 `/swarm on`、`/swarm status` 和 `/swarm off`。请按各宿主说明选择实际的菜单前缀。

## 任务板

在 Codex 根聊天终端，从仓库根目录执行。每个宿主和聊天有独立的私有板，每项任务有独立轮次。示例使用虚构的验收任务。

```sh
tool=skills/portable-swarm/scripts/swarm_board.py
board=$(python3 "$tool" init --host codex --chat "$CODEX_THREAD_ID")
python3 "$tool" post "$board" --sender coordinator --to @all --kind mode --text 'swarm=on'
python3 "$tool" start "$board" --key interview-check-01 --title '检查跨轮重复提问'
event=$(python3 "$tool" post "$board" --sender writer --to @verifier --kind handoff --text '复核二面和终面的重复项')
python3 "$tool" pending "$board" --recipient verifier
python3 "$tool" ack "$board" --event "$event" --recipient verifier --json
```

上面后两步由接收者执行。协调者通过宿主通知其领取；会话恢复、收到结果与收口时，检查 pending 并补发遗漏的通知。首次领取返回 `claimed:true`，重试返回 false。接手和完成分别记录。交叉处理多轮时，在命令中显式带上 start 返回的 `--run ID`。裸 `init` 仍适合一次性演示。可用 `init --host … --chat … --legacy-board <旧板>` 接入尚存在的旧板。收件标签只用于分工，板文件需要限制访问权限。

## 每轮收工

独立验收结束后，协调者执行 `python3 "$tool" finish "$board" --run ID --outcome completed --require-ack`。失败或中断的轮次可分别标记为 failed 或 interrupted。系统在收口时保存复盘，重复关闭沿用已保存的结果。通过面板或 `python3 "$tool" review "$board" --run ID` 回看。复盘只使用该轮登记的成员状态、交接和时间。不知道单人做同一件事要多久时，不能据此估计提速。

## 查看实时进度

![团队现场：三位成员准备虚构案例的终面提纲](docs/progress-demo.png)

[查看同一案例的交接路线](docs/relay-demo.png) · [观看真实面板更新的短演示](docs/live-demo.gif)

协调者在首批派单时把链接发到聊天里。首页显示任务目标、领队、负责每项工作的人和最近变化。可以换一种方式按交接顺序看，也可以点成员查看具体依据，打开协作图或回看历史复盘。领队固定置顶。成员登记时可用 `--display-name` 选择日常称呼。页面约每两秒读取新数据，已有浏览器页能直接看到成员更新；聊天里由协调者报告阶段性变化。成员正在运行但还没有新回执时，页面会保留上次记录。

```sh
python3 "$tool" member "$board" --name verifier --role 验证 --task 复核两轮面试的重复提问 --state active
python3 skills/portable-swarm/scripts/swarm_view.py --board "$board" --port 0
```

复制终端输出的完整本机链接。前台运行时按 Ctrl+C 关闭服务。在 macOS/Linux 需要跨轮复用链接时，运行同一命令并加 `--ensure`。Codex 本机在该命令加 `--codex-thread "$CODEX_THREAD_ID"`，可补显示未登记的直接子代理。链接仅在运行服务的设备上可用。用远程宿主时，协调者在聊天里列出同样的状态和更新时间。

参考 [Google Antigravity Swarm](https://antigravity.google/docs/swarm/)、[DSH 上游](https://github.com/deepseek-ai/deepseek-harness)、[WorkBuddy 官方文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)。

## 怎样辨认成员真的协作过

```mermaid
flowchart LR
    U[你] --> C[协调者]
    C --> W[执行者]
    C --> V[独立验证者]
    W -->|完成事件与定位信息| B[(任务板)]
    W -->|宿主消息| V
    V -->|复核结果| B
    V -->|问题与复现条件| W
    B --> P[只读进度页]
    B --> C
```

实测一次项目评审：共有 10 位成员参与，按子线程开始到首次任务完成的时间段计算，峰值重叠 9 位。测试编写者和执行者在重叠期间有直接往返。首次断言没处理题目的分类前缀，执行者退回，作者修正，复跑后复现了跨轮重复提问。该轮旧板只保存了协调者的一条简报。宿主消息证明了协作，旧板未能单独还原过程。这是加入成员与进展视图的起点。模型对“已经派单”的文字描述不能代替运行事件。

[阅读复刻笔记](article.md) · [查看独立测试及三端验证记录](docs/verification.md)
