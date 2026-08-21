from PySide6.QtCore import Qt
import os
import pandas as pd
import sys


from pathlib import Path
print(str(Path(__file__).resolve().parent.parent /"gestion_stock"))
print("OK")
sys.path.append(str(Path(__file__).resolve().parent.parent /"gestion_stock"))
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QComboBox, QPushButton, QTableWidget, QHeaderView, QFrame, 
    QAbstractItemView, QTableWidgetItem, QFileDialog, QInputDialog, 
    QMessageBox, QDialog, QDoubleSpinBox, QSpinBox, QTextEdit, QFormLayout
)
from pathlib import Path
import ajouter as ajouter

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

    # def enregistrer_dans_excel(product_data: dict, chemin_excel: str) -> None:
    #     """Ajoute un produit au fichier Excel. Crée le fichier s'il n'existe pas."""
    #     ligne = pd.DataFrame([product_data])

        # if os.path.exists(chemin_excel):
        #     df_existant = pd.read_excel(chemin_excel)
        #     df_final = pd.concat([df_existant, ligne], ignore_index=True)
        # else:
        #     df_final = ligne

        # df_final.to_excel(chemin_excel, index=False)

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



class MagasinController:
    def __init__(self, view, boutique_controller=None):
        self.view = view
        self.boutique_controller = boutique_controller

        try :
            chemin=r"C:/Users/PPS/projet/ok/produit_stock.xlsx"
            df=pd.read_excel(chemin)
            self.magasin_db=df.to_dict(orient="records")
        except Exception as e:
            print(f"erreue chargement magasin :{e}")
            self.magasin_db=[]

        # Base de données simulée pour le Grand Magasin (Stock Réserve)
        # self.magasin_db = [
        #     {"ref": "REF001", "nom": "HP EliteBook 840", "categorie": "Ordinateur", "stock": 45, "prix_achat": 200000, "prix": 250000, "prix_reduction": 240000, "description": ""},
        #     {"ref": "REF002", "nom": "Dell XPS 13", "categorie": "Ordinateur", "stock": 15, "prix_achat": 380000, "prix": 450000, "prix_reduction": 430000, "description": ""},                              
        #     {"ref": "REF003", "nom": "Samsung S23 Ultra", "categorie": "Téléphone", "stock": 30, "prix_achat": 500000, "prix": 600000, "prix_reduction": 580000, "description": ""},
        #     {"ref": "REF006", "nom": "MacBook Pro M3", "categorie": "Ordinateur", "stock": 10, "prix_achat": 1100000, "prix": 1350000, "prix_reduction": 1300000, "description": ""},               
        # ]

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
            identifiant=str(p.get("identifiant",""))
            nom=str(p.get("nom",""))
            categorie=str(p.get("categorie",""))
            match_search = (search_text in p["identifiant"].lower()) or (search_text in p["nom"].lower())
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

            table.setItem(row, 0, QTableWidgetItem(prod["identifiant"]))
            table.setItem(row, 1, QTableWidgetItem(prod["nom"]))
            table.setItem(row, 2, QTableWidgetItem(prod["categorie"]))
            
            item_stock = QTableWidgetItem(str(prod["stock"]))
            item_stock.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 3, item_stock)

            item_pa = QTableWidgetItem(f"{prod['prix_achat']:,} FCFA".replace(",", " "))
            item_pa.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            table.setItem(row, 4, item_pa)

            item_pv = QTableWidgetItem(f"{prod['prix_vente']:,} FCFA".replace(",", " "))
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
            product["stock"] -= qty

            if self.boutique_controller:
                boutique_prod = next((p for p in self.boutique_controller.products_db if p["ref"] == product["ref"]), None)
                if boutique_prod:
                    boutique_prod["stock"] += qty
                else:
                    new_b_prod = {
                        "ref": product["ref"],
                        "nom": product["nom"],
                        "categorie": product["categorie"],
                        "stock": qty,
                        "prix": product["prix"],
                        "seuil_alerte": 2
                    }
                    self.boutique_controller.products_db.append(new_b_prod)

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
        """ Ouvre la boîte de dialogue pour ajouter un produit dans la base de données du magasin """
        # Extrait les catégories existantes depuis le QComboBox de la vue
        categories = [
            self.view.combo_filter.itemText(i) 
            for i in range(self.view.combo_filter.count()) 
            if self.view.combo_filter.itemText(i) != "Toutes les catégories"
        ]

        dialog = AddProductDialog(categories=categories, parent=self.view)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if not data:
                return

            # Génération automatique d'une référence unique (ex: REF007)
            new_ref = f"REF{(len(self.magasin_db) + 1):03d}"
            
            # Formattage de la nouvelle entrée dans la structure de magasin_db
            new_product = {
                "ref": new_ref,
                "nom": data["nom"],
                "categorie": data["categorie"],
                "stock": data["stock"],
                "prix_achat": data["prix_achat"],
                "prix": data["prix"],
                "prix_reduction": data["prix_reduction"],
                "description": data["description"]
            }

            self.magasin_db.append(new_product)

            # Mise à jour directe de la table et des KPIs
            self.filter_products()

            QMessageBox.information(
                self.view,
                "Produit ajouté",
                f"Le produit '{new_product['nom']}' a été ajouté avec la référence {new_ref}."
            )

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