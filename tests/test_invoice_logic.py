import unittest
from modules.data_extraction import extract_invoice_fields
from modules.validator import validate_invoice

class InvoiceLogicTests(unittest.TestCase):
    def test_arithmetic_mismatch_is_high(self):
        data = {"vendor":"A Ltd","invoice_number":"A-1","invoice_date":"2026-01-01","subtotal":100,"tax":10,"total_amount":120,"line_items":[{"description":"X","quantity":1,"unit_price":100,"amount":100}]}
        self.assertEqual(validate_invoice(data)["risk_level"], "High")

    def test_duplicate_vendor_and_number_is_high(self):
        data = {"vendor":"A Ltd","invoice_number":"A-1","invoice_date":"2026-01-01","subtotal":100,"tax":10,"total_amount":110,"line_items":[{"description":"X","quantity":1,"unit_price":100,"amount":100}]}
        prior = [{"vendor":" a ltd ","invoice_number":"a-1"}]
        self.assertTrue(validate_invoice(data, prior)["duplicate"])
        self.assertEqual(validate_invoice(data, prior)["risk_level"], "High")

    def test_extracts_basic_fields_and_gst_components(self):
        text = "Vendor: A Ltd\nInvoice Number: A-1\nInvoice Date: 01/12/2026\nSubtotal: INR 100.00\nCGST 9%: INR 9.00\nSGST 9%: INR 9.00\nGrand Total: INR 118.00"
        data = extract_invoice_fields(text)
        self.assertEqual(data["vendor"], "A Ltd")
        self.assertEqual(data["invoice_date"], "2026-12-01")
        self.assertEqual(data["tax"], 18.0)

if __name__ == "__main__": unittest.main()
