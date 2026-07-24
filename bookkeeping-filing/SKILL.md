---
name: bookkeeping-filing
description: Day-to-day bookkeeping execution — file and rename receipts, statements, invoices and contracts into the right folders; categorize bank and card transactions correctly; match payments to invoices; handle transfers, owner draws, processor fees and contractor payments without corrupting the books. Use whenever the user has documents to file, transactions to categorize or code, receipts to attach, a backlog to catch up on, or asks where something should go.
---

# Bookkeeping Filing

The execution skill: documents into the right place with the right name, transactions into the
right category, nothing double-counted, nothing invented.

Load `bookkeeping-core` first for the safety rules and source-of-truth hierarchy. Read
`bookkeeping-profile.yml` for the books root, accounting basis, chart of accounts, and which
actions need approval.

## Before touching anything

1. **Check the closed period.** `books.closed_through` in the profile. Anything dated on or
   before it is frozen. If a document belongs to a closed period, file the document but do
   **not** alter the ledger — flag it as a prior-period item for the owner and accountant.
2. **Confirm the destination exists.** If the folder tree isn't there, run `bookkeeping-setup`
   first rather than inventing a location.
3. **Say what you're about to do**, with counts. "34 files to rename, 12 to move, 3 I can't
   place." Then do it.

## Filing documents

Rename in place first, then move. Renaming is reversible and preserves content; a move that
lands in the wrong folder is harder to notice.

The naming convention is in `bookkeeping-setup/assets/naming-rules.md`. Destinations:

| Document | Destination |
|---|---|
| Receipt | `03 - Receipts/YYYY/MM - Month/` |
| Bank/card/processor statement | `01 - Banking/<account>/YYYY/MM - Month/` |
| Invoice issued | `04 - Clients/<Client>/<Project>/03 - Invoices/` |
| Payment confirmation | `04 - Clients/<Client>/<Project>/04 - Payments/` |
| Contract, SOW, change order | `04 - Clients/<Client>/<Project>/02 - Contract & SOW/` |
| Vendor invoice/bill | `05 - Contractors & Vendors/<Vendor>/Invoices/` |
| Contractor tax ID form | `05 - Contractors & Vendors/<Vendor>/Tax ID Form/` |
| Tax form received | `06 - Taxes/YYYY/Tax Forms Received/` |
| Ledger report export | `02 - Bookkeeping/Ledger Exports/YYYY/Monthly/` |

**Never delete a source document**, including one that looks like a duplicate. Append ` (2)`
and let the owner decide. Never edit a PDF's contents.

If a document can't be placed — unreadable, no date, unclear vendor — put it in a
`_Unfiled/` folder at the books root and list it in the session note. Never guess a date or an
amount onto a filename.

## Categorizing transactions

Work through the transaction list in date order. For each one, in this order:

1. **Is it a transfer between the business's own accounts?** Card payment, checking→savings,
   transfer to a processor or brokerage. Mark as transfer. Not income, not expense. This is the
   first check because getting it wrong inflates both sides of the P&L.
2. **Is it owner money?** In from the owner = contribution (equity). Out to the owner = draw
   (equity), for pass-through entities. Never expense, never payroll, never contractor income.
3. **Is it a client payment?** Match it to the open invoice. Do not create a separate income
   transaction — that double-counts revenue and leaves the invoice permanently unpaid. If the
   deposit is net of processor fees, split it: gross income plus fee expense.
4. **Does an unambiguous prior categorization exist?** Same vendor, same nature, previously
   categorized and reconciled. Follow it. Consistency across months is worth more than a
   marginally better category this month.
5. **Otherwise, categorize to the safest existing account** and add a note with the business
   purpose.

Add a memo whenever the business purpose isn't obvious from the vendor name. `Software` is not
substantiation. `Cloud GPU for the Acme prototype render` is.

The detailed decision rules, including the traps, are in
`references/categorization-playbook.md`. Read it before a first-time categorization pass or any
backlog.

## When you're not sure

Never resolve an uncertain classification by picking the tax-favorable option. Instead:

- Categorize to the most conservative reasonable account (a personal-looking charge goes to
  owner draw, not to a deduction).
- Add a note stating the uncertainty.
- Append the question to `open_questions.accountant` in the profile.
- Include it in the session summary.

A flagged unknown costs a two-minute conversation. A confidently wrong deduction costs
penalties and interest.

## Contractors and vendors

On every payment to a non-owner for services:

- Add it to that vendor's year-to-date total.
- Compare against `policies.contractor_reporting_threshold` (US default: $600).
- At or approaching the threshold: check the tax ID form is on file. If it isn't, flag it now —
  collecting it in January is dramatically harder than collecting it today.
- Note the payment method. Card and third-party platform payments may be reported by the
  processor rather than by the business; which form applies is an accountant question.

## Receipts

Attach to the transaction where the ledger supports it, **and** keep the file in the receipts
folder — ledger attachments are not a durable archive.

Match on date + amount + vendor. Near-matches (a tip added after the fact, a currency
conversion, a pre-authorization) need a note explaining the difference. Don't force a match
that isn't one.

A usable receipt shows vendor, date, amount, what was bought, and payment method. For meals,
also who attended and the business purpose. For travel, the trip's business purpose. Add these
as a note if the receipt itself doesn't carry them — reconstructing them a year later is
guesswork.

Missing receipt for a material expense: flag it, don't fabricate a substitute. The bank record
plus a clear note is a weaker but honest position.

## Catch-up backlogs

Oldest month first, one month at a time, reconciling each before moving on. A single heroic
session across eight months produces errors that compound, and there's no clean point to stop
at. Report progress per month, and stop at any month that won't reconcile rather than pushing
past it.

## Finishing

Write the session note (format in `bookkeeping-core/references/safety-rules.md`) covering what
was filed, what was categorized, what was assumed, and what's open. Report counts and the list
of items needing a decision. If anything was left unfiled or uncategorized, say so explicitly —
never describe a partial pass as a completed one.
