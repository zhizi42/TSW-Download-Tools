import json
import os
import random
import time

import bs4
import requests

with open("./tsw6_dlc_list.json", encoding="utf-8") as file:
    data = json.load(file)

j = 0
for i in data:
    j += 1
    id = i["id"]
    print(f"{j}, id:{id}")
    if os.path.exists(f"./tsw6_server_file/imgs/{id}.jpg"):
        print("continued")
        continue
    time.sleep(random.uniform(3, 8))
    res = requests.get(f"https://store.steampowered.com/app/{id}", verify=False)
    with open("./html.html", "w", encoding="utf-8") as file:
        file.write(res.text)
    soup = bs4.BeautifulSoup(res.text, "lxml")
    result = soup.find("img", "game_header_image_full")
    if result:
        print(result["src"])
        res = requests.get(result["src"], verify=False)
        with open(f"./tsw6_server_file/imgs/{id}.jpg", "wb") as file:
            file.write(res.content)
        print("Success")
    else:
        print("None")
