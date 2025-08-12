from minio import Minio
import os
import pandas as pd

# --- MinIO Setup and Upload ---
client = Minio(
    "localhost:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)

bucket_name = "my-bucket"
if not client.bucket_exists(bucket_name):
    client.make_bucket(bucket_name)
    print(f"Bucket '{bucket_name}' created.")
else:
    print(f"Bucket '{bucket_name}' already exists.")

csv_folder = r"C:\Users\priyanka\Downloads\Patient_Data"

for file_name in os.listdir(csv_folder):
    if file_name.endswith(".csv"):
        local_path = os.path.join(csv_folder, file_name)
        object_name = f"raw/data/{file_name}"
        client.fput_object(bucket_name, object_name, local_path)
        print(f"Uploaded {file_name} to MinIO at {object_name}")

# --- Data Loading and Cleaning Helper ---
def load_and_clean_csv(filename, key_columns=[]):
    path = os.path.join(csv_folder, filename)
    df = pd.read_csv(path)
    
    # Drop fully empty rows
    df.dropna(how="all", inplace=True)
    
    # Convert key columns to string for consistent merges
    for col in key_columns:
        if col in df.columns:
            df[col] = df[col].astype(str)
    
    # Fill NaNs safely without chained assignment warning
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].fillna("")
        else:
            df[col] = df[col].fillna(0)
    return df

# --- Load and Clean Data ---
care = load_and_clean_csv("care_reception.csv", key_columns=["participation_id", "patient_id"])
event = load_and_clean_csv("event.csv", key_columns=["id"])
participation = load_and_clean_csv("participation.csv", key_columns=["id", "event_id"])
patients = load_and_clean_csv("patients.csv", key_columns=["id"])
# evaluation = load_and_clean_csv("evaluation.csv", key_columns=["participation_id"])  # Uncomment if available

# --- Merge DataFrames ---
df = participation.copy()

# Merge participation with event
df = df.merge(event, how="left", left_on="event_id", right_on="id", suffixes=("", "_event"))
df.drop(columns=["id_event"], inplace=True, errors='ignore')

# Merge participation with care_reception to get patient_id
df = df.merge(care, how="left", left_on="id", right_on="participation_id", suffixes=("", "_care"))

# Merge with patients on patient_id from care_reception
df = df.merge(patients, how="left", left_on="patient_id", right_on="id", suffixes=("", "_patient"))

# Uncomment below if evaluation is loaded
# df = df.merge(evaluation, how="left", left_on="id", right_on="participation_id", suffixes=("", "_evaluation"))

# --- Final NaN Filling ---
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].fillna("NA")

for col in df.select_dtypes(include=['int64', 'float64']).columns:
    df[col] = df[col].fillna(0)

# --- Save Unified Dataset ---
output_path = os.path.join(csv_folder, "unified_dataset.csv")
df.to_csv(output_path, index=False)

print(f"Unified dataset saved at {output_path}")
print(f"Unified dataset shape: {df.shape}")
