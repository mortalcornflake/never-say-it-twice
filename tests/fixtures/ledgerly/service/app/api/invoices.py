"""Invoice endpoints (handlers return plain dicts)."""
from app.api.serializers import invoice_to_dict
from app.billing.invoices.totals import invoice_total


def create_invoice(conn, number: str, customer_id: int, items: list, tax_rate_bp: int = 0) -> dict:
    subtotal = sum(i["quantity"] * i["unit_cents"] for i in items)
    cur = conn.execute(
        "INSERT INTO invoices (number, customer_id, subtotal_cents, tax_rate_bp) VALUES (?, ?, ?, ?)",
        (number, customer_id, subtotal, tax_rate_bp),
    )
    for item in items:
        conn.execute(
            "INSERT INTO line_items (invoice_id, description, quantity, unit_cents) VALUES (?, ?, ?, ?)",
            (cur.lastrowid, item["description"], item["quantity"], item["unit_cents"]),
        )
    conn.commit()
    return get_invoice(conn, cur.lastrowid)


def get_invoice(conn, invoice_id: int) -> dict:
    row = conn.execute(
        "SELECT i.*, c.name AS customer_name FROM invoices i "
        "LEFT JOIN customers c ON c.id = i.customer_id WHERE i.id = ?",
        (invoice_id,),
    ).fetchone()
    data = dict(row)
    data["total_cents"] = invoice_total(data["subtotal_cents"], data["tax_rate_bp"])
    return invoice_to_dict(data)


def mark_paid(conn, invoice_id: int) -> dict:
    conn.execute("UPDATE invoices SET status = 'paid' WHERE id = ?", (invoice_id,))
    conn.commit()
    return get_invoice(conn, invoice_id)
