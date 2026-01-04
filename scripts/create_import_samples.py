"""
Script pour créer un fichier Excel de test pour l'import de données
"""
import pandas as pd
from pathlib import Path

# Créer des données de test pour les créanciers
creditors_data = {
    'Code': ['BAD', 'BM', 'FMI', 'AFD', 'BID'],
    'Nom': [
        'Banque Africaine de Développement',
        'Banque Mondiale',
        'Fonds Monétaire International',
        'Agence Française de Développement',
        'Banque Islamique de Développement'
    ],
    'Type': ['Multilatéral', 'Multilatéral', 'Multilatéral', 'Bilatéral', 'Multilatéral'],
    'Pays': ['CIV', 'USA', 'USA', 'FRA', 'SAU']
}

# Créer des données de test pour les prêts
loans_data = {
    'Référence': ['LOAN-2024-001', 'LOAN-2024-002', 'LOAN-2024-003', 'LOAN-2024-004'],
    'Pays': [1, 2, 3, 1],  # IDs des pays (Cameroun, RCA, Congo, Cameroun)
    'Créancier': [1, 2, 3, 1],  # IDs des créanciers
    'Montant': [50000000, 75000000, 30000000, 100000000],
    'Devise': ['XAF', 'USD', 'EUR', 'XAF'],
    'Taux': [3.5, 2.8, 4.0, 3.2],
    'Date Contrat': ['2024-01-15', '2024-02-20', '2024-03-10', '2024-04-05'],
    'Date Échéance': ['2034-01-15', '2044-02-20', '2029-03-10', '2039-04-05'],
    'Type': ['Projet', 'Budget', 'Projet', 'Projet']
}

# Créer le dossier output si nécessaire
output_dir = Path('data/import_samples')
output_dir.mkdir(parents=True, exist_ok=True)

# Créer le fichier Excel avec plusieurs feuilles
with pd.ExcelWriter(output_dir / 'sample_import.xlsx', engine='openpyxl') as writer:
    pd.DataFrame(creditors_data).to_excel(writer, sheet_name='Créanciers', index=False)
    pd.DataFrame(loans_data).to_excel(writer, sheet_name='Prêts', index=False)

print(f"✅ Fichier créé : {output_dir / 'sample_import.xlsx'}")

# Créer aussi une version CSV
pd.DataFrame(creditors_data).to_csv(output_dir / 'sample_creditors.csv', index=False, encoding='utf-8')
pd.DataFrame(loans_data).to_csv(output_dir / 'sample_loans.csv', index=False, encoding='utf-8')

print(f"✅ Fichiers CSV créés dans {output_dir}")
print("\n📋 Fichiers disponibles pour tester l'import :")
print(f"  - {output_dir / 'sample_import.xlsx'} (2 feuilles)")
print(f"  - {output_dir / 'sample_creditors.csv'}")
print(f"  - {output_dir / 'sample_loans.csv'}")
