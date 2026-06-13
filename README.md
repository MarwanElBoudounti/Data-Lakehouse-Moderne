# Projet PFA — Smart Pricing Lakehouse

Ce dépôt contient un pipeline Lakehouse (Bronze → Silver → Gold), un modèle ML (Smart Pricing) et un dashboard Streamlit.

## Pré-requis
- Python 3.8+
- pip install -r requirements.txt (ou installer `pandas`, `pyarrow`, `scikit-learn`, `joblib`, `streamlit`, `faker`, `pyspark`)

## Ordre d'exécution recommandé

1. Générer les données Bronze (si nécessaire) :

```bash
python generate_ecommerce_data.py
```

2. Exécuter les notebooks Spark (ou lancer manuellement) :
   - `code/01_ingestion_bronze.ipynb` — ingestion Bronze → fichiers `data/bronze`
   - `code/02_cleaning_silver.ipynb` — nettoyage → `data/silver/orders_clean.csv` et `customers_clean.csv`
   - `code/03_modeling_gold.ipynb` — construction Gold → `data/gold/fact_orders.csv` et `dim_customers.csv`

3. Convertir les CSV en Parquet (optionnel, utile pour Spark / Snowflake) :

```bash
python convert_csv_to_parquet.py
```
> Si vous construisez l'image Docker, `data/gold/` doit être inclus dans le contexte. Le fichier `.dockerignore` est configuré pour exclure `data/` sauf `data/gold/`.
4. Entraîner le modèle localement (génère `model.pkl`) :

```bash
python train_model.py
```

5. Lancer le dashboard Streamlit :

```bash
streamlit run app_streamlit.py
```

## Fichiers importants
- `data/bronze/` — sources générées
- `data/silver/` — données nettoyées
- `data/gold/` — table de faits & dimensions
- `code/*` — notebooks d'étapes
- `train_model.py` — script d'entraînement (RandomForest)
- `src/features.py` — fonctions de feature engineering
- `app_streamlit.py` — dashboard

## Notes
- J'ai ajouté une inférence de `category` dans `code/03_modeling_gold.ipynb` pour peupler la colonne si absente.
- `convert_csv_to_parquet.py` convertit les CSV en Parquet et gère les dossiers existants.
- Si vous voulez une intégration Snowflake/Snowpark, adaptez `code` et `snowflake_pipeline.sql`.
- Exemple de pipeline cloud Snowflake : `snowflake_snowpark_pipeline.py`.
- Guide de déploiement cloud pour Streamlit : `cloud_deployment.md`.
