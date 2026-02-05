"""
🔐 Admin : Gestion des Échéances
"""
import streamlit as st
import pandas as pd
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import (
    get_all_echeances, get_echeances_by_dette, insert_echeance, update_echeance, 
    delete_echeance, get_all_dettes, log_action
)
from components.auth import require_admin, show_auth_status, get_current_user_id
from config.settings import STATUTS_ECHEANCE

st.set_page_config(page_title="Admin - Échéances", page_icon="🔐", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

st.title("🔐 Administration - Échéances de Service")

# Récupérer les dettes
dettes = get_all_dettes()
dettes_dict = {f"{d['id_dette']} - {d.get('numero_accord', 'N/A')} ({d.get('nom_creancier', '')})": d['id_dette'] 
               for d in dettes}

# Tabs
tab1, tab2 = st.tabs(["📋 Liste / Supprimer", "➕ Ajouter"])

with tab1:
    st.subheader("📋 Échéances existantes")
    
    # Filtre par dette
    filtre_dette = st.selectbox(
        "Filtrer par instrument de dette",
        ["Tous"] + list(dettes_dict.keys()),
        key="filtre_dette_ech"
    )
    
    if filtre_dette == "Tous":
        echeances = get_all_echeances()
    else:
        echeances = get_echeances_by_dette(dettes_dict[filtre_dette])
    
    if echeances:
        df = pd.DataFrame(echeances)
        
        colonnes = ['id_echeance', 'date_echeance', 'nom_creancier', 'code_devise',
                    'principal_du', 'interets_dus', 'montant_total_du', 'statut', 'montant_paye']
        colonnes_disponibles = [c for c in colonnes if c in df.columns]
        
        df_display = df[colonnes_disponibles].copy()
        df_display = df_display.rename(columns={
            'id_echeance': 'ID',
            'date_echeance': 'Date',
            'nom_creancier': 'Créancier',
            'code_devise': 'Devise',
            'principal_du': 'Principal',
            'interets_dus': 'Intérêts',
            'montant_total_du': 'Total dû',
            'statut': 'Statut',
            'montant_paye': 'Payé'
        })
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Suppression
        st.markdown("---")
        col1, col2 = st.columns([2, 1])
        
        with col1:
            ech_ids = [str(e['id_echeance']) for e in echeances]
            ech_to_delete = st.selectbox("ID à supprimer", [""] + ech_ids, key="del_ech")
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if ech_to_delete and st.button("🗑️ Supprimer", type="secondary"):
                if delete_echeance(int(ech_to_delete)):
                    log_action("ECHEANCES_SERVICE", int(ech_to_delete), "DELETE",
                              user_id=get_current_user_id())
                    st.success("✅ Échéance supprimée")
                    st.rerun()
                else:
                    st.error("❌ Erreur lors de la suppression")
    else:
        st.info("📭 Aucune échéance enregistrée")

with tab2:
    st.subheader("➕ Nouvelle échéance")
    
    if not dettes_dict:
        st.warning("⚠️ Vous devez d'abord créer un instrument de dette")
    else:
        with st.form("add_echeance_form"):
            dette = st.selectbox("Instrument de dette *", list(dettes_dict.keys()))
            
            col1, col2 = st.columns(2)
            
            with col1:
                date_echeance = st.date_input("Date d'échéance *")
                principal = st.number_input("Principal dû", min_value=0.0, step=1000.0)
                interets = st.number_input("Intérêts dus", min_value=0.0, step=100.0)
            
            with col2:
                commissions = st.number_input("Commissions", min_value=0.0, step=100.0)
                penalites = st.number_input("Pénalités", min_value=0.0, step=100.0)
                statut = st.selectbox("Statut", STATUTS_ECHEANCE)
            
            col3, col4 = st.columns(2)
            with col3:
                date_paiement = st.date_input("Date de paiement", value=None)
            with col4:
                montant_paye = st.number_input("Montant payé", min_value=0.0, step=1000.0)
            
            submitted = st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True)
            
            if submitted:
                data = {
                    'id_dette': dettes_dict[dette],
                    'date_echeance': date_echeance.isoformat(),
                    'principal_du': principal,
                    'interets_dus': interets,
                    'commissions': commissions,
                    'penalites': penalites,
                    'statut': statut,
                    'date_paiement': date_paiement.isoformat() if date_paiement else None,
                    'montant_paye': montant_paye
                }
                
                result = insert_echeance(data)
                if result > 0:
                    log_action("ECHEANCES_SERVICE", result, "INSERT",
                              new_values=data, user_id=get_current_user_id())
                    st.success(f"✅ Échéance créée avec l'ID {result}")
                    st.rerun()
                else:
                    st.error("❌ Erreur lors de la création")
