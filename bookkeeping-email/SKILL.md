---
name: bookkeeping-email
description: Draft and send bookkeeping correspondence from a configured business email address — invoices and payment reminders to clients, monthly summaries to the owner, document requests to an accountant, and tax-form requests to contractors. Covers SMTP and app-password setup, draft-then-approve sending, and templates. Use when the user wants an agent to email an invoice, chase an overdue payment, send a monthly report, or set up outbound email for their books.
---

# Bookkeeping Email

Optional. Everything else works without it.

Load `bookkeeping-core` first. Email crosses the line from internal work to outward-facing
action: a wrong invoice sent to a client damages a business relationship and cannot be recalled.

## The rule

**Draft everything. Send nothing without explicit per-message approval.**

Not a preference. Show the full rendered message — recipient, subject, body, attachments — and
get a yes for *that specific message*. Approval for one email is never approval for the next
one, and "go ahead and handle the invoices" is not approval to send five emails.

`policies.email.require_approval` defaults to `true`. If a user wants to relax it, the only
reasonable scope is emails to the owner's own address. Client-facing email always needs a
per-message yes.

## Setup

Check `systems.email.enabled` in the profile. If false, offer setup; don't assume it.

Three options:

| Option | When |
|---|---|
| **Ledger-native sending** (Wave, QuickBooks, Xero send invoices themselves) | Best for invoices — the client gets a payment link, and the ledger tracks sent/viewed status. Prefer this over SMTP for anything invoice-shaped. |
| **SMTP with an app password** | Summaries, reminders, document requests. Works with any provider. |
| **Draft only** | The user copies into their own mail client. Zero setup, zero risk. A perfectly good answer. |

Provider-specific steps — Gmail app passwords, Outlook, generic SMTP — are in
`references/provider-setup.md`.

Never ask for or store a main account password. App-specific passwords only, in an environment
variable, referenced from the profile by name:

```yaml
systems:
  email:
    enabled: true
    provider: gmail
    from_address: books@example.com
    smtp_host: smtp.gmail.com
    smtp_port: 587
    username_env: SMTP_USERNAME
    password_env: SMTP_PASSWORD
    require_approval: true
```

Send from a business address. Personal-address invoices read as unprofessional and get filtered.

## Sending

`scripts/send_email.py` — standard library, draft-by-default.

```bash
# Renders and prints; sends nothing.
python scripts/send_email.py --to ap@acme.com --subject "Invoice 0003" --body-file draft.md

# Only after the user approves this exact message.
python scripts/send_email.py --to ap@acme.com --subject "Invoice 0003" \
  --body-file draft.md --attach "2026-08-01 Acme - Invoice 0003.pdf" --confirm
```

Without `--confirm` it prints the full message and exits. `--confirm` is the approval gate; do
not pass it on the same turn the draft was produced.

## Before any send

- [ ] Recipient address correct and verified — check it against the client folder, not memory
- [ ] Right client (a wrong-client send leaks one client's information to another)
- [ ] Amounts and invoice numbers match the ledger
- [ ] Attachments actually attached, and the right version
- [ ] No account numbers, tax IDs, or credentials in the body
- [ ] Not a duplicate of something already sent
- [ ] Tone appropriate to how overdue it is

The wrong-recipient failure is the expensive one. Verify the address against a stored record
every time.

## What to send

**To clients** — invoices, payment reminders, receipt confirmations, statements of account.
Templates in `assets/`. Keep them short and specific; a reminder that states the invoice number,
amount, and due date gets paid faster than a long apologetic one.

**To the owner** — monthly summaries, items needing a decision, compliance deadlines,
reconciliation problems. Low-risk; this is where relaxed approval is reasonable.

**To the accountant** — the year-end package, the question list, requested documents.

**To contractors** — tax ID form requests. Send these on the first payment, not in January.

## Never send

- Anything to a tax authority. Filings and payments go through the owner or the accountant.
- Anything with a credential, full account number, or tax ID in the body.
- A payment-detail change notice. Invoice-redirection fraud works precisely because these look
  routine — if bank details genuinely change, the owner tells clients directly, by phone.
- Anything to a recipient not already in the books.
- A collections or legal threat. Escalation past reminders is the owner's decision.

## Tone

Payment reminders should be short, factual, and easy to act on. Most late payments are
oversight, not refusal — a reminder that assumes bad faith damages a relationship over an
invoice that was about to be paid anyway.

Escalate gradually: friendly note at +1 day, firmer restatement at +7, direct at +14, then hand
it to the owner. Don't skip steps, and don't send the +14 tone on day 2.

## Records

File anything sent to a client in that client's project folder under `04 - Payments/` or
`03 - Invoices/`. Note the date, recipient, and subject in the session note. If a client later
disputes whether they were billed, the record is the answer.
