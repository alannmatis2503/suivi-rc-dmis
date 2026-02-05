# 📊 Projet Suivi Dette Publique - Document de Conception

**Date de création** : 19 janvier 2026  
**Statut** : Conception validée, en attente de développement

---

## 🎯 Objectif du projet

Migrer l'application R Shiny "suivi-rc-dmis" vers Python et la déployer sur Hugging Face Spaces avec une base de données Turso (SQLite cloud).

---

## 🏗️ Architecture technique

### Stack technologique

| Composant | Technologie |
|-----------|-------------|
| **Frontend** | Streamlit |
| **Backend** | Python |
| **Base de données** | Turso (SQLite distribué) |
| **Hébergement** | Hugging Face Spaces |
| **Authentification** | Custom (hash bcrypt) |

### Configuration Turso sur HF Spaces

1. Créer le Space Streamlit
2. Dans `Settings` → `Repository secrets`, ajouter :
   - `TURSO_DATABASE_URL` : `libsql://suivi-dette-xxx.turso.io`
   - `TURSO_AUTH_TOKEN` : `eyJhbGc...`

---

## 🔐 Système d'authentification

| Rôle | Login | MDP | Droits |
|------|-------|-----|--------|
| **Superadmin** | `alann` | `alann` | Lecture + Écriture + Gestion des admins |
| **Admin** | Personnalisable | Personnalisable | Écriture sur tables spécifiques |
| **Utilisateur** | Aucun | Aucun | Consultation seule (dashboard) |

### Fonctionnalités auth
- Les admins peuvent modifier leur login/mdp
- Seul le superadmin peut créer/supprimer des admins
- Interface d'administration séparée du dashboard public

---

## 📊 Dashboard - 6 Modules

### Module 1 : Service prévisionnel (horizon 1 mois)
- Montants dus par devise
- Ventilation : Bilatéral | Multilatéral | Marché
- Nature : Principal | Intérêts | Commissions
- 📈 Histogramme échéances par semaine

### Module 2 : Service effectif vs prévisionnel
- Comparaison payé vs prévu
- Taux de réalisation (%)
- Liste échéances en retard/partielles
- 📊 Graphique prévu vs payé

### Module 3 : Arriérés en cours
- Par devise et nature
- Aging : <30j | 30-90j | >90j

### Module 4 : Tirages escomptés
- Montants par bailleur/devise
- Date décaissement prévue
- 📈 Flux entrants vs sortants

### Module 5 : Balance nette
- Tirages - Service = Solde
- Par devise/partenaire
- 📈 Courbe de liquidité

### Module 6 : Indicateurs restructuration
- Échéances restructurées du mois
- Impact sur service prévisionnel
- Tableau synthétique gestion active

---

## 🗄️ Modèle de données (11 tables)

### Tables de référence

#### DEVISES
```sql
CREATE TABLE DEVISES (
    code_devise TEXT PRIMARY KEY,  -- ISO 4217 : XAF, EUR, USD, CNY
    nom TEXT NOT NULL,
    taux_xaf REAL,                 -- Taux vs XAF
    date_maj_taux TEXT
);
```

#### CREANCIERS
```sql
CREATE TABLE CREANCIERS (
    id_creancier INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    categorie TEXT NOT NULL,       -- Bilatéral / Multilatéral / Marché / Commercial
    pays TEXT,                     -- France, USA, - (pour multilatéral)
    club TEXT                      -- Club de Paris / Club de Londres / Hors Club
);
```

#### USERS
```sql
CREATE TABLE USERS (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,            -- superadmin / admin
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT
);
```

### Table centrale

#### INSTRUMENTS_DETTE
```sql
CREATE TABLE INSTRUMENTS_DETTE (
    id_dette INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_accord TEXT,            -- Référence officielle du contrat
    id_creancier INTEGER NOT NULL,
    code_devise TEXT NOT NULL,
    type_dette TEXT NOT NULL,      -- Extérieure / Intérieure
    montant_contracte REAL NOT NULL,
    date_signature TEXT NOT NULL,
    date_echeance_finale TEXT,
    taux_interet REAL,
    type_taux TEXT,                -- Fixe / Variable / Mixte
    reference_taux TEXT,           -- EURIBOR, LIBOR, SOFR si variable
    commissions REAL,
    grace_period_mois INTEGER,
    frequence_remboursement TEXT,  -- Mensuel / Trimestriel / Semestriel / Annuel
    modalites_remboursement TEXT,
    element_don REAL,              -- % de concessionnalité (0-100) : >35% = prêt très concessionnel
    type_financement TEXT,         -- Prêt / Prêt concessionnel / Don remboursable / Garantie appelée
    statut TEXT DEFAULT 'Actif',   -- Actif / Clos / Suspendu
    FOREIGN KEY (id_creancier) REFERENCES CREANCIERS(id_creancier),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
```

### Tables liées aux instruments

#### ECHEANCES_SERVICE
```sql
CREATE TABLE ECHEANCES_SERVICE (
    id_echeance INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette INTEGER NOT NULL,
    date_echeance TEXT NOT NULL,
    principal_du REAL DEFAULT 0,
    interets_dus REAL DEFAULT 0,
    commissions REAL DEFAULT 0,
    penalites REAL DEFAULT 0,
    montant_total_du REAL,         -- Calculé : Principal + Intérêts + Commissions + Pénalités
    statut TEXT DEFAULT 'Prévu',   -- Prévu / Payé / En retard / Partiel
    date_paiement TEXT,
    montant_paye REAL DEFAULT 0,
    FOREIGN KEY (id_dette) REFERENCES INSTRUMENTS_DETTE(id_dette)
);
```

#### DECAISSEMENTS
```sql
CREATE TABLE DECAISSEMENTS (
    id_decaissement INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette INTEGER NOT NULL,
    date_decaissement_prevue TEXT,
    date_decaissement_effectif TEXT,
    montant_prevu REAL,
    montant_decaisse REAL,
    code_devise TEXT NOT NULL,
    projet_programme TEXT,
    FOREIGN KEY (id_dette) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
```

#### GARANTIES_RETROCESSIONS
```sql
CREATE TABLE GARANTIES_RETROCESSIONS (
    id_garantie INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette_origine INTEGER,      -- FK optionnelle : dette couverte par la garantie
    entite_beneficiaire TEXT NOT NULL,
    montant_garanti REAL NOT NULL,
    code_devise TEXT NOT NULL,
    taux_garantie REAL DEFAULT 100, -- % du montant garanti par l'État
    conditions_declenchement TEXT,
    statut_garantie TEXT DEFAULT 'Active', -- Active / Appelée / Expirée
    date_appel TEXT,               -- Date à laquelle la garantie a été appelée
    id_dette_resultante INTEGER,   -- FK : dette gouvernementale créée suite à l'appel
    FOREIGN KEY (id_dette_origine) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (id_dette_resultante) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
```

#### DONS_ASSISTANCE
```sql
-- NOTE : Cette table contient uniquement les dons purs (100% non remboursables)
-- Les prêts concessionnels (taux très bas, longue grâce) sont dans INSTRUMENTS_DETTE
CREATE TABLE DONS_ASSISTANCE (
    id_don INTEGER PRIMARY KEY AUTOINCREMENT,
    id_dette INTEGER,              -- FK optionnelle si don accompagne un prêt
    donateur TEXT NOT NULL,
    type_don TEXT,                 -- Budgétaire / Projet / Assistance technique / Annulation de dette
    montant REAL NOT NULL,
    code_devise TEXT NOT NULL,
    date_signature TEXT,
    date_decaissement TEXT,
    projet_programme TEXT,
    conditions_don TEXT,           -- Conditions d'utilisation ou de décaissement
    FOREIGN KEY (id_dette) REFERENCES INSTRUMENTS_DETTE(id_dette),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
```

### Tables liées aux échéances

#### PAIEMENTS
```sql
CREATE TABLE PAIEMENTS (
    id_paiement INTEGER PRIMARY KEY AUTOINCREMENT,
    id_echeance INTEGER NOT NULL,
    date_paiement TEXT NOT NULL,
    montant_paye REAL NOT NULL,
    code_devise TEXT NOT NULL,
    type_paiement TEXT NOT NULL,   -- Principal / Intérêt / Commissions
    reference_paiement TEXT,
    FOREIGN KEY (id_echeance) REFERENCES ECHEANCES_SERVICE(id_echeance),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
```

#### ARRIERES
```sql
CREATE TABLE ARRIERES (
    id_arriere INTEGER PRIMARY KEY AUTOINCREMENT,
    id_echeance INTEGER NOT NULL,
    montant_retard REAL NOT NULL,
    type_arriere TEXT NOT NULL,    -- Principal / Intérêts / Frais
    code_devise TEXT NOT NULL,
    date_origine TEXT NOT NULL,
    jours_retard INTEGER,          -- Calculé pour aging
    penalites_accumulees REAL DEFAULT 0,
    statut TEXT DEFAULT 'En cours', -- En cours / Réglé / Annulé
    plan_apurement TEXT,
    FOREIGN KEY (id_echeance) REFERENCES ECHEANCES_SERVICE(id_echeance),
    FOREIGN KEY (code_devise) REFERENCES DEVISES(code_devise)
);
```

#### RESTRUCTURATION
```sql
CREATE TABLE RESTRUCTURATION (
    id_restructuration INTEGER PRIMARY KEY AUTOINCREMENT,
    id_echeance INTEGER NOT NULL,
    type_restructuration TEXT NOT NULL, -- Rééchelonnement / Annulation partielle / Refinancement
    principal_du REAL,
    interets_dus REAL,
    commissions REAL,
    nouvelles_conditions TEXT,
    statut TEXT DEFAULT 'Prévu',   -- Prévu / Payé / En retard
    date_paiement TEXT,
    montant_paye REAL,
    FOREIGN KEY (id_echeance) REFERENCES ECHEANCES_SERVICE(id_echeance)
);
```

### Table d'audit

#### AUDIT_LOG
```sql
CREATE TABLE AUDIT_LOG (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_modifiee TEXT NOT NULL,
    id_enregistrement INTEGER NOT NULL,
    action TEXT NOT NULL,          -- INSERT / UPDATE / DELETE
    anciennes_valeurs TEXT,        -- JSON
    nouvelles_valeurs TEXT,        -- JSON
    user_id INTEGER,
    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES USERS(id)
);
```

---

## � Workflows métier spécifiques

### Conversion d'une garantie appelée en dette

**Processus** :
1. Une garantie a le statut `Active` dans `GARANTIES_RETROCESSIONS`
2. L'entité bénéficiaire fait défaut → la garantie est appelée
3. **Actions à effectuer** :
   - Mettre à jour `statut_garantie` → `'Appelée'`
   - Renseigner `date_appel`
   - Créer un nouvel enregistrement dans `INSTRUMENTS_DETTE` avec :
     - `type_financement` = `'Garantie appelée'`
     - `montant_contracte` = montant de la garantie appelée
     - `id_creancier` = créancier de l'entité défaillante (devient créancier de l'État)
   - Mettre à jour `id_dette_resultante` dans `GARANTIES_RETROCESSIONS` avec l'ID de la nouvelle dette
4. Générer les `ECHEANCES_SERVICE` selon les conditions de remboursement négociées

**Exemple** :
- Une entreprise publique emprunte 10M€ auprès d'une banque commerciale
- L'État garantit 80% (8M€)
- L'entreprise fait défaut
- → Création d'une dette de 8M€ dans `INSTRUMENTS_DETTE` (type: "Garantie appelée")

### Distinction Dons vs Prêts concessionnels

**Élément-don (grant element)** : mesure le niveau de concessionnalité selon la formule du FMI/Banque Mondiale.

| Élément-don | Classification | Table de stockage |
|-------------|----------------|-------------------|
| 100% | Don pur (non remboursable) | `DONS_ASSISTANCE` |
| 35-99% | Prêt très concessionnel | `INSTRUMENTS_DETTE` (`type_financement` = 'Prêt concessionnel') |
| 0-34% | Prêt commercial/semi-concessionnel | `INSTRUMENTS_DETTE` (`type_financement` = 'Prêt') |

**Exemples** :
- Taux 0%, grâce 10 ans, remboursement 40 ans → élément-don ≈ 60% → `INSTRUMENTS_DETTE` (concessionnel)
- Subvention budgétaire 100% → élément-don = 100% → `DONS_ASSISTANCE`
- Annulation de dette → `DONS_ASSISTANCE` (`type_don` = 'Annulation de dette')

---

## �🔗 Relations entre tables

| Table Parent | Table Enfant | Type | FK |
|--------------|--------------|------|-----|
| CREANCIERS | INSTRUMENTS_DETTE | 1 → N | id_creancier |
| DEVISES | INSTRUMENTS_DETTE | 1 → N | code_devise |
| INSTRUMENTS_DETTE | ECHEANCES_SERVICE | 1 → N | id_dette |
| INSTRUMENTS_DETTE | DECAISSEMENTS | 1 → N | id_dette |
| INSTRUMENTS_DETTE | GARANTIES_RETROCESSIONS | 1 → N | id_dette_origine (optionnel) |
| GARANTIES_RETROCESSIONS | INSTRUMENTS_DETTE | 1 → 1 | id_dette_resultante (quand appelée) |
| INSTRUMENTS_DETTE | DONS_ASSISTANCE | 1 → N | id_dette (optionnel) |
| ECHEANCES_SERVICE | PAIEMENTS | 1 → N | id_echeance |
| ECHEANCES_SERVICE | ARRIERES | 1 → N | id_echeance |
| ECHEANCES_SERVICE | RESTRUCTURATION | 1 → N | id_echeance |
| USERS | AUDIT_LOG | 1 → N | user_id |

---

## 📋 Mapping Dashboard ↔ Tables

| Module Dashboard | Tables utilisées | Requêtes principales |
|------------------|------------------|---------------------|
| **1. Service prévisionnel** | ECHEANCES_SERVICE + INSTRUMENTS_DETTE + CREANCIERS | `WHERE Date_echeance BETWEEN TODAY AND TODAY+30` |
| **2. Service effectif** | ECHEANCES_SERVICE + PAIEMENTS | JOIN pour comparer prévu vs payé |
| **3. Arriérés** | ARRIERES + ECHEANCES_SERVICE | Calcul aging par `jours_retard` |
| **4. Tirages escomptés** | DECAISSEMENTS + INSTRUMENTS_DETTE | `WHERE date_decaissement_effectif IS NULL` |
| **5. Balance nette** | DECAISSEMENTS - ECHEANCES_SERVICE | Agrégation par devise/partenaire |
| **6. Restructuration** | RESTRUCTURATION + ECHEANCES_SERVICE | `WHERE mois courant` |

---

## 📥 Modes d'alimentation des données

### Mode 1 : Import tables (technique)

**Usage** : Initialisation ou mises à jour massives par un admin technique.

**Fichiers Excel/CSV structurés** pour alimenter directement chaque table :
- `import_devises.xlsx`
- `import_creanciers.xlsx`
- `import_instruments_dette.xlsx`
- `import_echeances_service.xlsx`
- `import_decaissements.xlsx`
- `import_garanties.xlsx`
- `import_paiements.xlsx`

**Validation** : Contrôle de cohérence des FK, formats de dates, codes devises ISO.

### Mode 2 : Import Dashboard Direct (terrain)

**Usage** : Collecte mensuelle auprès des **points focaux APU** (Ministères, Établissements publics, Entreprises publiques).

**Principe** : Un fichier Excel minimal consolidé contenant uniquement les informations nécessaires au dashboard, sans complexité technique (pas de FK, pas d'IDs).

**Fichier maquette** : `MAQUETTE_Collecte_APU_{PAYS}.xlsx`

**Onglets du fichier de collecte** :

| Onglet | Colonnes | Description |
|--------|----------|-------------|
| **1. Identification** | Pays, Entité, Point focal, Période, Date soumission | Métadonnées du fichier |
| **2. Échéances_Prevues** | Créancier, Devise, Principal dû, Intérêts dus, Commissions, Date échéance | Échéances prévisionnelles du mois |
| **3. Paiements_Effectués** | Créancier, Devise, Montant payé, Date paiement, Type (P/I/C) | Paiements réalisés |
| **4. Tirages_Prevus** | Créancier, Devise, Montant prévu, Date prévue, Projet/Programme | Décaissements attendus |
| **5. Arrieres** | Créancier, Devise, Montant en retard, Date origine, Jours retard | Arriérés déclarés |
| **6. Garanties_Appelees** | Bénéficiaire, Créancier, Devise, Montant appelé, Date appel | Nouvelles garanties appelées |
| **7. Listes_Reference** | Créanciers (liste), Devises (liste) | Listes déroulantes pour validation |

**Workflow de collecte** :
1. Admin génère et envoie la maquette vide aux points focaux (début de mois)
2. Points focaux remplissent et renvoient le fichier (avant le 5 du mois suivant)
3. Admin importe le fichier via l'interface Streamlit
4. Système valide, rapproche et alimente les tables

### Mode 3 : Saisie formulaire (questionnaire)

**Usage** : Saisie ponctuelle rapide via interface Streamlit.

**Principe** : Formulaire avec uniquement les **champs minimaux** et listes déroulantes pré-remplies.

**Champs du questionnaire** :
- Créancier (liste déroulante)
- Devise (liste déroulante)
- Type d'opération : Échéance / Paiement / Tirage / Arriéré
- Montant
- Date
- Nature : Principal / Intérêts / Commissions
- Commentaire (optionnel)

**Validation** : Contrôles en temps réel, confirmation avant enregistrement.

### Maquettes Excel à produire

| Fichier | Usage | Destinataire |
|---------|-------|--------------|
| `templates/MAQUETTE_Import_Tables.xlsx` | Import technique complet (multi-onglets) | Admin technique |
| `templates/MAQUETTE_Collecte_APU_CMR.xlsx` | Collecte terrain Cameroun | Points focaux APU |
| `templates/MAQUETTE_Collecte_APU_TEMPLATE.xlsx` | Template générique (à dupliquer par pays) | Admin |

### Workflow mensuel typique

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CYCLE MENSUEL                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  J-5 (fin mois M-1)     Admin envoie maquettes vides aux APU       │
│         ↓                                                           │
│  J+5 (début mois M)     Points focaux renvoient fichiers remplis   │
│         ↓                                                           │
│  J+5 à J+10             Admin importe et valide les données        │
│         ↓                                                           │
│  Pendant mois M         Saisie ponctuelle si nouvelles infos       │
│         ↓                                                           │
│  Fin mois M             Rapprochement effectif vs prévisionnel     │
│         ↓                                                           │
│  J-5 (fin mois M)       Export rapport + envoi nouvelles maquettes │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📁 Structure de fichiers prévue

```
suivi-dette/
├── app.py                      # Dashboard Streamlit principal
├── requirements.txt
├── README.md
├── .gitignore
│
├── config/
│   └── settings.py             # Configuration (Turso URL, etc.)
│
├── models/
│   ├── __init__.py
│   ├── database.py             # Connexion Turso
│   ├── schemas.py              # Définition des tables
│   └── queries.py              # Requêtes SQL préparées
│
├── pages/                      # Pages Streamlit multi-pages
│   ├── 1_📊_Service_Previsionnel.py
│   ├── 2_📈_Service_Effectif.py
│   ├── 3_⚠️_Arrieres.py
│   ├── 4_💰_Tirages_Escomptes.py
│   ├── 5_⚖️_Balance_Nette.py
│   ├── 6_🔄_Restructuration.py
│   ├── 7_🔐_Admin_Dettes.py
│   ├── 8_🔐_Admin_Echeances.py
│   ├── 9_🔐_Admin_Paiements.py
│   ├── 10_🔐_Admin_Garanties.py
│   ├── 11_🔐_Admin_Creanciers.py
│   ├── 12_🔐_Admin_Devises.py
│   ├── 13_👤_Admin_Utilisateurs.py
│   ├── 14_📋_Audit.py
│   └── 15_📥_Import_Donnees.py  # Module d'import
│
├── components/
│   ├── auth.py                 # Authentification
│   ├── charts.py               # Graphiques réutilisables
│   ├── filters.py              # Filtres (date, devise, créancier)
│   └── import_handler.py       # Traitement des imports Excel/CSV
│
├── templates/                  # Maquettes Excel pour import
│   ├── MAQUETTE_Import_Tables.xlsx          # Import technique (admin)
│   ├── MAQUETTE_Collecte_APU_TEMPLATE.xlsx  # Template générique
│   └── MAQUETTE_Collecte_APU_CMR.xlsx       # Maquette Cameroun
│
├── scripts/                    # Scripts locaux (pas sur HF)
│   ├── init_db.py              # Initialisation base Turso
│   ├── migrate_db.py           # Migrations
│   ├── populate_sample.py      # Données de test
│   ├── backup_db.py            # Sauvegarde
│   └── generate_templates.py   # Génération des maquettes Excel
│
└── CONCEPTION_PROJET.md        # Ce fichier
```

---

## ✅ Décisions de conception validées

| Question | Décision |
|----------|----------|
| Plateforme déploiement | Hugging Face Spaces |
| Base de données | Turso (SQLite cloud) |
| Garanties liées à Instruments ? | Oui, FK optionnelle (origine + résultante) |
| Conversion garantie appelée | Crée une nouvelle dette dans INSTRUMENTS_DETTE |
| Catégorie créancier | Nouvelle table CREANCIERS |
| Dons liés ? | Table indépendante, FK optionnelle |
| Dons vs Prêts concessionnels | Dons purs dans DONS_ASSISTANCE ; prêts concessionnels dans INSTRUMENTS_DETTE avec element_don |
| Table DEVISES | Oui, avec taux de change |
| Audit trail | Table AUDIT_LOG centralisée |
| Modes d'alimentation | 3 modes : Import tables (technique), Import APU (terrain), Saisie formulaire |
| Maquettes Excel | Template générique + déclinaison par pays (CMR en premier) |

---

## 🚀 Prochaines étapes

### Phase 1 : Infrastructure
1. [ ] Installer CLI Turso et créer la base
2. [ ] Créer les tables avec le script init_db.py
3. [ ] Insérer le superadmin (alann/alann)
4. [ ] Générer les maquettes Excel (templates/)

### Phase 2 : Développement
5. [ ] Développer les composants de base (auth, database, filters)
6. [ ] Développer les 6 pages dashboard public
7. [ ] Développer les pages admin (CRUD)
8. [ ] Développer le module d'import (Mode 1, 2, 3)
9. [ ] Développer le questionnaire de saisie rapide

### Phase 3 : Déploiement
10. [ ] Tester localement avec données de test
11. [ ] Déployer sur HF Spaces
12. [ ] Configurer les secrets Turso sur HF
13. [ ] Former les points focaux APU à l'utilisation des maquettes

---

## 📝 Notes

- Usage prévu : ~10-15 utilisateurs/jour en consultation
- Les modifications de données se font via interface admin authentifiée
- Les migrations de schéma se font via scripts locaux
- **Points focaux APU** : contacts dans les Administrations Publiques (Ministères, Établissements publics, Entreprises publiques) responsables de la remontée mensuelle des données dette
- **Fréquence de collecte** : mensuelle (fichiers envoyés avant le 5 du mois suivant)
- **Pays initial** : Cameroun (CMR) - autres pays à ajouter selon besoin
