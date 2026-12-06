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
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PO_FOLDER = PROJECT_ROOT / "data" / "purchase_orders"
PO_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

DEFAULTS = {
    "language": "English",
    "extracted_text": None,
    "parsed": None,
    "evaluation": None,
    "approved_po": None,
    "last_filename": None,
    "guard_result": None,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# CUSTOM THEME
# --------------------------------------------------

st.markdown(
    """
    <style>
    :root {
        --pm-bg: #080e1b;
        --pm-panel: #111d30;
        --pm-panel-2: #142238;
        --pm-border: #263750;
        --pm-text: #edf3ff;
        --pm-muted: #91a4c0;
        --pm-blue: #4388ff;
        --pm-green: #20c997;
    }

    .stApp {
        background: var(--pm-bg);
        color: var(--pm-text);
    }

    [data-testid="stHeader"] {
        background: rgba(8, 14, 27, 0.92);
    }

    [data-testid="stSidebar"] {
        background: #0e1728;
        border-right: 1px solid #263750;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4, p, label, span {
        color: var(--pm-text);
    }

    .pm-brand {
        font-size: 1.55rem;
        font-weight: 850;
        letter-spacing: -0.6px;
        color: #f4f7ff;
        margin-bottom: 0.1rem;
    }

    .pm-brand span, .pm-title span {
        color: var(--pm-blue);
    }

    .pm-kicker {
        color: var(--pm-muted);
        font-size: 0.72rem;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .pm-title {
        font-size: 2.25rem;
        font-weight: 850;
        letter-spacing: -1px;
        line-height: 1.15;
        margin: 0;
    }

    .pm-subtitle {
        color: var(--pm-muted);
        font-size: 0.98rem;
        margin-top: 0.55rem;
    }

    .pm-status {
        display: inline-block;
        padding: 0.42rem 0.8rem;
        border-radius: 999px;
        border: 1px solid rgba(32, 201, 151, 0.35);
        color: #48e0b2;
        background: rgba(32, 201, 151, 0.10);
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.7px;
    }

    .pm-card {
        background: linear-gradient(145deg, #142238, #101b2d);
        border: 1px solid var(--pm-border);
        border-radius: 16px;
        padding: 1.15rem 1.25rem;
        min-height: 122px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    }

    .pm-card-label {
        color: #9db0cb;
        text-transform: uppercase;
        letter-spacing: 0.9px;
        font-size: 0.70rem;
        font-weight: 800;
    }

    .pm-card-value {
        color: #f5f8ff;
        font-size: 1.65rem;
        font-weight: 850;
        margin-top: 0.55rem;
    }

    .pm-card-note {
        color: #8298b8;
        font-size: 0.78rem;
        margin-top: 0.25rem;
    }

    .pm-panel {
        background: #111d30;
        border: 1px solid var(--pm-border);
        border-radius: 16px;
        padding: 1.2rem 1.25rem;
    }

    .pm-panel-title {
        font-size: 1.02rem;
        font-weight: 800;
        margin-bottom: 0.35rem;
    }

    .pm-muted {
        color: var(--pm-muted);
        font-size: 0.86rem;
    }

    .pm-step {
        border-left: 2px solid #345174;
        padding: 0.12rem 0 0.85rem 0.9rem;
        margin-left: 0.25rem;
    }

    .pm-step strong {
        color: #eaf1ff;
        font-size: 0.88rem;
    }

    .pm-step small {
        display: block;
        color: #8fa4c1;
        margin-top: 0.2rem;
        font-size: 0.78rem;
    }

    .pm-divider {
        border-top: 1px solid #263750;
        margin: 1.5rem 0;
    }

    div[data-testid="stMetric"] {
        background: #111d30;
        border: 1px solid #263750;
        padding: 0.8rem 1rem;
        border-radius: 13px;
    }

    div[data-testid="stMetricLabel"] {
        color: #9db0cb;
    }

    div[data-testid="stMetricValue"] {
        color: #f5f8ff;
    }

    .stButton > button, .stDownloadButton > button {
        border-radius: 10px;
        font-weight: 750;
        min-height: 2.7rem;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #2869df, #4388ff);
        border: 0;
        color: white;
    }

    .stTextArea textarea, .stTextInput input {
        background: #0d1829;
        color: #edf3ff;
        border: 1px solid #30445f;
        border-radius: 10px;
    }

    [data-testid="stFileUploader"] {
        background: #0e1a2c;
        border: 1px dashed #49617f;
        border-radius: 13px;
        padding: 0.7rem;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #263750;
        border-radius: 12px;
        overflow: hidden;
    }

    .stAlert {
        border-radius: 12px;
    }

    footer {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def money(value):
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return "—"


def process_uploaded_file(uploaded_file):
    """Extract text from supported quotation file formats."""
    extension = Path(uploaded_file.name).suffix.lower()

    if extension == ".txt":
        return uploaded_file.getvalue().decode("utf-8-sig"), None

    if extension not in [".pdf", ".png", ".jpg", ".jpeg"]:
        return None, "Unsupported file format."

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as temp_file:
            temp_file.write(uploaded_file.getbuffer())
            temp_path = temp_file.name

        if extension == ".pdf":
            result = extract_text_from_pdf(temp_path)
        else:
            result = extract_text_from_image(temp_path)

        if result.get("success"):
            return result.get("text", ""), None
        return None, result.get("error", "Could not extract text.")
    finally:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)


def run_quotation_analysis(extracted_text, filename):
    parsed = parse_quotation(extracted_text)

    st.session_state["extracted_text"] = extracted_text
    st.session_state["parsed"] = parsed
    st.session_state["evaluation"] = None
    st.session_state["approved_po"] = None
    st.session_state["last_filename"] = filename

    if parsed.get("success"):
        new_quote = parsed["quotation"]
        comparison_data = [
            item for item in quotations
            if item["supplier"].strip().lower()
            != new_quote["supplier"].strip().lower()
        ]
        comparison_data.append(new_quote)
        st.session_state["evaluation"] = evaluate_suppliers(comparison_data)


def create_purchase_order(selected_supplier):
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
        "dispatch_status": "NOT_SENT",
    }

    po_path = PO_FOLDER / f"{po_number}.json"
    with open(po_path, "w", encoding="utf-8") as file:
        json.dump(purchase_order, file, indent=4, ensure_ascii=False)

    return purchase_order


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        '<div class="pm-brand">🏭 Procure<span>Mind</span></div>'
        '<div class="pm-kicker">Procurement intelligence platform</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)

    st.markdown("### ⚙️ Workspace")
    language = st.selectbox(
        "Response Language",
        ["English", "Hinglish"],
        index=0 if st.session_state["language"] == "English" else 1,
    )
    st.session_state["language"] = language

    st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)
    st.markdown("### 🧠 AI Infrastructure")
    st.success("Superlinked SIE configured")
    st.caption("Semantic matching enabled in the procurement workflow.")

    st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)
    st.markdown("### 🔐 Safety Controls")
    st.info("Human approval required before PO generation.")
    st.caption("Purchase orders are saved locally. Dispatch is not automated.")

    st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)
    st.caption("Infer-a-Thon 2026")
    st.caption("ProcureMind AI · Prototype build")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_left, header_right = st.columns([5, 1])
with header_left:
    st.markdown(
        '<div class="pm-title">Procure<span>Mind</span> AI</div>'
        '<div class="pm-subtitle">Intelligent Procurement Decision Agent for Indian MSMEs</div>',
        unsafe_allow_html=True,
    )
with header_right:
    st.markdown(
        '<div style="text-align:right; padding-top:0.45rem;">'
        '<span class="pm-status">● SYSTEM OPERATIONAL</span></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

evaluation = st.session_state.get("evaluation")
evaluated = evaluation.get("evaluated_suppliers", []) if evaluation else []
eligible_count = sum(1 for item in evaluated if item.get("status") == "ELIGIBLE")
po_generated = bool(st.session_state.get("approved_po"))

k1, k2, k3, k4 = st.columns(4)

cards = [
    (k1, "AI ENGINE", "SIE", "Semantic intelligence configured"),
    (k2, "SUPPLIERS ANALYSED", str(len(evaluated) if evaluation else 0), "Current quotation evaluation"),
    (k3, "ELIGIBLE SUPPLIERS", str(eligible_count), "Passed configured business rules"),
    (k4, "PURCHASE ORDER", "Generated" if po_generated else "Pending", "Human approval controlled"),
]

for column, label, value, note in cards:
    with column:
        st.markdown(
            f"""
            <div class="pm-card">
                <div class="pm-card-label">{label}</div>
                <div class="pm-card-value">{value}</div>
                <div class="pm-card-note">{note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.write("")


# --------------------------------------------------
# QUOTATION INTELLIGENCE / UPLOAD
# --------------------------------------------------

st.markdown("## 📄 Quotation Intelligence")
st.markdown(
    '<div class="pm-muted">Upload supplier quotations and let the AI extract, '
    'understand and compare procurement information.</div>',
    unsafe_allow_html=True,
)

upload_col, pipeline_col = st.columns([1.55, 1])

with upload_col:
    st.markdown(
        """
        <div class="pm-panel">
            <div class="pm-panel-title">📥 Upload Supplier Quotation</div>
            <div class="pm-muted">Supported formats: PDF, PNG, JPG, JPEG and TXT</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Choose a quotation file",
        type=["pdf", "png", "jpg", "jpeg", "txt"],
        label_visibility="visible",
        key="quotation_uploader",
    )

    if uploaded_file is not None:
        st.caption(
            f"Selected file: {uploaded_file.name} "
            f"({uploaded_file.size / 1024:.1f} KB)"
        )

    if st.button(
        "⚡ Process Quotation",
        type="primary",
        use_container_width=True,
        disabled=uploaded_file is None,
    ):
        with st.spinner("Extracting and analysing quotation..."):
            try:
                extracted_text, error = process_uploaded_file(uploaded_file)
                if error:
                    st.error(f"Extraction failed: {error}")
                elif not extracted_text or not extracted_text.strip():
                    st.error("No readable quotation text found.")
                else:
                    run_quotation_analysis(extracted_text, uploaded_file.name)
                    st.success("Quotation processing completed.")
                    st.rerun()
            except Exception as error:
                st.error(f"Processing error: {error}")

with pipeline_col:
    st.markdown(
        """
        <div class="pm-panel">
            <div class="pm-panel-title">⚡ AI Processing Pipeline</div>
            <div class="pm-step">
                <strong>01 — Document Extraction</strong>
                <small>Read quotation details from PDF, images or text.</small>
            </div>
            <div class="pm-step">
                <strong>02 — Intelligent Parsing</strong>
                <small>Identify supplier, material, grade, quantity and pricing.</small>
            </div>
            <div class="pm-step">
                <strong>03 — Supplier Evaluation</strong>
                <small>Compare quotations against configured business rules.</small>
            </div>
            <div class="pm-step" style="border-left-color:#20c997; padding-bottom:0;">
                <strong>04 — Human Decision</strong>
                <small>Require approval before creating a purchase order.</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# QUOTATION ANALYSIS
# --------------------------------------------------

parsed = st.session_state.get("parsed")

if parsed:
    st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)
    st.markdown("## 📊 Quotation Analysis")

    with st.expander("View extracted source text"):
        st.text(st.session_state.get("extracted_text", ""))

    if not parsed.get("success"):
        st.error("Human verification required — the quotation is incomplete.")
        missing = parsed.get("missing_fields", [])
        if missing:
            st.write("Missing or unreadable fields:")
            for field in missing:
                st.write(f"- {field}")
        st.warning(
            "The agent has abstained instead of making an unsafe supplier decision."
        )
    else:
        quotation = parsed["quotation"]
        st.success(f"Quotation extracted successfully: {st.session_state.get('last_filename', '')}")

        details = st.columns(6)
        detail_values = [
            ("SUPPLIER", quotation.get("supplier", "—")),
            ("MATERIAL", quotation.get("material", "—")),
            ("QUANTITY", f'{quotation.get("quantity_kg", 0):,.0f} kg'),
            ("GRADE", quotation.get("grade", "—")),
            ("THICKNESS", f'{quotation.get("thickness_mm", 0):g} mm'),
            ("PRICE", f'₹{quotation.get("price_per_kg", 0):,.2f}/kg'),
        ]
        for col, (label, value) in zip(details, detail_values):
            with col:
                st.metric(label, value)

        evaluation = st.session_state.get("evaluation")
        if evaluation:
            st.markdown("### Supplier Comparison")

            rows = []
            for supplier in evaluation.get("evaluated_suppliers", []):
                rows.append({
                    "Supplier": supplier.get("supplier", "—"),
                    "Material": supplier.get("material", "—"),
                    "Price/kg": money(supplier.get("price_per_kg")),
                    "Total Cost": money(supplier.get("total_cost")),
                    "Delivery": f'{supplier.get("delivery_days", "—")} days',
                    "Decision": supplier.get("status", "—"),
                    "Reasons": ", ".join(supplier.get("reasons", []))
                    or "All checks passed",
                })

            st.dataframe(rows, use_container_width=True, hide_index=True)

            st.markdown("### 🤖 Agent Recommendation")
            recommendation = evaluation.get("recommended_supplier")

            if recommendation:
                selected_supplier = next(
                    (
                        item for item in evaluation.get("evaluated_suppliers", [])
                        if item.get("supplier") == recommendation
                    ),
                    None,
                )

                st.success(f"Recommended supplier: **{recommendation}**")

                if selected_supplier:
                    rec1, rec2, rec3 = st.columns(3)
                    rec1.metric("Recommended Total Cost", money(selected_supplier.get("total_cost")))
                    rec2.metric("Delivery Time", f'{selected_supplier.get("delivery_days", "—")} days')
                    rec3.metric("Decision", selected_supplier.get("status", "—"))

                response_language = (
                    "hinglish" if st.session_state["language"] == "Hinglish"
                    else "english"
                )
                st.info(generate_response(evaluation, response_language))

                if st.session_state.get("approved_po"):
                    st.success("This quotation has an approved purchase order.")
                else:
                    st.warning("Purchase order is pending human approval.")

                st.markdown("### 🔐 Human Approval")
                st.markdown(
                    '<div class="pm-muted">Review the supplier recommendation and '
                    'business-rule checks before authorising a local purchase order.</div>',
                    unsafe_allow_html=True,
                )

                confirm = st.checkbox(
                    "I have reviewed the recommendation and approve generating this purchase order.",
                    key="confirm_po_approval",
                )

                if st.button(
                    "✅ Approve & Generate Purchase Order",
                    type="primary",
                    use_container_width=True,
                    disabled=not confirm or bool(st.session_state.get("approved_po")),
                ):
                    po = create_purchase_order(selected_supplier)
                    st.session_state["approved_po"] = po
                    st.rerun()
            else:
                st.error("No eligible supplier found.")
                st.warning(
                    "The agent will not recommend a supplier when configured "
                    "business rules fail. Review the HOLD reasons or request clarification."
                )


# --------------------------------------------------
# APPROVED PURCHASE ORDER
# --------------------------------------------------

po = st.session_state.get("approved_po")
if po:
    st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)
    st.markdown("## 📦 Purchase Order Generated")
    st.success("Human approval recorded. Purchase order created successfully.")

    po_left, po_right = st.columns([1.2, 1])
    with po_left:
        st.json(po)
    with po_right:
        st.markdown(
            """
            <div class="pm-panel">
                <div class="pm-panel-title">Purchase Order Status</div>
                <p class="pm-muted">Approval status</p>
                <h3 style="color:#42d6a8;">✓ HUMAN APPROVED</h3>
                <p class="pm-muted">Dispatch status</p>
                <h3 style="color:#f4c46a;">NOT SENT</h3>
                <p class="pm-muted">The PO is stored locally. No supplier communication or dispatch has occurred.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.download_button(
            "⬇️ Download Purchase Order JSON",
            data=json.dumps(po, indent=4, ensure_ascii=False),
            file_name=f'{po["po_number"]}.json',
            mime="application/json",
            use_container_width=True,
        )


# --------------------------------------------------
# OUTBOUND MESSAGE GUARD
# --------------------------------------------------

st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)
st.markdown("## 🛡️ Outbound Message Safety Check")
st.markdown(
    '<div class="pm-muted">Inspect a draft message for risky commitments before it is used.</div>',
    unsafe_allow_html=True,
)

message = st.text_area(
    "Message to inspect",
    placeholder="Example: Please share your latest quotation for MS Plate.",
    height=110,
)

if st.button("🔍 Check Message Safety", use_container_width=False):
    if not message.strip():
        st.warning("Please enter a message first.")
        st.session_state["guard_result"] = None
    else:
        st.session_state["guard_result"] = inspect_outbound_message(message)

guard_result = st.session_state.get("guard_result")
if guard_result:
    if guard_result.get("allowed"):
        st.success(guard_result.get("status", "ALLOWED FOR REVIEW"))
    else:
        st.error(guard_result.get("status", "BLOCKED"))
    st.write("Detected risks:", guard_result.get("detected_risks", []))
    st.caption(guard_result.get("reason", ""))


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown('<div class="pm-divider"></div>', unsafe_allow_html=True)
st.markdown(
    '<div style="text-align:center; color:#7186a5; font-size:0.78rem;">'
    'ProcureMind AI · Infer-a-Thon 2026 · AI-assisted procurement with '
    'human-controlled decisions</div>',
    unsafe_allow_html=True,
)
