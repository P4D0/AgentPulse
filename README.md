# AgentShelf

面向 macOS 和 Windows 的本地 AI 对话浮窗。集中显示 Codex、GitHub Copilot 和 Claude Code 的任务状态，在回复完成时提醒，并提供原会话入口或只读预览。

## 下载

| 系统 | 最新稳定版 | 启动方式 |
| --- | --- | --- |
| macOS 15 及以上 · Apple 芯片 | [下载 macOS ZIP](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf-macOS-arm64.zip) | 解压后将 AgentShelf.app 拖入「应用程序」，双击启动 |
| Windows 10 / 11 · x64 | [下载 Windows EXE](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf.exe) | 双击 AgentShelf.exe 启动 |

两个版本均内置运行环境，无需安装 Python、Git 或其他依赖。更新前请先退出旧版本。校验值及版本说明见 [Releases](https://github.com/P4D0/AgentShelf/releases/latest)。

macOS 版本尚未经过 Apple 公证，Windows 版本尚未使用发布者证书签名。系统可能在首次启动时提示安全警告。Intel Mac 暂无预编译版本。

## 界面

<p align="center">
  <img src="docs/inbox.png" width="46%" alt="对话列表，按来源、项目和状态查看任务">
  <img src="docs/settings.png" width="46%" alt="新回复、重复提醒、超时提醒及免打扰设置">
</p>

### 新回复卡片

主窗口收起或隐藏时，卡片仅显示收到新回复的对话。默认按到达顺序将新卡片置于顶部，超出屏幕时可滚动。鼠标悬停可延长展示时间。关闭卡片保留未读状态。

<p align="center"><img src="docs/replies.png" width="352" alt="两条来自不同智能体的新回复"></p>

在 **设置 → 提醒** 中选择「全部叠放」「仅最新一条」或「仅显示计数」。共享屏幕时可选择计数模式或启用免打扰。隐藏主窗口后，回复提醒仍然有效。

## 会话跳转

| 本地来源 | 点击后的行为 |
| --- | --- |
| Codex · VS Code | 通过 VS Code 的 OpenAI Codex 扩展打开对应会话 |
| Codex · Desktop | 通过桌面客户端打开对应会话 |
| GitHub Copilot | 在只读窗口查看本地消息 |
| Claude Code | 在只读窗口查看本地消息 |

AgentShelf 优先读取 Codex 会话日志中最近一次明确记录的客户端，再参考本地索引。来源缺失时优先使用桌面端。客户端切换未写入日志、扩展安装在非默认目录或链接未注册时，自动选择可能不准确。按住 **Shift** 点击 Codex 对话可切换目标客户端。

## 常用操作

| 操作 | macOS | Windows |
| --- | --- | --- |
| 展开或隐藏主窗口 | ⌥ ⌘ C | Ctrl + Alt + C |
| 切换 Codex 打开方式 | Shift + 点击 | Shift + 点击 |
| 移动与调整尺寸 | 拖动标题栏、边框或右下角 | 拖动标题栏、边框或右下角 |
| 置顶或取消置顶 | 点击图钉 | 点击星标 |

快捷键可在 **设置 → 通用** 中修改。外观支持浅色、深色、跟随系统、四档字号及窗口不透明度。提醒可按来源与时间范围筛选，支持未读重复提醒、等待超时提醒和免打扰时段。

## 数据与兼容性

AgentShelf 每三秒检查一次本机记录，无需 API Key，不向服务器上传会话。未读、置顶和提醒配置独立于原客户端。首次启动前的历史回复不会触发提醒。

| 来源 | 默认读取位置 |
| --- | --- |
| Codex | `~/.codex/state_5.sqlite`、本地会话日志及历史索引 |
| GitHub Copilot | `~/.copilot/session-state/*/events.jsonl` |
| Claude Code | `~/.claude/projects/*/*.jsonl` |

仅支持可识别的本地记录。云端会话、编辑器独立存储及自定义目录可能不在读取范围内。任务状态由日志推断，同一对话在一次扫描间隔内完成多轮时仅保留最新状态。

应用配置保存在 macOS 的 `~/Library/Application Support/AgentShelf` 或 Windows 的 `%LOCALAPPDATA%\AgentShelf`。卸载前请关闭登录启动，退出应用后删除程序和配置目录。

[开发与构建](docs/DEVELOPMENT.md) · [问题反馈](https://github.com/P4D0/AgentShelf/issues)
