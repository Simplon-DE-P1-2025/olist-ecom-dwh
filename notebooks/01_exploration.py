"""Notebook Marimo d'exploration initiale des données Olist."""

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
    import plotly.figure_factory as ff
    import sys
    from pathlib import Path

    # Configuration du path
    project_root = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
    sys.path.insert(0, str(project_root))
    sys.path.insert(0, str(project_root / "src"))

    from olist_dwh.utils.database import DatabaseManager
    from config.settings import settings

    intro = mo.md(
        """
        # Olist E-commerce - Exploration des donnees

        Ce notebook explore les donnees brutes du dataset e-commerce bresilien Olist
        a travers les differentes couches du Data Warehouse (Bronze, Silver, Gold).

        **Objectif** : Comprendre la structure, la qualite et les distributions des donnees
        avant et apres les transformations ETL.
        """
    )
    intro
    return DatabaseManager, go, mo, np, pd, px, settings


@app.cell
def _(mo):
    # Selection de la couche a explorer
    layer_select = mo.ui.dropdown(
        options=["bronze", "silver", "gold"],
        value="bronze",
        label="Selectionner la couche de donnees:",
    )

    layer_display = mo.md(f"""
    ## Configuration

    {layer_select}
    """)
    layer_display
    return (layer_select,)


@app.cell
def _(DatabaseManager, layer_select, mo, settings):
    # Connexion a la base de donnees selectionnee
    db_path = {
        "bronze": settings.BRONZE_DB,
        "silver": settings.SILVER_DB,
        "gold": settings.GOLD_DB,
    }[layer_select.value]

    db = DatabaseManager(db_path)

    # Verifier si la base existe
    db_exists = db_path.exists()

    status_msg = (
        f"✅ Base {layer_select.value.upper()} trouvee: {db_path}"
        if db_exists
        else f"⚠️ Base {layer_select.value.upper()} introuvable: {db_path}"
    )

    status_display = mo.md(status_msg)
    status_display
    return db, db_exists


@app.cell
def _(db, db_exists, layer_select, mo, pd):
    if not db_exists:
        warning_msg = mo.md(
            f"""
            **Warning**: La base de donnees {layer_select.value.upper()} n'existe pas encore.

            Veuillez executer le pipeline ETL avec:
            ```bash
            python main.py --{layer_select.value}
            ```
            """
        )
    else:
        # Lister les tables disponibles
        tables = db.get_tables()

        table_stats = []
        for table in tables:
            count = db.get_table_count(table)
            table_stats.append({"Table": table, "Nombre de lignes": f"{count:,}"})

        stats_df = pd.DataFrame(table_stats)

        warning_msg = mo.md(
            f"""
            ## Tables disponibles dans {layer_select.value.upper()}

            {mo.ui.table(stats_df)}
            """
        )

    warning_msg
    return (tables,)


@app.cell
def _(db_exists, mo, tables):
    if db_exists and tables:
        table_selector = mo.ui.dropdown(
            options=tables, value=tables[0], label="Selectionner une table a explorer:"
        )

        selector_display = mo.md(f"""
        ## Exploration detaillee

        {table_selector}
        """)
    else:
        table_selector = None
        selector_display = None

    selector_display
    return (table_selector,)


@app.cell
def _(db, db_exists, mo, pd, table_selector):
    if db_exists and table_selector:
        # Charger les donnees de la table selectionnee
        sample_size = 5000
        query = f"SELECT * FROM {table_selector.value} LIMIT {sample_size}"
        df_sample = db.read_query(query)

        # Statistiques de base
        total_count = db.get_table_count(table_selector.value)

        info_md = mo.md(
            f"""
            ### Table: `{table_selector.value}`

            - **Total de lignes**: {total_count:,}
            - **Colonnes**: {len(df_sample.columns)}
            - **Echantillon affiche**: {len(df_sample):,} lignes
            """
        )

        # Afficher l'echantillon
        table_display = mo.ui.table(df_sample, selection=None, page_size=10)

        # Informations sur les colonnes
        col_info = pd.DataFrame(
            {
                "Colonne": df_sample.columns,
                "Type": df_sample.dtypes.astype(str),
                "Valeurs uniques": [df_sample[c].nunique() for c in df_sample.columns],
                "Valeurs manquantes": df_sample.isnull().sum(),
                "% manquant": (df_sample.isnull().sum() / len(df_sample) * 100).round(2),
            }
        )

        col_info_display = mo.ui.table(col_info, selection=None)

        display_content = mo.vstack(
            [
                info_md,
                mo.md("#### Apercu des donnees"),
                table_display,
                mo.md("#### Informations sur les colonnes"),
                col_info_display,
            ]
        )
    else:
        display_content = None

    display_content
    return (df_sample,)


@app.cell
def _(db, db_exists, df_sample, go, mo, pd, px, table_selector):
    def _():
        if db_exists and table_selector and len(df_sample) > 0:
            n_rows = len(df_sample)

            # --- Valeurs manquantes pour TOUTES les colonnes ---
            missing_counts = df_sample.isnull().sum()
            missing_pct = (missing_counts / n_rows * 100).round(2)
            complete_pct = (100 - missing_pct).round(2)

            quality_df = pd.DataFrame(
                {
                    "Colonne": df_sample.columns,
                    "Type": df_sample.dtypes.astype(str).values,
                    "Valeurs presentes": (n_rows - missing_counts).values,
                    "Valeurs manquantes": missing_counts.values,
                    "% complet": complete_pct.values,
                    "Valeurs uniques": [df_sample[c].nunique() for c in df_sample.columns],
                }
            )

            # Graphique : completude de CHAQUE colonne (vert = complet, rouge = manquant)
            quality_sorted = quality_df.sort_values("% complet", ascending=True)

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
                title=f"Completude des colonnes - {table_selector.value} ({n_rows} lignes)",
                template="plotly_white",
                xaxis_title="Pourcentage",
                xaxis=dict(range=[0, 105]),
                height=max(350, len(df_sample.columns) * 30),
                legend=dict(orientation="h", yanchor="bottom", y=1.02),
            )

            # --- Analyse des doublons sur la table entiere ---
            total_count = db.get_table_count(table_selector.value)
            full_df = db.read_query(f"SELECT * FROM {table_selector.value}")
            n_duplicates_full = full_df.duplicated().sum()
            dup_pct = (n_duplicates_full / len(full_df) * 100) if len(full_df) > 0 else 0

            # Doublons par colonne (nb de valeurs non-uniques)
            dup_per_col = []
            for col in df_sample.columns:
                n_unique = df_sample[col].nunique()
                n_non_null = df_sample[col].notna().sum()
                dup_count = n_non_null - n_unique if n_non_null > n_unique else 0
                dup_per_col.append(
                    {
                        "Colonne": col,
                        "Valeurs uniques": n_unique,
                        "Doublons (non-uniques)": dup_count,
                        "Taux unicite (%)": round(n_unique / n_non_null * 100, 1) if n_non_null > 0 else 0,
                    }
                )

            dup_col_df = pd.DataFrame(dup_per_col).sort_values("Taux unicite (%)", ascending=True)

            fig_unicite = px.bar(
                dup_col_df,
                x="Taux unicite (%)",
                y="Colonne",
                orientation="h",
                title=f"Taux d'unicite par colonne - {table_selector.value}",
                template="plotly_white",
                color="Taux unicite (%)",
                color_continuous_scale="RdYlGn",
                text="Valeurs uniques",
            )
            fig_unicite.update_traces(textposition="outside")
            fig_unicite.update_layout(
                height=max(350, len(df_sample.columns) * 30),
                xaxis=dict(range=[0, 110]),
            )

            missing_viz = mo.vstack(
                [
                    mo.md(
                        f"## Profil qualite des donnees - `{table_selector.value}`\n\n"
                        f"**Lignes totales** : {total_count:,} | "
                        f"**Doublons exacts (lignes entieres)** : {n_duplicates_full:,} ({dup_pct:.2f}%)"
                    ),
                    mo.md("### Completude par colonne"),
                    fig_completude,
                    mo.ui.table(quality_df, selection=None, page_size=20),
                    mo.md("### Unicite par colonne"),
                    fig_unicite,
                ]
            )
        else:
            missing_viz = None
        return missing_viz


    _()
    return


@app.cell
def _(db_exists, df_sample, mo, table_selector):
    if db_exists and table_selector:
        all_cols = df_sample.columns.tolist()
        numeric_cols = df_sample.select_dtypes(include=["int64", "float64"]).columns.tolist()

        # Construire la liste avec indication du type
        col_options = {}
        for c in all_cols:
            if c in numeric_cols:
                col_options[f"{c}  (numerique)"] = c
            else:
                col_options[f"{c}  (texte)"] = c

        first_key = list(col_options.keys())[0] if col_options else None
        col_viz = mo.ui.dropdown(
            options=col_options,
            value=first_key,
            label="Colonne a visualiser:",
        )

        col_display = mo.md(f"""
        ## Visualisation par colonne

        Selectionnez n'importe quelle colonne. La visualisation s'adapte automatiquement
        selon le type (numerique ou texte).

        {col_viz}
        """)
    else:
        col_viz = None
        numeric_cols = []
        col_display = None

    col_display
    return col_viz, numeric_cols


@app.cell
def _(col_viz, df_sample, mo, px):
    if col_viz and col_viz.value:
        col_name = col_viz.value
        col_dtype = df_sample[col_name].dtype
        n_unique = df_sample[col_name].nunique()
        n_missing = df_sample[col_name].isnull().sum()

        header = mo.md(
            f"### `{col_name}` — type: `{col_dtype}` | "
            f"uniques: {n_unique:,} | manquants: {n_missing:,}"
        )

        if col_dtype in ("int64", "float64"):
            # --- Visualisation numerique ---
            stats_desc = df_sample[col_name].describe()

            fig_hist = px.histogram(
                df_sample,
                x=col_name,
                title=f"Distribution de {col_name}",
                template="plotly_white",
                nbins=50,
                marginal="box",
                color_discrete_sequence=["#636EFA"],
            )

            fig_box = px.box(
                df_sample,
                y=col_name,
                title=f"Box plot de {col_name}",
                template="plotly_white",
                points="outliers",
            )

            fig_violin = px.violin(
                df_sample,
                y=col_name,
                title=f"Violin plot de {col_name}",
                template="plotly_white",
                box=True,
                points="outliers",
            )

            viz_display = mo.vstack(
                [
                    header,
                    mo.ui.table(stats_desc.to_frame().reset_index()),
                    fig_hist,
                    fig_box,
                    fig_violin,
                ]
            )
        else:
            # --- Visualisation categorielle ---
            value_counts = df_sample[col_name].value_counts().head(20).reset_index()
            value_counts.columns = ["Valeur", "Nombre"]

            fig_cat_bar = px.bar(
                value_counts,
                x="Valeur",
                y="Nombre",
                title=f"Top {min(20, n_unique)} valeurs de {col_name}",
                template="plotly_white",
                color="Nombre",
                color_continuous_scale="viridis",
            )
            fig_cat_bar.update_layout(xaxis_tickangle=-45)

            elements = [header, fig_cat_bar]

            if n_unique <= 10:
                fig_cat_pie = px.pie(
                    value_counts,
                    values="Nombre",
                    names="Valeur",
                    title=f"Repartition de {col_name}",
                    template="plotly_white",
                )
                elements.append(fig_cat_pie)

            viz_display = mo.vstack(elements)
    else:
        viz_display = None

    viz_display
    return


@app.cell
def _(db_exists, df_sample, go, mo, np, numeric_cols, table_selector):
    if db_exists and table_selector and numeric_cols and len(numeric_cols) >= 2:
        corr_matrix = df_sample[numeric_cols].corr()

        mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
        corr_display = corr_matrix.copy()
        corr_display = corr_display.where(~mask)

        fig_corr = go.Figure(
            data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                colorscale="RdBu_r",
                zmin=-1,
                zmax=1,
                text=corr_matrix.values.round(2),
                texttemplate="%{text}",
                textfont={"size": 10},
                hoverongaps=False,
            )
        )

        fig_corr.update_layout(
            title=f"Matrice de correlation - {table_selector.value}",
            template="plotly_white",
            height=max(400, len(numeric_cols) * 50),
            width=max(500, len(numeric_cols) * 60),
        )

        corr_viz = mo.vstack(
            [
                mo.md("## Matrice de correlation"),
                mo.md(
                    "Correlations entre les colonnes numeriques. "
                    "Les valeurs proches de **+1** (rouge) indiquent une correlation positive forte, "
                    "les valeurs proches de **-1** (bleu) une correlation negative forte."
                ),
                fig_corr,
            ]
        )
    else:
        corr_viz = mo.md("## Matrice de correlation\n\nPas assez de colonnes numeriques (min 2) pour calculer les correlations.")

    corr_viz
    return


@app.cell
def _(DatabaseManager, mo, pd, settings):
    def _():
        bronze_exists = settings.BRONZE_DB.exists()
        silver_exists = settings.SILVER_DB.exists()

        if bronze_exists and silver_exists:
            bronze_db_cmp = DatabaseManager(settings.BRONZE_DB)
            silver_db_cmp = DatabaseManager(settings.SILVER_DB)

            bronze_tables_cmp = bronze_db_cmp.get_tables()
            silver_tables_cmp = silver_db_cmp.get_tables()

            # Comparaison du nombre de lignes
            comparison_data = []
            common_tables = set(bronze_tables_cmp) & set(silver_tables_cmp)

            for table in sorted(common_tables):
                b_count = bronze_db_cmp.get_table_count(table)
                s_count = silver_db_cmp.get_table_count(table)
                diff = s_count - b_count
                pct_change = ((s_count - b_count) / b_count * 100) if b_count > 0 else 0
                comparison_data.append(
                    {
                        "Table": table,
                        "Bronze (lignes)": f"{b_count:,}",
                        "Silver (lignes)": f"{s_count:,}",
                        "Difference": f"{diff:+,}",
                        "% variation": f"{pct_change:+.2f}%",
                    }
                )

            comparison_df = pd.DataFrame(comparison_data)

            cmp_header = mo.vstack(
                [
                    mo.md(
                        """
                        ## Comparaison Bronze vs Silver (Avant / Apres transformations)

                        Cette section compare les donnees **brutes** (Bronze) avec les donnees
                        **nettoyees et enrichies** (Silver) pour visualiser l'impact des transformations ETL.

                        ### Volume de donnees par table
                        """
                    ),
                    mo.ui.table(comparison_df, selection=None),
                ]
            )
        else:
            bronze_db_cmp = None
            silver_db_cmp = None
            common_tables = set()
            cmp_header = mo.md(
                "## Comparaison Bronze vs Silver\n\n"
                "Les deux couches Bronze et Silver doivent etre disponibles pour cette comparaison.\n"
                "Executez `python main.py --full` pour generer les donnees."
            )
        return cmp_header


    _()
    return


@app.cell
def _(DatabaseManager, go, mo, pd, settings):
    def _():
        if not (settings.BRONZE_DB.exists() and settings.SILVER_DB.exists()):
            return None
        bronze_db = DatabaseManager(settings.BRONZE_DB)
        silver_db = DatabaseManager(settings.SILVER_DB)
        common = set(bronze_db.get_tables()) & set(silver_db.get_tables())

        missing_comparison = []
        for tbl in sorted(common):
            b = bronze_db.read_query(f"SELECT * FROM {tbl} LIMIT 5000")
            s = silver_db.read_query(f"SELECT * FROM {tbl} LIMIT 5000")

            b_missing_total = b.isnull().sum().sum()
            s_missing_total = s.isnull().sum().sum()
            b_missing_pct = (b_missing_total / b.size * 100) if b.size > 0 else 0
            s_missing_pct = (s_missing_total / s.size * 100) if s.size > 0 else 0

            missing_comparison.append(
                {
                    "Table": tbl,
                    "Bronze_missing": b_missing_total,
                    "Silver_missing": s_missing_total,
                    "Bronze_pct": round(b_missing_pct, 2),
                    "Silver_pct": round(s_missing_pct, 2),
                }
            )

        missing_cmp_df = pd.DataFrame(missing_comparison)

        fig_missing_cmp = go.Figure()
        fig_missing_cmp.add_trace(
            go.Bar(
                name="Bronze (avant)",
                x=missing_cmp_df["Table"],
                y=missing_cmp_df["Bronze_pct"],
                marker_color="#EF553B",
                text=missing_cmp_df["Bronze_pct"].apply(lambda x: f"{x:.1f}%"),
                textposition="outside",
            )
        )
        fig_missing_cmp.add_trace(
            go.Bar(
                name="Silver (apres)",
                x=missing_cmp_df["Table"],
                y=missing_cmp_df["Silver_pct"],
                marker_color="#00CC96",
                text=missing_cmp_df["Silver_pct"].apply(lambda x: f"{x:.1f}%"),
                textposition="outside",
            )
        )
        fig_missing_cmp.update_layout(
            title="Pourcentage de valeurs manquantes : Bronze vs Silver",
            barmode="group",
            template="plotly_white",
            xaxis_tickangle=-45,
            yaxis_title="% de cellules manquantes",
            height=500,
        )

        return mo.vstack(
            [
                mo.md(
                    "### Valeurs manquantes : Avant vs Apres\n\n"
                    "Comparaison du pourcentage de cellules vides entre les couches Bronze et Silver. "
                    "Les transformations Silver imputent ou suppriment les valeurs manquantes."
                ),
                fig_missing_cmp,
            ]
        )

    _()
    return


@app.cell
def _(DatabaseManager, go, mo, pd, settings):
    def _():
        if not (settings.BRONZE_DB.exists() and settings.SILVER_DB.exists()):
            return None
        bronze_db = DatabaseManager(settings.BRONZE_DB)
        silver_db = DatabaseManager(settings.SILVER_DB)
        common = set(bronze_db.get_tables()) & set(silver_db.get_tables())

        key_columns_map = {
            "customers": ["customer_id"],
            "orders": ["order_id"],
            "products": ["product_id"],
            "sellers": ["seller_id"],
            "order_items": ["order_id", "order_item_id"],
            "order_payments": ["order_id", "payment_sequential"],
            "order_reviews": ["review_id"],
        }

        dup_comparison = []
        for tbl in sorted(common):
            if tbl in key_columns_map:
                keys = key_columns_map[tbl]
                b = bronze_db.read_query(f"SELECT * FROM {tbl}")
                s = silver_db.read_query(f"SELECT * FROM {tbl}")

                if all(k in b.columns for k in keys) and all(k in s.columns for k in keys):
                    b_dups = b.duplicated(subset=keys, keep=False).sum()
                    s_dups = s.duplicated(subset=keys, keep=False).sum()

                    dup_comparison.append(
                        {
                            "Table": tbl,
                            "Cle": ", ".join(keys),
                            "Doublons Bronze": b_dups,
                            "Doublons Silver": s_dups,
                            "Supprimes": b_dups - s_dups,
                        }
                    )

        if dup_comparison:
            dup_cmp_df = pd.DataFrame(dup_comparison)

            fig_dup_cmp = go.Figure()
            fig_dup_cmp.add_trace(
                go.Bar(
                    name="Bronze (avant)",
                    x=dup_cmp_df["Table"],
                    y=dup_cmp_df["Doublons Bronze"],
                    marker_color="#EF553B",
                )
            )
            fig_dup_cmp.add_trace(
                go.Bar(
                    name="Silver (apres)",
                    x=dup_cmp_df["Table"],
                    y=dup_cmp_df["Doublons Silver"],
                    marker_color="#00CC96",
                )
            )
            fig_dup_cmp.update_layout(
                title="Doublons par table : Bronze vs Silver",
                barmode="group",
                template="plotly_white",
                yaxis_title="Nombre de lignes en doublon",
                height=450,
            )

            return mo.vstack(
                [
                    mo.md(
                        "### Doublons : Avant vs Apres\n\n"
                        "La couche Silver deduplique les enregistrements sur leurs cles primaires."
                    ),
                    fig_dup_cmp,
                    mo.ui.table(dup_cmp_df, selection=None),
                ]
            )
        else:
            return mo.md("Aucune table avec cle primaire connue pour la comparaison des doublons.")

    _()
    return


@app.cell
def _(DatabaseManager, go, mo, settings):
    def _():
        if not (settings.BRONZE_DB.exists() and settings.SILVER_DB.exists()):
            return None
        bronze_db = DatabaseManager(settings.BRONZE_DB)
        silver_db = DatabaseManager(settings.SILVER_DB)

        try:
            b_items = bronze_db.read_query(
                "SELECT price, freight_value FROM order_items WHERE price IS NOT NULL LIMIT 10000"
            )
            s_items = silver_db.read_query(
                "SELECT price, freight_value, total_amount FROM order_items WHERE price IS NOT NULL LIMIT 10000"
            )

            # Distribution des prix : Bronze vs Silver
            fig_price_cmp = go.Figure()
            fig_price_cmp.add_trace(
                go.Histogram(
                    x=b_items["price"],
                    name="Bronze (brut)",
                    opacity=0.6,
                    marker_color="#EF553B",
                    nbinsx=50,
                )
            )
            fig_price_cmp.add_trace(
                go.Histogram(
                    x=s_items["price"],
                    name="Silver (nettoye)",
                    opacity=0.6,
                    marker_color="#00CC96",
                    nbinsx=50,
                )
            )
            fig_price_cmp.update_layout(
                title="Distribution des prix (order_items) : Bronze vs Silver",
                barmode="overlay",
                template="plotly_white",
                xaxis_title="Prix (R$)",
                yaxis_title="Nombre",
                height=450,
            )

            # Distribution du freight
            fig_freight_cmp = go.Figure()
            fig_freight_cmp.add_trace(
                go.Histogram(
                    x=b_items["freight_value"],
                    name="Bronze (brut)",
                    opacity=0.6,
                    marker_color="#EF553B",
                    nbinsx=50,
                )
            )
            fig_freight_cmp.add_trace(
                go.Histogram(
                    x=s_items["freight_value"],
                    name="Silver (nettoye)",
                    opacity=0.6,
                    marker_color="#00CC96",
                    nbinsx=50,
                )
            )
            fig_freight_cmp.update_layout(
                title="Distribution du fret (order_items) : Bronze vs Silver",
                barmode="overlay",
                template="plotly_white",
                xaxis_title="Fret (R$)",
                yaxis_title="Nombre",
                height=450,
            )

            # Colonne enrichie : total_amount (Silver only)
            if "total_amount" in s_items.columns:
                fig_total = go.Figure()
                fig_total.add_trace(
                    go.Histogram(
                        x=s_items["total_amount"],
                        name="total_amount (prix + fret)",
                        marker_color="#636EFA",
                        nbinsx=50,
                    )
                )
                fig_total.update_layout(
                    title="Distribution de total_amount (colonne enrichie Silver)",
                    template="plotly_white",
                    xaxis_title="Montant total (R$)",
                    yaxis_title="Nombre",
                    height=400,
                )
            else:
                fig_total = None

            return mo.vstack(
                [
                    mo.md(
                        "### Distributions numeriques : Avant vs Apres\n\n"
                        "Superposition des distributions de prix et fret entre Bronze (brut) et Silver (nettoye). "
                        "La couche Silver filtre les valeurs negatives et aberrantes."
                    ),
                    fig_price_cmp,
                    fig_freight_cmp,
                ]
                + ([mo.md("### Colonne enrichie : `total_amount` (Silver)"), fig_total] if fig_total else [])
            )
        except Exception:
            return mo.md("Table `order_items` non disponible pour la comparaison des prix.")

    _()
    return


@app.cell
def _(DatabaseManager, mo, pd, settings):
    def _():
        if not (settings.BRONZE_DB.exists() and settings.SILVER_DB.exists()):
            return None
        bronze_db = DatabaseManager(settings.BRONZE_DB)
        silver_db = DatabaseManager(settings.SILVER_DB)

        try:
            b_customers = bronze_db.read_query(
                "SELECT customer_city, customer_state FROM customers LIMIT 5000"
            )
            s_customers = silver_db.read_query(
                "SELECT customer_city, customer_state FROM customers LIMIT 5000"
            )

            b_unique_cities = b_customers["customer_city"].nunique()
            s_unique_cities = s_customers["customer_city"].nunique()
            b_unique_states = b_customers["customer_state"].nunique()
            s_unique_states = s_customers["customer_state"].nunique()

            b_city_sample = b_customers["customer_city"].value_counts().head(10).reset_index()
            b_city_sample.columns = ["Ville (Bronze)", "Nombre"]
            s_city_sample = s_customers["customer_city"].value_counts().head(10).reset_index()
            s_city_sample.columns = ["Ville (Silver)", "Nombre"]

            norm_summary = pd.DataFrame(
                {
                    "Metrique": [
                        "Villes uniques",
                        "Etats uniques",
                    ],
                    "Bronze (avant)": [b_unique_cities, b_unique_states],
                    "Silver (apres)": [s_unique_cities, s_unique_states],
                    "Reduction": [
                        b_unique_cities - s_unique_cities,
                        b_unique_states - s_unique_states,
                    ],
                }
            )

            return mo.vstack(
                [
                    mo.md(
                        "### Normalisation des donnees textuelles\n\n"
                        "La couche Silver standardise les noms de villes (Title Case) et les etats (MAJUSCULES). "
                        "Cela reduit le nombre de valeurs uniques en eliminant les variantes typographiques."
                    ),
                    mo.ui.table(norm_summary, selection=None),
                    mo.md("**Top 10 villes - Bronze (avant)**"),
                    mo.ui.table(b_city_sample, selection=None),
                    mo.md("**Top 10 villes - Silver (apres)**"),
                    mo.ui.table(s_city_sample, selection=None),
                ]
            )
        except Exception:
            return mo.md("Table `customers` non disponible pour la comparaison de normalisation.")

    _()
    return


@app.cell
def _(DatabaseManager, mo, px, settings):
    bronze_avail = settings.BRONZE_DB.exists()

    if bronze_avail:
        db_orders = DatabaseManager(settings.BRONZE_DB)
        try:
            orders_timeline = db_orders.read_query(
                """
                SELECT
                    DATE(order_purchase_timestamp) as order_date,
                    COUNT(*) as nb_commandes
                FROM orders
                WHERE order_purchase_timestamp IS NOT NULL
                GROUP BY DATE(order_purchase_timestamp)
                ORDER BY order_date
                """
            )

            fig_timeline = px.line(
                orders_timeline,
                x="order_date",
                y="nb_commandes",
                title="Volume quotidien de commandes dans le temps",
                template="plotly_white",
                labels={"order_date": "Date", "nb_commandes": "Nombre de commandes"},
            )
            fig_timeline.update_layout(height=450)

            # Commandes par jour de la semaine
            orders_full = db_orders.read_query(
                """
                SELECT order_purchase_timestamp FROM orders
                WHERE order_purchase_timestamp IS NOT NULL
                """
            )
            import pandas as _pd

            orders_full["order_purchase_timestamp"] = _pd.to_datetime(
                orders_full["order_purchase_timestamp"], errors="coerce"
            )
            orders_full["day_of_week"] = orders_full["order_purchase_timestamp"].dt.day_name()
            orders_full["hour"] = orders_full["order_purchase_timestamp"].dt.hour

            dow_order = [
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday",
                "Saturday",
                "Sunday",
            ]
            dow_counts = (
                orders_full["day_of_week"]
                .value_counts()
                .reindex(dow_order)
                .reset_index()
            )
            dow_counts.columns = ["Jour", "Commandes"]

            fig_dow = px.bar(
                dow_counts,
                x="Jour",
                y="Commandes",
                title="Commandes par jour de la semaine",
                template="plotly_white",
                color="Commandes",
                color_continuous_scale="Blues",
            )

            # Commandes par heure
            hour_counts = (
                orders_full["hour"]
                .value_counts()
                .sort_index()
                .reset_index()
            )
            hour_counts.columns = ["Heure", "Commandes"]

            fig_hour = px.bar(
                hour_counts,
                x="Heure",
                y="Commandes",
                title="Commandes par heure de la journee",
                template="plotly_white",
                color="Commandes",
                color_continuous_scale="Sunset",
            )

            timeline_viz = mo.vstack(
                [
                    mo.md(
                        "## Analyse temporelle des commandes (Bronze)\n\n"
                        "Visualisation du volume de commandes dans le temps, par jour de semaine et par heure."
                    ),
                    fig_timeline,
                    fig_dow,
                    fig_hour,
                ]
            )
        except Exception:
            timeline_viz = mo.md("Impossible de charger les donnees temporelles des commandes.")
    else:
        timeline_viz = None

    timeline_viz
    return


@app.cell
def _(DatabaseManager, mo, px, settings):
    if settings.BRONZE_DB.exists():
        db_pay = DatabaseManager(settings.BRONZE_DB)
        try:
            payments_df = db_pay.read_query(
                """
                SELECT payment_type, payment_installments, payment_value
                FROM order_payments
                WHERE payment_value IS NOT NULL
                """
            )

            # Type de paiement : distribution
            pay_type_counts = payments_df["payment_type"].value_counts().reset_index()
            pay_type_counts.columns = ["Type", "Nombre"]

            fig_pay_type = px.pie(
                pay_type_counts,
                values="Nombre",
                names="Type",
                title="Repartition des types de paiement",
                template="plotly_white",
                hole=0.4,
            )

            # Montant moyen par type de paiement
            pay_avg = (
                payments_df.groupby("payment_type")["payment_value"]
                .agg(["mean", "median", "sum", "count"])
                .reset_index()
            )
            pay_avg.columns = ["Type", "Moyenne (R$)", "Mediane (R$)", "Total (R$)", "Nombre"]
            pay_avg = pay_avg.sort_values("Total (R$)", ascending=False)

            fig_pay_avg = px.bar(
                pay_avg,
                x="Type",
                y="Moyenne (R$)",
                title="Montant moyen par type de paiement",
                template="plotly_white",
                color="Total (R$)",
                color_continuous_scale="Teal",
                text="Nombre",
            )
            fig_pay_avg.update_traces(textposition="outside")

            # Distribution des mensualites
            fig_installments = px.histogram(
                payments_df[payments_df["payment_installments"] > 0],
                x="payment_installments",
                title="Distribution du nombre de mensualites",
                template="plotly_white",
                nbins=24,
                color_discrete_sequence=["#AB63FA"],
            )

            pay_viz = mo.vstack(
                [
                    mo.md("## Analyse des paiements (Bronze)"),
                    fig_pay_type,
                    fig_pay_avg,
                    fig_installments,
                ]
            )
        except Exception:
            pay_viz = mo.md("Impossible de charger les donnees de paiement.")
    else:
        pay_viz = None

    pay_viz
    return


@app.cell
def _(DatabaseManager, go, mo, px, settings):
    if settings.BRONZE_DB.exists():
        db_rev = DatabaseManager(settings.BRONZE_DB)
        try:
            reviews_df = db_rev.read_query(
                """
                SELECT review_score, review_comment_title, review_comment_message
                FROM order_reviews
                WHERE review_score IS NOT NULL
                """
            )

            # Distribution des scores
            score_counts = reviews_df["review_score"].value_counts().sort_index().reset_index()
            score_counts.columns = ["Score", "Nombre"]

            colors_map = {1: "#EF553B", 2: "#FFA15A", 3: "#FECB52", 4: "#00CC96", 5: "#636EFA"}
            bar_colors = [colors_map.get(s, "#636EFA") for s in score_counts["Score"]]

            fig_scores = go.Figure(
                go.Bar(
                    x=score_counts["Score"],
                    y=score_counts["Nombre"],
                    marker_color=bar_colors,
                    text=score_counts["Nombre"],
                    textposition="outside",
                )
            )
            fig_scores.update_layout(
                title="Distribution des scores de review",
                template="plotly_white",
                xaxis_title="Score",
                yaxis_title="Nombre de reviews",
                height=400,
            )

            # Taux de commentaire par score
            reviews_df["has_comment"] = reviews_df["review_comment_message"].notna().astype(int)
            comment_rate = (
                reviews_df.groupby("review_score")["has_comment"]
                .mean()
                .reset_index()
            )
            comment_rate.columns = ["Score", "Taux de commentaire"]
            comment_rate["Taux de commentaire"] = (comment_rate["Taux de commentaire"] * 100).round(1)

            fig_comment_rate = px.bar(
                comment_rate,
                x="Score",
                y="Taux de commentaire",
                title="Taux de commentaire par score de review",
                template="plotly_white",
                color="Taux de commentaire",
                color_continuous_scale="RdYlGn_r",
                text="Taux de commentaire",
            )
            fig_comment_rate.update_traces(texttemplate="%{text:.1f}%", textposition="outside")

            reviews_viz = mo.vstack(
                [
                    mo.md(
                        "## Analyse des reviews (Bronze)\n\n"
                        "Distribution des scores de satisfaction et taux de commentaire par score."
                    ),
                    fig_scores,
                    fig_comment_rate,
                ]
            )
        except Exception:
            reviews_viz = mo.md("Impossible de charger les donnees de reviews.")
    else:
        reviews_viz = None

    reviews_viz
    return


@app.cell
def _(DatabaseManager, mo, px, settings):
    if settings.BRONZE_DB.exists():
        db_geo = DatabaseManager(settings.BRONZE_DB)
        try:
            geo_customers = db_geo.read_query(
                """
                SELECT customer_state, customer_city
                FROM customers
                """
            )

            # Commandes par etat
            state_counts = geo_customers["customer_state"].value_counts().reset_index()
            state_counts.columns = ["Etat", "Clients"]

            fig_state = px.bar(
                state_counts.head(15),
                x="Etat",
                y="Clients",
                title="Top 15 etats par nombre de clients",
                template="plotly_white",
                color="Clients",
                color_continuous_scale="Blues",
            )

            # Top 20 villes
            city_counts = geo_customers["customer_city"].value_counts().head(20).reset_index()
            city_counts.columns = ["Ville", "Clients"]

            fig_city = px.bar(
                city_counts,
                x="Clients",
                y="Ville",
                orientation="h",
                title="Top 20 villes par nombre de clients",
                template="plotly_white",
                color="Clients",
                color_continuous_scale="Purples",
            )
            fig_city.update_layout(height=600)

            geo_viz = mo.vstack(
                [
                    mo.md("## Repartition geographique des clients (Bronze)"),
                    fig_state,
                    fig_city,
                ]
            )
        except Exception:
            geo_viz = mo.md("Impossible de charger les donnees geographiques.")
    else:
        geo_viz = None

    geo_viz
    return


@app.cell
def _(DatabaseManager, mo, px, settings):
    if settings.SILVER_DB.exists():
        db_silver = DatabaseManager(settings.SILVER_DB)
        try:
            # Delais de livraison (colonnes calculees en Silver)
            delivery_df = db_silver.read_query(
                """
                SELECT
                    days_to_approval,
                    days_to_carrier,
                    days_to_delivery,
                    delivery_delay_days,
                    is_delayed,
                    order_status
                FROM orders
                WHERE days_to_delivery IS NOT NULL
                LIMIT 10000
                """
            )

            # Distribution des delais
            fig_approval = px.histogram(
                delivery_df,
                x="days_to_approval",
                title="Delai d'approbation (jours)",
                template="plotly_white",
                nbins=50,
                color_discrete_sequence=["#636EFA"],
                marginal="box",
            )

            fig_carrier = px.histogram(
                delivery_df,
                x="days_to_carrier",
                title="Delai de remise au transporteur (jours)",
                template="plotly_white",
                nbins=50,
                color_discrete_sequence=["#EF553B"],
                marginal="box",
            )

            fig_delivery = px.histogram(
                delivery_df,
                x="days_to_delivery",
                title="Delai de livraison total (jours)",
                template="plotly_white",
                nbins=50,
                color_discrete_sequence=["#00CC96"],
                marginal="box",
            )

            fig_delay = px.histogram(
                delivery_df[delivery_df["delivery_delay_days"] > 0],
                x="delivery_delay_days",
                title="Distribution des retards (jours, uniquement les retards > 0)",
                template="plotly_white",
                nbins=50,
                color_discrete_sequence=["#FFA15A"],
                marginal="box",
            )

            # Proportion a temps vs en retard
            delay_counts = delivery_df["is_delayed"].value_counts().reset_index()
            delay_counts.columns = ["Statut", "Nombre"]
            delay_counts["Statut"] = delay_counts["Statut"].map({0: "A temps", 1: "En retard"})

            fig_delay_pie = px.pie(
                delay_counts,
                values="Nombre",
                names="Statut",
                title="Proportion de livraisons en retard",
                template="plotly_white",
                color="Statut",
                color_discrete_map={"A temps": "#00CC96", "En retard": "#EF553B"},
                hole=0.4,
            )

            enriched_viz = mo.vstack(
                [
                    mo.md(
                        "## Colonnes enrichies Silver - Analyse des delais\n\n"
                        "Ces colonnes sont **calculees lors de la transformation Silver** a partir "
                        "des timestamps bruts Bronze : `days_to_approval`, `days_to_carrier`, "
                        "`days_to_delivery`, `delivery_delay_days`, `is_delayed`."
                    ),
                    fig_approval,
                    fig_carrier,
                    fig_delivery,
                    fig_delay,
                    fig_delay_pie,
                ]
            )
        except Exception:
            enriched_viz = mo.md("Impossible de charger les colonnes enrichies de delais.")
    else:
        enriched_viz = None

    enriched_viz
    return


@app.cell
def _(DatabaseManager, mo, px, settings):
    if settings.SILVER_DB.exists():
        db_silver_prod = DatabaseManager(settings.SILVER_DB)
        try:
            products_df = db_silver_prod.read_query(
                """
                SELECT
                    product_category_name,
                    product_weight_g,
                    product_length_cm,
                    product_height_cm,
                    product_width_cm,
                    product_volume_cm3,
                    product_photos_qty
                FROM products
                WHERE product_volume_cm3 IS NOT NULL
                LIMIT 10000
                """
            )

            # Distribution du volume
            fig_volume = px.histogram(
                products_df,
                x="product_volume_cm3",
                title="Distribution du volume des produits (cm3) - Colonne enrichie Silver",
                template="plotly_white",
                nbins=50,
                marginal="box",
                color_discrete_sequence=["#AB63FA"],
            )

            # Volume vs Poids
            fig_vol_weight = px.scatter(
                products_df.sample(min(2000, len(products_df))),
                x="product_weight_g",
                y="product_volume_cm3",
                title="Volume vs Poids des produits",
                template="plotly_white",
                opacity=0.5,
                color="product_photos_qty",
                color_continuous_scale="viridis",
                labels={
                    "product_weight_g": "Poids (g)",
                    "product_volume_cm3": "Volume (cm3)",
                    "product_photos_qty": "Nb photos",
                },
            )

            # Top categories par volume moyen
            cat_volume = (
                products_df.groupby("product_category_name")["product_volume_cm3"]
                .agg(["mean", "count"])
                .reset_index()
            )
            cat_volume.columns = ["Categorie", "Volume moyen (cm3)", "Nb produits"]
            cat_volume = cat_volume[cat_volume["Nb produits"] >= 10].sort_values(
                "Volume moyen (cm3)", ascending=True
            ).tail(15)

            fig_cat_volume = px.bar(
                cat_volume,
                x="Volume moyen (cm3)",
                y="Categorie",
                orientation="h",
                title="Top 15 categories par volume moyen des produits",
                template="plotly_white",
                color="Nb produits",
                color_continuous_scale="Teal",
            )
            fig_cat_volume.update_layout(height=500)

            prod_viz = mo.vstack(
                [
                    mo.md(
                        "## Analyse des produits (Silver enrichi)\n\n"
                        "La colonne `product_volume_cm3` est calculee en Silver : `longueur x hauteur x largeur`."
                    ),
                    fig_volume,
                    fig_vol_weight,
                    fig_cat_volume,
                ]
            )
        except Exception:
            prod_viz = mo.md("Impossible de charger les donnees produits Silver.")
    else:
        prod_viz = None

    prod_viz
    return


@app.cell
def _(DatabaseManager, mo, px, settings):
    if settings.SILVER_DB.exists():
        db_silver_rev = DatabaseManager(settings.SILVER_DB)
        try:
            reviews_silver = db_silver_rev.read_query(
                """
                SELECT review_score, comment_length, has_comment
                FROM order_reviews
                WHERE review_score IS NOT NULL
                LIMIT 10000
                """
            )

            # Longueur de commentaire par score
            fig_comment_len = px.box(
                reviews_silver[reviews_silver["has_comment"] == 1],
                x="review_score",
                y="comment_length",
                title="Longueur de commentaire par score (Silver enrichi)",
                template="plotly_white",
                color="review_score",
                color_discrete_sequence=px.colors.qualitative.Set2,
            )

            # Taux de commentaire par score
            comment_by_score = (
                reviews_silver.groupby("review_score")["has_comment"]
                .mean()
                .reset_index()
            )
            comment_by_score.columns = ["Score", "Taux"]
            comment_by_score["Taux"] = (comment_by_score["Taux"] * 100).round(1)

            fig_comment_score = px.bar(
                comment_by_score,
                x="Score",
                y="Taux",
                title="Taux de commentaire par score (%) - Silver enrichi",
                template="plotly_white",
                color="Taux",
                color_continuous_scale="RdYlGn_r",
                text="Taux",
            )
            fig_comment_score.update_traces(texttemplate="%{text:.1f}%", textposition="outside")

            review_silver_viz = mo.vstack(
                [
                    mo.md(
                        "## Analyse des reviews enrichies (Silver)\n\n"
                        "Les colonnes `comment_length` et `has_comment` sont ajoutees en Silver. "
                        "Les clients mecontents (scores 1-2) laissent plus souvent un commentaire, "
                        "et leurs commentaires sont generalement plus longs."
                    ),
                    fig_comment_len,
                    fig_comment_score,
                ]
            )
        except Exception:
            review_silver_viz = mo.md("Impossible de charger les reviews Silver.")
    else:
        review_silver_viz = None

    review_silver_viz
    return


@app.cell
def _(DatabaseManager, go, mo, pd, settings):
    if settings.BRONZE_DB.exists() and settings.SILVER_DB.exists():
        db_b_stats = DatabaseManager(settings.BRONZE_DB)
        db_s_stats = DatabaseManager(settings.SILVER_DB)

        try:
            b_items_stats = db_b_stats.read_query(
                "SELECT price, freight_value FROM order_items"
            )
            s_items_stats = db_s_stats.read_query(
                "SELECT price, freight_value, total_amount FROM order_items"
            )

            # Stats descriptives comparees
            b_desc = b_items_stats[["price", "freight_value"]].describe().round(2)
            s_desc = s_items_stats[["price", "freight_value"]].describe().round(2)

            # Construire un tableau comparatif
            stats_rows = []
            for stat in b_desc.index:
                for col in ["price", "freight_value"]:
                    stats_rows.append(
                        {
                            "Statistique": stat,
                            "Colonne": col,
                            "Bronze": b_desc.loc[stat, col],
                            "Silver": s_desc.loc[stat, col],
                            "Difference": round(s_desc.loc[stat, col] - b_desc.loc[stat, col], 2),
                        }
                    )

            stats_cmp_df = pd.DataFrame(stats_rows)

            # Box plots compares
            fig_box_cmp = go.Figure()
            fig_box_cmp.add_trace(
                go.Box(y=b_items_stats["price"], name="Prix Bronze", marker_color="#EF553B")
            )
            fig_box_cmp.add_trace(
                go.Box(y=s_items_stats["price"], name="Prix Silver", marker_color="#00CC96")
            )
            fig_box_cmp.add_trace(
                go.Box(
                    y=b_items_stats["freight_value"],
                    name="Fret Bronze",
                    marker_color="#FFA15A",
                )
            )
            fig_box_cmp.add_trace(
                go.Box(
                    y=s_items_stats["freight_value"],
                    name="Fret Silver",
                    marker_color="#636EFA",
                )
            )
            fig_box_cmp.update_layout(
                title="Box plots comparatifs : Prix et Fret (Bronze vs Silver)",
                template="plotly_white",
                yaxis_title="Valeur (R$)",
                height=500,
            )

            stats_cmp_viz = mo.vstack(
                [
                    mo.md(
                        "## Statistiques descriptives comparees\n\n"
                        "Comparaison des statistiques de base entre Bronze et Silver pour "
                        "les colonnes `price` et `freight_value` de la table `order_items`."
                    ),
                    mo.ui.table(stats_cmp_df, selection=None, page_size=20),
                    fig_box_cmp,
                ]
            )
        except Exception:
            stats_cmp_viz = mo.md("Impossible de charger les statistiques comparees.")
    else:
        stats_cmp_viz = None

    stats_cmp_viz
    return


@app.cell
def _(mo):
    conclusion = mo.md("""
    ## Prochaines etapes

    1. **Notebook 02**: Analyse approfondie de la qualite des donnees
    2. **Notebook 03**: Analyses business et KPIs depuis la couche Gold

    ### Synthese de l'exploration

    - **Bronze** : Donnees brutes avec valeurs manquantes, doublons et inconsistances typographiques
    - **Silver** : Donnees nettoyees, dedupliquees, normalisees et enrichies de colonnes calculees
    - Les transformations ETL reduisent les valeurs manquantes, suppriment les doublons
      et ajoutent des metriques derivees (delais, volumes, montants totaux)

    ---
    """)
    conclusion
    return


if __name__ == "__main__":
    app.run()
