from minio import Minio
from minio.error import S3Error
import os

# MinIO client setup
client = Minio(
    "localhost:9000",  # Your MinIO server address
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)

# Bucket name and local file path
bucket_name = "patient-data"
local_file = "patients_info.csv"  # Your processed file
minio_path = "raw/patient/patients_info.csv"  # Updated path

try:
    # Create bucket if not exists
    if not client.bucket_exists(bucket_name):
        client.make_bucket(bucket_name)
        print(f"Bucket '{bucket_name}' created.")
    else:
        print(f"Bucket '{bucket_name}' already exists.")

    # Upload file
    client.fput_object(bucket_name, minio_path, local_file)
    print(f"✅ File '{local_file}' uploaded to MinIO as '{minio_path}'")

    # Verify upload
    stat = client.stat_object(bucket_name, minio_path)
    print(f"📂 Verified upload — File size: {stat.size} bytes, Last modified: {stat.last_modified}")

except S3Error as e:
    print("❌ Error occurred:", e)
