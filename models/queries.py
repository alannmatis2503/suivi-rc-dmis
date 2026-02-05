"""
Requêtes SQL préparées pour le dashboard et les opérations CRUD
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import json

from models.database import Database, get_db


# =============================================================================
# DEVISES
# =============================================================================

def get_all_devises() -> List[Dict]:
    """Récupère toutes les devises"""
    with get_db() as db:
        return db.fetchall("SELECT * FROM DEVISES ORDER BY code_devise")


def get_devise(code_devise: str) -> Optional[Dict]:
    """Récupère une devise par son code"""
    with get_db() as db:
        return db.fetchone("SELECT * FROM DEVISES WHERE code_devise = ?", (code_devise,))


def insert_devise(code_devise: str, nom: str, taux_xaf: float = None) -> bool:
    """Insère une nouvelle devise"""
    with get_db() as db:
        try:
            db.execute(
                "INSERT INTO DEVISES (code_devise, nom, taux_xaf, date_maj_taux) VALUES (?, ?, ?, ?)",
                (code_devise, nom, taux_xaf, datetime.now().isoformat())
            )
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


def update_devise(code_devise: str, nom: str, taux_xaf: float = None) -> bool:
    """Met à jour une devise"""
    with get_db() as db:
        try:
            db.execute(
                "UPDATE DEVISES SET nom = ?, taux_xaf = ?, date_maj_taux = ? WHERE code_devise = ?",
                (nom, taux_xaf, datetime.now().isoformat(), code_devise)
            )
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


def delete_devise(code_devise: str) -> bool:
    """Supprime une devise"""
    with get_db() as db:
        try:
            db.execute("DELETE FROM DEVISES WHERE code_devise = ?", (code_devise,))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


# =============================================================================
# CREANCIERS
# =============================================================================

def get_all_creanciers() -> List[Dict]:
    """Récupère tous les créanciers"""
    with get_db() as db:
        return db.fetchall("SELECT * FROM CREANCIERS ORDER BY nom")


def get_creancier(id_creancier: int) -> Optional[Dict]:
    """Récupère un créancier par son ID"""
    with get_db() as db:
        return db.fetchone("SELECT * FROM CREANCIERS WHERE id_creancier = ?", (id_creancier,))


def insert_creancier(nom: str, categorie: str, pays: str = None, club: str = None) -> int:
    """Insère un nouveau créancier et retourne son ID"""
    with get_db() as db:
        try:
            cursor = db.execute(
                "INSERT INTO CREANCIERS (nom, categorie, pays, club) VALUES (?, ?, ?, ?)",
                (nom, categorie, pays, club)
            )
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


def update_creancier(id_creancier: int, nom: str, categorie: str, pays: str = None, club: str = None) -> bool:
    """Met à jour un créancier"""
    with get_db() as db:
        try:
            db.execute(
                "UPDATE CREANCIERS SET nom = ?, categorie = ?, pays = ?, club = ? WHERE id_creancier = ?",
                (nom, categorie, pays, club, id_creancier)
            )
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


def delete_creancier(id_creancier: int) -> bool:
    """Supprime un créancier"""
    with get_db() as db:
        try:
            db.execute("DELETE FROM CREANCIERS WHERE id_creancier = ?", (id_creancier,))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


# =============================================================================
# USERS
# =============================================================================

def get_user_by_login(login: str) -> Optional[Dict]:
    """Récupère un utilisateur par son login"""
    with get_db() as db:
        return db.fetchone("SELECT * FROM USERS WHERE login = ?", (login,))


def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Récupère un utilisateur par son ID"""
    with get_db() as db:
        return db.fetchone("SELECT * FROM USERS WHERE id = ?", (user_id,))


def get_all_users() -> List[Dict]:
    """Récupère tous les utilisateurs"""
    with get_db() as db:
        return db.fetchall("SELECT id, login, role, created_at, updated_at FROM USERS ORDER BY login")


def insert_user(login: str, password_hash: str, role: str) -> int:
    """Insère un nouvel utilisateur et retourne son ID"""
    with get_db() as db:
        try:
            cursor = db.execute(
                "INSERT INTO USERS (login, password_hash, role) VALUES (?, ?, ?)",
                (login, password_hash, role)
            )
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


def update_user(user_id: int, login: str = None, password_hash: str = None, role: str = None) -> bool:
    """Met à jour un utilisateur"""
    with get_db() as db:
        try:
            updates = []
            params = []
            if login:
                updates.append("login = ?")
                params.append(login)
            if password_hash:
                updates.append("password_hash = ?")
                params.append(password_hash)
            if role:
                updates.append("role = ?")
                params.append(role)
            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(user_id)
            
            db.execute(f"UPDATE USERS SET {', '.join(updates)} WHERE id = ?", tuple(params))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


def delete_user(user_id: int) -> bool:
    """Supprime un utilisateur"""
    with get_db() as db:
        try:
            db.execute("DELETE FROM USERS WHERE id = ?", (user_id,))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


# =============================================================================
# INSTRUMENTS_DETTE
# =============================================================================

def get_all_dettes() -> List[Dict]:
    """Récupère toutes les dettes avec informations créancier"""
    with get_db() as db:
        return db.fetchall("""
            SELECT d.*, c.nom as nom_creancier, c.categorie as categorie_creancier
            FROM INSTRUMENTS_DETTE d
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            ORDER BY d.date_signature DESC
        """)


def get_dette(id_dette: int) -> Optional[Dict]:
    """Récupère une dette par son ID"""
    with get_db() as db:
        return db.fetchone("""
            SELECT d.*, c.nom as nom_creancier, c.categorie as categorie_creancier
            FROM INSTRUMENTS_DETTE d
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE d.id_dette = ?
        """, (id_dette,))


def insert_dette(data: Dict) -> int:
    """Insère une nouvelle dette et retourne son ID"""
    with get_db() as db:
        try:
            cursor = db.execute("""
                INSERT INTO INSTRUMENTS_DETTE 
                (numero_accord, id_creancier, code_devise, type_dette, montant_contracte,
                 date_signature, date_echeance_finale, taux_interet, type_taux, reference_taux,
                 commissions, grace_period_mois, frequence_remboursement, modalites_remboursement,
                 element_don, type_financement, statut)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('numero_accord'), data['id_creancier'], data['code_devise'],
                data['type_dette'], data['montant_contracte'], data['date_signature'],
                data.get('date_echeance_finale'), data.get('taux_interet'), data.get('type_taux'),
                data.get('reference_taux'), data.get('commissions'), data.get('grace_period_mois'),
                data.get('frequence_remboursement'), data.get('modalites_remboursement'),
                data.get('element_don'), data.get('type_financement'), data.get('statut', 'Actif')
            ))
            db.commit()
            return cursor.lastrowid
        except Exception as e:
            db.rollback()
            return -1


def update_dette(id_dette: int, data: Dict) -> bool:
    """Met à jour une dette"""
    with get_db() as db:
        try:
            db.execute("""
                UPDATE INSTRUMENTS_DETTE SET
                numero_accord = ?, id_creancier = ?, code_devise = ?, type_dette = ?,
                montant_contracte = ?, date_signature = ?, date_echeance_finale = ?,
                taux_interet = ?, type_taux = ?, reference_taux = ?, commissions = ?,
                grace_period_mois = ?, frequence_remboursement = ?, modalites_remboursement = ?,
                element_don = ?, type_financement = ?, statut = ?
                WHERE id_dette = ?
            """, (
                data.get('numero_accord'), data['id_creancier'], data['code_devise'],
                data['type_dette'], data['montant_contracte'], data['date_signature'],
                data.get('date_echeance_finale'), data.get('taux_interet'), data.get('type_taux'),
                data.get('reference_taux'), data.get('commissions'), data.get('grace_period_mois'),
                data.get('frequence_remboursement'), data.get('modalites_remboursement'),
                data.get('element_don'), data.get('type_financement'), data.get('statut', 'Actif'),
                id_dette
            ))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


def delete_dette(id_dette: int) -> bool:
    """Supprime une dette"""
    with get_db() as db:
        try:
            db.execute("DELETE FROM INSTRUMENTS_DETTE WHERE id_dette = ?", (id_dette,))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


# =============================================================================
# ECHEANCES_SERVICE
# =============================================================================

def get_all_echeances() -> List[Dict]:
    """Récupère toutes les échéances avec informations dette et créancier"""
    with get_db() as db:
        return db.fetchall("""
            SELECT e.*, d.numero_accord, d.code_devise, c.nom as nom_creancier, c.categorie
            FROM ECHEANCES_SERVICE e
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            ORDER BY e.date_echeance DESC
        """)


def get_echeances_by_dette(id_dette: int) -> List[Dict]:
    """Récupère les échéances d'une dette"""
    with get_db() as db:
        return db.fetchall("""
            SELECT * FROM ECHEANCES_SERVICE WHERE id_dette = ? ORDER BY date_echeance
        """, (id_dette,))


def get_echeances_prevues(date_debut: str, date_fin: str) -> List[Dict]:
    """Récupère les échéances prévues dans une période"""
    with get_db() as db:
        return db.fetchall("""
            SELECT e.*, d.numero_accord, d.code_devise, c.nom as nom_creancier, c.categorie
            FROM ECHEANCES_SERVICE e
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE e.date_echeance BETWEEN ? AND ?
            ORDER BY e.date_echeance
        """, (date_debut, date_fin))


def get_echeances_en_retard() -> List[Dict]:
    """Récupère les échéances en retard"""
    with get_db() as db:
        return db.fetchall("""
            SELECT e.*, d.numero_accord, d.code_devise, c.nom as nom_creancier, c.categorie
            FROM ECHEANCES_SERVICE e
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE e.statut IN ('En retard', 'Partiel')
            ORDER BY e.date_echeance
        """)


def insert_echeance(data: Dict) -> int:
    """Insère une nouvelle échéance"""
    with get_db() as db:
        try:
            # Calcul du montant total
            montant_total = (
                (data.get('principal_du') or 0) +
                (data.get('interets_dus') or 0) +
                (data.get('commissions') or 0) +
                (data.get('penalites') or 0)
            )
            cursor = db.execute("""
                INSERT INTO ECHEANCES_SERVICE 
                (id_dette, date_echeance, principal_du, interets_dus, commissions, penalites,
                 montant_total_du, statut, date_paiement, montant_paye)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['id_dette'], data['date_echeance'],
                data.get('principal_du', 0), data.get('interets_dus', 0),
                data.get('commissions', 0), data.get('penalites', 0),
                montant_total, data.get('statut', 'Prévu'),
                data.get('date_paiement'), data.get('montant_paye', 0)
            ))
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


def update_echeance(id_echeance: int, data: Dict) -> bool:
    """Met à jour une échéance"""
    with get_db() as db:
        try:
            montant_total = (
                (data.get('principal_du') or 0) +
                (data.get('interets_dus') or 0) +
                (data.get('commissions') or 0) +
                (data.get('penalites') or 0)
            )
            db.execute("""
                UPDATE ECHEANCES_SERVICE SET
                id_dette = ?, date_echeance = ?, principal_du = ?, interets_dus = ?,
                commissions = ?, penalites = ?, montant_total_du = ?, statut = ?,
                date_paiement = ?, montant_paye = ?
                WHERE id_echeance = ?
            """, (
                data['id_dette'], data['date_echeance'],
                data.get('principal_du', 0), data.get('interets_dus', 0),
                data.get('commissions', 0), data.get('penalites', 0),
                montant_total, data.get('statut', 'Prévu'),
                data.get('date_paiement'), data.get('montant_paye', 0),
                id_echeance
            ))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


def delete_echeance(id_echeance: int) -> bool:
    """Supprime une échéance"""
    with get_db() as db:
        try:
            db.execute("DELETE FROM ECHEANCES_SERVICE WHERE id_echeance = ?", (id_echeance,))
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False


# =============================================================================
# PAIEMENTS
# =============================================================================

def get_all_paiements() -> List[Dict]:
    """Récupère tous les paiements"""
    with get_db() as db:
        return db.fetchall("""
            SELECT p.*, e.date_echeance, d.numero_accord, c.nom as nom_creancier
            FROM PAIEMENTS p
            LEFT JOIN ECHEANCES_SERVICE e ON p.id_echeance = e.id_echeance
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            ORDER BY p.date_paiement DESC
        """)


def insert_paiement(data: Dict) -> int:
    """Insère un nouveau paiement"""
    with get_db() as db:
        try:
            cursor = db.execute("""
                INSERT INTO PAIEMENTS 
                (id_echeance, date_paiement, montant_paye, code_devise, type_paiement, reference_paiement)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                data['id_echeance'], data['date_paiement'], data['montant_paye'],
                data['code_devise'], data['type_paiement'], data.get('reference_paiement')
            ))
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


# =============================================================================
# ARRIERES
# =============================================================================

def get_all_arrieres() -> List[Dict]:
    """Récupère tous les arriérés en cours"""
    with get_db() as db:
        return db.fetchall("""
            SELECT a.*, e.date_echeance, d.numero_accord, d.code_devise as devise_dette,
                   c.nom as nom_creancier, c.categorie
            FROM ARRIERES a
            LEFT JOIN ECHEANCES_SERVICE e ON a.id_echeance = e.id_echeance
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE a.statut = 'En cours'
            ORDER BY a.jours_retard DESC
        """)


def get_arrieres_by_aging() -> List[Dict]:
    """Récupère les arriérés groupés par aging"""
    with get_db() as db:
        return db.fetchall("""
            SELECT 
                CASE 
                    WHEN jours_retard < 30 THEN '< 30 jours'
                    WHEN jours_retard BETWEEN 30 AND 90 THEN '30-90 jours'
                    ELSE '> 90 jours'
                END as tranche,
                code_devise,
                type_arriere,
                SUM(montant_retard) as total_montant,
                COUNT(*) as nombre
            FROM ARRIERES
            WHERE statut = 'En cours'
            GROUP BY tranche, code_devise, type_arriere
            ORDER BY tranche, code_devise
        """)


def insert_arriere(data: Dict) -> int:
    """Insère un nouvel arriéré"""
    with get_db() as db:
        try:
            cursor = db.execute("""
                INSERT INTO ARRIERES 
                (id_echeance, montant_retard, type_arriere, code_devise, date_origine,
                 jours_retard, penalites_accumulees, statut, plan_apurement)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['id_echeance'], data['montant_retard'], data['type_arriere'],
                data['code_devise'], data['date_origine'], data.get('jours_retard', 0),
                data.get('penalites_accumulees', 0), data.get('statut', 'En cours'),
                data.get('plan_apurement')
            ))
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


# =============================================================================
# DECAISSEMENTS
# =============================================================================

def get_all_decaissements() -> List[Dict]:
    """Récupère tous les décaissements"""
    with get_db() as db:
        return db.fetchall("""
            SELECT dec.*, d.numero_accord, c.nom as nom_creancier
            FROM DECAISSEMENTS dec
            LEFT JOIN INSTRUMENTS_DETTE d ON dec.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            ORDER BY dec.date_decaissement_prevue DESC
        """)


def get_tirages_escomptes(date_debut: str = None, date_fin: str = None) -> List[Dict]:
    """Récupère les tirages escomptés (non encore décaissés)"""
    with get_db() as db:
        query = """
            SELECT dec.*, d.numero_accord, c.nom as nom_creancier, c.categorie
            FROM DECAISSEMENTS dec
            LEFT JOIN INSTRUMENTS_DETTE d ON dec.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE dec.date_decaissement_effectif IS NULL
        """
        params = []
        if date_debut and date_fin:
            query += " AND dec.date_decaissement_prevue BETWEEN ? AND ?"
            params = [date_debut, date_fin]
        query += " ORDER BY dec.date_decaissement_prevue"
        return db.fetchall(query, tuple(params))


def insert_decaissement(data: Dict) -> int:
    """Insère un nouveau décaissement"""
    with get_db() as db:
        try:
            cursor = db.execute("""
                INSERT INTO DECAISSEMENTS 
                (id_dette, date_decaissement_prevue, date_decaissement_effectif,
                 montant_prevu, montant_decaisse, code_devise, projet_programme)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                data['id_dette'], data.get('date_decaissement_prevue'),
                data.get('date_decaissement_effectif'), data.get('montant_prevu'),
                data.get('montant_decaisse'), data['code_devise'], data.get('projet_programme')
            ))
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


# =============================================================================
# GARANTIES
# =============================================================================

def get_all_garanties() -> List[Dict]:
    """Récupère toutes les garanties"""
    with get_db() as db:
        return db.fetchall("""
            SELECT g.*, d.numero_accord as accord_origine
            FROM GARANTIES_RETROCESSIONS g
            LEFT JOIN INSTRUMENTS_DETTE d ON g.id_dette_origine = d.id_dette
            ORDER BY g.statut_garantie, g.entite_beneficiaire
        """)


def insert_garantie(data: Dict) -> int:
    """Insère une nouvelle garantie"""
    with get_db() as db:
        try:
            cursor = db.execute("""
                INSERT INTO GARANTIES_RETROCESSIONS 
                (id_dette_origine, entite_beneficiaire, montant_garanti, code_devise,
                 taux_garantie, conditions_declenchement, statut_garantie, date_appel, id_dette_resultante)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('id_dette_origine'), data['entite_beneficiaire'],
                data['montant_garanti'], data['code_devise'],
                data.get('taux_garantie', 100), data.get('conditions_declenchement'),
                data.get('statut_garantie', 'Active'), data.get('date_appel'),
                data.get('id_dette_resultante')
            ))
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


# =============================================================================
# RESTRUCTURATION
# =============================================================================

def get_all_restructurations() -> List[Dict]:
    """Récupère toutes les restructurations"""
    with get_db() as db:
        return db.fetchall("""
            SELECT r.*, e.date_echeance, d.numero_accord, c.nom as nom_creancier
            FROM RESTRUCTURATION r
            LEFT JOIN ECHEANCES_SERVICE e ON r.id_echeance = e.id_echeance
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            ORDER BY r.id_restructuration DESC
        """)


def get_restructurations_mois(annee: int, mois: int) -> List[Dict]:
    """Récupère les restructurations d'un mois donné"""
    with get_db() as db:
        date_debut = f"{annee:04d}-{mois:02d}-01"
        if mois == 12:
            date_fin = f"{annee+1:04d}-01-01"
        else:
            date_fin = f"{annee:04d}-{mois+1:02d}-01"
        
        return db.fetchall("""
            SELECT r.*, e.date_echeance, d.numero_accord, d.code_devise, c.nom as nom_creancier
            FROM RESTRUCTURATION r
            LEFT JOIN ECHEANCES_SERVICE e ON r.id_echeance = e.id_echeance
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE e.date_echeance >= ? AND e.date_echeance < ?
            ORDER BY e.date_echeance
        """, (date_debut, date_fin))


def insert_restructuration(data: Dict) -> int:
    """Insère une nouvelle restructuration"""
    with get_db() as db:
        try:
            cursor = db.execute("""
                INSERT INTO RESTRUCTURATION 
                (id_echeance, type_restructuration, principal_du, interets_dus, commissions,
                 nouvelles_conditions, statut, date_paiement, montant_paye)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['id_echeance'], data['type_restructuration'],
                data.get('principal_du'), data.get('interets_dus'), data.get('commissions'),
                data.get('nouvelles_conditions'), data.get('statut', 'Prévu'),
                data.get('date_paiement'), data.get('montant_paye')
            ))
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


# =============================================================================
# DONS
# =============================================================================

def get_all_dons() -> List[Dict]:
    """Récupère tous les dons"""
    with get_db() as db:
        return db.fetchall("""
            SELECT don.*, d.numero_accord
            FROM DONS_ASSISTANCE don
            LEFT JOIN INSTRUMENTS_DETTE d ON don.id_dette = d.id_dette
            ORDER BY don.date_signature DESC
        """)


def insert_don(data: Dict) -> int:
    """Insère un nouveau don"""
    with get_db() as db:
        try:
            cursor = db.execute("""
                INSERT INTO DONS_ASSISTANCE 
                (id_dette, donateur, type_don, montant, code_devise, date_signature,
                 date_decaissement, projet_programme, conditions_don)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('id_dette'), data['donateur'], data.get('type_don'),
                data['montant'], data['code_devise'], data.get('date_signature'),
                data.get('date_decaissement'), data.get('projet_programme'),
                data.get('conditions_don')
            ))
            db.commit()
            return cursor.lastrowid
        except Exception:
            db.rollback()
            return -1


# =============================================================================
# AUDIT LOG
# =============================================================================

def log_action(table: str, record_id: int, action: str, 
               old_values: Dict = None, new_values: Dict = None, user_id: int = None):
    """Enregistre une action dans le log d'audit"""
    with get_db() as db:
        try:
            db.execute("""
                INSERT INTO AUDIT_LOG 
                (table_modifiee, id_enregistrement, action, anciennes_valeurs, nouvelles_valeurs, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                table, record_id, action,
                json.dumps(old_values) if old_values else None,
                json.dumps(new_values) if new_values else None,
                user_id
            ))
            db.commit()
        except Exception:
            pass  # Silently fail for audit logs


def get_audit_logs(limit: int = 100) -> List[Dict]:
    """Récupère les derniers logs d'audit"""
    with get_db() as db:
        return db.fetchall("""
            SELECT a.*, u.login as user_login
            FROM AUDIT_LOG a
            LEFT JOIN USERS u ON a.user_id = u.id
            ORDER BY a.timestamp DESC
            LIMIT ?
        """, (limit,))


# =============================================================================
# DASHBOARD QUERIES
# =============================================================================

def get_service_previsionnel(jours: int = 30) -> Dict:
    """Récupère les données du service prévisionnel (Module 1)"""
    today = datetime.now().date().isoformat()
    end_date = (datetime.now().date() + timedelta(days=jours)).isoformat()
    
    with get_db() as db:
        # Échéances par devise
        par_devise = db.fetchall("""
            SELECT d.code_devise, 
                   SUM(e.principal_du) as total_principal,
                   SUM(e.interets_dus) as total_interets,
                   SUM(e.commissions) as total_commissions,
                   SUM(e.montant_total_du) as total
            FROM ECHEANCES_SERVICE e
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            WHERE e.date_echeance BETWEEN ? AND ?
              AND e.statut IN ('Prévu', 'Partiel')
            GROUP BY d.code_devise
        """, (today, end_date))
        
        # Échéances par catégorie créancier
        par_categorie = db.fetchall("""
            SELECT c.categorie,
                   SUM(e.montant_total_du) as total
            FROM ECHEANCES_SERVICE e
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE e.date_echeance BETWEEN ? AND ?
              AND e.statut IN ('Prévu', 'Partiel')
            GROUP BY c.categorie
        """, (today, end_date))
        
        # Échéances par semaine
        par_semaine = db.fetchall("""
            SELECT strftime('%W', e.date_echeance) as semaine,
                   SUM(e.montant_total_du) as total
            FROM ECHEANCES_SERVICE e
            WHERE e.date_echeance BETWEEN ? AND ?
              AND e.statut IN ('Prévu', 'Partiel')
            GROUP BY semaine
            ORDER BY semaine
        """, (today, end_date))
        
        return {
            'par_devise': par_devise,
            'par_categorie': par_categorie,
            'par_semaine': par_semaine
        }


def get_service_effectif_vs_previsionnel(date_debut: str, date_fin: str) -> Dict:
    """Compare le service effectif vs prévisionnel (Module 2)"""
    with get_db() as db:
        comparaison = db.fetchall("""
            SELECT d.code_devise, c.categorie,
                   SUM(e.montant_total_du) as prevu,
                   SUM(e.montant_paye) as paye,
                   COUNT(*) as nb_echeances,
                   SUM(CASE WHEN e.statut = 'Payé' THEN 1 ELSE 0 END) as nb_payees,
                   SUM(CASE WHEN e.statut = 'En retard' THEN 1 ELSE 0 END) as nb_retard
            FROM ECHEANCES_SERVICE e
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            LEFT JOIN CREANCIERS c ON d.id_creancier = c.id_creancier
            WHERE e.date_echeance BETWEEN ? AND ?
            GROUP BY d.code_devise, c.categorie
        """, (date_debut, date_fin))
        
        return {'comparaison': comparaison}


def get_balance_nette(date_debut: str, date_fin: str) -> Dict:
    """Calcule la balance nette tirages - service (Module 5)"""
    with get_db() as db:
        # Tirages (entrées)
        tirages = db.fetchall("""
            SELECT code_devise, SUM(COALESCE(montant_decaisse, montant_prevu)) as total
            FROM DECAISSEMENTS
            WHERE (date_decaissement_effectif BETWEEN ? AND ?)
               OR (date_decaissement_effectif IS NULL AND date_decaissement_prevue BETWEEN ? AND ?)
            GROUP BY code_devise
        """, (date_debut, date_fin, date_debut, date_fin))
        
        # Service (sorties)
        service = db.fetchall("""
            SELECT d.code_devise, SUM(e.montant_total_du) as total
            FROM ECHEANCES_SERVICE e
            LEFT JOIN INSTRUMENTS_DETTE d ON e.id_dette = d.id_dette
            WHERE e.date_echeance BETWEEN ? AND ?
            GROUP BY d.code_devise
        """, (date_debut, date_fin))
        
        return {
            'tirages': tirages,
            'service': service
        }
