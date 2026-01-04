"""
Module d'importation de données depuis Excel, CSV, TXT
Permet de mapper les colonnes du fichier vers les tables de la base de données
"""
import streamlit as st
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, List, Tuple
import io

from src.models.database import Database
from src.utils.i18n import get_text


def detect_file_sheets(file_content, file_extension: str) -> List[str]:
    """Détecter les feuilles dans un fichier Excel ou CSV"""
    sheets = []
    
    try:
        if file_extension in ['.xlsx', '.xls']:
            # Lire les noms des feuilles Excel
            excel_file = pd.ExcelFile(file_content)
            sheets = excel_file.sheet_names
        elif file_extension == '.csv':
            # Un fichier CSV n'a qu'une seule "feuille"
            sheets = ['Sheet1']
        elif file_extension in ['.txt', '.tsv']:
            sheets = ['Data']
    except Exception as e:
        st.error(f"Erreur lors de la lecture du fichier : {e}")
    
    return sheets


def load_data_from_file(file_content, file_extension: str, sheet_name: Optional[str] = None, 
                         separator: str = ',', encoding: str = 'utf-8') -> Optional[pd.DataFrame]:
    """Charger les données d'un fichier dans un DataFrame"""
    try:
        if file_extension in ['.xlsx', '.xls']:
            df = pd.read_excel(file_content, sheet_name=sheet_name)
        elif file_extension == '.csv':
            df = pd.read_csv(file_content, sep=separator, encoding=encoding)
        elif file_extension in ['.txt', '.tsv']:
            df = pd.read_csv(file_content, sep=separator if separator else '\t', encoding=encoding)
        else:
            st.error(f"Format de fichier non supporté : {file_extension}")
            return None
        
        return df
    
    except Exception as e:
        st.error(f"Erreur lors du chargement des données : {e}")
        return None


def get_table_columns(table_name: str) -> List[Dict[str, str]]:
    """Récupérer les colonnes d'une table de la base de données"""
    with Database() as db:
        result = db.execute(f"PRAGMA table_info({table_name})")
        columns = []
        for row in result:
            row_dict = dict(row)
            columns.append({
                'name': row_dict['name'],
                'type': row_dict['type'],
                'notnull': row_dict['notnull'],
                'pk': row_dict['pk']
            })
        return columns


def get_available_tables() -> List[str]:
    """Récupérer la liste des tables disponibles pour l'import"""
    return [
        'loans',
        'creditors',
        'countries',
        'payment_schedule',
        'payments',
        'currencies'
    ]


def get_column_suggestions(file_columns: List[str], db_columns: List[Dict]) -> Dict[str, Optional[str]]:
    """Suggérer des mappings entre colonnes du fichier et de la base de données"""
    suggestions = {}
    
    # Dictionnaire de patterns pour le matching
    patterns = {
        # Pour loans
        'loan_reference': ['reference', 'ref', 'loan_ref', 'loan_id', 'id_pret', 'référence'],
        'country_id': ['country', 'pays', 'country_id', 'id_pays', 'pais'],
        'creditor_id': ['creditor', 'creancier', 'creditor_id', 'id_creancier', 'prêteur', 'acreedor'],
        'currency_code': ['currency', 'devise', 'moneda', 'code_devise'],
        'principal_amount': ['montant', 'amount', 'principal', 'principal_amount', 'monto'],
        'interest_rate': ['taux', 'rate', 'interest', 'taux_interet', 'interest_rate', 'tasa'],
        'contract_date': ['date', 'date_contrat', 'contract_date', 'fecha'],
        'maturity_date': ['echeance', 'maturity', 'date_echeance', 'maturity_date', 'vencimiento'],
        'grace_period': ['grace', 'differentiel', 'grace_period', 'periodo_gracia'],
        
        # Pour creditors
        'code': ['code', 'id', 'code_creancier'],
        'name': ['name', 'nom', 'nombre', 'designation'],
        'type': ['type', 'categorie', 'category'],
        'country_code': ['country', 'pays', 'country_code', 'code_pays'],
        
        # Pour payment_schedule
        'loan_id': ['loan', 'pret', 'loan_id', 'id_pret'],
        'due_date': ['date', 'echeance', 'due_date', 'date_echeance'],
        'principal_due': ['principal', 'capital', 'principal_due'],
        'interest_due': ['interet', 'interest', 'interest_due', 'intérêt'],
        
        # Pour payments
        'payment_date': ['date', 'date_paiement', 'payment_date', 'fecha_pago'],
        'principal_paid': ['principal', 'capital', 'principal_paid', 'principal_paye'],
        'interest_paid': ['interet', 'interest', 'interest_paid', 'interet_paye'],
    }
    
    for db_col in db_columns:
        db_col_name = db_col['name']
        best_match = None
        best_score = 0
        
        # Ignorer les colonnes auto-générées
        if db_col_name in ['id', 'created_at', 'updated_at']:
            suggestions[db_col_name] = None
            continue
        
        # Chercher le meilleur match
        pattern_keywords = patterns.get(db_col_name, [db_col_name])
        
        for file_col in file_columns:
            file_col_lower = file_col.lower().strip()
            score = 0
            
            # Correspondance exacte
            if file_col_lower == db_col_name.lower():
                score = 100
            # Correspondance avec patterns
            else:
                for keyword in pattern_keywords:
                    if keyword.lower() in file_col_lower:
                        score = max(score, 80)
                    elif file_col_lower in keyword.lower():
                        score = max(score, 70)
            
            if score > best_score:
                best_score = score
                best_match = file_col
        
        suggestions[db_col_name] = best_match if best_score >= 70 else None
    
    return suggestions


def import_data_to_database(df: pd.DataFrame, table_name: str, 
                            column_mapping: Dict[str, str],
                            update_existing: bool = False) -> Tuple[int, int, List[str]]:
    """
    Importer les données dans la base de données
    Retourne: (nombre d'insertions, nombre d'erreurs, liste des messages d'erreur)
    """
    inserted = 0
    errors = 0
    error_messages = []
    
    # Créer un nouveau DataFrame avec les colonnes mappées
    mapped_df = pd.DataFrame()
    
    for db_col, file_col in column_mapping.items():
        if file_col and file_col in df.columns:
            mapped_df[db_col] = df[file_col]
        else:
            # Colonne non mappée, mettre None
            mapped_df[db_col] = None
    
    with Database() as db:
        for idx, row in mapped_df.iterrows():
            try:
                # Préparer les données
                data = row.to_dict()
                
                # Retirer les colonnes None et les colonnes auto
                data = {k: v for k, v in data.items() 
                       if v is not None and pd.notna(v) and k not in ['id', 'created_at', 'updated_at']}
                
                if not data:
                    continue
                
                # Construire la requête INSERT
                columns = ', '.join(data.keys())
                placeholders = ', '.join(['?' for _ in data])
                values = list(data.values())
                
                if update_existing and table_name in ['loans', 'creditors']:
                    # Mode UPDATE si l'enregistrement existe
                    ref_col = 'loan_reference' if table_name == 'loans' else 'code'
                    if ref_col in data:
                        check_query = f"SELECT id FROM {table_name} WHERE {ref_col} = ?"
                        existing = db.fetchone(check_query, (data[ref_col],))
                        
                        if existing:
                            # UPDATE
                            set_clause = ', '.join([f"{k} = ?" for k in data.keys()])
                            update_query = f"UPDATE {table_name} SET {set_clause} WHERE id = ?"
                            db.execute(update_query, values + [existing['id']])
                            inserted += 1
                            continue
                
                # INSERT
                query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
                db.execute(query, values)
                inserted += 1
                
            except Exception as e:
                errors += 1
                error_messages.append(f"Ligne {idx + 1}: {str(e)}")
        
        db.connection.commit()
    
    return inserted, errors, error_messages


def show_import_view():
    """Afficher l'interface d'importation de données"""
    st.title("📥 Importation de données")
    
    st.markdown("""
    ### Importer des données depuis Excel, CSV ou TXT
    
    Cette fonctionnalité vous permet d'importer des données en masse depuis différents formats de fichiers.
    Vous pourrez mapper les colonnes de votre fichier vers les tables de la base de données.
    """)
    
    # Sélection de la table cible
    st.subheader("1️⃣ Sélectionner la table cible")
    
    tables = get_available_tables()
    target_table = st.selectbox(
        "Table de destination",
        tables,
        format_func=lambda x: {
            'loans': '💰 Prêts',
            'creditors': '🏦 Créanciers',
            'countries': '🌍 Pays',
            'payment_schedule': '📅 Échéancier',
            'payments': '💵 Paiements',
            'currencies': '💱 Devises'
        }.get(x, x)
    )
    
    # Afficher la structure de la table
    with st.expander("📋 Voir la structure de la table"):
        columns = get_table_columns(target_table)
        df_structure = pd.DataFrame(columns)
        st.dataframe(df_structure, use_container_width=True)
    
    st.divider()
    
    # Upload du fichier
    st.subheader("2️⃣ Charger le fichier")
    
    uploaded_file = st.file_uploader(
        "Choisir un fichier",
        type=['xlsx', 'xls', 'csv', 'txt', 'tsv'],
        help="Formats acceptés : Excel (.xlsx, .xls), CSV (.csv), Texte (.txt, .tsv)"
    )
    
    if not uploaded_file:
        st.info("👆 Veuillez charger un fichier pour continuer")
        return
    
    # Obtenir l'extension du fichier
    file_extension = Path(uploaded_file.name).suffix.lower()
    
    # Configuration pour CSV/TXT
    col1, col2 = st.columns(2)
    with col1:
        separator = st.text_input(
            "Séparateur (CSV/TXT)",
            value=',' if file_extension == '.csv' else '\t',
            help="Caractère de séparation des colonnes"
        ) if file_extension in ['.csv', '.txt', '.tsv'] else ','
    
    with col2:
        encoding = st.selectbox(
            "Encodage",
            ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1'],
            help="Encodage du fichier texte"
        ) if file_extension in ['.csv', '.txt', '.tsv'] else 'utf-8'
    
    # Détecter les feuilles
    sheets = detect_file_sheets(uploaded_file, file_extension)
    
    selected_sheet = None
    if len(sheets) > 1:
        selected_sheet = st.selectbox("Sélectionner la feuille", sheets)
    elif sheets:
        selected_sheet = sheets[0]
    
    if not selected_sheet:
        st.error("Impossible de détecter les feuilles du fichier")
        return
    
    # Charger les données
    df = load_data_from_file(uploaded_file, file_extension, selected_sheet, separator, encoding)
    
    if df is None or df.empty:
        st.error("Impossible de charger les données ou le fichier est vide")
        return
    
    st.success(f"✅ Fichier chargé : {len(df)} lignes, {len(df.columns)} colonnes")
    
    # Aperçu des données
    with st.expander("👀 Aperçu des données", expanded=True):
        st.dataframe(df.head(10), use_container_width=True)
    
    st.divider()
    
    # Mapping des colonnes
    st.subheader("3️⃣ Mapper les colonnes")
    
    db_columns = get_table_columns(target_table)
    file_columns = df.columns.tolist()
    
    # Obtenir les suggestions automatiques
    suggestions = get_column_suggestions(file_columns, db_columns)
    
    st.info("💡 Les suggestions automatiques sont basées sur les noms de colonnes. Vous pouvez les modifier.")
    
    # Interface de mapping
    column_mapping = {}
    
    st.markdown("**Colonnes de la base de données → Colonnes du fichier**")
    
    for db_col in db_columns:
        col_name = db_col['name']
        
        # Ignorer les colonnes auto-générées
        if col_name in ['id', 'created_at', 'updated_at']:
            continue
        
        col_type = db_col['type']
        required = " *" if db_col['notnull'] else ""
        
        suggested = suggestions.get(col_name)
        default_index = file_columns.index(suggested) + 1 if suggested in file_columns else 0
        
        selected = st.selectbox(
            f"`{col_name}` ({col_type}){required}",
            ['-- Non mappé --'] + file_columns,
            index=default_index,
            key=f"map_{col_name}"
        )
        
        if selected != '-- Non mappé --':
            column_mapping[col_name] = selected
    
    st.divider()
    
    # Options d'import
    st.subheader("4️⃣ Options d'importation")
    
    update_existing = st.checkbox(
        "Mettre à jour les enregistrements existants",
        value=False,
        help="Si un enregistrement existe déjà (basé sur la référence), le mettre à jour au lieu de créer un doublon"
    )
    
    # Bouton d'import
    if st.button("🚀 Lancer l'importation", type="primary", use_container_width=True):
        if not column_mapping:
            st.error("❌ Veuillez mapper au moins une colonne")
            return
        
        with st.spinner("Importation en cours..."):
            inserted, errors, error_messages = import_data_to_database(
                df, target_table, column_mapping, update_existing
            )
        
        # Résultats
        st.divider()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("✅ Importés", inserted)
        with col2:
            st.metric("❌ Erreurs", errors)
        with col3:
            success_rate = (inserted / (inserted + errors) * 100) if (inserted + errors) > 0 else 0
            st.metric("📊 Taux de réussite", f"{success_rate:.1f}%")
        
        if errors > 0 and error_messages:
            with st.expander(f"⚠️ Voir les erreurs ({len(error_messages)})"):
                for msg in error_messages[:50]:  # Limiter à 50 messages
                    st.text(msg)
                if len(error_messages) > 50:
                    st.text(f"... et {len(error_messages) - 50} autres erreurs")
        
        if inserted > 0:
            st.success(f"🎉 {inserted} enregistrement(s) importé(s) avec succès !")
            st.balloons()


if __name__ == "__main__":
    # Test du module
    show_import_view()
