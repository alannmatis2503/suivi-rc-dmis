"""
👤 Admin : Gestion des Utilisateurs
Réservé au superadmin
"""
import streamlit as st
import pandas as pd

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_all_users, insert_user, update_user, delete_user, log_action
from components.auth import (
    require_superadmin, show_auth_status, get_current_user_id,
    hash_password, is_superadmin
)
from config.settings import ROLE_ADMIN, ROLE_SUPERADMIN

st.set_page_config(page_title="Admin - Utilisateurs", page_icon="👤", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification superadmin
require_superadmin()

st.title("👤 Administration - Utilisateurs")
st.markdown("*Réservé au super administrateur*")

# Tabs
tab1, tab2, tab3 = st.tabs(["📋 Liste", "➕ Ajouter", "✏️ Modifier"])

with tab1:
    st.subheader("📋 Utilisateurs existants")
    
    users = get_all_users()
    
    if users:
        df = pd.DataFrame(users)
        
        df_display = df.rename(columns={
            'id': 'ID',
            'login': 'Login',
            'role': 'Rôle',
            'created_at': 'Créé le',
            'updated_at': 'Modifié le'
        })
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Stats
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            admins = len([u for u in users if u.get('role') == ROLE_ADMIN])
            st.metric("🔐 Admins", admins)
        
        with col2:
            superadmins = len([u for u in users if u.get('role') == ROLE_SUPERADMIN])
            st.metric("👑 Super Admins", superadmins)
        
        # Suppression
        st.markdown("---")
        st.markdown("#### 🗑️ Supprimer un utilisateur")
        
        # Ne pas permettre de supprimer le superadmin actuel
        deletable_users = [u for u in users if u['id'] != get_current_user_id()]
        user_options = {f"{u['id']} - {u['login']} ({u['role']})": u['id'] for u in deletable_users}
        
        if user_options:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                user_to_delete = st.selectbox("Utilisateur à supprimer", 
                                              [""] + list(user_options.keys()), 
                                              key="del_user")
            
            with col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if user_to_delete and st.button("🗑️ Supprimer", type="secondary"):
                    user_id = user_options[user_to_delete]
                    if delete_user(user_id):
                        log_action("USERS", user_id, "DELETE",
                                  user_id=get_current_user_id())
                        st.success("✅ Utilisateur supprimé")
                        st.rerun()
                    else:
                        st.error("❌ Erreur lors de la suppression")
        else:
            st.info("Aucun utilisateur supprimable (vous êtes le seul)")
    else:
        st.info("📭 Aucun utilisateur enregistré")

with tab2:
    st.subheader("➕ Nouvel utilisateur")
    
    with st.form("add_user_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            login = st.text_input("Login *")
            password = st.text_input("Mot de passe *", type="password")
        
        with col2:
            password_confirm = st.text_input("Confirmer le mot de passe *", type="password")
            role = st.selectbox("Rôle *", [ROLE_ADMIN, ROLE_SUPERADMIN])
        
        submitted = st.form_submit_button("💾 Créer l'utilisateur", type="primary", use_container_width=True)
        
        if submitted:
            if login and password and password_confirm:
                if password != password_confirm:
                    st.error("❌ Les mots de passe ne correspondent pas")
                elif len(password) < 4:
                    st.warning("⚠️ Le mot de passe doit faire au moins 4 caractères")
                else:
                    password_hash = hash_password(password)
                    result = insert_user(login, password_hash, role)
                    if result > 0:
                        log_action("USERS", result, "INSERT",
                                  new_values={'login': login, 'role': role},
                                  user_id=get_current_user_id())
                        st.success(f"✅ Utilisateur '{login}' créé avec l'ID {result}")
                        st.rerun()
                    else:
                        st.error("❌ Erreur (le login existe peut-être déjà)")
            else:
                st.warning("⚠️ Veuillez remplir tous les champs")

with tab3:
    st.subheader("✏️ Modifier un utilisateur")
    
    users = get_all_users()
    if users:
        user_options = {f"{u['id']} - {u['login']}": u['id'] for u in users}
        
        selected = st.selectbox("Sélectionner un utilisateur", list(user_options.keys()))
        
        if selected:
            user_id = user_options[selected]
            user = next((u for u in users if u['id'] == user_id), None)
            
            if user:
                with st.form("edit_user_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        new_login = st.text_input("Nouveau login", value=user['login'])
                        new_password = st.text_input("Nouveau mot de passe (laisser vide pour ne pas changer)", 
                                                     type="password")
                    
                    with col2:
                        roles = [ROLE_ADMIN, ROLE_SUPERADMIN]
                        role_idx = roles.index(user['role']) if user['role'] in roles else 0
                        new_role = st.selectbox("Rôle", roles, index=role_idx)
                    
                    submitted = st.form_submit_button("💾 Sauvegarder", type="primary", use_container_width=True)
                    
                    if submitted:
                        password_hash = hash_password(new_password) if new_password else None
                        
                        if update_user(user_id, 
                                       login=new_login if new_login != user['login'] else None,
                                       password_hash=password_hash,
                                       role=new_role if new_role != user['role'] else None):
                            log_action("USERS", user_id, "UPDATE",
                                      old_values={'login': user['login'], 'role': user['role']},
                                      new_values={'login': new_login, 'role': new_role},
                                      user_id=get_current_user_id())
                            st.success("✅ Utilisateur mis à jour")
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de la mise à jour")
    else:
        st.info("📭 Aucun utilisateur à modifier")
