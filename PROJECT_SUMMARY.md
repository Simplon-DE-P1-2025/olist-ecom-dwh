# 📦 Projet Olist E-commerce DWH - Livraison Complète

## ✅ Ce qui a été créé

### 🎯 Vue d'ensemble
Projet complet de **Data Warehouse** pour l'analyse e-commerce avec architecture médaillon (Bronze/Silver/Gold), gestion moderne avec **uv**, validation **Pandera**, et exploration interactive **Marimo**.

---

## 📂 Structure du projet (34 fichiers)

### 📄 Documentation (6 fichiers)
- ✅ `README.md` - Documentation principale complète
- ✅ `QUICKSTART.md` - Guide de démarrage rapide
- ✅ `ARCHITECTURE.md` - Architecture détaillée du DWH
- ✅ `SILVER_PROCESS.md` - Détail des transformations Silver
- ✅ `LICENSE` - Licence MIT
- ✅ `.env.example` - Template de configuration

### ⚙️ Configuration (7 fichiers)
- ✅ `pyproject.toml` - Dépendances et config du projet (uv)
- ✅ `.python-version` - Version Python (3.11)
- ✅ `.gitignore` - Fichiers à ignorer
- ✅ `config/settings.py` - Configuration centralisée Pydantic
- ✅ `config/schemas/bronze_schemas.py` - Schémas de validation Bronze
- ✅ `config/schemas/silver_schemas.py` - Schémas de validation Silver
- ✅ `config/schemas/gold_schemas.py` - Schémas de validation Gold (à compléter)

### 🐍 Code Python (13 fichiers)
**Orchestration**:
- ✅ `main.py` - Pipeline ETL principal avec CLI

**Extraction (Bronze)**:
- ✅ `src/olist_dwh/extraction/load_to_bronze.py` - Chargement CSV → Bronze

**Transformation**:
- ✅ `src/olist_dwh/transformation/bronze_to_silver.py` - Nettoyage Bronze → Silver
- ✅ `src/olist_dwh/transformation/silver_to_gold.py` - Modèle dimensionnel Silver → Gold

**Validation**:
- ✅ `src/olist_dwh/validation/validators.py` - Validation Pandera avec quarantaine

**Utilitaires**:
- ✅ `src/olist_dwh/utils/database.py` - Gestionnaire SQLite/SQLAlchemy
- ✅ `src/olist_dwh/utils/logger.py` - Logging avec Loguru

**Tous les __init__.py** (6 fichiers)

### 📓 Notebooks Marimo (3 fichiers)
- ✅ `notebooks/01_exploration.py` - Exploration interactive des données
- ✅ `notebooks/02_data_quality.py` - Analyse de qualité des données
- ✅ `notebooks/03_analytics.py` - Dashboard d'analyses business

### 📊 Requêtes SQL (2 fichiers)
- ✅ `sql/analysis/customer_analytics.sql` - Analyses clients (RFM, Cohortes, CLV, Churn)
- ✅ `sql/analysis/product_analytics.sql` - Analyses produits (Top produits, Catégories, Panier)

### 🧪 Tests (2 fichiers)
- ✅ `tests/test_pipeline.py` - Tests unitaires et d'intégration
- ✅ `tests/__init__.py`

---

## 🚀 Fonctionnalités clés

### Architecture Médaillon
```
CSV Files → Bronze (Raw) → Silver (Clean) → Gold (Dimensional Model)
```

### Couches de données

**🥉 Bronze Layer** (9 tables)
- Données brutes, aucune transformation
- Traçabilité complète
- Format: SQLite

**🥈 Silver Layer** (9 tables nettoyées)
- Validation Pandera
- Nettoyage des doublons et valeurs manquantes
- Enrichissement (calculs, jointures)
- Quarantaine des données invalides

**🥇 Gold Layer** (Star Schema)
- **5 Dimensions**: customers, products, sellers, time, geography
- **2 Faits**: orders (commande level), order_items (item level)
- Index optimisés pour performance
- Prêt pour analyse

### Analyses disponibles

**Analyses clients**:
- ✅ Segmentation RFM (Recency, Frequency, Monetary)
- ✅ Analyse de cohorte et rétention
- ✅ Customer Lifetime Value (CLV)
- ✅ Top 100 clients
- ✅ Analyse de churn

**Analyses produits**:
- ✅ Top produits par revenu
- ✅ Performance par catégorie
- ✅ Analyse du panier moyen
- ✅ Market Basket Analysis (produits achetés ensemble)
- ✅ Saisonnalité des ventes
- ✅ Analyse de rentabilité
- ✅ Identification produits sous-performants

**Analyses business**:
- ✅ KPIs globaux (revenus, clients, satisfaction)
- ✅ Évolution temporelle du CA
- ✅ Distribution géographique
- ✅ Performance des vendeurs
- ✅ Analyses de satisfaction
- ✅ Impact logistique sur les notes (retards vs satisfaction)
- ✅ Catégories, fret, mensualités, articles/commande (notebook 03)

---

## 🛠️ Technologies utilisées

### Core
- **Python 3.11+**
- **uv** - Gestionnaire de packages ultra-rapide
- **SQLite** - Base de données embarquée
- **SQLAlchemy** - ORM

### Data Processing
- **Pandas** - Manipulation de données
- **Polars** - Alternative performante (disponible)
- **Pandera** - Validation de schémas

### Visualization
- **Marimo** - Notebooks réactifs
- **Plotly** - Graphiques interactifs
- **Matplotlib/Seaborn** - Graphiques statiques

### Dev Tools
- **Pytest** - Tests
- **Black** - Formatage
- **Ruff** - Linting
- **Loguru** - Logging
- **Pydantic** - Configuration

---

## 📋 Instructions de démarrage

### 1️⃣ Installation

```bash
# Cloner le projet
git clone <votre-repo>
cd olist-ecommerce-dwh

# Installer uv (si nécessaire)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Créer l'environnement et installer les dépendances
uv sync

# Activer l'environnement
source .venv/bin/activate
```

### 2️⃣ Télécharger les données

1. Dataset Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
2. Extraire tous les CSV dans `data/raw/`

Fichiers requis (9 CSV):
- olist_customers_dataset.csv
- olist_orders_dataset.csv
- olist_order_items_dataset.csv
- olist_order_payments_dataset.csv
- olist_order_reviews_dataset.csv
- olist_products_dataset.csv
- olist_sellers_dataset.csv
- olist_geolocation_dataset.csv
- product_category_name_translation.csv

### 3️⃣ Exécuter le pipeline

```bash
# Pipeline complet (recommandé)
uv run python main.py --full

# Ou étape par étape
uv run python main.py --bronze
uv run python main.py --silver
uv run python main.py --gold
```

### 4️⃣ Explorer avec Marimo

```bash
# Exploration
uv run marimo edit notebooks/01_exploration.py

# Qualité des données
uv run marimo edit notebooks/02_data_quality.py

# Analyses business
uv run marimo edit notebooks/03_analytics.py
```

### 5️⃣ Exécuter les analyses SQL

```bash
# Analyses clients
sqlite3 data/gold/olist_gold.db < sql/analysis/customer_analytics.sql

# Analyses produits
sqlite3 data/gold/olist_gold.db < sql/analysis/product_analytics.sql
```

---

## 📊 Données attendues après exécution

### Bronze Layer
```
customers:          99,441 rows
orders:             99,441 rows
order_items:       112,650 rows
order_payments:    103,886 rows
order_reviews:      99,224 rows
products:           32,951 rows
sellers:             3,095 rows
geolocation:     1,000,163 rows
category_translation: 71 rows
```

### Silver Layer
- Mêmes tables nettoyées et enrichies
- Colonnes calculées ajoutées
- Doublons supprimés

### Gold Layer (Star Schema)
```
Dimensions:
- dim_customers:    99,441 rows
- dim_products:     32,951 rows
- dim_sellers:       3,095 rows
- dim_time:           ~730 rows
- dim_geography:     4,119 rows

Faits:
- fact_orders:      ~100,000 rows
- fact_order_items: ~112,000 rows
```

---

## 🎯 Cas d'usage analytiques

1. **Segmentation client** - Identifier les clients VIP, à risque, perdus
2. **Optimisation logistique** - Réduire les retards de livraison
3. **Stratégie produit** - Focus sur catégories performantes
4. **Expansion géographique** - Identifier régions à fort potentiel
5. **Recommandations** - Produits fréquemment achetés ensemble
6. **Prévisions** - Analyse de saisonnalité
7. **Rétention** - Analyse de cohortes et churn

---

## ✨ Points forts du projet

### Architecture
- ✅ Architecture médaillon (best practice moderne)
- ✅ Séparation claire des responsabilités
- ✅ Modèle dimensionnel (Star Schema) optimisé

### Qualité du code
- ✅ Type hints Python
- ✅ Docstrings complètes
- ✅ Gestion d'erreurs robuste
- ✅ Logging structuré
- ✅ Tests unitaires

### Data Quality
- ✅ Validation Pandera avec schémas
- ✅ Quarantaine des données invalides
- ✅ Traçabilité complète (Bronze → Silver → Gold)

### Developer Experience
- ✅ Gestion moderne avec uv (très rapide)
- ✅ Configuration centralisée (Pydantic)
- ✅ CLI simple et intuitif
- ✅ Documentation complète

### Analytics
- ✅ Notebooks Marimo réactifs
- ✅ Requêtes SQL d'analyse prêtes à l'emploi
- ✅ Visualisations Plotly interactives

---

## 📚 Documentation fournie

1. **README.md** - Vue d'ensemble et guide complet
2. **QUICKSTART.md** - Démarrage rapide en 6 étapes
3. **ARCHITECTURE.md** - Architecture technique détaillée
4. **Docstrings** - Dans chaque module Python
5. **Commentaires SQL** - Dans chaque requête

---

## 🔄 Évolutions futures possibles

### Court terme
- [ ] Streamlit dashboard pour visualisation temps réel
- [ ] Ajout d'analyses de sentiment (reviews)
- [ ] Export automatique des rapports (PDF, Excel)

### Moyen terme
- [ ] ML: Prédiction du churn client
- [ ] ML: Système de recommandation produits
- [ ] Orchestration Airflow/Dagster
- [ ] Tests de couverture >80%

### Long terme
- [ ] Migration vers PostgreSQL/DuckDB pour volumes >100GB
- [ ] Pipeline streaming avec Kafka
- [ ] Déploiement cloud (AWS/GCP/Azure)
- [ ] API REST pour accès aux données

---

## 🤝 Contribution

Le projet est prêt pour:
- ✅ Être publié sur GitHub
- ✅ Être présenté en portfolio
- ✅ Servir de template pour d'autres projets
- ✅ Être étendu avec de nouvelles fonctionnalités

---

## 📞 Support

Pour toute question:
1. Consulter la documentation (README, QUICKSTART, ARCHITECTURE)
2. Vérifier les logs dans `logs/`
3. Exécuter les tests: `uv run pytest -v`

---

## 🎓 Compétences démontrées

Ce projet démontre:
- ✅ **Data Engineering**: Architecture DWH, ETL, modélisation dimensionnelle
- ✅ **Python avancé**: OOP, type hints, async patterns
- ✅ **Data Quality**: Validation, cleaning, monitoring
- ✅ **SQL**: Requêtes analytiques complexes, optimisation
- ✅ **DevOps**: uv, git, testing, CI/CD ready
- ✅ **Analytics**: Visualisation, KPIs, business insights
- ✅ **Documentation**: Technique et user-facing

---

**Projet créé avec ❤️ pour démontrer l'excellence en Data Engineering**

Version: 0.1.0  
Date: Février 2026  
Auteur: Mariam - Data Engineer @ Rothschild & Co
