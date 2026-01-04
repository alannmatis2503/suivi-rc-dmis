"""
Vue Streamlit pour la gestion des créanciers
"""
import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.database import Database
import config

def show_creditors_view():
    """Page de gestion des créanciers"""
    
    st.title("🏦 Gestion des Créanciers")
    
    tab1, tab2 = st.tabs(["📋 Liste des créanciers", "➕ Nouveau créancier"])
    
    with tab1:
        show_creditors_list()
    
    with tab2:
        show_new_creditor_form()


def show_creditors_list():
    """Afficher la liste des créanciers"""
    
    st.subheader("Liste des créanciers")
    
    with Database() as db:
        query = """
            SELECT 
                cr.id,
                cr.code,
                cr.name,
                cr.type,
                c.name_fr as pays,
                COUNT(l.id) as nb_prets
            FROM creditors cr
            LEFT JOIN countries c ON cr.country_code = c.code
            LEFT JOIN loans l ON cr.id = l.creditor_id
            GROUP BY cr.id, cr.code, cr.name, cr.type, c.name_fr
            ORDER BY cr.name
        """
        
        creditors = db.fetchall(query)
        
        if not creditors:
            st.info("Aucun créancier enregistré")
            return
        
        df = pd.DataFrame([dict(c) for c in creditors])
        
        # Statistiques
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total créanciers", len(df))
        with col2:
            bilateral = len(df[df['type'] == 'bilateral'])
            st.metric("Bilatéraux", bilateral)
        with col3:
            multilateral = len(df[df['type'] == 'multilateral'])
            st.metric("Multilatéraux", multilateral)
        
        st.markdown("---")
        
        # Filtre par type
        filter_type = st.selectbox(
            "Filtrer par type",
            ["Tous", "bilateral", "multilateral", "commercial", "supplier"]
        )
        
        filtered_df = df if filter_type == "Tous" else df[df['type'] == filter_type]
        
        st.dataframe(
            filtered_df,
            use_container_width=True,
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "code": "Code",
                "name": "Nom",
                "type": "Type",
                "pays": "Pays",
                "nb_prets": st.column_config.NumberColumn("Nombre de prêts", width="small")
            }
        )
        
        # Modification/suppression
        if len(filtered_df) > 0:
            selected_id = st.selectbox(
                "Sélectionner un créancier:",
                filtered_df['id'].tolist(),
                format_func=lambda x: f"{filtered_df[filtered_df['id']==x]['name'].values[0]}"
            )
            
            if selected_id:
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✏️ Modifier"):
                        st.session_state['edit_creditor_id'] = selected_id
                        st.info("Fonctionnalité à venir")
                with col2:
                    if st.button("🗑️ Supprimer", type="secondary"):
                        # Vérifier les prêts liés
                        nb_loans = filtered_df[filtered_df['id'] == selected_id]['nb_prets'].values[0]
                        if nb_loans > 0:
                            st.warning(f"⚠️ Ce créancier a {nb_loans} prêt(s) associé(s). Suppression impossible.")
                        else:
                            if st.checkbox("Confirmer la suppression"):
                                with Database() as db_del:
                                    db_del.execute("DELETE FROM creditors WHERE id = ?", (selected_id,))
                                    db_del.commit()
                                st.success("✅ Créancier supprimé")
                                st.rerun()


def show_new_creditor_form():
    """Formulaire de création d'un nouveau créancier"""
    
    st.subheader("Enregistrer un nouveau créancier")
    
    with Database() as db:
        countries = db.fetchall("SELECT code, name_fr FROM countries ORDER BY name_fr")
    
    with st.form("new_creditor_form"):
        code = st.text_input(
            "Code du créancier *",
            placeholder="ex: BAD, FMI, BM",
            help="Code court unique"
        )
        
        name = st.text_input(
            "Nom complet *",
            placeholder="ex: Banque Africaine de Développement"
        )
        
        creditor_type = st.selectbox(
            "Type de créancier *",
            ["bilateral", "multilateral", "commercial", "supplier"],
            format_func=lambda x: {
                "bilateral": "Bilatéral",
                "multilateral": "Multilatéral",
                "commercial": "Commercial",
                "supplier": "Fournisseur"
            }.get(x, x)
        )
        
        country_code = st.selectbox(
            "Pays d'origine",
            [None] + [c['code'] for c in countries],
            format_func=lambda x: dict(countries).get(x, {}).get('name_fr', 'Non spécifié') if x else 'Non spécifié'
        )
        
        submitted = st.form_submit_button("💾 Enregistrer", type="primary")
        
        if submitted:
            if not code or not name:
                st.error("❌ Code et nom sont obligatoires")
                return
            
            try:
                with Database() as db:
                    query = """
                        INSERT INTO creditors (code, name, type, country_code)
                        VALUES (?, ?, ?, ?)
                    """
                    db.execute(query, (code, name, creditor_type, country_code))
                    db.commit()
                
                st.success(f"✅ Créancier {name} enregistré!")
                
            except Exception as e:
                st.error(f"❌ Erreur: {e}")


if __name__ == "__main__":
    show_creditors_view()
