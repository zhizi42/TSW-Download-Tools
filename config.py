import ctypes
import os
import shutil
import threading

from qfluentwidgets import ConfigItem, QConfig, qconfig, OptionsConfigItem, OptionsValidator


def set_download_path_largest_drive():
    drives_size = {}
    drives_letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    drive_mask = ctypes.windll.kernel32.GetLogicalDrives()  # 获取所有盘符的位掩码
    
    for letter in drives_letters:
        # 检查每个字母是否是有效的驱动器
        if drive_mask & 1:  # 检查当前位是否为 1
            drives_size[letter] = shutil.disk_usage(f"{letter}:\\")[2]
        drive_mask >>= 1  # 将掩码右移，检查下一个盘符
    
    max_free_size = -1
    for letter in drives_size:
        if drives_size[letter] > max_free_size:
            max_free_size = drives_size[letter]
            largest_letter = letter
    
    cfg.set(cfg.game_path, f"{largest_letter}:/")


class Config(QConfig):
    
    download_cache_path = ConfigItem("storage", "download_cache_path", os.path.expanduser("~/Downloads/").replace("\\", "/"))
    game_path = ConfigItem("storage", "game_path", None)
    first_run = ConfigItem("settings", "first_run", True)
    shortcut = OptionsConfigItem("storage", "shortcut", "ask", OptionsValidator(["yes", "ask", "no"]))
    game_main_dir_name = ConfigItem("storage", "game_dir_name", "Train Sim World 6")
    dlc_in_game_path = ConfigItem("storage", "dlc_in_game_path", "Train Sim World 6\\WindowsNoEditor\\TS2Prototype\\Content\\DLC")
    exe_in_game_path = ConfigItem("storage", "exe_in_game_path", "Train Sim World 6\\WindowsNoEditor\\TrainSimWorld.exe")
    show_update = ConfigItem("settings", "show_update", True)


DATA_PATH = os.path.expanduser("~/AppData/Local/TSW Download Tools/").replace("\\", "/")

cfg = Config()
qconfig.load(os.path.join(DATA_PATH, "Config/config.json"), cfg)

if cfg.get(cfg.game_path) is None:
    threading.Thread(target=set_download_path_largest_drive).start()