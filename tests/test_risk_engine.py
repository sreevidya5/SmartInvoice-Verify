import unittest
from modules.risk_engine import assess_risk
class RiskTests(unittest.TestCase):
    def test_high_for_duplicate(self):
        risk,_=assess_risk({"vendor":"A","invoice_number":"1","total":100},[],True)
        self.assertEqual(risk,"High")
    def test_medium_for_missing_po(self):
        inv={"vendor":"A","invoice_number":"1","total":100,"po_number":None}
        risk,_=assess_risk(inv,[{"passed":True,"message":"ok"}],False)
        self.assertEqual(risk,"Medium")
if __name__=="__main__": unittest.main()
