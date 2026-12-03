"""Seed data for the Nimbus Banking App demo database.

Mirrors the sample figures shown in the frontend mockup so the API
and the UI agree the first time you wire them together.
"""

USER = {"full_name": "M. Karthik", "initials": "RS"}

ACCOUNTS = [
    {"account_type": "Savings account", "account_number": "4821", "balance": 312480.50, "note": None},
    {"account_type": "Current account", "account_number": "7730", "balance": 88340.00, "note": None},
    {"account_type": "Fixed deposit", "account_number": "9114", "balance": 27829.62, "note": "Matures Mar 2027"},
]

# transactions reference an account by its index in ACCOUNTS above
TRANSACTIONS = [
    {"account_index": 0, "name": "Salary credit", "meta": "Dec 1 · TechIravan LLP", "amount": 92000.00, "category": "salary"},
    {"account_index": 0, "name": "Electricity bill", "meta": "Nov 29 · Autopay", "amount": -2140.00, "category": "bill"},
    {"account_index": 0, "name": "Grocery store", "meta": "Nov 28 · Card •4821", "amount": -1865.40, "category": "shop"},
    {"account_index": 0, "name": "Transfer to Priya S.", "meta": "Nov 26 · UPI", "amount": -5000.00, "category": "transfer"},
]

# cards reference an account by its index in ACCOUNTS above
CARDS = [
    {
        "account_index": 0, "card_type": "Debit card", "card_number": "4821", "holder_name": "M. Karthik",
        "status": "active", "online_enabled": 1, "international_enabled": 0, "contactless_enabled": 1,
        "daily_atm_limit": 50000, "daily_pos_limit": 100000, "credit_limit": None,
    },
    {
        "account_index": 1, "card_type": "Credit card", "card_number": "7730", "holder_name": "M. Karthik",
        "status": "active", "online_enabled": 1, "international_enabled": 0, "contactless_enabled": 1,
        "daily_atm_limit": 0, "daily_pos_limit": 0, "credit_limit": 250000,
    },
]

PAYEES = [
    {"name": "Priya Sharma", "upi_id": "priya.s@nimbusbank"},
]
