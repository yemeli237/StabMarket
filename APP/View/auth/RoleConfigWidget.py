# auth/role_config_widget.py
import json
import os
import hashlib
import sys
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox, QFrame, QComboBox, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QAction

# Ajouter le chemin pour accéder au translation_manager
sys.path.append(str(Path(__file__).resolve().parent.parent))
from settings.translation_manager import TranslationManager, tr


class RoleConfigWidget(QWidget):
    # Signal pour retourner à la page de connexion
    back_to_login = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.password_visible = False
        self.translation_manager = TranslationManager()

        # Chemins d'accès fiables
        self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.users_file = os.path.join(self.base_dir, "users.json")

        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("background-color: #121212;")

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedWidth(420)
        card.setObjectName("ConfigCard")

        card.setStyleSheet("""
            QFrame#ConfigCard {
                background-color: #1e1e1e;
                border: 1px solid #2a2a2a;
                border-radius: 16px;
                padding: 30px;
            }

            QLabel.FieldLabel {
                color: #9a9a9a;
                font-size: 14px;
                font-weight: 700;
                letter-spacing: 0.8px;
                margin-top: 4px;
                background-color: #1e1e1e;
            }

            QLabel#TitleLabel {
                color: #ffffff;
                font-size: 22px;
                font-weight: 800;
                letter-spacing: 0.5px;
                background: transparent;
            }

            QLabel#SubtitleLabel {
                color: #6e6e6e;
                font-size: 12px;
                font-weight: 400;
                background: transparent;
            }

            QLabel#ErrorLabel {
                color: #ff5252;
                font-size: 14px;
                font-weight: 800;
                background: transparent;
                padding: 2px 0px;
            }

            QLineEdit, QComboBox {
                background-color: #262626;
                color: #ffffff;
                border: 1px solid #363636;
                border-radius: 8px;
                padding: 10px 12px;
                font-size: 15px;
                font-weight: bold;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #087fc9;
                background-color: #2b2b2b;
            }

            QComboBox::drop-down {
                border: 0px;
            }

            QComboBox QAbstractItemView {
                background-color: #262626;
                color: #ffffff;
                selection-background-color: #087fc9;
            }

            QPushButton#BtnSave {
                background-color: #27ae60;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
                font-size: 14px;
                margin-top: 6px;
            }

            QPushButton#BtnSave:hover {
                background-color: #2ecc71;
            }

            QPushButton#BtnSave:pressed {
                background-color: #1e8449;
            }

            QPushButton#BtnBack {
                background-color: transparent;
                color: #087fc9;
                border: 1px solid #087fc9;
                border-radius: 8px;
                padding: 8px;
                font-weight: bold;
                font-size: 13px;
                margin-top: 4px;
            }

            QPushButton#BtnBack:hover {
                background-color: rgba(8, 127, 201, 0.1);
            }
        """)

        # Ombre
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 10)
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)
        card_layout.setContentsMargins(0, 0, 0, 0)

        # Entête
        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)

        self.title_label = QLabel("Configuration des Rôles")
        self.title_label.setObjectName("TitleLabel")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.subtitle_label = QLabel("Créer un utilisateur par défaut & lui attribuer un rôle")
        self.subtitle_label.setObjectName("SubtitleLabel")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addWidget(self.title_label)
        header_layout.addWidget(self.subtitle_label)
        card_layout.addLayout(header_layout)

        # Nom complet
        layout_name = QVBoxLayout()
        layout_name.setSpacing(4)
        lbl_name = QLabel("Nom Complet")
        lbl_name.setProperty("class", "FieldLabel")
        self.input_fullname = QLineEdit()
        self.input_fullname.setPlaceholderText("Ex: Jean Dupont")
        layout_name.addWidget(lbl_name)
        layout_name.addWidget(self.input_fullname)
        card_layout.addLayout(layout_name)

        # Nom d'utilisateur
        layout_user = QVBoxLayout()
        layout_user.setSpacing(4)
        lbl_user = QLabel("Nom d'utilisateur")
        lbl_user.setProperty("class", "FieldLabel")
        self.input_username = QLineEdit()
        self.input_username.setPlaceholderText("Ex: admin_main")
        layout_user.addWidget(lbl_user)
        layout_user.addWidget(self.input_username)
        card_layout.addLayout(layout_user)

        # Mot de passe
        layout_pwd = QVBoxLayout()
        layout_pwd.setSpacing(4)
        lbl_pwd = QLabel("Mot de passe")
        lbl_pwd.setProperty("class", "FieldLabel")
        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password.setPlaceholderText("Entrez le mot de passe")

        self.toggle_pwd_action = QAction("👁", self.input_password)
        self.input_password.addAction(self.toggle_pwd_action, QLineEdit.ActionPosition.TrailingPosition)
        self.toggle_pwd_action.triggered.connect(self.toggle_password_visibility)

        layout_pwd.addWidget(lbl_pwd)
        layout_pwd.addWidget(self.input_password)
        card_layout.addLayout(layout_pwd)

        # Attribution du Rôle
        layout_role = QVBoxLayout()
        layout_role.setSpacing(4)
        lbl_role = QLabel("Rôle / Droits d'accès")
        lbl_role.setProperty("class", "FieldLabel")

        self.combo_role = QComboBox()
        self.combo_role.addItems([
            "Double",
            "Admin",
            "Caissier",
        ])
        layout_role.addWidget(lbl_role)
        layout_role.addWidget(self.combo_role)
        card_layout.addLayout(layout_role)

        # Message d'erreur
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("ErrorLabel")
        self.lbl_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_error.setWordWrap(True)
        self.lbl_error.hide()
        card_layout.addWidget(self.lbl_error)

        # Boutons d'action
        self.btn_save = QPushButton("Enregistrer le Rôle")
        self.btn_save.setObjectName("BtnSave")
        self.btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save.clicked.connect(self.handle_save_user)
        card_layout.addWidget(self.btn_save)

        self.btn_back = QPushButton("Déjà un Rôle ?")
        self.btn_back.setObjectName("BtnBack")
        self.btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_back.clicked.connect(self.back_to_login.emit)
        card_layout.addWidget(self.btn_back)

        main_layout.addWidget(card)

    def toggle_password_visibility(self):
        self.password_visible = not self.password_visible
        mode = QLineEdit.EchoMode.Normal if self.password_visible else QLineEdit.EchoMode.Password
        self.input_password.setEchoMode(mode)
        self.toggle_pwd_action.setText("🙈" if self.password_visible else "👁")

    def show_error(self, message: str):
        self.lbl_error.setText(message)
        self.lbl_error.show()

    def clear_error(self):
        self.lbl_error.setText("")
        self.lbl_error.hide()

    def handle_save_user(self):
        self.clear_error()

        name = self.input_fullname.text().strip()
        username = self.input_username.text().strip()
        password = self.input_password.text().strip()
        role = self.combo_role.currentText()

        if not name or not username or not password:
            self.show_error("Veuillez remplir tous les champs.")
            return

        users = []
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, "r", encoding="utf-8") as f:
                    users = json.load(f)
            except Exception as e:
                self.show_error(f"Erreur lors de la lecture des utilisateurs : {e}")
                return

        # Vérifier si l'utilisateur existe déjà
        for u in users:
            if u.get("username", "").lower() == username.lower():
                self.show_error("Cet identifiant d'utilisateur existe déjà.")
                return

        # Hachage du mot de passe
        password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()

        # Nouveau compte
        new_user = {
            "id": len(users) + 1,
            "fullname": name,
            "username": username,
            "password": password_hash,
            "role": role,
            "status": "actif"
        }

        users.append(new_user)

        try:
            with open(self.users_file, "w", encoding="utf-8") as f:
                json.dump(users, f, ensure_ascii=False, indent=4)

            QMessageBox.information(
                self, 
                "Succès", 
                f"L'utilisateur '{username}' avec le rôle '{role}' a été créé avec succès !"
            )
            # Réinitialiser les champs
            self.input_fullname.clear()
            self.input_username.clear()
            self.input_password.clear()

            # Émettre le signal pour revenir au login
            self.back_to_login.emit()

        except Exception as e:
            self.show_error(f"Impossible de sauvegarder l'utilisateur : {e}")