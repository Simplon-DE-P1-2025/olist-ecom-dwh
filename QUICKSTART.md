# 🚀 Guide de démarrage rapide

Ce guide vous permettra de démarrer rapidement avec le projet Olist E-commerce DWH.

## Étapes d'installation

### 1. Cloner le projet

```bash
git clone https://github.com/votre-username/olist-ecommerce-dwh.git
cd olist-ecommerce-dwh
```

### 2. Installer uv (si pas déjà fait)

```bash
# Linux/MacOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Créer l'environnement et installer les dépendances

```bash
# Créer l'environnement virtuel et installer toutes les dépendances
uv sync

# Activer l'environnement
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows
```

### 4. Télécharger les données

1. Aller sur [Kaggle - Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
2. Télécharger le dataset (vous devez avoir un compte Kaggle)
3. Extraire tous les fichiers CSV dans le dossier `data/raw/`

Fichiers attendus dans `data/raw/`:
- `olist_customers_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_order_reviews_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_geolocation_dataset.csv`
- `product_category_name_translation.csv`

### 5. Exécuter le pipeline ETL

```bash
# Option 1: Pipeline complet (recommandé pour la première fois)
uv run python main.py --full

# Option 2: Étape par étape
uv run python main.py --bronze   # Charger les données brutes
uv run python main.py --silver   # Nettoyer et transformer
uv run python main.py --gold     # Créer le modèle dimensionnel
```

⏱️ **Durée estimée**: 2-5 minutes selon votre machine

### 6. Explorer avec Marimo

```bash
# Notebook 1: Exploration des données
uv run marimo edit notebooks/01_exploration.py

# Notebook 2: Qualité des données (manquants, doublons, outliers, intégrité référentielle)
uv run marimo edit notebooks/02_data_quality.py

# Notebook 3: Analyses business
uv run marimo edit notebooks/03_analytics.py
```

**Note** : pour exécuter en mode run, utilisez l’environnement uv :
```bash
uv run marimo run notebooks/02_data_quality.py
```

## Vérification rapide

Après l'exécution du pipeline, vous devriez avoir :

```bash
data/
├── raw/          # Fichiers CSV originaux
├── bronze/       # olist_bronze.db
├── silver/       # olist_silver.db
└── gold/         # olist_gold.db
```

Vérifier les tables créées :

```bash
# Avec sqlite3
sqlite3 data/gold/olist_gold.db "SELECT name FROM sqlite_master WHERE type='table';"

# Ou avec Python
uv run python -c "from olist_dwh.utils.database import DatabaseManager; from config.settings import settings; db = DatabaseManager(settings.GOLD_DB); print(db.get_tables())"
```

## Analyses SQL

Exécuter des requêtes d'analyse directement :

```bash
# Analyse RFM des clients
sqlite3 data/gold/olist_gold.db < sql/analysis/customer_analytics.sql

# Analyse des produits
sqlite3 data/gold/olist_gold.db < sql/analysis/product_analytics.sql
```

## Commandes utiles

```bash
# Lancer les tests
uv run pytest

# Lancer les tests avec couverture
uv run pytest --cov=src/olist_dwh --cov-report=html

# Formater le code
uv run black .

# Linter
uv run ruff check .

# Mettre à jour les dépendances
uv sync --upgrade
```

## Structure des données

### Bronze Layer (Données brutes)
- Copie exacte des CSV
- Aucune transformation
- Base pour la traçabilité

### Silver Layer (Données nettoyées)
- Valeurs manquantes traitées
- Doublons supprimés
- Types de données corrects
- Colonnes calculées ajoutées

📘 Détails complets: [SILVER_PROCESS.md](SILVER_PROCESS.md)

### Gold Layer (Modèle dimensionnel)

**Dimensions:**
- `dim_customers`: 99,441 clients
- `dim_products`: 32,951 produits
- `dim_sellers`: 3,095 vendeurs
- `dim_time`: Dates des commandes
- `dim_geography`: 27 états, 4,119 villes

**Faits:**
- `fact_orders`: ~100,000 commandes avec métriques
- `fact_order_items`: ~112,000 items individuels

## Troubleshooting

### Problème: "Missing CSV files"
**Solution**: Vérifiez que tous les fichiers CSV sont dans `data/raw/`

### Problème: "Database locked"
**Solution**: Fermez toutes les connexions SQLite ouvertes

### Problème: Import errors
**Solution**: Assurez-vous que l'environnement virtuel est activé
```bash
source .venv/bin/activate
```

### Problème: Marimo ne démarre pas
**Solution**: Installez marimo explicitement
```bash
uv pip install marimo
```

## Prochaines étapes

1. ✅ Explorer les notebooks Marimo
2. ✅ Exécuter les requêtes SQL d'analyse
3. 📊 Créer vos propres analyses personnalisées
4. 🚀 Déployer un dashboard Streamlit (à venir)
5. 🤖 Implémenter des modèles de ML (à venir)

## Ressources

- [Documentation Marimo](https://docs.marimo.io/)
- [Documentation Pandera](https://pandera.readthedocs.io/)
- [Dataset Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

---

Besoin d'aide ? Ouvrez une issue sur GitHub ! 🙋
