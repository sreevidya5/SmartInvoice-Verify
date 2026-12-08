# The Invoice That Almost Got Paid: Thegalapalli SreeVidya

## The problem, in my words

Invoice verification is often a manual process. Clerks need to check vendor details, invoice numbers, dates, amounts, and possible duplicate invoices before approving payments. Missing information, incorrect totals, or duplicate invoices can lead to payment errors.

I built SmartInvoice Verify to simplify this process by extracting invoice information, performing automatic checks, identifying potential issues, and highlighting invoices that need human review.

## Questions I asked (and the answers), and questions I'd still ask

**Questions I asked:**

1. How can invoice details be extracted from PDF and scanned documents?  
   Answer: Using PDF text extraction and Tesseract OCR.

2. How can incorrect invoice totals be identified?  
   Answer: By comparing subtotal, tax, and grand total using validation rules.

3. How can possible duplicate invoices be detected?  
   Answer: By comparing available vendor and invoice information, including invoice numbers.

4. Should the application automatically approve high-confidence invoices?  
   Answer: It should support human review rather than independently authorize payments.

**Questions I'd still ask:**

- How should the system handle invoices with different currencies?
- How can duplicate detection be improved when invoice numbers are slightly different?
- What security and data-retention requirements should apply to confidential invoices?
- How should the system integrate with existing accounting and payment platforms?

## Assumptions I made

1. Invoices can be uploaded as PDF or scanned documents.
2. Vendor name, invoice number, invoice date, and grand total are important verification fields.
3. Invoice totals should generally match subtotal plus tax, considering any additional charges or discounts.
4. Matching vendor and invoice details can indicate a possible duplicate.
5. Missing or inconsistent information should trigger further review.
6. Risk levels are indicators for prioritizing review, not proof of fraud.
7. Final payment decisions should always remain with human reviewers.
8. OCR results may require manual correction depending on document quality.

## What I built and how to run it

I built SmartInvoice Verify using Python and Streamlit.

Main features:
- PDF and scanned invoice upload.
- Invoice data extraction using OCR and text processing.
- Required-field and total validation.
- Possible duplicate detection.
- Low, Medium, and High risk classification.
- Dashboard and verification history.
- Human review workflow and reporting features.

**How to run:**

```bash
pip install -r requirements.txt
streamlit run app.py
```

## How I checked it works

I ran the application using sample invoices and compared extracted details with the original documents. I checked invoice fields, total calculations, missing information, and possible duplicate detection. When I found errors, I corrected them and tested the application again.

## How I used AI tools

I mainly used ChatGPT as an AI assistant to understand requirements, plan the application, generate and improve Python code, debug errors, integrate OCR, and prepare documentation.

I reviewed the suggested code, ran the application with sample invoices, checked the results, and made changes when issues were found. I used AI as a development assistant rather than relying on its output without verification.

## What I'd do next with more time

1. Improve OCR accuracy for different invoice layouts and scanned documents.
2. Improve line-item extraction and tax identification.
3. Strengthen duplicate detection using more matching attributes.
4. Add secure document storage, access control, and configurable retention policies.
5. Add automated test coverage for extraction, validation, and risk classification.
6. Integrate with accounting or payment systems through APIs.

## Demo: [Watch SmartInvoice Verify Demo](https://drive.google.com/file/d/1JouUqi711SyJUqQZEWtE5iezpayGGbBD/view?usp=sharing)
