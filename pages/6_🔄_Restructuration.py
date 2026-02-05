"""
🔄 Module 6 : Restructuration
Indicateurs et opérations de gestion active de la dette
"""
import streamlit as st
import pandas as pd
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_all_restructurations, get_restructurations_mois
from components.charts import create_bar_chart, create_pie_chart, format_number
from components.filters import period_filter
from components.auth import show_auth_status
from config.settings import TYPES_RESTRUCTURATION

st.set_page_config(page_title="Restructuration", page_icon="🔄", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

st.title("🔄 Restructuration de la Dette")
st.markdown("**Opérations de gestion active : rééchelonnement, annulation, refinancement**")

# Filtres
st.sidebar.markdown("### 🔍 Filtres")

with st.sidebar.expander("📅 Période", expanded=True):
    annee, mois = period_filter("restr")

with st.sidebar.expander("🔄 Type", expanded=False):
    type_restr = st.selectbox(
        "Type de restructuration",
        ["Tous"] + TYPES_RESTRUCTURATION,
        key="type_restr"
    )
    type_restr = type_restr if type_restr != "Tous" else None

# Récupération des données
restructurations = get_restructurations_mois(annee, mois)
all_restructurations = get_all_restructurations()

# Appliquer les filtres
if type_restr:
    restructurations = [r for r in restructurations if r.get('type_restructuration') == type_restr]

# Calculs
total_principal = sum(r.get('principal_du', 0) or 0 for r in restructurations)
total_interets = sum(r.get('interets_dus', 0) or 0 for r in restructurations)
total_commissions = sum(r.get('commissions', 0) or 0 for r in restructurations)
total_montant = total_principal + total_interets + total_commissions
nb_operations = len(restructurations)

# Par type
par_type = {}
for r in restructurations:
    t = r.get('type_restructuration', 'Autre')
    montant = (r.get('principal_du', 0) or 0) + (r.get('interets_dus', 0) or 0)
    par_type[t] = par_type.get(t, 0) + montant

# KPIs
st.subheader(f"📈 Synthèse - {mois:02d}/{annee}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📋 Nb opérations", f"{nb_operations}")

with col2:
    st.metric("💰 Principal restructuré", f"{format_number(total_principal)} XAF")

with col3:
    st.metric("📊 Intérêts concernés", f"{format_number(total_interets)} XAF")

with col4:
    st.metric("🎯 Total", f"{format_number(total_montant)} XAF")

st.markdown("---")

# Graphiques
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Par type de restructuration")
    if par_type:
        data = [{'type': k, 'montant': v} for k, v in par_type.items()]
        fig = create_pie_chart(data, names='type', values='montant',
                               title="Répartition par type")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucune donnée disponible")

with col2:
    st.subheader("📅 Impact sur le service")
    if restructurations:
        # Calculer l'impact
        impact_data = [
            {'categorie': 'Principal', 'montant': total_principal},
            {'categorie': 'Intérêts', 'montant': total_interets},
            {'categorie': 'Commissions', 'montant': total_commissions}
        ]
        fig = create_bar_chart(impact_data, x='categorie', y='montant',
                               title="Impact sur le service de la dette")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucune donnée disponible")

# Tableau synthétique
st.subheader("📋 Opérations de restructuration du mois")

if restructurations:
    df = pd.DataFrame(restructurations)
    
    colonnes = ['date_echeance', 'nom_creancier', 'code_devise', 'type_restructuration',
                'principal_du', 'interets_dus', 'nouvelles_conditions', 'statut']
    colonnes_disponibles = [c for c in colonnes if c in df.columns]
    
    df_display = df[colonnes_disponibles].copy()
    
    df_display = df_display.rename(columns={
        'date_echeance': 'Date échéance',
        'nom_creancier': 'Créancier',
        'code_devise': 'Devise',
        'type_restructuration': 'Type',
        'principal_du': 'Principal',
        'interets_dus': 'Intérêts',
        'nouvelles_conditions': 'Nouvelles conditions',
        'statut': 'Statut'
    })
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
else:
    st.info(f"📭 Aucune opération de restructuration en {mois:02d}/{annee}")

# Historique annuel
st.subheader(f"📈 Historique {annee}")

historique = []
for m in range(1, 13):
    restr_mois = get_restructurations_mois(annee, m)
    total_mois = sum((r.get('principal_du', 0) or 0) + (r.get('interets_dus', 0) or 0) 
                     for r in restr_mois)
    historique.append({
        'Mois': f"{m:02d}/{annee}",
        'Montant': total_mois,
        'Nb opérations': len(restr_mois)
    })

df_hist = pd.DataFrame(historique)
if df_hist['Montant'].sum() > 0:
    fig = create_bar_chart(historique, x='Mois', y='Montant',
                           title=f"Montants restructurés par mois - {annee}")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info(f"Aucune restructuration enregistrée en {annee}")

# Tableau récapitulatif annuel
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 📊 Récapitulatif annuel")
    st.dataframe(df_hist, use_container_width=True, hide_index=True)

with col2:
    st.markdown("#### 💡 Types de restructuration")
    st.markdown("""
    - **Rééchelonnement** : Report des échéances dans le temps
    - **Annulation partielle** : Réduction du montant dû (haircut)
    - **Refinancement** : Nouveau prêt pour rembourser l'ancien
    """)

# Export
st.markdown("---")
if restructurations:
    csv = pd.DataFrame(restructurations).to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Exporter les restructurations",
        data=csv,
        file_name=f"restructurations_{annee}_{mois:02d}.csv",
        mime="text/csv"
    )
