import unittest

from app.billing.invoices.tax import tax_cents
from app.billing.invoices.totals import invoice_total, line_total


class TaxTest(unittest.TestCase):
    def test_zero_rate(self):
        self.assertEqual(tax_cents(10000, 0), 0)

    def test_nineteen_percent(self):
        self.assertEqual(tax_cents(10000, 1900), 1900)

    def test_rounds_to_cent(self):
        self.assertEqual(tax_cents(333, 1900), 63)

    def test_total(self):
        self.assertEqual(invoice_total(10000, 1900), 11900)

    def test_line_total(self):
        self.assertEqual(line_total(3, 250), 750)
