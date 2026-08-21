import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QInputDialog, QMessageBox, QWidget, QLineEdit, QSizePolicy
)
from PySide6.QtCore import Qt

sys.path.append(str(Path(__file__).resolve().parent.parent.parent / 'test'))
import test_logique as test


class CategorieController:
    def __init__(self, view, boutique_controller=None, magasin_controller=None):
        self.view = view
        self.view.controller = self 
        self.boutique_controller = boutique_controller
        self.magasin_controller = magasin_controller

        self.categories_db = []

        self.connect_signals()
        self.load_data()

    def connect_signals(self):
        self.view.search_input.textChanged.connect(self.filter_categories)
        self.view.btn_add_category.clicked.connect(self.create_category)

    def load_data(self):
        """ Charge la liste des catégories depuis le fichier JSON. """
        data_json = test.charger_categories_json()
        categories = data_json.get("categories", [])
        
        # Transformation au format interne si nécessaire
        self.categories_db = []
        for idx, cat in enumerate(categories, start=1):
            self.categories_db.append({
                "id": idx,
                "nom": cat.get("nom_categorie", ""),
                "description": f"Produits enregistrés : {cat.get('total_produits', 0)} | Stock total : {cat.get('total_quantite_stock', 0)}"
            })
            
        self.filter_categories()

    def filter_categories(self):
        search_text = self.view.search_input.text().strip().lower()
        filtered = [c for c in self.categories_db if search_text in c["nom"].lower()]
        self.render_cards(filtered)

    def render_cards(self, categories):
        # Nettoyage de la grille existante
        for i in reversed(range(self.view.grid_layout.count())):
            widget = self.view.grid_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        if not categories:
            return

        # Largeur disponible dans la zone défilante
        available_width = self.view.scroll_area.viewport().width() - 30  # Marge de sécurité
        card_min_width = 260  # Largeur minimale d'une carte
        spacing = self.view.grid_layout.spacing()

        # Calcul dynamique du nombre de colonnes possibles
        columns = max(1, available_width // (card_min_width + spacing))

        for index, cat in enumerate(categories):
            row = index // columns
            col = index % columns
            
            card = self.create_category_card(cat)
            self.view.grid_layout.addWidget(card, row, col)

    def create_category_card(self, category):
        # Calcul des produits associés
        count_boutique = 0
        if self.boutique_controller and hasattr(self.boutique_controller, 'products_db'):
            count_boutique = sum(1 for p in self.boutique_controller.products_db if str(p.get("categorie", "")).strip().lower() == category["nom"].strip().lower())

        count_magasin = 0
        if self.magasin_controller and hasattr(self.magasin_controller, 'magasin_db'):
            count_magasin = sum(1 for p in self.magasin_controller.magasin_db if str(p.get("categorie", "")).strip().lower() == category["nom"].strip().lower())

        total_prod = count_boutique + count_magasin

        # Widget Carte : On définit uniquement une hauteur fixe (ou un min/max) pour qu'elle s'étire en largeur
        card = QFrame()
        card.setMinimumWidth(260)
        card.setFixedHeight(160)
        card.setSizePolicy(
            QSizePolicy.Policy.Expanding, 
            QSizePolicy.Policy.Fixed 
        )
        card.setStyleSheet("""
            QFrame {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            QFrame:hover {
                border: 1px solid #087fc9;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)

        # En-tête : Nom + Boutons (Modif. et Suppr.)
        header_layout = QHBoxLayout()
        lbl_nom = QLabel(category["nom"])
        lbl_nom.setStyleSheet("color: #ffffff; font-size: 15px; font-weight: bold; border: none;")

        btn_edit = QPushButton("✒️")
        btn_edit.setToolTip("Modifier la catégorie")
        btn_edit.setFixedSize(28, 24)
        btn_edit.setStyleSheet("""
            QPushButton {
                background-color: #303030;
                color: #087fc9;
                border: 1px solid #414141;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #087fc9; color: #ffffff; }
        """)
        btn_edit.clicked.connect(lambda _, c=category: self.edit_category(c))

        btn_delete = QPushButton("✕")
        btn_delete.setToolTip("Supprimer la catégorie")
        btn_delete.setFixedSize(28, 24)
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #303030;
                color: #e74c3c;
                border: 1px solid #414141;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #e74c3c; color: #ffffff; }
        """)
        btn_delete.clicked.connect(lambda _, c=category: self.delete_category(c))

        header_layout.addWidget(lbl_nom, stretch=1)
        header_layout.addWidget(btn_edit)
        header_layout.addWidget(btn_delete)
        layout.addLayout(header_layout)

        # Description
        lbl_desc = QLabel(category.get("description", "Aucune description"))
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("color: #888888; font-size: 11px; border: none;")
        layout.addWidget(lbl_desc, stretch=1)

        # Informations détaillées
        lbl_details = QLabel(f"Boutique : {count_boutique} | Magasin : {count_magasin}")
        lbl_details.setStyleSheet("color: #aaaaaa; font-size: 11px; border: none;")
        layout.addWidget(lbl_details)

        # Badge total
        lbl_total = QLabel(f"{total_prod} Produit(s) au total")
        lbl_total.setStyleSheet("color: #2ecc71; font-weight: bold; font-size: 12px; border: none;")
        layout.addWidget(lbl_total)

        return card

    def edit_category(self, category):
        old_name = category["nom"]
        new_name, ok = QInputDialog.getText(
            self.view, "Modifier la catégorie", 
            "Nouveau nom de la catégorie :", QLineEdit.EchoMode.Normal, old_name
        )
        if ok and new_name.strip():
            new_name = new_name.strip()
            
            # Application de la modification dans le JSON
            succes, message = test.modifier_categorie(old_name, new_name)
            
            if not succes:
                QMessageBox.warning(self.view, "Erreur de modification", message)
                return

            # Mettre à jour les produits existants dans la boutique et le magasin
            if self.boutique_controller and hasattr(self.boutique_controller, 'products_db'):
                for p in self.boutique_controller.products_db:
                    if p.get("categorie") == old_name:
                        p["categorie"] = new_name
                if hasattr(self.boutique_controller, 'filter_products'):
                    self.boutique_controller.filter_products()

            if self.magasin_controller and hasattr(self.magasin_controller, 'magasin_db'):
                for p in self.magasin_controller.magasin_db:
                    if p.get("categorie") == old_name:
                        p["categorie"] = new_name
                if hasattr(self.magasin_controller, 'filter_products'):
                    self.magasin_controller.filter_products()

            QMessageBox.information(self.view, "Succès", message)
            self.load_data()

    def create_category(self):
        new_name, ok = QInputDialog.getText(
            self.view, "Nouvelle catégorie", "Nom de la catégorie :"
        )
        if ok and new_name.strip():
            nom = new_name.strip()
            
            # Enregistrement dynamique dans le fichier JSON
            succes, message = test.ajouter_categorie(nom)
            
            if not succes:
                QMessageBox.warning(self.view, "Erreur d'ajout", message)
                return
            
            QMessageBox.information(self.view, "Succès", message)
            self.load_data()

    def delete_category(self, category):
        nom = category["nom"]
        
        # Confirmation
        reponse = QMessageBox.question(
            self.view,
            "Confirmation de suppression",
            f"Voulez-vous vraiment supprimer la catégorie '{nom}' ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reponse == QMessageBox.StandardButton.Yes:
            succes, message = test.supprimer_categorie(nom)
            
            if not succes:
                QMessageBox.warning(self.view, "Suppression impossible", message)
            else:
                QMessageBox.information(self.view, "Succès", message)
                self.load_data()