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

## 一份成果怎样交到下一个人手里？

例如领队把“终面提纲”交给访谈整理员：创建后有稳定的事项编号。整理员领取并交付，复核员可以退回“第二问缺候选人原话”，随后在同一事项验收修订稿。面板的协作视图从这份提纲展开，显示当前负责人、按次序发生的变更及验收人。选一个队友，可以聚焦与这个人有关的直接交接。旧轮次的定向交接保留原记录。[看一份被退回的终面提纲](docs/item-relay.png)

在**最初派工的聊天**中使用下面两种说法，把示例编号换成面板显示的编号：

| 你想做什么 | 在聊天中输入 |
| --- | --- |
| 换一位成员接手已有成果 | `蜂窝转派 R5/I12 给 reviewer` |
| 回答队友明确提出的问题 | `蜂窝答复 R5/D18 采用方案 A` |

R 表示轮次，I 表示事项，D 表示一次提问。负责人可以交付，指定的验收人可以退回或确认。只有明确未答的问题会在首页出现“需要你决定”。在原聊天作答后，提问者收到通知；保留页面即可看到问题移出待答区。宿主的送达能力和恢复方式见 [Codex](adapters/codex/README.md)、[WorkBuddy](adapters/workbuddy/README.md) 和 [DSH](adapters/dsh/README.md)。遇到暂时无法唤醒的成员，通知保留待处理。

## 每轮收工

协调者完成独立验收后执行 `python3 "$tool" finish "$board" --run ID --outcome completed --require-ack --findings-only`。正常结束时直接在聊天交付成果。只有整轮结束且存在有证据的协作问题，聊天和面板才出现改进建议。例如，一项交接在轮次中断时仍无人领取，可以定位到原始事件，恢复时先找到接手人。需要排查原始时间或交接记录时，可显式运行 `python3 "$tool" review "$board" --run ID`。失败或中断分别记录为 failed 或 interrupted。

## 查看实时进度

![团队现场：三位成员准备虚构案例的终面提纲](docs/progress-demo.png)

[查看同一案例的交接路线](docs/relay-demo.png) · [观看真实面板更新的短演示](docs/live-demo.gif)

协调者在首批派单时把链接发到聊天里。首页显示任务目标、领队、负责每项工作的人和最近变化。可以换一种方式按交接顺序看，也可以点成员查看具体依据，打开协作图查看谁把工作交给了谁。领队固定置顶。成员登记时可用 `--display-name` 选择日常称呼。页面约每两秒读取新数据，已有浏览器页能直接看到成员更新；聊天里由协调者报告阶段性变化。成员正在运行但还没有新回执时，页面会保留上次记录。

```sh
python3 "$tool" member "$board" --name verifier --role 验证 --task 复核两轮面试的重复提问 --state active
python3 skills/portable-swarm/scripts/swarm_view.py --board "$board" --port 0
```

复制终端输出的完整本机链接。前台运行时按 Ctrl+C 关闭服务。在 macOS/Linux 需要跨轮复用链接时，运行同一命令并加 `--ensure`。Codex 本机在该命令加 `--codex-thread "$CODEX_THREAD_ID"`，可补显示未登记的直接子代理。链接仅在运行服务的设备上可用。用远程宿主时，协调者在聊天里列出同样的状态和更新时间。

参考 [Google Antigravity Swarm](https://antigravity.google/docs/swarm/)、[DSH 上游](https://github.com/deepseek-ai/deepseek-harness)、[WorkBuddy 官方文档](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)。

### 查看自己的定向消息

用 `swarm_view.py --ensure --owner --board "$board"` 取得本机个人链接。Codex 追加 `--codex-thread "$CODEX_THREAD_ID"`，其他宿主可用 `--chat-host workbuddy` 或 `--chat-host dsh`。短交接直接显示完整内容。例如“第二问缺候选人原话，请整理员补上后交回复核”。收件人看到这句就能接着做。有补充步骤或核验依据时再展开，较长的补充先显示十行。新旧消息都使用这套显示方式；只写了一句话的旧记录会保留原话。[看实际消息卡](docs/message-preview.png)

个人链接包含读取私信的凭据。给其他人看团队进展时，用同一命令省略 `--owner` 获取共享链接；该链接只提供公开记录与定向往来的元数据。本机链接只在运行服务的机器可达。

### 看板会在什么时候关闭？

用 `--ensure` 打开的本机看板在 30 分钟内没有成功读取页面或数据时自动退出。打开的页面会持续读取最新数据，可在任务结束后继续回看。健康检查和重复运行 `--ensure` 不延长空闲时间。想再看时，在原聊天说“重新打开蜂窝面板”，打开返回的链接。所有轮次仍保存在原板。

同一块板重复打开会复用现有链接。切换宿主或更新显示程序需要换服务时，请使用本次返回的链接。WorkBuddy 内嵌预览也使用该链接；个人预览请使用包含 `#owner` 片段的完整个人链接。从 WorkBuddy 或 DSH 切到绑定根聊天的 Codex（或反向切换）时，共享和个人凭据都会更新。

**首次从旧版升级。** 已经运行的旧版服务需要一次性清理。在 macOS / Linux 用 `pgrep -fl '[s]warm_view.py'` 查看候选进程，逐个核对用户、脚本、`--board` 的绝对路径和 `--ensure-lock-fd`。对确实属于自己的旧后台面板，再用 `kill -TERM <PID>` 关闭它，用 `ps -p <PID>` 确认退出。保留数据库和同机其他面板，随后按对应宿主运行 `--ensure`。直接在终端以前台方式启动的面板由启动者用 Ctrl+C 关闭。

## 任务开始后能再加人吗？

在当前聊天直接说“这轮再加一位资料研究员，找两张产品实拍”，领队可以通过宿主派一位新成员，将其登记到当前轮次。打开的页面在下次读取时出现这位队友。说“让刚才的研究员再核对日期”，则可以给原成员续派，面板更新其当前任务。页面只读，新增一条任务文字本身不会启动模型。新目标另开轮次，按需增员仍受宿主的并发上限约束。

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

[Orca 的 Bots 设计、源码与本项目的取舍](docs/orca-research.md) · [未来版本参考：长期队友与外部触发](docs/future-bots.md) · [阅读复刻笔记](article.md) · [查看独立测试及三端验证记录](docs/verification.md)
