import marimo

__generated_with = "0.9.14"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        # 🔗 Jointures Avancées et Sous-requêtes
        
        Ce notebook explore les techniques avancées de jointures et l'utilisation stratégique des sous-requêtes pour des analyses complexes.
        
        ## 📚 Types de Jointures
        
        - **INNER JOIN** : Lignes correspondantes dans les deux tables
        - **LEFT JOIN** : Toutes les lignes de gauche + correspondances
        - **CROSS JOIN** : Produit cartésien
        - **SELF JOIN** : Jointure d'une table avec elle-même
        
        ## 🎯 Sous-requêtes
        
        - **Scalar** : Retourne une valeur unique
        - **Row** : Retourne une ligne
        - **Table** : Retourne plusieurs lignes
        - **Correlated** : Référence la requête externe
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
        ## 🌍 Exemple 1 : Analyse Géographique Complète
        
        Jointure multiple pour analyser la distribution géographique des ventes.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_geo = """
    SELECT 
        g.geolocation_state as state,
        COUNT(DISTINCT c.customer_id) as nb_customers,
        COUNT(DISTINCT fo.order_id) as nb_orders,
        COUNT(DISTINCT s.seller_id) as nb_sellers,
        ROUND(SUM(foi.price + foi.freight_value), 2) as ca_total,
        ROUND(AVG(foi.price + foi.freight_value), 2) as panier_moyen
    FROM dim_geography g
    LEFT JOIN dim_customers c ON c.customer_zip_code_prefix = g.geolocation_zip_code_prefix
    LEFT JOIN fact_orders fo ON fo.customer_id = c.customer_id
    LEFT JOIN fact_order_items foi ON foi.order_id = fo.order_id
    LEFT JOIN dim_sellers s ON s.seller_zip_code_prefix = g.geolocation_zip_code_prefix
    WHERE fo.order_status = 'delivered'
    GROUP BY g.geolocation_state
    HAVING COUNT(DISTINCT fo.order_id) > 0
    ORDER BY ca_total DESC
    LIMIT 10
    """

    df_geo = pd.read_sql_query(query_geo, conn)
    df_geo
    return df_geo, query_geo


@app.cell
def __(df_geo, go):
    # Carte des états par CA
    fig_geo = go.Figure(data=go.Choropleth(
        locations=df_geo['state'],
        z=df_geo['ca_total'],
        locationmode='USA-states',
        colorscale='Blues',
        colorbar_title="CA (R$)",
        text=df_geo['state'],
        hovertemplate='<b>%{text}</b><br>CA: R$ %{z:,.0f}<extra></extra>'
    ))

    fig_geo.update_layout(
        title="🗺️ Distribution du CA par État",
        geo_scope='south america',
        height=600
    )

    fig_geo
    return fig_geo,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🔄 Exemple 2 : Self Join - Clients qui Achètent Ensemble
        
        Trouvons les clients qui ont acheté les mêmes produits (recommandations).
        """
    )
    return


@app.cell
def __(conn, pd):
    query_self_join = """
    WITH customer_products AS (
        SELECT DISTINCT
            fo.customer_id,
            foi.product_id,
            p.product_category_name
        FROM fact_orders fo
        JOIN fact_order_items foi ON foi.order_id = fo.order_id
        JOIN dim_products p ON p.product_id = foi.product_id
        WHERE fo.order_status = 'delivered'
    )
    SELECT 
        cp1.product_category_name as categorie,
        COUNT(DISTINCT cp1.customer_id) as customers_bought_a,
        COUNT(DISTINCT cp2.customer_id) as customers_bought_both,
        ROUND(
            COUNT(DISTINCT cp2.customer_id) * 100.0 / COUNT(DISTINCT cp1.customer_id),
            2
        ) as overlap_pct
    FROM customer_products cp1
    LEFT JOIN customer_products cp2 
        ON cp1.customer_id = cp2.customer_id 
        AND cp1.product_category_name != cp2.product_category_name
    GROUP BY cp1.product_category_name
    HAVING COUNT(DISTINCT cp1.customer_id) >= 100
    ORDER BY overlap_pct DESC
    LIMIT 15
    """

    df_overlap = pd.read_sql_query(query_self_join, conn)
    df_overlap
    return df_overlap, query_self_join


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 📊 Exemple 3 : Sous-requête Corrélée - Performance vs Moyenne Catégorie
        
        Comparons chaque produit à la moyenne de sa catégorie.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_correlated = """
    SELECT 
        p.product_id,
        p.product_category_name,
        COUNT(DISTINCT foi.order_id) as nb_orders,
        ROUND(SUM(foi.price), 2) as ca_total,
        ROUND(AVG(foi.price), 2) as prix_moyen,
        ROUND(
            (SELECT AVG(foi2.price)
             FROM fact_order_items foi2
             JOIN dim_products p2 ON p2.product_id = foi2.product_id
             WHERE p2.product_category_name = p.product_category_name),
            2
        ) as avg_category_price,
        ROUND(
            AVG(foi.price) - 
            (SELECT AVG(foi2.price)
             FROM fact_order_items foi2
             JOIN dim_products p2 ON p2.product_id = foi2.product_id
             WHERE p2.product_category_name = p.product_category_name),
            2
        ) as diff_vs_category
    FROM dim_products p
    JOIN fact_order_items foi ON foi.product_id = p.product_id
    GROUP BY p.product_id, p.product_category_name
    HAVING COUNT(DISTINCT foi.order_id) >= 10
    ORDER BY ABS(diff_vs_category) DESC
    LIMIT 20
    """

    df_vs_category = pd.read_sql_query(query_correlated, conn)
    df_vs_category
    return df_vs_category, query_correlated


@app.cell
def __(df_vs_category, go):
    # Visualisation des écarts vs catégorie
    colors = ['#10b981' if x > 0 else '#ef4444' for x in df_vs_category['diff_vs_category']]

    fig_diff = go.Figure()

    fig_diff.add_trace(go.Bar(
        y=df_vs_category['product_category_name'],
        x=df_vs_category['diff_vs_category'],
        orientation='h',
        marker=dict(color=colors),
        text=[f"R$ {v:+.2f}" for v in df_vs_category['diff_vs_category']],
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Écart: R$ %{x:+.2f}<extra></extra>'
    ))

    fig_diff.update_layout(
        title="📊 Produits vs Moyenne de leur Catégorie",
        xaxis_title="Écart de Prix (R$)",
        yaxis_title="Catégorie",
        height=600
    )

    fig_diff
    return colors, fig_diff


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🎯 Exemple 4 : Sous-requête dans SELECT - Calcul de Pourcentages
        
        Calculons la part de chaque catégorie dans le CA total.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_pct = """
    SELECT 
        p.product_category_name as categorie,
        COUNT(DISTINCT foi.order_id) as nb_orders,
        ROUND(SUM(foi.price), 2) as ca_total,
        ROUND(
            SUM(foi.price) * 100.0 / 
            (SELECT SUM(price) FROM fact_order_items),
            2
        ) as pct_of_total_ca,
        ROUND(
            COUNT(DISTINCT foi.order_id) * 100.0 / 
            (SELECT COUNT(DISTINCT order_id) FROM fact_order_items),
            2
        ) as pct_of_total_orders
    FROM dim_products p
    JOIN fact_order_items foi ON foi.product_id = p.product_id
    GROUP BY p.product_category_name
    ORDER BY ca_total DESC
    LIMIT 15
    """

    df_pct = pd.read_sql_query(query_pct, conn)
    df_pct
    return df_pct, query_pct


@app.cell
def __(df_pct, go):
    # Double bar chart : CA et Commandes
    fig_double = go.Figure()

    fig_double.add_trace(go.Bar(
        name='% du CA Total',
        x=df_pct['categorie'],
        y=df_pct['pct_of_total_ca'],
        marker_color='#3b82f6'
    ))

    fig_double.add_trace(go.Bar(
        name='% des Commandes',
        x=df_pct['categorie'],
        y=df_pct['pct_of_total_orders'],
        marker_color='#10b981'
    ))

    fig_double.update_layout(
        title="📊 Part de Marché : CA vs Commandes",
        xaxis_title="Catégorie",
        yaxis_title="Pourcentage (%)",
        barmode='group',
        height=500,
        xaxis_tickangle=-45
    )

    fig_double
    return fig_double,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🔍 Exemple 5 : Sous-requête EXISTS - Clients Multi-Acheteurs
        
        Trouvons les clients qui ont acheté dans plusieurs catégories.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_exists = """
    WITH customer_categories AS (
        SELECT 
            c.customer_unique_id,
            c.customer_state,
            COUNT(DISTINCT p.product_category_name) as nb_categories,
            COUNT(DISTINCT fo.order_id) as nb_orders,
            ROUND(SUM(foi.price + foi.freight_value), 2) as ca_total
        FROM dim_customers c
        JOIN fact_orders fo ON fo.customer_id = c.customer_id
        JOIN fact_order_items foi ON foi.order_id = fo.order_id
        JOIN dim_products p ON p.product_id = foi.product_id
        WHERE fo.order_status = 'delivered'
        GROUP BY c.customer_unique_id, c.customer_state
    )
    SELECT 
        CASE 
            WHEN nb_categories = 1 THEN '1 catégorie'
            WHEN nb_categories <= 3 THEN '2-3 catégories'
            WHEN nb_categories <= 5 THEN '4-5 catégories'
            ELSE '6+ catégories'
        END as segment,
        COUNT(*) as nb_customers,
        ROUND(AVG(nb_orders), 2) as avg_orders,
        ROUND(AVG(ca_total), 2) as avg_ca,
        ROUND(SUM(ca_total), 2) as total_ca
    FROM customer_categories
    GROUP BY segment
    ORDER BY 
        CASE segment
            WHEN '1 catégorie' THEN 1
            WHEN '2-3 catégories' THEN 2
            WHEN '4-5 catégories' THEN 3
            ELSE 4
        END
    """

    df_multi = pd.read_sql_query(query_exists, conn)
    df_multi
    return df_multi, query_exists


@app.cell
def __(df_multi, go):
    # Funnel chart
    fig_funnel = go.Figure()

    fig_funnel.add_trace(go.Funnel(
        y=df_multi['segment'],
        x=df_multi['nb_customers'],
        textinfo="value+percent initial",
        marker=dict(color=['#3b82f6', '#10b981', '#f97316', '#8b5cf6'])
    ))

    fig_funnel.update_layout(
        title="🎯 Diversification des Achats Clients",
        height=500
    )

    fig_funnel
    return fig_funnel,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 💡 Points clés à retenir
        
        ### Jointures Avancées :
        - **INNER JOIN** : Uniquement les correspondances (plus restrictif)
        - **LEFT JOIN** : Conserve toutes les lignes de gauche (analyse complète)
        - **SELF JOIN** : Utile pour trouver des relations intra-table
        - **CROSS JOIN** : Produit cartésien (attention à la taille !)
        
        ### Sous-requêtes :
        - **Dans SELECT** : Calcul pour chaque ligne (peut être lent)
        - **Dans WHERE** : Filtrage conditionnel
        - **Dans FROM** : Table temporaire (préférer CTE pour lisibilité)
        - **Corrélée** : Référence la requête externe (évaluation ligne par ligne)
        
        ### Performance :
        - ✅ CTE souvent plus lisible que sous-requêtes imbriquées
        - ✅ EXISTS plus rapide que IN pour grands ensembles
        - ⚠️ Sous-requêtes corrélées peuvent être coûteuses
        - ✅ Window functions remplacent souvent les sous-requêtes
        """
    )
    return


@app.cell
def __(conn):
    conn.close()
    return


if __name__ == "__main__":
    app.run()
