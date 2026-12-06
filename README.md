
Workflow: ProcureMind AI automates supplier quotation processing and procurement decisions for Indian MSMEs.

Input: Supplier quotations in PDF, image, and text formats, supporting English and Hinglish.

Action: Extracts quotation details, matches materials using Superlinked SIE embeddings, evaluates suppliers against business rules, and recommends the best eligible supplier.

Proof: Five demo scenarios covering quotation extraction, OCR, Hinglish input, ambiguous data abstention, and delivery-rule violations.

# ProcureMind AI

### AI-powered procurement decision agent for Indian MSMEs

ProcureMind AI helps small and medium businesses process supplier quotations, compare offers, identify mismatches, and make safer procurement decisions.

Instead of manually checking every supplier quotation, the agent extracts important details, validates them, compares suppliers, and recommends an eligible supplier.

A purchase order is generated only after human approval.

## Problem

Indian MSMEs often receive supplier quotations through different channels and formats. The information may contain inconsistent material names, incomplete details, different languages, and OCR errors.

Manually comparing these quotations can be time-consuming and may lead to incorrect purchasing decisions.

## Our Solution

ProcureMind AI provides an intelligent procurement workflow that:

1. Reads supplier quotations from PDFs, images, and text.
2. Extracts structured quotation information.
3. Supports English and Hinglish input.
4. Uses Superlinked Inference Engine (SIE) embeddings for semantic material matching.
5. Checks material grade, thickness, quantity, price, budget, and delivery deadline.
6. Recommends an eligible supplier.
7. Requests human approval before generating a purchase order.
8. Prevents configured business commitments from being sent without approval.

## Technology Stack

- Python
- Superlinked Inference Engine (SIE)
- Snowflake Arctic Embed L v2.0
- PyMuPDF
- Tesseract OCR
- Pillow
- python-dotenv
- JSON

## How It Works

```text
Supplier Quotation
        |
        v
PDF / Image / Text Input
        |
        v
Text Extraction
        |
        v
Quotation Parsing
        |
        v
Structured Data Validation
        |
        v
SIE Semantic Material Matching
        |
        v
Supplier Comparison
        |
        v
Business Rule Validation
        |
        v
Supplier Recommendation
        |
        v
Human Approval
        |
        v
Purchase Order Generation
```

## Supported Inputs

| Input Format | Supported |
|---|---|
| PDF quotation | Yes |
| Image quotation | Yes |
| Text quotation | Yes |
| English | Yes |
| Hinglish | Yes |
| Voice input | Not implemented yet |

## Example Business Rules

The current demonstration uses these procurement requirements:

- Material: MS Plate
- Grade: IS 2062 E250
- Thickness: 10 mm
- Quantity: 500 kg
- Maximum delivery time: 5 days
- Maximum budget: ₹34,000

A supplier is held if it violates a configured requirement.

## Demo Scenarios

| Case | Scenario | Expected Behaviour |
|---|---|---|
| 1 | English PDF quotation | Extracts quotation details |
| 2 | Image quotation with OCR error | Holds quotation due to grade mismatch |
| 3 | Hinglish quotation | Parses and recommends Bharat Steel |
| 4 | Incomplete quotation | Requests missing information |
| 5 | Delivery deadline violation | Holds supplier exceeding deadline |

### Example Recommendation

Bharat Steel:

- Material: MS Plate
- Grade: IS 2062 E250
- Quantity: 500 kg
- Price: ₹64/kg
- Transportation: ₹800
- Total cost: ₹32,800
- Delivery: 4 days

Decision: PENDING_HUMAN_APPROVAL

The purchase order is not generated automatically.

## Human-in-the-Loop Safety

ProcureMind AI does not independently finalize financial commitments.

- Supplier recommendations require human review.
- Purchase orders require explicit human approval.
- Unclear or incomplete quotations are flagged for verification.
- Configured price, payment, delivery, and order commitment phrases are blocked by the message guard.

## Project Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd inferathon
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure SIE API Key

Create a `.env` file in the project root:

```env
SIE_API_KEY=your_sie_api_key
```

Never upload your API key to GitHub.

### 4. Run the SIE connection test

```bash
python -m app.test_sie
```

### 5. Run the complete demonstration

```bash
python -m app.demo_runner
```

### 6. Run the human approval workflow

```bash
python -m app.approval
```

Enter `APPROVE` to generate a local purchase order.

## Project Structure

```text
inferathon/
|
├── app/
│   ├── main.py
│   ├── material_matcher.py
│   ├── quotation_parser.py
│   ├── quotation_pipeline.py
│   ├── pdf_reader.py
│   ├── image_reader.py
│   ├── image_pipeline.py
│   ├── process_supplier_pdf.py
│   ├── approval.py
│   ├── message_guard.py
│   ├── response_generator.py
│   ├── demo_runner.py
│   └── test_sie.py
|
├── data/
│   ├── quotations/
│   └── purchase_orders/
|
├── tests/
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Current Limitations

This is a working hackathon prototype, not a production procurement platform.

- Voice input is not implemented.
- Hinglish support currently focuses on labelled text fields, not unrestricted conversational language.
- OCR can misread characters and requires verification.
- Material similarity scores are not calibrated confidence probabilities.
- The message guard uses configured patterns and is not a complete semantic safety system.
- Purchase orders are generated as local JSON files.
- Supplier messaging and live WhatsApp integration are not implemented.
- Human approval is demonstrated through a local command-line workflow, not authenticated multi-user authorization.

## Future Scope

- WhatsApp Business integration.
- Voice-based quotation processing.
- More Indian languages.
- Supplier history and reliability scoring.
- Persistent procurement database.
- Secure approval dashboard.
- Advanced fraud and anomaly detection.

## Built For

Superlinked × GeekRoom Infer-a-Thon

**ProcureMind AI — Smarter Procurement. Safer Decisions.**
