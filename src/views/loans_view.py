"""
Vue Streamlit pour la gestion des prêts (CRUD complet)
"""
import streamlit as st
import pandas as pd
from datetime import datetime, date
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.database import Database
import config

def show_loans_view():
    """Page de gestion des prêts"""
    
    st.title("💰 Gestion des Prêts")
    
    # Tabs pour organiser les fonctionnalités
    tab1, tab2, tab3 = st.tabs(["📋 Liste des prêts", "➕ Nouveau prêt", "🔍 Recherche avancée"])
    
    with tab1:
        show_loans_list()
    
    with tab2:
        show_new_loan_form()
    
    with tab3:
        show_loans_search()


def show_loans_list():
    """Afficher la liste des prêts"""
    
    st.subheader("Liste des prêts")
    
    with Database() as db:
        # Récupérer tous les prêts avec informations jointes
        query = """
            SELECT 
                l.id,
                l.loan_reference,
                c_country.name_fr as pays,
                cr.name as creancier,
                l.principal_amount,
                l.currency_code,
                l.interest_rate,
                l.contract_date,
                l.maturity_date,
                l.status
            FROM loans l
            LEFT JOIN countries c_country ON l.country_id = c_country.id
            LEFT JOIN creditors cr ON l.creditor_id = cr.id
            ORDER BY l.contract_date DESC
        """
        
        loans = db.fetchall(query)
        
        if not loans:
            st.info("Aucun prêt enregistré pour le moment")
            return
        
        # Convertir en DataFrame
        df = pd.DataFrame([dict(loan) for loan in loans])
        
        # Afficher les statistiques
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total prêts", len(df))
        with col2:
            total_amount = df['principal_amount'].sum()
            st.metric("Montant total", f"{total_amount:,.0f}")
        with col3:
            active_loans = len(df[df['status'] == 'active'])
            st.metric("Prêts actifs", active_loans)
        with col4:
            avg_rate = df['interest_rate'].mean()
            st.metric("Taux moyen", f"{avg_rate:.2f}%")
        
        st.markdown("---")
        
        # Filtres
        col1, col2, col3 = st.columns(3)
        with col1:
            filter_country = st.selectbox("Filtrer par pays", ["Tous"] + df['pays'].unique().tolist())
        with col2:
            filter_currency = st.selectbox("Filtrer par devise", ["Toutes"] + df['currency_code'].unique().tolist())
        with col3:
            filter_status = st.selectbox("Filtrer par statut", ["Tous", "active", "pending", "completed", "cancelled"])
        
        # Appliquer les filtres
        filtered_df = df.copy()
        if filter_country != "Tous":
            filtered_df = filtered_df[filtered_df['pays'] == filter_country]
        if filter_currency != "Toutes":
            filtered_df = filtered_df[filtered_df['currency_code'] == filter_currency]
        if filter_status != "Tous":
            filtered_df = filtered_df[filtered_df['status'] == filter_status]
        
        # Afficher le tableau
        st.dataframe(
            filtered_df,
            use_container_width=True,
            height=400,
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "loan_reference": "Référence",
                "pays": "Pays",
                "creancier": "Créancier",
                "principal_amount": st.column_config.NumberColumn(
                    "Montant",
                    format="%.2f"
                ),
                "currency_code": "Devise",
                "interest_rate": st.column_config.NumberColumn(
                    "Taux (%)",
                    format="%.2f"
                ),
                "contract_date": st.column_config.DateColumn("Date contrat"),
                "maturity_date": st.column_config.DateColumn("Date échéance"),
                "status": "Statut"
            }
        )
        
        # Actions sur les prêts sélectionnés
        if len(filtered_df) > 0:
            selected_loan_id = st.selectbox(
                "Sélectionner un prêt pour voir les détails:",
                filtered_df['id'].tolist(),
                format_func=lambda x: f"#{x} - {filtered_df[filtered_df['id']==x]['loan_reference'].values[0]}"
            )
            
            if selected_loan_id:
                show_loan_details(selected_loan_id)


def show_loan_details(loan_id: int):
    """Afficher les détails d'un prêt"""
    
    with st.expander("📄 Détails du prêt", expanded=True):
        with Database() as db:
            query = """
                SELECT 
                    l.*,
                    c.name_fr as pays_nom,
                    cr.name as creancier_nom,
                    cr.type as creancier_type
                FROM loans l
                LEFT JOIN countries c ON l.country_id = c.id
                LEFT JOIN creditors cr ON l.creditor_id = cr.id
                WHERE l.id = ?
            """
            loan = db.fetchone(query, (loan_id,))
            
            if loan:
                loan_dict = dict(loan)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Informations générales**")
                    st.text(f"Référence: {loan_dict['loan_reference']}")
                    st.text(f"Pays: {loan_dict['pays_nom']}")
                    st.text(f"Créancier: {loan_dict['creancier_nom']}")
                    st.text(f"Type créancier: {loan_dict['creancier_type']}")
                    st.text(f"Statut: {loan_dict['status']}")
                
                with col2:
                    st.write("**Informations financières**")
                    st.text(f"Montant: {loan_dict['principal_amount']:,.2f} {loan_dict['currency_code']}")
                    st.text(f"Taux d'intérêt: {loan_dict['interest_rate']}%")
                    st.text(f"Type de taux: {loan_dict['interest_type']}")
                    st.text(f"Date contrat: {loan_dict['contract_date']}")
                    st.text(f"Date échéance: {loan_dict['maturity_date']}")
                
                # Actions
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("✏️ Modifier"):
                        st.session_state['edit_loan_id'] = loan_id
                        st.rerun()
                with col2:
                    if st.button("📅 Voir l'échéancier"):
                        st.info("Fonctionnalité à venir")
                with col3:
                    if st.button("🗑️ Supprimer", type="secondary"):
                        if st.checkbox(f"Confirmer la suppression du prêt #{loan_id}"):
                            try:
                                with Database() as db_del:
                                    db_del.execute("DELETE FROM loans WHERE id = ?", (loan_id,))
                                    db_del.commit()
                                st.success("✅ Prêt supprimé")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Erreur: {e}")


def show_new_loan_form():
    """Formulaire de création d'un nouveau prêt"""
    
    st.subheader("Enregistrer un nouveau prêt")
    
    with Database() as db:
        # Récupérer les pays et créanciers
        countries = db.fetchall("SELECT id, name_fr FROM countries ORDER BY name_fr")
        creditors = db.fetchall("SELECT id, name FROM creditors ORDER BY name")
        currencies = db.fetchall("SELECT code, name FROM currencies ORDER BY code")
    
    with st.form("new_loan_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            loan_reference = st.text_input(
                "Référence du prêt *",
                placeholder="ex: LOAN-2024-001",
                help="Identifiant unique du prêt"
            )
            
            country_id = st.selectbox(
                "Pays emprunteur *",
                [c['id'] for c in countries],
                format_func=lambda x: dict(countries)[x]['name_fr'] if countries else ""
            )
            
            creditor_id = st.selectbox(
                "Créancier *",
                [c['id'] for c in creditors] if creditors else [None],
                format_func=lambda x: dict(creditors)[x]['name'] if creditors and x else "Aucun créancier"
            )
            
            currency_code = st.selectbox(
                "Devise *",
                [c['code'] for c in currencies],
                format_func=lambda x: f"{x} - {dict(currencies)[x]['name']}" if currencies else x
            )
            
            principal_amount = st.number_input(
                "Montant principal *",
                min_value=0.0,
                step=1000.0,
                format="%.2f"
            )
        
        with col2:
            interest_rate = st.number_input(
                "Taux d'intérêt (%)",
                min_value=0.0,
                max_value=100.0,
                step=0.1,
                format="%.2f"
            )
            
            interest_type = st.selectbox(
                "Type de taux",
                ["fixed", "variable"],
                format_func=lambda x: "Fixe" if x == "fixed" else "Variable"
            )
            
            contract_date = st.date_input(
                "Date de signature *",
                value=date.today()
            )
            
            maturity_date = st.date_input(
                "Date d'échéance finale",
                value=None
            )
            
            grace_period = st.number_input(
                "Période de grâce (mois)",
                min_value=0,
                max_value=120,
                value=0
            )
            
            status = st.selectbox(
                "Statut",
                ["pending", "active", "completed", "cancelled"],
                index=1
            )
        
        notes = st.text_area(
            "Notes / Commentaires",
            placeholder="Informations supplémentaires sur le prêt..."
        )
        
        submitted = st.form_submit_button("💾 Enregistrer le prêt", type="primary")
        
        if submitted:
            # Validation
            if not loan_reference or not principal_amount:
                st.error("❌ Veuillez remplir tous les champs obligatoires (*)")
                return
            
            try:
                with Database() as db:
                    query = """
                        INSERT INTO loans (
                            loan_reference, country_id, creditor_id, currency_code,
                            principal_amount, interest_rate, interest_type,
                            contract_date, maturity_date, grace_period_months,
                            status, notes
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """
                    
                    db.execute(query, (
                        loan_reference,
                        country_id,
                        creditor_id,
                        currency_code,
                        principal_amount,
                        interest_rate,
                        interest_type,
                        contract_date.isoformat(),
                        maturity_date.isoformat() if maturity_date else None,
                        grace_period,
                        status,
                        notes
                    ))
                    db.commit()
                
                st.success(f"✅ Prêt {loan_reference} enregistré avec succès!")
                st.balloons()
                
            except Exception as e:
                st.error(f"❌ Erreur lors de l'enregistrement: {e}")


def show_loans_search():
    """Recherche avancée de prêts"""
    
    st.subheader("Recherche avancée")
    
    # Critères de recherche
    search_ref = st.text_input("Rechercher par référence")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        min_amount = st.number_input("Montant minimum", min_value=0.0, value=0.0)
    with col2:
        max_amount = st.number_input("Montant maximum", min_value=0.0, value=0.0)
    with col3:
        search_currency = st.text_input("Devise")
    
    if st.button("🔍 Rechercher"):
        with Database() as db:
            query = """
                SELECT 
                    l.loan_reference,
                    c.name_fr as pays,
                    cr.name as creancier,
                    l.principal_amount,
                    l.currency_code,
                    l.interest_rate,
                    l.contract_date,
                    l.status
                FROM loans l
                LEFT JOIN countries c ON l.country_id = c.id
                LEFT JOIN creditors cr ON l.creditor_id = cr.id
                WHERE 1=1
            """
            
            params = []
            
            if search_ref:
                query += " AND l.loan_reference LIKE ?"
                params.append(f"%{search_ref}%")
            
            if min_amount > 0:
                query += " AND l.principal_amount >= ?"
                params.append(min_amount)
            
            if max_amount > 0:
                query += " AND l.principal_amount <= ?"
                params.append(max_amount)
            
            if search_currency:
                query += " AND l.currency_code = ?"
                params.append(search_currency)
            
            results = db.fetchall(query, tuple(params))
            
            if results:
                df = pd.DataFrame([dict(r) for r in results])
                st.write(f"**{len(df)} résultat(s) trouvé(s)**")
                st.dataframe(df, use_container_width=True)
            else:
                st.info("Aucun résultat trouvé")


if __name__ == "__main__":
    show_loans_view()
