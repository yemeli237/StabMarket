import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QMessageBox,
    QSpinBox, QComboBox, QDialogButtonBox, QLabel, QTextEdit
)

sys.path.append(str(Path(__file__).resolve().parent.parent.parent / 'test'))
import test_app.test_logique as test

# Ajouter le chemin pour accéder au translation_manager
VIEW_DIR = Path(__file__).resolve().parent.parent
if str(VIEW_DIR) not in sys.path:
    sys.path.append(str(VIEW_DIR))

from settings.translation_manager import TranslationManager, tr


class DialogEditProduit(QDialog):
    def __init__(self, product_data, parent=None):
        super().__init__(parent)
        self.product_data = product_data.copy()  # Copie des données
        self.translation_manager = TranslationManager()
        self.resize(420, 480)
        self.setup_ui()
        self.apply_styles()
        self.retranslate_ui()

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        product_name = self.product_data.get('nom', '')
        self.setWindowTitle(tr("edit_title", "product_dialog").format(name=product_name))
        
        self.lbl_ref.setText(tr("reference", "product_dialog"))
        self.lbl_date.setText(tr("date", "product_dialog"))
        self.lbl_nom.setText(tr("name", "product_dialog"))
        self.lbl_cat.setText(tr("category", "product_dialog"))
        self.lbl_prix_achat.setText(tr("purchase_price", "product_dialog"))
        self.lbl_prix_vente.setText(tr("sale_price", "product_dialog"))
        self.lbl_prix_reduc.setText(tr("discount_price", "product_dialog"))
        self.lbl_stock.setText(tr("stock_quantity", "product_dialog"))
        self.lbl_description.setText(tr("description", "product_dialog"))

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

        # S'assurer que la catégorie actuelle du produit est incluse
        cat_actuelle = self.product_data.get("categorie", "").strip()
        if cat_actuelle and cat_actuelle not in categories:
            categories.append(cat_actuelle)

        categories_uniques = list(dict.fromkeys(categories))
        return sorted(categories_uniques)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        # 1. ID 
        self.input_ref = QLineEdit(self.product_data.get("ref", ""))
        self.input_ref.setReadOnly(True)
        self.input_ref.setObjectName("readOnlyField")
        self.lbl_ref = QLabel(tr("reference", "product_dialog"))

        # 2. Date 
        self.input_date = QLineEdit(self.product_data.get("date", "-"))
        self.input_date.setReadOnly(True)
        self.input_date.setObjectName("readOnlyField")
        self.lbl_date = QLabel(tr("date", "product_dialog"))

        # 3. Nom
        self.input_nom = QLineEdit(self.product_data.get("nom", ""))
        self.lbl_nom = QLabel(tr("name", "product_dialog"))

        # 4. Categorie 
        self.combo_cat = QComboBox()
        self.combo_cat.setEditable(True)
        
        liste_categories = self.charger_categories_disponibles()
        self.combo_cat.addItems(liste_categories)

        # Sélectionner la catégorie actuelle du produit
        cat_actuelle = self.product_data.get("categorie", "")
        index_cat = self.combo_cat.findText(cat_actuelle)
        if index_cat >= 0:
            self.combo_cat.setCurrentIndex(index_cat)
        else:
            self.combo_cat.setCurrentText(cat_actuelle)
        self.lbl_cat = QLabel(tr("category", "product_dialog"))

        self.spin_prix_achat = QSpinBox()
        self.spin_prix_achat.setRange(0, 100000000)
        self.spin_prix_achat.setSingleStep(1000)
        self.spin_prix_achat.setValue(int(self.product_data.get("prix_achat", 0)))
        self.lbl_prix_achat = QLabel(tr("purchase_price", "product_dialog"))

        self.spin_prix_vente = QSpinBox()
        self.spin_prix_vente.setRange(0, 100000000)
        self.spin_prix_vente.setSingleStep(1000)
        self.spin_prix_vente.setValue(int(self.product_data.get("prix_vente", 0)))
        self.lbl_prix_vente = QLabel(tr("sale_price", "product_dialog"))

        self.spin_prix_reduc = QSpinBox()
        self.spin_prix_reduc.setRange(0, 100000000)
        self.spin_prix_reduc.setSingleStep(1000)
        self.spin_prix_reduc.setValue(int(self.product_data.get("prix_reduction", 0)))
        self.lbl_prix_reduc = QLabel(tr("discount_price", "product_dialog"))

        self.spin_stock = QSpinBox()
        self.spin_stock.setRange(0, 100000)
        self.spin_stock.setValue(int(self.product_data.get("stock", 0)))
        self.lbl_stock = QLabel(tr("stock_quantity", "product_dialog"))

        self.text_description = QTextEdit()
        self.text_description.setPlainText(self.product_data.get("description", ""))
        self.text_description.setMaximumHeight(90)
        self.lbl_description = QLabel(tr("description", "product_dialog"))

        form_layout.addRow(self.lbl_ref, self.input_ref)
        form_layout.addRow(self.lbl_date, self.input_date)
        form_layout.addRow(self.lbl_nom, self.input_nom)
        form_layout.addRow(self.lbl_cat, self.combo_cat)
        form_layout.addRow(self.lbl_prix_achat, self.spin_prix_achat)
        form_layout.addRow(self.lbl_prix_vente, self.spin_prix_vente)
        form_layout.addRow(self.lbl_prix_reduc, self.spin_prix_reduc)
        form_layout.addRow(self.lbl_stock, self.spin_stock)
        form_layout.addRow(self.lbl_description, self.text_description)

        layout.addLayout(form_layout)

        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

        layout.addWidget(self.button_box)

    def get_updated_data(self):
        self.product_data["nom"] = self.input_nom.text().strip()
        self.product_data["categorie"] = self.combo_cat.currentText().strip()
        self.product_data["prix_achat"] = self.spin_prix_achat.value()
        self.product_data["prix_vente"] = self.spin_prix_vente.value()
        self.product_data["prix"] = self.spin_prix_vente.value()
        self.product_data["prix_reduction"] = self.spin_prix_reduc.value()
        self.product_data["prix_reduc"] = self.spin_prix_reduc.value()
        self.product_data["stock"] = self.spin_stock.value()
        self.product_data["description"] = self.text_description.toPlainText().strip()
        
        return self.product_data

    def apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QLabel {
                color: #cccccc;
                font-weight: bold;
            }
            QLineEdit, QComboBox, QSpinBox, QTextEdit {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 4px;
                padding: 5px;
                min-height: 25px;
            }
            QLineEdit#readOnlyField {
                background-color: #222222;
                color: #777777;
                border: 1px solid #333333;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {
                border: 1px solid #087fc9;
            }
            QPushButton {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 6px 16px;
            }
            QPushButton:hover { background-color: #0b91df; }
        """)


# Pour le transfert 
class DialogTransfertProduit(QDialog):
    def __init__(self, product, parent=None):
        super().__init__(parent)
        self.product = product
        self.translation_manager = TranslationManager()
        self.setFixedSize(380, 220)
        self.setup_ui()
        self.apply_styles()
        self.retranslate_ui()

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        product_name = self.product.get('nom', '')
        self.setWindowTitle(tr("transfer_to_shop", "product_dialog").format(name=product_name))
        
        self.lbl_product.setText(tr("product", "product_dialog"))
        self.lbl_store_stock.setText(tr("store_stock", "product_dialog"))
        self.lbl_transfer_qty.setText(tr("transfer_quantity", "product_dialog"))

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        # 1. Nom du produit (Lecture seule)
        self.input_nom = QLineEdit(str(self.product.get("nom", "")))
        self.input_nom.setReadOnly(True)
        self.input_nom.setObjectName("readOnlyField")
        self.lbl_product = QLabel(tr("product", "product_dialog"))

        # 2. Stock Magasin disponible (Lecture seule)
        self.input_stock_dispo = QLineEdit(str(self.product.get("stock", 0)))
        self.input_stock_dispo.setReadOnly(True)
        self.input_stock_dispo.setObjectName("readOnlyField")
        self.lbl_store_stock = QLabel(tr("store_stock", "product_dialog"))

        # 3. Quantité à transférer (Modifiable)
        stock_max = max(1, int(self.product.get("stock", 1)))
        self.spin_quantite = QSpinBox()
        self.spin_quantite.setRange(1, stock_max)
        self.spin_quantite.setValue(1)
        self.lbl_transfer_qty = QLabel(tr("transfer_quantity", "product_dialog"))

        form_layout.addRow(self.lbl_product, self.input_nom)
        form_layout.addRow(self.lbl_store_stock, self.input_stock_dispo)
        form_layout.addRow(self.lbl_transfer_qty, self.spin_quantite)

        layout.addLayout(form_layout)

        # Boutons OK / Annuler
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

        layout.addWidget(self.button_box)

    def get_quantite(self):
        return self.spin_quantite.value()

    def apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QLabel {
                color: #cccccc;
                font-weight: bold;
            }
            QLineEdit, QSpinBox {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 4px;
                padding: 5px;
                min-height: 25px;
            }
            QLineEdit#readOnlyField {
                background-color: #222222;
                color: #888888;
                border: 1px solid #333333;
            }
            QSpinBox:focus {
                border: 1px solid #087fc9;
            }
            QPushButton {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 6px 16px;
            }
            QPushButton:hover { background-color: #0b91df; }
        """)


# Boite pour ajouter un produit
class DialogAddProduitMagasin(QDialog):
    def __init__(self, categories=None, parent=None):
        super().__init__(parent)
        self.categories = categories or []
        self.translation_manager = TranslationManager()
        self.resize(420, 450)
        self.setup_ui()
        self.apply_styles()
        self.retranslate_ui()

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        self.setWindowTitle(tr("add_product_title", "product_dialog"))
        
        self.lbl_nom.setText(tr("product_name_required", "product_dialog"))
        self.lbl_cat.setText(tr("category", "product_dialog"))
        self.lbl_prix_achat.setText(tr("purchase_price", "product_dialog"))
        self.lbl_prix_vente.setText(tr("sale_price", "product_dialog"))
        self.lbl_prix_reduc.setText(tr("discount_price", "product_dialog"))
        self.lbl_stock.setText(tr("initial_quantity", "product_dialog"))
        self.lbl_description.setText(tr("description", "product_dialog"))
        
        self.input_nom.setPlaceholderText(tr("name_placeholder", "product_dialog"))
        self.text_description.setPlaceholderText(tr("description_placeholder", "product_dialog"))

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        # 1. Nom du produit
        self.input_nom = QLineEdit()
        self.lbl_nom = QLabel(tr("product_name_required", "product_dialog"))

        # 2. Catégorie
        self.combo_cat = QComboBox()
        self.combo_cat.setEditable(True)
        self.combo_cat.addItems(sorted(list(set(self.categories))))
        self.lbl_cat = QLabel(tr("category", "product_dialog"))

        # 3. Prix Achat
        self.spin_prix_achat = QSpinBox()
        self.spin_prix_achat.setRange(0, 100000000)
        self.spin_prix_achat.setSingleStep(1000)
        self.lbl_prix_achat = QLabel(tr("purchase_price", "product_dialog"))

        # 4. Prix Vente
        self.spin_prix_vente = QSpinBox()
        self.spin_prix_vente.setRange(0, 100000000)
        self.spin_prix_vente.setSingleStep(1000)
        self.lbl_prix_vente = QLabel(tr("sale_price", "product_dialog"))

        # 5. Prix Réduit
        self.spin_prix_reduc = QSpinBox()
        self.spin_prix_reduc.setRange(0, 100000000)
        self.spin_prix_reduc.setSingleStep(1000)
        self.lbl_prix_reduc = QLabel(tr("discount_price", "product_dialog"))

        # 6. Quantité / Stock Initial
        self.spin_stock = QSpinBox()
        self.spin_stock.setRange(1, 100000)
        self.spin_stock.setValue(1)
        self.lbl_stock = QLabel(tr("initial_quantity", "product_dialog"))

        # 7. Description
        self.text_description = QTextEdit()
        self.text_description.setMaximumHeight(80)
        self.lbl_description = QLabel(tr("description", "product_dialog"))

        form_layout.addRow(self.lbl_nom, self.input_nom)
        form_layout.addRow(self.lbl_cat, self.combo_cat)
        form_layout.addRow(self.lbl_prix_achat, self.spin_prix_achat)
        form_layout.addRow(self.lbl_prix_vente, self.spin_prix_vente)
        form_layout.addRow(self.lbl_prix_reduc, self.spin_prix_reduc)
        form_layout.addRow(self.lbl_stock, self.spin_stock)
        form_layout.addRow(self.lbl_description, self.text_description)

        layout.addLayout(form_layout)

        # Boutons OK / Annuler
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self.validate_and_accept)
        self.button_box.rejected.connect(self.reject)
        
        layout.addWidget(self.button_box)

    def validate_and_accept(self):
        if not self.input_nom.text().strip():
            QMessageBox.warning(
                self, 
                tr("required_field_title", "product_dialog"), 
                tr("required_field_message", "product_dialog")
            )
            self.input_nom.setFocus()
            return
        self.accept()

    def get_data(self):
        return {
            "nom": self.input_nom.text().strip(),
            "categorie": self.combo_cat.currentText().strip() or tr("general_category", "product_dialog"),
            "prix_achat": self.spin_prix_achat.value(),
            "prix_vente": self.spin_prix_vente.value(),
            "prix_reduction": self.spin_prix_reduc.value(),
            "stock": self.spin_stock.value(),
            "description": self.text_description.toPlainText().strip()
        }

    def apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QLabel {
                color: #cccccc;
                font-weight: bold;
            }
            QLineEdit, QComboBox, QSpinBox, QTextEdit {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 4px;
                padding: 5px;
                min-height: 25px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {
                border: 1px solid #087fc9;
            }
            QPushButton {
                background-color: #087fc9;
                color: #ffffff;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 6px 16px;
            }
            QPushButton:hover { background-color: #0b91df; }
        """)