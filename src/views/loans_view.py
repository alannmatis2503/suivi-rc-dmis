"""
Vue Streamlit pour la gestion des prêts (CRUD complet)
Avec modification, échéancier et toutes les fonctionnalités
"""
import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.database import Database
import config


def show_loans_view():
    """Page de gestion des prêts"""
    
    st.title("💰 Gestion des Prêts")
    
    # Vérifier si on est en mode édition
    if st.session_state.get('edit_loan_id'):
        show_edit_loan_form(st.session_state['edit_loan_id'])
        if st.button("← Retour à la liste"):
            st.session_state['edit_loan_id'] = None
            st.rerun()
        return
    
    # Vérifier si on affiche l'échéancier
    if st.session_state.get('view_schedule_loan_id'):
        show_loan_schedule(st.session_state['view_schedule_loan_id'])
        if st.button("← Retour à la liste"):
            st.session_state['view_schedule_loan_id'] = None
            st.rerun()
        return
    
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
                st.markdown("---")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    if st.button("✏️ Modifier", key=f"edit_{loan_id}"):
                        st.session_state['edit_loan_id'] = loan_id
                        st.rerun()
                with col2:
                    if st.button("📅 Échéancier", key=f"schedule_{loan_id}"):
                        st.session_state['view_schedule_loan_id'] = loan_id
                        st.rerun()
                with col3:
                    if st.button("📊 Générer échéancier", key=f"gen_{loan_id}"):
                        generate_payment_schedule(loan_id)
                with col4:
                    if st.button("🗑️ Supprimer", type="secondary", key=f"del_{loan_id}"):
                        st.session_state[f'confirm_delete_{loan_id}'] = True
                
                # Confirmation suppression
                if st.session_state.get(f'confirm_delete_{loan_id}'):
                    st.warning(f"⚠️ Confirmer suppression du prêt #{loan_id} ?")
                    c1, c2 = st.columns(2)
                    with c1:
                        if st.button("✅ Oui", key=f"yes_{loan_id}"):
                            try:
                                with Database() as db_del:
                                    db_del.execute("DELETE FROM payment_schedule WHERE loan_id = ?", (loan_id,))
                                    db_del.execute("DELETE FROM loans WHERE id = ?", (loan_id,))
                                    db_del.connection.commit()
                                st.success("✅ Prêt supprimé")
                                del st.session_state[f'confirm_delete_{loan_id}']
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Erreur: {e}")
                    with c2:
                        if st.button("❌ Non", key=f"no_{loan_id}"):
                            del st.session_state[f'confirm_delete_{loan_id}']
                            st.rerun()


def show_new_loan_form():
    """Formulaire de création d'un nouveau prêt"""
    
    st.subheader("Enregistrer un nouveau prêt")
    
    with Database() as db:
        # Récupérer les pays et créanciers
        countries = db.fetchall("SELECT id, name_fr FROM countries ORDER BY name_fr")
        creditors = db.fetchall("SELECT id, name FROM creditors ORDER BY name")
        currencies = db.fetchall("SELECT code, name FROM currencies ORDER BY code")
    
    # Créer des dictionnaires pour le mapping
    countries_dict = {c['id']: c['name_fr'] for c in countries}
    creditors_dict = {c['id']: c['name'] for c in creditors}
    currencies_dict = {c['code']: c['name'] for c in currencies}
    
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
                list(countries_dict.keys()) if countries else [],
                format_func=lambda x: countries_dict.get(x, "") if countries else ""
            )
            
            creditor_id = st.selectbox(
                "Créancier *",
                list(creditors_dict.keys()) if creditors else [None],
                format_func=lambda x: creditors_dict.get(x, "Aucun créancier") if creditors and x else "Aucun créancier"
            )
            
            currency_code = st.selectbox(
                "Devise *",
                list(currencies_dict.keys()) if currencies else [],
                format_func=lambda x: f"{x} - {currencies_dict.get(x, '')}" if currencies else x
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


def show_edit_loan_form(loan_id: int):
    """Formulaire de modification d'un prêt"""
    
    st.subheader(f"✏️ Modifier le prêt #{loan_id}")
    
    with Database() as db:
        # Récupérer les données actuelles
        loan = db.fetchone("SELECT * FROM loans WHERE id = ?", (loan_id,))
        if not loan:
            st.error("Prêt non trouvé")
            return
        
        loan_dict = dict(loan)
        
        # Récupérer les listes pour les selectbox
        countries = db.fetchall("SELECT id, name_fr FROM countries ORDER BY name_fr")
        creditors = db.fetchall("SELECT id, name FROM creditors ORDER BY name")
        currencies = db.fetchall("SELECT code, name FROM currencies ORDER BY code")
    
    # Créer des dictionnaires pour le mapping
    countries_dict = {c['id']: c['name_fr'] for c in countries}
    countries_keys = list(countries_dict.keys())
    creditors_dict = {c['id']: c['name'] for c in creditors}
    creditors_keys = list(creditors_dict.keys())
    currencies_dict = {c['code']: c['name'] for c in currencies}
    currencies_keys = list(currencies_dict.keys())
    
    with st.form("edit_loan_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            loan_reference = st.text_input(
                "Référence du prêt *",
                value=loan_dict.get('loan_reference', ''),
                help="Identifiant unique du prêt"
            )
            
            current_country_idx = countries_keys.index(loan_dict['country_id']) if loan_dict.get('country_id') in countries_keys else 0
            country_id = st.selectbox(
                "Pays emprunteur *",
                countries_keys,
                index=current_country_idx,
                format_func=lambda x: countries_dict.get(x, "")
            )
            
            current_creditor_idx = creditors_keys.index(loan_dict['creditor_id']) if loan_dict.get('creditor_id') in creditors_keys else 0
            creditor_id = st.selectbox(
                "Créancier *",
                creditors_keys if creditors else [None],
                index=current_creditor_idx if creditors else 0,
                format_func=lambda x: creditors_dict.get(x, "Aucun") if x else "Aucun"
            )
            
            current_currency_idx = currencies_keys.index(loan_dict['currency_code']) if loan_dict.get('currency_code') in currencies_keys else 0
            currency_code = st.selectbox(
                "Devise *",
                currencies_keys,
                index=current_currency_idx,
                format_func=lambda x: f"{x} - {currencies_dict.get(x, '')}"
            )
            
            principal_amount = st.number_input(
                "Montant principal *",
                min_value=0.0,
                value=float(loan_dict.get('principal_amount', 0) or 0),
                step=1000.0,
                format="%.2f"
            )
        
        with col2:
            interest_rate = st.number_input(
                "Taux d'intérêt (%)",
                min_value=0.0,
                max_value=100.0,
                value=float(loan_dict.get('interest_rate', 0) or 0),
                step=0.1,
                format="%.2f"
            )
            
            interest_types = ["fixed", "variable"]
            current_interest_idx = interest_types.index(loan_dict['interest_type']) if loan_dict.get('interest_type') in interest_types else 0
            interest_type = st.selectbox(
                "Type de taux",
                interest_types,
                index=current_interest_idx,
                format_func=lambda x: "Fixe" if x == "fixed" else "Variable"
            )
            
            # Parsing des dates
            contract_date_val = loan_dict.get('contract_date')
            if contract_date_val and isinstance(contract_date_val, str):
                contract_date_val = datetime.strptime(contract_date_val, '%Y-%m-%d').date()
            elif not contract_date_val:
                contract_date_val = date.today()
            
            contract_date = st.date_input("Date de signature *", value=contract_date_val)
            
            maturity_date_val = loan_dict.get('maturity_date')
            if maturity_date_val and isinstance(maturity_date_val, str):
                maturity_date_val = datetime.strptime(maturity_date_val, '%Y-%m-%d').date()
            
            maturity_date = st.date_input("Date d'échéance finale", value=maturity_date_val)
            
            grace_period = st.number_input(
                "Période de grâce (mois)",
                min_value=0,
                max_value=120,
                value=int(loan_dict.get('grace_period_months', 0) or 0)
            )
            
            statuses = ["pending", "active", "completed", "cancelled"]
            current_status_idx = statuses.index(loan_dict['status']) if loan_dict.get('status') in statuses else 0
            status = st.selectbox("Statut", statuses, index=current_status_idx)
        
        notes = st.text_area("Notes", value=loan_dict.get('notes', '') or '')
        
        submitted = st.form_submit_button("💾 Enregistrer les modifications", type="primary")
        
        if submitted:
            try:
                with Database() as db:
                    query = """
                        UPDATE loans SET
                            loan_reference = ?, country_id = ?, creditor_id = ?,
                            currency_code = ?, principal_amount = ?, interest_rate = ?,
                            interest_type = ?, contract_date = ?, maturity_date = ?,
                            grace_period_months = ?, status = ?, notes = ?,
                            updated_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """
                    db.execute(query, (
                        loan_reference, country_id, creditor_id, currency_code,
                        principal_amount, interest_rate, interest_type,
                        contract_date.isoformat(),
                        maturity_date.isoformat() if maturity_date else None,
                        grace_period, status, notes, loan_id
                    ))
                    db.connection.commit()
                
                st.success(f"✅ Prêt {loan_reference} modifié avec succès!")
                st.session_state['edit_loan_id'] = None
                st.rerun()
            except Exception as e:
                st.error(f"❌ Erreur: {e}")


def show_loan_schedule(loan_id: int):
    """Afficher l'échéancier d'un prêt"""
    
    st.subheader(f"📅 Échéancier du prêt #{loan_id}")
    
    with Database() as db:
        # Récupérer les infos du prêt
        loan = db.fetchone("""
            SELECT l.*, c.name_fr as pays, cr.name as creancier
            FROM loans l
            LEFT JOIN countries c ON l.country_id = c.id
            LEFT JOIN creditors cr ON l.creditor_id = cr.id
            WHERE l.id = ?
        """, (loan_id,))
        
        if not loan:
            st.error("Prêt non trouvé")
            return
        
        loan_dict = dict(loan)
        
        # Afficher les infos du prêt
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Référence", loan_dict.get('loan_reference', 'N/A'))
        with col2:
            amount = loan_dict.get('principal_amount', 0) or 0
            st.metric("Montant", f"{amount:,.0f} {loan_dict.get('currency_code', '')}")
        with col3:
            st.metric("Taux", f"{loan_dict.get('interest_rate', 0)}%")
        
        st.markdown("---")
        
        # Récupérer l'échéancier
        schedule = db.fetchall("""
            SELECT * FROM payment_schedule
            WHERE loan_id = ?
            ORDER BY due_date
        """, (loan_id,))
    
    if not schedule:
        st.info("Aucun échéancier généré pour ce prêt.")
        if st.button("📊 Générer l'échéancier maintenant"):
            generate_payment_schedule(loan_id)
        return
    
    df = pd.DataFrame([dict(s) for s in schedule])
    
    # Statistiques de l'échéancier
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Nombre d'échéances", len(df))
    with col2:
        total_principal = df['principal_due'].sum() if 'principal_due' in df else 0
        st.metric("Total principal", f"{total_principal:,.0f}")
    with col3:
        total_interest = df['interest_due'].sum() if 'interest_due' in df else 0
        st.metric("Total intérêts", f"{total_interest:,.0f}")
    with col4:
        total = total_principal + total_interest
        st.metric("Total service", f"{total:,.0f}")
    
    # Afficher le tableau
    st.dataframe(
        df,
        use_container_width=True,
        column_config={
            "id": None,
            "loan_id": None,
            "due_date": st.column_config.DateColumn("Date échéance"),
            "principal_due": st.column_config.NumberColumn("Principal", format="%.2f"),
            "interest_due": st.column_config.NumberColumn("Intérêts", format="%.2f"),
            "total_due": st.column_config.NumberColumn("Total", format="%.2f"),
            "status": "Statut"
        }
    )
    
    # Graphique de l'échéancier
    if len(df) > 0:
        import plotly.graph_objects as go
        
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Principal', x=df['due_date'], y=df['principal_due']))
        fig.add_trace(go.Bar(name='Intérêts', x=df['due_date'], y=df['interest_due']))
        fig.update_layout(
            title='Échéancier de remboursement',
            barmode='stack',
            xaxis_title='Date',
            yaxis_title='Montant'
        )
        st.plotly_chart(fig, use_container_width=True)


def generate_payment_schedule(loan_id: int):
    """Générer l'échéancier d'un prêt"""
    from datetime import timedelta
    
    with Database() as db:
        loan = db.fetchone("SELECT * FROM loans WHERE id = ?", (loan_id,))
        
        if not loan:
            st.error("Prêt non trouvé")
            return
        
        loan_dict = dict(loan)
        
        principal = loan_dict.get('principal_amount', 0) or 0
        interest_rate = loan_dict.get('interest_rate', 0) or 0
        contract_date_str = loan_dict.get('contract_date')
        maturity_date_str = loan_dict.get('maturity_date')
        grace_period = loan_dict.get('grace_period_months', 0) or 0
        
        if not contract_date_str or not maturity_date_str:
            st.error("Les dates de contrat et d'échéance sont requises pour générer l'échéancier")
            return
        
        # Parser les dates
        if isinstance(contract_date_str, str):
            contract_date = datetime.strptime(contract_date_str, '%Y-%m-%d').date()
        else:
            contract_date = contract_date_str
        
        if isinstance(maturity_date_str, str):
            maturity_date = datetime.strptime(maturity_date_str, '%Y-%m-%d').date()
        else:
            maturity_date = maturity_date_str
        
        # Calculer le nombre de périodes (mensuel)
        months_diff = (maturity_date.year - contract_date.year) * 12 + (maturity_date.month - contract_date.month)
        
        if months_diff <= 0:
            st.error("La date d'échéance doit être postérieure à la date de contrat")
            return
        
        # Nombre de périodes de remboursement (après grâce)
        repayment_periods = max(1, months_diff - grace_period)
        
        # Calculer les montants
        monthly_principal = principal / repayment_periods
        monthly_rate = (interest_rate / 100) / 12
        
        # Supprimer l'ancien échéancier
        db.execute("DELETE FROM payment_schedule WHERE loan_id = ?", (loan_id,))
        
        # Générer les échéances
        remaining_principal = principal
        
        for i in range(months_diff):
            current_date = contract_date + timedelta(days=30 * (i + 1))
            
            if i < grace_period:
                # Pendant la période de grâce : intérêts seulement
                interest_due = remaining_principal * monthly_rate
                principal_due = 0
            else:
                # Période de remboursement
                interest_due = remaining_principal * monthly_rate
                principal_due = monthly_principal
                remaining_principal -= principal_due
            
            total_due = principal_due + interest_due
            
            db.execute("""
                INSERT INTO payment_schedule (loan_id, due_date, principal_due, interest_due, total_due, status)
                VALUES (?, ?, ?, ?, ?, 'pending')
            """, (loan_id, current_date.isoformat(), principal_due, interest_due, total_due))
        
        db.connection.commit()
        
        st.success(f"✅ Échéancier généré avec {months_diff} échéances!")
        st.rerun()


if __name__ == "__main__":
    show_loans_view()
