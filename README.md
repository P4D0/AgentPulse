# AgentShelf

面向 macOS 和 Windows 的本地 AI 对话浮窗。集中显示 Codex、GitHub Copilot 和 Claude Code 的任务状态，在回复完成时提醒，并提供原会话入口或只读预览。

## 下载

[0.4.0 预览版](https://github.com/P4D0/AgentShelf/releases/tag/v0.4.0-preview.1) 新增 Gemini 和 DeepSeek 独立窗口监听，以及 VS Code 跨分栏复用。下表保留稳定版下载。

| 系统 | 最新稳定版 | 启动方式 |
| --- | --- | --- |
| macOS 15 及以上 · Apple 芯片 | [下载 macOS ZIP](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf-macOS-arm64.zip) | 解压后将 AgentShelf.app 拖入「应用程序」，双击启动 |
| Windows 10 / 11 · x64 | [下载 Windows EXE](https://github.com/P4D0/AgentShelf/releases/latest/download/AgentShelf.exe) | 双击 AgentShelf.exe 启动 |
| VS Code 1.95+ · 可选扩展 | [下载 AgentShelf Editor VSIX](https://github.com/P4D0/AgentShelf/releases/latest/download/agentshelf-editor.vsix) | 在 VS Code 的扩展视图中选择「… → 从 VSIX 安装」 |

桌面应用内置运行环境，无需安装 Python 或 Git。仅在需要从浮窗跳转到 VS Code 标签页时安装 VSIX。更新前请从「设置 → 通用 → 退出应用」或 macOS 菜单栏退出旧版本。校验值及版本说明见 [Releases](https://github.com/P4D0/AgentShelf/releases/latest)。

macOS 版本尚未经过 Apple 公证，Windows 版本尚未使用发布者证书签名。系统可能在首次启动时提示安全警告。Intel Mac 暂无预编译版本。

## 界面

<p align="center">
  <img src="docs/inbox.png" width="46%" alt="对话列表，按来源、项目和状态查看任务">
  <img src="docs/settings.png" width="46%" alt="新回复、重复提醒、超时提醒及免打扰设置">
</p>

### 新回复卡片

主窗口收起或隐藏时，浮窗只展示新回复。最新卡片位于顶部，超出屏幕时可滚动。关闭卡片保留未读状态。

<p align="center"><img src="docs/replies.png" width="352" alt="两条来自不同智能体的新回复"></p>

- **设置 → 对话 → 新回复滑出时长** 支持关闭、3 秒、5 秒、10 秒或永久。选中「永久」后，卡片不会因超时消失。
- **设置 → 提醒** 支持全部叠放、仅最新一条或仅显示计数。共享屏幕时可选择计数模式或启用免打扰。

## 会话跳转

| 本地来源 | 点击后的行为 |
| --- | --- |
| Codex · VS Code | 在当前 VS Code 窗口的编辑器组中打开会话标签页，已打开的标签页会被复用 |
| Codex · Desktop | 通过桌面客户端打开对应会话 |
| GitHub Copilot | 在只读窗口查看本地消息 |
| Claude Code | 在只读窗口查看本地消息 |

### Gemini 与 DeepSeek 桌面端（预览版）

在 **设置 → 对话 → 读取桌面应用窗口** 选择 Gemini、DeepSeek 或两者。此功能默认关闭。macOS 需在「系统设置 → 隐私与安全性 → 辅助功能」中允许 AgentShelf。Windows 使用 UI Automation。将「智能体来源」设为「全部」或对应应用即可查看。

- 仅跟踪所选独立应用已打开的窗口。点击条目会尝试聚焦原窗口。关闭窗口后条目移除，不导入未打开的历史会话。
- 通过窗口标题、停止生成按钮、回复文本及复制控件推断状态。首次读取不提醒。应用不提供可访问文本、窗口标题变化、切换会话或界面语言不匹配时，可能出现预览缺失、漏报或误报。
- 目前仅以模拟窗口验证。未验证真实客户端及其全部版本。网页版、浏览器安装的应用及通过其他工具调用的同名模型不在此适配范围内。

### 在当前 VS Code 窗口打开

1. 在 VS Code 中启用 OpenAI Codex 扩展，确认能正常查看本地会话。
2. 下载 [AgentShelf Editor](https://github.com/P4D0/AgentShelf/releases/latest/download/agentshelf-editor.vsix)，在扩展视图的「…」菜单中选择「从 VSIX 安装」，选中下载的文件。
3. 保持工作区打开，点击浮窗中标有「Codex · VS Code」的对话。预览版配套扩展 0.2.0 会先查找当前窗口所有分栏，优先切回已有标签页。仅在未找到匹配会话时，才在当前分栏新建标签页。更新扩展后请重新加载 VS Code 窗口。

浮窗根据最近一次明确记录的客户端及本地索引选择入口。记录缺失或过期时，按住 **Shift** 点击可切换目标。跳转到 VS Code 时，仅向本机扩展传递会话 ID。收到标签页匹配确认后才标为已读。若扩展未启用，浮窗保留未读状态，不自动启动 Codex 桌面端。

## 对话状态

Codex 的「已完成」表示本轮模型回复结束，不对交付结果作出判断。收到 `task_complete` 事件后，新消息先进入「新回复」。在浮窗中打开或标为已读后，状态变为「已完成」。直接在原客户端阅读不改变浮窗的未读状态。

## 常用操作

| 操作 | macOS | Windows |
| --- | --- | --- |
| 展开或隐藏主窗口 | ⌥ ⌘ C | Ctrl + Alt + C |
| 切换 Codex 打开方式 | Shift + 点击 | Shift + 点击 |
| 移动与调整尺寸 | 拖动标题栏、边框或右下角 | 拖动标题栏、边框或右下角 |
| 置顶或取消置顶 | 点击图钉 | 点击星标 |

**设置 → 通用** 提供关闭按钮显隐及关闭行为选项。默认点击 × 后收至 macOS 菜单栏或 Windows 托盘，仍可接收新回复。点击菜单栏或托盘图标即可恢复。选择「直接退出」后，点击 × 将停止监听。隐藏 × 后仍可在通用设置里退出应用。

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
