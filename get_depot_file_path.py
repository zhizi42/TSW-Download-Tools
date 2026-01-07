import json
import random
import re
import time

import bs4
import selenium.webdriver
import selenium.webdriver.common
import selenium.webdriver.common.by
import selenium.webdriver.support
import selenium.webdriver.support.expected_conditions
import selenium.webdriver.support.ui
import undetected_chromedriver as uc


def get_depot_path(depot_id: int):
    time.sleep(random.uniform(2,8))
    driver.get(f"https://steamdb.info/depot/{depot_id}/")
    try:
        selenium.webdriver.support.ui.WebDriverWait(driver, 256).until(
            selenium.webdriver.support.expected_conditions.presence_of_element_located(
                (selenium.webdriver.common.by.By.CLASS_NAME, "d-flex")
            )
        )
    except:
        driver.refresh()
        selenium.webdriver.support.ui.WebDriverWait(driver, 256).until(
            selenium.webdriver.support.expected_conditions.presence_of_element_located(
                (selenium.webdriver.common.by.By.CLASS_NAME, "d-flex")
            )
        )
    result = re.search("WindowsNoEditor/TS2Prototype/Content/DLC/TS2Prototype.*\.pak", driver.page_source)
    if result:
        print("Success")
        return result.group().replace("WindowsNoEditor/TS2Prototype/Content/DLC/", "")
    else:
        print("None")
        return None

with open("./tsw6html.html", encoding="utf-8") as file_html:
    soup = bs4.BeautifulSoup(file_html.read(), "lxml")

with open("./tsw6_dlc_list.json", "r", encoding="utf-8") as file:
    now_dlc_list = json.load(file)

data_list = []

driver = uc.Chrome(driver_executable_path="C:/Program Files/chromedriver.exe")
configs = soup.find_all("td", "depot-config")
i = 0
for config in configs:
    a = config.find("a", "app")
    if a:
        if a.text.startswith("DLC"):
            span = config.find("span", "i muted")
            if "Unknown App" in span.text:
                print(span.text)
                continue
            id = a["data-appid"]
            c = False
            for j in now_dlc_list:
                if j["id"] == id:
                    print(f"{id} already has path, continue.")
                    data_list.append(j)
                    c = True
                    break
            if c:continue
            name = config.find("span", "i muted").text
            print(i)
            path = get_depot_path(id)
            if path:
                data_dict = {"id": id, "name": name, "path": path}
                data_list.append(data_dict)
                i += 1

json.dump(data_list, open("./tsw6_dlc_list_update.json", "w"))