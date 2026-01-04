"""
Module d'internationalisation (i18n)
Gestion des traductions multi-langues
"""
import json
from pathlib import Path
from typing import Dict, Any
import config

def load_translations(language: str) -> Dict[str, str]:
    """Charger les traductions pour une langue donnée"""
    
    translation_file = config.TRANSLATIONS_DIR / f"{language}.json"
    
    if not translation_file.exists():
        # Créer le fichier de traduction s'il n'existe pas
        create_default_translations(language)
    
    with open(translation_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def create_default_translations(language: str):
    """Créer les traductions par défaut pour une langue"""
    
    translations = {
        "fr": {
            "app_title": "Système de Gestion de la Dette CEMAC",
            "navigation": "Navigation",
            "menu_dashboard": "Tableau de bord",
            "menu_loans": "Gestion des prêts",
            "menu_schedule": "Échéanciers",
            "menu_analytics": "Analyses",
            "menu_import": "Import de données",
            "menu_admin": "Administration",
            "error_login": "Nom d'utilisateur ou mot de passe incorrect",
            "enter_credentials": "Veuillez saisir vos identifiants",
            "default_credentials": "Par défaut: admin / admin123",
            "welcome": "Bienvenue",
            "logout": "Déconnexion",
            "login": "Connexion",
            "username": "Nom d'utilisateur",
            "password": "Mot de passe",
            "language": "Langue"
        },
        "en": {
            "app_title": "CEMAC Debt Management System",
            "navigation": "Navigation",
            "menu_dashboard": "Dashboard",
            "menu_loans": "Loan Management",
            "menu_schedule": "Payment Schedules",
            "menu_analytics": "Analytics",
            "menu_import": "Data Import",
            "menu_admin": "Administration",
            "error_login": "Incorrect username or password",
            "enter_credentials": "Please enter your credentials",
            "default_credentials": "Default: admin / admin123",
            "welcome": "Welcome",
            "logout": "Logout",
            "login": "Login",
            "username": "Username",
            "password": "Password",
            "language": "Language"
        },
        "es": {
            "app_title": "Sistema de Gestión de Deuda CEMAC",
            "navigation": "Navegación",
            "menu_dashboard": "Panel de control",
            "menu_loans": "Gestión de préstamos",
            "menu_schedule": "Calendarios de pago",
            "menu_analytics": "Análisis",
            "menu_import": "Importación de datos",
            "menu_admin": "Administración",
            "error_login": "Nombre de usuario o contraseña incorrectos",
            "enter_credentials": "Por favor ingrese sus credenciales",
            "default_credentials": "Predeterminado: admin / admin123",
            "welcome": "Bienvenido",
            "logout": "Cerrar sesión",
            "login": "Iniciar sesión",
            "username": "Nombre de usuario",
            "password": "Contraseña",
            "language": "Idioma"
        }
    }
    
    translation_file = config.TRANSLATIONS_DIR / f"{language}.json"
    
    with open(translation_file, 'w', encoding='utf-8') as f:
        json.dump(translations.get(language, translations["fr"]), f, ensure_ascii=False, indent=2)
    
    print(f"✓ Traductions créées pour: {language}")


def init_i18n(language: str = "fr") -> Dict[str, str]:
    """Initialiser l'internationalisation"""
    
    # Créer le dossier des traductions s'il n'existe pas
    config.TRANSLATIONS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Créer les fichiers de traduction pour toutes les langues supportées
    for lang in config.SUPPORTED_LANGUAGES:
        translation_file = config.TRANSLATIONS_DIR / f"{lang}.json"
        if not translation_file.exists():
            create_default_translations(lang)
    
    # Charger les traductions pour la langue sélectionnée
    return load_translations(language)


def get_text(translations: Dict[str, str], key: str, default: str = None) -> str:
    """Obtenir le texte traduit pour une clé donnée"""
    return translations.get(key, default or key)


def switch_language(language: str):
    """Changer la langue de l'application"""
    if language in config.SUPPORTED_LANGUAGES:
        return load_translations(language)
    return load_translations(config.DEFAULT_LANGUAGE)


if __name__ == "__main__":
    """Script pour initialiser les traductions"""
    print("Initialisation des traductions...")
    for lang in config.SUPPORTED_LANGUAGES:
        create_default_translations(lang)
    print("Terminé!")
