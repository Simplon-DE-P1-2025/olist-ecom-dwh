import marimo

__generated_with = "0.19.9"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 🎯 Common Table Expressions (CTE)

    Les **CTE** (ou **WITH** clauses) permettent de créer des résultats temporaires nommés qu'on peut réutiliser dans une requête principale. Elles rendent les requêtes complexes plus lisibles et maintenables.

    ## 📚 Concepts clés

    - **WITH** : Définit une CTE
    - **Recursive CTE** : CTE qui se référence elle-même
    - **Multiple CTEs** : Définir plusieurs CTEs dans une même requête
    """)
    return


@app.cell
def _():
    import sqlite3
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from pathlib import Path
    import marimo as mo

    return Path, go, mo, pd, sqlite3


@app.cell
def _(Path, sqlite3):
    # Résoudre le chemin absolu depuis l'emplacement du notebook
    notebook_dir = Path(__file__).parent if '__file__' in globals() else Path.cwd()
    db_path = (notebook_dir / "../../data/gold/olist_gold.db").resolve()
    
    if not db_path.exists():
        raise FileNotFoundError(f"Base de données introuvable: {db_path}")
    
    conn = sqlite3.connect(str(db_path))
    return conn, db_path, notebook_dir


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 📊 Exemple 1 : CTE Simple - Top 10 Clients par CA

    Utilisons une CTE pour calculer le CA par client, puis sélectionner les 10 meilleurs.
    """)
    return


@app.cell
def _(conn, pd):
    query_cte_simple = """
    WITH customer_revenue AS (
        SELECT 
            c.customer_unique_id,
            c.customer_city,
            c.customer_state,
            COUNT(DISTINCT fo.order_id) as nb_orders,
            SUM(foi.price + foi.freight_value) as total_revenue
        FROM fact_orders fo
        JOIN dim_customers c ON c.customer_id = fo.customer_id
        JOIN fact_order_items foi ON foi.order_id = fo.order_id
        WHERE fo.order_status = 'delivered'
        GROUP BY c.customer_unique_id, c.customer_city, c.customer_state
    )
    SELECT 
        customer_unique_id,
        customer_city,
        customer_state,
        nb_orders,
        ROUND(total_revenue, 2) as ca_total,
        ROUND(total_revenue / nb_orders, 2) as panier_moyen
    FROM customer_revenue
    ORDER BY total_revenue DESC
    LIMIT 10
    """

    df_top_clients = pd.read_sql_query(query_cte_simple, conn)
    df_top_clients
    return (df_top_clients,)


@app.cell
def _(df_top_clients, go):
    # Visualisation des Top 10 clients
    fig_top_clients = go.Figure()

    fig_top_clients.add_trace(go.Bar(
        x=df_top_clients['ca_total'],
        y=df_top_clients['customer_city'] + ', ' + df_top_clients['customer_state'],
        orientation='h',
        marker=dict(
            color=df_top_clients['ca_total'],
            colorscale='Blues',
            showscale=True
        ),
        text=[f"R$ {v:,.0f}" for v in df_top_clients['ca_total']],
        textposition='outside'
    ))

    fig_top_clients.update_layout(
        title="🏆 Top 10 Clients par Chiffre d'Affaires",
        xaxis_title="CA Total (R$)",
        yaxis_title="Client",
        height=500
    )

    fig_top_clients
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🔄 Exemple 2 : CTE Multiple - Analyse Mensuelle avec Comparaison

    Utilisons plusieurs CTEs pour comparer les performances mensuelles avec la moyenne globale.
    """)
    return


@app.cell
def _(conn, pd):
    query_cte_multiple = """
    WITH monthly_sales AS (
        -- CTE 1: Calcul des ventes mensuelles
        SELECT 
            strftime('%Y-%m', fo.order_purchase_timestamp) as month,
            COUNT(DISTINCT fo.order_id) as nb_orders,
            SUM(p.payment_value) as total_revenue
        FROM fact_orders fo
        JOIN fact_order_payments p ON p.order_id = fo.order_id
        WHERE fo.order_status = 'delivered'
        GROUP BY month
    ),
    avg_metrics AS (
        -- CTE 2: Calcul des moyennes globales
        SELECT 
            AVG(nb_orders) as avg_orders,
            AVG(total_revenue) as avg_revenue
        FROM monthly_sales
    )
    SELECT 
        ms.month,
        ms.nb_orders,
        ms.total_revenue,
        ROUND((ms.nb_orders - am.avg_orders) / am.avg_orders * 100, 2) as orders_vs_avg_pct,
        ROUND((ms.total_revenue - am.avg_revenue) / am.avg_revenue * 100, 2) as revenue_vs_avg_pct
    FROM monthly_sales ms
    CROSS JOIN avg_metrics am
    ORDER BY ms.month
    """

    df_monthly_comp = pd.read_sql_query(query_cte_multiple, conn)
    df_monthly_comp
    return (df_monthly_comp,)


@app.cell
def _(df_monthly_comp, go):
    # Visualisation des performances mensuelles vs moyenne
    fig_monthly = go.Figure()

    fig_monthly.add_trace(go.Scatter(
        x=df_monthly_comp['month'],
        y=df_monthly_comp['revenue_vs_avg_pct'],
        mode='lines+markers',
        name='CA vs Moyenne',
        line=dict(color='#3b82f6', width=3),
        marker=dict(size=8),
        fill='tozeroy',
        fillcolor='rgba(59, 130, 246, 0.1)'
    ))

    fig_monthly.add_hline(
        y=0, 
        line_dash="dash", 
        line_color="red",
        annotation_text="Moyenne globale"
    )

    fig_monthly.update_layout(
        title="📈 Performance Mensuelle vs Moyenne Globale",
        xaxis_title="Mois",
        yaxis_title="Écart vs Moyenne (%)",
        height=400,
        hovermode='x unified'
    )

    fig_monthly
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🔍 Exemple 3 : CTE pour Segmentation Client - RFM Analysis

    Créons une analyse RFM (Recency, Frequency, Monetary) en utilisant des CTEs.
    """)
    return


@app.cell
def _(conn, pd):
    query_rfm = """
    WITH customer_metrics AS (
        SELECT 
            c.customer_unique_id,
            MAX(DATE(fo.order_purchase_timestamp)) as last_order_date,
            COUNT(DISTINCT fo.order_id) as frequency,
            SUM(foi.price + foi.freight_value) as monetary
        FROM fact_orders fo
        JOIN dim_customers c ON c.customer_id = fo.customer_id
        JOIN fact_order_items foi ON foi.order_id = fo.order_id
        WHERE fo.order_status = 'delivered'
        GROUP BY c.customer_unique_id
    ),
    rfm_scores AS (
        SELECT 
            customer_unique_id,
            JULIANDAY('2018-08-31') - JULIANDAY(last_order_date) as recency,
            frequency,
            monetary,
            -- Score RFM sur 5
            CASE 
                WHEN JULIANDAY('2018-08-31') - JULIANDAY(last_order_date) <= 90 THEN 5
                WHEN JULIANDAY('2018-08-31') - JULIANDAY(last_order_date) <= 180 THEN 4
                WHEN JULIANDAY('2018-08-31') - JULIANDAY(last_order_date) <= 270 THEN 3
                WHEN JULIANDAY('2018-08-31') - JULIANDAY(last_order_date) <= 365 THEN 2
                ELSE 1
            END as r_score,
            CASE 
                WHEN frequency >= 5 THEN 5
                WHEN frequency >= 4 THEN 4
                WHEN frequency >= 3 THEN 3
                WHEN frequency >= 2 THEN 2
                ELSE 1
            END as f_score,
            CASE 
                WHEN monetary >= 1000 THEN 5
                WHEN monetary >= 500 THEN 4
                WHEN monetary >= 250 THEN 3
                WHEN monetary >= 100 THEN 2
                ELSE 1
            END as m_score
        FROM customer_metrics
    )
    SELECT 
        CASE 
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'VIP Champions'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Clients'
            WHEN r_score >= 4 AND f_score <= 2 AND m_score <= 2 THEN 'New Customers'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost'
            ELSE 'Promising'
        END as segment,
        COUNT(*) as nb_customers,
        ROUND(AVG(recency), 0) as avg_recency,
        ROUND(AVG(frequency), 2) as avg_frequency,
        ROUND(AVG(monetary), 2) as avg_monetary
    FROM rfm_scores
    GROUP BY segment
    ORDER BY nb_customers DESC
    """

    df_rfm = pd.read_sql_query(query_rfm, conn)
    df_rfm
    return (df_rfm,)


@app.cell
def _(df_rfm, go):
    # Visualisation de la segmentation RFM
    fig_rfm = go.Figure(data=[go.Pie(
        labels=df_rfm['segment'],
        values=df_rfm['nb_customers'],
        hole=.4,
        marker=dict(colors=['#3b82f6', '#f97316', '#10b981', '#8b5cf6', '#f59e0b', '#ec4899']),
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>Clients: %{value:,}<br>%{percent}<extra></extra>'
    )])

    fig_rfm.update_layout(
        title="🎯 Segmentation RFM des Clients",
        height=500
    )

    fig_rfm
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 💡 Points clés à retenir

    ### Avantages des CTEs :
    - ✅ **Lisibilité** : Code plus clair et structuré
    - ✅ **Réutilisabilité** : Une CTE peut être référencée plusieurs fois
    - ✅ **Modularité** : Découpage logique de requêtes complexes
    - ✅ **Performance** : Optimisation par le moteur SQL

    ### Quand utiliser les CTEs :
    - Requêtes avec calculs intermédiaires
    - Analyses nécessitant plusieurs étapes
    - Amélioration de la lisibilité du code SQL
    - Alternative aux sous-requêtes imbriquées
    """)
    return


@app.cell
def _(conn):
    conn.close()
    return


if __name__ == "__main__":
    app.run()
