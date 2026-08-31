from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QAbstractItemView
)

from gestion_stock.boutique_logique import BoutiqueController


class BoutiqueWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
        # Instanciation du contrôleur
        self.controller = BoutiqueController(self)

        # Chargement des données différé d'un cycle Qt pour éviter le crash au setupUi
        QTimer.singleShot(0, self.controller.charger_donnees_excel)

    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(15, 15, 15, 15)
        self.main_layout.setSpacing(15)
    
        # 1. KPIs
        self.setup_kpi_cards()

        # 2. Barre d'outils
        self.setup_toolbar()

        # 3. Tableau des produits
        self.setup_table()

        # Styles
        self.apply_styles()

    def setup_kpi_cards(self):
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)

        self.card_total = self._create_card("Total Produits", "0", "#087fc9")
        self.card_alert = self._create_card("Alerte Stock", "0", "#e74c3c")
        self.card_valeur = self._create_card("Valeur Stock", "0 FCFA", "#2ecc71")

        kpi_layout.addWidget(self.card_total)
        kpi_layout.addWidget(self.card_alert)
        kpi_layout.addWidget(self.card_valeur)

        self.main_layout.addLayout(kpi_layout)

    def _create_card(self, title, value, color_accent):
        card = QFrame()
        card.setObjectName("kpiCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 10, 15, 10)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: #aaaaaa; font-size: 12px; font-weight: bold;")
        
        lbl_value = QLabel(value)
        lbl_value.setObjectName("kpiValue")
        lbl_value.setStyleSheet(f"color: {color_accent}; font-size: 20px; font-weight: bold;")

        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        return card

    def setup_toolbar(self):
        toolbar_frame = QFrame()
        toolbar_frame.setObjectName("toolbarFrame")
        layout = QHBoxLayout(toolbar_frame)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)

        # Recherche
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher dans la boutique...")
        self.search_input.setObjectName("searchBoutique")

        # Filtres
        self.combo_filter = QComboBox()
        self.combo_filter.addItems(["Toutes les catégories"])

        self.combo_status = QComboBox()
        self.combo_status.addItems([
            "Tous les statuts",
            "En Stock",
            "Stock Faible",
            "Rupture"
        ])

        # Boutons
        self.btn_refresh = QPushButton("Actualiser")
        self.btn_refresh.setObjectName("btnRefresh")

        self.btn_add_product = QPushButton("+ Nouveau Produit")
        self.btn_add_product.setObjectName("btnAddProduct")

        layout.addWidget(self.combo_filter)
        layout.addWidget(self.combo_status)
        layout.addWidget(self.search_input, stretch=1)
        layout.addWidget(self.btn_refresh)
        layout.addWidget(self.btn_add_product)

        self.main_layout.addWidget(toolbar_frame)

    def setup_table(self):
        self.table_products = QTableWidget()
        self.table_products.setObjectName("boutiqueTable")
        
        # En-têtes (11 colonnes)
        headers = [
            "ID", 
            "Date",
            "Nom du Produit", 
            "Catégorie", 
            "Prix Achat", 
            "Prix Vente", 
            "Prix Réduit", 
            "Quantité", 
            "Seuil Alerte", 
            "Statut", 
            "Actions"
        ]
        self.table_products.setColumnCount(len(headers))
        self.table_products.setHorizontalHeaderLabels(headers)

        header = self.table_products.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents) # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents) # Date
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents) # Quantité
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents) # Seuil Alerte

        self.table_products.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_products.setAlternatingRowColors(True)

        self.main_layout.addWidget(self.table_products)

    def apply_styles(self):
        self.setStyleSheet("""
            #kpiCard {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            #toolbarFrame {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            #searchBoutique, QComboBox {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 6px;
                padding: 6px 12px;
                min-height: 28px;
            }
            #searchBoutique:focus, QComboBox:focus {
                border: 1px solid #087fc9;
            }
            #btnRefresh {
                background-color: #303030;
                color: #ffffff;
                font-weight: bold;
                border: 1px solid #414141;
                border-radius: 6px;
                padding: 6px 14px;
                min-height: 28px;
            }
            #btnRefresh:hover { 
                background-color: #3d3d3d; 
                border-color: #555555;
            }
            #btnRefresh:pressed { 
                background-color: #252525; 
            }
            #btnAddProduct {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                min-height: 28px;
            }
            #btnAddProduct:hover { background-color: #0b91df; }
            #btnAddProduct:pressed { background-color: #066ba8; }

            #boutiqueTable {
                background-color: #252525;
                color: #ffffff;
                border: 1px solid #333333;
                border-radius: 8px;
                gridline-color: #333333;
            }
            #boutiqueTable::item { padding: 6px; }
            #boutiqueTable::item:alternate { background-color: #2c2c2c; }
        """)