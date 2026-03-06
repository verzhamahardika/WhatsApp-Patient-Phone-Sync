import pandas as pd
import json

from phone_normalizer import normalize_phone_number
from patient_updater import update_patient_phone


def main():

    print("Loading WhatsApp phone data...")

    # load CSV
    df = pd.read_csv("data/Whatsapp Data - Sheet.csv")

    # validate required columns
    required_columns = ["nik_identifier", "phone_number"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    # remove rows with empty phone number
    df = df.dropna(subset=["phone_number"])

    # normalize phone numbers
    df["phone_number"] = df["phone_number"].apply(normalize_phone_number)

    # create mapping NIK -> phone
    phone_map = dict(zip(df["nik_identifier"].astype(str), df["phone_number"]))

    print("Loaded phone numbers:", len(phone_map))


    print("Loading patient data...")

    # load patient JSON
    with open("data/patients-data.json", "r", encoding="utf-8") as f:
        patient_data = json.load(f)

    patients_before = patient_data["patients_before_phone_update"]


    print("Updating patient phone numbers...")

    updated_patients = update_patient_phone(patients_before, phone_map)


    print("Saving output...")

    with open("output/updated_patients.json", "w", encoding="utf-8") as f:
        json.dump(updated_patients, f, indent=2)


    print("✅ Phone sync completed successfully!")
    print("Output file: output/updated_patients.json")


if __name__ == "__main__":
    main()