# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'form.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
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
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QFrame,
    QHeaderView, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMenuBar, QPushButton,
    QSizePolicy, QStatusBar, QTableWidget, QTableWidgetItem,
    QTextEdit, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1219, 898)
        MainWindow.setStyleSheet(u"/*    FEN\u00caTRE PRINCIPALE  */\n"
"\n"
"QMainWindow {\n"
"    background-color: #222222;\n"
"    color: #ffffff;\n"
"}\n"
"\n"
"QWidget {\n"
"    font-family: \"Segoe UI\";\n"
"    font-size: 12px;\n"
"}\n"
"\n"
"\n"
"/*    WIDGET CENTRAL*/\n"
"\n"
"#centralwidget {\n"
"    background-color: #222222;\n"
"}\n"
"\n"
"#container {\n"
"    background-color: #222222;\n"
"}\n"
"\n"
"\n"
"/*  BARRE LATERALE  */\n"
"\n"
"#sidebar {\n"
"    background-color: #242424;\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"/* Boutons de la sidebar */\n"
"\n"
"#sidebar QPushButton {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    border-radius: 6px;\n"
"    color: #ffffff;\n"
"    padding: 5px;\n"
"    margin: 2px;\n"
"}\n"
"\n"
"\n"
"/* Survol */\n"
"#sidebar QPushButton:hover {\n"
"    background-color: #333333;\n"
"}\n"
"\n"
"\n"
"/* Bouton actif */\n"
"\n"
"#sidebar QPushButton:checked {\n"
"    background-color: #087fc9;\n"
"}\n"
"\n"
"\n"
"/* Boutons enfonc\u00e9s */\n"
"\n"
"#sidebar QPushButton:pressed "
                        "{\n"
"    background-color: #086aa8;\n"
"}\n"
"\n"
"\n"
"/*   ZONE PRINCIPALE */\n"
"\n"
"#function_container {\n"
"    background-color: #2b2b2b;\n"
"    border: none;\n"
"    border-radius: 5px;\n"
"}\n"
"\n"
"\n"
"/*  BARRE DE RECHERCHE */\n"
"\n"
"#search_bar {\n"
"    background-color: #3a3a3a;\n"
"    color: #ffffff;\n"
"\n"
"    border: 1px solid #4a4a4a;\n"
"    border-radius: 5px;\n"
"\n"
"    padding-left: 10px;\n"
"    padding-right: 10px;\n"
"\n"
"    selection-background-color: #087fc9;\n"
"    selection-color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/* Placeholder */\n"
"\n"
"#search_bar:focus {\n"
"    border: 1px solid #087fc9;\n"
"}\n"
"\n"
"\n"
"/*  FILTRE CATEGORIE  */\n"
"\n"
"#filter_categorie {\n"
"    background-color: #3a3a3a;\n"
"    color: #ffffff;\n"
"\n"
"    border: 1px solid #4a4a4a;\n"
"    border-radius: 5px;\n"
"\n"
"    padding-left: 8px;\n"
"    padding-right: 8px;\n"
"}\n"
"\n"
"\n"
"/* Fl\u00e8che du ComboBox */\n"
"\n"
"#filter_categorie::drop-down {\n"
"    border: none;\n"
"    wid"
                        "th: 25px;\n"
"}\n"
"\n"
"\n"
"/* Liste d\u00e9roulante */\n"
"\n"
"#filter_categorie QAbstractItemView {\n"
"    background-color: #303030;\n"
"    color: #ffffff;\n"
"\n"
"    border: 1px solid #4a4a4a;\n"
"    selection-background-color: #087fc9;\n"
"    selection-color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/*  BOUTONS DE LA BARRE DE FONCTION */\n"
"\n"
"#btn_reset,\n"
"#btn_sprint,\n"
"#btn_valide_shop {\n"
"    background-color: #087fc9;\n"
"    color: #ffffff;\n"
"\n"
"    border: none;\n"
"    border-radius: 5px;\n"
"\n"
"    padding: 6px 15px;\n"
"}\n"
"\n"
"\n"
"/* Survol */\n"
"\n"
"#btn_reset:hover,\n"
"#btn_sprint:hover,\n"
"#btn_valide_shop:hover {\n"
"    background-color: #0b91df;\n"
"}\n"
"\n"
"\n"
"/* Pression */\n"
"\n"
"#btn_reset:pressed,\n"
"#btn_sprint:pressed,\n"
"#btn_valide_shop:pressed {\n"
"    background-color: #066ba8;\n"
"}\n"
"\n"
"\n"
"/* D\u00e9sactiv\u00e9 */\n"
"\n"
"#btn_reset:disabled,\n"
"#btn_sprint:disabled,\n"
"#btn_valide_shop:disabled {\n"
"    background-color: #444444;\n"
" "
                        "   color: #888888;\n"
"}\n"
"\n"
"\n"
"/*  TABLEAU DES PRODUITS */\n"
"\n"
"#tableWidget {\n"
"    background-color: #ffffff;\n"
"    color: #111111;\n"
"\n"
"    border: none;\n"
"    border-radius: 0px;\n"
"\n"
"    gridline-color: transparent;\n"
"\n"
"    selection-background-color: #087fc9;\n"
"    selection-color: #ffffff;\n"
"\n"
"    alternate-background-color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/* Cellules */\n"
"\n"
"#tableWidget::item {\n"
"    background-color: #ffffff;\n"
"    color: #111111;\n"
"\n"
"    padding-left: 6px;\n"
"    padding-right: 6px;\n"
"\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"/* Ligne s\u00e9lectionn\u00e9e */\n"
"\n"
"#tableWidget::item:selected {\n"
"    background-color: #087fc9;\n"
"    color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/* Ligne s\u00e9lectionn\u00e9e avec focus */\n"
"\n"
"#tableWidget::item:selected:active {\n"
"    background-color: #087fc9;\n"
"    color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/* En-t\u00eate horizontal */\n"
"\n"
"#tableWidget QHeaderView::section {\n"
"    backgr"
                        "ound-color: #ffffff;\n"
"    color: #111111;\n"
"\n"
"    border: none;\n"
"    border-right: 1px solid #eeeeee;\n"
"\n"
"    padding: 6px;\n"
"\n"
"    font-family: \"Segoe UI\";\n"
"    font-size: 12px;\n"
"    font-weight: bold;\n"
"}\n"
"\n"
"\n"
"\n"
"\n"
"\n"
"/* En-t\u00eate vertical */\n"
"\n"
"#tableWidget QHeaderView::section:vertical {\n"
"    background-color: #ffffff;\n"
"    color: #111111;\n"
"\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"/* BARRE DE D\u00c9FILEMENT DU TABLEAU  */\n"
"\n"
"#tableWidget QScrollBar:vertical {\n"
"    background-color: #eeeeee;\n"
"\n"
"    width: 10px;\n"
"\n"
"    border: none;\n"
"    margin: 0px;\n"
"}\n"
"\n"
"\n"
"#tableWidget QScrollBar::handle:vertical {\n"
"    background-color: #888888;\n"
"\n"
"    min-height: 30px;\n"
"\n"
"    border-radius: 5px;\n"
"}\n"
"\n"
"\n"
"#tableWidget QScrollBar::handle:vertical:hover {\n"
"    background-color: #666666;\n"
"}\n"
"\n"
"\n"
"#tableWidget QScrollBar::add-line:vertical,\n"
"#tableWidget QScrollBar::sub-line:vertic"
                        "al {\n"
"    height: 0px;\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"#tableWidget QScrollBar::add-page:vertical,\n"
"#tableWidget QScrollBar::sub-page:vertical {\n"
"    background: transparent;\n"
"}\n"
"\n"
"\n"
"/* PANIER */\n"
"\n"
"#panier_container {\n"
"    background-color: #2b2b2b;\n"
"\n"
"    border: none;\n"
"    border-radius: 0px;\n"
"}\n"
"\n"
"\n"
"/* TITRE PANIER*/\n"
"\n"
"#label {\n"
"    color: #ffffff;\n"
"\n"
"    font-size: 18px;\n"
"    font-weight: bold;\n"
"}\n"
"\n"
"\n"
"/* LISTE DU PANIER */\n"
"\n"
"#list_panier {\n"
"    background-color: #333333;\n"
"    color: #ffffff;\n"
"\n"
"    border: 1px solid #3d3d3d;\n"
"    border-radius: 4px;\n"
"\n"
"    outline: none;\n"
"}\n"
"\n"
"\n"
"/* \u00c9l\u00e9ments de la liste */\n"
"\n"
"#list_panier::item {\n"
"    background-color: #333333;\n"
"    color: #ffffff;\n"
"\n"
"    padding: 7px;\n"
"\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"/* \u00c9l\u00e9ment s\u00e9lectionn\u00e9 */\n"
"\n"
"#list_panier::item:selected {\n"
"    backgrou"
                        "nd-color: #087fc9;\n"
"    color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/* Survol */\n"
"\n"
"#list_panier::item:hover {\n"
"    background-color: #3c3c3c;\n"
"}\n"
"\n"
"\n"
"/*TOTAL DU PANIER*/\n"
"\n"
"#panier_total_container {\n"
"    background-color: #2b2b2b;\n"
"\n"
"    border: 1px solid #444444;\n"
"    border-radius: 4px;\n"
"}\n"
"\n"
"\n"
"#panier_total_text {\n"
"    color: #ffffff;\n"
"\n"
"    font-size: 16px;\n"
"    font-weight: bold;\n"
"}\n"
"\n"
"\n"
"/* INFORMATIONS CLIENT */\n"
"\n"
"#panier_client_container {\n"
"    background-color: #2b2b2b;\n"
"\n"
"    border: none;\n"
"    border-radius: 4px;\n"
"}\n"
"\n"
"\n"
"/* Labels */\n"
"\n"
"#client_name_text,\n"
"#client_number_text {\n"
"    color: #ffffff;\n"
"\n"
"    font-size: 12px;\n"
"}\n"
"\n"
"\n"
"/* Champs client */\n"
"\n"
"#client_name,\n"
"#client_number {\n"
"    background-color: #3a3a3a;\n"
"\n"
"    color: #ffffff;\n"
"\n"
"    border: 1px solid #4a4a4a;\n"
"    border-radius: 4px;\n"
"\n"
"    padding-left: 7px;\n"
"    padding-r"
                        "ight: 7px;\n"
"}\n"
"\n"
"\n"
"#client_name:focus,\n"
"#client_number:focus {\n"
"    border: 1px solid #087fc9;\n"
"}\n"
"\n"
"\n"
"/* DETAIL PRODUIT */\n"
"\n"
"#detail_product_container {\n"
"    background-color: #2b2b2b;\n"
"\n"
"    border: none;\n"
"    border-radius: 5px;\n"
"}\n"
"\n"
"\n"
"/* DETAILS DU PRODUIT */\n"
"\n"
"#product_name,\n"
"#quantite_stock,\n"
"#quantite_stock_2,\n"
"#description_text {\n"
"    color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/*ZONE DESCRIPTION */\n"
"\n"
"#product_description_container {\n"
"    background-color: #2b2b2b;\n"
"\n"
"    border: 1px solid #3d3d3d;\n"
"    border-radius: 4px;\n"
"}\n"
"\n"
"\n"
"#description_text {\n"
"    color: #bbbbbb;\n"
"\n"
"    font-size: 12px;\n"
"}\n"
"\n"
"\n"
"/* BOUTON AJOUTER */\n"
"\n"
"#btn_add {\n"
"    background-color: #087fc9;\n"
"\n"
"    color: #ffffff;\n"
"\n"
"    border: none;\n"
"    border-radius: 6px;\n"
"}\n"
"\n"
"\n"
"#btn_add:hover {\n"
"    background-color: #0b91df;\n"
"}\n"
"\n"
"\n"
"#btn_add:pressed {\n"
"    bac"
                        "kground-color: #066ba8;\n"
"}\n"
"\n"
"\n"
"/*    BOUTON PANIER */\n"
"\n"
"#btn_cart {\n"
"    background-color: transparent;\n"
"\n"
"    color: #ffffff;\n"
"\n"
"    border: none;\n"
"    border-radius: 6px;\n"
"}\n"
"\n"
"\n"
"#btn_cart:hover {\n"
"    background-color: #333333;\n"
"}\n"
"\n"
"\n"
"#btn_cart:pressed {\n"
"    background-color: #087fc9;\n"
"}\n"
"\n"
"\n"
"/* BOUTON DASHBOARD */\n"
"\n"
"#btn_dashboard {\n"
"    background-color: transparent;\n"
"\n"
"    color: #ffffff;\n"
"\n"
"    border: none;\n"
"    border-radius: 6px;\n"
"}\n"
"\n"
"\n"
"#btn_dashboard:hover {\n"
"    background-color: #333333;\n"
"}\n"
"\n"
"\n"
"#btn_dashboard:pressed {\n"
"    background-color: #087fc9;\n"
"}\n"
"\n"
"\n"
"/* BOUTON PROFIL*/\n"
"\n"
"#btn_profile {\n"
"    background-color: transparent;\n"
"\n"
"    color: #ffffff;\n"
"\n"
"    border: none;\n"
"    border-radius: 6px;\n"
"}\n"
"\n"
"\n"
"#btn_profile:hover {\n"
"    background-color: #333333;\n"
"}\n"
"\n"
"\n"
"#btn_profile:pressed {\n"
"    bac"
                        "kground-color: #087fc9;\n"
"}\n"
"\n"
"\n"
"/* BOUTON PARAMETRES */\n"
"\n"
"#btn_settings {\n"
"    background-color: transparent;\n"
"\n"
"    color: #ffffff;\n"
"\n"
"    border: none;\n"
"    border-radius: 6px;\n"
"}\n"
"\n"
"\n"
"#btn_settings:hover {\n"
"    background-color: #333333;\n"
"}\n"
"\n"
"\n"
"#btn_settings:pressed {\n"
"    background-color: #087fc9;\n"
"}\n"
"\n"
"\n"
"/* MENU BAR*/\n"
"\n"
"QMenuBar {\n"
"    background-color: #242424;\n"
"    color: #ffffff;\n"
"\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"QMenuBar::item {\n"
"    background-color: transparent;\n"
"\n"
"    padding: 5px 10px;\n"
"}\n"
"\n"
"\n"
"QMenuBar::item:selected {\n"
"    background-color: #333333;\n"
"}\n"
"\n"
"\n"
"/*   MENUS*/\n"
"\n"
"QMenu {\n"
"    background-color: #303030;\n"
"    color: #ffffff;\n"
"\n"
"    border: 1px solid #444444;\n"
"}\n"
"\n"
"\n"
"QMenu::item {\n"
"    padding: 7px 25px;\n"
"}\n"
"\n"
"\n"
"QMenu::item:selected {\n"
"    background-color: #087fc9;\n"
"}\n"
"\n"
"\n"
"/* STATUS BAR */"
                        "\n"
"\n"
"QStatusBar {\n"
"    background-color: #242424;\n"
"    color: #aaaaaa;\n"
"\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"/*  LABELS GENERAUX */\n"
"\n"
"QLabel {\n"
"    color: #ffffff;\n"
"}\n"
"\n"
"\n"
"/*  SCROLLBARS GENERALES */\n"
"\n"
"QScrollBar:vertical {\n"
"    background-color: #242424;\n"
"\n"
"    width: 10px;\n"
"\n"
"    border: none;\n"
"}\n"
"\n"
"\n"
"QScrollBar::handle:vertical {\n"
"    background-color: #666666;\n"
"\n"
"    min-height: 30px;\n"
"\n"
"    border-radius: 5px;\n"
"}\n"
"\n"
"\n"
"QScrollBar::handle:vertical:hover {\n"
"    background-color: #888888;\n"
"}\n"
"\n"
"\n"
"QScrollBar::add-line:vertical,\n"
"QScrollBar::sub-line:vertical {\n"
"    height: 0px;\n"
"}\n"
"\n"
"\n"
"QScrollBar::add-page:vertical,\n"
"QScrollBar::sub-page:vertical {\n"
"    background: transparent;\n"
"}\n"
"\n"
"\n"
"/* TOOLTIP */\n"
"\n"
"QToolTip {\n"
"    background-color: #303030;\n"
"    color: #ffffff;\n"
"\n"
"    border: 1px solid #555555;\n"
"\n"
"    padding: 5px;\n"
"}")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.sidebar = QFrame(self.centralwidget)
        self.sidebar.setObjectName(u"sidebar")
        self.sidebar.setGeometry(QRect(0, 0, 50, 871))
        self.sidebar.setMinimumSize(QSize(50, 0))
        self.sidebar.setMaximumSize(QSize(50, 16777215))
        self.sidebar.setStyleSheet(u"heigth: 100%;\n"
"width: 60px;")
        self.sidebar.setFrameShape(QFrame.Shape.StyledPanel)
        self.sidebar.setFrameShadow(QFrame.Shadow.Raised)
        self.btn_dashboard = QPushButton(self.sidebar)
        self.btn_dashboard.setObjectName(u"btn_dashboard")
        self.btn_dashboard.setGeometry(QRect(10, 10, 31, 31))
        self.btn_add = QPushButton(self.sidebar)
        self.btn_add.setObjectName(u"btn_add")
        self.btn_add.setGeometry(QRect(10, 50, 31, 31))
        self.btn_cart = QPushButton(self.sidebar)
        self.btn_cart.setObjectName(u"btn_cart")
        self.btn_cart.setGeometry(QRect(10, 90, 31, 31))
        self.btn_profile = QPushButton(self.sidebar)
        self.btn_profile.setObjectName(u"btn_profile")
        self.btn_profile.setGeometry(QRect(10, 740, 31, 31))
        self.btn_settings = QPushButton(self.sidebar)
        self.btn_settings.setObjectName(u"btn_settings")
        self.btn_settings.setGeometry(QRect(10, 790, 31, 31))
        self.container = QFrame(self.centralwidget)
        self.container.setObjectName(u"container")
        self.container.setGeometry(QRect(60, 10, 1141, 581))
        self.container.setFrameShape(QFrame.Shape.StyledPanel)
        self.container.setFrameShadow(QFrame.Shadow.Raised)
        self.fonction_container = QFrame(self.container)
        self.fonction_container.setObjectName(u"fonction_container")
        self.fonction_container.setGeometry(QRect(10, 10, 811, 44))
        self.fonction_container.setFrameShape(QFrame.Shape.StyledPanel)
        self.fonction_container.setFrameShadow(QFrame.Shadow.Raised)
        self.search_bar = QLineEdit(self.fonction_container)
        self.search_bar.setObjectName(u"search_bar")
        self.search_bar.setGeometry(QRect(261, 10, 311, 24))
        self.btn_actualisation = QPushButton(self.fonction_container)
        self.btn_actualisation.setObjectName(u"btn_actualisation")
        self.btn_actualisation.setGeometry(QRect(595, 10, 80, 24))
        self.btn_sprint = QPushButton(self.fonction_container)
        self.btn_sprint.setObjectName(u"btn_sprint")
        self.btn_sprint.setGeometry(QRect(681, 10, 80, 24))
        self.filter_categorie = QComboBox(self.fonction_container)
        self.filter_categorie.addItem("")
        self.filter_categorie.addItem("")
        self.filter_categorie.addItem("")
        self.filter_categorie.addItem("")
        self.filter_categorie.setObjectName(u"filter_categorie")
        self.filter_categorie.setGeometry(QRect(10, 10, 221, 24))
        self.panier_container = QFrame(self.container)
        self.panier_container.setObjectName(u"panier_container")
        self.panier_container.setGeometry(QRect(840, 10, 291, 551))
        self.panier_container.setFrameShape(QFrame.Shape.StyledPanel)
        self.panier_container.setFrameShadow(QFrame.Shadow.Raised)
        self.list_panier = QListWidget(self.panier_container)
        self.list_panier.setObjectName(u"list_panier")
        self.list_panier.setGeometry(QRect(10, 50, 271, 291))
        self.panier_client_container = QFrame(self.panier_container)
        self.panier_client_container.setObjectName(u"panier_client_container")
        self.panier_client_container.setGeometry(QRect(10, 400, 271, 91))
        self.panier_client_container.setFrameShape(QFrame.Shape.StyledPanel)
        self.panier_client_container.setFrameShadow(QFrame.Shadow.Raised)
        self.client_name = QTextEdit(self.panier_client_container)
        self.client_name.setObjectName(u"client_name")
        self.client_name.setGeometry(QRect(10, 10, 101, 31))
        self.client_numero = QTextEdit(self.panier_client_container)
        self.client_numero.setObjectName(u"client_numero")
        self.client_numero.setGeometry(QRect(10, 50, 101, 31))
        self.client_name_text = QLineEdit(self.panier_client_container)
        self.client_name_text.setObjectName(u"client_name_text")
        self.client_name_text.setGeometry(QRect(120, 10, 141, 31))
        self.client_number_text = QLineEdit(self.panier_client_container)
        self.client_number_text.setObjectName(u"client_number_text")
        self.client_number_text.setGeometry(QRect(120, 50, 141, 31))
        self.btn_valid_shop = QPushButton(self.panier_container)
        self.btn_valid_shop.setObjectName(u"btn_valid_shop")
        self.btn_valid_shop.setGeometry(QRect(10, 510, 271, 31))
        self.label = QLabel(self.panier_container)
        self.label.setObjectName(u"label")
        self.label.setGeometry(QRect(20, 10, 261, 31))
        self.panier_total_container = QFrame(self.panier_container)
        self.panier_total_container.setObjectName(u"panier_total_container")
        self.panier_total_container.setGeometry(QRect(10, 350, 271, 41))
        self.panier_total_container.setFrameShape(QFrame.Shape.StyledPanel)
        self.panier_total_container.setFrameShadow(QFrame.Shadow.Raised)
        self.panier_total_label = QLabel(self.panier_total_container)
        self.panier_total_label.setObjectName(u"panier_total_label")
        self.panier_total_label.setGeometry(QRect(60, 10, 37, 16))
        self.panier_total_text = QLabel(self.panier_total_container)
        self.panier_total_text.setObjectName(u"panier_total_text")
        self.panier_total_text.setGeometry(QRect(110, 10, 81, 16))
        self.product_table = QTableWidget(self.container)
        if (self.product_table.columnCount() < 4):
            self.product_table.setColumnCount(4)
        __qtablewidgetitem = QTableWidgetItem()
        self.product_table.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.product_table.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.product_table.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.product_table.setHorizontalHeaderItem(3, __qtablewidgetitem3)
        self.product_table.setObjectName(u"product_table")
        self.product_table.setGeometry(QRect(10, 60, 811, 501))
        self.product_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.product_table.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerItem)
        self.product_table.setSortingEnabled(False)
        self.product_table.setColumnCount(4)
        self.product_table.setSupportedDragActions(Qt.DropAction.CopyAction|Qt.DropAction.MoveAction)
        self.product_table.horizontalHeader().setVisible(True)
        self.product_table.horizontalHeader().setCascadingSectionResizes(False)
        self.product_table.horizontalHeader().setHighlightSections(True)
        self.product_table.horizontalHeader().setProperty(u"showSortIndicator", False)
        self.product_table.horizontalHeader().setStretchLastSection(True)
        self.product_table.verticalHeader().setVisible(True)
        self.detail_product_container = QFrame(self.centralwidget)
        self.detail_product_container.setObjectName(u"detail_product_container")
        self.detail_product_container.setGeometry(QRect(60, 600, 1141, 241))
        self.detail_product_container.setFrameShape(QFrame.Shape.StyledPanel)
        self.detail_product_container.setFrameShadow(QFrame.Shadow.Raised)
        self.frame = QFrame(self.detail_product_container)
        self.frame.setObjectName(u"frame")
        self.frame.setGeometry(QRect(10, 10, 1121, 51))
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.product_name = QLabel(self.frame)
        self.product_name.setObjectName(u"product_name")
        self.product_name.setGeometry(QRect(30, 10, 221, 31))
        self.quantite_stock = QLabel(self.frame)
        self.quantite_stock.setObjectName(u"quantite_stock")
        self.quantite_stock.setGeometry(QRect(840, 10, 261, 31))
        self.quantite_stock_2 = QLabel(self.frame)
        self.quantite_stock_2.setObjectName(u"quantite_stock_2")
        self.quantite_stock_2.setGeometry(QRect(560, 10, 261, 31))
        self.product_description_container = QFrame(self.detail_product_container)
        self.product_description_container.setObjectName(u"product_description_container")
        self.product_description_container.setGeometry(QRect(10, 70, 1121, 141))
        self.product_description_container.setFrameShape(QFrame.Shape.StyledPanel)
        self.product_description_container.setFrameShadow(QFrame.Shadow.Raised)
        self.desctiption_text = QLabel(self.product_description_container)
        self.desctiption_text.setObjectName(u"desctiption_text")
        self.desctiption_text.setGeometry(QRect(10, 10, 1101, 121))
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 1219, 26))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.btn_dashboard.setText(QCoreApplication.translate("MainWindow", u"PushButton", None))
        self.btn_add.setText(QCoreApplication.translate("MainWindow", u"PushButton", None))
        self.btn_cart.setText(QCoreApplication.translate("MainWindow", u"PushButton", None))
        self.btn_profile.setText(QCoreApplication.translate("MainWindow", u"PushButton", None))
        self.btn_settings.setText(QCoreApplication.translate("MainWindow", u"PushButton", None))
        self.search_bar.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Rechercher un produit ...", None))
        self.btn_actualisation.setText(QCoreApplication.translate("MainWindow", u"RESET", None))
        self.btn_sprint.setText(QCoreApplication.translate("MainWindow", u"PushButton", None))
        self.filter_categorie.setItemText(0, QCoreApplication.translate("MainWindow", u"Toutes les cat\u00e9gories", None))
        self.filter_categorie.setItemText(1, QCoreApplication.translate("MainWindow", u"Ordinateur", None))
        self.filter_categorie.setItemText(2, QCoreApplication.translate("MainWindow", u"T\u00e9l\u00e9phone", None))
        self.filter_categorie.setItemText(3, QCoreApplication.translate("MainWindow", u"\u00c9cran", None))

        self.client_name.setHtml(QCoreApplication.translate("MainWindow", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:12px; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:9pt;\">Nom client</span></p></body></html>", None))
        self.client_numero.setHtml(QCoreApplication.translate("MainWindow", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:12px; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:9pt;\">Numero client</span></p></body></html>", None))
        self.client_name_text.setText("")
        self.btn_valid_shop.setText(QCoreApplication.translate("MainWindow", u"Valider le paiement", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Panier d'achat", None))
        self.panier_total_label.setText(QCoreApplication.translate("MainWindow", u"TOTAL:", None))
        self.panier_total_text.setText(QCoreApplication.translate("MainWindow", u"0", None))
        ___qtablewidgetitem = self.product_table.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("MainWindow", u"Nom", None))
        ___qtablewidgetitem1 = self.product_table.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("MainWindow", u"Categorie", None))
        ___qtablewidgetitem2 = self.product_table.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("MainWindow", u"Prix_Vente", None))
        ___qtablewidgetitem3 = self.product_table.horizontalHeaderItem(3)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("MainWindow", u"Prix_Reduction", None))
        self.product_name.setText(QCoreApplication.translate("MainWindow", u"Name", None))
        self.quantite_stock.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.quantite_stock_2.setText(QCoreApplication.translate("MainWindow", u"Quantit\u00e9 en stock", None))
        self.desctiption_text.setText(QCoreApplication.translate("MainWindow", u"descirption", None))
    # retranslateUi

