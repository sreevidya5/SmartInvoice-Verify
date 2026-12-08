# The Invoice That Almost Got Paid: SmartInvoice Verify

## The problem, in my words
Accounts clerks need to check invoices before approval. Manual checking can miss missing fields, inconsistent totals and repeated invoices. This tool extracts invoice information and highlights issues for a person to review.

## Questions I asked (and the answers), and questions I'd still ask
See [Questions and Assumptions](docs/QUESTIONS_AND_ASSUMPTIONS.md). The main open questions concern the council's supplier/PO source, currencies, approval permissions, retention and security policy.

## Assumptions I made
The demo supports English PDF and image invoices. It uses local OCR and transparent validation rules. A missing PO is sent for human review because a real PO register has not been supplied.

## What I built and how to run it
- Streamlit upload and review interface.
- PDF text extraction and local Tesseract OCR for scanned documents.
- Rule-based extraction, required-field and arithmetic checks.
- Duplicate detection using previously saved vendor + invoice number.
- Low / Medium / High risk guidance and local SQLite history.

### Setup (Windows / PyCharm)
1. Install Python 3.10 or newer.
2. Install Tesseract OCR and note its executable path.
3. Open this folder in PyCharm and create a virtual environment.
4. In the terminal run `pip install -r requirements.txt`.
5. If Tesseract is not detected, set `TESSERACT_CMD` to the full path of `tesseract.exe`, or edit the fallback path in `modules/ocr_engine.py`.
6. Run `streamlit run app.py`.

### Tests
Run `python -m unittest discover -s tests -v`. Add your observed outcomes to [Verification Log](docs/VERIFICATION_LOG.md).

## How I checked it works
Use the six sample invoices in `sample_invoices/`. Compare every extracted field with the original file. The verification log starts as Pending; update it only after running the tests yourself.

## How I used AI tools
AI assistance was used for planning the project structure, drafting implementation ideas, identifying edge cases and reviewing code. I inspected and adapted the code and must verify its behaviour against the sample invoices. AI-generated extraction is not treated as authoritative.

## What I'd do next with more time
Connect an authorised supplier and PO register, improve field-level confidence and layout-aware extraction, add user authentication and role-based approvals, encrypt stored data, add audit trails and retention controls, and conduct security testing.

## Demo
Add your 3–5 minute screen-recording link here after recording.

## Important limitations
This is a local demonstration, not a production payment system. OCR and regex extraction can be wrong. SQLite is not hardened for confidential council records. Do not upload real sensitive invoices to a public demo. A human must verify the source document before approval.
