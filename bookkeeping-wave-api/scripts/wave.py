#!/usr/bin/env python3
"""Wave Accounting GraphQL client. Standard library only.

Auth:  WAVE_ACCESS_TOKEN   (required)
       WAVE_BUSINESS_ID    (required for everything except `businesses` / `whoami`)

    python wave.py whoami
    python wave.py businesses
    python wave.py accounts
    python wave.py customers
    python wave.py invoices --status UNPAID
    python wave.py transactions --since 2026-07-01 --until 2026-07-31
    python wave.py introspect --type Business
    python wave.py query -f query.graphql --var businessId=abc123
    python wave.py create-customer --name "Acme Corp" --confirm

Reads are safe. Mutations print their payload and refuse to run without --confirm.

Wave's public schema is narrower than the web app and has changed across versions. When a
query fails on an unknown field, run `introspect` and build from what is actually there
rather than guessing.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

ENDPOINT = "https://gql.waveapps.com/graphql/public"
MAX_RETRIES = 4


class WaveError(RuntimeError):
    pass


def token() -> str:
    t = os.environ.get("WAVE_ACCESS_TOKEN")
    if not t:
        raise WaveError(
            "WAVE_ACCESS_TOKEN is not set in this shell.\n"
            "  PowerShell: $env:WAVE_ACCESS_TOKEN = '...'\n"
            "  bash:       export WAVE_ACCESS_TOKEN=...\n"
            "Get a token at my.waveapps.com -> Manage Applications -> Create token."
        )
    return t


def business_id(explicit: str | None = None) -> str:
    b = explicit or os.environ.get("WAVE_BUSINESS_ID")
    if not b:
        raise WaveError(
            "WAVE_BUSINESS_ID is not set. Run `wave.py businesses` to find it, "
            "then export it or pass --business-id."
        )
    return b


def gql(query: str, variables: dict | None = None) -> dict:
    """POST a GraphQL document. Retries on 429 and 5xx with backoff."""
    payload = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=payload,
        headers={
            "Authorization": f"Bearer {token()}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    last = None
    for attempt in range(MAX_RETRIES):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:500]
            if e.code == 401:
                raise WaveError(
                    "401 unauthenticated. The token is missing, malformed, or revoked.\n"
                    "Check it is set in THIS shell, and that it has not been revoked in "
                    "Manage Applications."
                ) from e
            if e.code in (429, 500, 502, 503, 504) and attempt < MAX_RETRIES - 1:
                wait = 2 ** attempt
                print(f"  HTTP {e.code}; retrying in {wait}s", file=sys.stderr)
                time.sleep(wait)
                last = e
                continue
            raise WaveError(f"HTTP {e.code}: {detail}") from e
        except urllib.error.URLError as e:
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 ** attempt)
                last = e
                continue
            raise WaveError(f"network error: {e.reason}") from e
    else:
        raise WaveError(f"gave up after {MAX_RETRIES} attempts: {last}")

    # GraphQL reports failures inside a 200 response. Never treat 200 as success.
    if body.get("errors"):
        msgs = "\n".join(f"  - {e.get('message', e)}" for e in body["errors"])
        raise WaveError(f"GraphQL errors:\n{msgs}")
    if "data" not in body:
        raise WaveError(f"unexpected response: {json.dumps(body)[:500]}")
    return body["data"]


def paged(query: str, variables: dict, path: list[str], max_pages: int) -> list[dict]:
    """Walk a Wave connection, returning flattened nodes.

    `path` is the key sequence from `data` down to the connection object,
    e.g. ["business", "invoices"].
    """
    nodes: list[dict] = []
    page = 1
    while page <= max_pages:
        data = gql(query, {**variables, "page": page})
        conn = data
        for key in path:
            if conn is None:
                break
            conn = conn.get(key)
        if not conn:
            break
        nodes.extend(e["node"] for e in conn.get("edges", []) if e.get("node"))
        info = conn.get("pageInfo") or {}
        total = info.get("totalPages")
        if total is None or page >= total:
            break
        page += 1
    return nodes


# ---------------------------------------------------------------- queries

Q_WHOAMI = """
query { user { id firstName lastName defaultEmail } }
"""

Q_BUSINESSES = """
query($page: Int!) {
  businesses(page: $page, pageSize: 20) {
    pageInfo { currentPage totalPages totalCount }
    edges { node { id name isPersonal isArchived
      currency { code } } }
  }
}
"""

Q_ACCOUNTS = """
query($businessId: ID!, $page: Int!) {
  business(id: $businessId) {
    accounts(page: $page, pageSize: 100) {
      pageInfo { currentPage totalPages totalCount }
      edges { node { id name description isArchived
        type { name value }
        subtype { name value } } }
    }
  }
}
"""

Q_CUSTOMERS = """
query($businessId: ID!, $page: Int!) {
  business(id: $businessId) {
    customers(page: $page, pageSize: 50) {
      pageInfo { currentPage totalPages totalCount }
      edges { node { id name firstName lastName email
        address { city province { code } postalCode } } }
    }
  }
}
"""

Q_INVOICES = """
query($businessId: ID!, $page: Int!) {
  business(id: $businessId) {
    invoices(page: $page, pageSize: 50) {
      pageInfo { currentPage totalPages totalCount }
      edges { node { id invoiceNumber status invoiceDate dueDate
        customer { id name }
        total { value }
        amountDue { value }
        amountPaid { value }
        currency { code } } }
    }
  }
}
"""

Q_TRANSACTIONS = """
query($businessId: ID!, $page: Int!) {
  business(id: $businessId) {
    moneyTransactions(page: $page, pageSize: 100) {
      pageInfo { currentPage totalPages totalCount }
      edges { node { id date description
        account { id name }
        amount { value } } }
    }
  }
}
"""

Q_INTROSPECT = """
query($name: String!) {
  __type(name: $name) {
    name kind description
    fields { name description
      type { name kind ofType { name kind ofType { name kind } } } }
  }
}
"""

M_CREATE_CUSTOMER = """
mutation($input: CustomerCreateInput!) {
  customerCreate(input: $input) {
    didSucceed
    inputErrors { code message path }
    customer { id name email }
  }
}
"""


def type_name(t: dict | None) -> str:
    """Flatten a nested GraphQL type ref into a readable name."""
    while t:
        if t.get("name"):
            return t["name"] + ("!" if t.get("kind") == "NON_NULL" else "")
        t = t.get("ofType")
    return "?"


def money(node: dict, key: str) -> str:
    v = (node.get(key) or {}).get("value")
    return f"{v:>12}" if v is not None else " " * 12


# ---------------------------------------------------------------- commands

def cmd_whoami(a):
    u = gql(Q_WHOAMI)["user"]
    if a.json:
        print(json.dumps(u, indent=2)); return
    print(f"Authenticated as {u.get('firstName','')} {u.get('lastName','')}".rstrip())
    print(f"Email: {u.get('defaultEmail')}")


def cmd_businesses(a):
    rows = paged(Q_BUSINESSES, {}, ["businesses"], a.max_pages)
    if a.json:
        print(json.dumps(rows, indent=2)); return
    if not rows:
        print("No businesses. The token may belong to a different Wave account."); return
    print(f"{len(rows)} business(es):\n")
    for b in rows:
        tags = [t for t, on in (("personal", b.get("isPersonal")), ("archived", b.get("isArchived"))) if on]
        suffix = f"  [{', '.join(tags)}]" if tags else ""
        print(f"  {b['name']}{suffix}")
        print(f"    id: {b['id']}")
    print("\nSet the one you want:  WAVE_BUSINESS_ID=<id>")


def cmd_accounts(a):
    rows = paged(Q_ACCOUNTS, {"businessId": business_id(a.business_id)}, ["business", "accounts"], a.max_pages)
    rows = [r for r in rows if a.include_archived or not r.get("isArchived")]
    if a.json:
        print(json.dumps(rows, indent=2)); return
    by_type: dict[str, list[dict]] = {}
    for r in rows:
        by_type.setdefault((r.get("type") or {}).get("name", "Other"), []).append(r)
    for group in sorted(by_type):
        print(f"\n{group}")
        for r in sorted(by_type[group], key=lambda x: x["name"]):
            sub = (r.get("subtype") or {}).get("name", "")
            print(f"  {r['name']:<40} {sub:<28} {r['id']}")
    print(f"\n{len(rows)} account(s).")


def cmd_customers(a):
    rows = paged(Q_CUSTOMERS, {"businessId": business_id(a.business_id)}, ["business", "customers"], a.max_pages)
    if a.json:
        print(json.dumps(rows, indent=2)); return
    for r in sorted(rows, key=lambda x: (x.get("name") or "").lower()):
        print(f"  {r.get('name',''):<40} {r.get('email') or '':<32} {r['id']}")
    print(f"\n{len(rows)} customer(s).")


def cmd_invoices(a):
    rows = paged(Q_INVOICES, {"businessId": business_id(a.business_id)}, ["business", "invoices"], a.max_pages)
    if a.status:
        want = a.status.upper()
        rows = [r for r in rows if (r.get("status") or "").upper() == want]
    if a.since:
        rows = [r for r in rows if (r.get("invoiceDate") or "") >= a.since]
    if a.until:
        rows = [r for r in rows if (r.get("invoiceDate") or "") <= a.until]
    if a.json:
        print(json.dumps(rows, indent=2)); return
    rows.sort(key=lambda x: x.get("invoiceDate") or "")
    print(f"{'DATE':<12} {'NUMBER':<10} {'STATUS':<12} {'CUSTOMER':<28} {'TOTAL':>12} {'DUE':>12}")
    print("-" * 90)
    for r in rows:
        cust = ((r.get("customer") or {}).get("name") or "")[:28]
        print(f"{r.get('invoiceDate') or '':<12} {str(r.get('invoiceNumber') or ''):<10} "
              f"{(r.get('status') or ''):<12} {cust:<28}{money(r,'total')}{money(r,'amountDue')}")
    outstanding = sum(float((r.get("amountDue") or {}).get("value") or 0) for r in rows)
    print(f"\n{len(rows)} invoice(s). Outstanding: {outstanding:,.2f}")


def cmd_transactions(a):
    rows = paged(Q_TRANSACTIONS, {"businessId": business_id(a.business_id)},
                 ["business", "moneyTransactions"], a.max_pages)
    if a.since:
        rows = [r for r in rows if (r.get("date") or "") >= a.since]
    if a.until:
        rows = [r for r in rows if (r.get("date") or "") <= a.until]
    if a.json:
        print(json.dumps(rows, indent=2)); return
    for r in sorted(rows, key=lambda x: x.get("date") or ""):
        acct = ((r.get("account") or {}).get("name") or "")[:30]
        print(f"{r.get('date',''):<12} {(r.get('description') or '')[:44]:<44} {acct:<30}{money(r,'amount')}")
    print(f"\n{len(rows)} transaction(s).")


def cmd_introspect(a):
    t = gql(Q_INTROSPECT, {"name": a.type})["__type"]
    if not t:
        print(f"No type named {a.type!r}. Try Business, Invoice, Customer, Account, User.")
        return
    if a.json:
        print(json.dumps(t, indent=2)); return
    print(f"{t['kind']} {t['name']}")
    if t.get("description"):
        print(f"  {t['description']}")
    print()
    for f in t.get("fields") or []:
        print(f"  {f['name']:<32} {type_name(f.get('type'))}")


def cmd_query(a):
    text = open(a.file, encoding="utf-8").read() if a.file else a.text
    if not text:
        raise WaveError("provide -f FILE or -t 'query { ... }'")
    variables = {}
    for pair in a.var or []:
        k, _, v = pair.partition("=")
        variables[k] = v
    if "businessId" in text and "businessId" not in variables:
        variables["businessId"] = business_id(a.business_id)
    print(json.dumps(gql(text, variables), indent=2))


def cmd_create_customer(a):
    payload = {"businessId": business_id(a.business_id), "name": a.name}
    if a.email:
        payload["email"] = a.email
    if not a.confirm:
        print("DRY RUN - nothing sent to Wave.\n")
        print("Would run customerCreate with:")
        print(json.dumps(payload, indent=2))
        print("\nCheck `wave.py customers` for an existing match first.")
        print("Re-run with --confirm to create.")
        return
    res = gql(M_CREATE_CUSTOMER, {"input": payload})["customerCreate"]
    if not res.get("didSucceed"):
        errs = res.get("inputErrors") or []
        detail = "\n".join(f"  - {e.get('path')}: {e.get('message')}" for e in errs) or "  (no detail)"
        raise WaveError(f"customerCreate failed:\n{detail}")
    c = res["customer"]
    print(f"Created customer {c['name']} ({c['id']})")


# ---------------------------------------------------------------- cli

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--business-id", help="override WAVE_BUSINESS_ID")
    p.add_argument("--json", action="store_true", help="raw JSON output")
    p.add_argument("--max-pages", type=int, default=10, help="pagination cap (default 10)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("whoami", help="verify the token").set_defaults(fn=cmd_whoami)
    sub.add_parser("businesses", help="list businesses and their IDs").set_defaults(fn=cmd_businesses)

    sp = sub.add_parser("accounts", help="chart of accounts")
    sp.add_argument("--include-archived", action="store_true")
    sp.set_defaults(fn=cmd_accounts)

    sub.add_parser("customers", help="list customers").set_defaults(fn=cmd_customers)

    sp = sub.add_parser("invoices", help="list invoices")
    sp.add_argument("--status", help="DRAFT, SENT, PAID, UNPAID, OVERDUE ...")
    sp.add_argument("--since", help="YYYY-MM-DD")
    sp.add_argument("--until", help="YYYY-MM-DD")
    sp.set_defaults(fn=cmd_invoices)

    sp = sub.add_parser("transactions", help="list money transactions")
    sp.add_argument("--since", help="YYYY-MM-DD")
    sp.add_argument("--until", help="YYYY-MM-DD")
    sp.set_defaults(fn=cmd_transactions)

    sp = sub.add_parser("introspect", help="show a type's real fields")
    sp.add_argument("--type", default="Business")
    sp.set_defaults(fn=cmd_introspect)

    sp = sub.add_parser("query", help="run an arbitrary document")
    sp.add_argument("-f", "--file")
    sp.add_argument("-t", "--text")
    sp.add_argument("--var", action="append", help="name=value (repeatable)")
    sp.set_defaults(fn=cmd_query)

    sp = sub.add_parser("create-customer", help="create a customer (needs --confirm)")
    sp.add_argument("--name", required=True)
    sp.add_argument("--email")
    sp.add_argument("--confirm", action="store_true", help="actually send it")
    sp.set_defaults(fn=cmd_create_customer)

    args = p.parse_args()
    try:
        args.fn(args)
    except WaveError as e:
        print(f"\nError: {e}", file=sys.stderr)
        if "Cannot query field" in str(e) or "Unknown field" in str(e):
            print(
                "\nThis field is not in Wave's public schema (or was renamed). Do not guess\n"
                "variations - run `wave.py introspect --type Business` and build the query\n"
                "from the fields that actually exist.",
                file=sys.stderr,
            )
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
