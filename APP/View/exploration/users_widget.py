from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
    QComboBox, QFrame, QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
import sys
from pathlib import Path

# Ajouter le chemin pour accéder au translation_manager
sys.path.append(str(Path(__file__).resolve().parent.parent))
from settings.translation_manager import TranslationManager, tr


class UsersWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.translation_manager = TranslationManager()
        self.setup_ui()
        self.retranslate_ui()

    def retranslate_ui(self):
        """Met à jour tous les textes de l'interface selon la langue actuelle."""
        # Titre
        self.lbl_title.setText(tr("title", "users"))
        
        # Champ de recherche
        self.txt_search.setPlaceholderText(tr("search_placeholder", "users"))
        
        # Bouton Ajouter
        self.btn_add_user.setText(tr("add_user", "users"))
        
        # En-têtes du tableau
        self.table_users.setHorizontalHeaderLabels([
            tr("id", "users"),
            tr("fullname", "users"),
            tr("username", "users"),
            tr("role", "users"),
            tr("status", "users")
        ])
        
        # Titre du formulaire
        self.lbl_form_title.setText(tr("details", "users"))
        
        # Labels du formulaire
        self.lbl_fullname.setText(tr("fullname_label", "users"))
        self.lbl_username.setText(tr("username_label", "users"))
        self.lbl_password.setText(tr("password_label", "users"))
        self.lbl_role.setText(tr("role_label", "users"))
        self.lbl_status.setText(tr("status_label", "users"))
        
        # ComboBox Rôle
        current_role = self.cmb_role.currentText()
        self.cmb_role.clear()
        self.cmb_role.addItems([
            tr("role_caissier", "users"),
            tr("role_admin", "users"),
            tr("role_double", "users")
        ])
        
        # ComboBox Statut
        current_status = self.cmb_status.currentText()
        self.cmb_status.clear()
        self.cmb_status.addItems([
            tr("status_active", "users"),
            tr("status_inactive", "users")
        ])
        
        # Boutons
        self.btn_save.setText(tr("save", "users"))
        self.btn_delete.setText(tr("delete", "users"))

    def setup_ui(self):
        # Layout principal vertical
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        top_bar = QHBoxLayout()
        
        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet("font-size: 30px; font-weight: bold; color: #ffffff;")
        top_bar.addWidget(self.lbl_title)

        top_bar.addStretch()

        # Champ de recherche
        self.txt_search = QLineEdit()
        self.txt_search.setFixedWidth(250)
        self.txt_search.setStyleSheet("""
            QLineEdit {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #444444;
                border-radius: 5px;
                padding: 6px 10px;
            }
        """)
        top_bar.addWidget(self.txt_search)

        # Bouton Ajouter
        self.btn_add_user = QPushButton()
        self.btn_add_user.setStyleSheet("""
            QPushButton {
                background-color: #087fc9;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background-color: #0667a5;
            }
        """)
        top_bar.addWidget(self.btn_add_user)

        main_layout.addLayout(top_bar)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(15)

        # TABLEAU DES UTILISATEURS
        self.table_users = QTableWidget()
        self.table_users.setColumnCount(5)
        self.table_users.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_users.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_users.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_users.setStyleSheet("""
            QTableWidget {
                background-color: #1e1e1e;
                color: #ffffff;
                gridline-color: #333333;
                border: 1px solid #333333;
                border-radius: 5px;
            }
            QHeaderView::section {
                background-color: #2b2b2b;
                color: #aaaaaa;
                padding: 8px;
                font-weight: bold;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #087fc9;
            }
        """)
        content_layout.addWidget(self.table_users, stretch=2)

        #  PANNEAU FORMULAIRE
        self.form_frame = QFrame()
        self.form_frame.setStyleSheet("""
            QFrame {
                background-color: #252526;
                border: 1px solid #333333;
                border-radius: 5px;
            }
            QLabel {
                color: #cccccc;
                font-weight: bold;
            }
            QLineEdit, QComboBox {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #444444;
                border-radius: 4px;
                padding: 6px;
            }
        """)
        
        form_layout = QVBoxLayout(self.form_frame)
        form_layout.setSpacing(10)

        self.lbl_form_title = QLabel()
        self.lbl_form_title.setStyleSheet("font-size: 14px; color: #ffffff; border: none;")
        form_layout.addWidget(self.lbl_form_title)

        # Champs du formulaire
        self.lbl_fullname = QLabel()
        form_layout.addWidget(self.lbl_fullname)
        self.txt_fullname = QLineEdit()
        form_layout.addWidget(self.txt_fullname)

        self.lbl_username = QLabel()
        form_layout.addWidget(self.lbl_username)
        self.txt_username = QLineEdit()
        form_layout.addWidget(self.txt_username)

        self.lbl_password = QLabel()
        form_layout.addWidget(self.lbl_password)
        self.txt_password = QLineEdit()
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.txt_password)

        self.lbl_role = QLabel()
        form_layout.addWidget(self.lbl_role)
        self.cmb_role = QComboBox()
        form_layout.addWidget(self.cmb_role)

        self.lbl_status = QLabel()
        form_layout.addWidget(self.lbl_status)
        self.cmb_status = QComboBox()
        form_layout.addWidget(self.cmb_status)

        form_layout.addStretch()

        # Boutons d'action du formulaire
        btn_layout = QHBoxLayout()
        
        self.btn_save = QPushButton()
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 8px;
            }
            QPushButton:hover { background-color: #218838; }
        """)
        
        self.btn_delete = QPushButton()
        self.btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 8px;
            }
            QPushButton:hover { background-color: #c82333; }
        """)

        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_delete)
        form_layout.addLayout(btn_layout)

        content_layout.addWidget(self.form_frame, stretch=1)

        main_layout.addLayout(content_layout)