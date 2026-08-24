from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
    QComboBox, QFrame, QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class UsersWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        # Layout principal vertical
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        top_bar = QHBoxLayout()
        
        lbl_title = QLabel("Gestion des Utilisateurs")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        top_bar.addWidget(lbl_title)

        top_bar.addStretch()

        # Champ de recherche
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Rechercher un utilisateur...")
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
        self.btn_add_user = QPushButton("+ Nouvel utilisateur")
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
        self.table_users.setHorizontalHeaderLabels(["ID", "Nom complet", "Identifiant", "Rôle", "Statut"])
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

        lbl_form_title = QLabel("Détails de l'utilisateur")
        lbl_form_title.setStyleSheet("font-size: 14px; color: #ffffff; border: none;")
        form_layout.addWidget(lbl_form_title)

        # Champs du formulaire
        form_layout.addWidget(QLabel("Nom complet :"))
        self.txt_fullname = QLineEdit()
        form_layout.addWidget(self.txt_fullname)

        form_layout.addWidget(QLabel("Nom d'utilisateur :"))
        self.txt_username = QLineEdit()
        form_layout.addWidget(self.txt_username)

        form_layout.addWidget(QLabel("Mot de passe :"))
        self.txt_password = QLineEdit()
        self.txt_password.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.txt_password)

        form_layout.addWidget(QLabel("Rôle :"))
        self.cmb_role = QComboBox()
        self.cmb_role.addItems(["Caissier", "Admin", "Double"])
        form_layout.addWidget(self.cmb_role)

        form_layout.addWidget(QLabel("Statut :"))
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Actif", "Inactif"])
        form_layout.addWidget(self.cmb_status)

        form_layout.addStretch()

        # Boutons d'action du formulaire
        btn_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("Enregistrer")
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
        
        self.btn_delete = QPushButton("Supprimer")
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