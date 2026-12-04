import unittest

from app import db
from app.api import customers, invoices


class InvoiceApiTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.fresh()
        self.customer = customers.create_customer(self.conn, "Acme Ltd", "ap@acme.example")

    def test_create_invoice(self):
        inv = invoices.create_invoice(
            self.conn, "INV-1", self.customer["customerId"],
            [{"description": "Consulting", "quantity": 2, "unit_cents": 5000}], tax_rate_bp=1900)
        self.assertEqual(inv["subtotalCents"], 10000)
        self.assertEqual(inv["totalCents"], 11900)
        self.assertEqual(inv["customerName"], "Acme Ltd")
        self.assertEqual(inv["status"], "draft")

    def test_mark_paid(self):
        inv = invoices.create_invoice(
            self.conn, "INV-2", self.customer["customerId"],
            [{"description": "Setup", "quantity": 1, "unit_cents": 1000}])
        self.assertEqual(invoices.mark_paid(self.conn, inv["invoiceId"])["status"], "paid")
