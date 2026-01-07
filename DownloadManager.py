import hashlib
import json
import os
import shutil
import threading
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import Event, Lock, Manager

import py7zr
import requests
from PySide6.QtCore import QObject, QTimer, Signal

import utils
from config import cfg


class State():
    WAITING = "waiting"          # 等待中
    DOWNLOADING = "downloading"  # 下载中
    PAUSED = "paused"            # 暂停
    VERIFYING = "verifying"      # 校验中
    SUCCESSED = "successed"      # 完成
    FAILED = "failed"            # 失败
    INSTALLED = "installed"      # 已安装到游戏文件夹
    WAIT_UPDATE = "wait_update"  # 等待更新


class DownloadManager(QObject):
    info_json_path = os.path.expanduser("~/AppData/Local/TSW Download Tools/Config/download_info.json").replace("\\", "/")
    server_file_link = "https://home.zhizi42.top:5556/file/"
    check_callback = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.executor = ProcessPoolExecutor()
        
    def init(self, dlc_list:list, queue):
        self.manager = Manager()
        self.update_progress_queue = queue
        self.update_download_info_queue = self.manager.Queue()
        self.update_download_info_timer = QTimer()
        self.update_download_info_timer.timeout.connect(self.on_update_download_info)
        self.update_download_info_timer.start(100)
        
        if os.path.exists(self.info_json_path):
            try:
                with open(self.info_json_path, encoding="utf-8") as file:
                    self.download_info = json.load(file)
            except:
                self.download_info = {}
        else:
            self.download_info = {}
        self.download_stop_flag_dict = {}
        self.download_lock_dict = {}
        self.future_dict = {}
        
        #根据下载信息更新进度，并启动所有没完成的下载
        for file_name in self.download_info:
            self.check_callback.emit(file_name)
            s = ""
            match self.download_info[file_name]["state"]:
                case State.WAITING | State.DOWNLOADING | State.VERIFYING | State.SUCCESSED:
                    s = "等待中"
                    self.start_download(file_name)
                case State.PAUSED:
                    s = "已暂停"
                case State.FAILED:
                    s = "下载失败，请重新下载"
                case State.INSTALLED:
                    s = "已安装"
                    for dlc in dlc_list:
                        if dlc["path"] == file_name:
                            if dlc["hash"] != self.download_info[file_name]["hash"]:
                                self.download_info[file_name]["state"] = State.WAIT_UPDATE
                                self.save_download_info()
                                s = "等待更新"
                                break
            self.update_progress_queue.put({"name": file_name, "progress": s})
    
    def on_update_download_info(self):
        try:
            while not self.update_download_info_queue.empty():
                msg = self.update_download_info_queue.get()
                match msg.get("action"):
                    case "state":
                        self.download_info[msg["name"]]["state"] = msg["state"]
                self.save_download_info()
        except BrokenPipeError:
            return
    
    def save_download_info(self):
        with open(self.info_json_path, "w", encoding="utf-8") as file:
            json.dump(self.download_info, file)

    def start_download(self, file_name:str):
        self.download_stop_flag_dict[file_name] = self.manager.Event()
        self.download_lock_dict[file_name] = self.manager.Lock()
        file_info = {
            "name": file_name,
            "total_size": self.download_info[file_name]["total_size"],
            "hash": self.download_info[file_name]["hash"],
            "state": self.download_info[file_name]["state"],
            "type": self.download_info[file_name]["type"],
        }
        self.executor.submit(
            downloading, 
            file_info, 
            self.server_file_link,
            self.update_progress_queue,
            self.update_download_info_queue,
            self.download_stop_flag_dict[file_name],
            self.download_lock_dict[file_name],
        )
        

    def pause_download(self):
        for i in self.download_info:
            if self.download_info[i]["state"] not in (State.FAILED, State.INSTALLED, State.WAIT_UPDATE):
                self.stop_download(i)
                self.download_info[i]["state"] = State.PAUSED
        self.save_download_info()

    def stop_download(self, file_name:str):
        stop_flag = self.download_stop_flag_dict.get(file_name)
        if stop_flag:
            stop_flag.set()
    
    def add_downloads(self, download_dict:dict):
        for i in download_dict:
            if i not in self.download_info:#如果没有下载过
                self.download_info[i] = {
                    "total_size": download_dict[i]["size"], 
                    "hash": download_dict[i]["hash"], 
                    "type": download_dict[i]["type"],
                    "state":State.WAITING
                }
                self.start_download(i)
            elif (self.download_info[i]["hash"] != self.download_info[i]["hash"] or 
                self.download_info[i]["state"] == State.FAILED):#如果有更新或者之前下载失败
                threading.Thread(target=self.restart_download, args=(download_dict, i)).start()
            elif self.download_info[i]["state"] in (State.PAUSED, State.SUCCESSED):#如果下载成功了但还没安装
                self.start_download(i)
        
        download_info_1 = self.download_info.copy()
        for i in download_info_1:
            if i not in download_dict:#在本地下载列表里但不在新选择的列表里
                self.stop_download(i)
                threading.Thread(target=self.del_download_file, args=(i,)).start()
        
        self.save_download_info()
    
    def restart_download(self, download_dict:dict, i:str):
        self.stop_download(i)
        self.del_download_file(i)
        self.download_info[i] = {"total_size": download_dict[i]["size"], "hash":download_dict[i]["hash"], "state":State.WAITING}
        self.save_download_info()
        self.download_info[i]["type"] = download_dict[i]["type"]
        self.start_download(i)
    
    
    def del_download_file(self, file_name:str):
        match self.download_info[file_name].get("type"):
            case "main_body":#如果是游戏本体文件
                self.uninstall_main_body(file_name)
            case "runtime":
                self.uninstall_runtime(file_name)
            case "dlc":
                self.uninstall_dlc(file_name)
        
        self.update_progress_queue.put({"name": file_name, "progress": "已删除"})
        if file_name in self.download_info:
            self.download_info.pop(file_name)

    def uninstall_main_body(self, file_name):
        download_file_path = os.path.join(cfg.get(cfg.download_cache_path), file_name)#下载的文件位置
        game_file_path = os.path.join(cfg.get(cfg.game_path), cfg.get(cfg.game_main_dir_name))#游戏本体文件夹位置
        if self.download_lock_dict.get(file_name):#如果有文件同步锁
            with self.download_lock_dict[file_name]:#等待锁
                if os.path.exists(download_file_path):
                    os.remove(download_file_path)#删除下载的游戏本体
                if os.path.exists(game_file_path):
                    shutil.rmtree(game_file_path)#删除解压后的游戏本体文件夹
        else:
            if os.path.exists(download_file_path):
                os.remove(download_file_path)
            if os.path.exists(game_file_path):
                shutil.rmtree(game_file_path)

    def uninstall_dlc(self, file_name):
        download_file_path = os.path.join(cfg.get(cfg.download_cache_path), file_name)#下载的文件位置
        game_file_path = os.path.join(cfg.get(cfg.game_path), cfg.get(cfg.dlc_in_game_path), file_name)#安装后的dlc的位置
        if self.download_lock_dict.get(file_name):
            with self.download_lock_dict[file_name]:
                if os.path.exists(download_file_path):
                    os.remove(download_file_path)
                if os.path.exists(game_file_path):
                    os.remove(game_file_path)
        else:
            if os.path.exists(download_file_path):
                os.remove(download_file_path)
            if os.path.exists(game_file_path):
                os.remove(game_file_path)

    def uninstall_runtime(self, file_name):
        download_file_path = os.path.join(cfg.get(cfg.download_cache_path), file_name)#下载的文件位置
        runtime_extract_path = os.path.join(cfg.get(cfg.download_cache_path), file_name.split(".")[0])#运行库解压后的位置
        if self.download_lock_dict.get(file_name):#如果有文件同步锁
            with self.download_lock_dict[file_name]:#等待锁
                if os.path.exists(download_file_path):
                    os.remove(download_file_path)#删除下载的文件
                if os.path.exists(runtime_extract_path):
                    shutil.rmtree(runtime_extract_path)#删除解压后的运行库文件夹
        else:
            if os.path.exists(download_file_path):
                os.remove(download_file_path)
            if os.path.exists(runtime_extract_path):
                shutil.rmtree(runtime_extract_path)


def downloading(
    file_info:dict, 
    server_file_link:str, 
    update_progress_queue, 
    update_download_info_queue, 
    stop_flag, 
    lock
):
    if stop_flag.is_set():
        update_progress_queue.put({"name": file_info["name"], "progress": "已取消"})
        return
    
    if file_info["state"] == State.SUCCESSED:
        start_install(
            file_info["name"], 
            file_info["type"], 
            update_progress_queue, 
            update_download_info_queue
        )
        return
    
    with lock:
        download_cache_path = cfg.get(cfg.download_cache_path)
        if not os.path.exists(download_cache_path):
            update_progress_queue.put({"name": file_info["name"], "progress": "下载缓存文件夹不存在"})
            return
        total_size = file_info["total_size"]
        path = os.path.join(download_cache_path, file_info["name"])#获取下载文件本地路径
        if os.path.exists(path):
            now_size = os.path.getsize(path)#如果存在已下载的文件，读取文件大小
        else:
            now_size = 0
        
        if now_size >= total_size:#如果本地文件大小大于等于服务器文件大小就返回
            if verify_hash_succ(
                download_cache_path,
                file_info["name"],
                file_info["hash"],
                stop_flag,
                update_progress_queue,
                update_download_info_queue
            ):
                start_install(
                    file_info["name"], 
                    file_info["type"], 
                    update_progress_queue, 
                    update_download_info_queue
                )
            return
        
        update_download_info_queue.put({"action": "state", "name": file_info["name"], "state": State.DOWNLOADING})
        url = server_file_link + file_info["name"]#得到dlc文件url
        res = requests.head(url)#获取文件大小
        if res.status_code != 200:#请求不成功的话结束
            update_progress_queue.put({"name": file_info["name"], "progress": f"错误：请求状态码不为200：{res.status_code}"})
            update_download_info_queue.put({"action": "state", "name": file_info["name"], "state": State.FAILED})
            return
        total_size = int(res.headers.get('content-length', 0))#获取dlc文件大小
        headers = {'Range': f"bytes={now_size}-{total_size - 1}"}
        res = requests.get(url, headers=headers, stream=True)
        if res.status_code != 206:
            update_download_info_queue.put({"action": "state", "name": file_info["name"], "state": State.FAILED})
            update_progress_queue.put({"name": file_info["name"], "progress": f"错误：请求状态码不为206：{res.status_code}"})
            return
        with open(path, "ab") as file:
            try:
                now_3s_speed = 0#初始化最近三秒速度
                now_3s_speed_str = "0"
                last_progress = "0"#初始化上次更新的进度
                last_size = now_size#初始化上次更新的大小
                last_time = last_01s_time = last_1s_time = time.time()#初始化上次更新的0.1s和1s时间差
                speed_list = []#初始化最近三秒的速度
                remain_time_str = "未知"
                
                for chunk in res.iter_content(chunk_size=1024 * 16):
                    if stop_flag.is_set():
                        update_progress_queue.put({"name": file_info["name"], "progress": "已取消"})
                        return
                    if chunk:
                        update_progress = False
                        file.write(chunk)
                        file.flush()
                        now_size += len(chunk)#现在文件大小
                        now_time = time.time()#现在时间
                        
                        if now_time - last_time <= 0.2:
                            continue
                        last_time = now_time
                        
                        now_progress = str((now_size / total_size) * 100)
                        #进度保留一位小数
                        if "." in now_progress:
                            i, f = now_progress.split(".")
                            if len(f) > 1:
                                f = f[:1]
                            now_progress = f"{i}.{f}"
                        if now_time - last_1s_time >= 1:#时间差大于1s
                            now_speed = (now_size - last_size) / (now_time - last_1s_time)#这1s的速度
                            speed_list.append(now_speed)
                            last_1s_time = now_time
                            last_size = now_size
                            while len(speed_list) >= 3:
                                speed_list.pop(0)
                            if speed_list:
                                now_3s_speed = sum(speed_list) / len(speed_list)
                                now_3s_speed_str = utils.format_size(now_3s_speed)
                                remain_second = int((total_size - now_size) / now_3s_speed)
                                remain_time_str = utils.format_time(remain_second)
                                update_progress = True
                        if last_progress != now_progress:
                            update_progress = True
                            last_progress = now_progress
                        if update_progress and now_time - last_01s_time > 0.2:
                            #如果时间差大于1s或者进度有变化且离上次更新时间超过0.1s
                            last_01s_time = now_time
                            update_progress_queue.put({"name": file_info["name"], "progress": f"下载中|{now_progress}%|{now_3s_speed_str}/s|剩余 {remain_time_str}"})
                    if stop_flag.is_set():
                        update_progress_queue.put({"name": file_info["name"], "progress": "已取消"})
                        return
            except:
                traceback.print_exc()
                return
        if verify_hash_succ(
            download_cache_path,
            file_info["name"],
            file_info["hash"],
            stop_flag, 
            update_progress_queue, 
            update_download_info_queue
        ):
            start_install(
                file_info["name"], 
                file_info["type"], 
                update_progress_queue, 
                update_download_info_queue
            )
            return


def verify_hash_succ(
    dir_path:str, 
    file_name:str, 
    hash:str, 
    stop_flag, 
    update_progress_queue, 
    update_download_info_queue
) -> bool:
    update_download_info_queue.put({"action": "state", "name": file_name, "state": State.VERIFYING})
    update_progress_queue.put({"name": file_name, "progress": "开始校验"})
    path = os.path.join(dir_path, file_name)
    if not os.path.exists(path):
        pass
    total_size = os.path.getsize(path)
    with open(path, "rb") as file:
        sha1 = hashlib.sha1()
        last_progress = "0"
        last_time = time.time()
        while chunk := file.read(1024 * 64):
            if stop_flag.is_set():
                update_progress_queue.put({"name": file_name, "progress": "已取消"})
                return
            sha1.update(chunk)
            now_progress = str((file.tell() / total_size) * 100)
            if "." in now_progress:
                i, f = now_progress.split(".")
                if len(f) > 1:
                    f = f[:1]
                now_progress = f"{i}.{f}"
            now_time = time.time()
            if (last_progress != now_progress) and (now_time - last_time > 0.1):
                update_progress_queue.put({"name": file_name, "progress": f"校验中|{now_progress}%"})
                last_progress = now_progress
                last_time = now_time
        file_hash = sha1.hexdigest()
    if file_hash == hash:
        update_download_info_queue.put({"action": "state", "name": file_name, "state": State.SUCCESSED})
        update_progress_queue.put({"name": file_name, "progress": "校验成功"})
        return True
    else:
        update_download_info_queue.put({"action": "state", "name": file_name, "state": State.FAILED})
        update_progress_queue.put({"name": file_name, "progress": "校验失败，请重新下载"})
        return False

def start_install(file_name:str, type:str, update_progress_queue, update_download_info_queue):
    match type:
        case "main_body":
            installing_main_body(file_name, update_progress_queue, update_download_info_queue)
        case "runtime":
            installing_runtime(file_name, update_progress_queue, update_download_info_queue)
        case "dlc":
            installing_dlc(file_name, update_progress_queue, update_download_info_queue)

def installing_main_body(game_main_body_name:str, update_progress_queue, update_download_info_queue):
    download_cache_path = cfg.get(cfg.download_cache_path)
    game_main_body_path = os.path.join(download_cache_path, game_main_body_name)
    if os.path.exists(game_main_body_path):
        try:
            update_progress_queue.put({"name": game_main_body_name, "progress": "安装中（根据电脑配需3-15分钟）"})
            with py7zr.SevenZipFile(game_main_body_path) as zip_file:
                zip_file.extractall(cfg.get(cfg.game_path))
            os.remove(game_main_body_path)
            update_download_info_queue.put({"action": "state", "name": game_main_body_name, "state": State.INSTALLED})
            update_progress_queue.put({"name": game_main_body_name, "progress": "安装成功", "create_shortcut": True})
            return
        except py7zr.exceptions.UnsupportedCompressionMethodError:
            update_download_info_queue.put({"action": "state", "name": game_main_body_name, "state": State.FAILED})
            update_progress_queue.put({"name": game_main_body_name, "progress": "安装失败：不支持的压缩包格式"})
        except:
            traceback.print_exc()
            update_download_info_queue.put({"action": "state", "name": game_main_body_name, "state": State.FAILED})
            update_progress_queue.put({"name": game_main_body_name, "progress": "安装失败：未知错误"})
    else:
        update_download_info_queue.put({"action": "state", "name": game_main_body_name, "state": State.FAILED})
        update_progress_queue.put({"name": game_main_body_name, "progress": "安装失败：下载文件不存在"})

def installing_runtime(runtime_file_name:str, update_progress_queue, update_download_info_queue):
    download_cache_path = cfg.get(cfg.download_cache_path)
    runtime_file_path = os.path.join(download_cache_path, runtime_file_name)
    runtime_extract_path = os.path.join(
        download_cache_path,
        runtime_file_name.split(".")[0]
    )
    if os.path.exists(runtime_file_path):
        try:
            update_progress_queue.put({"name": runtime_file_name, "progress": "安装中（根据电脑配需1-5分钟）"})
            with py7zr.SevenZipFile(runtime_file_path) as zip_file:
                zip_file.extractall(runtime_extract_path)
            result = utils.run_bat(f"{runtime_extract_path}\install.bat")
            if result == 0:
                os.remove(runtime_file_path)
                shutil.rmtree(runtime_extract_path)
                update_download_info_queue.put({"action": "state", "name": runtime_file_name, "state": State.INSTALLED})
                update_progress_queue.put({"name": runtime_file_name, "progress": "安装成功"})
            else:
                os.remove(runtime_file_path)
                shutil.rmtree(runtime_extract_path)
                update_download_info_queue.put({"action": "state", "name": runtime_file_name, "state": State.FAILED})
                update_progress_queue.put({"name": runtime_file_name, "progress": f"安装运行库失败，错误代码：{result}"})
            return
        except py7zr.exceptions.UnsupportedCompressionMethodError:
            update_download_info_queue.put({"action": "state", "name": runtime_file_name, "state": State.FAILED})
            update_progress_queue.put({"name": runtime_file_name, "progress": "安装失败：不支持的压缩包格式"})
        except:
            traceback.print_exc()
            update_download_info_queue.put({"action": "state", "name": runtime_file_name, "state": State.FAILED})
            update_progress_queue.put({"name": runtime_file_name, "progress": "安装失败：未知错误"})
    else:
        update_download_info_queue.put({"action": "state", "name": runtime_file_name, "state": State.FAILED})
        update_progress_queue.put({"name": runtime_file_name, "progress": "安装失败：下载文件不存在"})

def installing_dlc(dlc_file_name:str, update_progress_queue, update_download_info_queue):
    real_this_dlc_path = os.path.join(cfg.get(cfg.download_cache_path), dlc_file_name)#下载的dlc位置
    real_game_dlc_path = os.path.join(cfg.get(cfg.game_path), cfg.get(cfg.dlc_in_game_path))#游戏的dlc文件夹
    if os.path.exists(real_this_dlc_path):
        #如果下载的dlc和游戏dlc文件夹都存在
        if os.path.exists(real_game_dlc_path):
            update_progress_queue.put({"name": dlc_file_name, "progress": "安装中（根据电脑配需1-100秒钟）"})
            game_dlc_file_path = os.path.join(real_game_dlc_path, dlc_file_name)
            #如果dlc文件已存在就删除
            if os.path.exists(game_dlc_file_path):
                os.remove(game_dlc_file_path)
            shutil.move(real_this_dlc_path, real_game_dlc_path)#移动dlc文件到游戏
            update_download_info_queue.put({"action": "state", "name": dlc_file_name, "state": State.INSTALLED})
            update_progress_queue.put({"name": dlc_file_name, "progress": "安装成功"})
        else:
            update_progress_queue.put({"name": dlc_file_name, "progress": "等待游戏安装后继续安装"})
    else:
        update_download_info_queue.put({"action": "state", "name": dlc_file_name, "state": State.FAILED})
        update_progress_queue.put({"name": dlc_file_name, "progress": "安装失败：下载文件不存在"})