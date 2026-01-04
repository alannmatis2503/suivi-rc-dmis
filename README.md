# Système de Gestion de la Dette Publique - DMIS CEMAC

## 📋 Description

Application web Python pour le suivi et la gestion de la dette publique dans la zone CEMAC. Ce système permet :

- **Gestion des prêts** : Enregistrement des engagements, créanciers, et conditions
- **Suivi des échéanciers** : Génération automatique des calendriers d'amortissement
- **Analyses multi-pays** : Agrégation et reporting par pays, devise, date
- **Gestion des devises** : Conversion XAF avec taux de change historiques
- **Workflow de validation** : Processus en 3 étapes (saisie, vérification, validation)
- **Authentification** : Gestion des utilisateurs avec rôles différenciés
- **Multi-langue** : Interface en Français, Anglais, Espagnol

## 🏗️ Architecture

### Base de données (SQLite)

**Tables principales :**
- `countries` : Pays emprunteurs
- `currencies` : Devises et codes ISO
- `exchange_rates` : Taux de change historiques vers XAF
- `creditors` : Créanciers (banques, institutions)
- `loans` : Engagements/prêts contractés
- `payment_schedule` : Échéanciers d'amortissement (principal + intérêts)
- `payments` : Paiements effectifs réalisés
- `users` : Utilisateurs avec rôles (via shinymanager)

### Technologies

- **Python 3.10+** : Langage principal
- **Streamlit** : Interface web interactive
- **SQLite** : Base de données locale
- **Packages clés** :
  - `streamlit` : Interface web
  - `sqlite3` : Gestion base de données
  - `streamlit-authenticator` : Authentification
  - `pandas` : Manipulation de données
  - `plotly` : Visualisations interactives
  - `openpyxl` : Import/export Excel
  - `babel` : Multi-langue (i18n)

## 📁 Structure du projet

```
suivi-rc-dmis/
├── app.py                    # Application Streamlit principale
├── requirements.txt          # Dépendances Python
├── config.py                 # Configuration de l'application
├── src/                      # Code source
│   ├── __init__.py
│   ├── models/               # Modèles de données
│   │   ├── __init__.py
│   │   ├── database.py       # Gestion BD SQLite
│   │   ├── country.py        # Modèle Pays
│   │   ├── loan.py           # Modèle Prêt
│   │   ├── creditor.py       # Modèle Créancier
│   │   └── payment.py        # Modèle Paiement
│   ├── services/             # Logique métier
│   │   ├── __init__.py
│   │   ├── import_service.py # Import CSV/Excel
│   │   ├── validation_service.py # Workflow validation
│   │   ├── analytics_service.py  # Analyses
│   │   └── exchange_service.py   # Taux de change
│   ├── utils/                # Utilitaires
│   │   ├── __init__.py
│   │   ├── auth.py           # Authentification
│   │   ├── i18n.py           # Multi-langue
│   │   └── helpers.py        # Fonctions helper
│   └── views/                # Pages Streamlit
│       ├── __init__.py
│       ├── loans_view.py     # Gestion prêts
│       ├── schedule_view.py  # Échéanciers
│       ├── analytics_view.py # Dashboards
│       ├── import_view.py    # Import données
│       └── admin_view.py     # Administration
├── data/                     # Données
│   ├── dmis.sqlite           # Base de données
│   ├── templates/            # Templates import
│   └── sample/               # Données exemple
├── config/                   # Configuration
│   ├── config.yaml           # Configuration app
│   ├── users.yaml            # Utilisateurs
│   └── translations/         # Traductions i18n
│       ├── fr.json
│       ├── en.json
│       └── es.json
├── static/                   # Assets statiques
│   ├── css/
│   │   └── custom.css
│   ├── js/
│   └── images/
│       └── logo.png
├── templates/                # Templates HTML (si nécessaire)
├── docs/                     # Documentation
│   ├── manuel_utilisateur.md
│   ├── guide_technique.md
│   └── contexte_principes.pdf
└── tests/                    # Tests unitaires
    ├── __init__.py
    ├── test_models.py
    └── test_services.py
```

## 🚀 Installation

### Prérequis

- Python 3.10 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation des dépendances

```bash
# Créer un environnement virtuel
python -m venv venv

# Activer l'environnement virtuel
# Sur Linux/Mac:
source venv/bin/activate
# Sur Windows:
venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### Configuration initiale

```bash
# Initialiser la base de données
python -m src.models.database

# Créer un utilisateur admin
python -c "from src.utils.auth import create_user; create_user('admin', 'admin123', 'admin')"
```

## 💻 Utilisation

### Lancement de l'application

```r
# Depuis R/RStudio
shiny::runApp()

# Ou depuis le terminal
Rscript -e "shiny::runApp()"
```

L'abash
# Activer l'environnement virtuel
source venv/bin/activate

# Lancer l'application
streamlit run app.py
```

L'application sera accessible à l'adresse : `http://localhost:8501
   - Validation finale par admin
4. **Analyses** : Consulter les dashboards et rapports
5. **Export** : Télécharger les résultats (CSV/Excel/PDF)

## 🔐 Sécurité

- **Authentification** : streamlit-authenticator avec mots de passe hashés (bcrypt)
- **Rôles** :
  - `saisie` : Peut créer/importer des données
  - `verification` : Peut vérifier les données saisies
  - `admin` : Validation finale et gestion utilisateurs
  - `lecture` : Consultation uniquement

## 🌍 Multi-langue

L'interface supporte 3 langues :
- Français (par défaut)
- Anglais
- Espagnol

Les traductions sont gérées via fichiers JSON dans `config/translations/`.

## 📊 Fonctionnalités analytiques

### Analyses pays
- Profil d'endettement par pays
- Échéancier consolidé (principal + intérêts)
- Évolution de l'encours

### Analyses multi-pays
- Agrégation par région/groupe
- Comparaisons entre pays
- Ratios et indicateurs

### Gestion devises
- Conversion automatique vers XAF
- Suivi des besoins en devises
- Gestion des réserves de change

### Rapports
- Calendriers d'amortissement
- Service de la dette
- Ventilation principal/intérêts

## 🤝 Contribution

Ce projet est développé pour la zone CEMAC. Pour contribuer :

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/amelioration`)
3. Commit les changements (`git commit -m 'Ajout fonctionnalité'`)
4. Push vers la branche (`git push origin feature/amelioration`)
5. Ouvrir une Pull Request

## 📝 Licence

Copyright © 2026 - Système de Gestion de la Dette CEMAC

## 📧 Contact

Pour toute question ou support, contacter l'équipe de développement.

---

**Version** : 1.0.0  
**Date** : Janvier 2026  
**Statut** : En développement
