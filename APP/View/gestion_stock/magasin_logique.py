
from PySide6.QtWidgets import QTableWidgetItem, QPushButton, QHBoxLayout, QWidget, QFileDialog, QInputDialog, QMessageBox, QLabel 
from PySide6.QtCore import Qt

class MagasinController:
    def __init__(self, view, boutique_controller=None):
        self.view = view
        self.boutique_controller = boutique_controller

        # Base de données simulée pour le Grand Magasin (Stock Réserve)
        self.magasin_db = [
            {"ref": "REF001", "nom": "HP EliteBook 840", "categorie": "Ordinateur", "stock": 45, "prix_achat": 200000, "prix": 250000},
            {"ref": "REF002", "nom": "Dell XPS 13", "categorie": "Ordinateur", "stock": 15, "prix_achat": 380000, "prix": 450000},
            {"ref": "REF003", "nom": "Samsung S23 Ultra", "categorie": "Téléphone", "stock": 30, "prix_achat": 500000, "prix": 600000},
            {"ref": "REF006", "nom": "MacBook Pro M3", "categorie": "Ordinateur", "stock": 10, "prix_achat": 1100000, "prix": 1350000},
        ]

        self.connect_signals()
        self.load_data()

    def connect_signals(self):
        self.view.search_input.textChanged.connect(self.filter_products)
        self.view.combo_filter.currentTextChanged.connect(self.filter_products)
        self.view.btn_add_product.clicked.connect(self.on_add_simple)
        self.view.btn_import_file.clicked.connect(self.on_import_file)

    def load_data(self):
        self.filter_products()

    def filter_products(self):
        search_text = self.view.search_input.text().strip().lower()
        selected_cat = self.view.combo_filter.currentText()

        filtered_list = []
        for p in self.magasin_db:
            match_search = (search_text in p["ref"].lower()) or (search_text in p["nom"].lower())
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

            table.setItem(row, 0, QTableWidgetItem(prod["ref"]))
            table.setItem(row, 1, QTableWidgetItem(prod["nom"]))
            table.setItem(row, 2, QTableWidgetItem(prod["categorie"]))
            
            item_stock = QTableWidgetItem(str(prod["stock"]))
            item_stock.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 3, item_stock)

            item_pa = QTableWidgetItem(f"{prod['prix_achat']:,} FCFA".replace(",", " "))
            item_pa.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 4, item_pa)

            item_pv = QTableWidgetItem(f"{prod['prix']:,} FCFA".replace(",", " "))
            item_pv.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 5, item_pv)

            # Bouton Transfert vers Boutique
            btn_transfer = QPushButton("Vers Boutique")
            btn_transfer.setStyleSheet("background-color: #087fc9; color: white; border: none; border-radius: 4px; padding: 3px 8px;")
            btn_transfer.clicked.connect(lambda _, p=prod: self.transfer_to_boutique(p))

            cell_widget = QWidget()
            cell_layout = QHBoxLayout(cell_widget)
            cell_layout.addWidget(btn_transfer)
            cell_layout.setContentsMargins(2, 2, 2, 2)
            cell_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            table.setCellWidget(row, 6, cell_widget)

    def transfer_to_boutique(self, product):
        """ Transfert une quantité du Grand Magasin vers la Boutique """
        if product["stock"] <= 0:
            QMessageBox.warning(self.view, "Stock épuisé", "Ce produit n'a plus de stock disponible dans le grand magasin.")
            return

        qty, ok = QInputDialog.getInt(
            self.view,
            "Transfert vers la Boutique",
            f"Quantité à envoyer en boutique pour '{product['nom']}' (Disponible : {product['stock']}) :",
            value=1, min=1, max=product["stock"]
        )

        if ok and qty > 0:
            # 1. Déduire du Grand Magasin
            product["stock"] -= qty

            # 2. Ajouter dans le contrôleur de la boutique s'il est relié
            if self.boutique_controller:
                # Chercher si le produit existe déjà en boutique
                boutique_prod = next((p for p in self.boutique_controller.products_db if p["ref"] == product["ref"]), None)
                if boutique_prod:
                    boutique_prod["stock"] += qty
                else:
                    # Création du produit dans la boutique
                    new_b_prod = {
                        "ref": product["ref"],
                        "nom": product["nom"],
                        "categorie": product["categorie"],
                        "stock": qty,
                        "prix": product["prix"],
                        "seuil_alerte": 2
                    }
                    self.boutique_controller.products_db.append(new_b_prod)

                # Rafraîchir l'affichage boutique
                self.boutique_controller.filter_products()

            QMessageBox.information(self.view, "Succès", f"{qty} unité(s) transférée(s) en boutique avec succès.")
            self.filter_products()

    def update_kpis(self):
        total_ref = len(self.magasin_db)
        total_units = sum(p["stock"] for p in self.magasin_db)
        valeur_totale = sum(p["stock"] * p["prix_achat"] for p in self.magasin_db)

        self.view.card_total.findChild(QLabel, "kpiValue").setText(str(total_ref))
        self.view.card_stock_total.findChild(QLabel, "kpiValue").setText(str(total_units))
        self.view.card_valeur.findChild(QLabel, "kpiValue").setText(f"{valeur_totale:,} FCFA".replace(",", " "))

    def on_add_simple(self):
        """ Stub pour la modal d'ajout manuel simple """
        print("[MagasinLogique] Action d'ajout d'un produit manuel...")

    def on_import_file(self):
        """ Sélection d'un fichier Excel ou CSV """
        file_path, _ = QFileDialog.getOpenFileName(
            self.view,
            "Sélectionner un fichier de stock",
            "",
            "Fichiers de données (*.xlsx *.csv)"
        )
        if file_path:
            print(f"[MagasinLogique] Fichier sélectionné : {file_path}")