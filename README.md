# SmartInvoice Verify
### The Invoice That Almost Got Paid

## 1. Project Overview

SmartInvoice Verify is a document-processing and invoice-verification application built using Python and Streamlit.

It helps accounts and procurement teams review invoices before payment by extracting invoice information, checking financial details, identifying possible duplicate invoices and highlighting potential risks.

The application supports human review so that uncertain or potentially problematic invoices can be examined before a decision is recorded.

## 2. Problem Statement

Invoice verification is often a manual process. Accounts teams may need to compare invoice details, check purchase-order references, verify amounts and identify duplicate submissions.

Manual checking can lead to:
- Duplicate invoices being processed.
- Incorrect or missing invoice information.
- Mismatches between subtotal, tax and grand total.
- Missing purchase-order references.
- Delays in reviewing invoices that need attention.

SmartInvoice Verify aims to make these checks easier through document extraction and rule-based verification.

## 3. Proposed Solution

The application provides a workflow for uploading an invoice, extracting information, validating the extracted fields and presenting potential issues to a reviewer.

Its main capabilities include:

- Invoice PDF and image upload.
- OCR and digital PDF text extraction.
- Extraction of vendor, invoice number, dates, PO number and financial details.
- Required-field validation.
- Subtotal, tax and grand-total checks.
- Duplicate invoice identification using saved invoice records.
- Low, Medium and High risk classification.
- Human review with Approve, Reject and Needs clarification decisions.
- Verification history and audit trail.
- CSV, Excel and PDF report export options.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| User interface | Streamlit |
| Document processing | PyMuPDF / PDF text extraction |
| OCR | Tesseract OCR |
| Data processing | Pandas |
| Database | SQLite |
| Validation | Python rule-based checks |
| Reports | CSV, Excel and PDF export functionality |

## 5. Application Workflow

1. The user uploads an invoice in PDF or supported image format.
2. The application extracts available document text.
3. Invoice fields such as vendor, invoice number, dates and amounts are identified.
4. Validation rules check required fields and financial calculations.
5. Duplicate detection checks available saved invoice records.
6. The risk engine assigns a Low, Medium or High risk level based on configured rules.
7. The invoice is presented for human review when required.
8. Review decisions and available activity details are recorded.
9. Reports can be generated for reviewing invoice records.

## 6. Application Modules

### Dashboard
Displays invoice statistics, total invoice value, pending reviews, high-risk invoices, risk distribution and invoice activity.

### Smart Document Extraction
Allows users to upload PDF or image invoices and view extracted invoice details, financial information, validation results and original OCR text.

### Risk Analysis
Displays historical risk distribution and invoice-level verification issues.

### Duplicate Detection
Allows users to search saved invoice records using vendor, invoice number, PO number or filename and filter by risk level.

### Invoice Review
Provides a human review workspace with invoice details, financial information, verification issues, reviewer name, comments and decision options.

### Audit Trail
Displays recorded invoice activities, affected invoices and activity types. It also provides an audit CSV download option.

### Reports
Displays invoice reporting statistics, filters invoice records by risk level and provides CSV, Excel and PDF export options.

## 7. Project Structure

The main project files are organised into application, module, database, documentation and test folders.

```text
SmartInvoice_Verify/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── modules/
│   ├── ocr_engine.py
│   ├── invoice_extractor.py
│   ├── validator.py
│   ├── duplicate_detector.py
│   ├── risk_engine.py
│   ├── reporting.py
│   └── storage.py
│
├── database/
│   └── db.py
│
├── pages/
│   ├── upload_documents.py
│   └── varification_history.py
│
├── docs/
│   ├── QUESTIONS_AND_ASSUMPTIONS.md
│   └── VERIFICATION_LOG.md
│
└── tests/
    ├── test_extractor.py
    ├── test_invoice_logic.py
    ├── test_risk_engine.py
    └── test_validator.py
```

*This is a simplified overview. Keep the actual filenames and folders in your repository as they currently exist.*

## 8. How to Run the Application

### Prerequisites
- Python 3.12 or a compatible Python version.
- Tesseract OCR installed for scanned-document OCR.
- Required Python packages.

### Setup

Clone the repository:

```bash
git clone https://github.com/sreevidya5/SmartInvoice-Verify.git
```

Open the project folder:

```bash
cd SmartInvoice-Verify
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

If Tesseract is not detected, configure the Tesseract executable path in the OCR module:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

Run the application:

```bash
streamlit run app.py
```

Open the local address displayed in the terminal, usually:

```text
http://localhost:8501
```

## 9. Testing and Verification

The application was manually demonstrated using sample invoice documents.

The recorded demonstration covers:
- Invoice upload and extraction.
- Required-field and financial validation.
- Duplicate detection.
- Risk classification.
- Human review decisions.
- Audit trail.
- Report generation and export.

Some extraction limitations were observed, particularly with line-item recognition. The actual functional test observations and automated test results are documented separately.

See [Verification Log](docs/VERIFICATION_LOG.md).

## 10. Questions and Assumptions

The project uses assumptions because a live supplier database, purchase-order register and organisation-specific approval policies were not provided.

See [Questions and Assumptions](docs/QUESTIONS_AND_ASSUMPTIONS.md).

## 11. Use of AI Tools

AI tools were used to assist with planning, exploring implementation approaches, debugging and improving documentation.

The generated suggestions were reviewed and adapted during development. Application behaviour was checked through manual demonstrations, and further automated testing is required.

## 12. Current Limitations

- OCR and field extraction may not work perfectly with every invoice layout.
- Line-item extraction may be incomplete or require manual correction.
- Incorrectly extracted vendor, date or tax information must be checked against the original document.
- Duplicate detection depends on the invoice records available in the local database.
- No live supplier or purchase-order database is connected.
- Risk levels are rule-based indicators, not proof of fraud.
- The demonstrated application runs locally and is not a deployed production payment system.
- Independent security certification and production security testing have not been completed.

## 13. Future Improvements

- Improve OCR and layout-aware invoice extraction.
- Improve line-item, date and tax recognition.
- Connect an authorised supplier and purchase-order database.
- Add user authentication and role-based access.
- Improve audit and document-retention controls.
- Expand automated testing and security testing.
- Improve reviewer workflows and exception handling.

## 14. Demonstration

The demonstration video shows the application's dashboard, document extraction, verification checklist, risk analysis, duplicate detection, human review, audit trail and reporting features.

**Demo video:** [Watch SmartInvoice Verify Demo Video](https://drive.google.com/file/d/1JouUqi711SyJUqQZEWtE5iezpayGGbBD/view?usp=sharing)

## 15. Important Notice

SmartInvoice Verify is a demonstration application designed to assist invoice verification. It does not independently authorise payments or prove fraudulent activity. All extracted information and risk warnings must be checked by a responsible human reviewer before an invoice is approved.
