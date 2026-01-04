"""
Script pour ajouter des données de test à la base de données
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.database import Database
import config

def add_test_data():
    """Ajouter des données de test"""
    
    print("🔄 Ajout de données de test...")
    
    with Database() as db:
        # 1. Ajouter quelques créanciers
        creditors = [
            ("BAD", "Banque Africaine de Développement", "multilateral", None),
            ("BM", "Banque Mondiale", "multilateral", None),
            ("FMI", "Fonds Monétaire International", "multilateral", None),
            ("AFD", "Agence Française de Développement", "bilateral", "FRA"),
            ("BADEA", "Banque Arabe pour le Développement Économique en Afrique", "multilateral", None),
            ("BDEAC", "Banque de Développement des États de l'Afrique Centrale", "multilateral", None),
            ("EXIM-CN", "Export-Import Bank of China", "bilateral", "CHN"),
            ("IDB", "Banque Islamique de Développement", "multilateral", None),
        ]
        
        for code, name, ctype, country in creditors:
            try:
                db.execute(
                    "INSERT INTO creditors (code, name, type, country_code) VALUES (?, ?, ?, ?)",
                    (code, name, ctype, country)
                )
            except Exception as e:
                print(f"⚠️  Créancier {code} existe déjà")
        
        db.commit()
        print("✅ Créanciers ajoutés")
        
        # 2. Récupérer les IDs des pays et créanciers
        countries = db.fetchall("SELECT id, code_iso3 FROM countries")
        creditors_db = db.fetchall("SELECT id, code FROM creditors")
        
        # 3. Ajouter des prêts de test
        loan_statuses = ["active", "pending", "active", "active", "completed"]
        currencies = ["XAF", "USD", "EUR", "USD", "XAF", "EUR"]
        
        loans_data = []
        loan_ref_counter = 1
        
        for country in countries:
            # Chaque pays a entre 3 et 7 prêts
            num_loans = random.randint(3, 7)
            
            for i in range(num_loans):
                creditor = random.choice(creditors_db)
                currency = random.choice(currencies)
                amount = random.uniform(5_000_000, 500_000_000)
                interest_rate = random.uniform(1.5, 7.5)
                
                # Date de contrat entre 2018 et 2024
                contract_date = datetime(2018, 1, 1) + timedelta(days=random.randint(0, 2190))
                # Échéance entre 5 et 20 ans après
                maturity_years = random.randint(5, 20)
                maturity_date = contract_date + timedelta(days=maturity_years * 365)
                
                grace_period = random.choice([0, 0, 6, 12, 24])
                status = random.choice(loan_statuses)
                interest_type = random.choice(["fixed", "fixed", "variable"])
                
                loan_ref = f"LOAN-{contract_date.year}-{loan_ref_counter:03d}"
                loan_ref_counter += 1
                
                loans_data.append((
                    loan_ref,
                    country['id'],
                    creditor['id'],
                    currency,
                    amount,
                    interest_rate,
                    interest_type,
                    contract_date.date().isoformat(),
                    maturity_date.date().isoformat(),
                    grace_period,
                    status,
                    f"Prêt de test pour {country['code_iso3']}"
                ))
        
        # Insérer tous les prêts
        for loan in loans_data:
            try:
                db.execute("""
                    INSERT INTO loans (
                        loan_reference, country_id, creditor_id, currency_code,
                        principal_amount, interest_rate, interest_type,
                        contract_date, maturity_date, grace_period_months,
                        status, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, loan)
            except Exception as e:
                print(f"⚠️  Erreur lors de l'ajout du prêt {loan[0]}: {e}")
        
        db.commit()
        print(f"✅ {len(loans_data)} prêts ajoutés")
        
        # 4. Ajouter des taux de change
        exchange_rates = [
            ("USD", "2024-01-01", 606.50),
            ("EUR", "2024-01-01", 670.25),
            ("GBP", "2024-01-01", 770.80),
            ("JPY", "2024-01-01", 4.35),
            ("CHF", "2024-01-01", 715.40),
            ("CNY", "2024-01-01", 85.20),
        ]
        
        for currency, date, rate in exchange_rates:
            try:
                db.execute(
                    "INSERT INTO exchange_rates (currency_code, rate_date, rate_to_xaf) VALUES (?, ?, ?)",
                    (currency, date, rate)
                )
            except:
                print(f"⚠️  Taux de change {currency} existe déjà")
        
        db.commit()
        print("✅ Taux de change ajoutés")
        
        # 5. Statistiques finales
        stats = db.fetchone("""
            SELECT 
                COUNT(DISTINCT l.country_id) as nb_pays,
                COUNT(DISTINCT l.creditor_id) as nb_creanciers,
                COUNT(l.id) as nb_prets,
                SUM(l.principal_amount) as total_amount
            FROM loans l
        """)
        
        print("\n📊 Statistiques de la base de données:")
        print(f"   - Pays avec prêts: {stats['nb_pays']}")
        print(f"   - Créanciers actifs: {stats['nb_creanciers']}")
        print(f"   - Total prêts: {stats['nb_prets']}")
        print(f"   - Montant total: {stats['total_amount']:,.2f}")
        print("\n✅ Base de données prête!")


if __name__ == "__main__":
    add_test_data()
