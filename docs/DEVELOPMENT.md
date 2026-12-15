# 开发与构建

推荐使用 Python 3.12。以下命令在项目根目录运行。

## macOS

源代码模式使用 AppKit 与 PyObjC。安装脚本在用户目录创建独立环境及应用入口。

```sh
bash install-mac.sh
```

在 Apple 芯片 Mac 上构建独立应用需要系统签名工具。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install pyinstaller==6.16.0 pyobjc-framework-Cocoa==11.1 pyobjc-framework-ApplicationServices==11.1
bash build-mac.sh
```

## Windows

使用包含 Tk 的 Python 发行版。

```powershell
py -m pip install uiautomation==2.0.29 psutil==7.1.3
py windows.py
py -m pip install pyinstaller==6.16.0
py -m PyInstaller --onefile --collect-all uiautomation --windowed --name AgentShelf windows.py
```

## 测试

```sh
python -m unittest discover -s tests
python tests/smoke.py
node tests/editor.js
```

第二项需要图形桌面，使用临时目录及合成会话测试 Tk 界面。构建流程见 [GitHub Actions](../.github/workflows/windows.yml)。

## VS Code 编辑器扩展

在项目根目录运行 `python3 vscode/build.py`（Windows 使用 `py vscode/build.py`），在 VS Code 扩展菜单中选择「从 VSIX 安装」，选中 `dist/agentshelf-editor.vsix`。同时启用 OpenAI Codex 扩展。无需重建主应用。

扩展使用本机配置目录下的 `editor` 子目录接收 UUID，调用 VS Code 的 `vscode.openWith` 打开 Codex 自定义编辑器。仅当活动标签页类型与会话 ID 都匹配时返回成功。卸载可在 VS Code 扩展页搜索 `agentshelf.agentshelf-editor`。
