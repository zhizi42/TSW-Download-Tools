import webbrowser

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFileDialog, QVBoxLayout, QWidget
from qfluentwidgets import (CaptionLabel, ComboBoxSettingCard, FluentIcon,
                            HyperlinkCard, MessageBox, PrimaryPushSettingCard,
                            PushSettingCard, ScrollArea, SettingCardGroup,
                            SwitchSettingCard)

import utils
from config import cfg


class SettingInterface(ScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("settings")
        self.scroll_widget = QWidget()
        self.expand_layout = QVBoxLayout(self.scroll_widget)
        self.expand_layout.setSpacing(28)
        self.expand_layout.setContentsMargins(36, 36, 36, 36)
        self.setting_label = CaptionLabel("设置", self)
        font = QFont()
        font.setPointSize(32)
        self.setting_label.setFont(font)
        self.setting_label.move(36, 30)
        
        self.storage_group = SettingCardGroup("存储", self.scroll_widget)
        self.download_path_card = PushSettingCard(
            "选择文件夹",
            FluentIcon.DOWNLOAD,
            "下载文件暂时存放的位置",
            cfg.get(cfg.download_cache_path),
            self.storage_group
        )
        self.game_path_card = PushSettingCard(
            "选择文件夹",
            FluentIcon.GAME,
            "TSW6游戏所在主目录",
            cfg.get(cfg.game_path),
            self.storage_group
        )
        self.shortcut_option_card = ComboBoxSettingCard(
            cfg.shortcut,
            FluentIcon.LINK,
            "创建游戏快捷方式",
            "点击按钮创建游戏快捷方式到桌面",
            ["游戏安装完成后自动创建", "每次询问是否创建", "从不自动安装"],
            self.storage_group
        )
        self.click_create_shortcut_card = PrimaryPushSettingCard(
            "创建快捷方式",
            FluentIcon.LINK,
            "创建游戏快捷方式",
            "手动创建游戏快捷方式到桌面",
            self.storage_group
        )
        
        self.storage_group.addSettingCard(self.download_path_card)
        self.storage_group.addSettingCard(self.game_path_card)
        self.storage_group.addSettingCard(self.shortcut_option_card)
        self.storage_group.addSettingCard(self.click_create_shortcut_card)
        self.download_path_card.clicked.connect(self.on_donwload_path_card_clicked)
        self.game_path_card.clicked.connect(self.on_game_path_card_clicked)
        self.click_create_shortcut_card.clicked.connect(self.on_create_shortcut_clicked)
        
        self.about_group = SettingCardGroup("关于", self.scroll_widget)
        self.github_link_card = HyperlinkCard(
            "https://github.com/zhizi42/TSW-Download-Tools",
            "打开GitHub仓库",
            FluentIcon.GITHUB,
            "GitHub仓库（请star呀~）",
            "点击打开GitHub仓库（给个star好不好啊球球你啦球球你啦）",
            self.about_group
        )
        self.qq_group_link_card = HyperlinkCard(
            "https://qm.qq.com/q/BFK9RH7XRC",
            "加入",
            FluentIcon.CHAT,
            "加入QQ群",
            "加入作者的QQ交流群（供反馈和交流）",
            self.about_group
        )
        self.show_update_card = SwitchSettingCard(
            FluentIcon.UPDATE,
            "是否启动时检查更新",
            "开启后，启动时会检查更新",
            cfg.show_update,
            self.about_group
        )
        self.help_card = PrimaryPushSettingCard(
            "使用帮助",
            FluentIcon.HELP,
            "使用帮助",
            "点击按钮显示使用帮助",
            self.about_group
        )
        self.about_card = PrimaryPushSettingCard(
            "关于",
            FluentIcon.INFO,
            "关于",
            "关于本应用",
            self.about_group
        )
        self.no_money_plan_card = PushSettingCard(
            "无钱计划",
            FluentIcon.INFO,
            "无钱计划",
            "本应用承诺 免费使用 且 无收费附加功能",
            self.about_group
        )
        
        self.about_group.addSettingCard(self.github_link_card)
        self.about_group.addSettingCard(self.qq_group_link_card)
        self.about_group.addSettingCard(self.show_update_card)
        self.about_group.addSettingCard(self.help_card)
        self.about_group.addSettingCard(self.about_card)
        self.about_group.addSettingCard(self.no_money_plan_card)
        self.help_card.clicked.connect(self.on_help_clicked)
        self.about_card.clicked.connect(self.on_about_clicked)
        self.no_money_plan_card.clicked.connect(self.on_no_money_clicked)
        
        self.expand_layout.addWidget(self.setting_label)
        self.expand_layout.addWidget(self.storage_group)
        self.expand_layout.addWidget(self.about_group)
        self.expand_layout.addStretch(1)
        
        self.setWidget(self.scroll_widget)
        self.setWidgetResizable(True)
    
    def on_donwload_path_card_clicked(self):
        folder = QFileDialog.getExistingDirectory(self, "选择下载缓存文件夹", cfg.get(cfg.download_cache_path))
        if folder:
            cfg.set(cfg.download_cache_path, folder)
            self.download_path_card.setContent(folder)
    
    def on_game_path_card_clicked(self):
        folder = QFileDialog.getExistingDirectory(self, "选择游戏所在文件夹", cfg.get(cfg.game_path))
        if folder:
            cfg.set(cfg.game_path, folder)
            self.game_path_card.setContent(folder)
    
    def on_create_shortcut_clicked(self):
        utils.create_game_shortcut(self.scroll_widget)
    
    def on_help_clicked(self):
        msg_box = MessageBox(
            "使用帮助",
            """使用帮助：
            在主界面选择需要的DLC，下载。
            如果游戏打开显示缺运行库，请勾选VC2022,DirectX下载""",
            self
        )
        msg_box.cancelButton.hide()
        msg_box.buttonLayout.insertStretch(1)
        msg_box.exec()
    
    def on_about_clicked(self):
        msg_box = MessageBox(
            "关于TSW Download Tools",
            """TSW Download Tools v1.0， By AI丿质子
            本应用使用GPLv3在GitHub开源，欢迎star和PR，有问题可进群交流或提issue
            关于下载速度：服务器为质子家里云，带宽仅有30m，作者没钱提供别的服务器，
            如果有热心富佬愿意提供高带宽服务器可以联系作者""",
            self
        )
        msg_box.cancelButton.hide()
        msg_box.buttonLayout.insertStretch(1)
        msg_box.exec()
    
    def on_no_money_clicked(self):
        msg_box = MessageBox(
            "关于无钱计划",
            """关于 无钱计划：
            本应用承诺免费使用且无收费附加功能""",
            self
        )
        msg_box.cancelButton.setText("打开无钱计划链接")
        if not msg_box.exec():
            webbrowser.open("https://github.com/NoMoneyPlan")