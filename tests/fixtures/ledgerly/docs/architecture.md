# Architecture

- `service/app/api/` request handlers and JSON serializers.
- `service/app/billing/invoices/` pure functions for tax, totals and rounding.
- `service/app/db.py` SQLite connection and the migration runner.
- `web/` a small dashboard that reads the JSON API.

All amounts are integer cents. Tax rates are basis points.
