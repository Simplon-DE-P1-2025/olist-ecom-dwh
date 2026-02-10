# 📥 Scripts utilitaires

## download_kaggle_data.py

Script automatique pour télécharger le dataset Olist depuis Kaggle.

### Prérequis

1. **Compte Kaggle** : Créer un compte sur https://www.kaggle.com
2. **Token API** :
   - Aller sur https://www.kaggle.com/settings/account
   - Cliquer sur "Create New API Token"
   - Télécharger `kaggle.json`
3. **Installer les dépendances** :
   ```bash
   uv sync
   ```

### Configuration du token

**Linux/Mac** :
```bash
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

**Windows** :
```powershell
mkdir %USERPROFILE%\.kaggle
move %USERPROFILE%\Downloads\kaggle.json %USERPROFILE%\.kaggle\
```

### Utilisation

```bash
# Depuis la racine du projet
uv run python scripts/download_kaggle_data.py

# Ou avec un répertoire de destination personnalisé
uv run python scripts/download_kaggle_data.py --output-dir mon_dossier
```

### Ce que fait le script

1. ✅ Authentification avec l'API Kaggle
2. ✅ Téléchargement du dataset complet (~140 MB)
3. ✅ Extraction des fichiers ZIP
4. ✅ Déplacement des 9 fichiers CSV vers `data/raw/`
5. ✅ Vérification que tous les fichiers sont présents
6. ✅ Nettoyage des fichiers temporaires

### Fichiers téléchargés (9 CSV)

- `olist_customers_dataset.csv` (~18 MB)
- `olist_geolocation_dataset.csv` (~80 MB)
- `olist_order_items_dataset.csv` (~13 MB)
- `olist_order_payments_dataset.csv` (~7 MB)
- `olist_order_reviews_dataset.csv` (~34 MB)
- `olist_orders_dataset.csv` (~12 MB)
- `olist_products_dataset.csv` (~2 MB)
- `olist_sellers_dataset.csv` (~0.2 MB)
- `product_category_name_translation.csv` (~0.003 MB)

### Dépannage

**Erreur "401 Unauthorized"** :
- Vérifier que `kaggle.json` est bien placé dans `~/.kaggle/`
- Vérifier les permissions : `chmod 600 ~/.kaggle/kaggle.json`

**Erreur "403 Forbidden"** :
- Accepter les conditions du dataset sur Kaggle
- Aller sur https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- Cliquer sur "Download" pour accepter les termes

**Package 'kaggle' non trouvé** :
```bash
uv sync
```

### Après le téléchargement

Une fois les données téléchargées, lancez le pipeline :

```bash
uv run python main.py --full
```
