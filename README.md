# 🛒 Olist E-commerce Data Warehouse & Analytics

Data Warehouse en architecture médaillon (Bronze/Silver/Gold) pour l'analyse du dataset e-commerce brésilien Olist.
Dashboard en ligne : https://olist-ecom-dwh-simplon.streamlit.app/

## 📊 Aperçu du projet

Ce projet implémente un entrepôt de données complet avec :
- **Architecture médaillon** : Bronze (données brutes) → Silver (données nettoyées) → Gold (modèles dimensionnels)
- **Pipeline ETL Python** avec validation Pandera
- **Notebooks Marimo** pour l'exploration interactive
- **Analyses SQL complexes** pour le business intelligence
- **SQLite** comme moteur de base de données

## 🗂️ Structure du projet

```
olist-ecommerce-dwh/
├── config/                 # Configuration et schémas de validation
├── data/                   # Données (bronze/silver/gold)
├── notebooks/              # Notebooks Marimo d'exploration
├── src/olist_dwh/         # Code source principal
│   ├── extraction/        # Load to Bronze
│   ├── transformation/    # Bronze → Silver → Gold
│   ├── validation/        # Schémas Pandera
│   └── utils/             # Utilitaires (DB, logging)
├── sql/                   # Requêtes SQL d'analyse
├── tests/                 # Tests unitaires
└── main.py               # Orchestrateur principal
```

## 🚀 Installation

### Prérequis
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (gestionnaire de packages moderne)

### Setup

```bash
# Cloner le repository
git clone https://github.com/votre-username/olist-ecommerce-dwh.git
cd olist-ecommerce-dwh

# Installer uv (si pas déjà fait)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Créer l'environnement et installer les dépendances
uv sync

# Activer l'environnement virtuel
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows
```

## 📥 Préparation des données

1. Télécharger le dataset depuis [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
2. Extraire tous les CSV dans `data/raw/`

```bash
mkdir -p data/raw
# Copier vos CSV téléchargés dans data/raw/
```

## 🔄 Pipeline ETL

### Exécution complète

```bash
# Exécuter tout le pipeline (Bronze → Silver → Gold)
uv run python main.py --full

# Ou étape par étape
uv run python main.py --bronze    # Charger données brutes
uv run python main.py --silver    # Nettoyer et transformer
uv run python main.py --gold      # Créer modèles dimensionnels
```

### Architecture des couches

#### 🥉 Bronze Layer
- Chargement des CSV bruts dans SQLite
- Aucune transformation, données telles quelles
- Permet la traçabilité et rejeu du pipeline

#### 🥈 Silver Layer
- Nettoyage des données (valeurs manquantes, doublons)
- Typage correct des colonnes
- Enrichissement par colonnes calculées (délais, montants, indicateurs)
- Schémas Pandera disponibles pour validation (voir notebook qualité)

#### 🥇 Gold Layer
- Modèles dimensionnels (Star Schema)
- Tables de faits et dimensions
- Agrégations pré-calculées
- Optimisé pour les requêtes analytiques

**Dimensions:**
- `dim_customers` : Informations clients
- `dim_products` : Catalogue produits avec catégories
- `dim_sellers` : Vendeurs et localisation
- `dim_time` : Dimension temporelle
- `dim_geography` : États et villes du Brésil

**Faits:**
- `fact_orders` : Commandes avec métriques (montant, délais, satisfaction)

## 📓 Exploration avec Marimo

Lancer les notebooks interactifs :

```bash
# Exploration initiale des données
uv run marimo edit notebooks/01_exploration.py

# Analyse de la qualité des données (manquants, doublons, outliers, intégrité référentielle, score qualité)
uv run marimo edit notebooks/02_data_quality.py

# Analyses business (KPIs, géographie, logistique, catégories, paiements, etc.)
uv run marimo edit notebooks/03_analytics.py
```

**Note** : pour exécuter en mode run, utilisez l’environnement uv :
```bash
uv run marimo run notebooks/02_data_quality.py
```

## 📘 Documentation Silver

Voir [SILVER_PROCESS.md](SILVER_PROCESS.md) pour le détail des transformations et exemples.

## 📥 Téléchargement des données (résumé)

### Méthode 1 — Manuel (recommandé)
1. Télécharger le dataset : https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
2. Décompresser dans `data/raw/`.

### Méthode 2 — API Kaggle
1. Créer le token sur https://www.kaggle.com/settings/account
2. Placer `kaggle.json` dans `~/.kaggle/` (permissions 600)
3. Lancer :
	```bash
	uv run python scripts/download_kaggle_data.py
	```

### Méthode 3 — Script interactif
```bash
bash scripts/manual_download.sh
```

### Fichiers attendus (9 CSV)
- olist_customers_dataset.csv
- olist_geolocation_dataset.csv
- olist_order_items_dataset.csv
- olist_order_payments_dataset.csv
- olist_order_reviews_dataset.csv
- olist_orders_dataset.csv
- olist_products_dataset.csv
- olist_sellers_dataset.csv
- product_category_name_translation.csv

## 🧾 Résumé du livrable

- Architecture médaillon Bronze/Silver/Gold
- ETL Python + validation Pandera
- Notebooks Marimo : exploration, qualité, analyses business
- Modèle Gold : dimensions + faits pour analyses

## 📊 Analyses SQL

Les requêtes d'analyse sont dans `sql/analysis/` :

- **Customer Analytics** : RFM, cohorts, lifetime value
- **Product Analytics** : Top produits, catégories, panier moyen
- **Seller Performance** : Volumes, délais, satisfaction
- **Delivery Analytics** : Performance logistique, retards

Exemples :

```bash
# Exécuter une analyse
sqlite3 data/gold/olist_gold.db < sql/analysis/customer_analytics.sql
```

## 🧪 Tests

```bash
# Lancer les tests
uv run pytest

# Avec couverture
uv run pytest --cov=src/olist_dwh --cov-report=html
```

## 📈 Cas d'usage analytiques

### 1. Analyse RFM (Recency, Frequency, Monetary)
Segmentation des clients selon leur comportement d'achat.

### 2. Analyse de cohorte
Suivi de la rétention client par cohorte d'acquisition.

### 3. Performance des vendeurs
Identification des meilleurs vendeurs par région et catégorie.

### 4. Optimisation logistique
Analyse des délais de livraison et impact des retards sur la satisfaction.

### 5. Analyse du sentiment client
Corrélation entre notes, commentaires et comportement d'achat.

## 🛠️ Technologies utilisées

- **Python 3.11+** : Langage principal
- **uv** : Gestion de dépendances ultra-rapide
- **SQLite** : Base de données embarquée
- **Pandas/Polars** : Manipulation de données
- **Pandera** : Validation de schémas
- **Marimo** : Notebooks interactifs réactifs
- **Loguru** : Logging avancé
- **Pydantic** : Configuration et validation

## 📝 Logs et monitoring

Les logs sont générés dans `logs/` avec rotation automatique :
- `etl_pipeline.log` : Logs du pipeline ETL
- `data_quality.log` : Logs de validation des données

## 🤝 Contribution

Les contributions sont les bienvenues ! Pour contribuer :

1. Fork le projet
2. Créer une branche (`git checkout -b feature/amelioration`)
3. Commit vos changements (`git commit -m 'Ajout fonctionnalité'`)
4. Push vers la branche (`git push origin feature/amelioration`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT.

## 🙏 Remerciements

- Dataset fourni par [Olist](https://olist.com/) sur [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- Inspiré des meilleures pratiques Data Engineering modernes

## 📧 Contact

**Mariam** - Data Engineer  
---
