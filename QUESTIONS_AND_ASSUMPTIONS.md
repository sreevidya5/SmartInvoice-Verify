# Questions and Assumptions

## 1. Project

**Project name:** SmartInvoice Verify

**Challenge:** The Invoice That Almost Got Paid

**Purpose:** Build an invoice verification application that helps accounts clerks identify missing information, incorrect totals and potential duplicate invoices before approval.

## 2. Questions I Would Ask the Customer

Before deploying this application in a real organisation, I would clarify the following requirements.

### A. Supplier Information
1. Is there an existing supplier database?
2. Should the application verify the supplier name and details against registered supplier records?
3. How should changes in supplier bank details be handled?

### B. Purchase Orders
1. Is there an authorised purchase-order (PO) database available?
2. Should every invoice require a valid PO?
3. How should invoices without a PO be handled?

### C. Invoice Formats and Currency
1. Which invoice formats should be supported: PDF, scanned images or other formats?
2. Which languages are expected?
3. Which currencies should the application support?
4. Should tax rules vary depending on supplier location?

### D. Duplicate Detection
1. Should duplicate detection consider vendor name and invoice number only?
2. Should the system also compare invoice date, amount and purchase-order number?
3. How should similar but not identical invoices be flagged?

### E. Approval and Human Review
1. Who is authorised to approve or reject invoices?
2. Should different risk levels require different approval permissions?
3. Should every flagged invoice require human review?
4. Should reviewers provide comments when rejecting an invoice?

### F. Security and Data Retention
1. How long should uploaded invoices be retained?
2. Who should have access to invoice documents?
3. What encryption and access-control policies must be followed?
4. Should invoice data be stored locally or in an approved cloud environment?
5. What audit information must be retained?

## 3. Assumptions Made for This Demonstration

Because the complete customer environment and business rules were not supplied, I made the following assumptions:

| Area | Assumption |
|---|---|
| Input documents | English PDF and supported image invoices |
| OCR | Local Tesseract OCR is used for scanned documents |
| PDF processing | Digital PDF text is extracted locally |
| Invoice extraction | Rule-based patterns are used to identify invoice fields |
| Required fields | Vendor, invoice number, invoice date and total are checked |
| Arithmetic validation | Subtotal, tax and total are compared where available |
| Purchase orders | Missing PO information is flagged for review |
| Duplicate detection | Saved invoices are compared using vendor and invoice number, with additional similarity checks where implemented |
| Risk assessment | Low, Medium and High risk categories provide review guidance |
| Approval | A human reviewer makes the final decision |
| Database | SQLite is used for local demonstration records |
| External integrations | No live supplier or purchase-order database is assumed |

## 4. Important Design Decisions

- Automated extraction is treated as assistance, not as a source of truth.
- Missing or inconsistent information should be visible to the reviewer.
- A possible duplicate is an investigation signal, not proof of fraud.
- Risk classification should support human decisions rather than automatically approve payments.
- Customer-specific supplier, PO, currency and approval rules should be confirmed before production deployment.

## 5. Future Clarifications

Before production deployment, I would confirm the customer's actual supplier and PO data sources, supported currencies, approval workflow, security requirements, retention policy and integration requirements.

**Conclusion:** These assumptions allowed me to build a working demonstration while keeping the unresolved business requirements transparent.
