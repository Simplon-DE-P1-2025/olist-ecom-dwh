# 📊 Documentation des Métriques et Calculs

## 1️⃣ Taux de Retard (Late Rate)

### Définition
Pourcentage de commandes livrées après la date estimée de livraison.

### Formule SQL
```sql
SELECT 
    ROUND(100.0 * COUNT(CASE 
        WHEN DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date) 
        THEN 1 
    END) / COUNT(*), 1) as late_rate
FROM fact_orders
WHERE order_status = 'delivered'
    AND order_delivered_customer_date IS NOT NULL
    AND order_estimated_delivery_date IS NOT NULL
```

### Explication
- **Numérateur** : Nombre de commandes où `order_delivered_customer_date` > `order_estimated_delivery_date`
- **Dénominateur** : Total des commandes livrées avec dates valides
- **Résultat** : Multiplié par 100 et arrondi à 1 décimale

### Exemple
Si 8 100 commandes sur 100 000 sont livrées en retard :
- Taux de retard = (8100 / 100000) × 100 = **8.1%**

---

## 2️⃣ Note Moyenne (Average Review Score)

### Définition
Note moyenne donnée par les clients sur tous les avis.

### Formule SQL
```sql
SELECT ROUND(AVG(review_score), 2) as avg_review
FROM fact_order_reviews
WHERE review_score IS NOT NULL
```

### Explication
- **Calcul** : Moyenne arithmétique de toutes les notes (`review_score`)
- **Échelle** : Généralement de 1 à 5 étoiles
- **Arrondi** : 2 décimales

### Exemple
Si les notes sont : 5, 4, 5, 3, 4, 5, 4, 4, 5, 4
- Moyenne = (5+4+5+3+4+5+4+4+5+4) / 10 = 43 / 10 = **4.3** ⭐

---

## 3️⃣ Taux de Récurrence (Recurring Rate)

### Définition
Pourcentage de clients qui ont effectué plus d'une commande.

### Formule SQL
```sql
SELECT 
    ROUND(100.0 * COUNT(CASE WHEN nb_orders > 1 THEN 1 END) / COUNT(*), 1) as rate
FROM (
    SELECT 
        dc.customer_unique_id,
        COUNT(DISTINCT fo.order_id) as nb_orders
    FROM fact_orders fo
    JOIN dim_customers dc ON dc.customer_id = fo.customer_id
    WHERE fo.order_status = 'delivered'
    GROUP BY dc.customer_unique_id
)
```

### Explication
1. **Sous-requête** : Compte le nombre de commandes par client unique (`customer_unique_id`)
2. **CASE WHEN** : Identifie les clients avec `nb_orders > 1`
3. **Pourcentage** : (Clients récurrents / Total clients) × 100

### Exemple
Sur 93 358 clients :
- 2 798 clients ont commandé plusieurs fois
- Taux de récurrence = (2798 / 93358) × 100 = **3.0%**

---

## 4️⃣ Analyse de Rétention par Cohortes

### Définition
Mesure du pourcentage de clients d'une cohorte qui continuent à commander au fil des mois.

### Méthode de Calcul

#### Étape 1 : Identifier les cohortes
```sql
WITH customer_cohorts AS (
    SELECT 
        customer_unique_id,
        strftime('%Y-%m', MIN(order_purchase_timestamp)) as cohort_month,
        MIN(order_purchase_timestamp) as first_order_date
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY customer_unique_id
)
```
- **Cohorte** = Mois de la première commande d'un client
- Exemple : Un client qui commande pour la 1ère fois en Oct 2016 → Cohorte "2016-10"

#### Étape 2 : Compter les commandes par mois
```sql
customer_orders AS (
    SELECT 
        customer_unique_id,
        strftime('%Y-%m', order_purchase_timestamp) as order_month,
        order_purchase_timestamp as order_date
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY customer_unique_id, order_month
)
```

#### Étape 3 : Calculer les mois écoulés
```sql
SELECT 
    cohort_month,
    order_month,
    (CAST(strftime('%Y', order_date) AS INTEGER) - CAST(strftime('%Y', first_order_date) AS INTEGER)) * 12 +
    (CAST(strftime('%m', order_date) AS INTEGER) - CAST(strftime('%m', first_order_date) AS INTEGER)) as months_since_first,
    COUNT(DISTINCT customer_unique_id) as nb_customers
FROM customer_cohorts cc
JOIN customer_orders co ON co.customer_unique_id = cc.customer_unique_id
GROUP BY cohort_month, order_month
```

**Explication du calcul de `months_since_first`** :
- Différence d'années × 12 + Différence de mois
- Exemple : Premier achat "2016-10", nouvel achat "2017-04"
  - (2017 - 2016) × 12 + (04 - 10) = 12 - 6 = **6 mois**

#### Étape 4 : Créer la matrice de rétention (dans Python/Pandas)
```python
# Pivot : Cohortes en lignes, Mois en colonnes
cohort_pivot = df.pivot_table(
    index='cohort_month',
    columns='months_since_first',
    values='nb_customers',
    fill_value=0
)

# Calculer les taux de rétention
cohort_size = cohort_pivot.iloc[:, 0]  # Taille initiale (mois 0)
retention_matrix = cohort_pivot.divide(cohort_size, axis=0) * 100
```

### Exemple Concret

**Cohorte Oct 2016** :
- Mois 0 (Oct 2016) : 262 clients → 100%
- Mois 1 (Nov 2016) : 5 clients → 5/262 = 1.9%
- Mois 6 (Avr 2017) : 1 client → 1/262 = 0.4%

**Interprétation** :
- 100% des clients achètent au mois 0 (par définition)
- Seulement 1.9% reviennent le mois suivant
- 0.4% sont encore actifs 6 mois après

### Visualisation : Heatmap
```python
fig = px.imshow(
    retention_matrix,
    color_continuous_scale='Greens',  # Vert foncé = bonne rétention
    labels=dict(
        x="Mois depuis première commande", 
        y="Cohorte", 
        color="Rétention (%)"
    )
)
```

---

## 📚 Résumé des Indicateurs

| Métrique | Formule | Interprétation |
|----------|---------|----------------|
| **Taux de retard** | (Livraisons en retard / Total livraisons) × 100 | Performance logistique |
| **Note moyenne** | AVG(review_score) | Satisfaction client |
| **Taux de récurrence** | (Clients 2+ commandes / Total clients) × 100 | Fidélisation |
| **Rétention cohorte** | (Clients actifs mois M / Taille cohorte) × 100 | Engagement long terme |

---

## 🔧 Fichiers Concernés

- **Requêtes SQL** : `dashboard/queries.py`
  - `get_delivery_stats()` : Taux de retard + Note moyenne
  - `get_global_kpis()` : Taux de récurrence
  - `get_cohort_retention()` : Données pour heatmap

- **Dashboard** : `dashboard/app.py`
  - Affichage des KPIs colorés
  - Génération de la heatmap de rétention

---

## ⚠️ Points d'Attention

1. **Dates NULL** : Les calculs excluent les commandes avec dates manquantes
2. **Status** : Seules les commandes `'delivered'` sont comptabilisées
3. **Customer Unique ID** : Utilisation de `customer_unique_id` pour éviter les doublons
4. **Performance** : Les requêtes utilisent des index pour optimiser les performances

---

**Auteur** : Dashboard Olist E-commerce Analytics  
**Date** : Février 2026
