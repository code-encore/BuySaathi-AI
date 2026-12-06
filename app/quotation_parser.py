
import re
import json


def extract_field(text, aliases):
    labels = "|".join(re.escape(x) for x in aliases)

    pattern = rf"^\s*(?:{labels})\s*[:=-]\s*(.*?)\s*$"

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    return match.group(1).strip() if match else None


def extract_number(text, aliases):

    labels = "|".join(re.escape(x) for x in aliases)

    pattern = (
        rf"^\s*(?:{labels})\s*[:=-]\s*"
        rf"(?:Rs\.?|₹)?\s*"
        rf"([\d,]+(?:\.\d+)?)"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if not match:
        return None

    try:
        return float(match.group(1).replace(",", ""))
    except ValueError:
        return None


def parse_quotation(text):

    quotation = {
        "supplier": extract_field(
            text,
            ["Supplier", "Vendor", "Supplier name", "Supplier ka naam"]
        ),

        "material": extract_field(
            text,
            ["Material", "Item", "Maal", "Product"]
        ),

        "grade": extract_field(
            text,
            ["Grade", "Quality", "Material grade"]
        ),

        "thickness_mm": extract_number(
            text,
            ["Thickness", "Motai", "Motaai"]
        ),

        "quantity_kg": extract_number(
            text,
            ["Quantity", "Qty", "Maatra", "Order quantity"]
        ),

        "price_per_kg": extract_number(
            text,
            ["Price", "Rate", "Daam", "Bhav"]
        ),

        "delivery_days": extract_number(
            text,
            ["Delivery", "Delivery time", "Lead time", "Delivery ka time"]
        ),

        "transport": extract_number(
            text,
            ["Transportation", "Transport", "Freight", "Bhada"]
        )
    }

    missing_fields = [
        key for key, value in quotation.items()
        if value is None
    ]

    if quotation["delivery_days"] is not None:
        quotation["delivery_days"] = int(
            quotation["delivery_days"]
        )

    return {
        "success": len(missing_fields) == 0,
        "quotation": quotation,
        "missing_fields": missing_fields
    }


if __name__ == "__main__":

    sample_text = """
    Supplier: SteelMart
    Material: MS Plate
    Grade: IS 2062 E250
    Thickness: 10 mm
    Quantity: 500 kg
    Price: Rs. 65 per kg
    Delivery: 3 days
    Transportation: Rs. 1000
    """

    result = parse_quotation(sample_text)

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))
