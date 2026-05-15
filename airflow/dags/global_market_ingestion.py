from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import boto3
import os
from dotenv import load_dotenv


load_dotenv()

AWS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET = os.getenv("AWS_SECRET_ACCESS_KEY")
REGION = os.getenv("AWS_REGION")

S3_BUCKET = "final-project-bucket121"

EXCHANGE_FILE = "/opt/airflow/data/exchange_rates_2026-05-12.csv"
PRODUCT_FILE = "/opt/airflow/data/products_2026-05-12.csv"

s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_KEY,
    aws_secret_access_key=AWS_SECRET,
    region_name=REGION
)

def upload_exchange_file():

    s3.upload_file(
        EXCHANGE_FILE,
        S3_BUCKET,
        "exchange_rates/exchange_rates_2026-05-12.csv"
    )

    print("Exchange file uploaded to S3")

def upload_product_file():

    s3.upload_file(
        PRODUCT_FILE,
        S3_BUCKET,
        "products/products_2026-05-12.csv"
    )

    print("Product file uploaded to S3")

with DAG(
    dag_id="Global_Market_Ingestion",
    start_date=datetime(2026, 5, 12),
    schedule="@daily",
    catchup=False
) as dag:

    exchange_task = PythonOperator(
        task_id="upload_exchange_file",
        python_callable=upload_exchange_file
    )

    product_task = PythonOperator(
        task_id="upload_product_file",
        python_callable=upload_product_file
    )

    exchange_task >> product_task