# File Naming Rules

Date first, always, in `YYYY-MM-DD` (or `YYYY-MM` for whole-period documents). Chronological
order becomes alphabetical order, and no filename is ambiguous a year later.

Use ` - ` (space hyphen space) between fields. Avoid `/ \ : * ? " < > |` — they break on
Windows. Amounts use a period decimal and no currency symbol.

## Receipts

```
YYYY-MM-DD Vendor - Amount - Purpose.pdf
```

```
2026-07-14 OpenAI - 42.00 - API testing for client prototype.pdf
2026-07-19 Adobe - 59.99 - Creative Cloud subscription.pdf
2026-08-03 Namecheap - 18.17 - domain renewal.pdf
```

Purpose is the field that saves you. "Software" is useless in March; "API testing for the Acme
prototype" is substantiation.

## Bank, card, and processor statements

```
YYYY-MM Institution AccountLast4 Statement.pdf
```

```
2026-07 Mercury Checking 1234 Statement.pdf
2026-07 Chase Business Card 9876 Statement.pdf
2026-07 Stripe Payouts Report.pdf
```

Never put a full account number in a filename.

## Invoices issued

```
YYYY-MM-DD Client - Invoice #### - Description.pdf
```

```
2026-08-01 Acme Corp - Invoice 0003 - Prototype sprint deposit.pdf
```

Invoice numbers are sequential, zero-padded, and never reused — including for voided invoices.

## Bills received from vendors

```
YYYY-MM-DD Vendor - Bill Reference - Description.pdf
```

## Contracts and SOWs

```
YYYY-MM-DD Client - Project - Contract - Signed.pdf
YYYY-MM-DD Client - Project - SOW v2 - Draft.pdf
```

Keep the signed version and mark it `Signed`. Keep prior drafts; never overwrite a version.

## Tax and compliance documents

```
YYYY Authority - Form - Description.pdf
```

```
2026 IRS - 1099-NEC - Freelancer Inc.pdf
2026 State - Annual Report - Filed.pdf
2026-04-15 IRS - Estimated Payment Q1 - 1200.00.pdf
```

## Reports and exports

```
YYYY-MM Report Name.pdf
YYYY Report Name - Annual.pdf
```

```
2026-07 Profit and Loss.pdf
2026-07 Balance Sheet.pdf
2026 General Ledger - Annual.csv
```

## Rules that apply to everything

- Never rename or edit a document *after* it's been sent to a client or an accountant — they
  reference the original name.
- Renaming preserves content and is always safe. Deleting is not, and is not the agent's call.
- If the date is unknown, use the best known date and add `(date approximate)` — do not invent
  precision.
- Duplicates: append ` (2)` rather than overwriting, then resolve which to keep with the owner.
- Scans of multi-page documents stay as one file, not one file per page.
