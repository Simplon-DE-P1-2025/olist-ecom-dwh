# 📚 SQL Avancé - Notebooks Interactifs Marimo

Ce dossier contient des notebooks interactifs **Marimo** pour apprendre les concepts SQL avancés avec des exemples pratiques sur le data warehouse Olist.

## 🎯 Objectifs

- Approfondir les techniques SQL avancées
- Visualiser les résultats avec Plotly
- Apprendre avec des données réelles d'e-commerce
- Pratique interactive et réactive

## 📖 Notebooks Disponibles

### 1️⃣ [01_CTE.py](01_CTE.py) - Common Table Expressions
**Concepts couverts :**
- Introduction aux CTE (WITH clause)
- CTE simples vs multiples
- CTE récursives
- Analyse RFM (Recency, Frequency, Monetary)

**Exemples :**
- Top 10 clients par CA
- Comparaison mensuelle des ventes
- Segmentation client (Champions, Fidèles, À risque)

---

### 2️⃣ [02_Window_Functions.py](02_Window_Functions.py) - Fonctions de Fenêtre
**Concepts couverts :**
- OVER(), PARTITION BY, ORDER BY
- ROWS BETWEEN, RANGE BETWEEN
- ROW_NUMBER, RANK, DENSE_RANK
- LAG, LEAD
- Running totals et Moving averages

**Exemples :**
- Top 3 produits par catégorie
- Calcul de croissance mensuelle (LAG)
- Cumul de CA sur l'année
- Moyennes mobiles (3 et 6 mois)
- Comparaison RANK vs DENSE_RANK

---

### 3️⃣ [03_Jointures_Subqueries.py](03_Jointures_Subqueries.py) - Jointures et Sous-requêtes
**Concepts couverts :**
- Types de jointures (INNER, LEFT, CROSS, SELF)
- Sous-requêtes scalaires, en ligne, corrélées
- EXISTS vs IN
- Optimisation des jointures

**Exemples :**
- Analyse géographique multi-jointure
- Self-join pour recommandations produits
- Sous-requêtes corrélées (produits vs moyenne catégorie)
- Calcul de pourcentages avec sous-requêtes
- Clients multi-acheteurs (EXISTS)

---

### 4️⃣ [04_Aggregations.py](04_Aggregations.py) - Agrégations Avancées
**Concepts couverts :**
- GROUP BY avec HAVING
- ROLLUP (sous-totaux hiérarchiques)
- Agrégations conditionnelles (CASE)
- COUNT DISTINCT et agrégations imbriquées
- Statistiques : médiane, percentiles

**Exemples :**
- Rollup année/trimestre/mois
- Pivot catégories × années
- Analyse multi-dimensions (clients/vendeurs/produits)
- Filtrage HAVING complexe
- Distribution et statistiques (box plot)

---

### 5️⃣ [05_Performance.py](05_Performance.py) - Optimisation et Performance
**Concepts couverts :**
- EXPLAIN QUERY PLAN
- Index et leur impact
- Anti-patterns SQL
- WHERE vs HAVING
- CTE vs sous-requêtes

**Exemples :**
- Benchmark de requêtes (sous-requête vs JOIN)
- Analyse des index existants
- Comparaison anti-patterns vs bonnes pratiques
- Techniques d'optimisation avancées
- Checklist d'optimisation

---

## 🚀 Comment utiliser

### Installation de Marimo
```bash
pip install marimo
```

### Lancer un notebook
```bash
cd notebooks/SQL_avance
marimo edit 01_CTE.py
```

Cela ouvrira le notebook dans votre navigateur avec une interface interactive.

### Exécuter en mode lecture seule
```bash
marimo run 01_CTE.py
```

## 📊 Prérequis

Les notebooks utilisent la base de données Gold :
```
../../data/gold/olist_gold.db
```

Assurez-vous d'avoir exécuté le pipeline ETL avant d'utiliser ces notebooks.

## 🎨 Visualisations

Chaque notebook contient des visualisations **Plotly** interactives :
- 📊 Bar charts (horizontal/vertical)
- 📈 Line charts avec tendances
- 🥧 Pie charts et donut charts
- 🗺️ Heatmaps et treemaps
- 🫧 Bubble charts
- 🎯 Funnel charts
- 📦 Box plots

## 💡 Concepts Progressifs

Les notebooks sont organisés par ordre de complexité croissante :

1. **CTE** → Base pour requêtes lisibles et réutilisables
2. **Window Functions** → Calculs avancés sans GROUP BY
3. **Jointures & Subqueries** → Combiner plusieurs tables efficacement
4. **Agrégations** → Analyses multi-niveaux et pivots
5. **Performance** → Optimiser pour production

## 🎓 Public Cible

- Data Analysts apprenant SQL avancé
- Data Engineers optimisant les requêtes
- Étudiants en data science
- Développeurs backend travaillant avec SQL

## 📚 Ressources Complémentaires

- [Documentation Marimo](https://marimo.io)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Plotly Python](https://plotly.com/python/)

## 🛠️ Technologies

- **Marimo** : Notebooks réactifs Python
- **SQLite** : Base de données relationnelle
- **Pandas** : Manipulation de données
- **Plotly** : Visualisations interactives

## 📝 Structure des Notebooks

Chaque notebook suit cette structure :
1. **Introduction** : Concepts théoriques
2. **Connexion DB** : Setup SQLite
3. **Exemples pratiques** : 4-6 cas d'usage
4. **Visualisations** : Charts interactifs
5. **Points clés** : Résumé et bonnes pratiques

## ⚡ Performance

Les notebooks sont optimisés pour :
- Requêtes rapides (< 1 seconde)
- Taille de données raisonnables (limit approprié)
- Visualisations réactives
- Explications pédagogiques

## 🤝 Contribution

Pour ajouter de nouveaux notebooks :
1. Suivre la structure existante
2. Utiliser les mêmes conventions de nommage
3. Inclure visualisations et explications
4. Tester avec la base Gold

---

**Bonne formation SQL ! 🚀**
