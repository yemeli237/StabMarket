
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QAbstractItemView, QDialog
from PySide6.QtCore import Qt
from gestion_stock.dialog_edit_produit import DialogEditProduit

class BoutiqueController:
    def __init__(self, view):
        self.view = view

        self.products_db = [
            {"ref": "REF001", "nom": "HP EliteBook 840", "categorie": "Ordinateur", "stock": 12, "prix": 250000, "seuil_alerte": 5},
            {"ref": "REF002", "nom": "Dell XPS 13", "categorie": "Ordinateur", "stock": 2, "prix": 450000, "seuil_alerte": 3},
            {"ref": "REF003", "nom": "Samsung S23 Ultra", "categorie": "Téléphone", "stock": 8, "prix": 600000, "seuil_alerte": 4},
            {"ref": "REF004", "nom": "Écran LG 27 pouce 4K", "categorie": "Écran", "stock": 1, "prix": 180000, "seuil_alerte": 2},
            {"ref": "REF005", "nom": "iPhone 15 Pro", "categorie": "Téléphone", "stock": 15, "prix": 750000, "seuil_alerte": 5},
        ]

        self.connect_signals()
        self.load_data()

    def connect_signals(self):
        """ Assigne les événements """
        self.view.search_input.textChanged.connect(self.filter_products)
        self.view.combo_filter.currentTextChanged.connect(self.filter_products)
        self.view.btn_add_product.clicked.connect(self.on_add_product_clicked)

        # Clic ou double-clic sur une cellule de la table
        self.view.table_products.cellDoubleClicked.connect(self.on_cell_double_clicked)

    def load_data(self):
        self.filter_products()

    def filter_products(self):
        search_text = self.view.search_input.text().strip().lower()
        selected_cat = self.view.combo_filter.currentText()

        filtered_list = []
        for p in self.products_db:
            match_search = (search_text in p["ref"].lower()) or (search_text in p["nom"].lower() ) or (search_text in p["categorie"].lower())
            match_cat = (selected_cat == "Toutes les catégories") or (p["categorie"] == selected_cat)

            if match_search and match_cat:
                filtered_list.append(p)

        self.populate_table(filtered_list)
        self.update_kpis()

    def populate_table(self, products):
        table = self.view.table_products
        table.setRowCount(0)

        for row, prod in enumerate(products):
            table.insertRow(row)

            # Stocker la référence dans le premier Item pour pouvoir la retrouver facilement
            item_ref = QTableWidgetItem(prod["ref"])
            item_ref.setData(Qt.ItemDataRole.UserRole, prod["ref"])
            
            table.setItem(row, 0, item_ref)
            table.setItem(row, 1, QTableWidgetItem(prod["nom"]))
            table.setItem(row, 2, QTableWidgetItem(prod["categorie"]))
            
            item_stock = QTableWidgetItem(str(prod["stock"]))
            item_stock.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 3, item_stock)

            item_prix = QTableWidgetItem(f"{prod['prix']:,} FCFA".replace(",", " "))
            item_prix.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 4, item_prix)

            # Statut du stock
            if prod["stock"] == 0:
                statut_text = "Rupture"
            elif prod["stock"] <= prod["seuil_alerte"]:
                statut_text = "Stock Faible"
            else:
                statut_text = "En Stock"
                
            item_statut = QTableWidgetItem(statut_text)
            item_statut.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 5, item_statut)

            # Bouton Modifier
            btn_action = QPushButton("Modifier")
            btn_action.setStyleSheet("background-color: #303030; color: #087fc9; border: 1px solid #414141; border-radius: 4px; padding: 2px 8px;")
            btn_action.clicked.connect(lambda _, p=prod: self.open_edit_dialog(p))

            cell_widget = QWidget()
            cell_layout = QHBoxLayout(cell_widget)
            cell_layout.addWidget(btn_action)
            cell_layout.setContentsMargins(4, 2, 4, 2)
            cell_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            table.setCellWidget(row, 6, cell_widget)

    def on_cell_double_clicked(self, row, column):
        """ Récupère la référence du produit cliqué et ouvre la modal d'édition """
        item_ref = self.view.table_products.item(row, 0)
        if item_ref:
            ref = item_ref.data(Qt.ItemDataRole.UserRole)
            product = next((p for p in self.products_db if p["ref"] == ref), None)
            if product:
                self.open_edit_dialog(product)

    def open_edit_dialog(self, product):
        """ Ouvre la fenêtre modale de modification """
        dialog = DialogEditProduit(product, parent=self.view)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_updated_data()
            
            # Mise à jour dans la liste source
            for idx, p in enumerate(self.products_db):
                if p["ref"] == updated_data["ref"]:
                    self.products_db[idx] = updated_data
                    break
            
            # Rafraîchissement de l'affichage et des statistiques
            self.filter_products()

    def update_kpis(self):
        total_references = len(self.products_db)
        alert_count = sum(1 for p in self.products_db if p["stock"] <= p["seuil_alerte"])
        valeur_totale = sum(p["stock"] * p["prix"] for p in self.products_db)

        self.view.card_total.findChild(QLabel, "kpiValue").setText(str(total_references))
        self.view.card_alert.findChild(QLabel, "kpiValue").setText(str(alert_count))
        self.view.card_valeur.findChild(QLabel, "kpiValue").setText(f"{valeur_totale:,} FCFA".replace(",", " "))

    def on_add_product_clicked(self):
        print("[BoutiqueLogique] Création produit...")