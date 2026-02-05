"""
Configuration de l'application Suivi Dette Publique
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration Turso
TURSO_DATABASE_URL = os.getenv("TURSO_DATABASE_URL", "")
TURSO_AUTH_TOKEN = os.getenv("TURSO_AUTH_TOKEN", "")

# Mode local (SQLite fichier) si pas de config Turso
USE_LOCAL_DB = not TURSO_DATABASE_URL
LOCAL_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "suivi_dette.db")

# Configuration de l'application
APP_TITLE = "📊 Suivi Dette Publique"
APP_ICON = "📊"
APP_LAYOUT = "wide"

# Rôles utilisateurs
ROLE_SUPERADMIN = "superadmin"
ROLE_ADMIN = "admin"
ROLE_USER = "user"

# Catégories créanciers
CATEGORIES_CREANCIERS = ["Bilatéral", "Multilatéral", "Marché", "Commercial"]

# Clubs de créanciers
CLUBS_CREANCIERS = ["Club de Paris", "Club de Londres", "Hors Club"]

# Types de dette
TYPES_DETTE = ["Extérieure", "Intérieure"]

# Types de financement
TYPES_FINANCEMENT = ["Prêt", "Prêt concessionnel", "Don remboursable", "Garantie appelée"]

# Types de taux
TYPES_TAUX = ["Fixe", "Variable", "Mixte"]

# Références de taux
REFERENCES_TAUX = ["EURIBOR", "LIBOR", "SOFR", "Autre"]

# Fréquences de remboursement
FREQUENCES_REMBOURSEMENT = ["Mensuel", "Trimestriel", "Semestriel", "Annuel"]

# Statuts dette
STATUTS_DETTE = ["Actif", "Clos", "Suspendu"]

# Statuts échéance
STATUTS_ECHEANCE = ["Prévu", "Payé", "En retard", "Partiel"]

# Types de restructuration
TYPES_RESTRUCTURATION = ["Rééchelonnement", "Annulation partielle", "Refinancement"]

# Types de don
TYPES_DON = ["Budgétaire", "Projet", "Assistance technique", "Annulation de dette"]

# Statuts garantie
STATUTS_GARANTIE = ["Active", "Appelée", "Expirée"]

# Types de paiement
TYPES_PAIEMENT = ["Principal", "Intérêt", "Commissions"]

# Types d'arriérés
TYPES_ARRIERE = ["Principal", "Intérêts", "Frais"]

# Aging buckets (jours)
AGING_BUCKETS = [
    {"label": "< 30 jours", "min": 0, "max": 30},
    {"label": "30-90 jours", "min": 30, "max": 90},
    {"label": "> 90 jours", "min": 90, "max": float('inf')}
]

# Devises par défaut
DEVISES_DEFAUT = [
    {"code_devise": "XAF", "nom": "Franc CFA BEAC", "taux_xaf": 1.0},
    {"code_devise": "EUR", "nom": "Euro", "taux_xaf": 655.957},
    {"code_devise": "USD", "nom": "Dollar US", "taux_xaf": 600.0},
    {"code_devise": "CNY", "nom": "Yuan Chinois", "taux_xaf": 85.0},
    {"code_devise": "GBP", "nom": "Livre Sterling", "taux_xaf": 750.0},
    {"code_devise": "JPY", "nom": "Yen Japonais", "taux_xaf": 4.5},
]
