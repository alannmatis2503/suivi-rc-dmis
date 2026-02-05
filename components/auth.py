"""
Module d'authentification
"""
import bcrypt
import streamlit as st
from typing import Optional, Dict

from models.queries import get_user_by_login, insert_user, update_user
from config.settings import ROLE_SUPERADMIN, ROLE_ADMIN


def hash_password(password: str) -> str:
    """Hash un mot de passe avec bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Vérifie un mot de passe contre son hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception:
        return False


def init_session_state():
    """Initialise les variables de session pour l'authentification"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'role' not in st.session_state:
        st.session_state.role = None


def login(login_name: str, password: str) -> bool:
    """Tente de connecter un utilisateur"""
    user = get_user_by_login(login_name)
    if user and verify_password(password, user['password_hash']):
        st.session_state.authenticated = True
        st.session_state.user = user
        st.session_state.role = user['role']
        return True
    return False


def logout():
    """Déconnecte l'utilisateur"""
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.role = None


def is_authenticated() -> bool:
    """Vérifie si l'utilisateur est authentifié"""
    return st.session_state.get('authenticated', False)


def is_admin() -> bool:
    """Vérifie si l'utilisateur est admin ou superadmin"""
    role = st.session_state.get('role')
    return role in [ROLE_ADMIN, ROLE_SUPERADMIN]


def is_superadmin() -> bool:
    """Vérifie si l'utilisateur est superadmin"""
    return st.session_state.get('role') == ROLE_SUPERADMIN


def get_current_user() -> Optional[Dict]:
    """Retourne l'utilisateur courant"""
    return st.session_state.get('user')


def get_current_user_id() -> Optional[int]:
    """Retourne l'ID de l'utilisateur courant"""
    user = get_current_user()
    return user['id'] if user else None


def require_auth():
    """Décorateur/fonction pour exiger l'authentification"""
    if not is_authenticated():
        st.warning("🔐 Veuillez vous connecter pour accéder à cette page.")
        show_login_form()
        st.stop()


def require_admin():
    """Exige que l'utilisateur soit admin"""
    require_auth()
    if not is_admin():
        st.error("⛔ Accès réservé aux administrateurs.")
        st.stop()


def require_superadmin():
    """Exige que l'utilisateur soit superadmin"""
    require_auth()
    if not is_superadmin():
        st.error("⛔ Accès réservé au super administrateur.")
        st.stop()


def show_login_form():
    """Affiche le formulaire de connexion"""
    st.markdown("### 🔐 Connexion Administration")
    
    with st.form("login_form"):
        login_input = st.text_input("Identifiant", key="login_input")
        password_input = st.text_input("Mot de passe", type="password", key="password_input")
        submit = st.form_submit_button("Se connecter", use_container_width=True)
        
        if submit:
            if login_input and password_input:
                if login(login_input, password_input):
                    st.success("✅ Connexion réussie !")
                    st.rerun()
                else:
                    st.error("❌ Identifiants incorrects")
            else:
                st.warning("Veuillez remplir tous les champs")


def show_auth_status():
    """Affiche le statut d'authentification dans la sidebar"""
    if is_authenticated():
        user = get_current_user()
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"👤 **{user['login']}**")
        st.sidebar.markdown(f"🏷️ Rôle : `{user['role']}`")
        if st.sidebar.button("🚪 Déconnexion", use_container_width=True):
            logout()
            st.rerun()
    else:
        st.sidebar.markdown("---")
        st.sidebar.markdown("👤 *Non connecté*")
        st.sidebar.markdown("*Accès en lecture seule*")


def create_superadmin_if_not_exists():
    """Crée le superadmin par défaut s'il n'existe pas"""
    user = get_user_by_login("alann")
    if not user:
        password_hash = hash_password("alann")
        insert_user("alann", password_hash, ROLE_SUPERADMIN)
        return True
    return False
