# Ledgerly

Small invoicing app. Python 3 standard-library backend in `service/`, plain JS
frontend in `web/`, SQL migrations in `migrations/`, config in `config/`.

## Running

Start the app with `./scripts/dev.sh`.

## Conventions

- Money is stored as integer cents, never floats.
- Python: type hints on public functions, 4-space indent, double quotes.
- JS: no frameworks, small modules, one default export per file.
- Keep API handlers thin; put logic in `service/app/billing/`.
- Don't edit a migration in migrations/ once it has been merged; add a new migration instead.
