<div align="center">

# AgentPulse

<strong>English</strong> ｜ <a href="https://github.com/P4D0/AgentPulse/blob/main/README_zh.md">简体中文</a>

<a href="https://github.com/P4D0/AgentPulse/releases/tag/v0.4.0"><img src="https://img.shields.io/github/v/release/P4D0/AgentPulse?label=Release&amp;color=087f70" alt="Latest release"></a>
<a href="https://github.com/P4D0/AgentPulse/releases"><img src="https://img.shields.io/badge/macOS-15%2B-24292f" alt="macOS 15+"></a>
<a href="https://github.com/P4D0/AgentPulse/releases"><img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4" alt="Windows 10 / 11"></a>

**Switch tasks without losing track of AI replies.**

AgentPulse is a floating inbox for macOS and Windows. See which Codex, Claude Code, and GitHub Copilot conversations are still running, which just finished, and which replies you haven’t read.

[Download for macOS](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse-macOS-arm64.zip) · [Download for Windows](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse.exe) · [All releases](https://github.com/P4D0/AgentPulse/releases)

</div>

## Follow three tasks without checking three windows

You ask Codex to fix a chart, Claude Code to draft release notes, and Copilot to add unit tests. You switch back to writing. Two replies arrive while you finish a paragraph, and both notifications disappear before you look up.

**AgentPulse keeps both replies in your unread list.** Scan a line from each reply, decide which to open first, and see that Copilot is still working.

<table>
<tr><th width="50%">Expanded · All conversations</th><th width="50%">Collapsed · New replies only</th></tr>
<tr>
<td valign="top"><img src="docs/inbox.png" alt="Five conversations with two unread replies, one running task, and two completed turns"></td>
<td valign="top">
<img src="docs/replies.png" alt="Stacked Codex and Claude reply cards with a title and a one-line preview">
<p><strong>Stay focused.</strong> Tuck the panel against the edge of your screen. Stack incoming replies or show just the unread count.</p>
<p><strong>Read later.</strong> Cards can stay visible indefinitely. Dismissing a card leaves the reply unread.</p>
<p><strong>Pick up where you left off.</strong> Click a Codex card to return to the conversation in VS Code or the desktop app. Read local transcripts from other tools in AgentPulse.</p>
</td>
</tr>
</table>

**AgentPulse v0.4.0** · [Previous stable release (v0.3.0)](https://github.com/P4D0/AgentPulse/releases/tag/v0.3.0)

Upgrading from AgentShelf? Quit the previous app first. AgentPulse imports your preferences, pins, window size, and read state on first launch. Install the new AgentPulse VSIX and reload VS Code. Read-only previews for other agents use temporary local requests containing the available text.

Unread replies have a red dot at the end of the preview line. When the panel is tucked away, a small red dot stays on the screen edge until you clear all unread replies. The menu bar or tray icon also changes. Open **设置 → 通用 → GitHub** to visit the project page.

## Set a reminder without leaving your work

Open **待办 → 新建待办** (Tasks → New task), enter a title, optionally add details, and choose a local date and time. You can also choose 10 minutes from now, one hour from now, or 9 AM tomorrow.

<p align="center"><img src="docs/reminder.png" width="352" alt="A reminder card with Snooze 10 minutes and Complete actions"></p>

- **延期 10 分钟** reminds you again ten minutes after the click. **完成** moves the task to completed history. Both work while the panel is hidden.
- **×** dismisses this alert only. Edit the task to set another reminder. Search titles and details, delete tasks, or restore completed tasks.
- Due cards stay visible independently of chat alert duration. Quiet hours defer them. Keep AgentPulse running for on-time alerts. Overdue reminders appear on the next launch. Tasks are stored locally in `todos.sqlite3` in the settings folder.

## Get started

1. **Download and launch.** The runtime is bundled. No Python, Git, or API key is required.

   | Platform | Stable download | Launch |
   | --- | --- | --- |
   | macOS 15+ · Apple silicon | [Download ZIP](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse-macOS-arm64.zip) | Unzip, move AgentPulse.app to Applications, and open it |
   | Windows 10 / 11 · x64 | [Download EXE](https://github.com/P4D0/AgentPulse/releases/latest/download/AgentPulse.exe) | Double-click AgentPulse.exe |

2. **Start a conversation in your usual app.** AgentPulse checks local records every three seconds. Earlier replies won’t trigger alerts on first launch. Use 回复中 (In progress) to see what’s running and 新回复 (New replies) to catch up.
3. **Collapse the panel and get back to work.** Press `⌥⌘C` on macOS or `Ctrl+Alt+C` on Windows to toggle the panel. To keep cards visible, choose 设置 → 对话 → 新回复滑出时长 → 永久 (Settings → Conversations → Reply duration → Always).

The current interface is in Chinese. Quit the previous version before updating. The Mac build is not notarized by Apple, and the Windows build has no publisher signature. Your system may display a warning on first launch.

## Where does a click take me?

| Conversation | Default behavior |
| --- | --- |
| Codex in VS Code | Opens the thread in your current VS Code window with the companion extension |
| Codex desktop | Opens the original thread in the Codex desktop app |
| Claude Code or GitHub Copilot | Opens a read-only local transcript in AgentPulse |

**Only use Codex in VS Code?** AgentPulse can track conversations whenever the extension writes supported local records, even with the Codex desktop app closed. To jump back into the editor, download the [AgentPulse Editor extension](https://github.com/P4D0/AgentPulse/releases/latest/download/agentpulse-editor.vsix). In VS Code 1.95+, choose **Extensions → … → Install from VSIX**, reload the window, and keep the Codex extension enabled.

AgentPulse uses the most recently recorded Codex client. **Shift-click** to switch destinations for one click. The reply stays unread until the editor confirms that the matching thread opened.

### Conversation integrations

- The [v0.4.0](https://github.com/P4D0/AgentPulse/releases/tag/v0.4.0) includes an extension that searches all editor groups in the current window. It reuses an existing Codex tab or opens one in the active group.
- Enable optional **Gemini and DeepSeek** monitoring under 设置 → 对话 → 读取桌面应用窗口 (Settings → Conversations → Read desktop windows). Only open windows in standalone apps are tracked. Clicking attempts to focus the original window. macOS requires Accessibility permission. Windows uses UI Automation. Testing has used simulated windows only. Changes to titles or controls can cause missed alerts, false positives, or missing previews.
- Under **设置 → 对话 → 打开偏好** (Open preference), choose whether to follow the conversation’s origin, always use VS Code, or prefer local apps. Non-Codex conversations open as read-only previews in VS Code.

<details>
<summary><strong>How do I manage alerts, pins, and window behavior?</strong></summary>

- Search by title, project, or agent. Click the pin on macOS or the star on Windows to keep a conversation at the top.
- Under 设置 → 提醒 (Alerts), configure repeat reminders, long-running task alerts, and quiet hours. Before sharing your screen, switch to count-only mode or enable Do Not Disturb. Hiding the panel can still allow cards to appear.
- Drag the title bar to move the panel. Resize it from the edges or bottom-right corner. Adjust the theme, font size, and opacity under 设置 → 外观 (Appearance).
- Under 设置 → 通用 (General), hide the close button or change its behavior. By default, clicking × sends AgentPulse to the menu bar or system tray. Click its icon to restore it. Quitting stops monitoring.

<img src="docs/settings.png" width="340" alt="Alert settings for stacking cards, repeat reminders, and quiet hours">

</details>

<details>
<summary><strong>What counts as complete, and where is my data stored?</strong></summary>

AgentPulse reads local records and does not upload conversations. A Codex `task_complete` event means the current turn ended. You still need to verify the work. Opening a reply in AgentPulse or marking it read moves it to Completed. Reading it in the original client does not clear the unread flag in AgentPulse.

| Source | Default location |
| --- | --- |
| Codex | `~/.codex/state_5.sqlite`, local session logs, and the history index |
| Claude Code | `~/.claude/projects/*/*.jsonl` |
| GitHub Copilot | `~/.copilot/session-state/*/events.jsonl` |

Cloud-only conversations, editor-specific storage, and custom directories may be unavailable. If several turns finish between checks, AgentPulse shows only the latest state.

Settings live in `~/Library/Application Support/AgentPulse` on macOS or `%LOCALAPPDATA%\AgentPulse` on Windows. To uninstall completely, disable launch at login, quit AgentPulse, and remove the app and its settings directory.

</details>

[Build from source (Chinese)](docs/DEVELOPMENT.md) · [Report an issue](https://github.com/P4D0/AgentPulse/issues)
