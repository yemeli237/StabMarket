import os
import sys
from pathlib import Path
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent.parent / 'test'))
import test_app.test_logique as test

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QTableWidgetItem, QDialog
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor
from gestion_stock.dialog_edit_produit import DialogEditProduit
import test_app.test_boutique as boutique


class BoutiqueController:
    def __init__(self, view):
        self.view = view
        self.products_db = []
        self.data = None 
        
        # Timer (Debounce) pour la recherche
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(200)
        self.search_timer.timeout.connect(self.filter_products)

        self.connect_signals()


    def connect_signals(self):
        self.view.search_input.textChanged.connect(lambda: self.search_timer.start())
        self.view.combo_filter.currentTextChanged.connect(self.filter_products)
        
        if hasattr(self.view, 'combo_status'):
            self.view.combo_status.currentTextChanged.connect(self.filter_products)

        self.view.btn_add_product.clicked.connect(self.on_add_product_clicked)
        self.view.table_products.cellDoubleClicked.connect(self.on_cell_double_clicked)

        if hasattr(self.view, 'btn_refresh'):
            self.view.btn_refresh.clicked.connect(self.charger_donnees_excel)

    def charger_donnees_excel(self):
        df = test.charger_fichier_excel(parent=self.view)
        if df is not None and not df.empty:
            self.data = df
            self.products_db = self._dataframe_to_products(df)
            self._update_categories_combo()
            self._update_status_combo()
        else:
            self.data = None
            self.products_db = []
        
        self.populate_table(self.products_db)
        self.load_data()

    def _dataframe_to_products(self, df: pd.DataFrame) -> list[dict]:
        df.columns = [str(col).strip().lower() for col in df.columns]

        products = []
        for idx, row in df.iterrows():
            ref_val = row.get("id")
            ref = str(ref_val).strip() if pd.notna(ref_val) and str(ref_val).strip() else f"REF{idx+1:03d}"
            
            # Extraction et formatage de la date
            date_val = row.get("date")
            if pd.notna(date_val):
                if isinstance(date_val, pd.Timestamp):
                    date_str = date_val.strftime("%Y-%m-%d")
                else:
                    date_str = str(date_val).split(" ")[0].strip()
            else:
                date_str = "-"

            nom = str(row.get("nom", "Produit inconnu")).strip()
            categorie = str(row.get("categorie", "Divers")).strip()
            description = str(row.get("description", "")).strip()

            try:
                stock = int(float(row.get("quantite", 0))) if pd.notna(row.get("quantite")) else 0
            except (ValueError, TypeError):
                stock = 0

            try:
                prix_vente = int(float(row.get("prix_v", 0))) if pd.notna(row.get("prix_v")) else 0
            except (ValueError, TypeError):
                prix_vente = 0

            try:
                prix_achat = int(float(row.get("prix", 0))) if pd.notna(row.get("prix")) else 0
            except (ValueError, TypeError):
                prix_achat = 0

            try:
                prix_reduc = int(float(row.get("prix_reduc", 0))) if pd.notna(row.get("prix_reduc")) else 0
            except (ValueError, TypeError):
                prix_reduc = 0

            try:
                seuil_alerte = int(float(row.get("seuil alerte", 5))) if pd.notna(row.get("seuil alerte")) else 5
            except (ValueError, TypeError):
                seuil_alerte = 5

            if stock == 0:
                statut_text = "Rupture"
            elif stock <= seuil_alerte:
                statut_text = "Stock Faible"
            else:
                statut_text = "En Stock"

            products.append({
                "ref": ref,
                "date": date_str,
                "nom": nom,
                "categorie": categorie,
                "stock": stock,
                "prix": prix_vente,
                "prix_achat": prix_achat,
                "prix_reduc": prix_reduc,
                "description": description,
                "seuil_alerte": seuil_alerte,
                "statut_text": statut_text
            })

        return products

    def _update_categories_combo(self):
        if hasattr(self.view, 'combo_filter'):
            categories = []
            try:
                data_json = test.charger_categories_json()
                categories = [cat.get("nom_categorie") for cat in data_json.get("categories", []) if cat.get("nom_categorie")]
            except Exception:
                categories = []
            
            # Fallback si le JSON ne retourne pas de catégories
            if not categories and self.data is not None and "categorie" in self.data.columns:
                categories = [str(c) for c in self.data["categorie"].unique() if pd.notna(c)]
            
            # Si aucune source n'a fourni de catégories, on extrait de la base produits
            if not categories and self.products_db:
                categories = list({p["categorie"] for p in self.products_db if p.get("categorie")})

            self.view.combo_filter.blockSignals(True)
            self.view.combo_filter.clear()
            self.view.combo_filter.addItem("Toutes les catégories")
            self.view.combo_filter.addItems(sorted(categories))
            self.view.combo_filter.blockSignals(False)

    def _update_status_combo(self):
        if hasattr(self.view, 'combo_status'):
            self.view.combo_status.blockSignals(True)
            self.view.combo_status.clear()
            self.view.combo_status.addItems([
                "Tous les statuts",
                "En Stock",
                "Stock Faible",
                "Rupture"
            ])
            self.view.combo_status.blockSignals(False)

    def load_data(self):
        self.filter_products()

    def filter_products(self):
        search_text = self.view.search_input.text().strip().lower()
        selected_cat = self.view.combo_filter.currentText()
        
        selected_statut = "Tous les statuts"
        if hasattr(self.view, 'combo_status'):
            selected_statut = self.view.combo_status.currentText()

        table = self.view.table_products
        table.setUpdatesEnabled(False)

        for row in range(table.rowCount()):
            item_ref = table.item(row, 0)
            if not item_ref:
                continue

            ref = item_ref.data(Qt.ItemDataRole.UserRole)
            p = next((prod for prod in self.products_db if prod["ref"] == ref), None)

            if not p:
                continue

            match_search = (
                (search_text in p["ref"].lower()) or 
                (search_text in p["date"].lower()) or 
                (search_text in p["nom"].lower()) or 
                (search_text in p["categorie"].lower()) or
                (search_text in p["statut_text"].lower())
            )
            match_cat = (selected_cat == "Toutes les catégories") or (p["categorie"] == selected_cat)
            match_statut = (selected_statut == "Tous les statuts") or (p["statut_text"] == selected_statut)

            table.setRowHidden(row, not (match_search and match_cat and match_statut))

        table.setUpdatesEnabled(True)
        self.update_kpis()

    def populate_table(self, products):
        table = self.view.table_products
        table.setUpdatesEnabled(False)
        table.setRowCount(0)

        for row, prod in enumerate(products):
            table.insertRow(row)

            # 0. ID / Référence
            item_ref = QTableWidgetItem(prod["ref"])
            item_ref.setData(Qt.ItemDataRole.UserRole, prod["ref"])
            table.setItem(row, 0, item_ref)

            # 1. Date
            item_date = QTableWidgetItem(prod.get("date", "-"))
            item_date.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 1, item_date)

            # 2. Nom
            table.setItem(row, 2, QTableWidgetItem(prod["nom"]))

            # 3. Catégorie
            table.setItem(row, 3, QTableWidgetItem(prod["categorie"]))

            # 4. Prix Achat
            item_p_achat = QTableWidgetItem(f"{prod['prix_achat']:,} FCFA".replace(",", " "))
            item_p_achat.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 4, item_p_achat)

            # 5. Prix Vente
            item_p_vente = QTableWidgetItem(f"{prod['prix']:,} FCFA".replace(",", " "))
            item_p_vente.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 5, item_p_vente)

            # 6. Prix Réduit
            item_p_reduc = QTableWidgetItem(f"{prod['prix_reduc']:,} FCFA".replace(",", " "))
            item_p_reduc.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 6, item_p_reduc)

            # 7. Quantité / Stock
            item_stock = QTableWidgetItem(str(prod["stock"]))
            item_stock.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if prod["stock"] <= prod["seuil_alerte"]:
                item_stock.setForeground(QColor("#ff4d4f"))
                font = item_stock.font()
                font.setBold(True)
                item_stock.setFont(font)
            table.setItem(row, 7, item_stock)

            # 8. Seuil Alerte
            item_seuil = QTableWidgetItem(str(prod["seuil_alerte"]))
            item_seuil.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 8, item_seuil)

            # 9. Statut
            item_statut = QTableWidgetItem(prod["statut_text"])
            item_statut.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if prod["statut_text"] == "Rupture":
                item_statut.setForeground(QColor("#ff4d4f"))
            elif prod["statut_text"] == "Stock Faible":
                item_statut.setForeground(QColor("#faad14"))
            table.setItem(row, 9, item_statut)

            # 10. Actions (Bouton Modifier)
            btn_action = QPushButton("Modifier")
            btn_action.setStyleSheet(
                "background-color: #303030; color: #087fc9; border: 1px solid #414141; border-radius: 4px; padding: 2px 8px;"
            )
            btn_action.clicked.connect(lambda _, p=prod: self.open_edit_dialog(p))

            cell_widget = QWidget()
            cell_layout = QHBoxLayout(cell_widget)
            cell_layout.addWidget(btn_action)
            cell_layout.setContentsMargins(4, 2, 4, 2)
            cell_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            table.setCellWidget(row, 10, cell_widget)

        table.setUpdatesEnabled(True)

    def on_cell_double_clicked(self, row, column):
        item_ref = self.view.table_products.item(row, 0)
        if item_ref:
            ref = item_ref.data(Qt.ItemDataRole.UserRole)
            product = next((p for p in self.products_db if p["ref"] == ref), None)
            if product:
                self.open_edit_dialog(product)

    def open_edit_dialog(self, product):
        dialog = DialogEditProduit(product, parent=self.view)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_updated_data()

            if not getattr(dialog, 'action_effectuee', False):
                boutique.enregistrer_modification_produit(updated_data)

            stock = updated_data.get("stock", 0)
            seuil = updated_data.get("seuil_alerte", 5)
            if stock == 0:
                updated_data["statut_text"] = "Rupture"
            elif stock <= seuil:
                updated_data["statut_text"] = "Stock Faible"
            else:
                updated_data["statut_text"] = "En Stock"

            if getattr(dialog, 'action_effectuee', False):
                # En cas de transfert/retrait, recharge tout depuis Excel pour synchroniser le stock exact
                self.charger_donnees_excel()
            else:
                for idx, p in enumerate(self.products_db):
                    if str(p.get("ref")) == str(updated_data.get("ref")):
                        self.products_db[idx] = updated_data
                        break
                
                self.populate_table(self.products_db)
                self.filter_products()

    def update_kpis(self):
        total_references = len(self.products_db)
        alert_count = sum(1 for p in self.products_db if p["stock"] <= p["seuil_alerte"])
        valeur_totale = sum(p["stock"] * p["prix"] for p in self.products_db)

        self.view.card_total.findChild(QLabel, "kpiValue").setText(str(total_references))
        self.view.card_alert.findChild(QLabel, "kpiValue").setText(str(alert_count))
        self.view.card_valeur.findChild(QLabel, "kpiValue").setText(f"{valeur_totale:,} FCFA".replace(",", " "))

    def on_add_product_clicked(self):
        self.charger_donnees_excel()