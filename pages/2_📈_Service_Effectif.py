"""
📈 Module 2 : Service Effectif vs Prévisionnel
Comparaison des paiements effectués vs prévus
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_service_effectif_vs_previsionnel, get_all_echeances
from components.charts import (
    create_grouped_bar_chart, create_comparison_chart, format_number
)
from components.filters import date_range_filter, devise_filter, categorie_filter
from components.auth import show_auth_status

st.set_page_config(page_title="Service Effectif", page_icon="📈", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

st.title("📈 Service Effectif vs Prévisionnel")
st.markdown("**Comparaison des paiements réalisés par rapport aux prévisions**")

# Filtres
st.sidebar.markdown("### 🔍 Filtres")

with st.sidebar.expander("📅 Période", expanded=True):
    date_debut, date_fin = date_range_filter("eff", default_days=30)

with st.sidebar.expander("💰 Devise", expanded=False):
    devise = devise_filter("eff_devise")

with st.sidebar.expander("🏛️ Catégorie", expanded=False):
    categorie = categorie_filter("eff_cat")

# Récupération des données
data = get_service_effectif_vs_previsionnel(date_debut, date_fin)
comparaison = data.get('comparaison', [])

# Appliquer les filtres
if devise:
    comparaison = [c for c in comparaison if c.get('code_devise') == devise]
if categorie:
    comparaison = [c for c in comparaison if c.get('categorie') == categorie]

# Calcul des totaux
total_prevu = sum(c.get('prevu', 0) or 0 for c in comparaison)
total_paye = sum(c.get('paye', 0) or 0 for c in comparaison)
taux_realisation = (total_paye / total_prevu * 100) if total_prevu > 0 else 0
nb_total = sum(c.get('nb_echeances', 0) or 0 for c in comparaison)
nb_payees = sum(c.get('nb_payees', 0) or 0 for c in comparaison)
nb_retard = sum(c.get('nb_retard', 0) or 0 for c in comparaison)

# KPIs
st.subheader("📈 Synthèse")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📋 Montant prévu", f"{format_number(total_prevu)} XAF")

with col2:
    st.metric("✅ Montant payé", f"{format_number(total_paye)} XAF")

with col3:
    delta_color = "normal" if taux_realisation >= 80 else "inverse"
    st.metric("📊 Taux de réalisation", f"{taux_realisation:.1f}%")

with col4:
    st.metric("🔴 Échéances en retard", f"{nb_retard}")

st.markdown("---")

# Graphique principal
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📊 Prévu vs Payé par devise")
    if comparaison:
        # Agréger par devise
        df = pd.DataFrame(comparaison)
        if not df.empty and 'code_devise' in df.columns:
            df_devise = df.groupby('code_devise').agg({
                'prevu': 'sum',
                'paye': 'sum'
            }).reset_index()
            
            fig = create_grouped_bar_chart(
                df_devise.to_dict('records'),
                x='code_devise',
                y=['prevu', 'paye'],
                labels={'prevu': 'Prévu', 'paye': 'Payé'},
                title="Comparaison par devise"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucune donnée disponible")
    else:
        st.info("Aucune donnée disponible")

with col2:
    st.subheader("🎯 Total global")
    fig = create_comparison_chart(total_prevu, total_paye)
    st.plotly_chart(fig, use_container_width=True)
    
    # Indicateur visuel
    if taux_realisation >= 90:
        st.success(f"✅ Excellent taux de réalisation : {taux_realisation:.1f}%")
    elif taux_realisation >= 70:
        st.warning(f"⚠️ Taux de réalisation modéré : {taux_realisation:.1f}%")
    else:
        st.error(f"🔴 Taux de réalisation faible : {taux_realisation:.1f}%")

# Tableau par catégorie
st.subheader("📋 Détail par catégorie de créancier")

if comparaison:
    df = pd.DataFrame(comparaison)
    if not df.empty:
        # Agréger par catégorie
        if 'categorie' in df.columns:
            df_cat = df.groupby('categorie').agg({
                'prevu': 'sum',
                'paye': 'sum',
                'nb_echeances': 'sum',
                'nb_payees': 'sum',
                'nb_retard': 'sum'
            }).reset_index()
            
            df_cat['taux_realisation'] = (df_cat['paye'] / df_cat['prevu'] * 100).round(1)
            df_cat['taux_realisation'] = df_cat['taux_realisation'].fillna(0)
            
            df_cat = df_cat.rename(columns={
                'categorie': 'Catégorie',
                'prevu': 'Prévu',
                'paye': 'Payé',
                'nb_echeances': 'Nb échéances',
                'nb_payees': 'Nb payées',
                'nb_retard': 'Nb retard',
                'taux_realisation': 'Taux (%)'
            })
            
            st.dataframe(df_cat, use_container_width=True, hide_index=True)
        else:
            st.info("Données de catégorie non disponibles")
else:
    st.info("📭 Aucune donnée sur la période sélectionnée")

# Liste des échéances en retard ou partielles
st.subheader("⚠️ Échéances en retard ou partielles")

echeances = get_all_echeances()
echeances_problemes = [e for e in echeances 
                       if e.get('statut') in ['En retard', 'Partiel']
                       and date_debut <= (e.get('date_echeance') or '') <= date_fin]

if devise:
    echeances_problemes = [e for e in echeances_problemes if e.get('code_devise') == devise]
if categorie:
    echeances_problemes = [e for e in echeances_problemes if e.get('categorie') == categorie]

if echeances_problemes:
    df = pd.DataFrame(echeances_problemes)
    colonnes = ['date_echeance', 'nom_creancier', 'code_devise', 'montant_total_du', 
                'montant_paye', 'statut']
    colonnes_disponibles = [c for c in colonnes if c in df.columns]
    
    df_display = df[colonnes_disponibles].copy()
    df_display = df_display.rename(columns={
        'date_echeance': 'Date',
        'nom_creancier': 'Créancier',
        'code_devise': 'Devise',
        'montant_total_du': 'Dû',
        'montant_paye': 'Payé',
        'statut': 'Statut'
    })
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
else:
    st.success("✅ Aucune échéance en retard ou partielle sur la période")
