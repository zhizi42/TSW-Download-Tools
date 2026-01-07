import os
import subprocess

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget
from qfluentwidgets import InfoBar, InfoBarPosition
from win32com.client import Dispatch

from config import cfg


def format_size(size_bytes:int) -> str:
    for unit in ['B', 'KiB', 'MiB', 'GiB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f}{unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f}TiB"

def format_time(time_second:int) -> str:
    if time_second < 60:
        return f"{time_second}秒"
    elif time_second < 3600:
        return f"{time_second // 60}分钟{time_second % 60}秒"
    else:
        return f"{time_second // 3600}小时{(time_second % 3600) // 60}分钟"

def create_game_shortcut(widget:QWidget) -> bool:
    game_exe_path = os.path.join(cfg.get(cfg.game_path), cfg.get(cfg.exe_in_game_path))
    if not os.path.exists(game_exe_path):
        InfoBar.warning(
            "创建快捷方式失败",
            "创建游戏桌面快捷方式失败，请检查游戏是否安装完成和游戏目录是否正确",
            Qt.Vertical,
            True,
            2333,
            InfoBarPosition.TOP,
            widget
        ).show()
        return
    
    # 获取桌面路径
    desktop = os.path.expanduser("~/Desktop/").replace("\\", "/")
    shortcut_path = os.path.join(desktop, f"Train Sim World 6.lnk")
    shell = Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(shortcut_path)
    shortcut.Targetpath = game_exe_path
    shortcut.WorkingDirectory = os.path.dirname(game_exe_path)
    shortcut.save()
    
    InfoBar.success(
        "创建快捷方式成功",
        "创建游戏桌面快捷方式成功",
        Qt.Horizontal,
        True,
        2333,
        InfoBarPosition.TOP,
        widget
    ).show()


def run_bat(bat_path) -> int:
    return subprocess.run(bat_path, shell=True).returncode