-- Nimbus Banking App — database schema (SQLite)

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    initials TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    account_type TEXT NOT NULL,              -- "Savings account" | "Current account" | "Fixed deposit"
    account_number TEXT NOT NULL,             -- last 4 digits shown to the user
    balance REAL NOT NULL DEFAULT 0,
    note TEXT                                 -- e.g. "Matures Mar 2027" for a fixed deposit
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    name TEXT NOT NULL,
    meta TEXT NOT NULL,                       -- e.g. "Dec 1 · TechIravan LLP"
    amount REAL NOT NULL,                     -- positive for credit, negative for debit
    category TEXT NOT NULL,                   -- "salary" | "bill" | "shop" | "transfer"
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS cards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    card_type TEXT NOT NULL,                  -- "Debit card" | "Credit card"
    card_number TEXT NOT NULL,                -- last 4 digits shown to the user
    holder_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',    -- "active" | "frozen"
    online_enabled INTEGER NOT NULL DEFAULT 1,
    international_enabled INTEGER NOT NULL DEFAULT 0,
    contactless_enabled INTEGER NOT NULL DEFAULT 1,
    daily_atm_limit REAL NOT NULL DEFAULT 50000,
    daily_pos_limit REAL NOT NULL DEFAULT 100000,
    credit_limit REAL
);

CREATE TABLE IF NOT EXISTS payees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    upi_id TEXT
);
