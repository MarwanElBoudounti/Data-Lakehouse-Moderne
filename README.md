# 🚀 Plateforme Data Lakehouse Moderne & Smart Pricing Intelligence
### *Architecture Médaillon (PySpark & Snowflake), Machine Learning & Dashboard Streamlit*

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![PySpark](https://img.shields.io/badge/Apache%20Spark-3.x-E25A1C.svg?logo=apachespark&logoColor=white)](https://spark.apache.org/)
[![Snowflake](https://img.shields.io/badge/Snowflake-Cloud%20Data%20Platform-29B5E8.svg?logo=snowflake&logoColor=white)](https://www.snowflake.com/)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://marwan-elboudounti-data-lakehouse-moderne.streamlit.app/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-ML%20Engine-F7931E.svg?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Status](https://img.shields.io/badge/Status-Completed-success.svg)]()

---

## 📌 Présentation du Projet

Ce projet de fin d'année (**PFA 4ème Année - Ingénierie des Données & IA**) implémente une solution bout-en-bout d'**Architecture Data Lakehouse Moderne** appliquée au secteur de l'**E-Commerce**. 

Il combine :
1. **Un pipeline de Data Engineering robuste (Architecture Médaillon)** sous **PySpark** et **Snowflake Cloud Data Warehouse**.
2. **Un module d'Intelligence Artificielle & Machine Learning** pour la tarification dynamique (*Smart Pricing*).
3. **Une application interactive Streamlit** déployée dans le Cloud pour l'aide à la décision métier et le monitoring des KPIs.

🔗 **Démo en ligne de l'application :** [Streamlit Cloud App](https://marwan-elboudounti-data-lakehouse-moderne.streamlit.app/)

---

## 🏗️ Architecture Globale du Projet

```mermaid
flowchart TD
    subgraph Sources["1. Sources & Génération de Données"]
        A1[generate_ecommerce_data.py] -->|Génère| B1[(customers.csv)]
        A1 -->|Génère| B2[(orders.jsonl)]
    end

    subgraph Lakehouse["2. Architecture Médaillon (PySpark / Snowflake)"]
        subgraph Bronze["Zone Bronze (Données Brutes)"]
            B1 --> C1[01_ingestion_bronze.ipynb]
            B2 --> C1
            C1 -->|Stockage Raw| BRZ[(Bronze Tables / Data)]
        end

        subgraph Silver["Zone Silver (Nettoyage & Typage)"]
            BRZ --> D1[02_cleaning_silver.ipynb]
            D1 -->|Déduplication, Typage, Normalisation| SLV[(Silver Tables / Data)]
        end

        subgraph Gold["Zone Gold (Modélisation Métier)"]
            SLV --> E1[03_modeling_gold.ipynb]
            E1 -->|Schéma en Étoile / Tables de Faits| GLD[(fact_orders.csv / parquet)]
        end
    end

    subgraph SnowflakeCloud["3. Cloud Pipeline (Snowflake)"]
        GLD -.->|snowflake_pipeline.sql| SNOW[(Snowflake Schemas: Bronze / Silver / Gold)]
    end

    subgraph ML_Analytics["4. Machine Learning & Reporting"]
        GLD --> F1[04_reporting_analysis.ipynb]
        GLD --> F2[05_ml_smart_pricing.ipynb / train_model.py]
        F2 -->|Random Forest Regressor| G1[model.pkl]
    end

    subgraph Serving["5. Déploiement & Visualisation"]
        GLD --> H1[app_streamlit.py]
        G1 --> H1
        H1 -->|Déploiement Cloud| WEB[Streamlit Community Cloud]
    end
```

---

## 📂 Structure du Répertoire GitHub

```text
├── code/                             # Notebooks Jupyter du pipeline de données
│   ├── 01_ingestion_bronze.ipynb     # Étape 1 : Ingestion Spark des données brutes
│   ├── 02_cleaning_silver.ipynb      # Étape 2 : Nettoyage, typage & déduplication
│   ├── 03_modeling_gold.ipynb        # Étape 3 : Modélisation dimensionnelle (Star Schema)
│   ├── 04_reporting_analysis.ipynb   # Étape 4 : Analyse exploratoire & visualisations
│   └── 05_ml_smart_pricing.ipynb     # Étape 5 : Entraînement & évaluation ML Smart Pricing
│
├── data/                             # Stockage des données (Bronze / Silver / Gold)
│   ├── bronze/                       # Données brutes (CSV, JSONL)
│   ├── silver/                       # Données nettoyées (Parquet)
│   └── gold/                         # Tables de faits et dimensions métiers
│
├── src/                              # Code source modulaire Python
│   ├── features.py                   # Feature Engineering & preprocessing ML
│   └── train_smart_pricing.py        # Pipeline d'entraînement du modèle
│
├── tests/                            # Tests unitaires & smoke tests
│   └── test_smoke.py                 # Validation de l'environnement & artefacts
│
├── app_streamlit.py                  # Application interactive Streamlit (Dashboard & Simulateur)
├── generate_ecommerce_data.py        # Générateur de données synthétiques réalistes (Faker)
├── make_nb.py                        # Script d'automatisation de notebooks
├── model.pkl                         # Modèle ML entraîné sérialisé (Random Forest)
├── requirements.txt                  # Dépendances Python du projet
├── snowflake_pipeline.sql            # Scripts SQL d'implémentation Medallion sur Snowflake
└── train_model.py                    # Script de ré-entraînement complet du modèle ML
```

---

## ⚙️ Détail des Composants & Pipeline

### 1. Ingestion & Architecture Médaillon
* **Zone Bronze (Raw) :** Ingestion multi-formats (CSV pour les clients, JSON Lines pour les commandes) via SparkSession sans altération.
* **Zone Silver (Cleaned) :** Traitement des valeurs manquantes, casting strict des types, normalisation des dates (`timestamp`), et suppression des anomalies.
* **Zone Gold (Curated / Star Schema) :** Construction de la table de faits `fact_orders` enrichie avec calcul du chiffre d'affaires, marges, remises et dimensions analytiques (produits, régions, périodes).

### 2. Implémentation Cloud Snowflake
Le fichier `snowflake_pipeline.sql` reproduit l'architecture Médaillon dans le Cloud :
* Définition des stages S3 / Snowflake et formats de fichiers (`pfa_jsonl`).
* Ingestion via `COPY INTO` dans les tables `BRONZE`.
* Parsing et transformation semi-structurée (`LATERAL FLATTEN`, `PARSE_JSON`) vers `SILVER`.
* Agrégations analytiques et tables de faits prêtes pour la BI dans `GOLD`.

### 3. Machine Learning (Smart Pricing)
* **Objectif :** Prédiction du prix optimal et optimisation de la marge commerciale.
* **Algorithme :** `RandomForestRegressor` (Scikit-Learn).
* **Pipeline de features (`src/features.py`) :**
  - Extraction de features temporelles (mois de commande, jour de la semaine).
  - Encodage One-Hot des variables catégorielles (`category`, `region`).
  - Gestion des valeurs continues (`quantity`, `margin`, `discount`).
* **Métriques obtenues :**
  - **R² Score :** > 0.95
  - **RMSE / MAE :** Erreur minimale validée sur jeu de test (80/20 train/test split).

### 4. Application Web & Dashboard Streamlit
L'application [`app_streamlit.py`](file:///c:/Users/jmiltech/Desktop/Projet%20complet%20pfa%204eme%20ann%C3%A9e/code%20pfa/app_streamlit.py) propose 4 onglets interactifs :
1. **📊 Exploration des Données :** Distributions des prix, heatmaps régionales, évolution temporelle.
2. **🤖 Performance ML :** Métriques d'évaluation en temps réel (RMSE, MAE, R²), importance des features et graphe Réel vs Prédit.
3. **💡 Insights & Recommandations :** Top 5 produits, répartition du CA par région, alertes et marges critiques.
4. **📋 Données & Export :** Exploration interactive du dataset Gold avec filtrage dynamique et export CSV.

---

## 🚀 Installation et Utilisation Locale

### Prérequis
* Python 3.11 
* Java 11 (pour PySpark en local)

### 1. Cloner le projet
```bash
git clone https://github.com/MarwanElBoudounti/<nom-du-repo>.git
cd <nom-du-repo>
```

### 2. Créer un environnement virtuel & installer les dépendances
```bash
python -m venv venv
# Sur Windows :
.\venv\Scripts\activate
# Sur Linux/Mac :
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Exécuter le pipeline complet de données
```bash
# 1. Générer les données synthétiques
python generate_ecommerce_data.py

# 2. Entraîner le modèle de Machine Learning
python train_model.py

# 3. Lancer les tests de validation
pytest tests/
```

### 4. Lancer le Dashboard Streamlit
```bash
streamlit run app_streamlit.py
```
L'application s'ouvrira automatiquement à l'adresse `http://localhost:8501`.

---

## 🧪 Tests Automatisés

Le projet intègre une suite de smoke tests pour valider l'intégrité des artefacts avant déploiement :
```bash
pytest -v tests/test_smoke.py
```

---

## 🛠️ Technologies Utilisées

| Domaine | Technologies |
| :--- | :--- |
| **Langage Principal** | Python 3.11  |
| **Big Data & Traitement Distribué** | Apache Spark / PySpark |
| **Cloud Data Warehouse** | Snowflake (SQL, Medallion Architecture, Stages) |
| **Machine Learning & Preprocessing** | Scikit-Learn, Pandas, NumPy, Joblib |
| **Visualisation & Web UI** | Streamlit, Plotly Express |
| **Génération de Données** | Faker |
| **Tests & CI/CD** | Pytest |

---

## 👨‍💻 Auteur

* **Marwan El Boudounti** — *Élève Ingénieur en Data Engineering & Intelligence Artificielle (4IASDR)*
* **Projet :** Projet de Fin d'Année (PFA 4ème Année)
* **Démo Live :** [Streamlit Cloud](https://marwan-elboudounti-data-lakehouse-moderne.streamlit.app/)
