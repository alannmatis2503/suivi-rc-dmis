"""
Script d'initialisation de la base de données
Crée les tables et insère le superadmin
"""
import sys
import os

# Ajouter le chemin racine
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import init_database, Database
from models.schemas import SQL_INDEXES
from models.queries import insert_user, get_user_by_login
from components.auth import hash_password
from config.settings import ROLE_SUPERADMIN, DEVISES_DEFAUT


def main():
    print("=" * 50)
    print("🚀 Initialisation de la base de données")
    print("=" * 50)
    
    # Créer les tables
    print("\n📋 Création des tables...")
    db = init_database()
    print("✅ Tables créées")
    
    # Créer les index
    print("\n📊 Création des index...")
    for index_sql in SQL_INDEXES:
        try:
            db.execute(index_sql)
        except Exception as e:
            print(f"⚠️ Index déjà existant ou erreur: {e}")
    db.commit()
    print("✅ Index créés")
    
    # Insérer les devises par défaut
    print("\n💱 Insertion des devises par défaut...")
    for devise in DEVISES_DEFAUT:
        try:
            db.execute(
                "INSERT OR IGNORE INTO DEVISES (code_devise, nom, taux_xaf) VALUES (?, ?, ?)",
                (devise['code_devise'], devise['nom'], devise['taux_xaf'])
            )
        except Exception as e:
            print(f"⚠️ Devise {devise['code_devise']}: {e}")
    db.commit()
    print("✅ Devises insérées")
    
    # Créer le superadmin
    print("\n👤 Création du superadmin...")
    if not get_user_by_login("alann"):
        password_hash = hash_password("alann")
        result = insert_user("alann", password_hash, ROLE_SUPERADMIN)
        if result > 0:
            print("✅ Superadmin 'alann' créé (mot de passe: alann)")
        else:
            print("❌ Erreur lors de la création du superadmin")
    else:
        print("ℹ️ Superadmin 'alann' existe déjà")
    
    print("\n" + "=" * 50)
    print("✅ Initialisation terminée !")
    print("=" * 50)
    print("\n📌 Connexion admin:")
    print("   Login: alann")
    print("   Mot de passe: alann")
    print("\n🚀 Lancez l'application avec:")
    print("   streamlit run app.py")


if __name__ == "__main__":
    main()
