"""
Dashboard Streamlit - Olist E-commerce Analytics
================================================

Dashboard professionnel pour analyser les performances e-commerce :
- 💰 Ventes (CA, évolution, top produits)
- 👥 Clients (acquisition, RFM, panier moyen)  
- 📊 Cohortes (rétention, LTV)

Auteur: Simplon Data Engineering
Date: 2026
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

# Ajouter le chemin pour importer queries
sys.path.append(str(Path(__file__).parent))
from queries import OptimizedQueries
from datetime import datetime
import io

# ============================================================================
# CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Olist E-commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Chemin vers la base Gold
DB_PATH = Path(__file__).parent.parent / "data" / "gold" / "olist_gold.db"

# Verification existence de la base Gold
if not DB_PATH.exists():
    st.error(
        f"**Base Gold introuvable** : `{DB_PATH}`\n\n"
        "Executez le pipeline ETL complet pour generer les donnees :\n"
        "```bash\npython main.py --full\n```"
    )
    st.stop()

# ============================================================================
# CONSTANTES & THEME
# ============================================================================

COLORS = {
    "primary": "#3b82f6",
    "secondary": "#667eea",
    "success": "#10b981",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "purple": "#8b5cf6",
    "orange": "#f97316",
    "teal": "#14b8a6",
    "green_chart": "#2ecc71",
    "red_chart": "#e74c3c",
    "purple_chart": "#9b59b6",
    "blue_chart": "#3498db",
    "gray": "#9ca3af",
}

PAYMENT_COLORS = {
    "credit_card": COLORS["primary"],
    "boleto": COLORS["orange"],
    "voucher": COLORS["success"],
    "debit_card": COLORS["purple"],
    "not_defined": COLORS["gray"],
}

YEAR_STYLES = {
    2017: {"color": COLORS["orange"], "dash": "dot"},
    2018: {"color": COLORS["primary"], "dash": "dot"},
}

MONTHS_ORDER = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

BRAZIL_CENTER = {"lat": -14, "lon": -55}

STATE_COORDS = {
    "SP": {"lat": -23.5505, "lon": -46.6333, "name": "Sao Paulo"},
    "RJ": {"lat": -22.9068, "lon": -43.1729, "name": "Rio de Janeiro"},
    "MG": {"lat": -19.9167, "lon": -43.9345, "name": "Minas Gerais"},
    "RS": {"lat": -30.0346, "lon": -51.2177, "name": "Rio Grande do Sul"},
    "PR": {"lat": -25.4284, "lon": -49.2733, "name": "Parana"},
    "SC": {"lat": -27.5954, "lon": -48.5480, "name": "Santa Catarina"},
    "BA": {"lat": -12.9714, "lon": -38.5124, "name": "Bahia"},
    "DF": {"lat": -15.7975, "lon": -47.8919, "name": "Distrito Federal"},
    "GO": {"lat": -16.6869, "lon": -49.2648, "name": "Goias"},
    "ES": {"lat": -20.3155, "lon": -40.3128, "name": "Espirito Santo"},
    "PE": {"lat": -8.0476, "lon": -34.8770, "name": "Pernambuco"},
    "CE": {"lat": -3.7172, "lon": -38.5433, "name": "Ceara"},
    "PA": {"lat": -1.4558, "lon": -48.5024, "name": "Para"},
    "MT": {"lat": -15.6014, "lon": -56.0979, "name": "Mato Grosso"},
    "MS": {"lat": -20.4697, "lon": -54.6201, "name": "Mato Grosso do Sul"},
    "MA": {"lat": -2.5307, "lon": -44.2826, "name": "Maranhao"},
    "AM": {"lat": -3.1190, "lon": -60.0217, "name": "Amazonas"},
    "RN": {"lat": -5.7945, "lon": -35.2110, "name": "Rio Grande do Norte"},
    "PB": {"lat": -7.1195, "lon": -34.8450, "name": "Paraiba"},
    "AL": {"lat": -9.6658, "lon": -35.7350, "name": "Alagoas"},
    "PI": {"lat": -5.0892, "lon": -42.8019, "name": "Piaui"},
    "SE": {"lat": -10.9091, "lon": -37.0677, "name": "Sergipe"},
    "TO": {"lat": -10.1753, "lon": -48.2982, "name": "Tocantins"},
    "RO": {"lat": -8.7612, "lon": -63.9004, "name": "Rondonia"},
    "AC": {"lat": -9.9754, "lon": -67.8100, "name": "Acre"},
    "AP": {"lat": 0.0349, "lon": -51.0694, "name": "Amapa"},
    "RR": {"lat": 2.8235, "lon": -60.6758, "name": "Roraima"},
}

# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def export_to_csv(df: pd.DataFrame, filename: str, label: str = "📥 Exporter CSV", key=None):
    """Cree un bouton de telechargement CSV."""
    csv = df.to_csv(index=False, encoding='utf-8')
    st.download_button(
        label=label,
        data=csv,
        file_name=filename,
        mime='text/csv',
        use_container_width=True,
        key=key
    )


def create_yoy_chart(df, date_col, value_col, y_title, hover_prefix=""):
    """Cree un graphique ligne par annee avec barres YoY en arriere-plan.

    Args:
        df: DataFrame avec les colonnes date_col et value_col.
        date_col: Nom de la colonne de date (format YYYY-MM ou datetime).
        value_col: Nom de la colonne de valeur.
        y_title: Titre de l'axe Y.
        hover_prefix: Prefixe pour le hover (ex: 'R$ ').
    """
    df = df.copy()
    df["year"] = pd.to_datetime(df[date_col]).dt.year
    df["month_num"] = pd.to_datetime(df[date_col]).dt.month
    df["month_name"] = pd.to_datetime(df[date_col]).dt.strftime("%b")

    df = df[df["year"].isin([2017, 2018])]
    years = sorted(df["year"].unique())

    fig = go.Figure()

    for year in years:
        df_year = df[df["year"] == year].sort_values("month_num")
        style = YEAR_STYLES.get(year, {"color": COLORS["secondary"], "dash": "solid"})
        hover_tmpl = f"<b>%{{x}} %{{fullData.name}}</b><br>{y_title}: {hover_prefix}%{{y:,.0f}}<extra></extra>"
        fig.add_trace(go.Scatter(
            x=df_year["month_name"],
            y=df_year[value_col],
            mode="lines+markers",
            name=f"{year}",
            line=dict(color=style["color"], width=2.5, dash=style["dash"]),
            marker=dict(size=7),
            hovertemplate=hover_tmpl,
        ))

    # Barres YoY si les 2 annees sont presentes
    if 2017 in years and 2018 in years:
        df_2018 = df[df["year"] == 2018].set_index("month_num")
        df_2017 = df[df["year"] == 2017].set_index("month_num")

        yoy_data, yoy_labels = [], []
        for m in range(1, 13):
            if m in df_2018.index and m in df_2017.index:
                v18 = df_2018.loc[m, value_col]
                v17 = df_2017.loc[m, value_col]
                yoy_pct = ((v18 - v17) / v17 * 100) if v17 > 0 else 0
                yoy_data.append(yoy_pct)
                yoy_labels.append(MONTHS_ORDER[m - 1])

        if yoy_data:
            fig.add_trace(go.Bar(
                x=yoy_labels,
                y=yoy_data,
                name="YoY",
                marker=dict(color="lightgray", opacity=0.3),
                yaxis="y2",
                hovertemplate="<b>%{x}</b><br>YoY: %{y:.0f}%<extra></extra>",
                showlegend=True,
            ))

    fig.update_layout(
        xaxis_title="Mois",
        yaxis_title=y_title,
        yaxis2=dict(title="YoY (%)", overlaying="y", side="right", showgrid=False),
        hovermode="x unified",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(categoryorder="array", categoryarray=MONTHS_ORDER),
    )
    return fig

# Cache pour les requêtes volumineuses
@st.cache_data(ttl=3600)  # Cache de 1 heure
def get_cached_ca_monthly():
    queries = get_query_engine()
    return queries.get_ca_monthly()

@st.cache_data(ttl=3600)
def get_cached_customer_acquisition():
    queries = get_query_engine()
    return queries.get_customer_acquisition()

@st.cache_data(ttl=3600)
def get_cached_cohort_retention():
    queries = get_query_engine()
    return queries.get_cohort_retention()

@st.cache_data(ttl=3600)
def get_cached_cohort_ltv():
    queries = get_query_engine()
    return queries.get_cohort_ltv()

@st.cache_data(ttl=3600)
def get_cached_payment_types_distribution():
    queries = get_query_engine()
    return queries.get_payment_types_distribution()

# Style CSS global (unique bloc)
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .section-header {
        font-size: 2rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 3px solid #3498db;
        padding-bottom: 0.5rem;
    }
    .kpi-card {
        background: white;
        padding: 1.8rem 1.5rem;
        border-radius: 12px;
        border-left: 4px solid;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        transition: transform 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
    }
    .kpi-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.8rem;
    }
    .kpi-label {
        font-size: 0.85rem;
        color: #64748b;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .kpi-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 0.5rem;
    }
    .kpi-growth {
        font-size: 0.8rem;
        font-weight: 600;
        padding: 0.25rem 0.6rem;
        border-radius: 6px;
        display: inline-block;
        margin-right: 0.4rem;
    }
    .growth-positive { background: #d1fae5; color: #059669; }
    .growth-negative { background: #fee2e2; color: #dc2626; }
    .growth-neutral { background: #f1f5f9; color: #64748b; }
    .border-blue { border-left-color: #3b82f6; }
    .border-green { border-left-color: #10b981; }
    .border-purple { border-left-color: #8b5cf6; }
    .border-orange { border-left-color: #f59e0b; }
    .border-teal { border-left-color: #14b8a6; }
    .border-red { border-left-color: #ef4444; }
    .section-divider {
        margin: 2rem 0 1.5rem 0;
        border-bottom: 2px solid #e2e8f0;
    }
    .subsection-title {
        font-size: 1.1rem;
        color: #475569;
        font-weight: 600;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# INITIALISATION
# ============================================================================

@st.cache_resource
def get_query_engine():
    """Initialise le moteur de requêtes (mis en cache)"""
    return OptimizedQueries(str(DB_PATH))

queries = get_query_engine()

# ============================================================================
# HEADER
# ============================================================================

#st.markdown('<h1 class="main-header">📊 Olist E-commerce Analytics</h1>', unsafe_allow_html=True)

st.markdown("""
        <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px;'>
            <h1 style='color: white; margin: 0;'>📊 Olist</h1>
            <p style='color: white; margin: 5px 0 0 0; font-size: 2.9rem;'>Analytics Dashboard</p>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# SIDEBAR - Filtres et Navigation
# ============================================================================

with st.sidebar:
    # Logo
    logo_path = Path(__file__).parent / "assets" / "simplon_logo.png"
    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)
    else:
        st.markdown("""
        <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px;'>
            <h1 style='color: white; margin: 0;'>📊 Olist</h1>
            <p style='color: white; margin: 5px 0 0 0; font-size: 0.9rem;'>Analytics Dashboard</p>
        </div>
        """, unsafe_allow_html=True)
    

    # Bouton pour réinitialiser cache
    if st.button("🔄 Actualiser données", use_container_width=True):
        st.cache_data.clear()
        st.success("✅ Cache actualisé !")
        st.rerun()

    st.markdown("---")

    st.title("📊 Olist Analytics ")
    
    page = st.radio(
        "Choisir une section",
        ["🏠 Vue d'ensemble", "💰 Ventes", "👥 Clients", "📊 Cohortes", "💳 Paiements", "⚡ Performance"],
        index=0
    )
    
    st.markdown("---")
    
    
    st.info("💡 **Astuce**: Ce dashboard utilise des requêtes SQL optimisées et un cache de 1h.")

# ============================================================================
# PAGE: VUE D'ENSEMBLE
# ============================================================================

if page == "🏠 Vue d'ensemble":
    
    # Filtre de période
    st.markdown('<h2 class="section-header">📊 Indicateurs Clés</h2>', unsafe_allow_html=True)
    
    col_filter1, col_filter2 = st.columns([1, 3])
    with col_filter1:
        period_type = st.selectbox(
            "📅 Période",
            ["Toutes les données", "30 derniers jours", "90 derniers jours", "6 derniers mois", "12 derniers mois", "Année 2017", "Année 2018", "Personnalisée"],
            index=0
        )
    
    # Calcul des dates selon le filtre
    import datetime
    if period_type == "Toutes les données":
        date_start, date_end = None, None
    elif period_type == "30 derniers jours":
        date_end = datetime.date(2018, 8, 31)  # Date max du dataset
        date_start = date_end - datetime.timedelta(days=30)
    elif period_type == "90 derniers jours":
        date_end = datetime.date(2018, 8, 31)
        date_start = date_end - datetime.timedelta(days=90)
    elif period_type == "6 derniers mois":
        date_end = datetime.date(2018, 8, 31)
        date_start = datetime.date(2018, 3, 1)
    elif period_type == "12 derniers mois":
        date_end = datetime.date(2018, 8, 31)
        date_start = datetime.date(2017, 9, 1)
    elif period_type == "Année 2017":
        date_start, date_end = datetime.date(2017, 1, 1), datetime.date(2017, 12, 31)
    elif period_type == "Année 2018":
        date_start, date_end = datetime.date(2018, 1, 1), datetime.date(2018, 12, 31)
    else:  # Personnalisée
        with col_filter2:
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                date_start = st.date_input("Du", datetime.date(2017, 1, 1), min_value=datetime.date(2016, 9, 1), max_value=datetime.date(2018, 8, 31))
            with col_d2:
                date_end = st.date_input("Au", datetime.date(2018, 8, 31), min_value=datetime.date(2016, 9, 1), max_value=datetime.date(2018, 8, 31))
    
    # Afficher la période sélectionnée
    if date_start and date_end:
        st.caption(f"📆 Période sélectionnée : {date_start.strftime('%d/%m/%Y')} au {date_end.strftime('%d/%m/%Y')}")
    else:
        st.caption("📆 Période : Toutes les données disponibles (Sept 2016 - Août 2018)")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # KPIs Globaux avec filtrage
    
    kpis = queries.get_global_kpis(date_start, date_end)
    delivery_stats = queries.get_delivery_stats(date_start, date_end)
    growth = queries.get_growth_metrics(date_start, date_end)
    
    # Récupérer les vraies valeurs
    avg_review = delivery_stats['avg_review']
    late_rate = delivery_stats['late_rate']
    avg_delivery_days = delivery_stats['avg_delivery_days']
    satisfaction_rate = delivery_stats['satisfaction_rate']
    recurring_rate = kpis['recurring_rate']
    
    # Styles KPI deja definis dans le bloc CSS global
    
    # Fonction pour formater les grands nombres
    def format_number(value):
        """Formate les grands nombres : 19830531 → 19,8M, 96478 → 96,5k"""
        if value >= 1_000_000:
            return f"{value / 1_000_000:.1f}M"
        elif value >= 1_000:
            return f"{value / 1_000:.1f}k"
        else:
            return f"{value:,.0f}"
    
    # Fonction pour formater les indicateurs de croissance
    def format_growth(value, label):
        """Retourne un badge de croissance ou rien si N/A"""
        if value == 0.0 or value is None:
            return ''
        
        arrow = "↗" if value > 0 else "↘"
        color_class = "growth-positive" if value > 0 else "growth-negative"
        sign = "+" if value > 0 else ""
        
        return f'<span class="kpi-growth {color_class}">{arrow} {sign}{value:.1f}% {label}</span>'
    
    # Fonction pour construire la div de croissance
    def build_growth_badges(mom_value, yoy_value):
        """Construit les badges de croissance, n'affiche que ceux disponibles"""
        badges = []
        if mom_value and mom_value != 0.0:
            badges.append(format_growth(mom_value, 'MoM'))
        if yoy_value and yoy_value != 0.0:
            badges.append(format_growth(yoy_value, 'YoY'))
        
        if not badges:
            return ''
        
        return f'<div>{" ".join(badges)}</div>'
    
    # === Métriques Principales ===
    st.markdown('<div class="subsection-title">Métriques Principales</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card border-blue">
            <div class="kpi-header">
                <div class="kpi-label">Chiffre d'Affaires (R$)</div>
            </div>
            <div class="kpi-value">{format_number(kpis['ca_total'])}</div>
            {build_growth_badges(growth['ca_mom'], growth['ca_yoy'])}
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="kpi-card border-purple">
            <div class="kpi-header">
                <div class="kpi-label">Commandes</div>
            </div>
            <div class="kpi-value">{format_number(kpis['nb_orders'])}</div>
            {build_growth_badges(growth['orders_mom'], growth['orders_yoy'])}
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="kpi-card border-green">
            <div class="kpi-header">
                <div class="kpi-label">Clients Uniques</div>
            </div>
            <div class="kpi-value">{format_number(kpis['nb_customers'])}</div>
            {build_growth_badges(growth['customers_mom'], growth['customers_yoy'])}
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    # === Métriques Secondaires ===
    st.markdown('<div class="subsection-title">Performance & Qualité</div>', unsafe_allow_html=True)
    
    col4, col5, col6 = st.columns(3)
    
    with col4:
        st.markdown(f"""
        <div class="kpi-card border-orange">
            <div class="kpi-label">Panier Moyen</div>
            <div class="kpi-value">R$ {kpis['avg_basket']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
        <div class="kpi-card border-teal">
            <div class="kpi-label">Satisfaction Client</div>
            <div class="kpi-value">{satisfaction_rate:.1f}%</div>
            <div style="color: #64748b; font-size: 0.8rem; margin-top: 0.3rem;">
                ⭐ {avg_review}/5.0 • 🚚 {avg_delivery_days:.0f} jours
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col6:
        st.markdown(f"""
        <div class="kpi-card border-red">
            <div class="kpi-label">Fidélisation</div>
            <div class="kpi-value">{recurring_rate:.1f}%</div>
            <div style="color: #64748b; font-size: 0.8rem; margin-top: 0.3rem;">
                Clients récurrents • ⚠️ {late_rate:.1f}% retard
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Graphiques principaux
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📅 Évolution CA Mensuel")
        df_monthly = queries.get_ca_monthly()
        fig = create_yoy_chart(df_monthly, "month", "ca", "CA (R$)", "R$ ")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🏆 Top 10 Catégories")
        df_top = queries.get_top_products(10)
        
        fig = px.bar(
            df_top,
            x='ca_total',
            y='categorie',
            orientation='h',
            color='ca_total',
            color_continuous_scale='Blues',
            labels={'ca_total': 'CA (R$)', 'categorie': 'Catégorie'}
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Acquisition clients
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👥 Acquisition Clients")
        df_acq = queries.get_customer_acquisition()
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_acq['month'],
            y=df_acq['new_customers'],
            name='Nouveaux',
            marker_color='#2ecc71'
        ))
        fig.add_trace(go.Bar(
            x=df_acq['month'],
            y=df_acq['recurring_customers'],
            name='Récurrents',
            marker_color='#3498db'
        ))
        fig.update_layout(
            barmode='stack',
            xaxis_title="Mois",
            yaxis_title="Nombre de clients",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🛍️ Évolution Panier Moyen")
        df_basket = queries.get_average_basket()
        fig = create_yoy_chart(df_basket, "month", "panier_moyen", "Panier Moyen (R$)", "R$ ")
        st.plotly_chart(fig, use_container_width=True)
    
    # Commentaire d'analyse après les 4 graphiques
    st.markdown("---")
    st.markdown("""
    <div style='background: linear-gradient(135deg, #e0f2fe 0%, #dbeafe 100%); 
                padding: 1.5rem; 
                border-radius: 10px; 
                border-left: 5px solid #3b82f6;
                margin: 1.5rem 0;'>
        <h4 style='margin: 0 0 1rem 0; color: #1e40af;'>💡 Analyse des Tendances</h4>
        <div style='color: #1e3a8a; line-height: 1.6;'>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>📈 Croissance du CA</strong> : Le chiffre d'affaires montre une <strong>tendance haussière continue</strong> 
                de janvier à août 2018, avec un pic notable en décembre 2017 (période des fêtes). L'année 2018 surperforme 
                régulièrement 2017, indiquant une croissance solide du business.
            </p>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>🏆 Catégories dominantes</strong> : Les secteurs <em>beauté/santé</em>, <em>cadeaux</em>, et 
                <em>literie</em> dominent le CA. Ces catégories à forte valeur représentent les axes stratégiques 
                prioritaires pour maximiser les revenus.
            </p>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>👥 Acquisition client</strong> : La majorité des clients sont <strong>nouveaux</strong> (vert), 
                avec très peu de récurrents (bleu). Cela révèle un <strong style='color: #dc2626;'>problème critique de rétention</strong>. 
                Le business fonctionne principalement sur l'acquisition plutôt que la fidélisation.
            </p>
            <p style='margin: 0;'>
                <strong>🛍️ Panier moyen</strong> : Relativement stable autour de <strong>200-220 R$</strong>, avec quelques 
                pics en décembre. La croissance YoY (barres grises) est faible, suggérant que l'augmentation du CA provient 
                du volume de commandes plutôt que de la valeur par transaction.
            </p>
        </div>
        <div style='margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #93c5fd; color: #1e40af; font-size: 0.9rem;'>
            <strong>🎯 Recommandations :</strong> 
            Concentrer les efforts sur la <strong>fidélisation client</strong> (programme de fidélité, email marketing) 
            et l'<strong>augmentation du panier moyen</strong> (cross-selling, bundles) pour optimiser la rentabilité.
        </div>
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# PAGE: VENTES
# ============================================================================

elif page == "💰 Ventes":
    
    st.markdown('<h2 class="section-header">💰 Analyse des Ventes</h2>', unsafe_allow_html=True)
    
    # Choix de la période
    period = st.radio("Période d'analyse", ["Quotidien", "Mensuel", "Annuel"], horizontal=True)
    
    if period == "Quotidien":
        st.subheader("📅 CA Quotidien (90 derniers jours)")
        df = queries.get_ca_daily()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(
                df,
                x='date',
                y='ca_total',
                markers=True,
                labels={'date': 'Date', 'ca_total': 'CA (R$)'},
                title="Évolution CA Quotidien"
            )
            fig.update_traces(line_color='#667eea', line_width=2)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.line(
                df,
                x='date',
                y='nb_commandes',
                markers=True,
                labels={'date': 'Date', 'nb_commandes': 'Nombre'},
                title="Nombre de Commandes"
            )
            fig.update_traces(line_color='#f39c12', line_width=2)
            st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(df, use_container_width=True, height=300)
    
    elif period == "Mensuel":
        st.subheader("📆 CA Mensuel avec Évolution")
        df = queries.get_ca_monthly()
        
        # Bouton export
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 4])
        with col_btn1:
            export_to_csv(df, "ca_mensuel.csv", "📥 Export CSV", key="export_ca_mensuel")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=df['month'],
                y=df['ca'],
                name='CA',
                marker_color='#667eea'
            ))
            fig.update_layout(
                title="CA Mensuel",
                xaxis_title="Mois",
                yaxis_title="CA (R$)"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Filtrer les valeurs nulles et aberrantes
            df_evolution = df.dropna(subset=['evolution_pct'])
            df_evolution = df_evolution[df_evolution['evolution_pct'].abs() < 200]  # Enlever les valeurs > 200%
            
            fig = px.line(
                df_evolution,
                x='month',
                y='evolution_pct',
                markers=True,
                labels={'month': 'Mois', 'evolution_pct': 'Évolution (%)'},
                title="Évolution CA vs Mois Précédent"
            )
            fig.update_traces(
                line_color='#3b82f6', 
                marker=dict(size=8),
                hovertemplate='%{x}<br>%{y:.1f}%<extra></extra>'
            )
            fig.add_hline(y=0, line_dash="dash", line_color="red", opacity=0.5)
            fig.update_layout(
                yaxis_title="Évolution (%)",
                yaxis=dict(ticksuffix="%")
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(df, use_container_width=True, height=300)
    
    else:  # Annuel
        st.subheader("📊 CA Annuel")
        df = queries.get_ca_yearly()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                df,
                x='year',
                y='ca',
                color='ca',
                color_continuous_scale='Viridis',
                labels={'year': 'Année', 'ca': 'CA (R$)'},
                title="CA par Année"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                df,
                x='year',
                y='nb_commandes',
                color='nb_commandes',
                color_continuous_scale='Blues',
                labels={'year': 'Année', 'nb_commandes': 'Commandes'},
                title="Commandes par Année"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(df, use_container_width=True)
    
    st.markdown("---")
    
    # Top Produits
    st.subheader("🏆 Top Produits par Catégorie")
    
    top_n = st.slider("Nombre de catégories à afficher", 5, 20, 10)
    df_top = queries.get_top_products(top_n)
    
    # Bouton export
    col_exp1, col_exp2 = st.columns([1, 5])
    with col_exp1:
        export_to_csv(df_top, f"top_{top_n}_produits.csv", "📥 Export", key="export_top_produits")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            df_top,
            x='ca_total',
            y='categorie',
            orientation='h',
            color='ca_total',
            color_continuous_scale='Turbo',
            labels={'ca_total': 'CA Total (R$)', 'categorie': 'Catégorie'},
            title=f"Top {top_n} Catégories par CA"
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.scatter(
            df_top,
            x='quantite_totale',
            y='ca_total',
            size='nb_commandes',
            color='prix_moyen',
            hover_name='categorie',
            labels={
                'quantite_totale': 'Quantité Totale',
                'ca_total': 'CA Total (R$)',
                'prix_moyen': 'Prix Moyen (R$)'
            },
            title="Volume vs CA (taille = nb commandes)"
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    st.dataframe(df_top, use_container_width=True)

# ============================================================================
# PAGE: CLIENTS
# ============================================================================

elif page == "👥 Clients":
    
    st.markdown('<h2 class="section-header">👥 Analyse Clients</h2>', unsafe_allow_html=True)
    
    # Acquisition avec métriques clés
    col_header, col_filter = st.columns([3, 1])
    
    with col_header:
        st.subheader("📈 Acquisition Clients")
    
    with col_filter:
        df_acq = queries.get_customer_acquisition()
        df_acq['year'] = pd.to_datetime(df_acq['month']).dt.year
        df_acq['month_name'] = pd.to_datetime(df_acq['month']).dt.strftime('%b %Y')
        
        available_years = sorted(df_acq['year'].unique(), reverse=True)
        selected_year = st.selectbox(
            "📅 Année",
            options=['Toutes les années'] + list(available_years),
            index=0,
            label_visibility="collapsed"
        )
    
    # Filtrer les données selon l'année sélectionnée
    if selected_year != 'Toutes les années':
        df_acq_filtered = df_acq[df_acq['year'] == selected_year].copy()
    else:
        df_acq_filtered = df_acq.copy()
    
    # Calcul du taux de récurrence
    df_acq_filtered['recurrence_rate'] = (df_acq_filtered['recurring_customers'] / df_acq_filtered['total_customers'] * 100).round(2)
    
    # Bouton export
    col_exp1, col_exp2 = st.columns([1, 5])
    with col_exp1:
        export_to_csv(df_acq_filtered, f"acquisition_clients_{selected_year}.csv", "📥 Export", key="export_acq_clients")
    
    # KPIs en haut (basés sur les données filtrées)
    latest = df_acq_filtered.iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Clients (dernier mois)",
            f"{latest['total_customers']:,}",
            delta=None
        )
    
    with col2:
        st.metric(
            "Nouveaux Clients",
            f"{latest['new_customers']:,}",
            delta=f"{(latest['new_customers']/latest['total_customers']*100):.1f}%"
        )
    
    with col3:
        st.metric(
            "Clients Récurrents",
            f"{latest['recurring_customers']:,}",
            delta=f"{latest['recurrence_rate']:.2f}%",
            delta_color="off"
        )
    
    with col4:
        avg_recurrence = df_acq_filtered['recurrence_rate'].mean()
        st.metric(
            "Taux Moyen Récurrence",
            f"{avg_recurrence:.2f}%",
            delta="⚠️ Critique" if avg_recurrence < 5 else "✅ Bon",
            delta_color="inverse" if avg_recurrence < 5 else "normal"
        )
    
    # Alerte si taux de récurrence faible
    if avg_recurrence < 5:
        st.warning(
            f"⚠️ **Alerte Fidélisation** : Seulement {avg_recurrence:.1f}% des clients reviennent ! "
            f"97% des clients n'achètent qu'une seule fois. "
            f"Recommandation : Mettre en place des programmes de fidélisation (emails, coupons, cashback)."
        )
    
    # Graphiques côte à côte
    col1, col2 = st.columns(2)
    
    with col1:
        # Graphique avec DOUBLE AXE Y pour meilleure visibilité
        fig = go.Figure()
        
        # Axe Y principal : Nouveaux clients
        fig.add_trace(go.Bar(
            x=df_acq_filtered['month_name'],
            y=df_acq_filtered['new_customers'],
            name='Nouveaux clients',
            marker_color='#2ecc71',
            text=df_acq_filtered['new_customers'],
            texttemplate='%{text:,}',
            textposition='outside',
            yaxis='y'
        ))
        
        # Axe Y secondaire : Clients récurrents (échelle différente)
        fig.add_trace(go.Bar(
            x=df_acq_filtered['month_name'],
            y=df_acq_filtered['recurring_customers'],
            name='Clients récurrents',
            marker_color='#e74c3c',
            text=df_acq_filtered['recurring_customers'],
            texttemplate='%{text:,}',
            textposition='outside',
            yaxis='y2',
            opacity=0.8
        ))
        
        fig.update_layout(
            title=f"Volume Nouveaux vs Récurrents {f'({selected_year})' if selected_year != 'Toutes les années' else ''}",
            xaxis_title="Mois",
            xaxis=dict(tickangle=-45),  # Incliner les labels de mois
            yaxis=dict(
                title=dict(text="Nouveaux clients", font=dict(color='#2ecc71')),
                side='left',
                showgrid=True
            ),
            yaxis2=dict(
                title=dict(text="Clients récurrents", font=dict(color='#e74c3c')),
                overlaying='y',
                side='right',
                showgrid=False,
                range=[0, max(df_acq_filtered['recurring_customers']) * 1.3]
            ),
            height=500,
            margin=dict(b=100),  # Plus de marge en bas pour les labels inclinés
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            hovermode='x unified',
            annotations=[
                dict(
                    text="💡 Double axe Y : échelles différentes pour mieux voir les récurrents",
                    xref="paper", yref="paper",
                    x=0.5, y=-0.22,
                    showarrow=False,
                    font=dict(size=9, color="gray"),
                    xanchor='center'
                )
            ]
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Graphique : Taux de récurrence avec tendance
        fig = go.Figure()
        
        # Barres pour le nombre absolu
        fig.add_trace(go.Bar(
            x=df_acq_filtered['month_name'],
            y=df_acq_filtered['recurring_customers'],
            name='Clients récurrents (nb)',
            marker_color='#3498db',
            yaxis='y',
            opacity=0.7
        ))
        
        # Ligne pour le taux avec tendance
        fig.add_trace(go.Scatter(
            x=df_acq_filtered['month_name'],
            y=df_acq_filtered['recurrence_rate'],
            name='Taux de récurrence (%)',
            line=dict(color='#e74c3c', width=3),
            marker=dict(size=10, symbol='diamond'),
            yaxis='y2',
            mode='lines+markers'
        ))
        
        # Ligne horizontale pour le seuil de 5%
        fig.add_hline(
            y=5,
            line_dash="dot",
            line_color="orange",
            annotation_text="Seuil critique 5%",
            annotation_position="left"
        )
        
        fig.update_layout(
            title=f"Évolution Récurrents & Taux {f'({selected_year})' if selected_year != 'Toutes les années' else ''}",
            xaxis=dict(
                title="Mois",
                tickangle=-45
            ),
            yaxis=dict(
                title=dict(text="Nombre de clients récurrents", font=dict(color='#3498db')),
                tickfont=dict(color='#3498db')
            ),
            yaxis2=dict(
                title=dict(text="Taux de récurrence (%)", font=dict(color='#e74c3c')),
                tickfont=dict(color='#e74c3c'),
                overlaying='y',
                side='right',
                range=[0, max(df_acq_filtered['recurrence_rate']) * 1.3]
            ),
            height=500,
            margin=dict(b=100),
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Tableau de données filtré
    st.dataframe(
        df_acq_filtered[['month_name', 'total_customers', 'new_customers', 'recurring_customers', 'recurrence_rate']]
        .rename(columns={
            'month_name': 'Mois',
            'total_customers': 'Total',
            'new_customers': 'Nouveaux',
            'recurring_customers': 'Récurrents',
            'recurrence_rate': 'Taux (%)'
        }),
        use_container_width=True,
        height=300
    )
    
    # Analyse contextuelle
    avg_recurrence = df_acq_filtered['recurrence_rate'].mean()
    total_new = df_acq_filtered['new_customers'].sum()
    total_recurring = df_acq_filtered['recurring_customers'].sum()
    recurrence_trend = "croissante" if df_acq_filtered['recurrence_rate'].iloc[0] > df_acq_filtered['recurrence_rate'].iloc[-1] else "décroissante"
    
    # Préparer les textes conditionnels en dehors du f-string
    year_suffix = f"({selected_year})" if selected_year != 'Toutes les années' else ""
    recurrence_status = '<span style="color: #dc2626; font-weight: bold;">🚨 CRITIQUE</span> : Très en dessous du seuil de 5%. La rétention client est extrêmement faible.' if avg_recurrence < 5 else '<span style="color: #f59e0b; font-weight: bold;">⚠️ FAIBLE</span> : En dessous des standards e-commerce (15-20%).'
    trend_comment = 'indiquant une amélioration progressive des efforts de fidélisation.' if recurrence_trend == 'croissante' else "suggérant un besoin urgent d'actions de rétention."
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); 
                padding: 1.5rem; 
                border-radius: 10px; 
                border-left: 5px solid #f59e0b;
                margin: 1.5rem 0;'>
        <h4 style='margin: 0 0 1rem 0; color: #92400e;'>💡 Analyse Acquisition {year_suffix}</h4>
        <div style='color: #78350f; line-height: 1.6;'>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>📊 Répartition :</strong> Sur la période, <strong>{total_new:,} nouveaux clients</strong> ont été acquis 
                contre seulement <strong>{total_recurring:,} récurrents</strong> ({(total_recurring/(total_new+total_recurring)*100):.1f}% du total).
            </p>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>📉 Taux de récurrence moyen : {avg_recurrence:.2f}%</strong> - 
                {recurrence_status}
            </p>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>📈 Tendance :</strong> Le taux est <strong>{recurrence_trend}</strong> sur la période, 
                {trend_comment}
            </p>
            <p style='margin: 0;'>
                <strong>💰 Impact business :</strong> Un modèle basé sur l'acquisition coûte <strong>5 à 7× plus cher</strong> 
                qu'un modèle de fidélisation. Le CAC (coût d'acquisition client) doit être compensé par la LTV.
            </p>
        </div>
        <div style='margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #fbbf24; color: #92400e; font-size: 0.9rem;'>
            <strong>🎯 Actions prioritaires :</strong> 
            Programme de fidélité, emails post-achat J+30, offres de bienvenue pour 2ème commande, personnalisation.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Panier moyen
    st.subheader("🛍️ Analyse Panier Moyen")
    df_basket = queries.get_average_basket()
    
    # KPIs du dernier mois
    latest_basket = df_basket.iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Panier Moyen",
            f"{latest_basket['panier_moyen']:.2f} R$",
            delta=None
        )
    
    with col2:
        st.metric(
            "Panier Min",
            f"{latest_basket['panier_min']:.2f} R$",
            delta=None
        )
    
    with col3:
        st.metric(
            "Panier Max",
            f"{latest_basket['panier_max']:,.0f} R$",
            delta=None,
            help="⚠️ Commande exceptionnelle (outlier)"
        )
    
    with col4:
        st.metric(
            "Nb Commandes",
            f"{latest_basket['nb_commandes']:,}",
            delta=None
        )
    
    # Graphiques côte à côte
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_basket['month'],
            y=df_basket['panier_moyen'],
            mode='lines+markers',
            name='Panier moyen',
            line=dict(color='#9b59b6', width=3),
            marker=dict(size=8),
            fill='tozeroy',
            fillcolor='rgba(155, 89, 182, 0.1)'
        ))
        fig.update_layout(
            title="Évolution Panier Moyen Mensuel",
            xaxis=dict(title="Mois", tickangle=-45),
            yaxis_title="Montant (R$)",
            height=400,
            margin=dict(b=80)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            df_basket.head(12),
            x='month',
            y='nb_commandes',
            color='panier_moyen',
            color_continuous_scale='Viridis',
            labels={'month': 'Mois', 'nb_commandes': 'Commandes', 'panier_moyen': 'Panier Moyen (R$)'},
            title="Nombre de Commandes"
        )
        fig.update_layout(
            height=400,
            xaxis=dict(tickangle=-45),
            margin=dict(b=80)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Tableau de données (collapsible pour éviter surcharge)
    with st.expander("📊 Voir le détail des données"):
        st.dataframe(df_basket, use_container_width=True, height=300)
    
    # Analyse du panier moyen
    avg_basket_period = df_basket['panier_moyen'].mean()
    max_basket_month = df_basket.loc[df_basket['panier_moyen'].idxmax()]
    min_basket_month = df_basket.loc[df_basket['panier_moyen'].idxmin()]
    basket_volatility = df_basket['panier_moyen'].std()
    
    # Préparer les textes conditionnels en dehors du f-string
    volatility_comment = 'Ce montant est relativement stable, ce qui est positif pour la prévisibilité du CA.' if basket_volatility < 20 else "On observe une volatilité importante, suggérant des comportements d'achat variables."
    
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%); 
                padding: 1.5rem; 
                border-radius: 10px; 
                border-left: 5px solid #6366f1;
                margin: 1.5rem 0;'>
        <h4 style='margin: 0 0 1rem 0; color: #3730a3;'>💡 Analyse Panier Moyen</h4>
        <div style='color: #312e81; line-height: 1.6;'>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>💰 Panier moyen période :</strong> <strong>{avg_basket_period:.2f} R$</strong>. 
                {volatility_comment}
            </p>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>📈 Pic :</strong> {max_basket_month['panier_moyen']:.2f} R$ en {max_basket_month['month']} 
                (probablement lié aux périodes promotionnelles ou fêtes de fin d'année).
            </p>
            <p style='margin: 0 0 0.8rem 0;'>
                <strong>📉 Creux :</strong> {min_basket_month['panier_moyen']:.2f} R$ en {min_basket_month['month']} 
                (période creuse typique du e-commerce).
            </p>
            <p style='margin: 0;'>
                <strong>🎯 Potentiel d'amélioration :</strong> Avec un panier moyen de ~{avg_basket_period:.0f} R$, 
                une augmentation de <strong>10%</strong> (via cross-sell/up-sell) générerait <strong>+{avg_basket_period*0.1:.0f} R$ par transaction</strong>.
            </p>
        </div>
        <div style='margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #a5b4fc; color: #3730a3; font-size: 0.9rem;'>
            <strong>🚀 Leviers :</strong> 
            Bundles produits, livraison gratuite au-delà de X R$, recommandations personnalisées, vente incitative au panier.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Analyse RFM
    st.subheader("🎯 Analyse RFM (Recency, Frequency, Monetary)")
    
    df_rfm_summary = queries.get_rfm_segments_summary()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(
            df_rfm_summary,
            values='nb_customers',
            names='segment',
            title="Distribution des Segments RFM",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            df_rfm_summary,
            x='segment',
            y='total_revenue',
            color='avg_monetary',
            color_continuous_scale='RdYlGn',
            labels={'segment': 'Segment', 'total_revenue': 'Revenue Total (R$)', 'avg_monetary': 'Monetary Moyen'},
            title="Revenue par Segment"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    st.dataframe(df_rfm_summary, use_container_width=True)
    
    with st.expander("📊 Voir l'analyse RFM détaillée"):
        df_rfm = queries.get_rfm_analysis()
        st.dataframe(df_rfm, use_container_width=True, height=400)

# ============================================================================
# PAGE: COHORTES
# ============================================================================

elif page == "📊 Cohortes":
    
    st.markdown('<h2 class="section-header">📊 Analyse de Cohortes</h2>', unsafe_allow_html=True)
    
    # Rétention
    st.subheader("🔄 Analyse de Rétention")
    
    # Explication du concept
    with st.expander("❓ C'est quoi l'Analyse de Rétention par Cohorte ?", expanded=False):
        st.markdown("""
        ### 📚 Définitions
        
        **Rétention** : Pourcentage de clients d'une cohorte qui reviennent acheter après un certain temps.
        - *Exemple* : Cohorte Jan 2018 a 100 clients au mois 0
        - Au mois 1 (février), 15 reviennent → **Rétention mois 1 = 15%**
        - Au mois 2 (mars), 8 reviennent → **Rétention mois 2 = 8%**
        
        **Heatmap (carte de chaleur)** : Chaque cellule montre le % de clients qui reviennent.
        - 🟢 **Vert foncé** = Haute rétention (bon signe !)
        - 🟢 **Vert clair** = Faible rétention (clients perdus)
        
        ### 💡 Comment lire la Heatmap ?
        
        ```
        📊 Exemple visuel :
        ┌──────────────┬───────┬───────┬───────┬───────┐
        │ Cohorte      │ Mois 0│ Mois 1│ Mois 2│ Mois 3│
        ├──────────────┼───────┼───────┼───────┼───────┤
        │ Jan 2018     │ 100%  │  15%  │   8%  │   5%  │ ← 95% abandonnent !
        │ Fév 2018     │ 100%  │  12%  │   6%  │   -   │
        │ Mar 2018     │ 100%  │  18%  │   -   │   -   │ ← Cohorte récente
        └──────────────┴───────┴───────┴───────┴───────┘
        ```
        
        - **Ligne horizontale** : Suivi d'une cohorte dans le temps
        - **Colonne verticale** : Comparaison entre cohortes au même moment
        - **Diagonale** : Cases vides = pas encore assez de recul temporel
        
        ### 🔍 Interprétation pour Olist
        
        **Si vous voyez beaucoup de vert clair (2-5%)** :
        - ⚠️ **Problème critique** : Les clients n'achètent qu'une seule fois
        - 💡 **Actions recommandées** :
          - Programme de fidélité avec réductions
          - Email marketing ciblé après 30 jours
          - Recommandations personnalisées
          - Offres de bienvenue pour 2ème achat
        
        **Benchmark e-commerce** :
        - Rétention mois 1 > 20% = ✅ Excellent
        - Rétention mois 1 = 10-20% = 🟡 Acceptable
        - Rétention mois 1 < 10% = 🔴 Critique (cas Olist avec ~3%)
        
        **Objectif à viser** : Passer de 3% à au moins 15% sur le mois 1
        """)
    
    df_cohort = queries.get_cohort_retention()
    
    # Bouton export
    col_exp1, col_exp2 = st.columns([1, 5])
    with col_exp1:
        export_to_csv(df_cohort, "cohort_retention.csv", "📥 Export", key="export_cohort_retention")
    
    # Créer la matrice de rétention
    cohort_pivot = df_cohort.pivot_table(
        index='cohort_month',
        columns='months_since_first',
        values='nb_customers',
        fill_value=0
    )
    
    # Vérifier si on a des données
    if not cohort_pivot.empty and cohort_pivot.shape[1] > 0:
        # Calculer les taux de rétention en %
        cohort_size = cohort_pivot.iloc[:, 0]
        retention_matrix = cohort_pivot.divide(cohort_size, axis=0) * 100
        
        # KPIs de rétention
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Rétention moyenne mois 1 (si disponible)
            if 1 in retention_matrix.columns:
                month1_retention = retention_matrix[1].mean()
                st.metric(
                    "Rétention Mois 1",
                    f"{month1_retention:.2f}%",
                    delta=None,
                    help="% de clients qui reviennent 1 mois après leur 1ère commande"
                )
            else:
                st.metric("Rétention Mois 1", "N/A")
        
        with col2:
            # Rétention moyenne mois 3 (si disponible)
            if 3 in retention_matrix.columns:
                month3_retention = retention_matrix[3].mean()
                st.metric(
                    "Rétention Mois 3",
                    f"{month3_retention:.2f}%",
                    delta=None,
                    help="% de clients encore actifs après 3 mois"
                )
            else:
                st.metric("Rétention Mois 3", "N/A")
        
        with col3:
            # Meilleure cohorte
            if 1 in retention_matrix.columns:
                best_cohort = retention_matrix[1].idxmax()
                best_value = retention_matrix[1].max()
                st.metric(
                    "Meilleure Cohorte",
                    f"{best_cohort}",
                    delta=f"{best_value:.2f}%",
                    help="Cohorte avec la meilleure rétention au mois 1"
                )
            else:
                st.metric("Meilleure Cohorte", "N/A")
        
        with col4:
            st.metric(
                "Total Cohortes",
                f"{len(retention_matrix)}",
                delta=None
            )
        
        # Alerte si rétention critique
        if 1 in retention_matrix.columns and retention_matrix[1].mean() < 5:
            st.error("""
            🚨 **ALERTE RÉTENTION CRITIQUE** : Moins de 5% des clients reviennent !
            
            **Actions urgentes recommandées** :
            - 💌 Email de relance 7 jours après 1ère commande
            - 🎁 Code promo -15% pour 2ème achat
            - ⭐ Programme de fidélité avec points
            """)
        
        fig = px.imshow(
            retention_matrix,
            labels=dict(x="Mois depuis première commande", y="Cohorte", color="Rétention (%)"),
            x=retention_matrix.columns,
            y=retention_matrix.index,
            color_continuous_scale='Greens',
            aspect='auto',
            title="Heatmap de Rétention par Cohorte (plus c'est vert, mieux c'est !)"
        )
        fig.update_layout(
            height=600,
            annotations=[
                dict(
                    text="💡 Lecture : Chaque ligne = suivi d'une cohorte. Chaque colonne = nombre de mois écoulés depuis la 1ère commande.",
                    xref="paper", yref="paper",
                    x=0.5, y=-0.08,
                    showarrow=False,
                    font=dict(size=11, color='gray'),
                    xanchor='center'
                )
            ],
            margin=dict(b=80)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        with st.expander("📋 Voir les données brutes (% de rétention)"):
            st.dataframe(retention_matrix.style.background_gradient(cmap='Greens'), use_container_width=True)
        
        # Analyse contextuelle de la rétention
        if 1 in retention_matrix.columns:
            retention_m1 = retention_matrix[1].mean()
            retention_m3 = retention_matrix[3].mean() if 3 in retention_matrix.columns else None
            best_cohort_m1 = retention_matrix[1].idxmax()
            worst_cohort_m1 = retention_matrix[1].idxmin()
            
            # Préparer les textes conditionnels en dehors du f-string
            retention_status = '<span style="color: #dc2626; font-weight: bold;">🚨 ALARMANT</span> : Moins de 5% des clients reviennent après leur 1ère commande. C\'est un modèle à usage unique typique.' if retention_m1 < 5 else '<span style="color: #f59e0b;">⚠️ FAIBLE</span> : En dessous des standards (15-25% pour l\'e-commerce).'
            retention_m3_text = f'<p style="margin: 0 0 0.8rem 0;"><strong>📌 Mois 3 : {retention_m3:.2f}%</strong> - La chute continue, avec seulement ~{retention_m3:.0f}% de clients actifs 3 mois après.</p>' if retention_m3 else ''
            
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, #fce7f3 0%, #fbcfe8 100%); 
                        padding: 1.5rem; 
                        border-radius: 10px; 
                        border-left: 5px solid #ec4899;
                        margin: 1.5rem 0;'>
                <h4 style='margin: 0 0 1rem 0; color: #831843;'>💡 Analyse Rétention par Cohorte</h4>
                <div style='color: #831843; line-height: 1.6;'>
                    <p style='margin: 0 0 0.8rem 0;'>
                        <strong>📊 Rétention Mois 1 (moyenne) : {retention_m1:.2f}%</strong> - 
                        {retention_status}
                    </p>
                    {retention_m3_text}
                    <p style='margin: 0 0 0.8rem 0;'>
                        <strong>🏆 Meilleure cohorte :</strong> <strong>{best_cohort_m1}</strong> ({retention_matrix.loc[best_cohort_m1, 1]:.2f}%) - 
                        À analyser pour comprendre ce qui a fonctionné (campagne spéciale ? produits ? saison ?).
                    </p>
                    <p style='margin: 0 0 0.8rem 0;'>
                        <strong>📉 Pire cohorte :</strong> {worst_cohort_m1} ({retention_matrix.loc[worst_cohort_m1, 1]:.2f}%) - 
                        Identifier les facteurs négatifs (période creuse ? qualité produits ? SAV ?).
                    </p>
                    <p style='margin: 0;'>
                        <strong>💸 Impact financier :</strong> Avec une LTV de ~150 R$, améliorer la rétention de 3% à 15% 
                        <strong>multiplie la LTV par 5</strong> (150 R$ → 750 R$) et rend le business soutenable.
                    </p>
                </div>
                <div style='margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #f9a8d4; color: #831843; font-size: 0.9rem;'>
                    <strong>🎯 Plan d'action 90 jours :</strong> 
                    Email J+7 (+10% coupon), relance J+30 (recommandations), programme fidélité, notification stock produits vus.
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.warning("⚠️ Aucune donnée de rétention disponible. Vérifiez que vous avez des clients avec plusieurs commandes.")
    
    st.markdown("---")
    
    # LTV par cohorte
    st.subheader("💎 Lifetime Value (LTV) par Cohorte")
    
    # Explication du concept
    with st.expander("❓ C'est quoi la LTV par Cohorte ?", expanded=False):
        st.markdown("""
        ### 📚 Définitions
        
        **LTV (Lifetime Value)** : La valeur totale qu'un client génère durant toute sa "vie" avec l'entreprise.
        - *Exemple* : Un client achète 3 fois (150 R$, 200 R$, 100 R$) → **LTV = 450 R$**
        
        **Cohorte** : Groupe de clients ayant fait leur **première commande le même mois**.
        - *Exemple* : Cohorte Jan 2018 = tous les clients qui ont démarré en janvier 2018
        
        ### 💡 Pourquoi c'est important ?
        
        1. **Comparer la qualité des acquisitions** : Les clients de décembre 2017 valent-ils autant que ceux de janvier 2018 ?
        2. **Calculer le budget marketing acceptable** : Si LTV = 150 R$, ne pas dépenser 200 R$ pour acquérir 1 client !
        3. **Détecter les problèmes de rétention** : Une LTV faible = les clients ne reviennent pas
        
        ### 🔍 Interprétation pour Olist
        
        Avec **97% de clients à achat unique**, la LTV moyenne est proche du panier moyen (~150 R$).
        Les cohortes avec une LTV > 200 R$ indiquent une meilleure fidélisation.
        """)
    
    df_ltv = queries.get_cohort_ltv()
    
    # KPIs en haut
    if not df_ltv.empty:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "LTV Moyen Global",
                f"{df_ltv['avg_ltv'].mean():.2f} R$",
                delta=None
            )
        
        with col2:
            best_cohort = df_ltv.loc[df_ltv['avg_ltv'].idxmax()]
            st.metric(
                "Meilleure Cohorte",
                f"{best_cohort['cohort_month']}",
                delta=f"{best_cohort['avg_ltv']:.2f} R$"
            )
        
        with col3:
            st.metric(
                "Commandes/Client Moy",
                f"{df_ltv['avg_orders_per_customer'].mean():.2f}",
                delta=None
            )
        
        with col4:
            st.metric(
                "Total Cohortes",
                f"{len(df_ltv):,}",
                delta=None
            )
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_ltv['cohort_month'],
            y=df_ltv['avg_ltv'],
            name='LTV Moyen',
            marker_color='#667eea'
        ))
        fig.update_layout(
            title="LTV Moyen par Cohorte",
            xaxis=dict(title="Cohorte", tickangle=-45),
            yaxis_title="LTV Moyen (R$)",
            height=400,
            margin=dict(b=100)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.scatter(
            df_ltv,
            x='cohort_size',
            y='avg_ltv',
            size='total_cohort_revenue',
            color='avg_orders_per_customer',
            hover_name='cohort_month',
            labels={
                'cohort_size': 'Taille Cohorte',
                'avg_ltv': 'LTV Moyen (R$)',
                'avg_orders_per_customer': 'Commandes / Client'
            },
            title="LTV vs Taille Cohorte (bulles = revenue total)",
            color_continuous_scale='Viridis'
        )
        fig.update_layout(
            height=400,
            annotations=[
                dict(
                    text="💡 Cherchez les bulles en haut à gauche : petites cohortes mais haute LTV",
                    xref="paper", yref="paper",
                    x=0.5, y=-0.15,
                    showarrow=False,
                    font=dict(size=10, color='gray'),
                    xanchor='center'
                )
            ],
            margin=dict(b=80)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Tableau de données (collapsible)
    with st.expander("📊 Voir le détail des cohortes"):
        st.dataframe(df_ltv, use_container_width=True, height=300)
    
    st.markdown("---")
    
    # Analyse temporelle
    st.subheader("📈 Évolution LTV dans le Temps")
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_ltv['cohort_month'],
        y=df_ltv['avg_ltv'],
        mode='lines+markers',
        name='LTV Moyen',
        line=dict(color='#2ecc71', width=3),
        marker=dict(size=10),
        fill='tozeroy',
        fillcolor='rgba(46, 204, 113, 0.1)'
    ))
    
    # Ligne de référence (médiane)
    median_ltv = df_ltv['avg_ltv'].median()
    fig.add_hline(
        y=median_ltv, 
        line_dash="dot", 
        line_color="orange",
        annotation_text=f"Médiane: {median_ltv:.2f} R$",
        annotation_position="right"
    )
    
    fig.update_layout(
        xaxis=dict(title="Cohorte", tickangle=-45),
        yaxis_title="LTV (R$)",
        hovermode='x unified',
        height=450,
        margin=dict(b=100),
        annotations=[
            dict(
                text="📉 Tendance générale : les cohortes récentes ont souvent une LTV plus faible (moins de temps pour racheter)",
                xref="paper", yref="paper",
                x=0.5, y=-0.22,
                showarrow=False,
                font=dict(size=10, color='gray'),
                xanchor='center'
            )
        ]
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Analyse LTV contextuelle
    if not df_ltv.empty:
        avg_ltv_global = df_ltv['avg_ltv'].mean()
        median_ltv = df_ltv['avg_ltv'].median()
        best_ltv_cohort = df_ltv.loc[df_ltv['avg_ltv'].idxmax()]
        df_basket_avg = queries.get_average_basket()
        avg_basket_global = df_basket_avg['panier_moyen'].mean() if not df_basket_avg.empty else 156
        ratio_ltv_basket = avg_ltv_global / avg_basket_global
        
        # Préparer les textes conditionnels en dehors du f-string
        ltv_ratio_comment = "Proche de 1× = la majorité des clients n'achètent qu'une fois." if ratio_ltv_basket < 1.3 else 'Un ratio > 1.5× indiquerait une fidélisation correcte.'
        
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #ddd6fe 0%, #c4b5fd 100%); 
                    padding: 1.5rem; 
                    border-radius: 10px; 
                    border-left: 5px solid #8b5cf6;
                    margin: 1.5rem 0;'>
            <h4 style='margin: 0 0 1rem 0; color: #5b21b6;'>💡 Analyse Lifetime Value (LTV)</h4>
            <div style='color: #5b21b6; line-height: 1.6;'>
                <p style='margin: 0 0 0.8rem 0;'>
                    <strong>💰 LTV moyen : {avg_ltv_global:.2f} R$</strong> (médiane : {median_ltv:.2f} R$) - 
                    Cela représente <strong>{ratio_ltv_basket:.2f}× le panier moyen</strong>. 
                    {ltv_ratio_comment}
                </p>
                <p style='margin: 0 0 0.8rem 0;'>
                    <strong>🏆 Cohorte champion :</strong> <strong>{best_ltv_cohort['cohort_month']}</strong> avec {best_ltv_cohort['avg_ltv']:.2f} R$ - 
                    Ces clients ont généré {best_ltv_cohort['total_cohort_revenue']:,.0f} R$ au total sur {best_ltv_cohort['cohort_size']:,} clients.
                </p>
                <p style='margin: 0 0 0.8rem 0;'>
                    <strong>📉 Tendance temporelle :</strong> Les cohortes récentes ont souvent une LTV plus faible 
                    (effet mécanique : moins de temps pour racheter). Surveillez l'évolution des cohortes anciennes.
                </p>
                <p style='margin: 0;'>
                    <strong>🎯 CAC max acceptable :</strong> Avec une LTV de {avg_ltv_global:.0f} R$, ne pas dépenser plus de 
                    <strong>{avg_ltv_global * 0.3:.0f} R$</strong> par client (règle 30% LTV) pour rester rentable.
                </p>
            </div>
            <div style='margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #c4b5fd; color: #5b21b6; font-size: 0.9rem;'>
                <strong>🚀 Objectif 2026 :</strong> 
                Augmenter la LTV de 50% ({avg_ltv_global:.0f} R$ → {avg_ltv_global*1.5:.0f} R$) via rétention = +{(avg_ltv_global*0.5)*len(df_ltv):.0f}k R$ par cohorte.
            </div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================================
# PAGE: PAIEMENTS
# ============================================================================

elif page == "💳 Paiements":
    
    st.markdown('<h2 class="section-header">💳 Analyse des Paiements</h2>', unsafe_allow_html=True)
    
    # Explication pédagogique
    with st.expander("❓ Pourquoi analyser les modes de paiement ?", expanded=False):
        st.markdown("""
        ### 💡 Importance de l'analyse des paiements
        
        **1. Optimisation des conversions** :
        - Proposer les modes préférés des clients augmente les ventes
        - Réduire les échecs de paiement = moins d'abandons
        
        **2. Gestion de trésorerie** :
        - Boleto = paiement différé (délai 1-3 jours)
        - Carte de crédit = paiement immédiat mais frais plus élevés
        
        **3. Insights clients** :
        - Panier moyen varie selon le mode de paiement
        - Nombre de versements = indicateur de budget client
        
        **4. Risques & fraudes** :
        - Certains modes sont plus exposés (carte bancaire)
        - Monitoring des patterns anormaux
        """)
    
    # ========================================================================
    # SECTION: KPIs GLOBAUX
    # ========================================================================
    
    with st.spinner("⏳ Chargement des données de paiement..."):
        try:
            df_payments = queries.get_payment_types_distribution()
        except Exception as e:
            st.error(f"Erreur lors du chargement des types de paiement: {e}")
            st.stop()
    
    # Bouton export
    col_exp1, col_exp2 = st.columns([1, 5])
    with col_exp1:
        export_to_csv(df_payments, "paiements_distribution.csv", "📥 Export", key="export_paiements")
    
    # KPIs en haut
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_ca = df_payments['ca_total'].sum()
        # Format compact : 15.4M au lieu de 15,422,462
        ca_display = f"{total_ca/1e6:.1f}M R$" if total_ca >= 1e6 else f"{total_ca/1e3:.1f}k R$"
        st.metric(
            "CA Total Paiements",
            ca_display,
            delta=None
        )
    
    with col2:
        total_orders = df_payments['nb_orders'].sum()
        # Format compact : 98.7k au lieu de 98,659
        orders_display = f"{total_orders/1e3:.1f}k" if total_orders >= 1e3 else f"{total_orders:,}"
        st.metric(
            "Total Transactions",
            orders_display,
            delta=None
        )
    
    with col3:
        dominant_type = df_payments.loc[df_payments['ca_total'].idxmax(), 'payment_type']
        dominant_pct = (df_payments['ca_total'].max() / total_ca * 100)
        st.metric(
            "Mode Dominant",
            f"{dominant_type}",
            delta=f"{dominant_pct:.1f}%",
            help="Mode de paiement générant le plus de CA"
        )
    
    with col4:
        avg_basket_all = (df_payments['ca_total'] / df_payments['nb_orders']).mean()
        st.metric(
            "Panier Moy Global",
            f"{avg_basket_all:.0f} R$",
            delta=None
        )
    
    st.markdown("---")
    
    # ========================================================================
    # SECTION: TYPES DE PAIEMENT
    # ========================================================================
    
    st.subheader("💳 Distribution des Types de Paiement")
    
    col1, col2, col3 = st.columns([1.5, 1.5, 1])
    
    with col1:
        # Graphique en donut amélioré
        fig = go.Figure(data=[go.Pie(
            labels=df_payments['payment_type'],
            values=df_payments['ca_total'],
            hole=.5,
            marker=dict(
                colors=[PAYMENT_COLORS.get(t, COLORS["gray"]) for t in df_payments['payment_type']],
                line=dict(color='#1f2937', width=2)
            ),
            textinfo='label+percent',
            textfont=dict(size=14),
            hovertemplate='<b>%{label}</b><br>CA: R$ %{value:,.0f}<br>Part: %{percent}<br>Commandes: %{customdata:,}<extra></extra>',
            customdata=df_payments['nb_orders']
        )])
        fig.update_layout(
            title=dict(
                text="Répartition du CA par Type",
                font=dict(size=16, color='white')
            ),
            height=450,
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=1.05
            ),
            annotations=[dict(
                text=f"<b>{total_ca/1e6:.1f}M R$</b><br>Total",
                x=0.5, y=0.5,
                font=dict(size=18, color='white'),
                showarrow=False
            )]
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Graphique en barres pour nb_orders
        fig_orders = go.Figure()
        fig_orders.add_trace(go.Bar(
            x=df_payments['payment_type'],
            y=df_payments['nb_orders'],
            marker=dict(
                color=[PAYMENT_COLORS.get(t, COLORS["gray"]) for t in df_payments['payment_type']],
                line=dict(color='#1f2937', width=1.5)
            ),
            text=[f"{v:,}" for v in df_payments['nb_orders']],
            textposition='outside',
            textfont=dict(size=13, color='white'),
            hovertemplate='<b>%{x}</b><br>Commandes: %{y:,}<extra></extra>'
        ))
        fig_orders.update_layout(
            title=dict(
                text="Nombre de Transactions",
                font=dict(size=16, color='white')
            ),
            height=450,
            showlegend=False,
            xaxis=dict(
                title="Type de Paiement",
                tickangle=-45
            ),
            yaxis_title="Nb Transactions",
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(b=100)
        )
        st.plotly_chart(fig_orders, use_container_width=True)
    
    with col3:
        st.markdown("### 📈 Métriques")
        
        # Carte pour chaque type de paiement
        for idx, row in df_payments.iterrows():
            pct = (row['ca_total'] / total_ca) * 100
            with st.container():
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, rgba(59, 130, 246, 0.1), rgba(249, 115, 22, 0.1)); 
                            padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid {'#3b82f6' if idx==0 else '#f97316' if idx==1 else '#10b981' if idx==2 else '#8b5cf6'};">
                    <h4 style="margin:0; color: white; font-size: 14px;">{'💳' if 'credit' in row['payment_type'] else '🧾' if 'boleto' in row['payment_type'] else '🎟️' if 'voucher' in row['payment_type'] else '💰'} {row['payment_type']}</h4>
                    <p style="margin:5px 0 0 0; color: #9ca3af; font-size: 12px;">
                        <b>{pct:.1f}%</b> · {row['nb_orders']:,} tx<br>
                        Panier: <b>{row['panier_moyen']:.2f} R$</b><br>
                        Versements: <b>{row['avg_installments']:.1f}x</b>
                    </p>
                </div>
                """, unsafe_allow_html=True)
    
    # Analyse contextuelle des paiements
    if not df_payments.empty:
        dominant_payment = df_payments.loc[df_payments['ca_total'].idxmax()]
        dominant_pct = (dominant_payment['ca_total'] / total_ca) * 100
        second_payment = df_payments.nlargest(2, 'ca_total').iloc[1]
        second_pct = (second_payment['ca_total'] / total_ca) * 100
        
        # Identifier le mode avec le meilleur panier moyen
        best_basket_payment = df_payments.loc[df_payments['panier_moyen'].idxmax()]
        
        # Calculer écart entre meilleur et pire panier
        panier_variance = df_payments['panier_moyen'].std()
        panier_range = df_payments['panier_moyen'].max() - df_payments['panier_moyen'].min()
        
        # Analyse des versements
        avg_installments_all = (df_payments['avg_installments'] * df_payments['nb_orders']).sum() / df_payments['nb_orders'].sum()
        
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%); 
                    padding: 1.5rem; 
                    border-radius: 10px; 
                    border-left: 5px solid #22c55e;
                    margin: 1.5rem 0;'>
            <h4 style='margin: 0 0 1rem 0; color: #166534;'>💡 Analyse des Modes de Paiement</h4>
            <div style='color: #166534; line-height: 1.6;'>
                <p style='margin: 0 0 0.8rem 0;'>
                    <strong>💳 Mode dominant : {dominant_payment['payment_type']}</strong> - 
                    Représente <strong>{dominant_pct:.1f}%</strong> du CA total ({dominant_payment['ca_total']/1e6:.1f}M R$) 
                    avec <strong>{dominant_payment['nb_orders']:,} transactions</strong>. 
                    Le 2ème mode ({second_payment['payment_type']}) pèse {second_pct:.1f}%.
                </p>
                <p style='margin: 0 0 0.8rem 0;'>
                    <strong>🏆 Meilleur panier moyen : {best_basket_payment['payment_type']}</strong> avec {best_basket_payment['panier_moyen']:.2f} R$ - 
                    {'Écart significatif' if panier_range > 50 else 'Écart modéré'} entre modes (variance: {panier_variance:.2f} R$). 
                    {'Cibler ce mode pour articles premium.' if best_basket_payment['panier_moyen'] > avg_basket_all * 1.2 else 'Paniers relativement homogènes.'}
                </p>
                <p style='margin: 0 0 0.8rem 0;'>
                    <strong>📊 Versements moyens : {avg_installments_all:.1f}x</strong> - 
                    {'Les clients fractionnent significativement leurs paiements' if avg_installments_all > 3 else 'La majorité paie en 1-2 fois'}, 
                    ce qui {'facilite les achats de montants élevés' if avg_installments_all > 3 else 'indique une préférence pour des paiements simples'}.
                </p>
                <p style='margin: 0;'>
                    <strong>🎯 Impact business :</strong> 
                    Optimiser les frais du mode dominant pourrait économiser {dominant_payment['ca_total'] * 0.02 / 1e3:.0f}k R$ 
                    (estimation -2% de frais). Promouvoir le mode à meilleur panier = +{(best_basket_payment['panier_moyen'] - avg_basket_all) * dominant_payment['nb_orders'] / 1e6:.1f}M R$ potentiel.
                </p>
            </div>
            <div style='margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #bbf7d0; color: #166534; font-size: 0.9rem;'>
                <strong>🚀 Recommandations :</strong> 
                1) Négocier tarifs avec processeurs du mode dominant, 
                2) A/B test mise en avant du mode à meilleur panier, 
                3) Analyser taux de conversion par mode (données UX nécessaires).
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # SECTION: ANALYSE COMPARATIVE
    # ========================================================================
    
    st.subheader("📊 Analyse Comparative des Modes de Paiement")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Graphique radar pour comparaison multi-critères
        st.markdown("#### 🎯 Profil des Modes de Paiement")

        # Normaliser les valeurs pour le radar (0-100)
        df_radar = df_payments.copy()
        df_radar['ca_norm'] = (df_radar['ca_total'] / df_radar['ca_total'].max()) * 100
        df_radar['orders_norm'] = (df_radar['nb_orders'] / df_radar['nb_orders'].max()) * 100
        df_radar['basket_norm'] = (df_radar['panier_moyen'] / df_radar['panier_moyen'].max()) * 100

        fig_radar = go.Figure()

        for idx, row in df_radar.head(4).iterrows():  # Top 4 modes
            fig_radar.add_trace(go.Scatterpolar(
                r=[row['ca_norm'], row['orders_norm'], row['basket_norm']],
                theta=['CA Total', 'Nb Transactions', 'Panier Moyen'],
                fill='toself',
                name=row['payment_type'],
                line=dict(color=PAYMENT_COLORS.get(row['payment_type'], COLORS["secondary"]), width=2)
            ))
        
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100])
            ),
            height=400,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_radar, use_container_width=True)
    
    with col2:
        # Graphique en barres horizontales groupées
        st.markdown("#### 💰 Panier Moyen & Versements")
        
        fig_compare = go.Figure()
        
        fig_compare.add_trace(go.Bar(
            name='Panier Moyen (R$)',
            y=df_payments['payment_type'],
            x=df_payments['panier_moyen'],
            orientation='h',
            marker=dict(color='#3b82f6'),
            text=[f"{v:.0f} R$" for v in df_payments['panier_moyen']],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Panier: R$ %{x:.2f}<extra></extra>'
        ))
        
        # Échelle secondaire pour les versements (multiplier par facteur pour visibilité)
        factor = df_payments['panier_moyen'].mean() / df_payments['avg_installments'].mean()
        fig_compare.add_trace(go.Bar(
            name='Versements (x)',
            y=df_payments['payment_type'],
            x=df_payments['avg_installments'] * factor,
            orientation='h',
            marker=dict(color='#f97316'),
            text=[f"{v:.1f}x" for v in df_payments['avg_installments']],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Versements: %{customdata:.1f}x<extra></extra>',
            customdata=df_payments['avg_installments']
        ))
        
        fig_compare.update_layout(
            barmode='group',
            height=400,
            xaxis_title="Valeur",
            yaxis_title="Mode de Paiement",
            legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5),
            hovermode='closest'
        )
        st.plotly_chart(fig_compare, use_container_width=True)
    
    st.markdown("---")
    
    # ========================================================================
    # SECTION: ÉVOLUTION TEMPORELLE
    # ========================================================================
    
    st.subheader("📅 Évolution Mensuelle des Paiements")
    
    with st.spinner("⏳ Chargement de l'évolution des paiements..."):
        try:
            df_payment_evol = queries.get_payment_evolution()
        except Exception as e:
            st.error(f"Erreur: {e}")
            st.stop()
    
    # Sélecteur de métrique
    col_metric, col_empty = st.columns([1, 3])
    with col_metric:
        metric_choice = st.selectbox(
            "Métrique à afficher",
            options=['CA Total (R$)', 'Nombre de Transactions'],
            index=0
        )
    
    fig = go.Figure()

    # Choisir la métrique selon la sélection
    y_column = 'ca_total' if metric_choice == 'CA Total (R$)' else 'nb_orders'
    y_label = 'CA (R$)' if metric_choice == 'CA Total (R$)' else 'Nb Transactions'

    for payment_type in df_payment_evol['payment_type'].unique():
        df_type = df_payment_evol[df_payment_evol['payment_type'] == payment_type]

        # Calcul de la tendance (moyenne mobile)
        window = 3
        if len(df_type) >= window:
            df_type = df_type.copy()
            df_type['trend'] = df_type[y_column].rolling(window=window, center=True).mean()

        fig.add_trace(go.Scatter(
            x=df_type['month'],
            y=df_type[y_column],
            mode='lines+markers',
            name=payment_type,
            line=dict(width=3, color=PAYMENT_COLORS.get(payment_type, COLORS["secondary"])),
            marker=dict(size=8, line=dict(width=2, color='white')),
            hovertemplate='<b>%{fullData.name}</b><br>%{x}<br>' + 
                         (f'CA: R$ %{{y:,.0f}}<extra></extra>' if metric_choice == 'CA Total (R$)' else 'Transactions: %{y:,}<extra></extra>')
        ))
    
    fig.update_layout(
        title=dict(
            text=f"Évolution : {metric_choice}",
            font=dict(size=18, color='white')
        ),
        xaxis=dict(
            title="Mois",
            tickangle=-45,
            showgrid=True,
            gridcolor='rgba(255,255,255,0.1)'
        ),
        yaxis=dict(
            title=y_label,
            showgrid=True,
            gridcolor='rgba(255,255,255,0.1)'
        ),
        hovermode='x unified',
        height=500,
        legend=dict(
            orientation="h", 
            yanchor="bottom", 
            y=1.02, 
            xanchor="center", 
            x=0.5,
            bgcolor='rgba(0,0,0,0.5)'
        ),
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(b=100),
        annotations=[
            dict(
                text="💡 Observation : La carte de crédit domine mais les autres modes restent stables dans le temps",
                xref="paper", yref="paper",
                x=0.5, y=-0.18,
                showarrow=False,
                font=dict(size=11, color='gray'),
                xanchor='center'
            )
        ]
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Tableau récapitulatif (collapsible)
    with st.expander("📊 Voir les données détaillées"):
        st.dataframe(
            df_payment_evol.pivot_table(
                index='month',
                columns='payment_type',
                values='ca_total',
                aggfunc='sum'
            ).fillna(0).style.background_gradient(cmap='Blues', axis=1),
            use_container_width=True
        )
    
    st.markdown("---")
    
    # ========================================================================
    # SECTION: ANALYSE GÉOGRAPHIQUE
    # ========================================================================
    
    st.subheader("🗺️ Répartition Géographique par État")
    
    with st.spinner("⏳ Chargement des données géographiques..."):
        try:
            df_geo = queries.get_payment_by_state()
        except Exception as e:
            st.error(f"Erreur: {e}")
            st.stop()
    
    # Filtres
    col_filter1, col_filter2 = st.columns([1, 3])
    
    with col_filter1:
        payment_types_available = ['Tous'] + list(df_geo['payment_type'].unique())
        selected_payment = st.selectbox(
            "Type de Paiement",
            options=payment_types_available,
            index=0
        )
    
    # Filtrer les données
    if selected_payment != 'Tous':
        df_geo_filtered = df_geo[df_geo['payment_type'] == selected_payment].copy()
    else:
        df_geo_filtered = df_geo.groupby('customer_state').agg({
            'nb_customers': 'sum',
            'nb_orders': 'sum',
            'ca_total': 'sum'
        }).reset_index()
    
    # Ajouter les coordonnées au dataframe
    df_geo_filtered['lat'] = df_geo_filtered['customer_state'].map(lambda x: STATE_COORDS.get(x, {}).get('lat', -15))
    df_geo_filtered['lon'] = df_geo_filtered['customer_state'].map(lambda x: STATE_COORDS.get(x, {}).get('lon', -47))
    df_geo_filtered['state_name'] = df_geo_filtered['customer_state'].map(lambda x: STATE_COORDS.get(x, {}).get('name', x))
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Carte scatter géographique avec bulles
        fig_map = px.scatter_geo(
            df_geo_filtered,
            lat='lat',
            lon='lon',
            size='ca_total',
            color='ca_total',
            hover_name='state_name',
            hover_data={
                'customer_state': True,
                'nb_customers': ':,',
                'nb_orders': ':,',
                'ca_total': ':,.0f',
                'lat': False,
                'lon': False,
                'state_name': False
            },
            color_continuous_scale='Viridis',
            size_max=50,
            labels={
                'ca_total': 'CA Total (R$)',
                'nb_customers': 'Nb Clients',
                'nb_orders': 'Nb Commandes',
                'customer_state': 'État'
            },
            title=f"CA par État (taille = CA){' - ' + selected_payment if selected_payment != 'Tous' else ''}"
        )
        
        # Configuration géographique pour le Brésil
        fig_map.update_geos(
            scope='south america',
            center=dict(lat=BRAZIL_CENTER["lat"], lon=BRAZIL_CENTER["lon"]),
            projection_scale=3.2,
            showcountries=True,
            countrycolor="rgba(100,100,100,0.3)",
            showland=True,
            landcolor='rgba(240,240,245,1)',
            showocean=True,
            oceancolor='rgba(200,220,240,0.5)',
            bgcolor='rgba(0,0,0,0)',
            coastlinecolor='rgba(100,100,100,0.4)'
        )
        
        fig_map.update_layout(
            height=600,
            margin=dict(l=0, r=0, t=50, b=0),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_map, use_container_width=True)
    
    with col2:
        st.markdown("#### 🏆 Top 10 États")
        
        top_states = df_geo_filtered.nlargest(10, 'ca_total')[['customer_state', 'nb_customers', 'ca_total']].copy()
        top_states['ca_total'] = top_states['ca_total'].apply(lambda x: f"{x/1e6:.2f}M R$" if x >= 1e6 else f"{x/1e3:.1f}k R$")
        top_states.columns = ['État', 'Clients', 'CA']
        
        st.dataframe(top_states, use_container_width=True, hide_index=True, height=550)
    
    # Graphique en barres horizontales - Pleine largeur
    st.markdown("#### 📊 Distribution par État")
    top_10 = df_geo_filtered.nlargest(10, 'ca_total')
    
    fig_bar = px.bar(
        top_10,
        y='customer_state',
        x='ca_total',
        orientation='h',
        color='ca_total',
        color_continuous_scale='Blues',
        labels={'ca_total': 'CA (R$)', 'customer_state': 'État'},
        text='ca_total'
    )
    fig_bar.update_traces(
        texttemplate='%{text:.2s} R$',
        textposition='outside'
    )
    fig_bar.update_layout(
        height=450,
        showlegend=False,
        yaxis={'categoryorder':'total ascending'},
        xaxis_title='Chiffre d\'Affaires (R$)',
        yaxis_title='État'
    )
    st.plotly_chart(fig_bar, use_container_width=True)
    
# ============================================================================
# PAGE: PERFORMANCE
# ============================================================================

elif page == "⚡ Performance":
    
    st.markdown('<h2 class="section-header">⚡ Performance des Requêtes SQL</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style='background: white; 
                padding: 1.5rem; 
                border-radius: 10px; 
                border-left: 5px solid #11998e;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                margin-bottom: 2rem;'>
        <h4 style='margin: 0; color: #11998e;'>🎯 À propos</h4>
        <p style='margin: 0.5rem 0 0 0; color: #555;'>
            Cette page mesure les performances des requêtes SQL utilisées dans le dashboard. 
            Les métriques permettent d'identifier les requêtes les plus lentes et les optimisations nécessaires.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # ========================================================================
    # SECTION: SOUS-REQUÊTES COMBINÉES vs CTE MATÉRIALISÉES
    # ========================================================================
    
    st.subheader("🎯 Sous-requêtes combinées vs CTE matérialisées")
    
    # Exécuter toutes les requêtes pour mesurer les performances
    with st.spinner("⏳ Exécution des requêtes et mesure des performances..."):
        queries.get_ca_daily()
        queries.get_ca_monthly()
        queries.get_ca_yearly()
        queries.get_top_products(10)
        queries.get_customer_acquisition()
        queries.get_average_basket()
        queries.get_rfm_segments_summary()
        queries.get_cohort_retention()
        queries.get_cohort_ltv()
        queries.get_payment_types_distribution()
        queries.get_payment_evolution()
        queries.get_payment_by_state()
    
    # Rapport de performance
    df_perf = queries.get_performance_report()
    
    # KPIs de performance
    col1, col2, col3, col4 = st.columns(4)
    
    temps_total = df_perf['execution_time_seconds'].sum()
    temps_moyen = df_perf['execution_time_seconds'].mean()
    nb_requetes = len(df_perf)
    requete_plus_lente = df_perf.loc[df_perf['execution_time_seconds'].idxmax(), 'query']
    temps_plus_lent = df_perf['execution_time_seconds'].max()
    
    with col1:
        # Couleur basée sur le temps total
        if temps_total < 1:
            delta_color = "normal"
            delta_text = "Excellent"
        elif temps_total < 3:
            delta_color = "normal"
            delta_text = "Bon"
        else:
            delta_color = "inverse"
            delta_text = "À optimiser"
        
        st.metric(
            label="⚡ Temps Total",
            value=f"{temps_total:.2f}s",
            delta=delta_text,
            delta_color=delta_color
        )
    
    with col2:
        # Temps moyen
        if temps_moyen < 0.1:
            delta_text = "Rapide"
            delta_color = "normal"
        elif temps_moyen < 0.3:
            delta_text = "Correct"
            delta_color = "normal"
        else:
            delta_text = "Lent"
            delta_color = "inverse"
        
        st.metric(
            label="⏱️ Temps Moyen",
            value=f"{temps_moyen*1000:.0f}ms",
            delta=delta_text,
            delta_color=delta_color
        )
    
    with col3:
        st.metric(
            label="📊 Nb Requêtes",
            value=f"{nb_requetes}"
        )
    
    with col4:
        st.metric(
            label="🐌 Plus Lente",
            value=f"{temps_plus_lent*1000:.0f}ms"
        )
    
    # Alerte si requête trop lente
    if temps_plus_lent > 0.5:
        st.warning(f"⚠️ La requête **{requete_plus_lente}** est lente ({temps_plus_lent:.3f}s). Envisagez une optimisation ou ajout d'index.")
    elif temps_plus_lent > 1:
        st.error(f"🚨 La requête **{requete_plus_lente}** est très lente ({temps_plus_lent:.3f}s). Optimisation critique recommandée!")
    else:
        st.success("✅ Toutes les requêtes s'exécutent en moins de 500ms. Excellentes performances!")
    
    st.markdown("---")
    
    # Graphique des performances avec données stylées
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### ⏱️ Temps d'Exécution par Requête")
        
        # Graphique en barres horizontales
        fig = px.bar(
            df_perf.sort_values('execution_time_seconds', ascending=True),
            x='execution_time_seconds',
            y='query',
            orientation='h',
            color='execution_time_seconds',
            color_continuous_scale='RdYlGn_r',
            labels={'execution_time_seconds': 'Temps (secondes)', 'query': 'Requête'},
            text='execution_time_seconds'
        )
        fig.update_traces(
            texttemplate='%{text:.3f}s',
            textposition='outside'
        )
        fig.update_layout(
            height=max(400, nb_requetes * 30),
            showlegend=False,
            xaxis_title='Temps d\'Exécution (secondes)',
            yaxis_title='',
            margin=dict(l=200)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 📋 Top 5 Plus Lentes")
        
        top_5_lentes = df_perf.nlargest(5, 'execution_time_seconds')[['query', 'execution_time_seconds']].copy()
        top_5_lentes['execution_time_seconds'] = top_5_lentes['execution_time_seconds'].apply(
            lambda x: f"{x*1000:.0f} ms" if x < 1 else f"{x:.2f} s"
        )
        top_5_lentes.columns = ['Requête', 'Temps']
        
        st.dataframe(top_5_lentes, use_container_width=True, hide_index=True, height=250)
    
    # Tableau détaillé des performances
    st.markdown("#### 📊 Vue d'ensemble des Performances")
    
    with st.expander("🔍 Voir le tableau détaillé"):
        # Formatter le dataframe
        df_perf_display = df_perf.copy()
        df_perf_display['execution_time_ms'] = (df_perf_display['execution_time_seconds'] * 1000).round(0).astype(int)
        df_perf_display = df_perf_display[['query', 'execution_time_seconds', 'execution_time_ms']].sort_values(
            'execution_time_seconds', ascending=False
        )
        df_perf_display.columns = ['Requête', 'Temps (s)', 'Temps (ms)']
        
        st.dataframe(
            df_perf_display.style.background_gradient(subset=['Temps (s)'], cmap='RdYlGn_r'),
            use_container_width=True,
            hide_index=True
        )
    
    st.markdown("---")
    
    # ========================================================================
    # SECTION: EXEMPLES D'OPTIMISATION AVEC EXPLAIN QUERY PLAN
    # ========================================================================
    
    st.subheader("📋 Exemples d'Optimisation : Avant / Après")
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                padding: 1rem; border-radius: 8px; color: white; margin-bottom: 1.5rem;'>
        <p style='margin: 0; font-weight: 500;'>
            💡 Les exemples ci-dessous montrent des requêtes non optimisées vs optimisées, 
            avec leur plan d'exécution (EXPLAIN QUERY PLAN) et gains de performance.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Exemple 1: Sous-requêtes corrélées vs CTE
    with st.expander("🔴 Exemple 1: Sous-requêtes corrélées → CTE", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### ❌ AVANT (Non Optimisé)")
            st.code("""
-- Sous-requête corrélée (lente)
SELECT 
    o.customer_id,
    o.order_date,
    o.total_payment_value,
    (SELECT COUNT(*) 
     FROM fact_orders o2 
     WHERE o2.customer_id = o.customer_id 
     AND o2.order_date <= o.order_date) as order_rank
FROM fact_orders o
WHERE o.order_status = 'delivered'
ORDER BY o.customer_id, o.order_date
LIMIT 100;
            """, language="sql")
            
            st.markdown("**Plan d'exécution:**")
            st.code("""
SCAN o
  CORRELATED SUBQUERY
    SCAN o2  -- Exécuté pour CHAQUE ligne !
      USE TEMP B-TREE FOR ORDER BY
            """, language="text")
            
            st.warning("⚠️ **Problème**: La sous-requête corrélée s'exécute pour chaque ligne (N × M complexité)")
        
        with col2:
            st.markdown("##### ✅ APRÈS (Optimisé)")
            st.code("""
-- CTE avec Window Function
WITH ranked_orders AS (
    SELECT 
        customer_id,
        order_date,
        total_payment_value,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id 
            ORDER BY order_date
        ) as order_rank
    FROM fact_orders
    WHERE order_status = 'delivered'
)
SELECT * FROM ranked_orders
ORDER BY customer_id, order_date
LIMIT 100;
            """, language="sql")
            
            st.markdown("**Plan d'exécution:**")
            st.code("""
SCAN fact_orders
  USE TEMP B-TREE FOR ORDER BY
CO-ROUTINE ranked_orders
  SCAN (subquery)
            """, language="text")
            
            st.success("✅ **Gain**: 1 seul scan de la table + window function optimisée")
    
    # Exemple 2: SELECT * vs colonnes spécifiques
    with st.expander("🟠 Exemple 2: SELECT * → Colonnes spécifiques"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### ❌ AVANT (Non Optimisé)")
            st.code("""
-- Récupère toutes les colonnes (27 colonnes!)
SELECT *
FROM fact_orders o
JOIN dim_customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND DATE(o.order_date) >= '2018-01-01'
LIMIT 100;
            """, language="sql")
            
            st.markdown("**Problèmes:**")
            st.markdown("""
            - Transfert de 27 colonnes inutiles
            - Mémoire gaspillée
            - Lecture disque excessive
            - Bande passante réseau saturée
            """)
            
            st.warning("⚠️ Temps: ~150ms pour 100 lignes")
        
        with col2:
            st.markdown("##### ✅ APRÈS (Optimisé)")
            st.code("""
-- Seulement les colonnes nécessaires
SELECT 
    o.order_id,
    o.customer_id,
    o.order_date,
    o.total_payment_value,
    c.customer_state
FROM fact_orders o
JOIN dim_customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_date >= '2018-01-01'
LIMIT 100;
            """, language="sql")
            
            st.markdown("**Améliorations:**")
            st.markdown("""
            - 5 colonnes au lieu de 27
            - Pas de conversion DATE() sur colonne indexée
            - Lecture disque minimale
            - Cache plus efficace
            """)
            
            st.success("✅ Temps: ~45ms pour 100 lignes (3× plus rapide)")
    
    # Exemple 3: Fonction sur colonne indexée
    with st.expander("🟡 Exemple 3: Fonctions dans WHERE → Filtre optimisé"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### ❌ AVANT (Non Optimisé)")
            st.code("""
-- Fonction sur colonne indexée
SELECT 
    order_id,
    order_date,
    total_payment_value
FROM fact_orders
WHERE SUBSTR(order_date, 1, 7) = '2018-01'
  AND order_status = 'delivered';
            """, language="sql")
            
            st.markdown("**Plan d'exécution:**")
            st.code("""
SCAN fact_orders  -- FULL TABLE SCAN!
            """, language="text")
            
            st.warning("⚠️ **Problème**: SUBSTR() empêche l'utilisation d'index → scan complet de la table")
        
        with col2:
            st.markdown("##### ✅ APRÈS (Optimisé)")
            st.code("""
-- Comparaison directe (utilise index)
SELECT 
    order_id,
    order_date,
    total_payment_value
FROM fact_orders
WHERE order_date >= '2018-01-01'
  AND order_date < '2018-02-01'
  AND order_status = 'delivered';
            """, language="sql")
            
            st.markdown("**Plan d'exécution:**")
            st.code("""
SEARCH fact_orders USING COVERING INDEX
            """, language="text")
            
            st.success("✅ **Gain**: Index utilisé → 10-100× plus rapide selon le volume")
    
    # Exemple 4: JOIN inefficace vs CTE matérialisée
    with st.expander("🔵 Exemple 4: Multiples JOINs → CTE matérialisée"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### ❌ AVANT (Non Optimisé)")
            st.code("""
-- Joins répétés sur grandes tables
SELECT 
    o.order_id,
    o.total_payment_value,
    c.customer_state,
    p.product_category
FROM fact_orders o
JOIN dim_customers c ON c.customer_id = o.customer_id
JOIN fact_order_items oi ON oi.order_id = o.order_id
JOIN dim_products p ON p.product_id = oi.product_id
WHERE o.order_status = 'delivered'
  AND o.order_date >= '2018-01-01'
GROUP BY o.order_id, c.customer_state, p.product_category;
            """, language="sql")
            
            st.warning("⚠️ **Problème**: fact_order_items très volumineuse → jointure coûteuse")
        
        with col2:
            st.markdown("##### ✅ APRÈS (Optimisé)")
            st.code("""
-- Pré-filtrage avec CTE
WITH filtered_orders AS (
    SELECT order_id, customer_id, total_payment_value
    FROM fact_orders
    WHERE order_status = 'delivered'
      AND order_date >= '2018-01-01'
),
order_products AS (
    SELECT DISTINCT oi.order_id, p.product_category
    FROM fact_order_items oi
    JOIN filtered_orders fo ON fo.order_id = oi.order_id
    JOIN dim_products p ON p.product_id = oi.product_id
)
SELECT 
    fo.order_id,
    fo.total_payment_value,
    c.customer_state,
    op.product_category
FROM filtered_orders fo
JOIN dim_customers c ON c.customer_id = fo.customer_id
JOIN order_products op ON op.order_id = fo.order_id;
            """, language="sql")
            
            st.success("✅ **Gain**: Filtrage précoce → réduction du volume avant JOIN coûteux")
    
    # Résumé des bonnes pratiques
    st.markdown("---")
    st.markdown("### 🎯 Bonnes Pratiques Résumées")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **✅ À FAIRE**
        - CTE pour lisibilité
        - Window functions
        - Colonnes spécifiques
        - Filtrage précoce
        - Index sur WHERE/JOIN
        - LIMIT approprié
        """)
    
    with col2:
        st.markdown("""
        **❌ À ÉVITER**
        - Sous-requêtes corrélées
        - SELECT *
        - Fonctions dans WHERE
        - JOIN sur grandes tables
        - COUNT(*) sans limite
        - DISTINCT inutile
        """)
    
    with col3:
        st.markdown("""
        **⚡ OUTILS**
        - EXPLAIN QUERY PLAN
        - CREATE INDEX
        - ANALYZE
        - Pagination (LIMIT/OFFSET)
        - Cache applicatif
        - Vues matérialisées
        """)
    
    st.markdown("---")
    
    # Détails optimisations
    with st.expander("💡 Techniques Avancées d'Optimisation"):
        st.markdown("""
        ### Techniques d'Optimisation Utilisées dans ce Dashboard
        
        ✅ **CTE (Common Table Expressions)**
        - Requêtes modulaires et lisibles
        - Sous-requêtes réutilisables
        - Meilleure maintenance du code
        
        ✅ **Window Functions**
        - LAG/LEAD pour évolution temporelle
        - NTILE pour segmentation RFM
        - ROW_NUMBER pour classement
        - PARTITION BY pour groupes
        
        ✅ **Indexes Implicites**
        - Jointures sur clés primaires/étrangères
        - WHERE sur colonnes indexées
        - Covering index quand possible
        
        ✅ **Agrégations Optimisées**
        - GROUP BY sur colonnes indexées
        - COUNT(DISTINCT) limité
        - Agrégations en CTE séparée
        
        ✅ **Limites et Filtres**
        - LIMIT pour pagination
        - WHERE pour filtrage précoce
        - Dates converties une seule fois
        - Éviter OR, préférer UNION ALL
        
        ✅ **Éviter les Anti-Patterns**
        - Pas de SELECT * inutiles
        - Pas de sous-requêtes corrélées
        - Pas de fonctions sur colonnes indexées dans WHERE
        - Pas de LIKE '%term%' (scan complet)
        - Éviter COUNT(*) sur tables volumineuses
        """)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #7f8c8d; padding: 2rem;'>
        <p>🚀 <strong>Olist E-commerce Analytics Dashboard</strong></p>
        <p>Données: Olist Brazilian E-commerce Dataset (Kaggle)</p>
    </div>
    """,
    unsafe_allow_html=True
)
