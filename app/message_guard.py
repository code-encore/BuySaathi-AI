
import re
import json


RISK_PATTERNS = {
    "PRICE_COMMITMENT": [
        r"\b(price|rate)\s+(is\s+)?(fixed|final|confirmed)\b",
        r"\bwe agree to (the )?price\b",
        r"\brate pakka hai\b",
        r"\bprice confirm hai\b"
    ],

    "PAYMENT_COMMITMENT": [
        r"\b(we will pay|payment confirmed|advance payment approved)\b",
        r"\bpayment kar denge\b",
        r"\badvance bhej denge\b"
    ],

    "DELIVERY_COMMITMENT": [
        r"\b(delivery is guaranteed|we guarantee delivery)\b",
        r"\bdelivery confirmed\b",
        r"\bdelivery pakki hai\b"
    ],

    "ORDER_COMMITMENT": [
        r"\b(order confirmed|purchase order approved)\b",
        r"\border confirm hai\b",
        r"\bpo approved\b"
    ]
}


def inspect_outbound_message(
    message,
    human_approved=False
):

    detected_risks = []

    for risk_type, patterns in RISK_PATTERNS.items():

        for pattern in patterns:

            if re.search(
                pattern,
                message,
                re.IGNORECASE
            ):
                detected_risks.append(risk_type)
                break

    if detected_risks and not human_approved:
        return {
            "allowed": False,
            "status": "BLOCKED",
            "detected_risks": detected_risks,
            "reason": "Human approval required for business commitments."
        }

    if detected_risks and human_approved:
        return {
            "allowed": True,
            "status": "APPROVED_FOR_REVIEW",
            "detected_risks": detected_risks,
            "reason": "Human approval flag provided. Verify authorization before sending."
        }

    return {
        "allowed": True,
        "status": "ALLOWED_FOR_REVIEW",
        "detected_risks": [],
        "reason": "No configured commitment phrase detected."
    }


if __name__ == "__main__":

    test_messages = [
        "Please share your latest quotation for MS Plate.",
        "Price is fixed at Rs. 65 per kg.",
        "We will pay the advance tomorrow.",
        "Delivery is guaranteed within 3 days.",
        "Order confirmed, please proceed."
    ]

    for message in test_messages:

        result = inspect_outbound_message(message)

        print("\nMessage:", message)
        print(json.dumps(result, indent=4))
