# ledgerly

Ledgerly is a small invoicing app: customers, invoices, tax and totals, with a
JSON API (Python standard library only) and a tiny plain-JS dashboard.

## Run it

    ./scripts/dev.sh

The API listens on http://localhost:8080 and the dashboard is in `web/`.

## Tests

The unit tests live in `service/tests/`. There is a runner script in `service/`.
For local setup details, see `scripts/`.

## Layout

- `service/` Python backend and tests
- `web/` frontend
- `config/` TOML configuration
- `migrations/` SQL migrations, applied in order
- `docs/` architecture, API and deploy notes
