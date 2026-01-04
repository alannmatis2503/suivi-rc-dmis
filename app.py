"""
Application principale Streamlit - DMIS CEMAC
Système de Gestion de la Dette Publique
"""
import streamlit as st
from pathlib import Path
import sys

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent))

import config
from src.utils.auth import init_authenticator, check_authentication
from src.utils.i18n import init_i18n, get_text
from src.models.database import Database, init_database

# Configuration de la page
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialiser la base de données si elle n'existe pas
if not config.DATABASE_PATH.exists():
    with st.spinner("Initialisation de la base de données..."):
        init_database()

# Initialiser l'internationalisation
if 'language' not in st.session_state:
    st.session_state.language = config.DEFAULT_LANGUAGE

i18n = init_i18n(st.session_state.language)

# Initialiser l'authentification
authenticator = init_authenticator()

def main():
    """Fonction principale de l'application"""
    
    # Sélecteur de langue dans la sidebar
    with st.sidebar:
        st.title(config.APP_ICON + " DMIS CEMAC")
        
        languages = {
            "fr": "🇫🇷 Français",
            "en": "🇬🇧 English", 
            "es": "🇪🇸 Español"
        }
        
        selected_lang = st.selectbox(
            "Langue / Language",
            options=list(languages.keys()),
            format_func=lambda x: languages[x],
            index=list(languages.keys()).index(st.session_state.language)
        )
        
        if selected_lang != st.session_state.language:
            st.session_state.language = selected_lang
            st.rerun()
    
    # Authentification
    try:
        authenticator.login()
    except Exception as e:
        st.error(f"Erreur d'authentification: {e}")
    
    if st.session_state.get("authentication_status") == False:
        st.error(get_text(i18n, "error_login"))
        st.info(get_text(i18n, "default_credentials"))
    
    elif st.session_state.get("authentication_status") == None:
        st.warning(get_text(i18n, "enter_credentials"))
        st.info(get_text(i18n, "default_credentials"))
    
    elif st.session_state.get("authentication_status"):
        # Utilisateur authentifié
        name = st.session_state.get("name")
        username = st.session_state.get("username")
        
        with st.sidebar:
            st.success(f"Bienvenue {name}!")
            authenticator.logout()
            
            st.markdown("---")
            
            # Menu de navigation
            menu_options = {
                "dashboard": "📊 " + get_text(i18n, "menu_dashboard"),
                "loans": "💰 " + get_text(i18n, "menu_loans"),
                "creditors": "🏦 Créanciers",
                "schedule": "📅 " + get_text(i18n, "menu_schedule"),
                "analytics": "📈 " + get_text(i18n, "menu_analytics"),
                "import_pdf": "📄 " + get_text(i18n, "menu_import"),
                "import_data": "📥 Import Excel/CSV",
                "admin": "⚙️ " + get_text(i18n, "menu_admin")
            }
            
            page = st.radio(
                get_text(i18n, "navigation"),
                options=list(menu_options.keys()),
                format_func=lambda x: menu_options[x]
            )
        
        # Afficher la page sélectionnée
        display_page(page, username)


def display_page(page: str, username: str):
    """Afficher la page sélectionnée"""
    
    if page == "dashboard":
        show_dashboard()
    elif page == "loans":
        show_loans()
    elif page == "creditors":
        show_creditors()
    elif page == "schedule":
        show_schedule()
    elif page == "analytics":
        show_analytics()
    elif page == "import_pdf":
        show_import_pdf()
    elif page == "import_data":
        show_import_data()
    elif page == "admin":
        show_admin()


def show_dashboard():
    """Page du tableau de bord"""
    st.title("📊 Tableau de bord")
    
    st.info("🚧 Tableau de bord en cours de développement...")
    
    # Quelques statistiques de base
    with Database() as db:
        # Nombre de pays
        countries_count = db.fetchone("SELECT COUNT(*) as count FROM countries")
        # Nombre de prêts
        loans_count = db.fetchone("SELECT COUNT(*) as count FROM loans")
        # Montant total des prêts
        total_amount = db.fetchone("SELECT SUM(principal_amount) as total FROM loans")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Pays suivis",
            countries_count['count'] if countries_count else 0
        )
    
    with col2:
        st.metric(
            "Prêts enregistrés",
            loans_count['count'] if loans_count else 0
        )
    
    with col3:
        st.metric(
            "Encours total",
            f"{total_amount['total']:,.0f}" if total_amount and total_amount['total'] else "0"
        )


def show_loans():
    """Page de gestion des prêts"""
    from src.views.loans_view import show_loans_view
    show_loans_view()


def show_creditors():
    """Page de gestion des créanciers"""
    from src.views.creditors_view import show_creditors_view
    show_creditors_view()


def show_schedule():
    """Page des échéanciers"""
    st.title("📅 Échéanciers de paiement")
    st.info("🚧 Module en cours de développement...")


def show_analytics():
    """Page des analyses"""
    from src.views.analytics_view import show_analytics_view
    show_analytics_view()


def show_import_pdf():
    """Page d'import de données depuis PDF"""
    from src.views.pdf_import_view import show_pdf_import_view
    show_pdf_import_view()


def show_import_data():
    """Page d'import de données depuis Excel/CSV/TXT"""
    from src.views.import_view import show_import_view
    show_import_view()


def show_admin():
    """Page d'administration"""
    st.title("⚙️ Administration")
    st.info("🚧 Module en cours de développement...")


if __name__ == "__main__":
    main()
