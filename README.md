# AgentShelf

在 macOS 和 Windows 桌面集中查看本机智能体对话。切去做别的事时，浮窗会把刚完成的回复单独显示出来。无需 API Key，不上传会话。

## 运行

使用 Python 3.12 或更新版本。先下载本项目并解压，或运行以下命令。

```sh
git clone https://github.com/P4D0/AgentShelf.git
cd AgentShelf
```

**macOS 15 及以上**　运行 `bash install-mac.sh`。脚本在用户目录安装 PyObjC 和应用，之后双击 `~/Applications/AgentShelf.app`。更新前先退出旧进程。默认快捷键为 ⌥⌘C。

**Windows 10 / 11**　使用带 Tk 的 Python，运行 `py windows.py`，无需第三方运行库。也可以在 [Windows 构建记录](https://github.com/P4D0/AgentShelf/actions/workflows/windows.yml) 中打开成功的任务，在 Artifacts 下载 AgentShelf-Windows，解压运行。构建产物未签名。默认快捷键为 Ctrl+Alt+C。

## 用法

- 拖动标题栏移动，拖动边框和右下角调节大小。点图钉置顶。搜索框支持标题、项目和智能体名称。
- 收起后浮窗吸附到屏幕边缘。鼠标移入提示条恢复迷你窗，点斜箭头展开。全局快捷键可隐藏或显示面板。
- **设置 → 提醒 → 收起或隐藏时的新回复** 可选全部叠放、仅最新一条、仅显示计数。默认叠放，卡片超出屏幕时可滚动。悬停暂停消失，关闭卡片保留未读。关闭滑出时长或启用免打扰可以阻止弹出。共享屏幕前请注意，隐藏主窗仍可能弹出卡片。
- 外观可调主题、字号、不透明度和一行预览。对话设置可筛选来源、时间和置顶范围。可设置未读重复提醒、等待超时、声音和登录启动。

## 读取范围

| 来源 | 默认位置 | 点击行为 |
| --- | --- | --- |
| Codex | `~/.codex/state_5.sqlite`、本机 rollout 和可用的历史索引 | 调用 codex://threads/，需本机客户端注册链接 |
| Copilot | `~/.copilot/session-state/*/events.jsonl` | 打开本地只读文本 |
| Claude Code | `~/.claude/projects/*/*.jsonl` | 打开本地只读文本 |

每三秒扫描一次。只处理能够识别的本地格式，云端、其他编辑器的独立存储、非默认路径或新版格式可能不显示。Claude Code 解析使用合成样例测试。进度和完成状态由日志推断，工具调用期间可能延迟。轮询间隔内同一对话完成多轮只取最新状态。首次启动不追溯历史未读，已读和置顶只在浮窗内生效。Windows 主要按主显示器工作区定位。

运行数据位于 macOS 的 `~/Library/Application Support/AgentShelf` 或 Windows 的 `%LOCALAPPDATA%\\AgentShelf`。保存偏好、尺寸和会话标识，不另存会话正文。卸载前关闭登录启动，再退出并删除应用和运行数据目录。

## 开发

```sh
python -m unittest discover -s tests
python tests/smoke.py
```

第二个命令需要图形桌面和 Tk。Windows 打包步骤见 `.github/workflows/windows.yml`。
