import json
import random
import time

import bs4
import selenium.webdriver
import selenium.webdriver.common
import selenium.webdriver.common.by
import selenium.webdriver.support
import selenium.webdriver.support.expected_conditions
import selenium.webdriver.support.ui
import undetected_chromedriver as uc

def get_depot_name(depot_id: int):
    time.sleep(random.uniform(2,8))
    driver.get(f"https://steamdb.info/app/{depot_id}/")
    try:
        selenium.webdriver.support.ui.WebDriverWait(driver, 256).until(
            selenium.webdriver.support.expected_conditions.presence_of_element_located(
                (selenium.webdriver.common.by.By.CLASS_NAME, "pagehead-title")
            )
        )
    except:
        driver.refresh()
        selenium.webdriver.support.ui.WebDriverWait(driver, 256).until(
            selenium.webdriver.support.expected_conditions.presence_of_element_located(
                (selenium.webdriver.common.by.By.CLASS_NAME, "pagehead-title")
            )
        )
    
    soup = bs4.BeautifulSoup(driver.page_source, "lxml")
    name_localized = soup.find("td", "span3", string="name_localized")
    if not name_localized:
        print("None")
        return None
    result = {}
    try:
        for i in name_localized.find_next_sibling().table.tbody.find_all("tr"):
            country = i.td.text
            country_name = i.td.find_next_sibling().text
            result[country] = country_name
        if result:
            print("Success")
            return result
        else:
            print("None")
            return
    except:
        return

with open("./tsw6_dlc_list.json", encoding="utf-8") as file:
    data_list = json.load(file)

driver = uc.Chrome(driver_executable_path="C:/Program Files/chromedriver.exe")
new_data_list = []
i = 0
for data in data_list:
    id = data["id"]
    print(i)
    i += 1
    name_dict = get_depot_name(id)
    if name_dict:
        for j in name_dict:
            data[j] = name_dict[j]
    new_data_list.append(data)

driver.quit()
json.dump(new_data_list, open("./tsw6_dlc_list_has_local_name.json", "w"))