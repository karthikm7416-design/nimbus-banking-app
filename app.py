"""Nimbus Banking App — demo backend.

A small Flask + SQLite REST API that backs the Nimbus frontend
mockup. This is a teaching / portfolio demo, not a production
banking system: there's no real authentication, encryption at
rest, or regulatory compliance here. Don't put real account data
or real money movement behind this code.

Run locally:
    pip install -r requirements.txt
    python app.py
The API listens on http://localhost:5000 by default.
"""

import os
from datetime import datetime, timezone

from flask import Flask, g, jsonify, request

from db import get_connection, init_db

app = Flask(__name__)

# The demo has exactly one user/account-holder, so every request
# acts on that user. A real app would derive this from an auth token.
DEMO_USER_ID = 1


# ---------------------------------------------------------------- helpers

def db():
    if "db_conn" not in g:
        g.db_conn = get_connection()
    return g.db_conn


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


@app.after_request
def add_cors_headers(resp):
    # Minimal CORS so the static frontend (served from a different
    # origin/port, or opened as a local file) can call this API
    # without adding a dependency like flask-cors.
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


@app.route("/api/<path:_any>", methods=["OPTIONS"])
def cors_preflight(_any):
    return ("", 204)


def account_row_to_dict(row):
    return {
        "id": row["id"],
        "type": row["account_type"],
        "number": row["account_number"],
        "balance": row["balance"],
        "note": row["note"],
    }


def transaction_row_to_dict(row):
    return {
        "id": row["id"],
        "accountId": row["account_id"],
        "name": row["name"],
        "meta": row["meta"],
        "amount": row["amount"],
        "category": row["category"],
        "createdAt": row["created_at"],
    }


def card_row_to_dict(row):
    return {
        "id": row["id"],
        "accountId": row["account_id"],
        "type": row["card_type"],
        "number": row["card_number"],
        "holder": row["holder_name"],
        "status": row["status"],
        "controls": {
            "online": bool(row["online_enabled"]),
            "international": bool(row["international_enabled"]),
            "contactless": bool(row["contactless_enabled"]),
        },
        "limits": {
            "dailyAtm": row["daily_atm_limit"],
            "dailyPos": row["daily_pos_limit"],
            "credit": row["credit_limit"],
        },
    }


# ---------------------------------------------------------------- routes

@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/profile")
def get_profile():
    row = db().execute("SELECT * FROM users WHERE id = ?", (DEMO_USER_ID,)).fetchone()
    if row is None:
        return jsonify({"error": "not found"}), 404
    return jsonify({"id": row["id"], "fullName": row["full_name"], "initials": row["initials"]})


@app.get("/api/accounts")
def list_accounts():
    rows = db().execute(
        "SELECT * FROM accounts WHERE user_id = ? ORDER BY id", (DEMO_USER_ID,)
    ).fetchall()
    accounts = [account_row_to_dict(r) for r in rows]
    total_balance = sum(a["balance"] for a in accounts)
    return jsonify({"accounts": accounts, "totalBalance": total_balance})


@app.get("/api/accounts/<int:account_id>")
def get_account(account_id):
    row = db().execute(
        "SELECT * FROM accounts WHERE id = ? AND user_id = ?", (account_id, DEMO_USER_ID)
    ).fetchone()
    if row is None:
        return jsonify({"error": "account not found"}), 404
    return jsonify(account_row_to_dict(row))


@app.get("/api/transactions")
def list_transactions():
    """Query params: account_id, category, limit (defaults to 50)."""
    conn = db()
    account_id = request.args.get("account_id", type=int)
    category = request.args.get("category")
    limit = request.args.get("limit", default=50, type=int)

    sql = (
        "SELECT t.* FROM transactions t "
        "JOIN accounts a ON a.id = t.account_id "
        "WHERE a.user_id = ?"
    )
    params = [DEMO_USER_ID]

    if account_id is not None:
        sql += " AND t.account_id = ?"
        params.append(account_id)
    if category:
        sql += " AND t.category = ?"
        params.append(category)

    sql += " ORDER BY t.created_at DESC, t.id DESC LIMIT ?"
    params.append(limit)

    rows = conn.execute(sql, params).fetchall()
    return jsonify({"transactions": [transaction_row_to_dict(r) for r in rows]})


@app.get("/api/cards")
def list_cards():
    rows = db().execute(
        "SELECT c.* FROM cards c "
        "JOIN accounts a ON a.id = c.account_id "
        "WHERE a.user_id = ? ORDER BY c.id",
        (DEMO_USER_ID,),
    ).fetchall()
    return jsonify({"cards": [card_row_to_dict(r) for r in rows]})


@app.patch("/api/cards/<int:card_id>")
def update_card(card_id):
    """Body may include any of: status, controls.{online,international,contactless}."""
    conn = db()
    row = conn.execute(
        "SELECT c.* FROM cards c JOIN accounts a ON a.id = c.account_id "
        "WHERE c.id = ? AND a.user_id = ?",
        (card_id, DEMO_USER_ID),
    ).fetchone()
    if row is None:
        return jsonify({"error": "card not found"}), 404

    body = request.get_json(silent=True) or {}
    status = body.get("status", row["status"])
    if status not in ("active", "frozen"):
        return jsonify({"error": "status must be 'active' or 'frozen'"}), 400

    controls = body.get("controls", {})
    online = int(controls.get("online", bool(row["online_enabled"])))
    international = int(controls.get("international", bool(row["international_enabled"])))
    contactless = int(controls.get("contactless", bool(row["contactless_enabled"])))

    conn.execute(
        "UPDATE cards SET status = ?, online_enabled = ?, international_enabled = ?, "
        "contactless_enabled = ? WHERE id = ?",
        (status, online, international, contactless, card_id),
    )
    conn.commit()

    updated = conn.execute("SELECT * FROM cards WHERE id = ?", (card_id,)).fetchone()
    return jsonify(card_row_to_dict(updated))


@app.get("/api/payees")
def list_payees():
    rows = db().execute("SELECT * FROM payees ORDER BY name").fetchall()
    return jsonify({"payees": [{"id": r["id"], "name": r["name"], "upiId": r["upi_id"]} for r in rows]})


@app.post("/api/transfer")
def create_transfer():
    """Body: { fromAccountId, payeeName, upiId?, amount, note? }

    Debits the source account, credits nothing back (this demo has
    no receiving account on our side), and records a transaction
    row so it shows up in the statement and home screen feed.
    """
    conn = db()
    body = request.get_json(silent=True) or {}

    from_account_id = body.get("fromAccountId")
    payee_name = (body.get("payeeName") or "").strip()
    amount = body.get("amount")
    note = (body.get("note") or "").strip()

    if not from_account_id or not payee_name or amount is None:
        return jsonify({"error": "fromAccountId, payeeName and amount are required"}), 400
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return jsonify({"error": "amount must be a number"}), 400
    if amount <= 0:
        return jsonify({"error": "amount must be greater than zero"}), 400

    account = conn.execute(
        "SELECT * FROM accounts WHERE id = ? AND user_id = ?",
        (from_account_id, DEMO_USER_ID),
    ).fetchone()
    if account is None:
        return jsonify({"error": "source account not found"}), 404
    if account["balance"] < amount:
        return jsonify({"error": "insufficient funds"}), 422

    new_balance = account["balance"] - amount
    conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_balance, from_account_id))

    meta = f"{datetime.now(timezone.utc).strftime('%b %-d, %-I:%M %p')} UTC · UPI"
    display_name = f"Transfer to {payee_name}"
    cur = conn.execute(
        "INSERT INTO transactions (account_id, name, meta, amount, category) VALUES (?, ?, ?, ?, ?)",
        (from_account_id, display_name, meta, -amount, "transfer"),
    )
    conn.commit()

    txn = conn.execute("SELECT * FROM transactions WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify({
        "transaction": transaction_row_to_dict(txn),
        "newBalance": new_balance,
    }), 201


# ---------------------------------------------------------------- entrypoint

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
