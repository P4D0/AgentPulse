<div align="center">

# AgentShelf

</div>

<details name="agentshelf-language">
<summary><strong>English</strong></summary>

<div align="center">

**Switch tasks without losing track of AI replies.**

AgentShelf is a floating inbox for macOS and Windows. See which Codex, Claude Code, and GitHub Copilot conversations are still running, which just finished, and which replies you haven’t read.

[Download for macOS](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf-macOS-arm64.zip) · [Download for Windows](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf.exe) · [All releases](https://github.com/P4D0/AgentShelf/releases)

</div>

## Follow three tasks without checking three windows

You ask Codex to fix a chart, Claude Code to draft release notes, and Copilot to add unit tests. You switch back to writing. Two replies arrive while you finish a paragraph, and both notifications disappear before you look up.

**AgentShelf keeps both replies in your unread list.** Scan a line from each reply, decide which to open first, and see that Copilot is still working.

<table>
<tr><th width="50%">Expanded · All conversations</th><th width="50%">Collapsed · New replies only</th></tr>
<tr>
<td valign="top"><img src="docs/inbox.png" alt="Five conversations with two unread replies, one running task, and two completed turns"></td>
<td valign="top">
<img src="docs/replies.png" alt="Stacked Codex and Claude reply cards with a title and a one-line preview">
<p><strong>Stay focused.</strong> Tuck the panel against the edge of your screen. Stack incoming replies or show just the unread count.</p>
<p><strong>Read later.</strong> Cards can stay visible indefinitely. Dismissing a card leaves the reply unread.</p>
<p><strong>Pick up where you left off.</strong> Click a Codex card to return to the conversation in VS Code or the desktop app. Read local transcripts from other tools in AgentShelf.</p>
</td>
</tr>
</table>

## Get started

1. **Download and launch.** The runtime is bundled. No Python, Git, or API key is required.

   | Platform | Stable download | Launch |
   | --- | --- | --- |
   | macOS 15+ · Apple silicon | [Download ZIP](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf-macOS-arm64.zip) | Unzip, move AgentShelf.app to Applications, and open it |
   | Windows 10 / 11 · x64 | [Download EXE](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf.exe) | Double-click AgentShelf.exe |

2. **Start a conversation in your usual app.** AgentShelf checks local records every three seconds. Earlier replies won’t trigger alerts on first launch. Use 回复中 (In progress) to see what’s running and 新回复 (New replies) to catch up.
3. **Collapse the panel and get back to work.** Press `⌥⌘C` on macOS or `Ctrl+Alt+C` on Windows to toggle the panel. To keep cards visible, choose 设置 → 对话 → 新回复滑出时长 → 永久 (Settings → Conversations → Reply duration → Always).

The current interface is in Chinese. Quit the previous version before updating. The Mac build is not notarized by Apple, and the Windows build has no publisher signature. Your system may display a warning on first launch.

## Where does a click take me?

| Conversation | Stable version |
| --- | --- |
| Codex in VS Code | Opens the thread in your current VS Code window with the companion extension |
| Codex desktop | Opens the original thread in the Codex desktop app |
| Claude Code or GitHub Copilot | Opens a read-only local transcript in AgentShelf |

**Only use Codex in VS Code?** AgentShelf can track conversations whenever the extension writes supported local records, even with the Codex desktop app closed. To jump back into the editor, download the [AgentShelf Editor extension](https://github.com/P4D0/AgentShelf/releases/latest/download/agentshelf-editor.vsix). In VS Code 1.95+, choose **Extensions → … → Install from VSIX**, reload the window, and keep the Codex extension enabled.

AgentShelf uses the most recently recorded Codex client. **Shift-click** to switch destinations for one click. The reply stays unread until the editor confirms that the matching thread opened.

### Preview and upcoming features

- The [v0.4.0 preview](https://github.com/P4D0/AgentShelf/releases/tag/v0.4.0-preview.1) includes an extension that searches all editor groups in the current window. It reuses an existing Codex tab or opens one in the active group.
- The preview adds optional **Gemini and DeepSeek** monitoring under 设置 → 对话 → 读取桌面应用窗口 (Settings → Conversations → Read desktop windows). Only open windows in standalone apps are tracked. Clicking attempts to focus the original window. macOS requires Accessibility permission. Windows uses UI Automation. Testing has used simulated windows only. Changes to titles or controls can cause missed alerts, false positives, or missing previews.
- **In development, not yet released** — choose whether to follow the conversation’s origin, always use VS Code, or prefer local apps. Non-Codex conversations open as read-only previews in VS Code.

<details>
<summary><strong>How do I manage alerts, pins, and window behavior?</strong></summary>

- Search by title, project, or agent. Click the pin on macOS or the star on Windows to keep a conversation at the top.
- Under 设置 → 提醒 (Alerts), configure repeat reminders, long-running task alerts, and quiet hours. Before sharing your screen, switch to count-only mode or enable Do Not Disturb. Hiding the panel can still allow cards to appear.
- Drag the title bar to move the panel. Resize it from the edges or bottom-right corner. Adjust the theme, font size, and opacity under 设置 → 外观 (Appearance).
- Under 设置 → 通用 (General), hide the close button or change its behavior. By default, clicking × sends AgentShelf to the menu bar or system tray. Click its icon to restore it. Quitting stops monitoring.

<img src="docs/settings.png" width="340" alt="Alert settings for stacking cards, repeat reminders, and quiet hours">

</details>

<details>
<summary><strong>What counts as complete, and where is my data stored?</strong></summary>

AgentShelf reads local records and does not upload conversations. A Codex `task_complete` event means the current turn ended. You still need to verify the work. Opening a reply in AgentShelf or marking it read moves it to Completed. Reading it in the original client does not clear the unread flag in AgentShelf.

| Source | Default location |
| --- | --- |
| Codex | `~/.codex/state_5.sqlite`, local session logs, and the history index |
| Claude Code | `~/.claude/projects/*/*.jsonl` |
| GitHub Copilot | `~/.copilot/session-state/*/events.jsonl` |

Cloud-only conversations, editor-specific storage, and custom directories may be unavailable. If several turns finish between checks, AgentShelf shows only the latest state.

Settings live in `~/Library/Application Support/AgentShelf` on macOS or `%LOCALAPPDATA%\AgentShelf` on Windows. To uninstall completely, disable launch at login, quit AgentShelf, and remove the app and its settings directory.

</details>

[Build from source (Chinese)](docs/DEVELOPMENT.md) · [Report an issue](https://github.com/P4D0/AgentShelf/issues)

</details>

<details name="agentshelf-language" open>
<summary><strong>简体中文</strong></summary>

<div align="center">

**不用反复切换窗口，也能看到哪些 AI 对话有了新回复。**

AgentShelf 是 macOS 和 Windows 上的桌面浮窗。它把 Codex、Claude Code 和 GitHub Copilot 的本地对话放进同一个收件箱，显示谁还在回复、谁刚刚回完，以及哪些回复你还没看。

[下载 macOS 版](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf-macOS-arm64.zip) · [下载 Windows 版](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf.exe) · [查看所有版本](https://github.com/P4D0/AgentShelf/releases)

</div>

## 同时跑三个任务，不用来回切三个窗口

你让 Codex 修图表配色，让 Claude Code 整理发布说明，又让 Copilot 补单元测试。切回文档后，前两个任务先后有了回复。等你写完这一段，系统通知早已消失。

**AgentShelf 会把这两条回复留在「新回复」里。** 看一眼预览就能决定先处理哪条，也能看到 Copilot 还在运行。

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

## 开始使用

1. **下载并启动。** 安装包已包含运行环境，无需安装 Python、Git 或配置 API Key。

   | 系统 | 稳定版 | 启动方式 |
   | --- | --- | --- |
   | macOS 15+ · Apple 芯片 | [下载 ZIP](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf-macOS-arm64.zip) | 解压，将 AgentShelf.app 拖入「应用程序」后打开 |
   | Windows 10 / 11 · x64 | [下载 EXE](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf.exe) | 双击 AgentShelf.exe |

2. **照常发起对话。** AgentShelf 每三秒检查一次本机记录。启动前的历史回复不会触发提醒。用「回复中」查看正在等待的对话，用「新回复」查看未读。
3. **收起浮窗，切换到其他工作。** 按 `⌥⌘C`（macOS）或 `Ctrl+Alt+C`（Windows）可显示或隐藏主窗口。想让卡片一直保留，在「设置 → 对话 → 新回复滑出时长」选择「永久」。

更新前请先退出旧版。Mac 安装包尚未经过 Apple 公证，Windows 安装包尚未使用发布者证书签名，首次启动时系统可能提示安全警告。

## 点击对话会打开哪里？

| 对话来源 | 稳定版点击行为 |
| --- | --- |
| Codex · VS Code | 在当前 VS Code 窗口打开对应会话，需要配套扩展 |
| Codex · 桌面端 | 在 Codex 桌面应用中打开原会话 |
| Claude Code、GitHub Copilot | 在 AgentShelf 中只读查看本地对话记录 |

**只在 VS Code 里使用 Codex？** 只要扩展在本机写入可识别的会话记录，浮窗就能显示对话，无需启动 Codex 桌面端。要从浮窗跳回编辑器，请安装 [AgentShelf Editor 扩展](https://github.com/P4D0/AgentShelf/releases/latest/download/agentshelf-editor.vsix)。在 VS Code 1.95+ 的扩展视图选择「… → 从 VSIX 安装」，重新加载窗口，并保持 Codex 扩展启用。

AgentShelf 根据最近记录的客户端选择 Codex 入口。按住 **Shift** 点击可临时切换。编辑器未确认打开对应会话时，浮窗保留未读。

### 预览版与开发进度

- [v0.4.0 预览版](https://github.com/P4D0/AgentShelf/releases/tag/v0.4.0-preview.1) 的配套扩展可跨分栏查找并复用已打开的 Codex 标签页。未找到时才在当前分栏新建。
- 预览版可在「设置 → 对话 → 读取桌面应用窗口」开启 **Gemini 和 DeepSeek** 实验性支持。仅跟踪独立应用已打开的窗口，点击可尝试切回原窗口。macOS 需授予辅助功能权限，Windows 使用 UI Automation。此功能仅用模拟窗口验证，控件或标题变化可能造成漏报、误报或预览缺失。
- **开发中，尚未发布** 的「打开偏好」可选择根据对话、统一 VS Code 或统一本地应用。非 Codex 对话在 VS Code 中仅提供只读预览。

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

AgentShelf 在本机读取记录，不向服务器上传会话。Codex 的 `task_complete` 表示本轮回复结束，任务结果仍需自行核验。在浮窗中打开或标为已读后，状态变为「已完成」。在原客户端阅读不会同步清除浮窗未读。

| 来源 | 默认读取位置 |
| --- | --- |
| Codex | `~/.codex/state_5.sqlite`、本地会话日志及历史索引 |
| Claude Code | `~/.claude/projects/*/*.jsonl` |
| GitHub Copilot | `~/.copilot/session-state/*/events.jsonl` |

仅存于云端、编辑器独立存储或自定义目录的对话可能无法显示。同一次扫描间隔内完成多轮回复时，仅保留最新状态。

配置保存在 macOS 的 `~/Library/Application Support/AgentShelf` 或 Windows 的 `%LOCALAPPDATA%\AgentShelf`。如需完全卸载，请先关闭登录启动，再退出并删除应用和配置目录。

</details>

[开发与构建](docs/DEVELOPMENT.md) · [反馈问题](https://github.com/P4D0/AgentShelf/issues)

</details>
