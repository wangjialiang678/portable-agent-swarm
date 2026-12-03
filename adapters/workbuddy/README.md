# WorkBuddy

从仓库根目录把蜂窝模式装到现有工作区。安装器会复制项目命令、常驻规则和共享 Skill，并保留已有且名称不同的配置。遇到同名内容不一致时先停下。

```sh
sh adapters/workbuddy/install.sh /path/to/workspace
```

WorkBuddy 桌面侧在「新建任务」的「选择分组」中选择该文件夹。进入该工作区的新对话，在输入框键入 `/swarm`。命令在支持项目命令补全的版本和会话中可见，补全不可用时可以明确说“用蜂窝模式”。`/swarm off` 或“关闭蜂窝模式”结束当前对话的模式，`/swarm status` 读取状态。具体模式与工具能力以当前 WorkBuddy 会话为准。[WorkBuddy 项目配置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) · [桌面命令补全](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)

本机 WorkBuddy 5.11.3 使用项目补全选择并发送 `/swarm` 后开启了模式。该版桌面把 `/swarm` 交给主代理，项目规则随会话注入。内置原生子代理独立回报，协调者用共享板登记退回和修订。[运行记录](run-notes.md)

## 虚构示例

```sh
sh adapters/workbuddy/install.sh adapters/workbuddy/demo
```

在桌面选中 `adapters/workbuddy/demo` 后，发送 `/swarm 读取 brief.md 并完成星砂图书站开放预演`。协调者先读简报并说明判断标准，再分别派原生子代理核对场地和报名，收齐结果后比较两档可接待人数。后续发出一项有两路独立工作的任务，可以观察同一对话是否继承模式。最后发送 `/swarm off`。

可将工作区中的 `.codebuddy/commands/swarm.md`、`.codebuddy/rules/portable-swarm.md` 和 `.codebuddy/skills/portable-swarm/` 移到备份目录，撤销项目安装。
