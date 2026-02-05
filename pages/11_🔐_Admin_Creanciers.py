"""
🔐 Admin : Gestion des Créanciers
"""
import streamlit as st
import pandas as pd

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import (
    get_all_creanciers, get_creancier, insert_creancier, 
    update_creancier, delete_creancier, log_action
)
from components.auth import require_admin, show_auth_status, get_current_user_id
from config.settings import CATEGORIES_CREANCIERS, CLUBS_CREANCIERS

st.set_page_config(page_title="Admin - Créanciers", page_icon="🔐", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

st.title("🔐 Administration - Créanciers")

# Tabs
tab1, tab2, tab3 = st.tabs(["📋 Liste", "➕ Ajouter", "✏️ Modifier"])

with tab1:
    st.subheader("📋 Créanciers existants")
    
    creanciers = get_all_creanciers()
    
    if creanciers:
        df = pd.DataFrame(creanciers)
        
        df_display = df.rename(columns={
            'id_creancier': 'ID',
            'nom': 'Nom',
            'categorie': 'Catégorie',
            'pays': 'Pays',
            'club': 'Club'
        })
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Stats par catégorie
        st.markdown("---")
        st.markdown("#### 📊 Répartition par catégorie")
        
        cols = st.columns(len(CATEGORIES_CREANCIERS))
        for i, cat in enumerate(CATEGORIES_CREANCIERS):
            count = len([c for c in creanciers if c.get('categorie') == cat])
            with cols[i]:
                st.metric(cat, count)
        
        # Suppression
        st.markdown("---")
        col1, col2 = st.columns([2, 1])
        
        with col1:
            creancier_ids = [str(c['id_creancier']) for c in creanciers]
            creancier_to_delete = st.selectbox("ID à supprimer", [""] + creancier_ids, key="del_cre")
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if creancier_to_delete and st.button("🗑️ Supprimer", type="secondary"):
                if delete_creancier(int(creancier_to_delete)):
                    log_action("CREANCIERS", int(creancier_to_delete), "DELETE",
                              user_id=get_current_user_id())
                    st.success("✅ Créancier supprimé")
                    st.rerun()
                else:
                    st.error("❌ Erreur (le créancier a peut-être des dettes liées)")
    else:
        st.info("📭 Aucun créancier enregistré")

with tab2:
    st.subheader("➕ Nouveau créancier")
    
    with st.form("add_creancier_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            nom = st.text_input("Nom du créancier *")
            categorie = st.selectbox("Catégorie *", CATEGORIES_CREANCIERS)
        
        with col2:
            pays = st.text_input("Pays (pour bilatéral)")
            club = st.selectbox("Club", [""] + CLUBS_CREANCIERS)
        
        submitted = st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True)
        
        if submitted:
            if nom and categorie:
                result = insert_creancier(nom, categorie, pays or None, club or None)
                if result > 0:
                    log_action("CREANCIERS", result, "INSERT",
                              new_values={'nom': nom, 'categorie': categorie, 'pays': pays, 'club': club},
                              user_id=get_current_user_id())
                    st.success(f"✅ Créancier créé avec l'ID {result}")
                    st.rerun()
                else:
                    st.error("❌ Erreur lors de la création")
            else:
                st.warning("⚠️ Veuillez remplir les champs obligatoires")

with tab3:
    st.subheader("✏️ Modifier un créancier")
    
    creanciers = get_all_creanciers()
    if creanciers:
        creancier_options = {f"{c['id_creancier']} - {c['nom']}": c['id_creancier'] for c in creanciers}
        
        selected = st.selectbox("Sélectionner un créancier", list(creancier_options.keys()))
        
        if selected:
            creancier_id = creancier_options[selected]
            creancier = get_creancier(creancier_id)
            
            if creancier:
                with st.form("edit_creancier_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        nom = st.text_input("Nom *", value=creancier['nom'])
                        cat_idx = CATEGORIES_CREANCIERS.index(creancier['categorie']) if creancier['categorie'] in CATEGORIES_CREANCIERS else 0
                        categorie = st.selectbox("Catégorie *", CATEGORIES_CREANCIERS, index=cat_idx)
                    
                    with col2:
                        pays = st.text_input("Pays", value=creancier.get('pays', '') or '')
                        club_opts = [""] + CLUBS_CREANCIERS
                        club_idx = club_opts.index(creancier.get('club', '') or '') if creancier.get('club') in club_opts else 0
                        club = st.selectbox("Club", club_opts, index=club_idx)
                    
                    submitted = st.form_submit_button("💾 Sauvegarder", type="primary", use_container_width=True)
                    
                    if submitted:
                        if update_creancier(creancier_id, nom, categorie, pays or None, club or None):
                            log_action("CREANCIERS", creancier_id, "UPDATE",
                                      old_values=dict(creancier),
                                      new_values={'nom': nom, 'categorie': categorie, 'pays': pays, 'club': club},
                                      user_id=get_current_user_id())
                            st.success("✅ Créancier mis à jour")
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de la mise à jour")
    else:
        st.info("📭 Aucun créancier à modifier")
