
import pytesseract
from PIL import Image
import os


# Windows Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_from_image(image_path):

    if not os.path.exists(image_path):
        return {
            "success": False,
            "error": "Image file not found."
        }

    try:
        image = Image.open(image_path)

        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        if not extracted_text.strip():
            return {
                "success": False,
                "error": "No readable text found in image."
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

    image_path = input(
        "Enter quotation image path: "
    ).strip().strip('"')

    result = extract_text_from_image(image_path)

    print(result)
