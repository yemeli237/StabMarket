
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QSpinBox, QDoubleSpinBox, QComboBox, QDialogButtonBox, QLabel
)

class DialogEditProduit(QDialog):
    def __init__(self, product_data, parent=None):
        super().__init__(parent)
        self.product_data = product_data.copy()  # Copie des donnees
        self.setWindowTitle(f"Modifier : {product_data.get('nom', '')}")
        self.resize(380, 280)
        self.setup_ui()
        self.apply_styles()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        # Reference 
        self.input_ref = QLineEdit(self.product_data.get("ref", ""))
        self.input_ref.setReadOnly(True)
        self.input_ref.setStyleSheet("background-color: #2b2b2b; color: #888888;")

        # Nom
        self.input_nom = QLineEdit(self.product_data.get("nom", ""))

        # Categorie
        self.combo_cat = QComboBox()
        self.combo_cat.addItems(["Ordinateur", "Téléphone", "Écran"])
        index_cat = self.combo_cat.findText(self.product_data.get("categorie", ""))
        if index_cat >= 0:
            self.combo_cat.setCurrentIndex(index_cat)

        # Stock
        self.spin_stock = QSpinBox()
        self.spin_stock.setRange(0, 10000)
        self.spin_stock.setValue(int(self.product_data.get("stock", 0)))

        # Prix
        self.spin_prix = QSpinBox()
        self.spin_prix.setRange(0, 100000000)
        self.spin_prix.setSingleStep(5000)
        self.spin_prix.setValue(int(self.product_data.get("prix", 0)))

        # Seuil Alerte
        self.spin_seuil = QSpinBox()
        self.spin_seuil.setRange(1, 1000)
        self.spin_seuil.setValue(int(self.product_data.get("seuil_alerte", 2)))

        form_layout.addRow("Référence :", self.input_ref)
        form_layout.addRow("Nom :", self.input_nom)
        form_layout.addRow("Catégorie :", self.combo_cat)
        form_layout.addRow("Stock :", self.spin_stock)
        form_layout.addRow("Prix (FCFA) :", self.spin_prix)
        form_layout.addRow("Seuil Alerte :", self.spin_seuil)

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
        self.product_data["categorie"] = self.combo_cat.currentText()
        self.product_data["stock"] = self.spin_stock.value()
        self.product_data["prix"] = self.spin_prix.value()
        self.product_data["seuil_alerte"] = self.spin_seuil.value()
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
            QLineEdit, QComboBox, QSpinBox {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #414141;
                border-radius: 4px;
                padding: 5px;
                min-height: 25px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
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