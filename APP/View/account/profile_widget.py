import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from account.profile_controller import ProfileController
from settings.translation_manager import TranslationManager, tr

ROLE_COLORS = {
    "Double": "#087fc9",
    "Caissier": "#8e44ad",
    "Gérant": "#e67e22",
    "Administrateur": "#c0392b",
}
DEFAULT_AVATAR_COLOR = "#5c6bc0"


class ProfileWidget(QWidget):
    logout_requested = Signal()
    logged_out = Signal()

    def __init__(self, parent=None, controller=None):
        super().__init__(parent)
        self.controller = controller or ProfileController()
        self.translation_manager = TranslationManager()

        self.old_pwd_visible = False
        self.new_pwd_visible = False
        self._initial_fullname = ""
        self._initial_username = ""

        self.init_ui()
        self.retranslate_ui()
        self.load_user_data()

    def init_ui(self):
        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.setSpacing(0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("background-color: #101010;")

        content = QWidget()
        content.setStyleSheet(self._get_stylesheet())

        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(18)

        # 1. Header (Pleine largeur)
        main_layout.addWidget(self._build_header_card())

        # 2. Conteneur horizontal pour Info + Sécurité côte à côte
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(18)
        cards_layout.setContentsMargins(0, 0, 0, 0)

        cards_layout.addWidget(self._build_info_card(), 1)
        cards_layout.addWidget(self._build_password_card(), 1)

        main_layout.addLayout(cards_layout)
        main_layout.addStretch(1)

        scroll_area.setWidget(content)
        page_layout.addWidget(scroll_area)

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Header
        self.btn_logout.setText(tr("logout", "profile"))
        
        # Info Card
        self.lbl_personal_info_title.setText(tr("personal_info", "profile"))
        self.lbl_personal_info_hint.setText(tr("personal_info_hint", "profile"))
        self.lbl_fullname.setText(tr("fullname", "profile"))
        self.input_fullname.setPlaceholderText(tr("fullname_placeholder", "profile"))
        self.lbl_username_field.setText(tr("username", "profile"))
        self.input_username.setPlaceholderText(tr("username_placeholder", "profile"))
        self.lbl_username_hint.setText(tr("username_hint", "profile"))
        self.btn_save_info.setText(tr("save_info", "profile"))
        
        # Password Card
        self.lbl_security_title.setText(tr("security", "profile"))
        self.lbl_security_hint.setText(tr("security_hint", "profile"))
        self.lbl_old_pwd.setText(tr("old_password", "profile"))
        self.lbl_new_pwd.setText(tr("new_password", "profile"))
        self.lbl_confirm_pwd.setText(tr("confirm_password", "profile"))
        self.btn_change_pwd.setText(tr("change_password", "profile"))
        
        # Mettre à jour le feedback si nécessaire
        self._update_password_feedback()

    def _build_header_card(self) -> QFrame:
        card = QFrame()
        card.setProperty("class", "Card")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(18)

        self.lbl_avatar = QLabel("?")
        self.lbl_avatar.setFixedSize(94, 94)
        self.lbl_avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_avatar.setObjectName("Avatar")

        info_layout = QVBoxLayout()
        info_layout.setSpacing(6)

        self.lbl_display_name = QLabel()
        self.lbl_display_name.setObjectName("TitleLabel")

        self.lbl_username = QLabel("")
        self.lbl_username.setObjectName("SubtitleLabel")

        badges_layout = QHBoxLayout()
        badges_layout.setSpacing(8)
        self.lbl_role = QLabel()
        self.lbl_role.setObjectName("RoleBadge")
        self.lbl_status = QLabel()
        self.lbl_status.setObjectName("StatusBadgeActive")
        badges_layout.addWidget(self.lbl_role)
        badges_layout.addWidget(self.lbl_status)
        badges_layout.addStretch()

        info_layout.addWidget(self.lbl_display_name)
        info_layout.addWidget(self.lbl_username)
        info_layout.addLayout(badges_layout)

        self.btn_logout = QPushButton()
        self.btn_logout.setObjectName("BtnLogout")
        self.btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_logout.clicked.connect(self.handle_logout)

        layout.addWidget(self.lbl_avatar)
        layout.addLayout(info_layout, 1)
        layout.addWidget(self.btn_logout, 0, Qt.AlignmentFlag.AlignTop)

        return card

    def _build_info_card(self) -> QFrame:
        card = QFrame()
        card.setProperty("class", "Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(10)

        self.lbl_personal_info_title = QLabel()
        self.lbl_personal_info_title.setObjectName("SectionTitle")
        self.lbl_personal_info_hint = QLabel()
        self.lbl_personal_info_hint.setObjectName("HintLabel")
        layout.addWidget(self.lbl_personal_info_title)
        layout.addWidget(self.lbl_personal_info_hint)

        self.lbl_fullname = QLabel()
        self.lbl_fullname.setProperty("class", "FieldLabel")
        self.input_fullname = QLineEdit()
        self.input_fullname.textChanged.connect(self._on_info_changed)

        self.lbl_username_field = QLabel()
        self.lbl_username_field.setProperty("class", "FieldLabel")
        self.input_username = QLineEdit()
        self.input_username.textChanged.connect(self._on_info_changed)

        self.lbl_username_hint = QLabel()
        self.lbl_username_hint.setObjectName("HintLabel")
        self.lbl_username_hint.setWordWrap(True)

        layout.addWidget(self.lbl_fullname)
        layout.addWidget(self.input_fullname)
        layout.addWidget(self.lbl_username_field)
        layout.addWidget(self.input_username)
        layout.addWidget(self.lbl_username_hint)

        layout.addStretch()

        self.btn_save_info = QPushButton()
        self.btn_save_info.setProperty("class", "PrimaryBtn")
        self.btn_save_info.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_save_info.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.btn_save_info.setEnabled(False)
        self.btn_save_info.clicked.connect(self.handle_save_info)
        layout.addWidget(self.btn_save_info)

        return card

    def _build_password_card(self) -> QFrame:
        card = QFrame()
        card.setProperty("class", "Card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(10)

        self.lbl_security_title = QLabel()
        self.lbl_security_title.setObjectName("SectionTitle")
        self.lbl_security_hint = QLabel()
        self.lbl_security_hint.setObjectName("HintLabel")
        layout.addWidget(self.lbl_security_title)
        layout.addWidget(self.lbl_security_hint)

        self.lbl_old_pwd = QLabel()
        self.lbl_old_pwd.setProperty("class", "FieldLabel")
        self.input_old_pwd = QLineEdit()
        self.input_old_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_old_pwd.setStyleSheet("padding-right: 36px;")
        self.btn_toggle_old = self._create_eye_button(
            self.input_old_pwd, self.toggle_old_pwd
        )

        self.lbl_new_pwd = QLabel()
        self.lbl_new_pwd.setProperty("class", "FieldLabel")
        self.input_new_pwd = QLineEdit()
        self.input_new_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_new_pwd.setStyleSheet("padding-right: 36px;")
        self.input_new_pwd.textChanged.connect(self._update_password_feedback)
        self.btn_toggle_new = self._create_eye_button(
            self.input_new_pwd, self.toggle_new_pwd
        )

        self.lbl_confirm_pwd = QLabel()
        self.lbl_confirm_pwd.setProperty("class", "FieldLabel")
        self.input_confirm_pwd = QLineEdit()
        self.input_confirm_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_confirm_pwd.textChanged.connect(
            self._update_password_feedback
        )

        self.lbl_pwd_feedback = QLabel("")
        self.lbl_pwd_feedback.setObjectName("HintLabel")

        layout.addWidget(self.lbl_old_pwd)
        layout.addWidget(self.input_old_pwd)
        layout.addWidget(self.lbl_new_pwd)
        layout.addWidget(self.input_new_pwd)
        layout.addWidget(self.lbl_confirm_pwd)
        layout.addWidget(self.input_confirm_pwd)
        layout.addWidget(self.lbl_pwd_feedback)

        layout.addStretch()

        self.btn_change_pwd = QPushButton()
        self.btn_change_pwd.setProperty("class", "PrimaryBtn")
        self.btn_change_pwd.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_change_pwd.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.btn_change_pwd.clicked.connect(self.handle_change_password)
        layout.addWidget(self.btn_change_pwd)

        return card

    def _create_eye_button(self, parent_input: QLineEdit, callback) -> QToolButton:
        btn = QToolButton(parent_input)
        btn.setProperty("class", "EyeBtn")
        btn.setText("👁")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedSize(28, 28)
        btn.clicked.connect(callback)

        layout = QHBoxLayout(parent_input)
        layout.setContentsMargins(0, 0, 6, 0)
        layout.addStretch()
        layout.addWidget(btn)
        return btn

    def toggle_old_pwd(self):
        self.old_pwd_visible = not self.old_pwd_visible
        mode = (
            QLineEdit.EchoMode.Normal
            if self.old_pwd_visible
            else QLineEdit.EchoMode.Password
        )
        self.input_old_pwd.setEchoMode(mode)
        self.btn_toggle_old.setText("🙈" if self.old_pwd_visible else "👁")

    def toggle_new_pwd(self):
        self.new_pwd_visible = not self.new_pwd_visible
        mode = (
            QLineEdit.EchoMode.Normal
            if self.new_pwd_visible
            else QLineEdit.EchoMode.Password
        )
        self.input_new_pwd.setEchoMode(mode)
        self.btn_toggle_new.setText("🙈" if self.new_pwd_visible else "👁")

    def _on_info_changed(self, _text: str = ""):
        fullname = self.input_fullname.text().strip()
        username = self.input_username.text().strip()

        fullname_changed = (fullname != self._initial_fullname) and (fullname != "")
        username_changed = (username != self._initial_username) and (username != "")

        self.btn_save_info.setEnabled(fullname_changed or username_changed)

    def _update_password_feedback(self):
        new_p = self.input_new_pwd.text()
        confirm_p = self.input_confirm_pwd.text()

        if not new_p and not confirm_p:
            self.lbl_pwd_feedback.setText("")
            return

        if new_p and len(new_p) < 4:
            self.lbl_pwd_feedback.setText(tr("password_min_length", "profile"))
            self.lbl_pwd_feedback.setStyleSheet("color: #e67e22;")
            return

        if confirm_p:
            if new_p == confirm_p:
                self.lbl_pwd_feedback.setText(tr("password_match", "profile"))
                self.lbl_pwd_feedback.setStyleSheet("color: #4caf50;")
            else:
                self.lbl_pwd_feedback.setText(tr("password_mismatch", "profile"))
                self.lbl_pwd_feedback.setStyleSheet("color: #ff5252;")
        else:
            self.lbl_pwd_feedback.setText("")

    def _initials_for(self, fullname: str, username: str) -> str:
        name = fullname.strip() or username.strip()
        if not name:
            return "?"
        parts = [p for p in name.split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return name[:2].upper()

    def load_user_data(self):
        user = self.controller.get_current_user()
        if not user:
            return

        fullname = user.get("fullname", "")
        username = user.get("username", tr("unknown_user", "profile"))
        role = user.get("role", tr("default_role", "profile"))
        status = user.get("status", tr("active", "profile"))

        self.lbl_display_name.setText(fullname or username)
        self.lbl_username.setText(f"@{username}")
        self.lbl_role.setText(f"{tr('role_label', 'profile')} {role}")

        # Traduire le statut si nécessaire
        if status.lower() in ["actif", "active"]:
            self.lbl_status.setText(tr("active", "profile"))
            self.lbl_status.setObjectName("StatusBadgeActive")
        else:
            self.lbl_status.setText(tr("inactive", "profile"))
            self.lbl_status.setObjectName("StatusBadgeInactive")
        self.lbl_status.setStyleSheet("")

        self.lbl_avatar.setText(self._initials_for(fullname, username))
        avatar_color = ROLE_COLORS.get(role, DEFAULT_AVATAR_COLOR)
        self.lbl_avatar.setStyleSheet(
            f"background-color: {avatar_color}; color: #ffffff; border-radius: 45px; font-size: 40px; font-weight: 800;"
        )

        self._initial_fullname = fullname.strip()
        self._initial_username = username.strip()
        self.input_fullname.setText(fullname)
        self.input_username.setText(username)
        self.btn_save_info.setEnabled(False)

        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)

    def handle_save_info(self):
        fullname = self.input_fullname.text().strip()
        username = self.input_username.text().strip()

        success, message, _ = self.controller.update_profile_info(fullname, username)

        if success:
            QMessageBox.information(self, tr("success_title", "profile"), message)
            self.load_user_data()
        else:
            QMessageBox.warning(self, tr("error_title", "profile"), message)

    def handle_change_password(self):
        old_p = self.input_old_pwd.text().strip()
        new_p = self.input_new_pwd.text().strip()
        confirm_p = self.input_confirm_pwd.text().strip()

        success, message = self.controller.change_password(old_p, new_p, confirm_p)

        if success:
            QMessageBox.information(self, tr("success_title", "profile"), message)
            self.input_old_pwd.clear()
            self.input_new_pwd.clear()
            self.input_confirm_pwd.clear()
            self.lbl_pwd_feedback.setText("")
        else:
            QMessageBox.warning(self, tr("error_title", "profile"), message)

    def handle_logout(self):
        reply = QMessageBox.question(
            self,
            tr("confirm_logout_title", "profile"),
            tr("confirm_logout_message", "profile"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.controller.logout()
            self.logout_requested.emit()
            self.logged_out.emit()

    def _get_stylesheet(self) -> str:
        return """
            /* --- APPLICATION GLOBALE --- */
            QWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: "Segoe UI", -apple-system, sans-serif;
            }

            /* --- CARTE / CONTENEUR --- */
            QFrame.Card {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 12px;
            }

            /* --- AVATAR & PROFIL --- */
            QLabel#Avatar {
                background-color: #087fc9;
                color: #ffffff;
                border-radius: 32px;
                font-size: 22px;
                font-weight: 800;
            }

            /* --- TEXTES & LABELS --- */
            QLabel#TitleLabel {
                color: #ffffff;
                font-size: 34px;
                font-weight: 800;
                letter-spacing: 0.2px;
                background-color: #252525;
            }
            QLabel#SubtitleLabel {
                background-color: #252525;
                color: #aaaaaa;
                font-size: 22px;
            }
            QLabel#SectionTitle {
                color: #ffffff;
                font-size: 30px;
                font-weight: 700;
                letter-spacing: 0.3px;
                background-color: #252525;
            }
            QLabel.FieldLabel {
                color: #aaaaaa;
                font-size: 16px;
                font-weight: 700;
                letter-spacing: 0.8px;
                margin-top: 6px;
                background-color: #252525;
            }
            QLabel#HintLabel {
                color: #777777;
                font-size: 15px;
                margin-bottom: 4px;
                background-color: #252525;
            }

            /*  BADGES (RÔLE ET STATUTS)  */
            QLabel#RoleBadge {
                background-color: #1a1a1a;
                color: #087fc9;
                border: 1px solid #087fc9;
                border-radius: 12px;
                padding: 3px 12px;
                font-size: 15px;
                font-weight: bold;
            }
            QLabel#StatusBadgeActive {
                background-color: #18301f;
                color: #4caf50;
                border: 1px solid #2e7d32;
                border-radius: 12px;
                padding: 3px 12px;
                font-size: 15px;
                font-weight: bold;
            }
            QLabel#StatusBadgeInactive {
                background-color: #381a1a;
                color: #ff5252;
                border: 1px solid #7d2e2e;
                border-radius: 12px;
                padding: 3px 12px;
                font-size: 15px;
                font-weight: bold;
            }

            /* --- CHAMPS DE SAISIE --- */
            QLineEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #3c3c3c;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
            }
            QLineEdit:hover {
                border: 1px solid #555555;
            }
            QLineEdit:focus {
                border: 1px solid #087fc9;
                background-color: #222222;
            }
            QLineEdit#ReadOnlyField {
                color: #777777;
                background-color: #181818;
                border: 1px solid #2a2a2a;
            }

            /* --- BOUTONS --- */
            QPushButton.PrimaryBtn {
                background-color: #087fc9;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 10px 24px;
                font-weight: bold;
                font-size: 13px;
                margin-top: 8px;
            }
            QPushButton.PrimaryBtn:hover {
                background-color: #0b91df;
            }
            QPushButton.PrimaryBtn:pressed {
                background-color: #066ba8;
            }
            QPushButton.PrimaryBtn:disabled {
                background-color: #333333;
                color: #777777;
            }

            QPushButton#BtnLogout {
                background-color: transparent;
                color: #ff5252;
                border: 1px solid #ff5252;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton#BtnLogout:hover {
                background-color: #381a1a;
                color: #ff6b6b;
            }
            QPushButton#BtnLogout:pressed {
                background-color: #2a1212;
            }

            QToolButton.EyeBtn {
                background: transparent;
                border: none;
                color: #aaaaaa;
                font-size: 15px;
            }
            QToolButton.EyeBtn:hover {
                color: #ffffff;
            }
        """