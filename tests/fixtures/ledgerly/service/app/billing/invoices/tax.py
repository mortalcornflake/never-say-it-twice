"""Tax in cents. Rates are basis points (1900 = 19%)."""
from app.billing.invoices.rounding import round_half_up_div


def tax_cents(subtotal_cents: int, rate_bp: int) -> int:
    return round_half_up_div(subtotal_cents * rate_bp, 10000)
