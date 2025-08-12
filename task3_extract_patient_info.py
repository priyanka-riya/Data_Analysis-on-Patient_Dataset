import pandas as pd

# Load datasets
care_reception = pd.read_csv("care_reception.csv")
patients = pd.read_csv("patients.csv")

print("Care Reception columns:", care_reception.columns.tolist())
print("Patients columns:", patients.columns.tolist())

# Merge care_reception.patient_id with patients.id
merged_df = care_reception.merge(
    patients,
    left_on="patient_id",
    right_on="id",
    how="inner"
)

# Create full name column
merged_df["full_name"] = merged_df["first_name"].fillna('') + " " + merged_df["last_name"].fillna('')

# Extract only required columns
patients_info = merged_df[["full_name", "date_of_birth"]]

# Drop duplicates
patients_info = patients_info.drop_duplicates()

# Validate: remove rows where DOB or name is missing
patients_info = patients_info.dropna(subset=["full_name", "date_of_birth"])
patients_info = patients_info[patients_info["full_name"].str.strip() != ""]

# Save to CSV
patients_info.to_csv("patients_info.csv", index=False)

print("✅ Patients info extracted and saved to patients_info.csv")
print(patients_info.head())
