"""Notebook Marimo d'analyse de qualite des donnees."""

import marimo

__generated_with = "0.19.9"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np
    import plotly.express as px
    import plotly.graph_objects as go
    from pathlib import Path
    import sys

    project_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
    sys.path.insert(0, str(project_root))
    sys.path.insert(0, str(project_root / "src"))

    from olist_dwh.utils.database import DatabaseManager
    from config.settings import settings

    intro = mo.md(
        """
        # Olist E-commerce - Analyse de qualite des donnees

        Ce notebook evalue la qualite des donnees a travers les differentes couches du DWH.
        Il analyse en detail les **valeurs manquantes**, les **doublons**, les **donnees aberrantes**,
        et l'**integrite referentielle** entre les tables.
        """
    )
    intro
    return DatabaseManager, go, mo, np, pd, px, settings


@app.cell
def _(DatabaseManager, settings):
    # Connexions aux bases de donnees
    bronze_db = DatabaseManager(settings.BRONZE_DB)
    silver_db = DatabaseManager(settings.SILVER_DB)
    gold_db = DatabaseManager(settings.GOLD_DB)
    return bronze_db, gold_db, silver_db


@app.cell
def _(bronze_db, gold_db, mo, pd, settings, silver_db):
    # Verifier quelles bases existent
    layers_status = {
        "Bronze": settings.BRONZE_DB.exists(),
        "Silver": settings.SILVER_DB.exists(),
        "Gold": settings.GOLD_DB.exists(),
    }

    status_data = []
    for layer, exists in layers_status.items():
        if exists:
            db = {"Bronze": bronze_db, "Silver": silver_db, "Gold": gold_db}[layer]
            tables = db.get_tables()
            total_rows = sum(db.get_table_count(t) for t in tables)
            status_data.append(
                {
                    "Couche": layer,
                    "Status": "Disponible",
                    "Tables": len(tables),
                    "Total lignes": f"{total_rows:,}",
                }
            )
        else:
            status_data.append(
                {"Couche": layer, "Status": "Non creee", "Tables": 0, "Total lignes": "0"}
            )

    status_df = pd.DataFrame(status_data)

    status_display = mo.md(f"""
    ## Etat des couches du DWH

    {mo.ui.table(status_df)}
    """)
    status_display
    return (layers_status,)


@app.cell
def _(bronze_db, layers_status, mo):
    # Dropdown pour choisir la table a inspecter
    if layers_status["Bronze"]:
        _bronze_tables = bronze_db.get_tables()
        missing_table_selector = mo.ui.dropdown(
            options=_bronze_tables,
            value=_bronze_tables[0] if _bronze_tables else None,
            label="Table a analyser en detail:",
        )
        missing_selector_display = mo.md(f"""
        ## 1. Valeurs manquantes - Bronze Layer

        Analyse detaillee des valeurs manquantes par colonne avec les strategies d'imputation
        appliquees lors de la transformation Silver.

        {missing_table_selector}
        """)
    else:
        missing_table_selector = None
        missing_selector_display = mo.md("Bronze layer non disponible")

    missing_selector_display
    return (missing_table_selector,)


@app.cell
def _(bronze_db, go, layers_status, missing_table_selector, mo, pd):
    def _():
        if not layers_status["Bronze"] or not missing_table_selector:
            return mo.md("Selectionnez une table pour voir l'analyse des valeurs manquantes.")

        table_name = missing_table_selector.value
        df = bronze_db.read_query(f"SELECT * FROM {table_name}")
        n_rows = len(df)

        # Strategies d'imputation par table/colonne
        imputation_strategies = {
            "products": {
                "product_category_name": "fillna('unknown')",
                "product_name_lenght": "Mediane",
                "product_description_lenght": "Mediane",
                "product_photos_qty": "Mediane",
                "product_weight_g": "Mediane",
                "product_length_cm": "Mediane",
                "product_height_cm": "Mediane",
                "product_width_cm": "Mediane",
            },
            "order_reviews": {
                "review_comment_title": "fillna('')",
                "review_comment_message": "fillna('')",
            },
            "orders": {
                "order_approved_at": "Conserve NULL (coerce)",
                "order_delivered_carrier_date": "Conserve NULL (coerce)",
                "order_delivered_customer_date": "Conserve NULL (coerce)",
            },
        }

        table_strategies = imputation_strategies.get(table_name, {})

        # Analyse par colonne
        quality_rows = []
        for col in df.columns:
            n_missing = df[col].isnull().sum()
            n_present = n_rows - n_missing
            pct_complete = round(n_present / n_rows * 100, 1) if n_rows > 0 else 0
            strategy = table_strategies.get(col, "Aucune (colonne complete)" if n_missing == 0 else "Suppression lignes")
            quality_rows.append(
                {
                    "Colonne": col,
                    "Type": str(df[col].dtype),
                    "Presentes": n_present,
                    "Manquantes": n_missing,
                    "% complet": pct_complete,
                    "Strategie Silver": strategy,
                }
            )

        quality_df = pd.DataFrame(quality_rows)
        quality_sorted = quality_df.sort_values("% complet", ascending=True)

        # Graphique completude stacked
        fig_completude = go.Figure()
        fig_completude.add_trace(
            go.Bar(
                y=quality_sorted["Colonne"],
                x=quality_sorted["% complet"],
                orientation="h",
                name="Complet",
                marker_color="#00CC96",
                text=quality_sorted["% complet"].apply(lambda x: f"{x:.1f}%"),
                textposition="inside",
            )
        )
        fig_completude.add_trace(
            go.Bar(
                y=quality_sorted["Colonne"],
                x=(100 - quality_sorted["% complet"]),
                orientation="h",
                name="Manquant",
                marker_color="#EF553B",
            )
        )
        fig_completude.update_layout(
            barmode="stack",
            title=f"Completude des colonnes - {table_name} ({n_rows:,} lignes)",
            template="plotly_white",
            xaxis_title="Pourcentage",
            xaxis=dict(range=[0, 105]),
            height=max(350, len(df.columns) * 30),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )

        return mo.vstack(
            [
                mo.md(f"### Analyse detaillee : `{table_name}` ({n_rows:,} lignes)"),
                fig_completude,
                mo.md("### Strategies d'imputation appliquees en Silver"),
                mo.ui.table(quality_df, selection=None, page_size=20),
            ]
        )

    _()
    return


@app.cell
def _(bronze_db, go, layers_status, mo, pd):
    def _():
        if not layers_status["Bronze"]:
            return mo.md("Bronze layer non disponible")

        # Resume global des valeurs manquantes pour toutes les tables
        bronze_tables = bronze_db.get_tables()
        summary_rows = []

        for tbl in bronze_tables:
            df_tbl = bronze_db.read_query(f"SELECT * FROM {tbl} LIMIT 5000")
            total_cells = df_tbl.size
            missing_cells = df_tbl.isnull().sum().sum()
            missing_pct = (missing_cells / total_cells * 100) if total_cells > 0 else 0
            summary_rows.append(
                {
                    "Table": tbl,
                    "Lignes": len(df_tbl),
                    "Colonnes": len(df_tbl.columns),
                    "Cellules manquantes": missing_cells,
                    "pct": round(missing_pct, 2),
                }
            )

        summary_df = pd.DataFrame(summary_rows).sort_values("pct", ascending=True)

        fig_summary = go.Figure()
        fig_summary.add_trace(
            go.Bar(
                y=summary_df["Table"],
                x=summary_df["pct"],
                orientation="h",
                marker_color=["#EF553B" if p > 5 else "#FFA15A" if p > 0 else "#00CC96" for p in summary_df["pct"]],
                text=summary_df["pct"].apply(lambda x: f"{x:.2f}%"),
                textposition="outside",
            )
        )
        fig_summary.update_layout(
            title="Pourcentage de cellules manquantes par table (Bronze)",
            template="plotly_white",
            xaxis_title="% de cellules manquantes",
            height=max(350, len(bronze_tables) * 40),
        )

        summary_df["% manquant"] = summary_df["pct"].apply(lambda x: f"{x:.2f}%")
        display_df = summary_df.drop(columns=["pct"])

        return mo.vstack(
            [
                mo.md("### Resume global des valeurs manquantes (Bronze)"),
                fig_summary,
                mo.ui.table(display_df, selection=None),
            ]
        )

    _()
    return


@app.cell
def _(DatabaseManager, go, layers_status, mo, pd, settings):
    def _():
        if not layers_status["Bronze"]:
            return mo.md("Bronze layer non disponible")

        bronze_db_dup = DatabaseManager(settings.BRONZE_DB)

        # Si Silver existe, on compare
        silver_exists = settings.SILVER_DB.exists()
        silver_db_dup = DatabaseManager(settings.SILVER_DB) if silver_exists else None

        # Cles primaires pour TOUTES les tables
        key_columns_map = {
            "customers": ["customer_id"],
            "orders": ["order_id"],
            "order_items": ["order_id", "order_item_id"],
            "order_payments": ["order_id", "payment_sequential"],
            "order_reviews": ["review_id"],
            "products": ["product_id"],
            "sellers": ["seller_id"],
            "geolocation": ["geolocation_zip_code_prefix"],
            "product_category_translation": ["product_category_name"],
        }

        dedup_strategies = {
            "customers": "drop_duplicates(customer_id, keep='first')",
            "orders": "drop_duplicates(order_id, keep='first')",
            "order_items": "drop_duplicates([order_id, order_item_id], keep='first')",
            "order_payments": "drop_duplicates([order_id, payment_sequential], keep='first')",
            "order_reviews": "drop_duplicates(review_id, keep='first')",
            "products": "drop_duplicates(product_id, keep='first')",
            "sellers": "drop_duplicates(seller_id, keep='first')",
            "geolocation": "drop_duplicates(zip_code_prefix, keep='first')",
            "product_category_translation": "drop_duplicates(category_name, keep='first')",
        }

        dup_rows = []
        bronze_tables = bronze_db_dup.get_tables()
        silver_tables = silver_db_dup.get_tables() if silver_db_dup else []

        for tbl, keys in key_columns_map.items():
            if tbl not in bronze_tables:
                continue

            b_df = bronze_db_dup.read_query(f"SELECT * FROM {tbl}")
            b_total = len(b_df)

            if all(k in b_df.columns for k in keys):
                b_dups = b_df.duplicated(subset=keys, keep=False).sum()
            else:
                b_dups = 0

            b_pct = round(b_dups / b_total * 100, 2) if b_total > 0 else 0

            s_dups = 0
            s_total = 0
            if silver_db_dup and tbl in silver_tables:
                s_df = silver_db_dup.read_query(f"SELECT * FROM {tbl}")
                s_total = len(s_df)
                if all(k in s_df.columns for k in keys):
                    s_dups = s_df.duplicated(subset=keys, keep=False).sum()

            dup_rows.append(
                {
                    "Table": tbl,
                    "Cle primaire": ", ".join(keys),
                    "Bronze lignes": b_total,
                    "Bronze doublons": b_dups,
                    "Bronze %": f"{b_pct:.2f}%",
                    "Silver doublons": s_dups if silver_db_dup else "N/A",
                    "Strategie": dedup_strategies.get(tbl, ""),
                }
            )

        dup_df = pd.DataFrame(dup_rows)

        # Graphique comparatif Bronze vs Silver
        elements = [
            mo.md(
                "## 2. Analyse des doublons\n\n"
                "Detection des doublons sur les cles primaires de chaque table. "
                "La couche Silver applique `drop_duplicates(keep='first')` sur chaque table."
            ),
        ]

        if silver_db_dup:
            fig_dup = go.Figure()
            tables_with_dups = [r for r in dup_rows if r["Bronze doublons"] > 0 or (isinstance(r["Silver doublons"], int) and r["Silver doublons"] > 0)]

            if tables_with_dups:
                t_names = [r["Table"] for r in tables_with_dups]
                b_vals = [r["Bronze doublons"] for r in tables_with_dups]
                s_vals = [r["Silver doublons"] for r in tables_with_dups]

                fig_dup.add_trace(
                    go.Bar(name="Bronze (avant)", x=t_names, y=b_vals, marker_color="#EF553B")
                )
                fig_dup.add_trace(
                    go.Bar(name="Silver (apres)", x=t_names, y=s_vals, marker_color="#00CC96")
                )
                fig_dup.update_layout(
                    title="Doublons par table : Bronze vs Silver",
                    barmode="group",
                    template="plotly_white",
                    yaxis_title="Nombre de lignes en doublon",
                    height=450,
                )
                elements.append(fig_dup)
            else:
                elements.append(mo.md("Aucun doublon detecte dans les tables Bronze."))

        elements.append(mo.md("### Detail par table"))
        elements.append(mo.ui.table(dup_df, selection=None, page_size=15))

        return mo.vstack(elements)

    _()
    return


@app.cell
def _(bronze_db, layers_status, mo, px):
    if layers_status["Bronze"]:
        orders_df = bronze_db.read_query("SELECT order_status FROM orders")

        status_counts = orders_df["order_status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Nombre"]

        fig_status = px.bar(
            status_counts,
            x="Status",
            y="Nombre",
            title="Distribution des statuts de commandes (Bronze)",
            template="plotly_white",
            color="Nombre",
            color_continuous_scale="viridis",
        )

        status_viz = mo.vstack(
            [
                mo.md("### Distribution des statuts de commandes"),
                fig_status,
                mo.ui.table(status_counts),
            ]
        )
    else:
        status_viz = None

    status_viz
    return


@app.cell
def _(DatabaseManager, go, mo, np, pd, px, settings):
    def _():
        if not settings.BRONZE_DB.exists():
            return mo.md("Bronze layer non disponible pour l'analyse des outliers.")

        bronze_db_out = DatabaseManager(settings.BRONZE_DB)
        silver_exists = settings.SILVER_DB.exists()
        silver_db_out = DatabaseManager(settings.SILVER_DB) if silver_exists else None

        elements = [
            mo.md(
                "## 3. Donnees aberrantes (Outliers)\n\n"
                "Detection des valeurs extremes avec la methode IQR (Interquartile Range). "
                "Les valeurs en dehors de [Q1 - 1.5*IQR, Q3 + 1.5*IQR] sont considerees comme outliers."
            ),
        ]

        # --- Analyse order_items ---
        try:
            b_items = bronze_db_out.read_query(
                "SELECT price, freight_value FROM order_items WHERE price IS NOT NULL"
            )

            outlier_summary = []

            for col_name in ["price", "freight_value"]:
                data = b_items[col_name].dropna()
                q1 = data.quantile(0.25)
                q3 = data.quantile(0.75)
                iqr = q3 - q1
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
                n_outliers = ((data < lower) | (data > upper)).sum()
                pct = round(n_outliers / len(data) * 100, 2) if len(data) > 0 else 0

                outlier_summary.append(
                    {
                        "Table": "order_items",
                        "Colonne": col_name,
                        "Q1": round(q1, 2),
                        "Q3": round(q3, 2),
                        "IQR": round(iqr, 2),
                        "Borne inf": round(lower, 2),
                        "Borne sup": round(upper, 2),
                        "Outliers": n_outliers,
                        "% outliers": f"{pct:.2f}%",
                    }
                )

            # Box plot prix
            fig_price_box = px.box(
                b_items,
                y="price",
                title="Distribution des prix (order_items) - Bronze",
                template="plotly_white",
                points="outliers",
            )

            fig_freight_box = px.box(
                b_items,
                y="freight_value",
                title="Distribution du fret (order_items) - Bronze",
                template="plotly_white",
                points="outliers",
            )

            elements.append(mo.md("### order_items : Prix et Fret"))
            elements.append(fig_price_box)
            elements.append(fig_freight_box)
        except Exception:
            elements.append(mo.md("Table order_items non disponible."))

        # --- Analyse products ---
        try:
            b_products = bronze_db_out.read_query(
                "SELECT product_weight_g, product_length_cm, product_height_cm, product_width_cm "
                "FROM products"
            )

            for col_name in ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]:
                data = b_products[col_name].dropna()
                if len(data) == 0:
                    continue
                q1 = data.quantile(0.25)
                q3 = data.quantile(0.75)
                iqr = q3 - q1
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
                n_outliers = ((data < lower) | (data > upper)).sum()
                pct = round(n_outliers / len(data) * 100, 2)

                outlier_summary.append(
                    {
                        "Table": "products",
                        "Colonne": col_name,
                        "Q1": round(q1, 2),
                        "Q3": round(q3, 2),
                        "IQR": round(iqr, 2),
                        "Borne inf": round(max(0, lower), 2),
                        "Borne sup": round(upper, 2),
                        "Outliers": n_outliers,
                        "% outliers": f"{pct:.2f}%",
                    }
                )

            fig_weight = px.box(
                b_products,
                y="product_weight_g",
                title="Distribution du poids des produits (g) - Bronze",
                template="plotly_white",
                points="outliers",
            )

            elements.append(mo.md("### products : Dimensions physiques"))
            elements.append(fig_weight)
        except Exception:
            elements.append(mo.md("Table products non disponible."))

        # --- Analyse payments ---
        try:
            b_payments = bronze_db_out.read_query(
                "SELECT payment_value FROM order_payments WHERE payment_value IS NOT NULL"
            )
            data = b_payments["payment_value"].dropna()
            q1 = data.quantile(0.25)
            q3 = data.quantile(0.75)
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            n_outliers = ((data < lower) | (data > upper)).sum()
            pct = round(n_outliers / len(data) * 100, 2) if len(data) > 0 else 0

            outlier_summary.append(
                {
                    "Table": "order_payments",
                    "Colonne": "payment_value",
                    "Q1": round(q1, 2),
                    "Q3": round(q3, 2),
                    "IQR": round(iqr, 2),
                    "Borne inf": round(max(0, lower), 2),
                    "Borne sup": round(upper, 2),
                    "Outliers": n_outliers,
                    "% outliers": f"{pct:.2f}%",
                }
            )

            fig_pay = px.box(
                b_payments,
                y="payment_value",
                title="Distribution des montants de paiement (R$) - Bronze",
                template="plotly_white",
                points="outliers",
            )
            elements.append(mo.md("### order_payments : Montants"))
            elements.append(fig_pay)
        except Exception:
            elements.append(mo.md("Table order_payments non disponible."))

        # --- Geolocation : scatter Bronze vs Silver ---
        try:
            b_geo = bronze_db_out.read_query(
                "SELECT geolocation_lat, geolocation_lng FROM geolocation"
            )
            fig_geo_bronze = px.scatter(
                b_geo.sample(min(5000, len(b_geo)), random_state=42),
                x="geolocation_lng",
                y="geolocation_lat",
                title="Coordonnees geolocalisation - Bronze (echantillon)",
                template="plotly_white",
                opacity=0.3,
                color_discrete_sequence=["#EF553B"],
            )
            fig_geo_bronze.add_shape(
                type="rect",
                x0=-75, y0=-35, x1=-30, y1=5,
                line=dict(color="#00CC96", width=2, dash="dash"),
            )
            fig_geo_bronze.update_layout(
                xaxis_title="Longitude",
                yaxis_title="Latitude",
                height=500,
                annotations=[
                    dict(x=-52, y=6, text="Limites Bresil", showarrow=False, font=dict(color="#00CC96"))
                ],
            )

            elements.append(mo.md(
                "### geolocation : Coordonnees\n\n"
                "Le rectangle vert en pointilles delimite les coordonnees valides du Bresil "
                "(-35 < lat < 5, -75 < lng < -30). Les points hors de cette zone sont filtres en Silver."
            ))
            elements.append(fig_geo_bronze)

            if silver_db_out:
                s_geo = silver_db_out.read_query(
                    "SELECT geolocation_lat, geolocation_lng FROM geolocation"
                )
                fig_geo_silver = px.scatter(
                    s_geo.sample(min(5000, len(s_geo)), random_state=42),
                    x="geolocation_lng",
                    y="geolocation_lat",
                    title="Coordonnees geolocalisation - Silver (apres filtrage)",
                    template="plotly_white",
                    opacity=0.3,
                    color_discrete_sequence=["#00CC96"],
                )
                fig_geo_silver.update_layout(
                    xaxis_title="Longitude",
                    yaxis_title="Latitude",
                    height=500,
                )
                elements.append(fig_geo_silver)

                elements.append(mo.md(
                    f"**Bronze** : {len(b_geo):,} points | "
                    f"**Silver** : {len(s_geo):,} points | "
                    f"**Filtres** : {len(b_geo) - len(s_geo):,} points hors Bresil"
                ))
        except Exception:
            elements.append(mo.md("Table geolocation non disponible."))

        # --- Tableau recapitulatif outliers ---
        if outlier_summary:
            outlier_df = pd.DataFrame(outlier_summary)
            elements.append(mo.md("### Recapitulatif des outliers (methode IQR)"))
            elements.append(mo.ui.table(outlier_df, selection=None, page_size=20))

        # --- Tableau des regles Pandera ---
        pandera_rules = [
            {"Table": "order_items", "Colonne": "price", "Regle Bronze": ">= 0", "Regle Silver": ">= 0", "Description": "Pas de prix negatifs"},
            {"Table": "order_items", "Colonne": "freight_value", "Regle Bronze": ">= 0", "Regle Silver": ">= 0", "Description": "Pas de fret negatif"},
            {"Table": "order_reviews", "Colonne": "review_score", "Regle Bronze": "1 a 5 (in_range)", "Regle Silver": "isin([1,2,3,4,5])", "Description": "Score entre 1 et 5"},
            {"Table": "geolocation", "Colonne": "geolocation_lat", "Regle Bronze": "-90 a 90", "Regle Silver": "Filtre -35 a 5 (Bresil)", "Description": "Latitude valide"},
            {"Table": "geolocation", "Colonne": "geolocation_lng", "Regle Bronze": "-180 a 180", "Regle Silver": "Filtre -75 a -30 (Bresil)", "Description": "Longitude valide"},
            {"Table": "customers", "Colonne": "customer_state", "Regle Bronze": "2 caracteres", "Regle Silver": "2 caracteres + UPPER", "Description": "Code etat bresilien"},
            {"Table": "order_payments", "Colonne": "payment_value", "Regle Bronze": ">= 0", "Regle Silver": ">= 0", "Description": "Pas de montant negatif"},
            {"Table": "order_payments", "Colonne": "payment_installments", "Regle Bronze": ">= 0", "Regle Silver": "> 0", "Description": "Au moins 1 mensualite"},
            {"Table": "products", "Colonne": "product_weight_g", "Regle Bronze": ">= 0 (nullable)", "Regle Silver": "> 0 (impute median)", "Description": "Poids positif"},
            {"Table": "products", "Colonne": "product_volume_cm3", "Regle Bronze": "N/A", "Regle Silver": "> 0 (calcule)", "Description": "Volume = L x H x W"},
            {"Table": "orders", "Colonne": "purchase_year", "Regle Bronze": "N/A", "Regle Silver": "2016-2020", "Description": "Annee dans la plage attendue"},
            {"Table": "order_reviews", "Colonne": "review_sentiment", "Regle Bronze": "N/A", "Regle Silver": "isin(neg, neutral, pos)", "Description": "Sentiment calcule"},
        ]
        pandera_df = pd.DataFrame(pandera_rules)
        elements.append(mo.md("### Regles de validation Pandera (Bronze vs Silver)"))
        elements.append(mo.ui.table(pandera_df, selection=None, page_size=15))

        return mo.vstack(elements)

    _()
    return


@app.cell
def _(layers_status, mo, px, silver_db):
    if layers_status["Silver"]:
        delivery_query = """
        SELECT
            days_to_delivery,
            delivery_delay_days,
            is_delayed,
            order_status
        FROM orders
        WHERE days_to_delivery IS NOT NULL
        LIMIT 10000
        """

        delivery_df = silver_db.read_query(delivery_query)

        fig_delivery = px.histogram(
            delivery_df,
            x="days_to_delivery",
            title="Distribution des delais de livraison (jours)",
            nbins=50,
            template="plotly_white",
            marginal="box",
        )

        delay_stats = delivery_df["is_delayed"].value_counts().reset_index()
        delay_stats.columns = ["Retard", "Nombre"]
        delay_stats["Retard"] = delay_stats["Retard"].map({0: "A temps", 1: "En retard"})

        fig_delays = px.pie(
            delay_stats, values="Nombre", names="Retard",
            title="Proportion de livraisons en retard",
            template="plotly_white",
            color="Retard",
            color_discrete_map={"A temps": "#00CC96", "En retard": "#EF553B"},
            hole=0.4,
        )

        silver_quality = mo.vstack(
            [
                mo.md("## Qualite des donnees - Silver Layer\n\n### Analyse des livraisons"),
                fig_delivery,
                fig_delays,
            ]
        )
    else:
        silver_quality = mo.md("Silver layer non disponible")

    silver_quality
    return


@app.cell
def _(DatabaseManager, go, mo, pd, settings):
    def _():
        bronze_exists = settings.BRONZE_DB.exists()
        silver_exists = settings.SILVER_DB.exists()

        if not bronze_exists:
            return mo.md("## 4. Integrite referentielle\n\nBronze layer non disponible.")

        bronze_db_ri = DatabaseManager(settings.BRONZE_DB)
        silver_db_ri = DatabaseManager(settings.SILVER_DB) if silver_exists else None

        # Relations a verifier
        relations = [
            {
                "relation": "orders.customer_id -> customers.customer_id",
                "child_table": "orders",
                "child_col": "customer_id",
                "parent_table": "customers",
                "parent_col": "customer_id",
            },
            {
                "relation": "order_items.order_id -> orders.order_id",
                "child_table": "order_items",
                "child_col": "order_id",
                "parent_table": "orders",
                "parent_col": "order_id",
            },
            {
                "relation": "order_items.product_id -> products.product_id",
                "child_table": "order_items",
                "child_col": "product_id",
                "parent_table": "products",
                "parent_col": "product_id",
            },
            {
                "relation": "order_items.seller_id -> sellers.seller_id",
                "child_table": "order_items",
                "child_col": "seller_id",
                "parent_table": "sellers",
                "parent_col": "seller_id",
            },
            {
                "relation": "order_payments.order_id -> orders.order_id",
                "child_table": "order_payments",
                "child_col": "order_id",
                "parent_table": "orders",
                "parent_col": "order_id",
            },
            {
                "relation": "order_reviews.order_id -> orders.order_id",
                "child_table": "order_reviews",
                "child_col": "order_id",
                "parent_table": "orders",
                "parent_col": "order_id",
            },
        ]

        ri_rows = []
        bronze_tables = bronze_db_ri.get_tables()
        silver_tables = silver_db_ri.get_tables() if silver_db_ri else []

        for rel in relations:
            ct = rel["child_table"]
            pt = rel["parent_table"]
            cc = rel["child_col"]
            pc = rel["parent_col"]

            # Bronze
            b_orphans = 0
            b_total = 0
            if ct in bronze_tables and pt in bronze_tables:
                child_ids = bronze_db_ri.read_query(f"SELECT DISTINCT {cc} FROM {ct}")[cc]
                parent_ids = bronze_db_ri.read_query(f"SELECT DISTINCT {pc} FROM {pt}")[pc]
                b_total = len(child_ids)
                b_orphans = len(set(child_ids) - set(parent_ids))

            # Silver
            s_orphans = 0
            s_total = 0
            if silver_db_ri and ct in silver_tables and pt in silver_tables:
                child_ids_s = silver_db_ri.read_query(f"SELECT DISTINCT {cc} FROM {ct}")[cc]
                parent_ids_s = silver_db_ri.read_query(f"SELECT DISTINCT {pc} FROM {pt}")[pc]
                s_total = len(child_ids_s)
                s_orphans = len(set(child_ids_s) - set(parent_ids_s))

            ri_rows.append(
                {
                    "Relation": rel["relation"],
                    "Bronze refs": b_total,
                    "Bronze orphelins": b_orphans,
                    "Bronze %": f"{(b_orphans / b_total * 100):.2f}%" if b_total > 0 else "0%",
                    "Silver orphelins": s_orphans if silver_db_ri else "N/A",
                    "Silver %": f"{(s_orphans / s_total * 100):.2f}%" if s_total > 0 and silver_db_ri else "N/A",
                }
            )

        ri_df = pd.DataFrame(ri_rows)

        elements = [
            mo.md(
                "## 4. Integrite referentielle\n\n"
                "Verification que chaque cle etrangere dans une table enfant reference "
                "bien un enregistrement existant dans la table parent. "
                "Les **orphelins** sont des references cassees."
            ),
        ]

        # Graphique comparatif
        if silver_db_ri:
            fig_ri = go.Figure()
            fig_ri.add_trace(
                go.Bar(
                    name="Bronze (orphelins)",
                    x=[r["Relation"].split(" -> ")[0] for r in ri_rows],
                    y=[r["Bronze orphelins"] for r in ri_rows],
                    marker_color="#EF553B",
                )
            )
            fig_ri.add_trace(
                go.Bar(
                    name="Silver (orphelins)",
                    x=[r["Relation"].split(" -> ")[0] for r in ri_rows],
                    y=[r["Silver orphelins"] for r in ri_rows],
                    marker_color="#00CC96",
                )
            )
            fig_ri.update_layout(
                title="References orphelines par relation : Bronze vs Silver",
                barmode="group",
                template="plotly_white",
                yaxis_title="Nombre d'orphelins",
                xaxis_tickangle=-30,
                height=450,
            )
            elements.append(fig_ri)

        elements.append(mo.md("### Detail par relation"))
        elements.append(mo.ui.table(ri_df, selection=None))

        return mo.vstack(elements)

    _()
    return


@app.cell
def _(DatabaseManager, go, mo, np, pd, settings):
    def _():
        bronze_exists = settings.BRONZE_DB.exists()
        silver_exists = settings.SILVER_DB.exists()

        if not bronze_exists:
            return mo.md("## 5. Score de qualite global\n\nBronze layer non disponible.")

        bronze_db_sc = DatabaseManager(settings.BRONZE_DB)
        silver_db_sc = DatabaseManager(settings.SILVER_DB) if silver_exists else None

        key_columns_map = {
            "customers": ["customer_id"],
            "orders": ["order_id"],
            "order_items": ["order_id", "order_item_id"],
            "order_payments": ["order_id", "payment_sequential"],
            "order_reviews": ["review_id"],
            "products": ["product_id"],
            "sellers": ["seller_id"],
        }

        score_rows = []
        bronze_tables = bronze_db_sc.get_tables()
        silver_tables = silver_db_sc.get_tables() if silver_db_sc else []

        for tbl, keys in key_columns_map.items():
            if tbl not in bronze_tables:
                continue

            # Bronze scores
            b_df = bronze_db_sc.read_query(f"SELECT * FROM {tbl}")
            b_total = len(b_df)

            # Completude (% non-null)
            b_completude = round((1 - b_df.isnull().sum().sum() / b_df.size) * 100, 1) if b_df.size > 0 else 0

            # Unicite (% sans doublons)
            if all(k in b_df.columns for k in keys):
                b_dups = b_df.duplicated(subset=keys, keep=False).sum()
                b_unicite = round((1 - b_dups / b_total) * 100, 1) if b_total > 0 else 100
            else:
                b_unicite = 100.0

            # Score global Bronze
            b_score = round((b_completude + b_unicite) / 2, 1)

            # Silver scores
            s_completude = 0
            s_unicite = 0
            s_score = 0
            if silver_db_sc and tbl in silver_tables:
                s_df = silver_db_sc.read_query(f"SELECT * FROM {tbl}")
                s_total = len(s_df)

                s_completude = round((1 - s_df.isnull().sum().sum() / s_df.size) * 100, 1) if s_df.size > 0 else 0

                if all(k in s_df.columns for k in keys):
                    s_dups = s_df.duplicated(subset=keys, keep=False).sum()
                    s_unicite = round((1 - s_dups / s_total) * 100, 1) if s_total > 0 else 100
                else:
                    s_unicite = 100.0

                s_score = round((s_completude + s_unicite) / 2, 1)

            score_rows.append(
                {
                    "Table": tbl,
                    "B. Completude": f"{b_completude}%",
                    "B. Unicite": f"{b_unicite}%",
                    "B. Score": f"{b_score}%",
                    "S. Completude": f"{s_completude}%" if silver_db_sc else "N/A",
                    "S. Unicite": f"{s_unicite}%" if silver_db_sc else "N/A",
                    "S. Score": f"{s_score}%" if silver_db_sc else "N/A",
                    "_b_score": b_score,
                    "_s_score": s_score,
                }
            )

        score_df = pd.DataFrame(score_rows)

        # Graphique des scores
        fig_scores = go.Figure()
        fig_scores.add_trace(
            go.Bar(
                name="Bronze",
                x=score_df["Table"],
                y=score_df["_b_score"],
                marker_color="#EF553B",
                text=score_df["B. Score"],
                textposition="outside",
            )
        )
        if silver_db_sc:
            fig_scores.add_trace(
                go.Bar(
                    name="Silver",
                    x=score_df["Table"],
                    y=score_df["_s_score"],
                    marker_color="#00CC96",
                    text=score_df["S. Score"],
                    textposition="outside",
                )
            )
        fig_scores.update_layout(
            title="Score de qualite global par table (Completude + Unicite)",
            barmode="group",
            template="plotly_white",
            yaxis_title="Score (%)",
            yaxis=dict(range=[0, 110]),
            height=450,
        )

        display_df = score_df.drop(columns=["_b_score", "_s_score"])

        return mo.vstack(
            [
                mo.md(
                    "## 5. Score de qualite global\n\n"
                    "Score composite base sur la **completude** (% de cellules non-null) "
                    "et l'**unicite** (% sans doublons sur la cle primaire). "
                    "Score = (Completude + Unicite) / 2."
                ),
                fig_scores,
                mo.md("### Detail par table"),
                mo.ui.table(display_df, selection=None, page_size=15),
            ]
        )

    _()
    return


@app.cell
def _(gold_db, layers_status, mo, pd):
    if layers_status["Gold"]:
        gold_stats = []

        dimensions = ["dim_customers", "dim_products", "dim_sellers", "dim_time", "dim_geography"]
        facts = ["fact_orders", "fact_order_items"]

        for dim in dimensions:
            if dim in gold_db.get_tables():
                count = gold_db.get_table_count(dim)
                gold_stats.append({"Type": "Dimension", "Table": dim, "Lignes": f"{count:,}"})

        for fact in facts:
            if fact in gold_db.get_tables():
                count = gold_db.get_table_count(fact)
                gold_stats.append({"Type": "Fait", "Table": fact, "Lignes": f"{count:,}"})

        gold_stats_df = pd.DataFrame(gold_stats)

        gold_quality = mo.md(f"""
        ## Modele dimensionnel - Gold Layer

        {mo.ui.table(gold_stats_df)}
        """)
    else:
        gold_quality = mo.md("Gold layer non disponible")

    gold_quality
    return


@app.cell
def _(mo):
    conclusion = mo.md("""
    ## Bilan de l'analyse de qualite

    ### Analyses realisees

    1. **Valeurs manquantes** : Analyse detaillee par colonne avec strategies d'imputation
       documentees (mediane pour numeriques, valeurs par defaut pour texte)
    2. **Doublons** : Detection sur les 9 tables Bronze avec comparaison Bronze vs Silver
       (strategie : `drop_duplicates(keep='first')` sur les cles primaires)
    3. **Donnees aberrantes** : Detection par methode IQR sur prix, fret, poids, montants
       + filtrage des coordonnees hors Bresil + regles Pandera documentees
    4. **Integrite referentielle** : Verification des 6 relations cle etrangere principales
       entre les tables, avec comparaison Bronze vs Silver

    ### Resultats cles

    - La couche **Silver** ameliore systematiquement la qualite : deduplication, imputation,
      filtrage des outliers et standardisation des formats
    - Les regles **Pandera** deviennent plus strictes entre Bronze et Silver
      (ex: `>= 0` en Bronze vs `> 0` en Silver pour les dimensions produits)
    - L'integrite referentielle est preservee a travers les couches

    ---

    Suite : **Notebook 03 - Analyses Business**
    """)
    conclusion
    return


if __name__ == "__main__":
    app.run()
