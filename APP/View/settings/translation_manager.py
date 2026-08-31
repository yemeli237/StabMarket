import json
from pathlib import Path
from typing import Dict, Any


class TranslationManager:
    """Gestionnaire global des traductions de l'application."""
    
    _instance = None
    _translations = {}
    _current_language = "fr"
    
    def __new__(cls):
        """Implémentation du pattern Singleton."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_translations()
        return cls._instance
    
    def _load_translations(self):
        """Charge le fichier de traductions JSON."""
        translations_file = Path(__file__).resolve().parent / "translations.json"
        
        try:
            with open(translations_file, "r", encoding="utf-8") as f:
                self._translations = json.load(f)
        except FileNotFoundError:
            print(f"Erreur: Fichier de traductions introuvable: {translations_file}")
            self._translations = {}
        except json.JSONDecodeError as e:
            print(f"Erreur: Fichier de traductions invalide: {e}")
            self._translations = {}
    
    def set_language(self, language: str):
        """Change la langue actuelle."""
        if language in self._translations:
            self._current_language = language
            return True
        return False
    
    def get_language(self) -> str:
        """Retourne la langue actuelle."""
        return self._current_language
    
    def get_available_languages(self) -> list:
        """Retourne la liste des langues disponibles."""
        return list(self._translations.keys())
    
    def translate(self, key: str, section: str = None, default: str = None) -> str:
        """
        Traduit une clé donnée.
        
        Args:
            key: La clé de traduction (ex: "title")
            section: La section de traduction (ex: "settings")
            default: Valeur par défaut si la clé n'est pas trouvée
        
        Returns:
            La traduction ou la clé si non trouvée
        """
        if section:
            try:
                return self._translations[self._current_language][section][key]
            except (KeyError, TypeError):
                return default or key
        else:
            try:
                return self._translations[self._current_language][key]
            except (KeyError, TypeError):
                return default or key
    
    def translate_all(self, section: str) -> Dict[str, str]:
        """Retourne toutes les traductions d'une section."""
        try:
            return self._translations[self._current_language][section]
        except (KeyError, TypeError):
            return {}
    
    def reload_translations(self):
        """Recharge le fichier de traductions."""
        self._load_translations()


# Fonction utilitaire pour accéder rapidement aux traductions
def tr(key: str, section: str = None, default: str = None) -> str:
    """
    Fonction raccourcie pour traduire une clé.
    Usage: tr("title", "settings")
    """
    return TranslationManager().translate(key, section, default)