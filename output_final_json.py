import hashlib
import json
import os

with open("./tsw6_dlc_list_has_size_and_name.json") as file:
    dlc_list = json.load(file)

latest_version = 1
force_update = False
available = True
update_content = "初始版本"
update_link = ""

print("start")

game_main_file_path = "G:\\tsw6_server_file\\files\\TrainSimWorld6.7z"
game_main_file_size = os.path.getsize(game_main_file_path)
game_main_dir_name = "Train Sim World 6"
dlc_in_game_path = "Train Sim World 6\\WindowsNoEditor\\TS2Prototype\\Content\\DLC"
exe_in_game_path = "Train Sim World 6\\WindowsNoEditor\\TrainSimWorld.exe"

VC2022_file_path = "G:\\tsw6_server_file\\files\\VC2022.7z"
VC2022_file_size = os.path.getsize(VC2022_file_path)

DirectX_file_path = "G:\\tsw6_server_file\\files\\DirectX.7z"
DirectX_file_size = os.path.getsize(DirectX_file_path)

with open(game_main_file_path, "rb") as file:
    sha1 = hashlib.sha1()
    while chunk := file.read(1024 * 64):
        sha1.update(chunk)
    game_main_file_hash = sha1.hexdigest()

print("game main body hash succ")

with open(VC2022_file_path, "rb") as file:
    sha1 = hashlib.sha1()
    while chunk := file.read(1024 * 64):
        sha1.update(chunk)
    VC2022_file_hash = sha1.hexdigest()

with open(DirectX_file_path, "rb") as file:
    sha1 = hashlib.sha1()
    while chunk := file.read(1024 * 64):
        sha1.update(chunk)
    DirectX_file_hash = sha1.hexdigest()

print("runtime hash succ")

game_main_file_dict = {
    "id": "3656800",
    "name": "Train Sim World\u00ae 6",
    "schinese": "TSW6游戏本体",
    "path": "TrainSimWorld6.7z",
    "size": game_main_file_size,
    "hash": game_main_file_hash,
    "type": "main_body"
}
runtime_file_dict = [
    {
        "id": "unknown", 
        "name": "VC2022",
        "schinese": "VC2022运行库",
        "path": "VC2022.7z",
        "size": VC2022_file_size,
        "hash": VC2022_file_hash,
        "type": "runtime"
    },
    {
        "id": "unknown", 
        "name": "DirectX",
        "schinese": "DirectX运行库",
        "path": "DirectX.7z",
        "size": DirectX_file_size,
        "hash": DirectX_file_hash,
        "type": "runtime"
    }
]

output_json = {"latest_version": latest_version,
               "force_update": force_update,
               "available": available,
               "update_content": update_content,
               "update_link": update_link,
               "game_main_dir_name": game_main_dir_name,
               "dlc_in_game_path": dlc_in_game_path,
               "exe_in_game_path": exe_in_game_path,
               "dlc_list": [game_main_file_dict] + runtime_file_dict + dlc_list}

with open("G:\\tsw6_server_file\\tsw6_server_info.json", "w", encoding="utf-8") as file:
    json.dump(output_json, file)