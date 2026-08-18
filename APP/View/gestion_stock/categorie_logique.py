
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QInputDialog, QMessageBox, QWidget, QLineEdit
)
from PySide6.QtCore import Qt

class CategorieController:
    def __init__(self, view, boutique_controller=None, magasin_controller=None):
        self.view = view
        self.boutique_controller = boutique_controller
        self.magasin_controller = magasin_controller

        # Base de categories (extensible via DB plus tard)
        self.categories_db = [
            {"id": 1, "nom": "Ordinateur", "description": "Laptops, PC de bureau et accessoires réseau"},
            {"id": 2, "nom": "Téléphone", "description": "Smartphones, téléphones fixes et tablettes"},
            {"id": 3, "nom": "Écran", "description": "Moniteurs PC, téléviseurs et vidéoprojecteurs"},
        ]

        self.connect_signals()
        self.load_data()

    def connect_signals(self):
        self.view.search_input.textChanged.connect(self.filter_categories)
        self.view.btn_add_category.clicked.connect(self.create_category)

    def load_data(self):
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

        # Rendu des cartes (3 cartes par ligne)
        columns = 3
        for index, cat in enumerate(categories):
            row = index // columns
            col = index % columns
            
            card = self.create_category_card(cat)
            self.view.grid_layout.addWidget(card, row, col)

    def create_category_card(self, category):
        # Calcul dynamique des produits associés
        count_boutique = 0
        if self.boutique_controller:
            count_boutique = sum(1 for p in self.boutique_controller.products_db if p["categorie"] == category["nom"])

        count_magasin = 0
        if self.magasin_controller:
            count_magasin = sum(1 for p in self.magasin_controller.magasin_db if p["categorie"] == category["nom"])

        total_prod = count_boutique + count_magasin

        # Widget Carte
        card = QFrame()
        card.setFixedSize(280, 160)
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

        # En-tête : Nom + Bouton Édition
        header_layout = QHBoxLayout()
        lbl_nom = QLabel(category["nom"])
        lbl_nom.setStyleSheet("color: #ffffff; font-size: 16px; font-weight: bold; border: none;")

        btn_edit = QPushButton("✎ Modif.")
        btn_edit.setStyleSheet("background-color: #303030; color: #087fc9; border: 1px solid #414141; border-radius: 4px; padding: 2px 6px;")
        btn_edit.clicked.connect(lambda _, c=category: self.edit_category(c))

        header_layout.addWidget(lbl_nom, stretch=1)
        header_layout.addWidget(btn_edit)
        layout.addLayout(header_layout)

        # Description
        lbl_desc = QLabel(category.get("description", "Aucune description"))
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("color: #888888; font-size: 11px; border: none;")
        layout.addWidget(lbl_desc, stretch=1)

        # Informations détaillées (Boutique / Magasin / Total)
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
            category["nom"] = new_name

            # Mettre à jour les produits existants dans la boutique et le magasin
            if self.boutique_controller:
                for p in self.boutique_controller.products_db:
                    if p["categorie"] == old_name:
                        p["categorie"] = new_name
                self.boutique_controller.filter_products()

            if self.magasin_controller:
                for p in self.magasin_controller.magasin_db:
                    if p["categorie"] == old_name:
                        p["categorie"] = new_name
                self.magasin_controller.filter_products()

            self.filter_categories()

    def create_category(self):
        new_name, ok = QInputDialog.getText(
            self.view, "Nouvelle catégorie", "Nom de la catégorie :"
        )
        if ok and new_name.strip():
            nom = new_name.strip()
            # Vérification de doublon
            if any(c["nom"].lower() == nom.lower() for c in self.categories_db):
                QMessageBox.warning(self.view, "Erreur", "Cette catégorie existe déjà.")
                return

            new_cat = {"id": len(self.categories_db) + 1, "nom": nom, "description": "Nouvelle catégorie ajoutée"}
            self.categories_db.append(new_cat)
            self.filter_categories()