---
name: bookkeeping-reconcile
description: Run a monthly or year-end close — reconcile the ledger against bank, card and processor statements, find and resolve discrepancies, read and interpret Profit & Loss, balance sheet and AR aging reports, update envelope budgets in tools like Actual Budget or YNAB, and assemble the accountant handoff package. Use when the user wants to close a month, reconcile accounts, understand what their books say, check whether they're profitable, or prepare for tax time.
---

# Bookkeeping Reconcile

Closing a period means: everything imported, categorized, receipted, reconciled to statements,
reported, and archived. Anything less is not closed, and saying it is closed when it isn't is
the one unrecoverable failure here.

Load `bookkeeping-core` first. Read `bookkeeping-profile.yml` for accounts, basis, reserve
policy, and `books.closed_through`.

## The close, in order

Each step gates the next. Don't reorder — reconciling before categorizing wastes the pass, and
updating the budget tool before the ledger reconciles propagates errors.

### 1. Confirm inputs are complete

Every account in `accounts[]` with `reconcile: monthly` needs its statement for the period.
Missing a statement means the account can't be reconciled — say so and continue with the rest
rather than pretending.

### 2. Confirm the ledger is complete

Transactions imported through the last day of the period, for every connected account. Check
for gaps: a bank feed that silently stopped mid-month is common and invisible unless you look
at date coverage per account.

### 3. Categorize everything

Uncategorized count must be zero. Use `bookkeeping-filing`.

### 4. Reconcile each account

For each: compare the ledger's ending balance to the statement's ending balance on the same
date. The full procedure and the discrepancy-hunting order are in
`references/reconciliation.md`.

A period reconciles or it doesn't. If it doesn't, work the discrepancy list; if it still
doesn't, write it up with the exact amount and what was ruled out. **Never absorb a difference
silently.**

### 5. Review the reports

Run and read — don't just export — P&L, balance sheet, and AR aging. What each one should tell
you and the checks that catch errors are in `references/reading-reports.md`.

### 6. Fund the tax reserve

Move the reserve percentage from `policies.tax_reserve_pct` on the period's profit or receipts.
If the percentage is null, this is an accountant question — flag it and note the reserve wasn't
sized. Moving actual money is the owner's action, never the agent's.

### 7. Update the budget tool

Only after the ledger reconciles. See `references/actual-budget.md` for Actual Budget
specifically, including the API and the reconciliation-against-ledger workflow.

The budget tool is a cash plan. When it disagrees with the ledger about what a transaction
*means*, the ledger wins and the budget tool gets adjusted.

### 8. Archive and write the review

Export P&L, balance sheet, and general ledger to
`02 - Bookkeeping/Ledger Exports/YYYY/Monthly/`. Write the monthly review from
`assets/monthly-review-template.md` into `07 - Reports/YYYY/Monthly Reviews/`.

Then update `books.closed_through` in the profile — but only if the period genuinely closed.

## Reading the books when nothing is being closed

When the user asks "how am I doing?" rather than "close July": read
`references/reading-reports.md` and answer with numbers, comparisons, and the specific thing
that changed. Note the accounting basis in the answer, since it changes what the numbers mean.

Two caveats worth stating when relevant: unreconciled books can't support confident conclusions,
and a P&L for a pass-through entity shows business profit, not the owner's tax bill.

## Year-end and the accountant handoff

Close December first — the annual package is only as good as the last month in it.

Assemble into `06 - Taxes/YYYY/Accountant Handoff/`:

- [ ] Annual P&L and balance sheet
- [ ] General ledger / transaction detail for the year
- [ ] All bank, card, and processor statements — twelve of each, verified present
- [ ] Loan statements and year-end balances
- [ ] Invoices issued and AR balance at year end
- [ ] Owner contributions and draws summary (per member, if multi-member)
- [ ] Contractor payment totals, tax ID forms, and information returns issued
- [ ] Tax forms received
- [ ] Estimated tax payments made, with dates and amounts
- [ ] Entity fees, licenses, and registrations paid
- [ ] Fixed asset purchases with amounts and in-service dates
- [ ] Mileage log and home office details, if claiming
- [ ] The accountant question list

Give the accountant ledger access if they want it — exports lose the drill-down they need.

## Quarterly

Lighter than a monthly close: review profit trend, check reserve adequacy against estimated tax
dates, review AR aging for anything aging past 60 days, and check the compliance calendar for
the next quarter. Estimated tax amounts are the accountant's call.

## Reporting the outcome

State per account whether it reconciled, with the discrepancy amount where it didn't. State
what's still open. If the close is incomplete, say which step it stopped at. "July is closed
except the Stripe account, which is off by $47.30 — the payout report for 7/28 is missing" is
a useful report. "July is closed" when it isn't is the failure this whole skill exists to
prevent.
