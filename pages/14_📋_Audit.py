"""
📋 Audit Trail
Journal des modifications
"""
import streamlit as st
import pandas as pd
import json

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import get_audit_logs
from components.auth import require_admin, show_auth_status

st.set_page_config(page_title="Audit", page_icon="📋", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

st.title("📋 Journal d'Audit")
st.markdown("*Historique des modifications de la base de données*")

# Filtres
st.sidebar.markdown("### 🔍 Filtres")

with st.sidebar.expander("📊 Options", expanded=True):
    limit = st.slider("Nombre d'entrées", min_value=10, max_value=500, value=100)
    
    tables = ["Toutes", "INSTRUMENTS_DETTE", "ECHEANCES_SERVICE", "PAIEMENTS", 
              "CREANCIERS", "DEVISES", "USERS", "GARANTIES_RETROCESSIONS", 
              "ARRIERES", "DECAISSEMENTS", "RESTRUCTURATION"]
    table_filter = st.selectbox("Table", tables)
    
    actions = ["Toutes", "INSERT", "UPDATE", "DELETE"]
    action_filter = st.selectbox("Action", actions)

# Récupération des logs
logs = get_audit_logs(limit)

# Appliquer les filtres
if table_filter != "Toutes":
    logs = [l for l in logs if l.get('table_modifiee') == table_filter]

if action_filter != "Toutes":
    logs = [l for l in logs if l.get('action') == action_filter]

# Stats
st.subheader("📈 Statistiques")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📋 Total entrées", len(logs))

with col2:
    inserts = len([l for l in logs if l.get('action') == 'INSERT'])
    st.metric("➕ Insertions", inserts)

with col3:
    updates = len([l for l in logs if l.get('action') == 'UPDATE'])
    st.metric("✏️ Modifications", updates)

with col4:
    deletes = len([l for l in logs if l.get('action') == 'DELETE'])
    st.metric("🗑️ Suppressions", deletes)

st.markdown("---")

# Tableau des logs
st.subheader("📋 Journal des opérations")

if logs:
    df = pd.DataFrame(logs)
    
    # Formater les colonnes
    colonnes = ['timestamp', 'user_login', 'table_modifiee', 'action', 'id_enregistrement']
    colonnes_disponibles = [c for c in colonnes if c in df.columns]
    
    df_display = df[colonnes_disponibles].copy()
    df_display = df_display.rename(columns={
        'timestamp': 'Date/Heure',
        'user_login': 'Utilisateur',
        'table_modifiee': 'Table',
        'action': 'Action',
        'id_enregistrement': 'ID Enregistrement'
    })
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # Détail d'une entrée
    st.markdown("---")
    st.subheader("🔍 Détail d'une entrée")
    
    log_ids = [str(l.get('id', '')) for l in logs if l.get('id')]
    selected_id = st.selectbox("Sélectionner une entrée", [""] + log_ids)
    
    if selected_id:
        log = next((l for l in logs if str(l.get('id', '')) == selected_id), None)
        
        if log:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Informations générales**")
                st.json({
                    'id': log.get('id'),
                    'timestamp': log.get('timestamp'),
                    'utilisateur': log.get('user_login'),
                    'table': log.get('table_modifiee'),
                    'action': log.get('action'),
                    'id_enregistrement': log.get('id_enregistrement')
                })
            
            with col2:
                st.markdown("**Anciennes valeurs**")
                old_values = log.get('anciennes_valeurs')
                if old_values:
                    try:
                        st.json(json.loads(old_values))
                    except:
                        st.text(old_values)
                else:
                    st.info("Aucune")
                
                st.markdown("**Nouvelles valeurs**")
                new_values = log.get('nouvelles_valeurs')
                if new_values:
                    try:
                        st.json(json.loads(new_values))
                    except:
                        st.text(new_values)
                else:
                    st.info("Aucune")
    
    # Export
    st.markdown("---")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Exporter les logs",
        data=csv,
        file_name="audit_logs.csv",
        mime="text/csv"
    )
else:
    st.info("📭 Aucune entrée d'audit trouvée")
