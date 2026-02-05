"""
🔐 Admin : Gestion des Devises
"""
import streamlit as st
import pandas as pd

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import (
    get_all_devises, get_devise, insert_devise, 
    update_devise, delete_devise, log_action
)
from components.auth import require_admin, show_auth_status, get_current_user_id

st.set_page_config(page_title="Admin - Devises", page_icon="🔐", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

st.title("🔐 Administration - Devises")

# Tabs
tab1, tab2, tab3 = st.tabs(["📋 Liste", "➕ Ajouter", "✏️ Modifier"])

with tab1:
    st.subheader("📋 Devises existantes")
    
    devises = get_all_devises()
    
    if devises:
        df = pd.DataFrame(devises)
        
        df_display = df.rename(columns={
            'code_devise': 'Code',
            'nom': 'Nom',
            'taux_xaf': 'Taux vs XAF',
            'date_maj_taux': 'Dernière MAJ'
        })
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Suppression
        st.markdown("---")
        col1, col2 = st.columns([2, 1])
        
        with col1:
            devise_codes = [d['code_devise'] for d in devises]
            devise_to_delete = st.selectbox("Code à supprimer", [""] + devise_codes, key="del_dev")
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if devise_to_delete and st.button("🗑️ Supprimer", type="secondary"):
                if delete_devise(devise_to_delete):
                    log_action("DEVISES", 0, "DELETE",
                              old_values={'code_devise': devise_to_delete},
                              user_id=get_current_user_id())
                    st.success("✅ Devise supprimée")
                    st.rerun()
                else:
                    st.error("❌ Erreur (la devise est peut-être utilisée)")
    else:
        st.info("📭 Aucune devise enregistrée")

with tab2:
    st.subheader("➕ Nouvelle devise")
    
    with st.form("add_devise_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            code = st.text_input("Code devise * (ex: EUR, USD)", max_chars=3)
            nom = st.text_input("Nom complet *")
        
        with col2:
            taux = st.number_input("Taux vs XAF", min_value=0.0, step=0.001, format="%.3f")
        
        submitted = st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True)
        
        if submitted:
            if code and nom:
                code = code.upper()
                if insert_devise(code, nom, taux if taux > 0 else None):
                    log_action("DEVISES", 0, "INSERT",
                              new_values={'code_devise': code, 'nom': nom, 'taux_xaf': taux},
                              user_id=get_current_user_id())
                    st.success(f"✅ Devise {code} créée")
                    st.rerun()
                else:
                    st.error("❌ Erreur (le code existe peut-être déjà)")
            else:
                st.warning("⚠️ Veuillez remplir les champs obligatoires")

with tab3:
    st.subheader("✏️ Modifier une devise")
    
    devises = get_all_devises()
    if devises:
        devise_codes = [d['code_devise'] for d in devises]
        
        selected = st.selectbox("Sélectionner une devise", devise_codes)
        
        if selected:
            devise = get_devise(selected)
            
            if devise:
                with st.form("edit_devise_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.text_input("Code", value=devise['code_devise'], disabled=True)
                        nom = st.text_input("Nom *", value=devise['nom'])
                    
                    with col2:
                        taux = st.number_input("Taux vs XAF", 
                                              value=float(devise.get('taux_xaf') or 0),
                                              min_value=0.0, step=0.001, format="%.3f")
                    
                    submitted = st.form_submit_button("💾 Sauvegarder", type="primary", use_container_width=True)
                    
                    if submitted:
                        if update_devise(selected, nom, taux if taux > 0 else None):
                            log_action("DEVISES", 0, "UPDATE",
                                      old_values=dict(devise),
                                      new_values={'code_devise': selected, 'nom': nom, 'taux_xaf': taux},
                                      user_id=get_current_user_id())
                            st.success("✅ Devise mise à jour")
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de la mise à jour")
    else:
        st.info("📭 Aucune devise à modifier")
