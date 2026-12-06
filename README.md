# ProcureMind AI

### Intelligent Procurement Decision Agent for Indian MSMEs

**Smarter Procurement. Safer Decisions.**

ProcureMind AI is an AI-assisted procurement decision prototype that helps Indian MSMEs process supplier quotations, compare offers, identify mismatches, and make safer purchasing decisions.

It converts supplier quotations into structured information, uses **Superlinked Inference Engine (SIE)** embeddings for semantic material matching, evaluates supplier offers against configurable procurement rules, and recommends eligible suppliers for human review.

> **Human control is built into the workflow:** the system does not automatically send purchase orders or supplier messages.

---

## Dashboard Preview

### Main dashboard
![ProcureMind AI dashboard](screenshots/01-dashboard.png)

### Supplier comparison
![Supplier comparison](screenshots/02-supplier-comparison.png)

### Human approval
![Human approval](screenshots/03-human-approval.png)

### Generated purchase order
![Generated purchase order](screenshots/04-purchase-order.png)

### Outbound message safety check
![Outbound message safety check](screenshots/05-message-guard.png)

### Superlinked SIE connection
![SIE connection](screenshots/06-sie-connection.png)

### Multilingual supplier communication assistant
![Supplier communication assistant](screenshots/07-communication-assistant.png)

---

## The Problem

Indian MSMEs can receive supplier quotations through different document formats and informal text conversations. Comparing them manually can be time-consuming and may lead to missed details or purchasing mistakes.

Common challenges include:

- Inconsistent material names and descriptions.
- Missing grade, thickness, quantity, or pricing information.
- Different prices and delivery timelines.
- OCR extraction errors in quotation images.
- Language variations and informal text.
- Commercial decisions that need human review.

## Our Solution

ProcureMind AI provides a structured procurement workflow:

1. Accepts supplier quotations in PDF, image, and TXT formats.
2. Extracts text from PDFs and images using document extraction and OCR.
3. Parses English and labelled Hinglish quotation fields.
4. Uses SIE embeddings to support semantic material matching.
5. Checks material, grade, thickness, quantity, total cost, and delivery deadline.
6. Compares suppliers against configured business rules.
7. Recommends an eligible supplier when the configured checks pass.
8. Abstains and requests human verification when required information is missing or a supplier fails a rule.
9. Requires explicit human approval before generating a local purchase order.
10. Provides editable supplier communication drafts and a rule-based outbound message check.

## Key Features

### 1. Multi-format quotation processing
- PDF quotation text extraction.
- Image quotation OCR.
- TXT quotation input.

### 2. SIE-powered semantic material matching
- Uses the Superlinked Inference Engine (SIE) SDK.
- Generates embeddings using Snowflake Arctic Embed L v2.0.
- Normalizes common material descriptions and abbreviations.
- Applies material-form compatibility checks and a configurable similarity threshold.

### 3. Supplier comparison and business-rule validation
- Compares supplier quotations.
- Checks material, grade, thickness, quantity, total cost including transport, and delivery time.
- Marks suppliers that fail configured requirements as `HOLD`.

### 4. Human-in-the-loop purchase order generation
- Shows the recommendation for review.
- Requires a user confirmation before generating a purchase order.
- Saves the generated purchase order as a local JSON file.
- Does not dispatch or send the purchase order to a supplier.

### 5. Supplier Communication Assistant
Creates editable supplier message drafts in three styles:

- Respectful Hinglish.
- Hindi.
- Professional English.

Supported communication scenarios:

- Request a quotation.
- Confirm delivery timeline.
- Ask for a corrected quotation.
- Ask for missing technical details.

These are template-based drafts. The dashboard does not send messages and does not provide a live WhatsApp integration.

### 6. Outbound Message Safety Check
- Checks message drafts for configured risky commercial commitment phrases.
- Can flag phrases related to price, payment, delivery guarantees, and order confirmation.
- Uses configured patterns; it is not a complete semantic safety system and does not send messages.

---

## How It Works

```text
       Supplier Quotation
                |
                v
       PDF / Image / TXT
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
      Business Rule Checks
                |
                v
       Eligible Supplier
                |
                v
         Human Review
                |
                v
        Human Approval
                |
                v
     Local JSON Purchase Order
```

## SIE Integration

ProcureMind AI integrates the **Superlinked Inference Engine (SIE)** using `sie-sdk`.

The current material-matching workflow:

1. Normalizes material descriptions and common abbreviations.
2. Checks material-form compatibility, such as plate versus sheet.
3. Generates text embeddings through SIE using `Snowflake/snowflake-arctic-embed-l-v2.0`.
4. Calculates cosine similarity between the input material and catalogue candidates.
5. Applies a configurable similarity threshold.
6. Abstains or requests verification when the match is insufficient or ambiguous.

Example material mappings:

| Input description | Catalogue match |
|---|---|
| MS Plate | Mild Steel Plate |
| MS Sheet | Mild Steel Sheet |
| SS Plate | Stainless Steel Plate |
| Steel Item | Human verification required |

**Important:** Similarity scores are matching signals. They are not calibrated confidence probabilities and should not be interpreted as a percentage chance that a match is correct.

## Demonstration Procurement Rules

The current demonstration uses this example procurement requirement:

| Requirement | Configured value |
|---|---:|
| Material | MS Plate |
| Grade | IS 2062 E250 |
| Thickness | 10 mm |
| Quantity | 500 kg |
| Maximum delivery time | 5 days |
| Maximum budget | ₹34,000 |

The evaluator checks material compatibility, grade, thickness, quantity, total quotation cost including transportation, and delivery deadline. A supplier that violates a configured requirement is marked `HOLD`.

These values are demonstration settings, not universal procurement rules.

## Demo Scenarios

The project includes five demonstration cases:

| Case | Input / scenario | Demonstrated behaviour |
|---|---|---|
| 1 | English PDF quotation | Extracts quotation information |
| 2 | Image quotation containing an OCR error | Shows how an incorrectly read grade can trigger a HOLD decision |
| 3 | Hinglish TXT quotation | Parses labelled details and evaluates the supplier |
| 4 | Incomplete quotation | Abstains and identifies missing information |
| 5 | Supplier exceeding the delivery deadline | Holds the supplier against the configured delivery rule |

The cases demonstrate both successful processing and situations where the system should avoid making an unsupported recommendation.

## Human-in-the-Loop Safety

ProcureMind AI is a decision-support prototype, not an autonomous purchasing system.

- Incomplete quotations are flagged for verification.
- Suppliers violating configured business rules are held.
- Recommendations are presented for human review.
- Purchase order generation requires explicit user approval.
- Generated purchase orders are saved locally as JSON.
- Purchase orders are **not automatically sent** to suppliers.
- Supplier communication drafts are editable and are **not automatically sent**.
- The outbound message check uses configured patterns and should not be treated as a complete semantic safety guarantee.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Superlinked Inference Engine | Embedding generation |
| `sie-sdk` | SIE integration |
| Snowflake Arctic Embed L v2.0 | Text embedding model |
| Streamlit | Interactive dashboard |
| PyMuPDF | PDF text extraction |
| Tesseract OCR | Image text extraction |
| Pillow | Image processing |
| pytesseract | Python interface for Tesseract |
| python-dotenv | Environment variable management |
| JSON | Structured records and local purchase orders |

## Run Locally

### Prerequisites

- Python installed.
- A Superlinked SIE API key.
- Tesseract OCR installed if you want to process image quotations.

### 1. Clone the repository

```powershell
git clone https://github.com/code-encore/ProcureMind-AI.git
cd ProcureMind-AI
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure the SIE API key

Create a local `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Open `.env` and add your own key:

```env
SIE_API_KEY=your_actual_sie_api_key
```

**Never commit `.env` or publish your API key.** The repository's `.gitignore` should keep local secrets out of Git.

### 5. Install Tesseract OCR

Image quotation processing requires the Tesseract OCR application in addition to the Python package.

For Windows, an installer is available from the [UB Mannheim Tesseract builds](https://github.com/UB-Mannheim/tesseract/wiki).

The current application is configured to use this executable path:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

If Tesseract is installed elsewhere, update the path in the image-reading configuration.

### 6. Test the SIE connection

```powershell
python -m app.test_sie
```

### 7. Launch the Streamlit dashboard

```powershell
python -m streamlit run app/dashboard.py
```

Open the local URL printed in the terminal. Streamlit commonly uses:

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

Enter the quotation PDF path when prompted. Review the recommendation before entering `APPROVE` to generate a local purchase order.

---

## Project Structure

```text
ProcureMind-AI/
|
|-- app/
|   |-- __init__.py
|   |-- dashboard.py
|   |-- main.py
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
|-- screenshots/
|-- .env.example
|-- .gitignore
|-- README.md
|-- requirements.txt
```

## Current Limitations

ProcureMind AI is a working hackathon prototype, not a production procurement platform.

- Voice input is not implemented.
- Quotation parsing currently supports English and labelled Hinglish fields; the Hindi option is for communication drafts.
- OCR can misread characters and extracted details require verification.
- Similarity scores are not calibrated confidence probabilities.
- Material matching uses normalization, material-form filtering, embeddings, and a configurable threshold; it is not a fully trained procurement-specific model.
- The outbound message guard uses configured regular-expression patterns, not a complete semantic safety model.
- Supplier communication drafts are template-based and are not sent automatically.
- Live WhatsApp or email integration is not implemented.
- Purchase orders are generated as local JSON files and are not dispatched.
- Human approval is demonstrated locally, not through authenticated multi-user authorization.
- Supplier history and a persistent procurement database are not yet implemented.

## Future Scope

- WhatsApp Business integration.
- Voice-based quotation processing.
- Support for additional Indian languages.
- Supplier reliability and historical price analysis.
- Persistent procurement database.
- Secure multi-user approval workflow.
- Improved catalogue matching and confidence evaluation.
- More comprehensive document validation and evaluation datasets.

---

## Built For

**Superlinked × GeekRoom Infer-a-Thon**

**ProcureMind AI — Smarter Procurement. Safer Decisions.**
