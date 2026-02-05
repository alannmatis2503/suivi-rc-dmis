"""
📊 Module 1 : Service Prévisionnel
Échéances à venir sur un horizon de 1 mois
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_service_previsionnel, get_echeances_prevues
from components.charts import (
    create_bar_chart, create_pie_chart, create_grouped_bar_chart,
    format_number
)
from components.filters import date_range_filter, devise_filter, categorie_filter
from components.auth import show_auth_status

st.set_page_config(page_title="Service Prévisionnel", page_icon="📊", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

st.title("📊 Service Prévisionnel de la Dette")
st.markdown("**Horizon : 30 jours glissants**")

# Filtres
st.sidebar.markdown("### 🔍 Filtres")

with st.sidebar.expander("📅 Période", expanded=True):
    jours = st.slider("Horizon (jours)", min_value=7, max_value=90, value=30)

with st.sidebar.expander("💰 Devise", expanded=False):
    devise = devise_filter("prev_devise")

with st.sidebar.expander("🏛️ Catégorie", expanded=False):
    categorie = categorie_filter("prev_cat")

# Récupération des données
today = datetime.now().date().isoformat()
end_date = (datetime.now().date() + timedelta(days=jours)).isoformat()

data = get_service_previsionnel(jours)
echeances = get_echeances_prevues(today, end_date)

# Appliquer les filtres
if devise:
    echeances = [e for e in echeances if e.get('code_devise') == devise]
if categorie:
    echeances = [e for e in echeances if e.get('categorie') == categorie]

# KPIs
st.subheader("📈 Synthèse")

col1, col2, col3, col4 = st.columns(4)

total_principal = sum(e.get('principal_du', 0) or 0 for e in echeances)
total_interets = sum(e.get('interets_dus', 0) or 0 for e in echeances)
total_commissions = sum(e.get('commissions', 0) or 0 for e in echeances)
total_general = sum(e.get('montant_total_du', 0) or 0 for e in echeances)

with col1:
    st.metric("💰 Principal dû", f"{format_number(total_principal)} XAF")

with col2:
    st.metric("📊 Intérêts dus", f"{format_number(total_interets)} XAF")

with col3:
    st.metric("📋 Commissions", f"{format_number(total_commissions)} XAF")

with col4:
    st.metric("🎯 Total", f"{format_number(total_general)} XAF")

st.markdown("---")

# Graphiques
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Par Devise")
    par_devise = data.get('par_devise', [])
    if par_devise:
        fig = create_bar_chart(par_devise, x='code_devise', y='total', 
                               title="Montant total par devise")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucune donnée disponible")

with col2:
    st.subheader("🏛️ Par Catégorie de Créancier")
    par_categorie = data.get('par_categorie', [])
    if par_categorie:
        fig = create_pie_chart(par_categorie, names='categorie', values='total',
                               title="Répartition par catégorie")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucune donnée disponible")

# Histogramme par semaine
st.subheader("📅 Échéances par semaine")
par_semaine = data.get('par_semaine', [])
if par_semaine:
    fig = create_bar_chart(par_semaine, x='semaine', y='total',
                           title="Distribution des échéances par semaine")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Aucune donnée disponible")

# Tableau détaillé
st.subheader("📋 Détail des échéances")

if echeances:
    df = pd.DataFrame(echeances)
    
    # Sélection des colonnes à afficher
    colonnes = ['date_echeance', 'nom_creancier', 'categorie', 'code_devise',
                'principal_du', 'interets_dus', 'commissions', 'montant_total_du', 'statut']
    colonnes_disponibles = [c for c in colonnes if c in df.columns]
    
    df_display = df[colonnes_disponibles].copy()
    
    # Renommer les colonnes
    rename_map = {
        'date_echeance': 'Date',
        'nom_creancier': 'Créancier',
        'categorie': 'Catégorie',
        'code_devise': 'Devise',
        'principal_du': 'Principal',
        'interets_dus': 'Intérêts',
        'commissions': 'Commissions',
        'montant_total_du': 'Total',
        'statut': 'Statut'
    }
    df_display = df_display.rename(columns=rename_map)
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # Export
    csv = df_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Exporter en CSV",
        data=csv,
        file_name=f"service_previsionnel_{today}.csv",
        mime="text/csv"
    )
else:
    st.info("📭 Aucune échéance prévue sur la période sélectionnée")
