"""
🔐 Admin : Gestion des Instruments de Dette
"""
import streamlit as st
import pandas as pd
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.queries import (
    get_all_dettes, get_dette, insert_dette, update_dette, delete_dette,
    get_all_creanciers, get_all_devises, log_action
)
from components.auth import require_admin, show_auth_status, get_current_user_id
from config.settings import (
    TYPES_DETTE, TYPES_FINANCEMENT, TYPES_TAUX, 
    FREQUENCES_REMBOURSEMENT, STATUTS_DETTE, REFERENCES_TAUX
)

st.set_page_config(page_title="Admin - Dettes", page_icon="🔐", layout="wide")

# Sidebar
st.sidebar.title("📊 Suivi Dette")
show_auth_status()

# Vérification admin
require_admin()

st.title("🔐 Administration - Instruments de Dette")

# Récupérer les références
creanciers = get_all_creanciers()
devises = get_all_devises()

creanciers_dict = {c['nom']: c['id_creancier'] for c in creanciers}
devises_list = [d['code_devise'] for d in devises]

# Tabs
tab1, tab2, tab3 = st.tabs(["📋 Liste", "➕ Ajouter", "✏️ Modifier"])

with tab1:
    st.subheader("📋 Instruments de dette existants")
    
    dettes = get_all_dettes()
    
    if dettes:
        df = pd.DataFrame(dettes)
        
        colonnes = ['id_dette', 'numero_accord', 'nom_creancier', 'code_devise',
                    'type_dette', 'montant_contracte', 'date_signature', 
                    'taux_interet', 'statut']
        colonnes_disponibles = [c for c in colonnes if c in df.columns]
        
        df_display = df[colonnes_disponibles].copy()
        df_display = df_display.rename(columns={
            'id_dette': 'ID',
            'numero_accord': 'N° Accord',
            'nom_creancier': 'Créancier',
            'code_devise': 'Devise',
            'type_dette': 'Type',
            'montant_contracte': 'Montant',
            'date_signature': 'Date signature',
            'taux_interet': 'Taux (%)',
            'statut': 'Statut'
        })
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Suppression
        st.markdown("---")
        st.markdown("#### 🗑️ Supprimer un instrument")
        
        dette_ids = [str(d['id_dette']) for d in dettes]
        dette_to_delete = st.selectbox("Sélectionner l'ID à supprimer", 
                                       [""] + dette_ids, key="delete_dette")
        
        if dette_to_delete and st.button("🗑️ Supprimer", type="secondary"):
            if delete_dette(int(dette_to_delete)):
                log_action("INSTRUMENTS_DETTE", int(dette_to_delete), "DELETE", 
                          user_id=get_current_user_id())
                st.success("✅ Instrument supprimé")
                st.rerun()
            else:
                st.error("❌ Erreur lors de la suppression")
    else:
        st.info("📭 Aucun instrument de dette enregistré")

with tab2:
    st.subheader("➕ Nouvel instrument de dette")
    
    with st.form("add_dette_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            numero_accord = st.text_input("N° Accord")
            creancier = st.selectbox("Créancier *", list(creanciers_dict.keys()) if creanciers_dict else [""])
            devise = st.selectbox("Devise *", devises_list if devises_list else ["XAF"])
            type_dette = st.selectbox("Type de dette *", TYPES_DETTE)
            montant = st.number_input("Montant contracté *", min_value=0.0, step=1000.0)
            date_signature = st.date_input("Date de signature *")
            date_echeance = st.date_input("Date échéance finale", value=None)
        
        with col2:
            taux_interet = st.number_input("Taux d'intérêt (%)", min_value=0.0, max_value=100.0, step=0.1)
            type_taux = st.selectbox("Type de taux", [""] + TYPES_TAUX)
            reference_taux = st.selectbox("Référence taux", [""] + REFERENCES_TAUX)
            commissions = st.number_input("Commissions (%)", min_value=0.0, max_value=10.0, step=0.1)
            grace_period = st.number_input("Période de grâce (mois)", min_value=0, step=1)
            frequence = st.selectbox("Fréquence remboursement", [""] + FREQUENCES_REMBOURSEMENT)
        
        col3, col4 = st.columns(2)
        with col3:
            element_don = st.number_input("Élément-don (%)", min_value=0.0, max_value=100.0, step=1.0)
            type_financement = st.selectbox("Type de financement", [""] + TYPES_FINANCEMENT)
        with col4:
            statut = st.selectbox("Statut", STATUTS_DETTE)
            modalites = st.text_area("Modalités de remboursement")
        
        submitted = st.form_submit_button("💾 Enregistrer", type="primary", use_container_width=True)
        
        if submitted:
            if creancier and devise and type_dette and montant > 0:
                data = {
                    'numero_accord': numero_accord or None,
                    'id_creancier': creanciers_dict[creancier],
                    'code_devise': devise,
                    'type_dette': type_dette,
                    'montant_contracte': montant,
                    'date_signature': date_signature.isoformat(),
                    'date_echeance_finale': date_echeance.isoformat() if date_echeance else None,
                    'taux_interet': taux_interet or None,
                    'type_taux': type_taux or None,
                    'reference_taux': reference_taux or None,
                    'commissions': commissions or None,
                    'grace_period_mois': grace_period or None,
                    'frequence_remboursement': frequence or None,
                    'modalites_remboursement': modalites or None,
                    'element_don': element_don or None,
                    'type_financement': type_financement or None,
                    'statut': statut
                }
                
                result = insert_dette(data)
                if result > 0:
                    log_action("INSTRUMENTS_DETTE", result, "INSERT", 
                              new_values=data, user_id=get_current_user_id())
                    st.success(f"✅ Instrument créé avec l'ID {result}")
                    st.rerun()
                else:
                    st.error("❌ Erreur lors de la création")
            else:
                st.warning("⚠️ Veuillez remplir les champs obligatoires (*)")

with tab3:
    st.subheader("✏️ Modifier un instrument")
    
    dettes = get_all_dettes()
    if dettes:
        dette_options = {f"{d['id_dette']} - {d.get('numero_accord', 'N/A')} ({d.get('nom_creancier', 'N/A')})": d['id_dette'] 
                        for d in dettes}
        
        selected = st.selectbox("Sélectionner un instrument", list(dette_options.keys()))
        
        if selected:
            dette_id = dette_options[selected]
            dette = get_dette(dette_id)
            
            if dette:
                with st.form("edit_dette_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        numero_accord = st.text_input("N° Accord", value=dette.get('numero_accord', ''))
                        
                        # Trouver l'index du créancier actuel
                        creancier_names = list(creanciers_dict.keys())
                        current_creancier = dette.get('nom_creancier', '')
                        creancier_idx = creancier_names.index(current_creancier) if current_creancier in creancier_names else 0
                        creancier = st.selectbox("Créancier *", creancier_names, index=creancier_idx)
                        
                        devise_idx = devises_list.index(dette['code_devise']) if dette['code_devise'] in devises_list else 0
                        devise = st.selectbox("Devise *", devises_list, index=devise_idx)
                        
                        type_dette_idx = TYPES_DETTE.index(dette['type_dette']) if dette['type_dette'] in TYPES_DETTE else 0
                        type_dette = st.selectbox("Type de dette *", TYPES_DETTE, index=type_dette_idx)
                        
                        montant = st.number_input("Montant contracté *", value=float(dette['montant_contracte']))
                        
                        date_sig = datetime.fromisoformat(dette['date_signature']).date() if dette.get('date_signature') else datetime.now().date()
                        date_signature = st.date_input("Date de signature *", value=date_sig)
                    
                    with col2:
                        taux_interet = st.number_input("Taux d'intérêt (%)", value=float(dette.get('taux_interet') or 0))
                        
                        type_taux_opts = [""] + TYPES_TAUX
                        type_taux_idx = type_taux_opts.index(dette.get('type_taux', '')) if dette.get('type_taux') in type_taux_opts else 0
                        type_taux = st.selectbox("Type de taux", type_taux_opts, index=type_taux_idx)
                        
                        statut_idx = STATUTS_DETTE.index(dette.get('statut', 'Actif')) if dette.get('statut') in STATUTS_DETTE else 0
                        statut = st.selectbox("Statut", STATUTS_DETTE, index=statut_idx)
                    
                    submitted = st.form_submit_button("💾 Sauvegarder", type="primary", use_container_width=True)
                    
                    if submitted:
                        data = {
                            'numero_accord': numero_accord or None,
                            'id_creancier': creanciers_dict[creancier],
                            'code_devise': devise,
                            'type_dette': type_dette,
                            'montant_contracte': montant,
                            'date_signature': date_signature.isoformat(),
                            'date_echeance_finale': dette.get('date_echeance_finale'),
                            'taux_interet': taux_interet or None,
                            'type_taux': type_taux or None,
                            'reference_taux': dette.get('reference_taux'),
                            'commissions': dette.get('commissions'),
                            'grace_period_mois': dette.get('grace_period_mois'),
                            'frequence_remboursement': dette.get('frequence_remboursement'),
                            'modalites_remboursement': dette.get('modalites_remboursement'),
                            'element_don': dette.get('element_don'),
                            'type_financement': dette.get('type_financement'),
                            'statut': statut
                        }
                        
                        if update_dette(dette_id, data):
                            log_action("INSTRUMENTS_DETTE", dette_id, "UPDATE",
                                      old_values=dict(dette), new_values=data,
                                      user_id=get_current_user_id())
                            st.success("✅ Instrument mis à jour")
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de la mise à jour")
    else:
        st.info("📭 Aucun instrument à modifier")
