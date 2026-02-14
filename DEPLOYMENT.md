# 🚀 Guide de Déploiement Streamlit Cloud

## 📋 Checklist Pré-Déploiement

- [x] Application Streamlit fonctionnelle en local
- [x] `requirements.txt` créé avec toutes les dépendances
- [x] `.streamlit/config.toml` configuré
- [x] Base de données Gold générée (`data/gold/olist_gold.db`)
- [ ] Code poussé sur GitHub
- [ ] Compte Streamlit Cloud créé

## 🎯 Étapes de Déploiement

### 1. Préparer le Repository GitHub

```bash
# Vérifier que tout est commité
git status

# Ajouter les fichiers si nécessaire
git add .
git commit -m "feat: Dashboard Streamlit ready for deployment"

# Pousser sur GitHub
git push origin main
```

### 2. Vérifier la Taille de la Base de Données

```bash
# Vérifier la taille du fichier
ls -lh data/gold/olist_gold.db
```

**Si < 100 MB** : Aucune action nécessaire ✅

**Si > 100 MB** : Utiliser Git LFS
```bash
# Installer Git LFS
brew install git-lfs              # macOS
sudo apt-get install git-lfs      # Linux
choco install git-lfs             # Windows

# Initialiser
git lfs install

# Tracker les fichiers .db
git lfs track "*.db"
git add .gitattributes

# Commit et push
git add data/gold/olist_gold.db
git commit -m "chore: Add database with Git LFS"
git push origin main
```

### 3. Déployer sur Streamlit Cloud

#### Étape 1 : Créer un compte
1. Aller sur https://share.streamlit.io/
2. Se connecter avec GitHub

#### Étape 2 : Nouvelle application
1. Cliquer sur **"New app"**
2. Remplir les informations :
   - **Repository** : `Simplon-DE-P1-2025/olist-ecom-dwh`
   - **Branch** : `main`
   - **Main file path** : `dashboard/app.py`

#### Étape 3 : Configuration avancée (optionnel)
Cliquer sur "Advanced settings" :
- **Python version** : `3.11`
- **Environment variables** : (si nécessaire)
  ```
  DB_PATH=data/gold/olist_gold.db
  STREAMLIT_SERVER_PORT=8501
  ```

#### Étape 4 : Déployer
1. Cliquer sur **"Deploy!"**
2. Attendre le build (2-5 minutes)
3. L'application sera accessible sur :
   ```
   https://simplon-de-p1-2025-olist-ecom-dwh.streamlit.app
   ```

### 4. Vérifier le Déploiement

✅ Checklist post-déploiement :
- [ ] Dashboard s'ouvre sans erreur
- [ ] Les 6 pages sont accessibles (Vue d'ensemble, Ventes, Clients, Cohortes, Paiements, Performance)
- [ ] Les graphiques s'affichent correctement
- [ ] Les analyses contextuelles sont visibles
- [ ] Les exports CSV fonctionnent
- [ ] La carte géographique s'affiche (page Paiements)
- [ ] Le cache fonctionne (navigation rapide après 1er chargement)

## 🔧 Configuration des Fichiers

### requirements.txt
```txt
# Core dependencies
pandas>=2.1.0
streamlit>=1.54.0
plotly>=5.18.0
sqlalchemy>=2.0.0

# Data validation
pandera>=0.18.0
pydantic>=2.5.0
pydantic-settings>=2.1.0

# Utilities
python-dotenv>=1.0.0
loguru>=0.7.0
pyarrow>=14.0.0

# Visualization
seaborn>=0.13.0
matplotlib>=3.8.0
```

### .streamlit/config.toml
```toml
[theme]
primaryColor = "#3b82f6"
backgroundColor = "#0e1117"
secondaryBackgroundColor = "#1f2937"
textColor = "#fafafa"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = true

[browser]
gatherUsageStats = false
```

## 🐛 Dépannage

### Erreur : "No module named 'xxx'"

**Cause** : Dépendance manquante dans `requirements.txt`

**Solution** :
1. Ajouter la dépendance manquante dans `requirements.txt`
2. Commit et push
3. Streamlit Cloud redéploiera automatiquement

```bash
echo "nom-package>=version" >> requirements.txt
git add requirements.txt
git commit -m "fix: Add missing dependency"
git push origin main
```

### Erreur : "FileNotFoundError: data/gold/olist_gold.db"

**Cause** : Base de données non présente dans le repository

**Solution 1** : Vérifier que le fichier n'est pas dans `.gitignore`
```bash
# Vérifier .gitignore
cat .gitignore | grep "*.db"

# Si présent, le retirer
git rm --cached .gitignore
# Éditer .gitignore pour retirer *.db
git add .gitignore data/gold/olist_gold.db
git commit -m "fix: Include database file"
git push origin main
```

**Solution 2** : Utiliser Git LFS (si > 100 MB)
```bash
git lfs track "*.db"
git add .gitattributes data/gold/olist_gold.db
git commit -m "fix: Add database with Git LFS"
git push origin main
```

### Erreur : "Deployment failed: File size exceeds 100 MB"

**Cause** : Fichier trop volumineux pour GitHub standard

**Solution** : Utiliser Git LFS (voir section ci-dessus)

### App très lente / Timeout

**Causes possibles** :
- Requêtes SQL non optimisées
- Base de données trop volumineuse
- Cache Streamlit désactivé

**Solutions** :
1. **Optimiser les requêtes** :
   - Vérifier la page Performance du dashboard
   - Ajouter des index SQLite si nécessaire
   - Utiliser LIMIT pour les requêtes de test

2. **Activer le cache** (déjà fait) :
   ```python
   @st.cache_data(ttl=3600)
   def get_cached_data():
       return queries.get_data()
   ```

3. **Réduire la taille de la base** :
   ```sql
   -- Exporter un sous-ensemble des données
   sqlite3 data/gold/olist_gold.db "
   CREATE TABLE fact_orders_sample AS 
   SELECT * FROM fact_orders 
   WHERE order_purchase_timestamp >= '2018-01-01' 
   LIMIT 50000;
   "
   ```

### Erreur : "Memory limit exceeded (1 GB)"

**Cause** : Streamlit Cloud gratuit limite à 1 GB RAM

**Solutions** :
1. **Optimiser les requêtes** pour charger moins de données
2. **Utiliser des agrégations** côté SQL
3. **Charger les données progressivement** avec pagination
4. **Upgrade vers Streamlit Cloud Plus** (5 GB RAM) si nécessaire

### Les graphiques ne s'affichent pas

**Cause** : Problème de compatibilité Plotly

**Solution** :
```bash
# Mettre à jour Plotly dans requirements.txt
plotly>=5.18.0

git add requirements.txt
git commit -m "fix: Update Plotly version"
git push origin main
```

### Le thème ne s'applique pas

**Cause** : Fichier `.streamlit/config.toml` non détecté

**Solution** :
1. Vérifier que le fichier existe : `.streamlit/config.toml`
2. Vérifier qu'il n'est pas dans `.gitignore`
3. Commit et push :
```bash
git add .streamlit/config.toml
git commit -m "fix: Add Streamlit config"
git push origin main
```

## 🔐 Secrets Management

Si vous avez des API keys ou mots de passe :

### Dans Streamlit Cloud
1. Aller dans "App settings" > "Secrets"
2. Ajouter vos secrets au format TOML :
```toml
[database]
password = "your-secret-password"

[api]
key = "your-api-key"
```

### Dans le code
```python
import streamlit as st

# Accéder aux secrets
db_password = st.secrets["database"]["password"]
api_key = st.secrets["api"]["key"]
```

## 📊 Monitoring et Analytics

### Logs de l'application
1. Dans Streamlit Cloud, aller sur votre app
2. Cliquer sur "Manage app" > "Logs"
3. Voir les logs en temps réel

### Métriques d'usage
1. Aller dans "App settings" > "Analytics"
2. Voir :
   - Nombre de visiteurs
   - Pages vues
   - Temps de chargement

## 🔄 Mises à Jour

Pour mettre à jour l'application déployée :

```bash
# Faire vos modifications
git add .
git commit -m "feat: Update dashboard with new features"
git push origin main
```

Streamlit Cloud redéploiera automatiquement en 2-3 minutes.

## 🌐 Domaine Personnalisé

Pour utiliser un domaine personnalisé (ex: `analytics.votredomaine.com`) :

1. **Streamlit Cloud Plus requis** (payant)
2. Dans "App settings" > "Custom domain"
3. Suivre les instructions pour configurer DNS

## 📱 Partage de l'Application

### Lien public
```
https://simplon-de-p1-2025-olist-ecom-dwh.streamlit.app
```

### Embed dans un site
```html
<iframe 
  src="https://simplon-de-p1-2025-olist-ecom-dwh.streamlit.app/?embed=true"
  width="100%" 
  height="800px">
</iframe>
```

### Protection par mot de passe

Ajouter dans `.streamlit/config.toml` :
```toml
[server]
enableCORS = false
enableXsrfProtection = true
```

Puis dans `app.py` :
```python
import streamlit as st

def check_password():
    def password_entered():
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        return False
    elif not st.session_state["password_correct"]:
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        st.error("😕 Password incorrect")
        return False
    else:
        return True

if check_password():
    # Votre dashboard ici
    st.title("Dashboard Olist")
```

## 🎓 Ressources Utiles

- **Documentation Streamlit Cloud** : https://docs.streamlit.io/streamlit-community-cloud
- **Git LFS** : https://git-lfs.github.com/
- **Streamlit Forum** : https://discuss.streamlit.io/
- **Examples Gallery** : https://streamlit.io/gallery

## 📧 Support

En cas de problème :
1. Vérifier les logs dans Streamlit Cloud
2. Consulter la documentation : https://docs.streamlit.io/
3. Poser une question sur le forum : https://discuss.streamlit.io/

---

**Dernière mise à jour** : 14 février 2026  
**Version** : 1.0.0
