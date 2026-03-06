# WhatsApp Patient Phone Sync

This project implements a script to synchronize WhatsApp phone numbers from a Google Sheet into FHIR Patient resources.

The script reads patient phone numbers from a CSV file and updates the corresponding patients based on their NIK identifier.

---

## Project Structure


---

# How It Works

The script performs the following steps:

1. Load WhatsApp phone numbers from the CSV file
2. Normalize phone numbers into international format
3. Match patients using the NIK identifier
4. Update the patient's telecom entry with the mobile phone number
5. Save the updated patient bundle as JSON

---

# Installation

Install required dependency:

"pip install pandas"


---

# How to Run

Run the script from the project root directory:

"python src/main.py"


After running, the updated patient bundle will be saved in:

"output/updated_patients.json"


---

# Phone Number Normalization

Phone numbers are normalized into international Indonesian format.

Examples:

"08123456789 → +628123456789

628123456789 → +628123456789

+628123456789 → +628123456789"



Formatting characters such as spaces, dashes, and brackets are removed.

---

# Assumptions

- Each row in the spreadsheet contains a valid `nik_identifier`.
- Phone numbers may appear in different formats and must be normalized.
- Only the `mobile` telecom entry is updated.
- If a patient has no matching NIK in the sheet, the patient resource is left unchanged.

---

# Edge Cases Handled

The script handles the following cases:

- Missing phone numbers
- Different phone number formats
- Patients without existing telecom entries
- Extra formatting characters in phone numbers

---

# Output

The script generates an updated patient bundle:
