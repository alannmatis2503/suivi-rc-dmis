"""
💰 Module 4 : Tirages Escomptés
Décaissements attendus
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_tirages_escomptes, get_all_decaissements
from components.charts import create_bar_chart, create_pie_chart, format_number
from components.filters import date_range_filter, devise_filter, categorie_filter
from components.auth import show_auth_status

st.set_page_config(page_title="Tirages Escomptés", page_icon="💰", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

st.title("💰 Tirages Escomptés")
st.markdown("**Décaissements attendus (non encore effectués)**")

# Filtres
st.sidebar.markdown("### 🔍 Filtres")

with st.sidebar.expander("📅 Période", expanded=True):
    date_debut, date_fin = date_range_filter("tir", default_days=90)

with st.sidebar.expander("💰 Devise", expanded=False):
    devise = devise_filter("tir_devise")

# Récupération des données
tirages = get_tirages_escomptes(date_debut, date_fin)

# Appliquer les filtres
if devise:
    tirages = [t for t in tirages if t.get('code_devise') == devise]

# Calculs
total_prevu = sum(t.get('montant_prevu', 0) or 0 for t in tirages)
nb_tirages = len(tirages)

# Par créancier
par_creancier = {}
for t in tirages:
    creancier = t.get('nom_creancier', 'Inconnu')
    par_creancier[creancier] = par_creancier.get(creancier, 0) + (t.get('montant_prevu', 0) or 0)

# Par devise
par_devise = {}
for t in tirages:
    dev = t.get('code_devise', 'N/A')
    par_devise[dev] = par_devise.get(dev, 0) + (t.get('montant_prevu', 0) or 0)

# KPIs
st.subheader("📈 Synthèse")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("💰 Total attendu", f"{format_number(total_prevu)} XAF")

with col2:
    st.metric("📋 Nb tirages", f"{nb_tirages}")

with col3:
    st.metric("🏛️ Nb créanciers", f"{len(par_creancier)}")

with col4:
    st.metric("💱 Nb devises", f"{len(par_devise)}")

st.markdown("---")

# Graphiques
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Par Créancier")
    if par_creancier:
        data = [{'creancier': k, 'montant': v} for k, v in par_creancier.items()]
        data = sorted(data, key=lambda x: x['montant'], reverse=True)[:10]  # Top 10
        fig = create_bar_chart(data, x='creancier', y='montant',
                               title="Top 10 créanciers par montant")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucune donnée disponible")

with col2:
    st.subheader("💱 Par Devise")
    if par_devise:
        data = [{'devise': k, 'montant': v} for k, v in par_devise.items()]
        fig = create_pie_chart(data, names='devise', values='montant',
                               title="Répartition par devise")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucune donnée disponible")

# Timeline des tirages
st.subheader("📅 Calendrier des tirages")

if tirages:
    df = pd.DataFrame(tirages)
    
    if 'date_decaissement_prevue' in df.columns:
        # Grouper par mois
        df['mois'] = pd.to_datetime(df['date_decaissement_prevue']).dt.to_period('M').astype(str)
        par_mois = df.groupby('mois')['montant_prevu'].sum().reset_index()
        
        if not par_mois.empty:
            fig = create_bar_chart(par_mois.to_dict('records'), x='mois', y='montant_prevu',
                                   title="Tirages par mois")
            st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Aucun tirage prévu sur la période")

# Tableau détaillé
st.subheader("📋 Détail des tirages escomptés")

if tirages:
    df = pd.DataFrame(tirages)
    
    colonnes = ['date_decaissement_prevue', 'nom_creancier', 'code_devise',
                'montant_prevu', 'projet_programme', 'numero_accord']
    colonnes_disponibles = [c for c in colonnes if c in df.columns]
    
    df_display = df[colonnes_disponibles].copy()
    
    # Tri par date
    if 'date_decaissement_prevue' in df_display.columns:
        df_display = df_display.sort_values('date_decaissement_prevue')
    
    df_display = df_display.rename(columns={
        'date_decaissement_prevue': 'Date prévue',
        'nom_creancier': 'Créancier',
        'code_devise': 'Devise',
        'montant_prevu': 'Montant prévu',
        'projet_programme': 'Projet/Programme',
        'numero_accord': 'N° Accord'
    })
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # Export
    csv = df_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Exporter en CSV",
        data=csv,
        file_name=f"tirages_escomptes_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
else:
    st.info("📭 Aucun tirage escompté sur la période sélectionnée")

# Note informative
st.markdown("---")
st.info("""
💡 **Note** : Les tirages escomptés sont les décaissements attendus mais non encore effectués.
Une fois le décaissement réalisé, le tirage passe en "effectué" et apparaît dans la balance nette.
""")
