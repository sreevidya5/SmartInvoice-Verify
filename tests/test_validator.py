import unittest
from modules.validator import validate_invoice
class ValidatorTests(unittest.TestCase):
    def test_totals_match(self):
        checks=validate_invoice({"vendor":"A","invoice_number":"INV-1","invoice_date":"2026-01-01","subtotal":100.0,"tax":18.0,"total":118.0})
        self.assertTrue(any(c["passed"] and "matches" in c["message"] for c in checks))
    def test_totals_mismatch(self):
        checks=validate_invoice({"vendor":"A","invoice_number":"INV-1","invoice_date":"2026-01-01","subtotal":100.0,"tax":18.0,"total":120.0})
        self.assertTrue(any(not c["passed"] and "mismatch" in c["message"].lower() for c in checks))
    def test_missing_invoice_number(self):
        checks=validate_invoice({"vendor":"A","invoice_number":None,"invoice_date":"2026-01-01","total":100})
        self.assertTrue(any(not c["passed"] and "Invoice number missing" in c["message"] for c in checks))
if __name__=="__main__": unittest.main()
