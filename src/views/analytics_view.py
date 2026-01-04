"""
Vue Streamlit pour les analyses et requêtes personnalisées
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.database import Database
import config

def show_analytics_view():
    """Page d'analyses et requêtes"""
    
    st.title("📊 Analyses et Requêtes")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "🌍 Analyse par pays",
        "💰 Analyse par créancier",
        "📈 Évolution temporelle",
        "🔍 Requête personnalisée"
    ])
    
    with tab1:
        show_country_analysis()
    
    with tab2:
        show_creditor_analysis()
    
    with tab3:
        show_temporal_analysis()
    
    with tab4:
        show_custom_query()


def show_country_analysis():
    """Analyse par pays"""
    
    st.subheader("Analyse de la dette par pays")
    
    with Database() as db:
        countries = db.fetchall("SELECT id, code_iso3 as code, name_fr FROM countries ORDER BY name_fr")
    
    # Créer un dictionnaire pour le mapping
    countries_dict = {c['code']: c['name_fr'] for c in countries}
    countries_id_dict = {c['code']: c['id'] for c in countries}
    
    # Sélection du/des pays
    selected_countries = st.multiselect(
        "Sélectionner un ou plusieurs pays",
        list(countries_dict.keys()),
        format_func=lambda x: countries_dict.get(x, x)
    )
    
    if not selected_countries:
        st.info("👆 Sélectionnez au moins un pays pour voir les analyses")
        return
    
    # Obtenir les IDs des pays sélectionnés
    selected_country_ids = [countries_id_dict.get(code) for code in selected_countries if code in countries_id_dict]
    
    if not selected_country_ids:
        st.warning("Pays non trouvés")
        return
    
    with Database() as db:
        # Requête pour obtenir les données du/des pays
        placeholders = ','.join(['?' for _ in selected_country_ids])
        query = f"""
            SELECT 
                c.name_fr as pays,
                l.currency_code,
                cr.type as type_creancier,
                COUNT(l.id) as nb_prets,
                SUM(l.principal_amount) as total_principal,
                AVG(l.interest_rate) as taux_moyen,
                l.status
            FROM loans l
            JOIN countries c ON l.country_id = c.id
            LEFT JOIN creditors cr ON l.creditor_id = cr.id
            WHERE c.id IN ({placeholders})
            GROUP BY c.name_fr, l.currency_code, cr.type, l.status
        """
        
        data = db.fetchall(query, tuple(selected_country_ids))
    
    if not data:
        st.warning("Aucune donnée disponible pour les pays sélectionnés")
        return
    
    df = pd.DataFrame([dict(d) for d in data])
    
    # Métriques globales
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Nombre de prêts", df['nb_prets'].sum())
    with col2:
        st.metric("Dette totale", f"{df['total_principal'].sum():,.0f}")
    with col3:
        st.metric("Taux moyen", f"{df['taux_moyen'].mean():.2f}%")
    with col4:
        active_loans = df[df['status'] == 'active']['nb_prets'].sum()
        st.metric("Prêts actifs", active_loans)
    
    st.markdown("---")
    
    # Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Répartition par type de créancier")
        if 'type_creancier' in df.columns:
            creditor_data = df.groupby('type_creancier')['total_principal'].sum().reset_index()
            fig = px.pie(
                creditor_data,
                values='total_principal',
                names='type_creancier',
                title='Dette par type de créancier'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Répartition par devise")
        currency_data = df.groupby('currency_code')['total_principal'].sum().reset_index()
        fig = px.bar(
            currency_data,
            x='currency_code',
            y='total_principal',
            title='Dette par devise'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Si plusieurs pays, comparer
    if len(selected_countries) > 1:
        st.subheader("Comparaison entre pays")
        country_comparison = df.groupby('pays').agg({
            'nb_prets': 'sum',
            'total_principal': 'sum',
            'taux_moyen': 'mean'
        }).reset_index()
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Nombre de prêts',
            x=country_comparison['pays'],
            y=country_comparison['nb_prets'],
            yaxis='y',
            offsetgroup=1
        ))
        fig.add_trace(go.Bar(
            name='Dette totale',
            x=country_comparison['pays'],
            y=country_comparison['total_principal'],
            yaxis='y2',
            offsetgroup=2
        ))
        
        fig.update_layout(
            title='Comparaison multi-pays',
            yaxis=dict(title='Nombre de prêts'),
            yaxis2=dict(title='Dette totale', overlaying='y', side='right'),
            barmode='group'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Tableau détaillé
    st.subheader("Détails par pays")
    st.dataframe(df, use_container_width=True)


def show_creditor_analysis():
    """Analyse par créancier"""
    
    st.subheader("Analyse de la dette par créancier")
    
    with Database() as db:
        query = """
            SELECT 
                cr.name as creancier,
                cr.type,
                COUNT(l.id) as nb_prets,
                SUM(l.principal_amount) as total_principal,
                AVG(l.interest_rate) as taux_moyen,
                GROUP_CONCAT(DISTINCT c.name_fr) as pays_emprunteurs
            FROM creditors cr
            LEFT JOIN loans l ON cr.id = l.creditor_id
            LEFT JOIN countries c ON l.country_id = c.id
            GROUP BY cr.id, cr.name, cr.type
            HAVING nb_prets > 0
            ORDER BY total_principal DESC
        """
        
        data = db.fetchall(query)
    
    if not data:
        st.info("Aucune donnée de prêt disponible")
        return
    
    df = pd.DataFrame([dict(d) for d in data])
    
    # Top créanciers
    st.subheader("Top 10 créanciers par montant")
    top10 = df.nlargest(10, 'total_principal')
    
    fig = px.bar(
        top10,
        x='creancier',
        y='total_principal',
        color='type',
        title='Top 10 créanciers',
        labels={'total_principal': 'Montant total', 'creancier': 'Créancier'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Répartition par type
    col1, col2 = st.columns(2)
    
    with col1:
        type_data = df.groupby('type').agg({
            'nb_prets': 'sum',
            'total_principal': 'sum'
        }).reset_index()
        
        fig = px.pie(
            type_data,
            values='total_principal',
            names='type',
            title='Dette par type de créancier'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.scatter(
            df,
            x='nb_prets',
            y='total_principal',
            color='type',
            size='taux_moyen',
            hover_data=['creancier'],
            title='Nombre de prêts vs Montant'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Tableau détaillé
    st.subheader("Liste détaillée des créanciers")
    st.dataframe(
        df,
        use_container_width=True,
        column_config={
            "total_principal": st.column_config.NumberColumn(
                "Montant total",
                format="%.2f"
            ),
            "taux_moyen": st.column_config.NumberColumn(
                "Taux moyen (%)",
                format="%.2f"
            )
        }
    )


def show_temporal_analysis():
    """Analyse de l'évolution temporelle"""
    
    st.subheader("Évolution temporelle de la dette")
    
    # Filtres
    col1, col2 = st.columns(2)
    with col1:
        start_year = st.number_input("Année de début", min_value=2000, max_value=2030, value=2020)
    with col2:
        end_year = st.number_input("Année de fin", min_value=2000, max_value=2030, value=2024)
    
    with Database() as db:
        query = """
            SELECT 
                strftime('%Y', l.contract_date) as annee,
                strftime('%Y-%m', l.contract_date) as mois,
                COUNT(l.id) as nb_prets,
                SUM(l.principal_amount) as total_principal,
                c.name_fr as pays
            FROM loans l
            JOIN countries c ON l.country_id = c.id
            WHERE strftime('%Y', l.contract_date) BETWEEN ? AND ?
            GROUP BY annee, mois, pays
            ORDER BY mois
        """
        
        data = db.fetchall(query, (str(start_year), str(end_year)))
    
    if not data:
        st.warning("Aucune donnée pour la période sélectionnée")
        return
    
    df = pd.DataFrame([dict(d) for d in data])
    
    # Évolution mensuelle
    st.subheader("Évolution mensuelle des nouveaux prêts")
    monthly_data = df.groupby('mois').agg({
        'nb_prets': 'sum',
        'total_principal': 'sum'
    }).reset_index()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly_data['mois'],
        y=monthly_data['nb_prets'],
        mode='lines+markers',
        name='Nombre de prêts',
        yaxis='y'
    ))
    fig.add_trace(go.Scatter(
        x=monthly_data['mois'],
        y=monthly_data['total_principal'],
        mode='lines+markers',
        name='Montant total',
        yaxis='y2'
    ))
    
    fig.update_layout(
        title='Évolution mensuelle',
        xaxis_title='Mois',
        yaxis=dict(title='Nombre de prêts'),
        yaxis2=dict(title='Montant', overlaying='y', side='right'),
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Évolution par pays
    st.subheader("Évolution par pays")
    fig = px.line(
        df,
        x='mois',
        y='total_principal',
        color='pays',
        title='Dette cumulée par pays'
    )
    st.plotly_chart(fig, use_container_width=True)


def show_custom_query():
    """Constructeur de requêtes personnalisées"""
    
    st.subheader("Requête personnalisée")
    
    st.info("💡 Construisez votre propre requête SQL ou utilisez le générateur")
    
    # Générateur simple
    with st.expander("🛠️ Générateur de requête simple", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            select_table = st.selectbox(
                "Table principale",
                ["loans", "creditors", "payment_schedule", "payments", "exchange_rates"]
            )
            
            groupby_field = st.selectbox(
                "Grouper par",
                ["Aucun", "pays", "créancier", "devise", "année", "statut"]
            )
        
        with col2:
            aggregate_func = st.selectbox(
                "Fonction d'agrégation",
                ["COUNT", "SUM", "AVG", "MIN", "MAX"]
            )
            
            aggregate_field = st.selectbox(
                "Champ à agréger",
                ["principal_amount", "interest_rate", "id"]
            )
        
        if st.button("🔍 Générer et exécuter"):
            # Construction de la requête
            if select_table == "loans":
                base_query = """
                    SELECT 
                        c.name_fr as pays,
                        cr.name as creancier,
                        l.currency_code as devise,
                        strftime('%Y', l.contract_date) as annee,
                        l.status as statut,
                        {aggregate}(l.{field}) as resultat
                    FROM loans l
                    JOIN countries c ON l.country_id = c.id
                    LEFT JOIN creditors cr ON l.creditor_id = cr.id
                """
                
                if groupby_field != "Aucun":
                    base_query += f" GROUP BY {groupby_field}"
                
                query = base_query.format(
                    aggregate=aggregate_func,
                    field=aggregate_field
                )
                
                try:
                    with Database() as db:
                        results = db.fetchall(query)
                    
                    if results:
                        df = pd.DataFrame([dict(r) for r in results])
                        st.success(f"✅ {len(df)} résultat(s) trouvé(s)")
                        st.dataframe(df, use_container_width=True)
                        
                        # Option d'export
                        csv = df.to_csv(index=False)
                        st.download_button(
                            "📥 Télécharger en CSV",
                            csv,
                            "resultats_requete.csv",
                            "text/csv"
                        )
                    else:
                        st.warning("Aucun résultat")
                
                except Exception as e:
                    st.error(f"❌ Erreur: {e}")
    
    # Requête SQL brute
    with st.expander("⚡ Éditeur SQL avancé"):
        st.warning("⚠️ Attention : seules les requêtes SELECT sont autorisées")
        
        sql_query = st.text_area(
            "Saisissez votre requête SQL",
            height=200,
            placeholder="""SELECT 
    c.name_fr as pays,
    COUNT(l.id) as nb_prets,
    SUM(l.principal_amount) as total
FROM loans l
JOIN countries c ON l.country_id = c.id
GROUP BY c.name_fr;"""
        )
        
        if st.button("▶️ Exécuter la requête"):
            if not sql_query.strip().upper().startswith("SELECT"):
                st.error("❌ Seules les requêtes SELECT sont autorisées")
                return
            
            try:
                with Database() as db:
                    results = db.fetchall(sql_query)
                
                if results:
                    df = pd.DataFrame([dict(r) for r in results])
                    st.success(f"✅ {len(df)} résultat(s)")
                    st.dataframe(df, use_container_width=True)
                    
                    csv = df.to_csv(index=False)
                    st.download_button(
                        "📥 Télécharger",
                        csv,
                        "resultats.csv",
                        "text/csv"
                    )
                else:
                    st.info("Aucun résultat")
            
            except Exception as e:
                st.error(f"❌ Erreur SQL: {e}")


if __name__ == "__main__":
    show_analytics_view()
