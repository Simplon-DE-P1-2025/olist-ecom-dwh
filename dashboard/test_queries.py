"""
Script pour tester les requêtes SQL du dashboard et mesurer les performances
"""

import sys
from pathlib import Path

# Ajouter le chemin pour importer queries
sys.path.append(str(Path(__file__).parent))
from queries import OptimizedQueries

def test_queries():
    """Teste toutes les requêtes et affiche les résultats"""
    
    db_path = Path(__file__).parent.parent / "data" / "gold" / "olist_gold.db"
    queries = OptimizedQueries(str(db_path))
    
    print("=" * 80)
    print("TEST DES REQUÊTES SQL OPTIMISÉES")
    print("=" * 80)
    print()
    
    # KPIs Globaux
    print("🏠 KPIs Globaux")
    print("-" * 80)
    kpis = queries.get_global_kpis()
    for key, value in kpis.items():
        print(f"  {key}: {value}")
    print()
    
    # Ventes
    print("💰 VENTES")
    print("-" * 80)
    
    print("\n📅 CA Quotidien (5 derniers jours):")
    df = queries.get_ca_daily()
    print(df.head())
    
    print("\n📆 CA Mensuel:")
    df = queries.get_ca_monthly()
    print(df.head())
    
    print("\n📊 CA Annuel:")
    df = queries.get_ca_yearly()
    print(df)
    
    print("\n🏆 Top 5 Produits:")
    df = queries.get_top_products(5)
    print(df)
    
    # Clients
    print("\n" + "=" * 80)
    print("👥 CLIENTS")
    print("-" * 80)
    
    print("\n📈 Acquisition Clients:")
    df = queries.get_customer_acquisition()
    print(df.head())
    
    print("\n🛍️ Panier Moyen:")
    df = queries.get_average_basket()
    print(df.head())
    
    print("\n🎯 Segments RFM:")
    df = queries.get_rfm_segments_summary()
    print(df)
    
    # Cohortes
    print("\n" + "=" * 80)
    print("📊 COHORTES")
    print("-" * 80)
    
    print("\n🔄 Rétention (premières lignes):")
    df = queries.get_cohort_retention()
    print(df.head(10))
    
    print("\n💎 LTV par Cohorte:")
    df = queries.get_cohort_ltv()
    print(df.head())
    
    # Performance
    print("\n" + "=" * 80)
    print("⚡ PERFORMANCE")
    print("-" * 80)
    df_perf = queries.get_performance_report()
    print(df_perf)
    
    print("\n" + "=" * 80)
    print(f"✅ Temps total d'exécution: {df_perf['execution_time_seconds'].sum():.3f} secondes")
    print(f"⚡ Temps moyen par requête: {df_perf['execution_time_seconds'].mean():.3f} secondes")
    print("=" * 80)

if __name__ == "__main__":
    test_queries()
