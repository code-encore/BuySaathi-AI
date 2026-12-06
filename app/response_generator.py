
def generate_response(evaluation, language="english"):

    supplier = evaluation.get("recommended_supplier")
    decision = evaluation.get("decision")

    if language.lower() == "hinglish":

        if supplier:
            return (
                f"Supplier recommendation: {supplier}. "
                "Quotation business rules pass karta hai. "
                "Purchase order generate karne se pehle "
                "human approval zaroori hai."
            )

        return (
            "Abhi koi eligible supplier nahi mila. "
            "Quotation mein mismatch ya business rule violation hai. "
            "Please details verify karein."
        )

    else:

        if supplier:
            return (
                f"Recommended supplier: {supplier}. "
                "The quotation satisfies the configured business rules. "
                "Human approval is required before generating "
                "the purchase order."
            )

        return (
            "No eligible supplier was found. "
            "One or more quotations failed the configured checks. "
            "Please verify the quotation details."
        )


if __name__ == "__main__":

    sample_evaluation = {
        "recommended_supplier": "Bharat Steel",
        "decision": "PENDING_HUMAN_APPROVAL"
    }

    print("ENGLISH RESPONSE:")
    print(generate_response(sample_evaluation, "english"))

    print("\nHINGLISH RESPONSE:")
    print(generate_response(sample_evaluation, "hinglish"))
