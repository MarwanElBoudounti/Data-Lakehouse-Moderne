"""Snowflake Snowpark pipeline example for the Smart Pricing project.

This file is a deployment-ready example showing how to:
- establish a Snowflake Snowpark session
- ingest Bronze data from an external stage
- transform Bronze -> Silver -> Gold
- write results back into Snowflake tables

Replace the placeholder values with your Snowflake account details.
"""

from snowflake.snowpark import Session
from snowflake.snowpark.functions import col, to_timestamp_ntz, lit


def create_snowpark_session():
    connection_parameters = {
        'account': '<YOUR_ACCOUNT>',
        'user': '<YOUR_USER>',
        'password': '<YOUR_PASSWORD>',
        'role': '<YOUR_ROLE>',
        'warehouse': '<YOUR_WAREHOUSE>',
        'database': '<YOUR_DATABASE>',
        'schema': '<YOUR_SCHEMA>'
    }
    return Session.builder.configs(connection_parameters).create()


def run_pipeline(session: Session):
    # Example Snowflake stage path and file format
    bronze_stage = '@pfa_stage'
    bronze_orders = f'{bronze_stage}/orders.jsonl'
    bronze_customers = f'{bronze_stage}/customers.csv'

    # Load raw Bronze JSON into a temporary Snowpark DataFrame
    bronze_df = session.read.option('compression', 'none').schema(
        'id_order STRING, id_customer STRING, date STRING, product STRING, quantity STRING, price STRING, region STRING'
    ).json(bronze_orders)

    bronze_df.write.save_as_table('BRONZE_ORDERS_RAW', mode='overwrite')

    # Transform to SILVER
    silver_orders = bronze_df.select(
        col('id_order').cast('STRING').alias('id_order'),
        col('id_customer').cast('STRING').alias('id_customer'),
        to_timestamp_ntz(col('date')).alias('date'),
        col('product').cast('STRING').alias('product'),
        col('quantity').cast('INTEGER').alias('quantity'),
        col('price').cast('DOUBLE').alias('price'),
        col('region').cast('STRING').alias('region')
    ).filter(col('price').is_not_null())

    silver_orders.write.save_as_table('SILVER_ORDERS', mode='overwrite')

    # Customer ingestion / normalization
    customers_df = session.read.option('skip_header', 1).csv(bronze_customers)
    silver_customers = customers_df.select(
        col('ID_CUSTOMER').cast('STRING').alias('id_customer'),
        col('NAME').cast('STRING').alias('name'),
        col('AGE').cast('INTEGER').alias('age'),
        col('GENDER').cast('STRING').alias('gender'),
        col('CITY').cast('STRING').alias('city')
    )
    silver_customers.write.save_as_table('SILVER_CUSTOMERS', mode='overwrite')

    # Build Gold fact table
    gold_fact_orders = silver_orders.select(
        col('date').cast('DATE').alias('date'),
        col('id_order'),
        col('id_customer'),
        col('product'),
        col('quantity'),
        col('price').alias('actual_price'),
        col('region'),
        (col('quantity') * col('price')).alias('revenue')
    )
    gold_fact_orders.write.save_as_table('GOLD_FACT_ORDERS', mode='overwrite')

    # Build Gold dimension table
    silver_customers.write.save_as_table('GOLD_DIM_CUSTOMERS', mode='overwrite')


if __name__ == '__main__':
    session = create_snowpark_session()
    try:
        run_pipeline(session)
        print('✅ Snowflake Snowpark pipeline executed successfully.')
    finally:
        session.close()
