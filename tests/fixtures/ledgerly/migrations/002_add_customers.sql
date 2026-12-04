CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT
);

ALTER TABLE invoices ADD COLUMN customer_id INTEGER REFERENCES customers(id);
