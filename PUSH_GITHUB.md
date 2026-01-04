# 🚀 Instructions pour pousser vers GitHub

## Option 1 : Nouveau repository GitHub

### 1. Créer le repository sur GitHub
1. Allez sur https://github.com/new
2. Nom du repository : `dmis-cemac`
3. Description : "Système de Gestion de la Dette Publique pour la zone CEMAC"
4. Visibilité : Public ou Private (selon vos besoins)
5. **NE PAS** cocher "Initialize with README" (déjà présent)
6. Cliquez sur "Create repository"

### 2. Lier le dépôt local au dépôt distant

```bash
cd /home/alannmatis/suivi-rc-dmis

# Ajouter le dépôt distant
git remote add origin https://github.com/VOTRE_USERNAME/dmis-cemac.git

# Ou avec SSH (recommandé)
git remote add origin git@github.com:VOTRE_USERNAME/dmis-cemac.git

# Renommer la branche en 'main' (convention GitHub)
git branch -M main

# Pousser vers GitHub
git push -u origin main
```

### 3. Vérifier

Allez sur `https://github.com/VOTRE_USERNAME/dmis-cemac`

---

## Option 2 : GitLab

### 1. Créer un projet sur GitLab
1. Allez sur https://gitlab.com/projects/new
2. Project name : `dmis-cemac`
3. Visibility : Private/Public
4. **Décochez** "Initialize with README"
5. Créez le projet

### 2. Pousser le code

```bash
cd /home/alannmatis/suivi-rc-dmis

git remote add origin https://gitlab.com/VOTRE_USERNAME/dmis-cemac.git
git push -u origin master
```

---

## Option 3 : Serveur Git Privé

Si vous avez votre propre serveur Git :

```bash
# Sur le serveur
mkdir -p /var/git/dmis-cemac.git
cd /var/git/dmis-cemac.git
git init --bare

# Sur votre machine locale
cd /home/alannmatis/suivi-rc-dmis
git remote add origin user@serveur.com:/var/git/dmis-cemac.git
git push -u origin master
```

---

## 📋 Checklist Avant de Pousser

- [x] Vérifier que `.gitignore` exclut bien les fichiers sensibles
- [x] S'assurer que `config/users.yaml` n'est PAS committé
- [x] S'assurer que `data/dmis.sqlite` n'est PAS committé
- [ ] Vérifier qu'il n'y a pas de mots de passe en dur dans le code
- [ ] Décider si le projet sera public ou privé

---

## 🔐 Configuration SSH pour GitHub (Recommandé)

### 1. Générer une clé SSH

```bash
# Générer une nouvelle clé SSH
ssh-keygen -t ed25519 -C "alannmatis@dmis-cemac.org"

# Appuyez sur Entrée pour accepter l'emplacement par défaut
# Choisissez un mot de passe (optionnel)

# Ajouter la clé à l'agent SSH
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
```

### 2. Ajouter la clé à GitHub

```bash
# Copier la clé publique
cat ~/.ssh/id_ed25519.pub
```

1. Allez sur GitHub → Settings → SSH and GPG keys
2. Cliquez sur "New SSH key"
3. Collez la clé publique
4. Cliquez sur "Add SSH key"

### 3. Tester la connexion

```bash
ssh -T git@github.com
# Devrait afficher : "Hi username! You've successfully authenticated..."
```

---

## 🏷️ Créer un Release

### Sur GitHub

1. Allez sur votre repository
2. Cliquez sur "Releases" → "Create a new release"
3. Tag version : `v1.0.0`
4. Release title : `Version 1.0.0 - Initial Release`
5. Description :

```markdown
## 🎉 Version 1.0.0 - Release Initiale

### ✨ Fonctionnalités

- 💰 Gestion complète des prêts (CRUD)
- 🏦 Gestion des créanciers
- 📈 Analyses graphiques interactives (Plotly)
- 📥 Import automatique depuis PDF
- 🔐 Authentification sécurisée
- 🌍 Interface multi-langue (FR/EN/ES)

### 📊 Statistiques

- 7 modules fonctionnels
- ~2200 lignes de code Python
- 8 tables de base de données
- 29 prêts de test
- 6 pays CEMAC

### 📚 Documentation

- Guide d'utilisation complet
- Guide Git
- Documentation technique
- Guide de démarrage rapide

### 🛠️ Installation

Voir [DEMARRAGE_RAPIDE.md](DEMARRAGE_RAPIDE.md)
```

6. Cliquez sur "Publish release"

### Via Git

```bash
# Créer un tag annoté
git tag -a v1.0.0 -m "Version 1.0.0 - Release initiale"

# Pousser le tag
git push origin v1.0.0

# Ou pousser tous les tags
git push --tags
```

---

## 🌿 Workflow avec Branches

### Modèle GitFlow

```bash
# Créer une branche develop
git checkout -b develop
git push -u origin develop

# Pour une nouvelle fonctionnalité
git checkout -b feature/echeanciers develop
# ... développer ...
git checkout develop
git merge --no-ff feature/echeanciers
git push origin develop

# Pour un release
git checkout -b release/1.1.0 develop
# ... tests finaux, bump version ...
git checkout main
git merge --no-ff release/1.1.0
git tag -a v1.1.0 -m "Version 1.1.0"
git checkout develop
git merge --no-ff release/1.1.0
git branch -d release/1.1.0

# Pour un hotfix
git checkout -b hotfix/1.0.1 main
# ... correction ...
git checkout main
git merge --no-ff hotfix/1.0.1
git tag -a v1.0.1 -m "Hotfix 1.0.1"
git checkout develop
git merge --no-ff hotfix/1.0.1
git branch -d hotfix/1.0.1
```

---

## 📝 Créer un CHANGELOG

Créez `CHANGELOG.md` :

```markdown
# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-01-04

### Added
- Module de gestion des prêts (CRUD complet)
- Module de gestion des créanciers
- Module d'analyses avec graphiques interactifs
- Import automatique depuis PDF
- Authentification sécurisée avec bcrypt
- Interface multi-langue (FR/EN/ES)
- Base de données SQLite avec 8 tables
- Documentation complète

### Features
- Filtres avancés pour les prêts
- Recherche personnalisée SQL
- Export CSV des résultats
- Graphiques Plotly interactifs

## [Unreleased]

### To Do
- Génération automatique d'échéanciers
- Module d'administration avancé
- Export Excel/PDF
- API REST
```

---

## 🔄 Commandes Utiles Post-Push

### Cloner sur une autre machine

```bash
git clone https://github.com/VOTRE_USERNAME/dmis-cemac.git
cd dmis-cemac

# Installer les dépendances
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialiser la base de données
python -c "from src.models.database import init_database; init_database()"
python scripts/add_test_data.py

# Lancer l'app
streamlit run app.py
```

### Récupérer les modifications

```bash
# Récupérer et fusionner
git pull

# Ou en deux étapes
git fetch
git merge origin/main
```

### Contribuer

```bash
# Fork le projet sur GitHub
# Cloner votre fork
git clone https://github.com/VOTRE_USERNAME/dmis-cemac.git
cd dmis-cemac

# Ajouter le dépôt original comme upstream
git remote add upstream https://github.com/ORIGINAL_USERNAME/dmis-cemac.git

# Créer une branche pour votre contribution
git checkout -b feature/ma-contribution

# Faire vos modifications
# ...

# Commit et push
git add .
git commit -m "feat: ma contribution"
git push origin feature/ma-contribution

# Créer une Pull Request sur GitHub
```

---

## 🎯 État Actuel

**Dépôt local** : ✅ Configuré et prêt  
**Commits** : 4  
**Fichiers** : 38  
**Lignes de code** : 6337

**Prêt à être poussé vers GitHub/GitLab** ! 🚀

---

## 💡 Conseils

1. **Repository privé** recommandé si :
   - Contient des données sensibles
   - Projet interne à l'organisation

2. **Repository public** si :
   - Projet open-source
   - Souhaitez partager avec la communauté

3. **Avant de rendre public** :
   - Vérifier qu'aucun secret n'est committé
   - Ajouter une licence (MIT, GPL, etc.)
   - Compléter le README avec badges et screenshots

---

**Pour toute question, consultez** : [GUIDE_GIT.md](GUIDE_GIT.md)
