"""
🔐 Admin : Gestion des Paiements
"""
import streamlit as st
import pandas as pd
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import (
    get_all_paiements, insert_paiement, get_all_echeances, 
    get_all_devises, log_action
)
from components.auth import require_admin, show_auth_status, get_current_user_id
from config.settings import TYPES_PAIEMENT

st.set_page_config(page_title="Admin - Paiements", page_icon="🔐", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

st.title("🔐 Administration - Paiements")

# Récupérer les références
echeances = get_all_echeances()
devises = get_all_devises()

echeances_dict = {
    f"{e['id_echeance']} - {e.get('date_echeance', '')} ({e.get('nom_creancier', '')})": e['id_echeance']
    for e in echeances
}
devises_list = [d['code_devise'] for d in devises]

# Tabs
tab1, tab2 = st.tabs(["📋 Liste", "➕ Ajouter"])

with tab1:
    st.subheader("📋 Paiements enregistrés")
    
    paiements = get_all_paiements()
    
    if paiements:
        df = pd.DataFrame(paiements)
        
        colonnes = ['id_paiement', 'date_paiement', 'nom_creancier', 'date_echeance',
                    'montant_paye', 'code_devise', 'type_paiement', 'reference_paiement']
        colonnes_disponibles = [c for c in colonnes if c in df.columns]
        
        df_display = df[colonnes_disponibles].copy()
        df_display = df_display.rename(columns={
            'id_paiement': 'ID',
            'date_paiement': 'Date paiement',
            'nom_creancier': 'Créancier',
            'date_echeance': 'Date échéance',
            'montant_paye': 'Montant',
            'code_devise': 'Devise',
            'type_paiement': 'Type',
            'reference_paiement': 'Référence'
        })
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Stats
        total = sum(p.get('montant_paye', 0) or 0 for p in paiements)
        st.metric("💰 Total des paiements", f"{total:,.0f}".replace(",", " "))
    else:
        st.info("📭 Aucun paiement enregistré")

with tab2:
    st.subheader("➕ Nouveau paiement")
    
    if not echeances_dict:
        st.warning("⚠️ Vous devez d'abord créer des échéances")
    else:
        with st.form("add_paiement_form"):
            echeance = st.selectbox("Échéance concernée *", list(echeances_dict.keys()))
            
            col1, col2 = st.columns(2)
            
            with col1:
                date_paiement = st.date_input("Date de paiement *")
                montant = st.number_input("Montant payé *", min_value=0.0, step=1000.0)
            
            with col2:
                devise = st.selectbox("Devise *", devises_list if devises_list else ["XAF"])
                type_paiement = st.selectbox("Type de paiement *", TYPES_PAIEMENT)
            
            reference = st.text_input("Référence du paiement")
            
            submitted = st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True)
            
            if submitted:
                if montant > 0:
                    data = {
                        'id_echeance': echeances_dict[echeance],
                        'date_paiement': date_paiement.isoformat(),
                        'montant_paye': montant,
                        'code_devise': devise,
                        'type_paiement': type_paiement,
                        'reference_paiement': reference or None
                    }
                    
                    result = insert_paiement(data)
                    if result > 0:
                        log_action("PAIEMENTS", result, "INSERT",
                                  new_values=data, user_id=get_current_user_id())
                        st.success(f"✅ Paiement enregistré avec l'ID {result}")
                        st.rerun()
                    else:
                        st.error("❌ Erreur lors de l'enregistrement")
                else:
                    st.warning("⚠️ Le montant doit être supérieur à 0")
