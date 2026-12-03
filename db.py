"""SQLite connection helpers for the Nimbus Banking App backend."""

import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "nimbus.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(reset: bool = False):
    """Create the schema, and seed it with demo data if the DB is empty."""
    if reset and os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = get_connection()
    with open(SCHEMA_PATH, "r") as f:
        conn.executescript(f.read())
    conn.commit()

    cur = conn.execute("SELECT COUNT(*) AS n FROM users")
    already_seeded = cur.fetchone()["n"] > 0
    if not already_seeded:
        _seed(conn)
    conn.close()


def _seed(conn):
    from seed_data import USER, ACCOUNTS, TRANSACTIONS, CARDS, PAYEES

    cur = conn.execute(
        "INSERT INTO users (full_name, initials) VALUES (?, ?)",
        (USER["full_name"], USER["initials"]),
    )
    user_id = cur.lastrowid

    account_ids = []
    for acc in ACCOUNTS:
        cur = conn.execute(
            "INSERT INTO accounts (user_id, account_type, account_number, balance, note) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, acc["account_type"], acc["account_number"], acc["balance"], acc["note"]),
        )
        account_ids.append(cur.lastrowid)

    for txn in TRANSACTIONS:
        conn.execute(
            "INSERT INTO transactions (account_id, name, meta, amount, category) "
            "VALUES (?, ?, ?, ?, ?)",
            (account_ids[txn["account_index"]], txn["name"], txn["meta"], txn["amount"], txn["category"]),
        )

    for card in CARDS:
        conn.execute(
            "INSERT INTO cards (account_id, card_type, card_number, holder_name, status, "
            "online_enabled, international_enabled, contactless_enabled, "
            "daily_atm_limit, daily_pos_limit, credit_limit) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                account_ids[card["account_index"]], card["card_type"], card["card_number"],
                card["holder_name"], card["status"], card["online_enabled"],
                card["international_enabled"], card["contactless_enabled"],
                card["daily_atm_limit"], card["daily_pos_limit"], card["credit_limit"],
            ),
        )

    for payee in PAYEES:
        conn.execute(
            "INSERT INTO payees (name, upi_id) VALUES (?, ?)",
            (payee["name"], payee["upi_id"]),
        )

    conn.commit()
