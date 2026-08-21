import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QSpinBox, QComboBox, QDialogButtonBox, QLabel, QTextEdit
)

sys.path.append(str(Path(__file__).resolve().parent.parent.parent / 'test'))
import test_logique as test


class DialogEditProduit(QDialog):
    def __init__(self, product_data, parent=None):
        super().__init__(parent)
        self.product_data = product_data.copy()  # Copie des données
        self.setWindowTitle(f"Modifier : {product_data.get('nom', '')}")
        self.resize(420, 480)
        self.setup_ui()
        self.apply_styles()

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

        # 2. Date 
        self.input_date = QLineEdit(self.product_data.get("date", "-"))
        self.input_date.setReadOnly(True)
        self.input_date.setObjectName("readOnlyField")

        # 3. Nom
        self.input_nom = QLineEdit(self.product_data.get("nom", ""))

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

        # 5. Prix Achat
        self.spin_prix_achat = QSpinBox()
        self.spin_prix_achat.setRange(0, 100000000)
        self.spin_prix_achat.setSingleStep(1000)
        self.spin_prix_achat.setValue(int(self.product_data.get("prix_achat", 0)))

        # 6. Prix Vente
        self.spin_prix_vente = QSpinBox()
        self.spin_prix_vente.setRange(0, 100000000)
        self.spin_prix_vente.setSingleStep(1000)
        self.spin_prix_vente.setValue(int(self.product_data.get("prix", 0)))

        # 7. Prix Réduit
        self.spin_prix_reduc = QSpinBox()
        self.spin_prix_reduc.setRange(0, 100000000)
        self.spin_prix_reduc.setSingleStep(1000)
        self.spin_prix_reduc.setValue(int(self.product_data.get("prix_reduc", 0)))

        # 8. Quantité / Stock
        self.spin_stock = QSpinBox()
        self.spin_stock.setRange(0, 100000)
        self.spin_stock.setValue(int(self.product_data.get("stock", 0)))

        # 9. Seuil Alerte
        self.spin_seuil = QSpinBox()
        self.spin_seuil.setRange(1, 1000)
        self.spin_seuil.setValue(int(self.product_data.get("seuil_alerte", 5)))

        # 10. Description
        self.text_description = QTextEdit()
        self.text_description.setPlainText(self.product_data.get("description", ""))
        self.text_description.setMaximumHeight(90)

        # Ajout au layout de formulaire
        form_layout.addRow("Référence (ID) :", self.input_ref)
        form_layout.addRow("Date :", self.input_date)
        form_layout.addRow("Nom :", self.input_nom)
        form_layout.addRow("Catégorie :", self.combo_cat)
        form_layout.addRow("Prix Achat (FCFA) :", self.spin_prix_achat)
        form_layout.addRow("Prix Vente (FCFA) :", self.spin_prix_vente)
        form_layout.addRow("Prix Réduit (FCFA) :", self.spin_prix_reduc)
        form_layout.addRow("Quantité en stock :", self.spin_stock)
        form_layout.addRow("Seuil Alerte :", self.spin_seuil)
        form_layout.addRow("Description :", self.text_description)

        layout.addLayout(form_layout)

        # Boutons Ok / Annuler
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

        layout.addWidget(self.button_box)

    def get_updated_data(self):
        """ Retourne le dictionnaire mis à jour """
        self.product_data["nom"] = self.input_nom.text().strip()
        self.product_data["categorie"] = self.combo_cat.currentText().strip()
        self.product_data["prix_achat"] = self.spin_prix_achat.value()
        self.product_data["prix"] = self.spin_prix_vente.value()
        self.product_data["prix_reduc"] = self.spin_prix_reduc.value()
        self.product_data["stock"] = self.spin_stock.value()
        self.product_data["seuil_alerte"] = self.spin_seuil.value()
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