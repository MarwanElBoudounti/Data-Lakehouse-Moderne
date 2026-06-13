import os
import findspark
findspark.init()

from pyspark.sql import SparkSession
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator

def train_pricing_model():
    print("🤖 Initialisation de la session Spark ML...")
    spark = SparkSession.builder \
        .appName("ECommerce-Smart-Pricing") \
        .master("local[*]") \
        .getOrCreate()

    path_fact_orders = os.path.join("data", "gold", "fact_orders.parquet")
    
    if not os.path.exists(path_fact_orders):
        print("❌ Erreur : La table de faits dans 'data/gold/' n'existe pas encore.")
        print("👉 Tu dois d'abord exécuter tes notebooks Spark pour générer la couche Gold !")
        return

    print("📊 Chargement de la table de faits Gold...")
    df_gold = spark.read.parquet(path_fact_orders)

    # 1. Encodage de la variable catégorielle 'region'
    print("⚙️ Préparation des fonctionnalités (Feature Engineering)...")
    indexer = StringIndexer(inputCol="region", outputCol="region_indexed")
    df_indexed = indexer.fit(df_gold).transform(df_gold)

    # 2. Assemblage des features dans un vecteur unique
    assembler = VectorAssembler(
        inputCols=["quantity", "order_month", "day_of_week", "region_indexed"],
        outputCol="features"
    )
    df_ml = assembler.transform(df_indexed).select("features", col("price").alias("label"))

    # 3. Séparation en données d'entraînement (80%) et de test (20%)
    train_data, test_data = df_ml.randomSplit([0.8, 0.2], seed=2026)

    print(f"📉 Entraînement du modèle sur {train_data.count()} lignes...")
    lr = LinearRegression(featuresCol="features", labelCol="label")
    lr_model = lr.fit(train_data)

    print("🎯 Évaluation du modèle sur les données de test...")
    predictions = lr_model.transform(test_data)
    
    evaluator_r2 = RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="r2")
    evaluator_rmse = RegressionEvaluator(labelCol="label", predictionCol="prediction", metricName="rmse")
    
    r2 = evaluator_r2.evaluate(predictions)
    rmse = evaluator_rmse.evaluate(predictions)

    print("\n=========================================")
    print(f"🚀 PERFORMANCE DU MODÈLE SMART PRICING")
    print(f"🔹 R² (Coefficient de détermination) : {r2:.4f}")
    print(f"🔹 RMSE (Erreur quadratique moyenne) : {rmse:.2f} €")
    print("=========================================\n")

    spark.stop()

if __name__ == "__main__":
    from pyspark.sql.functions import col
    train_pricing_model()