# Portable Agent Swarm

一套面向 Codex、WorkBuddy 和 DeepSeek Harness 的蜂群协作技能。协调者拆开能独立完成的工作，给执行者明确职责，由另一位成员验收。各成员共享简报、交接和结果；实际启动模型、并发上限、消息与唤醒由当前宿主提供。

## 开始

将 [通用技能](skills/portable-swarm/SKILL.md) 安装到宿主能发现的技能目录，连同相邻的 scripts 目录一起安装。宿主配置见 [Codex](adapters/codex/)、[WorkBuddy](adapters/workbuddy/) 和 [DeepSeek Harness](adapters/dsh/)。Python 3 标准库即可运行任务板。

在聊天里说「用蜂窝模式，把下面两份虚构材料交给两位成员检查，再让另一位验收」。显式启用的模式属于当前聊天，后续任务自动沿用，直到说「关闭蜂窝模式」。询问如何使用只返回用法。支持快捷入口的宿主中，启动、查询和退出的语义分别为 `/swarm on`、`/swarm status` 和 `/swarm off`。请按各宿主说明选择实际的菜单前缀。

## 任务板

在仓库根目录执行以下命令，得到当前任务的私有临时数据库路径。将路径随成员简报传递给同宿主且有相应访问权限的成员。

```sh
tool=skills/portable-swarm/scripts/swarm_board.py
board=$(python3 "$tool" init)
python3 "$tool" post "$board" --sender coordinator --to @all --kind mode --text 'swarm=on'
python3 "$tool" post "$board" --sender writer --to @verifier --kind ready --text '检查两轮里是否重复提出同一问题'
python3 "$tool" read "$board" --after 1
```

发帖后用宿主的成员消息发通知；空闲成员按宿主的实际机制恢复。板上所有内容对能读取文件的成员可见，收件标签只用于分工。发送者名称由调用方填写。不同机器或隔离沙箱需要宿主转发；请勿用这里的临时路径做跨设备存储。关闭当前聊天时，按项目约定归档必要的结论。遇到卡住的成员由协调者检查依赖并重新交接。

## 查看实时进度

![四位成员在虚构面试案例中的任务、依赖和状态](docs/progress-demo.png)

协调者在首批派单时把链接发到聊天里。在本机浏览器打开即可看到每个成员的职责、状态、任务、依赖和最后更新时间，点击成员行可展开详情。页面每两秒读取近期上报。成员正在运行但还没有新回执时，页面会保留上次记录。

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
