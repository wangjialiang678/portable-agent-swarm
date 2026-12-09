# 从 Orca Bots 到蜂窝团队面板

我打开一个正在做事的团队，首先想认出谁在做什么。等有人交了东西，我想知道交给了谁、接下来谁负责。等工作结束，我想拿到结果。蜂窝把这三个时刻分别放在队友列表、交接路线和当前聊天。

本文核对的是 stablyai 的 Orca。交互证据来自产品演示、发布说明和两个固定版本的公开源码。本机 Orca 显示为 1.4.291，源码链接指向各自取证的提交，具体行为可能随版本变化。本文没有在 Orca 内实际运行跨机派工。[Orca 产品演示](https://orca.dev/) · [上游仓库](https://github.com/stablyai/orca)

## 先看实际界面

| 想看什么 | 打开哪里 | 画面能说明什么 |
| --- | --- | --- |
| 多位 Bot 在同一个群里是什么样子 | [用户原始截图](https://github.com/user-attachments/assets/c26fde0c-2125-448b-aaad-268ecad5b0d9) · [截图背景](https://github.com/stablyai/orca/issues/59126) | 2026 年 12 月 7 日，一位 Windows 用户贴出 Orca 1.4.294 的中文界面。左边有“软件开发群”和成员，中间是带 @ 输入框的群聊，右边是群组任务。这次报告指出有回复没有出现在群里。截图能确认界面布局，单凭它无法还原所有协作。 |
| 一位 Bot 同时有好几件事时，用户先看哪里 | [官方 Home 原图](https://orca.dev/docs/bots/needs-you.webp) · [操作文档](https://orca.dev/docs/bots) | 官方在图注中明确标为演示数据。Home 先列需要人决定的事，再列手头的活和自动化。 |
| 从一个队友切到另一个时，三栏怎样配合 | [官方 Bots 演示](https://orca.dev/bots) | 可查看队友入口、中间的对话和右侧详情。这是官网演示场景。 |
| 想跟着视频看群聊操作 | [第三方视频的群聊章节，15 分 53 秒](https://www.youtube.com/watch?v=n0OoyqI__Qg&t=953s) | 时间点来自作者的章节标注。本文独立核验的群组画面来自上面的用户原图，未逐帧核对该视频。 |

Orca 可以把已有 Bot 加入群，也可以在聊天里 @ 它或从事项的 Assignee 重新分配。给现有 Bot 新任务可以沿用它；需要独立代码工作区时，它还能派出 worker。创建一个带独立身份的长期 Bot，另有 New bot → Create 流程。[官方操作文档](https://orca.dev/docs/bots#work-together-in-a-group) · [用户关于群组侧栏的反馈](https://github.com/stablyai/orca/issues/45368)

## 打开 Orca，用户先看到什么

| 使用时刻 | Orca 怎么做 | 对蜂窝的启发 |
| --- | --- | --- |
| 认出队友 | 一行放头像、名字、时间，下一行放最近的工作。角标和行尾分别承载不同状态。 | 优先用“访谈整理员”“问题复核员”等称呼，让任务本身占据最长的一行。身份和状态分开，成员换任务时仍容易找到。[Bot 列表实现](https://github.com/stablyai/orca/blob/958777c48ea1129c73724dd6253580a859016fc8/src/renderer/src/components/bots/BotSidebarRow.tsx#L21) |
| 看见团队 | 组头像略微重叠，头像之间有背景色描边。紧凑模式使用 28px，超出空间才聚合。 | 单个成员和群体应在视觉上能分辨。两位成员间有真实交接时，再用有方向的路线说明这层关系。[组头像实现](https://github.com/stablyai/orca/blob/958777c48ea1129c73724dd6253580a859016fc8/src/renderer/src/components/bots/BotGroupFaceCluster.tsx#L119) |
| 判断要不要管 | 需要人处理才出现小黄点，主页能区分需要我和正在做；普通活动退到后面。 | 正常等待对方交资料可以直接写在成员旁。只有确实出现协作问题，才值得在收工后单独找用户说。[关注提示](https://github.com/stablyai/orca/blob/958777c48ea1129c73724dd6253580a859016fc8/src/renderer/src/components/bots/AttentionDot.tsx#L1) · [产品示例](https://orca.dev/) |
| 从摘要进入细节 | 点击群聊中的事项可打开该群的事项面板。上游还专门修过指针移入时滚动条把整行挤动的问题。 | 点队友看自己的工作和依据，点交接看双方和交付内容。轮询更新时应保留用户正在看的成员和视图。[发布说明](https://github.com/stablyai/orca/releases/tag/v1.4.286) |

## 配色与前端

Orca 浅色主题把大面积留给白色画布（`#fff`）。主文字近黑（`#0a0a0a`），次级文字为 `#696969`，边界为 `#e5e5e5`。侧栏用 `#f5f5f5`，选中面为 `#eaeaea`，深色主操作用 `#171717`。警示黄 `#ca8a04` 只需占很小面积。蜂窝按用户偏好把各页底色统一为白色，文字承担说明，彩色留给认人和辨认状态。头像由面板本地绘制。[主题变量](https://github.com/stablyai/orca/blob/958777c48ea1129c73724dd6253580a859016fc8/src/renderer/src/assets/main.css#L330)

Orca 是桌面开发环境。Electron 主进程管理系统资源，通过 preload 向渲染层提供受控接口；渲染端使用 React、Zustand 和 Tailwind，项目使用 Electron Vite 等构建工具。这种分层允许成员行、群头像、提示标记独立演变。蜂窝的同一只读面板要在三个宿主旁边运行，因此继续使用 Python 标准库服务和浏览器原生界面，共享一套状态语义和颜色。[preload 入口](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/preload/index.ts#L1-L7) · [项目依赖](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/package.json#L365-L404)

## 队友、会话和派工如何连接

| 层 | Orca 的机制 | 蜂窝的选择 |
| --- | --- | --- |
| 身份 | Bot 配置保存显示身份和代理类型。配置里的 BotMember 描述谁有权通过连接器找它办事；群里的参与者另有记录。 | 可读称呼负责展示，板里的成员键负责关联历史。领队排首位，模型和技术名放进详情。[Bot schema](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/shared/bots/bot-record-schemas.ts#L21-L93) |
| 工作上下文 | Bot 的 home workspace 提供文件夹与结构化聊天上下文。加入群聊时关联 Bot 身份和会话；同一 Bot 可以在不同会话承担不同工作。 | 按宿主和根聊天找回私有板，按轮次区分任务。成员展示跟随所选轮次的事实，避免把上一轮的完成状态带进新任务。[工作区](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/main/bots/bot-home-workspace.ts#L24-L99) · [群与会话](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/shared/bots/bot-group-record-schema.ts#L16-L49) |
| 消息与接力 | 群消息有顺序和数据库记录。提问回到请求者；派给另一位 Bot 的工作可以有自己的结果会话，任务及派发标识能连回来源。 | 交接明确记录发送者、接收者、原始事件和领取回执。宿主负责唤醒，页面根据可见事件画箭头。一个人领了任务和一个人做完任务各有其记录。[群存储](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/main/bots/bot-group-store-tables.ts#L74-L84) · [队友之间的请求](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/shared/bot-roster.ts#L12-L29) · [派发来源](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/main/bots/bot-work-start.ts#L1-L16) |
| 提醒 | 送达层根据来源和状态决定是否通知，并做去重或控制提醒频率。 | SQLite 保存内部诊断，另生成给用户看的问题清单。只有轮次已经结束并有相应证据才展示。页面和聊天适配器读取同一判断。[通知逻辑](https://github.com/stablyai/orca/blob/b56d332381eae65907e8421296ae7b0b39356840/src/main/notifications/notification-delivery-service.ts#L55-L105) |

## 走一遍虚构的面试任务

1. 领队要三道终面追问。打开首页，访谈整理员在找二面原话，问题复核员在等这份材料。两行职责就能解释分工。
2. 整理员交出记录。打开交接路线，看见谁交给了谁、交了什么；只收到派单和实际领取可以区分。浏览器保持打开，下一次读取新事件会更新画面。
3. 复核员删去一道重复题。正常完成后，聊天交付提纲。队伍花了多久、等了多久，保存在按需查询的诊断里。
4. 如果轮次中断且这份交接仍无人确认，才附上一条具体的改法：恢复时先核对那份二面记录由谁接手。用户可以回到对应事件核查。

本版面板只读。Orca 支持从外部连接器发起新任务，蜂窝沿用 Codex、WorkBuddy 或 DSH 的聊天入口派工。后续版本的“需要你决定”以明确提问和用户答复为依据；单靠成员等待时长无法判断是否该打扰用户。长期队友、外部触发的试验范围和判断条件见[未来版本参考](future-bots.md)。[Orca Bots](https://orca.dev/) · [蜂窝任务与宿主说明](../README.md)
