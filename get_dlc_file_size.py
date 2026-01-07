import json
import os
import hashlib

with open("./tsw6_dlc_list_has_local_name.json", encoding="utf-8") as file:
    dlc_list = json.load(file)

game_dlc_path = "D:\\Games\\steamapps\\common\\Train Sim World 6\\WindowsNoEditor\\TS2Prototype\\Content\\DLC\\"
no_info_dlc_list = os.listdir(game_dlc_path)

for i in dlc_list:
    if not i["path"]:
        continue
    if i["path"] in no_info_dlc_list:
        no_info_dlc_list.remove(i["path"])

for i in no_info_dlc_list:
    unknown_dlc_name = i.replace("TS2Prototype-WindowsNoEditor-", "")[:-4]
    dlc_list.append({"id": "unknown", "name": f"{unknown_dlc_name}(Unknown DLC)", "path":i})

new_dlc_list = []
for i, dlc in enumerate(dlc_list):
    print(f"{i}/{len(dlc_list)}")
    if not dlc["path"]:
        print(f"{dlc["id"]} not have path")
        continue
    path = f"{game_dlc_path}{dlc['path']}"
    if os.path.exists(path):
        file_size = os.path.getsize(path)
        dlc["size"] = file_size
        with open(path, "rb") as file:
            sha1 = hashlib.sha1()
            while chunk := file.read(1024 * 64):
                sha1.update(chunk)
            hash = sha1.hexdigest()
        dlc["hash"] = hash
        new_dlc_list.append(dlc)
        print(f"{dlc['path']} calc succ")
    else:
        print(f"dont exists path:{path}")

with open("./tsw6_dlc_list_has_size_and_name.json", "w", encoding="utf-8") as file:
    json.dump(new_dlc_list, file)