import re

def normalize_phone_number(phone):

    if not phone:
        return None

    phone = str(phone)

    # remove spaces, dash, brackets
    phone = re.sub(r"[^\d+]", "", phone)

    if phone.startswith("08"):
        phone = "+628" + phone[2:]

    elif phone.startswith("628"):
        phone = "+" + phone

    elif phone.startswith("8"):
        phone = "+62" + phone

    elif phone.startswith("62"):
        phone = "+" + phone

    elif phone.startswith("+62"):
        phone = phone

    else:
        phone = "+62" + phone

    return phone