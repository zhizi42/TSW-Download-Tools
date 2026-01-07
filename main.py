import sys
import time
import traceback
import webbrowser
from multiprocessing import Manager, active_children

import requests
from PySide6.QtCore import QObject, Qt, QThread, QTimer, Signal, Slot
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QTableWidgetItem, QWidget
from qfluentwidgets import (FluentIcon, InfoBar, InfoBarIcon, InfoBarPosition,
                            MessageBox, MSFluentWindow, NavigationItemPosition,
                            ToolButton)

import DownloadManager
import main_ui
import resources_rc
import settings_ui
import utils
from config import cfg


class MainWindow(MSFluentWindow):
    def __init__(self) -> None:
        super().__init__()
        
        self.setWindowTitle("Train Sim World 6 Download Tools")
        self.setWindowIcon(QIcon(":/icon.ico"))
        
        self.main_widget = MainWidget(self)
        self.settings_widget = settings_ui.SettingInterface(self)
        self.addSubInterface(self.main_widget, FluentIcon.DOWNLOAD, "下载")
        self.addSubInterface(self.settings_widget, FluentIcon.SETTING, "设置", position=NavigationItemPosition.BOTTOM)
    
    def closeEvent(self, e):
        self.main_widget.download_manager.executor.shutdown(wait=False, cancel_futures=True)
        self.main_widget.download_manager.pause_download()
        time.sleep(0.42)
        for i in active_children():
            i.kill()
        e.accept()

class QueueWorker(QObject):
    queueReady = Signal(object)
    dataReady = Signal(dict)

    def __init__(self):
        super().__init__()
        self.queue = None
        self.timer = None

    @Slot()
    def start(self):
        self.queue = Manager().Queue()

        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.read_queue)
        self.timer.start()
        
        self.queueReady.emit(self.queue)

    def read_queue(self):
        try:
            while not self.queue.empty():
                data = self.queue.get()
                self.dataReady.emit(data)
        except BrokenPipeError:
            return

class MainWidget(QWidget):
    old_checked_list = []
    
    def __init__(self, parent) -> None:
        super().__init__(parent)
        
        self.ui = main_ui.Ui_MainWidget()
        self.ui.setupUi(self)
        self.ui.ButtonSave.setIcon(FluentIcon.SAVE)
        self.ui.ButtonSave.clicked.connect(self.save_start_download)
        self.ui.ButtonRefresh.setIcon(FluentIcon.PAUSE)
        self.dlc_list = []
        
        self.thread = QThread()
        self.worker = QueueWorker()
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.start)
        self.worker.dataReady.connect(self.update_progress)
        self.worker.queueReady.connect(self.init_download_manager)
        self.thread.start()
        
        self.init_table()
    
    def init_table(self):
        self.ui.TableWidgetMain.setHorizontalHeaderLabels(["选择", "Depot ID", "DLC名字", "DLC中文名（大部分没有）", "文件名", "文件大小", "显示图片", "当前状态", "Steam商店链接"])
        self.ui.TableWidgetMain.setColumnWidth(0, 30)
        self.ui.TableWidgetMain.setColumnWidth(1, 80)
        self.ui.TableWidgetMain.setColumnWidth(2, 300)
        self.ui.TableWidgetMain.setColumnWidth(3, 200)
        self.ui.TableWidgetMain.setColumnWidth(4, 200)
        self.ui.TableWidgetMain.setColumnWidth(5, 80)
        self.ui.TableWidgetMain.setColumnWidth(6, 70)
        self.ui.TableWidgetMain.setColumnWidth(7, 250)
        self.ui.TableWidgetMain.setColumnWidth(8, 100)
        
        self.get_img_thread = None
        self.depot_img = None
        self.ui.ButtonRefresh.clicked.connect(self.pause_download)
        self.refresh_list()
    
    @Slot(list)
    def update_table(self, server_info:dict):
        now_version = 1
        
        try:
            available = server_info["available"]
            if not available:
                msg_box = MessageBox(
                    "应用由于不可抗力关闭",
                    "本应用由于不可抗力，已关闭使用。",
                    self
                )
                msg_box.cancelButton.hide()
                msg_box.buttonLayout.insertStretch(1)
                msg_box.exec()
                sys.exit()
            
            latest_version = server_info["latest_version"]
            if now_version != latest_version:
                force_update = server_info["force_update"]
                update_content = server_info["update_content"]
                update_link = server_info["update_link"]
                msg_box = MessageBox(
                    "有新版本啦，请前往更新",
                    f"有新版本啦~新版更新内容：{update_content}",
                    self
                )
                if force_update:
                    msg_box.yesButton.setText("前往更新")
                    msg_box.cancelButton.setText("退出应用")
                    if msg_box.exec():
                        webbrowser.open(update_link)
                    else:sys.exit()
                else:
                    if cfg.get(cfg.show_update):
                        msg_box.yesButton.setText("前往更新")
                        msg_box.cancelButton.setText("继续使用旧版")
                        if msg_box.exec():
                            webbrowser.open(update_link)
                
            self.dlc_list = server_info["dlc_list"]
            cfg.set(cfg.game_main_dir_name, server_info["game_main_dir_name"])
            cfg.set(cfg.dlc_in_game_path, server_info["dlc_in_game_path"])
            cfg.set(cfg.exe_in_game_path, server_info["exe_in_game_path"])
            
        except KeyError as e:
            msg_box = MessageBox(
                "解析服务器信息错误",
                "解析服务器信息错误，请检查软件更新和网络状态",
                self
            )
            msg_box.exec()
            sys.exit()
        if not self.dlc_list:
            try:
                self.info_bar.close()
            except:
                pass
            InfoBar.error(
                "获取信息失败，请检查网络",
                "获取服务器最新DLC列表失败，请检查网络连接后刷新",
                Qt.Horizontal,
                True,
                5556,
                InfoBarPosition.TOP,
                self
            ).show()
            return
        
        self.dlc_row_dict = {}
        
        self.ui.TableWidgetMain.setRowCount(len(self.dlc_list))
        for index, i in enumerate(self.dlc_list):
            self.dlc_row_dict[i["path"]] = index
            
            check_item = QTableWidgetItem()
            check_item.setCheckState(Qt.CheckState.Unchecked)
            self.ui.TableWidgetMain.setItem(index, 0, check_item)
            self.ui.TableWidgetMain.setItem(index, 1, QTableWidgetItem(i["id"]))
            self.ui.TableWidgetMain.setItem(index, 2, QTableWidgetItem(i["name"]))
            self.ui.TableWidgetMain.setItem(index, 3, QTableWidgetItem(i.get("schinese", "")))
            self.ui.TableWidgetMain.setItem(index, 4, QTableWidgetItem(i["path"]))
            self.ui.TableWidgetMain.setItem(index, 5, QTableWidgetItem(utils.format_size(i["size"])))
            show_img_button = ToolButton(FluentIcon.PHOTO)
            show_img_button.clicked.connect(lambda _, id=i["id"]:self.on_show_img(id))
            self.ui.TableWidgetMain.setCellWidget(index, 6, show_img_button)
            steam_link_button = ToolButton(FluentIcon.LINK)
            steam_link_button.clicked.connect(lambda _, id=i["id"]:self.on_click_steam_link(id))
            self.ui.TableWidgetMain.setCellWidget(index, 8, steam_link_button)
        
        self.ui.TableWidgetMain.itemClicked.connect(self.on_table_check_clicked)
        self.ui.CheckBoxAllCheck.clicked.connect(self.on_all_check_box_clicked)
        
        self.info_bar.close()
        InfoBar.success(
            "刷新成功",
            "刷新DLC列表成功",
            Qt.Horizontal,
            True,
            1234,
            InfoBarPosition.TOP,
            self
        ).show()
    
    def on_table_check_clicked(self, item:QTableWidgetItem):
        if item.column() == 0:
            download_list = []
            for i in range(self.ui.TableWidgetMain.rowCount()):
                #遍历每个checkbox获取已选项
                if self.ui.TableWidgetMain.item(i, 0).checkState() == Qt.CheckState.Checked:
                    download_list.append(i)
            size = 0
            if download_list:
                if len(download_list) == len(self.dlc_list):
                    self.ui.CheckBoxAllCheck.setCheckState(Qt.CheckState.Checked)
                else:
                    self.ui.CheckBoxAllCheck.setCheckState(Qt.CheckState.PartiallyChecked)
                for i in download_list:
                    size += self.dlc_list[i]["size"]
            else:
                self.ui.CheckBoxAllCheck.setCheckState(Qt.CheckState.Unchecked)
            formated_size = utils.format_size(size)
            self.ui.LabelNeedSize.setText(f"需要空间约：{formated_size}")
    
    def on_all_check_box_clicked(self):
        if self.ui.CheckBoxAllCheck.checkState() == Qt.CheckState.PartiallyChecked:
            self.ui.CheckBoxAllCheck.setCheckState(Qt.CheckState.Checked)
        check_state = self.ui.CheckBoxAllCheck.checkState()
        size = 0
        if check_state == Qt.CheckState.Checked:
            for i in range(self.ui.TableWidgetMain.rowCount()):
                self.ui.TableWidgetMain.item(i, 0).setCheckState(Qt.CheckState.Checked)
            for i in self.dlc_list:
                size += i["size"]
        elif check_state == Qt.CheckState.Unchecked:
            for i in range(self.ui.TableWidgetMain.rowCount()):
                self.ui.TableWidgetMain.item(i, 0).setCheckState(Qt.CheckState.Unchecked)
        formated_size = utils.format_size(size)
        self.ui.LabelNeedSize.setText(f"需要空间约：{formated_size}")
    
    @Slot(QPixmap)
    def update_depot_img(self, pixmap:QPixmap):
        if pixmap:
            self.depot_img = pixmap
            self.set_img(self.depot_img)
            self.ui.stackedWidget.setCurrentIndex(0)
        else:
            self.ui.IndeterminateProgressRing.stop()
            InfoBar.warning(
                "加载图片失败",
                "加载DLC图片失败，请检查网络，若网络正常，请联系开发者。",
                Qt.Horizontal,
                True,
                2333,
                InfoBarPosition.TOP,
                self
            ).show()
    
    def set_img(self, pixmap:QPixmap):
        result_size = self.ui.PixmapLabel.size()
        scaled_pixmap = pixmap.scaled(result_size, Qt.KeepAspectRatio)
        self.ui.PixmapLabel.setPixmap(scaled_pixmap)
    
    def on_show_img(self, depot_id:str):
        if depot_id.isdigit():
            self.ui.stackedWidget.setCurrentIndex(1)
            if self.get_img_thread:
                self.get_img_thread.terminate()
            self.get_img_thread = GetDLCImage(depot_id)
            self.get_img_thread.data_fetched.connect(self.update_depot_img)
            self.get_img_thread.start()
        else:
            InfoBar.info(
                "此DLC没有对应链接",
                "此DLC在数据库没有相关数据，故没有图片", 
                Qt.Horizontal, 
                True,
                5556,
                InfoBarPosition.TOP,
                self
            ).show()
    
    def on_click_steam_link(self, depot_id:str):
        if depot_id.isdigit():
            webbrowser.open(f"https://store.steampowered.com/app/{depot_id}/")
        else:
            InfoBar.info(
                "此DLC没有对应链接",
                "此DLC在数据库没有相关数据，故没有链接", 
                Qt.Horizontal, 
                True,
                5556,
                InfoBarPosition.TOP,
                self
            ).show()

    def refresh_list(self):
        self.info_bar = InfoBar.info(
            "加载DLC列表中",
            "加载DLC列表中，请耐心等待", 
            Qt.Horizontal, 
            True,
            5556,
            InfoBarPosition.TOP,
            self
        )
        self.info_bar.show()
        
        self.get_list_thread = GetServerInfo()
        self.get_list_thread.data_fetched.connect(self.update_table)
        self.get_list_thread.start()
    
    def save_start_download(self):
        download_dict = {}
        only_old_check = []
        for i in range(self.ui.TableWidgetMain.rowCount()):
            #遍历每个checkbox获取已选项
            if self.ui.TableWidgetMain.item(i, 0).checkState() == Qt.CheckState.Checked:
                j = {"size": self.dlc_list[i]["size"], "hash":self.dlc_list[i]["hash"]}
                j["type"] = self.dlc_list[i].get("type", "dlc")
                download_dict[self.dlc_list[i]["path"]] = j
        for i in self.old_checked_list:
            #如果旧的选择项不在新的选择项里
            if i not in download_dict:
                only_old_check.append(i)
        only_old_check_str = "，".join(only_old_check)
        msg_box = MessageBox("是否删除没有选择的DLC？", f"您取消选择了{len(only_old_check)}个DLC：{only_old_check_str}，确定取消下载/删除这些DLC吗？", self)
        if len(only_old_check) == 0 or msg_box.exec():
            if len(only_old_check) == 0 and len(download_dict) == 0:
                InfoBar.info(
                    "不许调戏窝！",
                    "不许调戏窝！快告诉窝泥要下载什么！", 
                    Qt.Horizontal, 
                    True,
                    2333,
                    InfoBarPosition.TOP,
                    self
                ).show()
            self.download_manager.add_downloads(download_dict)
            self.old_checked_list = list(download_dict.keys())
    
    def pause_download(self):
        self.download_manager.pause_download()
    
    def update_progress(self, msg):
        file_name = msg["name"]
        progress = msg["progress"]
        self.ui.TableWidgetMain.setItem(self.dlc_row_dict[file_name], 7, QTableWidgetItem(progress))
        if msg.get("create_shortcut"):
            match cfg.get(cfg.shortcut):
                case "yes":
                    utils.create_game_shortcut(self)
                case "ask":
                    if self.ask_create_shortcut():
                        utils.create_game_shortcut(self)
                case "no":
                    pass
                        
    
    def init_check_status(self, file_name:str):
        self.ui.TableWidgetMain.item(self.dlc_row_dict[file_name], 0).setCheckState(Qt.CheckState.Checked)
        self.old_checked_list.append(file_name)
        self.on_table_check_clicked(self.ui.TableWidgetMain.item(self.dlc_row_dict[file_name], 0))
    
    def ask_create_shortcut(self):
        msg_box = MessageBox(
            "是否创建游戏快捷方式",
            """是否创建游戏快捷方式到桌面？
            可到设置选择不询问""",
            self
        )
        return msg_box.exec()
    
    def init_download_manager(self, queue):
        self.download_manager = DownloadManager.DownloadManager()
        self.download_manager.check_callback.connect(self.init_check_status)
        self.download_manager.init(self.dlc_list, queue)


class GetServerInfo(QThread):
    data_fetched = Signal(dict)
    
    def run(self):
        try:
            data = requests.get(f"https://{server_host}/info").json()
        except:
            data = []
        self.data_fetched.emit(data)


class GetDLCImage(QThread):
    data_fetched = Signal(QPixmap)
    
    def __init__(self, depot_id:str) -> None:
        super().__init__()
        self.depot_id = depot_id
    
    def run(self):
        try:
            data = requests.get(f"https://{server_host}/image/{self.depot_id}")
            if data.status_code == 200:
                pixmap = QPixmap()
                pixmap.loadFromData(data.content)
                self.data_fetched.emit(pixmap)
        except:
            traceback.print_exc()
            self.data_fetched.emit(None)


if __name__ == "__main__":
    server_host = "home.zhizi42.top:5556"
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    if cfg.get(cfg.first_run):
        window.switchTo(window.settings_widget)
        msg_box = MessageBox(
            "欢迎使用TSW6下载工具",
            """欢迎使用TSW6下载工具，本程序开源免费，By AI丿质子。
            请先设置下载缓存路径和游戏安装路径。""",
            window
        )
        msg_box.cancelButton.hide()
        msg_box.buttonLayout.insertStretch(1)
        if msg_box.exec():
            cfg.set(cfg.first_run, False)
    sys.exit(app.exec())