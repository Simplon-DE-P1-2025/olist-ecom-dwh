"""Notebook Marimo pour les analyses business et KPIs."""

import marimo

__generated_with = "0.19.9"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from pathlib import Path
    import sys

    project_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
    sys.path.insert(0, str(project_root))
    sys.path.insert(0, str(project_root / "src"))

    from olist_dwh.utils.database import DatabaseManager
    from config.settings import settings

    mo.md(
        """
        # 📊 Olist E-commerce - Analyses Business

        Dashboard d'analyses business et KPIs à partir de la couche Gold.
        """
    )
    return DatabaseManager, mo, px, settings


@app.cell
def _(DatabaseManager, mo, settings):
    # Connexion à la base Gold
    gold_db = DatabaseManager(settings.GOLD_DB)

    if not settings.GOLD_DB.exists():
        mo.md(
            """
            ⚠️ **Attention**: La couche Gold n'existe pas encore.

            Exécutez le pipeline complet avec:
            ```bash
            python main.py --full
            ```
            """
        )
    else:
       msg = mo.md("✅ Couche Gold chargée - Prêt pour l'analyse!")
    msg
    return (gold_db,)


@app.cell
def _(gold_db, mo, settings):
    if settings.GOLD_DB.exists():
        # KPIs globaux
        kpi_query = """
        SELECT 
            COUNT(DISTINCT order_id) as total_orders,
            COUNT(DISTINCT customer_id) as total_customers,
            SUM(order_total_amount) as total_revenue,
            AVG(order_total_amount) as avg_order_value,
            AVG(review_score) as avg_review_score,
            SUM(CASE WHEN is_delayed = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as delay_rate
        FROM fact_orders
        WHERE order_status = 'delivered'
        """

        kpis = gold_db.read_query(kpi_query).iloc[0]

        kpi_display = mo.md(f"""
        ## 📈 KPIs Globaux

        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin: 20px 0;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 10px; color: white;">
                <div style="font-size: 14px; opacity: 0.9;">Commandes totales</div>
                <div style="font-size: 32px; font-weight: bold;">{kpis['total_orders']:,.0f}</div>
            </div>
            <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 20px; border-radius: 10px; color: white;">
                <div style="font-size: 14px; opacity: 0.9;">Clients uniques</div>
                <div style="font-size: 32px; font-weight: bold;">{kpis['total_customers']:,.0f}</div>
            </div>
            <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 20px; border-radius: 10px; color: white;">
                <div style="font-size: 14px; opacity: 0.9;">Revenu total</div>
                <div style="font-size: 32px; font-weight: bold;">R$ {kpis['total_revenue']:,.0f}</div>
            </div>
            <div style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); padding: 20px; border-radius: 10px; color: white;">
                <div style="font-size: 14px; opacity: 0.9;">Panier moyen</div>
                <div style="font-size: 32px; font-weight: bold;">R$ {kpis['avg_order_value']:,.2f}</div>
            </div>
            <div style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); padding: 20px; border-radius: 10px; color: white;">
                <div style="font-size: 14px; opacity: 0.9;">Note moyenne</div>
                <div style="font-size: 32px; font-weight: bold;">{kpis['avg_review_score']:.2f} ⭐</div>
            </div>
            <div style="background: linear-gradient(135deg, #30cfd0 0%, #330867 100%); padding: 20px; border-radius: 10px; color: white;">
                <div style="font-size: 14px; opacity: 0.9;">Taux de retard</div>
                <div style="font-size: 32px; font-weight: bold;">{kpis['delay_rate']:.1f}%</div>
            </div>
        </div>
        """)
    else:
        kpi_display = None

    kpi_display
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Évolution du chiffre d'affaires dans le temps
        revenue_query = """
        SELECT 
            dt.year,
            dt.month,
            dt.month_name,
            SUM(f.order_total_amount) as revenue,
            COUNT(f.order_id) as orders
        FROM fact_orders f
        JOIN dim_time dt ON DATE(f.order_date) = DATE(dt.date)
        WHERE f.order_status = 'delivered'
        GROUP BY dt.year, dt.month, dt.month_name
        ORDER BY dt.year, dt.month
        """

        revenue_df = gold_db.read_query(revenue_query)
        revenue_df["period"] = revenue_df["year"].astype(str) + "-" + revenue_df["month"].astype(str).str.zfill(2)

        fig_revenue = px.line(
            revenue_df,
            x="period",
            y="revenue",
            title="Évolution du chiffre d'affaires",
            labels={"revenue": "Revenu (R$)", "period": "Période"},
            template="plotly_white",
            markers=True,
        )

        fig_revenue.update_layout(xaxis_tickangle=-45)

        revenue_section = mo.vstack(
            [mo.md("## 💰 Évolution du revenu"), fig_revenue]
        )
    else:
        revenue_section = None

    revenue_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Top catégories de produits
        category_query = """
        SELECT 
            p.product_category_english as category,
            COUNT(DISTINCT fi.order_id) as orders,
            SUM(fi.total_amount) as revenue,
            AVG(fi.price) as avg_price
        FROM fact_order_items fi
        JOIN dim_products p ON fi.product_id = p.product_id
        WHERE p.product_category_english != 'Unknown'
        GROUP BY p.product_category_english
        ORDER BY revenue DESC
        LIMIT 15
        """

        category_df = gold_db.read_query(category_query)

        fig_categories = px.bar(
            category_df,
            x="revenue",
            y="category",
            orientation="h",
            title="Top 15 catégories par revenu",
            labels={"revenue": "Revenu (R$)", "category": "Catégorie"},
            template="plotly_white",
            color="revenue",
            color_continuous_scale="viridis",
        )

        category_section = mo.vstack(
            [
                mo.md("## 🏆 Top catégories de produits"),
                fig_categories,
                mo.ui.table(category_df, page_size=10),
            ]
        )
    else:
        category_section = None

    category_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Distribution géographique des ventes
        geo_query = """
        SELECT 
            c.customer_state as state,
            COUNT(DISTINCT f.order_id) as orders,
            SUM(f.order_total_amount) as revenue,
            AVG(f.review_score) as avg_score
        FROM fact_orders f
        JOIN dim_customers c ON f.customer_id = c.customer_id
        WHERE f.order_status = 'delivered'
        GROUP BY c.customer_state
        ORDER BY revenue DESC
        """

        geo_df = gold_db.read_query(geo_query)

        fig_geo = px.bar(
            geo_df,
            x="state",
            y="revenue",
            title="Revenu par état",
            labels={"revenue": "Revenu (R$)", "state": "État"},
            template="plotly_white",
            color="avg_score",
            color_continuous_scale="RdYlGn",
        )

        geo_section = mo.vstack(
            [
                mo.md("## 🗺️ Distribution géographique"),
                fig_geo,
                mo.md(
                    "**Commentaire :** Les états avec le plus de revenu total concentrent la "
                    "majeure partie des commandes livrées."
                ),
            ]
        )
    else:
        geo_section = None

    geo_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Vue par région, état et ville (commandes clients)
        region_query = """
        SELECT
            CASE
                WHEN c.customer_state IN ('AC','AP','AM','PA','RO','RR','TO') THEN 'North'
                WHEN c.customer_state IN ('AL','BA','CE','MA','PB','PE','PI','RN','SE') THEN 'Northeast'
                WHEN c.customer_state IN ('DF','GO','MT','MS') THEN 'Central-West'
                WHEN c.customer_state IN ('ES','MG','RJ','SP') THEN 'Southeast'
                WHEN c.customer_state IN ('PR','RS','SC') THEN 'South'
                ELSE 'Other'
            END as region,
            c.customer_state as state,
            c.customer_city as city,
            COUNT(DISTINCT f.order_id) as orders
        FROM fact_orders f
        JOIN dim_customers c ON f.customer_id = c.customer_id
        WHERE f.order_status = 'delivered'
        GROUP BY region, state, city
        """

        region_df = gold_db.read_query(region_query)

        region_summary = (
            region_df.groupby("region", as_index=False)["orders"].sum().sort_values("orders", ascending=False)
        )
        state_summary = (
            region_df.groupby("state", as_index=False)["orders"].sum().sort_values("orders", ascending=False).head(15)
        )
        city_summary = (
            region_df.groupby("city", as_index=False)["orders"].sum().sort_values("orders", ascending=False).head(15)
        )

        fig_region = px.bar(
            region_summary,
            x="region",
            y="orders",
            title="Commandes par région",
            labels={"region": "Région", "orders": "Commandes"},
            template="plotly_white",
            color="orders",
            color_continuous_scale="Blues",
        )

        fig_state = px.bar(
            state_summary,
            x="state",
            y="orders",
            title="Top 15 états par commandes",
            labels={"state": "État", "orders": "Commandes"},
            template="plotly_white",
            color="orders",
            color_continuous_scale="Teal",
        )

        fig_city = px.bar(
            city_summary,
            x="city",
            y="orders",
            title="Top 15 villes par commandes",
            labels={"city": "Ville", "orders": "Commandes"},
            template="plotly_white",
            color="orders",
            color_continuous_scale="Purples",
        )

        region_section = mo.vstack(
            [
                mo.md("## 🧭 Commandes par région, état et ville"),
                fig_region,
                fig_state,
                fig_city,
                mo.md(
                    "**Commentaire :** La demande est concentrée dans quelques états et grandes villes, "
                    "surtout dans le Sud-Est."
                ),
            ]
        )
    else:
        region_section = None

    region_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
                # Carte d'échantillon (taille réduite) des commandes en 2018
        map_query = """
        SELECT
            f.order_id,
            f.order_date,
            c.customer_state,
            c.customer_city,
            c.customer_lat as lat,
            c.customer_lng as lng
        FROM fact_orders f
        JOIN dim_customers c ON f.customer_id = c.customer_id
        WHERE f.order_status = 'delivered'
          AND f.order_date BETWEEN '2018-01-01' AND '2018-12-31'
          AND c.customer_lat IS NOT NULL
          AND c.customer_lng IS NOT NULL
                LIMIT 5000
        """

        map_df = gold_db.read_query(map_query)

        fig_map = px.scatter_geo(
            map_df,
            lat="lat",
            lon="lng",
            color="customer_state",
            title="Répartition des commandes (échantillon 5k, 2018)",
            scope="south america",
            hover_name="customer_city",
            hover_data={"customer_state": True, "order_date": True},
            template="plotly_white",
        )

        map_section = mo.vstack(
            [
                mo.md("## 🗺️ Répartition des commandes 2018 (échantillon 5k)"),
                fig_map,
                mo.md(
                    "**Commentaire :** La densité de commandes reflète les grandes zones urbaines "
                    "et les régions économiquement actives."
                ),
            ]
        )
    else:
        map_section = None

    map_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Analyse de la satisfaction client
        satisfaction_query = """
        SELECT 
            review_score,
            COUNT(*) as count,
            AVG(order_total_amount) as avg_order_value,
            AVG(days_to_delivery) as avg_delivery_days
        FROM fact_orders
        WHERE review_score > 0 AND order_status = 'delivered'
        GROUP BY review_score
        ORDER BY review_score
        """

        satisfaction_df = gold_db.read_query(satisfaction_query)

        fig_satisfaction = px.bar(
            satisfaction_df,
            x="review_score",
            y="count",
            title="Distribution des notes de satisfaction",
            labels={"count": "Nombre de commandes", "review_score": "Note"},
            template="plotly_white",
            color="review_score",
            color_continuous_scale="RdYlGn",
        )

        satisfaction_section = mo.vstack(
            [
                mo.md("## ⭐ Satisfaction client"),
                fig_satisfaction,
                mo.ui.table(satisfaction_df),
            ]
        )
    else:
        satisfaction_section = None

    satisfaction_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Impact de la logistique (retard) sur la satisfaction
        logistics_query = """
        SELECT
            is_delayed,
            COUNT(*) as orders,
            AVG(review_score) as avg_review_score
        FROM fact_orders
        WHERE order_status = 'delivered'
          AND review_score > 0
        GROUP BY is_delayed
        ORDER BY is_delayed
        """

        logistics_df = gold_db.read_query(logistics_query)
        logistics_df["is_delayed"] = logistics_df["is_delayed"].map(
            {0: "À l'heure", 1: "En retard"}
        )

        fig_logistics = px.bar(
            logistics_df,
            x="is_delayed",
            y="avg_review_score",
            title="Impact des retards sur la note moyenne",
            labels={"is_delayed": "Statut livraison", "avg_review_score": "Note moyenne"},
            template="plotly_white",
            color="orders",
            color_continuous_scale="Reds",
        )

        logistics_section = mo.vstack(
            [
                mo.md("## 🚚 Impact de la logistique sur les notes"),
                fig_logistics,
                mo.ui.table(logistics_df),
                mo.md(
                    "**Commentaire :** Une livraison en retard est associée à une baisse de la "
                    "note moyenne, ce qui impacte la satisfaction client."
                ),
            ]
        )
    else:
        logistics_section = None

    logistics_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Performance des vendeurs
        seller_query = """
        SELECT 
            s.seller_state,
            COUNT(DISTINCT s.seller_id) as num_sellers,
            COUNT(DISTINCT fi.order_id) as total_orders,
            SUM(fi.total_amount) as total_revenue,
            AVG(fi.price) as avg_item_price
        FROM fact_order_items fi
        JOIN dim_sellers s ON fi.seller_id = s.seller_id
        GROUP BY s.seller_state
        ORDER BY total_revenue DESC
        LIMIT 10
        """

        seller_df = gold_db.read_query(seller_query)

        fig_sellers = px.scatter(
            seller_df,
            x="num_sellers",
            y="total_revenue",
            size="total_orders",
            color="seller_state",
            hover_data=["seller_state", "num_sellers", "total_orders"],
            title="Performance des vendeurs par état",
            labels={"num_sellers": "Nombre de vendeurs", "total_revenue": "Revenu total (R$)"},
            template="plotly_white",
        )

        seller_section = mo.vstack([mo.md("## 👥 Performance des vendeurs"), fig_sellers])
    else:
        seller_section = None

    seller_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    def _():
        if settings.GOLD_DB.exists():
            # Top catégories par revenu
            category_query = """
            SELECT 
                p.product_category_english as category,
                COUNT(DISTINCT fi.order_id) as orders,
                SUM(fi.total_amount) as revenue,
                AVG(fi.price) as avg_item_price
            FROM fact_order_items fi
            JOIN dim_products p ON fi.product_id = p.product_id
            GROUP BY p.product_category_english
            ORDER BY revenue DESC
            LIMIT 15
            """

            category_df = gold_db.read_query(category_query)

            fig_category = px.bar(
                category_df,
                x="category",
                y="revenue",
                title="Top catégories par revenu",
                labels={"category": "Catégorie", "revenue": "Revenu (R$)"},
                template="plotly_white",
                color="orders",
                color_continuous_scale="Blues",
            )

            category_section = mo.vstack(
                [
                    mo.md("## 🧺 Top catégories par revenu"),
                    fig_category,
                    mo.ui.table(category_df),
                ]
            )
        else:
            category_section = None
        return category_section


    _()
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Poids du fret selon le montant de commande
        freight_query = """
        SELECT 
            CASE
                WHEN order_total_amount < 50 THEN '<50'
                WHEN order_total_amount < 100 THEN '50-99'
                WHEN order_total_amount < 200 THEN '100-199'
                WHEN order_total_amount < 500 THEN '200-499'
                ELSE '500+'
            END as order_bucket,
            COUNT(*) as orders,
            AVG(freight_percentage) as avg_freight_pct
        FROM fact_orders
        WHERE order_status = 'delivered' AND order_total_amount > 0
        GROUP BY order_bucket
        ORDER BY 
            CASE order_bucket
                WHEN '<50' THEN 1
                WHEN '50-99' THEN 2
                WHEN '100-199' THEN 3
                WHEN '200-499' THEN 4
                ELSE 5
            END
        """

        freight_df = gold_db.read_query(freight_query)

        fig_freight = px.bar(
            freight_df,
            x="order_bucket",
            y="avg_freight_pct",
            title="Poids moyen du fret par tranche de panier",
            labels={"order_bucket": "Tranche panier", "avg_freight_pct": "% fret moyen"},
            template="plotly_white",
            color="orders",
            color_continuous_scale="Teal",
        )

        freight_section = mo.vstack(
            [
                mo.md("## 🚚 Poids du fret par tranche de panier"),
                fig_freight,
                mo.ui.table(freight_df),
            ]
        )
    else:
        freight_section = None

    freight_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Retards de livraison par état
        delay_query = """
        SELECT 
            c.customer_state as state,
            AVG(f.days_to_delivery) as avg_delivery_days,
            AVG(f.delivery_delay_days) as avg_delay_days,
            AVG(f.is_delayed) * 100.0 as delay_rate
        FROM fact_orders f
        JOIN dim_customers c ON f.customer_id = c.customer_id
        WHERE f.order_status = 'delivered'
        GROUP BY c.customer_state
        ORDER BY delay_rate DESC
        LIMIT 15
        """

        delay_df = gold_db.read_query(delay_query)

        fig_delay = px.bar(
            delay_df,
            x="state",
            y="delay_rate",
            title="Taux de retard par état (Top 15)",
            labels={"state": "État", "delay_rate": "Taux de retard (%)"},
            template="plotly_white",
            color="avg_delivery_days",
            color_continuous_scale="OrRd",
        )

        delay_section = mo.vstack(
            [
                mo.md("## ⏱️ Retards de livraison par état"),
                fig_delay,
                mo.ui.table(delay_df),
            ]
        )
    else:
        delay_section = None

    delay_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Impact du nombre de mensualités
        installments_query = """
        SELECT 
            max_installments,
            COUNT(*) as orders,
            AVG(order_total_amount) as avg_order_value,
            AVG(review_score) as avg_review_score
        FROM fact_orders
        WHERE order_status = 'delivered'
        GROUP BY max_installments
        ORDER BY max_installments
        LIMIT 24
        """

        installments_df = gold_db.read_query(installments_query)

        fig_installments = px.line(
            installments_df,
            x="max_installments",
            y="avg_order_value",
            title="Panier moyen selon le nombre de mensualités",
            labels={"max_installments": "Mensualités", "avg_order_value": "Panier moyen (R$)"},
            template="plotly_white",
            markers=True,
        )

        installments_section = mo.vstack(
            [
                mo.md("## 💳 Panier moyen et mensualités"),
                fig_installments,
                mo.ui.table(installments_df),
            ]
        )
    else:
        installments_section = None

    installments_section
    return


@app.cell
def _(gold_db, mo, px, settings):
    if settings.GOLD_DB.exists():
        # Distribution du nombre d'articles par commande
        items_query = """
        SELECT 
            items_count,
            COUNT(*) as orders,
            AVG(order_total_amount) as avg_order_value
        FROM fact_orders
        WHERE order_status = 'delivered'
        GROUP BY items_count
        ORDER BY items_count
        LIMIT 20
        """

        items_df = gold_db.read_query(items_query)

        fig_items = px.bar(
            items_df,
            x="items_count",
            y="orders",
            title="Distribution du nombre d'articles par commande",
            labels={"items_count": "Articles", "orders": "Nombre de commandes"},
            template="plotly_white",
            color="avg_order_value",
            color_continuous_scale="Purples",
        )

        items_section = mo.vstack(
            [
                mo.md("## 🧾 Articles par commande"),
                fig_items,
                mo.ui.table(items_df),
            ]
        )
    else:
        items_section = None

    items_section
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ## 🎯 Insights clés

    ### Opportunités identifiées:
    1. **Réduction des retards**: Optimiser la logistique pour réduire le taux de retard
    2. **Catégories performantes**: Investir dans les catégories à fort revenu
    3. **Expansion géographique**: Cibler les états à fort potentiel
    4. **Amélioration satisfaction**: Analyser les commandes mal notées

    ### Recommandations analytiques:
    - Implémenter une analyse RFM pour la segmentation client
    - Développer un modèle de prédiction du churn
    - Analyser les paniers pour des recommandations produits
    - Créer des tableaux de bord temps réel avec Streamlit

    ---

    **Prochaine étape**: Exporter ces insights dans des rapports automatisés
    """)
    return


if __name__ == "__main__":
    app.run()
