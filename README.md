# Nimbus Banking App — backend

A small Flask + SQLite REST API that backs the Nimbus frontend mockup (the
`nimbus-banking-app` zip you downloaded earlier). This is a demo/portfolio
project, not a production banking system — there's no real authentication,
no encryption at rest, and no regulatory compliance here.

## Run it locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The API starts on `http://localhost:5000` and creates `nimbus.db` (SQLite)
next to `app.py` on first run, seeded with the same sample accounts, cards
and transactions the frontend mockup shows.

To wipe and reseed the database, delete `nimbus.db` and restart the app,
or run:

```python
from db import init_db
init_db(reset=True)
```

## API reference

| Method | Path                      | Description                                  |
|--------|---------------------------|-----------------------------------------------|
| GET    | `/api/health`             | Liveness check                                |
| GET    | `/api/profile`            | The demo user's name and initials             |
| GET    | `/api/accounts`           | All accounts + total balance                  |
| GET    | `/api/accounts/<id>`      | One account                                   |
| GET    | `/api/transactions`       | Transactions, newest first. Query params: `account_id`, `category`, `limit` |
| GET    | `/api/cards`              | All cards with controls and limits            |
| PATCH  | `/api/cards/<id>`         | Update a card's `status` and/or `controls`    |
| GET    | `/api/payees`             | Saved payees                                  |
| POST   | `/api/transfer`           | Debit an account and record a transfer        |

### POST /api/transfer

```json
{
  "fromAccountId": 1,
  "payeeName": "Priya Sharma",
  "amount": 500,
  "note": "Rent share"
}
```

Returns `201` with the new transaction and the account's new balance, or an
error (`400` for a bad request, `404` for an unknown account, `422` for
insufficient funds).

### PATCH /api/cards/\<id\>

```json
{ "status": "active", "controls": { "online": true, "international": false, "contactless": true } }
```

Any subset of these fields may be sent; omitted fields keep their current
value.

## Connecting the frontend

The `index.html` in the frontend zip is already wired to call this API at
`http://localhost:5000`. If you host the backend somewhere else, change the
`API_BASE` constant near the top of its `<script>` block to match, and make
sure the frontend's origin is allowed — this demo sends a permissive
`Access-Control-Allow-Origin: *` header, which is fine for a demo but should
be tightened to a specific origin before this goes anywhere real.

## Deploying for free

Any host that runs a small Python web service works:

- **Render** (render.com) — free web service tier, auto-deploys from a
  GitHub repo. Add a `Procfile` with `web: python app.py` or use their
  Python runtime's start-command field.
- **PythonAnywhere** — free tier built for exactly this kind of small
  Flask app.
- **Railway** / **Fly.io** — free/trial tiers, deploy via CLI or GitHub.

SQLite is a single file, so it's fine for a demo, but most free hosts reset
the filesystem on redeploy — don't rely on it for data you want to keep.
For anything beyond a demo, move to a hosted database (e.g. a free Postgres
instance on Render, Supabase, or Neon).

## Notes on scope

This backend deliberately keeps a few things simple since it's a demo:

- Single hardcoded demo user, no login/auth/session handling.
- No password hashing, tokens, or rate limiting.
- CORS is wide open (`*`).
- No input sanitization beyond basic type/sign checks on transfer amounts.

Treat it as a starting point for learning or prototyping, not as something
to put real account data behind.
