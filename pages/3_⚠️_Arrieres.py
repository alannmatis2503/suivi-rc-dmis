"""
⚠️ Module 3 : Arriérés en cours
Suivi des montants en retard avec aging
"""
import streamlit as st
import pandas as pd
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_all_arrieres, get_arrieres_by_aging
from components.charts import create_aging_chart, create_pie_chart, format_number
from components.filters import devise_filter, categorie_filter
from components.auth import show_auth_status

st.set_page_config(page_title="Arriérés", page_icon="⚠️", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

st.title("⚠️ Arriérés en Cours")
st.markdown("**Suivi des montants impayés par tranche d'âge**")

# Filtres
st.sidebar.markdown("### 🔍 Filtres")

with st.sidebar.expander("💰 Devise", expanded=False):
    devise = devise_filter("arr_devise")

with st.sidebar.expander("🏛️ Catégorie", expanded=False):
    categorie = categorie_filter("arr_cat")

with st.sidebar.expander("📊 Type d'arriéré", expanded=False):
    type_arriere = st.selectbox(
        "Type",
        ["Tous", "Principal", "Intérêts", "Frais"],
        key="arr_type"
    )
    type_arriere = type_arriere if type_arriere != "Tous" else None

# Récupération des données
arrieres = get_all_arrieres()
arrieres_aging = get_arrieres_by_aging()

# Appliquer les filtres
if devise:
    arrieres = [a for a in arrieres if a.get('code_devise') == devise]
if categorie:
    arrieres = [a for a in arrieres if a.get('categorie') == categorie]
if type_arriere:
    arrieres = [a for a in arrieres if a.get('type_arriere') == type_arriere]

# Calculs
total_arrieres = sum(a.get('montant_retard', 0) or 0 for a in arrieres)
total_penalites = sum(a.get('penalites_accumulees', 0) or 0 for a in arrieres)
nb_arrieres = len(arrieres)

# Calcul par tranche
arrieres_30 = sum(a.get('montant_retard', 0) or 0 for a in arrieres 
                  if (a.get('jours_retard') or 0) < 30)
arrieres_90 = sum(a.get('montant_retard', 0) or 0 for a in arrieres 
                  if 30 <= (a.get('jours_retard') or 0) < 90)
arrieres_plus = sum(a.get('montant_retard', 0) or 0 for a in arrieres 
                    if (a.get('jours_retard') or 0) >= 90)

# KPIs
st.subheader("📈 Synthèse")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("💰 Total arriérés", f"{format_number(total_arrieres)} XAF")

with col2:
    st.metric("📊 Nb d'arriérés", f"{nb_arrieres}")

with col3:
    st.metric("⚠️ Pénalités cumulées", f"{format_number(total_penalites)} XAF")

with col4:
    jours_moyen = 0
    if arrieres:
        jours_moyen = sum(a.get('jours_retard', 0) or 0 for a in arrieres) / len(arrieres)
    st.metric("📅 Retard moyen", f"{jours_moyen:.0f} jours")

st.markdown("---")

# Graphiques
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Aging des arriérés")
    
    aging_data = [
        {'tranche': '< 30 jours', 'total_montant': arrieres_30},
        {'tranche': '30-90 jours', 'total_montant': arrieres_90},
        {'tranche': '> 90 jours', 'total_montant': arrieres_plus}
    ]
    
    if any(d['total_montant'] > 0 for d in aging_data):
        fig = create_aging_chart(aging_data)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucun arriéré à afficher")

with col2:
    st.subheader("📋 Par type d'arriéré")
    
    if arrieres:
        df = pd.DataFrame(arrieres)
        if 'type_arriere' in df.columns:
            par_type = df.groupby('type_arriere')['montant_retard'].sum().reset_index()
            par_type.columns = ['type', 'montant']
            
            fig = create_pie_chart(par_type.to_dict('records'), 
                                   names='type', values='montant',
                                   title="Répartition par type")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Données de type non disponibles")
    else:
        st.info("Aucun arriéré à afficher")

# Tableau par devise
st.subheader("💰 Arriérés par devise")

if arrieres:
    df = pd.DataFrame(arrieres)
    if 'code_devise' in df.columns:
        par_devise = df.groupby('code_devise').agg({
            'montant_retard': 'sum',
            'penalites_accumulees': 'sum',
            'id_arriere': 'count'
        }).reset_index()
        
        par_devise.columns = ['Devise', 'Montant', 'Pénalités', 'Nombre']
        st.dataframe(par_devise, use_container_width=True, hide_index=True)
else:
    st.success("✅ Aucun arriéré en cours")

# Tableau détaillé
st.subheader("📋 Détail des arriérés")

if arrieres:
    df = pd.DataFrame(arrieres)
    
    colonnes = ['date_origine', 'nom_creancier', 'code_devise', 'type_arriere',
                'montant_retard', 'jours_retard', 'penalites_accumulees', 'plan_apurement']
    colonnes_disponibles = [c for c in colonnes if c in df.columns]
    
    df_display = df[colonnes_disponibles].copy()
    
    # Tri par jours de retard décroissant
    if 'jours_retard' in df_display.columns:
        df_display = df_display.sort_values('jours_retard', ascending=False)
    
    df_display = df_display.rename(columns={
        'date_origine': 'Date origine',
        'nom_creancier': 'Créancier',
        'code_devise': 'Devise',
        'type_arriere': 'Type',
        'montant_retard': 'Montant',
        'jours_retard': 'Jours retard',
        'penalites_accumulees': 'Pénalités',
        'plan_apurement': 'Plan apurement'
    })
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # Export
    csv = df_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Exporter en CSV",
        data=csv,
        file_name=f"arrieres_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
else:
    st.success("✅ Aucun arriéré en cours - Félicitations !")
