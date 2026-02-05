"""
Module de connexion à la base de données
Supporte Turso (cloud) et SQLite local
"""
import os
import sqlite3
from contextlib import contextmanager
from typing import Optional, List, Dict, Any

# Try to import libsql for Turso support
try:
    import libsql_experimental as libsql
    LIBSQL_AVAILABLE = True
except ImportError:
    LIBSQL_AVAILABLE = False

from config.settings import TURSO_DATABASE_URL, TURSO_AUTH_TOKEN, USE_LOCAL_DB, LOCAL_DB_PATH


class Database:
    """Gestionnaire de connexion à la base de données"""
    
    _instance: Optional['Database'] = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._connection is None:
            self._connect()
    
    def _connect(self):
        """Établit la connexion à la base de données"""
        if USE_LOCAL_DB or not LIBSQL_AVAILABLE:
            # Mode local SQLite
            os.makedirs(os.path.dirname(LOCAL_DB_PATH), exist_ok=True)
            self._connection = sqlite3.connect(LOCAL_DB_PATH, check_same_thread=False)
            self._connection.row_factory = sqlite3.Row
            # Activer les foreign keys
            self._connection.execute("PRAGMA foreign_keys = ON")
        else:
            # Mode Turso (cloud)
            self._connection = libsql.connect(
                database=TURSO_DATABASE_URL,
                auth_token=TURSO_AUTH_TOKEN
            )
    
    @property
    def connection(self):
        """Retourne la connexion active"""
        return self._connection
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Exécute une requête SQL"""
        cursor = self._connection.cursor()
        cursor.execute(query, params)
        return cursor
    
    def executemany(self, query: str, params_list: List[tuple]) -> sqlite3.Cursor:
        """Exécute une requête SQL pour plusieurs enregistrements"""
        cursor = self._connection.cursor()
        cursor.executemany(query, params_list)
        return cursor
    
    def fetchone(self, query: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        """Exécute une requête et retourne un seul résultat"""
        cursor = self.execute(query, params)
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def fetchall(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Exécute une requête et retourne tous les résultats"""
        cursor = self.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def commit(self):
        """Valide les transactions en cours"""
        self._connection.commit()
    
    def rollback(self):
        """Annule les transactions en cours"""
        self._connection.rollback()
    
    def close(self):
        """Ferme la connexion"""
        if self._connection:
            self._connection.close()
            self._connection = None
            Database._instance = None


@contextmanager
def get_db():
    """Context manager pour obtenir une connexion à la base de données"""
    db = Database()
    try:
        yield db
    finally:
        pass  # On ne ferme pas la connexion singleton


def init_database():
    """Initialise la base de données avec le schéma"""
    from models.schemas import TABLES_SQL
    
    db = Database()
    for table_sql in TABLES_SQL:
        db.execute(table_sql)
    db.commit()
    return db


def reset_database():
    """Réinitialise complètement la base de données (supprime et recrée)"""
    from models.schemas import TABLES_ORDER
    
    db = Database()
    
    # Supprimer les tables dans l'ordre inverse
    for table_name in reversed(TABLES_ORDER):
        db.execute(f"DROP TABLE IF EXISTS {table_name}")
    
    db.commit()
    
    # Recréer les tables
    init_database()
    
    return db
