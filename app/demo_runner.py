
import json

from app.quotation_parser import parse_quotation
from app.quotation_pipeline import process_quotation_pdf
from app.image_pipeline import process_quotation_image
from app.main import evaluate_suppliers, quotations
from app.response_generator import generate_response


def print_case(number, title, result):
    print("\n" + "=" * 65)
    print(f"DEMO CASE {number}: {title}")
    print("=" * 65)
    print(json.dumps(result, indent=4, ensure_ascii=False))


def run_demo():

    # CASE 1: English PDF
    pdf_result = process_quotation_pdf(
        "data/quotations/steelmart_quote.pdf"
    )
    print_case(1, "English PDF quotation extraction", pdf_result)

    # CASE 2: English image OCR
    image_result = process_quotation_image(
        "data/quotations/steelmart_quote.png"
    )
    print_case(2, "English image quotation with OCR", image_result)

    # CASE 3: Hinglish text
    hinglish_text = """
    Supplier ka naam: Bharat Steel
    Maal: MS Plate
    Grade: IS 2062 E250
    Motai: 10 mm
    Maatra: 500 kg
    Rate: Rs. 64 per kg
    Delivery: 4 din
    Bhada: Rs. 800
    """

    parsed = parse_quotation(hinglish_text)

    if parsed["success"]:
        new_supplier = parsed["quotation"]

        comparison_data = [
            item for item in quotations
            if item["supplier"].lower()
            != new_supplier["supplier"].lower()
        ]

        comparison_data.append(new_supplier)
        evaluation = evaluate_suppliers(comparison_data)

        hinglish_result = {
            "input_language": "Hinglish",
            "parsed_quotation": new_supplier,
            "supplier_evaluation": evaluation,
            "customer_response": generate_response(
                evaluation, "hinglish"
            ),
            "purchase_order_created": False
        }
    else:
        hinglish_result = {
            "success": False,
            "status": "HUMAN_VERIFICATION_REQUIRED",
            "missing_fields": parsed["missing_fields"]
        }

    print_case(3, "Hinglish text quotation and response", hinglish_result)

    # CASE 4: Ambiguous quotation
    ambiguous_text = """
    Supplier: Unknown Vendor
    Material: Steel
    Quantity: 500 kg
    """

    ambiguous_result = parse_quotation(ambiguous_text)

    if not ambiguous_result["success"]:
        ambiguous_result["status"] = "HUMAN_VERIFICATION_REQUIRED"
        ambiguous_result["agent_response"] = (
            "Some quotation details are missing. "
            "Please provide the grade, thickness, price, "
            "delivery time and transportation cost."
        )

    print_case(4, "Ambiguous quotation - agent abstains", ambiguous_result)

    # CASE 5: Business rule violation
    metro_only = [
        item for item in quotations
        if item["supplier"] == "Metro Steel"
    ]

    hold_result = evaluate_suppliers(metro_only)
    hold_result["customer_response"] = generate_response(
        hold_result, "english"
    )

    print_case(5, "Business rule violation - delivery deadline", hold_result)

    print("\n" + "=" * 65)
    print("ALL FIVE DEMO CASES COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    run_demo()
