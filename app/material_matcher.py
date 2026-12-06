
import os
import math

from dotenv import load_dotenv
from sie_sdk import SIEClient
from sie_sdk.types import Item

# Load API key
load_dotenv()

API_KEY = os.getenv("SIE_API_KEY")

if not API_KEY:
    raise ValueError("SIE_API_KEY missing from .env")

# Connect to Superlinked Inference Engine
client = SIEClient(
    "https://api.superlinked.com",
    api_key=API_KEY
)

MODEL = "Snowflake/snowflake-arctic-embed-l-v2.0"

# Provisional threshold; tune using real test data
MIN_SIMILARITY = 0.65


def normalize_material(material):
    """Expand common material abbreviations."""

    material = material.lower().strip()

    aliases = {
        "ms": "mild steel",
        "ss": "stainless steel"
    }

    words = material.split()

    normalized_words = [
        aliases.get(word, word)
        for word in words
    ]

    return " ".join(normalized_words)


def get_material_form(material):
    """Identify physical product form."""

    material = material.lower()

    if "plate" in material:
        return "plate"

    if "sheet" in material:
        return "sheet"

    return None


def cosine_similarity(vector_a, vector_b):
    """Calculate cosine similarity between embeddings."""

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    magnitude_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return float(
        dot_product / (magnitude_a * magnitude_b)
    )


def match_material(input_material, catalogue):
    """Match supplier material description against catalogue."""

    normalized_input = normalize_material(input_material)

    input_form = get_material_form(normalized_input)

    # Do not guess an unknown product form
    if input_form is None:
        return {
            "matched": False,
            "reason": "Material form unclear. Human verification required."
        }

    # Only compare materials with the same physical form
    candidates = [
        item for item in catalogue
        if get_material_form(
            normalize_material(item["material"])
        ) == input_form
    ]

    if not candidates:
        return {
            "matched": False,
            "reason": "No compatible material found."
        }

    # Generate embeddings using SIE
    texts = [normalized_input] + [
        normalize_material(item["material"])
        for item in candidates
    ]

    embeddings = client.encode(
        MODEL,
        [Item(text=text) for text in texts]
    )

    input_vector = embeddings[0]["dense"]

    best_match = None
    best_score = -1.0

    for index, candidate in enumerate(candidates):

        candidate_vector = embeddings[index + 1]["dense"]

        score = cosine_similarity(
            input_vector,
            candidate_vector
        )

        if score > best_score:
            best_score = score
            best_match = candidate

    # Abstain when confidence score is below threshold
    if best_score < MIN_SIMILARITY:
        return {
            "matched": False,
            "reason": "Similarity too low. Human verification required.",
            "similarity": round(float(best_score), 4)
        }

    return {
        "matched": True,
        "matched_material": best_match["material"],
        "similarity": round(float(best_score), 4)
    }


if __name__ == "__main__":

    catalogue = [
        {"material": "Mild Steel Plate"},
        {"material": "Mild Steel Sheet"},
        {"material": "Stainless Steel Plate"},
        {"material": "Stainless Steel Sheet"}
    ]

    test_materials = [
        "MS Plate",
        "Mild Steel Plate",
        "MS Sheet",
        "SS Plate",
        "Steel Item"
    ]

    for material in test_materials:

        result = match_material(
            material,
            catalogue
        )

        print(f"\nInput: {material}")
        print(result)
