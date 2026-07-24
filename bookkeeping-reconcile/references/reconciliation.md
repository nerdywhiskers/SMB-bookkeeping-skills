# Reconciliation

Proving the ledger matches reality for one account, one period.

## The procedure

1. **Fix the endpoints.** Statement start date, start balance, end date, end balance. Take
   these from the statement, never from the ledger.
2. **Confirm the opening balance matches** the prior period's reconciled closing balance. If it
   doesn't, stop — the discrepancy is in a prior period and fixing this month on top of it just
   moves the error forward.
3. **Compare counts first.** Number of transactions in the ledger for the period vs the
   statement. A count mismatch localizes the problem far faster than scanning amounts.
4. **Match transaction by transaction.** Most ledgers have a reconcile screen that tracks a
   running difference. Work in date order.
5. **Land on zero difference**, and mark the period reconciled.
6. **Record it:** account, period, ending balance, date reconciled.

The account is reconciled when the difference is exactly zero. Not approximately.

## Hunting a discrepancy

Work in this order — roughly most to least common:

**1. Is the difference exactly one transaction's amount?**
Something is missing or duplicated. Search the ledger for that exact amount across a wider date
window; a transaction dated one day off is the usual culprit.

**2. Is the difference exactly twice a transaction's amount?**
A duplicate, or a sign error — an amount entered as positive that should be negative. Twice the
value means the entry is doubly wrong in one direction.

**3. Is the difference evenly divisible by 9?**
Transposed digits: $54 entered as $45 differs by 9; $1,200 as $2,100 differs by 900. A reliable
arithmetic tell — search for the amount with digits swapped.

**4. Is it a small odd amount?**
A fee, interest credit, foreign transaction charge, or ATM surcharge that's on the statement but
never imported. Check the statement's fee lines.

**5. Duplicate imports.**
Manual entry plus bank feed, or an overlapping CSV re-import. Match on date + amount +
description. Keep the feed entry, delete the manual one — with approval.

**6. Date-boundary transactions.**
A charge on the 31st that posts on the 1st. It belongs to the period the *statement* assigns it
to. Adjust the ledger date to match the statement, not the other way around.

**7. Unrecorded transfers.**
Only one side of a transfer was entered. Check the paired account for the same amount.

**8. Pending vs posted.**
Authorizations that never posted, or posted at a different amount (restaurant tips, fuel
pre-authorizations). Reconcile against posted amounts only.

**9. Card payment double-counting.**
The evergreen one. See `bookkeeping-filing/references/failure-modes.md`.

**10. Processor timing.**
Payouts cross month boundaries: earned in July, deposited in August. The processor's balance is
its own account — reconcile it separately against the payout report, not against the bank feed.

## Accounts that reconcile differently

**Credit cards.** Balances are liabilities — the sign convention inverts. Charges increase the
balance owed, payments decrease it. Reconcile to the statement's closing balance, which is what
is *owed*, not a positive cash figure.

**Payment processors.** Two things to reconcile: the processor balance (gross charges, minus
fees, minus payouts) and the bank deposits (payouts only). Use the processor's own payout
report. The bank feed alone can't be decomposed into the invoices behind a batched deposit.

**Loans.** The ledger's liability balance should match the lender's statement. Each payment
splits into principal and interest — get the split from the statement or amortization schedule,
never estimate it.

**Cash.** No statement exists. Reconcile against a counted balance and a receipts log. Cash is
where books quietly go wrong; keep business cash use minimal.

**Brokerage.** Reconcile the cash balance and note the securities value. Do not attempt lot-level
gain/loss tracking in a general ledger — the brokerage's own statements and tax forms are the
source of truth, and the accountant decides how much detail belongs in the books.

## When it won't reconcile

After working the list:

1. **Narrow it.** Reconcile week by week to find which week the difference appears in.
2. **Widen the search.** Pull three months of ledger data around the period and search for the
   amount.
3. **Write it up.** In `02 - Bookkeeping/Reconciliation Notes/YYYY/`:

```markdown
# YYYY-MM <Account> — Unreconciled

Statement ending balance:  $X
Ledger ending balance:     $Y
Difference:                $Z

## Ruled out
- (each check performed and its result)

## Hypotheses
- (what it might be, and how to confirm)

## Blocking
- (what's needed: a missing statement, a vendor's records, an owner decision)
```

4. **Do not close the period.** Report it as open with the exact amount.

An unresolved discrepancy is a known, bounded problem. A discrepancy plugged with a balancing
entry is an unknown problem that surfaces at tax time, larger.

Plug entries ("reconciliation discrepancy" adjustments) are an accountant's tool for genuinely
immaterial amounts, used deliberately with a documented reason. They are not an agent's tool.
