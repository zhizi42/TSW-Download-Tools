# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main.ui'
##
## Created by: Qt User Interface Compiler version 6.9.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QHBoxLayout, QHeaderView,
    QSizePolicy, QSpacerItem, QStackedWidget, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget)

from qfluentwidgets import (CaptionLabel, CheckBox, IndeterminateProgressRing, PixmapLabel,
    PrimaryPushButton, PushButton)

class Ui_MainWidget(object):
    def setupUi(self, MainWidget):
        if not MainWidget.objectName():
            MainWidget.setObjectName(u"MainWidget")
        MainWidget.resize(1400, 888)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)
        sizePolicy.setHorizontalStretch(1)
        sizePolicy.setVerticalStretch(1)
        sizePolicy.setHeightForWidth(MainWidget.sizePolicy().hasHeightForWidth())
        MainWidget.setSizePolicy(sizePolicy)
        MainWidget.setMinimumSize(QSize(1400, 888))
        self.horizontalLayout_2 = QHBoxLayout(MainWidget)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.TableWidgetMain = QTableWidget(MainWidget)
        if (self.TableWidgetMain.columnCount() < 9):
            self.TableWidgetMain.setColumnCount(9)
        self.TableWidgetMain.setObjectName(u"TableWidgetMain")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.TableWidgetMain.sizePolicy().hasHeightForWidth())
        self.TableWidgetMain.setSizePolicy(sizePolicy1)
        self.TableWidgetMain.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.TableWidgetMain.setColumnCount(9)

        self.verticalLayout.addWidget(self.TableWidgetMain)

        self.horizontalLayout_4 = QHBoxLayout()
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.CheckBoxAllCheck = CheckBox(MainWidget)
        self.CheckBoxAllCheck.setObjectName(u"CheckBoxAllCheck")

        self.horizontalLayout_4.addWidget(self.CheckBoxAllCheck)

        self.horizontalSpacer_5 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_4.addItem(self.horizontalSpacer_5)

        self.LabelNeedSize = CaptionLabel(MainWidget)
        self.LabelNeedSize.setObjectName(u"LabelNeedSize")
        self.LabelNeedSize.setProperty(u"pixelFontSize", 16)

        self.horizontalLayout_4.addWidget(self.LabelNeedSize)

        self.horizontalSpacer_6 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_4.addItem(self.horizontalSpacer_6)


        self.verticalLayout.addLayout(self.horizontalLayout_4)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(0)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer_3 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer_3)

        self.ButtonSave = PrimaryPushButton(MainWidget)
        self.ButtonSave.setObjectName(u"ButtonSave")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.ButtonSave.sizePolicy().hasHeightForWidth())
        self.ButtonSave.setSizePolicy(sizePolicy2)
        self.ButtonSave.setMinimumSize(QSize(192, 32))
        self.ButtonSave.setMaximumSize(QSize(256, 32))

        self.horizontalLayout.addWidget(self.ButtonSave)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.stackedWidget = QStackedWidget(MainWidget)
        self.stackedWidget.setObjectName(u"stackedWidget")
        sizePolicy1.setHeightForWidth(self.stackedWidget.sizePolicy().hasHeightForWidth())
        self.stackedWidget.setSizePolicy(sizePolicy1)
        self.stackedWidget.setMinimumSize(QSize(460, 215))
        self.page = QWidget()
        self.page.setObjectName(u"page")
        self.PixmapLabel = PixmapLabel(self.page)
        self.PixmapLabel.setObjectName(u"PixmapLabel")
        self.PixmapLabel.setGeometry(QRect(10, 10, 460, 215))
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.PixmapLabel.sizePolicy().hasHeightForWidth())
        self.PixmapLabel.setSizePolicy(sizePolicy3)
        self.PixmapLabel.setMinimumSize(QSize(460, 215))
        self.PixmapLabel.setMaximumSize(QSize(920, 430))
        self.stackedWidget.addWidget(self.page)
        self.page_2 = QWidget()
        self.page_2.setObjectName(u"page_2")
        self.horizontalLayout_3 = QHBoxLayout(self.page_2)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.IndeterminateProgressRing = IndeterminateProgressRing(self.page_2)
        self.IndeterminateProgressRing.setObjectName(u"IndeterminateProgressRing")
        sizePolicy1.setHeightForWidth(self.IndeterminateProgressRing.sizePolicy().hasHeightForWidth())
        self.IndeterminateProgressRing.setSizePolicy(sizePolicy1)
        self.IndeterminateProgressRing.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout_3.addWidget(self.IndeterminateProgressRing)

        self.stackedWidget.addWidget(self.page_2)

        self.horizontalLayout.addWidget(self.stackedWidget)

        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer_2)

        self.ButtonRefresh = PushButton(MainWidget)
        self.ButtonRefresh.setObjectName(u"ButtonRefresh")
        sizePolicy2.setHeightForWidth(self.ButtonRefresh.sizePolicy().hasHeightForWidth())
        self.ButtonRefresh.setSizePolicy(sizePolicy2)
        self.ButtonRefresh.setMinimumSize(QSize(192, 32))
        self.ButtonRefresh.setMaximumSize(QSize(128, 32))

        self.horizontalLayout.addWidget(self.ButtonRefresh)

        self.horizontalSpacer_4 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer_4)


        self.verticalLayout.addLayout(self.horizontalLayout)

        self.verticalLayout.setStretch(0, 1)

        self.horizontalLayout_2.addLayout(self.verticalLayout)

        QWidget.setTabOrder(self.TableWidgetMain, self.ButtonSave)
        QWidget.setTabOrder(self.ButtonSave, self.ButtonRefresh)

        self.retranslateUi(MainWidget)

        self.stackedWidget.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWidget)
    # setupUi

    def retranslateUi(self, MainWidget):
        MainWidget.setWindowTitle(QCoreApplication.translate("MainWidget", u"Form", None))
        self.CheckBoxAllCheck.setText(QCoreApplication.translate("MainWidget", u"\u5168\u9009", None))
        self.LabelNeedSize.setText(QCoreApplication.translate("MainWidget", u"\u9700\u8981\u7a7a\u95f4\u7ea6\uff1a0", None))
        self.ButtonSave.setText(QCoreApplication.translate("MainWidget", u"\u4fdd\u5b58\u9009\u62e9\u5e76\u5f00\u59cb\u4e0b\u8f7d/\u5220\u9664", None))
        self.ButtonRefresh.setText(QCoreApplication.translate("MainWidget", u"\u5168\u90e8\u6682\u505c", None))
    # retranslateUi

