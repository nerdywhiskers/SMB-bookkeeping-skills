# Invoice Standards

Fill in from `bookkeeping-profile.yml` and keep consistent. Inconsistent invoices are the most
common reason small businesses get paid late.

## Numbering

Sequential, zero-padded, never reused: `0001`, `0002`, … Optionally prefixed by year:
`2026-0001`. A voided invoice keeps its number — never renumber to close a gap, since gaps are
what prove nothing was deleted.

## Every invoice must carry

- Legal business name (and DBA, if used)
- Business address
- Tax ID, where the jurisdiction requires it on invoices
- Invoice number and issue date
- Client's legal name and billing address
- **Specific** line-item descriptions — "Consulting, July" invites disputes; "Prototype sprint,
  weeks 1–2, per SOW dated 2026-06-14" does not
- Quantity/rate or fixed fee per line
- Subtotal, tax (if applicable), total due
- Payment terms and due date as an actual date, not just "Net 15"
- How to pay: accepted methods and any account details
- Late-fee terms, if the contract specifies them
- Reference to the SOW or contract

## Terms

| Term | Use for |
|---|---|
| Due on receipt | Small jobs, new clients, anything under a few hundred |
| 50% deposit / 50% on delivery | Project work — standard, and non-negotiable for new clients |
| Net 15 | Established, reliable business clients |
| Net 30 | Only when the client's process genuinely requires it |
| Monthly in advance | Retainers — always in advance, never in arrears |

Longer terms mean financing the client's business with yours. Net 30 should be a concession you
make deliberately, not a default.

Deposits are what protect against the worst outcome: work delivered, invoice unpaid, no
leverage. Don't start project work before the deposit clears.

## Sending

1. Confirm the work matches the SOW and any change orders are included.
2. Confirm the invoice number is next in sequence.
3. Send from the business email address, to the client's accounts-payable contact if they have
   one — invoices sent to a project manager sit in a project manager's inbox.
4. File the PDF in the client project folder under `03 - Invoices/`.
5. Record it in the ledger as issued.

## Follow-up cadence

- Due date +1: short, friendly reminder
- +7: second reminder, restate the invoice number and amount
- +14: direct note; pause new work if the contract allows
- +30: escalate to the owner for a decision — not the agent's call

Drafting reminders is safe. **Sending anything to a client requires explicit approval** — see
`bookkeeping-email`.

## Recording payment

Match the payment to the invoice; never enter it as a separate income transaction, which
double-counts revenue and leaves the invoice showing unpaid forever. If the deposit is net of
processor fees, record gross income plus the fee as an expense.
