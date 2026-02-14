import pandas as pd
import sqlite3

conn = sqlite3.connect('../data/gold/olist_gold.db')

query = """
WITH customer_cohorts AS (
    SELECT 
        dc.customer_unique_id,
        strftime('%Y-%m', MIN(fo.order_purchase_timestamp)) as cohort_month
    FROM fact_orders fo
    JOIN dim_customers dc ON dc.customer_id = fo.customer_id
    WHERE fo.order_status = 'delivered'
    GROUP BY dc.customer_unique_id
),
customer_orders AS (
    SELECT 
        dc.customer_unique_id,
        strftime('%Y-%m', fo.order_purchase_timestamp) as order_month
    FROM fact_orders fo
    JOIN dim_customers dc ON dc.customer_id = fo.customer_id
    WHERE fo.order_status = 'delivered'
    GROUP BY dc.customer_unique_id, order_month
)
SELECT 
    cc.cohort_month,
    co.order_month,
    CAST((strftime('%Y', co.order_month) - strftime('%Y', cc.cohort_month)) * 12 +
         (strftime('%m', co.order_month) - strftime('%m', cc.cohort_month)) AS INTEGER) as months_since_first,
    COUNT(DISTINCT cc.customer_unique_id) as nb_customers
FROM customer_cohorts cc
JOIN customer_orders co ON co.customer_unique_id = cc.customer_unique_id
GROUP BY cc.cohort_month, co.order_month
LIMIT 10
"""

print("Testing cohort query...")
df = pd.read_sql_query(query, conn)
print(f"\nNombre de lignes: {len(df)}")
print(f"\nPremières lignes:\n{df}")

conn.close()
