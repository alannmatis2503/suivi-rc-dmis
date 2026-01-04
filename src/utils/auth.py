"""
Module d'authentification pour l'application
"""
import streamlit as st
import streamlit_authenticator as stauth
import yaml
from pathlib import Path
from typing import Optional
import config

def init_authenticator():
    """Initialiser l'authentificateur avec les utilisateurs"""
    
    # Créer le fichier users.yaml s'il n'existe pas
    if not config.USERS_CONFIG.exists():
        create_default_users()
    
    # Charger la configuration des utilisateurs
    with open(config.USERS_CONFIG, 'r', encoding='utf-8') as file:
        user_config = yaml.safe_load(file)
    
    authenticator = stauth.Authenticate(
        user_config['credentials'],
        user_config['cookie']['name'],
        user_config['cookie']['key'],
        user_config['cookie']['expiry_days']
    )
    
    return authenticator


def create_default_users():
    """Créer les utilisateurs par défaut"""
    
    # Hasher les mots de passe (nouvelle API)
    import bcrypt
    
    def hash_password(password: str) -> str:
        """Hash un mot de passe avec bcrypt"""
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    
    users_config = {
        'credentials': {
            'usernames': {
                'admin': {
                    'name': 'Administrateur',
                    'password': hash_password('admin123'),
                    'role': 'admin'
                },
                'user': {
                    'name': 'Utilisateur',
                    'password': hash_password('user123'),
                    'role': 'saisie'
                }
            }
        },
        'cookie': {
            'name': 'dmis_auth_cookie',
            'key': 'dmis_secret_key_2026',
            'expiry_days': 30
        },
        'preauthorized': {
            'emails': []
        }
    }
    
    with open(config.USERS_CONFIG, 'w', encoding='utf-8') as file:
        yaml.dump(users_config, file, default_flow_style=False, allow_unicode=True)
    
    print(f"✓ Fichier utilisateurs créé: {config.USERS_CONFIG}")


def check_authentication(authenticator) -> bool:
    """Vérifier si l'utilisateur est authentifié"""
    if 'authentication_status' not in st.session_state:
        return False
    return st.session_state.authentication_status == True


def get_current_user() -> Optional[str]:
    """Obtenir le nom d'utilisateur actuel"""
    if 'username' in st.session_state:
        return st.session_state.username
    return None


def get_user_role(username: str) -> Optional[str]:
    """Obtenir le rôle d'un utilisateur"""
    if not config.USERS_CONFIG.exists():
        return None
    
    with open(config.USERS_CONFIG, 'r', encoding='utf-8') as file:
        user_config = yaml.safe_load(file)
    
    if username in user_config['credentials']['usernames']:
        return user_config['credentials']['usernames'][username].get('role')
    
    return None


def has_permission(username: str, required_role: str) -> bool:
    """Vérifier si un utilisateur a les permissions nécessaires"""
    user_role = get_user_role(username)
    
    # Hiérarchie des rôles
    role_hierarchy = {
        'admin': 4,
        'verification': 3,
        'saisie': 2,
        'lecture': 1
    }
    
    user_level = role_hierarchy.get(user_role, 0)
    required_level = role_hierarchy.get(required_role, 0)
    
    return user_level >= required_level


def create_user(username: str, password: str, name: str, role: str = 'saisie'):
    """Créer un nouvel utilisateur"""
    import bcrypt
    
    if not config.USERS_CONFIG.exists():
        create_default_users()
    
    # Charger la configuration actuelle
    with open(config.USERS_CONFIG, 'r', encoding='utf-8') as file:
        user_config = yaml.safe_load(file)
    
    # Vérifier si l'utilisateur existe déjà
    if username in user_config['credentials']['usernames']:
        raise ValueError(f"L'utilisateur {username} existe déjà")
    
    # Hasher le mot de passe
    hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    
    # Ajouter le nouvel utilisateur
    user_config['credentials']['usernames'][username] = {
        'name': name,
        'password': hashed_password,
        'role': role
    }
    
    # Sauvegarder
    with open(config.USERS_CONFIG, 'w', encoding='utf-8') as file:
        yaml.dump(user_config, file, default_flow_style=False, allow_unicode=True)
    
    print(f"✓ Utilisateur créé: {username} ({role})")


if __name__ == "__main__":
    """Script pour créer des utilisateurs"""
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "init":
            create_default_users()
        elif sys.argv[1] == "create" and len(sys.argv) == 6:
            username, password, name, role = sys.argv[2:6]
            create_user(username, password, name, role)
        else:
            print("Usage:")
            print("  python auth.py init")
            print("  python auth.py create <username> <password> <name> <role>")
    else:
        create_default_users()
