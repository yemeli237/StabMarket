import json
import os
import hashlib
from PySide6.QtWidgets import QMessageBox, QTableWidgetItem
from PySide6.QtCore import Qt


class UsersLogique:
    def __init__(self, ui_widget, json_path="users.json"):
        """
        :param ui_widget: Instance du UsersWidget (la vue)
        :param json_path: Chemin du fichier JSON de stockage
        """
        self.ui = ui_widget
        self.json_path = json_path
        self.selected_user_id = None

        # Initialisation du fichier JSON, des signaux et du tableau
        self.init_json_file()
        self.connect_signals()
        self.load_users()

    # GESTION DU FICHIER JSON
    def init_json_file(self):
        """ Crée le fichier JSON avec un compte admin par défaut s'il n'existe pas. """
        if not os.path.exists(self.json_path):
            # Utilisateur administrateur par défaut (admin / admin)
            default_data = [
                {
                    "id": 1,
                    "fullname": "Administrateur",
                    "username": "admin",
                    "password": self.hash_password("admin"),
                    "role": "Administrateur",
                    "status": "Actif"
                }
            ]
            self.save_all_users(default_data)

    def load_all_users(self) -> list:
        """ Lit et retourne tous les utilisateurs du fichier JSON. """
        if not os.path.exists(self.json_path):
            return []
        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def save_all_users(self, users: list):
        """ Écrit la liste complète des utilisateurs dans le fichier JSON. """
        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=4)

    @staticmethod
    def hash_password(password: str) -> str:
        """ Hache le mot de passe en SHA-256. """
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    #  CONNEXION DES EVENEMENTS (Signals / Slots)
    def connect_signals(self):
        self.ui.btn_save.clicked.connect(self.save_user)
        self.ui.btn_delete.clicked.connect(self.delete_user)
        self.ui.btn_add_user.clicked.connect(self.reset_form)
        self.ui.table_users.itemSelectionChanged.connect(self.on_user_selected)
        self.ui.txt_search.textChanged.connect(self.filter_users)

    #  AFFICHAGE DU TABLEAU & RECHERCHE
    def load_users(self, search_query=""):
        """ Remplit le QTableWidget avec filtrage optionnel. """
        self.ui.table_users.setRowCount(0)
        users = self.load_all_users()
        search_query = search_query.strip().lower()

        # Filtrage
        filtered_users = []
        for u in users:
            if not search_query or (
                search_query in u.get("fullname", "").lower() or
                search_query in u.get("username", "").lower() or
                search_query in u.get("role", "").lower()
            ):
                filtered_users.append(u)

        # Remplissage
        for row_idx, user in enumerate(filtered_users):
            self.ui.table_users.insertRow(row_idx)
            row_data = [
                user.get("id"),
                user.get("fullname"),
                user.get("username"),
                user.get("role"),
                user.get("status")
            ]

            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                if col_idx in (0, 3, 4):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                else:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
                self.ui.table_users.setItem(row_idx, col_idx, item)

    def filter_users(self):
        text = self.ui.txt_search.text()
        self.load_users(search_query=text)

    def on_user_selected(self):
        """ Remplit le formulaire lorsqu'une ligne est sélectionnée. """
        selected_rows = self.ui.table_users.selectedItems()
        if not selected_rows:
            return

        row = selected_rows[0].row()
        user_id_item = self.ui.table_users.item(row, 0)
        if not user_id_item:
            return

        self.selected_user_id = int(user_id_item.text())

        users = self.load_all_users()
        user = next((u for u in users if u.get("id") == self.selected_user_id), None)

        if user:
            self.ui.txt_fullname.setText(user.get("fullname", ""))
            self.ui.txt_username.setText(user.get("username", ""))
            self.ui.txt_password.clear()  # Masquer le mot de passe existant
            self.ui.cmb_role.setCurrentText(user.get("role", "Caissier"))
            self.ui.cmb_status.setCurrentText(user.get("status", "Actif"))

    #  ACTIONS
    def save_user(self):
        """ Ajoute un nouvel utilisateur ou met à jour l'existant. """
        fullname = self.ui.txt_fullname.text().strip()
        username = self.ui.txt_username.text().strip()
        password = self.ui.txt_password.text().strip()
        role = self.ui.cmb_role.currentText()
        status = self.ui.cmb_status.currentText()

        # Validation de base
        if not fullname or not username:
            QMessageBox.warning(self.ui, "Attention", "Le nom complet et l'identifiant sont obligatoires.")
            return

        users = self.load_all_users()

        # Modification d'un utilisateur existant
        if self.selected_user_id is not None:
            user = next((u for u in users if u.get("id") == self.selected_user_id), None)
            if not user:
                QMessageBox.critical(self.ui, "Erreur", "Utilisateur introuvable.")
                return

            # Vérifier que le nouvel identifiant n'est pas pris par un AUTRE utilisateur
            if any(u.get("username") == username and u.get("id") != self.selected_user_id for u in users):
                QMessageBox.critical(self.ui, "Erreur", f"L'identifiant '{username}' est déjà utilisé.")
                return

            user["fullname"] = fullname
            user["username"] = username
            user["role"] = role
            user["status"] = status
            if password:  # Si un nouveau mot de passe a été saisi
                user["password"] = self.hash_password(password)

        else:
            if not password:
                QMessageBox.warning(self.ui, "Attention", "Le mot de passe est obligatoire pour la création.")
                return

            # Vérifier l'unicité du username
            if any(u.get("username") == username for u in users):
                QMessageBox.critical(self.ui, "Erreur", f"L'identifiant '{username}' est déjà utilisé.")
                return

            # Calcul d'un ID unique
            new_id = max([u.get("id", 0) for u in users], default=0) + 1

            new_user = {
                "id": new_id,
                "fullname": fullname,
                "username": username,
                "password": self.hash_password(password),
                "role": role,
                "status": status
            }
            users.append(new_user)

        self.save_all_users(users)
        QMessageBox.information(self.ui, "Succès", "Utilisateur enregistré avec succès dans users.json.")
        self.reset_form()
        self.load_users()

    def delete_user(self):
        if self.selected_user_id is None:
            QMessageBox.warning(self.ui, "Attention", "Veuillez sélectionner un utilisateur à supprimer.")
            return

        reply = QMessageBox.question(
            self.ui,
            "Confirmation",
            "Êtes-vous sûr de vouloir supprimer cet utilisateur ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            users = self.load_all_users()
            users = [u for u in users if u.get("id") != self.selected_user_id]

            self.save_all_users(users)
            QMessageBox.information(self.ui, "Succès", "Utilisateur supprimé du fichier JSON.")
            self.reset_form()
            self.load_users()

    def reset_form(self):
        self.selected_user_id = None
        self.ui.table_users.clearSelection()
        self.ui.txt_fullname.clear()
        self.ui.txt_username.clear()
        self.ui.txt_password.clear()
        self.ui.cmb_role.setCurrentIndex(0)
        self.ui.cmb_status.setCurrentIndex(0)