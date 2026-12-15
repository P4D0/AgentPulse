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
python3 -m pip install pyinstaller==6.16.0 pyobjc-framework-Cocoa==11.1
bash build-mac.sh
```

## Windows

使用包含 Tk 的 Python 发行版。

```powershell
py windows.py
py -m pip install pyinstaller==6.16.0
py -m PyInstaller --onefile --windowed --name AgentShelf windows.py
```

## 测试

```sh
python -m unittest discover -s tests
python tests/smoke.py
```

第二项需要图形桌面，使用临时目录及合成会话测试 Tk 界面。构建流程见 [GitHub Actions](../.github/workflows/windows.yml)。
