"""
Vue Streamlit pour l'import de données depuis des fichiers PDF
Permet l'extraction, la prévisualisation, l'édition et la validation
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.services.pdf_extractor import PDFExtractor
from src.models.database import Database
import config

def show_pdf_import_view():
    """Page d'import de données depuis PDF"""
    
    st.title("📥 Import de données depuis PDF")
    st.markdown("---")
    
    # Étape 1: Upload du fichier PDF
    st.subheader("1️⃣ Chargement du fichier PDF")
    
    uploaded_file = st.file_uploader(
        "Sélectionnez un fichier PDF contenant des tableaux de données",
        type=['pdf'],
        help="Le fichier doit contenir des tableaux structurés (service de dette, encours, etc.)"
    )
    
    if uploaded_file is not None:
        # Sauvegarder temporairement le fichier
        temp_path = Path("data") / "temp" / uploaded_file.name
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        
        st.success(f"✓ Fichier chargé: {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")
        
        # Étape 2: Extraction des tableaux
        st.markdown("---")
        st.subheader("2️⃣ Extraction des tableaux")
        
        if st.button("🔍 Analyser le PDF et extraire les tableaux", type="primary"):
            with st.spinner("Extraction en cours..."):
                try:
                    extractor = PDFExtractor(str(temp_path))
                    result = extractor.extract_all()
                    
                    # Sauvegarder dans session_state
                    st.session_state['pdf_result'] = result
                    st.session_state['extractor'] = extractor
                    
                    st.success(f"✓ Extraction terminée: {len(result['tables'])} tableau(x) trouvé(s)")
                    
                except Exception as e:
                    st.error(f"❌ Erreur lors de l'extraction: {e}")
        
        # Étape 3: Affichage et édition des tableaux
        if 'pdf_result' in st.session_state:
            result = st.session_state['pdf_result']
            extractor = st.session_state['extractor']
            
            st.markdown("---")
            st.subheader("3️⃣ Prévisualisation et édition des données")
            
            if len(result['tables']) == 0:
                st.warning("Aucun tableau trouvé dans le PDF")
            else:
                # Sélectionner un tableau
                table_options = [
                    f"Tableau {i+1} (Page {t['page']}, {t['rows']} lignes × {t['columns']} colonnes)"
                    for i, t in enumerate(result['tables'])
                ]
                
                selected_table_idx = st.selectbox(
                    "Sélectionnez un tableau à traiter:",
                    range(len(result['tables'])),
                    format_func=lambda x: table_options[x]
                )
                
                table_info = result['tables'][selected_table_idx]
                df = table_info['dataframe'].copy()
                
                # Afficher les informations du tableau
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Page", table_info['page'])
                with col2:
                    st.metric("Lignes", table_info['rows'])
                with col3:
                    st.metric("Colonnes", table_info['columns'])
                
                # Identification automatique du type
                mapping = extractor.suggest_table_mapping(df)
                
                st.info(f"📋 **Type identifié:** {mapping['table_type']} → Table: `{mapping['target_table']}`")
                
                # Afficher le tableau brut
                with st.expander("📄 Voir les données brutes extraites", expanded=True):
                    st.dataframe(df, use_container_width=True, height=300)
                
                # Étape 4: Mapping des colonnes
                st.markdown("---")
                st.subheader("4️⃣ Configuration du mapping")
                
                # Sélectionner la table cible
                target_tables = {
                    'loans': 'Prêts (loans)',
                    'creditors': 'Créanciers (creditors)',
                    'payment_schedule': 'Échéanciers (payment_schedule)',
                    'payments': 'Paiements (payments)',
                    'exchange_rates': 'Taux de change (exchange_rates)'
                }
                
                selected_target = st.selectbox(
                    "Table de destination:",
                    list(target_tables.keys()),
                    format_func=lambda x: target_tables[x],
                    index=list(target_tables.keys()).index(mapping['target_table']) 
                        if mapping['target_table'] in target_tables else 0
                )
                
                # Définir les colonnes cibles selon la table
                target_columns = get_target_columns(selected_target)
                
                st.write("**Associer les colonnes du PDF aux champs de la base:**")
                
                column_mapping = {}
                for target_col, info in target_columns.items():
                    col_left, col_right = st.columns([1, 2])
                    
                    with col_left:
                        st.text(f"➡️ {info['label']}")
                        if info.get('required'):
                            st.caption("⚠️ Requis")
                    
                    with col_right:
                        # Trouver une correspondance suggérée
                        suggested_idx = find_best_match(target_col, df.columns, mapping.get('suggested_mappings', {}))
                        
                        selected_col = st.selectbox(
                            f"Colonne source pour {target_col}",
                            ['-- Ne pas importer --'] + list(df.columns),
                            index=suggested_idx,
                            key=f"map_{target_col}",
                            label_visibility="collapsed"
                        )
                        
                        if selected_col != '-- Ne pas importer --':
                            column_mapping[target_col] = selected_col
                
                # Étape 5: Prévisualisation du résultat
                if column_mapping:
                    st.markdown("---")
                    st.subheader("5️⃣ Prévisualisation des données à importer")
                    
                    # Créer le DataFrame mappé
                    mapped_df = pd.DataFrame()
                    for target_col, source_col in column_mapping.items():
                        mapped_df[target_col] = df[source_col]
                    
                    # Ajouter les valeurs par défaut pour les colonnes manquantes
                    for target_col, info in target_columns.items():
                        if target_col not in mapped_df.columns and 'default' in info:
                            mapped_df[target_col] = info['default']
                    
                    # Afficher le résultat
                    st.dataframe(mapped_df, use_container_width=True, height=300)
                    
                    # Permettre l'édition
                    if st.checkbox("✏️ Activer le mode édition"):
                        st.info("💡 Vous pouvez modifier les valeurs ci-dessous avant l'import")
                        edited_df = st.data_editor(
                            mapped_df,
                            use_container_width=True,
                            height=400,
                            num_rows="dynamic"
                        )
                        st.session_state['edited_df'] = edited_df
                    else:
                        st.session_state['edited_df'] = mapped_df
                    
                    # Étape 6: Validation et import
                    st.markdown("---")
                    st.subheader("6️⃣ Validation et import dans la base de données")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("✅ Valider et importer", type="primary"):
                            try:
                                final_df = st.session_state.get('edited_df', mapped_df)
                                
                                # Import dans la base de données
                                with Database() as db:
                                    imported_count = import_to_database(
                                        db, 
                                        selected_target, 
                                        final_df
                                    )
                                    db.commit()
                                
                                st.success(f"✅ {imported_count} ligne(s) importée(s) avec succès!")
                                
                                # Nettoyer la session
                                if st.button("🔄 Importer un autre fichier"):
                                    for key in ['pdf_result', 'extractor', 'edited_df']:
                                        if key in st.session_state:
                                            del st.session_state[key]
                                    st.rerun()
                                
                            except Exception as e:
                                st.error(f"❌ Erreur lors de l'import: {e}")
                                st.exception(e)
                    
                    with col2:
                        if st.button("❌ Annuler"):
                            for key in ['pdf_result', 'extractor', 'edited_df']:
                                if key in st.session_state:
                                    del st.session_state[key]
                            st.rerun()


def get_target_columns(table_name: str) -> dict:
    """Obtenir les colonnes cibles selon la table"""
    
    columns_config = {
        'loans': {
            'loan_reference': {'label': 'Référence du prêt', 'required': True},
            'country_id': {'label': 'ID Pays', 'required': True, 'default': 1},
            'creditor_id': {'label': 'ID Créancier', 'required': True, 'default': 1},
            'currency_code': {'label': 'Devise', 'required': True, 'default': 'XAF'},
            'principal_amount': {'label': 'Montant principal', 'required': True},
            'interest_rate': {'label': 'Taux d\'intérêt', 'required': False},
            'interest_type': {'label': 'Type de taux', 'default': 'fixed'},
            'contract_date': {'label': 'Date de contrat', 'required': True},
            'maturity_date': {'label': 'Date d\'échéance', 'required': False},
            'status': {'label': 'Statut', 'default': 'active'}
        },
        'creditors': {
            'code': {'label': 'Code créancier', 'required': True},
            'name': {'label': 'Nom', 'required': True},
            'type': {'label': 'Type', 'required': True, 'default': 'bilateral'},
            'country_code': {'label': 'Code pays', 'required': False}
        },
        'payment_schedule': {
            'loan_id': {'label': 'ID Prêt', 'required': True, 'default': 1},
            'due_date': {'label': 'Date d\'échéance', 'required': True},
            'principal_due': {'label': 'Principal dû', 'required': True, 'default': 0},
            'interest_due': {'label': 'Intérêts dus', 'required': True, 'default': 0},
            'status': {'label': 'Statut', 'default': 'pending'}
        },
        'payments': {
            'loan_id': {'label': 'ID Prêt', 'required': True, 'default': 1},
            'payment_date': {'label': 'Date de paiement', 'required': True},
            'principal_paid': {'label': 'Principal payé', 'required': True, 'default': 0},
            'interest_paid': {'label': 'Intérêts payés', 'required': True, 'default': 0},
            'currency_code': {'label': 'Devise', 'required': True, 'default': 'XAF'}
        },
        'exchange_rates': {
            'currency_code': {'label': 'Code devise', 'required': True},
            'rate_date': {'label': 'Date', 'required': True},
            'rate_to_xaf': {'label': 'Taux vers XAF', 'required': True},
            'source': {'label': 'Source', 'required': False}
        }
    }
    
    return columns_config.get(table_name, {})


def find_best_match(target_col: str, source_columns: list, suggested_mappings: dict) -> int:
    """Trouver la meilleure correspondance entre colonnes"""
    
    # Vérifier d'abord les suggestions
    if target_col in suggested_mappings:
        keywords = suggested_mappings[target_col]
        for col in source_columns:
            col_lower = col.lower()
            if any(keyword.lower() in col_lower for keyword in keywords):
                return list(source_columns).index(col) + 1  # +1 pour l'option "Ne pas importer"
    
    # Sinon, chercher une correspondance par nom
    target_lower = target_col.lower().replace('_', ' ')
    for col in source_columns:
        col_lower = col.lower().replace('_', ' ')
        if target_lower in col_lower or col_lower in target_lower:
            return list(source_columns).index(col) + 1
    
    return 0  # "Ne pas importer"


def import_to_database(db: Database, table_name: str, df: pd.DataFrame) -> int:
    """Importer les données dans la base de données"""
    
    imported = 0
    
    for _, row in df.iterrows():
        try:
            # Préparer les données
            data = row.to_dict()
            
            # Nettoyer les valeurs None/NaN
            data = {k: (None if pd.isna(v) else v) for k, v in data.items()}
            
            # Construire la requête d'insertion
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['?' for _ in data])
            values = tuple(data.values())
            
            query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
            
            db.execute(query, values)
            imported += 1
            
        except Exception as e:
            st.warning(f"⚠️ Ligne ignorée: {e}")
            continue
    
    return imported


if __name__ == "__main__":
    show_pdf_import_view()
