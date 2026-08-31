import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QLabel, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QSpinBox, QComboBox, QDialogButtonBox, QTextEdit, QPushButton
)

# Résolution sécurisée du chemin pour importer test_logique
BASE_DIR = Path(__file__).resolve().parent.parent.parent
TEST_DIR = BASE_DIR / 'test'
if str(TEST_DIR) not in sys.path:
    sys.path.append(str(TEST_DIR))

# Ajouter le chemin pour accéder au translation_manager
VIEW_DIR = Path(__file__).resolve().parent.parent
if str(VIEW_DIR) not in sys.path:
    sys.path.append(str(VIEW_DIR))

from settings.translation_manager import TranslationManager, tr

try:
    import test_app.test_logique as test
except ImportError:
    test = None


class DialogEditProduit(QDialog):
    def __init__(self, product_data, parent=None):
        super().__init__(parent)
        self.product_data = product_data.copy() if product_data else {}
        self.action_effectuee = False  # Drapeau d'état
        self.translation_manager = TranslationManager()
        
        self.setup_ui()
        self.apply_styles()
        self.retranslate_ui()

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Titre de la fenêtre
        product_name = self.product_data.get('nom', '')
        self.setWindowTitle(tr("edit_title", "product_dialog").format(name=product_name))
        
        # Labels du formulaire
        if hasattr(self, 'lbl_ref'):
            self.lbl_ref.setText(tr("reference", "product_dialog"))
        if hasattr(self, 'lbl_date'):
            self.lbl_date.setText(tr("date", "product_dialog"))
        if hasattr(self, 'lbl_nom'):
            self.lbl_nom.setText(tr("name", "product_dialog"))
        if hasattr(self, 'lbl_cat'):
            self.lbl_cat.setText(tr("category", "product_dialog"))
        if hasattr(self, 'lbl_prix_achat'):
            self.lbl_prix_achat.setText(tr("purchase_price", "product_dialog"))
        if hasattr(self, 'lbl_prix_vente'):
            self.lbl_prix_vente.setText(tr("sale_price", "product_dialog"))
        if hasattr(self, 'lbl_prix_reduc'):
            self.lbl_prix_reduc.setText(tr("discount_price", "product_dialog"))
        if hasattr(self, 'lbl_seuil'):
            self.lbl_seuil.setText(tr("alert_threshold", "product_dialog"))
        if hasattr(self, 'lbl_description'):
            self.lbl_description.setText(tr("description", "product_dialog"))
        
        # Boutons d'action
        self.btn_renvoyer.setText(tr("send_to_store", "product_dialog"))
        self.btn_retirer.setText(tr("remove", "product_dialog"))

    @staticmethod
    def _to_int(value, default=0):
        if value is None:
            return default
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return default

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        # 1. ID / Réf
        self.input_ref = QLineEdit(str(self.product_data.get("ref", "")))
        self.input_ref.setReadOnly(True)
        self.input_ref.setObjectName("readOnlyField")
        self.lbl_ref = QLabel(tr("reference", "product_dialog"))

        # 2. Date
        self.input_date = QLineEdit(str(self.product_data.get("date", "-")))
        self.input_date.setReadOnly(True)
        self.input_date.setObjectName("readOnlyField")
        self.lbl_date = QLabel(tr("date", "product_dialog"))

        # 3. Nom
        self.input_nom = QLineEdit(str(self.product_data.get("nom", "")))
        self.lbl_nom = QLabel(tr("name", "product_dialog"))

        # 4. Catégorie
        self.combo_cat = QComboBox()
        self.combo_cat.setEditable(True)
        self.lbl_cat = QLabel(tr("category", "product_dialog"))

        # 5. Prix Achat (Lecture seule)
        prix_achat_val = self._to_int(self.product_data.get("prix_achat"))
        self.input_prix_achat = QLineEdit(str(prix_achat_val))
        self.input_prix_achat.setReadOnly(True)
        self.input_prix_achat.setObjectName("readOnlyField")
        self.lbl_prix_achat = QLabel(tr("purchase_price", "product_dialog"))

        # 6. Prix Vente
        self.spin_prix_vente = QSpinBox()
        self.spin_prix_vente.setRange(0, 100_000_000)
        self.spin_prix_vente.setSingleStep(1000)
        prix_initial = self.product_data.get("prix", self.product_data.get("prix_vente"))
        self.spin_prix_vente.setValue(self._to_int(prix_initial))
        self.lbl_prix_vente = QLabel(tr("sale_price", "product_dialog"))

        # 7. Prix Réduit
        self.spin_prix_reduc = QSpinBox()
        self.spin_prix_reduc.setRange(0, 100_000_000)
        self.spin_prix_reduc.setSingleStep(1000)
        self.spin_prix_reduc.setValue(self._to_int(self.product_data.get("prix_reduc")))
        self.lbl_prix_reduc = QLabel(tr("discount_price", "product_dialog"))

        # 8. Seuil Alerte
        self.spin_seuil = QSpinBox()
        self.spin_seuil.setRange(1, 1000)
        self.spin_seuil.setValue(self._to_int(self.product_data.get("seuil_alerte"), default=5))
        self.lbl_seuil = QLabel(tr("alert_threshold", "product_dialog"))

        # 9. Description
        self.text_description = QTextEdit()
        self.text_description.setPlainText(str(self.product_data.get("description", "")))
        self.text_description.setMaximumHeight(80)
        self.lbl_description = QLabel(tr("description", "product_dialog"))

        # Ajout au layout
        form_layout.addRow(self.lbl_ref, self.input_ref)
        form_layout.addRow(self.lbl_date, self.input_date)
        form_layout.addRow(self.lbl_nom, self.input_nom)
        form_layout.addRow(self.lbl_cat, self.combo_cat)
        form_layout.addRow(self.lbl_prix_achat, self.input_prix_achat)
        form_layout.addRow(self.lbl_prix_vente, self.spin_prix_vente)
        form_layout.addRow(self.lbl_prix_reduc, self.spin_prix_reduc)
        form_layout.addRow(self.lbl_seuil, self.spin_seuil)
        form_layout.addRow(self.lbl_description, self.text_description)

        layout.addLayout(form_layout)

        # --- Boutons Action Spécifiques ---
        actions_layout = QHBoxLayout()
        
        self.btn_renvoyer = QPushButton(tr("send_to_store", "product_dialog"))
        self.btn_renvoyer.setStyleSheet("background-color: #d97706; color: white;")
        self.btn_renvoyer.clicked.connect(self.action_renvoyer)

        self.btn_retirer = QPushButton(tr("remove", "product_dialog"))
        self.btn_retirer.setStyleSheet("background-color: #dc2626; color: white;")
        self.btn_retirer.clicked.connect(self.action_retirer)

        actions_layout.addWidget(self.btn_renvoyer)
        actions_layout.addWidget(self.btn_retirer)
        layout.addLayout(actions_layout)

        # Boutons valider / annuler
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

        layout.addWidget(self.button_box)

    def action_renvoyer(self):
        dlg = DialogTransfertQuantite(self.product_data, mode="renvoyer", parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            qty = dlg.get_quantite()
            import test_boutique as boutique
            if boutique.renvoyer_au_magasin(self.product_data.get("ref"), qty):
                self.action_effectuee = True
                self.done(QDialog.DialogCode.Accepted)

    def action_retirer(self):
        dlg = DialogTransfertQuantite(self.product_data, mode="retirer", parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            qty = dlg.get_quantite()
            import test_boutique as boutique
            if boutique.retirer_produit_boutique(self.product_data.get("ref"), qty):
                self.action_effectuee = True
                self.done(QDialog.DialogCode.Accepted)

    def get_updated_data(self):
        self.product_data["nom"] = self.input_nom.text().strip()
        self.product_data["categorie"] = self.combo_cat.currentText().strip()
        self.product_data["prix_vente"] = self.spin_prix_vente.value()
        self.product_data["prix"] = self.spin_prix_vente.value()
        self.product_data["prix_reduction"] = self.spin_prix_reduc.value()
        self.product_data["prix_reduc"] = self.spin_prix_reduc.value()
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
                padding: 4px;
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
            QPushButton:hover { 
                background-color: #0b91df; 
            }
            QDialog { background-color: #1e1e1e; color: #ffffff; }
            QLabel { color: #cccccc; font-weight: bold; }
            QLineEdit, QComboBox, QSpinBox, QTextEdit {
                background-color: #2b2b2b; color: #ffffff;
                border: 1px solid #414141; border-radius: 4px; padding: 4px;
            }
            QLineEdit#readOnlyField { background-color: #222222; color: #777777; }
            QPushButton {
                font-weight: bold; border: none; border-radius: 4px; padding: 6px 12px;
            }
        """)


class DialogTransfertQuantite(QDialog):
    def __init__(self, product_data, mode="renvoyer", parent=None):
        super().__init__(parent)
        self.product_data = product_data
        self.mode = mode  # "renvoyer" ou "retirer"
        self.translation_manager = TranslationManager()
        
        self.setup_ui()
        self.retranslate_ui()

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Titre de la fenêtre
        if self.mode == "renvoyer":
            titre = tr("transfer_title_send", "product_dialog")
        else:
            titre = tr("transfer_title_remove", "product_dialog")
        
        product_name = self.product_data.get('nom', '')
        self.setWindowTitle(f"{titre} - {product_name}")
        
        # Labels du formulaire
        self.lbl_nom.setText(tr("product_name", "product_dialog"))
        self.lbl_stock.setText(tr("store_stock", "product_dialog"))
        
        # Label de quantité selon le mode
        if self.mode == "renvoyer":
            self.lbl_qty.setText(tr("qty_to_send", "product_dialog"))
        else:
            self.lbl_qty.setText(tr("qty_to_remove", "product_dialog"))

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        
        # 1. Nom (non modifiable)
        self.input_nom = QLineEdit(str(self.product_data.get("nom", "")))
        self.input_nom.setReadOnly(True)
        self.lbl_nom = QLabel(tr("product_name", "product_dialog"))
        
        # 2. Quantité actuelle en boutique (non modifiable)
        stock_actuel = int(float(self.product_data.get("stock", 0)))
        self.input_stock = QLineEdit(str(stock_actuel))
        self.input_stock.setReadOnly(True)
        self.lbl_stock = QLabel(tr("store_stock", "product_dialog"))

        # 3. Quantité à transférer / retirer
        self.spin_quantite = QSpinBox()
        self.spin_quantite.setRange(1, max(1, stock_actuel))
        self.spin_quantite.setValue(1)
        self.lbl_qty = QLabel()

        form.addRow(self.lbl_nom, self.input_nom)
        form.addRow(self.lbl_stock, self.input_stock)
        form.addRow(self.lbl_qty, self.spin_quantite)

        layout.addLayout(form)

        # Boutons de confirmation
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

    def get_quantite(self):
        return self.spin_quantite.value()