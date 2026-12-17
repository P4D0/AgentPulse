<div align="center">

# AgentPulse

<a href="https://github.com/P4D0/AgentPulse#readme">English</a> ｜ <strong>简体中文</strong>

<a href="https://github.com/P4D0/AgentPulse/releases/tag/v0.4.0"><img src="https://img.shields.io/github/v/release/P4D0/AgentPulse?label=Release&amp;color=087f70" alt="Latest release"></a>
<a href="https://github.com/P4D0/AgentPulse/releases"><img src="https://img.shields.io/badge/macOS-15%2B-24292f" alt="macOS 15+"></a>
<a href="https://github.com/P4D0/AgentPulse/releases"><img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4" alt="Windows 10 / 11"></a>

**不用反复切换窗口，也能看到哪些 AI 对话有了新回复。**

AgentPulse 是 macOS 和 Windows 上的桌面浮窗。它把 Codex、Claude Code 和 GitHub Copilot 的本地对话放进同一个收件箱，显示谁还在回复、谁刚刚回完，以及哪些回复你还没看。

[下载 macOS 版](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse-macOS-arm64.zip) · [下载 Windows 版](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse.exe) · [查看所有版本](https://github.com/P4D0/AgentPulse/releases)

</div>

## 同时跑三个任务，不用来回切三个窗口

你让 Codex 修图表配色，让 Claude Code 整理发布说明，又让 Copilot 补单元测试。切回文档后，前两个任务先后有了回复。等你写完这一段，系统通知早已消失。

**AgentPulse 会把这两条回复留在「新回复」里。** 看一眼预览就能决定先处理哪条，也能看到 Copilot 还在运行。

<table>
<tr><th width="50%">展开时，查看所有对话</th><th width="50%">收起时，只看新回复</th></tr>
<tr>
<td valign="top"><img src="docs/inbox.png" alt="五条对话中有两条新回复、一条正在回复，另两条已完成"></td>
<td valign="top">
<img src="docs/replies.png" alt="Codex 和 Claude 的新回复卡片，分别显示对话标题和一行回复">
<p><strong>继续专心工作。</strong> 把浮窗收至屏幕边缘。多条回复可以叠放，也可以只显示未读数量。</p>
<p><strong>稍后再看。</strong> 卡片可以永久保留。即使关掉卡片，对话仍在未读列表里。</p>
<p><strong>接着上次的工作。</strong> 点击 Codex 卡片，回到对应的 VS Code 会话或桌面客户端。其他来源可直接查看本地记录。</p>
</td>
</tr>
</table>

**AgentPulse v0.4.0** · [旧版稳定包（v0.3.0）](https://github.com/P4D0/AgentPulse/releases/tag/v0.3.0)

从 AgentShelf 升级时，请先退出旧版。首次启动会导入设置、置顶、窗口尺寸和已读状态。安装新版 AgentPulse VSIX 后请重新加载 VS Code。其他智能体的只读预览会通过本机临时请求传递可用文本。

未读对话在预览行右侧显示红点，已读后消失。贴边隐藏时，窄条上的小红点会一直保留到全部已读。菜单栏或系统托盘图标也会提示未读。可从「设置 → 通用 → GitHub」打开项目主页。

## 让浮窗提醒你接下来要做的事

打开 **待办 → 新建待办**，填写标题和可选详情，指定本地日期与时间。也可以直接选择「10 分钟后」「1 小时后」或「明天 9 点」。

<p align="center"><img src="docs/reminder.png" width="352" alt="待办提醒卡片，可直接延期 10 分钟或完成"></p>

- 主窗隐藏时也能直接点 **延期 10 分钟** 或 **完成**。延期从点击时开始计时，完成后移入已完成列表。
- 点 **×** 只收起本次提醒。待办可按标题和详情搜索，可编辑、删除或从已完成列表恢复。需要再次提醒时，编辑提醒时间即可。
- 待办卡片独立于对话提醒时长，保留到手动处理。免打扰结束或应用重启后会补提醒。请保持应用运行以便准时接收提醒。待办保存在配置目录的 `todos.sqlite3` 中。

## 开始使用

1. **下载并启动。** 安装包已包含运行环境，无需安装 Python、Git 或配置 API Key。

   | 系统 | 稳定版 | 启动方式 |
   | --- | --- | --- |
   | macOS 15+ · Apple 芯片 | [下载 ZIP](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse-macOS-arm64.zip) | 解压，将 AgentPulse.app 拖入「应用程序」后打开 |
   | Windows 10 / 11 · x64 | [下载 EXE](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse.exe) | 双击 AgentPulse.exe |

2. **照常发起对话。** AgentPulse 每三秒检查一次本机记录。启动前的历史回复不会触发提醒。用「回复中」查看正在等待的对话，用「新回复」查看未读。
3. **收起浮窗，切换到其他工作。** 按 `⌥⌘C`（macOS）或 `Ctrl+Alt+C`（Windows）可显示或隐藏主窗口。想让卡片一直保留，在「设置 → 对话 → 新回复滑出时长」选择「永久」。

更新前请先退出旧版。Mac 安装包尚未经过 Apple 公证，Windows 安装包尚未使用发布者证书签名，首次启动时系统可能提示安全警告。

## 点击对话会打开哪里？

| 对话来源 | 点击行为 |
| --- | --- |
| Codex · VS Code | 在当前 VS Code 窗口打开对应会话，需要配套扩展 |
| Codex · 桌面端 | 在 Codex 桌面应用中打开原会话 |
| Claude Code、GitHub Copilot | 在 AgentPulse 中只读查看本地对话记录 |

**只在 VS Code 里使用 Codex？** 只要扩展在本机写入可识别的会话记录，浮窗就能显示对话，无需启动 Codex 桌面端。要从浮窗跳回编辑器，请安装 [AgentPulse Editor 扩展](https://github.com/P4D0/AgentPulse/releases/latest/download/agentpulse-editor.vsix)。在 VS Code 1.95+ 的扩展视图选择「… → 从 VSIX 安装」，重新加载窗口，并保持 Codex 扩展启用。

AgentPulse 根据最近记录的客户端选择 Codex 入口。按住 **Shift** 点击可临时切换。编辑器未确认打开对应会话时，浮窗保留未读。

### 对话集成

- [v0.4.0](https://github.com/P4D0/AgentPulse/releases/tag/v0.4.0) 的配套扩展可跨分栏查找并复用已打开的 Codex 标签页。未找到时才在当前分栏新建。
- 可在「设置 → 对话 → 读取桌面应用窗口」开启 **Gemini 和 DeepSeek** 实验性支持。仅跟踪独立应用已打开的窗口，点击可尝试切回原窗口。macOS 需授予辅助功能权限，Windows 使用 UI Automation。此功能仅用模拟窗口验证，控件或标题变化可能造成漏报、误报或预览缺失。
- 「设置 → 对话 → 打开偏好」可选择根据对话、统一 VS Code 或统一本地应用。非 Codex 对话在 VS Code 中仅提供只读预览。

<details>
<summary><strong>如何调整提醒、置顶和关闭行为？</strong></summary>

- 按标题、项目或智能体名称搜索。点击图钉（macOS）或星标（Windows）置顶常用对话。
- 「设置 → 提醒」支持未读重复提醒、等待超时和免打扰。共享屏幕前可选择「仅显示计数」或开启免打扰。隐藏主窗口后仍可能弹出卡片。
- 拖动标题栏移动浮窗，拖动边框或右下角调整尺寸。「设置 → 外观」可调整主题、字号和透明度。
- 在「设置 → 通用」隐藏关闭按钮或更改关闭行为。默认点击 × 收至菜单栏或系统托盘，点击图标即可恢复。选择「直接退出」会停止监听。

<img src="docs/settings.png" width="340" alt="提醒设置，包括卡片叠放、重复提醒和免打扰时段">

</details>

<details>
<summary><strong>如何判断回复完成？对话数据存在哪里？</strong></summary>

AgentPulse 在本机读取记录，不向服务器上传会话。Codex 的 `task_complete` 表示本轮回复结束，任务结果仍需自行核验。在浮窗中打开或标为已读后，状态变为「已完成」。在原客户端阅读不会同步清除浮窗未读。

| 来源 | 默认读取位置 |
| --- | --- |
| Codex | `~/.codex/state_5.sqlite`、本地会话日志及历史索引 |
| Claude Code | `~/.claude/projects/*/*.jsonl` |
| GitHub Copilot | `~/.copilot/session-state/*/events.jsonl` |

仅存于云端、编辑器独立存储或自定义目录的对话可能无法显示。同一次扫描间隔内完成多轮回复时，仅保留最新状态。

配置保存在 macOS 的 `~/Library/Application Support/AgentPulse` 或 Windows 的 `%LOCALAPPDATA%\AgentPulse`。如需完全卸载，请先关闭登录启动，再退出并删除应用和配置目录。

</details>

[开发与构建](docs/DEVELOPMENT.md) · [反馈问题](https://github.com/P4D0/AgentPulse/issues)
