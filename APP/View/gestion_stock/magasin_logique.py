from PySide6.QtCore import Qt
import os
import pandas as pd
import sys

from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent /"gestion_stock"))
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QComboBox, QPushButton, QTableWidget, QHeaderView, QFrame, 
    QAbstractItemView, QTableWidgetItem, QFileDialog, QInputDialog, 
    QMessageBox, QDialog, QDoubleSpinBox, QSpinBox, QTextEdit, QFormLayout
)
from pathlib import Path
import ajouter as ajouter
from dialogue_edit_magasin import DialogAddProduitMagasin, DialogEditProduit, DialogTransfertProduit
import test_app.test_magazin as test_magazin
from boutique_logique import BoutiqueController
from categorie_logique import CategorieController
import test_app.test_logique as test

class AddProductDialog(QDialog): # Classe pour l'enregistrement d'un prodiut
    def __init__(self, categories=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ajouter un nouveau produit au magasin")
        self.resize(480, 520)
        self.setStyleSheet("background-color: #1e1e1e; color: #ffffff;")

        
        # Liste des categories par deaut
        self.categories = categories or ["Ordinateur", "Téléphone", "Écran", "Accessoires"]
        self.product_data = None
        
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # En-tête
        lbl_title = QLabel("Nouveau Produit (Grand Magasin)")
        lbl_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #087fc9;")
        layout.addWidget(lbl_title)

        # Formulaire
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame { background-color: #2b2b2b; border-radius: 8px; padding: 10px; }
            QLabel { color: #cccccc; font-weight: bold; }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
                background-color: #181818;
                color: #ffffff;
                border: 1px solid #444444;
                border-radius: 4px;
                padding: 6px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {
                border: 1px solid #087fc9;
            }
        """)
        form_layout = QFormLayout(form_frame)
        form_layout.setSpacing(10)

        # Nom
        self.txt_nom = QLineEdit()
        self.txt_nom.setPlaceholderText("Ex: HP EliteBook 840")
        form_layout.addRow("Nom du produit * :", self.txt_nom)

        # Catégorie
        self.cmb_categorie = QComboBox()
        self.cmb_categorie.addItems(self.categories)
        form_layout.addRow("Catégorie * :", self.cmb_categorie)

        # Prix d'achat
        self.spn_prix_achat = QDoubleSpinBox()
        self.spn_prix_achat.setRange(0, 500_000_000)
        self.spn_prix_achat.setSuffix(" FCFA")
        self.spn_prix_achat.setDecimals(0)
        form_layout.addRow("Prix d'achat * :", self.spn_prix_achat)

        # Prix de vente
        self.spn_prix_vente = QDoubleSpinBox()
        self.spn_prix_vente.setRange(0, 500_000_000)
        self.spn_prix_vente.setSuffix(" FCFA")
        self.spn_prix_vente.setDecimals(0)
        form_layout.addRow("Prix de vente * :", self.spn_prix_vente)

        # Prix de réduction (accepté pour négociation)
        self.spn_prix_reduction = QDoubleSpinBox()
        self.spn_prix_reduction.setRange(0, 500_000_000)
        self.spn_prix_reduction.setSuffix(" FCFA")
        self.spn_prix_reduction.setDecimals(0)
        self.spn_prix_reduction.setToolTip("Prix plancher négociable avec le client.")
        form_layout.addRow("Prix de réduction :", self.spn_prix_reduction)

        # Quantité
        self.spn_quantite = QSpinBox()
        self.spn_quantite.setRange(1, 1_000_000)
        self.spn_quantite.setValue(1)
        form_layout.addRow("Quantité initiale * :", self.spn_quantite)

        # Description
        self.txt_description = QTextEdit()
        self.txt_description.setPlaceholderText("Description courte ou caractéristiques...")
        self.txt_description.setMaximumHeight(70)
        form_layout.addRow("Description :", self.txt_description)

        layout.addWidget(form_frame)

        # Boutons d'action
        btn_box = QHBoxLayout()
        btn_box.addStretch()

        btn_cancel = QPushButton("Annuler")
        btn_cancel.setStyleSheet("""
            QPushButton { background-color: #444444; color: #ffffff; padding: 6px 14px; border-radius: 4px; border: none; }
            QPushButton:hover { background-color: #555555; }
        """)
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("Enregistrer")
        btn_save.setStyleSheet("""
            QPushButton { background-color: #27ae60; color: #ffffff; font-weight: bold; padding: 6px 14px; border-radius: 4px; border: none; }
            QPushButton:hover { background-color: #2ecc71; }
        """)
        btn_save.clicked.connect(self.validate_and_save)

        btn_box.addWidget(btn_cancel)
        btn_box.addWidget(btn_save)
        layout.addLayout(btn_box)

    def validate_and_save(self):
        nom = self.txt_nom.text().strip()
        prix_achat = self.spn_prix_achat.value()
        prix_vente = self.spn_prix_vente.value()
        prix_reduction = self.spn_prix_reduction.value()

        if not nom:
            QMessageBox.warning(self, "Champ obligatoire", "Veuillez renseigner le nom du produit.")
            self.txt_nom.setFocus()
            return

        if prix_vente <= 0:
            QMessageBox.warning(self, "Prix invalide", "Le prix de vente doit être supérieur à 0 FCFA.")
            self.spn_prix_vente.setFocus()
            return

        if prix_vente < prix_achat:
            reply = QMessageBox.question(
                self, "Avertissement Marge", 
                "Le prix de vente est inférieur au prix d'achat. Confirmer l'enregistrement ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

        if prix_reduction == 0:
            prix_reduction = prix_vente
        elif prix_reduction > prix_vente:
            QMessageBox.warning(self, "Prix incohérent", "Le prix de réduction ne peut dépasser le prix de vente.")
            self.spn_prix_reduction.setFocus()
            return
        

        self.product_data = {
            "nom": nom,
            "categorie": self.cmb_categorie.currentText(),
            "prix": int(prix_achat),
            "prix_v": int(prix_vente),
            "prix_reduc": int(prix_reduction),
            "Quantite": self.spn_quantite.value(),
            "description": self.txt_description.toPlainText().strip()
            
        }
        ajouter.enregistrer_dans_excel(self.product_data,"C:/Users/PPS/projet/ok/produit_stock.xlsx",ajouter.identifiant())
        self.accept()



    def get_data(self) -> dict:
        return self.product_data



import json
import os
import pandas as pd
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidgetItem,
    QWidget,
)


class MagasinController:

    categories_changed = Signal()

    def __init__(self, view, boutique_controller=None):
        self.view = view
        self.boutique_controller = boutique_controller
        self.categorie_controller = CategorieController
        self.magasin_db = []

        # Chargement automatique des données depuis chemin_magazin.json dans APP/View/
        self.load_magasin_from_json()

        self.connect_signals()
        self.load_data()

    def get_excel_path_from_json(self):
        """Lit le fichier chemin_magazin.json situé dans APP/View/."""
        # __file__ = APP/View/gestion_stock/magasin_logique.py
        # Remonte de 2 niveaux vers APP/View/
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        json_path = os.path.join(base_dir, "chemin_magazin.json")

        if os.path.exists(json_path):
            try:
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    chemin = data.get("chemin_acces")
                    if chemin and os.path.exists(chemin):
                        return chemin
            except Exception as e:
                print(f"[MagasinLogique] Erreur lecture JSON : {e}")
        return None

    def load_magasin_from_json(self):
        """Charge et mappe les données du fichier Excel dans magasin_db."""
        excel_path = self.get_excel_path_from_json()

        if not excel_path:
            print("[MagasinLogique] Aucun chemin valide trouvé dans chemin_magazin.json")
            self.magasin_db = []
            return

        try:
            df = pd.read_excel(excel_path)
            # Remplacement des NaN
            df = df.fillna(
                {
                    "Numero": 0,
                    "Nom": "",
                    "categorie": "Général",
                    "Prix": 0,
                    "Prix_v": 0,
                    "Prix_reduc": 0,
                    "Quantite": 0,
                    "Id": "",
                    "Date": "",
                    "description": "",
                }
            )

            self.magasin_db = []
            for _, row in df.iterrows():
                # Conversion et formatage propre de la date
                raw_date = row.get("Date", "")
                if pd.notna(raw_date) and str(raw_date).strip() != "":
                    date_str = str(raw_date).split(" ")[0]
                else:
                    date_str = ""

                # Mapping des colonnes du fichier Excel (Numéro et Description ignorés pour la table)
                item = {
                    "identifiant": str(row.get("Id", "")),
                    "nom": str(row.get("Nom", "")),
                    "categorie": str(row.get("categorie", "Général")),
                    "prix_achat": int(row.get("Prix", 0)),
                    "prix_vente": int(row.get("Prix_v", 0)),
                    "prix_reduction": int(row.get("Prix_reduc", 0)),
                    "stock": int(row.get("Quantite", 0)),
                    "date": date_str,
                    "description": str(row.get("description", "")),
                    "ref": str(row.get("Id", "")),
                }
                self.magasin_db.append(item)

            print(f"[MagasinLogique] {len(self.magasin_db)} produits chargés depuis : {excel_path}")

        except Exception as e:
            print(f"[MagasinLogique] Erreur lors de la lecture du fichier Excel : {e}")
            self.magasin_db = []

    def connect_signals(self):
        self.view.search_input.textChanged.connect(self.filter_products)
        self.view.combo_filter.currentTextChanged.connect(self.filter_products)
        self.view.btn_add_product.clicked.connect(self.on_add_simple)
        self.view.btn_import_file.clicked.connect(self.on_import_file)
        self.view.table_products.cellDoubleClicked.connect(self.on_item_double_clicked)
        try:
            self.view.btn_import_file.clicked.disconnect()
        except TypeError:
            pass 
        self.view.btn_import_file.clicked.connect(self.on_import_file)

    def load_data(self):
        self.filter_products()

    def filter_products(self):
        search_text = self.view.search_input.text().strip().lower()
        selected_cat = self.view.combo_filter.currentText()

        filtered_list = []
        for p in self.magasin_db:
            identifiant = p["identifiant"].lower()
            nom = p["nom"].lower()

            match_search = (search_text in identifiant) or (search_text in nom)
            match_cat = (selected_cat == "Toutes les catégories") or (
                p["categorie"] == selected_cat
            )

            if match_search and match_cat:
                filtered_list.append(p)

        self.populate_table(filtered_list)
        self.update_kpis()

    def populate_table(self, products):
        table = self.view.table_products

        # En-têtes sans "Numéro" ni "Description" (8 colonnes + 1 action)
        headers = [
            "ID", "Nom", "Catégorie", "Stock", 
            "Prix Achat", "Prix Vente", "Prix Réduc.", "Date", "Action"
        ]

        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(0)

        for row, prod in enumerate(products):
            table.insertRow(row)

            # 1. ID
            table.setItem(row, 0, QTableWidgetItem(prod["identifiant"]))

            # 2. Nom
            table.setItem(row, 1, QTableWidgetItem(prod["nom"]))

            # 3. Catégorie
            table.setItem(row, 2, QTableWidgetItem(prod["categorie"]))

            # 4. Stock
            item_stock = QTableWidgetItem(str(prod["stock"]))
            item_stock.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 3, item_stock)

            # 5. Prix Achat (Prix)
            item_pa = QTableWidgetItem(f"{prod['prix_achat']:,} FCFA".replace(",", " "))
            item_pa.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 4, item_pa)

            # 6. Prix Vente (Prix_v)
            item_pv = QTableWidgetItem(f"{prod['prix_vente']:,} FCFA".replace(",", " "))
            item_pv.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 5, item_pv)

            # 7. Prix Réduction (Prix_reduc)
            item_pr = QTableWidgetItem(f"{prod['prix_reduction']:,} FCFA".replace(",", " "))
            item_pr.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 6, item_pr)

            # 8. Date
            item_date = QTableWidgetItem(prod["date"])
            item_date.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 7, item_date)

            # 9. Bouton Transfert
            btn_transfer = QPushButton("Vers Boutique")
            btn_transfer.setStyleSheet(
                "background-color: #087fc9; color: white; border: none; border-radius: 4px; padding: 3px 8px;"
            )
            btn_transfer.clicked.connect(
                lambda _, p=prod: self.transfer_to_boutique(p)
            )

            cell_widget = QWidget()
            cell_layout = QHBoxLayout(cell_widget)
            cell_layout.addWidget(btn_transfer)
            cell_layout.setContentsMargins(2, 2, 2, 2)
            cell_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            table.setCellWidget(row, 8, cell_widget)

    def on_item_double_clicked(self, row, column):
        id_item = self.view.table_products.item(row, 0)
        if not id_item:
            return

        product_id = id_item.text()

        product_data = next((p for p in self.magasin_db if p["identifiant"] == product_id), None)
        if not product_data:
            return

        # Ouverture de la boîte de dialogue préremplie
        dialog = DialogEditProduit(product_data, parent=self.view)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_updated_data()

            success = test_magazin.modifier_produit_excel(updated_data)

            if success:
                for index, item in enumerate(self.magasin_db):
                    if item["identifiant"] == product_id:
                        self.magasin_db[index] = updated_data
                        break

                self.filter_products()
                QMessageBox.information(
                    self.view,
                    "Succès",
                    f"Le produit '{updated_data['nom']}' a été mis à jour avec succès !"
                )
            else:
                QMessageBox.critical(
                    self.view,
                    "Erreur",
                    "Impossible de mettre à jour le fichier Excel. Vérifiez qu'il n'est pas ouvert dans un autre programme."
                )

    def transfer_to_boutique(self, product):
        """Ouvre une boîte de dialogue personnalisée puis effectue le transfert vers la Boutique via Excel."""
        if product["stock"] <= 0:
            QMessageBox.warning(
                self.view,
                "Stock épuisé",
                "Ce produit n'a plus de stock disponible dans le grand magasin.",
            )
            return

        # Ouverture de la boîte de dialogue de transfert sur-mesure
        dialog = DialogTransfertProduit(product, parent=self.view)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            qty = dialog.get_quantite()

            if qty > 0:
                # Execution de la fonction backend dans test_magazin.py
                success, msg = test_magazin.transferer_produit_magasin_vers_boutique(
                    product["identifiant"], qty
                )

                if success:
                    # Recharge l'IHM et relit le JSON mis à jour
                    self.load_magasin_from_json()
                    self.filter_products()

                    if self.boutique_controller and hasattr(self.boutique_controller, "charger_donnees_excel"):
                        self.boutique_controller.charger_donnees_excel()


                    QMessageBox.information(self.view, "Succès", msg)
                else:
                    QMessageBox.critical(self.view, "Erreur", msg)

    def update_kpis(self):
        total_ref = len(self.magasin_db)
        total_units = sum(p["stock"] for p in self.magasin_db)
        valeur_totale = sum(
            p["stock"] * p["prix_achat"] for p in self.magasin_db
        )

        self.view.card_total.findChild(QLabel, "kpiValue").setText(str(total_ref))
        self.view.card_stock_total.findChild(QLabel, "kpiValue").setText(str(total_units))
        self.view.card_valeur.findChild(QLabel, "kpiValue").setText(
            f"{valeur_totale:,} FCFA".replace(",", " ")
        )

    def charger_categories_disponibles(self):
        # Charge la liste des catégories à partir du JSON et ajoute les valeurs par défaut. 
        categories = []

        try:
            categories_json = test.obtenir_liste_categories()
            if categories_json:
                categories.extend(categories_json)
        except Exception as e:
            print(f"Erreur lors de la lecture des catégories depuis le JSON : {e}")

        if not categories:
            categories = []

        categories_uniques = list(dict.fromkeys(categories))
        return sorted(categories_uniques)

    def on_add_simple(self):
        categories = self.charger_categories_disponibles()
        # categories = [
        #     self.view.combo_filter.itemText(i)
        #     for i in range(self.view.combo_filter.count())
        #     if self.view.combo_filter.itemText(i) != "Toutes les catégories"
        # ]

        dialog = DialogAddProduitMagasin(categories=categories, parent=self.view)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_data = dialog.get_data()

            # Appel de la fonction de sauvegarde Excel dans test_magazin.py
            success, msg = test_magazin.ajouter_produit_magasin_excel(new_data)

            if success:
                # Recharger et filtrer pour rafraîchir la table et les KPIs
                self.load_magasin_from_json()
                self.filter_products()
                QMessageBox.information(self.view, "Succès", msg)
            else:
                QMessageBox.critical(self.view, "Erreur", msg)

    def on_import_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self.view, "Sélectionner le fichier à importer", "", "Fichiers de données (*.xlsx *.xls *.csv)"
        )
        if not file_path:
            return

        # Callback pour demander la création des catégories manquantes
        def poser_question_categorie(message):
            reply = QMessageBox.question(
                self.view,
                "Catégories manquantes",
                message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            return reply == QMessageBox.StandardButton.Yes

        success, message = test_magazin.importer_fichier_magasin_excel(file_path, confirm_callback=poser_question_categorie)

        if success:
            QMessageBox.information(self.view, "Succès", message)
            self.load_magasin_from_json()
            self.filter_products()
            if hasattr(self, 'categorie_controller') and self.categorie_controller:
                self.categorie_controller.load_data()
        else:
            QMessageBox.critical(self.view, "Erreur", message)


    def render_row(self, row_idx, product):
        ref = product.get("id") or product.get("ref") or product.get("Ref")
        nom = product.get("nom") or product.get("Nom")


        # Colonne 7 : Bouton Retirer du magasin
        btn_remove = QPushButton("🗑️ Retirer")
        btn_remove.setStyleSheet("""
            QPushButton {
                background-color: #303030;
                color: #e74c3c;
                border: 1px solid #e74c3c;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e74c3c;
                color: #ffffff;
            }
        """)
        btn_remove.clicked.connect(lambda _, p=product: self.retirer_produit(p))

        cell_widget = QWidget()
        layout_cell = QHBoxLayout(cell_widget)
        layout_cell.setContentsMargins(4, 2, 4, 2)
        layout_cell.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout_cell.addWidget(btn_remove)

        self.view.table_products.setCellWidget(row_idx, 7, cell_widget)

    def retirer_produit(self, product):
        """ Gère la demande de suppression du produit du magasin """
        ref = product.get("id") or product.get("ref") or product.get("Ref")
        nom = product.get("nom") or product.get("Nom") or ref

        confirmation = QMessageBox.question(
            self.view,
            "Confirmation de retrait",
            f"Voulez-vous vraiment retirer le produit '{nom}' (ID: {ref}) du magasin ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:
            succes, message = test_magazin.retirer_produit_magasin(ref)
            if succes:
                QMessageBox.information(self.view, "Succès", message)
                self.load_data()
            else:
                QMessageBox.warning(self.view, "Erreur de retrait", message)
