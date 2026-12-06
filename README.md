
Workflow: ProcureMind AI automates supplier quotation processing and procurement decisions for Indian MSMEs.

Input: Supplier quotations in PDF, image, and text formats, supporting English and Hinglish.

Action: Extracts quotation details, uses Superlinked SIE embeddings for semantic material matching, evaluates suppliers against business rules, and recommends eligible suppliers with human approval.

Proof: Five demo scenarios covering PDF extraction, image OCR, Hinglish processing, ambiguous-data abstention, and delivery-rule violations.

# ProcureMind AI

### Intelligent Procurement Decision Agent for Indian MSMEs

ProcureMind AI is an AI-assisted procurement decision system that helps Indian MSMEs process supplier quotations, compare offers, identify mismatches, and make safer purchasing decisions.

It converts unstructured supplier quotations into structured records, uses semantic material matching, applies configurable procurement rules, and recommends eligible suppliers.

**Financial commitments remain under human control.**

## Problem Statement

Indian MSMEs often receive supplier quotations in different formats and languages.

These quotations may contain:
- Inconsistent material names and descriptions.
- Missing quotation details.
- Different prices and delivery timelines.
- OCR extraction errors.
- Language variations and informal text.

Manually comparing multiple supplier quotations can be time-consuming and may result in incorrect purchasing decisions.

## Our Solution

ProcureMind AI provides an intelligent procurement workflow that:

1. Accepts supplier quotations in PDF, image, and text formats.
2. Extracts quotation information using document parsing and OCR.
3. Supports English and labelled Hinglish quotation fields.
4. Uses Superlinked Inference Engine (SIE) embeddings for semantic material matching.
5. Validates material grade, thickness, quantity, budget, and delivery deadline.
6. Compares suppliers against configured business rules.
7. Recommends an eligible supplier.
8. Abstains when required quotation information is missing.
9. Requires human approval before generating a purchase order.
10. Checks outbound messages for configured business commitment phrases.

## Key Features

- Multi-format quotation processing.
- Semantic material matching using SIE.
- English and Hinglish labelled-text parsing.
- Supplier comparison and business-rule validation.
- Human-in-the-loop purchase order generation.
- Outbound message commitment checks.
- Interactive Streamlit dashboard.
- Structured JSON purchase order output.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Superlinked Inference Engine | Semantic embedding generation |
| Snowflake Arctic Embed L v2.0 | Text embedding model |
| Streamlit | Interactive dashboard |
| PyMuPDF | PDF text extraction |
| Tesseract OCR | Image text extraction |
| Pillow | Image processing |
| python-dotenv | Environment variable management |
| JSON | Structured records and purchase orders |

## System Architecture

```text
        Supplier Quotation
                 |
                 v
       PDF / Image / Text
                 |
                 v
         Text Extraction
                 |
                 v
       Quotation Parsing
                 |
                 v
      Structured Validation
                 |
                 v
       SIE Semantic Matching
                 |
                 v
       Supplier Comparison
                 |
                 v
      Business Rule Validation
                 |
                 v
      Eligible Supplier Selection
                 |
                 v
        Human Approval
                 |
                 v
      Purchase Order Generation
                 |
                 v
         Local JSON Output
```

## SIE Integration

ProcureMind AI integrates the Superlinked Inference Engine (SIE) using the `sie-sdk`.

The application uses the Snowflake Arctic Embed L v2.0 embedding model to convert material descriptions into dense vectors.

The material matching workflow:

1. Normalizes material descriptions and common abbreviations.
2. Checks material form compatibility, such as plate and sheet.
3. Generates embeddings using SIE.
4. Calculates cosine similarity between the input material and catalogue candidates.
5. Applies a configurable similarity threshold.
6. Abstains when the material form is unclear or similarity is insufficient.

Example:

| Input Description | Catalogue Match |
|---|---|
| MS Plate | Mild Steel Plate |
| MS Sheet | Mild Steel Sheet |
| SS Plate | Stainless Steel Plate |
| Steel Item | Human verification required |

Similarity scores are used as matching signals, not calibrated confidence probabilities.

## Business Rule Validation

The current demonstration uses the following procurement requirements:

| Requirement | Value |
|---|---|
| Material | MS Plate |
| Grade | IS 2062 E250 |
| Thickness | 10 mm |
| Quantity | 500 kg |
| Maximum delivery | 5 days |
| Maximum budget | ₹34,000 |

The system checks:
- Material compatibility.
- Material grade.
- Thickness.
- Quantity.
- Total quotation cost, including transportation.
- Delivery deadline.

A supplier violating a configured requirement is marked `HOLD`.

## Five Demo Scenarios

| Case | Input / Scenario | Demonstrated Behaviour |
|---|---|---|
| 1 | English PDF quotation | Extracts quotation information |
| 2 | Image quotation with OCR error | Detects grade mismatch and holds supplier |
| 3 | Hinglish text quotation | Parses details and recommends Bharat Steel |
| 4 | Incomplete quotation | Abstains and requests missing information |
| 5 | Delivery deadline violation | Holds supplier exceeding the configured deadline |

### Example Supplier Recommendation

**Bharat Steel**

- Material: MS Plate
- Grade: IS 2062 E250
- Thickness: 10 mm
- Quantity: 500 kg
- Price: ₹64/kg
- Transportation: ₹800
- Total cost: ₹32,800
- Delivery: 4 days

Decision: `PENDING_HUMAN_APPROVAL`

The purchase order is not generated automatically.

## Human-in-the-Loop Safety

ProcureMind AI is designed to keep important procurement decisions under human control.

- Incomplete quotations are flagged for verification.
- Suppliers violating configured rules are held.
- Recommendations require human review.
- Purchase orders require explicit human approval.
- The message guard checks configured price, payment, delivery, and order commitment phrases.
- Generated purchase orders are saved locally and are not automatically sent to suppliers.

## Interactive Dashboard

The Streamlit dashboard provides:

- Supplier quotation upload.
- Extracted quotation details.
- Supplier comparison table.
- Eligibility and HOLD reasons.
- Supplier recommendation.
- English and Hinglish response generation.
- Human approval and local PO generation.
- Outbound message safety checks.

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/code-encore/ProcureMind-AI.git
cd ProcureMind-AI
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure SIE API Key

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and add your actual SIE API key:

```env
SIE_API_KEY=your_actual_sie_api_key
```

Never commit `.env` or share your API key publicly.

### 5. Install Tesseract OCR

Image quotation processing requires the Tesseract OCR application in addition to the Python package.

Windows installer:

https://github.com/UB-Mannheim/tesseract/wiki

The current application uses this default executable path:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

### 6. Test SIE connection

```powershell
python -m app.test_sie
```

### 7. Launch the dashboard

```powershell
python -m streamlit run app/dashboard.py
```

Open the local Streamlit URL displayed in the terminal, usually:

```text
http://localhost:8501
```

### 8. Run the five demo scenarios

```powershell
python -m app.demo_runner
```

### 9. Run the command-line approval workflow

```powershell
python -m app.approval
```

Enter the quotation PDF path when prompted.

Type `APPROVE` to generate a local purchase order after reviewing the recommendation.

## Project Structure

```text
ProcureMind-AI/
|
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |-- dashboard.py
|   |-- material_matcher.py
|   |-- quotation_parser.py
|   |-- quotation_pipeline.py
|   |-- pdf_reader.py
|   |-- image_reader.py
|   |-- image_pipeline.py
|   |-- process_supplier_pdf.py
|   |-- approval.py
|   |-- message_guard.py
|   |-- response_generator.py
|   |-- demo_runner.py
|   |-- test_sie.py
|
|-- data/
|   |-- quotations/
|   |-- purchase_orders/
|
|-- tests/
|-- .env.example
|-- .gitignore
|-- README.md
|-- requirements.txt
```

## Current Limitations

ProcureMind AI is a working hackathon prototype, not a production procurement platform.

- Voice input is not implemented.
- Hinglish support currently focuses on labelled text fields.
- OCR may misread characters and requires verification.
- Similarity scores are not calibrated confidence probabilities.
- Material matching currently uses basic normalization and material-form filtering.
- The message guard uses configured regular-expression patterns, not a complete semantic safety model.
- Purchase orders are generated as local JSON files.
- Supplier messaging and live WhatsApp integration are not implemented.
- Human approval is demonstrated locally, not through authenticated multi-user authorization.
- Supplier history and persistent procurement databases are not yet implemented.

## Future Scope

- WhatsApp Business integration.
- Voice-based quotation processing.
- Support for more Indian languages.
- Supplier reliability and historical price analysis.
- Persistent procurement database.
- Secure multi-user approval workflow.
- Advanced anomaly and fraud detection.
- Improved catalogue matching and confidence evaluation.

## Built For

**Superlinked × GeekRoom Infer-a-Thon**

### ProcureMind AI

**Smarter Procurement. Safer Decisions.**
