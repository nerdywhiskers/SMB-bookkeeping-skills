# Wave GraphQL Cookbook

Endpoint: `https://gql.waveapps.com/graphql/public`
Header: `Authorization: Bearer <token>`

Run any of these with `python scripts/wave.py query -f file.graphql --var businessId=...`.

**Verify before trusting.** Wave's public schema is narrower than the web app and has changed
across versions. If a query below fails on an unknown field, introspect and rebuild rather than
guessing variants — guessing burns rate limit and time.

```bash
python scripts/wave.py introspect --type Business
python scripts/wave.py introspect --type Invoice
python scripts/wave.py introspect --type Customer
python scripts/wave.py introspect --type Account
```

## Conventions

- **Connections** — list fields return `{ pageInfo { currentPage totalPages totalCount }, edges { node { … } } }`.
  Always request `pageInfo` or you can't tell whether you have everything.
- **Pagination** — `page` is 1-based; `pageSize` is capped (100 is safe).
- **Money** — `{ value }` is a decimal string. Parse as `Decimal`, never `float`, for anything
  that gets summed or compared.
- **Dates** — `YYYY-MM-DD`.
- **IDs** — opaque strings. Copy verbatim; never construct or decode one.
- **Errors** — arrive inside an HTTP 200 body under `errors`. A 200 is not success.

## Identity and businesses

```graphql
query {
  user {
    id firstName lastName defaultEmail
    businesses(page: 1, pageSize: 20) {
      pageInfo { totalCount }
      edges { node { id name isPersonal isArchived currency { code } } }
    }
  }
}
```

## Chart of accounts

```graphql
query($businessId: ID!) {
  business(id: $businessId) {
    accounts(page: 1, pageSize: 100) {
      pageInfo { currentPage totalPages totalCount }
      edges { node {
        id name description isArchived
        type { name value }
        subtype { name value }
      } }
    }
  }
}
```

Filter to a subset with the `types` / `subtypes` arguments if the schema exposes them —
introspect `Business.accounts` to see the available arguments.

## Customers

```graphql
query($businessId: ID!, $page: Int!) {
  business(id: $businessId) {
    customers(page: $page, pageSize: 50) {
      pageInfo { currentPage totalPages totalCount }
      edges { node {
        id name firstName lastName email phone
        address { addressLine1 city province { code } postalCode country { code } }
      } }
    }
  }
}
```

## Invoices

```graphql
query($businessId: ID!, $page: Int!) {
  business(id: $businessId) {
    invoices(page: $page, pageSize: 50) {
      pageInfo { currentPage totalPages totalCount }
      edges { node {
        id invoiceNumber status invoiceDate dueDate
        customer { id name email }
        total { value }
        amountDue { value }
        amountPaid { value }
        currency { code }
        items { description quantity unitPrice { value } total { value } }
      } }
    }
  }
}
```

Outstanding receivables: pull all invoices, keep those with `amountDue.value > 0`, and bucket by
`dueDate` against today for an aging report. Doing the aging locally is more reliable than
hoping for a server-side filter.

## Money transactions

```graphql
query($businessId: ID!, $page: Int!) {
  business(id: $businessId) {
    moneyTransactions(page: $page, pageSize: 100) {
      pageInfo { currentPage totalPages totalCount }
      edges { node {
        id date description
        account { id name }
        amount { value }
      } }
    }
  }
}
```

Transaction reads are the part of the API most likely to differ from what's expected —
introspect `Business` for the actual field name and its arguments before relying on this. If
transaction read isn't exposed the way you need, export CSV from the Wave UI instead of forcing
it.

## Products and services

```graphql
query($businessId: ID!) {
  business(id: $businessId) {
    products(page: 1, pageSize: 50) {
      edges { node { id name description unitPrice { value } isArchived } }
    }
  }
}
```

## Mutations

Every mutation follows the same shape: an `input` object, and a result carrying `didSucceed`
plus `inputErrors`. **Check `didSucceed`** — a mutation can fail cleanly inside a 200 response
with no `errors` array at all.

Every mutation below requires explicit owner approval. Read first to avoid duplicates.

### Create a customer

```graphql
mutation($input: CustomerCreateInput!) {
  customerCreate(input: $input) {
    didSucceed
    inputErrors { code message path }
    customer { id name email }
  }
}
```

```json
{ "input": { "businessId": "<id>", "name": "Acme Corp", "email": "ap@acme.com" } }
```

### Create an invoice

```graphql
mutation($input: InvoiceCreateInput!) {
  invoiceCreate(input: $input) {
    didSucceed
    inputErrors { code message path }
    invoice { id invoiceNumber status total { value } viewUrl }
  }
}
```

```json
{
  "input": {
    "businessId": "<id>",
    "customerId": "<customer-id>",
    "items": [
      { "productId": "<product-id>", "quantity": 1, "unitPrice": "2500.00",
        "description": "Prototype sprint, phase 1, per SOW 2026-06-14" }
    ],
    "invoiceDate": "2026-08-01",
    "dueDate": "2026-08-15",
    "memo": "50% deposit. Balance due on delivery."
  }
}
```

Introspect `InvoiceCreateInput` before building this — required fields, and whether line items
need a `productId` or accept a bare description, are the details that vary and the ones that
waste the most time when assumed.

Creating an invoice does not send it. Sending is a separate mutation and a separate approval —
see `bookkeeping-email` for the approval discipline around anything that reaches a client.

## Local aging report

Wave won't hand you an aging bucket. Compute it:

```python
from collections import defaultdict
from datetime import date
from decimal import Decimal

def aging(invoices, today=None):
    today = today or date.today()
    buckets = defaultdict(Decimal)
    for inv in invoices:
        due_raw = (inv.get("amountDue") or {}).get("value") or "0"
        due = Decimal(str(due_raw))
        if due <= 0:
            continue
        d = date.fromisoformat(inv["dueDate"])
        days = (today - d).days
        key = ("current" if days <= 0 else "1-30" if days <= 30
               else "31-60" if days <= 60 else "61-90" if days <= 90 else "90+")
        buckets[key] += due
    return dict(buckets)
```

`Decimal`, not `float` — float arithmetic on money produces cent-level errors that make
reconciliation impossible to trust.
