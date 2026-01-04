# Guide de Démarrage Rapide - DMIS CEMAC

## 🚀 Installation et Configuration

### 1. Prérequis
- Python 3.10 ou supérieur
- pip (gestionnaire de paquets Python)
- Git (optionnel)

### 2. Installation

```bash
# Naviguer vers le dossier du projet
cd suivi-rc-dmis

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

### 3. Initialisation de la base de données

```bash
# Initialiser la structure de la base de données
python -m src.models.database
```

Cela va créer :
- Le fichier `data/dmis.sqlite` avec toutes les tables
- Les données de référence (devises, pays CEMAC)

### 4. Configuration des utilisateurs

Les utilisateurs par défaut seront créés automatiquement au premier lancement :

- **Admin** : `admin` / `admin123`
- **Utilisateur** : `user` / `user123`

Pour créer un nouvel utilisateur manuellement :

```bash
python -m src.utils.auth create <username> <password> <nom> <role>
```

Rôles disponibles : `admin`, `verification`, `saisie`, `lecture`

### 5. Lancement de l'application

```bash
# S'assurer que l'environnement virtuel est activé
source venv/bin/activate  # ou venv\Scripts\activate sur Windows

# Lancer l'application Streamlit
streamlit run app.py
```

L'application sera accessible à : **http://localhost:8501**

## 📱 Utilisation

### Connexion
1. Ouvrir http://localhost:8501 dans votre navigateur
2. Sélectionner la langue (Français, English, Español)
3. Se connecter avec : `admin` / `admin123`

### Navigation
- **📊 Tableau de bord** : Vue d'ensemble des statistiques
- **💰 Gestion des prêts** : Créer et gérer les prêts
- **📅 Échéanciers** : Consulter les calendriers de paiement
- **📈 Analyses** : Rapports et visualisations
- **📥 Import** : Importer des données CSV/Excel
- **⚙️ Administration** : Gestion des utilisateurs et configuration

### Workflow de validation

Le système utilise un processus de validation en 3 étapes :

1. **Saisie** (rôle: `saisie`) : Création/import des données
2. **Vérification** (rôle: `verification`) : Contrôle des données
3. **Approbation** (rôle: `admin`) : Validation finale

## 📊 Structure des données

### Pays
- Pays de la zone CEMAC préconfigurés
- Code ISO3, devises, régions

### Prêts
- Référence unique
- Pays emprunteur
- Créancier
- Montant, devise, taux d'intérêt
- Dates (contrat, échéance, décaissement)
- Statut (pending, active, completed, cancelled)

### Échéanciers
- Principal dû
- Intérêts dus
- Dates d'échéance
- Solde restant

### Taux de change
- Conversion vers XAF
- Historique des taux par date

## 🔧 Configuration avancée

### Modifier la configuration

Éditer le fichier `config.py` pour personnaliser :
- Chemins des fichiers
- Paramètres de l'application
- Formats de dates
- Rôles et permissions

### Personnaliser l'interface

- **CSS personnalisé** : `static/css/custom.css`
- **Logo** : `static/images/logo.png`
- **Traductions** : `config/translations/*.json`

### Backup de la base de données

```bash
# Créer une sauvegarde
cp data/dmis.sqlite data/dmis_backup_$(date +%Y%m%d).sqlite

# Restaurer une sauvegarde
cp data/dmis_backup_YYYYMMDD.sqlite data/dmis.sqlite
```

## 📥 Import de données

### Format CSV

Préparer vos fichiers CSV avec les colonnes suivantes :

**Prêts** :
```csv
loan_reference,country_iso3,creditor_code,currency,principal_amount,interest_rate,contract_date
LOAN001,CMR,BID,USD,1000000,2.5,2024-01-15
```

**Échéanciers** :
```csv
loan_reference,due_date,principal_due,interest_due
LOAN001,2025-01-15,50000,12500
```

### Format Excel

Utiliser les templates disponibles dans `data/templates/`

## ❓ Dépannage

### Erreur de connexion à la base de données
```bash
# Réinitialiser la base de données
rm data/dmis.sqlite
python -m src.models.database
```

### Problème d'authentification
```bash
# Réinitialiser les utilisateurs
rm config/users.yaml
python -m src.utils.auth init
```

### Port 8501 déjà utilisé
```bash
# Utiliser un autre port
streamlit run app.py --server.port 8502
```

## 📚 Ressources

- **Documentation complète** : `docs/manuel_utilisateur.md`
- **Guide technique** : `docs/guide_technique.md`
- **Contexte du projet** : `docs/contexte_principes.pdf`

## 🆘 Support

Pour toute question ou problème :
1. Consulter la documentation dans `docs/`
2. Vérifier les logs de l'application
3. Contacter l'équipe de support

---

**Bon travail avec DMIS CEMAC ! 🎉**
