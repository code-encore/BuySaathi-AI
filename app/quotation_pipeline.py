
import json

from app.pdf_reader import extract_text_from_pdf
from app.quotation_parser import parse_quotation


def process_quotation_pdf(pdf_path):

    # Step 1: Extract text from PDF
    pdf_result = extract_text_from_pdf(pdf_path)

    if not pdf_result["success"]:
        return {
            "success": False,
            "stage": "PDF_EXTRACTION",
            "error": pdf_result["error"]
        }

    # Step 2: Convert extracted text into structured JSON
    parsed_result = parse_quotation(pdf_result["text"])

    return {
        "success": parsed_result["success"],
        "source_file": pdf_path,
        "quotation": parsed_result["quotation"],
        "missing_fields": parsed_result["missing_fields"],
        "status": (
            "READY_FOR_EVALUATION"
            if parsed_result["success"]
            else "HUMAN_VERIFICATION_REQUIRED"
        )
    }


if __name__ == "__main__":

    pdf_path = input("Enter quotation PDF path: ").strip().strip('"')

    result = process_quotation_pdf(pdf_path)

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))
