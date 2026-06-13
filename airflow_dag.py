from airflow import DAG
from airflow.providers.bash.operators.bash import BashOperator
from datetime import datetime, timedelta
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON = 'python'

default_args = {
    'owner': 'data_eng',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='pfa_smart_pricing_pipeline',
    default_args=default_args,
    description='Pipeline PFA : Bronze -> Silver -> Gold -> ML',
    start_date=datetime(2026, 1, 1),
    schedule='@daily',
    catchup=False,
) as dag:

    # 1. Générer les données Bronze (script fourni)
    generate_data = BashOperator(
        task_id='generate_bronze',
        bash_command=f"{PYTHON} {os.path.join(BASE_DIR, 'generate_ecommerce_data.py')}"
    )

    # 2. Exécuter le notebook d'ingestion / validation (optionnel : utilise nbconvert si installé)
    run_ingestion_nb = BashOperator(
        task_id='run_01_ingestion_bronze',
        bash_command=(
            f"{PYTHON} {os.path.join(BASE_DIR, 'make_nb.py')} && "
            f"jupyter nbconvert --to notebook --execute {os.path.join(BASE_DIR, 'code', '01_ingestion_bronze.ipynb')} --ExecutePreprocessor.timeout=600"
        )
    )

    # 3. Nettoyage / transformation Silver (exécuter le notebook 02)
    run_cleaning_nb = BashOperator(
        task_id='run_02_cleaning_silver',
        bash_command=(
            f"jupyter nbconvert --to notebook --execute {os.path.join(BASE_DIR, 'code', '02_cleaning_silver.ipynb')} --ExecutePreprocessor.timeout=900"
        )
    )

    # 4. Construction Gold (exécuter le notebook 03)
    run_modeling_nb = BashOperator(
        task_id='run_03_modeling_gold',
        bash_command=(
            f"jupyter nbconvert --to notebook --execute {os.path.join(BASE_DIR, 'code', '03_modeling_gold.ipynb')} --ExecutePreprocessor.timeout=900"
        )
    )

    # 5. Convertir CSV -> Parquet
    convert_parquet = BashOperator(
        task_id='convert_csv_to_parquet',
        bash_command=f"{PYTHON} {os.path.join(BASE_DIR, 'convert_csv_to_parquet.py')}"
    )

    # 6. Entraîner le modèle
    train_model = BashOperator(
        task_id='train_model',
        bash_command=f"{PYTHON} {os.path.join(BASE_DIR, 'train_model.py')}"
    )

    # Définir l'ordre d'exécution
    generate_data >> run_ingestion_nb >> run_cleaning_nb >> run_modeling_nb >> convert_parquet >> train_model

    # Notes:
    # - Ce DAG suppose que `jupyter` (nbconvert) est disponible sur l'environnement d'exécution Airflow.
    # - Si nbconvert n'est pas installé, remplacez les tâches par l'exécution de scripts Python équivalents.