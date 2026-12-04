"""Invoice totals in cents."""
from app.billing.invoices.tax import tax_cents


def invoice_total(subtotal_cents: int, rate_bp: int) -> int:
    return subtotal_cents + tax_cents(subtotal_cents, rate_bp)


def line_total(quantity: int, unit_cents: int) -> int:
    return quantity * unit_cents
