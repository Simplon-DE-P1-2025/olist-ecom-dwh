import marimo

__generated_with = "0.9.14"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        # 📊 Agrégations Avancées et GROUP BY
        
        Ce notebook explore les techniques avancées d'agrégation SQL pour créer des analyses multidimensionnelles.
        
        ## 📚 Concepts couverts
        
        - **GROUP BY** standard et avec HAVING
        - **ROLLUP** : Sous-totaux hiérarchiques
        - **Agrégations conditionnelles** avec CASE
        - **DISTINCT dans les agrégations**
        - **Fonctions d'agrégation** : COUNT, SUM, AVG, MIN, MAX
        """
    )
    return


@app.cell
def __():
    import sqlite3
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from pathlib import Path
    import marimo as mo
    return Path, go, mo, pd, px, sqlite3


@app.cell
def __(Path, sqlite3):
    # Résoudre le chemin absolu depuis l'emplacement du notebook
    notebook_dir = Path(__file__).parent if '__file__' in globals() else Path.cwd()
    db_path = (notebook_dir / "../../data/gold/olist_gold.db").resolve()
    
    if not db_path.exists():
        raise FileNotFoundError(f"Base de données introuvable: {db_path}")
    
    conn = sqlite3.connect(str(db_path))
    return conn, db_path, notebook_dir


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 📅 Exemple 1 : Agrégation Multi-Niveaux avec ROLLUP
        
        Analysons les ventes par année, trimestre et mois avec des sous-totaux.
        
        **Note** : SQLite ne supporte pas ROLLUP natif, on simule avec UNION.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_rollup = """
    -- Niveau 3 : Par mois
    SELECT 
        t.year,
        t.quarter,
        t.month,
        COUNT(DISTINCT fo.order_id) as nb_orders,
        ROUND(SUM(foi.price + foi.freight_value), 2) as ca_total,
        'Month' as level
    FROM fact_orders fo
    JOIN fact_order_items foi ON foi.order_id = fo.order_id
    JOIN dim_time t ON t.date_key = fo.order_purchase_date_key
    WHERE fo.order_status = 'delivered'
    GROUP BY t.year, t.quarter, t.month

    UNION ALL

    -- Niveau 2 : Par trimestre
    SELECT 
        t.year,
        t.quarter,
        NULL as month,
        COUNT(DISTINCT fo.order_id) as nb_orders,
        ROUND(SUM(foi.price + foi.freight_value), 2) as ca_total,
        'Quarter' as level
    FROM fact_orders fo
    JOIN fact_order_items foi ON foi.order_id = fo.order_id
    JOIN dim_time t ON t.date_key = fo.order_purchase_date_key
    WHERE fo.order_status = 'delivered'
    GROUP BY t.year, t.quarter

    UNION ALL

    -- Niveau 1 : Par année
    SELECT 
        t.year,
        NULL as quarter,
        NULL as month,
        COUNT(DISTINCT fo.order_id) as nb_orders,
        ROUND(SUM(foi.price + foi.freight_value), 2) as ca_total,
        'Year' as level
    FROM fact_orders fo
    JOIN fact_order_items foi ON foi.order_id = fo.order_id
    JOIN dim_time t ON t.date_key = fo.order_purchase_date_key
    WHERE fo.order_status = 'delivered'
    GROUP BY t.year

    ORDER BY year, quarter NULLS LAST, month NULLS LAST
    """

    df_rollup = pd.read_sql_query(query_rollup, conn)
    df_rollup
    return df_rollup, query_rollup


@app.cell
def __(df_rollup, go):
    # Hiérarchie des ventes
    years_data = df_rollup[df_rollup['level'] == 'Year']

    fig_hierarchy = go.Figure()

    fig_hierarchy.add_trace(go.Bar(
        x=years_data['year'],
        y=years_data['ca_total'],
        name='CA Annuel',
        marker_color='#3b82f6',
        text=[f"R$ {v:,.0f}" for v in years_data['ca_total']],
        textposition='outside'
    ))

    fig_hierarchy.update_layout(
        title="📊 Chiffre d'Affaires Annuel (Rollup Année)",
        xaxis_title="Année",
        yaxis_title="CA (R$)",
        height=400
    )

    fig_hierarchy
    return fig_hierarchy, years_data


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🎯 Exemple 2 : Agrégations Conditionnelles (Pivot)
        
        Créons un tableau croisé : catégories × années avec CASE.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_pivot = """
    SELECT 
        p.product_category_name as categorie,
        COUNT(DISTINCT foi.order_id) as total_orders,
        
        -- CA par année avec CASE
        ROUND(SUM(CASE WHEN t.year = 2016 THEN foi.price ELSE 0 END), 2) as ca_2016,
        ROUND(SUM(CASE WHEN t.year = 2017 THEN foi.price ELSE 0 END), 2) as ca_2017,
        ROUND(SUM(CASE WHEN t.year = 2018 THEN foi.price ELSE 0 END), 2) as ca_2018,
        
        -- Commandes par année
        SUM(CASE WHEN t.year = 2016 THEN 1 ELSE 0 END) as orders_2016,
        SUM(CASE WHEN t.year = 2017 THEN 1 ELSE 0 END) as orders_2017,
        SUM(CASE WHEN t.year = 2018 THEN 1 ELSE 0 END) as orders_2018
        
    FROM fact_order_items foi
    JOIN dim_products p ON p.product_id = foi.product_id
    JOIN fact_orders fo ON fo.order_id = foi.order_id
    JOIN dim_time t ON t.date_key = fo.order_purchase_date_key
    WHERE fo.order_status = 'delivered'
    GROUP BY p.product_category_name
    HAVING total_orders >= 100
    ORDER BY total_orders DESC
    LIMIT 15
    """

    df_pivot = pd.read_sql_query(query_pivot, conn)
    df_pivot
    return df_pivot, query_pivot


@app.cell
def __(df_pivot, go):
    # Heatmap des ventes par catégorie et année
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=[df_pivot['ca_2016'], df_pivot['ca_2017'], df_pivot['ca_2018']],
        x=df_pivot['categorie'],
        y=['2016', '2017', '2018'],
        colorscale='Blues',
        text=[[f"R$ {v:,.0f}" for v in df_pivot['ca_2016']],
              [f"R$ {v:,.0f}" for v in df_pivot['ca_2017']],
              [f"R$ {v:,.0f}" for v in df_pivot['ca_2018']]],
        texttemplate="%{text}",
        textfont={"size": 10},
        colorbar_title="CA (R$)"
    ))

    fig_heatmap.update_layout(
        title="🔥 Heatmap : CA par Catégorie et Année",
        xaxis_title="Catégorie",
        yaxis_title="Année",
        height=400,
        xaxis_tickangle=-45
    )

    fig_heatmap
    return fig_heatmap,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 💰 Exemple 3 : Agrégations avec DISTINCT - Analyse Multi-Dimensions
        
        Comptons les entités uniques dans chaque segment.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_distinct = """
    SELECT 
        p.product_category_name as categorie,
        
        -- Métriques uniques
        COUNT(DISTINCT foi.order_id) as nb_orders,
        COUNT(DISTINCT fo.customer_id) as nb_customers,
        COUNT(DISTINCT foi.seller_id) as nb_sellers,
        COUNT(DISTINCT p.product_id) as nb_products,
        
        -- Métriques financières
        ROUND(SUM(foi.price), 2) as ca_total,
        ROUND(AVG(foi.price), 2) as prix_moyen,
        ROUND(SUM(foi.freight_value), 2) as frais_livraison,
        
        -- Ratios
        ROUND(COUNT(DISTINCT foi.order_id) * 1.0 / COUNT(DISTINCT fo.customer_id), 2) as orders_per_customer,
        ROUND(COUNT(DISTINCT p.product_id) * 1.0 / COUNT(DISTINCT foi.seller_id), 2) as products_per_seller
        
    FROM fact_order_items foi
    JOIN dim_products p ON p.product_id = foi.product_id
    JOIN fact_orders fo ON fo.order_id = foi.order_id
    WHERE fo.order_status = 'delivered'
    GROUP BY p.product_category_name
    HAVING COUNT(DISTINCT foi.order_id) >= 50
    ORDER BY ca_total DESC
    LIMIT 20
    """

    df_distinct = pd.read_sql_query(query_distinct, conn)
    df_distinct
    return df_distinct, query_distinct


@app.cell
def __(df_distinct, go):
    # Bubble chart : customers vs sellers, taille = CA
    fig_bubble = go.Figure()

    fig_bubble.add_trace(go.Scatter(
        x=df_distinct['nb_customers'],
        y=df_distinct['nb_sellers'],
        mode='markers',
        marker=dict(
            size=df_distinct['ca_total'] / 1000,  # Divisé pour taille raisonnable
            color=df_distinct['ca_total'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="CA (R$)"),
            line=dict(width=1, color='white')
        ),
        text=df_distinct['categorie'],
        hovertemplate='<b>%{text}</b><br>Clients: %{x}<br>Vendeurs: %{y}<br>CA: R$ %{marker.color:,.0f}<extra></extra>'
    ))

    fig_bubble.update_layout(
        title="🫧 Écosystème : Clients vs Vendeurs par Catégorie",
        xaxis_title="Nombre de Clients Uniques",
        yaxis_title="Nombre de Vendeurs Uniques",
        height=600
    )

    fig_bubble
    return fig_bubble,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🔍 Exemple 4 : HAVING avec Conditions Complexes
        
        Filtrons après agrégation avec des critères avancés.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_having = """
    SELECT 
        c.customer_state as state,
        COUNT(DISTINCT c.customer_id) as nb_customers,
        COUNT(DISTINCT fo.order_id) as nb_orders,
        ROUND(SUM(foi.price + foi.freight_value), 2) as ca_total,
        ROUND(AVG(foi.price + foi.freight_value), 2) as panier_moyen,
        ROUND(
            COUNT(DISTINCT fo.order_id) * 1.0 / COUNT(DISTINCT c.customer_id),
            2
        ) as orders_per_customer
    FROM dim_customers c
    JOIN fact_orders fo ON fo.customer_id = c.customer_id
    JOIN fact_order_items foi ON foi.order_id = fo.order_id
    WHERE fo.order_status = 'delivered'
    GROUP BY c.customer_state
    HAVING 
        COUNT(DISTINCT c.customer_id) >= 100  -- Au moins 100 clients
        AND ROUND(AVG(foi.price + foi.freight_value), 2) >= 100  -- Panier > 100 R$
        AND COUNT(DISTINCT fo.order_id) * 1.0 / COUNT(DISTINCT c.customer_id) >= 1.0  -- Repeat rate
    ORDER BY ca_total DESC
    """

    df_having = pd.read_sql_query(query_having, conn)
    df_having
    return df_having, query_having


@app.cell
def __(df_having, px):
    # Treemap des états par CA
    fig_treemap = px.treemap(
        df_having,
        path=['state'],
        values='ca_total',
        color='panier_moyen',
        color_continuous_scale='RdYlGn',
        hover_data={
            'nb_customers': ':,',
            'nb_orders': ':,',
            'orders_per_customer': ':.2f'
        }
    )

    fig_treemap.update_layout(
        title="🗺️ États à Fort Potentiel (HAVING filtré)",
        height=500
    )

    fig_treemap.update_traces(
        textinfo="label+value",
        texttemplate="<b>%{label}</b><br>R$ %{value:,.0f}"
    )

    fig_treemap
    return fig_treemap,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 📈 Exemple 5 : Statistiques Avancées avec Agrégations
        
        Calculons médiane, percentiles et distribution.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_stats = """
    WITH order_values AS (
        SELECT 
            foi.order_id,
            ROUND(SUM(foi.price + foi.freight_value), 2) as order_total
        FROM fact_order_items foi
        JOIN fact_orders fo ON fo.order_id = foi.order_id
        WHERE fo.order_status = 'delivered'
        GROUP BY foi.order_id
    ),
    stats AS (
        SELECT 
            COUNT(*) as total_orders,
            ROUND(AVG(order_total), 2) as avg_order,
            ROUND(MIN(order_total), 2) as min_order,
            ROUND(MAX(order_total), 2) as max_order,
            
            -- Approximation des percentiles
            (SELECT ROUND(order_total, 2) 
             FROM order_values 
             ORDER BY order_total 
             LIMIT 1 OFFSET (SELECT COUNT(*) FROM order_values) * 25 / 100) as p25,
             
            (SELECT ROUND(order_total, 2) 
             FROM order_values 
             ORDER BY order_total 
             LIMIT 1 OFFSET (SELECT COUNT(*) FROM order_values) * 50 / 100) as median,
             
            (SELECT ROUND(order_total, 2) 
             FROM order_values 
             ORDER BY order_total 
             LIMIT 1 OFFSET (SELECT COUNT(*) FROM order_values) * 75 / 100) as p75,
             
            (SELECT ROUND(order_total, 2) 
             FROM order_values 
             ORDER BY order_total 
             LIMIT 1 OFFSET (SELECT COUNT(*) FROM order_values) * 90 / 100) as p90
        FROM order_values
    )
    SELECT * FROM stats
    """

    df_stats = pd.read_sql_query(query_stats, conn)
    df_stats
    return df_stats, query_stats


@app.cell
def __(df_stats, go):
    # Box plot simulation avec les percentiles
    stats = df_stats.iloc[0]

    fig_box = go.Figure()

    fig_box.add_trace(go.Box(
        q1=[stats['p25']],
        median=[stats['median']],
        q3=[stats['p75']],
        lowerfence=[stats['min_order']],
        upperfence=[stats['p90']],
        mean=[stats['avg_order']],
        x=['Commandes'],
        name='Distribution',
        marker_color='#3b82f6',
        boxmean='sd'
    ))

    fig_box.update_layout(
        title="📦 Distribution des Montants de Commandes",
        yaxis_title="Montant (R$)",
        height=500,
        showlegend=False
    )

    # Annotations
    fig_box.add_annotation(
        x=0, y=stats['median'],
        text=f"Médiane: R$ {stats['median']:.2f}",
        showarrow=True,
        arrowhead=2
    )

    fig_box
    return fig_box, stats


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🎓 Exemple 6 : Agrégations Imbriquées - Analyse en Deux Temps
        
        Agrégation sur une agrégation : moyenne des moyennes par catégorie.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_nested = """
    WITH seller_performance AS (
        SELECT 
            s.seller_id,
            s.seller_state,
            p.product_category_name,
            COUNT(DISTINCT foi.order_id) as nb_orders,
            ROUND(AVG(foi.price), 2) as avg_price,
            ROUND(SUM(foi.price), 2) as total_sales
        FROM dim_sellers s
        JOIN fact_order_items foi ON foi.seller_id = s.seller_id
        JOIN dim_products p ON p.product_id = foi.product_id
        JOIN fact_orders fo ON fo.order_id = foi.order_id
        WHERE fo.order_status = 'delivered'
        GROUP BY s.seller_id, s.seller_state, p.product_category_name
        HAVING COUNT(DISTINCT foi.order_id) >= 5
    )
    SELECT 
        product_category_name as categorie,
        COUNT(DISTINCT seller_id) as nb_sellers,
        ROUND(AVG(nb_orders), 2) as avg_orders_per_seller,
        ROUND(AVG(avg_price), 2) as avg_of_avg_prices,
        ROUND(SUM(total_sales), 2) as total_category_sales,
        ROUND(MIN(avg_price), 2) as min_seller_avg_price,
        ROUND(MAX(avg_price), 2) as max_seller_avg_price
    FROM seller_performance
    GROUP BY product_category_name
    HAVING COUNT(DISTINCT seller_id) >= 10
    ORDER BY total_category_sales DESC
    LIMIT 15
    """

    df_nested = pd.read_sql_query(query_nested, conn)
    df_nested
    return df_nested, query_nested


@app.cell
def __(df_nested, go):
    # Range chart : min/max prix moyen par vendeur
    fig_range = go.Figure()

    # Ligne min-max
    for idx, row in df_nested.iterrows():
        fig_range.add_trace(go.Scatter(
            x=[row['min_seller_avg_price'], row['max_seller_avg_price']],
            y=[row['categorie'], row['categorie']],
            mode='lines',
            line=dict(color='lightgray', width=8),
            showlegend=False,
            hoverinfo='skip'
        ))

    # Points moyenne
    fig_range.add_trace(go.Scatter(
        x=df_nested['avg_of_avg_prices'],
        y=df_nested['categorie'],
        mode='markers',
        marker=dict(size=12, color='#3b82f6', line=dict(color='white', width=2)),
        name='Moyenne des moyennes',
        hovertemplate='<b>%{y}</b><br>Prix moyen: R$ %{x:.2f}<extra></extra>'
    ))

    fig_range.update_layout(
        title="📊 Dispersion des Prix Moyens par Vendeur (Catégorie)",
        xaxis_title="Prix Moyen (R$)",
        yaxis_title="Catégorie",
        height=600
    )

    fig_range
    return fig_range, idx, row


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 💡 Points clés à retenir
        
        ### GROUP BY et Agrégations :
        - **GROUP BY** : Regroupe les lignes partageant les mêmes valeurs
        - **HAVING** : Filtre APRÈS l'agrégation (vs WHERE avant)
        - **COUNT(DISTINCT)** : Compte les valeurs uniques
        - **Agrégations conditionnelles** : CASE dans SUM/COUNT pour pivots
        
        ### Agrégations Multi-Niveaux :
        - **ROLLUP** : Sous-totaux hiérarchiques (simulé avec UNION en SQLite)
        - **CUBE** : Toutes les combinaisons possibles
        - **GROUPING SETS** : Groupements personnalisés
        
        ### Bonnes Pratiques :
        - ✅ Utiliser HAVING pour filtres sur agrégats
        - ✅ COUNT(DISTINCT) pour éviter doublons
        - ✅ Nommer clairement les colonnes agrégées
        - ✅ CTE pour agrégations imbriquées (lisibilité)
        - ⚠️ Attention aux NULL dans AVG et COUNT
        - ⚠️ GROUP BY doit inclure toutes colonnes non-agrégées
        
        ### Performance :
        - 📊 Index sur colonnes de GROUP BY
        - 📊 Limiter les DISTINCT si possible
        - 📊 Pré-agréger dans des tables matérialisées pour grosses requêtes
        """
    )
    return


@app.cell
def __(conn):
    conn.close()
    return


if __name__ == "__main__":
    app.run()
