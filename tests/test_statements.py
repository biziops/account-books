import json
import unittest
from fractions import Fraction
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'tools'))
from statements import statements


class Reports(unittest.TestCase):
    def test_native(self):
        book=json.loads((root/'books/bifurcate-software/book.json').read_text())
        r=statements(book,'1900-01-01','2200-01-01')
        self.assertEqual(r['income']['net'],Fraction('17.55'))
        self.assertEqual(r['balance']['assets'],Fraction('209.05'))
        self.assertEqual(r['balance']['liabilities'],Fraction('141.50'))
        self.assertFalse(any(r['cash'].values()))

    def test_cutoff(self):
        book=dict(functionalCurrency='USD',accounts=[
            dict(code='bank',type='BANK',placeholder=False,cashEquivalent=True),
            dict(code='sale',type='INCOME',placeholder=False)],
            events=[dict(date=d,legs=[dict(account='bank',value='2'),dict(account='sale',value='-2')],
                         metadata=dict(cashMovement=True,cashFlow='operating'))
                    for d in ('2026-01-01','2026-02-01','2026-03-01')])
        r=statements(book,'2026-02-01','2026-03-01')
        self.assertEqual((r['cash']['opening'],r['cash']['closing'],r['income']['net']),(2,4,2))
        book['events'][1]['metadata']['cashMovement']=False
        with self.assertRaises(ValueError):
            statements(book,'2026-02-01','2026-03-01')
