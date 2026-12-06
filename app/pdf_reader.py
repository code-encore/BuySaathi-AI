
import pymupdf
import json
import os


def extract_text_from_pdf(pdf_path):

    if not os.path.exists(pdf_path):
        return {
            "success": False,
            "error": "PDF file not found."
        }

    try:
        document = pymupdf.open(pdf_path)

        extracted_text = ""

        for page_number, page in enumerate(document, start=1):
            extracted_text += (
                f"\n--- Page {page_number} ---\n"
                + page.get_text()
            )

        document.close()

        if not extracted_text.strip():
            return {
                "success": False,
                "error": "No selectable text found. This may be a scanned PDF."
            }

        return {
            "success": True,
            "text": extracted_text.strip()
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


if __name__ == "__main__":

    pdf_path = input("Enter PDF path: ").strip().strip('"')

    result = extract_text_from_pdf(pdf_path)

    print(json.dumps(result, indent=4, ensure_ascii=False))
