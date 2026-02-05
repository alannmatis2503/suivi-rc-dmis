"""
⚖️ Module 5 : Balance Nette
Tirages - Service = Solde
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_balance_nette
from components.charts import create_waterfall_chart, create_bar_chart, create_line_chart, format_number
from components.filters import date_range_filter, devise_filter
from components.auth import show_auth_status

st.set_page_config(page_title="Balance Nette", page_icon="⚖️", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

st.title("⚖️ Balance Nette")
st.markdown("**Tirages - Service de la dette = Solde net**")

# Filtres
st.sidebar.markdown("### 🔍 Filtres")

with st.sidebar.expander("📅 Période", expanded=True):
    date_debut, date_fin = date_range_filter("bal", default_days=30)

with st.sidebar.expander("💰 Devise", expanded=False):
    devise = devise_filter("bal_devise")

# Récupération des données
data = get_balance_nette(date_debut, date_fin)
tirages = data.get('tirages', [])
service = data.get('service', [])

# Appliquer les filtres par devise
if devise:
    tirages = [t for t in tirages if t.get('code_devise') == devise]
    service = [s for s in service if s.get('code_devise') == devise]

# Calculs globaux
total_tirages = sum(t.get('total', 0) or 0 for t in tirages)
total_service = sum(s.get('total', 0) or 0 for s in service)
balance_nette = total_tirages - total_service

# KPIs
st.subheader("📈 Synthèse globale")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💰 Tirages (entrées)",
        f"{format_number(total_tirages)} XAF",
        delta=None
    )

with col2:
    st.metric(
        "📤 Service (sorties)",
        f"{format_number(total_service)} XAF",
        delta=None
    )

with col3:
    delta_color = "normal" if balance_nette >= 0 else "inverse"
    st.metric(
        "⚖️ Balance nette",
        f"{format_number(balance_nette)} XAF",
        delta=f"{'+' if balance_nette >= 0 else ''}{format_number(balance_nette)}"
    )

# Indicateur visuel
if balance_nette > 0:
    st.success(f"✅ Balance positive : +{format_number(balance_nette)} XAF - Les entrées dépassent les sorties")
elif balance_nette < 0:
    st.error(f"🔴 Balance négative : {format_number(balance_nette)} XAF - Les sorties dépassent les entrées")
else:
    st.info("⚖️ Balance équilibrée : Les entrées égalent les sorties")

st.markdown("---")

# Graphique Waterfall
st.subheader("📊 Flux de trésorerie")

waterfall_data = [
    {'label': 'Tirages', 'value': total_tirages, 'measure': 'relative'},
    {'label': 'Service dette', 'value': -total_service, 'measure': 'relative'},
    {'label': 'Balance nette', 'value': balance_nette, 'measure': 'total'}
]

fig = create_waterfall_chart(waterfall_data, title="Balance des flux")
st.plotly_chart(fig, use_container_width=True)

# Détail par devise
st.subheader("💱 Balance par devise")

# Construire le tableau par devise
devises_all = set([t.get('code_devise') for t in tirages] + [s.get('code_devise') for s in service])

balance_par_devise = []
for dev in devises_all:
    if dev:
        t_dev = sum(t.get('total', 0) or 0 for t in tirages if t.get('code_devise') == dev)
        s_dev = sum(s.get('total', 0) or 0 for s in service if s.get('code_devise') == dev)
        balance_par_devise.append({
            'Devise': dev,
            'Tirages': t_dev,
            'Service': s_dev,
            'Balance': t_dev - s_dev
        })

if balance_par_devise:
    df = pd.DataFrame(balance_par_devise)
    df = df.sort_values('Balance', ascending=False)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    with col2:
        # Graphique
        fig = create_bar_chart(
            df.to_dict('records'),
            x='Devise',
            y='Balance',
            title="Balance nette par devise"
        )
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Aucune donnée par devise disponible")

# Analyse de liquidité
st.subheader("📈 Analyse de liquidité")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 📊 Couverture du service")
    if total_service > 0:
        ratio = (total_tirages / total_service) * 100
        st.progress(min(ratio / 100, 1.0))
        st.markdown(f"**Ratio tirages/service : {ratio:.1f}%**")
        
        if ratio >= 100:
            st.success("Les tirages couvrent entièrement le service de la dette")
        elif ratio >= 50:
            st.warning("Les tirages couvrent partiellement le service de la dette")
        else:
            st.error("Couverture insuffisante - besoin de financement additionnel")
    else:
        st.info("Aucun service de dette sur la période")

with col2:
    st.markdown("#### 💡 Recommandations")
    
    if balance_nette < 0:
        st.markdown("""
        - 🔴 **Déficit de trésorerie** identifié
        - Envisager une accélération des tirages
        - Revoir le calendrier des échéances
        - Considérer un refinancement
        """)
    else:
        st.markdown("""
        - ✅ **Situation de liquidité saine**
        - Maintenir le rythme des tirages
        - Surveiller les échéances à venir
        - Constitution de réserves possible
        """)

# Export
st.markdown("---")
if balance_par_devise:
    csv = pd.DataFrame(balance_par_devise).to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Exporter la balance par devise",
        data=csv,
        file_name=f"balance_nette_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
