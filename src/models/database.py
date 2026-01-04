"""
Gestion de la base de données SQLite
"""
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
import config

class Database:
    """Classe pour gérer la connexion et les opérations sur la base de données"""
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or config.DATABASE_PATH
        self.connection = None
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def connect(self):
        """Établir la connexion à la base de données"""
        self.connection = sqlite3.connect(str(self.db_path))
        self.connection.row_factory = sqlite3.Row  # Pour accéder aux colonnes par nom
        # Activer les clés étrangères
        self.connection.execute("PRAGMA foreign_keys = ON")
        return self.connection
    
    def close(self):
        """Fermer la connexion"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Exécuter une requête SQL"""
        return self.connection.execute(query, params)
    
    def executemany(self, query: str, params: List[tuple]) -> sqlite3.Cursor:
        """Exécuter une requête SQL avec plusieurs paramètres"""
        return self.connection.executemany(query, params)
    
    def commit(self):
        """Valider les changements"""
        if self.connection:
            self.connection.commit()
    
    def rollback(self):
        """Annuler les changements"""
        if self.connection:
            self.connection.rollback()
    
    def fetchall(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        """Exécuter une requête et retourner tous les résultats"""
        cursor = self.execute(query, params)
        return cursor.fetchall()
    
    def fetchone(self, query: str, params: tuple = ()) -> Optional[sqlite3.Row]:
        """Exécuter une requête et retourner un seul résultat"""
        cursor = self.execute(query, params)
        return cursor.fetchone()


def init_database():
    """Initialiser la base de données avec toutes les tables"""
    
    with Database() as db:
        
        # Table: countries (Pays)
        db.execute("""
            CREATE TABLE IF NOT EXISTS countries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code_iso3 TEXT UNIQUE NOT NULL,
                code_iso2 TEXT,
                name_fr TEXT NOT NULL,
                name_en TEXT,
                name_es TEXT,
                base_currency TEXT DEFAULT 'XAF',
                region TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table: currencies (Monnaies)
        db.execute("""
            CREATE TABLE IF NOT EXISTS currencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                symbol TEXT,
                decimals INTEGER DEFAULT 2,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table: exchange_rates (Taux de change)
        db.execute("""
            CREATE TABLE IF NOT EXISTS exchange_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                currency_code TEXT NOT NULL,
                rate_date DATE NOT NULL,
                rate_to_xaf REAL NOT NULL,
                source TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (currency_code) REFERENCES currencies(code),
                UNIQUE(currency_code, rate_date)
            )
        """)
        
        # Table: creditors (Créanciers)
        db.execute("""
            CREATE TABLE IF NOT EXISTS creditors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                type TEXT CHECK(type IN ('bilateral', 'multilateral', 'commercial', 'other')),
                country_code TEXT,
                contact_info TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table: loans (Prêts/Emprunts)
        db.execute("""
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                loan_reference TEXT UNIQUE NOT NULL,
                country_id INTEGER NOT NULL,
                creditor_id INTEGER NOT NULL,
                loan_type TEXT,
                currency_code TEXT NOT NULL,
                principal_amount REAL NOT NULL,
                interest_rate REAL,
                interest_type TEXT CHECK(interest_type IN ('fixed', 'variable')),
                contract_date DATE NOT NULL,
                maturity_date DATE,
                grace_period_months INTEGER DEFAULT 0,
                disbursement_date DATE,
                status TEXT DEFAULT 'active' CHECK(status IN ('pending', 'active', 'completed', 'cancelled')),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (country_id) REFERENCES countries(id),
                FOREIGN KEY (creditor_id) REFERENCES creditors(id),
                FOREIGN KEY (currency_code) REFERENCES currencies(code)
            )
        """)
        
        # Table: payment_schedule (Échéancier)
        db.execute("""
            CREATE TABLE IF NOT EXISTS payment_schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                loan_id INTEGER NOT NULL,
                due_date DATE NOT NULL,
                principal_due REAL DEFAULT 0,
                interest_due REAL DEFAULT 0,
                remaining_balance REAL,
                status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'paid', 'overdue', 'partial')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (loan_id) REFERENCES loans(id) ON DELETE CASCADE
            )
        """)
        
        # Table: payments (Paiements effectifs)
        db.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                loan_id INTEGER NOT NULL,
                schedule_id INTEGER,
                payment_date DATE NOT NULL,
                principal_paid REAL DEFAULT 0,
                interest_paid REAL DEFAULT 0,
                currency_code TEXT NOT NULL,
                exchange_rate REAL DEFAULT 1,
                payment_reference TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (loan_id) REFERENCES loans(id),
                FOREIGN KEY (schedule_id) REFERENCES payment_schedule(id),
                FOREIGN KEY (currency_code) REFERENCES currencies(code)
            )
        """)
        
        # Table: validation_workflow (Workflow de validation)
        db.execute("""
            CREATE TABLE IF NOT EXISTS validation_workflow (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_type TEXT NOT NULL,
                entity_id INTEGER NOT NULL,
                status TEXT DEFAULT 'draft' CHECK(status IN ('draft', 'submitted', 'verified', 'approved', 'rejected')),
                submitted_by TEXT,
                submitted_at TIMESTAMP,
                verified_by TEXT,
                verified_at TIMESTAMP,
                approved_by TEXT,
                approved_at TIMESTAMP,
                comments TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Index pour optimisation des performances
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_loans_country ON loans(country_id)",
            "CREATE INDEX IF NOT EXISTS idx_loans_creditor ON loans(creditor_id)",
            "CREATE INDEX IF NOT EXISTS idx_schedule_loan ON payment_schedule(loan_id)",
            "CREATE INDEX IF NOT EXISTS idx_schedule_date ON payment_schedule(due_date)",
            "CREATE INDEX IF NOT EXISTS idx_payments_loan ON payments(loan_id)",
            "CREATE INDEX IF NOT EXISTS idx_exchange_date ON exchange_rates(rate_date)"
        ]
        
        for index_query in indexes:
            db.execute(index_query)
        
        db.commit()
        print("✓ Base de données initialisée avec succès!")
        
        # Insérer les données de référence
        insert_reference_data(db)


def insert_reference_data(db: Database):
    """Insérer les données de référence (devises, pays CEMAC)"""
    
    # Vérifier si des données existent déjà
    count = db.fetchone("SELECT COUNT(*) as count FROM currencies")
    if count and count['count'] > 0:
        print("✓ Données de référence déjà présentes")
        return
    
    # Devises principales
    currencies = [
        ("XAF", "Franc CFA BEAC", "FCFA", 0),
        ("EUR", "Euro", "€", 2),
        ("USD", "US Dollar", "$", 2),
        ("GBP", "British Pound", "£", 2),
        ("JPY", "Japanese Yen", "¥", 0),
        ("CHF", "Swiss Franc", "CHF", 2),
        ("CNY", "Chinese Yuan", "¥", 2)
    ]
    
    db.executemany(
        "INSERT INTO currencies (code, name, symbol, decimals) VALUES (?, ?, ?, ?)",
        currencies
    )
    
    # Pays CEMAC
    countries = [
        ("CMR", "CM", "Cameroun", "Cameroon", "Camerún", "XAF", "CEMAC"),
        ("GAB", "GA", "Gabon", "Gabon", "Gabón", "XAF", "CEMAC"),
        ("TCD", "TD", "Tchad", "Chad", "Chad", "XAF", "CEMAC"),
        ("COG", "CG", "Congo", "Congo", "Congo", "XAF", "CEMAC"),
        ("GNQ", "GQ", "Guinée équatoriale", "Equatorial Guinea", "Guinea Ecuatorial", "XAF", "CEMAC"),
        ("CAF", "CF", "République centrafricaine", "Central African Republic", "República Centroafricana", "XAF", "CEMAC")
    ]
    
    db.executemany(
        """INSERT INTO countries (code_iso3, code_iso2, name_fr, name_en, name_es, base_currency, region) 
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        countries
    )
    
    db.commit()
    print("✓ Données de référence insérées!")


if __name__ == "__main__":
    """Script pour initialiser la base de données"""
    print("Initialisation de la base de données...")
    init_database()
    print("Terminé!")
