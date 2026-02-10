# 📥 Guide de téléchargement des données

Il existe **3 méthodes** pour télécharger les données Olist. Choisissez celle qui vous convient le mieux.

---

## ✅ Méthode 1 : Téléchargement manuel (RECOMMANDÉ - LA PLUS SIMPLE)

### Étapes

1. **Aller sur Kaggle** :
   ```
   https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
   ```

2. **Se connecter** (créer un compte si nécessaire - gratuit)

3. **Cliquer sur "Download"** (bouton bleu en haut à droite)
   - Fichier téléchargé : `archive.zip` (~140 MB)

4. **Décompresser dans le projet** :
   ```bash
   cd olist-ecommerce-dwh
   unzip ~/Downloads/archive.zip -d data/raw/
   ```

5. **Vérifier** :
   ```bash
   ls -lh data/raw/
   # Vous devez voir 9 fichiers CSV
   ```

C'est tout ! ✨

---

## 🤖 Méthode 2 : Script automatique avec API Kaggle

### Prérequis
- Compte Kaggle
- Token API configuré

### Étapes

1. **Créer un token API** :
   - Aller sur https://www.kaggle.com/settings/account
   - Cliquer "Create New API Token"
   - Télécharger `kaggle.json`

2. **Configurer le token** :
   ```bash
   # Linux/Mac
   mkdir -p ~/.kaggle
   mv ~/Downloads/kaggle.json ~/.kaggle/
   chmod 600 ~/.kaggle/kaggle.json
   
   # Windows
   mkdir %USERPROFILE%\.kaggle
   move %USERPROFILE%\Downloads\kaggle.json %USERPROFILE%\.kaggle\
   ```

3. **Installer les dépendances** :
   ```bash
   uv sync
   ```

4. **Exécuter le script** :
   ```bash
   uv run python scripts/download_kaggle_data.py
   ```

Le script télécharge, extrait et vérifie automatiquement tous les fichiers.

---

## 🖥️ Méthode 3 : Script interactif (alternative)

Si vous préférez un assistant interactif :

```bash
# Linux/Mac
bash scripts/manual_download.sh

# Windows (Git Bash ou WSL)
bash scripts/manual_download.sh
```

Le script vous guide pas à pas et vérifie les fichiers automatiquement.

---

## 📋 Fichiers attendus (9 CSV - ~220 MB total)

Après téléchargement, vous devez avoir dans `data/raw/` :

```
✓ olist_customers_dataset.csv              (~18 MB)
✓ olist_geolocation_dataset.csv            (~80 MB)
✓ olist_order_items_dataset.csv            (~13 MB)
✓ olist_order_payments_dataset.csv         (~7 MB)
✓ olist_order_reviews_dataset.csv          (~34 MB)
✓ olist_orders_dataset.csv                 (~12 MB)
✓ olist_products_dataset.csv               (~2 MB)
✓ olist_sellers_dataset.csv                (~0.2 MB)
✓ product_category_name_translation.csv    (~0.003 MB)
```

---

## 🔧 Vérification manuelle

Pour vérifier que tout est OK :

```bash
# Compter les fichiers
ls data/raw/*.csv | wc -l
# Doit afficher: 9

# Voir les tailles
ls -lh data/raw/

# Vérifier avec Python
python3 << EOF
from pathlib import Path
files = list(Path("data/raw").glob("*.csv"))
print(f"✓ {len(files)} fichiers CSV trouvés")
for f in sorted(files):
    size = f.stat().st_size / (1024*1024)
    print(f"  {f.name} ({size:.1f} MB)")
EOF
```

---

## ⚠️ Problèmes courants

### "403 Forbidden" sur Kaggle
➜ Acceptez les conditions du dataset sur la page Kaggle

### Fichier `archive.zip` non trouvé
➜ Vérifiez votre dossier Téléchargements/Downloads

### "unzip command not found"
```bash
# Debian/Ubuntu
sudo apt install unzip

# Mac
brew install unzip

# Windows
# Utilisez 7-Zip ou l'explorateur de fichiers
```

### Fichiers incomplets après décompression
➜ Retéléchargez archive.zip (peut-être corrompu)

---

## ✅ Après le téléchargement

Une fois les 9 fichiers en place, lancez le pipeline :

```bash
uv run python main.py --full
```

---

**Recommandation** : Utilisez la **Méthode 1** (manuelle), c'est la plus simple et la plus fiable ! 🎯
