import unittest

from app import db
from app.api import customers


class CustomerApiTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.fresh()

    def test_create_and_get(self):
        c = customers.create_customer(self.conn, "Globex", "hi@globex.example")
        self.assertEqual(customers.get_customer(self.conn, c["customerId"])["customerName"], "Globex")

    def test_list_sorted(self):
        customers.create_customer(self.conn, "Zed")
        customers.create_customer(self.conn, "Abe")
        names = [c["customerName"] for c in customers.list_customers(self.conn)]
        self.assertEqual(names, ["Abe", "Zed"])

    def test_migrations_apply(self):
        self.assertEqual(len(db.migrate(db.connect())), 3)
