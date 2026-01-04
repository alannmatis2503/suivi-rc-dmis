#!/bin/bash
# Script d'initialisation du projet DMIS CEMAC

echo "============================================"
echo "   Initialisation DMIS CEMAC"
echo "============================================"
echo ""

# Vérifier Python
echo "1. Vérification de Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "   ✓ $PYTHON_VERSION trouvé"
else
    echo "   ✗ Python 3 n'est pas installé"
    exit 1
fi

# Créer l'environnement virtuel
echo ""
echo "2. Création de l'environnement virtuel..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "   ✓ Environnement virtuel créé"
else
    echo "   ℹ Environnement virtuel existe déjà"
fi

# Activer l'environnement virtuel
echo ""
echo "3. Activation de l'environnement virtuel..."
source venv/bin/activate
echo "   ✓ Environnement activé"

# Installer les dépendances
echo ""
echo "4. Installation des dépendances..."
pip install -q -r requirements.txt
echo "   ✓ Dépendances installées"

# Initialiser la base de données
echo ""
echo "5. Initialisation de la base de données..."
if [ ! -f "data/dmis.sqlite" ]; then
    python3 -m src.models.database
    echo "   ✓ Base de données créée"
else
    echo "   ℹ Base de données existe déjà"
fi

# Initialiser l'authentification
echo ""
echo "6. Initialisation des utilisateurs..."
if [ ! -f "config/users.yaml" ]; then
    python3 -m src.utils.auth init
    echo "   ✓ Utilisateurs créés"
else
    echo "   ℹ Fichier utilisateurs existe déjà"
fi

# Initialiser les traductions
echo ""
echo "7. Initialisation des traductions..."
python3 -m src.utils.i18n
echo "   ✓ Traductions créées"

# Créer les sous-dossiers nécessaires
echo ""
echo "8. Création des dossiers..."
mkdir -p data/templates data/sample
mkdir -p static/css static/js static/images
mkdir -p src/services src/views
echo "   ✓ Dossiers créés"

# Résumé
echo ""
echo "============================================"
echo "   Installation terminée avec succès! ✓"
echo "============================================"
echo ""
echo "Utilisateurs par défaut créés:"
echo "  - admin / admin123 (Administrateur)"
echo "  - user  / user123  (Opérateur)"
echo ""
echo "Pour lancer l'application:"
echo "  source venv/bin/activate"
echo "  streamlit run app.py"
echo ""
echo "L'application sera accessible à:"
echo "  http://localhost:8501"
echo ""
