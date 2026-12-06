
import json
import os
from datetime import datetime

from app.process_supplier_pdf import process_supplier_pdf


def request_human_approval(pdf_path):

    # Process supplier quotation
    result = process_supplier_pdf(pdf_path)

    if not result["success"]:
        return result

    evaluation = result["supplier_evaluation"]

    if not evaluation["recommended_supplier"]:
        return {
            "success": False,
            "status": "NO_ELIGIBLE_SUPPLIER",
            "purchase_order_generated": False
        }

    # Find recommended supplier details
    recommended_name = evaluation["recommended_supplier"]

    recommended = next(
        supplier for supplier in evaluation["evaluated_suppliers"]
        if supplier["supplier"] == recommended_name
        and supplier["status"] == "ELIGIBLE"
    )

    print("\n========== PROCUREMENT RECOMMENDATION ==========")
    print("Supplier:", recommended["supplier"])
    print("Material:", recommended["material"])
    print("Quantity:", recommended["quantity_kg"], "kg")
    print("Total Cost: Rs.", recommended["total_cost"])
    print("Delivery:", recommended["delivery_days"], "days")

    print("\nHuman approval is required before generating the PO.")

    approval = input(
        "\nType APPROVE to authorize PO generation: "
    ).strip()

    if approval != "APPROVE":
        return {
            "success": True,
            "status": "NOT_APPROVED",
            "purchase_order_generated": False,
            "message": "Human approval was not received."
        }

    # Generate PO only after explicit approval
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    po_number = f"PO_{timestamp}"

    purchase_order = {
        "po_number": po_number,
        "supplier": recommended["supplier"],
        "material": recommended["material"],
        "grade": recommended["grade"],
        "thickness_mm": recommended["thickness_mm"],
        "quantity_kg": recommended["quantity_kg"],
        "price_per_kg": recommended["price_per_kg"],
        "transport": recommended["transport"],
        "total_cost": recommended["total_cost"],
        "delivery_days": recommended["delivery_days"],
        "approval_status": "HUMAN_APPROVED",
        "dispatch_status": "NOT_SENT"
    }

    # Save approved PO locally
    output_dir = "data/purchase_orders"
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(
        output_dir,
        f"{po_number}.json"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            purchase_order,
            file,
            indent=4,
            ensure_ascii=False
        )

    return {
        "success": True,
        "status": "HUMAN_APPROVED",
        "purchase_order_generated": True,
        "purchase_order_sent": False,
        "purchase_order_file": output_path,
        "purchase_order": purchase_order
    }


if __name__ == "__main__":

    pdf_path = input(
        "Enter supplier quotation PDF path: "
    ).strip().strip('"')

    final_result = request_human_approval(pdf_path)

    print("\n========== FINAL RESULT ==========")

    print(json.dumps(
        final_result,
        indent=4,
        ensure_ascii=False
    ))
