# 📚 Guide d'utilisation du système DMIS CEMAC

## 🎯 Vue d'ensemble

Le système DMIS (Debt Management Information System) de la CEMAC est une application web complète pour la gestion de la dette publique des 6 pays membres :
- 🇨🇲 Cameroun (CMR)
- 🇬🇦 Gabon (GAB)
- 🇹🇩 Tchad (TCD)
- 🇨🇬 Congo (COG)
- 🇬🇶 Guinée Équatoriale (GNQ)
- 🇨🇫 République Centrafricaine (CAF)

## 🚀 Démarrage rapide

### 1. Lancement de l'application

```bash
cd /home/alannmatis/suivi-rc-dmis
source venv/bin/activate
streamlit run app.py
```

L'application sera accessible à l'adresse : **http://localhost:8501**

### 2. Connexion

Comptes disponibles par défaut :
- **Administrateur** : `admin` / `admin123`
- **Utilisateur** : `user` / `user123`

## 📋 Modules disponibles

### 1. 📊 Tableau de bord (Dashboard)

**Fonctionnalité** : Vue d'ensemble des statistiques clés
- Nombre de pays suivis
- Total des prêts enregistrés
- Montant total de la dette

**Utilisation** :
- Accédez au dashboard depuis le menu principal
- Les statistiques se mettent à jour automatiquement

---

### 2. 💰 Gestion des Prêts

**Fonctionnalités** :
- ✅ Liste complète des prêts avec filtres
- ✅ Ajout de nouveaux prêts
- ✅ Modification et suppression
- ✅ Recherche avancée
- ✅ Visualisation des détails

#### 2.1 Consulter la liste des prêts

1. Cliquez sur **"💰 Gestion des prêts"** dans le menu
2. Onglet **"Liste des prêts"** :
   - Statistiques en haut : Total prêts, Montant total, Prêts actifs, Taux moyen
   - Tableau interactif avec toutes les colonnes
   - Filtres disponibles :
     * Par pays
     * Par devise (XAF, USD, EUR, etc.)
     * Par statut (active, pending, completed, cancelled)

3. Pour voir les détails d'un prêt :
   - Sélectionnez un prêt dans la liste déroulante
   - Les détails s'affichent dans un panneau extensible
   - Actions disponibles : Modifier, Voir l'échéancier, Supprimer

#### 2.2 Créer un nouveau prêt

1. Onglet **"➕ Nouveau prêt"**
2. Remplissez le formulaire :
   - **Référence** : Identifiant unique (ex: LOAN-2024-001)
   - **Pays emprunteur** : Sélectionner parmi les 6 pays CEMAC
   - **Créancier** : Choisir dans la liste (BAD, BM, FMI, AFD, etc.)
   - **Devise** : XAF, USD, EUR, etc.
   - **Montant principal** : Montant du prêt
   - **Taux d'intérêt** : En pourcentage
   - **Type de taux** : Fixe ou Variable
   - **Date de signature** : Date du contrat
   - **Date d'échéance** : Date de fin de remboursement
   - **Période de grâce** : Nombre de mois sans remboursement
   - **Statut** : pending, active, completed, cancelled
   - **Notes** : Commentaires additionnels

3. Cliquez sur **"💾 Enregistrer le prêt"**

#### 2.3 Recherche avancée

1. Onglet **"🔍 Recherche avancée"**
2. Critères disponibles :
   - Recherche par référence (partielle)
   - Montant minimum et maximum
   - Devise spécifique
3. Résultats exportables en CSV

---

### 3. 🏦 Gestion des Créanciers

**Fonctionnalités** :
- ✅ Liste des créanciers avec statistiques
- ✅ Ajout de nouveaux créanciers
- ✅ Classification par type
- ✅ Suivi du nombre de prêts par créancier

#### 3.1 Consulter les créanciers

1. Menu **"🏦 Créanciers"**
2. Onglet **"Liste des créanciers"** :
   - Statistiques : Total, Bilatéraux, Multilatéraux
   - Tableau avec code, nom, type, pays, nombre de prêts
   - Filtre par type :
     * Bilatéral (pays à pays)
     * Multilatéral (institutions internationales)
     * Commercial (banques)
     * Fournisseur (supplier credits)

#### 3.2 Ajouter un créancier

1. Onglet **"➕ Nouveau créancier"**
2. Remplir :
   - **Code** : Acronyme court (ex: BAD, BM, FMI)
   - **Nom complet** : Nom officiel
   - **Type** : Sélectionner le type
   - **Pays d'origine** : Optionnel pour bilatéraux

---

### 4. 📈 Analyses et Requêtes

**Module le plus puissant** pour l'analyse de la dette

#### 4.1 Analyse par pays

1. Menu **"📈 Analyses et Requêtes"**
2. Onglet **"🌍 Analyse par pays"**
3. Sélectionner un ou plusieurs pays
4. Visualisations automatiques :
   - Métriques : Nombre de prêts, Dette totale, Taux moyen, Prêts actifs
   - **Graphique camembert** : Répartition par type de créancier
   - **Graphique en barres** : Dette par devise
   - **Comparaison multi-pays** : Si plusieurs pays sélectionnés
   - **Tableau détaillé** : Données complètes exportables

#### 4.2 Analyse par créancier

1. Onglet **"💰 Analyse par créancier"**
2. Graphiques disponibles :
   - **Top 10 créanciers** : Par montant total
   - **Répartition par type** : Pie chart des types de créanciers
   - **Scatter plot** : Nombre de prêts vs Montant (taille = taux moyen)
   - **Tableau détaillé** : Tous les créanciers actifs

#### 4.3 Évolution temporelle

1. Onglet **"📈 Évolution temporelle"**
2. Filtres :
   - Année de début
   - Année de fin
3. Graphiques :
   - **Évolution mensuelle** : Nouveaux prêts et montants dans le temps
   - **Évolution par pays** : Courbes comparatives par pays

#### 4.4 Requête personnalisée

**Pour les utilisateurs avancés**

1. Onglet **"🔍 Requête personnalisée"**

**Option A : Générateur simple**
- Sélectionner la table principale (loans, creditors, etc.)
- Choisir le regroupement (pays, créancier, devise, année, statut)
- Fonction d'agrégation (COUNT, SUM, AVG, MIN, MAX)
- Champ à agréger (principal_amount, interest_rate, etc.)
- Cliquer sur **"🔍 Générer et exécuter"**
- Résultats exportables en CSV

**Option B : Éditeur SQL avancé**
- Écrire une requête SQL SELECT personnalisée
- Exemples fournis dans le placeholder
- ⚠️ Seules les requêtes SELECT sont autorisées
- Résultats téléchargeables en CSV

**Exemple de requête SQL** :
```sql
SELECT 
    c.name_fr as pays,
    cr.name as creancier,
    COUNT(l.id) as nb_prets,
    SUM(l.principal_amount) as total_dette,
    AVG(l.interest_rate) as taux_moyen
FROM loans l
JOIN countries c ON l.country_id = c.id
LEFT JOIN creditors cr ON l.creditor_id = cr.id
WHERE l.status = 'active'
GROUP BY c.name_fr, cr.name
ORDER BY total_dette DESC;
```

---

### 5. 📥 Import de données (PDF)

**Module d'extraction automatique depuis PDF**

#### 5.1 Workflow d'import

1. Menu **"📥 Import"**
2. **Étape 1** : Uploader un fichier PDF
3. **Étape 2** : Extraction automatique
   - Le système analyse toutes les pages
   - Détecte et extrait les tableaux
   - Identifie le type de données (prêts, créanciers, échéanciers, etc.)

4. **Étape 3** : Prévisualisation
   - Voir tous les tableaux extraits
   - Type identifié automatiquement
   - Dimensions affichées

5. **Étape 4** : Mapping des colonnes
   - Le système suggère des correspondances automatiques
   - Possibilité de mapper manuellement chaque colonne
   - Validation des mappings

6. **Étape 5** : Édition des données
   - Tableau interactif avec `st.data_editor()`
   - Corriger les valeurs si nécessaire
   - Ajouter/supprimer des lignes

7. **Étape 6** : Validation et import
   - Vérification finale
   - Cliquer sur **"✅ Valider et importer"**
   - Insertion dans la base de données

#### 5.2 Types de tableaux reconnus

Le système identifie automatiquement :
- **Prêts** (loans)
- **Créanciers** (creditors)
- **Échéanciers** (payment_schedule)
- **Paiements** (payments)
- **Stock de dette** (debt_stock)
- **Service de la dette** (debt_service)
- **Taux de change** (exchange_rates)

---

### 6. 📅 Échéanciers de paiement

**🚧 Module en développement**

Fonctionnalités prévues :
- Génération automatique d'échéanciers
- Calculs d'amortissement linéaire
- Calculs d'annuités
- Gestion des périodes de grâce
- Suivi des paiements effectués vs prévus

---

### 7. ⚙️ Administration

**🚧 Module en développement**

Fonctionnalités prévues :
- Gestion des utilisateurs
- Configuration des rôles et permissions
- Logs d'activité
- Sauvegarde et restauration
- Configuration système

---

## 📊 Données disponibles actuellement

### Statistiques de la base de données

```
✅ 6 pays CEMAC
✅ 8 créanciers actifs
✅ 29 prêts enregistrés
✅ Montant total : 6,895,510,484.07 FCFA
✅ 7 devises configurées
✅ Taux de change disponibles
```

### Créanciers enregistrés

| Code | Nom | Type |
|------|-----|------|
| BAD | Banque Africaine de Développement | Multilatéral |
| BM | Banque Mondiale | Multilatéral |
| FMI | Fonds Monétaire International | Multilatéral |
| AFD | Agence Française de Développement | Bilatéral |
| BADEA | Banque Arabe pour le Développement Économique | Multilatéral |
| BDEAC | Banque de Développement des États de l'Afrique Centrale | Multilatéral |
| EXIM-CN | Export-Import Bank of China | Bilatéral |
| IDB | Banque Islamique de Développement | Multilatéral |

---

## 🔧 Maintenance

### Ajouter plus de données de test

```bash
python scripts/add_test_data.py
```

### Réinitialiser la base de données

```bash
rm data/dmis.sqlite
python -c "from src.models.database import init_database; init_database()"
python scripts/add_test_data.py
```

### Vérifier les logs

```bash
tail -f logs/streamlit.log
```

---

## 💡 Conseils d'utilisation

1. **Filtres** : Utilisez les filtres dans chaque module pour affiner vos recherches
2. **Export** : Tous les tableaux sont exportables en CSV
3. **Graphiques** : Les graphiques Plotly sont interactifs (zoom, sélection, export PNG)
4. **Recherche** : Utilisez la recherche avancée pour des critères complexes
5. **Requêtes SQL** : Pour des analyses sur mesure, utilisez l'éditeur SQL avancé

---

## 🐛 Résolution de problèmes

### L'application ne démarre pas
```bash
# Vérifier que le venv est activé
source venv/bin/activate

# Réinstaller les dépendances
pip install -r requirements.txt
```

### Erreur de base de données
```bash
# Recréer la base
rm data/dmis.sqlite
python -c "from src.models.database import init_database; init_database()"
```

### Erreur d'authentification
```bash
# Recréer les utilisateurs
rm config/users.yaml
# Redémarrer l'app
```

---

## 📞 Support

Pour toute question ou problème :
1. Consulter ce guide
2. Vérifier les logs : `logs/streamlit.log`
3. Tester avec des données de démonstration

---

**Version** : 1.0.0  
**Date** : Janvier 2025  
**Système** : DMIS CEMAC - Gestion de la Dette Publique
