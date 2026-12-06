
import json

from app.image_reader import extract_text_from_image
from app.quotation_parser import parse_quotation
from app.main import evaluate_suppliers, quotations


def process_quotation_image(image_path):

    # Step 1: OCR
    image_result = extract_text_from_image(image_path)

    if not image_result["success"]:
        return {
            "success": False,
            "stage": "IMAGE_EXTRACTION",
            "error": image_result["error"]
        }

    # Step 2: Parse extracted text
    parsed = parse_quotation(image_result["text"])

    if not parsed["success"]:
        return {
            "success": False,
            "stage": "QUOTATION_PARSING",
            "extracted_text": image_result["text"],
            "quotation": parsed["quotation"],
            "missing_fields": parsed["missing_fields"],
            "status": "HUMAN_VERIFICATION_REQUIRED"
        }

    new_quotation = parsed["quotation"]

    # Step 3: Prepare supplier comparison
    comparison_data = [
        item for item in quotations
        if item["supplier"].strip().lower()
        != new_quotation["supplier"].strip().lower()
    ]

    comparison_data.append(new_quotation)

    # Step 4: Evaluate suppliers using SIE and business rules
    evaluation = evaluate_suppliers(comparison_data)

    return {
        "success": True,
        "source_file": image_path,
        "extracted_text": image_result["text"],
        "extracted_quotation": new_quotation,
        "supplier_evaluation": evaluation,
        "status": evaluation["decision"],
        "purchase_order_created": False
    }


if __name__ == "__main__":

    image_path = input(
        "Enter quotation image path: "
    ).strip().strip('"')

    result = process_quotation_image(image_path)

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))
