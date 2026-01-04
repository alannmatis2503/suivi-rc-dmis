# 🎯 DÉMARRAGE RAPIDE - DMIS CEMAC

## ✅ L'application est prête !

Tous les modules ont été développés et sont fonctionnels.

---

## 🚀 Lancer l'application

### Option 1 : Démarrage simple
```bash
cd /home/alannmatis/suivi-rc-dmis
source venv/bin/activate
streamlit run app.py
```

### Option 2 : Démarrage en arrière-plan
```bash
cd /home/alannmatis/suivi-rc-dmis
source venv/bin/activate
nohup streamlit run app.py &
```

**L'application sera accessible à** : http://localhost:8501

---

## 🔑 Connexion

| Utilisateur | Mot de passe | Rôle |
|-------------|--------------|------|
| **admin** | admin123 | Administrateur |
| **user** | user123 | Saisie |

---

## 📋 Que faire maintenant ?

### 1️⃣ Tester les modules un par un

#### A. Gestion des Prêts 💰
1. Menu latéral → "💰 Gestion des prêts"
2. Onglet "Liste des prêts" : Voir les 29 prêts de test
3. Filtrer par pays (ex: Cameroun)
4. Sélectionner un prêt pour voir les détails
5. Onglet "Nouveau prêt" : Créer un prêt
6. Onglet "Recherche" : Chercher par critères

#### B. Analyses Graphiques 📈
1. Menu → "📈 Analyses et requêtes"
2. Onglet "Analyse par pays"
   - Sélectionner 1 ou plusieurs pays
   - Observer les graphiques interactifs
3. Onglet "Analyse par créancier"
   - Voir le Top 10
   - Explorer les graphiques
4. Onglet "Évolution temporelle"
   - Choisir une période
   - Voir les tendances
5. Onglet "Requête personnalisée"
   - Essayer le générateur simple
   - Ou écrire une requête SQL

#### C. Créanciers 🏦
1. Menu → "🏦 Créanciers"
2. Voir la liste des 8 créanciers
3. Filtrer par type
4. Ajouter un nouveau créancier

#### D. Import PDF 📥
1. Menu → "📥 Import"
2. Uploader un PDF (ex: data/Sample_Dette.pdf)
3. Suivre le workflow en 6 étapes
4. Valider et importer

---

### 2️⃣ Explorer les données

#### Quelques exemples de requêtes SQL

**Dette totale par pays :**
```sql
SELECT 
    c.name_fr as Pays,
    COUNT(l.id) as "Nombre de prêts",
    SUM(l.principal_amount) as "Dette totale",
    AVG(l.interest_rate) as "Taux moyen"
FROM loans l
JOIN countries c ON l.country_id = c.id
GROUP BY c.name_fr
ORDER BY "Dette totale" DESC;
```

**Top 5 créanciers :**
```sql
SELECT 
    cr.name as Créancier,
    cr.type as Type,
    COUNT(l.id) as "Nb prêts",
    SUM(l.principal_amount) as Montant
FROM creditors cr
LEFT JOIN loans l ON cr.id = l.creditor_id
GROUP BY cr.name, cr.type
ORDER BY Montant DESC
LIMIT 5;
```

**Prêts actifs par devise :**
```sql
SELECT 
    currency_code as Devise,
    COUNT(*) as "Nb prêts",
    SUM(principal_amount) as "Total"
FROM loans
WHERE status = 'active'
GROUP BY currency_code;
```

---

### 3️⃣ Créer vos propres données

#### Ajouter un prêt manuellement
1. Menu → Gestion des prêts → Nouveau prêt
2. Remplir tous les champs
3. Enregistrer

#### Ajouter un créancier
1. Menu → Créanciers → Nouveau créancier
2. Code, Nom, Type, Pays
3. Enregistrer

#### Réinitialiser avec plus de données
```bash
python scripts/add_test_data.py
```

---

## 📊 Données actuelles

### Base de données (data/dmis.sqlite)
- ✅ **6 pays** CEMAC (Cameroun, Gabon, Tchad, Congo, Guinée Équatoriale, Centrafrique)
- ✅ **29 prêts** de test
- ✅ **8 créanciers** (BAD, BM, FMI, AFD, BADEA, BDEAC, EXIM-CN, IDB)
- ✅ **7 devises** (XAF, USD, EUR, GBP, JPY, CHF, CNY)
- ✅ **Dette totale** : 6,895,510,484.07 FCFA

---

## 📚 Documentation Complète

| Document | Utilisation |
|----------|-------------|
| **[PROJET_COMPLET.md](PROJET_COMPLET.md)** | 👈 **Commencez ici** : Vue d'ensemble complète |
| **[GUIDE_UTILISATION.md](GUIDE_UTILISATION.md)** | Guide utilisateur détaillé de tous les modules |
| **[MODULES_DEVELOPPES.md](MODULES_DEVELOPPES.md)** | Documentation technique pour développeurs |
| **[README.md](README.md)** | Présentation générale du projet |

---

## 🎨 Fonctionnalités Clés

### ✅ Complètes et testables
- [x] Gestion des prêts (CRUD)
- [x] Gestion des créanciers
- [x] Analyses par pays avec graphiques
- [x] Analyses par créancier
- [x] Évolution temporelle
- [x] Requêtes SQL personnalisées
- [x] Import de tableaux depuis PDF
- [x] Authentification multi-utilisateurs
- [x] Interface multi-langue (FR/EN/ES)
- [x] Export des résultats en CSV

### 🚧 À développer
- [ ] Génération d'échéanciers automatiques
- [ ] Module d'administration avancé

---

## 💡 Conseils

### Pour une démonstration efficace
1. **Commencez par les analyses** : Elles sont les plus visuelles
   - Menu → Analyses → Analyse par pays → Sélectionnez 2 pays
   - Observez les graphiques de comparaison

2. **Montrez les requêtes SQL** : C'est la fonctionnalité la plus puissante
   - Menu → Analyses → Requête personnalisée
   - Collez une des requêtes d'exemple ci-dessus

3. **Créez un nouveau prêt** : Pour montrer le CRUD
   - Menu → Gestion des prêts → Nouveau prêt
   - Remplissez et enregistrez
   - Vérifiez qu'il apparaît dans la liste

4. **Import PDF** : Si vous avez un PDF avec tableaux
   - Menu → Import
   - Uploadez et suivez le workflow

### Graphiques interactifs
- **Zoom** : Sélectionner une zone avec la souris
- **Pan** : Maintenir et glisser
- **Reset** : Double-cliquer
- **Export** : Bouton 📷 en haut à droite
- **Hover** : Survoler pour voir les détails

---

## 🔧 Commandes Utiles

### Arrêter l'application
```bash
pkill -f "streamlit run"
```

### Voir les logs en temps réel
```bash
tail -f logs/streamlit.log
```

### Réinitialiser la base de données
```bash
cd /home/alannmatis/suivi-rc-dmis
rm data/dmis.sqlite
source venv/bin/activate
python -c "from src.models.database import init_database; init_database()"
python scripts/add_test_data.py
```

### Vérifier le statut de l'app
```bash
curl http://localhost:8501/_stcore/health
```

---

## 🐛 En cas de problème

### L'application ne démarre pas
```bash
cd /home/alannmatis/suivi-rc-dmis
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Erreur de base de données
```bash
rm data/dmis.sqlite
python -c "from src.models.database import init_database; init_database()"
```

### Problème d'authentification
```bash
rm config/users.yaml
# Redémarrez l'app, les users seront recréés
```

---

## 📞 Support

Pour toute question :
1. Consultez [GUIDE_UTILISATION.md](GUIDE_UTILISATION.md)
2. Vérifiez [PROJET_COMPLET.md](PROJET_COMPLET.md)
3. Regardez les logs : `logs/streamlit.log`

---

## 🎉 C'est parti !

L'application est **prête à l'emploi**. 

**Accédez à** : http://localhost:8501

**Connectez-vous avec** : admin / admin123

**Explorez les 7 modules fonctionnels !** 🚀

---

<div align="center">

**DMIS CEMAC v1.0.0**

*Système de Gestion de la Dette Publique*

✅ **OPÉRATIONNEL**

</div>
