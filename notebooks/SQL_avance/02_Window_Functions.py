import marimo

__generated_with = "0.9.14"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        # 🪟 Window Functions (Fonctions de Fenêtrage)
        
        Les **Window Functions** permettent d'effectuer des calculs sur un ensemble de lignes (fenêtre) tout en conservant les lignes individuelles. Contrairement à `GROUP BY`, elles ne réduisent pas le nombre de lignes.
        
        ## 📚 Concepts clés
        
        - **OVER()** : Définit la fenêtre de calcul
        - **PARTITION BY** : Divise les données en partitions
        - **ORDER BY** : Définit l'ordre dans la fenêtre
        - **ROWS/RANGE** : Spécifie le cadre de la fenêtre
        
        ## 🔧 Fonctions principales
        
        - **ROW_NUMBER()** : Numéro de ligne unique
        - **RANK() / DENSE_RANK()** : Classement avec/sans trous
        - **LAG() / LEAD()** : Accès à la ligne précédente/suivante
        - **SUM/AVG/COUNT OVER** : Agrégations glissantes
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
        ## 📊 Exemple 1 : ROW_NUMBER - Top 3 Produits par Catégorie
        
        Utilisons `ROW_NUMBER()` pour classer les produits par CA dans chaque catégorie.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_row_number = """
    WITH product_sales AS (
        SELECT 
            p.product_category_name as categorie,
            p.product_id,
            COUNT(DISTINCT foi.order_id) as nb_orders,
            SUM(foi.price) as ca_total,
            ROW_NUMBER() OVER (
                PARTITION BY p.product_category_name 
                ORDER BY SUM(foi.price) DESC
            ) as rank_in_category
        FROM fact_order_items foi
        JOIN dim_products p ON p.product_id = foi.product_id
        GROUP BY p.product_category_name, p.product_id
    )
    SELECT 
        categorie,
        product_id,
        nb_orders,
        ROUND(ca_total, 2) as ca_total,
        rank_in_category
    FROM product_sales
    WHERE rank_in_category <= 3
    ORDER BY categorie, rank_in_category
    LIMIT 30
    """

    df_top_products = pd.read_sql_query(query_row_number, conn)
    df_top_products
    return df_top_products, query_row_number


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 📈 Exemple 2 : LAG - Calcul de Croissance Mensuelle
        
        Utilisons `LAG()` pour comparer le CA d'un mois avec le mois précédent.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_lag = """
    WITH monthly_revenue AS (
        SELECT 
            strftime('%Y-%m', order_purchase_timestamp) as month,
            SUM(payment_value) as ca_total
        FROM fact_orders fo
        JOIN fact_order_payments p ON p.order_id = fo.order_id
        WHERE order_status = 'delivered'
        GROUP BY month
    )
    SELECT 
        month,
        ROUND(ca_total, 2) as ca_total,
        ROUND(LAG(ca_total) OVER (ORDER BY month), 2) as ca_previous_month,
        ROUND(
            ((ca_total - LAG(ca_total) OVER (ORDER BY month)) / 
            LAG(ca_total) OVER (ORDER BY month)) * 100, 
            2
        ) as growth_pct
    FROM monthly_revenue
    ORDER BY month
    """

    df_growth = pd.read_sql_query(query_lag, conn)
    df_growth
    return df_growth, query_lag


@app.cell
def __(df_growth, go):
    # Visualisation de la croissance mensuelle
    fig_growth = go.Figure()

    # CA mensuel
    fig_growth.add_trace(go.Bar(
        x=df_growth['month'],
        y=df_growth['ca_total'],
        name='CA Mensuel',
        marker_color='#3b82f6',
        yaxis='y1'
    ))

    # Taux de croissance
    fig_growth.add_trace(go.Scatter(
        x=df_growth['month'],
        y=df_growth['growth_pct'],
        name='Croissance MoM (%)',
        mode='lines+markers',
        line=dict(color='#f97316', width=3),
        marker=dict(size=8),
        yaxis='y2'
    ))

    fig_growth.update_layout(
        title="📈 CA Mensuel et Croissance MoM",
        xaxis_title="Mois",
        yaxis=dict(title="CA (R$)", side='left'),
        yaxis2=dict(title="Croissance (%)", overlaying='y', side='right'),
        height=500,
        hovermode='x unified'
    )

    fig_growth
    return fig_growth,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🎯 Exemple 3 : Running Total - Cumul du CA
        
        Utilisons `SUM() OVER` pour calculer le CA cumulé sur l'année.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_running_total = """
    WITH monthly_sales AS (
        SELECT 
            strftime('%Y-%m', order_purchase_timestamp) as month,
            SUM(payment_value) as ca_monthly
        FROM fact_orders fo
        JOIN fact_order_payments p ON p.order_id = fo.order_id
        WHERE order_status = 'delivered'
            AND strftime('%Y', order_purchase_timestamp) = '2018'
        GROUP BY month
    )
    SELECT 
        month,
        ROUND(ca_monthly, 2) as ca_monthly,
        ROUND(
            SUM(ca_monthly) OVER (ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
            2
        ) as ca_cumulative,
        ROUND(
            SUM(ca_monthly) OVER (ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) / 
            SUM(ca_monthly) OVER () * 100,
            2
        ) as pct_of_year
    FROM monthly_sales
    ORDER BY month
    """

    df_cumulative = pd.read_sql_query(query_running_total, conn)
    df_cumulative
    return df_cumulative, query_running_total


@app.cell
def __(df_cumulative, go):
    # Visualisation du CA cumulé
    fig_cumul = go.Figure()

    fig_cumul.add_trace(go.Bar(
        x=df_cumulative['month'],
        y=df_cumulative['ca_monthly'],
        name='CA Mensuel',
        marker_color='rgba(59, 130, 246, 0.5)',
        yaxis='y1'
    ))

    fig_cumul.add_trace(go.Scatter(
        x=df_cumulative['month'],
        y=df_cumulative['ca_cumulative'],
        name='CA Cumulé',
        mode='lines+markers',
        line=dict(color='#10b981', width=4),
        marker=dict(size=10),
        fill='tozeroy',
        fillcolor='rgba(16, 185, 129, 0.1)',
        yaxis='y1'
    ))

    fig_cumul.update_layout(
        title="💰 CA Mensuel et Cumulé 2018",
        xaxis_title="Mois",
        yaxis_title="CA (R$)",
        height=500,
        hovermode='x unified'
    )

    fig_cumul
    return fig_cumul,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🔄 Exemple 4 : Moving Average - Moyenne Mobile sur 3 mois
        
        Calculons une moyenne mobile pour lisser les variations mensuelles.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_moving_avg = """
    WITH monthly_orders AS (
        SELECT 
            strftime('%Y-%m', order_purchase_timestamp) as month,
            COUNT(DISTINCT order_id) as nb_orders
        FROM fact_orders
        WHERE order_status = 'delivered'
        GROUP BY month
    )
    SELECT 
        month,
        nb_orders,
        ROUND(
            AVG(nb_orders) OVER (
                ORDER BY month 
                ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
            ),
            0
        ) as moving_avg_3m,
        ROUND(
            AVG(nb_orders) OVER (
                ORDER BY month 
                ROWS BETWEEN 5 PRECEDING AND CURRENT ROW
            ),
            0
        ) as moving_avg_6m
    FROM monthly_orders
    ORDER BY month
    """

    df_moving_avg = pd.read_sql_query(query_moving_avg, conn)
    df_moving_avg
    return df_moving_avg, query_moving_avg


@app.cell
def __(df_moving_avg, go):
    # Visualisation des moyennes mobiles
    fig_ma = go.Figure()

    fig_ma.add_trace(go.Scatter(
        x=df_moving_avg['month'],
        y=df_moving_avg['nb_orders'],
        name='Commandes Réelles',
        mode='markers',
        marker=dict(size=8, color='lightgray')
    ))

    fig_ma.add_trace(go.Scatter(
        x=df_moving_avg['month'],
        y=df_moving_avg['moving_avg_3m'],
        name='Moyenne Mobile 3 mois',
        mode='lines',
        line=dict(color='#3b82f6', width=3)
    ))

    fig_ma.add_trace(go.Scatter(
        x=df_moving_avg['month'],
        y=df_moving_avg['moving_avg_6m'],
        name='Moyenne Mobile 6 mois',
        mode='lines',
        line=dict(color='#f97316', width=3)
    ))

    fig_ma.update_layout(
        title="📊 Lissage des Commandes avec Moyennes Mobiles",
        xaxis_title="Mois",
        yaxis_title="Nombre de Commandes",
        height=500,
        hovermode='x unified'
    )

    fig_ma
    return fig_ma,


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 🏅 Exemple 5 : RANK vs DENSE_RANK - Classement des Vendeurs
        
        Comparons les différentes fonctions de classement.
        """
    )
    return


@app.cell
def __(conn, pd):
    query_ranking = """
    WITH seller_performance AS (
        SELECT 
            s.seller_id,
            s.seller_city,
            s.seller_state,
            COUNT(DISTINCT foi.order_id) as nb_orders,
            SUM(foi.price) as ca_total
        FROM fact_order_items foi
        JOIN dim_sellers s ON s.seller_id = foi.seller_id
        GROUP BY s.seller_id, s.seller_city, s.seller_state
    )
    SELECT 
        seller_city,
        seller_state,
        nb_orders,
        ROUND(ca_total, 2) as ca_total,
        ROW_NUMBER() OVER (ORDER BY ca_total DESC) as row_num,
        RANK() OVER (ORDER BY ca_total DESC) as rank_with_gaps,
        DENSE_RANK() OVER (ORDER BY ca_total DESC) as rank_dense
    FROM seller_performance
    ORDER BY ca_total DESC
    LIMIT 15
    """

    df_ranking = pd.read_sql_query(query_ranking, conn)
    df_ranking
    return df_ranking, query_ranking


@app.cell(hide_code=True)
def __(mo):
    mo.md(
        r"""
        ## 💡 Points clés à retenir
        
        ### Différences entre fonctions de classement :
        
        | Fonction | Valeurs Ex-Aequo | Numérotation |
        |----------|-------------------|--------------|
        | ROW_NUMBER() | Numéros différents | 1, 2, 3, 4, 5 |
        | RANK() | Même rang, saute | 1, 2, 2, 4, 5 |
        | DENSE_RANK() | Même rang, continu | 1, 2, 2, 3, 4 |
        
        ### Usages courants :
        
        - **ROW_NUMBER()** : Pagination, numérotation unique
        - **RANK()** : Classements sportifs, top N
        - **LAG/LEAD()** : Comparaisons temporelles, croissance
        - **Running Total** : Cumuls, objectifs progressifs
        - **Moving Average** : Lissage, tendances
        
        ### Performance :
        - ✅ Plus efficace que des sous-requêtes corrélées
        - ✅ Un seul parcours des données
        - ⚠️ Attention à la taille de la fenêtre
        """
    )
    return


@app.cell
def __(conn):
    conn.close()
    return


if __name__ == "__main__":
    app.run()
