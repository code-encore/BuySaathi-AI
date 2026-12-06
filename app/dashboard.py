
import json
import tempfile
from pathlib import Path
from datetime import datetime

import streamlit as st

from app.pdf_reader import extract_text_from_pdf
from app.image_reader import extract_text_from_image
from app.quotation_parser import parse_quotation
from app.main import evaluate_suppliers, quotations
from app.response_generator import generate_response
from app.message_guard import inspect_outbound_message


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ProcureMind AI",
    page_icon="🏭",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PO_FOLDER = PROJECT_ROOT / "data" / "purchase_orders"
PO_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #2563eb;
}
.subtitle {
    font-size: 16px;
    color: #9ca3af;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🏭 ProcureMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Intelligent Procurement Decision Agent for Indian MSMEs</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("⚙️ Dashboard Controls")

language = st.sidebar.selectbox(
    "Response Language",
    ["English", "Hinglish"]
)

st.sidebar.info(
    "Powered by Superlinked Inference Engine (SIE)"
)

st.sidebar.caption(
    "Human approval is required before generating a purchase order."
)


# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

st.subheader("📄 Upload Supplier Quotation")

uploaded_file = st.file_uploader(
    "Upload PDF, image or text quotation",
    type=["pdf", "png", "jpg", "jpeg", "txt"]
)

if uploaded_file is not None:

    file_name = uploaded_file.name
    extension = Path(file_name).suffix.lower()

    st.success(f"File uploaded: {file_name}")

    if st.button("🚀 Process Quotation", type="primary"):

        extracted_text = None
        extraction_error = None

        with st.spinner("Processing quotation..."):

            try:
                if extension in [".pdf", ".png", ".jpg", ".jpeg"]:

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=extension
                    ) as temp_file:

                        temp_file.write(uploaded_file.getbuffer())
                        temp_path = temp_file.name

                    try:
                        if extension == ".pdf":
                            result = extract_text_from_pdf(temp_path)
                        else:
                            result = extract_text_from_image(temp_path)

                        if result["success"]:
                            extracted_text = result["text"]
                        else:
                            extraction_error = result["error"]

                    finally:
                        Path(temp_path).unlink(missing_ok=True)

                elif extension == ".txt":
                    extracted_text = uploaded_file.getvalue().decode("utf-8")

            except Exception as error:
                extraction_error = str(error)

        if extraction_error:
            st.error(f"Extraction failed: {extraction_error}")
            st.stop()

        if not extracted_text or not extracted_text.strip():
            st.error("No readable quotation text found.")
            st.stop()

        parsed = parse_quotation(extracted_text)

        st.session_state["extracted_text"] = extracted_text
        st.session_state["parsed"] = parsed
        st.session_state["evaluation"] = None
        st.session_state["approved_po"] = None

        if parsed["success"]:

            new_quote = parsed["quotation"]

            comparison_data = [
                item for item in quotations
                if item["supplier"].strip().lower()
                != new_quote["supplier"].strip().lower()
            ]

            comparison_data.append(new_quote)

            evaluation = evaluate_suppliers(comparison_data)

            st.session_state["evaluation"] = evaluation

        st.rerun()


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

if "parsed" in st.session_state:

    parsed = st.session_state["parsed"]

    st.divider()
    st.subheader("📋 Quotation Analysis")

    with st.expander("View Extracted Text"):
        st.text(st.session_state["extracted_text"])

    if not parsed["success"]:

        st.error("Human Verification Required")

        st.write("The following details are missing:")

        for field in parsed["missing_fields"]:
            st.write(f"- {field}")

        st.warning(
            "The agent has abstained instead of making an unsafe decision."
        )

    else:

        quotation = parsed["quotation"]

        st.success("Quotation successfully extracted!")

        col1, col2, col3 = st.columns(3)

        col1.metric("Supplier", quotation["supplier"])
        col2.metric("Material", quotation["material"])
        col3.metric("Quantity", f'{quotation["quantity_kg"]:,.0f} kg')

        col4, col5, col6 = st.columns(3)

        col4.metric("Grade", quotation["grade"])
        col5.metric("Thickness", f'{quotation["thickness_mm"]:g} mm')
        col6.metric("Price", f'₹{quotation["price_per_kg"]:,.2f}/kg')

        evaluation = st.session_state["evaluation"]

        if evaluation:

            st.divider()
            st.subheader("📊 Supplier Comparison")

            rows = []

            for supplier in evaluation["evaluated_suppliers"]:

                rows.append({
                    "Supplier": supplier["supplier"],
                    "Material": supplier["material"],
                    "Price/kg": supplier["price_per_kg"],
                    "Total Cost": supplier["total_cost"],
                    "Delivery (days)": supplier["delivery_days"],
                    "Decision": supplier["status"],
                    "Reasons": ", ".join(supplier["reasons"]) or "All checks passed"
                })

            st.dataframe(
                rows,
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.subheader("🤖 Agent Recommendation")

            recommendation = evaluation["recommended_supplier"]

            if recommendation:

                st.success(f"Recommended Supplier: {recommendation}")

                selected_supplier = next(
                    item for item in evaluation["evaluated_suppliers"]
                    if item["supplier"] == recommendation
                )

                st.metric(
                    "Recommended Total Cost",
                    f'₹{selected_supplier["total_cost"]:,.2f}'
                )

                response_language = (
                    "hinglish" if language == "Hinglish" else "english"
                )

                st.info(
                    generate_response(evaluation, response_language)
                )

                st.warning(
                    "Purchase Order is pending human approval."
                )

                st.divider()
                st.subheader("🛡️ Human Approval")

                st.write(
                    "Review the quotation and supplier recommendation "
                    "before approving."
                )

                if st.button(
                    "✅ APPROVE & GENERATE PURCHASE ORDER",
                    type="primary"
                ):

                    now = datetime.now().strftime("%Y%m%d_%H%M%S")
                    po_number = f"PO_{now}"

                    purchase_order = {
                        "po_number": po_number,
                        "supplier": selected_supplier["supplier"],
                        "material": selected_supplier["material"],
                        "grade": selected_supplier["grade"],
                        "thickness_mm": selected_supplier["thickness_mm"],
                        "quantity_kg": selected_supplier["quantity_kg"],
                        "price_per_kg": selected_supplier["price_per_kg"],
                        "transport": selected_supplier["transport"],
                        "total_cost": selected_supplier["total_cost"],
                        "delivery_days": selected_supplier["delivery_days"],
                        "approval_status": "HUMAN_APPROVED",
                        "dispatch_status": "NOT_SENT"
                    }

                    po_path = PO_FOLDER / f"{po_number}.json"

                    with open(po_path, "w", encoding="utf-8") as file:
                        json.dump(
                            purchase_order,
                            file,
                            indent=4,
                            ensure_ascii=False
                        )

                    st.session_state["approved_po"] = purchase_order

                    st.rerun()

            else:

                st.error("No eligible supplier found.")

                st.warning(
                    "The agent will not recommend a supplier "
                    "when configured business rules fail."
                )


# --------------------------------------------------
# APPROVED PURCHASE ORDER
# --------------------------------------------------

if st.session_state.get("approved_po"):

    po = st.session_state["approved_po"]

    st.divider()
    st.subheader("📦 Purchase Order Generated")

    st.success("Human approval successful!")

    st.json(po)

    st.caption(
        "The PO is saved locally. It has NOT been sent to the supplier."
    )

    st.download_button(
        "⬇️ Download Purchase Order",
        data=json.dumps(po, indent=4, ensure_ascii=False),
        file_name=f'{po["po_number"]}.json',
        mime="application/json"
    )


# --------------------------------------------------
# OUTBOUND MESSAGE GUARD
# --------------------------------------------------

st.divider()
st.subheader("🛡️ Outbound Message Safety Check")

message = st.text_area(
    "Enter a message to inspect before sending",
    placeholder="Example: Price is fixed at Rs. 65 per kg."
)

if st.button("Check Message Safety"):

    if not message.strip():
        st.warning("Please enter a message.")
    else:
        guard_result = inspect_outbound_message(message)

        if guard_result["allowed"]:
            st.success(guard_result["status"])
        else:
            st.error(guard_result["status"])

        st.write("Detected risks:", guard_result["detected_risks"])
        st.caption(guard_result["reason"])


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "ProcureMind AI | Infer-a-Thon 2026 | "
    "AI-assisted procurement with human-controlled decisions"
)
