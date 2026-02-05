"""
Composants de filtrage réutilisables
"""
import streamlit as st
from datetime import datetime, timedelta
from typing import List, Tuple, Optional

from models.queries import get_all_devises, get_all_creanciers
from config.settings import CATEGORIES_CREANCIERS, STATUTS_ECHEANCE


def date_range_filter(key_prefix: str = "", default_days: int = 30) -> Tuple[str, str]:
    """Filtre de plage de dates"""
    col1, col2 = st.columns(2)
    
    with col1:
        date_debut = st.date_input(
            "Date début",
            value=datetime.now().date(),
            key=f"{key_prefix}_date_debut"
        )
    
    with col2:
        date_fin = st.date_input(
            "Date fin",
            value=datetime.now().date() + timedelta(days=default_days),
            key=f"{key_prefix}_date_fin"
        )
    
    return date_debut.isoformat(), date_fin.isoformat()


def devise_filter(key: str = "devise_filter", multi: bool = False, 
                  label: str = "Devise") -> Optional[str | List[str]]:
    """Filtre par devise"""
    devises = get_all_devises()
    options = ["Toutes"] + [d['code_devise'] for d in devises]
    
    if multi:
        selected = st.multiselect(label, options[1:], key=key)
        return selected if selected else None
    else:
        selected = st.selectbox(label, options, key=key)
        return selected if selected != "Toutes" else None


def creancier_filter(key: str = "creancier_filter", 
                     label: str = "Créancier") -> Optional[int]:
    """Filtre par créancier"""
    creanciers = get_all_creanciers()
    options = {"Tous": None}
    options.update({c['nom']: c['id_creancier'] for c in creanciers})
    
    selected = st.selectbox(label, list(options.keys()), key=key)
    return options[selected]


def categorie_filter(key: str = "categorie_filter",
                     label: str = "Catégorie") -> Optional[str]:
    """Filtre par catégorie de créancier"""
    options = ["Toutes"] + CATEGORIES_CREANCIERS
    selected = st.selectbox(label, options, key=key)
    return selected if selected != "Toutes" else None


def statut_echeance_filter(key: str = "statut_filter",
                           label: str = "Statut") -> Optional[str]:
    """Filtre par statut d'échéance"""
    options = ["Tous"] + STATUTS_ECHEANCE
    selected = st.selectbox(label, options, key=key)
    return selected if selected != "Tous" else None


def period_filter(key: str = "period_filter") -> Tuple[int, int]:
    """Filtre par mois/année"""
    col1, col2 = st.columns(2)
    
    current_year = datetime.now().year
    current_month = datetime.now().month
    
    with col1:
        annee = st.selectbox(
            "Année",
            options=list(range(current_year - 5, current_year + 2)),
            index=5,  # current year
            key=f"{key}_annee"
        )
    
    with col2:
        mois = st.selectbox(
            "Mois",
            options=list(range(1, 13)),
            index=current_month - 1,
            format_func=lambda x: [
                "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
                "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
            ][x-1],
            key=f"{key}_mois"
        )
    
    return annee, mois


def sidebar_filters() -> dict:
    """Affiche les filtres communs dans la sidebar et retourne les valeurs"""
    st.sidebar.markdown("### 🔍 Filtres")
    
    filters = {}
    
    # Filtre de période
    with st.sidebar.expander("📅 Période", expanded=True):
        date_debut, date_fin = date_range_filter("sidebar")
        filters['date_debut'] = date_debut
        filters['date_fin'] = date_fin
    
    # Filtre devise
    with st.sidebar.expander("💰 Devise", expanded=False):
        filters['devise'] = devise_filter("sidebar_devise")
    
    # Filtre catégorie
    with st.sidebar.expander("🏛️ Catégorie", expanded=False):
        filters['categorie'] = categorie_filter("sidebar_categorie")
    
    return filters


def apply_filters(data: List[dict], filters: dict) -> List[dict]:
    """Applique les filtres sur une liste de données"""
    result = data
    
    # Filtre par devise
    if filters.get('devise'):
        result = [d for d in result if d.get('code_devise') == filters['devise']]
    
    # Filtre par catégorie
    if filters.get('categorie'):
        result = [d for d in result if d.get('categorie') == filters['categorie']]
    
    # Filtre par date (si les données ont un champ date)
    if filters.get('date_debut') and filters.get('date_fin'):
        date_debut = filters['date_debut']
        date_fin = filters['date_fin']
        
        # Cherche un champ date dans les données
        date_fields = ['date_echeance', 'date_paiement', 'date_decaissement_prevue', 'date_origine']
        for field in date_fields:
            if result and field in result[0]:
                result = [d for d in result 
                         if d.get(field) and date_debut <= d[field] <= date_fin]
                break
    
    return result
