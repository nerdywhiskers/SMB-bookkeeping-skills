---
name: bookkeeping-wave-api
description: Connect to and operate Wave Accounting through its GraphQL API — walk a first-time user through creating an application and access token, discover the business ID, then list customers, invoices, accounts and transactions, and create customers or invoices with approval. Use when the user mentions Wave, wants an agent connected to their accounting software, needs to pull data out of or push invoices into Wave, or is troubleshooting a Wave API error.
---

# Wave API

Wave's public API is GraphQL at `https://gql.waveapps.com/graphql/public`, authenticated with a
bearer token. This skill covers getting a token, finding the business ID, and operating safely.

Load `bookkeeping-core` first. Ledger writes require owner approval, every time.

## First-time setup

Walk the user through this; the agent cannot do it for them. Full step-by-step with
troubleshooting: `references/first-time-setup.md`.

1. **Create an application.** Sign in at `my.waveapps.com` → profile menu →
   **Manage Applications** → **Create New Application**. Name and description are free text;
   for a personal agent, `https://localhost` and `https://localhost/callback` are fine as the
   website and redirect URLs since no OAuth redirect flow is used.
2. **Create a token.** Open the application → **Create token**. It appears once. Copy it
   immediately into a password manager.
3. **Store it as an environment variable**, never in a file inside the books folder:
   `WAVE_ACCESS_TOKEN`. See `bookkeeping-setup/references/dependencies.md`.
4. **Find the business ID:** `python scripts/wave.py businesses`. Store as
   `WAVE_BUSINESS_ID`.
5. **Record in the profile** — only the variable *names*, never the values:
   ```yaml
   systems:
     ledger:
       tool: wave
       api:
         enabled: true
         token_env: WAVE_ACCESS_TOKEN
         business_id_env: WAVE_BUSINESS_ID
   ```
6. **Verify:** `python scripts/wave.py whoami` then `python scripts/wave.py accounts`.

A full-access token stays valid until revoked. If it's ever exposed, revoke it in Manage
Applications and issue a new one — immediately, not later.

## The client

`scripts/wave.py` — standard library only, no dependencies.

```bash
python scripts/wave.py whoami                      # verify auth
python scripts/wave.py businesses                  # find the business ID
python scripts/wave.py accounts                    # chart of accounts
python scripts/wave.py customers
python scripts/wave.py invoices --status UNPAID
python scripts/wave.py invoices --since 2026-07-01 --until 2026-07-31
python scripts/wave.py transactions --since 2026-07-01 --until 2026-07-31
python scripts/wave.py introspect --type Business  # see what the API actually offers
python scripts/wave.py query -f my_query.graphql --var businessId=...
```

All commands take `--json` for machine-readable output.

Mutations are gated: they refuse to run without `--confirm`, and print the exact payload first.

```bash
python scripts/wave.py create-customer --name "Acme Corp" --email ap@acme.com   # prints, doesn't send
python scripts/wave.py create-customer --name "Acme Corp" --email ap@acme.com --confirm
```

## Working method

**Read first, always.** Before any create or update, resolve the configured business ID with
`business(id: $id) { name }`, verify the destination account or record, and show the user what
is already there. Before a catch-up import or retry after an ambiguous response, check actual
Wave records (or the UI/export if needed). Absence from a local deduplication file does not
establish absence from Wave. See [Actual-to-Wave preflight](scripts/actual-wave-preflight.md)
for separate source-only, dry-run, and approved posting steps.

**Introspect rather than assume.** Wave's public API surface is narrower than the web app, and
has changed over time. Some things available in the UI — certain report and transaction reads —
may not be exposed, or may be shaped differently than expected. If a query fails on an unknown
field, do not guess variations. Run:

```bash
python scripts/wave.py introspect --type Business
python scripts/wave.py introspect --type Invoice
```

and build the query from what's actually there. This is faster than guessing and it's the only
way to be certain.

**Pagination.** List queries are paginated. `wave.py` follows pages automatically up to
`--max-pages` (default 10). For a full year of data, raise it and expect several requests.

**Rate limits.** Wave throttles by requests per minute and per day. Normal bookkeeping work uses
a handful of requests, so this rarely matters — but a naive full-history pull can hit it.
`wave.py` backs off and retries on HTTP 429. If limits become an issue, cache reads to a local
file rather than re-querying.

**No sandbox.** Wave has no test mode. To practice mutations, create a second dummy business in
the same Wave account and point `WAVE_BUSINESS_ID` at it. Do this before the first write against
real books.

Query patterns and copy-paste GraphQL: `references/graphql-cookbook.md`.

## What to use the API for

Good fits:
- Pulling the customer, invoice, and account lists into a monthly review
- Checking outstanding receivables and aging
- Creating invoices from a project brief, after the owner approves the amounts
- Exporting data for the accountant handoff

Poor fits — use the web app:
- Bank reconciliation (the reconcile UI is interactive by design)
- Bulk categorization of imported transactions
- Receipt attachment
- Report generation with the exact formatting an accountant expects

Don't build a workflow that depends on the API for something the UI does better. The API is for
reading data into the agent's context and for creating well-specified records.

## Errors

GraphQL returns HTTP 200 with an `errors` array — a successful HTTP status does not mean the
operation worked. `wave.py` surfaces these; never treat a 200 as success without checking the
body.

| Symptom | Cause |
|---|---|
| 401 / `unauthenticated` | Token missing, malformed, or revoked. Check the env var is loaded in *this* shell. |
| `Cannot query field X on type Y` | The field doesn't exist in the public schema. Introspect. |
| Empty `businesses` list | Token belongs to a different Wave account than expected |
| `id` rejected on a mutation | Wave IDs are opaque base64-ish strings — use them verbatim, never construct them |
| HTTP 429 | Rate limited. The client backs off; reduce page size or cache. |

More in `references/first-time-setup.md`.

## Other ledgers

The same structure applies to QuickBooks and Xero: OAuth2 rather than a static token, REST
rather than GraphQL, but identical discipline — read first, approve writes, never assume a
field exists, no sandbox shortcuts on real books. If the profile names a different ledger, use
its official SDK and keep the safety rules from `bookkeeping-core`.
