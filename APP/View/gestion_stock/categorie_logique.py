import json
import os
import sys
from pathlib import Path

import pandas as pd
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QInputDialog, QLabel, 
    QLineEdit, QMessageBox, QPushButton, QSizePolicy, QVBoxLayout
)

# Inclusion du chemin vers les utilitaires backend
sys.path.append(str(Path(__file__).resolve().parent.parent.parent / 'test'))
import test_app.test_logique as test

# Ajouter le chemin pour accéder au translation_manager
VIEW_DIR = Path(__file__).resolve().parent.parent
if str(VIEW_DIR) not in sys.path:
    sys.path.append(str(VIEW_DIR))

from settings.translation_manager import TranslationManager, tr


class CategorieController:
    def __init__(self, view, boutique_controller=None, magasin_controller=None):
        self.view = view
        self.view.controller = self 
        self.boutique_controller = boutique_controller
        self.magasin_controller = magasin_controller
        self.translation_manager = TranslationManager()

        self.categories_db = []

        self.connect_signals()
        self.load_data()

    def connect_signals(self):
        try:
            self.view.search_input.textChanged.disconnect()
            self.view.btn_add_category.clicked.disconnect()
            self.view.btn_refresh.clicked.disconnect()
        except (TypeError, RuntimeError):
            pass

        self.view.search_input.textChanged.connect(self.filter_categories)
        self.view.btn_add_category.clicked.connect(self.create_category)
        self.view.btn_refresh.clicked.connect(self.refresh_data)

    def refresh_data(self):
        if self.boutique_controller and hasattr(self.boutique_controller, 'products_db'):
            test.sauvegarder_categories_json(self.boutique_controller.products_db)
        
        self.load_data()

    def load_data(self):
        data_json = test.charger_categories_json()
        categories = data_json.get("categories", [])
        
        self.categories_db = []
        for idx, cat in enumerate(categories, start=1):
            description = tr("products_count", "categories").format(
                count=cat.get('total_produits', 0),
                stock=cat.get('total_quantite_stock', 0)
            )
            self.categories_db.append({
                "id": idx,
                "nom": cat.get("nom_categorie", ""),
                "description": description
            })
            
        self.filter_categories()

    def filter_categories(self):
        """ Filtre les cartes affichées selon la recherche. """
        search_text = self.view.search_input.text().strip().lower()
        filtered = [c for c in self.categories_db if search_text in c["nom"].lower()]
        self.render_cards(filtered)

    def render_cards(self, categories):
        """ Reconstruit la grille de cartes dynamiquement selon la largeur disponible. """
        # Nettoyage de l'ancienne grille
        for i in reversed(range(self.view.grid_layout.count())):
            widget = self.view.grid_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        if not categories:
            return

        available_width = max(300, self.view.scroll_area.viewport().width() - 30)
        card_min_width = 260
        spacing = self.view.grid_layout.spacing() or 10
        columns = max(1, available_width // (card_min_width + spacing))

        for index, cat in enumerate(categories):
            row = index // columns
            col = index % columns
            
            card = self.create_category_card(cat)
            self.view.grid_layout.addWidget(card, row, col)

    def create_category_card(self, category):
        """ Construit le composant visuel d'une carte de catégorie. """
        cat_name_lower = category["nom"].strip().lower()

        # Compte dynamique depuis les contrôleurs Boutique et Magasin
        count_boutique = 0
        if self.boutique_controller and hasattr(self.boutique_controller, 'products_db'):
            count_boutique = sum(
                1 for p in self.boutique_controller.products_db 
                if str(p.get("categorie", "")).strip().lower() == cat_name_lower
            )

        count_magasin = 0
        if self.magasin_controller and hasattr(self.magasin_controller, 'magasin_db'):
            count_magasin = sum(
                1 for p in self.magasin_controller.magasin_db 
                if str(p.get("categorie", "")).strip().lower() == cat_name_lower
            )

        total_prod = count_boutique + count_magasin

        # Conteneur Carte
        card = QFrame()
        card.setMinimumWidth(260)
        card.setFixedHeight(160)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setStyleSheet("""
            QFrame {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
            QFrame:hover { border: 1px solid #087fc9; }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)

        # En-tête (Nom + Boutons d'actions)
        header_layout = QHBoxLayout()
        lbl_nom = QLabel(category["nom"])
        lbl_nom.setStyleSheet("color: #ffffff; font-size: 15px; font-weight: bold; border: none;")

        btn_edit = QPushButton("✒️")
        btn_edit.setToolTip(tr("edit", "categories"))
        btn_edit.setFixedSize(28, 24)
        btn_edit.setStyleSheet("""
            QPushButton {
                background-color: #303030; color: #087fc9;
                border: 1px solid #414141; border-radius: 4px; font-weight: bold;
            }
            QPushButton:hover { background-color: #087fc9; color: #ffffff; }
        """)
        btn_edit.clicked.connect(lambda _, c=category: self.edit_category(c))

        btn_delete = QPushButton("✕")
        btn_delete.setToolTip(tr("delete", "categories"))
        btn_delete.setFixedSize(28, 24)
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #303030; color: #e74c3c;
                border: 1px solid #414141; border-radius: 4px; font-weight: bold;
            }
            QPushButton:hover { background-color: #e74c3c; color: #ffffff; }
        """)
        btn_delete.clicked.connect(lambda _, c=category: self.delete_category(c))

        header_layout.addWidget(lbl_nom, stretch=1)
        header_layout.addWidget(btn_edit)
        header_layout.addWidget(btn_delete)
        layout.addLayout(header_layout)

        # Corps & Statistiques
        lbl_desc = QLabel(category.get("description", tr("no_description", "categories")))
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("color: #888888; font-size: 11px; border: none;")
        layout.addWidget(lbl_desc, stretch=1)

        shop_count_text = tr("shop_count", "categories").format(
            count=count_boutique,
            count2=count_magasin
        )
        lbl_details = QLabel(shop_count_text)
        lbl_details.setStyleSheet("color: #aaaaaa; font-size: 11px; border: none;")
        layout.addWidget(lbl_details)

        total_text = tr("total_products", "categories").format(total=total_prod)
        lbl_total = QLabel(total_text)
        lbl_total.setStyleSheet("color: #2ecc71; font-weight: bold; font-size: 12px; border: none;")
        layout.addWidget(lbl_total)

        return card

    def _mettre_a_jour_fichiers_excel(self, old_name, new_name):
        """ Recherche et renomme la catégorie dans les fichiers Excel du Magasin et de la Boutique. """
        base_dir = Path(__file__).resolve().parent.parent.parent
        configs = [
            base_dir / "APP" / "View" / "chemin_magazin.json",
            base_dir / "APP" / "View" / "chemin_boutique.json",
            base_dir / "View" / "chemin_magazin.json",
            base_dir / "View" / "chemin_boutique.json"
        ]

        old_clean = old_name.strip().lower()

        for cfg_path in configs:
            if not cfg_path.exists():
                continue
            try:
                with open(cfg_path, "r", encoding="utf-8") as f:
                    excel_path = json.load(f).get("chemin_acces")

                if excel_path and os.path.exists(excel_path):
                    df = pd.read_excel(excel_path)
                    
                    cat_col = None
                    for col in df.columns:
                        if str(col).strip().lower() in ["categorie", "catégorie"]:
                            cat_col = col
                            break

                    if cat_col:
                        mask = df[cat_col].astype(str).str.strip().str.lower() == old_clean
                        if mask.any():
                            df.loc[mask, cat_col] = new_name
                            with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
                                df.to_excel(writer, index=False)
            except Exception as e:
                print(f"[ERROR] Erreur mise à jour Excel ({cfg_path}) : {e}")

    def create_category(self):
        """ Ajoute une nouvelle catégorie. """
        new_name, ok = QInputDialog.getText(
            self.view, 
            tr("new_category_title", "categories"), 
            tr("new_category_label", "categories")
        )
        if ok and new_name.strip():
            nom = new_name.strip()
            succes, message = test.ajouter_categorie(nom)
            
            if not succes:
                QMessageBox.warning(self.view, tr("error_add", "categories"), message)
                return
            
            QMessageBox.information(self.view, tr("success", "categories"), message)
            self.load_data()

    def edit_category(self, category):
        """ Renomme une catégorie existante et propage le changement dans tous les fichiers et contrôleurs. """
        old_name = category["nom"]
        new_name, ok = QInputDialog.getText(
            self.view, 
            tr("edit_category_title", "categories"), 
            tr("edit_category_label", "categories"), 
            QLineEdit.EchoMode.Normal, 
            old_name
        )
        if ok and new_name.strip():
            new_name = new_name.strip()
            
            # 1. Mise à jour dans le système JSON des catégories
            succes, message = test.modifier_categorie(old_name, new_name)
            if not succes:
                QMessageBox.warning(self.view, tr("error_edit", "categories"), message)
                return

            # 2. Synchronisation physique dans les deux fichiers Excel (Boutique & Magasin)
            self._mettre_a_jour_fichiers_excel(old_name, new_name)

            # 3. Synchronisation des objets en mémoire vivante
            old_lower = old_name.lower()

            if self.boutique_controller and hasattr(self.boutique_controller, 'products_db'):
                for p in self.boutique_controller.products_db:
                    if str(p.get("categorie", "")).strip().lower() == old_lower:
                        p["categorie"] = new_name
                if hasattr(self.boutique_controller, 'filter_products'):
                    self.boutique_controller.filter_products()

            if self.magasin_controller and hasattr(self.magasin_controller, 'magasin_db'):
                for p in self.magasin_controller.magasin_db:
                    if str(p.get("categorie", "")).strip().lower() == old_lower:
                        p["categorie"] = new_name
                if hasattr(self.magasin_controller, 'filter_products'):
                    self.magasin_controller.filter_products()

            QMessageBox.information(self.view, tr("success", "categories"), message)
            self.load_data()

    def delete_category(self, category):
        """ Supprime une catégorie. """
        nom = category["nom"]
        
        confirm_message = tr("confirm_delete_message", "categories").format(name=nom)
        reponse = QMessageBox.question(
            self.view,
            tr("confirm_delete_title", "categories"),
            confirm_message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reponse == QMessageBox.StandardButton.Yes:
            succes, message = test.supprimer_categorie(nom)
            
            if not succes:
                QMessageBox.warning(self.view, tr("delete_impossible", "categories"), message)
            else:
                QMessageBox.information(self.view, tr("delete_success", "categories"), message)
                self.load_data()