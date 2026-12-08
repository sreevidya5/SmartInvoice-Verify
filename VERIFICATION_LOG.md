# Verification Log

## 1. Project Information

**Project:** SmartInvoice Verify

**Challenge:** The Invoice That Almost Got Paid

**Testing Approach:** Manual functional testing through application demonstration. Automated Python unit testing is to be recorded separately after execution.

**Testing Environment:**
- Operating System: Windows
- Programming Language: Python 3.12
- User Interface: Streamlit
- Database: SQLite
- OCR Engine: Tesseract
- Demonstration Date: 08 December 2026

---

## 2. Functional Test Cases

The following results are based on the application behaviour visible in the submitted screen recording.

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC01 | Open the application | Dashboard loads successfully | The Streamlit application opened and displayed the dashboard with invoice statistics, risk distribution and review status. | Passed |
| TC02 | Upload a valid invoice | Invoice is accepted for processing | A sample PDF invoice was selected and processed through the Smart Document Extraction page. | Passed |
| TC03 | Extract invoice details | Vendor, invoice number, dates and amounts are extracted | ABC Supplies, INV-1001, invoice date, due date, PO number, subtotal, tax and grand total were displayed. Line items were not confidently extracted. | Partial |
| TC04 | Validate required fields | Missing required fields are identified | The verification checklist displayed checks for vendor, invoice number, invoice date and grand total. Records with missing vendor information were also visible in risk analysis. | Passed |
| TC05 | Check invoice arithmetic | Subtotal and tax are compared with the grand total | The sample invoice showed subtotal ₹10,000, tax ₹1,800 and grand total ₹11,800. The checklist displayed successful arithmetic validation. | Passed |
| TC06 | Upload a previously saved invoice | Exact duplicate invoice is identified | Possible duplicate warnings were displayed for invoice records with repeated vendor and invoice information. | Passed |
| TC07 | Check similar invoices | Potential duplicate matches are displayed | Saved invoice records and repeated invoice numbers were visible. Broader similar-invoice matching was not fully demonstrated. | Partial |
| TC08 | Assess invoice risk | Low, Medium or High risk is assigned according to configured rules | The dashboard and risk analysis displayed Low, Medium and High categories. The final displayed distribution was 2 Low, 1 Medium and 8 High. | Passed |
| TC09 | Review an invoice | Reviewer can record a review decision | The review workspace displayed Approve, Reject and Needs clarification options. Recorded decisions were visible in the audit trail. | Partial |
| TC10 | Check verification history | Previously processed invoice records are displayed | Previously processed invoice records were visible in dashboard activity and review-related tables. The separate verification history page was not fully demonstrated. | Partial |
| TC11 | Check audit trail | Available review activities are displayed | The audit trail displayed activity records, affected invoices, activity types and recorded review decisions. | Passed |
| TC12 | Generate reports | Supported report formats are downloaded | The audit CSV and Excel report downloads were visible. A successful PDF download was not confirmed in the recording. | Partial |

### Status Definitions

- **Passed:** The expected functionality was visibly demonstrated.
- **Partial:** Some functionality was demonstrated, but additional verification or improvement is required.
- **Failed:** The functionality did not work as expected.
- **Pending:** The functionality has not yet been tested.

---

## 3. Automated Testing

Automated tests can be executed using:

```bash
python -m unittest discover -s tests -v
```

### Automated Test Results

| Item | Result |
|---|---|
| Test command | `python -m unittest discover -s tests -v` |
| Tests executed | Not recorded in the demonstration |
| Tests passed | Not recorded in the demonstration |
| Tests failed | Not recorded in the demonstration |
| Execution date | Pending automated test execution |

**Note:** The screen recording demonstrates manual application functionality. It does not show execution of the automated Python test suite. Automated test counts must be added after running the command and checking the terminal output.

---

## 4. Manual Testing Notes

### 4.1 Document Extraction

- Opened the Smart Document Extraction page.
- Selected a sample PDF invoice for processing.
- The application displayed extracted vendor information, invoice number, invoice date and due date.
- Purchase-order number and currency were also displayed.
- Financial details included subtotal of ₹10,000, tax of ₹1,800 and grand total of ₹11,800.
- The original extracted OCR text was available for inspection.
- The application displayed a message indicating that line items were not confidently extracted.

**Observation:** Digital PDF text extraction and the display of major invoice fields were demonstrated. Line-item extraction requires improvement and manual verification.

### 4.2 Duplicate Detection

- Opened the Duplicate Detection page.
- Viewed saved invoice records.
- Repeated invoice numbers and invoice records were visible.
- Possible duplicate warnings were displayed during invoice verification.
- The application displayed a reminder that a possible match is not proof of fraud.

**Observation:** Duplicate identification is demonstrated using available saved invoice records. More testing is needed for similar invoices and different suppliers.

### 4.3 Risk Assessment

- Opened the Risk Analysis page.
- Viewed the historical distribution of Low, Medium and High risk invoices.
- Observed invoice-level verification issues.
- The dashboard displayed risk counts of 2 Low, 1 Medium and 8 High at the end of the recording.
- Missing vendor information and missing purchase-order references appeared among the displayed issues.

**Observation:** All three risk categories were visible. Risk levels are based on configured rules and should be interpreted as indicators requiring review.

### 4.4 Human Review

- Opened the Human Review workspace.
- Viewed invoices awaiting review.
- Selected an invoice to inspect its details and financial information.
- Observed verification issues and the reviewer information fields.
- The available decisions included Approve, Reject and Needs clarification.
- Recorded decisions were visible in the audit trail.

**Observation:** The review interface and decision options were demonstrated. Additional testing is needed to verify every decision and comment-saving scenario.

### 4.5 Audit Trail

- Opened the Audit Trail page.
- Observed total activity count, affected invoices and activity types.
- Viewed recorded invoice review decisions.
- Tested the audit CSV download shown in the recording.

**Observation:** The audit trail displayed recorded activities and review decisions, and the CSV export was demonstrated.

### 4.6 Reports

- Opened the Reports page.
- Viewed invoice count, total invoice value, high-risk count and approved invoice count.
- Used the risk-level filter.
- Viewed the invoice reporting table.
- Observed CSV, Excel and PDF export options.
- The recording showed an Excel report download.

**Observation:** The reporting interface and CSV/Excel export actions were demonstrated. PDF export requires separate confirmation.

---

## 5. Known Limitations

1. OCR may not accurately extract information from poor-quality, rotated or unclear scans.
2. Rule-based extraction may not work correctly with every invoice layout.
3. Line-item extraction may be incomplete and require manual correction.
4. Vendor, date and tax information should be verified against the original invoice.
5. Duplicate detection depends on invoice records available in the local database.
6. Similar invoice matching requires additional testing.
7. No live supplier database or purchase-order management system is integrated.
8. Risk classification is based on configured rules and does not independently prove fraud.
9. The application currently operates as a local demonstration.
10. Independent security certification and production security testing have not been completed.
11. Human verification is necessary before making payment approval decisions.

---

## 6. Final Testing Summary

**Overall Testing Status:** Partially verified through manual demonstration. Further functional and automated testing is required.

**Major Issues Identified:**

- Line items were not confidently extracted from the demonstrated invoice.
- OCR and field extraction may require improvement for different invoice layouts.
- Similar invoice matching requires additional verification.
- Human review decision and comment-saving workflows need further testing.
- The separate verification history page and PDF report export need additional confirmation.
- Automated Python test results have not yet been recorded.

**Improvements Required:**

- Improve invoice field and line-item extraction.
- Improve OCR performance for scanned and differently formatted invoices.
- Improve duplicate and similar invoice detection.
- Verify all Low, Medium and High risk conditions.
- Complete testing of review decisions and comments.
- Verify verification history and all report export formats.
- Run and record automated Python unit tests.
- Integrate authorised supplier and purchase-order information in a future version.
- Strengthen authentication, data protection and audit capabilities before production use.

**Conclusion:**

SmartInvoice Verify was demonstrated as an invoice verification application that supports document upload, text extraction, required-field validation, financial checks, duplicate identification, risk assessment, human review, audit history and reporting.

The demonstration confirmed that the main application workflow is functional. The clean sample invoice displayed its vendor, invoice number, dates, purchase-order reference and financial details, while the verification checklist showed successful required-field and arithmetic checks.

The demonstration also revealed areas requiring improvement, particularly line-item extraction and further testing of certain review and reporting workflows.

The application provides decision-support information and does not independently authorise payments or establish fraud. Human verification remains necessary before an invoice is approved.
