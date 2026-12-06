
import json

from app.material_matcher import match_material


# Factory purchase requirements
REQUEST = {
    "material": "MS Plate",
    "grade": "IS 2062 E250",
    "thickness_mm": 10,
    "quantity_kg": 500
}


# Synthetic supplier quotations
quotations = [
    {
        "supplier": "SteelMart",
        "material": "MS Plate",
        "grade": "IS 2062 E250",
        "thickness_mm": 10,
        "quantity_kg": 500,
        "price_per_kg": 65,
        "delivery_days": 3,
        "transport": 1000
    },
    {
        "supplier": "Metro Steel",
        "material": "Mild Steel Plate",
        "grade": "IS 2062 E250",
        "thickness_mm": 10,
        "quantity_kg": 500,
        "price_per_kg": 62,
        "delivery_days": 8,
        "transport": 0
    },
    {
        "supplier": "Bharat Metals",
        "material": "MS Sheet",
        "grade": "IS 2062 E250",
        "thickness_mm": 10,
        "quantity_kg": 500,
        "price_per_kg": 67,
        "delivery_days": 2,
        "transport": 500
    }
]


# Factory purchasing rules
MAX_DELIVERY_DAYS = 5
MAX_BUDGET = 34000


def evaluate_suppliers(data):

    evaluated = []

    for supplier in data:

        reasons = []

        # Step 1: Verify material using SIE
        material_result = match_material(
            REQUEST["material"],
            [{"material": supplier["material"]}]
        )

        if not material_result["matched"]:
            reasons.append(
                "Material mismatch or human verification required"
            )

        # Step 2: Verify technical specifications
        if supplier["grade"] != REQUEST["grade"]:
            reasons.append("Grade mismatch")

        if supplier["thickness_mm"] != REQUEST["thickness_mm"]:
            reasons.append("Thickness mismatch")

        if supplier["quantity_kg"] != REQUEST["quantity_kg"]:
            reasons.append("Quantity mismatch")

        # Step 3: Calculate total cost
        total = (
            supplier["quantity_kg"]
            * supplier["price_per_kg"]
            + supplier["transport"]
        )

        if supplier["delivery_days"] > MAX_DELIVERY_DAYS:
            reasons.append("Delivery exceeds deadline")

        if total > MAX_BUDGET:
            reasons.append("Exceeds purchasing budget")

        evaluated.append({
            **supplier,
            "total_cost": total,
            "material_match": material_result,
            "status": "HOLD" if reasons else "ELIGIBLE",
            "reasons": reasons
        })

    # Step 4: Select lowest-cost eligible supplier
    eligible = [
        item for item in evaluated
        if item["status"] == "ELIGIBLE"
    ]

    recommendation = None

    if eligible:
        recommendation = min(
            eligible,
            key=lambda x: x["total_cost"]
        )

    # Step 5: Human approval required before purchase
    return {
        "requested_material": REQUEST,
        "evaluated_suppliers": evaluated,
        "recommended_supplier": (
            recommendation["supplier"]
            if recommendation else None
        ),
        "decision": (
            "PENDING_HUMAN_APPROVAL"
            if recommendation else "NO_ELIGIBLE_SUPPLIER"
        ),
        "purchase_order_created": False
    }


if __name__ == "__main__":

    result = evaluate_suppliers(quotations)

    print(json.dumps(result, indent=4))
