# Silver — Récapitulatif des transformations

## 1) Tables et colonnes modifiées

### customers
- **customer_id** : déduplication (unicité).
- **customer_zip_code_prefix** : normalisation en chaîne 5 caractères (`zfill(5)`).
- **customer_state** : mise en majuscules + `strip()`.
- **customer_city** : `strip()` + `title()`.

### orders
- **order_purchase_timestamp** : cast en datetime.
- **order_approved_at** : cast en datetime.
- **order_delivered_carrier_date** : cast en datetime.
- **order_delivered_customer_date** : cast en datetime.
- **order_estimated_delivery_date** : cast en datetime.
- **days_to_approval** : calculé.
- **days_to_carrier** : calculé.
- **days_to_delivery** : calculé.
- **delivery_delay_days** : calculé.
- **is_delayed** : calculé (0/1).
- **order_id** : déduplication (unicité).

### order_items
- **shipping_limit_date** : cast en datetime.
- **total_amount** : ajouté (price + freight_value).
- **price**, **freight_value** : filtrage des valeurs négatives.
- **order_id**, **order_item_id** : déduplication (unicité sur le couple).

### order_payments
- **payment_type** : standardisation (`lower()` + `strip()`).
- **payment_value** : filtrage des valeurs négatives.
- **order_id**, **payment_sequential** : déduplication.

### order_reviews
- **review_creation_date** : cast en datetime.
- **review_answer_timestamp** : cast en datetime.
- **review_comment_title** : `fillna("")`.
- **review_comment_message** : `fillna("")`.
- **comment_length** : ajouté (longueur du commentaire).
- **has_comment** : ajouté (0/1).
- **review_id** : déduplication.

### products
- **product_category_name** : `fillna("unknown")`.
- **product_name_lenght** : `fillna(médiane)`.
- **product_description_lenght** : `fillna(médiane)`.
- **product_photos_qty** : `fillna(médiane)`.
- **product_weight_g** : `fillna(médiane)`.
- **product_length_cm** : `fillna(médiane)`.
- **product_height_cm** : `fillna(médiane)`.
- **product_width_cm** : `fillna(médiane)`.
- **product_volume_cm3** : ajouté (L×H×W).
- **product_id** : déduplication.

### sellers
- **seller_zip_code_prefix** : normalisation en chaîne 5 caractères (`zfill(5)`).
- **seller_state** : majuscules + `strip()`.
- **seller_city** : `strip()` + `title()`.
- **seller_id** : déduplication.

### geolocation
- **geolocation_zip_code_prefix** : déduplication + `zfill(5)`.
- **geolocation_lat**, **geolocation_lng** : filtrage des coordonnées hors Brésil.
- **geolocation_state** : majuscules + `strip()`.

### product_category_translation
- **product_category_name** : `strip()` + `lower()`.
- **product_category_name_english** : `strip()` + `title()`.
- **product_category_name** : déduplication.

---

## 2) Process Silver expliqué avec exemples

### A. Casting (dates texte → datetime)
**But** : permettre les calculs de délais.

**Exemple** :
- `orders.order_purchase_timestamp = "2017-11-12 10:45:33"`
- Après casting : type datetime
- On peut calculer `days_to_delivery`.

### B. Nettoyage valeurs manquantes (imputation)
**But** : éviter les valeurs nulles bloquantes.

**Exemples** :
- `order_reviews.review_comment_message = NULL` → `""`
- `products.product_weight_g = NULL` → médiane de la colonne

### C. Déduplication
**But** : garantir l’unicité des identifiants.

**Exemples** :
- `customers` : doublons supprimés sur `customer_id`
- `order_items` : doublons supprimés sur (`order_id`, `order_item_id`)

### D. Normalisation des formats
**But** : harmoniser les valeurs textuelles.

**Exemples** :
- `customer_state = "sp"` → `"SP"`
- `customer_city = " sao paulo "` → `"Sao Paulo"`
- `customer_zip_code_prefix = 123` → `"00123"`

### E. Enrichissements calculés
**But** : ajouter des métriques analytiques.

**Exemples** :
- `orders.is_delayed` = 1 si `delivery_delay_days > 0`
- `products.product_volume_cm3` = `length × height × width`
- `order_items.total_amount` = `price + freight_value`

---

## 3) Remarque sur la traduction des catégories
La table de traduction est **nettoyée en Silver**, mais la **jointure des catégories** se fait en **Gold** lors de la création de `dim_products`.
