import hashlib
import hmac
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from PySide6.QtCore import QObject, Signal

# Ajouter le chemin pour accéder au translation_manager
sys.path.append(str(Path(__file__).resolve().parent.parent))
from settings.translation_manager import TranslationManager, tr


class ProfileController(QObject):
    users_signal = Signal()
    language_changed = Signal(str)

    def __init__(self, base_dir: str = None):
        super().__init__()
        if base_dir is None:
            self.base_dir = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..")
            )
        else:
            self.base_dir = base_dir

        self.users_file = os.path.join(self.base_dir, "users.json")
        self.current_user_file = os.path.join(
            self.base_dir, "current_user.json"
        )
        self.translation_manager = TranslationManager()
        
        # Connecter le signal de changement de langue
        if hasattr(self.translation_manager, 'language_changed'):
            self.translation_manager.language_changed.connect(
                self._on_language_changed
            )

    def _on_language_changed(self, language_code: str):
        """Gère le changement de langue."""
        self.language_changed.emit(language_code)

    def get_current_user(self) -> Dict:
        """Récupère l'utilisateur courant."""
        if not os.path.exists(self.current_user_file):
            return {}
        try:
            with open(self.current_user_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, IOError) as e:
            print(f"Erreur lors de la lecture de l'utilisateur courant : {e}")
            return {}
        except Exception as e:
            print(f"Erreur inattendue : {e}")
            return {}

    def update_profile_info(self, fullname: str, username: str) -> Tuple[bool, str, Dict]:
        """Valide et met à jour le nom complet et le pseudo de l'utilisateur connecté."""
        fullname = fullname.strip()
        username = username.strip()

        if not fullname:
            return False, tr("fullname_empty", "profile"), {}

        if not username:
            return False, tr("username_empty", "profile"), {}

        if len(username) < 3:
            return False, tr("username_too_short", "profile", "Le nom d'utilisateur doit contenir au moins 3 caractères."), {}

        current_user = self.get_current_user()
        if not current_user:
            return False, tr("no_user", "profile"), {}

        current_id = current_user.get("id")
        users = self._load_users()

        # Vérification du pseudo
        for user in users:
            if user.get("id") != current_id and user.get("username", "").lower() == username.lower():
                message = tr("username_exists", "profile").format(username=username)
                return False, message, {}

        user_updated = False
        for user in users:
            if user.get("id") == current_id:
                user["fullname"] = fullname
                user["username"] = username
                current_user["fullname"] = fullname
                current_user["username"] = username
                user_updated = True
                break

        if user_updated:
            if self._save_users(users) and self._save_current_user(current_user):
                self.users_signal.emit()
                return True, tr("profile_updated", "profile"), current_user
            else:
                return False, tr("save_error", "profile", "Erreur lors de la sauvegarde."), {}

        return False, tr("user_not_found", "profile"), {}

    def change_password(
        self, old_password: str, new_password: str, confirm_password: str
    ) -> Tuple[bool, str]:
        """Vérifie l'ancien mot de passe et enregistre le nouveau."""
        if not old_password or not new_password or not confirm_password:
            return False, tr("all_fields_required", "profile")

        if new_password != confirm_password:
            return False, tr("password_mismatch_error", "profile")

        if len(new_password) < 4:
            return False, tr("password_too_short", "profile")

        current_user = self.get_current_user()
        if not current_user:
            return False, tr("no_session", "profile")

        # Vérification du mot de passe actuel
        old_hash = hashlib.sha256(old_password.encode("utf-8")).hexdigest()
        stored_pwd = str(current_user.get("password", ""))

        match_hash = hmac.compare_digest(stored_pwd.lower(), old_hash.lower())
        match_plain = hmac.compare_digest(stored_pwd, old_password)

        if not (match_hash or match_plain):
            return False, tr("old_password_incorrect", "profile")

        new_hash = hashlib.sha256(new_password.encode("utf-8")).hexdigest()
        current_id = current_user.get("id")
        users = self._load_users()

        user_found = False
        for user in users:
            if user.get("id") == current_id:
                user["password"] = new_hash
                current_user["password"] = new_hash
                user_found = True
                break

        if not user_found:
            return False, tr("user_not_found", "profile")

        if self._save_users(users) and self._save_current_user(current_user):
            return True, tr("password_changed", "profile")
        else:
            return False, tr("save_error", "profile", "Erreur lors de la sauvegarde.")

    def logout(self) -> bool:
        """Supprime la session courante."""
        if os.path.exists(self.current_user_file):
            try:
                os.remove(self.current_user_file)
                return True
            except OSError as e:
                print(f"Erreur lors de la déconnexion : {e}")
                return False
        return True

    def _load_users(self) -> List[Dict]:
        """Charge les utilisateurs depuis le fichier JSON."""
        if not os.path.exists(self.users_file):
            return []
        try:
            with open(self.users_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, IOError) as e:
            print(f"Erreur lors du chargement des utilisateurs : {e}")
            return []
        except Exception as e:
            print(f"Erreur inattendue : {e}")
            return []

    def _save_users(self, users: List[Dict]) -> bool:
        """Sauvegarde les utilisateurs dans le fichier JSON."""
        try:
            with open(self.users_file, "w", encoding="utf-8") as f:
                json.dump(users, f, ensure_ascii=False, indent=4)
            return True
        except (IOError, OSError) as e:
            print(f"Erreur lors de la sauvegarde des utilisateurs : {e}")
            return False
        except Exception as e:
            print(f"Erreur inattendue lors de la sauvegarde : {e}")
            return False

    def _save_current_user(self, user: Dict) -> bool:
        """Sauvegarde l'utilisateur courant."""
        try:
            with open(self.current_user_file, "w", encoding="utf-8") as f:
                json.dump(user, f, ensure_ascii=False, indent=4)
            return True
        except (IOError, OSError) as e:
            print(f"Erreur lors de la sauvegarde de l'utilisateur courant : {e}")
            return False
        except Exception as e:
            print(f"Erreur inattendue : {e}")
            return False


# Instance globale partagée
profile_controller = ProfileController()