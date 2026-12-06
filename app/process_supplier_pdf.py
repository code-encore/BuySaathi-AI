
import json

from app.quotation_pipeline import process_quotation_pdf
from app.main import evaluate_suppliers, quotations


def process_supplier_pdf(pdf_path):

    # Step 1: Extract and parse PDF
    pdf_result = process_quotation_pdf(pdf_path)

    if not pdf_result["success"]:
        return {
            "success": False,
            "stage": "PDF_PROCESSING",
            "error": pdf_result.get("error", "Quotation parsing failed"),
            "status": "HUMAN_VERIFICATION_REQUIRED"
        }

    new_quotation = pdf_result["quotation"]

    # Step 2: Validate extracted fields
    required_fields = [
        "supplier",
        "material",
        "grade",
        "thickness_mm",
        "quantity_kg",
        "price_per_kg",
        "delivery_days",
        "transport"
    ]

    missing = [
        field for field in required_fields
        if new_quotation.get(field) is None
    ]

    if missing:
        return {
            "success": False,
            "missing_fields": missing,
            "status": "HUMAN_VERIFICATION_REQUIRED"
        }

    # Step 3: Avoid duplicate supplier entries
    comparison_data = [
        item for item in quotations
        if item["supplier"].strip().lower()
        != new_quotation["supplier"].strip().lower()
    ]

    # Add the newly extracted quotation
    comparison_data.append(new_quotation)

    # Step 4: Evaluate all suppliers
    evaluation = evaluate_suppliers(comparison_data)

    return {
        "success": True,
        "source_file": pdf_path,
        "extracted_quotation": new_quotation,
        "supplier_evaluation": evaluation,
        "status": evaluation["decision"],
        "purchase_order_created": False
    }


if __name__ == "__main__":

    pdf_path = input(
        "Enter supplier quotation PDF path: "
    ).strip().strip('"')

    result = process_supplier_pdf(pdf_path)

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))

