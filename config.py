"""
Configuration de l'application DMIS
"""
import os
from pathlib import Path

# Chemins
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
CONFIG_DIR = BASE_DIR / "config"
STATIC_DIR = BASE_DIR / "static"

# Base de données
DATABASE_PATH = DATA_DIR / "dmis.sqlite"

# Authentification
USERS_CONFIG = CONFIG_DIR / "users.yaml"

# Traductions
TRANSLATIONS_DIR = CONFIG_DIR / "translations"

# Application
APP_TITLE = "DMIS - Système de Gestion de la Dette CEMAC"
APP_ICON = "💰"
DEFAULT_LANGUAGE = "fr"
SUPPORTED_LANGUAGES = ["fr", "en", "es"]

# Formats
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
CURRENCY_DECIMALS = 2

# Rôles utilisateurs
ROLES = {
    "admin": "Administrateur",
    "saisie": "Opérateur de saisie",
    "verification": "Contrôleur",
    "lecture": "Lecteur"
}

# Statuts de validation
VALIDATION_STATUSES = {
    "draft": "Brouillon",
    "submitted": "Soumis",
    "verified": "Vérifié",
    "approved": "Approuvé",
    "rejected": "Rejeté"
}

# Types de créanciers
CREDITOR_TYPES = {
    "bilateral": "Bilatéral",
    "multilateral": "Multilatéral",
    "commercial": "Commercial",
    "other": "Autre"
}

# Types de taux d'intérêt
INTEREST_TYPES = {
    "fixed": "Fixe",
    "variable": "Variable"
}

# Statuts de prêt
LOAN_STATUSES = {
    "pending": "En attente",
    "active": "Actif",
    "completed": "Terminé",
    "cancelled": "Annulé"
}

# Créer les dossiers nécessaires
DATA_DIR.mkdir(exist_ok=True)
CONFIG_DIR.mkdir(exist_ok=True)
(CONFIG_DIR / "translations").mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)
