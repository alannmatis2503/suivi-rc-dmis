"""
Schéma de la base de données - Définition des tables
"""

# Ordre des tables pour création/suppression (respect des FK)
TABLES_ORDER = [
    "DEVISES",
    "CREANCIERS", 
    "USERS",
    "INSTRUMENTS_DETTE",
    "ECHEANCES_SERVICE",
    "DECAISSEMENTS",
    "GARANTIES_RETROCESSIONS",
    "DONS_ASSISTANCE",
    "PAIEMENTS",
    "ARRIERES",
    "RESTRUCTURATION",
    "AUDIT_LOG"
]

# SQL de création des tables
SQL_DEVISES = """
CREATE TABLE IF NOT EXISTS DEVISES (
    code_devise TEXT PRIMARY KEY,
    nom TEXT NOT NULL,
    taux_xaf REAL,
    date_maj_taux TEXT
);
"""

SQL_CREANCIERS = """
CREATE TABLE IF NOT EXISTS CREANCIERS (
    id_creancier INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    categorie TEXT NOT NULL,
    pays TEXT,
    club TEXT
);
"""

SQL_USERS = """
CREATE TABLE IF NOT EXISTS USERS (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT
);
"""

SQL_INSTRUMENTS_DETTE = """
CREATE TABLE IF NOT EXISTS INSTRUMENTS_DETTE (
    id_dette INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_accord TEXT,
    id_creancier INTEGER NOT NULL,
    code_devise TEXT NOT NULL,
    type_dette TEXT NOT NULL,
    montant_contracte REAL NOT NULL,
    date_signature TEXT NOT NULL,
    date_echeance_finale TEXT,
    taux_interet REAL,
    type_taux TEXT,
    reference_taux TEXT,
    commissions REAL,
    grace_period_mois INTEGER,
    frequence_remboursement TEXT,
    modalites_remboursement TEXT,
    element_don REAL,
    type_financement TEXT,
    statut TEXT DEFAULT 'Actif',
    FOREIGN KEY (id_creancier) REFERENCES CREANCIERS(id_creancier),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
"""

SQL_ECHEANCES_SERVICE = """
CREATE TABLE IF NOT EXISTS ECHEANCES_SERVICE (
    id_echeance INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette INTEGER NOT NULL,
    date_echeance TEXT NOT NULL,
    principal_du REAL DEFAULT 0,
    interets_dus REAL DEFAULT 0,
    commissions REAL DEFAULT 0,
    penalites REAL DEFAULT 0,
    montant_total_du REAL,
    statut TEXT DEFAULT 'Prévu',
    date_paiement TEXT,
    montant_paye REAL DEFAULT 0,
    FOREIGN KEY (id_dette) REFERENCES INSTRUMENTS_DETTE(id_dette)
);
"""

SQL_DECAISSEMENTS = """
CREATE TABLE IF NOT EXISTS DECAISSEMENTS (
    id_decaissement INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette INTEGER NOT NULL,
    date_decaissement_prevue TEXT,
    date_decaissement_effectif TEXT,
    montant_prevu REAL,
    montant_decaisse REAL,
    code_devise TEXT NOT NULL,
    projet_programme TEXT,
    FOREIGN KEY (id_dette) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
"""

SQL_GARANTIES_RETROCESSIONS = """
CREATE TABLE IF NOT EXISTS GARANTIES_RETROCESSIONS (
    id_garantie INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette_origine INTEGER,
    entite_beneficiaire TEXT NOT NULL,
    montant_garanti REAL NOT NULL,
    code_devise TEXT NOT NULL,
    taux_garantie REAL DEFAULT 100,
    conditions_declenchement TEXT,
    statut_garantie TEXT DEFAULT 'Active',
    date_appel TEXT,
    id_dette_resultante INTEGER,
    FOREIGN KEY (id_dette_origine) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (id_dette_resultante) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
"""

SQL_DONS_ASSISTANCE = """
CREATE TABLE IF NOT EXISTS DONS_ASSISTANCE (
    id_don INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette INTEGER,
    donateur TEXT NOT NULL,
    type_don TEXT,
    montant REAL NOT NULL,
    code_devise TEXT NOT NULL,
    date_signature TEXT,
    date_decaissement TEXT,
    projet_programme TEXT,
    conditions_don TEXT,
    FOREIGN KEY (id_dette) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
"""

SQL_PAIEMENTS = """
CREATE TABLE IF NOT EXISTS PAIEMENTS (
    id_paiement INTEGER PRIMARY KEY AUTOINCREMENT,
    id_echeance INTEGER NOT NULL,
    date_paiement TEXT NOT NULL,
    montant_paye REAL NOT NULL,
    code_devise TEXT NOT NULL,
    type_paiement TEXT NOT NULL,
    reference_paiement TEXT,
    FOREIGN KEY (id_echeance) REFERENCES ECHEANCES_SERVICE(id_echeance),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
"""

SQL_ARRIERES = """
CREATE TABLE IF NOT EXISTS ARRIERES (
    id_arriere INTEGER PRIMARY KEY AUTOINCREMENT,
    id_echeance INTEGER NOT NULL,
    montant_retard REAL NOT NULL,
    type_arriere TEXT NOT NULL,
    code_devise TEXT NOT NULL,
    date_origine TEXT NOT NULL,
    jours_retard INTEGER,
    penalites_accumulees REAL DEFAULT 0,
    statut TEXT DEFAULT 'En cours',
    plan_apurement TEXT,
    FOREIGN KEY (id_echeance) REFERENCES ECHEANCES_SERVICE(id_echeance),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
"""

SQL_RESTRUCTURATION = """
CREATE TABLE IF NOT EXISTS RESTRUCTURATION (
    id_restructuration INTEGER PRIMARY KEY AUTOINCREMENT,
    id_echeance INTEGER NOT NULL,
    type_restructuration TEXT NOT NULL,
    principal_du REAL,
    interets_dus REAL,
    commissions REAL,
    nouvelles_conditions TEXT,
    statut TEXT DEFAULT 'Prévu',
    date_paiement TEXT,
    montant_paye REAL,
    FOREIGN KEY (id_echeance) REFERENCES ECHEANCES_SERVICE(id_echeance)
);
"""

SQL_AUDIT_LOG = """
CREATE TABLE IF NOT EXISTS AUDIT_LOG (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_modifiee TEXT NOT NULL,
    id_enregistrement INTEGER NOT NULL,
    action TEXT NOT NULL,
    anciennes_valeurs TEXT,
    nouvelles_valeurs TEXT,
    user_id INTEGER,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES USERS(id)
);
"""

# Liste complète des SQL de création
TABLES_SQL = [
    SQL_DEVISES,
    SQL_CREANCIERS,
    SQL_USERS,
    SQL_INSTRUMENTS_DETTE,
    SQL_ECHEANCES_SERVICE,
    SQL_DECAISSEMENTS,
    SQL_GARANTIES_RETROCESSIONS,
    SQL_DONS_ASSISTANCE,
    SQL_PAIEMENTS,
    SQL_ARRIERES,
    SQL_RESTRUCTURATION,
    SQL_AUDIT_LOG
]

# Index pour améliorer les performances
SQL_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_instruments_creancier ON INSTRUMENTS_DETTE(id_creancier);",
    "CREATE INDEX IF NOT EXISTS idx_instruments_devise ON INSTRUMENTS_DETTE(code_devise);",
    "CREATE INDEX IF NOT EXISTS idx_instruments_statut ON INSTRUMENTS_DETTE(statut);",
    "CREATE INDEX IF NOT EXISTS idx_echeances_dette ON ECHEANCES_SERVICE(id_dette);",
    "CREATE INDEX IF NOT EXISTS idx_echeances_date ON ECHEANCES_SERVICE(date_echeance);",
    "CREATE INDEX IF NOT EXISTS idx_echeances_statut ON ECHEANCES_SERVICE(statut);",
    "CREATE INDEX IF NOT EXISTS idx_paiements_echeance ON PAIEMENTS(id_echeance);",
    "CREATE INDEX IF NOT EXISTS idx_arrieres_echeance ON ARRIERES(id_echeance);",
    "CREATE INDEX IF NOT EXISTS idx_decaissements_dette ON DECAISSEMENTS(id_dette);",
    "CREATE INDEX IF NOT EXISTS idx_audit_table ON AUDIT_LOG(table_modifiee);",
    "CREATE INDEX IF NOT EXISTS idx_audit_user ON AUDIT_LOG(user_id);",
]
