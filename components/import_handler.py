"""
Module de gestion des imports de données (Excel/CSV)
"""
import pandas as pd
import streamlit as st
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from io import BytesIO

from models.queries import (
    insert_devise, insert_creancier, insert_dette, insert_echeance,
    insert_paiement, insert_arriere, insert_decaissement, insert_garantie,
    get_all_devises, get_all_creanciers, get_all_dettes
)
from config.settings import (
    CATEGORIES_CREANCIERS, TYPES_DETTE, TYPES_FINANCEMENT,
    STATUTS_ECHEANCE, TYPES_PAIEMENT, TYPES_ARRIERE
)


def validate_dataframe(df: pd.DataFrame, required_columns: List[str]) -> Tuple[bool, str]:
    """Valide qu'un DataFrame contient les colonnes requises"""
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        return False, f"Colonnes manquantes : {', '.join(missing)}"
    return True, ""


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie un DataFrame (supprime lignes vides, strips strings)"""
    # Supprimer les lignes entièrement vides
    df = df.dropna(how='all')
    
    # Nettoyer les chaînes
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace('nan', None).replace('', None)
    
    return df


def import_devises(df: pd.DataFrame) -> Tuple[int, int, List[str]]:
    """Importe les devises depuis un DataFrame"""
    required = ['code_devise', 'nom']
    valid, msg = validate_dataframe(df, required)
    if not valid:
        return 0, 0, [msg]
    
    df = clean_dataframe(df)
    success, errors = 0, []
    
    for idx, row in df.iterrows():
        try:
            result = insert_devise(
                code_devise=row['code_devise'],
                nom=row['nom'],
                taux_xaf=row.get('taux_xaf')
            )
            if result:
                success += 1
            else:
                errors.append(f"Ligne {idx+2}: Erreur insertion {row['code_devise']}")
        except Exception as e:
            errors.append(f"Ligne {idx+2}: {str(e)}")
    
    return success, len(df) - success, errors


def import_creanciers(df: pd.DataFrame) -> Tuple[int, int, List[str]]:
    """Importe les créanciers depuis un DataFrame"""
    required = ['nom', 'categorie']
    valid, msg = validate_dataframe(df, required)
    if not valid:
        return 0, 0, [msg]
    
    df = clean_dataframe(df)
    success, errors = 0, []
    
    for idx, row in df.iterrows():
        try:
            if row['categorie'] not in CATEGORIES_CREANCIERS:
                errors.append(f"Ligne {idx+2}: Catégorie invalide '{row['categorie']}'")
                continue
            
            result = insert_creancier(
                nom=row['nom'],
                categorie=row['categorie'],
                pays=row.get('pays'),
                club=row.get('club')
            )
            if result > 0:
                success += 1
            else:
                errors.append(f"Ligne {idx+2}: Erreur insertion {row['nom']}")
        except Exception as e:
            errors.append(f"Ligne {idx+2}: {str(e)}")
    
    return success, len(df) - success, errors


def import_dettes(df: pd.DataFrame) -> Tuple[int, int, List[str]]:
    """Importe les instruments de dette depuis un DataFrame"""
    required = ['id_creancier', 'code_devise', 'type_dette', 'montant_contracte', 'date_signature']
    valid, msg = validate_dataframe(df, required)
    if not valid:
        return 0, 0, [msg]
    
    df = clean_dataframe(df)
    success, errors = 0, []
    
    # Récupérer les références pour validation
    devises = {d['code_devise'] for d in get_all_devises()}
    creanciers = {c['id_creancier'] for c in get_all_creanciers()}
    
    for idx, row in df.iterrows():
        try:
            # Validations
            if row['code_devise'] not in devises:
                errors.append(f"Ligne {idx+2}: Devise invalide '{row['code_devise']}'")
                continue
            
            if int(row['id_creancier']) not in creanciers:
                errors.append(f"Ligne {idx+2}: Créancier ID {row['id_creancier']} inexistant")
                continue
            
            if row['type_dette'] not in TYPES_DETTE:
                errors.append(f"Ligne {idx+2}: Type de dette invalide '{row['type_dette']}'")
                continue
            
            data = {
                'numero_accord': row.get('numero_accord'),
                'id_creancier': int(row['id_creancier']),
                'code_devise': row['code_devise'],
                'type_dette': row['type_dette'],
                'montant_contracte': float(row['montant_contracte']),
                'date_signature': row['date_signature'],
                'date_echeance_finale': row.get('date_echeance_finale'),
                'taux_interet': float(row['taux_interet']) if row.get('taux_interet') else None,
                'type_taux': row.get('type_taux'),
                'reference_taux': row.get('reference_taux'),
                'commissions': float(row['commissions']) if row.get('commissions') else None,
                'grace_period_mois': int(row['grace_period_mois']) if row.get('grace_period_mois') else None,
                'frequence_remboursement': row.get('frequence_remboursement'),
                'modalites_remboursement': row.get('modalites_remboursement'),
                'element_don': float(row['element_don']) if row.get('element_don') else None,
                'type_financement': row.get('type_financement'),
                'statut': row.get('statut', 'Actif')
            }
            
            result = insert_dette(data)
            if result > 0:
                success += 1
            else:
                errors.append(f"Ligne {idx+2}: Erreur insertion")
        except Exception as e:
            errors.append(f"Ligne {idx+2}: {str(e)}")
    
    return success, len(df) - success, errors


def import_echeances(df: pd.DataFrame) -> Tuple[int, int, List[str]]:
    """Importe les échéances depuis un DataFrame"""
    required = ['id_dette', 'date_echeance']
    valid, msg = validate_dataframe(df, required)
    if not valid:
        return 0, 0, [msg]
    
    df = clean_dataframe(df)
    success, errors = 0, []
    
    dettes = {d['id_dette'] for d in get_all_dettes()}
    
    for idx, row in df.iterrows():
        try:
            if int(row['id_dette']) not in dettes:
                errors.append(f"Ligne {idx+2}: Dette ID {row['id_dette']} inexistante")
                continue
            
            data = {
                'id_dette': int(row['id_dette']),
                'date_echeance': row['date_echeance'],
                'principal_du': float(row.get('principal_du', 0) or 0),
                'interets_dus': float(row.get('interets_dus', 0) or 0),
                'commissions': float(row.get('commissions', 0) or 0),
                'penalites': float(row.get('penalites', 0) or 0),
                'statut': row.get('statut', 'Prévu'),
                'date_paiement': row.get('date_paiement'),
                'montant_paye': float(row.get('montant_paye', 0) or 0)
            }
            
            result = insert_echeance(data)
            if result > 0:
                success += 1
            else:
                errors.append(f"Ligne {idx+2}: Erreur insertion")
        except Exception as e:
            errors.append(f"Ligne {idx+2}: {str(e)}")
    
    return success, len(df) - success, errors


def read_uploaded_file(uploaded_file, sheet_name: str = None) -> Optional[pd.DataFrame]:
    """Lit un fichier uploadé (Excel ou CSV)"""
    try:
        if uploaded_file.name.endswith('.csv'):
            return pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            if sheet_name:
                return pd.read_excel(uploaded_file, sheet_name=sheet_name)
            return pd.read_excel(uploaded_file)
        else:
            st.error("Format de fichier non supporté. Utilisez .csv ou .xlsx")
            return None
    except Exception as e:
        st.error(f"Erreur de lecture du fichier : {str(e)}")
        return None


def generate_template_devises() -> BytesIO:
    """Génère un template Excel pour les devises"""
    df = pd.DataFrame({
        'code_devise': ['EUR', 'USD'],
        'nom': ['Euro', 'Dollar US'],
        'taux_xaf': [655.957, 600.0]
    })
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Devises', index=False)
    output.seek(0)
    return output


def generate_template_creanciers() -> BytesIO:
    """Génère un template Excel pour les créanciers"""
    df = pd.DataFrame({
        'nom': ['Banque Mondiale', 'AFD'],
        'categorie': ['Multilatéral', 'Bilatéral'],
        'pays': ['-', 'France'],
        'club': ['Hors Club', 'Club de Paris']
    })
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Créanciers', index=False)
    output.seek(0)
    return output


def generate_template_dettes() -> BytesIO:
    """Génère un template Excel pour les instruments de dette"""
    df = pd.DataFrame({
        'numero_accord': ['ACCORD-001'],
        'id_creancier': [1],
        'code_devise': ['EUR'],
        'type_dette': ['Extérieure'],
        'montant_contracte': [10000000],
        'date_signature': ['2024-01-15'],
        'date_echeance_finale': ['2034-01-15'],
        'taux_interet': [2.5],
        'type_taux': ['Fixe'],
        'reference_taux': [''],
        'commissions': [0.5],
        'grace_period_mois': [24],
        'frequence_remboursement': ['Semestriel'],
        'modalites_remboursement': ['Amortissement constant'],
        'element_don': [45.0],
        'type_financement': ['Prêt concessionnel'],
        'statut': ['Actif']
    })
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Instruments', index=False)
    output.seek(0)
    return output


def generate_template_echeances() -> BytesIO:
    """Génère un template Excel pour les échéances"""
    df = pd.DataFrame({
        'id_dette': [1],
        'date_echeance': ['2024-06-30'],
        'principal_du': [500000],
        'interets_dus': [125000],
        'commissions': [5000],
        'penalites': [0],
        'statut': ['Prévu'],
        'date_paiement': [''],
        'montant_paye': [0]
    })
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Échéances', index=False)
    output.seek(0)
    return output


def generate_collecte_apu_template(pays: str = "CMR") -> BytesIO:
    """Génère la maquette de collecte APU"""
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Onglet 1: Identification
        df_id = pd.DataFrame({
            'Champ': ['Pays', 'Entité', 'Point focal', 'Email', 'Période', 'Date soumission'],
            'Valeur': [pays, '', '', '', '', '']
        })
        df_id.to_excel(writer, sheet_name='Identification', index=False)
        
        # Onglet 2: Échéances prévues
        df_ech = pd.DataFrame({
            'Créancier': [''],
            'Devise': [''],
            'Principal dû': [''],
            'Intérêts dus': [''],
            'Commissions': [''],
            'Date échéance': ['']
        })
        df_ech.to_excel(writer, sheet_name='Échéances_Prevues', index=False)
        
        # Onglet 3: Paiements effectués
        df_pai = pd.DataFrame({
            'Créancier': [''],
            'Devise': [''],
            'Montant payé': [''],
            'Date paiement': [''],
            'Type (P/I/C)': ['']
        })
        df_pai.to_excel(writer, sheet_name='Paiements_Effectués', index=False)
        
        # Onglet 4: Tirages prévus
        df_tir = pd.DataFrame({
            'Créancier': [''],
            'Devise': [''],
            'Montant prévu': [''],
            'Date prévue': [''],
            'Projet/Programme': ['']
        })
        df_tir.to_excel(writer, sheet_name='Tirages_Prevus', index=False)
        
        # Onglet 5: Arriérés
        df_arr = pd.DataFrame({
            'Créancier': [''],
            'Devise': [''],
            'Montant en retard': [''],
            'Date origine': [''],
            'Jours retard': ['']
        })
        df_arr.to_excel(writer, sheet_name='Arrieres', index=False)
        
        # Onglet 6: Listes de référence
        devises = get_all_devises()
        creanciers = get_all_creanciers()
        
        max_len = max(len(devises), len(creanciers), 1)
        df_ref = pd.DataFrame({
            'Devises': [d['code_devise'] for d in devises] + [''] * (max_len - len(devises)),
            'Créanciers': [c['nom'] for c in creanciers] + [''] * (max_len - len(creanciers))
        })
        df_ref.to_excel(writer, sheet_name='Listes_Reference', index=False)
    
    output.seek(0)
    return output


def show_import_interface():
    """Affiche l'interface d'import de données"""
    st.header("📥 Import de données")
    
    tab1, tab2, tab3 = st.tabs(["📊 Import Tables", "📋 Collecte APU", "📝 Templates"])
    
    with tab1:
        st.subheader("Import par table")
        
        table_type = st.selectbox(
            "Sélectionnez le type de données à importer",
            ["Devises", "Créanciers", "Instruments de dette", "Échéances"]
        )
        
        uploaded_file = st.file_uploader(
            "Choisissez un fichier Excel ou CSV",
            type=['xlsx', 'xls', 'csv'],
            key="import_file"
        )
        
        if uploaded_file and st.button("🚀 Importer", type="primary"):
            df = read_uploaded_file(uploaded_file)
            if df is not None:
                with st.spinner("Import en cours..."):
                    if table_type == "Devises":
                        success, fail, errors = import_devises(df)
                    elif table_type == "Créanciers":
                        success, fail, errors = import_creanciers(df)
                    elif table_type == "Instruments de dette":
                        success, fail, errors = import_dettes(df)
                    elif table_type == "Échéances":
                        success, fail, errors = import_echeances(df)
                    
                    st.success(f"✅ {success} enregistrements importés")
                    if fail > 0:
                        st.warning(f"⚠️ {fail} enregistrements en erreur")
                        with st.expander("Voir les erreurs"):
                            for error in errors:
                                st.error(error)
    
    with tab2:
        st.subheader("Import fichier de collecte APU")
        st.info("📌 Importez le fichier de collecte mensuel rempli par les points focaux APU")
        
        apu_file = st.file_uploader(
            "Fichier de collecte APU",
            type=['xlsx', 'xls'],
            key="apu_file"
        )
        
        if apu_file:
            st.warning("🚧 Fonctionnalité en cours de développement")
    
    with tab3:
        st.subheader("Télécharger les templates")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                "📥 Template Devises",
                data=generate_template_devises(),
                file_name="template_devises.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            
            st.download_button(
                "📥 Template Créanciers",
                data=generate_template_creanciers(),
                file_name="template_creanciers.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        
        with col2:
            st.download_button(
                "📥 Template Instruments",
                data=generate_template_dettes(),
                file_name="template_instruments.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            
            st.download_button(
                "📥 Template Échéances",
                data=generate_template_echeances(),
                file_name="template_echeances.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        
        st.markdown("---")
        st.subheader("Maquette de collecte APU")
        
        pays = st.text_input("Code pays (ex: CMR)", value="CMR", max_chars=3)
        
        st.download_button(
            "📥 Maquette Collecte APU",
            data=generate_collecte_apu_template(pays),
            file_name=f"MAQUETTE_Collecte_APU_{pays}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary"
        )
