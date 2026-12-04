# API

| Method | Path | Description |
| --- | --- | --- |
| GET | /customers | List customers |
| POST | /customers | Create a customer |
| GET | /invoices/{id} | Fetch one invoice |
| POST | /invoices | Create an invoice |
| POST | /invoices/{id}/pay | Mark an invoice paid |

Responses use camelCase keys, e.g. `invoiceId`, `customerName`, `totalCents`.
