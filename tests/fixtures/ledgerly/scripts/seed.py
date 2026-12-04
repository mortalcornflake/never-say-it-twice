"""Fill a local database with a few customers and invoices."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "service"))

from app import db  # noqa: E402
from app.api import customers, invoices  # noqa: E402


def main() -> None:
    conn = db.fresh()
    for name in ("Acme Ltd", "Globex", "Initech"):
        c = customers.create_customer(conn, name)
        invoices.create_invoice(conn, "INV-" + name[:3].upper(), c["customerId"],
                                [{"description": "Consulting", "quantity": 4, "unit_cents": 7500}],
                                tax_rate_bp=1900)
    print("seeded", len(customers.list_customers(conn)), "customers")


if __name__ == "__main__":
    main()
