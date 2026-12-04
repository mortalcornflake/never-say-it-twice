import unittest

from app.billing.invoices.rounding import round_half_up_div


class RoundingTest(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(round_half_up_div(10, 5), 2)

    def test_half_rounds_up(self):
        self.assertEqual(round_half_up_div(5, 2), 3)

    def test_below_half(self):
        self.assertEqual(round_half_up_div(7, 3), 2)
