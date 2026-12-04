"""Turn rows into dicts for JSON responses."""


def invoice_to_dict(invoice: dict) -> dict:
    return {
        "invoiceId": invoice["id"],
        "invoiceNumber": invoice["number"],
        "customerName": invoice.get("customer_name"),
        "subtotalCents": invoice["subtotal_cents"],
        "totalCents": invoice["total_cents"],
        "status": invoice["status"],
    }


def customer_to_dict(customer: dict) -> dict:
    return {
        "customerId": customer["id"],
        "customerName": customer["name"],
        "customerEmail": customer.get("email"),
    }
