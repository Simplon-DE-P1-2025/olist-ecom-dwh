# Assets - Logo

## Comment ajouter votre logo

Pour afficher votre logo dans le dashboard :

1. **Placez votre logo** dans ce dossier avec le nom : `simplon_logo.png`
2. **Formats acceptés** : PNG, JPG, SVG
3. **Dimensions recommandées** : 300x100 pixels (ou ratio 3:1)

### Si vous n'ajoutez pas de logo

Par défaut, un bandeau stylisé "Olist Analytics" sera affiché.

### Exemple de commande pour télécharger un logo

```bash
# Télécharger le logo Simplon
curl -o simplon_logo.png https://www.simplon.co/images/logo.png

# Ou copier votre logo local
cp /chemin/vers/votre/logo.png simplon_logo.png
```

### Modifier le nom du fichier

Si vous voulez utiliser un autre nom de fichier, modifiez la ligne dans `app.py` :

```python
logo_path = Path(__file__).parent / "assets" / "simplon_logo.png"
```
