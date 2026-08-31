import json
import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QComboBox, QPushButton, QTableWidget, QHeaderView, QFrame, QAbstractItemView
)

class MagasinWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.setup_ui()
        self.apply_styles()

    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(15, 15, 15, 15)
        self.main_layout.setSpacing(15)

        self.setup_kpis()
        self.setup_toolbar()
        self.setup_table()

        self.load_categories_in_combo()

    def setup_kpis(self):
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(12)

        self.card_total = self._create_card("Total Références Magasin", "0", "#087fc9")
        self.card_stock_total = self._create_card("Unités en Reserve", "0", "#f39c12")
        self.card_valeur = self._create_card("Valeur Stock Dépôt", "0 FCFA", "#2ecc71")

        kpi_layout.addWidget(self.card_total)
        kpi_layout.addWidget(self.card_stock_total)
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

        self.combo_filter = QComboBox()
        self.combo_filter.addItem("Toutes les catégories")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher dans le Grand Magasin...")

        self.btn_import_file = QPushButton("📁 Importer (XLSX/CSV)")
        self.btn_import_file.setObjectName("btnImport")

        self.btn_add_product = QPushButton("+ Ajouter au Magasin")
        self.btn_add_product.setObjectName("btnAdd")

        layout.addWidget(self.combo_filter)
        layout.addWidget(self.search_input, stretch=1)
        layout.addWidget(self.btn_import_file)
        layout.addWidget(self.btn_add_product)

        self.main_layout.addWidget(toolbar_frame)

    def setup_table(self):
        self.table_products = QTableWidget()
        self.table_products.setObjectName("magasinTable")
        
        # Ajout de la colonne "Actions" pour héberger le bouton de retrait
        headers = ["ID", "Nom du Produit", "Catégorie", "Stock Magasin", "Prix Achat", "Prix Vente", "Transfert Boutique", "Actions"]
        self.table_products.setColumnCount(len(headers))
        self.table_products.setHorizontalHeaderLabels(headers)

        header = self.table_products.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)

        self.table_products.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_products.setAlternatingRowColors(True)

        self.main_layout.addWidget(self.table_products)

    def charger_categories_depuis_json(self, json_filename="categories_summary.json"):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        json_path = os.path.join(base_dir, json_filename)

        if not os.path.exists(json_path):
            print(f"[WARNING] Le fichier {json_path} est introuvable.")
            return []

        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            categories = [cat["nom_categorie"] for cat in data.get("categories", []) if "nom_categorie" in cat]
            return categories
        except Exception as e:
            print(f"[ERROR] Erreur lors de la lecture des catégories : {e}")
            return []

    def load_categories_in_combo(self):
        self.combo_filter.clear()
        self.combo_filter.addItem("Toutes les catégories")

        categories_dynamiques = self.charger_categories_depuis_json("categories_summary.json")

        if categories_dynamiques:
            self.combo_filter.addItems(categories_dynamiques)
        else:
            self.combo_filter.addItems(["Ordinateur", "Téléphone", "Écran", "ACCESSOIRES LAPTOP"])

    def apply_styles(self):
        self.setStyleSheet("""
            #kpiCard, #toolbarFrame {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            QLineEdit, QComboBox {
                background-color: #303030;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 6px;
                padding: 6px 12px;
                min-height: 28px;
            }
            QLineEdit:focus, QComboBox:focus { border: 1px solid #087fc9; }
            
            #btnImport {
                background-color: #27ae60;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                min-height: 28px;
            }
            #btnImport:hover { background-color: #2ecc71; }

            #btnAdd {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                min-height: 28px;
            }
            #btnAdd:hover { background-color: #0b91df; }

            #magasinTable {
                background-color: #252525;
                color: #ffffff;
                border: 1px solid #333333;
                border-radius: 8px;
                gridline-color: #333333;
            }
            #magasinTable::item { padding: 6px; }
            #magasinTable::item:alternate { background-color: #2c2c2c; }
        """)