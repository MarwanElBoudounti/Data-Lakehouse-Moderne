import json
import os

nb = {
  "cells": [
    {
      "cell_type": "markdown",
      "metadata": {},
      "source": [
        "# Étape 1 : Ingestion & Initialisation de la couche Bronze\n",
        "Ce notebook initialise la session Spark locale, charge les fichiers bruts de la zone Bronze et valide leur intégrité."
      ]
    },
    {
      "cell_type": "code",
      "execution_count": None,
      "metadata": {},
      "outputs": [],
      "source": [
        "import findspark\n",
        "findspark.init()\n",
        "\n",
        "from pyspark.sql import SparkSession\n",
        "import os\n",
        "\n",
        "# Initialisation de la Session Spark locale\n",
        "spark = SparkSession.builder \\\n",
        "    .appName(\"ECommerce-Lakehouse-Bronze\") \\\n",
        "    .master(\"local[*]\") \\\n",
        "    .getOrCreate()\n",
        "\n",
        "print(\"✅ Session Spark Bronze initialisée avec succès !\")"
      ]
    },
    {
      "cell_type": "code",
      "execution_count": None,
      "metadata": {},
      "outputs": [],
      "source": [
        "# Chargement et vérification du fichier Customers (CSV)\n",
        "path_customers = os.path.join(\"..\", \"data\", \"bronze\", \"customers.csv\")\n",
        "\n",
        "df_customers = spark.read \\\n",
        "    .option(\"header\", \"true\") \\\n",
        "    .option(\"inferSchema\", \"true\") \\\n",
        "    .csv(path_customers)\n",
        "\n",
        "print(f\"📊 Nombre de lignes dans Customers : {df_customers.count()}\")\n",
        "df_customers.printSchema()\n",
        "df_customers.show(5)"
      ]
    },
    {
      "cell_type": "code",
      "execution_count": None,
      "metadata": {},
      "outputs": [],
      "source": [
        "# Chargement et vérification du fichier Orders (JSON Lines)\n",
        "path_orders = os.path.join(\"..\", \"data\", \"bronze\", \"orders.jsonl\")\n",
        "\n",
        "df_orders = spark.read \\\n",
        "    .json(path_orders)\n",
        "\n",
        "print(f\"📊 Nombre de lignes dans Orders : {df_orders.count()}\")\n",
        "df_orders.printSchema()\n",
        "df_orders.show(5)"
      ]
    }
  ],
  "metadata": {},
  "nbformat": 4,
  "nbformat_minor": 2
}

os.makedirs("code", exist_ok=True)
with open(os.path.join("code", "01_ingestion_bronze.ipynb"), "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=2)
print("✅ Fichier code/01_ingestion_bronze.ipynb créé avec succès !")