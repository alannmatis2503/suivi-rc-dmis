"""
📊 Suivi Dette Publique
Application principale Streamlit
"""
import streamlit as st
import sys
import os

# Ajouter le chemin racine au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import APP_TITLE, APP_ICON, APP_LAYOUT
from components.auth import init_session_state, show_auth_status, create_superadmin_if_not_exists
from models.database import init_database

# Configuration de la page
st.set_page_config(
    page_title="Suivi Dette Publique",
    page_icon=APP_ICON,
    layout=APP_LAYOUT,
    initial_sidebar_state="expanded"
)

# Initialisation
init_session_state()

# Initialiser la base de données au démarrage
@st.cache_resource
def setup_database():
    init_database()
    create_superadmin_if_not_exists()
    return True

setup_database()

# Sidebar - Titre et auth
st.sidebar.title(APP_TITLE)
st.sidebar.markdown("---")

# Afficher le statut d'authentification
show_auth_status()

# Page d'accueil
st.title("📊 Tableau de Bord - Suivi de la Dette Publique")

st.markdown("""
Bienvenue sur le système de suivi de la dette publique. 

Cette application permet de :
- 📈 **Suivre le service de la dette** (prévisionnel et effectif)
- ⚠️ **Monitorer les arriérés** en cours
- 💰 **Planifier les tirages** escomptés
- ⚖️ **Calculer la balance nette** des flux
- 🔄 **Gérer les restructurations** de dette

---

### 📌 Navigation

Utilisez le menu latéral pour accéder aux différents modules :

**📊 Dashboard (Consultation publique)**
1. **Service Prévisionnel** - Échéances à venir sur 30 jours
2. **Service Effectif** - Comparaison payé vs prévu
3. **Arriérés** - Montants en retard par aging
4. **Tirages Escomptés** - Décaissements attendus
5. **Balance Nette** - Flux entrants vs sortants
6. **Restructuration** - Opérations de gestion active

**🔐 Administration (Authentification requise)**
- Gestion des instruments de dette
- Gestion des échéances et paiements
- Gestion des créanciers et devises
- Gestion des utilisateurs
- Import de données
- Audit trail

---
""")

# Métriques rapides
st.subheader("📊 Aperçu rapide")

from models.queries import get_all_dettes, get_echeances_en_retard, get_all_arrieres
from datetime import datetime, timedelta

col1, col2, col3, col4 = st.columns(4)

try:
    dettes = get_all_dettes()
    arrieres = get_all_arrieres()
    echeances_retard = get_echeances_en_retard()
    
    with col1:
        st.metric(
            label="📋 Instruments de dette",
            value=len(dettes)
        )
    
    with col2:
        total_dette = sum(d.get('montant_contracte', 0) or 0 for d in dettes)
        st.metric(
            label="💰 Encours total",
            value=f"{total_dette:,.0f}".replace(",", " ")
        )
    
    with col3:
        st.metric(
            label="⚠️ Arriérés en cours",
            value=len(arrieres)
        )
    
    with col4:
        st.metric(
            label="🔴 Échéances en retard",
            value=len(echeances_retard)
        )
except Exception as e:
    st.info("📊 Les métriques seront disponibles une fois les données chargées.")

st.markdown("---")

# Informations de version
st.markdown("""
<div style="text-align: center; color: gray; font-size: 0.8em;">
    Suivi Dette Publique v1.0 | © 2026
</div>
""", unsafe_allow_html=True)
