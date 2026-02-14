import sqlite3

conn = sqlite3.connect('../data/gold/olist_gold.db')
cursor = conn.cursor()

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
    (CAST(strftime('%Y', co.order_month) AS INTEGER) - CAST(strftime('%Y', cc.cohort_month) AS INTEGER)) * 12 +
    (CAST(strftime('%m', co.order_month) AS INTEGER) - CAST(strftime('%m', cc.cohort_month) AS INTEGER)) as months_since_first,
    COUNT(DISTINCT cc.customer_unique_id) as nb_customers
FROM customer_cohorts cc
JOIN customer_orders co ON co.customer_unique_id = cc.customer_unique_id
GROUP BY cc.cohort_month, co.order_month
ORDER BY cc.cohort_month, co.order_month
LIMIT 10
"""

result = cursor.execute(query).fetchall()
print("Results from SQL:")
print("-" * 80)
for row in result:
    print(f"cohort: {row[0]:10} | order: {row[1]:10} | months_since_first: {row[2]:4} | nb: {row[3]:4}")

conn.close()
