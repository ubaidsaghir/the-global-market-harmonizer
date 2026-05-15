import requests
import json
import csv
from datetime import date
import os
from dotenv import load_dotenv
import boto3

load_dotenv()

AWS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET = os.getenv("AWS_SECRET_ACCESS_KEY")
REGION = os.getenv("AWS_REGION")
S3_BUCKET = os.getenv("S3_BUCKET")

LOCAL_PATH = r"D:\Work\Data Engineering\Code\final_project\data"

s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_KEY,
    aws_secret_access_key=AWS_SECRET,
    region_name=REGION
)

url = "https://api.frankfurter.app/latest?from=USD&to=EUR,GBP,JPY"


def get_exchange_rates():
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print("Exchange API Error:", e)
        return None

def save_csv(data):
    today = date.today()
    filename = f"exchange_rates_{today}.csv"
    file_path = os.path.join(LOCAL_PATH, filename)

    os.makedirs(LOCAL_PATH, exist_ok=True)

    rates = data["rates"]

    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["currency", "rate"])

        for k, v in rates.items():
            writer.writerow([k, v])

    print("CSV Saved:", file_path)
    return file_path


def upload_to_s3(file_path, folder):

    try:
        today = date.today()
        filename = os.path.basename(file_path)
        s3_key = f"{folder}/{filename}"

        s3.upload_file(file_path, S3_BUCKET, s3_key)
        print("Uploaded to S3:", s3_key)

    except Exception as e:
        print("S3 Upload Error:", e)


if __name__ == "__main__":

    data = get_exchange_rates()

    if data:

        csv_path = save_csv(data)

        upload_to_s3(csv_path, "exchange_rates_csv")