#!/usr/bin/env python3
"""
Script de vérification de l'état du projet DMIS CEMAC
"""
import os
from pathlib import Path
import sys

def check_file(path, description):
    """Vérifier l'existence d'un fichier"""
    exists = Path(path).exists()
    status = "✓" if exists else "✗"
    print(f"  {status} {description:<40} {'OK' if exists else 'MANQUANT'}")
    return exists

def check_dir(path, description):
    """Vérifier l'existence d'un dossier"""
    exists = Path(path).is_dir()
    status = "✓" if exists else "✗"
    print(f"  {status} {description:<40} {'OK' if exists else 'MANQUANT'}")
    return exists

def main():
    print("=" * 60)
    print("  VÉRIFICATION DU PROJET DMIS CEMAC")
    print("=" * 60)
    print()
    
    base_dir = Path(__file__).parent
    os.chdir(base_dir)
    
    checks = {
        "files": [],
        "dirs": []
    }
    
    # Fichiers principaux
    print("📁 Fichiers principaux:")
    checks["files"].append(check_file("README.md", "README.md"))
    checks["files"].append(check_file("requirements.txt", "requirements.txt"))
    checks["files"].append(check_file("config.py", "config.py"))
    checks["files"].append(check_file("app.py", "app.py"))
    checks["files"].append(check_file(".gitignore", ".gitignore"))
    checks["files"].append(check_file("setup.sh", "setup.sh"))
    print()
    
    # Documentation
    print("📚 Documentation:")
    checks["files"].append(check_file("PROJET_INFO.md", "PROJET_INFO.md"))
    checks["files"].append(check_file("TODO.md", "TODO.md"))
    checks["files"].append(check_file("docs/GUIDE_DEMARRAGE.md", "docs/GUIDE_DEMARRAGE.md"))
    checks["files"].append(check_file("docs/Contexte et principes.pdf", "docs/Contexte et principes.pdf"))
    print()
    
    # Structure du code
    print("💻 Structure du code:")
    checks["files"].append(check_file("src/__init__.py", "src/__init__.py"))
    checks["files"].append(check_file("src/models/__init__.py", "src/models/__init__.py"))
    checks["files"].append(check_file("src/models/database.py", "src/models/database.py"))
    checks["files"].append(check_file("src/utils/__init__.py", "src/utils/__init__.py"))
    checks["files"].append(check_file("src/utils/auth.py", "src/utils/auth.py"))
    checks["files"].append(check_file("src/utils/i18n.py", "src/utils/i18n.py"))
    print()
    
    # Dossiers
    print("📂 Dossiers:")
    checks["dirs"].append(check_dir("src", "src/"))
    checks["dirs"].append(check_dir("src/models", "src/models/"))
    checks["dirs"].append(check_dir("src/utils", "src/utils/"))
    checks["dirs"].append(check_dir("src/services", "src/services/"))
    checks["dirs"].append(check_dir("src/views", "src/views/"))
    checks["dirs"].append(check_dir("data", "data/"))
    checks["dirs"].append(check_dir("config", "config/"))
    checks["dirs"].append(check_dir("docs", "docs/"))
    checks["dirs"].append(check_dir("static", "static/"))
    checks["dirs"].append(check_dir("templates", "templates/"))
    checks["dirs"].append(check_dir("tests", "tests/"))
    print()
    
    # Base de données
    print("🗄️  Base de données:")
    db_exists = check_file("data/dmis.sqlite", "data/dmis.sqlite")
    print()
    
    # Configuration
    print("⚙️  Configuration:")
    users_exists = check_file("config/users.yaml", "config/users.yaml")
    check_dir("config/translations", "config/translations/")
    check_file("config/translations/fr.json", "config/translations/fr.json")
    check_file("config/translations/en.json", "config/translations/en.json")
    check_file("config/translations/es.json", "config/translations/es.json")
    print()
    
    # Résumé
    print("=" * 60)
    files_ok = sum(checks["files"])
    files_total = len(checks["files"])
    dirs_ok = sum(checks["dirs"])
    dirs_total = len(checks["dirs"])
    
    print(f"Fichiers : {files_ok}/{files_total} OK")
    print(f"Dossiers : {dirs_ok}/{dirs_total} OK")
    print()
    
    if not db_exists:
        print("⚠️  La base de données n'est pas initialisée.")
        print("   Exécuter: python -m src.models.database")
        print()
    
    if not users_exists:
        print("⚠️  Les utilisateurs ne sont pas configurés.")
        print("   Exécuter: python -m src.utils.auth init")
        print()
    
    all_ok = all(checks["files"]) and all(checks["dirs"])
    
    if all_ok:
        print("✅ Projet prêt!")
        print()
        print("Pour lancer l'application:")
        print("  1. source venv/bin/activate")
        print("  2. streamlit run app.py")
        return 0
    else:
        print("⚠️  Certains éléments sont manquants.")
        print("   Exécuter: ./setup.sh")
        return 1

if __name__ == "__main__":
    sys.exit(main())
