"""
Script pour peupler la base avec des données de test
"""
import sys
import os
from datetime import datetime, timedelta
import random

# Ajouter le chemin racine
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import init_database
from models.queries import (
    insert_creancier, insert_dette, insert_echeance, 
    insert_decaissement, insert_arriere, insert_garantie,
    insert_restructuration, get_all_creanciers, get_all_dettes
)


def main():
    print("=" * 50)
    print("🧪 Insertion des données de test")
    print("=" * 50)
    
    # Initialiser la base si nécessaire
    init_database()
    
    # 1. Créanciers
    print("\n🏛️ Création des créanciers...")
    
    creanciers_data = [
        ("Banque Mondiale", "Multilatéral", "-", "Hors Club"),
        ("FMI", "Multilatéral", "-", "Hors Club"),
        ("BAD - Banque Africaine de Développement", "Multilatéral", "-", "Hors Club"),
        ("AFD - Agence Française de Développement", "Bilatéral", "France", "Club de Paris"),
        ("KfW", "Bilatéral", "Allemagne", "Club de Paris"),
        ("JICA", "Bilatéral", "Japon", "Club de Paris"),
        ("Exim Bank China", "Bilatéral", "Chine", "Hors Club"),
        ("BNP Paribas", "Marché", "France", "Club de Londres"),
        ("Standard Chartered", "Commercial", "Royaume-Uni", "Club de Londres"),
        ("Ecobank", "Commercial", "Togo", "Hors Club"),
    ]
    
    for nom, cat, pays, club in creanciers_data:
        result = insert_creancier(nom, cat, pays, club)
        if result > 0:
            print(f"  ✅ {nom}")
        else:
            print(f"  ⚠️ {nom} (peut-être déjà existant)")
    
    # Récupérer les créanciers
    creanciers = get_all_creanciers()
    if not creanciers:
        print("❌ Aucun créancier - arrêt")
        return
    
    creancier_ids = [c['id_creancier'] for c in creanciers]
    
    # 2. Instruments de dette
    print("\n📋 Création des instruments de dette...")
    
    dettes_data = [
        {
            'numero_accord': 'BM-2024-001',
            'id_creancier': creancier_ids[0],  # Banque Mondiale
            'code_devise': 'USD',
            'type_dette': 'Extérieure',
            'montant_contracte': 50000000,
            'date_signature': '2024-01-15',
            'date_echeance_finale': '2044-01-15',
            'taux_interet': 1.5,
            'type_taux': 'Fixe',
            'grace_period_mois': 60,
            'frequence_remboursement': 'Semestriel',
            'element_don': 45,
            'type_financement': 'Prêt concessionnel',
            'statut': 'Actif'
        },
        {
            'numero_accord': 'AFD-2023-042',
            'id_creancier': creancier_ids[3],  # AFD
            'code_devise': 'EUR',
            'type_dette': 'Extérieure',
            'montant_contracte': 25000000,
            'date_signature': '2023-06-20',
            'date_echeance_finale': '2038-06-20',
            'taux_interet': 2.0,
            'type_taux': 'Fixe',
            'grace_period_mois': 48,
            'frequence_remboursement': 'Annuel',
            'element_don': 38,
            'type_financement': 'Prêt concessionnel',
            'statut': 'Actif'
        },
        {
            'numero_accord': 'EXIM-CHN-2022-015',
            'id_creancier': creancier_ids[6],  # Exim Bank China
            'code_devise': 'CNY',
            'type_dette': 'Extérieure',
            'montant_contracte': 500000000,
            'date_signature': '2022-03-10',
            'date_echeance_finale': '2042-03-10',
            'taux_interet': 3.5,
            'type_taux': 'Fixe',
            'grace_period_mois': 36,
            'frequence_remboursement': 'Semestriel',
            'element_don': 25,
            'type_financement': 'Prêt',
            'statut': 'Actif'
        },
        {
            'numero_accord': 'BAD-2025-003',
            'id_creancier': creancier_ids[2],  # BAD
            'code_devise': 'USD',
            'type_dette': 'Extérieure',
            'montant_contracte': 30000000,
            'date_signature': '2025-01-05',
            'date_echeance_finale': '2045-01-05',
            'taux_interet': 1.0,
            'type_taux': 'Fixe',
            'grace_period_mois': 72,
            'frequence_remboursement': 'Semestriel',
            'element_don': 52,
            'type_financement': 'Prêt concessionnel',
            'statut': 'Actif'
        },
        {
            'numero_accord': 'TRESOR-2024-INT-001',
            'id_creancier': creancier_ids[9],  # Ecobank
            'code_devise': 'XAF',
            'type_dette': 'Intérieure',
            'montant_contracte': 15000000000,
            'date_signature': '2024-07-01',
            'date_echeance_finale': '2029-07-01',
            'taux_interet': 6.5,
            'type_taux': 'Fixe',
            'grace_period_mois': 0,
            'frequence_remboursement': 'Trimestriel',
            'element_don': 0,
            'type_financement': 'Prêt',
            'statut': 'Actif'
        },
    ]
    
    for dette in dettes_data:
        result = insert_dette(dette)
        if result > 0:
            print(f"  ✅ {dette['numero_accord']}")
        else:
            print(f"  ⚠️ {dette['numero_accord']} - erreur")
    
    # Récupérer les dettes
    dettes = get_all_dettes()
    if not dettes:
        print("❌ Aucune dette - arrêt")
        return
    
    dette_ids = [d['id_dette'] for d in dettes]
    
    # 3. Échéances
    print("\n📅 Création des échéances...")
    
    today = datetime.now().date()
    
    echeances_count = 0
    for i, dette_id in enumerate(dette_ids[:4]):  # 4 premières dettes
        dette = dettes[i]
        devise = dette.get('code_devise', 'XAF')
        montant = dette.get('montant_contracte', 1000000)
        
        # Créer 6 échéances par dette
        for j in range(6):
            date_ech = today + timedelta(days=30*(j-2))  # 2 dans le passé, 4 dans le futur
            
            principal = montant * 0.02  # 2% par échéance
            interets = montant * 0.005  # 0.5% d'intérêts
            
            # Statut basé sur la date
            if date_ech < today - timedelta(days=30):
                statut = random.choice(['Payé', 'En retard'])
                montant_paye = principal + interets if statut == 'Payé' else principal * 0.5
            elif date_ech < today:
                statut = random.choice(['Payé', 'Partiel', 'En retard'])
                montant_paye = principal + interets if statut == 'Payé' else principal * 0.7
            else:
                statut = 'Prévu'
                montant_paye = 0
            
            data = {
                'id_dette': dette_id,
                'date_echeance': date_ech.isoformat(),
                'principal_du': principal,
                'interets_dus': interets,
                'commissions': principal * 0.001,
                'penalites': 0,
                'statut': statut,
                'montant_paye': montant_paye
            }
            
            result = insert_echeance(data)
            if result > 0:
                echeances_count += 1
                
                # Créer des arriérés pour les échéances en retard
                if statut == 'En retard':
                    arriere_data = {
                        'id_echeance': result,
                        'montant_retard': (principal + interets) - montant_paye,
                        'type_arriere': 'Principal',
                        'code_devise': devise,
                        'date_origine': date_ech.isoformat(),
                        'jours_retard': (today - date_ech).days,
                        'statut': 'En cours'
                    }
                    insert_arriere(arriere_data)
    
    print(f"  ✅ {echeances_count} échéances créées")
    
    # 4. Décaissements
    print("\n💰 Création des décaissements (tirages)...")
    
    decaissements_count = 0
    for i, dette_id in enumerate(dette_ids[:3]):
        dette = dettes[i]
        
        # 2 décaissements par dette
        for j in range(2):
            date_prev = today + timedelta(days=30*(j+1))
            montant_prev = dette.get('montant_contracte', 1000000) * 0.15
            
            data = {
                'id_dette': dette_id,
                'date_decaissement_prevue': date_prev.isoformat(),
                'montant_prevu': montant_prev,
                'code_devise': dette.get('code_devise', 'XAF'),
                'projet_programme': f"Programme d'investissement Phase {j+1}"
            }
            
            result = insert_decaissement(data)
            if result > 0:
                decaissements_count += 1
    
    print(f"  ✅ {decaissements_count} décaissements créés")
    
    # 5. Garanties
    print("\n🛡️ Création des garanties...")
    
    garanties_data = [
        {
            'entite_beneficiaire': 'Société Nationale des Eaux',
            'montant_garanti': 5000000000,
            'code_devise': 'XAF',
            'taux_garantie': 80,
            'conditions_declenchement': 'Défaut de paiement > 90 jours',
            'statut_garantie': 'Active'
        },
        {
            'entite_beneficiaire': 'Entreprise Portuaire',
            'montant_garanti': 3000000000,
            'code_devise': 'XAF',
            'taux_garantie': 100,
            'conditions_declenchement': 'Défaut de paiement > 60 jours',
            'statut_garantie': 'Active'
        },
        {
            'entite_beneficiaire': 'Société Aéroportuaire',
            'montant_garanti': 2000000000,
            'code_devise': 'XAF',
            'taux_garantie': 50,
            'conditions_declenchement': 'Mise en redressement judiciaire',
            'statut_garantie': 'Appelée',
            'date_appel': '2025-11-15'
        },
    ]
    
    for garantie in garanties_data:
        result = insert_garantie(garantie)
        if result > 0:
            print(f"  ✅ {garantie['entite_beneficiaire']}")
    
    print("\n" + "=" * 50)
    print("✅ Données de test insérées !")
    print("=" * 50)
    print(f"\n📊 Récapitulatif:")
    print(f"   - {len(creanciers_data)} créanciers")
    print(f"   - {len(dettes_data)} instruments de dette")
    print(f"   - {echeances_count} échéances")
    print(f"   - {decaissements_count} décaissements")
    print(f"   - {len(garanties_data)} garanties")
    print("\n🚀 Lancez l'application avec: streamlit run app.py")


if __name__ == "__main__":
    main()
