import os
import json
from pathlib import Path
from PySide6.QtWidgets import QFileDialog, QMessageBox
from settings.translation_manager import TranslationManager, tr


class SettingsController:
    def __init__(self, view, current_user=None):
        self.view = view
        self.view.controller = self
        self.current_user = current_user or {}
        self.translation_manager = TranslationManager()
        
        self.view_dir = Path(__file__).resolve().parent.parent
        self.settings_file = self.view_dir / "settings.json"
        
        self.settings_db = {}
        
        self.apply_permissions()
        self.load_settings()
        self.connect_signals()
    
    def update_user(self, current_user):
        """Réinitialise les permissions et les données lors du changement d'utilisateur."""
        self.current_user = current_user or {}
        self.apply_permissions()
        self.load_settings()
    
    def get_user_role(self):
        """Récupère le rôle de l'utilisateur connecté en minuscule."""
        return str(self.current_user.get("role", "")).strip().lower()
    
    def apply_permissions(self):
        """Masque ou désactive les paramètres en fonction du rôle de l'utilisateur."""
        role = self.get_user_role()
        is_admin_or_double = role in ["admin", "double"]
        is_double_only = role == "double"
        
        self.view.group_marche.setVisible(is_admin_or_double)
        # self.view.group_entreprise.setVisible(is_double_only)
        self.view.group_entreprise.setVisible(False)
        # self.view.group_retours.setVisible(is_admin_or_double)
        self.view.group_facture.setVisible(is_admin_or_double)
        self.view.group_retours.setVisible(False)
        self.view.group_facture.setVisible(False)
    
    def load_settings(self):
        """Lit les paramètres depuis le fichier JSON et remplit l'interface."""
        if not self.settings_file.exists():
            self.save_default_settings()
        
        try:
            with open(self.settings_file, "r", encoding="utf-8") as f:
                self.settings_db = json.load(f)
        except Exception:
            self.settings_db = {}
        
        # Injection des valeurs dans les composants GUI
        current_language = self.settings_db.get("langue", "fr")
        
        # Trouver l'index de la langue dans la combo box
        index = self.view.combo_langue.findData(current_language)
        if index >= 0:
            self.view.combo_langue.setCurrentIndex(index)
        
        # Appliquer la langue au gestionnaire de traduction
        self.translation_manager.set_language(current_language)
        self.view.retranslate_ui()
        
        type_marche = self.settings_db.get("type_marche", "formel")
        if type_marche == "formel":
            self.view.radio_formel.setChecked(True)
        else:
            self.view.radio_informel.setChecked(True)
        
        # Theme
        current_theme = self.settings_db.get("theme", "dark")
        theme_index = self.view.combo_theme.findData(current_theme)
        if theme_index >= 0:
            self.view.combo_theme.setCurrentIndex(theme_index)
        
        self.view.txt_nom_entreprise.setText(self.settings_db.get("nom_entreprise", "Stab Market"))
        
        logo_path = self.settings_db.get("logo_path", "")
        if logo_path:
            self.view.lbl_logo_path.setText(logo_path)
        else:
            self.view.lbl_logo_path.setText(tr("no_logo", "settings"))
        
        self.view.chk_retour_vente.setChecked(self.settings_db.get("autoriser_retour_vente", True))
        
        # Format facture
        fmt = self.settings_db.get("format_facture", {})
        self.view.chk_fac_logo.setChecked(fmt.get("afficher_logo", True))
        self.view.chk_fac_vendeur.setChecked(fmt.get("afficher_vendeur", True))
        self.view.chk_fac_adresse.setChecked(fmt.get("afficher_adresse", True))
        
        # Message pied de page par défaut selon la langue
        default_footer = tr("footer_message", "settings")
        self.view.txt_fac_pied_page.setText(fmt.get("message_pied_page", default_footer))
    
    def connect_signals(self):
        """Connecte les actions des boutons aux méthodes du contrôleur."""
        self.view.btn_parcourir_logo.clicked.connect(self.select_logo)
        self.view.btn_enregistrer.clicked.connect(self.save_settings)
        self.view.language_changed.connect(self.on_language_changed)
    
    def on_language_changed(self, language_code):
        """Gère le changement de langue."""
        # Sauvegarder la langue actuelle dans les paramètres
        self.settings_db["langue"] = language_code
        
        # Mettre à jour les textes qui dépendent de la langue
        if not self.view.txt_nom_entreprise.text().strip():
            self.view.txt_nom_entreprise.setText(tr("app_name", "common"))
    
    def select_logo(self):
        """Ouvre une boîte de dialogue pour sélectionner un logo."""
        dialog_title = tr("select_logo_title", "settings")
        image_filter = tr("image_filter", "settings")
        
        path, _ = QFileDialog.getOpenFileName(
            self.view, dialog_title, "", image_filter
        )
        if path:
            self.view.lbl_logo_path.setText(path)
    
    def save_settings(self):
        """Enregistre la totalité des modifications dans le fichier settings.json."""
        # Sauvegarder la langue (code)
        current_language_index = self.view.combo_langue.currentIndex()
        current_language = self.view.combo_langue.itemData(current_language_index)
        self.settings_db["langue"] = current_language
        
        self.settings_db["type_marche"] = "formel" if self.view.radio_formel.isChecked() else "informel"
        
        # Sauvegarder le thème
        current_theme_index = self.view.combo_theme.currentIndex()
        current_theme = self.view.combo_theme.itemData(current_theme_index)
        self.settings_db["theme"] = current_theme
        
        # Uniquement si autorisé à éditer
        role = self.get_user_role()
        if role == "double":
            self.settings_db["nom_entreprise"] = self.view.txt_nom_entreprise.text().strip()
            self.settings_db["logo_path"] = self.view.lbl_logo_path.text()
        
        if role in ["admin", "double"]:
            self.settings_db["autoriser_retour_vente"] = self.view.chk_retour_vente.isChecked()
            self.settings_db["format_facture"] = {
                "afficher_logo": self.view.chk_fac_logo.isChecked(),
                "afficher_vendeur": self.view.chk_fac_vendeur.isChecked(),
                "afficher_adresse": self.view.chk_fac_adresse.isChecked(),
                "message_pied_page": self.view.txt_fac_pied_page.text().strip()
            }
        
        try:
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(self.settings_db, f, ensure_ascii=False, indent=4)
            
            success_title = tr("success_title", "settings")
            success_message = tr("success_message", "settings")
            QMessageBox.information(self.view, success_title, success_message)
        except Exception as e:
            error_title = tr("error_title", "settings")
            error_message = tr("error_message", "settings")
            QMessageBox.critical(self.view, error_title, f"{error_message} {str(e)}")
    
    def save_default_settings(self):
        """Génère le fichier JSON par défaut."""
        defaults = {
            "langue": "fr",
            "type_marche": "formel",
            "theme": "dark",
            "nom_entreprise": "Stab Market",
            "logo_path": "",
            "autoriser_retour_vente": True,
            "format_facture": {
                "afficher_logo": True,
                "afficher_vendeur": True,
                "afficher_adresse": True,
                "message_pied_page": "Merci de votre visite !"
            }
        }
        with open(self.settings_file, "w", encoding="utf-8") as f:
            json.dump(defaults, f, ensure_ascii=False, indent=4)