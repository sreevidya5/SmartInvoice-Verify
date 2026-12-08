import unittest
from modules.invoice_extractor import extract_invoice
class ExtractorTests(unittest.TestCase):
    def test_extract_basic_fields(self):
        text="ACME SUPPLIES\nInvoice Number: INV-123\nInvoice Date: 01/12/2026\nPO Number: PO-9\nSubtotal: 100.00\nGST: 18.00\nGrand Total: 118.00"
        inv=extract_invoice(text)
        self.assertEqual(inv["invoice_number"],"INV-123")
        self.assertEqual(inv["total"],118.0)
if __name__=="__main__": unittest.main()
