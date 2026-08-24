# -*- coding: utf-8 -*-

import os
import json
from PySide6.QtCore import (QCoreApplication, QMetaObject, Qt, QSize)
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QFrame, QFormLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow,
    QMenuBar, QPushButton, QSizePolicy, QSpacerItem, QStatusBar,
    QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

# Modules internes
from auth.login_widget import LoginWidget
from gestion_stock.boutique_widget import BoutiqueWidget
from gestion_stock.magasin_widget import MagasinWidget
from gestion_stock.magasin_logique import MagasinController
from gestion_stock.categorie_widget import CategorieWidget
from gestion_stock.categorie_logique import CategorieController
from exploration.exploration_main_widget import ExplorationMainWidget


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1280, 800)

        #  STYLESHEET 
        MainWindow.setStyleSheet(u"""
            QMainWindow {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QWidget {
                font-family: "Segoe UI", sans-serif;
                font-size: 13px;
            }

            /* --- SIDEBAR PRINCIPALE --- */
            #sidebar {
                background-color: #181818;
                border: none;
            }
            #sidebar QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 8px;
                padding: 10px;
                margin: 4px 2px;
            }
            #sidebar QPushButton:hover {
                background-color: #2b2b2b;
            }
            #sidebar QPushButton:pressed, #sidebar QPushButton:checked {
                background-color: #087fc9;
            }

            /* --- SUBMENU SIDEBAR --- */
            #submenu_sidebar {
                background-color: #181818;
                border-right: 1px solid #2d2d2d;
            }
            #submenu_sidebar QPushButton {
                background-color: transparent;
                color: #aaaaaa;
                border: none;
                border-radius: 6px;
                padding: 10px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 600;
            }
            #submenu_sidebar QPushButton:hover {
                background-color: #252525;
                color: #ffffff;
            }
            #submenu_sidebar QPushButton:checked {
                background-color: #087fc9;
                color: #ffffff;
            }

            /* --- BARRE DE RECHERCHE, FILTRE & BOUTONS --- */
            #fonction_container {
                background-color: #252525;
                border: 1px solid #303030;
                border-radius: 8px;
            }
            #search_bar, #filter_categorie, #btn_actualisation, #btn_sprint {
                min-height: 36px;
                max-height: 36px;
                border-radius: 6px;
                font-size: 13px;
            }
            #search_bar {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                padding-left: 12px;
                padding-right: 12px;
                selection-background-color: #087fc9;
            }
            #search_bar:hover, #filter_categorie:hover { border: 1px solid #555555; }
            #search_bar:focus, #filter_categorie:focus { border: 1px solid #087fc9; }

            #filter_categorie {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                padding-left: 10px;
                padding-right: 10px;
            }
            #filter_categorie QAbstractItemView {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #414141;
                selection-background-color: #087fc9;
                selection-color: #ffffff;
            }

            #btn_sprint, #btn_actualisation {
                background-color: #087fc9;
                color: #ffffff;
                border: none;
                font-weight: 600;
                padding: 0px 18px;
            }
            #btn_sprint:hover, #btn_actualisation:hover { background-color: #0b91df; }
            #btn_sprint:pressed, #btn_actualisation:pressed { background-color: #066ba8; }

            /* --- BOUTON VALIDER PAIEMENT --- */
            #btn_valid_shop {
                background-color: #087fc9;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                min-height: 46px;
                font-size: 15px;
                font-weight: bold;
            }
            #btn_valid_shop:hover { background-color: #0b91df; }
            #btn_valid_shop:pressed { background-color: #066ba8; }

            /* --- TABLEAUX --- */
            #product_table, #table_panier {
                background-color: #252525;
                color: #f0f0f0;
                border: 1px solid #333333;
                border-radius: 8px;
                gridline-color: #333333;
                selection-background-color: #087fc9;
                selection-color: #ffffff;
            }
            #product_table::item { padding: 6px 10px; }
            #table_panier { font-size: 14px; }
            #table_panier::item {
                padding: 5px 4px;
                font-weight: 600;
            }

            #product_table::item:alternate, #table_panier::item:alternate { background-color: #2c2c2c; }
            #product_table::item:hover, #table_panier::item:hover { background-color: #383838; }
            
            QHeaderView::section {
                background-color: #1a1a1a;
                color: #087fc9;
                border: none;
                border-bottom: 2px solid #087fc9;
                border-right: 1px solid #2e2e2e;
                padding: 8px;
                font-weight: bold;
                font-size: 13px;
            }

            /* --- PANNEAUX DÉTAILS ET PANIER --- */
            #panier_container, #detail_product_container {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            #label {
                color: #ffffff;
                font-size: 18px;
                font-weight: 700;
            }
            #panier_total_container {
                background-color: #1a1a1a;
                border: 1px solid #087fc9;
                border-radius: 8px;
                min-height: 40px;
            }
            #panier_total_label {
                color: #087fc9;
                font-size: 18px;
                font-weight: bold;
            }
            
            /* --- INFORMATIONS CLIENT --- */
            #client_label_name, #client_label_num {
                font-size: 18px;
                color: #cccccc;
                font-weight: 800;
            }
            #client_name_text, #client_number_text {
                font-size: 18px;
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 6px;
                padding: 6px 10px;
                min-height: 32px;
            }
            #client_name_text:focus, #client_number_text:focus { border: 1px solid #087fc9; }

            /* --- DÉTAILS ET DESCRIPTION --- */
            #product_name, #product_quantite, #product_cell_price {
                color: #ffffff;
                font-size: 20px;
                font-weight: bold;
            }
            #product_description_container {
                background-color: #1e1e1e;
                border: 1px solid #333333;
                border-radius: 6px;
                padding: 8px;
            }
            #desctiption_text {
                color: #e0e0e0;
                font-size: 16px;
                line-height: 1.4;
            }

            /* --- BARRES DE MENU ET STATUS --- */
            QMenuBar { background-color: #181818; color: #ffffff; border: none; }
            QMenuBar::item:selected { background-color: #333333; }
            QStatusBar { background-color: #181818; color: #aaaaaa; }
        """)

        # Layout principal horizontal
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.main_hlayout = QHBoxLayout(self.centralwidget)
        self.main_hlayout.setSpacing(0)
        self.main_hlayout.setContentsMargins(0, 0, 0, 0)

        #  SIDEBAR 
        self.sidebar = QFrame(self.centralwidget)
        self.sidebar.setObjectName(u"sidebar")
        self.sidebar.setFixedWidth(60)

        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(5, 15, 5, 15)
        self.sidebar_layout.setSpacing(10)

        img_dir = os.path.join(os.getcwd(), "res", "image")

        icon_explore = QIcon(os.path.join(img_dir, "explore_data2.png"))
        icon_add = QIcon(os.path.join(img_dir, "add_data2.png"))
        icon_cart = QIcon(os.path.join(img_dir, "cart2.png"))
        icon_account = QIcon(os.path.join(img_dir, "account2.png"))
        icon_param = QIcon(os.path.join(img_dir, "param2.png"))

        icon_size = QSize(28, 28)

        self.btn_dashboard = QPushButton(self.sidebar)
        self.btn_dashboard.setIcon(icon_explore)
        self.btn_dashboard.setIconSize(icon_size)
        self.btn_dashboard.setCheckable(True)

        self.btn_add = QPushButton(self.sidebar)
        self.btn_add.setIcon(icon_add)
        self.btn_add.setIconSize(icon_size)
        self.btn_add.setCheckable(True)

        self.btn_cart = QPushButton(self.sidebar)
        self.btn_cart.setIcon(icon_cart)
        self.btn_cart.setIconSize(icon_size)
        self.btn_cart.setCheckable(True)

        self.sidebar_layout.addWidget(self.btn_dashboard)
        self.sidebar_layout.addWidget(self.btn_add)
        self.sidebar_layout.addWidget(self.btn_cart)

        self.sidebar_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        self.sidebar_layout.addItem(self.sidebar_spacer)

        self.btn_profile = QPushButton(self.sidebar)
        self.btn_profile.setIcon(icon_account)
        self.btn_profile.setIconSize(icon_size)
        self.btn_profile.setCheckable(True)

        self.btn_settings = QPushButton(self.sidebar)
        self.btn_settings.setIcon(icon_param)
        self.btn_settings.setIconSize(icon_size)
        self.btn_settings.setCheckable(True)

        self.sidebar_layout.addWidget(self.btn_profile)
        self.sidebar_layout.addWidget(self.btn_settings)

        self.main_hlayout.addWidget(self.sidebar)

        #  STACKED WIDGET PRINCIPAL 
        self.stacked_widget = QStackedWidget(self.centralwidget)

        # PAGE LOGIN (INDEX 0)
        self.page_login = LoginWidget()
        self.page_login.login_success.connect(self.on_login_success)

        #  PAGE CAISSE (INDEX 1)
        self.page_cart = QWidget()
        self.page_cart_layout = QVBoxLayout(self.page_cart)
        self.page_cart_layout.setContentsMargins(12, 12, 12, 12)
        self.page_cart_layout.setSpacing(12)

        self.container = QFrame(self.page_cart)
        self.container.setObjectName(u"container")
        self.container_hlayout = QHBoxLayout(self.container)
        self.container_hlayout.setContentsMargins(0, 0, 0, 0)
        self.container_hlayout.setSpacing(12)

        self.products_section = QWidget(self.container)
        self.products_vlayout = QVBoxLayout(self.products_section)
        self.products_vlayout.setContentsMargins(0, 0, 0, 0)
        self.products_vlayout.setSpacing(10)

        self.fonction_container = QFrame(self.products_section)
        self.fonction_container.setObjectName(u"fonction_container")
        self.fonction_hlayout = QHBoxLayout(self.fonction_container)
        self.fonction_hlayout.setContentsMargins(10, 8, 10, 8)
        self.fonction_hlayout.setSpacing(8)

        self.filter_categorie = QComboBox(self.fonction_container)
        self.filter_categorie.addItems(["", "", "", ""])
        self.filter_categorie.setObjectName(u"filter_categorie")

        self.search_bar = QLineEdit(self.fonction_container)
        self.search_bar.setObjectName(u"search_bar")

        self.btn_actualisation = QPushButton(self.fonction_container)
        self.btn_actualisation.setObjectName(u"btn_actualisation")

        self.btn_sprint = QPushButton(self.fonction_container)
        self.btn_sprint.setObjectName(u"btn_sprint")

        self.fonction_hlayout.addWidget(self.filter_categorie)
        self.fonction_hlayout.addWidget(self.search_bar, stretch=1)
        self.fonction_hlayout.addWidget(self.btn_actualisation)
        self.fonction_hlayout.addWidget(self.btn_sprint)

        self.products_vlayout.addWidget(self.fonction_container)

        self.product_table = QTableWidget(self.products_section)
        self.product_table.setObjectName(u"product_table")
        self.product_table.setColumnCount(4)
        for i in range(4):
            self.product_table.setHorizontalHeaderItem(i, QTableWidgetItem())
        self.product_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.product_table.setAlternatingRowColors(True)
        self.product_table.horizontalHeader().setStretchLastSection(True)
        self.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.products_vlayout.addWidget(self.product_table)
        self.container_hlayout.addWidget(self.products_section, stretch=3)

        self.panier_container = QFrame(self.container)
        self.panier_container.setObjectName(u"panier_container")
        self.panier_vlayout = QVBoxLayout(self.panier_container)
        self.panier_vlayout.setContentsMargins(12, 12, 12, 12)
        self.panier_vlayout.setSpacing(10)

        self.label = QLabel(self.panier_container)
        self.label.setObjectName(u"label")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.table_panier = QTableWidget(self.panier_container)
        self.table_panier.setObjectName(u"table_panier")
        self.table_panier.setColumnCount(4)
        self.table_panier.verticalHeader().setDefaultSectionSize(40)
        self.table_panier.verticalHeader().setVisible(False)
        
        panier_header = self.table_panier.horizontalHeader()
        panier_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        panier_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        panier_header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        panier_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table_panier.setColumnWidth(1, 80)
        self.table_panier.setColumnWidth(3, 40)

        self.panier_total_container = QFrame(self.panier_container)
        self.panier_total_container.setObjectName(u"panier_total_container")
        self.total_hlayout = QHBoxLayout(self.panier_total_container)
        self.total_hlayout.setContentsMargins(0, 0, 0, 0)

        self.panier_total_label = QLabel(self.panier_total_container)
        self.panier_total_label.setObjectName(u"panier_total_label")
        self.panier_total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.total_hlayout.addWidget(self.panier_total_label)

        self.panier_client_container = QFrame(self.panier_container)
        self.client_form_layout = QFormLayout(self.panier_client_container)
        self.client_form_layout.setContentsMargins(0, 5, 0, 5)
        self.client_form_layout.setSpacing(8)

        self.product_quantite_2 = QLabel(self.panier_client_container)
        self.product_quantite_2.setObjectName(u"client_label_name")
        self.client_name_text = QLineEdit(self.panier_client_container)
        self.client_name_text.setObjectName(u"client_name_text")

        self.product_quantite_3 = QLabel(self.panier_client_container)
        self.product_quantite_3.setObjectName(u"client_label_num")
        self.client_number_text = QLineEdit(self.panier_client_container)
        self.client_number_text.setObjectName(u"client_number_text")

        self.client_form_layout.addRow(self.product_quantite_2, self.client_name_text)
        self.client_form_layout.addRow(self.product_quantite_3, self.client_number_text)

        self.btn_valid_shop = QPushButton(self.panier_container)
        self.btn_valid_shop.setObjectName(u"btn_valid_shop")

        self.panier_vlayout.addWidget(self.label)
        self.panier_vlayout.addWidget(self.table_panier)
        self.panier_vlayout.addWidget(self.panier_total_container)
        self.panier_vlayout.addWidget(self.panier_client_container)
        self.panier_vlayout.addWidget(self.btn_valid_shop)

        self.container_hlayout.addWidget(self.panier_container, stretch=1)
        self.page_cart_layout.addWidget(self.container, stretch=3)

        self.detail_product_container = QFrame(self.page_cart)
        self.detail_product_container.setObjectName(u"detail_product_container")
        self.detail_vlayout = QVBoxLayout(self.detail_product_container)
        self.detail_vlayout.setContentsMargins(12, 12, 12, 12)
        self.detail_vlayout.setSpacing(8)

        self.frame = QFrame(self.detail_product_container)
        self.frame_hlayout = QHBoxLayout(self.frame)
        self.frame_hlayout.setContentsMargins(0, 0, 0, 0)

        self.product_name = QLabel(self.frame)
        self.product_name.setObjectName(u"product_name")
        self.product_quantite = QLabel(self.frame)
        self.product_quantite.setObjectName(u"product_quantite")
        self.product_cell_price = QLabel(self.frame)
        self.product_cell_price.setObjectName(u"product_cell_price")

        self.frame_hlayout.addWidget(self.product_name)
        self.frame_hlayout.addWidget(self.product_quantite)
        self.frame_hlayout.addWidget(self.product_cell_price)

        self.product_description_container = QFrame(self.detail_product_container)
        self.product_description_container.setObjectName(u"product_description_container")
        self.desc_hlayout = QHBoxLayout(self.product_description_container)

        self.desctiption_text = QLabel(self.product_description_container)
        self.desctiption_text.setObjectName(u"desctiption_text")
        self.desctiption_text.setWordWrap(True)

        self.desc_hlayout.addWidget(self.desctiption_text)

        self.detail_vlayout.addWidget(self.frame)
        self.detail_vlayout.addWidget(self.product_description_container)

        self.page_cart_layout.addWidget(self.detail_product_container, stretch=1)

        # PAGE GESTION DU STOCK (INDEX 2) 
        self.page_add = QWidget()
        self.page_add_layout = QHBoxLayout(self.page_add)
        self.page_add_layout.setContentsMargins(0, 0, 0, 0)
        self.page_add_layout.setSpacing(0)

        self.submenu_sidebar = QFrame(self.page_add)
        self.submenu_sidebar.setObjectName(u"submenu_sidebar")
        self.submenu_sidebar.setFixedWidth(200)

        self.submenu_layout = QVBoxLayout(self.submenu_sidebar)
        self.submenu_layout.setContentsMargins(10, 15, 10, 15)
        self.submenu_layout.setSpacing(6)

        self.submenu_title = QLabel("Gestion des\nstocks", self.submenu_sidebar)
        self.submenu_title.setStyleSheet("color: #ffffff; font-size: 24px; font-weight: bold; padding: 5px 8px 30px 8px;")
        self.submenu_layout.addWidget(self.submenu_title)

        self.btn_sub_boutique = QPushButton("Boutique", self.submenu_sidebar)
        self.btn_sub_magasin = QPushButton("Grand Magasin", self.submenu_sidebar)
        self.btn_sub_categorie = QPushButton("Catégorie", self.submenu_sidebar)

        for btn in [self.btn_sub_boutique, self.btn_sub_magasin, self.btn_sub_categorie]:
            btn.setCheckable(True)
            btn.setStyleSheet("font-size: 20px; font-weight: bold;")
            self.submenu_layout.addWidget(btn)

        self.btn_sub_boutique.setChecked(True)

        self.submenu_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        self.submenu_layout.addItem(self.submenu_spacer)

        self.sub_stacked_widget = QStackedWidget(self.page_add)

        self.page_sub_boutique = BoutiqueWidget()
        self.page_sub_magasin = MagasinWidget()
        self.magasin_controller = MagasinController(
            view=self.page_sub_magasin, 
            boutique_controller=self.page_sub_boutique.controller
        )

        self.page_sub_categorie = CategorieWidget()
        self.categorie_controller = CategorieController(
            view=self.page_sub_categorie,
            boutique_controller=self.page_sub_boutique.controller,
            magasin_controller=self.magasin_controller
        )

        self.sub_stacked_widget.addWidget(self.page_sub_boutique)
        self.sub_stacked_widget.addWidget(self.page_sub_magasin)
        self.sub_stacked_widget.addWidget(self.page_sub_categorie)

        self.page_add_layout.addWidget(self.submenu_sidebar)
        self.page_add_layout.addWidget(self.sub_stacked_widget)

        self.setup_sub_navigation()

        #  AUTRES PAGES 
        self.page_explore = ExplorationMainWidget()  # Index 3

        self.page_account = QWidget()               # Index 4
        self.page_account_layout = QVBoxLayout(self.page_account)
        self.page_account_layout.addWidget(QLabel("<h2>Page : Profil & Compte</h2>"))

        self.page_settings = QWidget()              # Index 5
        self.page_settings_layout = QVBoxLayout(self.page_settings)
        self.page_settings_layout.addWidget(QLabel("<h2>Page : Paramètres</h2>"))

        # Ajout des pages au StackedWidget principal
        self.stacked_widget.addWidget(self.page_login)    # Index 0
        self.stacked_widget.addWidget(self.page_cart)     # Index 1
        self.stacked_widget.addWidget(self.page_add)      # Index 2
        self.stacked_widget.addWidget(self.page_explore)  # Index 3
        self.stacked_widget.addWidget(self.page_account)  # Index 4
        self.stacked_widget.addWidget(self.page_settings) # Index 5

        self.main_hlayout.addWidget(self.stacked_widget)
        MainWindow.setCentralWidget(self.centralwidget)

        # MenuBar & StatusBar
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        MainWindow.setMenuBar(self.menubar)

        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        # Initialisation de la navigation et vérification de la session
        self.setup_navigation()
        self.retranslateUi(MainWindow)
        QMetaObject.connectSlotsByName(MainWindow)

        # Auto-login au démarrage
        self.check_auto_login()

    def setup_navigation(self):
        self.nav_list = [
            (self.btn_cart, 1),
            (self.btn_add, 2),
            (self.btn_dashboard, 3),
            (self.btn_profile, 4),
            (self.btn_settings, 5)
        ]

        for btn, page_idx in self.nav_list:
            btn.clicked.connect(lambda checked, idx=page_idx, target_btn=btn: self.switch_page(target_btn, idx))

    def switch_page(self, selected_btn, page_index):
        for btn, _ in self.nav_list:
            btn.setChecked(btn == selected_btn)
        self.stacked_widget.setCurrentIndex(page_index)

    def setup_sub_navigation(self):
        self.sub_nav_list = [
            (self.btn_sub_boutique, 0),
            (self.btn_sub_magasin, 1),
            (self.btn_sub_categorie, 2)
        ]

        for btn, sub_idx in self.sub_nav_list:
            btn.clicked.connect(lambda checked, idx=sub_idx, target_btn=btn: self.switch_sub_page(target_btn, idx))

    def switch_sub_page(self, selected_btn, sub_page_index):
        for btn, _ in self.sub_nav_list:
            btn.setChecked(btn == selected_btn)
        self.sub_stacked_widget.setCurrentIndex(sub_page_index)

    # Gestion des roles
    def check_auto_login(self):
        current_file = os.path.join(os.getcwd(), "current_user.json")
        if os.path.exists(current_file):
            try:
                with open(current_file, "r", encoding="utf-8") as f:
                    user_data = json.load(f)
                if user_data:
                    self.on_login_success(user_data)
                    return
            except Exception:
                pass

        self.sidebar.hide()
        self.stacked_widget.setCurrentIndex(0)

    def on_login_success(self, user_data):
        role = user_data.get("role", "")
        self.apply_role_permissions(role)
        self.sidebar.show()

    def apply_role_permissions(self, role_str):
        role = str(role_str).strip().lower()

        # Gestton de la visibiliité pour chaque rôle
        self.btn_cart.setVisible(True)
        self.btn_add.setVisible(True)
        self.btn_dashboard.setVisible(True)
        self.btn_profile.setVisible(True)
        self.btn_settings.setVisible(True)

        if role == "caissier":
            self.btn_dashboard.setVisible(False) 
            self.btn_add.setVisible(False)   
            self.switch_page(self.btn_cart, 1) 

        elif role == "admin":
            self.btn_cart.setVisible(False)    
            self.switch_page(self.btn_add, 2)    

        elif role == "double":
            self.switch_page(self.btn_cart, 1)

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Stab Market", None))
        self.search_bar.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Rechercher un produit ...", None))
        self.btn_actualisation.setText(QCoreApplication.translate("MainWindow", u"RELOAD", None))
        self.btn_sprint.setText(QCoreApplication.translate("MainWindow", u"SPRINT", None))
        self.filter_categorie.setItemText(0, QCoreApplication.translate("MainWindow", u"Toutes les catégories", None))
        self.filter_categorie.setItemText(1, QCoreApplication.translate("MainWindow", u"Ordinateur", None))
        self.filter_categorie.setItemText(2, QCoreApplication.translate("MainWindow", u"Téléphone", None))
        self.filter_categorie.setItemText(3, QCoreApplication.translate("MainWindow", u"Écran", None))

        self.client_name_text.setText("")
        self.product_quantite_2.setText(QCoreApplication.translate("MainWindow", u"Nom Client :", None))
        self.product_quantite_3.setText(QCoreApplication.translate("MainWindow", u"Numéro :", None))
        self.btn_valid_shop.setText(QCoreApplication.translate("MainWindow", u"Valider le paiement", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Panier d'achat", None))
        self.panier_total_label.setText(QCoreApplication.translate("MainWindow", u"TOTAL: 0 FCFA", None))
        
        ___qtablewidgetitem = self.product_table.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("MainWindow", u"Nom", None))
        ___qtablewidgetitem1 = self.product_table.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("MainWindow", u"Catégorie", None))
        ___qtablewidgetitem2 = self.product_table.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("MainWindow", u"Prix Vente", None))
        ___qtablewidgetitem3 = self.product_table.horizontalHeaderItem(3)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("MainWindow", u"Prix Réduction", None))
        
        self.product_name.setText(QCoreApplication.translate("MainWindow", u"Nom : -", None))
        self.product_cell_price.setText(QCoreApplication.translate("MainWindow", u"Prix vente : -", None))
        self.product_quantite.setText(QCoreApplication.translate("MainWindow", u"Quantité : -", None))
        self.desctiption_text.setText(QCoreApplication.translate("MainWindow", u"Sélectionnez un produit pour afficher sa description.", None))