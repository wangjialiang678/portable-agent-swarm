---
name: portable-swarm
description: 在 Codex、WorkBuddy 或 DeepSeek Harness 中协调多代理。用户发出 /swarm，要求用蜂窝模式、蜂群模式、Swarm 工作，或在原聊天说“蜂窝转派”“蜂窝答复”时使用；处理同一聊天后续任务、成员交接与独立验证。
---

# 蜂群协作

命令约定：`/swarm`、`/swarm on`、`/swarm <任务>` 启用；`/swarm status` 只报当前聊天状态、板与活跃成员；`/swarm off` 关闭。在宿主菜单选择 portable-swarm 技能后，也将后接的 on、off、status 或任务按同样语义处理，省略参数默认 on。各宿主可用的菜单前缀见适配说明，直接说“启用蜂窝模式”含义相同。

收到启用指令时，当前会话从这一轮起保持 swarm=on。询问命令用法、引用日志或打开监控面板本身不表示用户要求启用。对当前需求继续工作，后续任务沿用。用户说“仅这次单人”时跳过本轮派单，下一项恢复；“关闭蜂群模式”结束显式模式。其他聊天各自决定。

## 建板与开工

默认先估算并行收益。能拆出独立产物，或高代价风险值得独立验证，并且收益超过启动、重复读上下文和汇总成本时才派单。显式开启后本聊天持续采用这套约定。单一事实、严格串行的步骤可直接完成。最多十位子代理，受宿主额度约束，测试编写和执行分人承担。

以下命令用到本技能旁的 `scripts/swarm_board.py`。用当前**根聊天**的稳定标识绑定板。Codex 取根聊天的 `CODEX_THREAD_ID`，DSH 和 WorkBuddy 见各自适配说明。不得拿工作目录或子线程 ID 替代根聊天标识。若宿主不提供标识，为本聊天生成随机键、记在可恢复的宿主会话记录中。同聊天的后续轮次沿用此键。接手仍存在的旧板可在首次 init 时带上 `--legacy-board <旧板>`；旧板路径已失效时明确告知历史缺口。只查询状态时用 `path --host HOST --chat CHAT` 查位置，在板存在时读最后一条 mode。退出时记录 `swarm=off` 并通知成员。

```sh
board=$(python3 "$tool" init --host codex --chat "$CODEX_THREAD_ID")
python3 "$tool" post "$board" --sender coordinator --to @all --kind mode --text 'swarm=on'
python3 "$tool" start "$board" --key "$task_key" --title "$task_title"
```

`tool` 是脚本绝对路径。每项新任务使用新的 `task_key`，重试或上下文恢复时沿用同一键，保存返回的 `run_id`。用 `current "$board" --key "$task_key"` 可只读找回原轮次。将板、轮次、模式、职责与验收条件传给成员。并发操作明确传 `--run "$run_id"`。每个可写文件同一时间一人负责；由协调者增派、重派和收口。Codex 具名角色用独立上下文，使型号与推理档位走角色配置。成员登记时用简明职责作展示名，例如“访谈整理”“独立复核”，任务说明写清要交付什么。领队置顶并主动登记分工、等待验收和收尾。前端审美、视觉或交互设计在已配置 Antigravity 的团队默认交 Gemini 4 Neon（xhigh），核实实际通道；其他宿主按已安装的模型入口派发，无法使用须说明。对一时无法共享本机文件的成员，协调者转记并通过宿主通知。

## 成果转派和用户决定

- 有独立交付物要交给别人负责或验收时，先用 `item create BOARD --run R --actor coordinator --title TITLE --assignee OWNER --reviewer REVIEWER --request-id KEY` 建立事项。将返回的 I 编号和通知事件传给实际宿主成员。需独立验收时分别指定交付者和验收者。已有同一成果沿用原编号；另一轮的同名成果单独建项。
- 接受「蜂窝转派 R5/I12 给 复核员」时，用当前根聊天的板核对轮次、成员身份和事项版本，执行 `item reassign BOARD --run R --item I --version V --actor coordinator --assignee OWNER --request-id KEY`。将新通知交给宿主实际唤醒。DSH 用已安装的适配命令，Codex 用 `followup_task`，WorkBuddy 用原生 Agent 续跑；通知成功与接收者领取分开记。失败保留 pending，恢复按同一事件编号补发。收件人用原先的 `pending/ack` 领取，分工变化、交付和验收都沿用同一事项。
- 事项负责人用 `item deliver`，指定验收者用 `item return` 并写明原因，或用 `item accept` 记录确认。变更传 `--run R --item I --version V --actor NAME --summary '一句可公开核查的事实'`，V 从最新的 `items BOARD --run R` 取得。冲突时重新读取；重试同一次写入沿用原参数和 request-id。交付简报直接写成果、验证结果及仍影响接手者的限制，例如“手机上已能读完整条交接，两款桌面客户端还待实测”。具体步骤或依据才放进 `--message`。
- 只有需要用户作决定才用 `item ask`，写清谁在等、需要选择什么及对成果的影响。提问要回到当前聊天，给用户真实的问题。收到真实用户消息「蜂窝答复 R5/D18 采用方案 A」后按决定编号读 `decisions BOARD --run R --decision D`，用相应事项的当前版本执行 `item answer BOARD --run R --item I --version V --decision D --summary '采用方案 A' --request-id KEY`。通知**原提问者**回来读取答复。普通等待、成员转述、演示文本均不得代替用户作答。问题和答复是面板可展示的文字；登录凭据留在宿主授权界面。

## 进展与交接

- 首批派出后，在聊天列出成员、任务和已知进展。用 `member "$board" --run "$run_id" --name NAME --display-name "展示名" --role ROLE --task TASK --state active` 登记。等待或受阻时更新为 waiting / blocked，加 `--dependency`。完成用 completed。状态和阶段结果变化时同步到板和聊天。
- 用 `python3 <技能目录>/scripts/swarm_view.py --ensure --owner --board "$board"` 启动或复用本机只读进度页，Codex 追加 `--codex-thread "$CODEX_THREAD_ID"`，WorkBuddy 与 DSH 分别追加 `--chat-host workbuddy` 或 `--chat-host dsh`。在缺少 POSIX 私有目录与文件锁的平台，用前台 `--board "$board" --port 0`。个人链接可以看定向消息详情，只给能查看这些消息的当前用户。要分享团队进度，省略 `--owner` 另取共享链接。定向私信和交接先说接收者最想知道的事：派活说要做什么，交付说已做到哪一步，需要对方行动时写出下一步。一两句话能交代清楚就直接写 `--text`。确有额外步骤、依据或限制时，用 `--summary` 写要点、`--text` 写补充。只有个人视图展示这些私信摘要和正文。远程宿主不可达时直接在聊天报进展。
- 要对方接手时，用 `post "$board" --run "$run_id" --sender NAME --to @RECEIVER --kind handoff --text TASK`，取得事件 ID 后用宿主消息唤醒接收者。Codex 恢复已结束成员用 followup_task，WorkBuddy 用 resume。收到通知先查 `pending "$board" --run "$run_id" --recipient RECEIVER`，接手后用 `ack "$board" --run "$run_id" --event ID --recipient RECEIVER --json`。只有 `claimed:true` 的请求获得首次领取。重复返回 false 时查看先前处理结果，避免再次执行。如果领取后崩溃，协调者应核实产物，再决定是否重派。ack 仅说明领取，完成另发结果。纯通报可用 ready，无须确认。板文件内的收件标签不构成权限隔离。
- 收到成员结果、恢复会话及准备收尾时，协调者检查 `pending "$board" --run "$run_id"`，按事件编号补发仍需处理的通知。SQLite 自身不启动模型；宿主通知失败、成员掉线或宿主崩溃都可能推迟处理。耗时或有副作用的下游操作自行按事件编号去重。

## 每轮复盘

成员完成或宣布本轮中止后，协调者核对交付、独立验收和待领取交接。执行 `finish "$board" --run "$run_id" --outcome completed --require-ack --findings-only`。失败和中断分别用 failed 或 interrupted。检查退出码，收工成功后系统保存完整诊断；重复收尾可安全重试。下次遇到开放的轮次，先恢复工作或按实际结果收口。

在聊天交付工作成果。只有整轮结束且有证据表明协作出了问题，才补充一条具体的事实、它的影响和下轮怎么改。查询用 `review "$board" --run "$run_id" --findings-only`。等待时间、并发峰值或缺少速度对照本身不能证明问题。正常轮次省略复盘小节和提示。明确要求分析效率时可省略该参数读取完整诊断。调整规则或模型配置前单独验证。
