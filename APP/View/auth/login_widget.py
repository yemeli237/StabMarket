# auth/login_widget.py
import json
import os
import hashlib
import hmac
import sys
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox, QFrame, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QAction

# Ajouter le chemin pour accéder au translation_manager
sys.path.append(str(Path(__file__).resolve().parent.parent))
from settings.translation_manager import TranslationManager, tr


class LoginWidget(QWidget):
    login_success = Signal(dict)
    goto_config = Signal()  # Signal déclenché lors du clic sur le bouton de configuration

    def __init__(self, parent=None):
        super().__init__(parent)
        self.password_visible = False
        self.translation_manager = TranslationManager()
        
        # Chemins d'accès fiables
        self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.users_file = os.path.join(self.base_dir, "users.json")
        self.current_user_file = os.path.join(self.base_dir, "current_user.json")

        self.init_ui()
        self.retranslate_ui()

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Labels
        self.lbl_user.setText(tr("username_label", "login"))
        self.lbl_pwd.setText(tr("password_label", "login"))
        
        # Titres
        self.title_label.setText(tr("title", "login"))
        self.subtitle_label.setText(tr("subtitle", "login"))
        
        # Placeholders
        self.input_username.setPlaceholderText(tr("username_placeholder", "login"))
        self.input_password.setPlaceholderText(tr("password_placeholder", "login"))
        
        # Tooltip du bouton toggle
        self.toggle_pwd_action.setToolTip(tr("toggle_password", "login"))
        
        # Bouton de connexion
        self.btn_login.setText(tr("login_btn", "login"))

    def init_ui(self):
        self.setStyleSheet("background-color: #121212;")
        
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedWidth(380)
        card.setObjectName("LoginCard")
        
        card.setStyleSheet("""
            QFrame#LoginCard {
                background-color: #1e1e1e;
                border: 1px solid #2a2a2a;
                border-radius: 16px;
                padding: 30px;
            }
            
            /* STYLE DES LABELS */
            QLabel.FieldLabel {
                color: #9a9a9a;
                font-size: 19px;
                font-weight: 700;
                letter-spacing: 0.8px;
                margin-top: 4px;
                background-color: #1e1e1e;
            }
            
            /* Titre principal */
            QLabel#TitleLabel {
                color: #ffffff;
                font-size: 24px;
                font-weight: 800;
                letter-spacing: 0.5px;
                background: transparent;
            }
            
            /* Sous-titre / Description */
            QLabel#SubtitleLabel {
                color: #6e6e6e;
                font-size: 12px;
                font-weight: 400;
                background: transparent;
            }
            
            /* Message d'erreur dynamique */
            QLabel#ErrorLabel {
                color: #ff5252;
                font-size: 16px;
                font-weight: 800;
                background: transparent;
                padding: 2px 0px;
            }

            /* STYLE DES CHAMPS DE SAISIE */
            QLineEdit {
                background-color: #262626;
                color: #ffffff;
                border: 1px solid #363636;
                border-radius: 8px;
                padding: 10px 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QLineEdit:focus {
                border: 1px solid #087fc9;
                background-color: #2b2b2b;
            }

            /* STYLE DU BOUTON PRINCIPAL */
            QPushButton#BtnLogin {
                background-color: #087fc9;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
                font-size: 14px;
                margin-top: 6px;
            }
            QPushButton#BtnLogin:hover {
                background-color: #0a94ea;
            }
            QPushButton#BtnLogin:pressed {
                background-color: #0665a3;
            }
            QPushButton#BtnLogin:disabled {
                background-color: #383838;
                color: #666666;
            }

            /* BOUTON CONFIGURATION ROLES / CREATION COMPTE */
            QPushButton#BtnConfigRoles {
                background-color: transparent;
                color: #888888;
                border: 1px dashed #3a3a3a;
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
                font-weight: 600;
                margin-top: 4px;
            }
            QPushButton#BtnConfigRoles:hover {
                color: #ffffff;
                border: 1px solid #087fc9;
                background-color: #262626;
            }
        """)

        # Ombre
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 10)
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(14)
        card_layout.setContentsMargins(0, 0, 0, 0)

        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)

        self.title_label = QLabel()
        self.title_label.setObjectName("TitleLabel")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.subtitle_label = QLabel()
        self.subtitle_label.setObjectName("SubtitleLabel")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addWidget(self.title_label)
        header_layout.addWidget(self.subtitle_label)
        card_layout.addLayout(header_layout)

        user_layout = QVBoxLayout()
        user_layout.setSpacing(6)
        
        self.lbl_user = QLabel()
        self.lbl_user.setProperty("class", "FieldLabel")
        
        self.input_username = QLineEdit()
        self.input_username.returnPressed.connect(self.focus_password)
        
        user_layout.addWidget(self.lbl_user)
        user_layout.addWidget(self.input_username)
        card_layout.addLayout(user_layout)

        pwd_layout = QVBoxLayout()
        pwd_layout.setSpacing(6)

        self.lbl_pwd = QLabel()
        self.lbl_pwd.setProperty("class", "FieldLabel")

        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password.returnPressed.connect(self.handle_login)

        self.toggle_pwd_action = QAction("👁", self.input_password)
        self.input_password.addAction(self.toggle_pwd_action, QLineEdit.ActionPosition.TrailingPosition)
        
        self.toggle_pwd_action.triggered.connect(self.toggle_password_visibility)

        pwd_layout.addWidget(self.lbl_pwd)
        pwd_layout.addWidget(self.input_password)
        card_layout.addLayout(pwd_layout)

        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("ErrorLabel")
        self.lbl_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_error.setWordWrap(True)
        self.lbl_error.hide()  # Masqué par défaut
        card_layout.addWidget(self.lbl_error)

        self.btn_login = QPushButton()
        self.btn_login.setObjectName("BtnLogin")
        self.btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_login.clicked.connect(self.handle_login)
        card_layout.addWidget(self.btn_login)

        # Nouveau Bouton : Redirection vers la configuration des rôles
        self.btn_config_roles = QPushButton("Créer un Rôle")
        self.btn_config_roles.setObjectName("BtnConfigRoles")
        self.btn_config_roles.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_config_roles.clicked.connect(self.goto_config.emit)
        card_layout.addWidget(self.btn_config_roles)

        main_layout.addWidget(card)

    def toggle_password_visibility(self):
        """Affiche ou masque le mot de passe."""
        self.password_visible = not self.password_visible
        mode = (
            QLineEdit.EchoMode.Normal
            if self.password_visible
            else QLineEdit.EchoMode.Password
        )
        self.input_password.setEchoMode(mode)
        self.toggle_pwd_action.setText("🙈" if self.password_visible else "👁")

    def focus_password(self):
        self.input_password.setFocus()

    def show_error(self, message: str):
        """ Affiche un message d'erreur directement sous les champs """
        self.lbl_error.setText(message)
        self.lbl_error.show()

    def clear_error(self):
        """ Efface et masque le message d'erreur """
        self.lbl_error.setText("")
        self.lbl_error.hide()

    def handle_login(self):
        self.clear_error()
        username = self.input_username.text().strip()
        password = self.input_password.text().strip()

        if not username or not password:
            self.show_error(tr("fill_all_fields", "login"))
            return

        self.btn_login.setEnabled(False)
        self.btn_login.setText(tr("verifying", "login"))

        if not os.path.exists(self.users_file):
            error_message = tr("file_not_found", "login").format(path=self.users_file)
            QMessageBox.critical(self, tr("system_error", "login"), error_message)
            self.reset_btn()
            return

        try:
            with open(self.users_file, "r", encoding="utf-8") as f:
                users = json.load(f)
        except Exception as e:
            error_message = tr("read_error_message", "login").format(error=e)
            QMessageBox.critical(self, tr("read_error", "login"), error_message)
            self.reset_btn()
            return

        password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()

        user_found = None
        for u in users:
            # Vérifier le statut (accepter "actif" et "active")
            status = str(u.get("status", "actif")).lower()
            if status not in ["actif", "active"]:
                continue

            if u.get("username") == username:
                stored_pwd = str(u.get("password", ""))
                match_hash = hmac.compare_digest(stored_pwd.lower(), password_hash.lower())
                match_plain = hmac.compare_digest(stored_pwd, password)

                if match_hash or match_plain:
                    user_found = u
                    break

        if user_found:
            try:
                with open(self.current_user_file, "w", encoding="utf-8") as f:
                    json.dump(user_found, f, ensure_ascii=False, indent=4)
            except Exception as e:
                error_message = tr("session_error_message", "login").format(error=e)
                QMessageBox.warning(self, tr("session_error", "login"), error_message)

            self.input_username.clear()
            self.input_password.clear()
            self.reset_btn()
            self.login_success.emit(user_found)
        else:
            self.show_error(tr("invalid_credentials", "login"))
            self.input_password.clear()
            self.input_password.setFocus()
            self.reset_btn()

    def reset_btn(self):
        self.btn_login.setEnabled(True)
        self.btn_login.setText(tr("login_btn", "login"))