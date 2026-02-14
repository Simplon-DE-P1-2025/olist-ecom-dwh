# 📓 Déploiement des Notebooks Marimo

Les notebooks Marimo peuvent être déployés de plusieurs façons pour un accès public.

## 🎯 Options de déploiement

### Option 1 : Marimo Cloud (Recommandé - GRATUIT)

**Avantages :**
- Déploiement en 1 clic
- Hébergement gratuit
- URL publique automatique
- Pas de configuration serveur

**Étapes :**

1. **Créer un compte Marimo Cloud**
   - Aller sur https://marimo.io/cloud
   - Se connecter avec GitHub

2. **Déployer un notebook**
   ```bash
   # Depuis le terminal
   marimo cloud deploy notebooks/01_exploration.py
   
   # Ou pour SQL avancé
   marimo cloud deploy notebooks/SQL_avance/01_CTE.py
   ```

3. **Accéder à l'URL publique**
   - Marimo génère une URL du type : `https://marimo.app/yourusername/notebook-name`
   - Partageable immédiatement

### Option 2 : Streamlit Cloud avec Marimo

Vous pouvez intégrer les notebooks Marimo dans votre app Streamlit !

**Créer un nouveau fichier : `dashboard/notebooks_page.py`**

```python
import streamlit as st
import subprocess
import os

st.set_page_config(page_title="Notebooks SQL", page_icon="📓", layout="wide")

st.title("📓 Notebooks SQL Interactifs")

# Sélection du notebook
notebook = st.selectbox(
    "Choisir un notebook",
    [
        "01_CTE - Common Table Expressions",
        "02_Window_Functions - Fonctions de Fenêtre", 
        "03_Jointures_Subqueries - Jointures Avancées",
        "04_Aggregations - Agrégations Complexes",
        "05_Performance - Optimisations SQL"
    ]
)

# Mapper vers le fichier
notebook_files = {
    "01_CTE - Common Table Expressions": "notebooks/SQL_avance/01_CTE.py",
    "02_Window_Functions - Fonctions de Fenêtre": "notebooks/SQL_avance/02_Window_Functions.py",
    "03_Jointures_Subqueries - Jointures Avancées": "notebooks/SQL_avance/03_Jointures_Subqueries.py",
    "04_Aggregations - Agrégations Complexes": "notebooks/SQL_avance/04_Aggregations.py",
    "05_Performance - Optimisations SQL": "notebooks/SQL_avance/05_Performance.py"
}

selected_file = notebook_files[notebook]

st.info(f"📂 Fichier : `{selected_file}`")

# Bouton pour ouvrir le notebook
if st.button("🚀 Ouvrir dans Marimo", key="open"):
    st.markdown(f"""
    Pour exécuter ce notebook localement :
    
    ```bash
    uv run marimo edit {selected_file}
    ```
    
    Pour le déployer sur Marimo Cloud :
    
    ```bash
    marimo cloud deploy {selected_file}
    ```
    """)

# Afficher le contenu du notebook
with st.expander("📄 Voir le code source"):
    with open(selected_file, 'r') as f:
        code = f.read()
    st.code(code, language='python')
```

### Option 3 : Render.com avec Marimo

**Prérequis :**
- Compte Render.com (gratuit)
- Repository GitHub

**Créer un fichier : `marimo_server.py`**

```python
import marimo

# Configuration du serveur Marimo
app = marimo.create_app_from_file("notebooks/SQL_avance/01_CTE.py")

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8080,
        headless=True
    )
```

**Créer un fichier : `render.yaml`**

```yaml
services:
  - type: web
    name: marimo-notebooks
    runtime: python
    buildCommand: uv sync
    startCommand: uv run python marimo_server.py
    envVars:
      - key: PYTHON_VERSION
        value: 3.11
```

**Déployer :**
1. Pousser sur GitHub
2. Connecter le repo à Render.com
3. Déployer automatiquement

### Option 4 : Serveur Marimo dédié sur VPS

Pour un contrôle total :

```bash
# Sur votre VPS (Ubuntu/Debian)
sudo apt update
sudo apt install python3.11 python3-pip

# Installer uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Cloner le projet
git clone https://github.com/Simplon-DE-P1-2025/olist-ecom-dwh.git
cd olist-ecom-dwh

# Installer les dépendances
uv sync

# Lancer Marimo en mode serveur
uv run marimo run notebooks/SQL_avance/01_CTE.py --host 0.0.0.0 --port 8080

# Avec systemd pour persistance (service automatique)
sudo nano /etc/systemd/system/marimo.service
```

**Fichier systemd (`/etc/systemd/system/marimo.service`):**

```ini
[Unit]
Description=Marimo Notebooks Server
After=network.target

[Service]
Type=simple
User=votre_user
WorkingDirectory=/home/votre_user/olist-ecom-dwh
ExecStart=/home/votre_user/.local/bin/uv run marimo run notebooks/SQL_avance/01_CTE.py --host 0.0.0.0 --port 8080
Restart=always

[Install]
WantedBy=multi-user.target
```

**Activer le service:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable marimo
sudo systemctl start marimo
sudo systemctl status marimo
```

## 📊 Comparaison des options

| Option | Gratuit | Facilité | Contrôle | Performance |
|--------|---------|----------|----------|-------------|
| **Marimo Cloud** | ✅ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Streamlit Cloud** | ✅ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| **Render.com** | ✅* | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **VPS dédié** | ❌ | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

*Plan gratuit avec limitations (750h/mois)

## 🚀 Recommandation pour ce projet

Pour le projet Olist, je recommande **deux approches combinées** :

### 1. Dashboard Streamlit (déjà configuré) ✅
- URL : `https://simplon-de-p1-2025-olist-ecom-dwh.streamlit.app`
- Contient : 6 pages d'analyses business
- Utilisateurs : Business users, stakeholders

### 2. Notebooks Marimo Cloud (à configurer)
- Déployer les 5 notebooks SQL avancés
- URL exemple : `https://marimo.app/simplon-de/olist-sql-cte`
- Utilisateurs : Data analysts, développeurs, étudiants

**Avantages de cette approche :**
- Streamlit pour le dashboard production (KPIs, visualisations)
- Marimo pour l'apprentissage et l'exploration interactive
- Deux audiences différentes
- Coût total : **0€** (tout gratuit)

## 📝 Commandes rapides

**Tester localement :**
```bash
# Dashboard Streamlit
uv run streamlit run dashboard/app.py

# Notebook Marimo
uv run marimo edit notebooks/SQL_avance/01_CTE.py
```

**Déployer sur le cloud :**
```bash
# Marimo Cloud (nécessite installation de marimo-cloud)
pip install marimo-cloud
marimo cloud deploy notebooks/SQL_avance/01_CTE.py

# Streamlit Cloud : via l'interface web
# https://share.streamlit.io/
```

## 🔗 Ressources

- [Marimo Documentation](https://docs.marimo.io/)
- [Marimo Cloud](https://marimo.io/cloud)
- [Marimo Examples](https://github.com/marimo-team/marimo/tree/main/examples)
- [Streamlit + Marimo Integration](https://docs.marimo.io/guides/integrations/streamlit/)

## 💡 Prochaines étapes

1. ✅ Push notebooks SQL_avance vers GitHub
2. ⏳ Créer compte Marimo Cloud
3. ⏳ Déployer les 5 notebooks SQL avancés
4. ⏳ Mettre à jour README avec les URLs publiques
5. ⏳ Optionnel : Intégrer dans Streamlit

---

**Note** : Les notebooks Marimo sont des applications Python réactives. Chaque modification d'une variable relance automatiquement les cellules dépendantes, offrant une expérience interactive supérieure aux notebooks Jupyter classiques.
