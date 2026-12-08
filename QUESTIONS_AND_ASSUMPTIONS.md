# Questions and Assumptions

## 1. Project Information

**Project:** SmartInvoice Verify

**Challenge:** The Invoice That Almost Got Paid

**Purpose:** To assist invoice verification by extracting invoice information, validating financial details, identifying possible duplicate invoices and supporting human review.

---

## 2. Questions for the Customer

During the development of this application, the following questions were identified. These questions would need to be clarified before integrating the application into a real organisation's procurement or payment workflow.

### 2.1 Supplier Information

- Is there an authorised supplier database that can be connected to verify vendor names and supplier details?
- Should the application validate supplier registration or tax identification details?
- How should the application handle invoices from suppliers that are not present in the supplier database?

### 2.2 Purchase Orders

- Is an official purchase-order register available for comparison?
- Should invoices without a matching purchase order automatically be sent for human review?
- Should invoice amounts be checked against purchase-order amounts and quantities?

### 2.3 Invoice Formats and Currencies

- Which invoice formats should be supported?
- Should the application support multiple languages?
- Should invoices in currencies other than INR be supported?
- Are there organisation-specific invoice templates that need to be handled?

### 2.4 Duplicate Detection

- Should duplicate detection use vendor name and invoice number only, or also compare invoice date, amount and PO number?
- How should the system handle invoices with the same number but different suppliers?
- Should similar invoices be flagged as possible matches rather than automatically rejected?

### 2.5 Risk Assessment and Approval

- What conditions should classify an invoice as Low, Medium or High risk?
- Which types of verification issues should require mandatory human review?
- Who is authorised to approve, reject or request clarification?
- Should different approval limits apply to different invoice amounts?

### 2.6 Security and Data Retention

- What security and privacy policies must the application follow?
- Who should be allowed to view uploaded invoices?
- How long should invoice documents and verification records be retained?
- Are encryption, authentication and role-based access required?
- Should uploaded documents be deleted automatically after a defined retention period?

---

## 3. Assumptions Made During Development

Since the required external business systems and policies were not provided, the following assumptions were used.

1. The application accepts PDF and supported image invoice documents.
2. Invoice documents are primarily in English.
3. Digital PDF text can be extracted directly when available.
4. Tesseract OCR is used for scanned documents and images.
5. Invoice details are extracted using document text and configured extraction rules.
6. The main invoice fields include vendor name, invoice number, invoice date, due date, PO number, currency, subtotal, tax and grand total.
7. Required-field validation is performed using configured rules.
8. Subtotal and tax are checked against the grand total when the required values are available.
9. Duplicate detection uses invoice information and previously saved records.
10. A possible duplicate is treated as a warning that requires human verification, not automatic proof of fraud.
11. Risk classification uses configured validation and risk assessment rules.
12. Low, Medium and High risk categories are used to organise invoice review.
13. Missing or uncertain information may require additional human review.
14. Reviewers can record an Approve, Reject or Needs clarification decision.
15. SQLite is used for local application data storage.
16. No live supplier database or purchase-order register is connected in the current demonstration.
17. Sample invoice documents are used for development and demonstration.
18. Human reviewers remain responsible for verifying the original invoice before payment approval.

---

## 4. Design Decisions

### Local Document Processing

The demonstration uses local document processing rather than depending on an external document-processing service.

### Rule-Based Verification

Transparent validation rules are used to check required fields, financial values and potential issues.

### Human-in-the-Loop Review

The application presents review decisions so that a person can examine flagged invoices instead of treating automated risk results as final payment decisions.

### Explainable Risk Indicators

Risk categories and verification issues are displayed to help reviewers understand why an invoice needs attention.

### Local Database

SQLite is used to store invoice and review-related records in the local demonstration environment.

---

## 5. Known Gaps and Future Clarifications

The following areas require clarification or further development before production use:

- Integration with an authorised supplier database.
- Integration with a purchase-order register.
- Organisation-specific risk thresholds and approval rules.
- Support for additional languages, formats and currencies.
- Improved extraction of line items and complex invoice layouts.
- User authentication and role-based permissions.
- Document encryption, access controls and retention policies.
- Additional automated, integration and security testing.

---

## 6. Conclusion

SmartInvoice Verify was developed using reasonable assumptions to demonstrate an invoice verification workflow without access to live procurement systems or organisation-specific policies.

The application focuses on document extraction, validation, duplicate identification, risk indicators and human review.

The questions listed above would need to be answered with the customer before connecting the application to real supplier, purchase-order or payment systems.
