"""Customer endpoints (handlers return plain dicts)."""
from app.api.serializers import customer_to_dict


def create_customer(conn, name: str, email: str = None) -> dict:
    cur = conn.execute("INSERT INTO customers (name, email) VALUES (?, ?)", (name, email))
    conn.commit()
    return get_customer(conn, cur.lastrowid)


def get_customer(conn, customer_id: int) -> dict:
    row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return customer_to_dict(dict(row))


def list_customers(conn) -> list:
    rows = conn.execute("SELECT * FROM customers ORDER BY name").fetchall()
    return [customer_to_dict(dict(r)) for r in rows]
