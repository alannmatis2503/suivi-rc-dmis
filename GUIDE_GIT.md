# 📚 Guide Git - DMIS CEMAC

## ✅ Dépôt Git Initialisé

Le projet est maintenant suivi par Git !

**Commit initial** : `ec2cc80` - DMIS CEMAC v1.0.0  
**Branche** : `master`  
**Fichiers trackés** : 35 fichiers (5753 lignes)

---

## 🎯 Commandes Git Essentielles

### 📊 Vérifier l'état

```bash
# Voir les fichiers modifiés
git status

# Version courte
git status --short

# Voir les différences
git diff
```

### 💾 Enregistrer des modifications

```bash
# Ajouter un fichier spécifique
git add app.py

# Ajouter tous les fichiers modifiés
git add .

# Ajouter uniquement les fichiers Python modifiés
git add *.py

# Commiter avec message
git commit -m "Description de la modification"

# Ajouter et commiter en une commande
git commit -am "Message de commit"
```

### 📜 Historique

```bash
# Voir l'historique complet
git log

# Version courte (une ligne par commit)
git log --oneline

# Voir les derniers N commits
git log -n 5

# Historique avec graphe
git log --graph --oneline --all

# Voir les modifications d'un commit
git show ec2cc80
```

### 🔄 Annuler des modifications

```bash
# Annuler les modifications d'un fichier (avant add)
git checkout -- app.py

# Retirer un fichier du staging (après add, avant commit)
git reset HEAD app.py

# Annuler le dernier commit (garde les modifications)
git reset --soft HEAD~1

# Annuler le dernier commit (supprime les modifications)
git reset --hard HEAD~1
```

### 🌿 Branches

```bash
# Voir les branches
git branch

# Créer une nouvelle branche
git branch feature/nouvelle-fonctionnalite

# Changer de branche
git checkout feature/nouvelle-fonctionnalite

# Créer et changer de branche en une commande
git checkout -b feature/nouvelle-fonctionnalite

# Fusionner une branche dans master
git checkout master
git merge feature/nouvelle-fonctionnalite

# Supprimer une branche
git branch -d feature/nouvelle-fonctionnalite
```

### 🔍 Recherche

```bash
# Chercher dans les commits
git log --grep="PDF"

# Chercher qui a modifié une ligne
git blame app.py

# Voir l'historique d'un fichier
git log -- app.py
```

---

## 📝 Workflow Recommandé

### Pour une nouvelle fonctionnalité

```bash
# 1. Créer une branche
git checkout -b feature/module-echeanciers

# 2. Travailler sur le code
# ... modifications ...

# 3. Vérifier les changements
git status
git diff

# 4. Ajouter les fichiers
git add src/views/schedule_view.py
git add app.py

# 5. Commiter
git commit -m "Ajout module génération échéanciers

- Calcul amortissement linéaire
- Calcul annuités constantes
- Gestion période de grâce"

# 6. Revenir sur master
git checkout master

# 7. Fusionner
git merge feature/module-echeanciers

# 8. Supprimer la branche (optionnel)
git branch -d feature/module-echeanciers
```

### Pour un bugfix

```bash
# 1. Créer une branche bugfix
git checkout -b bugfix/correction-import-pdf

# 2. Corriger le bug
# ... modifications ...

# 3. Commiter
git commit -am "Fix: correction extraction tableaux PDF

- Gestion des cellules fusionnées
- Amélioration détection colonnes"

# 4. Fusionner
git checkout master
git merge bugfix/correction-import-pdf
```

---

## 🏷️ Tags et Versions

```bash
# Créer un tag pour une version
git tag -a v1.0.0 -m "Version 1.0.0 - Initial release"

# Créer un tag sur un commit spécifique
git tag -a v1.0.1 ec2cc80 -m "Version 1.0.1"

# Voir tous les tags
git tag

# Voir les détails d'un tag
git show v1.0.0

# Supprimer un tag
git tag -d v1.0.0
```

---

## 🌐 Travailler avec un dépôt distant (GitHub, GitLab, etc.)

### Configuration initiale

```bash
# Ajouter un dépôt distant
git remote add origin https://github.com/username/dmis-cemac.git

# Ou avec SSH
git remote add origin git@github.com:username/dmis-cemac.git

# Voir les dépôts distants
git remote -v
```

### Pousser vers le dépôt distant

```bash
# Première fois (définir upstream)
git push -u origin master

# Ensuite, simplement
git push

# Pousser une branche spécifique
git push origin feature/nouvelle-fonctionnalite

# Pousser tous les tags
git push --tags
```

### Récupérer depuis le dépôt distant

```bash
# Récupérer les changements (sans fusionner)
git fetch

# Récupérer et fusionner
git pull

# Pull d'une branche spécifique
git pull origin master
```

### Cloner le projet sur une autre machine

```bash
git clone https://github.com/username/dmis-cemac.git
cd dmis-cemac
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -c "from src.models.database import init_database; init_database()"
```

---

## 📦 Fichiers Ignorés

Le fichier `.gitignore` exclut automatiquement :

- `venv/` : Environnement virtuel Python
- `__pycache__/`, `*.pyc` : Cache Python
- `data/dmis.sqlite` : Base de données (sensible)
- `config/users.yaml` : Identifiants utilisateurs
- `logs/` : Fichiers de logs
- `*.log` : Tous les logs

**Important** : La base de données et les credentials ne sont PAS versionnés !

---

## 🔐 Bonnes Pratiques

### Messages de commit

**Format recommandé** :
```
Type: Description courte (max 50 caractères)

Description détaillée optionnelle (wrap à 72 caractères)
- Point 1
- Point 2

Closes #123
```

**Types de commits** :
- `feat:` Nouvelle fonctionnalité
- `fix:` Correction de bug
- `docs:` Documentation
- `style:` Formatage, point-virgules manquants, etc.
- `refactor:` Restructuration du code
- `test:` Ajout de tests
- `chore:` Maintenance (dépendances, config, etc.)

**Exemples** :
```bash
git commit -m "feat: ajout module génération échéanciers"
git commit -m "fix: correction calcul intérêts composés"
git commit -m "docs: mise à jour guide utilisation"
git commit -m "refactor: amélioration structure loans_view"
```

### Commits fréquents

- Commitez souvent, par petites modifications logiques
- Un commit = une fonctionnalité ou un bugfix
- Évitez les gros commits avec des dizaines de fichiers

### Branches

- `master` : Code stable et fonctionnel
- `develop` : Développement en cours
- `feature/*` : Nouvelles fonctionnalités
- `bugfix/*` : Corrections de bugs
- `hotfix/*` : Corrections urgentes

---

## 🛠️ Commandes Utiles

### Voir ce qui a changé depuis le dernier commit

```bash
git diff HEAD
```

### Voir les fichiers dans un commit

```bash
git show --name-only ec2cc80
```

### Rechercher un bug avec bisect

```bash
git bisect start
git bisect bad  # Version actuelle bugguée
git bisect good ec2cc80  # Version connue sans bug
# Git teste différentes versions
# À chaque étape, tester et indiquer :
git bisect good  # ou
git bisect bad
# Une fois trouvé :
git bisect reset
```

### Nettoyer les fichiers non trackés

```bash
# Voir ce qui serait supprimé
git clean -n

# Supprimer les fichiers non trackés
git clean -f

# Supprimer aussi les dossiers
git clean -fd
```

### Sauvegarder temporairement des modifications

```bash
# Mettre de côté les modifications en cours
git stash

# Voir la liste des stash
git stash list

# Réappliquer les modifications
git stash pop

# Appliquer un stash spécifique
git stash apply stash@{0}
```

---

## 📊 Statistiques du Dépôt

```bash
# Nombre de commits
git rev-list --count HEAD

# Contributeurs
git shortlog -sn

# Statistiques par fichier
git log --stat

# Lignes ajoutées/supprimées
git log --shortstat --oneline

# Fichiers les plus modifiés
git log --pretty=format: --name-only | sort | uniq -c | sort -rg | head -10
```

---

## 🚀 Workflow pour ce Projet

### Scénario 1 : Ajout d'une fonctionnalité

```bash
# Créer une branche
git checkout -b feature/administration

# Développer
# ... créer src/views/admin_view.py ...
# ... modifier app.py ...

# Tester
streamlit run app.py

# Commiter
git add src/views/admin_view.py app.py
git commit -m "feat: ajout module administration

- Gestion CRUD utilisateurs
- Configuration des permissions
- Logs d'activité"

# Fusionner
git checkout master
git merge feature/administration

# Pousser (si dépôt distant configuré)
git push
```

### Scénario 2 : Correction rapide

```bash
# Sur master directement (si petit changement)
git checkout master

# Modifier
# ... fix dans loans_view.py ...

# Commiter
git commit -am "fix: correction filtre devise dans liste prêts"

# Pousser
git push
```

### Scénario 3 : Travail collaboratif

```bash
# Récupérer les dernières modifications
git pull

# Créer une branche
git checkout -b feature/mon-travail

# Travailler
# ...

# Avant de fusionner, récupérer master à jour
git checkout master
git pull
git checkout feature/mon-travail
git rebase master  # ou git merge master

# Fusionner
git checkout master
git merge feature/mon-travail
git push
```

---

## 📞 Aide Rapide

```bash
# Aide générale
git help

# Aide sur une commande spécifique
git help commit
git help branch

# Version courte
git commit --help
```

---

## 🎯 Checklist Quotidienne

Avant de commencer à travailler :
- [ ] `git pull` (si dépôt distant)
- [ ] `git status` (vérifier l'état)

Pendant le travail :
- [ ] Commits fréquents et atomiques
- [ ] Messages de commit clairs

Avant de terminer :
- [ ] `git status` (vérifier qu'il ne reste rien)
- [ ] `git push` (si dépôt distant)

---

**Version Git** : Pour vérifier votre version :
```bash
git --version
```

**Configuration actuelle** :
```bash
# Voir toute la config
git config --list

# Config locale du projet
git config user.name
git config user.email
```

---

<div align="center">

**DMIS CEMAC** - Gestion de Versions avec Git

Janvier 2026

</div>
