# 🏗️ Architecture du Data Warehouse Olist

Ce document décrit l'architecture technique et conceptuelle du projet.

## Vue d'ensemble

Le projet implémente une **architecture médaillon** (Medallion Architecture) en trois couches :

```
┌─────────────┐
│  Raw Data   │ (CSV Files from Kaggle)
│  (Kaggle)   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   BRONZE    │ (Raw ingestion, no transformation)
│   Layer     │ SQLite: olist_bronze.db
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   SILVER    │ (Cleaned, validated, enriched)
│   Layer     │ SQLite: olist_silver.db
└──────┬──────┘
       │
       ▼
┌─────────────┐
│    GOLD     │ (Dimensional model - Star Schema)
│   Layer     │ SQLite: olist_gold.db
└─────────────┘
       │
       ▼
   Analytics
```

## Architecture détaillée

### 🥉 Bronze Layer - Zone de données brutes

**Objectif**: Ingestion des données brutes sans transformation

**Caractéristiques**:
- Copie exacte des fichiers CSV sources
- Format: SQLite (1 table par fichier CSV)
- Aucune validation ni transformation
- Permet le rejeu du pipeline complet
- Traçabilité totale des données sources

**Tables Bronze**:
```
bronze.customers                    (99,441 rows)
bronze.orders                       (99,441 rows)
bronze.order_items                  (112,650 rows)
bronze.order_payments               (103,886 rows)
bronze.order_reviews                (99,224 rows)
bronze.products                     (32,951 rows)
bronze.sellers                      (3,095 rows)
bronze.geolocation                  (1,000,163 rows → dédupliqué)
bronze.product_category_translation (71 rows)
```

**Pipeline Bronze**:
```python
CSV → pandas.read_csv() → df.to_sql() → SQLite Bronze
```

### 🥈 Silver Layer - Zone de données nettoyées

**Objectif**: Données propres, validées et enrichies

**Transformations appliquées**:
1. **Nettoyage**:
   - Suppression des doublons
   - Gestion des valeurs manquantes
   - Normalisation des formats (dates, codes postaux, états)
   - Filtrage des valeurs aberrantes

2. **Validation (disponible)**:
   - Schémas Pandera disponibles pour chaque table
   - Vérification des types et contraintes métier (utilisés dans le notebook qualité)
   - Quarantaine possible via `DataValidator`

3. **Enrichissement**:
   - Calcul de métriques dérivées (délais, montants totaux)
   - Ajout d'indicateurs (retards, satisfaction)

**Exemples de transformations**:
```python
# Orders
- Conversion des timestamps en datetime
- Calcul de days_to_delivery, delivery_delay_days
- Indicateur is_delayed

# Products  
- Imputation des valeurs manquantes
- Calcul du volume (L × H × W)
- Standardisation des catégories

# Customers/Sellers
- Normalisation des codes postaux (5 digits)
- États en majuscules
- Villes normalisées (Title Case)
```

**Pipeline Silver**:
```python
Bronze → Clean → Validate (Pandera) → Enrich → SQLite Silver
                     ↓
                 Quarantine (invalid data)
```

### 🥇 Gold Layer - Modèle dimensionnel

**Objectif**: Modèle optimisé pour l'analyse (Star Schema)

**Modèle dimensionnel**:

```
                    ┌──────────────┐
                    │ dim_time     │
                    │--------------│
                    │ date         │
                    │ year         │
                    │ quarter      │
                    │ month        │
                    │ week         │
                    │ day_of_week  │
                    │ is_weekend   │
                    └──────┬───────┘
                           │
┌──────────────┐           │
│dim_customers │           │      ┌──────────────┐
│--------------│           │      │ dim_products │
│ customer_id  │◄──────────┼──────┤ product_id   │
│ unique_id    │           │      │ category     │
│ city         │      ┌────▼────┐ │ weight       │
│ state        │      │         │ │ dimensions   │
│ lat/lng      │      │  fact_  │ └──────┬───────┘
└──────────────┘      │ orders  │        │
                      │         │        │
┌──────────────┐      │ KPIs:   │◄───────┘
│ dim_sellers  │      │ - total │
│--------------│      │ - items │      ┌──────────────┐
│ seller_id    │◄─────┤ - price │      │fact_order_   │
│ city         │      │ - freight│◄─────┤   items      │
│ state        │      │ - review│      │--------------│
│ lat/lng      │      │ - delays│      │ per item KPIs│
└──────────────┘      └─────────┘      └──────────────┘
```

**Dimensions**:

1. **dim_customers** (99,441 lignes)
   - Informations client avec géolocalisation
   - Clé primaire: customer_id
   - Attributs: unique_id, city, state, lat, lng

2. **dim_products** (32,951 lignes)
   - Catalogue produits avec traduction EN
   - Clé primaire: product_id
   - Attributs: category, dimensions, weight, volume

3. **dim_sellers** (3,095 lignes)
   - Vendeurs avec localisation
   - Clé primaire: seller_id
   - Attributs: city, state, lat, lng

4. **dim_time** (~730 lignes)
   - Dimension temporelle complète
   - Clé primaire: date
   - Attributs: year, quarter, month, week, day, is_weekend

5. **dim_geography** (4,119 lignes)
   - États et villes du Brésil
   - Attributs: state, city, avg_lat, avg_lng

**Tables de faits**:

1. **fact_orders** (~100,000 lignes)
   - Granularité: 1 ligne = 1 commande
   - Métriques:
     - Montants (total, items, freight)
     - Délais (approval, carrier, delivery)
     - Satisfaction (review score, comments)
     - Indicateurs (is_delayed, payment_count)

2. **fact_order_items** (~112,000 lignes)
   - Granularité: 1 ligne = 1 item de commande
   - Métriques: price, freight, delivery_days par item
   - Permet analyses produits détaillées

**Index pour performance**:
```sql
CREATE INDEX idx_fact_orders_customer ON fact_orders(customer_id);
CREATE INDEX idx_fact_orders_date ON fact_orders(order_date);
CREATE INDEX idx_fact_items_product ON fact_order_items(product_id);
CREATE INDEX idx_fact_items_seller ON fact_order_items(seller_id);
```

## Stack technique

### Core Technologies
- **Python 3.11+**: Langage principal
- **uv**: Gestionnaire de packages ultra-rapide
- **SQLite**: Base de données embarquée (pas de serveur requis)
- **SQLAlchemy**: ORM et gestion des connexions

### Data Processing
- **Pandas**: Manipulation de données (compatibility)
- **Polars**: Alternative performante (disponible)
- **Pandera**: Validation de schémas de données

### Visualization & Analysis
- **Marimo**: Notebooks réactifs interactifs
- **Plotly**: Visualisations interactives
- **Matplotlib/Seaborn**: Visualisations statiques

### Development & Quality
- **Pytest**: Tests unitaires et d'intégration
- **Black**: Formatage du code
- **Ruff**: Linting rapide
- **Loguru**: Logging avancé
- **Pydantic**: Configuration et validation

## Flux de données

### Pipeline ETL complet

```
┌────────────────────────────────────────────────────────┐
│                    EXTRACTION                           │
├────────────────────────────────────────────────────────┤
│ 1. Validation des fichiers CSV                         │
│ 2. Lecture avec pandas (low_memory=False)              │
│ 3. Chargement batch (10,000 rows) vers Bronze          │
└────────────────┬───────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────┐
│                  TRANSFORMATION                         │
├────────────────────────────────────────────────────────┤
│ SILVER:                                                 │
│ 1. Lecture depuis Bronze                               │
│ 2. Nettoyage (doublons, null, format)                  │
│ 3. Validation Pandera                                  │
│ 4. Enrichissement (calculs, jointures)                 │
│ 5. Chargement vers Silver                              │
│                                                         │
│ GOLD:                                                   │
│ 6. Jointures complexes depuis Silver                   │
│ 7. Agrégations et calculs KPIs                         │
│ 8. Construction Star Schema                            │
│ 9. Création index de performance                       │
│ 10. Chargement vers Gold                               │
└────────────────┬───────────────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────┐
│                     ANALYTICS                           │
├────────────────────────────────────────────────────────┤
│ • Marimo Notebooks (exploration interactive)           │
│ • SQL Queries (analyses business)                      │
│ • Future: Streamlit dashboards                         │
│ • Future: ML models                                    │
└────────────────────────────────────────────────────────┘
```

### Gestion des erreurs

```
Data Input
    ↓
┌───────────┐
│ Validation│
│  Pandera  │
└─────┬─────┘
      │
      ├──► Valid ──► Silver DB
      │
      └──► Invalid ──► Quarantine
                        ↓
                     logs/quarantine_*.csv
```

## Patterns de conception

### 1. Separation of Concerns
```
config/         → Configuration centralisée
src/
  extraction/   → Logique d'extraction (Bronze)
  transformation/ → Logique de transformation (Silver, Gold)
  validation/   → Validation des données
  utils/        → Utilitaires réutilisables
```

### 2. Database Manager Pattern
```python
class DatabaseManager:
    - Encapsule toutes les opérations DB
    - Context managers pour connexions
    - Gestion automatique des transactions
    - Méthodes helper (load, read, count, etc.)
```

### 3. Schema-First Validation
```python
# Définir le schéma attendu
schema = DataFrameSchema({...})

# Valider avant transformation
validated_df = schema.validate(df)

# Gérer les erreurs avec quarantaine
```

### 4. Layered Architecture
```
Bronze: Physical layer (raw storage)
Silver: Logical layer (business rules)
Gold:   Semantic layer (analytics model)
```

## Scalabilité et évolutions futures

### Limitations actuelles
- SQLite: limité à ~100GB de données
- Single-threaded processing
- Pas de distribution

### Évolutions possibles

**Pour volumes plus importants**:
```python
Bronze/Silver/Gold → PostgreSQL
Pandas → Polars/Dask
SQLite → DuckDB (OLAP performant)
```

**Pour pipeline distribué**:
```python
Python → PySpark
Local → Cloud (AWS Glue, Databricks)
Batch → Streaming (Kafka, Flink)
```

**Pour production**:
```python
Orchestration: Airflow → Dagster/Prefect
CI/CD: GitHub Actions
Monitoring: Datadog, Grafana
Data Quality: Great Expectations
```

## Cas d'usage analytiques

Le modèle dimensionnel Gold supporte:

1. **Analyse RFM**: Segmentation client
2. **Analyse de cohorte**: Rétention
3. **Customer Lifetime Value**: Prédiction valeur
4. **Market Basket Analysis**: Recommandations
5. **Performance vendeurs**: Classements
6. **Analyse géographique**: Expansion
7. **Saisonnalité**: Prévisions
8. **Satisfaction client**: NPS, sentiment

## Ressources

- [Medallion Architecture (Databricks)](https://www.databricks.com/glossary/medallion-architecture)
- [Kimball Dimensional Modeling](https://www.kimballgroup.com/)
- [Modern Data Stack](https://www.getdbt.com/analytics-engineering/modular-data-modeling-technique/)

---

Créé avec ❤️ pour l'excellence en Data Engineering
