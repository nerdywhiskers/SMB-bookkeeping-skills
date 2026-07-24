# Failure Modes

The errors that actually happen, how to spot them, and how to fix them without making things
worse.

## Double-counted card payments

**Symptom:** expenses roughly double what the owner expects; the card account balance drifts
from the statement.
**Cause:** the card charges are expensed *and* the checking→card payment is expensed.
**Fix:** recategorize the payment as a transfer. Check every month back to the start — this is
almost never a one-off. Verify against the card statement's ending balance.

## Net deposits recorded as gross

**Symptom:** revenue is a few percent below invoiced totals; invoices never fully close;
processing fees don't appear as an expense.
**Cause:** the processor's net payout was booked as income.
**Fix:** pull the processor's payout report, split each deposit into gross income and fee.
Bulk-fix from the report rather than transaction by transaction.

## Owner draw treated as an expense

**Symptom:** profit far lower than the owner's sense of the business; a large expense category
that's really personal transfers.
**Cause:** transfers to personal accounts coded as expense or "contractor."
**Fix:** recategorize to owner draw (equity). This *raises* taxable profit — say so before
doing it, because the owner may have been budgeting against a wrong number.

## Duplicate imports

**Symptom:** reconciliation off by exactly one transaction's amount, or clean duplicates a few
days apart.
**Cause:** manual entry plus a bank feed, a re-import of an overlapping CSV, or reconnecting a
bank feed.
**Fix:** identify by matching date + amount + description. Delete the *manual* entry, keeping
the feed-imported one. If both are feed-imported, keep the one with the attachment or
invoice match. Show the list and get approval before deleting anything.

## Uncategorized backlog

**Symptom:** hundreds of items in "Uncategorized" or "Ask my accountant."
**Cause:** deferral. Reliably compounds.
**Fix:** oldest month first, one month at a time. Sort by vendor within the month and
bulk-categorize repeat vendors — a hundred transactions is usually fifteen distinct vendors.

## Prior-period changes

**Symptom:** a report re-run today doesn't match the copy the accountant has.
**Cause:** editing transactions in a closed period.
**Fix:** don't. If a closed period genuinely contains an error, the correct treatment is a
correcting entry in the *current* period with a note, or a deliberate reopen with the
accountant's agreement. Never silently.

## Missing receipts

**Symptom:** material expenses with no source document.
**Cause:** no capture habit.
**Fix:** request duplicates from the vendor — most SaaS and travel vendors have downloadable
history going back years. For genuinely unrecoverable ones, write a contemporaneous note
stating what it was and why the receipt is unavailable. Never fabricate a receipt. Fix the
habit: forward-to-folder email address, or photograph at the point of purchase.

## Personal and business commingled

**Symptom:** business account paying groceries; client payments in a personal account.
**Cause:** no separate accounts, or convenience.
**Fix:** short term, categorize personal spending as draws and business-expenses-paid-personally
as contributions. Long term, separate accounts — no amount of careful categorization
substitutes. For an LLC or corporation, flag that commingling can weaken liability protection;
that's a lawyer question, but the owner should know it exists.

## Category sprawl

**Symptom:** eighty accounts, most with two transactions; reports nobody reads.
**Cause:** creating a category for every vendor.
**Fix:** merge into the standard set. Archive rather than delete anything with history. Report
comparability across years matters more than granularity within one.

## Contractor threshold missed in January

**Symptom:** filing deadline arrives with no tax ID form for a vendor paid $4,000.
**Cause:** nobody tracked cumulative totals.
**Fix:** check year-to-date totals per vendor at every monthly close, not in January. Request
the form on the first payment, before money moves — leverage disappears once they're paid.

## Invoices never marked paid

**Symptom:** accounts receivable shows invoices paid months ago; revenue double-counted.
**Cause:** deposits entered as new income instead of matched to invoices.
**Fix:** match retroactively, then delete the duplicate income entries. Review the AR aging
every month — it's the report that surfaces this immediately.

## Budget tool treated as books

**Symptom:** the budget tool and the ledger disagree; the owner cites the budget tool's numbers.
**Cause:** the two systems drifted and nobody decided which wins.
**Fix:** the ledger wins, always. Adjust the budget tool. If maintaining both causes avoidance,
drop the budget tool — a clean ledger alone beats a neglected pair.

## Reconciliation "close enough"

**Symptom:** a small unexplained difference carried month to month.
**Cause:** stopping at approximately-right.
**Fix:** find it. A $4.17 difference is a real transaction — a fee, a rounding on a foreign
charge, an interest credit. Carried differences compound and eventually make the whole account
unauditable. If it truly can't be found, write it up explicitly in a reconciliation note with
the amount and what was ruled out, and raise it with the accountant. Never quietly absorb it.
