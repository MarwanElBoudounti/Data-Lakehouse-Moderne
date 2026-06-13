-- Snowflake Pipeline (Schéma Medallion)
-- 1. Ingestion dans Bronze (Stage)
-- Snowflake Pipeline (Schéma Medallion)
-- REMARQUE : Remplacez les placeholders (`<...>`) par vos valeurs Snowflake / S3.

-- 0. Création des schémas (si nécessaire)
CREATE OR REPLACE SCHEMA IF NOT EXISTS BRONZE;
CREATE OR REPLACE SCHEMA IF NOT EXISTS SILVER;
CREATE OR REPLACE SCHEMA IF NOT EXISTS GOLD;

-- 1. Définir un FILE FORMAT et un STAGE pour JSON Lines
CREATE OR REPLACE FILE FORMAT pfa_jsonl TYPE = 'JSON' STRIP_OUTER_ARRAY = FALSE;

-- Exemple de création de stage (S3) - adapter les credentials
-- CREATE OR REPLACE STAGE pfa_stage URL='s3://your-bucket/path/' CREDENTIALS=(AWS_KEY_ID='...' AWS_SECRET_KEY='...');

-- 2. Charger les fichiers JSONL dans une table BRONZE (raw)
-- Utilisez COPY INTO pour ingérer depuis un stage
-- COPY INTO BRONZE.ORDERS FROM @pfa_stage/orders.jsonl FILE_FORMAT=(FORMAT_NAME=pfa_jsonl) ON_ERROR='CONTINUE';

-- Si vous n'utilisez pas de stage, vous pouvez charger manuellement via Snowpipe ou Snowpark.

-- 3. Transformer vers SILVER : nettoyage, typage et normalisation
CREATE OR REPLACE TABLE SILVER.ORDERS AS
SELECT
	VALUE:id_order::STRING        AS id_order,
	VALUE:id_customer::STRING     AS id_customer,
	TRY_TO_TIMESTAMP_NTZ(VALUE:date::STRING) AS date,
	VALUE:product::STRING         AS product,
	TRY_CAST(VALUE:quantity::STRING AS INTEGER) AS quantity,
	TRY_CAST(VALUE:price::STRING AS DOUBLE) AS price,
	VALUE:region::STRING          AS region
FROM BRONZE.ORDERS (FILE_FORMAT => 'pfa_jsonl'),
		 LATERAL FLATTEN(input => PARSE_JSON($1)) f
WHERE TRY_CAST(VALUE:price::STRING AS DOUBLE) IS NOT NULL;

-- 4. Créer DIM_CUSTOMERS (exemple : ingestion depuis CSV stage)
-- COPY INTO BRONZE.CUSTOMERS FROM @pfa_stage/customers.csv FILE_FORMAT=(TYPE=CSV FIELD_OPTIONALLY_ENCLOSED_BY='"')
-- CREATE OR REPLACE TABLE SILVER.CUSTOMERS AS SELECT id_customer, name, age::INT, gender, city FROM BRONZE.CUSTOMERS;

-- 5. Construire la table de faits GOLD (exemple simple)
CREATE OR REPLACE TABLE GOLD.FACT_ORDERS AS
SELECT
	o.date::DATE                 AS date,
	o.id_order,
	o.id_customer,
	o.product,
	o.quantity,
	o.price                     AS actual_price,
	o.region,
	o.quantity * o.price        AS revenue
FROM SILVER.ORDERS o;

-- 6. Exemple d'agrégation / reporting
CREATE OR REPLACE TABLE GOLD.FACT_REVENUE AS
SELECT date, SUM(revenue) as total_revenue
FROM GOLD.FACT_ORDERS
GROUP BY date;

-- 7. Indiquer comment automatiser via Snowflake Tasks / Streams (esquisse)
-- CREATE OR REPLACE TASK pfa_daily_task WAREHOUSE = my_wh SCHEDULE = 'USING CRON 0 2 * * * UTC' AS
--   CALL SP_PIPELINE_RUN();

-- NOTE: Pour exécuter des transformations avancées en Python, utilisez Snowpark (Snowpark Python) et placez le code dans un Stored Procedure.