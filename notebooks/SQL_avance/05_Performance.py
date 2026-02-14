import marimo

__generated_with = "0.19.9"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # ⚡ Optimisation et Performance SQL

    Ce notebook explore les techniques d'optimisation des requêtes SQL pour améliorer les performances de vos analyses.

    ## 📚 Concepts couverts

    - **EXPLAIN** : Analyse du plan d'exécution
    - **Index** : Accélération des recherches
    - **Query optimization** : Réécriture efficace
    - **Éviter les pièges** : Anti-patterns courants
    - **Benchmarking** : Mesure des performances
    """)
    return


@app.cell
def _():
    import sqlite3
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from pathlib import Path
    import time
    import marimo as mo

    return Path, go, mo, pd, sqlite3, time


@app.cell
def _(Path, sqlite3):
    # Résoudre le chemin absolu depuis l'emplacement du notebook
    notebook_dir = Path(__file__).parent if '__file__' in globals() else Path.cwd()
    db_path = (notebook_dir / "../../data/gold/olist_gold.db").resolve()

    if not db_path.exists():
        raise FileNotFoundError(f"Base de données introuvable: {db_path}")

    conn = sqlite3.connect(str(db_path))
    return (conn,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🔍 Exemple 1 : EXPLAIN - Comprendre le Plan d'Exécution

    Analysons deux requêtes équivalentes pour voir laquelle est plus efficace.
    """)
    return


@app.cell
def _(conn, pd):
    # Requête 1 : Avec sous-requête corrélée (moins efficace)
    query_slow = """
    SELECT 
        p.product_category_name,
        COUNT(DISTINCT foi.order_id) as nb_orders,
        (SELECT AVG(foi2.price) 
         FROM fact_order_items foi2 
         JOIN dim_products p2 ON p2.product_id = foi2.product_id
         WHERE p2.product_category_name = p.product_category_name) as avg_price
    FROM dim_products p
    JOIN fact_order_items foi ON foi.product_id = p.product_id
    GROUP BY p.product_category_name
    ORDER BY nb_orders DESC
    LIMIT 10
    """

    # Requête 2 : Avec JOIN simple (plus efficace)
    query_fast = """
    SELECT 
        p.product_category_name,
        COUNT(DISTINCT foi.order_id) as nb_orders,
        ROUND(AVG(foi.price), 2) as avg_price
    FROM dim_products p
    JOIN fact_order_items foi ON foi.product_id = p.product_id
    GROUP BY p.product_category_name
    ORDER BY nb_orders DESC
    LIMIT 10
    """

    # Analyse du plan d'exécution
    explain_slow = pd.read_sql_query(f"EXPLAIN QUERY PLAN {query_slow}", conn)
    explain_fast = pd.read_sql_query(f"EXPLAIN QUERY PLAN {query_fast}", conn)

    print("=== Plan d'exécution - Requête Lente ===")
    print(explain_slow)
    print("\n=== Plan d'exécution - Requête Rapide ===")
    print(explain_fast)
    return query_fast, query_slow


@app.cell
def _(conn, pd, query_fast, query_slow, time):
    # Benchmark des deux requêtes
    def benchmark_query(query, name, iterations=5):
        times = []
        for _ in range(iterations):
            start = time.time()
            pd.read_sql_query(query, conn)
            end = time.time()
            times.append((end - start) * 1000)  # ms
        return {
            'name': name,
            'avg_ms': round(sum(times) / len(times), 2),
            'min_ms': round(min(times), 2),
            'max_ms': round(max(times), 2)
        }

    results = [
        benchmark_query(query_slow, "Sous-requête corrélée"),
        benchmark_query(query_fast, "JOIN simple")
    ]

    df_benchmark = pd.DataFrame(results)
    df_benchmark
    return (df_benchmark,)


@app.cell
def _(df_benchmark, go):
    # Visualisation du benchmark
    fig_bench = go.Figure()

    fig_bench.add_trace(go.Bar(
        name='Temps moyen',
        x=df_benchmark['name'],
        y=df_benchmark['avg_ms'],
        marker_color='#3b82f6',
        text=[f"{v:.2f} ms" for v in df_benchmark['avg_ms']],
        textposition='outside'
    ))

    fig_bench.add_trace(go.Scatter(
        name='Min',
        x=df_benchmark['name'],
        y=df_benchmark['min_ms'],
        mode='markers',
        marker=dict(color='green', size=10, symbol='triangle-down')
    ))

    fig_bench.add_trace(go.Scatter(
        name='Max',
        x=df_benchmark['name'],
        y=df_benchmark['max_ms'],
        mode='markers',
        marker=dict(color='red', size=10, symbol='triangle-up')
    ))

    fig_bench.update_layout(
        title="⚡ Comparaison de Performance (5 itérations)",
        yaxis_title="Temps d'exécution (ms)",
        height=400
    )

    fig_bench
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 📊 Exemple 2 : Index - Impact sur les Performances

    Testons l'effet des index sur les requêtes de filtre et de jointure.
    """)
    return


@app.cell
def _(conn, pd):
    # Vérifions les index existants
    query_indexes = """
    SELECT 
        name,
        tbl_name,
        sql
    FROM sqlite_master
    WHERE type = 'index'
    AND tbl_name IN ('fact_orders', 'fact_order_items', 'dim_products')
    ORDER BY tbl_name, name
    """

    df_indexes = pd.read_sql_query(query_indexes, conn)
    df_indexes
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🎯 Exemple 3 : Éviter les Anti-Patterns

    Comparons des requêtes mal écrites vs optimisées.
    """)
    return


@app.cell
def _(pd):
    # Anti-pattern 1 : SELECT *
    query_bad_select = """
    SELECT *
    FROM fact_order_items foi
    JOIN dim_products p ON p.product_id = foi.product_id
    LIMIT 1000
    """

    # Bonne pratique : Sélection explicite
    query_good_select = """
    SELECT 
        foi.order_id,
        foi.price,
        p.product_category_name
    FROM fact_order_items foi
    JOIN dim_products p ON p.product_id = foi.product_id
    LIMIT 1000
    """

    # Anti-pattern 2 : OR multiples
    query_bad_or = """
    SELECT COUNT(*)
    FROM fact_orders
    WHERE order_status = 'delivered'
       OR order_status = 'shipped'
       OR order_status = 'invoiced'
    """

    # Bonne pratique : IN
    query_good_in = """
    SELECT COUNT(*)
    FROM fact_orders
    WHERE order_status IN ('delivered', 'shipped', 'invoiced')
    """

    # Anti-pattern 3 : LIKE '%texte%' (full scan)
    query_bad_like = """
    SELECT COUNT(*)
    FROM dim_products
    WHERE product_category_name LIKE '%beauty%'
    """

    # Meilleure pratique : LIKE 'texte%' (peut utiliser index)
    query_good_like = """
    SELECT COUNT(*)
    FROM dim_products
    WHERE product_category_name LIKE 'beleza%'
    """

    antipatterns = pd.DataFrame({
        'Anti-pattern': ['SELECT *', 'OR multiple', 'LIKE %x%'],
        'Problème': [
            'Transfère toutes les colonnes (réseau/mémoire)',
            'Évalue chaque condition séparément',
            'Full table scan sans index'
        ],
        'Solution': ['SELECT colonnes', 'IN (val1, val2)', 'LIKE x% ou FTS'],
        'Impact': ['Moyen', 'Faible', 'Élevé']
    })

    antipatterns
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 📈 Exemple 4 : Filtrage Précoce (WHERE vs HAVING)

    Filtrer tôt dans la requête réduit le volume de données à traiter.
    """)
    return


@app.cell
def _(conn, pd):
    # Moins efficace : HAVING sur toutes les lignes
    query_having_late = """
    SELECT 
        p.product_category_name,
        COUNT(*) as nb_items,
        ROUND(SUM(foi.price), 2) as ca_total
    FROM fact_order_items foi
    JOIN dim_products p ON p.product_id = foi.product_id
    JOIN fact_orders fo ON fo.order_id = foi.order_id
    GROUP BY p.product_category_name
    HAVING COUNT(*) >= 100
    ORDER BY ca_total DESC
    """

    # Plus efficace : WHERE filtre avant agrégation
    query_where_early = """
    SELECT 
        p.product_category_name,
        COUNT(*) as nb_items,
        ROUND(SUM(foi.price), 2) as ca_total
    FROM fact_order_items foi
    JOIN dim_products p ON p.product_id = foi.product_id
    JOIN fact_orders fo ON fo.order_id = foi.order_id
    WHERE fo.order_status = 'delivered'  -- Filtre précoce
    GROUP BY p.product_category_name
    HAVING COUNT(*) >= 100
    ORDER BY ca_total DESC
    """

    df_where = pd.read_sql_query(query_where_early, conn)
    df_where.head(10)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🔄 Exemple 5 : CTE vs Sous-requêtes vs Temp Tables

    Comparons différentes approches pour requêtes complexes.
    """)
    return


@app.cell
def _(conn, pd):
    # Approche 1 : CTE (lisible, optimisée par le moteur)
    query_cte = """
    WITH category_stats AS (
        SELECT 
            p.product_category_name,
            COUNT(DISTINCT foi.order_id) as nb_orders,
            ROUND(AVG(foi.price), 2) as avg_price,
            ROUND(SUM(foi.price), 2) as total_sales
        FROM dim_products p
        JOIN fact_order_items foi ON foi.product_id = p.product_id
        GROUP BY p.product_category_name
    )
    SELECT 
        product_category_name,
        nb_orders,
        avg_price,
        total_sales,
        ROUND(total_sales * 100.0 / (SELECT SUM(total_sales) FROM category_stats), 2) as pct_total
    FROM category_stats
    WHERE nb_orders >= 50
    ORDER BY total_sales DESC
    LIMIT 15
    """

    # Approche 2 : Sous-requête dans FROM
    query_subquery = """
    SELECT 
        cs.product_category_name,
        cs.nb_orders,
        cs.avg_price,
        cs.total_sales,
        ROUND(cs.total_sales * 100.0 / (
            SELECT SUM(total_sales) 
            FROM (
                SELECT 
                    p.product_category_name,
                    COUNT(DISTINCT foi.order_id) as nb_orders,
                    ROUND(SUM(foi.price), 2) as total_sales
                FROM dim_products p
                JOIN fact_order_items foi ON foi.product_id = p.product_id
                GROUP BY p.product_category_name
            )
        ), 2) as pct_total
    FROM (
        SELECT 
            p.product_category_name,
            COUNT(DISTINCT foi.order_id) as nb_orders,
            ROUND(AVG(foi.price), 2) as avg_price,
            ROUND(SUM(foi.price), 2) as total_sales
        FROM dim_products p
        JOIN fact_order_items foi ON foi.product_id = p.product_id
        GROUP BY p.product_category_name
    ) cs
    WHERE cs.nb_orders >= 50
    ORDER BY cs.total_sales DESC
    LIMIT 15
    """

    df_cte = pd.read_sql_query(query_cte, conn)
    df_cte
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 💾 Exemple 6 : Techniques d'Optimisation Avancées

    Stratégies pour requêtes lourdes sur grandes tables.
    """)
    return


@app.cell
def _(pd):
    optimization_techniques = pd.DataFrame({
        'Technique': [
            'Partitioning',
            'Materialized Views',
            'Query Hints',
            'Covering Index',
            'Index-Only Scan',
            'Parallel Execution'
        ],
        'Description': [
            'Diviser tables en sous-tables par date/région',
            'Pré-calculer agrégations complexes',
            'Forcer un plan d\'exécution spécifique',
            'Index contenant toutes colonnes nécessaires',
            'Lire uniquement l\'index, pas la table',
            'Exécuter requête sur plusieurs CPU'
        ],
        'Gain': ['Élevé', 'Très élevé', 'Variable', 'Élevé', 'Élevé', 'Très élevé'],
        'Complexité': ['Moyenne', 'Élevée', 'Faible', 'Moyenne', 'Faible', 'Élevée']
    })

    optimization_techniques
    return (optimization_techniques,)


@app.cell
def _(go, optimization_techniques):
    # Radar chart des techniques
    categories = optimization_techniques['Technique'].tolist()
    gain_map = {'Faible': 1, 'Moyen': 2, 'Élevé': 3, 'Très élevé': 4}
    complexity_map = {'Faible': 1, 'Moyenne': 2, 'Élevée': 3}

    gain_values = [gain_map[g] for g in optimization_techniques['Gain']]
    complexity_values = [complexity_map[c] for c in optimization_techniques['Complexité']]

    fig_radar = go.Figure()

    fig_radar.add_trace(go.Scatterpolar(
        r=gain_values,
        theta=categories,
        fill='toself',
        name='Gain',
        line_color='#10b981'
    ))

    fig_radar.add_trace(go.Scatterpolar(
        r=complexity_values,
        theta=categories,
        fill='toself',
        name='Complexité',
        line_color='#ef4444'
    ))

    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 4]
            )
        ),
        title="🎯 Techniques d'Optimisation : Gain vs Complexité",
        height=500
    )

    fig_radar
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 📋 Checklist d'Optimisation

    Avant d'exécuter une requête lourde, vérifier :
    """)
    return


@app.cell
def _(pd):
    checklist = pd.DataFrame({
        '✅': ['☐', '☐', '☐', '☐', '☐', '☐', '☐', '☐'],
        'Étape': [
            '1. Sélectionner uniquement colonnes nécessaires',
            '2. Filtrer (WHERE) avant agrégation',
            '3. Index sur colonnes de jointure et filtre',
            '4. Éviter DISTINCT si possible',
            '5. Utiliser CTE au lieu de sous-requêtes répétées',
            '6. LIMIT pour tester avant exécution complète',
            '7. Analyser avec EXPLAIN QUERY PLAN',
            '8. Mesurer performance réelle'
        ],
        'Impact': ['Moyen', 'Élevé', 'Très élevé', 'Moyen', 'Moyen', 'Faible', 'Faible', 'N/A']
    })

    checklist
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 💡 Points clés à retenir

    ### Analyse des Performances :
    - **EXPLAIN QUERY PLAN** : Visualise comment SQLite exécute la requête
    - **Benchmark** : Mesurer temps réel sur données représentatives
    - **Scan types** : Table Scan (lent) vs Index Search (rapide)

    ### Index :
    - ✅ Créer sur colonnes de WHERE, JOIN, ORDER BY
    - ✅ Composite index pour requêtes multi-colonnes
    - ⚠️ Ralentit INSERT/UPDATE (balance lecture/écriture)
    - ⚠️ Taille : prend de l'espace disque

    ### Optimisations Requêtes :
    - **SELECT** : Colonnes explicites (pas SELECT *)
    - **WHERE** : Filtrer tôt, éviter fonctions sur colonnes indexées
    - **JOIN** : Ordre important (petite table en premier)
    - **GROUP BY** : Limiter agrégations imbriquées
    - **DISTINCT** : Coûteux, utiliser si nécessaire

    ### Anti-Patterns à Éviter :
    - ❌ Sous-requêtes corrélées (privilégier JOIN/CTE)
    - ❌ OR multiples (utiliser IN)
    - ❌ LIKE '%texte%' (full scan)
    - ❌ Fonctions dans WHERE sur colonnes indexées
    - ❌ N+1 queries (faire une requête avec JOIN)

    ### Stratégies Avancées :
    - 📊 Materialized views pour agrégations fréquentes
    - 📊 Partitioning pour très grandes tables
    - 📊 Caching applicatif pour résultats statiques
    - 📊 Batch processing pour modifications massives

    ### Mesure de Performance :
    ```sql
    -- SQLite : mesure basique
    .timer on
    SELECT ...;

    -- Analyse détaillée
    EXPLAIN QUERY PLAN SELECT ...;
    ```
    """)
    return


@app.cell
def _(conn):
    conn.close()
    return


if __name__ == "__main__":
    app.run()
