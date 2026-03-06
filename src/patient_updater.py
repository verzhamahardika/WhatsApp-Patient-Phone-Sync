def update_patient_phone(patients_bundle, phone_map):
    """
    Update patient telecom phone number based on NIK
    """

    # Handle both list and dict formats
    if isinstance(patients_bundle, list):
        entries = patients_bundle
    else:
        entries = patients_bundle.get("entry", [])

    for entry in entries:

        patient = entry.get("resource", {})

        identifiers = patient.get("identifier", [])

        nik_value = None

        for identifier in identifiers:
            if "nik" in identifier.get("system", ""):
                nik_value = identifier.get("value")

        if nik_value and nik_value in phone_map:

            phone_number = phone_map[nik_value]

            patient["telecom"] = [
                {
                    "system": "phone",
                    "value": phone_number,
                    "use": "mobile"
                }
            ]

    return patients_bundle