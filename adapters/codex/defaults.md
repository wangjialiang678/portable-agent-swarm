# 让 Codex 默认并行

如需让新聊天也默认并行，将下面这段合并到自己的 `~/.codex/AGENTS.md`。只想在一个项目启用时，合并到项目根目录的 `AGENTS.md`。先安装 [portable-swarm](README.md)。

> 默认先判断并行收益。能独立交付的工作或值得独立复核的风险，预计收益超过派单、上下文和汇总成本时，再按职责派单，最多十位子代理。显式开启蜂窝后，当前聊天持续使用 portable-swarm；同一根聊天复用私有板，每项新任务单开一轮，串行小事直接完成。在聊天报告首批分工和关键交接。正常收尾只交付任务结果，协作诊断保存在任务板。有经核实的协作问题时简述证据、影响和改法。

## 从工作内容选模型

下面是开发机的实际配置。团队部署时先用 `codex debug models` 核对本机提供的型号和档位，再配置角色。不同宿主分别使用自己的模型目录。

| 工作 | Codex 角色 | 此机型号 | 推理档位 |
| --- | --- | --- | --- |
| 查找、计数、列清单 | `luna_scanner` | `gpt-5.6-luna` | `high` |
| 批量取证、独立测试 | `luna_worker` | `gpt-6-luna` | `xhigh` |
| 多来源研究 | `terra_researcher` | `gpt-6.1-terra` | `high` |
| 前端视觉与交互方案（本机已配置 AGY） | Antigravity CLI / TCD | `gemini-4-neon-xhigh` | `xhigh` |
| 功能开发、排错 | `sol_reasoner` | `gpt-6.2-sol` | `high` |
| 架构与难回退的决定 | `astra_architect` | `gpt-6.2-astra` | `high` |

例如，将只读清点角色定义在 `~/.codex/agents/luna-scanner.toml`。派单时选择这个角色，独立上下文使用 `fork_turns="none"`，从简报接收任务和板路径。验收实际路由时，查看子线程自己的运行设置和已应用设置后的执行轮次。

```toml
name = "luna_scanner"
description = "查找、计数、清单和确定性分类"
model = "gpt-5.6-luna"
model_reasoning_effort = "high"
sandbox_mode = "read-only"
developer_instructions = "在给定范围检索，返回命中位置、覆盖范围和未决项。"
```

本机在 `~/.codex/config.toml` 的既有 `[agents]` 段设置 `max_concurrent_threads_per_session = 10`。实际开多少位，取决于可用槽位、任务依赖和哪些工作值得独立检查。
