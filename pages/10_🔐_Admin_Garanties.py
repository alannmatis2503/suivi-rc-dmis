"""
🔐 Admin : Gestion des Garanties et Rétrocessions
"""
import streamlit as st
import pandas as pd

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import (
    get_all_garanties, insert_garantie, get_all_dettes, 
    get_all_devises, log_action
)
from components.auth import require_admin, show_auth_status, get_current_user_id
from config.settings import STATUTS_GARANTIE

st.set_page_config(page_title="Admin - Garanties", page_icon="🔐", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

st.title("🔐 Administration - Garanties et Rétrocessions")

# Récupérer les références
dettes = get_all_dettes()
devises = get_all_devises()

dettes_dict = {f"{d['id_dette']} - {d.get('numero_accord', 'N/A')}": d['id_dette'] for d in dettes}
devises_list = [d['code_devise'] for d in devises]

# Tabs
tab1, tab2 = st.tabs(["📋 Liste", "➕ Ajouter"])

with tab1:
    st.subheader("📋 Garanties existantes")
    
    garanties = get_all_garanties()
    
    if garanties:
        df = pd.DataFrame(garanties)
        
        colonnes = ['id_garantie', 'entite_beneficiaire', 'montant_garanti', 
                    'code_devise', 'taux_garantie', 'statut_garantie', 'date_appel']
        colonnes_disponibles = [c for c in colonnes if c in df.columns]
        
        df_display = df[colonnes_disponibles].copy()
        df_display = df_display.rename(columns={
            'id_garantie': 'ID',
            'entite_beneficiaire': 'Bénéficiaire',
            'montant_garanti': 'Montant',
            'code_devise': 'Devise',
            'taux_garantie': 'Taux (%)',
            'statut_garantie': 'Statut',
            'date_appel': 'Date appel'
        })
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Stats par statut
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        actives = len([g for g in garanties if g.get('statut_garantie') == 'Active'])
        appelees = len([g for g in garanties if g.get('statut_garantie') == 'Appelée'])
        expirees = len([g for g in garanties if g.get('statut_garantie') == 'Expirée'])
        
        with col1:
            st.metric("🟢 Actives", actives)
        with col2:
            st.metric("🔴 Appelées", appelees)
        with col3:
            st.metric("⚪ Expirées", expirees)
    else:
        st.info("📭 Aucune garantie enregistrée")

with tab2:
    st.subheader("➕ Nouvelle garantie")
    
    with st.form("add_garantie_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            entite = st.text_input("Entité bénéficiaire *")
            montant = st.number_input("Montant garanti *", min_value=0.0, step=1000.0)
            devise = st.selectbox("Devise *", devises_list if devises_list else ["XAF"])
            taux = st.number_input("Taux de garantie (%)", min_value=0.0, max_value=100.0, value=100.0)
        
        with col2:
            dette_origine = st.selectbox("Dette d'origine (optionnel)", 
                                        ["Aucune"] + list(dettes_dict.keys()))
            statut = st.selectbox("Statut", STATUTS_GARANTIE)
            conditions = st.text_area("Conditions de déclenchement")
        
        submitted = st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True)
        
        if submitted:
            if entite and montant > 0:
                data = {
                    'id_dette_origine': dettes_dict.get(dette_origine) if dette_origine != "Aucune" else None,
                    'entite_beneficiaire': entite,
                    'montant_garanti': montant,
                    'code_devise': devise,
                    'taux_garantie': taux,
                    'conditions_declenchement': conditions or None,
                    'statut_garantie': statut
                }
                
                result = insert_garantie(data)
                if result > 0:
                    log_action("GARANTIES_RETROCESSIONS", result, "INSERT",
                              new_values=data, user_id=get_current_user_id())
                    st.success(f"✅ Garantie créée avec l'ID {result}")
                    st.rerun()
                else:
                    st.error("❌ Erreur lors de la création")
            else:
                st.warning("⚠️ Veuillez remplir les champs obligatoires")
