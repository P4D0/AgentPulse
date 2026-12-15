import os
import sys

from sources import NAMES

PROJECT_URL = "https://github.com/P4D0/AgentPulse"
PROJECT_LABEL = "GitHub  ·  P4D0/AgentPulse  ↗"


def open_project():
    try:
        if sys.platform == "darwin":
            import AppKit as A

            return A.NSWorkspace.sharedWorkspace().openURL_(
                A.NSURL.URLWithString_(PROJECT_URL)
            )
        os.startfile(PROJECT_URL)
        return True
    except OSError:
        return False


options = [
    (
        "open_preference",
        0,
        (0, 1, 2),
        "打开偏好",
        ("根据对话", "统一 VS Code", "统一本地应用"),
    ),
    ("show_close", 1, (1, 0), "展开时显示关闭按钮", ("显示", "隐藏")),
    ("close_action", 0, (0, 1), "点击关闭后", ("最小化到托盘", "直接退出")),
    (
        "cards",
        0,
        (0, 1, 2),
        "收起或隐藏时的新回复",
        ("全部叠放", "仅最新一条", "仅显示计数"),
    ),
    (
        "font",
        14,
        (12, 14, 16, 18),
        "对话字号",
        ("小 12", "标准 14", "大 16", "特大 18"),
    ),
    ("provider", 0, tuple(range(len(NAMES))), "智能体来源", NAMES),
    (
        "desktop",
        0,
        (0, 1, 2, 3),
        "读取桌面应用窗口 · 实验性",
        ("关闭", "Gemini", "DeepSeek", "两者"),
    ),
    ("theme", 0, (1, 0, 2), "外观", ("白天", "黑夜", "跟随系统")),
    ("preview", 1, (1, 0), "回复预览", ("显示一行", "隐藏")),
    ("hide", 1, (0, 1, 3, 5), "贴边后自动隐藏", ("关闭", "1 秒", "3 秒", "5 秒")),
    (
        "notify",
        5,
        (0, 3, 5, 10, -1),
        "新回复滑出时长",
        ("关闭", "3 秒", "5 秒", "10 秒", "永久"),
    ),
]
options.extend(
    [
        (
            "opacity",
            100,
            (100, 90, 80, 70),
            "窗口不透明度",
            ("100%", "90%", "80%", "70%"),
        ),
        ("scope", 0, (0, 1, 2), "显示与提醒范围", ("全部", "最近 7 天", "仅置顶")),
        (
            "repeat",
            0,
            (0, 5, 10, 30),
            "未读时重复提醒",
            ("关闭", "每 5 分", "每 10 分", "每 30 分"),
        ),
        (
            "timeout",
            0,
            (0, 5, 15, 30),
            "等待超时提醒 · 每轮一次",
            ("关闭", "5 分钟", "15 分钟", "30 分钟"),
        ),
        ("sound", 0, (0, 1, 2, 3), "提示音", ("关闭", "轻响", "水滴", "清脆")),
        (
            "quiet",
            0,
            (0, 1, 2, 3),
            "免打扰时段",
            ("关闭", "全天", "22–08 时", "12–14 时"),
        ),
        ("login", 0, (0, 1), "登录后自动启动", ("关闭", "开启")),
        (
            "key",
            1,
            (0, 1, 2, 3),
            "全局快捷键 · 展开 / 隐藏",
            ("关闭", "⌥⌘C", "⌥⌘F", "⌥⌘空格"),
        ),
    ]
)
pages = [
    ("外观", ("theme", "opacity", "preview", "font", "hide")),
    ("对话", ("open_preference", "scope", "notify", "desktop", "provider")),
    ("提醒", ("cards", "repeat", "timeout", "sound", "quiet")),
    ("通用", ("show_close", "close_action", "login", "key")),
]
definitions = {opt[0]: opt for opt in options}
